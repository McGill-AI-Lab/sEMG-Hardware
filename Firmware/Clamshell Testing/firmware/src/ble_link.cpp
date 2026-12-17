/*
 * =============================================================================
 *  ble_link.cpp  —  BLE advertising + frame streaming for Experiment K
 * =============================================================================
 *
 *  LIBRARIES AND CONCEPTS USED
 *  ---------------------------
 *  - The Arduino-ESP32 "BLE" library (BLEDevice.h ...). On the ESP32-S3 it
 *    runs on top of NimBLE, Espressif's small BLE stack. Words you will see:
 *      server          our device; the PC is the "client" (or "central")
 *      service         a group of data items, identified by a 128-bit UUID
 *      characteristic  one data item inside a service. Ours only NOTIFIES:
 *                      we push new values to the PC without being asked
 *      subscribe       the PC writes to the characteristic's 0x2902
 *                      descriptor to say "send me notifications"; NimBLE
 *                      creates that descriptor automatically
 *      MTU             largest ATT packet the link accepts (we ask for 247;
 *                      macOS usually gives 185 or more). A notification can
 *                      carry MTU - 3 bytes of data
 *      connection interval  the radio wakes up every 7.5 ms .. 4 s to
 *                      exchange packets; the PC (central) decides
 *  - NimBLE C functions, called directly for speed and exact error codes:
 *      ble_hs_mbuf_from_flat()   copy our bytes into a NimBLE buffer (NULL
 *                                when all buffers are in use)
 *      ble_gatts_notify_custom() queue one notification; returns 0 or an
 *                                error such as BLE_HS_ENOMEM (no buffer free
 *                                right now = the radio is behind, try later)
 *  - A FreeRTOS task on core 0 does all the radio work, so the capture loop
 *    on core 1 only ever copies 32 bytes into RAM.
 *  - std::atomic<uint32_t>: a number that two CPU cores can read and write
 *    safely. "release" on the writer and "acquire" on the reader make sure
 *    the frame bytes are visible to the other core BEFORE the new index.
 *
 *  THE RING BUFFER ("single producer, single consumer")
 *  ---------------------------------------------------
 *    s_ring[0 .. RING_SLOTS-1], each slot = seq + one 27-byte frame
 *    s_head = slots ever written  (only blePush, core 1, changes it)
 *    s_tail = slots ever sent     (only the BLE task, core 0, changes it)
 *    frames waiting = s_head - s_tail     ring full when that = RING_SLOTS
 *  Both counters only ever grow; "& (RING_SLOTS - 1)" turns them into a slot
 *  index (works because RING_SLOTS is a power of two). Unsigned subtraction
 *  still gives the right answer when they wrap around after 2^32.
 *  2048 slots x 32 bytes = 64 KB = 1 s at 2000 SPS, 0.5 s at 4000 SPS.
 * =============================================================================
 */
#include "ble_link.h"                         // our declarations
#include "ads1298.h"                          // ADS_FRAME_BYTES (27)
#include <BLEDevice.h>                        // BLEDevice::init, getAdvertising, ...
#include <BLEServer.h>                        // BLEServer + its callbacks
#include <BLEUtils.h>                         // helpers the BLE library needs
#include <atomic>                             // std::atomic for the ring indices
#include "host/ble_gap.h"                     // NimBLE: PHY, data length, connection descriptors
#include "host/ble_hs.h"                      // NimBLE: BLE_HS_ENOMEM, mbuf helpers

/*
 * -----------------------------------------------------------------------------
 *  CONSTANTS
 * -----------------------------------------------------------------------------
 */
static const char *BLE_NAME     = "clamshell-ble";                          // name the PC searches for
static const char *SERVICE_UUID = "8f1d0000-6c3a-4f1e-9b7e-2a5d1c0e5a01";   // our service (random, unique)
static const char *DATA_UUID    = "8f1d0000-6c3a-4f1e-9b7e-2a5d1c0e5a02";   // the notify characteristic
constexpr uint32_t RING_SLOTS     = 2048;       // must be a power of two
constexpr uint8_t  HDR_BYTES      = 5;          // seq (4) + frame count (1)
constexpr uint8_t  MAX_PER_NOTIFY = 9;          // 5 + 9 x 27 = 248 bytes = the most an MTU of 251 carries
constexpr uint16_t ADV_INTERVAL   = 0x20;       // 32 x 0.625 ms = 20 ms (the minimum the spec allows)

/*
 * -----------------------------------------------------------------------------
 *  STATE
 * -----------------------------------------------------------------------------
 *  "volatile" = may change at any moment from another task/core, so the
 *  compiler must read it from memory every time.
 */
struct Slot {                                   // one queued frame, 32 bytes
  uint32_t seq;                                 // its DRDY number (same as the UART packet)
  uint8_t  frame[ADS_FRAME_BYTES];              // the 27 raw bytes
  uint8_t  pad;                                 // round the slot up to 32 bytes
};

static Slot                 *s_ring = nullptr;  // the ring (allocated when BLE is first switched on)
static std::atomic<uint32_t> s_head{0};         // slots written by blePush
static std::atomic<uint32_t> s_tail{0};         // slots taken by the BLE task

static bool               s_inited     = false;      // BLE stack started?
static const char        *s_modeName   = "OFF";      // current mode as text
static volatile bool      s_streamMode = false;      // STREAM selected
static volatile bool      s_connected  = false;      // a PC is connected
static volatile bool      s_subscribed = false;      // ... and has asked for notifications
static volatile uint16_t  s_conn       = 0;          // NimBLE handle of that connection
static volatile uint16_t  s_mtu        = 23;         // negotiated MTU (23 = the BLE default)
static volatile uint16_t  s_itvl       = 0;          // connection interval in units of 1.25 ms
static BLEServer         *s_server     = nullptr;    // our GATT server
static BLECharacteristic *s_chr        = nullptr;    // the data characteristic

// Per-capture counters (reset by bleCaptureBegin, reported by BLESTAT)
static volatile uint32_t s_queued   = 0;    // frames accepted into the ring
static volatile uint32_t s_dropFull = 0;    // frames dropped because the ring was full (radio too slow)
static volatile uint32_t s_sent     = 0;    // frames handed to NimBLE successfully
static volatile uint32_t s_failed   = 0;    // frames lost to a send error or a disconnect
static volatile uint32_t s_notifies = 0;    // notifications sent
static volatile uint32_t s_waits    = 0;    // times we had to wait for a free NimBLE buffer

/*
 * -----------------------------------------------------------------------------
 *  ServerCallbacks  —  NimBLE tells us about connections here
 * -----------------------------------------------------------------------------
 *  These run in NimBLE's own task (core 0). "override" makes the compiler
 *  check that the signature really matches a function of the base class.
 *  On connect we ASK for the fast options; the PC may refuse any of them:
 *    - 2M PHY: 2 Mbit/s on air instead of 1 Mbit/s,
 *    - data length 251: long link-layer packets (fewer, bigger packets),
 *    - connection interval 7.5..15 ms.
 * -----------------------------------------------------------------------------
 */
class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *server, ble_gap_conn_desc *desc) override {
    s_conn      = desc->conn_handle;                       // remember which connection this is
    s_itvl      = desc->conn_itvl;                         // interval the PC chose (1.25 ms units)
    s_connected = true;                                    // a PC is now connected
    ble_gap_set_prefered_le_phy(desc->conn_handle, BLE_GAP_LE_PHY_2M_MASK,   // prefer 2M PHY for transmit ...
                                BLE_GAP_LE_PHY_2M_MASK, 0);                  // ... and receive (0 = no coded-PHY option)
    ble_gap_set_data_len(desc->conn_handle, 251, 2120);   // longest packets: 251 bytes, 2120 us on air
    server->requestConnParams(desc->conn_handle, 6, 12, 0, 200);   // 7.5-15 ms interval, no latency, 2 s timeout
  }

  void onDisconnect(BLEServer *, ble_gap_conn_desc *) override {
    s_connected  = false;                                  // nobody connected any more
    s_subscribed = false;                                  // so nobody is subscribed either
    s_mtu        = 23;                                     // back to the default for the next connection
    if (strcmp(s_modeName, "OFF") != 0) {                  // still supposed to be visible?
      BLEDevice::startAdvertising();                       // advertise again so the PC can reconnect
    }
  }

  void onMtuChanged(BLEServer *, ble_gap_conn_desc *, uint16_t mtu) override {
    s_mtu = mtu;                                           // bigger MTU = more frames per notification
  }

  void onConnParamsUpdate(uint16_t, uint16_t interval, uint16_t, uint16_t, uint8_t) override {
    s_itvl = interval;                                     // the interval actually in use now
  }
};

/*
 * -----------------------------------------------------------------------------
 *  DataCallbacks  —  the PC switched notifications on or off
 * -----------------------------------------------------------------------------
 *  subValue bit 0 = notifications wanted, bit 1 = indications wanted.
 * -----------------------------------------------------------------------------
 */
class DataCallbacks : public BLECharacteristicCallbacks {
  void onSubscribe(BLECharacteristic *, ble_gap_conn_desc *desc, uint16_t subValue) override {
    s_conn       = desc->conn_handle;                      // the connection that subscribed
    s_subscribed = (subValue & 0x0001) != 0;               // true when notifications are on
  }
};

/*
 * -----------------------------------------------------------------------------
 *  bleTask()  —  move frames from the ring to the radio (core 0, forever)
 * -----------------------------------------------------------------------------
 *  Each pass:
 *    1. Nobody subscribed? Anything still queued can never be sent: count it
 *       as failed, empty the ring, sleep 10 ms.
 *    2. Ring empty? Sleep 1 ms (at 4 kSPS that lets ~4 frames collect).
 *    3. Pack up to k frames with CONSECUTIVE seq numbers into one
 *       notification, where k fits in MTU - 3 bytes.
 *    4. Hand it to NimBLE. No buffer free (ENOMEM)? The radio is behind:
 *       keep the frames in the ring, wait 1 ms and try again. Success: the
 *       frames leave the ring. Any other error: they are counted as failed.
 *  vTaskDelay(n) sleeps n RTOS ticks (1 tick = 1 ms here) and lets other
 *  tasks on core 0 (WiFi, NimBLE itself) run.
 * -----------------------------------------------------------------------------
 */
static void bleTask(void *) {
  static uint8_t buf[HDR_BYTES + MAX_PER_NOTIFY * ADS_FRAME_BYTES];   // one notification being built
  for (;;) {                                                          // a task never returns
    uint32_t tail = s_tail.load(std::memory_order_relaxed);           // only this task writes s_tail
    uint32_t head = s_head.load(std::memory_order_acquire);           // frames written so far (+ their bytes)
    if (!s_subscribed || !s_connected) {                              // nobody to send to
      if (head != tail) {                                             // frames stuck in the ring
        s_failed = s_failed + (head - tail);                                      // they are lost: count them
        s_tail.store(head, std::memory_order_release);                // and empty the ring
      }
      vTaskDelay(10);                                                 // check again in 10 ms
      continue;
    }
    if (head == tail) {                                               // nothing queued
      vTaskDelay(1);                                                  // wait for the capture loop
      continue;
    }
    int room = (int(s_mtu) - 3 - HDR_BYTES) / ADS_FRAME_BYTES;        // frames that fit in one notification
    if (room < 1) room = 1;                                           // always try one frame (the MTU check below waits if it does not fit)
    if (room > MAX_PER_NOTIFY) room = MAX_PER_NOTIFY;                 // our buffer limit
    const Slot &first = s_ring[tail & (RING_SLOTS - 1)];              // oldest queued frame
    uint32_t k = 0;                                                   // frames packed so far
    while (k < uint32_t(room) && tail + k != head &&                  // room left and frames left ...
           s_ring[(tail + k) & (RING_SLOTS - 1)].seq == first.seq + k) {   // ... and still consecutive
      memcpy(&buf[HDR_BYTES + k * ADS_FRAME_BYTES],                   // copy the frame bytes in
             s_ring[(tail + k) & (RING_SLOTS - 1)].frame, ADS_FRAME_BYTES);
      k++;
    }
    buf[0] = uint8_t(first.seq);                                      // seq, little-endian (lowest byte first)
    buf[1] = uint8_t(first.seq >> 8);
    buf[2] = uint8_t(first.seq >> 16);
    buf[3] = uint8_t(first.seq >> 24);
    buf[4] = uint8_t(k);                                              // how many frames follow
    size_t len = HDR_BYTES + k * ADS_FRAME_BYTES;                     // total notification size
    if (len > size_t(s_mtu) - 3) {                                    // MTU still 23 (not negotiated yet)
      vTaskDelay(5);                                                  // wait for the MTU exchange
      continue;                                                       // (frames stay queued)
    }
    os_mbuf *om = ble_hs_mbuf_from_flat(buf, len);                    // copy into a NimBLE buffer
    if (om == nullptr) {                                              // all buffers busy: radio is behind
      s_waits = s_waits + 1;                                                      // count the wait
      vTaskDelay(1);                                                  // let the radio catch up
      continue;                                                       // retry the same frames
    }
    int rc = ble_gatts_notify_custom(s_conn, s_chr->getHandle(), om);   // queue the notification (consumes om)
    if (rc == 0) {                                                    // accepted
      s_sent = s_sent + k;                                                    // k more frames on their way
      s_notifies = s_notifies + 1;                                                   // one more notification
      s_tail.store(tail + k, std::memory_order_release);              // free their slots
    } else if (rc == BLE_HS_ENOMEM) {                                 // transmit queue full
      s_waits = s_waits + 1;
      vTaskDelay(1);                                                  // retry the same frames shortly
    } else {                                                          // disconnected or another error
      s_failed = s_failed + k;                                                  // these frames are lost
      s_tail.store(tail + k, std::memory_order_release);              // drop them from the ring
    }
  }
}

/*
 * -----------------------------------------------------------------------------
 *  bleInit()  —  start the BLE stack, GATT server and BLE task (once)
 * -----------------------------------------------------------------------------
 *  BLEDevice::init(name)          starts the controller + NimBLE, sets the name
 *  BLEDevice::setMTU(247)         the MTU we offer when the PC asks
 *  createServer / createService / createCharacteristic   build our GATT table
 *  getAdvertising()               advertising settings: service UUID in the
 *                                 packet, name in the scan response, 20 ms
 * -----------------------------------------------------------------------------
 */
static void bleInit() {
  if (s_inited) {                                                     // only once per boot
    return;
  }
  s_ring = (Slot *)malloc(sizeof(Slot) * RING_SLOTS);                 // 64 KB for the ring
  BLEDevice::init(BLE_NAME);                                          // radio + stack on
  BLEDevice::setMTU(247);                                             // offer a big MTU
  s_server = BLEDevice::createServer();                               // our GATT server
  s_server->setCallbacks(new ServerCallbacks());                      // connection events -> our class
  BLEService *svc = s_server->createService(SERVICE_UUID);            // our service
  s_chr = svc->createCharacteristic(DATA_UUID, BLECharacteristic::PROPERTY_NOTIFY);   // notify-only data item
  s_chr->setCallbacks(new DataCallbacks());                           // subscribe events -> our class
  svc->start();                                                       // make the service visible
  BLEAdvertising *adv = BLEDevice::getAdvertising();                  // advertising settings
  adv->addServiceUUID(SERVICE_UUID);                                  // lets the PC find us by service
  adv->setScanResponse(true);                                         // name goes into the scan response
  adv->setMinInterval(ADV_INTERVAL);                                  // advertise every 20 ms ...
  adv->setMaxInterval(ADV_INTERVAL);                                  // ... exactly
  xTaskCreatePinnedToCore(bleTask, "bleTx", 4096, nullptr, 5, nullptr, 0);   // 4 KB stack, priority 5, core 0
  s_inited = true;
}

/*
 * -----------------------------------------------------------------------------
 *  bleSetMode()  —  OFF / ADV / STREAM
 * -----------------------------------------------------------------------------
 */
void bleSetMode(const char *mode) {
  bool adv    = strcmp(mode, "ADV") == 0;                             // advertising only
  bool stream = strcmp(mode, "STREAM") == 0;                          // advertising + streaming
  if (!adv && !stream) {                                              // OFF (or anything unknown)
    s_streamMode = false;                                             // stop queueing frames
    s_modeName   = "OFF";
    if (s_inited) {                                                   // nothing to stop if never started
      BLEDevice::stopAdvertising();                                   // no more advertising bursts
      if (s_connected) {                                              // a PC is still connected
        s_server->disconnect(s_conn);                                 // end the connection (no more TX)
      }
    }
    return;
  }
  bleInit();                                                          // start the stack if needed
  s_streamMode = stream;                                              // queue frames only in STREAM
  s_modeName   = stream ? "STREAM" : "ADV";
  if (adv && s_connected) {                                           // ADV = advertising only, no link
    s_server->disconnect(s_conn);
  }
  if (!s_connected) {                                                 // advertise while nobody is connected
    BLEDevice::startAdvertising();
  }
}

const char *bleModeName() {
  return s_modeName;                                                  // e.g. "ADV"
}

bool bleStreaming() {
  return s_streamMode && s_subscribed;                                // only then is blePush worth calling
}

/*
 * -----------------------------------------------------------------------------
 *  bleCaptureBegin()  —  zero the counters at the start of a capture
 * -----------------------------------------------------------------------------
 *  Frames still queued from the previous capture keep draining; they were
 *  already counted there.
 * -----------------------------------------------------------------------------
 */
void bleCaptureBegin() {
  s_queued = 0;                                                       // frames accepted into the ring
  s_dropFull = 0;                                                     // frames dropped (ring full)
  s_sent = 0;                                                         // frames sent
  s_failed = 0;                                                       // frames lost to errors
  s_notifies = 0;                                                     // notifications
  s_waits = 0;                                                        // buffer waits
}

/*
 * -----------------------------------------------------------------------------
 *  blePush()  —  called by the capture loop for every frame it keeps
 * -----------------------------------------------------------------------------
 *  Takes ~1 us: copy 31 bytes and move s_head. Never waits.
 * -----------------------------------------------------------------------------
 */
void blePush(uint32_t seq, const uint8_t *frame) {
  if (!bleStreaming() || s_ring == nullptr) {                         // nobody listening
    return;
  }
  uint32_t head = s_head.load(std::memory_order_relaxed);             // only this function writes s_head
  uint32_t tail = s_tail.load(std::memory_order_acquire);             // how far the BLE task has got
  if (head - tail >= RING_SLOTS) {                                    // ring full: the radio is too slow
    s_dropFull = s_dropFull + 1;                                                     // count the dropped frame
    return;                                                           // and carry on with the capture
  }
  Slot &slot = s_ring[head & (RING_SLOTS - 1)];                       // the free slot
  slot.seq = seq;                                                     // its DRDY number
  memcpy(slot.frame, frame, ADS_FRAME_BYTES);                         // its bytes
  s_head.store(head + 1, std::memory_order_release);                  // publish it to the BLE task
  s_queued = s_queued + 1;                                                         // one more frame accepted
}

/*
 * -----------------------------------------------------------------------------
 *  bleStatus()  —  one line of key=value pairs for the BLESTAT command
 * -----------------------------------------------------------------------------
 *  snprintf writes formatted text into "out" and never more than "len"
 *  bytes. ble_gap_read_le_phy asks NimBLE which PHY the link uses
 *  (1 = 1M, 2 = 2M, 3 = coded).
 * -----------------------------------------------------------------------------
 */
void bleStatus(char *out, size_t len) {
  uint8_t txPhy = 0, rxPhy = 0;                                       // 0 = unknown / not connected
  if (s_connected) {
    ble_gap_read_le_phy(s_conn, &txPhy, &rxPhy);                      // ask the controller
  }
  uint32_t pending = s_head.load() - s_tail.load();                   // frames still waiting in the ring
  snprintf(out, len,
           "mode=%s connected=%d subscribed=%d mtu=%u interval_us=%lu phy=%u "
           "queued=%lu dropped=%lu sent=%lu failed=%lu pending=%lu notifies=%lu waits=%lu",
           s_modeName, s_connected ? 1 : 0, s_subscribed ? 1 : 0, (unsigned)s_mtu,
           (unsigned long)(s_itvl * 1250UL), (unsigned)txPhy,
           (unsigned long)s_queued, (unsigned long)s_dropFull, (unsigned long)s_sent,
           (unsigned long)s_failed, (unsigned long)pending, (unsigned long)s_notifies,
           (unsigned long)s_waits);
}

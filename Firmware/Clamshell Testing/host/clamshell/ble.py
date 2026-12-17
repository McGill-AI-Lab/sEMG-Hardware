"""
==============================================================================
 ble.py  —  receive the ESP32's Bluetooth (BLE) stream on the PC
==============================================================================

Used by Experiment K. While the firmware is in "BLE STREAM" mode it sends every
captured frame twice: as usual over the USB serial port, and as BLE
notifications. This module connects to the board over BLE, collects the
notifications, decodes them, and compares them with the serial data, which is
the ground truth.

LIBRARIES USED
--------------
- bleak (`pip install bleak`): a cross-platform BLE library. On macOS it talks
  to Apple's CoreBluetooth. Main pieces:
      BleakScanner.find_device_by_filter(f, timeout)  scan until f(device, adv) is True
      BleakClient(device)          one connection; .connect(), .disconnect()
      client.start_notify(uuid, callback)   subscribe; callback(sender, data) per notification
      client.mtu_size              negotiated MTU (bytes per ATT packet, + 3 header)
  bleak is "async": its functions are coroutines (`async def`) that must run
  inside an asyncio EVENT LOOP. The suite itself is ordinary blocking code,
  so we run one event loop forever in a background THREAD and hand it work
  with asyncio.run_coroutine_threadsafe(coro, loop).result(timeout), which
  blocks the caller until the coroutine finishes in that thread.
- macOS asks once for permission: "Terminal (or VS Code) would like to use
  Bluetooth". Allow it (System Settings → Privacy & Security → Bluetooth).

NOTIFICATION FORMAT (must match firmware/src/ble_link.h)
--------------------------------------------------------
    bytes 0..3   seq of the first frame, little-endian uint32
    byte  4      k = number of frames that follow (1..9)
    bytes 5..    k x 27 raw ADS1298 frame bytes; frame i has seq + i
==============================================================================
"""

from __future__ import annotations

import threading                              # background thread for the asyncio loop; a lock for the inbox
import time                                   # arrival timestamps, waiting

import numpy as np                            # arrays

from .device import PACKET_BYTES, decode_packets   # reuse the serial decoder for status + channel codes

DEVICE_NAME = "clamshell-ble"                                   # firmware BLE_NAME
SERVICE_UUID = "8f1d0000-6c3a-4f1e-9b7e-2a5d1c0e5a01"           # firmware SERVICE_UUID
DATA_UUID = "8f1d0000-6c3a-4f1e-9b7e-2a5d1c0e5a02"              # firmware DATA_UUID
HEADER_BYTES = 5                                                # seq (4) + count (1)
FRAME_BYTES = 27                                                # one ADS1298 frame


def bleak_available() -> bool:
    """True if the bleak package is installed (the BLE link test needs it)."""
    try:
        import bleak  # noqa: F401                                # only checking that it imports
        return True
    except ImportError:
        return False


# ---------------------------------------------------------------------------
# Decoding
# ---------------------------------------------------------------------------
def decode_notifications(chunks: list) -> dict:
    """
    Turn a list of (arrival_time_s, bytes) notifications into arrays.

    Returns a dict:
        seq      (k,)     uint32   seq number of every received frame
        frames   (k, 27)  uint8    the raw frame bytes
        t        (k,)     float    arrival time of the notification that carried it (s)
        notifies int               notifications received
        bytes    int               payload bytes received
        bad      int               notifications whose length did not match their header
    """
    seqs, frames, times, bad, nbytes = [], [], [], 0, 0             # collected pieces
    for t, data in chunks:                                          # each notification
        nbytes += len(data)                                         # count payload bytes
        if len(data) < HEADER_BYTES:                                # too short to hold a header
            bad += 1
            continue
        first = int.from_bytes(data[0:4], "little")                 # seq of its first frame
        k = data[4]                                                 # how many frames it says it carries
        if k == 0 or len(data) != HEADER_BYTES + k * FRAME_BYTES:   # length does not match the header
            bad += 1
            continue
        block = np.frombuffer(data[HEADER_BYTES:], dtype=np.uint8).reshape(k, FRAME_BYTES)   # k rows of 27 bytes
        seqs.append(first + np.arange(k, dtype=np.int64))           # consecutive seq numbers
        frames.append(block)
        times.append(np.full(k, t))                                 # every frame gets its notification's time
    if not seqs:                                                    # nothing usable arrived
        return {"seq": np.zeros(0, np.uint32), "frames": np.zeros((0, FRAME_BYTES), np.uint8),
                "t": np.zeros(0), "notifies": len(chunks), "bytes": nbytes, "bad": bad}
    return {"seq": (np.concatenate(seqs) & 0xFFFFFFFF).astype(np.uint32), "frames": np.concatenate(frames),
            "t": np.concatenate(times), "notifies": len(chunks), "bytes": nbytes, "bad": bad}


def frames_to_codes(frames: np.ndarray):
    """
    Decode raw 27-byte frames into (status, codes) with the serial decoder:
    put each frame where it sits inside a 34-byte serial packet (bytes 6..32)
    and reuse device.decode_packets.
    """
    pk = np.zeros((len(frames), PACKET_BYTES), dtype=np.uint8)       # empty packets
    pk[:, 6:33] = frames                                            # frame bytes in place
    _, status, codes = decode_packets(pk)                           # same decoding as the serial path
    return status, codes


def compare_with_uart(rx: dict, uart_seq: np.ndarray, uart_status: np.ndarray, uart_codes: np.ndarray) -> dict:
    """
    Match BLE frames to serial frames by seq number and check they are identical.

    Returns counts: received (unique seq), duplicates, matched (same bytes),
    mismatched (same seq, different data), not_in_uart (seq the serial stream
    does not have), missing (serial frames that never arrived over BLE), plus
    the longest gap between notifications and the measured throughput.
    """
    seq = rx["seq"].astype(np.int64)                                # BLE seq numbers
    uniq, first_idx = np.unique(seq, return_index=True)             # each seq once (and where it first appears)
    dup = int(len(seq) - len(uniq))                                 # repeated seq numbers (should be 0)
    status, codes = frames_to_codes(rx["frames"][first_idx]) if len(uniq) else (np.zeros(0), np.zeros((0, 8)))
    useq = uart_seq.astype(np.int64)                                # serial seq numbers
    common, i_ble, i_uart = np.intersect1d(uniq, useq, return_indices=True)   # seq present in both
    same = (status[i_ble] == uart_status[i_uart]) & np.all(codes[i_ble] == uart_codes[i_uart], axis=1)
    t = np.sort(np.unique(rx["t"]))                                 # arrival time of each notification
    span = float(t[-1] - t[0]) if len(t) > 1 else 0.0               # first to last notification (s)
    return {
        "received": int(len(uniq)),
        "duplicates": dup,
        "matched": int(np.sum(same)),
        "mismatched": int(len(common) - np.sum(same)),
        "not_in_uart": int(len(uniq) - len(common)),
        "missing": int(len(useq) - len(common)),
        "notifies": int(rx["notifies"]),
        "bad_notifies": int(rx["bad"]),
        "payload_bytes": int(rx["bytes"]),
        "longest_gap_ms": float(np.max(np.diff(t)) * 1000) if len(t) > 1 else None,
        "throughput_kBps": float(rx["bytes"] / span / 1000) if span > 0 else None,
        "frames_per_s": float(len(uniq) / span) if span > 0 else None,
    }


# ---------------------------------------------------------------------------
# The real receiver (bleak)
# ---------------------------------------------------------------------------
class BleReceiver:
    """
    Connection to the board's BLE stream.

    Typical use (run_suite.py does this):
        rx = BleReceiver(); err = rx.connect()      # None = connected
        rx.reset(); ...capture over serial...; rx.wait_for(n_expected); data = rx.take()
        rx.close()
    """

    def __init__(self, log=print):
        import asyncio                                              # imported here: only needed with bleak
        self._asyncio = asyncio
        self.log = log                                              # status messages
        self._loop = asyncio.new_event_loop()                       # the event loop bleak will run in
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)   # runs the loop forever
        self._thread.start()
        self._lock = threading.Lock()                               # protects the inbox (two threads use it)
        self._inbox: list = []                                      # (arrival time, bytes) per notification
        self._client = None                                         # BleakClient once connected
        self.connected = False                                      # current link state
        self.mtu = None                                             # negotiated MTU
        self.address = None                                         # the board's BLE address (macOS: a UUID)

    def _run(self, coro, timeout: float):
        """Run a coroutine in the background loop and wait for its result (blocking)."""
        return self._asyncio.run_coroutine_threadsafe(coro, self._loop).result(timeout)

    # ---- callbacks (run in the loop thread) --------------------------------------
    def _on_notify(self, _sender, data: bytearray):
        """bleak calls this for every notification; store it with its arrival time."""
        with self._lock:                                            # the main thread may be reading the inbox
            self._inbox.append((time.monotonic(), bytes(data)))

    def _on_disconnect(self, _client):
        """bleak calls this when the link drops (board reset, BLE OFF, out of range)."""
        self.connected = False

    # ---- connection --------------------------------------------------------------
    async def _connect(self, scan_s: float):
        """Scan for the board, connect, subscribe to the data characteristic."""
        from bleak import BleakClient, BleakScanner                 # the BLE library

        def match(dev, adv):
            """Our board: right name, or our service UUID in its advertising."""
            uuids = [u.lower() for u in (adv.service_uuids or [])]  # advertised service UUIDs
            return dev.name == DEVICE_NAME or adv.local_name == DEVICE_NAME or SERVICE_UUID in uuids

        dev = await BleakScanner.find_device_by_filter(match, timeout=scan_s)   # scan
        if dev is None:
            raise RuntimeError(f"no BLE device '{DEVICE_NAME}' found in {scan_s:.0f} s "
                               "(is the firmware 1.1+ flashed and in BLE STREAM mode?)")
        client = BleakClient(dev, disconnected_callback=self._on_disconnect)
        await client.connect(timeout=15.0)                          # establish the link
        await client.start_notify(DATA_UUID, self._on_notify)       # subscribe: the firmware starts streaming
        self._client = client
        self.address = dev.address
        self.mtu = getattr(client, "mtu_size", None)                # bytes per ATT packet
        self.connected = True

    def connect(self, scan_s: float = 10.0) -> str | None:
        """Connect if not connected. Returns None on success, else the reason as text."""
        if self.connected:
            return None
        try:
            self._run(self._connect(scan_s), timeout=scan_s + 25.0)  # scan + connect + subscribe
            self.log(f"  BLE: connected to {DEVICE_NAME} ({self.address}), MTU {self.mtu}")
            return None
        except Exception as err:                                    # not found, refused, permission denied, ...
            self.connected = False
            return f"{type(err).__name__}: {err}"

    # ---- data ----------------------------------------------------------------------
    def reset(self):
        """Forget everything received so far (call right before a capture)."""
        with self._lock:
            self._inbox.clear()

    def frames_received(self) -> int:
        """Frames received since reset() (counted from the notification headers)."""
        with self._lock:
            return sum(d[4] for _, d in self._inbox if len(d) >= HEADER_BYTES)

    def wait_for(self, expected: int, idle_s: float = 0.8, timeout: float = 10.0):
        """Wait until `expected` frames are in, or nothing new arrived for `idle_s`, or `timeout`."""
        t_end = time.monotonic() + timeout                          # hard limit
        last_n, last_change = -1, time.monotonic()                  # progress tracking
        while time.monotonic() < t_end:
            n = self.frames_received()
            if n >= expected:                                       # everything is here
                return
            if n != last_n:                                         # still arriving
                last_n, last_change = n, time.monotonic()
            elif time.monotonic() - last_change > idle_s:           # stalled: the rest is not coming
                return
            time.sleep(0.05)

    def take(self) -> dict:
        """Decode and return everything received since reset() (see decode_notifications)."""
        with self._lock:
            chunks = list(self._inbox)                              # copy under the lock
        return decode_notifications(chunks)

    def close(self):
        """Disconnect and stop the background loop (safe to call twice)."""
        try:
            if self._client is not None and self.connected:
                self._run(self._client.disconnect(), timeout=5.0)   # polite disconnect
        except Exception:
            pass
        self.connected = False
        self._loop.call_soon_threadsafe(self._loop.stop)            # end run_forever() in the thread


# ---------------------------------------------------------------------------
# Simulator stand-in (python run_suite.py --simulate)
# ---------------------------------------------------------------------------
class SimBleReceiver:
    """
    Same methods as BleReceiver, fed by simulator.SimulatedPort, which models
    a link with limited throughput (see SimulatedPort._ble_model). Lets the
    whole of Experiment K run without hardware.
    """

    def __init__(self, port, log=print):
        self.port = port                                            # the SimulatedPort
        self.log = log
        self.connected = False
        self.mtu = 185                                              # what macOS typically negotiates
        self.address = "SIMULATED"

    def connect(self, scan_s: float = 10.0) -> str | None:
        """'Connect' if the simulated board is in BLE STREAM mode."""
        if self.port.ble_mode != "STREAM":
            return "simulated board is not in BLE STREAM mode"
        self.port.ble_subscribed = True                             # firmware now streams
        self.connected = True
        return None

    def reset(self):
        self.port.ble_out.clear()                                   # forget old notifications

    def frames_received(self) -> int:
        return sum(d[4] for _, d in self.port.ble_out)

    def wait_for(self, expected: int, idle_s: float = 0.8, timeout: float = 10.0):
        return                                                      # the simulator delivers instantly

    def take(self) -> dict:
        return decode_notifications(list(self.port.ble_out))

    def close(self):
        self.port.ble_subscribed = False
        self.connected = False

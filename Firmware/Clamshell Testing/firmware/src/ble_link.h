/*
 * =============================================================================
 *  ble_link.h  —  Bluetooth Low Energy (BLE) for Experiment K
 * =============================================================================
 *
 *  WHAT IT IS FOR
 *  --------------
 *  The final bracelet will send its data over BLE, so the clamshell suite
 *  tests two things about BLE (clamshell_validation.md section 7 lists
 *  "WiFi/BLE off -> idle -> continuous TX"; todo.md Phase 7 lists the link
 *  tests):
 *    1. Does the BLE radio couple noise into the ADS1298? (like WiFi in F)
 *    2. Can BLE carry every frame, and is every lost frame detectable?
 *
 *  THE THREE MODES (PC command "BLE OFF|ADV|STREAM")
 *  ------------------------------------------------
 *    OFF     no advertising, no connection: the radio does not transmit.
 *    ADV     connectable advertising every 20 ms (the fastest the BLE spec
 *            allows): short transmit bursts on 3 channels, 50 times a second.
 *    STREAM  same advertising until the PC connects. Once the PC subscribes
 *            to the data characteristic, every frame the capture loop reads
 *            is ALSO sent over BLE (the UART stream is unchanged, so the PC
 *            can compare the two byte for byte).
 *
 *  THE NOTIFICATION FORMAT (must match host/clamshell/ble.py)
 *  ----------------------------------------------------------
 *    [0..3]   seq of the first frame, little-endian uint32 (same numbers as
 *             the UART packets, so the PC can match them)
 *    [4]      k = number of frames in this notification (1..9)
 *    [5..]    k x 27 raw ADS1298 frame bytes, untouched; frame i has seq+i
 *  Frames in one notification always have consecutive seq numbers. A gap
 *  between notifications = frames that never arrived.
 *
 *  WHERE THE WORK HAPPENS
 *  ----------------------
 *    capture loop (core 1) --blePush()--> ring buffer --BLE task (core 0)--> radio
 *  blePush() never waits: if the ring is full the frame is counted as
 *  dropped and the capture goes on. The radio can therefore never cause a
 *  missed conversion (todo.md: "Ensure the radio task can never block SPI
 *  acquisition").
 *
 *  NOTE: once BLE has been switched on it stays initialised until the next
 *  reboot ("OFF" only stops advertising and disconnects). The radio is then
 *  idle, but the ESP32's WiFi/BLE coexistence logic is active. That is why
 *  Experiment K runs after the WiFi experiments.
 * =============================================================================
 */
#pragma once
#include <Arduino.h>

void        bleSetMode(const char *mode);                  // "OFF", "ADV" or "STREAM" (anything else = OFF)
const char *bleModeName();                                 // current mode as text, e.g. "STREAM"
bool        bleStreaming();                                // true = STREAM mode AND a PC has subscribed
void        bleCaptureBegin();                             // reset the per-capture counters (start of CAP)
void        blePush(uint32_t seq, const uint8_t *frame);   // queue one 27-byte frame; never blocks
void        bleStatus(char *out, size_t len);              // "mode=... connected=... queued=..." for BLESTAT

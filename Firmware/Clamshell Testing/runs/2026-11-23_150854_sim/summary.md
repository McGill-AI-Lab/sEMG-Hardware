# ADS1298 clamshell validation — summary

Run: 2026-11-23_150854_sim · simulator (faulty, 20× speed) · 42 captures

| Exp | Experiment | Verdict | Headline |
|---|---|---|---|
| P | Prerequisites & data integrity | ✕ FAIL | 0/42 captures trustworthy |
| A | Shorted-input noise floor | ✕ FAIL | 500 SPS: median 1.61 µVrms; 2000 SPS: median 1.93 µVrms; 4000 SPS: median 2.3 µVrms |
| H | Supply measurement (MVDD) | ✓ PASS | WiFi off: (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 44.8 µVrms |
| K | Bluetooth (BLE) radio and link | ✕ FAIL | BLE delivered 100.0 % at 500, 100.0 % at 2000, 75.5 % at 4000 SPS |

## P · Prerequisites & data integrity — FAIL

Prove the data path is trustworthy before measuring noise: device ID, register readback, exact frame and DRDY counts, valid status words, no interleaved zeros, correct sample rate.

- **PASS** ID register = 0x92 (expected 0x92)
- **FAIL** 500 SPS · all 8 · test signal: register readback mismatch: CH8SET: wrote 0x05, read 0x0D
- **FAIL** 500 SPS · all 8 · test signal: 756 frames with an invalid status word (misaligned / zero frames)
- **FAIL** 2000 SPS · all 8 · test signal: register readback mismatch: CH8SET: wrote 0x05, read 0x0D
- **FAIL** 2000 SPS · all 8 · test signal: 3021 frames with an invalid status word (misaligned / zero frames)
- **FAIL** 4000 SPS · all 8 · test signal: register readback mismatch: CH8SET: wrote 0x05, read 0x0D
- **FAIL** 4000 SPS · all 8 · test signal: 37 conversions missed on the ESP32 (the capture loop was late)
- **FAIL** 4000 SPS · all 8 · test signal: 5941 frames with an invalid status word (misaligned / zero frames)
- **FAIL** power cycle 1 · 500 SPS: register readback mismatch: CH8SET: wrote 0x05, read 0x0D
- **FAIL** power cycle 1 · 500 SPS: 507 frames with an invalid status word (misaligned / zero frames)
- **FAIL** 42 of 42 captures in this run failed integrity checks.

## A · Shorted-input noise floor — FAIL

Measure the intrinsic noise of the ADS1298 as mounted on your board, with the inputs shorted inside the chip. Every other experiment is compared against this baseline.

- **FAIL** 500 SPS: median 1.61 µVrms, 2.85× expected (worst 4.07×); noisiest CH5 at 2.3 µVrms
- **FAIL** 2000 SPS: median 1.93 µVrms, 1.70× expected (worst 3.53×); noisiest CH5 at 4 µVrms
- **FAIL** 4000 SPS: median 2.3 µVrms, 1.44× expected (worst 3.41×); noisiest CH5 at 5.47 µVrms

## H · Supply measurement (MVDD) — PASS

Measure the ADS1298's own supply rails and their ripple using the chip itself.

- **PASS** WiFi off: (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 44.8 µVrms
- **PASS** WiFi scanning (TX): (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 44.5 µVrms

## K · Bluetooth (BLE) radio and link — FAIL

Two questions about the radio the bracelet will use. 1: does BLE activity add noise to the ADS1298? 2: can BLE deliver every frame, and is every lost frame detectable?

- **FAIL** 4000 SPS, BLE advertising (20 ms): noise +0.3 %, pp/rms 7.5, new lines 102 Hz, 47 conversions missed
- **FAIL** 4000 SPS, BLE streaming to the PC: noise +0.8 %, pp/rms 7.3, new lines 102 Hz, 47 conversions missed
- **PASS** BLE at 500 SPS: all 1500 frames arrived over BLE, identical to USB
- **PASS** BLE at 2000 SPS: all 6000 frames arrived over BLE, identical to USB
- **WARN** BLE at 4000 SPS: 9063/12000 frames arrived (75.5 %): every missing frame was counted on the ESP32 (queue full or send failed), so the loss is detectable
- **INFO** Measured BLE capacity ≈ 83.2 kB/s on this PC ≈ 2988 raw 8-channel frames/s. Highest rate delivered completely: 2000 SPS. todo.md asks for twice the sustained payload rate.

## Results log (clamshell_validation.md §13)

| Exp | Condition | Gain | Mode/Rate | Ch | Offset (µV) | Noise (µVrms) | Noise (µVpp) | pp/rms | Notes |
|---|---|---|---|---|---|---|---|---|---|
| A | shorted, each | 6 | HR 500 | 1 | 0.8444 | 1.604 | 7.105 | 4.43 | FAIL |
| A | shorted, each | 6 | HR 500 | 2 | 26.72 | 1.632 | 7.868 | 4.82 | FAIL |
| A | shorted, each | 6 | HR 500 | 3 | -21.22 | 1.603 | 7.296 | 4.552 | FAIL |
| A | shorted, each | 6 | HR 500 | 4 | 26.93 | 1.579 | 7.486 | 4.742 | FAIL |
| A | shorted, each | 6 | HR 500 | 5 | -11.32 | 2.303 | 13.64 | 5.923 | FAIL |
| A | shorted, each | 6 | HR 500 | 6 | -4.446 | 1.57 | 7.343 | 4.677 | FAIL |
| A | shorted, each | 6 | HR 500 | 7 | 19.5 | 1.61 | 7.343 | 4.562 | FAIL |
| A | shorted, each | 6 | HR 500 | 8 | -5.413 | 1.552 | 7.248 | 4.671 | FAIL |
| A | shorted, all | 6 | HR 500 | 1 | 0.7268 | 1.601 | 7.343 | 4.586 | FAIL |
| A | shorted, all | 6 | HR 500 | 2 | 26.61 | 1.641 | 7.248 | 4.417 | FAIL |
| A | shorted, all | 6 | HR 500 | 3 | -21.18 | 1.614 | 7.534 | 4.669 | FAIL |
| A | shorted, all | 6 | HR 500 | 4 | 26.93 | 1.624 | 6.819 | 4.198 | FAIL |
| A | shorted, all | 6 | HR 500 | 5 | -11.48 | 2.262 | 13.16 | 5.819 | FAIL |
| A | shorted, all | 6 | HR 500 | 6 | -4.286 | 1.644 | 8.392 | 5.104 | FAIL |
| A | shorted, all | 6 | HR 500 | 7 | 19.48 | 1.615 | 7.057 | 4.369 | FAIL |
| A | shorted, all | 6 | HR 500 | 8 | -5.537 | 1.614 | 7.01 | 4.344 | FAIL |
| A | shorted, each | 6 | HR 2000 | 1 | 0.6679 | 1.89 | 11.06 | 5.854 | FAIL |
| A | shorted, each | 6 | HR 2000 | 2 | 26.54 | 1.935 | 12.11 | 6.261 | FAIL |
| A | shorted, each | 6 | HR 2000 | 3 | -21.09 | 1.974 | 12.16 | 6.16 | FAIL |
| A | shorted, each | 6 | HR 2000 | 4 | 27.01 | 1.926 | 11.25 | 5.842 | FAIL |
| A | shorted, each | 6 | HR 2000 | 5 | -11.56 | 3.999 | 26.61 | 6.654 | FAIL |
| A | shorted, each | 6 | HR 2000 | 6 | -4.182 | 1.926 | 11.3 | 5.869 | FAIL |
| A | shorted, each | 6 | HR 2000 | 7 | 19.38 | 1.898 | 11.49 | 6.055 | FAIL |
| A | shorted, each | 6 | HR 2000 | 8 | -5.379 | 1.913 | 12.45 | 6.507 | FAIL |
| A | shorted, all | 6 | HR 2000 | 1 | 0.7574 | 1.919 | 11.16 | 5.815 | FAIL |
| A | shorted, all | 6 | HR 2000 | 2 | 26.26 | 1.926 | 10.87 | 5.645 | FAIL |
| A | shorted, all | 6 | HR 2000 | 3 | -21.03 | 1.91 | 11.06 | 5.791 | FAIL |
| A | shorted, all | 6 | HR 2000 | 4 | 26.99 | 1.965 | 11.59 | 5.897 | FAIL |
| A | shorted, all | 6 | HR 2000 | 5 | -11.65 | 3.923 | 28.66 | 7.305 | FAIL |
| A | shorted, all | 6 | HR 2000 | 6 | -4.389 | 1.944 | 12.78 | 6.573 | FAIL |
| A | shorted, all | 6 | HR 2000 | 7 | 19.38 | 1.958 | 11.83 | 6.039 | FAIL |
| A | shorted, all | 6 | HR 2000 | 8 | -5.537 | 1.91 | 11.63 | 6.091 | FAIL |
| A | shorted, each | 6 | HR 4000 | 1 | 0.7651 | 2.27 | 19.07 | 8.403 | FAIL |
| A | shorted, each | 6 | HR 4000 | 2 | 26.42 | 2.304 | 15.59 | 6.767 | FAIL |
| A | shorted, each | 6 | HR 4000 | 3 | -20.92 | 2.265 | 15.54 | 6.864 | FAIL |
| A | shorted, each | 6 | HR 4000 | 4 | 27 | 2.287 | 14.45 | 6.318 | FAIL |
| A | shorted, each | 6 | HR 4000 | 5 | -11.53 | 5.469 | 41.91 | 7.665 | FAIL |
| A | shorted, each | 6 | HR 4000 | 6 | -4.218 | 2.302 | 16.93 | 7.353 | FAIL |
| A | shorted, each | 6 | HR 4000 | 7 | 19.28 | 2.291 | 14.35 | 6.266 | FAIL |
| A | shorted, each | 6 | HR 4000 | 8 | -5.564 | 2.278 | 15.12 | 6.636 | FAIL |
| A | shorted, all | 6 | HR 4000 | 1 | 0.9408 | 2.3 | 15.93 | 6.923 | FAIL |
| A | shorted, all | 6 | HR 4000 | 2 | 26.34 | 2.313 | 14.59 | 6.31 | FAIL |
| A | shorted, all | 6 | HR 4000 | 3 | -20.95 | 2.309 | 15.12 | 6.545 | FAIL |
| A | shorted, all | 6 | HR 4000 | 4 | 27.05 | 2.323 | 16.12 | 6.938 | FAIL |
| A | shorted, all | 6 | HR 4000 | 5 | -11.53 | 5.364 | 39.29 | 7.325 | FAIL |
| A | shorted, all | 6 | HR 4000 | 6 | -4.074 | 2.34 | 15.93 | 6.805 | FAIL |
| A | shorted, all | 6 | HR 4000 | 7 | 19.34 | 2.277 | 15.64 | 6.87 | FAIL |
| A | shorted, all | 6 | HR 4000 | 8 | -5.574 | 2.307 | 14.5 | 6.285 | FAIL |
| H | MVDD WiFi off | 1 | HR 500 | 1 | 1.647e+06 | 45.49 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 2 | 1.647e+06 | 44.77 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 3 | 8.25e+05 | 44.72 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi off | 1 | HR 500 | 4 | 8.25e+05 | 44.74 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi off | 1 | HR 500 | 5 | 1.647e+06 | 45.68 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 6 | 1.647e+06 | 44.36 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 7 | 1.647e+06 | 44.08 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 8 | 1.647e+06 | 46.4 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 1 | 1.647e+06 | 44.37 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 2 | 1.647e+06 | 44.12 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 3 | 8.25e+05 | 46.38 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 4 | 8.25e+05 | 44.24 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 5 | 1.647e+06 | 43.77 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 6 | 1.647e+06 | 45.68 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 7 | 1.647e+06 | 44.74 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 8 | 1.647e+06 | 46.47 |  |  | (AVDD+AVSS)/2 -0.20 % |
| K | BLE off (baseline) | 6 | HR 500 | 1 | 0.6595 | 1.619 | 7.486 | 4.624 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 2 | 26.08 | 1.586 | 7.439 | 4.689 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 3 | -20.92 | 1.545 | 6.866 | 4.445 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 4 | 26.96 | 1.592 | 7.534 | 4.733 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 5 | -11.8 | 2.298 | 13.83 | 6.016 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 6 | -4.282 | 1.59 | 7.01 | 4.409 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 7 | 19.21 | 1.594 | 7.439 | 4.666 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 8 | -5.761 | 1.578 | 7.534 | 4.774 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 1 | 0.7068 | 1.623 | 7.105 | 4.378 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 2 | 26.17 | 1.599 | 7.296 | 4.563 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 3 | -20.76 | 1.61 | 7.01 | 4.354 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 4 | 27.03 | 1.619 | 7.2 | 4.446 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 5 | -11.65 | 2.472 | 14.64 | 5.921 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 6 | -4.095 | 1.622 | 7.2 | 4.44 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 7 | 19.25 | 1.652 | 7.439 | 4.503 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 8 | -5.528 | 1.609 | 7.772 | 4.831 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 1 | 0.8457 | 1.653 | 7.868 | 4.759 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 2 | 26.18 | 1.625 | 7.677 | 4.725 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 3 | -20.78 | 1.642 | 7.582 | 4.618 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 4 | 26.91 | 1.639 | 8.106 | 4.946 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 5 | -11.46 | 2.496 | 14.54 | 5.827 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 6 | -3.954 | 1.633 | 7.82 | 4.788 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 7 | 19.31 | 1.649 | 6.866 | 4.164 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 8 | -5.57 | 1.669 | 7.343 | 4.4 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 1 | 0.963 | 1.905 | 10.97 | 5.756 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 2 | 26.22 | 1.932 | 12.11 | 6.268 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 3 | -20.94 | 1.92 | 11.73 | 6.109 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 4 | 27.07 | 1.993 | 12.49 | 6.27 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 5 | -11.35 | 3.982 | 27.7 | 6.957 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 6 | -4.159 | 1.909 | 12.11 | 6.345 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 7 | 19.43 | 1.939 | 12.06 | 6.222 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 8 | -5.619 | 1.96 | 11.54 | 5.889 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 1 | 0.8001 | 1.96 | 10.92 | 5.571 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 2 | 26.19 | 1.917 | 11.68 | 6.095 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 3 | -20.84 | 1.957 | 11.35 | 5.8 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 4 | 26.98 | 1.979 | 12.21 | 6.168 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 5 | -11.7 | 3.92 | 27.94 | 7.128 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 6 | -3.887 | 1.977 | 11.87 | 6.005 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 7 | 19.39 | 1.938 | 11.87 | 6.125 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 8 | -5.471 | 1.943 | 11.68 | 6.013 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 1 | 0.754 | 1.925 | 11.21 | 5.822 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 2 | 26.2 | 1.958 | 11.68 | 5.966 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 3 | -20.97 | 1.905 | 11.21 | 5.881 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 4 | 26.88 | 1.947 | 11.73 | 6.025 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 5 | -11.55 | 3.952 | 27.8 | 7.034 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 6 | -4.024 | 1.934 | 11.97 | 6.189 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 7 | 19.41 | 1.887 | 10.82 | 5.735 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 8 | -5.484 | 1.941 | 12.16 | 6.266 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 1 | 0.8167 | 2.276 | 14.88 | 6.536 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 2 | 26.21 | 2.306 | 16.12 | 6.99 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 3 | -20.92 | 2.297 | 15.5 | 6.748 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 4 | 27.04 | 2.237 | 15.26 | 6.82 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 5 | -11.66 | 5.441 | 41.91 | 7.703 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 6 | -4.187 | 2.257 | 14.97 | 6.634 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 7 | 19.25 | 2.269 | 15.54 | 6.85 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 8 | -5.519 | 2.278 | 15.83 | 6.951 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 1 | 0.8183 | 2.274 | 15.64 | 6.877 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 2 | 26.14 | 2.278 | 16.78 | 7.369 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 3 | -20.98 | 2.279 | 16.21 | 7.113 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 4 | 26.91 | 2.291 | 15.45 | 6.745 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 5 | -11.73 | 5.466 | 40.96 | 7.494 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 6 | -3.984 | 2.287 | 15.54 | 6.797 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 7 | 19.33 | 2.303 | 16.55 | 7.185 | FAIL |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 8 | -5.578 | 2.249 | 15.16 | 6.743 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 1 | 0.8625 | 2.321 | 15.83 | 6.821 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 2 | 26.16 | 2.291 | 15.64 | 6.828 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 3 | -20.85 | 2.288 | 16.02 | 7.004 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 4 | 26.91 | 2.252 | 14.54 | 6.458 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 5 | -11.59 | 5.522 | 40.39 | 7.314 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 6 | -4.068 | 2.287 | 15.97 | 6.986 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 7 | 19.23 | 2.273 | 15.93 | 7.006 | FAIL |
| K | BLE streaming to the PC | 6 | HR 4000 | 8 | -5.446 | 2.292 | 14.83 | 6.47 | FAIL |

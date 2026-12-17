# ADS1298 clamshell validation — summary

Run: 2026-11-23_150709_sim · simulator (clean, 20× speed) · 121 captures

| Exp | Experiment | Verdict | Headline |
|---|---|---|---|
| P | Prerequisites & data integrity | ✓ PASS | 121/121 captures trustworthy |
| A | Shorted-input noise floor | ✓ PASS | 500 SPS: median 0.638 µVrms; 2000 SPS: median 1.25 µVrms; 4000 SPS: median 1.75 µVrms |
| B | Noise spectrum (PSD) | ✓ PASS | floor ≈ 38 nV/√Hz, 0 spectra with lines |
| C | Gain sweep (PGA vs ADC noise) | ✓ PASS | 500 SPS: e_PGA ≈ 0.584 µVrms, e_ADC ≈ 1.6 µVrms; suggested gain G4 |
| D | Data-rate sweep | ✓ PASS | RMS grows with rate^0.49 (white noise = 0.50). |
| E | Multichannel correlation | ✓ PASS | 500 SPS: max |r| = 0.079, channel-average ratio 1.04 (1 = independent, 2.83 = fully shared) |
| F | Aggressor toggling (ESP32, USB, SPI) | ! WARN | 1 of 19 variants affect the noise |
| G | Internal test signal | ✓ PASS | median amplitude 2.0000 mV vs 2.000 mV expected (+0.0 %) |
| H | Supply measurement (MVDD) | ✓ PASS | WiFi off: (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 45.5 µVrms |
| I | Temperature & long-term drift | ✓ PASS | temperature 29.94 → 29.95 °C over 19 s (range 29.94–29.95 °C) |
| K | Bluetooth (BLE) radio and link | ! WARN | BLE delivered 100.0 % at 500, 100.0 % at 2000, 75.1 % at 4000 SPS |

## P · Prerequisites & data integrity — PASS

Prove the data path is trustworthy before measuring noise: device ID, register readback, exact frame and DRDY counts, valid status words, no interleaved zeros, correct sample rate.

- **PASS** ID register = 0x92 (expected 0x92)
- **PASS** All 121 captures passed the integrity checks.

## A · Shorted-input noise floor — PASS

Measure the intrinsic noise of the ADS1298 as mounted on your board, with the inputs shorted inside the chip. Every other experiment is compared against this baseline.

- **PASS** 500 SPS: median 0.638 µVrms, 1.13× expected (worst 1.18×)
- **PASS** 2000 SPS: median 1.25 µVrms, 1.10× expected (worst 1.12×)
- **PASS** 4000 SPS: median 1.75 µVrms, 1.09× expected (worst 1.11×)

## B · Noise spectrum (PSD) — PASS

Find what KIND of noise is present: flat white floor, 1/f rise, mains lines, USB or ESP32 lines.

- **PASS** No spectral lines above the threshold: the floor is clean.

## C · Gain sweep (PGA vs ADC noise) — PASS

Find which block dominates the noise. Input-referred noise should fall with gain and flatten out: the flat level is the PGA noise, the low-gain rise is ADC noise divided by the gain.

- **INFO** 500 SPS: e_PGA ≈ 0.584 µVrms, e_ADC ≈ 1.6 µVrms; suggested gain G4
- **INFO** 2000 SPS: e_PGA ≈ 1.12 µVrms, e_ADC ≈ 3.18 µVrms; suggested gain G4
- **INFO** 4000 SPS: e_PGA ≈ 1.58 µVrms, e_ADC ≈ 4.47 µVrms; suggested gain G4

## D · Data-rate sweep — PASS

Check that the noise behaves as white noise (RMS grows as √bandwidth, ×√2 per doubling) and separate real in-band lines (fixed frequency) from aliases (move when the rate changes).

- **PASS** RMS grows with rate^0.49 (white noise = 0.50).

## E · Multichannel correlation — PASS

Separate noise that belongs to each channel from noise that all channels share (reference, supply, ground). Shared noise looks like a real synchronous signal and is the most dangerous kind for sEMG.

- **PASS** 500 SPS: max |r| = 0.079, channel-average ratio 1.04 (1 = independent, 2.83 = fully shared)
- **PASS** 2000 SPS: max |r| = 0.044, channel-average ratio 1.05 (1 = independent, 2.83 = fully shared)
- **PASS** 4000 SPS: max |r| = 0.027, channel-average ratio 1.02 (1 = independent, 2.83 = fully shared)

## F · Aggressor toggling (ESP32, USB, SPI) — WARN

Find which system activity couples into the ADC by changing one thing at a time against a baseline.

- **WARN** 500 SPS, WiFi scanning (continuous TX): noise +6.0 %, pp/rms 15

## G · Internal test signal — PASS

Check gain, scaling, offset, timing and reference noise with the chip's own square wave. Also tests the known 'amplitude ≈ 1/6 of expected' problem with a gain cross-check.

- **PASS** median amplitude 2.0000 mV vs 2.000 mV expected (+0.0 %)
- **PASS** Gain cross-check: amplitude spread across gains 1.000× (1.00 ideal); log-log slope vs gain -0.00
- **PASS** Noise on DC test levels is close to the shorted noise: reference noise negligible.

## H · Supply measurement (MVDD) — PASS

Measure the ADS1298's own supply rails and their ripple using the chip itself.

- **PASS** WiFi off: (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 45.5 µVrms
- **PASS** WiFi scanning (TX): (AVDD+AVSS)/2 = 1.647 V, DVDD/4 = 0.825 V, CH7/CH8 = 1.647 V, ripple ≈ 44.6 µVrms

## I · Temperature & long-term drift — PASS

See how offset and noise change during warm-up and over minutes; find the longest useful averaging time.

- **PASS** temperature 29.94 → 29.95 °C over 19 s (range 29.94–29.95 °C)
- **INFO** longest useful averaging time ≈ 4.98 s (median over channels)

## K · Bluetooth (BLE) radio and link — WARN

Two questions about the radio the bracelet will use. 1: does BLE activity add noise to the ADS1298? 2: can BLE deliver every frame, and is every lost frame detectable?

- **PASS** The Bluetooth radio did not change the noise beyond the thresholds.
- **PASS** BLE at 500 SPS: all 1500 frames arrived over BLE, identical to USB
- **PASS** BLE at 2000 SPS: all 6000 frames arrived over BLE, identical to USB
- **WARN** BLE at 4000 SPS: 9015/12000 frames arrived (75.1 %): every missing frame was counted on the ESP32 (queue full or send failed), so the loss is detectable
- **INFO** Measured BLE capacity ≈ 83.1 kB/s on this PC ≈ 2986 raw 8-channel frames/s. Highest rate delivered completely: 2000 SPS. todo.md asks for twice the sustained payload rate.

## Results log (clamshell_validation.md §13)

| Exp | Condition | Gain | Mode/Rate | Ch | Offset (µV) | Noise (µVrms) | Noise (µVpp) | pp/rms | Notes |
|---|---|---|---|---|---|---|---|---|---|
| A | shorted, each | 6 | HR 500 | 1 | 0.7033 | 0.641 | 4.625 | 7.216 | PASS |
| A | shorted, each | 6 | HR 500 | 2 | 26.75 | 0.6341 | 3.815 | 6.016 | PASS |
| A | shorted, each | 6 | HR 500 | 3 | -21.23 | 0.615 | 4.101 | 6.668 | PASS |
| A | shorted, each | 6 | HR 500 | 4 | 26.92 | 0.6531 | 4.578 | 7.009 | PASS |
| A | shorted, each | 6 | HR 500 | 5 | -11.37 | 0.6366 | 4.578 | 7.191 | PASS |
| A | shorted, each | 6 | HR 500 | 6 | -4.461 | 0.6415 | 4.768 | 7.433 | PASS |
| A | shorted, each | 6 | HR 500 | 7 | 19.42 | 0.6293 | 4.005 | 6.365 | PASS |
| A | shorted, each | 6 | HR 500 | 8 | -5.448 | 0.6471 | 4.721 | 7.295 | PASS |
| A | shorted, all | 6 | HR 500 | 1 | 0.7032 | 0.6293 | 4.244 | 6.744 | PASS |
| A | shorted, all | 6 | HR 500 | 2 | 26.63 | 0.6409 | 4.339 | 6.771 | PASS |
| A | shorted, all | 6 | HR 500 | 3 | -21.08 | 0.6314 | 3.862 | 6.117 | PASS |
| A | shorted, all | 6 | HR 500 | 4 | 26.76 | 0.6675 | 4.387 | 6.572 | PASS |
| A | shorted, all | 6 | HR 500 | 5 | -11.49 | 0.615 | 4.244 | 6.901 | PASS |
| A | shorted, all | 6 | HR 500 | 6 | -4.433 | 0.6398 | 4.482 | 7.005 | PASS |
| A | shorted, all | 6 | HR 500 | 7 | 19.41 | 0.6526 | 4.005 | 6.137 | PASS |
| A | shorted, all | 6 | HR 500 | 8 | -5.409 | 0.6279 | 4.339 | 6.911 | PASS |
| A | shorted, each | 6 | HR 2000 | 1 | 0.8347 | 1.225 | 9.727 | 7.944 | PASS |
| A | shorted, each | 6 | HR 2000 | 2 | 26.57 | 1.242 | 9.489 | 7.637 | PASS |
| A | shorted, each | 6 | HR 2000 | 3 | -21.06 | 1.239 | 8.726 | 7.042 | PASS |
| A | shorted, each | 6 | HR 2000 | 4 | 26.98 | 1.262 | 9.06 | 7.177 | PASS |
| A | shorted, each | 6 | HR 2000 | 5 | -11.47 | 1.255 | 9.155 | 7.298 | PASS |
| A | shorted, each | 6 | HR 2000 | 6 | -4.327 | 1.249 | 9.203 | 7.368 | PASS |
| A | shorted, each | 6 | HR 2000 | 7 | 19.47 | 1.265 | 10.11 | 7.991 | PASS |
| A | shorted, each | 6 | HR 2000 | 8 | -5.449 | 1.226 | 8.583 | 7.001 | PASS |
| A | shorted, all | 6 | HR 2000 | 1 | 0.8397 | 1.267 | 9.441 | 7.45 | PASS |
| A | shorted, all | 6 | HR 2000 | 2 | 26.51 | 1.24 | 9.155 | 7.382 | PASS |
| A | shorted, all | 6 | HR 2000 | 3 | -20.97 | 1.254 | 9.966 | 7.948 | PASS |
| A | shorted, all | 6 | HR 2000 | 4 | 27.03 | 1.256 | 8.678 | 6.911 | PASS |
| A | shorted, all | 6 | HR 2000 | 5 | -11.59 | 1.25 | 8.869 | 7.098 | PASS |
| A | shorted, all | 6 | HR 2000 | 6 | -4.156 | 1.239 | 8.774 | 7.084 | PASS |
| A | shorted, all | 6 | HR 2000 | 7 | 19.3 | 1.262 | 9.394 | 7.443 | PASS |
| A | shorted, all | 6 | HR 2000 | 8 | -5.41 | 1.229 | 9.966 | 8.108 | PASS |
| A | shorted, each | 6 | HR 4000 | 1 | 0.7322 | 1.748 | 13.11 | 7.502 | PASS |
| A | shorted, each | 6 | HR 4000 | 2 | 26.31 | 1.746 | 14.5 | 8.302 | PASS |
| A | shorted, each | 6 | HR 4000 | 3 | -20.98 | 1.743 | 13.59 | 7.796 | PASS |
| A | shorted, each | 6 | HR 4000 | 4 | 26.98 | 1.751 | 13.78 | 7.87 | PASS |
| A | shorted, each | 6 | HR 4000 | 5 | -11.49 | 1.717 | 13.07 | 7.608 | PASS |
| A | shorted, each | 6 | HR 4000 | 6 | -4.024 | 1.721 | 12.68 | 7.369 | PASS |
| A | shorted, each | 6 | HR 4000 | 7 | 19.31 | 1.757 | 14.16 | 8.059 | PASS |
| A | shorted, each | 6 | HR 4000 | 8 | -5.515 | 1.773 | 14.31 | 8.07 | PASS |
| A | shorted, all | 6 | HR 4000 | 1 | 0.8048 | 1.744 | 13.3 | 7.629 | PASS |
| A | shorted, all | 6 | HR 4000 | 2 | 26.24 | 1.765 | 12.92 | 7.323 | PASS |
| A | shorted, all | 6 | HR 4000 | 3 | -20.92 | 1.748 | 13.4 | 7.667 | PASS |
| A | shorted, all | 6 | HR 4000 | 4 | 26.92 | 1.733 | 13.11 | 7.566 | PASS |
| A | shorted, all | 6 | HR 4000 | 5 | -11.59 | 1.748 | 13.3 | 7.609 | PASS |
| A | shorted, all | 6 | HR 4000 | 6 | -4.112 | 1.758 | 13.49 | 7.675 | PASS |
| A | shorted, all | 6 | HR 4000 | 7 | 19.36 | 1.754 | 12.78 | 7.286 | PASS |
| A | shorted, all | 6 | HR 4000 | 8 | -5.487 | 1.731 | 14.07 | 8.125 | PASS |
| C | shorted, gain sweep | 1 | HR 500 | 1 |  | 1.714 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 1 |  | 1.008 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 1 |  | 0.7929 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 1 |  | 0.6823 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 1 |  | 0.6405 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 1 |  | 0.6143 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 1 |  | 0.6117 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 2 |  | 1.663 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 2 |  | 0.9995 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 2 |  | 0.767 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 2 |  | 0.6892 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 2 |  | 0.6563 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 2 |  | 0.6003 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 2 |  | 0.601 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 3 |  | 1.71 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 3 |  | 0.9953 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 3 |  | 0.8148 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 3 |  | 0.6972 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 3 |  | 0.6383 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 3 |  | 0.6013 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 3 |  | 0.6029 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 4 |  | 1.676 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 4 |  | 0.9793 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 4 |  | 0.7857 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 4 |  | 0.7164 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 4 |  | 0.6322 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 4 |  | 0.6371 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 4 |  | 0.603 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 5 |  | 1.713 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 5 |  | 1.002 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 5 |  | 0.7927 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 5 |  | 0.6997 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 5 |  | 0.6528 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 5 |  | 0.6218 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 5 |  | 0.5914 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 6 |  | 1.7 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 6 |  | 1.002 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 6 |  | 0.7667 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 6 |  | 0.7238 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 6 |  | 0.6214 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 6 |  | 0.6055 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 6 |  | 0.5949 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 7 |  | 1.717 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 7 |  | 1.003 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 7 |  | 0.771 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 7 |  | 0.7033 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 7 |  | 0.6553 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 7 |  | 0.6081 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 7 |  | 0.5912 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 8 |  | 1.648 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 8 |  | 1.006 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 8 |  | 0.7869 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 8 |  | 0.6931 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 8 |  | 0.6431 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 8 |  | 0.6171 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 8 |  | 0.6201 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 1 |  | 3.381 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 1 |  | 1.929 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 1 |  | 1.506 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 1 |  | 1.366 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 1 |  | 1.248 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 1 |  | 1.179 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 1 |  | 1.165 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 2 |  | 3.392 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 2 |  | 1.912 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 2 |  | 1.516 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 2 |  | 1.357 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 2 |  | 1.239 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 2 |  | 1.194 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 2 |  | 1.154 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 3 |  | 3.39 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 3 |  | 1.948 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 3 |  | 1.559 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 3 |  | 1.384 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 3 |  | 1.263 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 3 |  | 1.186 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 3 |  | 1.158 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 4 |  | 3.333 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 4 |  | 1.925 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 4 |  | 1.539 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 4 |  | 1.39 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 4 |  | 1.252 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 4 |  | 1.187 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 4 |  | 1.156 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 5 |  | 3.375 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 5 |  | 1.92 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 5 |  | 1.542 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 5 |  | 1.365 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 5 |  | 1.268 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 5 |  | 1.211 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 5 |  | 1.156 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 6 |  | 3.346 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 6 |  | 1.945 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 6 |  | 1.534 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 6 |  | 1.396 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 6 |  | 1.229 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 6 |  | 1.193 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 6 |  | 1.146 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 7 |  | 3.374 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 7 |  | 1.943 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 7 |  | 1.536 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 7 |  | 1.392 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 7 |  | 1.237 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 7 |  | 1.169 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 7 |  | 1.159 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 8 |  | 3.376 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 8 |  | 1.935 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 8 |  | 1.552 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 8 |  | 1.392 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 8 |  | 1.238 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 8 |  | 1.194 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 8 |  | 1.155 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 1 |  | 4.726 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 1 |  | 2.728 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 1 |  | 2.163 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 1 |  | 1.94 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 1 |  | 1.737 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 1 |  | 1.671 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 1 |  | 1.636 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 2 |  | 4.745 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 2 |  | 2.732 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 2 |  | 2.174 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 2 |  | 1.932 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 2 |  | 1.76 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 2 |  | 1.673 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 2 |  | 1.643 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 3 |  | 4.739 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 3 |  | 2.763 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 3 |  | 2.182 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 3 |  | 1.948 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 3 |  | 1.738 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 3 |  | 1.677 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 3 |  | 1.603 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 4 |  | 4.813 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 4 |  | 2.708 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 4 |  | 2.178 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 4 |  | 1.923 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 4 |  | 1.751 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 4 |  | 1.665 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 4 |  | 1.615 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 5 |  | 4.747 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 5 |  | 2.748 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 5 |  | 2.188 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 5 |  | 1.94 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 5 |  | 1.741 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 5 |  | 1.673 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 5 |  | 1.607 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 6 |  | 4.764 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 6 |  | 2.735 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 6 |  | 2.178 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 6 |  | 1.933 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 6 |  | 1.758 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 6 |  | 1.681 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 6 |  | 1.618 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 7 |  | 4.771 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 7 |  | 2.765 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 7 |  | 2.186 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 7 |  | 1.955 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 7 |  | 1.753 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 7 |  | 1.665 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 7 |  | 1.623 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 8 |  | 4.715 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 8 |  | 2.737 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 8 |  | 2.183 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 8 |  | 1.948 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 8 |  | 1.753 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 8 |  | 1.694 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 8 |  | 1.624 |  |  |  |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 1 | 0.6972 | 0.6757 | 4.959 | 7.34 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 2 | 25.99 | 0.6396 | 3.958 | 6.188 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 3 | -20.79 | 0.677 | 4.721 | 6.973 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 4 | 27 | 0.6372 | 4.005 | 6.286 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 5 | -11.65 | 0.6501 | 4.244 | 6.528 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 6 | -3.963 | 0.6364 | 4.625 | 7.268 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 7 | 19.28 | 0.6228 | 4.053 | 6.508 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 8 | -5.492 | 0.6332 | 3.767 | 5.949 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 1 | 0.8547 | 0.6646 | 4.816 | 7.247 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 2 | 26.11 | 0.6529 | 4.148 | 6.354 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 3 | -20.81 | 0.6527 | 4.292 | 6.575 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 4 | 26.96 | 0.6346 | 4.339 | 6.838 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 5 | -11.56 | 0.65 | 4.435 | 6.823 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 6 | -3.976 | 0.6476 | 4.005 | 6.185 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 7 | 19.3 | 0.6464 | 4.101 | 6.344 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 8 | -5.596 | 0.6334 | 4.244 | 6.7 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 1 | 0.8358 | 0.684 | 4.864 | 7.11 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 2 | 25.99 | 0.683 | 4.339 | 6.353 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 3 | -20.78 | 0.6765 | 4.768 | 7.048 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 4 | 26.99 | 0.6645 | 4.578 | 6.889 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 5 | -11.61 | 0.6517 | 4.387 | 6.731 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 6 | -3.987 | 0.6615 | 4.292 | 6.487 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 7 | 19.13 | 0.6813 | 4.673 | 6.859 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 8 | -5.484 | 0.6886 | 4.578 | 6.648 | PASS |
| F | CPU busy | 6 | HR 500 | 1 | 0.7573 | 0.6367 | 4.435 | 6.965 | PASS |
| F | CPU busy | 6 | HR 500 | 2 | 26.13 | 0.6509 | 4.53 | 6.96 | PASS |
| F | CPU busy | 6 | HR 500 | 3 | -20.82 | 0.6637 | 4.339 | 6.538 | PASS |
| F | CPU busy | 6 | HR 500 | 4 | 26.97 | 0.6584 | 4.53 | 6.88 | PASS |
| F | CPU busy | 6 | HR 500 | 5 | -11.59 | 0.6424 | 4.196 | 6.532 | PASS |
| F | CPU busy | 6 | HR 500 | 6 | -3.884 | 0.6384 | 3.767 | 5.901 | PASS |
| F | CPU busy | 6 | HR 500 | 7 | 19.29 | 0.6165 | 4.816 | 7.811 | PASS |
| F | CPU busy | 6 | HR 500 | 8 | -5.462 | 0.651 | 5.436 | 8.35 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 1 | 0.8485 | 0.6841 | 4.435 | 6.483 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 2 | 26.06 | 0.6682 | 4.387 | 6.565 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 3 | -20.79 | 0.6604 | 3.91 | 5.92 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 4 | 27.02 | 0.6536 | 5.484 | 8.39 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 5 | -11.54 | 0.6376 | 4.101 | 6.432 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 6 | -3.917 | 0.6384 | 4.101 | 6.424 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 7 | 19.23 | 0.6564 | 4.53 | 6.901 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 8 | -5.498 | 0.6447 | 3.958 | 6.139 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 1 | 0.7291 | 0.6948 | 7.677 | 11.05 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 2 | 25.99 | 0.6868 | 6.104 | 8.887 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 3 | -20.9 | 0.6996 | 7.629 | 10.91 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 4 | 26.88 | 0.7002 | 7.057 | 10.08 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 5 | -11.56 | 0.6786 | 6.39 | 9.417 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 6 | -3.976 | 0.6748 | 9.918 | 14.7 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 7 | 19.17 | 0.6862 | 6.533 | 9.521 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 8 | -5.507 | 0.661 | 5.484 | 8.296 | WARN |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 1 | 0.7621 | 0.6363 | 3.481 | 5.471 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 2 | 25.91 | 0.5917 | 3.958 | 6.689 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 3 | -20.75 | 0.6224 | 4.101 | 6.589 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 4 | 27.18 | 0.621 | 3.624 | 5.836 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 5 | -11.7 | 0.6201 | 4.53 | 7.305 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 6 | -3.995 | 0.5834 | 3.815 | 6.539 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 7 | 19.35 | 0.6001 | 3.862 | 6.437 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 8 | -5.586 | 0.6153 | 3.767 | 6.123 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 1 | 0.7738 | 1.239 | 9.537 | 7.7 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 2 | 26.04 | 1.239 | 9.298 | 7.503 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 3 | -20.87 | 1.235 | 8.774 | 7.103 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 4 | 27.01 | 1.247 | 8.965 | 7.189 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 5 | -11.69 | 1.252 | 9.584 | 7.653 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 6 | -3.872 | 1.24 | 10.2 | 8.23 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 7 | 19.23 | 1.252 | 9.584 | 7.655 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 8 | -5.6 | 1.24 | 9.584 | 7.732 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 1 | 0.9017 | 1.322 | 9.727 | 7.359 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 2 | 25.96 | 1.323 | 10.11 | 7.643 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 3 | -20.74 | 1.296 | 9.584 | 7.395 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 4 | 26.93 | 1.315 | 11.01 | 8.376 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 5 | -11.71 | 1.311 | 9.871 | 7.529 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 6 | -3.874 | 1.314 | 9.727 | 7.402 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 7 | 19.23 | 1.314 | 9.155 | 6.966 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 8 | -5.42 | 1.299 | 9.632 | 7.414 | PASS |
| F | CPU busy | 6 | HR 2000 | 1 | 0.7724 | 1.234 | 9.966 | 8.076 | PASS |
| F | CPU busy | 6 | HR 2000 | 2 | 25.95 | 1.26 | 9.203 | 7.306 | PASS |
| F | CPU busy | 6 | HR 2000 | 3 | -20.85 | 1.247 | 9.203 | 7.379 | PASS |
| F | CPU busy | 6 | HR 2000 | 4 | 27.04 | 1.235 | 9.966 | 8.07 | PASS |
| F | CPU busy | 6 | HR 2000 | 5 | -11.63 | 1.263 | 10.16 | 8.042 | PASS |
| F | CPU busy | 6 | HR 2000 | 6 | -4.026 | 1.242 | 9.632 | 7.755 | PASS |
| F | CPU busy | 6 | HR 2000 | 7 | 19.33 | 1.232 | 9.346 | 7.589 | PASS |
| F | CPU busy | 6 | HR 2000 | 8 | -5.541 | 1.263 | 9.632 | 7.626 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 1 | 0.753 | 1.25 | 9.441 | 7.55 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 2 | 25.98 | 1.243 | 8.821 | 7.096 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 3 | -20.81 | 1.25 | 10.06 | 8.052 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 4 | 27.03 | 1.255 | 9.06 | 7.218 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 5 | -11.7 | 1.24 | 8.631 | 6.961 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 6 | -4.002 | 1.274 | 8.774 | 6.887 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 7 | 19.27 | 1.236 | 8.774 | 7.101 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 8 | -5.589 | 1.232 | 9.68 | 7.859 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 1 | 0.8703 | 1.265 | 10.87 | 8.593 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 2 | 26.02 | 1.268 | 10.3 | 8.124 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 3 | -20.79 | 1.265 | 9.966 | 7.881 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 4 | 26.94 | 1.269 | 12.16 | 9.582 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 5 | -11.71 | 1.269 | 11.59 | 9.129 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 6 | -4.096 | 1.278 | 10.16 | 7.948 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 7 | 19.23 | 1.28 | 10.63 | 8.305 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 8 | -5.517 | 1.264 | 10.73 | 8.489 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 1 | 0.8109 | 1.193 | 8.154 | 6.836 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 2 | 25.88 | 1.203 | 9.251 | 7.687 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 3 | -20.71 | 1.217 | 9.489 | 7.8 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 4 | 26.81 | 1.208 | 8.297 | 6.866 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 5 | -11.51 | 1.194 | 7.582 | 6.35 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 6 | -3.766 | 1.2 | 7.391 | 6.161 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 7 | 19.25 | 1.201 | 8.106 | 6.749 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 8 | -5.661 | 1.21 | 7.82 | 6.465 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 1 | 0.7687 | 1.723 | 13.16 | 7.636 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 2 | 26.02 | 1.758 | 13.59 | 7.731 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 3 | -20.76 | 1.74 | 14.35 | 8.25 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 4 | 26.84 | 1.75 | 13.64 | 7.793 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 5 | -11.58 | 1.751 | 13.92 | 7.954 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 6 | -3.948 | 1.75 | 14.26 | 8.147 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 7 | 19.28 | 1.767 | 13.16 | 7.448 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 8 | -5.485 | 1.746 | 13.83 | 7.921 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 1 | 0.8038 | 1.837 | 13.4 | 7.296 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 2 | 25.94 | 1.838 | 13.59 | 7.394 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 3 | -20.83 | 1.855 | 14.59 | 7.866 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 4 | 26.98 | 1.844 | 18.07 | 9.799 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 5 | -11.65 | 1.83 | 15.07 | 8.232 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 6 | -3.969 | 1.83 | 14.35 | 7.842 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 7 | 19.25 | 1.828 | 14.35 | 7.85 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 8 | -5.547 | 1.82 | 13.69 | 7.519 | PASS |
| F | CPU busy | 6 | HR 4000 | 1 | 0.813 | 1.736 | 13.26 | 7.634 | PASS |
| F | CPU busy | 6 | HR 4000 | 2 | 26.1 | 1.752 | 15.74 | 8.983 | PASS |
| F | CPU busy | 6 | HR 4000 | 3 | -20.76 | 1.749 | 14.02 | 8.014 | PASS |
| F | CPU busy | 6 | HR 4000 | 4 | 26.88 | 1.755 | 13.02 | 7.417 | PASS |
| F | CPU busy | 6 | HR 4000 | 5 | -11.67 | 1.757 | 13.54 | 7.709 | PASS |
| F | CPU busy | 6 | HR 4000 | 6 | -3.969 | 1.749 | 13.88 | 7.932 | PASS |
| F | CPU busy | 6 | HR 4000 | 7 | 19.15 | 1.763 | 12.97 | 7.358 | PASS |
| F | CPU busy | 6 | HR 4000 | 8 | -5.622 | 1.753 | 13.83 | 7.889 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 1 | 0.8523 | 1.75 | 13.69 | 7.821 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 2 | 26.06 | 1.757 | 14.5 | 8.25 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 3 | -20.72 | 1.756 | 13.4 | 7.632 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 4 | 27.07 | 1.76 | 14.31 | 8.127 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 5 | -11.66 | 1.759 | 12.35 | 7.021 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 6 | -4.01 | 1.755 | 13.11 | 7.47 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 7 | 19.2 | 1.748 | 14.64 | 8.372 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 8 | -5.595 | 1.757 | 13.4 | 7.627 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 1 | 0.7695 | 1.777 | 15.21 | 8.56 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 2 | 26.06 | 1.778 | 13.35 | 7.509 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 3 | -20.78 | 1.766 | 14.07 | 7.967 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 4 | 27.09 | 1.772 | 14.93 | 8.425 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 5 | -11.59 | 1.765 | 14.97 | 8.483 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 6 | -3.899 | 1.769 | 13.69 | 7.737 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 7 | 19.22 | 1.777 | 13.78 | 7.754 | PASS |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 8 | -5.492 | 1.769 | 14.07 | 7.953 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 1 | 0.9083 | 1.718 | 12.83 | 7.467 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 2 | 26.08 | 1.694 | 12.68 | 7.485 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 3 | -20.79 | 1.695 | 12.68 | 7.485 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 4 | 26.89 | 1.707 | 11.49 | 6.732 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 5 | -11.66 | 1.721 | 12.68 | 7.372 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 6 | -3.935 | 1.688 | 12.21 | 7.232 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 7 | 19.18 | 1.672 | 11.68 | 6.986 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 8 | -5.71 | 1.698 | 12.97 | 7.64 | PASS |
| G | test 2 Hz, each | 6 | HR 500 | 1 | 0.6873 | 0.637 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 2 | 26.98 | 0.627 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 3 | -21.28 | 0.6506 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 4 | 26.86 | 0.6449 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 5 | -11.27 | 0.6338 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 6 | -4.681 | 0.6414 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 7 | 19.76 | 0.6746 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 8 | -5.439 | 0.6499 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 1 | 0.7585 | 0.6627 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 2 | 27.04 | 0.6329 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 3 | -21.38 | 0.6776 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 4 | 26.99 | 0.6244 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 5 | -11.27 | 0.6556 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 6 | -4.614 | 0.6546 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 7 | 19.61 | 0.6096 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 8 | -5.57 | 0.6414 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 1 | 0.702 | 1.242 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 2 | 27.04 | 1.206 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 3 | -21.35 | 1.252 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 4 | 26.94 | 1.254 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 5 | -11.35 | 1.224 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 6 | -4.642 | 1.236 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 7 | 19.7 | 1.237 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 8 | -5.501 | 1.255 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 1 | 0.7267 | 1.247 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 2 | 27.02 | 1.232 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 3 | -21.31 | 1.224 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 4 | 26.88 | 1.231 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 5 | -11.4 | 1.244 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 6 | -4.627 | 1.249 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 7 | 19.66 | 1.247 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 8 | -5.387 | 1.252 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 1 | 0.6603 | 1.75 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 2 | 27.14 | 1.745 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 3 | -21.38 | 1.746 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 4 | 26.97 | 1.734 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 5 | -11.29 | 1.77 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 6 | -4.622 | 1.746 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 7 | 19.65 | 1.757 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 8 | -5.418 | 1.754 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 1 | 0.7199 | 1.743 |  |  | amplitude 2.0001 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 2 | 27.05 | 1.725 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 3 | -21.35 | 1.751 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 4 | 26.94 | 1.752 |  |  | amplitude 1.9999 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 5 | -11.35 | 1.729 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 6 | -4.581 | 1.748 |  |  | amplitude 2.0000 mV (+0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 7 | 19.69 | 1.719 |  |  | amplitude 2.0000 mV (-0.0 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 8 | -5.378 | 1.755 |  |  | amplitude 2.0001 mV (+0.0 %) |
| H | MVDD WiFi off | 1 | HR 500 | 1 | 1.647e+06 | 45.38 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 2 | 1.647e+06 | 46.44 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 3 | 8.25e+05 | 44.61 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi off | 1 | HR 500 | 4 | 8.25e+05 | 45.96 |  |  | DVDD/4 -0.00 % |
| H | MVDD WiFi off | 1 | HR 500 | 5 | 1.647e+06 | 44.69 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 6 | 1.647e+06 | 45.6 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 7 | 1.647e+06 | 45.68 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi off | 1 | HR 500 | 8 | 1.647e+06 | 45.1 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 1 | 1.647e+06 | 44.5 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 2 | 1.647e+06 | 46.25 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 3 | 8.25e+05 | 45.28 |  |  | DVDD/4 -0.00 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 4 | 8.25e+05 | 44.82 |  |  | DVDD/4 +0.00 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 5 | 1.647e+06 | 44.37 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 6 | 1.647e+06 | 44.11 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 7 | 1.647e+06 | 45.56 |  |  | (AVDD+AVSS)/2 -0.20 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 8 | 1.647e+06 | 43.95 |  |  | (AVDD+AVSS)/2 -0.20 % |
| K | BLE off (baseline) | 6 | HR 500 | 1 | 0.8833 | 0.6405 | 4.435 | 6.924 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 2 | 25.98 | 0.6341 | 4.005 | 6.316 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 3 | -20.77 | 0.6409 | 4.482 | 6.994 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 4 | 26.96 | 0.6446 | 4.005 | 6.214 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 5 | -11.76 | 0.6299 | 4.864 | 7.722 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 6 | -3.899 | 0.645 | 4.005 | 6.21 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 7 | 19.18 | 0.669 | 4.292 | 6.414 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 8 | -5.538 | 0.63 | 4.053 | 6.434 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 1 | 0.6821 | 0.6507 | 4.578 | 7.035 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 2 | 25.95 | 0.6735 | 4.387 | 6.513 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 3 | -20.73 | 0.6342 | 4.292 | 6.767 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 4 | 27.03 | 0.6556 | 4.292 | 6.546 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 5 | -11.7 | 0.6597 | 4.101 | 6.216 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 6 | -3.918 | 0.6417 | 4.292 | 6.688 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 7 | 19.18 | 0.6408 | 4.339 | 6.772 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 500 | 8 | -5.612 | 0.6443 | 4.005 | 6.217 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 1 | 0.7818 | 0.6539 | 4.864 | 7.438 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 2 | 25.96 | 0.6499 | 4.768 | 7.337 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 3 | -20.77 | 0.6676 | 4.959 | 7.428 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 4 | 27.08 | 0.6526 | 4.768 | 7.307 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 5 | -11.58 | 0.6682 | 4.959 | 7.421 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 6 | -3.968 | 0.6611 | 4.339 | 6.563 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 7 | 19.18 | 0.6591 | 4.387 | 6.656 | PASS |
| K | BLE streaming to the PC | 6 | HR 500 | 8 | -5.571 | 0.6616 | 4.911 | 7.423 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 1 | 0.9562 | 1.224 | 9.441 | 7.711 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 2 | 25.87 | 1.258 | 8.965 | 7.129 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 3 | -20.82 | 1.233 | 9.584 | 7.771 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 4 | 27.08 | 1.255 | 8.821 | 7.026 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 5 | -11.66 | 1.224 | 9.584 | 7.83 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 6 | -4.012 | 1.246 | 8.965 | 7.196 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 7 | 19.28 | 1.244 | 9.727 | 7.821 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 8 | -5.506 | 1.25 | 8.678 | 6.945 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 1 | 0.7977 | 1.242 | 8.726 | 7.025 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 2 | 25.81 | 1.266 | 9.632 | 7.608 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 3 | -20.58 | 1.25 | 9.775 | 7.823 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 4 | 27.12 | 1.26 | 9.346 | 7.415 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 5 | -11.61 | 1.221 | 8.583 | 7.028 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 6 | -3.871 | 1.248 | 9.203 | 7.376 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 7 | 19.3 | 1.241 | 9.155 | 7.377 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 2000 | 8 | -5.628 | 1.242 | 9.155 | 7.371 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 1 | 0.7532 | 1.227 | 9.298 | 7.576 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 2 | 25.89 | 1.257 | 8.869 | 7.056 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 3 | -20.71 | 1.255 | 9.489 | 7.563 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 4 | 27.02 | 1.24 | 8.44 | 6.808 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 5 | -11.58 | 1.257 | 9.012 | 7.17 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 6 | -3.823 | 1.257 | 9.155 | 7.283 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 7 | 19.28 | 1.239 | 8.678 | 7.002 | PASS |
| K | BLE streaming to the PC | 6 | HR 2000 | 8 | -5.535 | 1.256 | 10.01 | 7.973 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 1 | 0.7941 | 1.74 | 14.45 | 8.304 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 2 | 25.88 | 1.739 | 13.83 | 7.951 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 3 | -20.68 | 1.742 | 12.35 | 7.091 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 4 | 27.01 | 1.747 | 13.11 | 7.507 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 5 | -11.74 | 1.74 | 13.97 | 8.031 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 6 | -4.004 | 1.754 | 14.21 | 8.099 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 7 | 19.25 | 1.755 | 14.4 | 8.203 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 8 | -5.507 | 1.74 | 13.92 | 8.001 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 1 | 0.8602 | 1.748 | 12.54 | 7.176 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 2 | 25.84 | 1.742 | 13.59 | 7.801 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 3 | -20.76 | 1.745 | 14.64 | 8.39 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 4 | 27.1 | 1.734 | 13.69 | 7.89 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 5 | -11.74 | 1.762 | 12.97 | 7.36 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 6 | -3.987 | 1.734 | 12.16 | 7.014 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 7 | 19.25 | 1.754 | 13.78 | 7.857 | PASS |
| K | BLE advertising (20 ms) | 6 | HR 4000 | 8 | -5.53 | 1.771 | 14.02 | 7.917 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 1 | 0.9153 | 1.744 | 13.07 | 7.49 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 2 | 25.92 | 1.75 | 12.02 | 6.865 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 3 | -20.65 | 1.75 | 13.45 | 7.684 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 4 | 27.08 | 1.76 | 13.78 | 7.83 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 5 | -11.64 | 1.764 | 13.26 | 7.516 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 6 | -3.938 | 1.762 | 13.88 | 7.876 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 7 | 19.17 | 1.752 | 12.73 | 7.266 | PASS |
| K | BLE streaming to the PC | 6 | HR 4000 | 8 | -5.541 | 1.783 | 13.16 | 7.381 | PASS |

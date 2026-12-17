# ADS1298 clamshell validation — summary

Run: 2026-11-23_combined · hardware on /dev/cu.usbserial-1140 (combined from 7 runs on 2026-11-23) (re-analysed) · 114 captures

| Exp | Experiment | Verdict | Headline |
|---|---|---|---|
| A | Shorted-input noise floor | ! WARN | 500 SPS: median 0.546 µVrms; 2000 SPS: median 1 µVrms; 4000 SPS: median 1.4 µVrms |
| B | Noise spectrum (PSD) | ! WARN | floor ≈ 38 nV/√Hz, 7 spectra with lines |
| C | Gain sweep (PGA vs ADC noise) | ✓ PASS | 500 SPS: e_PGA ≈ 0 µVrms, e_ADC ≈ 4.25 µVrms; suggested gain G8 |
| D | Data-rate sweep | ! WARN | RMS grows with rate^0.39 (white noise = 0.50). |
| E | Multichannel correlation | ✕ FAIL | 500 SPS: max |r| = 0.38, channel-average ratio 0.882 (1 = independent, 2.83 = fully shared) |
| F | Aggressor toggling (ESP32, USB, SPI) | ✕ FAIL | 6 of 19 variants affect the noise |
| G | Internal test signal | ✕ FAIL | median amplitude 1.8923 mV vs 2.000 mV expected (-5.4 %) |
| H | Supply measurement (MVDD) | ✕ FAIL | WiFi off: (AVDD+AVSS)/2 = 1.410 V, DVDD/4 = 0.715 V, CH7/CH8 = 0.964 V, ripple ≈ 53.2 µVrms |
| I | Temperature & long-term drift | ! WARN | temperature -5.47 → -5.24 °C over 119 s (range -5.47–-5.24 °C) |
| K | Bluetooth (BLE) radio and link | ✓ PASS | The Bluetooth radio did not change the noise beyond the thresholds. |

## A · Shorted-input noise floor — WARN

Measure the intrinsic noise of the ADS1298 as mounted on your board, with the inputs shorted inside the chip. Every other experiment is compared against this baseline.

- **WARN** 500 SPS: median 0.546 µVrms, 0.96× expected (worst 1.51×); noisiest CH1 at 0.854 µVrms
- **PASS** 2000 SPS: median 1 µVrms, 0.88× expected (worst 1.22×)
- **WARN** 4000 SPS: median 1.4 µVrms, 0.87× expected (worst 1.18×)
- **WARN** 1 channel captures have a pp/rms well above what Gaussian noise gives: spikes or bursts, not pure random noise. See Experiment F (aggressors).

## B · Noise spectrum (PSD) — WARN

Find what KIND of noise is present: flat white floor, 1/f rise, mains lines, USB or ESP32 lines.

- **WARN** Other spectral lines on 7 channel spectra; check them against Experiments D (alias?) and F (aggressor?).

## C · Gain sweep (PGA vs ADC noise) — PASS

Find which block dominates the noise. Input-referred noise should fall with gain and flatten out: the flat level is the PGA noise, the low-gain rise is ADC noise divided by the gain.

- **INFO** 500 SPS: e_PGA ≈ 0 µVrms, e_ADC ≈ 4.25 µVrms; suggested gain G8
- **INFO** 2000 SPS: e_PGA ≈ 0.762 µVrms, e_ADC ≈ 4.88 µVrms; suggested gain G12
- **INFO** 4000 SPS: e_PGA ≈ 1.06 µVrms, e_ADC ≈ 6.92 µVrms; suggested gain G12

## D · Data-rate sweep — WARN

Check that the noise behaves as white noise (RMS grows as √bandwidth, ×√2 per doubling) and separate real in-band lines (fixed frequency) from aliases (move when the rate changes).

- **WARN** RMS grows with rate^0.39 (white noise = 0.50).
- **WARN** Some lines appear at one data rate only: likely aliases of interference above Nyquist (the sinc³ filter rejects only partially between its nulls).

## E · Multichannel correlation — FAIL

Separate noise that belongs to each channel from noise that all channels share (reference, supply, ground). Shared noise looks like a real synchronous signal and is the most dangerous kind for sEMG.

- **FAIL** 500 SPS: max |r| = 0.38, channel-average ratio 0.882 (1 = independent, 2.83 = fully shared)
- **FAIL** 2000 SPS: max |r| = 0.29, channel-average ratio 0.933 (1 = independent, 2.83 = fully shared)
- **FAIL** 4000 SPS: max |r| = 0.25, channel-average ratio 0.932 (1 = independent, 2.83 = fully shared)

## F · Aggressor toggling (ESP32, USB, SPI) — FAIL

Find which system activity couples into the ADC by changing one thing at a time against a baseline.

- **WARN** 500 SPS, WiFi access point (beacons): noise +45.4 %, pp/rms 12, new lines 29 Hz (WiFi beacon?), 39 Hz (WiFi beacon?), 49 Hz (mains), 58 Hz, 68 Hz
- **WARN** 500 SPS, WiFi scanning (continuous TX): noise +6.4 %, pp/rms 9.9
- **WARN** 2000 SPS, WiFi access point (beacons): noise +34.3 %, pp/rms 13, new lines 39 Hz (WiFi beacon?), 88 Hz (WiFi beacon?), 98 Hz
- **WARN** 2000 SPS, WiFi scanning (continuous TX): noise +7.5 %, pp/rms 14
- **WARN** 4000 SPS, WiFi access point (beacons): noise +24.1 %, pp/rms 12, new lines 39 Hz (WiFi beacon?), 58 Hz, 68 Hz
- **FAIL** 4000 SPS, WiFi scanning (continuous TX): noise +52477.2 %, pp/rms 2e+02, new lines 940 Hz

## G · Internal test signal — FAIL

Check gain, scaling, offset, timing and reference noise with the chip's own square wave. Also tests the known 'amplitude ≈ 1/6 of expected' problem with a gain cross-check.

- **FAIL** median amplitude 1.8923 mV vs 2.000 mV expected (-5.4 %)
- **WARN** Gain cross-check: amplitude spread across gains 1.056× (1.00 ideal); log-log slope vs gain +0.02
- **WARN** Noise on DC test levels exceeds shorted noise in 6 cases: reference noise.

## H · Supply measurement (MVDD) — FAIL

Measure the ADS1298's own supply rails and their ripple using the chip itself.

- **FAIL** WiFi off: (AVDD+AVSS)/2 = 1.410 V, DVDD/4 = 0.715 V, CH7/CH8 = 0.964 V, ripple ≈ 53.2 µVrms
- **FAIL** WiFi scanning (TX): (AVDD+AVSS)/2 = 1.410 V, DVDD/4 = 0.715 V, CH7/CH8 = 0.964 V, ripple ≈ 93.5 µVrms
- **WARN** WiFi off: CH7/CH8 read -31.6 % vs CH1/2/5/6 (0.964 V vs 1.410 V). The registers are identical and the datasheet says all six measure (AVDD+AVSS)/2, so this is the chip or board (CH7/CH8 path), not the suite's scaling. A wrong VREF cannot cause it either: VREF scales all channels equally.

## I · Temperature & long-term drift — WARN

See how offset and noise change during warm-up and over minutes; find the longest useful averaging time.

- **WARN** temperature -5.47 → -5.24 °C over 119 s (range -5.47–-5.24 °C)
- **INFO** longest useful averaging time ≈ 5.81 s (median over channels)

## K · Bluetooth (BLE) radio and link — PASS

Two questions about the radio the bracelet will use. 1: does BLE activity add noise to the ADS1298? 2: can BLE deliver every frame, and is every lost frame detectable?

- **PASS** The Bluetooth radio did not change the noise beyond the thresholds.

## Results log (clamshell_validation.md §13)

| Exp | Condition | Gain | Mode/Rate | Ch | Offset (µV) | Noise (µVrms) | Noise (µVpp) | pp/rms | Notes |
|---|---|---|---|---|---|---|---|---|---|
| A | shorted, each | 6 | HR 500 | 1 | -193.3 | 0.8539 | 5.77 | 6.757 | WARN |
| A | shorted, each | 6 | HR 500 | 2 | -114.5 | 0.5011 | 3.719 | 7.422 | PASS |
| A | shorted, each | 6 | HR 500 | 3 | -145.9 | 0.4817 | 3.433 | 7.127 | PASS |
| A | shorted, each | 6 | HR 500 | 4 | 12.14 | 0.5257 | 3.576 | 6.803 | PASS |
| A | shorted, each | 6 | HR 500 | 5 | 68.69 | 0.5109 | 3.433 | 6.72 | PASS |
| A | shorted, each | 6 | HR 500 | 6 | 75.43 | 0.5103 | 3.862 | 7.568 | PASS |
| A | shorted, each | 6 | HR 500 | 7 | -102.1 | 0.5208 | 3.815 | 7.325 | PASS |
| A | shorted, each | 6 | HR 500 | 8 | -347.1 | 0.5034 | 3.433 | 6.82 | PASS |
| A | shorted, all | 6 | HR 500 | 1 | -102.8 | 0.8042 | 5.436 | 6.76 | PASS |
| A | shorted, all | 6 | HR 500 | 2 | -112.1 | 0.548 | 4.005 | 7.309 | PASS |
| A | shorted, all | 6 | HR 500 | 3 | -259.9 | 0.8381 | 5.627 | 6.714 | PASS |
| A | shorted, all | 6 | HR 500 | 4 | 19.8 | 0.6797 | 5.341 | 7.857 | PASS |
| A | shorted, all | 6 | HR 500 | 5 | -14.23 | 0.6685 | 5.102 | 7.633 | PASS |
| A | shorted, all | 6 | HR 500 | 6 | 168.4 | 0.7331 | 5.198 | 7.09 | PASS |
| A | shorted, all | 6 | HR 500 | 7 | -113.5 | 0.5573 | 3.815 | 6.844 | PASS |
| A | shorted, all | 6 | HR 500 | 8 | -371.1 | 0.5439 | 4.196 | 7.716 | PASS |
| A | shorted, each | 6 | HR 2000 | 1 | -193.7 | 1.108 | 11.35 | 10.25 | PASS |
| A | shorted, each | 6 | HR 2000 | 2 | -113.5 | 0.9294 | 6.771 | 7.285 | PASS |
| A | shorted, each | 6 | HR 2000 | 3 | -145.8 | 0.9435 | 7.391 | 7.834 | PASS |
| A | shorted, each | 6 | HR 2000 | 4 | 12.18 | 0.9244 | 7.439 | 8.047 | PASS |
| A | shorted, each | 6 | HR 2000 | 5 | 69.48 | 0.9286 | 7.391 | 7.959 | PASS |
| A | shorted, each | 6 | HR 2000 | 6 | 74.64 | 0.9315 | 7.2 | 7.73 | PASS |
| A | shorted, each | 6 | HR 2000 | 7 | -102.2 | 0.9185 | 7.248 | 7.891 | PASS |
| A | shorted, each | 6 | HR 2000 | 8 | -347.5 | 0.8966 | 7.343 | 8.19 | PASS |
| A | shorted, all | 6 | HR 2000 | 1 | -103 | 1.192 | 10.16 | 8.524 | PASS |
| A | shorted, all | 6 | HR 2000 | 2 | -111.9 | 0.9911 | 7.963 | 8.035 | PASS |
| A | shorted, all | 6 | HR 2000 | 3 | -259.6 | 1.387 | 11.25 | 8.115 | PASS |
| A | shorted, all | 6 | HR 2000 | 4 | 19.85 | 1.093 | 8.535 | 7.811 | PASS |
| A | shorted, all | 6 | HR 2000 | 5 | -13.67 | 1.113 | 9.727 | 8.743 | PASS |
| A | shorted, all | 6 | HR 2000 | 6 | 167.6 | 1.126 | 8.249 | 7.325 | PASS |
| A | shorted, all | 6 | HR 2000 | 7 | -113.3 | 1.008 | 8.011 | 7.948 | PASS |
| A | shorted, all | 6 | HR 2000 | 8 | -371.3 | 1.01 | 8.774 | 8.689 | PASS |
| A | shorted, each | 6 | HR 4000 | 1 | -194.5 | 1.48 | 17.07 | 11.53 | WARN |
| A | shorted, each | 6 | HR 4000 | 2 | -113.8 | 1.342 | 11.3 | 8.42 | PASS |
| A | shorted, each | 6 | HR 4000 | 3 | -145.7 | 1.329 | 11.44 | 8.614 | PASS |
| A | shorted, each | 6 | HR 4000 | 4 | 12.05 | 1.297 | 10.4 | 8.012 | PASS |
| A | shorted, each | 6 | HR 4000 | 5 | 69.73 | 1.304 | 10.68 | 8.188 | PASS |
| A | shorted, each | 6 | HR 4000 | 6 | 73.77 | 1.306 | 11.4 | 8.723 | PASS |
| A | shorted, each | 6 | HR 4000 | 7 | -102.6 | 1.309 | 12.35 | 9.431 | PASS |
| A | shorted, each | 6 | HR 4000 | 8 | -348.1 | 1.308 | 10.82 | 8.276 | PASS |
| A | shorted, all | 6 | HR 4000 | 1 | -104 | 1.621 | 13.83 | 8.528 | PASS |
| A | shorted, all | 6 | HR 4000 | 2 | -111.9 | 1.411 | 11.25 | 7.977 | PASS |
| A | shorted, all | 6 | HR 4000 | 3 | -258.8 | 1.888 | 15.5 | 8.207 | PASS |
| A | shorted, all | 6 | HR 4000 | 4 | 19.59 | 1.489 | 11.92 | 8.008 | PASS |
| A | shorted, all | 6 | HR 4000 | 5 | -13.09 | 1.51 | 13.21 | 8.75 | PASS |
| A | shorted, all | 6 | HR 4000 | 6 | 166.7 | 1.586 | 12.92 | 8.146 | PASS |
| A | shorted, all | 6 | HR 4000 | 7 | -114 | 1.452 | 11.49 | 7.916 | PASS |
| A | shorted, all | 6 | HR 4000 | 8 | -371 | 1.392 | 12.49 | 8.975 | PASS |
| C | shorted, gain sweep | 1 | HR 500 | 1 |  | 6.446 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 1 |  | 1.423 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 1 |  | 1.119 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 1 |  | 0.8674 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 1 |  | 0.7095 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 1 |  | 0.581 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 1 |  | 0.5198 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 2 |  | 2.981 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 2 |  | 1.281 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 2 |  | 0.9026 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 2 |  | 0.7198 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 2 |  | 0.5414 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 2 |  | 0.4891 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 2 |  | 0.4338 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 3 |  | 2.899 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 3 |  | 1.91 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 3 |  | 1.389 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 3 |  | 1.1 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 3 |  | 0.8588 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 3 |  | 0.5613 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 3 |  | 0.4132 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 4 |  | 5.309 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 4 |  | 1.496 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 4 |  | 1.038 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 4 |  | 0.911 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 4 |  | 0.6365 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 4 |  | 0.4976 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 4 |  | 0.4237 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 5 |  | 5.307 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 5 |  | 1.626 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 5 |  | 1.142 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 5 |  | 0.9192 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 5 |  | 0.6846 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 5 |  | 0.552 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 5 |  | 0.4434 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 6 |  | 5.886 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 6 |  | 1.481 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 6 |  | 1.123 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 6 |  | 0.7989 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 6 |  | 0.6496 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 6 |  | 0.5063 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 6 |  | 0.5087 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 7 |  | 3.368 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 7 |  | 1.247 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 7 |  | 0.9354 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 7 |  | 0.7272 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 7 |  | 0.5686 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 7 |  | 0.4911 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 7 |  | 0.4497 |  |  |  |
| C | shorted, gain sweep | 1 | HR 500 | 8 |  | 2.701 |  |  |  |
| C | shorted, gain sweep | 2 | HR 500 | 8 |  | 1.195 |  |  |  |
| C | shorted, gain sweep | 3 | HR 500 | 8 |  | 0.8964 |  |  |  |
| C | shorted, gain sweep | 4 | HR 500 | 8 |  | 0.7121 |  |  |  |
| C | shorted, gain sweep | 6 | HR 500 | 8 |  | 0.5675 |  |  |  |
| C | shorted, gain sweep | 8 | HR 500 | 8 |  | 0.4913 |  |  |  |
| C | shorted, gain sweep | 12 | HR 500 | 8 |  | 0.4222 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 1 |  | 5.751 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 1 |  | 2.828 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 1 |  | 2.153 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 1 |  | 1.66 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 1 |  | 1.169 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 1 |  | 0.9607 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 1 |  | 0.8243 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 2 |  | 4.571 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 2 |  | 2.438 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 2 |  | 1.756 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 2 |  | 1.369 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 2 |  | 1.029 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 2 |  | 0.8439 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 2 |  | 0.7117 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 3 |  | 5.851 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 3 |  | 3.878 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 3 |  | 2.765 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 3 |  | 2.08 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 3 |  | 1.392 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 3 |  | 1.103 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 3 |  | 0.791 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 4 |  | 4.612 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 4 |  | 2.779 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 4 |  | 1.96 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 4 |  | 1.527 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 4 |  | 1.088 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 4 |  | 0.9083 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 4 |  | 0.7401 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 5 |  | 5.218 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 5 |  | 2.858 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 5 |  | 2.032 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 5 |  | 1.57 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 5 |  | 1.09 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 5 |  | 0.937 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 5 |  | 0.7358 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 6 |  | 5.923 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 6 |  | 2.812 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 6 |  | 1.893 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 6 |  | 1.492 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 6 |  | 1.072 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 6 |  | 0.8896 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 6 |  | 0.7302 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 7 |  | 4.643 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 7 |  | 2.383 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 7 |  | 1.733 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 7 |  | 1.342 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 7 |  | 1.011 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 7 |  | 0.8551 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 7 |  | 0.7076 |  |  |  |
| C | shorted, gain sweep | 1 | HR 2000 | 8 |  | 4.336 |  |  |  |
| C | shorted, gain sweep | 2 | HR 2000 | 8 |  | 2.339 |  |  |  |
| C | shorted, gain sweep | 3 | HR 2000 | 8 |  | 1.708 |  |  |  |
| C | shorted, gain sweep | 4 | HR 2000 | 8 |  | 1.315 |  |  |  |
| C | shorted, gain sweep | 6 | HR 2000 | 8 |  | 0.9897 |  |  |  |
| C | shorted, gain sweep | 8 | HR 2000 | 8 |  | 0.8505 |  |  |  |
| C | shorted, gain sweep | 12 | HR 2000 | 8 |  | 0.7114 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 1 |  | 7.84 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 1 |  | 3.987 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 1 |  | 2.935 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 1 |  | 2.242 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 1 |  | 1.635 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 1 |  | 1.331 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 1 |  | 1.086 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 2 |  | 6.523 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 2 |  | 3.498 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 2 |  | 2.528 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 2 |  | 1.951 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 2 |  | 1.434 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 2 |  | 1.185 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 2 |  | 0.9839 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 3 |  | 8.231 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 3 |  | 5.318 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 3 |  | 3.792 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 3 |  | 2.847 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 3 |  | 1.885 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 3 |  | 1.463 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 3 |  | 1.081 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 4 |  | 6.638 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 4 |  | 3.872 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 4 |  | 2.734 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 4 |  | 2.118 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 4 |  | 1.509 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 4 |  | 1.227 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 4 |  | 1.005 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 5 |  | 7.35 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 5 |  | 3.929 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 5 |  | 2.802 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 5 |  | 2.163 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 5 |  | 1.499 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 5 |  | 1.263 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 5 |  | 1.013 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 6 |  | 8.21 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 6 |  | 3.925 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 6 |  | 2.712 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 6 |  | 2.129 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 6 |  | 1.521 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 6 |  | 1.244 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 6 |  | 1.018 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 7 |  | 6.493 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 7 |  | 3.434 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 7 |  | 2.486 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 7 |  | 1.945 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 7 |  | 1.416 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 7 |  | 1.196 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 7 |  | 0.9937 |  |  |  |
| C | shorted, gain sweep | 1 | HR 4000 | 8 |  | 6.489 |  |  |  |
| C | shorted, gain sweep | 2 | HR 4000 | 8 |  | 3.399 |  |  |  |
| C | shorted, gain sweep | 3 | HR 4000 | 8 |  | 2.442 |  |  |  |
| C | shorted, gain sweep | 4 | HR 4000 | 8 |  | 1.89 |  |  |  |
| C | shorted, gain sweep | 6 | HR 4000 | 8 |  | 1.383 |  |  |  |
| C | shorted, gain sweep | 8 | HR 4000 | 8 |  | 1.178 |  |  |  |
| C | shorted, gain sweep | 12 | HR 4000 | 8 |  | 0.9845 |  |  |  |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 1 | -105.4 | 0.703 | 5.054 | 7.19 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 2 | -110.5 | 0.5742 | 4.578 | 7.972 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 3 | -258 | 0.8799 | 5.865 | 6.666 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 4 | 19.98 | 0.6346 | 4.292 | 6.762 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 5 | -11.2 | 0.6738 | 4.816 | 7.147 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 6 | 164.5 | 0.6433 | 5.293 | 8.228 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 7 | -115 | 0.6323 | 4.911 | 7.767 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 500 | 8 | -374.2 | 0.5413 | 4.387 | 8.105 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 1 | -105.4 | 0.707 | 4.959 | 7.014 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 2 | -110.4 | 0.5741 | 4.053 | 7.06 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 3 | -258.2 | 0.8588 | 6.676 | 7.773 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 4 | 19.96 | 0.6167 | 4.482 | 7.268 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 5 | -11.27 | 0.6422 | 5.102 | 7.945 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 6 | 164.6 | 0.6485 | 4.911 | 7.574 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 7 | -114.9 | 0.5515 | 4.148 | 7.523 | PASS |
| F | SPI 500 kHz | 6 | HR 500 | 8 | -374.1 | 0.569 | 4.578 | 8.045 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 1 | -105.5 | 0.7477 | 5.245 | 7.016 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 2 | -110.4 | 0.5729 | 4.053 | 7.075 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 3 | -258.2 | 0.8588 | 6.437 | 7.495 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 4 | 19.52 | 0.6458 | 4.673 | 7.236 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 5 | -11.31 | 0.6664 | 5.15 | 7.728 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 6 | 164.5 | 0.6733 | 4.911 | 7.294 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 7 | -115 | 0.5668 | 3.815 | 6.73 | PASS |
| F | SPI 8 MHz | 6 | HR 500 | 8 | -374.1 | 0.6013 | 4.339 | 7.217 | PASS |
| F | CPU busy | 6 | HR 500 | 1 | -105.6 | 0.6885 | 4.53 | 6.579 | PASS |
| F | CPU busy | 6 | HR 500 | 2 | -110.2 | 0.55 | 3.672 | 6.675 | PASS |
| F | CPU busy | 6 | HR 500 | 3 | -258.3 | 0.845 | 5.579 | 6.602 | PASS |
| F | CPU busy | 6 | HR 500 | 4 | 19.79 | 0.6264 | 4.721 | 7.537 | PASS |
| F | CPU busy | 6 | HR 500 | 5 | -11.31 | 0.6283 | 4.53 | 7.21 | PASS |
| F | CPU busy | 6 | HR 500 | 6 | 164.7 | 0.6443 | 4.911 | 7.623 | PASS |
| F | CPU busy | 6 | HR 500 | 7 | -115 | 0.5453 | 4.244 | 7.782 | PASS |
| F | CPU busy | 6 | HR 500 | 8 | -373.9 | 0.5376 | 3.958 | 7.361 | PASS |
| F | WiFi access point (beacons) | 6 | HR 500 | 1 | -105 | 1.352 | 14.54 | 10.76 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 2 | -109.5 | 0.6836 | 6.008 | 8.789 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 3 | -258.6 | 1.253 | 14.64 | 11.68 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 4 | 19.53 | 0.6449 | 5.102 | 7.912 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 5 | -11.8 | 1.26 | 14.54 | 11.54 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 6 | 165.4 | 1.342 | 16.02 | 11.94 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 7 | -114.8 | 0.5487 | 4.196 | 7.647 | WARN |
| F | WiFi access point (beacons) | 6 | HR 500 | 8 | -374.5 | 0.5995 | 4.816 | 8.033 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 1 | -105.5 | 0.7739 | 6.962 | 8.995 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 2 | -109.3 | 0.5691 | 4.005 | 7.038 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 3 | -258.6 | 0.9209 | 7.772 | 8.44 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 4 | 19.31 | 0.6288 | 5.054 | 8.039 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 5 | -11.73 | 0.8348 | 8.297 | 9.939 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 6 | 165 | 0.7441 | 6.819 | 9.163 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 7 | -114.8 | 0.5555 | 4.148 | 7.468 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 500 | 8 | -374.5 | 0.5907 | 4.625 | 7.83 | WARN |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 1 | -105.8 | 0.6859 | 4.339 | 6.326 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 2 | -109.7 | 0.5413 | 2.861 | 5.285 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 3 | -258.6 | 0.8829 | 4.911 | 5.563 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 4 | 19.09 | 0.6284 | 3.767 | 5.995 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 5 | -11.39 | 0.6154 | 4.339 | 7.051 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 6 | 163.8 | 0.6534 | 3.529 | 5.4 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 7 | -114.7 | 0.4773 | 2.956 | 6.194 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 500 | 8 | -373.8 | 0.4963 | 3.29 | 6.63 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 1 | -105.8 | 1.166 | 9.823 | 8.427 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 2 | -109.6 | 1.027 | 7.772 | 7.569 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 3 | -258.7 | 1.394 | 11.11 | 7.972 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 4 | 19.48 | 1.105 | 8.917 | 8.069 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 5 | -11.23 | 1.116 | 9.06 | 8.121 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 6 | 164.1 | 1.098 | 8.869 | 8.075 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 7 | -114.6 | 1.006 | 7.772 | 7.724 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 2000 | 8 | -373.9 | 0.9949 | 7.772 | 7.812 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 1 | -105.8 | 1.161 | 9.394 | 8.09 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 2 | -110 | 1.009 | 7.963 | 7.89 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 3 | -258.7 | 1.409 | 10.25 | 7.278 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 4 | 20.11 | 1.099 | 8.869 | 8.072 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 5 | -11.26 | 1.101 | 8.059 | 7.319 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 6 | 164.3 | 1.1 | 9.108 | 8.278 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 7 | -114.6 | 1.001 | 7.772 | 7.766 | PASS |
| F | SPI 8 MHz | 6 | HR 2000 | 8 | -374.1 | 0.9997 | 8.392 | 8.394 | PASS |
| F | CPU busy | 6 | HR 2000 | 1 | -105.3 | 1.21 | 9.966 | 8.239 | PASS |
| F | CPU busy | 6 | HR 2000 | 2 | -109.7 | 1.03 | 8.774 | 8.517 | PASS |
| F | CPU busy | 6 | HR 2000 | 3 | -258.7 | 1.457 | 10.63 | 7.297 | PASS |
| F | CPU busy | 6 | HR 2000 | 4 | 19.81 | 1.092 | 8.345 | 7.64 | PASS |
| F | CPU busy | 6 | HR 2000 | 5 | -11.71 | 1.151 | 9.441 | 8.204 | PASS |
| F | CPU busy | 6 | HR 2000 | 6 | 164.4 | 1.171 | 8.917 | 7.618 | PASS |
| F | CPU busy | 6 | HR 2000 | 7 | -114.4 | 1.015 | 8.44 | 8.319 | PASS |
| F | CPU busy | 6 | HR 2000 | 8 | -374.1 | 0.994 | 8.631 | 8.683 | PASS |
| F | WiFi access point (beacons) | 6 | HR 2000 | 1 | -104.4 | 1.97 | 22.65 | 11.5 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 2 | -109.2 | 1.108 | 10.4 | 9.382 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 3 | -259.2 | 1.873 | 21.31 | 11.38 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 4 | 19.53 | 1.112 | 8.917 | 8.021 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 5 | -12.22 | 1.861 | 23.22 | 12.48 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 6 | 165.1 | 1.987 | 25.46 | 12.82 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 7 | -114.6 | 1.016 | 8.678 | 8.538 | WARN |
| F | WiFi access point (beacons) | 6 | HR 2000 | 8 | -374.8 | 1.032 | 8.678 | 8.413 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 1 | -104.7 | 1.335 | 17.5 | 13.11 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 2 | -109.3 | 1.028 | 8.774 | 8.535 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 3 | -259 | 1.496 | 16.26 | 10.87 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 4 | 19.48 | 1.12 | 9.203 | 8.216 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 5 | -12.09 | 1.274 | 16.98 | 13.32 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 6 | 165 | 1.282 | 17.98 | 14.02 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 7 | -114.4 | 1.023 | 7.868 | 7.693 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 2000 | 8 | -374.6 | 1.013 | 7.868 | 7.768 | WARN |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 1 | -105.1 | 1.171 | 7.582 | 6.477 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 2 | -110.2 | 0.9942 | 6.866 | 6.906 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 3 | -258.9 | 1.395 | 9.68 | 6.94 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 4 | 19.41 | 1.055 | 6.771 | 6.415 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 5 | -11.42 | 1.087 | 7.057 | 6.495 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 6 | 164.2 | 1.083 | 6.628 | 6.121 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 7 | -114.4 | 1.024 | 7.057 | 6.894 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 2000 | 8 | -374 | 0.9913 | 6.771 | 6.831 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 1 | -105.3 | 1.649 | 14.64 | 8.875 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 2 | -109.9 | 1.435 | 12.21 | 8.508 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 3 | -258.6 | 1.894 | 16.36 | 8.634 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 4 | 19.51 | 1.493 | 12.73 | 8.525 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 5 | -11.71 | 1.521 | 14.11 | 9.281 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 6 | 164.4 | 1.555 | 11.78 | 7.575 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 7 | -114.7 | 1.433 | 11.4 | 7.953 | PASS |
| F | baseline (WiFi off, idle, 4 MHz, streaming) | 6 | HR 4000 | 8 | -373.9 | 1.399 | 11.68 | 8.35 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 1 | -105.2 | 1.632 | 13.02 | 7.978 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 2 | -109.8 | 1.435 | 12.06 | 8.406 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 3 | -259.1 | 1.897 | 16.31 | 8.595 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 4 | 19.41 | 1.507 | 12.49 | 8.292 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 5 | -11.61 | 1.51 | 14.4 | 9.54 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 6 | 164.2 | 1.532 | 12.16 | 7.937 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 7 | -114.7 | 1.444 | 12.16 | 8.42 | PASS |
| F | SPI 8 MHz | 6 | HR 4000 | 8 | -374.3 | 1.386 | 10.92 | 7.88 | PASS |
| F | CPU busy | 6 | HR 4000 | 1 | -105.2 | 1.712 | 14.35 | 8.385 | PASS |
| F | CPU busy | 6 | HR 4000 | 2 | -109.7 | 1.446 | 12.87 | 8.903 | PASS |
| F | CPU busy | 6 | HR 4000 | 3 | -258.6 | 1.963 | 15.74 | 8.018 | PASS |
| F | CPU busy | 6 | HR 4000 | 4 | 19.18 | 1.502 | 12.11 | 8.061 | PASS |
| F | CPU busy | 6 | HR 4000 | 5 | -11.53 | 1.59 | 12.54 | 7.89 | PASS |
| F | CPU busy | 6 | HR 4000 | 6 | 164.7 | 1.632 | 13.02 | 7.974 | PASS |
| F | CPU busy | 6 | HR 4000 | 7 | -114.4 | 1.43 | 11.73 | 8.2 | PASS |
| F | CPU busy | 6 | HR 4000 | 8 | -374.4 | 1.394 | 10.92 | 7.833 | PASS |
| F | WiFi access point (beacons) | 6 | HR 4000 | 1 | -104.9 | 2.423 | 29.75 | 12.28 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 2 | -109.3 | 1.509 | 13.35 | 8.849 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 3 | -258.6 | 2.378 | 27.08 | 11.39 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 4 | 18.73 | 1.526 | 13.35 | 8.749 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 5 | -11.83 | 2.271 | 27.18 | 11.97 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 6 | 165 | 2.393 | 28.56 | 11.94 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 7 | -114.4 | 1.445 | 13.73 | 9.503 | WARN |
| F | WiFi access point (beacons) | 6 | HR 4000 | 8 | -375.1 | 1.424 | 12.83 | 9.009 | WARN |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 1 | -105.3 | 1.784 | 23.75 | 13.31 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 2 | -111.8 | 499.4 | 9.99e+04 | 200 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 3 | -248.7 | 2001 | 4.002e+05 | 200 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 4 | 28.62 | 2000 | 3.999e+05 | 200 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 5 | -11.65 | 1.771 | 123.9 | 69.96 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 6 | 165.1 | 1.905 | 175.4 | 92.05 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 7 | -104.1 | 2001 | 4.001e+05 | 200 | FAIL |
| F | WiFi scanning (continuous TX) | 6 | HR 4000 | 8 | -375.2 | 2.687 | 463.2 | 172.4 | FAIL |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 1 | -105.8 | 1.626 | 11.49 | 7.068 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 2 | -109.9 | 1.416 | 9.775 | 6.901 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 3 | -258.5 | 1.901 | 14.26 | 7.499 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 4 | 19.19 | 1.511 | 12.4 | 8.206 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 5 | -11.27 | 1.528 | 11.54 | 7.55 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 6 | 163.8 | 1.555 | 11.63 | 7.482 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 7 | -114.1 | 1.413 | 9.775 | 6.917 | PASS |
| F | USB quiet (buffered in RAM) | 6 | HR 4000 | 8 | -373.9 | 1.393 | 10.4 | 7.462 | PASS |
| G | test 2 Hz, each | 6 | HR 500 | 1 | -1641 | 0.7398 |  |  | amplitude 1.5347 mV (-23.3 %) |
| G | test 2 Hz, each | 6 | HR 500 | 2 | -1620 | 1.178 |  |  | amplitude 1.5193 mV (-24.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 3 | -1658 | 0.5418 |  |  | amplitude 1.5189 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 500 | 4 | -1506 | 0.5722 |  |  | amplitude 1.5195 mV (-24.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 5 | -1432 | 0.5442 |  |  | amplitude 1.5209 mV (-24.0 %) |
| G | test 2 Hz, each | 6 | HR 500 | 6 | -1447 | 0.6334 |  |  | amplitude 1.5168 mV (-24.2 %) |
| G | test 2 Hz, each | 6 | HR 500 | 7 | -1619 | 0.6933 |  |  | amplitude 1.5185 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 500 | 8 | -1872 | 0.5702 |  |  | amplitude 1.5166 mV (-24.2 %) |
| G | test 2 Hz, all | 6 | HR 500 | 1 | -3378 | 2.501 |  |  | amplitude 2.2574 mV (+12.9 %) |
| G | test 2 Hz, all | 6 | HR 500 | 2 | -3387 | 2.274 |  |  | amplitude 2.2801 mV (+14.0 %) |
| G | test 2 Hz, all | 6 | HR 500 | 3 | -3471 | 2.393 |  |  | amplitude 2.2863 mV (+14.3 %) |
| G | test 2 Hz, all | 6 | HR 500 | 4 | -3359 | 2.335 |  |  | amplitude 2.2857 mV (+14.3 %) |
| G | test 2 Hz, all | 6 | HR 500 | 5 | -3286 | 2.158 |  |  | amplitude 2.2756 mV (+13.8 %) |
| G | test 2 Hz, all | 6 | HR 500 | 6 | -3139 | 2.128 |  |  | amplitude 2.2814 mV (+14.1 %) |
| G | test 2 Hz, all | 6 | HR 500 | 7 | -3406 | 2.21 |  |  | amplitude 2.2959 mV (+14.8 %) |
| G | test 2 Hz, all | 6 | HR 500 | 8 | -3690 | 2.215 |  |  | amplitude 2.2805 mV (+14.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 1 | -1653 | 3.492 |  |  | amplitude 1.5310 mV (-23.5 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 2 | -1626 | 1.508 |  |  | amplitude 1.5180 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 3 | -1661 | 1.022 |  |  | amplitude 1.5182 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 4 | -1509 | 1.121 |  |  | amplitude 1.5186 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 5 | -1436 | 1.067 |  |  | amplitude 1.5197 mV (-24.0 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 6 | -1452 | 1.329 |  |  | amplitude 1.5158 mV (-24.2 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 7 | -1626 | 1.036 |  |  | amplitude 1.5169 mV (-24.2 %) |
| G | test 2 Hz, each | 6 | HR 2000 | 8 | -1875 | 1.005 |  |  | amplitude 1.5159 mV (-24.2 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 1 | -3378 | 3.053 |  |  | amplitude 2.2545 mV (+12.7 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 2 | -3386 | 2.735 |  |  | amplitude 2.2771 mV (+13.9 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 3 | -3469 | 2.818 |  |  | amplitude 2.2833 mV (+14.2 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 4 | -3357 | 2.942 |  |  | amplitude 2.2828 mV (+14.1 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 5 | -3285 | 2.693 |  |  | amplitude 2.2728 mV (+13.6 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 6 | -3138 | 2.623 |  |  | amplitude 2.2785 mV (+13.9 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 7 | -3405 | 2.57 |  |  | amplitude 2.2930 mV (+14.6 %) |
| G | test 2 Hz, all | 6 | HR 2000 | 8 | -3689 | 2.582 |  |  | amplitude 2.2775 mV (+13.9 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 1 | -1662 | 3.727 |  |  | amplitude 1.5289 mV (-23.6 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 2 | -1629 | 2.291 |  |  | amplitude 1.5171 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 3 | -1663 | 1.514 |  |  | amplitude 1.5174 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 4 | -1513 | 1.816 |  |  | amplitude 1.5176 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 5 | -1442 | 2.122 |  |  | amplitude 1.5179 mV (-24.1 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 6 | -1460 | 1.571 |  |  | amplitude 1.5140 mV (-24.3 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 7 | -1633 | 1.722 |  |  | amplitude 1.5154 mV (-24.2 %) |
| G | test 2 Hz, each | 6 | HR 4000 | 8 | -1885 | 2.375 |  |  | amplitude 1.5136 mV (-24.3 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 1 | -3376 | 3.447 |  |  | amplitude 2.2499 mV (+12.5 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 2 | -3385 | 3.045 |  |  | amplitude 2.2725 mV (+13.6 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 3 | -3467 | 3.153 |  |  | amplitude 2.2786 mV (+13.9 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 4 | -3356 | 3.299 |  |  | amplitude 2.2781 mV (+13.9 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 5 | -3283 | 2.916 |  |  | amplitude 2.2680 mV (+13.4 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 6 | -3137 | 2.903 |  |  | amplitude 2.2738 mV (+13.7 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 7 | -3403 | 2.94 |  |  | amplitude 2.2882 mV (+14.4 %) |
| G | test 2 Hz, all | 6 | HR 4000 | 8 | -3688 | 2.961 |  |  | amplitude 2.2729 mV (+13.6 %) |
| H | MVDD WiFi off | 1 | HR 500 | 1 | 1.406e+06 | 66.72 |  |  | (AVDD+AVSS)/2 -14.77 % |
| H | MVDD WiFi off | 1 | HR 500 | 2 | 1.407e+06 | 98.12 |  |  | (AVDD+AVSS)/2 -14.73 % |
| H | MVDD WiFi off | 1 | HR 500 | 3 | 7.131e+05 | 26.6 |  |  | DVDD/4 -13.56 % |
| H | MVDD WiFi off | 1 | HR 500 | 4 | 7.173e+05 | 19.84 |  |  | DVDD/4 -13.06 % |
| H | MVDD WiFi off | 1 | HR 500 | 5 | 1.412e+06 | 70.49 |  |  | (AVDD+AVSS)/2 -14.41 % |
| H | MVDD WiFi off | 1 | HR 500 | 6 | 1.413e+06 | 67.37 |  |  | (AVDD+AVSS)/2 -14.36 % |
| H | MVDD WiFi off | 1 | HR 500 | 7 | 9.646e+05 | 39.07 |  |  | (AVDD+AVSS)/2 -41.54 % |
| H | MVDD WiFi off | 1 | HR 500 | 8 | 9.641e+05 | 39.59 |  |  | (AVDD+AVSS)/2 -41.57 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 1 | 1.406e+06 | 102.6 |  |  | (AVDD+AVSS)/2 -14.76 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 2 | 1.407e+06 | 125.5 |  |  | (AVDD+AVSS)/2 -14.72 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 3 | 7.131e+05 | 50.67 |  |  | DVDD/4 -13.56 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 4 | 7.173e+05 | 48.7 |  |  | DVDD/4 -13.05 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 5 | 1.412e+06 | 107.5 |  |  | (AVDD+AVSS)/2 -14.40 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 6 | 1.413e+06 | 102.6 |  |  | (AVDD+AVSS)/2 -14.35 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 7 | 9.643e+05 | 82.96 |  |  | (AVDD+AVSS)/2 -41.56 % |
| H | MVDD WiFi scanning (TX) | 1 | HR 500 | 8 | 9.638e+05 | 84 |  |  | (AVDD+AVSS)/2 -41.59 % |
| K | BLE off (baseline) | 6 | HR 500 | 1 | -103.4 | 1.368 | 8.154 | 5.96 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 2 | -104.9 | 1.039 | 7.153 | 6.887 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 3 | -260.8 | 0.8839 | 6.39 | 7.229 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 4 | 17.31 | 0.8962 | 5.913 | 6.597 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 5 | -15.99 | 1.796 | 10.63 | 5.919 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 6 | 171 | 0.8699 | 5.96 | 6.852 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 7 | -115 | 0.7011 | 5.436 | 7.754 | PASS |
| K | BLE off (baseline) | 6 | HR 500 | 8 | -381.2 | 1.091 | 6.247 | 5.726 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 1 | -102.1 | 1.269 | 9.632 | 7.591 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 2 | -105.7 | 1.068 | 8.297 | 7.767 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 3 | -260.6 | 1.433 | 10.97 | 7.655 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 4 | 16.82 | 1.101 | 8.345 | 7.579 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 5 | -17.59 | 1.389 | 11.06 | 7.966 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 6 | 171.8 | 1.199 | 8.917 | 7.434 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 7 | -114.8 | 1.023 | 7.868 | 7.694 | PASS |
| K | BLE off (baseline) | 6 | HR 2000 | 8 | -380.5 | 1.021 | 7.868 | 7.704 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 1 | -102.1 | 1.797 | 15.93 | 8.863 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 2 | -105.9 | 1.555 | 14.02 | 9.017 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 3 | -259.9 | 1.983 | 16.45 | 8.295 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 4 | 16.45 | 1.524 | 13.45 | 8.825 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 5 | -17.36 | 2.247 | 17.36 | 7.725 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 6 | 172.3 | 1.762 | 14.5 | 8.229 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 7 | -114.7 | 1.486 | 12.35 | 8.312 | PASS |
| K | BLE off (baseline) | 6 | HR 4000 | 8 | -381 | 1.461 | 12.11 | 8.29 | PASS |

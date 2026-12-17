# ADS1298 clamshell validation — summary

Run: 2026-11-22_020030_sim · simulator (clean, 5× speed) · 6 captures

| Exp | Experiment | Verdict | Headline |
|---|---|---|---|
| P | Prerequisites & data integrity | ✓ PASS | 6/6 captures trustworthy |

## P · Prerequisites & data integrity — PASS

Prove the data path is trustworthy before measuring noise: device ID, register readback, exact frame and DRDY counts, valid status words, no interleaved zeros, correct sample rate.

- **PASS** ID register = 0x92 (expected 0x92)
- **PASS** All 6 captures passed the integrity checks.

## Results log (clamshell_validation.md §13)

| Exp | Condition | Gain | Mode/Rate | Ch | Offset (µV) | Noise (µVrms) | Noise (µVpp) | pp/rms | Notes |
|---|---|---|---|---|---|---|---|---|---|

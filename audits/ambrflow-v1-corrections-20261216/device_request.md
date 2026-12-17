# Device request: open-semg-16-v1.kicad_sch

The parts below still have no device model after the cards were filled. For each, judge it against its datasheet at the solved operating point (references/laws.md), or put it on the check list.

Engine: pinn; 69 solved states (as drawn + 68 corners: each off-board supply ±10%, each resistor ±5%); supplies given: {'+3.7V': 3.7}.
Each pin: net, solved potential as drawn, [lowest–highest over the corners]; "unset": the solve does not set that net.

## U4: LP2985-3.3 (Regulator_Linear:LP2985-3.3), part number not given, footprint Package_TO_SOT_SMD:SOT-23-5
DC card: modeled (class `ldo`, resolved `part`, numbers in use {"dropout": 0.28, "i_q": 0.002, "c_out_min": 2.2e-06, "c_in_min": 1e-06, "v_ref": 1.2, "v_in_min": 0.0, "v_in_max": 16.0, "v_out": 3.3, "en_active": "high", "v_ih": 1.2, "v_il": 0.4}); sequencing: not modeled
- GND(2) → AGND: 0 V
- VIN(1) → +3.7V: 3.7 V [3.33–4.07]
- ON/~{OFF}(3) → +3.7V: 3.7 V [3.33–4.07]
- BP(4) → N$004: unset
- VOUT(5) → AVDD: 3.3 V

## U5: TLV75533PDBV (Regulator_Linear:TLV75533PDBV), part number not given, footprint Package_TO_SOT_SMD:SOT-23-5
DC card: modeled (class `ldo`, resolved `part`, numbers in use {"dropout": 0.2, "i_q": 0.002, "c_out_min": 1e-06, "c_in_min": 1e-06, "v_ref": 1.2, "v_in_min": 0.0, "v_in_max": 6.0, "v_out": 3.3, "en_active": "high", "v_ih": 1.2, "v_il": 0.4}); sequencing: not modeled
- GND(2) → AGND: 0 V
- IN(1) → +3.7V: 3.7 V [3.33–4.07]
- EN(3) → +3.7V: 3.7 V [3.33–4.07]
- OUT(5) → +3.3V: 3.3 V

## Nets the solve does not set

ADC_CLK, CS_ADC1, CS_ADC2, DRDY_ADC1, MISO, MOSI, N$001, N$002, N$003, N$004, N$005, N$006, N$007, N$008, N$009, N$010, N$011, N$012, N$013, N$014, N$015, N$016, N$017, N$018, N$019, N$020, N$021, N$022, N$023, N$024, N$025, N$026, N$027, N$028, N$029, N$030, N$031, N$032, N$033, N$034, N$035, N$036, N$037, N$038, N$039, N$040, N$041, N$042, N$043, N$044, N$045, N$046, N$047, N$048, N$049, N$050, N$051, N$052, N$053, N$054, N$055, N$056, N$057, N$058, N$059, N$060, N$061, N$062, N$063, N$064, N$065, N$066, N$067, N$068, N$069, N$070, N$071, N$072, N$073, N$074, N$075, PWDN, RESET, SCLK, START

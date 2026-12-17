# open-semg-16-v1.kicad_sch: hybrid review (local harness)

**Engines:** pinn, block, seq; checkpoints block b7e1fbfc, gnn 485b1bc1, seq ca133a03; supplies given {'+3.7V': 3.7}; library efae02dcc3d9; no sourcing LLM (--llm none)
**Result:** graph PINN: 2 parts flagged: 0 laws broken as drawn, 2 only at a tolerance corner.; block PINN: 2 parts flagged: 0 laws broken as drawn, 2 only at a tolerance corner.; power-up: 0 finding(s). 0 of 94 active parts have no device model in the library; 0 field value(s) reached the engines; 6 item(s) to check.

## 1. Flags

| Part | Law | Tier | Seal | PINN | Worst corner | Limit | Raised by | Fix |
|---|---|---|---|---|---|---|---|---|
| U4 | regulator_dropout | corner | 3.33 V | 3.33 V | 3.33 V (+3.7V at 3.33 V (−10 %)) | 3.35 V | graph PINN + block PINN | an LDO with the same output whose dropout at 5.1 mA is under 29 mV (or a buck-boost for the input's full range) |
| U5 | regulator_dropout | corner | 3.33 V | 3.33 V | 3.33 V (+3.7V at 3.33 V (−10 %)) | 3.5 V | graph PINN + block PINN | the input comes within 29 mV of the output: no practical LDO holds it — a buck-boost, or a lower output voltage |

## 2. Comparisons

- U4 regulator_dropout: seal 3.33 V, PINN 3.33 V: both break the law
- U5 regulator_dropout: seal 3.33 V, PINN 3.33 V: both break the law
- only the graph PINN review: none
- only the block PINN review: none
- graph PINN against block PINN, solved nets: 0 differ beyond 1 % / 10 mV
- U4 AVDD: DC solve 3.3 V, power-up settles at 3.3 V
- U5 +3.3V: DC solve 3.3 V, power-up settles at 3.28 V

## 3. Power-up

| Regulator | Part | In → out | On | Valid | Card row |
|---|---|---|---|---|---|
| U4 | LP2985-3.3 | +3.7V → AVDD | 0 ms | 0.925 ms | – |
| U5 | TLV75533PDBV | +3.7V → +3.3V | 0 ms | 1.05 ms | – |

No power-up finding.

## 4. Cards

- no field reached the engines [not identified]: U4, U5
- no field reached the engines [none]: C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C14, C15, C16, C17, C18, C19, C20, C21, C22, C23, C24, C25, C26, C27, C28, C29, C30, C31, C32, C33, C34, C35, C36, C37, C38, C39, C40, C41, C42, C43, C44, C45, C46, C47, C48, C49, C50, C51, C52, C53, C54, C55, C56, C57

## 5. To check

- … C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 C11 C12: 'Voltage' missing on the sheet: the law that reads it is not applied (graph PINN review)
- U4: LP2985-3.3 has no sequencing row (not modeled): its power-up timing is the model's class behaviour
- U5: TLV75533PDBV has no sequencing row (not modeled): its power-up timing is the model's class behaviour
- C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 C25 C26 C27 C28 C29 C30 C31 C32 C33 C34 C35 C36 C37 C38 C39 C40 C41 C42 C43 C44 C45 C46 C47 C48 C49 C50 C51 C52 C53 C54 C55 C56 C57: not sourced: no part number on the sheet or in the BOM: nothing to search
- U4 U5: not sourced: no exact catalogue match and no sourcing LLM (--llm none)
- U4 U5: sequencing row: soft-start time, UVLO and enable thresholds are not catalogue parameters; the power-up model keeps this regulator unmodeled (mode 1 fills the row from the datasheet)

## 6. Not reviewed

- unset supplies: none
- laws not read (net unset): N$003: R1, U1; N$019: R12, U1; N$051: R14, U1; N$056: R18, U2; N$002: R19, U2; N$061: R2, U1; N$065: R20, U2; N$010: R23, U2; N$030: R24, U2; N$001: R25, U2; N$063: R29, U2; N$036: R30, U2
- out of scope: BT1, E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16
- DNP: none

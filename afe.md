# Analog Front End (AFE): Electrodes, Input Network and CMRR

**Status:** working design notes, 2026-11-16. Nothing in this document has been measured on skin
yet. Numbers marked *(model)* are calculations, *(est.)* are engineering estimates, and anything
with a link comes from that source.

**Scope:** everything between the skin and the ADS1298's digital output. That covers the dry
electrodes, the electrode–skin interface, the passive input network, right-leg drive (RLD), common-mode
rejection (CMRR) and the proposed active electrodes.

---

## Contents
1. [Summary: decisions and open items](#1-summary-decisions-and-open-items)
2. [The system as it is today](#2-the-system-as-it-is-today)
3. [Requirements](#3-requirements)
4. [Background concepts (read this first if new to AFEs)](#4-background-concepts)
5. [Electrodes: materials, comparison and decision](#5-electrodes-materials-comparison-and-decision)
6. [The input filter problem](#6-the-input-filter-problem)
7. [CMRR: where it goes and the budget](#7-cmrr-where-it-goes-and-the-budget)
8. [Solutions](#8-solutions)
9. [Active electrodes with a driven guard (detailed)](#9-active-electrodes-with-a-driven-guard-detailed)
10. [Test procedures](#10-test-procedures)
11. [Step-by-step plan](#11-step-by-step-plan)
12. [Corrections made along the way](#12-corrections-made-along-the-way)
13. [Open questions](#13-open-questions)
14. [Related files](#14-related-files)
15. [References](#15-references)

---

## 1. Summary: decisions and open items

**Decisions so far**

| Topic | Decision | Why (details in section) |
|---|---|---|
| Electrode material for the product | **316L stainless steel, CNC-turned** dome | Used in two FDA-cleared reusable EMG electrodes (Coapt, §5.14). Cheapest at our volume. No material-cost problem (§5). **No published sEMG measurement of bare 316L exists**, so our own A/B test has to confirm it (§5.16) |
| Lab reference electrode | Sintered Ag/AgCl discs (a few, bought retail) | Best-behaved electrochemically. A known baseline to compare against (§5) |
| Rejected for now | Solid silver (metal alone > $1/electrode); MIM (tooling cost); sintered Ag/AgCl for production (10–40× over budget) | §5.4 |
| Right-leg drive (RLD) | **Will be connected.** Designed assuming only 20 dB of loop gain | §7.3 |
| CMRR target | **≥ 95 dB at 60 Hz, system level (with RLD)** → the front end must give ≥ 75 dB on its own | §7 |
| Leading CMRR solution | **Active electrodes (buffer per electrode) with a driven guard** | Only option that passes with dry electrodes (§8, §9) |
| ADS1298 mode | High-resolution (HR) mode, 512 kHz modulator, gain 6, VREF 2.4 V (from firmware) | §2 |

**What is still open:** the real electrode-to-electrode mismatch on skin. It decides between a simple
buffer and a harder bootstrapped one. Also open: the electrode size versus the existing sleeve modules,
and the questions in §13.

---

## 2. The system as it is today

```
 skin ─┬─ electrode P ── cable ── R 2 kΩ ──┬── INxP ─┐
       │                                   C 620 pF   │  ADS1298 (×2 chips = 16 channels)
       │                                   │ AGND     ├─ PGA (gain 6) ─ ΔΣ modulator ─ digital filter ─ 24-bit data ─ ESP32-S3
       └─ electrode N ── cable ── R 2 kΩ ──┬── INxN ─┘
                                           C 620 pF
                                           │ AGND
 RLD / reference electrode ── (V1: not connected)
```

- **Board:** `open-semg-16-v1`, two ADS1298 ADCs giving 16 differential channels.
- **Electrode connectors:** E1–E16, one two-pin connector per channel: P and N. Each 3D-printed
  "sleeve sensor module" holds one channel's electrode pair. 33 electrodes per bracelet =
  16 pairs + (presumably) one RLD/reference electrode. *(See §13.)*
- **Input network per lead:** 2 kΩ series resistor (R1–R32), then 620 pF from the ADC pin to
  analog ground (C1–C32). Tolerance and dielectric of the 620 pF are not stated in the schematic.
  There is no series blocking capacitor, so the input is **DC-coupled**: the electrode's DC offset
  reaches the ADC.
- **RLD:** in V1 the RLD pins (RLDOUT, RLDINV, RLDREF) are **unconnected**
  (`v1.connectivity.txt`), and the firmware writes `CONFIG3 = 0xC0`, which leaves the RLD
  amplifier powered down. V0 had RLD feedback of 1 MΩ ∥ 1.5 nF.
- **Firmware settings** (`Firmware/Clamshell Testing/host/clamshell/ads1298.py`): gain 6,
  HR mode (bit 7 of CONFIG1), internal reference 2.4 V (CONFIG3 = 0xC0).
- **Current electrodes:** Mill-Max gold-over-nickel spring pins 0859-0-15-20-82-14-11-0 and
  0871-0-57-20-82-14-11-0, held in sleeve bores of 3.2 mm and 4.8 mm
  (`3D-prints/README.md`).
- **Unrelated but blocking:** the Ambrflow audit found supply-wiring errors on both board revisions
  (e.g. V1 AVDD tied to AGND). These must be fixed before any AFE measurement means anything.
  See `audits/ambrflow-v0-v1-20261028/`.

---

## 3. Requirements

| Requirement | Value | How it must be specified to be testable |
|---|---|---|
| Skin–electrode impedance | < 100 kΩ | At **100 Hz** (and report 10 Hz, 500 Hz, 1 kHz), after **5 min** on skin, at a stated pressure and contact area. sEMG lives at 20–500 Hz, so 10 Hz alone is misleading |
| DC offset between a pair | < 100 mV | At rest after 5 min. Borrowed from the gel ECG electrode standard ANSI/AAMI EC12. There is no dry-electrode standard |
| CMRR | ≥ 95 dB at 60 Hz | System level, **with RLD**, with a stated electrode imbalance (e.g. 51 kΩ ∥ 47 nF, see §10.3). Add 50 Hz if selling outside North America |
| Electrodes per bracelet | 33 | |
| Electrode cost | ≤ $1 each | Clarify whether this includes the spring/mount (§13) |
| Life | Reusable, ~2 years in a commercial product | Needs a wear and sweat-soak test (§10.2) |
| "Medical grade" | Means signal quality is not compromised | Not regulatory clearance. Skin safety still matters (§5.6) |

---

## 4. Background concepts

This section explains the terms used in the rest of the document. Skip what you already know.

### 4.1 Impedance, magnitude and phase
**Impedance (Z)** is "resistance for AC signals". A resistor has the same impedance at every
frequency. A **capacitor's impedance falls as frequency rises**: Z_C = 1 / (2π·f·C). For example,
620 pF is 4.3 MΩ at 60 Hz but only 2 kΩ at 128 kHz.

Impedance is a complex number, with a **magnitude |Z|** (in ohms) and a **phase θ** (in degrees):
- A pure resistor has θ = 0°.
- A pure capacitor has θ = −90°.
- Anything built from resistors and capacitors only, like an electrode on skin, **must have a
  phase between 0° and −90°**. A phase outside that range means the measurement is wrong. This is how we
  knew the earlier LCR readings were bad.

### 4.2 The electrode–skin interface
Where a metal touches skin, the electrical behaviour is modelled as:

```
 metal ──[ R_s ]──┬──[ R_p ]──┬── body
                  └──[ C_p ]──┘
```
- **R_p** (parallel resistance): how hard it is for DC current to cross the interface. It's high
  for dry contacts (hundreds of kΩ to many MΩ) and low with gel.
- **C_p** (parallel capacitance): the interface stores charge like a capacitor, in the "double layer"
  at the metal surface and in the skin's outer dead layer, the stratum corneum. Larger contact area
  means more C_p.
- **R_s** (series resistance): the body tissue and sweat, small (hundreds of Ω to a few kΩ).

So the impedance is **high at low frequency** (dominated by R_p) and **falls at higher
frequency** (C_p bypasses R_p). Dry electrodes start high and fall over 5–20 minutes as sweat
builds up under them. Impedance scales roughly with **1/contact area**.

### 4.3 Half-cell potential, DC offset and polarization
Any metal in contact with an electrolyte (sweat) develops a small built-in voltage, the
**half-cell potential**. Two electrodes of the *same* material mostly cancel each other. Small differences
between them show up as a **DC offset** between the pair (tens of mV is common).

- **Non-polarizable electrodes** (Ag/AgCl): the chemistry lets charge cross the interface
  freely, so the half-cell potential is stable. Low drift, low motion artifact.
- **Polarizable electrodes** (gold, platinum, stainless steel): charge mostly piles up at the
  surface instead of crossing it. When the electrode moves, that charge layer is disturbed and the
  voltage jumps. That jump is the **motion artifact**.

The DC offset matters because our input is DC-coupled. At gain 6 with VREF 2.4 V, the ADS1298
accepts a differential input of **±VREF/gain = ±400 mV**, so a 100 mV offset fits comfortably. Drift and
jumps still show up as baseline wander.

### 4.4 Differential and common-mode signals
Each channel measures two electrodes, P and N.
- The **differential signal** is V_P − V_N. That's the EMG we want (µV to a few mV).
- The **common-mode signal** is (V_P + V_N)/2, the part both electrodes share. The main source is
  **mains hum**: the body acts as an antenna and picks up 50/60 Hz from wiring, often at
  volts-level relative to the circuit.

An ideal differential amplifier ignores common-mode completely. A real one converts a tiny
fraction of it into a fake differential signal.

### 4.5 CMRR and decibels
**CMRR** (common-mode rejection ratio) is how strongly the system suppresses common-mode
relative to differential signals:

```
 CMRR = 20 · log10( V_common-mode / V_fake-differential )   [dB]
```

Every 20 dB is a factor of 10. **95 dB ≈ a factor of 56,000.** So 1 V of hum on the body would
appear as about 18 µV of fake EMG. 75 dB is a factor of 5,600, and 40 dB is a factor of 100.

**System CMRR is limited by its weakest contributor, not its best.** The ADS1298 chip alone has
105 dB minimum, but the electrodes and input network in front of it usually dominate (§7).

### 4.6 Input impedance, input capacitance and input bias current
These three describe how an amplifier input "loads" whatever drives it:

- **Input impedance:** how much the input draws from the source. Higher is better. The ADS1298 lists
  1000 MΩ at DC with no lead-off, 500 MΩ with current-source lead-off, and **10 MΩ with
  pull-up lead-off** (lead-off is explained in §4.8).
- **Input capacitance:** every input pin has some capacitance to its surroundings. The ADS1298
  datasheet lists **20 pF** per input. There are two kinds:
  - **Common-mode (CM) capacitance:** from each input to ground or the supplies. This is what
    hurts CMRR, because each electrode's impedance forms a voltage divider with it (§7.1).
  - **Differential capacitance:** between the two inputs of a pair. It filters the wanted signal.
  - The ADS1298 datasheet doesn't say which kind its 20 pF is. This matters, and it can be
    measured (§10.3).
- **Input bias current:** a tiny DC current that flows into or out of an amplifier input pin,
  from transistor gates, leakage and protection diodes. It has to flow through the electrode, so it
  creates an extra DC voltage: **V = I_bias × Z_electrode**.
  - ADS1298: ±200 pA typical at 25 °C, ±1 nA max over 0–70 °C. Through 1 MΩ, 200 pA gives
    0.2 mV, which is harmless.
  - Lead-off detection injects a deliberate 6–24 nA. Through 1 MΩ, that's 6–24 mV of offset.
  - For active-electrode op-amps we want **picoamps**, because dry electrodes can be 10 MΩ+ at DC.

### 4.7 Noise from resistors
Every resistor generates thermal noise: e_n = √(4·k·T·R), in nV/√Hz. Multiply by √(bandwidth) for
the rms value. Over a 500 Hz sEMG band:

| Resistance | Noise density | rms over 500 Hz |
|---|---|---|
| 2 kΩ | 5.8 nV/√Hz | 0.13 µV |
| 7.5 kΩ | 11.1 nV/√Hz | 0.25 µV |
| 100 kΩ | 40.7 nV/√Hz | 0.91 µV |
| 1 MΩ | 129 nV/√Hz | 2.9 µV |

For comparison, the ADS1298 itself is 4 µV peak-to-peak (roughly 0.6–0.7 µV rms) over 150 Hz at
gain 6. Small series resistors on the board don't matter. The electrode's own resistance and the
electrode–skin interface usually dominate (Huigen et al. 2002 found most electrode noise comes
from the interface).

### 4.8 ADS1298 essentials
- **PGA:** programmable-gain amplifier, gain 1–12. We use 6.
- **ΔΣ modulator:** samples the input very fast, at the **modulator rate**: 512 kHz in HR mode,
  256 kHz in low-power (LP) mode. A digital filter then produces our 1–2 kSPS output. Because of
  this, the analog anti-aliasing filter only has to remove signals near the modulator rate. A single
  RC is enough (datasheet §10.1.3).
- **Lead-off detection:** the chip pushes a small DC current (6–24 nA, "current source") or a
  10 MΩ pull resistor into each input. If the electrode is off, the input drifts to a rail and the chip
  flags it. Pull-up mode drops input impedance to 10 MΩ, so it's bad for CMRR.
- **RLD (right-leg drive):** an on-chip amplifier that senses the common-mode voltage of selected
  inputs and drives the body (through one extra electrode) with the inverted version. This pushes the hum
  on the body down by the **loop gain**. Details in §7.3.

### 4.9 Notation and symbols used in this document
| Symbol | Meaning | Example |
|---|---|---|
| **Ø** | **Diameter** (drawing symbol, ISO 129 / ASME Y14.5). It is not the letter ø or the empty-set sign ∅, though they look alike | **Ø6 × 4 mm** = a round part 6 mm across and 4 mm tall |
| a × b (no Ø) | A rectangle or square, width × length (× height) | 6 × 6 × 4 mm = a square head 6 mm by 6 mm, 4 mm tall |
| R | Radius | "dome R9" = a spherical dome with a 9 mm radius |
| M2 × 0.4 | Metric thread: 2 mm outer diameter, 0.4 mm between threads (pitch) | The electrode's stud |
| Ra | Average surface roughness, in µm. Smaller is smoother | Ra ≤ 0.8 µm ≈ a fine machined finish |
| ∥ | "In parallel with" | 51 kΩ ∥ 47 nF |
| ga | Sheet gauge. A bigger number is thinner | 24 ga ≈ 0.6 mm |
| ≈, ≤, ≥ | About, at most, at least | |

---

## 5. Electrodes: materials, comparison and decision

### 5.1 Why the current pogo-pin measurements were unreliable
- **Setup:** the LCR readings (100 kΩ–1 MΩ) came with phases outside 0° to −90°, which is
  physically impossible. The setup was wrong. Common causes: a 1 V default test level (it polarizes the
  electrode), DC bias left on, no open/short compensation, test frequency too high or too close to mains,
  and the electrodes' own DC voltage upsetting the meter. The checklist is in the protocol, §0.3.
- **Small contact:** the pins are 3.2–4.8 mm across, so contact area is small. Small changes in
  angle or pressure cause large swings.
- **Gold is polarizable** (§4.3), so its offset drifts with pressure and movement.
- **Gold over nickel:** nickel plating is porous. Sweat can corrode through pores, and worn gold
  exposes nickel, an allergen.

### 5.2 What the research says
*(Summary. The paper-by-paper table with sizes, offsets, impedances and drift is in §5.10.)*
- **Material differences on dry skin are modest, and studies disagree.**
  - A 2019 study rated dry Ag/AgCl about 3× better than the stainless steel common in wearables.
  - A 2024 *Scientific Reports* ECG study found stainless steel had the highest SNR at rest
    (platinum was best during movement).
  - Neither was an sEMG study.
- **sEMG specifically:** Rodrigues et al. 2020 compared Ø16 mm 316 stainless discs **coated with a
  sputtered titanium film** against gel Ag/AgCl on the biceps. **Every stainless electrode in the study
  was Ti-coated; bare stainless was not tested.** The Ti-coated discs' impedance was "of the same order
  of magnitude" as Ag/AgCl, and signal quality was close (median SNR at 20 % effort: Ag/AgCl 19.2 dB vs
  18.3 dB for the 60° zigzag Ti film; from a summary of the table, verify). Recordings were short (10 s),
  and DC offset was not reported. So this paper supports Ti-coated 316 (§5.15), not bare 316L.
- **Titanium vs stainless, bare metals:** Goyal et al. 2022 compared solid grade 2 titanium with 304
  stainless (not 316L) on 10 people. Ti had lower skin impedance at 10 Hz (2.06 vs 2.68 MΩ·cm²,
  p = 0.032) and less low-frequency noise in ECG. The difference was significant only for the drier-skin
  half of the subjects. ECG, not sEMG.
- **Bare stainless in a working sEMG product:** the Myo armband used "8 medical grade stainless steel"
  dry electrodes. In the Ninapro DB5 comparison (Pizzolato et al. 2017), two Myo armbands gave hand-gesture
  classification "comparable" to the Delsys Trigno and Cometa research systems (§5.16). The steel grade
  isn't stated.
- **Area matters more than metal.** Huigen et al. 2002 found electrode noise ∝ 1/√area. That was
  with gel; applying it to dry electrodes is our extrapolation.
- **Pressure and settling time** strongly affect dry-electrode impedance (Kusche et al.,
  bioimpedance).
- **No study runs longer than days.** The 2-year question can only be answered by our own
  durability test.

### 5.3 Comparison of candidate materials

| | 316L stainless | 316L + Ti film (PVD) | Sintered Ag/AgCl | Fine silver (99.9 %) | Gold-plated (current) |
|---|---|---|---|---|---|
| Signal quality, dry | No published sEMG data for bare 316L. Bare stainless works in the Myo armband (§5.16); slightly worse than Ti in one ECG study (Goyal 2022) | Close to gel Ag/AgCl in one sEMG study (Rodrigues 2020) | Best in theory (non-polarizable) | Good: used by Delsys Trigno research sensors | OK, but polarizable |
| Offset / motion stability | Worse (polarizable) | Unknown; Ti is also polarizable *(est.)* | Best | Middle *(est.)* | Worse |
| 2-year durability | Strong precedent (two Coapt FDA-cleared reusable 316L domes, §5.14) | **Unknown.** Thin film can wear through to steel; no adhesion or wear data in Rodrigues | Unknown. Brittle, porous, AgCl depletes *(est.)* | Unknown. Soft, tarnishes | Plating wears; nickel pores corrode |
| Skin safety | Very low nickel release if low-sulfur (316L/304/430 all < 0.03 µg/cm²/week vs the EU limit of 0.5) | Nickel-free surface while intact. New patient-contact material, so Coapt's biocompatibility precedent no longer applies | Fine | Silver allergy exists (Delsys warns) | Nickel exposure if worn |
| Cost per electrode | Material ≈ $0.03; machining needs a quote | 316L part + coating: a $25 shop minimum up to quote-only; per part probably cents at volume *(est.)* (§5.15) | $11–42 retail; volume needs a quote | Metal alone $1.9–2.4 at spot | — |
| Verdict | **Product** | **Option if tests show Ti helps** — but solid Ti is likely the better way to get a Ti surface (§5.15) | **Lab reference** | Too expensive solid | Replace |

### 5.4 Cost arithmetic (why silver and MIM are out)
- **Silver** at ≈ $49.5/troy oz ≈ $1.59/g (Nov 2026):
  - A Ø6 × 4 mm part is 113 mm³ × 10.49 g/cm³ ≈ 1.19 g ≈ **$1.89 of metal**.
  - A 6 × 6 × 4 mm part is ≈ 1.51 g ≈ **$2.40**.
  - Retail stock is about $3.95/g (Otto Frei rod).
  - This fails the $1 budget before any machining.
- **MIM (metal injection molding):** one vendor quotes **$50k–100k tooling**. Over 1,000 bracelets
  (33,000 parts), that's **$1.50–3.00 per part for tooling alone**. Worth revisiting only at several
  thousand bracelets per year.
- **316L turned from rod:** 1/4" 316 rod costs $5.57 per 48" (Speedy Metals). At about 6 mm used per
  part, that's ≈ **$0.03 of material**. Machining dominates the cost and needs a quote.
- **Sintered Ag/AgCl:** I found no stock to machine. It's pressed from powder into finished shapes.
  Retail discs cost $10.93 (Neurospec) up to about $42.

**Stock forms:**
- Round domes are **turned from rod** on a lathe.
- **Sheet** is for flat discs (laser-cut or punched) or **stamped** domes, which need a die.
- **MIM** uses powder.
- If a shop makes the parts, it supplies certified material. Buy rod yourself only for hand-made
  prototypes.

### 5.5 Why not sintered Ag/AgCl for the product?
It isn't ruled out. In order of how solid the evidence is:
1. **Price** is the only barrier we've verified: 10–40× over budget at retail. A Wuhan Greentek
   volume quote could change this.
2. **Its advantage on dry skin is thin.** Its strength is a stable interface with *gel*. On dry
   skin, the skin itself dominates, and the head-to-head evidence is mixed (§5.2).
3. **Durability is unknown** (brittle, porous, AgCl gets used up) *(est.)*.
4. **Precedent:** commercial reusable dry EMG products use 316L (Coapt, §5.14), unspecified stainless
   (Myo armband), pure titanium (Ottobock 13E200 myoelectric electrode) or silver (Delsys).

If a quote comes in near budget **and** our tests show clearly less motion artifact than 316L, choose
Ag/AgCl.

### 5.6 Other commercial considerations
- **Use one material everywhere.** All 33 electrodes, including RLD, should be the same material.
  Different metals give a fixed DC offset between electrodes and corrode where they touch in sweat
  (galvanic corrosion). Keep the spring or stud behind the electrode sealed from sweat.
- **Biocompatibility:** expect cytotoxicity (ISO 10993-5), sensitization (ISO 10993-10) and
  irritation testing. ISO 10993-1:2025 counts each calendar day of wear as a "contact day", so a
  daily-worn bracelet is long-term contact. EU skin-contact metals must pass **EN 1811** nickel
  release.
- **Material certificates** for every lot. Specify 316L in writing. **Never accept 303**, the
  free-machining grade with high sulfur and worse corrosion and nickel behaviour.
- **Surface finish:** passivated or electropolished. Finish changes nickel release even for the
  same alloy. Parts are **not** passivated unless the drawing asks for it (§5.12).
- **Pogo-pin mechanism life:** sweat getting into the barrel and the spring's cycle rating can
  limit life as much as the contact surface does.

### 5.7 The chosen electrode design (draft)
Files are in `electrode-characteristics/316L-dome-electrode/`.

| Feature | Value | Reason |
|---|---|---|
| Head | Ø6.0 × 4.0 mm (Ø = diameter, §4.9) | Round is cheaper to turn than square and has no corners. A 6 × 6 mm square is a valid alternative with 27 % more face area (§5.13) |
| Top | Spherical dome, radius 9 mm (center rises 0.51 mm) | Pushes into the skin with even pressure |
| Edge | 0.5 mm round | Comfort |
| Back | M2 × 0.4 stud, 4 mm, thread runout ≤ 0.8 mm allowed | Stainless doesn't solder with normal flux, so it mounts mechanically |
| Material | 316L with mill certificate; implant-grade (ASTM F138) optional | §5.6 |
| Finish | Passivated or electropolished, skin face Ra ≤ 0.8 µm | §5.6. Recommended wording for the drawing in §5.12 |
| Tolerance | ±0.1 mm general | Tighter costs more |

**Size limits:**
- **SENIAM** (the European sEMG guideline) says ≤ 10 mm along the muscle fibers and ≤ 20 mm
  between the two electrodes of a pair.
- **Pitch limits width:** pitch = circumference ÷ electrodes per ring. On a 160 mm wrist, 16 per
  ring gives a 10 mm pitch (Ø8 fits); 32 per ring gives 5 mm (only about Ø4 fits).
- **Bigger is quieter:** if Huigen's √area rule carries over to dry electrodes, Ø8 would be about
  25 % quieter than Ø6, and a 6 × 6 mm square about 11 % quieter (§5.13).
- **Fit problem:** a Ø6 head **does not fit** the existing sleeve bores (3.2 / 4.8 mm). The head
  diameter and stud are one-line changes in `make_electrode.py` (§13).

### 5.8 Expected mismatch between two 316L electrodes
I found no published measurement of dry-electrode mismatch. This is reasoning only:
- **From area:** Ø16 mm Ti-coated stainless discs were the same order as gel Ag/AgCl, about 10 kΩ at
  higher frequency (Rodrigues 2020; bare steel wasn't measured, and Goyal 2022 suggests bare stainless is
  somewhat higher than Ti). Our Ø6 dome has ≥ 7× less face area, and less still in actual contact, so expect **tens to hundreds of kΩ
  per electrode at 60 Hz**, highest in the first minutes.
- **Mismatch** is driven mostly by skin and pressure, not metal. Plan for **ΔZ ≈ 20–50 % of |Z|**,
  and worse if an electrode sits poorly *(est.)*.
- **Planning range:** ΔZ ≈ 20 kΩ to a few hundred kΩ at 60 Hz. **This must be measured** (§10.2).
- **What reduces it:** equal spring force, more contact area, a few minutes of settling, and a
  consistent surface finish.

### 5.9 Making electrodes in-house: cost and time (2026-11-18)
Rough estimates for building electrodes ourselves in Montreal, using North American suppliers.
*(est.)* marks my estimates; everything else comes from a listing in §15. Prices are USD.

**Summary**

| Route | Material per electrode | Hands-on time | All-in at 3,300 (excluding labour) |
|---|---|---|---|
| 316L from sheet, DIY | $0.01–0.05 | 3–5 min *(est.)* | **$0.20–0.50** |
| 316L blanks, etched or stamped (outsourced) | cents | ≈ 0 | quote needed; probably lowest at volume |
| Sintered Ag/AgCl, homemade | $0.85–2.00 | 3–5 min *(est.)* | **$1.50–3.20** |

At 3–5 minutes each, labour dominates both routes: at $20/h it adds $1.00–1.70 per electrode.
**316L sheet is the only homemade route that can stay near $1 all-in.**

#### 316L from sheet
Sheet gives a different part from the turned dome in §5.7: a **0.5–0.6 mm flat or pressed-dome
disc with a welded lead or tab**. A dome pressed from sheet is a hollow cap.

*Route 1, do it yourself (70–500 pieces):*
1. **Buy sheet:** 316, 0.018–0.036" (0.46–0.91 mm), 12" × 12": $15.59 (Zoro) or $16.07 (Speedy
   Metals). McMaster-Carr sells 0.02" 316 with a material certificate (2317K303), and Metal Supermarkets
   lists 24 ga 316 (priced per store). One sheet gives over 1,000 Ø6–8 mm discs, so material is
   ≈ $0.01–0.05 each.
2. **Cut discs** with a jewelry disc cutter (6 and 8 mm sizes exist). Cutters are rated for soft
   metals up to about 18–20 ga, so **stainless is at or past their limit**: test before buying many.
3. **Press the dome** in a dapping block with a small shop press.
4. **Attach the lead** by spot-welding a 316 wire or tab to the back *(est.)*. A capacitor-discharge
   stud welder can put M3 studs on thin sheet but costs $2,700–5,800.
5. **Deburr**, then **passivate** in a citric-acid batch.

Tools, one-time: ≈ $500–1,500 (disc cutter, dapping block, small press, spot welder) *(est.)*.
Labour: about 3–5 min per electrode → 165–275 h for 3,300.

*Route 2, outsource the blanks (3,300 and up):*
- **Photochemical etching** is priced per sheet area, with cheap optical tooling. An older figure is
  about $0.15–0.20 per in² for steel up to 0.020", roughly cents per Ø8 mm disc. Suppliers:
  Fotofab, Tech-Etch.
- **SendCutSend** laser-cuts 316, but only 0.060" (1.5 mm) and thicker, with a minimum part of
  0.25" × 0.375". Too thick to dome, but usable for a flat Ø10 mm disc.
- **Forming domes at volume:** Montreal-area stampers include Tripar Inc., Laval Poinçon et Matrice
  and Hyperforme. Stamping typically pays off only at about 10,000+ parts.

#### Sintered Ag/AgCl, homemade
**Recipe** (RSC Advances 2017): Ag and AgCl powder mixed 1:1, pressed into 2 mm pellets at 10 MPa with a
silver wire embedded, sintered at **400 ± 10 °C under nitrogen**. A thesis used 380–430 °C for
1–3 h in vacuum. Stay well below 455 °C, where AgCl melts.
- **Force is small:** 10 MPa on a Ø6 mm die is about 283 N (29 kg). A proper pellet die matters
  more than press size.

**Materials per pellet.** Assumes a 50/50 mix by weight sintered to 80 % density (5.8 g/cm³), with
Ag powder at $4.75/g (Thermo, 50 g) and AgCl at $7.31/g (Sigma, 100 g, 99 %):

| Pellet | Mass | Ag | AgCl | Total |
|---|---|---|---|---|
| Ø6 × 2 mm | 0.33 g | $0.78 | $1.20 | ≈ $2.00 plus silver wire |
| Ø4.5 × 1.5 mm | 0.14 g | $0.33 | $0.50 | ≈ $0.85 plus silver wire |

Bulk silver powder (about $2/g wholesale) would roughly halve the silver part. Canadian Fisher prices
are about 2× the US ones.

**Equipment, one-time (≈ $2,000–4,000):**
- muffle furnace: MTI KSL-1100X-S, $1,288;
- 12-ton pellet press: MSE, $1,825. A cheaper arbor press would also work *(est.)*;
- pellet die, 0.001 g scale and nitrogen: ≈ $300–800 *(est.)*.

**Time:** about 3–5 min hands-on per pellet to weigh, fill, press, eject and fit the wire *(est.)*.
Sintering runs in unattended batches of about 4–6 hours.

| Quantity | Equipment share | + Materials | ≈ Total (excluding labour) |
|---|---|---|---|
| 70 | $29–57 | $0.85–2 | $30–60. Buying retail ($11–19) is cheaper |
| 500 | $4–8 | $0.85–2 | $5–10 |
| 3,300 | $0.60–1.20 | $0.85–2 | $1.50–3.20, plus 165–275 h |

**Risks:**
- batch-to-batch consistency of DC offset and drift: test every batch with the protocol;
- breathing silver powder: wear a mask;
- AgCl's sensitivity to light.

**North American commercial makers for comparison:** BioMed Products (Fair Oaks, CA; offers custom
shapes), In Vivo Metric (Healdsburg, CA), and Cortech Solutions (distributor). BESDATA and Greentek are in China.
Quote status is tracked in `electrode-characteristics/quote_requests.md`.

**When homemade Ag/AgCl makes sense:** only if our tests show clearly less motion artifact than 316L
**and** the Greentek or BioMed quotes come back expensive.

### 5.10 Literature review: stainless/316L, dry Ag/AgCl and sintered Ag/AgCl (2026-11-18)

**How to read this table**
- **NR** = not reported in what we could read.
- **Evidence:** *Full text* = we read the paper's text. *Abstract* = abstract or a search summary of it only.
  *Vendor* = a manufacturer's own specification.
- **"Offset" and "drift" mean two different things** (see §4.3):
  - **Offset** is the DC voltage between two electrodes of a pair.
  - **Drift (polarization over time)** is how that voltage changes over minutes or hours.
- **Impedance numbers are only comparable at the same frequency and settling time.** Most papers
  report neither drift nor offset for dry electrodes on skin.

#### A. Stainless steel (including 316 / 316L)

| Material | Paper | Size | DC offset | Skin–electrode impedance | Polarization / drift over time | Other notes | Evidence |
|---|---|---|---|---|---|---|---|
| 316 stainless **with a sputtered Ti film only** (0° and 60° zigzag films; **no bare-steel electrode tested**); vs gel Ag/AgCl | Rodrigues et al. 2020, *Materials* 13:2135 | Ø16 mm discs, 1.0 mm thick | NR | Ti-coated discs: "same order of magnitude" as the gel Ag/AgCl reference, which tended to about 10 kΩ at higher frequency (measured 10–1000 Hz). No difference between the two film types | NR (recordings only 10 s) | **sEMG**, biceps, 20 subjects, 20 % and 40 % effort. Median SNR at 20 %: Ag/AgCl 19.2 dB vs Ti-coated stainless (60°) 18.3 dB; at 40 %: 22.8 vs 20.7 dB (from a summary of the table; verify). Zigzag films gave higher SNR than plain films. One reusable set was used on all volunteers | Full text (methods); results from a summary |
| Solid 304 stainless vs solid grade 2 titanium | Goyal, Borkholder, Day 2022, *Sensors* 22:8510 | 9 cm² sheet (impedance); 6 and 90 cm² (ECG) | NR | Thigh, 10 Hz: **SS 2.68 vs Ti 2.06 MΩ·cm²** (p = 0.032, 10 subjects). Phantom: SS 2.40 vs Ti 1.70 MΩ·cm² | NR | ECG. More low-frequency (1–40 Hz) noise on SS. Ti better mainly for drier skin (post-hoc split, 5 vs 5). 6 cm² dry electrodes gave no usable ECG in 7 of 10 subjects. 304, not 316L | Full text |
| Myo armband, "medical grade stainless steel" dry electrodes (8 channels) | Pizzolato et al. 2017, *PLoS One* 12:e0186132 (Ninapro DB5) | NR | NR | NR | NR | **sEMG gesture classification**, 41 movements, 10 subjects. Two Myos gave results "comparable" to Delsys Trigno and Cometa. Myo samples at 200 Hz, 8-bit, with its own built-in amplifiers. Grade not stated | Full text (methods); results from a summary |
| Stainless steel (plus platinum, silver, conductive polymer, fabrics) | *Sci. Rep.* 2024, "ECG signal quality in intermittent long-term dry electrode recordings with controlled motion artifacts" | NR | NR | Stainless had the **lowest impedance of the solid materials after 10 min** | NR | ECG. Stainless gave the **best SNR at rest**; platinum was best during movement, stainless second | Abstract |
| Stainless steel (vs disposable wet electrodes) | "The electrical characteristics of some commercial ECG electrodes" (PubMed 621452) | NR | Wet electrodes: median 0.5–4 mV | Wet electrodes: median 1.5–3.25 kΩ | **100 nA DC through stainless → about 0.5 V of polarization in about 25 min** | Classic evidence that stainless polarizes badly under DC current | Abstract |
| Stainless steel, silver, dry AgCl, polyurethane | EMBC 2017, "Performance assessment of dry electrodes for wearable long term cardiac rhythm monitoring: skin-electrode impedance spectroscopy" | NR | NR | **500 kΩ – 1 MΩ** across 1–100 Hz for all four dry types | NR | ECG. Conclusions favoured dry AgCl for trace quality | Abstract |
| Stainless steel vs Ag/AgCl-plated polymer and others (6 dry types, 1 gel) | Popović Maneski et al. 2020, *Biomed. Eng./Biomed. Tech.* 65:405 | NR | Analysed ("junction potentials"); values NR | NR | NR | ECG, 30 s real-life recordings. Overall, dry Ag/AgCl about **3× better than stainless**, the material typical in wearables | Abstract |
| Stainless steel (plus gold, carbon rubber, metallized textile) vs Ag/AgCl hydrogel | Kusche et al. 2019, arXiv 1910.05033 | Same contact area for all types (value NR) | NR | Dry impedance can reach hydrogel levels **or lower** with the right frequency, pressure and contact time; abstract gives no values | NR | Bioimpedance, not biopotential | Abstract |
| Stainless-steel spring probes (with Au, Cu, BeCu) | Liao et al. 2011, *Sensors* 11:5819 (via Fu et al. 2020 review) | 17 spring probes | NR | NR (the review's table cell for this row repeats another paper's text) | NR | EEG. Correlation with wet electrodes 95.26 % (forehead), 91.47 % (top of head) | Review table |

#### B. Dry Ag/AgCl (coated, plated, printed or chlorided; not sintered)

| Material | Paper | Size | DC offset | Skin–electrode impedance | Polarization / drift over time | Other notes | Evidence |
|---|---|---|---|---|---|---|---|
| Ag/AgCl on 99.99 % Ag made three ways: bleach, electroplating, cured ink | Lee et al. 2022, *Front. Electron.* 2:700363 | Bullet shape on 10-gauge Ag wire; contact area NR | NR | Forearm, 3-electrode EIS (time after application NR). **~10 Hz:** bleach 6.2 MΩ, electroplated 6.5 MΩ, ink 4.0 MΩ (gel 0.15 MΩ). **~100 Hz:** 1.7 / 1.9 / 0.89 MΩ (gel 0.033 MΩ) | NR | ECG and EEG (ASSR). Correlation with wet ECG: 75.5 / 84.5 / 90.7 %. Ink performed best. 3 subjects. In 1 M saline the same electrodes were tens to hundreds of Ω, so skin dominates | Full text |
| Dry Ag foil, partly chlorided; dry Ag/AgCl; vs gel Ag/AgCl | Gruetzmann et al. 2007, *Physiol. Meas.* 28:1375 | Ø2 cm, 0.3 mm silver foil | NR. The authors built a passive filter network to suppress slow offset fluctuations | Values only in a figure (axis up to 1,200 kΩ). **Dry Ag/AgCl had the highest impedance of all**: "the chloride isolates in dry condition." In 0.9 % NaCl, Ag/AgCl was lower than gel | NR numerically | ECG. Dry silver showed **less motion artifact** than gel electrodes, consistent with Searle & Kirkup 2000 | Full text |
| One dry electrode (material NR in abstract) vs wet Ag/AgCl vs insulating | Searle & Kirkup 2000, *Physiol. Meas.* 21:271 | NR | NR | NR in abstract | Motion artifact: dry worse at the start of trials; by the end, dry was **8.2 dB lower than wet** | Interference on dry electrodes 40 dB lower than wet | Abstract |
| *Reference, wet Ag/AgCl:* gel electrodes | Chi et al. 2010, *IEEE Rev. Biomed. Eng.* 3:106 | NR | — | Values in a table image (not extractable) | **1/f-like low-frequency drift of the Ag/AgCl offset** (half-cell mismatch) confirmed in 1-hour recordings | Wet Ag/AgCl was the only type noisier than its thermal-noise prediction at low frequency | Full text |

#### C. Sintered Ag/AgCl

| Material | Paper / source | Size | DC offset | Skin–electrode impedance | Polarization / drift over time | Other notes | Evidence |
|---|---|---|---|---|---|---|---|
| Reusable sintered Ag/AgCl (vs 5 other reusable types, 6 disposable Ag/AgCl, 9 gels) | Tallgren et al. 2005, *Clin. Neurophysiol.* 116:799 | NR | Values NR in abstract | NR | **Best DC stability** of all reusable types; others showed polarization, baseline drift and low-frequency noise | Slow-EEG (DC) recording, **with gel**. 7 of 9 gels contained enough chloride, "a prerequisite for DC stability" of Ag/AgCl. So the advantage depends on an electrolyte | Abstract |
| Sintered Ag/AgCl discs EC-DC-AGD8 / AGD24 | Cortech Solutions product page; same figures in a Harvard Apparatus pellet datasheet | Ø8 × 1 mm and Ø24 × 1 mm | **180 µV** between a matched pair | NR | **25 µV/h** | Measured **in 0.9 % saline**, not on skin. Noise 1 µVpp (0.1–1 kHz) | Vendor |
| BESDATA pre-wired sintered AgCl | Shenzhen Besdata Technology (MedicalExpo listing) | Disc or pillar (sizes NR) | **≤ 150 µV** | ≤ 25 Ω·cm² at 10 Hz (in electrolyte, not skin) | **≤ 25 µV/h** | Vendor, test conditions not stated | Vendor |
| Sintered Ag/AgCl **used dry on skin** | — | — | — | — | — | **No published measurement found** of offset, drift or impedance | — |

#### What this means for us
1. **Nobody we found has measured DC offset or drift for 316L or sintered Ag/AgCl used dry on skin.**
   Our protocol (§10, `electrode_testing_protocol.md` §3) would produce exactly that data. That is a
   real gap, and could be part of the paper's contribution.
2. **Sintered Ag/AgCl's famous figures (≈ 150–180 µV offset, 25 µV/h drift) are measured in saline.**
   On dry skin the skin itself dominates (Lee 2022; Gruetzmann 2007), and Tallgren ties the DC stability
   to a chloride electrolyte. Expect the dry advantage over 316L to be **smaller than the datasheets
   suggest**, which is consistent with the mixed head-to-head results in §5.2.
3. **Thin Ag/AgCl coatings used dry can be worse than bare metal.** The chloride layer insulates when
   dry (Gruetzmann), and coated dry Ag/AgCl measured 4–6.5 MΩ at 10 Hz (Lee). Avoid coated or plated
   Ag/AgCl for a dry, two-year product.
4. **Stainless steel polarizes under DC current** (about 0.5 V after 25 min at 100 nA). Design
   implications:
   - **don't use DC lead-off current injection** (6–24 nA) on 316L electrodes;
   - keep any DC current through them to picoamps (buffer bias current is fine, §9.4);
   - prefer AC or firmware-based lead-off detection.
5. **Dry impedance on skin is typically 0.5–6 MΩ at 10 Hz and falls with frequency, area and settling
   time.** Large Ti-coated stainless discs (16 mm) can approach gel levels; bare stainless has not been
   measured that way. This supports the 100 Hz impedance
   spec in §3 and the active-electrode plan in §9.

### 5.11 Keeping 316L polarization low, and depolarizing an electrode (2026-11-18)
316L is polarizable (§4.3), and nothing will make it behave like Ag/AgCl. Polarization shows up
in three ways, and each has its own fix:

| Symptom | Cause | Main fix |
|---|---|---|
| **DC offset** between the two electrodes of a pair | The two surfaces aren't identical, so their half-cell potentials differ | Make every electrode's surface the same (items 2–4 below) |
| **Slow drift** of that offset over minutes to hours | The passive film and the sweat layer under the electrode are still changing | Condition the electrodes and let them settle (items 4, 6) |
| **Motion artifact** (sudden jumps) | Movement disturbs the charge layer at the surface and the skin under it | Stable contact pressure and more area (items 5, 7) |
| **Large polarization (hundreds of mV)** | DC current forced through the electrode | Never push DC current through it (item 1) |

**Why 316L can't be "depolarized" for good.** Ag/AgCl has a reversible reaction (Ag ⇌ AgCl + e⁻),
so charge crosses its surface easily and its potential stays put. 316L is covered by a thin chromium-oxide
**passive film**, which is what makes it corrosion-resistant. Charge can barely cross that film, so it piles
up at the surface like on a capacitor, and the voltage moves whenever current flows, the electrode moves, or
the sweat changes. No coating or treatment gives steel a reversible reaction, so the goal is to **avoid
polarizing it**, **drain any charge that builds up**, and **filter out what's left**.

#### How polarizable 316L is: numbers

| Quantity | 316L / stainless | Ag/AgCl | Source / evidence |
|---|---|---|---|
| Charge-transfer resistance in salt water (how hard it is for charge to cross the metal surface) | **3.2–51 kΩ·cm²**, falling with immersion time | Sintered: **≤ 25 Ω·cm²** at 10 Hz | 316L: injection-molded 316L in 3 % NaCl (full text not read). Ag/AgCl: BESDATA (vendor). **316L ≈ 130–2,000× more polarizable** |
| Surface (double-layer) capacitance in salt water | **19.6–31.6 µF/cm²** | — | Same 316L study |
| On skin, dry, fitted to the R_s + R_d ∥ C_d model of §4.2 | Ø14.2 mm stainless disc: R_d **3.29 MΩ**, C_d **4.9 nF** (time constant 16 ms, corner ≈ 10 Hz) | Ø1 cm **gel** Ag/AgCl: R_d **216 kΩ**, C_d **18.9 nF** (4 ms, ≈ 39 Hz) | Albulbul 2016 (full text): forearm, 5 subjects, no skin prep. Stainless R_d about 15× higher. The paper's per-area columns are internally inconsistent, so use the raw values |
| DC current → polarization | **100 nA → ≈ 0.5 V in ≈ 25 min** (acts like ≈ 5 MΩ) | — | PubMed 621452 (abstract) |
| Offset stability and drift | Stainless: "substantially higher low-frequency noise and OCP drift rate" (no values in the abstract) | Sintered: ≈ 150–180 µV offset, **≈ 25 µV/h** drift in saline | Alves et al. 2026, *Coatings* 16:781 (abstract); Harvard Apparatus / Cortech / BESDATA (vendor) |
| Temperature | Polarization resistance at 40 °C ≈ half its 20 °C value (0.9 % NaCl) | — | Hunedoara 2015 (abstract) |

**What that means for our Ø6 mm dome on skin** *(model)*. Scaling the Albulbul stainless values by area
(0.283 cm² vs 1.58 cm²) gives about **18 MΩ ∥ 0.9 nF** (the same 16 ms time constant). Below about 10 Hz the
electrode looks mostly resistive, so a DC current I produces a steady offset of about I × 18 MΩ:

| DC current source in our system | Current | Steady offset on one electrode *(model)* |
|---|---|---|
| Active-electrode op-amp bias (§9.3) | 5 pA | **0.09 mV**: harmless |
| ADS1298 input bias, typical / max (0–70 °C) | 200 pA / 1 nA | **3.7 / 18 mV**: tolerable |
| ADS1298 DC lead-off, lowest setting | 6 nA | **110 mV** |
| ADS1298 DC lead-off, highest setting | 24 nA | **440 mV**: beyond the **±400 mV** input range at gain 6 |

Treat these as order-of-magnitude. Skin, sweat and contact pressure change R_d by large factors. They are
the quantitative reason for item 1 below.

**Design and handling measures, roughly in order of importance:**
1. **No DC current through the electrodes.** 100 nA of DC polarized stainless by about 0.5 V in
   25 minutes (§5.10A). Keep electrode currents at picoamps:
   - no DC lead-off (6–24 nA) and no pull-up lead-off;
   - the ADS1298's **AC lead-off** has no net DC, but its frequency is f_DR/4 (datasheet §9.3.1.7.4.2),
     which is 250 Hz at 1 kSPS, **inside the sEMG band**. Usable only at ≥ 4 kSPS (1 kHz excitation) with
     a digital filter. With active electrodes, lead-off is done in firmware anyway (§9.6);
   - for impedance tests, ≤ 50 mV AC test level and DC bias off (§10.1).
2. **Make every electrode's surface the same.** Same alloy lot (one mill certificate), same machining
   run, same finish batch. Electropolishing gives the most uniform surface (§5.12). Build each pair from
   electrodes of the same batch.
3. **One metal everywhere, and seal the back.** All 33 electrodes are 316L, and no other metal touches sweat
   (§5.6). Two metals in sweat form a battery: that's a fixed offset plus corrosion.
4. **Condition (pre-age) new electrodes before first use** *(est., common practice for Ag/AgCl, untested
   on our 316L)*:
   1. after finishing, tie all electrodes of a batch together with a bare 316L or titanium wire, so they
      are electrically shorted;
   2. soak them together for **24 h** in 0.9 % saline (9 g NaCl per litre of distilled water) or artificial
      sweat (EN 1811 recipe);
   3. rinse in distilled water, dry, and **store shorted together**;
   4. check: pair offset measured in saline should fall to a few mV. Compare conditioned and unconditioned
      pairs in the §10.1 offset test to see whether this step is worth keeping.
   
   Why it should help: shorting makes all surfaces reach the same potential while their passive films
   finish forming, so they start out matched. For Ag/AgCl, storing electrodes in 0.9 % NaCl **with their
   leads shorted** gave the lowest offsets and best stability (Tassinary et al. 1990). Applying this to 316L
   is our extrapolation. Corrosion studies also let 316L settle for about 1 h at open circuit before
   measuring, because the passive film keeps changing at first.
5. **Stable mechanics.** A constant spring force, a dome that presses slightly into the skin, and a snug
   strap. A thesis on dry-electrode motion artifact (Cömert, Tampere) found that **trapping the skin under the
   electrode** reduces artifact, and that **mounting force affects it**. Equal force on all electrodes also
   reduces mismatch (§5.8).
6. **Let it settle.** Dry electrodes are noisiest in the first minutes. Searle & Kirkup found dry electrodes
   worse than gel at the start of a trial but 8.2 dB better by the end. Plan a 2–5 min settle before
   calibration.
7. **More area** *(est.)*. A larger surface has a larger double-layer capacitance, so the same disturbance
   of charge gives a smaller voltage jump (ΔV = ΔQ / C). Another argument for the square head (§5.13).
8. **Keep cleaning consistent.** Mild soap, water, rinse, air dry. **No bleach or chlorine cleaners**
   (chlorides pit stainless) and no abrasive pads (they scratch away the passive film unevenly).
9. **Let the electronics tolerate what remains.** The input is DC-coupled with a ±400 mV range at gain 6
   (§4.3), so offsets of tens of mV are fine. A 20 Hz digital high-pass removes the slow drift and most
   motion artifact: De Luca et al. 2010 recommend a Butterworth high-pass with a **20 Hz corner** for sEMG,
   and Noraxon suggests raising it to **30–50 Hz** for high-motion tasks, at some cost to low-level muscle
   signal. The active-electrode op-amp must have rail-to-rail input, and RLD must hold the body at
   mid-supply (§9.4).
10. **Coatings (not for V1).** TiN, iridium oxide or PEDOT coatings lower polarization a lot, but a coating's
    2-year wear on skin is the risk. Coapt's cleared products use bare 316L. Revisit only if tests show bare
    316L is not good enough. The titanium-film option, its cost and what it takes are in §5.15.
11. **Optional in-circuit discharge ("baseline restore") switch** *(est., not yet designed)*. A low-leakage
    analog switch across each pair's inputs, or from each input to the RLD reference, briefly closed at power-up
    or after a channel saturates. It drains charge that has built up on the electrodes and re-centres the
    baseline, the same idea stimulator circuits use when they short electrodes between pulses. Requirements:
    - the switch's off-state leakage must stay at picoamps (it adds DC current, see the table above);
    - its off-capacitance counts against the common-mode capacitance budget (§7.4);
    - close it only while not recording.

    Decide after the §10.1 offset and drift tests show whether slow baseline recovery is actually a problem.

**Depolarizing an electrode that is already polarized** (e.g., after DC lead-off, a 1 V LCR test, or
when one electrode reads a much larger offset than the rest) *(est.)*:
1. Disconnect it from the circuit.
2. Short it to its partner (or to the whole batch) and soak them together in 0.9 % saline for 30 min to a
   few hours, until the pair offset in saline is a few mV.
3. Rinse in distilled water and dry.
4. If the surface is scratched, stained or rusty, clean and **re-passivate** it (§5.12) first, then
   condition it again.

Don't try to "cancel" polarization by passing a reverse current. It's hard to get right and easily
leaves the electrode worse than before.

### 5.12 Surface finish: is 316L passivated or electropolished, and how to make it so (2026-11-18)
**Short answer: not unless we ask for it.**
- All stainless steel forms a thin chromium-oxide film in air by itself. That's not the same as being
  **passivated**. Machining smears free iron from the tools into the surface and exposes sulfide inclusions,
  and cutting oil stays behind. That surface can show rust spots, releases more nickel, and varies from
  part to part, which is exactly what we don't want for matched half-cell potentials (§5.11).
- **Rod as bought** is "cold finished, annealed" (e.g., the Speedy Metals listing in §15). It's not passivated.
- **CNC services** deliver parts as-machined unless a finish is selected. Xometry lists both passivation
  and electropolishing for stainless; confirm in the quote.
- Our drawing currently says "passivated **or** electropolished". Unless we name one and its standard, the
  shop chooses, or does nothing.

**The two treatments**

| | Passivation (chemical) | Electropolishing (electrochemical) |
|---|---|---|
| What it does | An acid bath dissolves free iron from the surface and lets a chromium-rich oxide film form | The part is the anode in an acid bath. Current dissolves a thin surface layer, peaks first. It passivates at the same time |
| Standard | **ASTM A967** (methods Citric 1–5, Nitric 1–5), ASTM A380, AMS 2700 | **ASTM B912** (passivation by electropolishing) |
| Dimensions | No change | Removes a few to ~25 µm *(typical, confirm with the finisher)*. Fine M2 threads can loosen: a uniform removal t shrinks the thread's pitch diameter by about 4t |
| Roughness (Ra) | Unchanged. Burrs stay | Smoother, burrs and embedded particles removed |
| Uniformity between parts | Good | Best (removes the machined skin itself) |
| Cr/Fe ratio at the surface | Raised above bulk (bulk ≈ 0.25). One vendor says chemical passivation exceeds 1.0 | Raised. Sources disagree on whether it beats chemical passivation |
| DIY? | **Yes**, with citric acid (below) | Possible, but uses hot concentrated phosphoric/sulfuric acid and a high-current supply. Outsource |
| Cost | Cents per part in batches *(est.)* | More than passivation; quote needed |

**Recommendation**
- **Prototypes:** passivate them ourselves with citric acid (below).
- **Production:** electropolish per ASTM B912, optionally followed by citric passivation per ASTM A967
  (electropolishing comes first). Mask the M2 stud or ask the finisher to limit removal on it.

**Wording for the drawing and purchase order** (replaces "passivated or electropolished"):
> MATERIAL: 316L stainless (UNS S31603), bar per ASTM A276, mill certificate required. 303 not acceptable.
> FINISH: Electropolish per ASTM B912. Skin face Ra ≤ 0.8 µm after finishing. Protect M2 thread from
> electropolishing, or gauge thread after finishing. Supply a certificate of conformance.
> ALTERNATE FINISH (prototypes): Passivate per ASTM A967, Citric 2, verified by the high-humidity test.

**DIY citric-acid passivation (follows ASTM A967 Citric 2 / Citric 3)**

*You need:* a glass or polypropylene beaker, a hot plate with a thermometer (or a sous-vide water bath),
citric acid powder, distilled water, a plastic basket or nylon thread to hold the parts, plastic tweezers,
nitrile gloves and safety glasses. An ultrasonic cleaner helps. About $50–150 in total *(est.)*, and the
per-part cost is effectively zero.

1. **Finish all machining, deburring and polishing first.** Any abrasion after passivation removes it at that spot.
2. **Degrease:** warm water with lab detergent (e.g., Alconox), 10 min, ultrasonic if available. Rinse in
   distilled water. *Water-break test:* water should sheet evenly over the part without beading. If it beads,
   clean again.
3. **Make the bath:** 4–10 % citric acid by weight. 70 g per litre of distilled water (7 %) is a good middle.
4. **Immerse,** with the parts not touching each other:
   - **Citric 2:** 49–60 °C for **at least 10 min** (we suggest 20–30 min);
   - or **Citric 3:** 21–49 °C for **at least 20 min**. Room temperature works, so no heater is needed. Use 30–60 min.
5. **Rinse straight away** in distilled water, twice. Don't let the acid dry on the parts.
6. **Dry,** then leave them in clean air for about 24 h before use *(est.)* so the film finishes forming.
7. **From here on, handle with gloves and plastic tweezers only.** Steel tweezers or tools put free iron
   back on the surface.
8. **Verify one or two parts per batch** (ASTM A967 tests):
   - *water immersion:* 1 h in distilled water, then 1 h drying in air, repeated for 24 h, and no rust spots;
   - or *high humidity:* 24 h at 35 °C and 95 % relative humidity, and no rust.
9. Then condition the batch as in §5.11 item 4.

Citric acid is mild, but wear glasses and gloves. Don't try DIY nitric-acid passivation.

### 5.13 Why round, and the 6 × 6 mm square option (2026-11-18)
**Why the draft is round:** it's turned from round rod in one lathe setup, it has no corners to dig into
the skin, it doesn't care which way it is rotated when screwed onto its M2 stud, and its dome presses evenly
all round.

**Is 6 × 6 mm valid? Yes.**
- **SENIAM:** 6 mm along the fibers is ≤ 10 mm. Even the diagonal (8.5 mm) is under 10 mm.
- **Pitch:** a 6 mm square is exactly as wide as Ø6, so it fits wherever Ø6 fits. At 16 per ring on a
  160 mm wrist (10 mm pitch), the gap between neighbours is 4 mm, and with a square that gap is even along the whole
  edge. At 32 per ring (5 mm pitch) neither fits.
- **Wrist curvature:** across 6 mm on a 160 mm wrist (radius 25.5 mm), the skin curves away by only
  0.18 mm, so the dome takes care of it.
- **It doesn't fit the current 3.2 / 4.8 mm sleeve bores either** (same as Ø6, §13).

**The main gain: 27 % more face area for the same width.** A square fills the space between neighbours that
a circle leaves empty.

| Head | Face area | Area vs Ø6 | Impedance (∝ 1/area) | Noise (∝ 1/√area, Huigen) |
|---|---|---|---|---|
| Ø6 (current draft) | 28.3 mm² | 1.00 | 1.00 | 1.00 |
| **6 × 6 mm square** | **36.0 mm²** (35.8 with 0.5 mm corner radii) | **1.27** | **0.79 (−21 %)** | **0.89 (−11 %)** |
| 1/4" square bar as-is (6.35 × 6.35 mm) | 40.3 mm² | 1.43 | 0.70 | 0.84 |
| Ø8 | 50.3 mm² | 1.78 | 0.56 | 0.75 |
| 8 × 8 mm square | 64.0 mm² | 2.26 | 0.44 | 0.66 |

The fair comparison is **at equal width**: 6 × 6 beats Ø6, and 8 × 8 beats Ø8, by the same 27 %. If the pitch
allows 8 mm, Ø8 still has more area than a 6 mm square. The impedance and noise columns are *(model)*:
they assume the whole face touches the skin and that Huigen's gel rule carries over to dry contact.

**The catch: with the current R9 dome, the square's corners don't touch the skin.** A dome drops away from its
centre with distance r as R − √(R² − r²) *(model, geometry only)*:

| Head and dome | Drop at the edge midpoint (r = 3 mm) | Drop at the corner (r = 4.24 mm) | Skin must be pressed in by... |
|---|---|---|---|
| Ø6, R9 dome (draft) | 0.51 mm | — | 0.51 mm for full contact |
| 6 × 6, R9 dome | 0.51 mm | **1.06 mm** | 1.06 mm for the corners to touch |
| **6 × 6, R18 dome** | 0.25 mm | **0.51 mm** | 0.51 mm, the same as the Ø6 draft |

Under light pressure the contact patch of a dome is roughly a circle of radius √(2·R·depth), whatever the
outline. With R9 at 0.3 mm depth, that's a Ø4.6 mm patch (17 mm²) for *both* shapes. So **a square head only
pays off with a flatter dome, about R18**, which gives it the same 0.51 mm corner drop the Ø6 has at its edge.

**Recalculating with the 6 × 6 mm square (R18 dome, full contact)**

*Expected impedance (§5.8 redone).* The 16 mm Ti-coated discs in Rodrigues 2020 (201 mm²) were about
10 kΩ at higher frequency (bare 316L is probably somewhat higher, §5.8). The square has 5.6× less area (Ø6: 7.1×), so expect **≥ 56 kΩ** instead of ≥ 71 kΩ, and more
until the skin settles. It's still tens to hundreds of kΩ at 60 Hz.

*Mismatch.* If ΔZ also scales with 1/area *(assumption)*, the square's ΔZ is 0.79× what a Ø6 would give on the
same skin. The §5.8 planning range of 20 kΩ to a few hundred kΩ becomes **≈ 16 kΩ to a few hundred kΩ**.

*CMRR (§7.4 redone).* 1/0.785 → **+2.1 dB at every point**. System CMRR at 60 Hz with 20 dB of RLD *(model)*,
for skin on which a Ø6 would show ΔZ = 100 kΩ or 200 kΩ:

| Front end | Ø6, ΔZ 100 kΩ | **Square, ΔZ 78.5 kΩ** | Ø6, ΔZ 200 kΩ | **Square, ΔZ 157 kΩ** |
|---|---|---|---|---|
| Current 620 pF | 52 ✗ | 54 ✗ | 46 ✗ | 48 ✗ |
| No external cap (chip's 20 pF) | 83 ✗ | 85 ✗ | 76 ✗ | 78.5 ✗ |
| Active electrode, 4 pF (OPA2333) | 96 ✓ | 98.5 ✓ | 90 ✗ | 92.5 ✗ |
| Active electrode, 3 pF | 99 ✓ | 101 ✓ | 93 ✗ | **95.0 ✓ (marginal)** |
| Active + guard/bootstrap, 1 pF | 109 ✓ | 111 ✓ | 103 ✓ | 105 ✓ |

Largest ΔZ that still meets 95 dB (front end ≥ 75 dB) is 157 kΩ with a 3 pF buffer, 118 kΩ with 4 pF and
472 kΩ with 1 pF. These limits are the same for both shapes. The square just keeps ΔZ under them on worse skin:
with 3 pF it passes on skin where a Ø6 would show up to **200 kΩ**, instead of 157 kΩ.

*Material and cost.*

| | Ø6 × 4 mm head | 6 × 6 × 4 mm head |
|---|---|---|
| Head volume | 113 mm³ | 144 mm³ |
| 316L (8.0 g/cm³) | 0.90 g | 1.15 g. Still cents; square bar costs more per foot than round *(est.)* |
| Fine silver (§5.4) | 1.19 g ≈ $1.89 | 1.51 g ≈ $2.40 |
| Sintered Ag/AgCl pellet, 2 mm thick (§5.9) | 0.33 g ≈ $2.00 | 0.42 g ≈ **$2.52**, plus silver wire |
| Pellet pressing force at 10 MPa | 283 N | **360 N** (37 kg) |
| Blanks from one 12" × 12" sheet (§5.9) | over 1,000 discs | ≈ 1,800 squares on a 7 mm grid *(est.)*. Cut with a shear, no disc cutter needed |

**What changes in making and mounting it**
- **Machining:** turn it from **square bar** held in a square collet or 4-jaw chuck. The dome and the stud are still
  lathe operations, so the cost should be close to the round part's *(est.)*. Milling a square from round rod
  would cost more. 6 mm square 316L bar is less common than **1/4" (6.35 mm)**; using 1/4" bar as-is gives
  40.3 mm² and leaves the sides untouched.
- **Corners:** round the corners in plan view (R0.5–1 mm) and keep the 0.5 mm edge round, or the corners will
  mark the skin.
- **Orientation:** a square head must line up with the ring, but an M2 stud screwed in can stop at any angle.
  Seat the head in a **square pocket** in the sleeve module (that also stops it turning), and tighten a nut
  from behind instead of turning the head.
- **Pressure:** the same spring force over 27 % more area is 21 % less pressure, and dry-electrode impedance
  rises as pressure falls (Kusche). To keep the same pressure, raise the spring force by about 27 %, or accept
  that part of the gain is lost.
- **Sheet route:** flat squares are easy. Doming a square blank in a dapping block wrinkles the corners, so
  keep sheet squares flat or only gently curved.

**Verdict.** 6 × 6 mm is valid and, with an R18 dome, probably slightly better: about 21 % lower impedance,
11 % lower noise and +2 dB CMRR *(model)*. That gain is modest and depends on the skin really reaching the corners, so
**let the measurement decide**: machine a few of each (Ø6/R9 and 6 × 6/R18) and compare |Z| and ΔZ in the
§10.2 test. If the square measures ≥ 15 % lower ΔZ, switch the design. The round part remains the draft
in `make_electrode.py` until then.

### 5.14 Coapt's 316L electrodes: what the FDA filings actually say (2026-11-20)
Coapt (Chicago) makes **COMPLETE CONTROL**, a pattern-recognition controller for upper-limb myoelectric
prostheses. Its electrodes sit dry in the prosthetic socket, against the skin of the residual limb. Two of them are FDA-cleared, and both 510(k) summaries name **316L** as the skin-contact metal.

| | Dome Electrode | ControlSeal Electrode (ELSB) |
|---|---|---|
| 510(k) | **K190416**, cleared 2019-04-04 (abbreviated 510(k)) | **K223605**, cleared 2022-12-30 (special 510(k)) |
| Predicate | Technomed Cup Electrode, K072016 (gold or silver, EEG/EMG/EP) | Coapt's own Dome Electrode, K190416 |
| Class / code | Class II, 21 CFR 882.1320 (cutaneous electrode), product code GXY, **prescription use** | Same |
| Indication | "non-invasive use with recording and monitoring equipment of Electromyography (EMG)" | Same |
| Contact | "316L Stainless Steel Dome Electrode" | "316L Stainless Steel ControlSeal Electrode Dome" |
| Size | Ø9.525 mm (3/8"), "surface area 2.80 cm²", semi-spherical | Ø9.906 mm, 2.73 cm²; GUDID lists a standard and a large size |
| Mounting | 4-40 threaded stud, stainless nut, flat washer and split lock washer | 2-56 passivated 18-8 stainless screw, tooth lock washer, protective cap, conducting ring terminal, **Buna-N O-ring** (the "seal") |
| Biocompatibility | Tested: ISO 10993-5 cytotoxicity, ISO 10993-10 sensitization and irritation. Classed as prolonged skin contact | No new tests. Same material and "passivation standard" as the Dome, and "there have not been any adverse events in relation to biocompatibility reported" for the Dome |
| Performance tests listed | Mechanical fit, voltage continuity, **signal detection**, validation with COMPLETE CONTROL — all "Pass" | The same plus mechanical strength, **sealing**, and validation with COMPLETE CONTROL Gen2 and the Coapt Evaluation Kit |
| Clinical data | None required | None required |
| Why 316L (their words) | "reusable, biocompatible, low-cost EMG surface electrode" | Same, plus "stainless steel is widely used in the prosthetic industry" |

**What this proves and what it doesn't**
- **It proves:** 316L passed the three biocompatibility tests we will also need. A 316L EMG dome has been
  sold for about 7 years with no reported biocompatibility adverse events (by Coapt's 2022 statement).
  The O-ring "ControlSeal" redesign shows that **sealing the back from sweat** mattered enough to Coapt to
  re-file, which matches our §5.6 rule.
- **It doesn't prove signal quality.** The filings report pass/fail only. There are no impedance, noise,
  offset or SNR numbers, and the "electrode resistivity" row compares bulk-metal resistance to skin, which
  says nothing about the interface.
- **Their electrode is bigger than ours.** Ø9.5–9.9 mm against our Ø6 dome: about **2.5× the projected
  area** (0.71 vs 0.28 cm²). Small dry electrodes are noisier (§5.7), so their precedent doesn't cover our
  size. In Goyal 2022, 6 cm² dry electrodes failed for 7 of 10 people while 90 cm² worked, so area matters a
  lot on dry skin.
- **Prescription use, prosthetic socket.** A socket presses the dome into skin that is often sweaty. A
  bracelet has less pressure and drier skin, which is the harder case.

### 5.15 Option: 316L with a titanium coating (2026-11-20)
**What it is.** A thin film of titanium metal deposited on the finished 316L dome by physical vapour
deposition (PVD), usually magnetron sputtering in a vacuum chamber. The steel gives the shape and
strength; the skin touches titanium. It's the only configuration with published sEMG data close to gel
Ag/AgCl (Rodrigues 2020, §5.2).

**Why it might help**
- Titanium had **about 23 % lower skin impedance** than stainless at 10 Hz and less low-frequency noise,
  mainly on drier skin (Goyal 2022, solid metals). The authors suggest titanium's native oxide (TiO₂) has a
  higher permittivity, so the electrode–skin interface has more capacitance.
- In Rodrigues, the **porous "zigzag" film** (sputtered at 60°) gave higher SNR than a plain film. Surface
  structure, not just the metal, helped.
- The skin sees no nickel while the film is intact.

**Why it is not the default**
- **Durability is the big unknown.** Rodrigues reports no adhesion or wear test. A worn spot exposes steel,
  and then each electrode becomes a mixed Ti/steel surface with its own offset (§5.6, "one material
  everywhere").
- **Ti is still polarizable.** It doesn't fix DC offset or drift the way Ag/AgCl would *(est.)*.
- **Regulatory precedent is lost.** A coated electrode is a new skin-contact material: Coapt's 316L history
  no longer covers it, and biocompatibility testing must be done on the coated part.
- **Extra supplier and process step** between the machine shop and assembly.

**How Rodrigues made theirs** (for reference): custom DC magnetron sputtering system, base pressure
3 × 10⁻⁴ Pa, argon at 0.35 Pa, current density 75 A/m², 99.99 % Ti target (200 × 100 × 6 mm). The
substrates were cleaned in ethanol and then plasma-activated in a low-pressure plasma unit. The zigzag
films used a glancing-angle deposition (GLAD) holder that tilts the part. The film thickness is only in a
figure, not the text.

#### Ways to get it done

| Route | Up-front cost | Cost per batch / part | Equipment we need | Turnaround | Know-how needed |
|---|---|---|---|---|---|
| **A. Commercial PVD shop** (TiN or Ti) | ≈ 0; maybe a fixture charge | One shop publishes a **$25 minimum** (Surface Solutions); others say sample lots are "prohibitively expensive". Per part at volume: cents *(est.)* | None | 1–3 weeks *(est.)* | Low–medium: write a spec (coating, thickness, mask the thread, pre-polish, adhesion test such as a Rockwell indent per VDI 3198 *(est.)*). Most shops sell **TiN**, not pure Ti; ask |
| **B. University cleanroom sputter tool** | Training and access fees | **$40–105/h** tool time for external users (Boston College $95/h commercial; U. Florida $105/h commercial), plus staff time $55–100/h. A batch of ~100 domes in one half-day run *(est.)* | None; we bring a fixture | Days, once trained | Medium–high: vacuum practice, tool training, a Ti recipe, a fixture that holds 100 domes face-up and masks the threads. Zigzag (GLAD) films need a tilting holder that most shared tools lack, so expect a plain (0°) film. Local candidates: Polytechnique Montréal and McGill cleanrooms *(not checked)* |
| **C. Our own sputter coater** | Chinese desktop DC magnetron units list at **$1k–6.5k**, quality unknown. A turbo-pumped lab coater (Quorum Q150T ES) is **AU $61k** (≈ US $40k *(est.)*), and Ti support isn't confirmed | Ti target + argon; tens of dollars per run *(est.)* | Coater with **turbo pump** (Ti oxidizes, so it needs a high vacuum), argon, a thickness check | Weeks–months to set up | High: as B, plus maintenance and process development. **Not worth it for V1** |
| **D. Skip the coating: solid grade 2 titanium** | ≈ 0 | 1/4" grade 2 Ti rod from **$21.33** (Alcobra; length not stated) — still well under $1 of metal per part *(est.)*. Machining costs more than 316L (Ti is harder on tools) *(est.)* | None (CNC shop) | Same as the 316L quote | Low: just a different material on the drawing |

**Recommendation.** Keep bare 316L for V1, but **test titanium in the same A/B run (§5.16)** using
solid-Ti parts. If titanium clearly wins on our board, **solid titanium (route D) beats Ti-coated 316L for a
2-year product**: no film to wear through, nickel-free all the way through, and it's what Ottobock uses
in its 13E200 myoelectric electrode (pure titanium contacts, per Ottobock). Choose Ti-coated 316L only if
solid-Ti machining quotes come in far above 316L, and then only after a wear test (e.g. thousands of
skin-pad rub cycles in artificial sweat, then re-measure offset) *(est.)*. If we ever want the porous
zigzag film, route B with a GLAD holder is the only path, and that's a research project, not a product step.

### 5.16 Ways to confirm 316L is usable before the CNC order (2026-11-20)
No paper measures bare 316L for sEMG (§5.2), so the evidence has to come from other directions.

**1. What already exists (no work needed)**
- **Coapt:** 316L domes are FDA-cleared for EMG and have shipped since 2019 (§5.14). That covers safety and
  "signal detection", not quality numbers.
- **Myo armband:** "medical grade stainless steel" dry electrodes, used in the Ninapro DB5 dataset. Two
  Myos classified 41 hand movements about as well as Delsys Trigno and Cometa (Pizzolato 2017; "Comparable
  classification results are obtained with three acquisition setups including the Delsys Trigno, the Cometa
  Wave and the affordable setup composed of two Myo armbands"). This is the closest match to our use: a dry
  stainless bracelet with an amplifier at each electrode, as in our §9 plan. Caveats: grade unknown,
  200 Hz/8-bit sampling, and the per-setup accuracies came from a summary (verify).
- **Ninapro DB5 is public** (Ninapro repository / Zenodo). We could download it and compute the noise floor
  and SNR of a dry stainless sEMG system ourselves, giving us a target for our own recordings.

**2. A cheap A/B test with stand-in electrodes (days, < $50)**
- **Body-jewelry "half balls"** are threaded hemispheres sold in **316L ASTM F138 implant-grade
  stainless**, 5–6 mm diameter, for about **$0.29 each** (Painful Pleasures). That's almost our Ø6 dome in
  our alloy, ready-made. A threaded jewelry bar makes the lead. Titanium versions (usually grade 23
  Ti-6Al-4V ELI) are sold the same way *(est.)*, which gives the Ti comparison for §5.15 too.
- Differences from our part: a hemisphere (R3) is more curved than our R9 dome, so it touches less skin.
  Treat the results as a lower bound.
- **Test set**, each as a bipolar pair over the same muscle at the same time (adjacent pairs on the
  clamshell board): 316L half balls, Ti half balls, 316 snap studs, gel Ag/AgCl (reference), and sintered
  Ag/AgCl used dry.
- **Measure** with the existing protocol (§10.1, §10.2): impedance at 10 and 100 Hz after 0, 5 and 15 min;
  pair offset and drift over 30 min; resting noise RMS; SNR at 20 % and 40 % effort (the same protocol as
  Rodrigues, so we can compare with their 19.2 / 18.3 dB); a tap test for motion artifact; and gesture
  classification on a short Ninapro-style protocol.
- **Proposed pass mark for 316L** *(est.)*: after 5 min settling, SNR within 3 dB of gel Ag/AgCl, offset
  inside ±100 mV, and gesture accuracy within a few points of Ag/AgCl.

**3. Bench tests without skin**
- **Saline pair test:** two 316L parts in 0.9 % NaCl; log offset and drift for 24 h against a sintered
  Ag/AgCl pair. This removes skin variation and directly checks the §5.11 conditioning claim.
- **Artificial sweat soak** (ISO 3160-2 type solution at 37 °C, several weeks): watch for pitting, colour
  change and offset change. A quick look at corrosion and the 2-year question *(est.)*. EN 1811 nickel
  release needs an outside lab.

**4. Benchmark against the cleared product**
- Buy a few **Coapt Dome or ControlSeal electrodes** and run them in the same A/B test. If our dome
  matches theirs on our board, Coapt's precedent applies to us much more directly. They are sold through
  prosthetics distributors (Fillauer lists the ControlSeal domes), so a clinic account may be needed
  *(est.)*.
- Optional: search the FDA MAUDE adverse-event database for Coapt electrodes (not done yet).

---

## 6. The input filter problem

### 6.1 What the filter was meant to do
The 2 kΩ + 620 pF on each lead is an **anti-aliasing low-pass filter**: it should remove signals near
the ADS1298's modulator rate before they get sampled. The design intent was a corner at
**256 kHz**, the LP-mode modulator rate. Three issues with that:
1. The values actually give 1/(2π·2 kΩ·620 pF) = **128.4 kHz**, not 256 kHz (the audit agrees).
2. A corner placed *at* the modulator rate only attenuates by 3 dB there.
3. The firmware runs **HR mode**, where the modulator rate is **512 kHz**.

### 6.2 What was missing from the calculation
f = 1/(2π·R·C) is correct, but **R must be everything between the signal source and the
capacitor**:
- With a signal generator (≈ 0 Ω output), R = 2 kΩ.
- With an electrode on skin, **R = Z_electrode + 2 kΩ**, and Z_electrode is 50–500× larger than
  2 kΩ.

```
 skin ──[ Z_electrode ]──[ 2 kΩ ]──┬── ADS1298 input
                                   = 620 pF
                                   │ AGND
```

| Source impedance (treated as a resistor) | Corner frequency |
|---|---|
| 0 Ω (signal generator) | **128.4 kHz**: the design value |
| 100 kΩ | **2.5 kHz** (kilohertz) |
| 1 MΩ | **256 Hz**: inside the 20–500 Hz sEMG band |

This is the worst case. A real electrode's impedance falls with frequency (§4.2), so the actual
loss is smaller. Using an R ∥ C electrode model *(illustrative values)*:

| Electrode model | Signal kept at 250 Hz, 620 pF | Signal kept at 250 Hz, 47 pF |
|---|---|---|
| Gel-like (R_p 20 kΩ ∥ C_p 50 nF) | 99 % | 100 % |
| Good dry (200 kΩ ∥ 10 nF) | 95 % | 100 % |
| Poor dry (1 MΩ ∥ 1 nF) | **68 %** | 97 % |

### 6.3 Why it also damages CMRR
If the two electrodes of a pair have different impedances, each lead gets a **different filter
corner**. Mains hum, which is identical on both leads, then comes out slightly different on P and N,
and that difference looks like EMG. The ADS1298 datasheet describes exactly this in §10.1.3,
Equation 8:

```
 CMR ≈ 20·log10( δR/R + δC/C ) + 20·log10( f / f_C )
```

δR/R and δC/C are the relative mismatches between the two leads, and f_C is the filter corner. With
electrodes connected, the electrode itself is part of R. Its mismatch is large (tens of %), and it
drags f_C down. Both terms get worse.

### 6.4 Bench-only CMRR of the current filter (no electrodes)
Applying Eq. 8 to 2 kΩ / 620 pF at 60 Hz, with 1 % resistors:

| 620 pF tolerance | Board CMR at 60 Hz |
|---|---|
| 1 % | 100.6 dB |
| 5 % | 91.0 dB |
| 10 % (typical X7R ceramic) | 85.8 dB |

The schematic only says "620pF". **If these are 5–10 % X7R parts, the board fails 95 dB even on the
bench.** Use **C0G/NP0** capacitors: they're stable, low-tolerance and don't change value with voltage
the way X7R does.

### 6.5 What to do about the filter
- **If staying passive (no active electrodes):** reduce each per-lead capacitor to about **22 pF C0G
  (≤ 5 %)** and raise R to about **7.5 kΩ (1 %)**.
  - With the chip's own 20 pF, the generator-source corner is 1/(2π·7.5 kΩ·42 pF) ≈ **505 kHz**,
    just under the 512 kHz HR modulator rate. The datasheet says to keep this bandwidth wide for CMR,
    with the modulator rate as the upper limit.
  - The added noise is about 0.35 µV rms differential, which is negligible.
  - **This helps but is not enough on its own** (§7.4).
- **If using active electrodes (recommended):** the buffers drive the filter from a low
  impedance, so the filter behaves as designed. It can stay at 2 kΩ / 620 pF, **but with C0G
  1–5 %** parts.
- **Never add a large capacitor across the pair** (a "differential capacitor") with passive dry
  electrodes. Its corner is 1/(2π·2·Z_electrode·C), which lands in the sEMG band.

---

## 7. CMRR: where it goes and the budget

### 7.1 The mechanism: two voltage dividers
Each lead sees its electrode impedance (Z_e) in series with the CM input impedance (Z_cm, mostly
capacitance to ground: the 620 pF plus the chip's 20 pF). Hum on the body is divided down by each
lead's divider:

```
 body hum ──[ Z_e,P ]──┬── INxP        body hum ──[ Z_e,N ]──┬── INxN
                      Z_cm                                  Z_cm
                       │                                     │
                      GND                                   GND
```

If Z_e,P ≠ Z_e,N, the two inputs get slightly different amounts of hum. The fake differential signal
is roughly:

```
 V_fake / V_cm ≈ ΔZ / Z_cm         →    front-end CMRR ≈ 20·log10( Z_cm / ΔZ )
```

where ΔZ = |Z_e,P − Z_e,N| at 60 Hz, and Z_cm = 1/(2π·60 Hz·C_cm). **More Z_cm (less
capacitance) and less ΔZ both help.**

Z_cm at 60 Hz for the capacitances discussed:

| C_cm per lead | What it is | Z_cm at 60 Hz |
|---|---|---|
| 640 pF | Current 620 pF filter cap + 20 pF chip input | 4.1 MΩ |
| 42 pF | Proposed 22 pF + 20 pF chip | 63 MΩ |
| 20 pF | Chip input alone, no external cap | 133 MΩ |
| 3–5 pF | Op-amp buffer input (active electrode) | 0.53–0.88 GΩ |
| ~1 pF | Buffer + driven guard / bootstrapping | 2.7 GΩ |

### 7.2 Where the "51 kΩ ∥ 47 nF" comes from
ECG standards and the ADS1298 datasheet model a **bad electrode** as 51 kΩ in parallel with 47 nF,
placed in **one** lead to create a known imbalance. At 60 Hz that network is |Z| ≈ **37.8 kΩ**. It
represents a gel-electrode-level mismatch. Dry electrodes are likely worse, so we also evaluate
100 kΩ and 200 kΩ.

### 7.3 Right-leg drive (RLD)
RLD senses the hum and drives the body with the opposite signal through the RLD electrode, shrinking
the hum itself. **Hum reaching the inputs is reduced by (1 + loop gain).** To first order:

```
 system CMRR [dB] ≈ front-end CMRR [dB] + RLD loop gain [dB]
```

**Loop gain at 60 Hz** ≈ N · |Z_f| / 220 kΩ:
- N is the number of channel inputs summed (each through an internal 220 kΩ, datasheet Fig. 43).
- Z_f is the external feedback network between RLDOUT and RLDINV.

| Feedback Z_f | N = 4 | N = 16 |
|---|---|---|
| 1 MΩ ∥ 1.5 nF (V0 values, |Z_f| ≈ 0.87 MΩ) | 24.5 dB | 36.2 dB |
| 10 MΩ ∥ 150 pF (same pole, 10× gain; untested) | 44 dB | 56 dB |

**Design assumption: 20 dB.** We plan with this conservative figure, taken from the datasheet. More
gain is possible with more inputs or more feedback, but loop stability must then be verified. RLD
also needs:
- one dedicated electrode (the 33rd);
- a current-limiting resistor in its output for patient safety (check the IEC 60601-1 patient
  current limits);
- `PD_RLD` enabled in CONFIG3.

With two ADS1298s, the datasheet says to **power down all but one RLD amplifier**. Our reading is that
the sum nodes (RLDINV) of both chips are tied together so one amplifier sums all inputs. Confirm
against TI's EVM before relying on it.

### 7.4 The budget with 20 dB of RLD
95 dB − 20 dB means the **front end must give ≥ 75 dB on its own**. That caps the CM capacitance
per lead:

| Electrode mismatch ΔZ at 60 Hz | Required Z_cm | Max C_cm per lead |
|---|---|---|
| 37.8 kΩ (gel-level test) | ≥ 213 MΩ | **≤ 12.5 pF** |
| 100 kΩ | ≥ 562 MΩ | **≤ 4.7 pF** |
| 200 kΩ (realistic dry) | ≥ 1.1 GΩ | **≤ 2.4 pF** |

The chip alone is 20 pF, so **no passive version of the input can pass with dry electrodes**.
System CMRR *(model)*, 20 dB of RLD included:

| Front end | ΔZ 38 kΩ | 100 kΩ | 200 kΩ |
|---|---|---|---|
| Current 620 pF | 61 ✗ | 52 ✗ | 46 ✗ |
| 22 pF external | 84 ✗ | 76 ✗ | 70 ✗ |
| No external cap (chip's 20 pF) | 91 ✗ | 83 ✗ | 76 ✗ |
| No external cap, *if* chip CM is only 5 pF | 103 ✓ | 94.5 ✗ | 89 ✗ |
| Active electrode, 3 pF | **107 ✓** | **99 ✓** | 93 ✗ |
| Active electrode, 4 pF (OPA2333) | **105 ✓** | **96 ✓** | 90 ✗ |
| Active electrode + guard/bootstrap, 1 pF | **117 ✓** | **109 ✓** | **103 ✓** |

Model assumptions: one electrode carries the whole mismatch, RLD adds directly in dB, the chip's
20 pF is matched between inputs, and the RLD electrode's own impedance is ignored. The largest
mismatch a passive, cap-free input tolerates is **≈ 24 kΩ**.

---

## 8. Solutions

In order of importance:

1. **Connect RLD.** Required in every scenario. It gives 20 dB in our budget, and more is possible.
   With active electrodes it's also what holds the electrode inputs at a defined voltage (§9.4).
2. **Fix the input capacitors.** Use C0G at 1–5 %. If staying passive, also switch to
   7.5 kΩ / 22 pF (§6.5). Necessary, but not sufficient with dry electrodes.
3. **Active electrodes with a driven guard.** The only route that passes 95 dB at realistic dry
   mismatch (§9).
4. **Supply bootstrapping.** Only if measured ΔZ is ≥ ~150–200 kΩ. It brings buffer capacitance
   below 1 pF (an IEEE Access 2023 design reached 191 fF) but adds parts and design risk.
5. **Reduce the mismatch at the source:** equal pressure, larger contact, settling time (§5.8).
6. **Avoid pull-up lead-off.** It drops input impedance to 10 MΩ. Use current-source lead-off, or
   none.

A digital 60 Hz notch filter can clean up the data afterwards, but it doesn't improve CMRR. It also
removes real EMG energy at 60 Hz.

---

## 9. Active electrodes with a driven guard (detailed)

### 9.1 The idea
Put a **unity-gain buffer** (an op-amp voltage follower) directly behind each signal electrode.
A follower outputs exactly its input voltage, but it can drive cables and filters without drawing
current from the electrode. It's an **impedance converter**, not an amplifier.

**The ADS1298 still sees a bipolar, differential signal.** Each module buffers P and N separately,
and the chip still measures P − N. Nothing changes in firmware gain or channel setup.

### 9.2 Circuit per sensor module (one channel = two electrodes)
```
                      guard ring (copper around input pad, both layers)
                      ┌───────────────────────────────┐
 electrode P ── R_prot ──┤+ \                           │
                       │   >── U1A ──┬── R_iso ── cable ── E-connector ── 2 kΩ ── INxP
                    ┌──┤- /          │
                    └────────────────┘ (output tied to − input, and to the guard)

 electrode N ──  same with U1B  ──────────────────────── cable ───────── 2 kΩ ── INxN

 +3.3 VA ── 100 nF ── GND   (op-amp supply decoupling, at the op-amp)
```

| Part | Value (starting point) | Purpose |
|---|---|---|
| U1 | Dual op-amp (see §9.3) | Two followers, one per electrode |
| R_prot | 10–47 kΩ, inside the guard | Limits ESD and fault current into the op-amp input. Its noise (13–28 nV/√Hz) is similar to the op-amp's |
| R_iso | 100–470 Ω | Isolates the cable's capacitance from the op-amp output so it doesn't oscillate |
| Decoupling | 100 nF C0G/X7R at the supply pin | Local energy for the op-amp |
| Guard | Copper ring around the input pad and trace, on both layers, connected to the output | Removes stray capacitance (§9.5) |
| ESD diode (optional) | Low-capacitance TVS | Adds 0.5–1 pF, which counts against the budget |

### 9.3 Choosing the op-amp
Requirements: low CM input capacitance (≤ 3–5 pF), bias current in picoamps, rail-to-rail input
on a single 3.3 V supply, low noise in 20–500 Hz, and low supply current (32 of them).

| Op-amp (dual) | CM input capacitance | Bias current | Supply current per ch | Notes |
|---|---|---|---|---|
| **OPA2333** | 4 pF (2 pF differential) | very low (CMOS) | **17 µA** | Zero-drift. Lowest power. Check chopper noise in band |
| TLV9002 | ~5 pF (from a TI design example, not the spec table) | 5 pA typ | 60 µA | Cheap and common. Marginal on capacitance |
| LTC6241 | ~3 pF (ambiguous table; 0.5 pF differential) | very low | higher (not checked) | Used for active electrodes in the literature. $0.90–3.16 depending on quantity |

Prices for OPA2333 and TLV9002 weren't found. Get quotes. **Verify every value against the current
datasheet before committing.**

### 9.4 The DC path ("bias") for the inputs
An op-amp input needs a defined DC voltage. In this design, **RLD holds the body at mid-supply**
(about 1.65 V on a 3.3 V supply). Each electrode input then sits at body voltage ± its half-cell offset.
The op-amp's bias current (pA) flows through the electrode's R_p: 5 pA × 10 MΩ = 50 µV, which is
harmless.

- **Without RLD, the inputs float and drift to a rail**, so RLD is mandatory here.
- **Don't add a normal bias resistor** to ground or mid-supply. A 10 MΩ resistor would wreck the
  Z_cm we just built. If one is needed for recovery after lift-off, it must be ≥ 1 GΩ or bootstrapped.

### 9.5 The driven guard and bootstrapping, explained
Any copper near the input trace forms a small capacitor with it. Capacitance only draws current
when there is **voltage across it**. The guard ring is connected to the buffer output, which carries
the same voltage as the input, so the voltage across that stray capacitance is ≈ 0 and it draws
≈ no current. Effectively the capacitance disappears. This is **bootstrapping**: making the
"other side" of a capacitor follow the signal.

- **The guard removes PCB stray capacitance**, but not the op-amp's own CM input capacitance (from
  the input pin to its supply rails and substrate). That's the 3–5 pF floor.
- **Supply bootstrapping** also makes the op-amp's supply rails follow the signal (AC-wise), which
  takes the floor below 1 pF (191 fF in IEEE Access 2023). It costs more parts and more design effort.
  A simpler two-wire bootstrapped design reported 32 % less input capacitance (PMC6833060).
- In a follower, the differential capacitance between the + and − inputs is automatically
  bootstrapped, because both inputs carry the same voltage. Only the CM part matters.

### 9.6 What else changes
- **Wiring:** each module goes from 2 wires (P, N) to 4 (P, N, +3.3 VA, GND). The E1–E16
  connectors become 4-pin, and the main board supplies the analog rail to the modules.
- **Mechanics:** a small PCB (about 8 × 12 mm) inside each sleeve module. The electrode stud or pin
  mounts directly to it, so the input trace is millimetres long. The module needs sealing against
  sweat.
- **Lead-off detection:** the ADS1298's lead-off currents can't reach the electrodes through the
  buffers. Detect a lifted electrode in firmware instead: the buffer output drifts toward a rail.
- **The input filter** on the main board can stay as is, but switch to C0G 1–5 % (§6.5).
- **Cleanliness:** at picoamp currents, flux residue leaks. Use no-clean flux plus a wash, or a
  conformal coat that keeps the electrode face clear.

### 9.7 Cost and power *(est.)*
| Item | Per module (2 electrodes) |
|---|---|
| Dual op-amp | $0.30–3 |
| PCB + assembly at volume | $0.20–1 |
| Passives | a few cents |
| Extra connector and wires | $0.20–0.50 |
| **Total** | **≈ $1–3 → ≈ $15–50 per bracelet (16 modules)** |

Supply current for 32 buffers: about 0.5 mA (OPA2333) to about 2 mA (TLV9002).

**Verdict:** cheap in parts and simple in circuit. Most of the work is the module PCB, sleeve CAD
changes and wiring. It passes 95 dB up to about **100 kΩ mismatch**. Beyond that, supply
bootstrapping or more RLD gain is needed.

---

## 10. Test procedures

### 10.1 Electrode impedance and offset
The full procedure is in **`electrode_testing_protocol.md`**. In short:
1. **Validate the rig** on a resistor–capacitor "skin phantom" (1 kΩ + 100 kΩ ∥ 47 nF). Expected
   values: 96.9 kΩ / −16.3° at 10 Hz, 32.4 kΩ / −69.6° at 100 Hz, 3.6 kΩ / −71.8° at 1 kHz.
   Pass: within ±5 % and ±3°, with phase always between 0° and −90°.
2. **LCR settings:** ≤ 50 mV test level, DC bias off, open/short compensation with the real cables,
   low frequencies, average readings. If the meter can't do this, use the function-generator +
   1 MΩ series-resistor method (protocol §0.4).
3. **Impedance on skin:** readings at 0, 1, 2, 5, 10 and 15 min, at 10 Hz / 100 Hz / 1 kHz, with
   fixed site, pressure and skin prep.
4. **DC offset:** a ≥ 1 GΩ meter, or the ADS1298 at gain 1 (DC-coupled). 5 min at rest, then a
   60 s tap-and-flex motion test.
5. **Repeat matrix:** ≥ 3 people × 3 placements. Baselines every session: current gold pins and a gel
   Ag/AgCl electrode.
6. **Safety:** battery-powered or isolated instruments only when a person is connected, and test
   currents ≤ 10 µA.

### 10.2 Electrode mismatch (decides the active-electrode design)
1. Same setup as §10.1, at the 5-minute mark.
2. Measure each electrode pair at **40 Hz and 80 Hz** and interpolate to 60 Hz. Don't measure *at*
   60 Hz, because mains pickup corrupts it.
3. Record |Z| and ΔZ = |Z_P − Z_N| for every pair, across ≥ 3 people.
4. **Decision rule:**
   - median ΔZ < 50 kΩ → simple buffer (§9);
   - 50–100 kΩ → buffer with a ≤ 3–4 pF op-amp and a careful guard;
   - > 100 kΩ → plan supply bootstrapping or more RLD gain.
5. **Durability:** repeat after about 500 wear-and-wipe cycles and a 24 h artificial-sweat soak.

### 10.3 Bench CMRR test (no person; follows TI app note SBAA188)
Purpose: measure the board's real common-mode rejection, and find out whether the ADS1298's 20 pF
behaves as CM capacitance.

1. Power the board from battery. Use a function generator whose ground connects to the board's AGND.
2. Generator: **60 Hz sine, about 1 V peak-to-peak, with a DC offset at mid-supply** (≈ 1.65 V).
   This keeps the inputs within the chip's common-mode range.
3. At the channel's electrode connector (so the board's 2 kΩ / 620 pF network is included), connect the
   generator to **both** pins: directly to one pin, and through **51 kΩ ∥ 47 nF** to the other
   (the imbalance).
4. Record the channel and read the 60 Hz amplitude in an FFT. Divide by the gain to get it
   input-referred.
5. **CMRR = 20·log10(V_generator / V_60Hz,input-referred).**
6. Repeat with the imbalance in the other lead, with no imbalance (board only, which checks Eq. 8 and
   the cap tolerance), and on one channel with its 620 pF caps removed. That last one shows how much
   CM capacitance the chip itself contributes.
7. **With RLD:** build a "body" node, connect the RLD output to it through an electrode-like network,
   connect the inputs to it through the electrode/imbalance networks, and couple the generator in
   through a small capacitor (a few hundred pF). Measure the 60 Hz amplitude on the body node with RLD
   off and on. Their ratio is the RLD loop gain. Then measure the channel output as in step 4.
   (ECG standards define a similar test; follow the specific one you'll claim compliance with.)

---

## 11. Step-by-step plan

1. **Fix the board-level supply errors** found in the Ambrflow audit. Nothing analog is meaningful
   until AVDD/DVDD are correct.
2. **Reconnect RLD** in the schematic: feedback network, RLD electrode output with a
   current-limiting resistor, both chips' sum nodes, and firmware `PD_RLD` on.
3. **Change the input capacitors** to C0G, 1–5 %.
4. **Run the bench CMRR test** (§10.3) with and without the caps on one channel, and with RLD.
5. **Fix the impedance rig** and validate it on the phantom (§10.1).
6. **Prototype electrodes:**
   - 316 stainless snap studs and 316L / titanium body-jewelry half balls for quick tests, run as the
     §5.16 A/B test before ordering CNC parts;
   - a few sintered Ag/AgCl discs as reference;
   - get CNC quotes for `electrode_316L_dome.step` (Xometry, Hubs) once the size is settled (§13),
     quoting both Ø6/R9 and 6 × 6/R18 (§5.13) with the finish wording in §5.12;
   - citric-passivate and condition the prototypes (§5.12, §5.11).
7. **Measure impedance, offset and mismatch on skin** (§10.1, §10.2).
8. **Choose the active-electrode variant** using the §10.2 decision rule. Hand-build 2–3 modules
   (OPA2333 or LTC6241, guard ring) and repeat the CMRR test with them.
9. **Durability and skin-safety** tests on the final electrode (§5.6, §10.2).
10. **Volume decisions:** a Greentek quote for Ag/AgCl if motion artifact is a problem; MIM only at
    several thousand bracelets per year.

---

## 12. Corrections made along the way
Recorded so earlier statements in the chat don't cause confusion:

| Earlier statement | Correction |
|---|---|
| Tip "0.5 cm radius", so area isn't the issue | The pins are 3.2–4.8 mm across (`3D-prints/README.md`). Area *is* a lever |
| 304 stainless releases more nickel than 316L | Low-sulfur 304, 316L and 430 all release very little. Sulfur (e.g. 303) is the problem |
| Machined 316L is "realistically ≤ $1" | Unverified until quoted |
| Add a large capacitor across the pair | Wrong for dry electrodes: it creates an in-band low-pass (§6.5) |
| Raise R to 12–26 kΩ with 47–100 pF | Superseded by 7.5 kΩ / 22 pF (passive), or keep 2 kΩ / 620 pF C0G (active) |
| "2.5 kHz" was read as 2.5 Hz | The corner is 2.5 kHz at 100 kΩ (§6.2) |
| Silver as a "credible second option" | Fails $1 on metal cost alone |
| Rodrigues 2020 tested "bare and Ti-coated" 316 and showed stainless close to Ag/AgCl | Every stainless electrode in it was Ti-coated; bare stainless wasn't tested. No published sEMG data on bare 316L (§5.2, §5.16) |
| Coapt's clearance proves 316L signal quality | The 510(k)s report pass/fail only, no numbers, for a dome 2.5× our area (§5.14) |

---

## 13. Open questions
1. **Bracelet layout:** wrist or forearm circumference, electrodes per ring, the spacing between the
   two electrodes of a pair, and whether the 33rd electrode is the RLD electrode.
2. **Electrode mounting:** how should the electrode attach to the sleeve module (and to the
   active-electrode PCB)? The Ø6 head doesn't fit the 3.2 / 4.8 mm bores. Neither does a 6 × 6 mm
   square, which would also need a square, anti-rotation pocket (§5.13).
9. **Round or square head:** Ø6/R9 or 6 × 6/R18? To be decided by the §10.2 mismatch measurement (§5.13).
10. **Electrode conditioning:** does the 24 h shorted saline soak (§5.11) measurably lower pair offset on 316L?
11. **316L vs titanium:** does a titanium surface measurably beat 316L on our board (§5.16 A/B)? If so, quote
    solid grade 2 Ti against 316L before considering a Ti coating (§5.15).
3. **Budget scope:** does "$1 per electrode" include the spring or mount, or only the contact?
4. **Volume:** expected bracelets per year (CNC vs MIM, quote quantities).
5. **The 620 pF capacitors:** tolerance and dielectric on the BOM.
6. **RLD 20 dB:** confirm which datasheet section it comes from. With the V0 parts and 16 inputs
   we calculated about 36 dB, which would loosen every budget by 16 dB.
7. **95 dB definition:** with RLD? With which imbalance? 50 Hz as well?
8. **ADS1298 20 pF:** common-mode or differential? Answered by the §10.3 test.

---

## 14. Related files

| File | What it is |
|---|---|
| `electrode_testing_protocol.md` | Step-by-step electrode impedance, offset and mismatch test |
| `electrode-characteristics/316L-dome-electrode/make_electrode.py` | Parametric CAD script. Run: `uv run --python 3.11 --with cadquery --with matplotlib python make_electrode.py` |
| `electrode-characteristics/316L-dome-electrode/electrode_316L_dome.step` | 3D model for CNC quotes |
| `electrode-characteristics/316L-dome-electrode/electrode_316L_dome.stl` | Mesh for 3D-printed fit checks |
| `electrode-characteristics/316L-dome-electrode/electrode_316L_dome_drawing.pdf` / `.png` | Dimensioned drawing with material and finish notes |
| `electrode-characteristics/0859-…`, `0871-…` | Placeholders for the current Mill-Max pins |
| `electrode-characteristics/quote_requests.md` | Supplier quote tracker: who was contacted, how, status, and the request templates |
| `3D-prints/README.md` and Fusion files | Sleeve sensor modules (bores for the current pins) |
| `audits/ambrflow-v0-v1-20261028/AMBRFLOW_DETAILED_AUDIT.md` | Board audit: input filter values, RLD state, supply errors |
| `audits/ambrflow-v0-v1-20261028/EVIDENCE/v1.connectivity.txt` | Netlist: RLD pins unconnected, E1–E16 connectors |
| `audits/ambrflow-v0-v1-20261028/EVIDENCE/adc_findings.md` | 2 kΩ / 620 pF networks, supply findings |
| `docs/datasheets/processed/components/ADS1298_llamaparse.md` | ADS1298 datasheet (input specs, Eq. 8 in §10.1.3, RLD Fig. 43) |
| `Firmware/Clamshell Testing/host/clamshell/ads1298.py` | Register settings (gain 6, HR mode, CONFIG3) |
| `Firmware/Clamshell Testing/firmware/src/ads1298.h` | Register map |

---

## 15. References

**Electrode science**
- Rodrigues et al. 2020, dry titanium / stainless sEMG electrodes — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7254203/
- Huigen, Peper, Grimbergen 2002, origin of surface-electrode noise — https://link.springer.com/doi/10.1007/BF02344216
- Properties of different types of dry electrodes (2019) — https://www.degruyterbrill.com/document/doi/10.1515/bmt-2019-0167
- ECG signal quality in long-term dry electrode recordings (2024) — https://www.nature.com/articles/s41598-024-56595-0
- Kusche et al., dry electrodes for bioimpedance — https://arxiv.org/abs/1910.05033
- Ag/AgCl dry electrodes for wearables — https://www.frontiersin.org/journals/electronics/articles/10.3389/felec.2021.700363/epub

**Products and precedents**
- Coapt Dome Electrode, FDA 510(k) K190416 (316L) — https://www.accessdata.fda.gov/cdrh_docs/pdf19/K190416.pdf
- Coapt ControlSeal Electrode, FDA 510(k) K223605 (316L, O-ring seal) — https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223605.pdf
- ControlSeal Electrode Domes, FDA GUDID (standard and large sizes) — https://accessgudid.nlm.nih.gov/devices/B618E3
- Fillauer, Myo/One with ControlSeal electrodes — https://fillauer.com/?p=66433
- Ottobock 13E200 MyoBock electrode (pure titanium contacts) — https://www.ottobock.com/en-us/b2b-product/13E200

**Titanium and stainless evidence, validation (§5.14–§5.16)**
- Goyal, Borkholder, Day 2022, skin–electrode impedance vs material (Ti grade 2 vs SS 304), *Sensors* 22:8510 — https://pmc.ncbi.nlm.nih.gov/articles/PMC9656728/
- Meziane et al. 2015, 1 gel vs 4 dry electrode types for ECG (cited by Goyal for Ti > SS), *Physiol. Meas.* 36:513 — https://doi.org/10.1088/0967-3334/36/3/513
- Pizzolato et al. 2017, six sEMG acquisition setups incl. Myo (Ninapro DB5), *PLoS One* 12:e0186132 — https://pmc.ncbi.nlm.nih.gov/articles/PMC5638457/
- Ninapro repository (DB5, double Myo) — http://ninapro.hevs.ch/
- Painful Pleasures 316L ASTM F138 threaded half ball — https://www.painfulpleasures.com/14g-12g-10g-8g-threaded-half-5mm-or-6mm-steel-ball.html
- Surface Solutions (TiN coating, $25 minimum) — https://www.tincoat.net/frequently-asked-questions/
- Boston College cleanroom rates (sputter $95/h commercial) — https://www.bc.edu/bc-web/research/sites/vice-provost-for-research/about/research-facilities/cleanroom.html
- U. Florida KJL CMS-18 sputter tool rates — https://nrf.aux.eng.ufl.edu/resources/resource.asp?id=117
- Quorum Q150T sputter coater (AU price, ProSciTech) — https://proscitech.com.au/products/sputter-coaters-turbomolecular-pumped-coater-240v
- Desktop DC magnetron coater listing ($1k–6.5k) — https://runjinglab.en.made-in-china.com/product/sAXrcUtKVnpQ/China-Lab-Compact-Benchtop-DC-Magnetron-Sputter-Coating-Machine.html
- Alcobra 1/4" grade 2 titanium round — https://alcobrametals.com/product/1-4-grade-2-titanium-round/
- OnlineMetals 1/4" grade 2 titanium round — https://www.onlinemetals.com/en/buy/titanium/0-25-titanium-round-bar-grade-2/pid/6784
- Delsys Trigno manual (99.9 % silver contacts) — https://www.manualslib.com/manual/1552575/Delsys-Trigno.html?page=16
- BIOPAC reusable sintered Ag/AgCl — https://biopac.com/product-category/research/electrodes/ag-agcl-reusable
- Neurospec sintered Ag/AgCl disk — https://shop.neurospec.com/sintered-disk-electrode
- Wuhan Greentek (sintered Ag/AgCl, quote) — https://greenteksensor.en.alibaba.com/productgrouplist-807422043/Sintered_Ag_AgCl_Electrodes.html
- Speedy Metals 1/4" 316 rod — https://www.speedymetals.com/p-2614-14-rd-316-stainless-steel-cold-finished-annealed.aspx
- OnlineMetals 316/316L rod — https://www.onlinemetals.com/en/buy/stainless-steel/0-25-stainless-round-bar-precision-ground-316-316l/pid/27640
- Xometry stainless CNC — https://www.xometry.com/material-cnc-machining-metal-stainless-steel
- Hubs stainless CNC — https://www.hubs.com/cnc-machining/metal/stainless-steel/
- Sailrite DOT 316 stainless snap stud — https://www.sailrite.com/Sailrite-Snap-Fastener-Cloth-to-Cloth-Stud-Stainless-Steel
- Otto Frei fine silver wire — https://www.ottofrei.com/products/fine-silver-round-wire-half-hard-999-6-30-gauge-12in-harmony
- Silver price (JM Bullion) — https://www.jmbullion.com/charts/silver-prices/
- MIM tooling cost (vendor claim) — https://milwaukeeprec.com/metal-injection-molding-alternative.html

**Literature review (§5.10)**
- Lee et al. 2022, Characterization of Ag/AgCl dry electrodes, *Front. Electron.* — https://www.frontiersin.org/journals/electronics/articles/10.3389/felec.2021.700363/full
- Gruetzmann et al. 2007, Novel dry electrodes for ECG monitoring, *Physiol. Meas.* — https://people.ece.cornell.edu/land/courses/ece5030/labs/s2014/Gruetzmann_PhysMea_2007.pdf
- Chi, Jung, Cauwenberghs 2010, Dry-contact and noncontact biopotential electrodes, *IEEE RBME* — https://isn.ucsd.edu/pub/papers/rbme10.pdf
- Searle & Kirkup 2000, Direct comparison of wet, dry and insulating electrodes — https://data.zhenzhi.com/details/1/906648898
- Tallgren et al. 2005, Electrodes and gels for slow EEG potentials — https://data.zhenzhi.com/details/1/890708853
- Popović Maneski et al. 2020, Properties of different types of dry electrodes — https://www.degruyterbrill.com/document/doi/10.1515/bmt-2019-0167
- EMBC 2017, Dry electrodes for long-term cardiac rhythm monitoring, impedance spectroscopy — https://doi.org/10.1109/embc.2017.8037209
- The electrical characteristics of some commercial ECG electrodes (PubMed 621452) — https://pubmed.ncbi.nlm.nih.gov/621452/
- Fu et al. 2020, Dry electrodes for human bioelectrical signal monitoring (review) — https://pmc.ncbi.nlm.nih.gov/articles/PMC7374322/
- Harvard Apparatus Ag-AgCl electrode datasheet (180 µV, 25 µV/h in saline) — https://www.harvardapparatus.com/media/harvard/pdf/W3_7_313.pdf
- Cortech EC-DC-AGD24 sintered disc — https://cortechsolutions.com/product/ec-dc-agd24/
- BESDATA sintered AgCl (MedicalExpo) — https://www.medicalexpo.com/prod/shenzhen-besdata-technology/product-301554-1024332.html

**In-house manufacturing (§5.9)**
- Sintered Ag/AgCl recipe, 1:1, 10 MPa, 400 °C under N₂ (RSC Advances 2017) — https://pubs.rsc.org/en/content/articlehtml/2017/ra/c7ra05532c
- Powder processing of sintered Ag/AgCl neural electrodes (SDSU thesis) — https://digitallibrary.sdsu.edu/islandora/object/sdsu:1507
- Thermo Scientific silver powder, 50 g — https://thermofisher.com/order/catalog/product/041598.18
- Sigma-Aldrich silver chloride 99 %, 227927 — https://sigmaaldrich.com/NZ/en/product/sigald/227927
- Bulk silver powder price indicator — https://www.metal.com/en/prices/202112230002
- MTI KSL-1100X-S muffle furnace — https://mtixtl.com/products/ksl-1100x-s-ul-ld
- MSE 12-ton manual pellet press — https://www.msesupplies.com/products/lab-scale-12-ton-manual-hydraulic-pellet-press
- Zoro 316 sheet, 0.018", 12" × 12" — https://www.zoro.com/zoro-select-ss-sheet-316-12-in-overall-w-78641212/i/G305848663/
- Speedy Metals 20 ga 316 sheet — https://speedymetals.com/p-942-20ga-0036-316-stainless-steel-cold-rolled-annealed-2b-finish.aspx
- McMaster-Carr stainless sheet — https://mcmaster.com/products/stainless-steel-sheet-stock
- Metal Supermarkets 316 sheet — https://www.metalsupermarkets.com/product/stainless-steel-sheet-316/
- Disc cutter ratings (Ganoksin) — https://www.ganoksin.com/best-disc-cutter-reviews/
- IWT LYNX4 CD stud welder — https://weldingmart.com/products/iwt-lynx4-modular-5-16-capacity-capacitor-discharge-stud-welding-system-1-iwt500054m4
- Pro Weld CD-212 stud welder — https://www.zoro.com/pro-weld-cd-212-stud-welder-capacitor-discharge-single-phase-14-ga-14-in-range-cd-212/i/G9986986
- SendCutSend 316 limits — https://sendcutsend.com/stainless-steel-316
- Photochemical machining costs — https://en.wikipedia.org/wiki/Photochemical_machining
- Fotofab precision etching — https://fotofab.com/services/etching/precision-chemical-etching/
- Stamping volume threshold (The Fabricator) — https://www.thefabricator.com/stampingjournal/article/stamping/ask-the-stamping-expert-how-do-metal-formers-stamp-the-unstampable
- Tripar Inc. (Montreal) — https://axya.co/suppliers_directory/company/tripar-inc
- Laval Poinçon et Matrice — https://axya.co/suppliers_directory/company/laval-poincon-et-matrice
- Hyperforme — https://www.groupehyperforme.com/en/industrial-subcontracting/metal/metal-stamping-services/
- In Vivo Metric — https://medicregister.com/In_Vivo_Metric/Supplier/sid12626.htm

**Polarization, passivation and finish (§5.11, §5.12)**
- ASTM A967 citric methods (Citric 1–3 times and temperatures) — https://advancedplatingtech.com/wp-content/uploads/2019/07/Nitric-vs-Citric-Passivation-Methods-Blog.pdf
- ASTM A967 summary (Citric methods, in °C) — https://tubingchina.com/ASTM-A967.htm
- Citric passivation methods, *Stainless Steel Magazine*, July 2023 — https://online.flippingbook.com/view/362262006/25/
- Citric vs nitric passivation precision (OSTI) — https://www.osti.gov/servlets/purl/1890611
- ASTM B912, passivation of stainless steels using electropolishing — https://www.document-center.com/standards/show/ASTM-B912
- Passivation vs electropolishing, Cr/Fe ratios (vendor) — https://www.csidesigns.com/blog/articles/comparing-passivation-and-electropolishing
- Surface Cr/Fe ratios of stainless finishes (sterc.org) — https://sterc.org/pdf/pc1294a.pdf
- Electrochemical surface qualification, *Pharmaceutical Engineering* 2024 — https://ispe.org/pharmaceutical-engineering/march-april-2024/electrochemical-techniques-onsite-surface-qualification
- Xometry passivation — https://www.xometry.com/resources/machining/passivation
- Xometry metal finishes — https://www.xometry.com/finishes/metal-finishes
- Cömert, assessment and reduction of motion artifact in dry biopotential electrodes (Tampere) — https://trepo.tuni.fi/handle/10024/113867
- ADS1298 AC lead-off at f_DR/4 — local datasheet §9.3.1.7.4.2 (`docs/datasheets/processed/components/ADS1298_llamaparse.md`)
- Albulbul 2016, Evaluating major electrode types for idle biological signal measurements (stainless vs Ag/AgCl on skin) — https://pmc.ncbi.nlm.nih.gov/articles/PMC5597189/
- Injection-molded 316L in NaCl: EIS (C_dl, R_t) — https://www.academia.edu/13216241/Potentiodynamic_tests_and_electrochemical_impedance_spectroscopy_of_injection_molded_316L_steel_in_NaCl_solution
- 316L polarization resistance vs temperature in 0.9 % NaCl (Annals Hunedoara 2015) — https://annals.fih.upt.ro/pdf-full/2015/ANNALS-2015-1-36.pdf
- 316L OCP stabilization before testing (seawater / NaCl) — https://dlib.si/stream/URN:NBN:SI:DOC-7DDADH3E/d9fdd369-d847-4e22-9077-17c1d3067362/PDF
- Alves, Fiedler, Fonseca 2026, EEG bioelectrodes in isotonic saline, *Coatings* 16:781 — https://www.citedrive.com/en/discovery/electrochemical-characterization-of-commercial-electroencephalography-bioelectrodes-in-isotonic-saline-solution/
- Tassinary et al. 1990, offset potentials and stability of Ag/AgCl electrodes (shorted storage) — https://pubmed.ncbi.nlm.nih.gov/2247553
- De Luca et al. 2010, filtering the surface EMG signal (20 Hz high-pass) — https://www.bu.edu/nmrc/files/2010/06/103.pdf
- Noraxon, high-pass cutoff in high-motion activities — https://www.noraxon.com/?p=26750
- Harvard Apparatus Ag-AgCl electrode datasheet — https://www.harvardapparatus.com/media/harvard/pdf/W3_7_313.pdf

**Standards and safety**
- Nickel release from stainless steels — https://pubmed.ncbi.nlm.nih.gov/9330816
- ANSI/AAMI EC12 limits table — https://pmc.ncbi.nlm.nih.gov/articles/PMC6556171/table/Tab2
- ISO 10993-1:2025 changes — https://advisera.com/articles/iso-10993-1-2025-what-has-changed/
- FDA biocompatibility basics — https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/basics-biocompatibility-information-needed-assessment-fda
- SENIAM recommendations summary — https://pmc.ncbi.nlm.nih.gov/articles/PMC8587451
- Gold-plating porosity — https://www.electronicsonline.net.au/content/components/news/porosity-real-world-concerns-1380085348

**Circuits and active electrodes**
- TI ADS1298 datasheet (SBAS459) — https://www.ti.com/lit/ds/symlink/ads1298.pdf (local copy in `docs/`)
- TI SBAA188, improving CMR with the right-leg drive amplifier (referenced by the ADS1298 datasheet)
- Ultra-high input impedance buffer for dry electrodes (IEEE Access 2023) — https://doaj.org/article/fc58c2828c7248ef8a842930220bdc63
- Bootstrapped two-wire dry electrode — https://pmc.ncbi.nlm.nih.gov/articles/PMC6833060
- Low-bias LTC624x active electrode — https://pmc.ncbi.nlm.nih.gov/articles/PMC5371775
- OPA2333 datasheet — https://www.ti.com/document-viewer/OPA2333/datasheet/specifications
- TLV9002 datasheet — https://www.ti.com/lit/gpn/TLV9002
- LTC6241 (Analog Devices article) — https://www.analog.com/en/resources/technical-articles/fast-cmos-op-amp-challenges-bipolar-amps-on-all-key-specs.html

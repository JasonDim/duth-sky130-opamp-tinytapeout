<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Designed and verified by Pantelis Fraidakis and Iason Dimopoulos at the **DUTh-FET Lab**, Democritus University of Thrace (DUTh).

This project is a fully integrated two-stage Miller-compensated CMOS operational amplifier for SKY130.
- **Source:** it is a faithful layout of the DUTh IC Design Course schematic `opamp_for_symbol.sch` (commit `995c706`); device sizes and connectivity are unchanged.
- **Supply:** it needs only the 1.8 V supply. Bias and startup are on chip.

![Amplifier core layout](layout_core.jpg)

The tile also carries the DUTh-FET laboratory logo as decorative metal-4 art. It is electrically floating and has no effect on the amplifier.

**Circuit:**
- **Input stage:** LVT NMOS differential pair (M1/M2, 4.8/0.8 µm) with a PMOS current-mirror load (M3/M4) and an NMOS tail source (M5).
- **Output stage:** PMOS common-source amplifier (M7, 104/0.8 µm) with an NMOS current-sink load (M6).
- **Compensation:** Miller capacitor C1 (MiM, 30 × 30 µm, ≈ 1.8 pF) in series with a nulling resistor R5 (high-resistance poly, ≈ 0.7 kΩ).
- **Bias:** an on-chip beta-multiplier current reference (MP1/MP2, MN1/MN2, R9 = extra-high-resistance poly, ≈ 5.4 kΩ) with a startup circuit (MS1–MS3). No external bias current or bias pin is required.

**Pins:**

| Pin | Function |
|---|---|
| ua[0] | VinP, non-inverting input |
| ua[1] | VinN, inverting input |
| ua[2] | Vout, output |

**Simulated performance.** These are post-layout simulation values at typical corner, 27 °C, 1.8 V and 5 pF load. They are **not measured silicon results**.

| Parameter | Value |
|---|---|
| Supply current | 196 µA |
| DC gain | 72.5 dB |
| Gain-bandwidth | 15.7 MHz |
| Phase margin | 63.6° |
| Slew rate (rise / fall) | 16.4 / 11.6 V/µs |
| Input common-mode range | 0.23 – 1.43 V |
| Output swing (100 kΩ load) | 0.01 – 1.74 V |
| Random offset σ | 4.5 mV |

**Worst-case simulated values:**
- Over process, −40 to 125 °C and 1.62–1.98 V: DC gain ≥ 57 dB, GBW ≥ 12 MHz, phase margin ≥ 60° (5 pF load, no pin path).
- **Recommended input common-mode range: 0.40 – 1.00 V.**

## How to test

1. Select the project and confirm VDPWR = 1.8 V. Measure the supply current first; the project should draw about 0.2 mA.
2. **Unity-gain follower:** connect `ua[2]` (Vout) to `ua[1]` (VinN) with a short trace. Apply a DC voltage between 0.4 and 1.0 V to `ua[0]` (VinP). Vout follows VinP to within the offset (|Vos| < 14 mV, 3σ).
3. **Step response:** apply a 100 mV step or a 0.5 → 1.0 V step to `ua[0]` and observe `ua[2]`.
4. **Gain stages:** non-inverting or inverting gain stages can be built with external resistors (≥ 10 kΩ total load on Vout).

**Important: capacitive load.** Every analog pin goes through the Tiny Tapeout analog switch and routing, which adds up to 500 Ω and 5 pF.
- As a unity-gain follower, the amplifier stays well damped (phase margin ≥ 45°) only if the external load on `ua[2]` is **≤ 2 pF**.
- To look at the output with an oscilloscope probe (≈ 10–15 pF), do one of the following:
  - use a closed-loop gain of 2 or more;
  - add a ≈ 1 kΩ series resistor at the pin;
  - use an active probe.
- Keep the output sink current below 0.1 mA (class-A output stage).

## External hardware

- An adjustable DC source or function generator, a multimeter, and an oscilloscope (an active probe or a 1 kΩ series resistor is recommended).
- Resistors for gain configurations.
- No PMOD is required.

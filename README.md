![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg)

# DUTh SKY130 Two-Stage Operational Amplifier: Tiny Tapeout analog submission

<p align="center"><img src="images/branding/duth_fet_lab_logo.png" alt="DUTh-FET Lab logo" width="140"></p>

**Authors:** Pantelis Fraidakis and Iason Dimopoulos
**Affiliation:** DUTh-FET Lab, Democritus University of Thrace (DUTh)

This repository holds a two-stage Miller-compensated CMOS operational amplifier, designed in the IC Design Course of the Democritus University of Thrace (DUTh) and implemented for a Tiny Tapeout SKY130 analog tile (1x2, 3 analog pins).
- **Fully integrated:** the amplifier has its own bias generator and startup circuit, so only the 1.8 V supply and the three signal pins are needed.
- **Source:** the circuit is a faithful physical reproduction of `parameter_extraction/opamp_for_symbol.sch` in [Panteloukos/IC_Design_Course_DUTh](https://github.com/Panteloukos/IC_Design_Course_DUTh/tree/995c706f531da82804771ebe006d9f40808a73f0/parameter_extraction), commit `995c706`.
- **No changes to the design:** device dimensions, connectivity and compensation are exactly as in the schematic.

> **Status: simulated and verified, not yet fabricated.**
> - **Layout revision: rev4C, production (approved 2026-11-29)** <!-- REV_STATUS -->. rev4C is the frozen rev3 circuit plus a floating met4 logo. rev3 remains the verified fallback. The rev3-vs-rev4C regression is in [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md).
> - Every performance figure below comes from ngspice simulation with the shuttle PDK (sky130A `0536d02d`).
> - The post-layout figures use the extracted R+C netlist of the final layout.
> - No silicon measurements exist yet. A table for measured results is reserved in [Hardware testing](#hardware-testing).

| Item | Value |
|---|---|
| Top module | `tt_um_duth_opamp` |
| Technology | SkyWater SKY130A (`sky130A`), shuttle PDK `0536d02d875c8f67dd7cca3902ac457e62f20005` |
| Tile / size | 1x2 analog tile, 161.00 × 225.76 µm (`tt_analog_1x2.def`, unmodified) |
| Core size | 95.58 × 42.00 µm (11 % of the tile) |
| Supply | VDPWR = 1.8 V (VAPWR not used) |
| Analog pins | 3: `ua[0]` VinP, `ua[1]` VinN, `ua[2]` Vout |
| Production layout | **rev4C (approved 2026-11-29)** = frozen rev3 circuit + floating met4 DUTh-FET logo: GDS SHA-256 `6617a711…b9d707`, LEF `7722b74f…175155` (see [`scripts/production.sha256`](scripts/production.sha256)) |
| Fallback layout | rev3 (frozen, fully verified): GDS `e01290a6…a774ff`, LEF `e0ce8320…6e631`; identical circuit without the logo |
| Silicon art | DUTh-FET logo, 87.6 × 87.6 µm, met4 only, electrically floating (see [Silicon art](#silicon-art)) |

**Official Tiny Tapeout submission:** the fabrication submission (TTSKY26d) is the separate repository **[JasonDim/ttsky26d-duth-opamp](https://github.com/JasonDim/ttsky26d-duth-opamp)**, generated from the official `ttsky-analog-template`. It carries the same rev4C GDS and LEF. This repository is the complete research and engineering reference.

**Documents:**
- Datasheet: [`documentation/datasheet_local_build.pdf`](documentation/datasheet_local_build.pdf) (built by `tt_tool.py`; the `docs` workflow builds the same PDF as an artifact).
- Technical report: [`documentation/TECHNICAL_REPORT.pdf`](documentation/TECHNICAL_REPORT.pdf) ([Markdown](documentation/TECHNICAL_REPORT.md)).

## Contents
- [Circuit architecture](#circuit-architecture)
- [Layout](#layout)
- [Tiny Tapeout pinout](#tiny-tapeout-pinout)
- [Nominal performance](#nominal-performance)
- [Worst-case performance](#worst-case-performance-pvt-and-resistorcapacitor-corners)
- [Pre- vs post-layout](#pre-layout-versus-post-layout)
- [Through the analog pin path](#external-load-and-the-tiny-tapeout-analog-path)
- [Recommended operating conditions](#recommended-operating-conditions)
- [Verification status](#verification-status)
- [Hardware testing](#hardware-testing)
- [Repository structure](#repository-structure)
- [Reproducing the results](#reproducing-the-results)
- [References and attribution](#references-and-attribution)

## Circuit architecture

![Schematic of opamp_for_symbol.sch at commit 995c706](images/schematic/opamp_for_symbol_995c706.png)

| Block | Devices (W/L in µm) | Function |
|---|---|---|
| Input pair | M1, M2: `nfet_01v8_lvt` 4.8/0.8 | **LVT NMOS differential pair**. The low threshold increases the input common-mode headroom at 1.8 V. M1 gate = VinN, M2 gate = VinP. |
| Active load | M3, M4: `pfet_01v8` 11.2/0.8 | PMOS current mirror; stage 1 output at the M2/M4 drain |
| Tail | M5: `nfet_01v8` 3 × 8/0.8 | Tail current source mirrored from the bias generator |
| Stage 2 | M7: `pfet_01v8` 104/0.8 (14 fingers); M6: `nfet_01v8` 13 × 8/0.8 | Common-source gain stage with a current-sink load |
| Compensation | R5: `res_high_po` 1 × 1 (≈ 0.7 kΩ) + C1: `cap_mim_m3_1` 30 × 30 (≈ 1.8 pF) | Miller capacitor with a series nulling resistor, between the stage 1 output and Vout |
| Bias generator | MP1, MP2: `pfet_01v8` 3.2/0.8; MN1: `nfet_01v8` 8/0.8; MN2: `nfet_01v8` 4 × 8/0.8; R9: `res_xhigh_po` 0.6 × 1.45 (≈ 5.4 kΩ) | **Integrated beta-multiplier** (constant-gm) reference. It needs no external bias pin. |
| Startup | MS1: `pfet_01v8` 0.5/8; MS2: `nfet_01v8` 1.6/0.8; MS3: `nfet_01v8` 0.5/0.8 | Drives the beta-multiplier out of its zero-current state at power-up, then switches itself off (MS3 carries ≈ 0 A once biased) |

**Totals:** 17 schematic instances, which extract to 47 physical devices (44 MOS fingers, R5, R9, C1) on 13 nets.

**Startup verified by simulation:**
- Supply ramps from 1 ns to 10 ms, repeated power cycles and brown-outs.
- All PVT and resistor corners.
- 712 transients started from forced abnormal states.
- Zero failures in all cases (see [`documentation/TECHNICAL_REPORT.md`](documentation/TECHNICAL_REPORT.md) §6).

## Layout

| Complete 1x2 Tiny Tapeout tile | Amplifier core |
|---|---|
| ![Wrapper](images/logo/C_tile_all_layers.jpg) | ![Core](images/layout/02_core_detail.jpg) ![Placement](images/layout/03_device_placement.jpg) |

**3D views:** the tile view is rendered from the rev4C GDS. The core views are rendered from the rev3 GDS; the core is geometrically identical in both revisions.

| Tile (official TT GDS viewer) | Core | MiM C1, with met4 hidden to show the via3 array |
|---|---|---|
| ![](images/3d/14_rev4C_gds_viewer_wrapper.jpg) | ![](images/3d/02_core_perspective.jpg) | ![](images/3d/05_mim_c1_met4_hidden.jpg) |
| **R9 and bias/startup** | **LVT input pair M1/M2** | **Front-end layers only** |
| ![](images/3d/07_resistor_R9_bias_closeup.jpg) | ![](images/3d/08_input_pair_lvtn.jpg) | ![](images/3d/09_core_devices_only.jpg) |

**Interactive 3D viewer** (official Tiny Tapeout viewer):
- **Complete tile:** [open the interactive 3D viewer](https://jasondim.github.io/duth-sky130-opamp-tinytapeout/). It is deployed by the `gds` workflow to GitHub Pages from the `main` branch.
- **Amplifier core only:** [open the core in the viewer](https://gds-viewer.tinytapeout.com/?pdk=sky130A&model=https%3A%2F%2Fraw.githubusercontent.com%2FJasonDim%2Fduth-sky130-opamp-tinytapeout%2Fmain%2Flayout_views%2Fduth_opamp_core.gds). This link opens [`layout_views/duth_opamp_core.gds`](layout_views/duth_opamp_core.gds) in the same viewer. That file is the core cell extracted from the production GDS; it is for viewing only and is not a submission file.

**Physical facts:**
- Core at (60, 12) µm in the tile; bounding box 95.58 × 42.00 µm.
- Power: VDPWR and VGND are 2 µm met4 stripes (x = 52–54 and 56–58 µm, y = 5–218 µm).
- No met5 (it is reserved for the TT power grid).
- Each device has its own tap guard ring.
- Unused `uo_out`, `uio_out` and `uio_oe` are tied to VGND. Unused `ua[3..7]` carry no metal, as the official precheck requires.
- DUTh-FET logo (cell `tt_um_duth_opamp_logo`) at (65.7, 93.2)–(153.3, 180.8) µm, 7.7 µm from the VGND stripe and the tile edge.

## Silicon art

![rev3 vs rev4C](images/logo/side_by_side_rev3_C.jpg)

- **What:** the DUTh-FET laboratory logo as decorative met4 (71/20), the layer Tiny Tapeout uses for its own SKY130 logo. No met5, no devices.
- **Electrical:** the art is floating. It is connected to nothing and couples only to VGND/substrate (66 fF). Every functional net has the same extracted capacitance as rev3.
- **Generated:** from [`design/logo/duth_fet_logo.png`](design/logo/duth_fet_logo.png) by [`design/scripts/gen_logo.py`](design/scripts/gen_logo.py) on a 0.2 µm grid, with every feature and gap ≥ 0.8 µm (rules: 0.30/0.40 µm). The PNG regenerates the committed cell exactly.
- **Verified:** layer-by-layer XOR against rev3 shows only the logo added; DRC, LVS, antenna and the official precheck (17/17) are clean; post-layout regression against rev3 is in [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md).
- **After foundry fill:** the chip-level dummy fill places small met4 squares in the gaps inside the logo, which lowers its visual contrast on silicon ([image](images/logo/fill_compat_after_fill.jpg)). This is cosmetic; no fill blocker is used.

| Logo close-up | 3D view |
|---|---|
| ![](images/logo/C_logo_closeup.jpg) | ![](images/3d/13_rev4C_logo_closeup.jpg) |

## Tiny Tapeout pinout

| Pin | Signal | Notes |
|---|---|---|
| `ua[0]` | **VinP** | Non-inverting input (M2 gate) |
| `ua[1]` | **VinN** | Inverting input (M1 gate) |
| `ua[2]` | **Vout** | Amplifier output (class-A, see the sink-current limit below) |
| `ua[3..5]` | not used | No metal; not requested (`analog_pins: 3`). This is required: the official precheck (`analog_pin_check`) fails any `ua[n]` with n ≥ `analog_pins` that has metal or a via within 0.5 µm of its pin. |
| VDPWR / VGND | Vdd / Vss | 1.8 V supply |
| `ui_in`, `uio_in`, `clk`, `ena`, `rst_n` | not used | Not connected |
| `uo_out`, `uio_out`, `uio_oe` | not used | Tied to VGND |

## Nominal performance
Simulated at tt, 27 °C, VDD = 1.8 V, VCM = 0.9 V, CL = 5 pF, on the post-layout R+C extraction of the core (`post_rc`).
- The core is geometrically identical in rev3 and rev4C, so the values in this section and the next apply to both.
- At the full-wrapper level, rev3 and rev4C give identical nominal results (see [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md) §7, which also gives the status of the corner families).

| Parameter | Simulated | Unit |
|---|---|---|
| Supply current / power | 196 / 353 | µA / µW |
| Open-loop DC gain A0 | 72.5 | dB |
| Unity-gain frequency / GBW | 14.2 / 15.7 | MHz |
| Phase margin / gain margin | 63.6 / 23.1 | ° / dB |
| CMRR / PSRR+ / PSRR− (1 Hz) | 68.3 / 83.7 / 73.5 | dB |
| Input-referred noise | 280 at 1 kHz; 22.6 at 1 MHz | nV/√Hz |
| Input common-mode range (follower, 10 mV error, transient) | 0.23 – 1.43 | V |
| Output swing (inverting G = −1, 100 kΩ, transient) | 0.007 – 1.74 | V |
| Slew rate rise / fall (0.5 → 1.0 V step) | 16.4 / 11.6 | V/µs |
| Settling to 1 % / 0.1 % (100 mV step, follower) | 51 / 60 | ns |
| Short-circuit current source / sink | 1.16 / 0.154 | mA |
| Random input offset σ (Monte Carlo, N = 1000) | 4.45 | mV |

## Worst-case performance (PVT and resistor/capacitor corners)
The worst value of each metric is taken over three sets of conditions. All use the post-layout R+C netlist with CL = 5 pF and no pin path.
- **PVT:** 5 MOS corners (tt/ss/ff/sf/fs) × −40/27/85/125 °C × 1.62/1.8/1.98 V.
- **PDK corners:** all 19 PDK resistor/capacitor corner combinations.
- **Combined adverse cases:** 64 cases combining R9/R5 at ±30 % (an assumed range, wider than the PDK model's ±15 %) with ss/ff/sf/fs and the temperature/supply extremes.

| Metric | Worst value | Condition |
|---|---|---|
| A0 | 57.2 dB | sf, R9 −29 %, R5 −30 %, −40 °C, 1.62 V |
| GBW | 12.0 MHz | ss_hh, 125 °C, 1.62 V |
| Phase margin | 60.3° | sf_ll, −40 °C, 1.98 V |
| Gain margin | 18.9 dB | — |
| Supply current | 112 – 407 µA | — |
| ICMR (contained in) | 0.351 – 1.017 V | 1.62 V corners |
| Output swing, 100 kΩ (contained in) | 0.045 – 1.434 V | — |
| Slew rate rise / fall | ≥ 8.9 / 6.5 V/µs | — |
| CMRR / PSRR+ / PSRR− | ≥ 48.7 / 54.8 / 47.7 dB | — |
| Short-circuit current | 0.41 – 2.07 mA source; ≥ 0.12 mA sink | — |

Every signal-path transistor remains saturated, and startup succeeds, in every evaluated condition. Full tables: [`simulation/report/tables.md`](simulation/report/tables.md) and [`simulation/report/tables2.md`](simulation/report/tables2.md).

| Sensitivity to R9 (bias resistor) | Monte Carlo offset (N = 1000) |
|---|---|
| ![](images/plots/res_sensitivity_R9.png) | ![](images/plots/mc_offset_N1000.png) |

## Pre-layout versus post-layout
Same testbench in both columns:
- **pre:** the unchanged Xschem netlist.
- **post_rc:** the Magic R+C extraction of the core.

| Metric | Pre-layout | Post-layout (R+C) | Δ |
|---|---|---|---|
| Supply current | 196.3 µA | 196.2 µA | −0.0 % |
| A0 | 72.45 dB | 72.47 dB | +0.02 dB |
| UGF | 14.88 MHz | 14.22 MHz | −4.5 % |
| GBW | 16.41 MHz | 15.74 MHz | −4.1 % |
| Phase margin | 63.61° | 63.58° | −0.03° |
| CMRR (1 Hz) | 68.44 dB | 68.31 dB | −0.1 dB |
| Slew rate rise / fall | 17.0 / 12.3 V/µs | 16.4 / 11.6 V/µs | −4 / −5 % |
| Settling 1 % | 47.8 ns | 50.8 ns | +6 % |
| Systematic offset | 3.2 µV | 14.9 µV | +11.7 µV (interconnect IR drop) |
| Offset σ (MC, N = 1000) | 4.57 mV | 4.45 mV | not significant (p ≈ 0.40) |

The 4 % bandwidth reduction comes from about 79 fF of extracted coupling between the MiM top-plate routing and Vout, which adds to the effective Miller capacitance.

## External load and the Tiny Tapeout analog path
- **What sits in the path:** each analog pin reaches its pad through the Tiny Tapeout analog switch (`tt_asw_3v3`) and the chip routing. Tiny Tapeout specifies this path as **< 500 Ω and < 5 pF**.
- **Why it matters:** this path is part of the feedback loop whenever the amplifier drives a load through `ua[2]`.
- **How it was modelled:** I extracted the official switch from its layout (Ron 36–72 Ω, 0.32 pF). Three cases were simulated, with the switch counted once in each:
  - core-only;
  - the switch alone;
  - the full path at the specification bound.

Phase margin of a unity-gain follower (tt, 27 °C; worst PVT in brackets):

| External load CL | Core only | Switch only | 250 Ω / 2 pF path | 500 Ω / 5 pF path (spec bound) |
|---|---|---|---|---|
| 0.5 pF | 80.7° | 79.1° (79.1°) | 69.5° | 53.3° (52.8°) |
| 2 pF | 74.3° | 72.4° (72.2°) | 63.0° | 48.8° (48.3°) |
| 5 pF | 63.6° | 61.6° (61.2°) | 53.3° | 42.2° (41.8°) |
| 10 pF | 51.8° | 50.0° (49.5°) | 43.4° | 35.4° (35.0°) |
| 20 pF | 39.7° | 38.3° (37.8°) | 33.6° | 28.2° (27.8°) |

**Consequence for measurements:**
- At unity gain, keep the external load **≤ 2 pF** for ≥ 45° margin at the worst-case path.
- A 10× oscilloscope probe plus PCB trace (≈ 10–15 pF) needs one of the following:
  - a closed-loop gain ≥ 2;
  - a series isolation resistor (≈ 1 kΩ) at the pin;
  - a buffer.
- At the spec-bound path, a 100 mV step shows 24–43 % overshoot.

![](images/plots/envelope_vs_load.png)

## Recommended operating conditions
These are recommendations derived from simulation; the parts have not been measured.

| Parameter | Recommended range |
|---|---|
| Supply VDPWR | 1.62 – 1.98 V (1.8 V nominal) |
| Temperature (simulated) | −40 to 125 °C |
| Input common-mode | **0.40 – 1.00 V** over all corners (0.25 – 1.40 V at 1.8 V, 27 °C) |
| Output swing | **0.10 – 1.40 V** with ≥ 10 kΩ load |
| Output current | source ≤ 0.3 mA, **sink ≤ 0.1 mA** continuous (class-A output stage) |
| Load capacitance (unity gain) | **≤ 2 pF** at the pin; larger loads need a gain ≥ 2 configuration or an isolation resistor |
| Source impedance | ≤ 1 kΩ for full bandwidth |
| Analog pin current | < 4 mA (TT limit); worst-case simulated short-circuit current is 2.07 mA |
| Expected offset | \|Vos\| < 14 mV (3σ) |

## Verification status
| Check | Result | Evidence |
|---|---|---|
| Magic DRC `drc(full)`: wrapper, core, 17 primitives | 0 errors (rev3 and rev4C, .mag; and the exported GDS read with `gds maskhints yes`, as the official precheck reads it) | [`verification/drc/`](verification/drc), [`verification/logo_rev4C/rpm1_maskhints/`](verification/logo_rev4C/rpm1_maskhints) |
| KLayout `sky130A_mr.drc` (FEOL + BEOL + offgrid, shuttle PDK) | 0 | [`verification/drc/`](verification/drc) |
| LVS core and wrapper vs the Xschem-derived reference (Netgen) | Circuits match uniquely; no property errors | [`verification/lvs/`](verification/lvs) |
| LVS of the GDS read back from the production file | match uniquely | [`verification/lvs/gds_roundtrip/`](verification/lvs/gds_roundtrip) |
| Antenna (Magic `antennacheck`, sky130A rules) | 0 violations | [`verification/antenna/`](verification/antenna) |
| Official Tiny Tapeout precheck (local; tt-support-tools as used by `tt-gds-action@ttsky26d`) | 17 / 17 PASS (rev4C production; also rev3) | [`verification/precheck/`](verification/precheck) |
| Logo regression vs rev3: XOR, DRC, LVS, devices, LEF, fill, antenna, extracted-netlist equivalence | Only the logo added; no new violations. C-only netlist exactly equivalent. R+C netlist numerically equivalent (max effective VGND ΔR 0.005 Ω). | [`verification/logo_rev4C/`](verification/logo_rev4C), [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md) |
| Electrical regression rev3 vs rev4C (full-wrapper R+C) | complete: nominal, PVT, R/C corners, resistor sensitivity, load, envelope, DC point/startup, 1 ms ramps, waveforms, Monte Carlo N = 1000; every metric within threshold; σ(Vos) 4.405 mV in both <!-- REGRESSION_STATUS --> | [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md) |
| Official precheck in GitHub Actions | see the `gds` workflow badge at the top <!-- CI_PRECHECK --> | [Actions](https://github.com/JasonDim/duth-sky130-opamp-tinytapeout/actions) |
| Manufacturing density / fill | Fill is inserted by the TT chip-level flow; no project action needed | [`verification/density/MANUFACTURING_DENSITY_AUDIT.md`](verification/density/MANUFACTURING_DENSITY_AUDIT.md) |
| Reproducibility: rev4C layout rebuilt from this repository (core, wrapper, logo from the PNG) | XOR vs the submission GDS identical on 26 layers; rebuilt LEF byte-identical; core and wrapper LVS match | [`scripts/reproduce_layout.sh`](scripts/reproduce_layout.sh), [`verification/logo_rev4C/reproduce/`](verification/logo_rev4C/reproduce) |
| Post-layout simulation of the core (nominal, PVT, corners, MC, envelope, startup) | complete (core-level `post_rc`; the core is identical in rev3 and rev4C) | [`simulation/`](simulation), [`documentation/TECHNICAL_REPORT.md`](documentation/TECHNICAL_REPORT.md) |

**Known limitations:**
- **R9 width:** R9 uses the generic-width `res_xhigh_po` at 0.6 µm. That width is allowed by the PDK, but it is not one of the e-test-characterized widths, so the bias current spread in silicon is uncertain. Simulation covers ±30 %.
- **Offset:** offset is dominated by random mismatch (σ ≈ 4.5 mV). The design has no trim.
- **Magic rpm.1 when reading GDS without mask hints:**
  - Reading the exported GDS *without* `gds maskhints yes` makes Magic regenerate a URPM around R9 that is narrower than the drawn one. It then reports rpm.1 (3 entries: R9 and its parents). This happens identically in rev3 and rev4C.
  - With mask hints, as the official precheck reads the GDS, the result is 0.
  - The TT shuttle CI also disables this Magic rule as a known false positive (see `tinytapeout-sky-26a` `gds.yaml` and the open issue librelane#928). That is a tool workaround, not a foundry waiver.
  - Details: [`documentation/LOGO_REGRESSION_REPORT.md`](documentation/LOGO_REGRESSION_REPORT.md) §5.

## Hardware testing
**Setup:**
1. Power the Tiny Tapeout board, select this project, and confirm VDPWR = 1.8 V.
2. **Measure the supply current first.** The expected project current is ≈ 0.2 mA (0.11–0.41 mA over corners).
3. **Unity-gain follower:** connect `ua[2]` (Vout) to `ua[1]` (VinN) on the board with a short trace, and drive `ua[0]` (VinP) with a DC source between 0.4 and 1.0 V. Vout should follow VinP within the offset.

**Measurements:**
- **Open-loop / offset:** with VinN at 0.9 V, sweep VinP slowly (±20 mV) and record the transition. For a more robust offset measurement, use a closed-loop configuration with gain 10–100 (external resistors).
- **Small-signal step:** use a 100 mV step at VCM = 0.9 V, and observe it through a low-capacitance probe or with a gain ≥ 2 (see the load limits above).
- **Slew rate:** use a 0.5 → 1.0 V step, inside the common-mode range.

**Instruments:** an adjustable DC source or function generator, a DMM, and an oscilloscope (with a 1 kΩ series resistor or an active probe). External resistors for the gain configurations.

| Measured on silicon | Value |
|---|---|
| Supply current | *to be measured* |
| Offset voltage | *to be measured* |
| Unity-gain bandwidth / slew rate | *to be measured* |

## Repository structure
```
info.yaml, src/project.v, docs/info.md   Tiny Tapeout metadata, Verilog black box, datasheet source
gds/, lef/                               rev4C production layout (byte-identical to the precheck-verified files)
.github/workflows/                       official template workflows (tt-gds-action @ttsky26d)
design/xschem/reference_995c706/         authoritative course schematics and symbols (commit 995c706)
design/xschem/netlists/                  independent Xschem netlists, LVS reference and its derivation script
design/magic/                            editable Magic layout: wrapper, core, 17 PDK-generated primitive cells
design/scripts/                          primitive generation, core build, wrapper build, export, extraction, PEX
design/def/                              official tt_analog_1x2.def and magic_init_project.tcl (unmodified)
design/logo/                             logo PNG, generated logo GDS, generator parameters, placement
verification/                            DRC, LVS, antenna and precheck reports; extracted LVS and PEX netlists; density audit
simulation/                              ngspice framework (simlib.py), run scripts, JSON results, plots, switch model
layout_views/                            core-only GDS for the online viewer (not a submission file)
documentation/                           technical report (PDF and Markdown), provenance, portability notes, dated engineering record
images/                                  schematic, 2D and 3D layout images, plots
scripts/                                 reproduce_layout.sh, gds_xor.py, production checksums
FINAL_SUBMISSION_CHECKLIST.md            completed and outstanding submission items
```

## Reproducing the results
**Dependencies** (not included in the repository):
- **Tools:** Magic 8.3 (8.3.685 used), Netgen 1.5 (1.5.324), Xschem 3.4 (3.4.8RC), ngspice 47, KLayout 0.30 (CLI and Python module), Python 3.10+ with numpy, matplotlib and Pillow (Pillow for the logo generator). The [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS) container provides all of them.
- **PDK:** the shuttle PDK, `pip install ciel && ciel enable --pdk-family sky130 0536d02d875c8f67dd7cca3902ac457e62f20005`, then `export PDK_ROOT=~/.ciel` (or wherever ciel installs it).

**Steps:**
```bash
export PDK_ROOT=/path/to/pdk_root        # contains sky130A/
scripts/reproduce_layout.sh               # rebuild core, wrapper and logo into build/; DRC, LVS, XOR vs production GDS

# simulations (each writes simulation/results_*.json; run directories go to simulation/runs/)
export SKY130_PDK_ROOT=/path/to/shuttle_pdk_root   # sky130A 0536d02d; falls back to PDK_ROOT if unset
cd simulation
python3 run_nominal.py && python3 run_pvt.py && python3 run_rccorners.py && python3 run_res.py
python3 run_load.py && python3 run_envelope.py && python3 run_mc.py 1000 && python3 run_dcpoint.py
python3 run_startup_waves.py && python3 run_tr.py && python3 run_fix.py
python3 analyze.py && python3 analyze2.py   # plots and tables in simulation/report/
```

**Notes:**
- Simulations run one ngspice process per condition, single-threaded (`set num_threads=1`).
- Inside IIC-OSIC-TOOLS, leave the container's `PDK_ROOT` unchanged (its ngspice `spinit` uses it) and point `SKY130_PDK_ROOT` at the shuttle PDK.
- A scratch-copy check reproduced the stored nominal post-layout results exactly (IDD, A0, UGF, PM, GM).
- The full PVT and Monte Carlo set takes several CPU-hours.
- The production `gds/` and `lef/` are never written by any script.
- Path changes made for portability are listed in [`documentation/PORTABILITY_CHANGES.md`](documentation/PORTABILITY_CHANGES.md).

## Authors and acknowledgements
- **Physical design, verification, characterization and documentation:** Pantelis Fraidakis and Iason Dimopoulos, DUTh-FET Lab, Democritus University of Thrace (DUTh).
- **Circuit design (schematic):** the DUTh IC Design Course schematic, repository [Panteloukos/IC_Design_Course_DUTh](https://github.com/Panteloukos/IC_Design_Course_DUTh) by Pantelis Fraidakis (see the next section). This repository reproduces that circuit unchanged and publishes the schematics with his permission.
- **Tiny Tapeout:** templates, tools, the analog switch and the shuttle infrastructure.
- **SkyWater and open_pdks:** the SKY130 PDK.
- **IIC-OSIC-TOOLS:** the open-source design environment.

## References and attribution
- **Circuit design:** DUTh IC Design Course, [Panteloukos/IC_Design_Course_DUTh](https://github.com/Panteloukos/IC_Design_Course_DUTh), commit `995c706f531da82804771ebe006d9f40808a73f0`, `parameter_extraction/opamp_for_symbol.sch`. <!-- COURSE_LICENSE_NOTE -->
- **Tiny Tapeout:**
  - [ttsky-analog-template](https://github.com/TinyTapeout/ttsky-analog-template) @ `301590bc`;
  - [tt-support-tools](https://github.com/TinyTapeout/tt-support-tools) (`tt_analog_1x2.def`, precheck);
  - [tt-gds-action](https://github.com/TinyTapeout/tt-gds-action) @ `ttsky26d`;
  - [analog specifications](https://tinytapeout.com/specs/analog/).
- **Analog switch model:** `tt_asw_3v3` from [tt-multiplexer](https://github.com/TinyTapeout/tt-multiplexer), extracted with Magic. See [`simulation/models/tt_asw_3v3_SOURCE.txt`](simulation/models/tt_asw_3v3_SOURCE.txt).
- **PDK:** [SkyWater SKY130](https://github.com/google/skywater-pdk) via [open_pdks](https://github.com/RTimothyEdwards/open_pdks).
- **Licence:**
  - Apache-2.0 for the original contributions of this project: the layout, scripts, simulation framework and documentation, © 2026 Pantelis Fraidakis and Iason Dimopoulos, DUTh-FET Lab (see [LICENSE](LICENSE)).
  - **Not covered:** the DUTh IC Design Course schematics and the netlists and renderings derived from them (published with permission of their author, Pantelis Fraidakis), and the DUTh-FET Lab logo and its silicon rendering (published with the laboratory's authorization). These keep their owners' terms.
  - Tiny Tapeout and SKY130 material is Apache-2.0 upstream.
  - Details: [NOTICE.md](NOTICE.md).

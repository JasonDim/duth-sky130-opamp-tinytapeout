---
title: "DUTh SKY130 Two-Stage Operational Amplifier — Technical Report"
subtitle: "Physical implementation, verification and characterization for Tiny Tapeout (tt_um_duth_opamp, layout rev4C production; rev3 fallback)"
author: "Pantelis Fraidakis, Iason Dimopoulos — DUTh-FET Lab, Democritus University of Thrace (DUTh)"
date: "2026-11-28"
---

> **Revision note (2026-11-28).**
> - The production revision is **rev4C**: the frozen rev3 circuit plus the DUTh-FET logo as electrically floating met4 art (§3.1).
> - rev4C is the **production revision** (approved 2026-11-29); rev3 remains the verified fallback. The fabrication submission is https://github.com/JasonDim/ttsky26d-duth-opamp.
> - The amplifier core, every device, every routed net and every pin are identical in both revisions. All core-level results in §4–§8 therefore apply to both.
> - The rev3-vs-rev4C regression is in `documentation/LOGO_REGRESSION_REPORT.md`.

# Summary

**Design.**
- A two-stage Miller-compensated CMOS operational amplifier, taken from the DUTh IC Design Course (schematic `parameter_extraction/opamp_for_symbol.sch`, repository `Panteloukos/IC_Design_Course_DUTh`, commit `995c706`).
- It was laid out in Magic for the SkyWater SKY130A process and integrated into a Tiny Tapeout 1x2 analog tile with three analog pins.
- The layout reproduces the schematic exactly. All 17 instances, every device dimension and every connection are unchanged; LVS confirms this.

**Verification.**
- Physical verification is clean:
  - DRC: Magic `drc(full)` and KLayout `sky130A_mr`;
  - LVS: core, wrapper and GDS round trip;
  - antenna check.
- The official Tiny Tapeout precheck passes 17/17. It was run locally with the tool versions the `ttsky26d` GitHub workflow uses.

**Simulation.**
- All results come from ngspice with the shuttle PDK `0536d02d`, on the post-layout R+C extraction.
- Nominal: 72.5 dB gain, 15.7 MHz GBW and 63.6° phase margin (5 pF), at 196 µA from 1.8 V.
- Worst case over PVT, PDK resistor/capacitor corners and ±30 % resistor excursions: 57 dB, 12 MHz and 60°.
- Startup was verified in every tested condition.

**Main application constraint.**
- The Tiny Tapeout analog pin path (< 500 Ω, < 5 pF) sits inside the feedback loop.
- At unity gain, the external load must therefore stay ≤ 2 pF for ≥ 45° phase margin at the worst-case path.

**Status.** Nothing has been fabricated. Every number in this report is a simulation result.

# 1. Design source and freeze

| Item | Value |
|---|---|
| Course repository | https://github.com/Panteloukos/IC_Design_Course_DUTh |
| Commit | `995c706f531da82804771ebe006d9f40808a73f0` |
| Core schematic | `parameter_extraction/opamp_for_symbol.sch` (blob `fe53962e…`) |
| Standalone amplifier + testbench | `parameter_extraction/opamp.sch` (blob `d8d9323f…`) |
| Copies in this repository | `design/xschem/reference_995c706/` (byte-identical, `MANIFEST.txt`) |

**Netlisting.**
- Independent Xschem netlists of both schematics are in `design/xschem/netlists/`.
- The LVS reference `duth_opamp_core_lvs.spice` is derived from the core netlist by an auditable script (`make_lvs_ref.py`). It removes only testbench elements and merges the global node `0` (the M1/M2 and R5 bulk connection in the schematic) into `Vss`. This merge was approved by the designer.

# 2. Circuit

![Core schematic `opamp_for_symbol.sch` at commit 995c706 (rendered from a copy with Xschem 3.4.8RC)](../images/schematic/opamp_for_symbol_995c706.png)

| Instance | Device | W/L (µm) | nf × m | Role |
|---|---|---|---|---|
| M1, M2 | nfet_01v8_lvt | 4.8/0.8 | 1 | input pair (M1 = VinN, M2 = VinP) |
| M3, M4 | pfet_01v8 | 11.2/0.8 | 1 | mirror load |
| M5 | nfet_01v8 | 8/0.8 | ×3 | tail |
| M6 | nfet_01v8 | 8/0.8 | ×13 | stage 2 sink |
| M7 | pfet_01v8 | 104/0.8 | 14 fingers | stage 2 driver |
| MP1, MP2 | pfet_01v8 | 3.2/0.8 | 1 | beta-multiplier mirror |
| MN1 | nfet_01v8 | 8/0.8 | 1 | beta-multiplier |
| MN2 | nfet_01v8 | 8/0.8 | ×4 | beta-multiplier (degenerated) |
| R9 | res_xhigh_po | 0.6 × 1.45 | — | bias resistor (≈ 5.4 kΩ) |
| MS1 | pfet_01v8 | 0.5/8 | 1 | startup |
| MS2 | nfet_01v8 | 1.6/0.8 | 1 | startup |
| MS3 | nfet_01v8 | 0.5/0.8 | 1 | startup |
| R5 | res_high_po | 1 × 1 | — | nulling resistor (≈ 0.7 kΩ) |
| C1 | cap_mim_m3_1 | 30 × 30 | — | Miller capacitor (≈ 1.8 pF) |

**Bias generator.**
- A beta-multiplier sets the bias currents: I ∝ 1/(µCox (W/L) R9²).
- The startup branch (MS1–MS3) injects current into the bias loop while the loop is in its zero-current state. Once the loop is biased, the branch turns off: MS3 carries ≈ 0 A, and MS2 holds the startup node low in triode.

**Input pair.** The LVT NMOS input pair lowers the threshold, which extends the input common-mode range at 1.8 V supply.

# 3. Physical implementation

**Primitives.**
- All 17 primitives were generated with the PDK device generators (`design/scripts/gen_primitives.tcl`), using the exact schematic parameters. Each device sits in its own tap guard ring.
- R9 carries a URPM mask hint (`add_r9_urpm_hint.tcl`) to satisfy rule rpm.1. The hint is rule-conformant implant geometry.

**Core.**
- The core (`duth_opamp_core`, 95.58 × 42.00 µm) is assembled by `design/scripts/build_core.py` / `build_core.tcl`.
- **Signal routing:** met1–met3, with met4 for the core ports. The MiM capacitor uses met3 (bottom plate) and met4 (top-plate contact).

**Wrapper.**
- The wrapper `tt_um_duth_opamp` is built by `build_wrapper_rev3.tcl` from the official, unmodified `tt_analog_1x2.def`.
- Core placement: at (60, 12) µm.
- Power: VDPWR and VGND are 2 µm met4 stripes from y = 5 to 218 µm.
- Analog pins: ua[0] VinP, ua[1] VinN, ua[2] Vout, each a met4 drop or a met3 jog to its template pin.
- Tie-offs and keep-outs:
  - the 24 unused digital outputs are tied to VGND;
  - ua[3..7] carry no metal, as the precheck analog-pin rule requires.
- **Layout revisions:**
  - Removing the ua[3..7] tie metal was the only change from the previous layout revision, rev2.
  - Rev3 was frozen on 2026-11-24 and is the verified fallback.
  - rev4C adds only the floating logo (§3.1).

| Revision | File | SHA-256 |
|---|---|---|
| **rev4C** (production, in `gds/`, `lef/`) | `gds/tt_um_duth_opamp.gds` | `6617a711d6c15f89465c7318455287252b473e17da93feed6b135e0d63b9d707` |
| | `lef/tt_um_duth_opamp.lef` | `7722b74fe889283388bebb7018347cc9ec393973b4607a5b4095c5ae93175155` |
| rev3 (fallback) | `gds/tt_um_duth_opamp.gds` | `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff` |
| | `lef/tt_um_duth_opamp.lef` | `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631` |

**Reproducibility check (rev4C, 2026-11-28).**
- `scripts/reproduce_layout.sh` rebuilds the core, the wrapper and the logo from this repository. The logo is regenerated from `design/logo/duth_fet_logo.png`.
- The result was compared with the submission files:
  - core DRC 0, and core LVS matches uniquely;
  - the regenerated logo has geometry identical to the committed cell;
  - wrapper DRC 0, and wrapper LVS matches uniquely;
  - a geometric XOR against the submission GDS is identical on all 26 layers;
  - the rebuilt LEF is byte-identical.
- Log: `verification/logo_rev4C/reproduce/`.

![rev4C: complete 1x2 tile with the logo (left) and amplifier core (right)](../images/logo/C_tile_all_layers.jpg){width=45%} ![](../images/layout/03_device_placement.jpg){width=53%}

![3D view of the core (identical in rev3 and rev4C)](../images/3d/02_core_perspective.jpg){width=80%}

## 3.1 Silicon art (rev4C)

**The art.**
- The DUTh-FET laboratory logo, as met4.drawing (71/20), in cell `tt_um_duth_opamp_logo`.
- Drawn size 87.6 × 87.6 µm, 53 polygons, 2832.7 µm². Minimum feature width and spacing are 0.8 µm (the rules are 0.30 and 0.40 µm).
- Placed at (65.7, 93.2)–(153.3, 180.8) µm, 7.7 µm from the VGND stripe and from the tile edge, and ≥ 38 µm from all signal routing.

**Electrical.**
- The logo is electrically floating: it has no devices, no labels and no connection to anything.
- In the extraction it couples only to VGND (66.3 fF) and between its own polygons.
- It uses no met5 and no fill blocker.

![rev3 (left) and rev4C (right)](../images/logo/side_by_side_rev3_C.jpg){width=90%}

# 4. Physical verification

| Check | Tool | Result |
|---|---|---|
| DRC, all cells | Magic 8.3.685 `drc(full)` | 0 |
| DRC, full chip deck | KLayout 0.30.12, `sky130A_mr.drc` (FEOL, BEOL, offgrid), shuttle PDK | 0 |
| LVS core | Netgen 1.5.324, vs Xschem-derived reference | Circuits match uniquely; 17 devices, 13 nets; no property errors |
| LVS wrapper | Netgen | match uniquely (24 digital outputs merged into VGND, as intended) |
| LVS from production GDS | GDS read back, re-extracted | match uniquely |
| LVS negative controls | wrong W / swapped nets / swapped ua pins | each correctly detected |
| Antenna | Magic `antennacheck`, sky130A rules | 0 violations |
| Official TT precheck | tt-support-tools `7d2d2ef5` and `21568ef7` (current `main`, used by `tt-gds-action/precheck@ttsky26d`), shuttle PDK | 17/17 PASS (both) |

**rev4C against rev3** (details in `documentation/LOGO_REGRESSION_REPORT.md`):

| Check | rev4C result |
|---|---|
| Layer-by-layer XOR vs rev3 | only met4 71/20 added (+2832.68 µm²), equal to the logo polygons; nothing removed; 180 labels identical |
| Magic `drc(full)`, every cell; KLayout `sky130A_mr` | 0 / 0 (identical to rev3) |
| Core, wrapper and GDS-round-trip LVS | match uniquely; 47 devices identical |
| Antenna | 0 |
| Official TT precheck (`21568ef7`) | 17/17 PASS |
| Extracted netlist, C-only | exactly equivalent (+154 logo capacitors: 53 to VGND, 101 logo↔logo) |
| Extracted netlist, R+C | numerically equivalent: one VGND mesh element +0.59 % (extraction artefact; VGND geometry identical); max effective VGND ΔR 0.005 Ω |

**Magic rpm.1 when reading GDS without mask hints.**
- If the exported GDS is read *without* `gds maskhints yes`, Magic regenerates a URPM around R9 that is narrower than the drawn hint, and reports rpm.1. This happens identically in rev3 and rev4C.
- The official precheck reads the GDS with mask hints and reports 0.
- The TT shuttle CI additionally disables this Magic rule as a known false positive (open issue librelane#928). That is a tool workaround, not a foundry waiver.

**Device inventory of the submission GDS (extracted; identical in rev3 and rev4C):**
- 2 × nfet_01v8_lvt
- 23 × nfet_01v8
- 19 × pfet_01v8
- 1 × res_high_po
- 1 × res_xhigh_po
- 1 × cap_mim_m3_1

That is 47 devices, from 17 schematic instances with their multiplicities.

**Manufacturing density.** See `verification/density/MANUFACTURING_DENSITY_AUDIT.md`.
- Tiny Tapeout sets no minimum utilization.
- Dummy fill is inserted and density-checked by the Tiny Tapeout chip-level flow (`make generate_fill`, then the FOM, poly and metal density checks on the assembled chip).
- The 89 % of the tile left unused is allocated area, not a violation.

# 5. Simulation methodology

**Framework.** `simulation/simlib.py` uses ngspice-47 with the shuttle PDK `0536d02d`, running one single-threaded process per condition. The testbench is the same for every DUT netlist.

**DUT netlists:**
- `pre`: the unchanged Xschem netlist;
- `pre_eq`: the LVS reference;
- `post_rc`: the Magic R+C extraction of the core;
- `wrap_rc`: the R+C extraction of the full wrapper, including stripes, ties and ua routes.

**Analog path models:**
- **A:** the official `tt_asw_3v3` switch, extracted from the tt-multiplexer layout (Ron 36–72 Ω, 0.32 pF).
- **B:** the switch plus extra series R and shunt C, sized so the *totals* equal the published bound (500 Ω, 5 pF). The switch is counted once.

**Test methods:**
- **ICMR and output swing** come from slow transient ramps:
  - ICMR: follower, 10 mV error criterion;
  - swing: inverting G = −1 stage with 100 kΩ.
  - DC sweeps were found to follow a non-physical bias-loop branch at their extremes, so DC-sweep values are reported only as superseded.
- **Slew rate:** a 0.5 → 1.0 V step with 20–80 % thresholds. This step stays within the ICMR at 1.62 V.

# 6. Results

## 6.1 Nominal (tt, 27 °C, 1.8 V, CL = 5 pF)

| Metric | pre | post_rc | wrap_rc | wrap_rc + switch | wrap_rc + full path (500 Ω/5 pF) |
|---|---|---|---|---|---|
| Supply current (µA) | 196.3 | 196.2 | 197.0 | 197.0 | 197.0 |
| Open-loop gain (dB) | 72.45 | 72.47 | 72.47 | 72.47 | 72.47 |
| UGF (MHz) | 14.88 | 14.22 | 14.28 | 14.07 | 11.32 |
| GBW (MHz) | 16.41 | 15.74 | 15.77 | 15.77 | 15.68 |
| Phase margin (°) | 63.61 | 63.58 | 63.79 | 61.84 | 42.37 |
| Gain margin (dB) | 23.03 | 23.08 | 23.05 | 22.97 | 19.90 |
| CMRR / PSRR+ / PSRR− (dB, 1 Hz) | 68.4 / 83.3 / 71.5 | 68.3 / 83.7 / 73.5 | 68.3 / 83.7 / 73.5 | — | — |
| Noise 1 kHz / 1 MHz (nV/√Hz) | 279.6 / 22.6 | 279.8 / 22.6 | 280.1 / 22.6 | 280.1 / 22.6 | 280.1 / 22.9 |
| ICMR (V) | 0.230–1.425 | 0.233–1.429 | — | — | — |
| Swing, 100 kΩ (V) | 0.007–1.745 | 0.007–1.743 | — | — | — |
| Slew rise / fall (V/µs) | 17.0 / 12.3 | 16.4 / 11.6 | 16.5 / 11.6 | 16.4 / 11.5 | 13.7 / 7.1 |
| Settling 1 % / 0.1 % (ns) | 47.8 / 56.3 | 50.8 / 59.8 | 50.3 / 59.8 | 51.8 / 81.8 | 201 / 299 |
| Overshoot, 100 mV (%) | 4.2 | 4.3 | 4.1 | 6.1 | 31.1 |
| Short-circuit source / sink (mA) | 1.21 / 0.154 | 1.16 / 0.154 | 1.21 / 0.154 | 1.15 / 0.154 | 1.07 / 0.153 |

**PSRR− difference.** PSRR− differs between pre and post by 2 dB because the schematic ties the M1/M2/R5 bulks to the global node `0` rather than to Vss. The layout follows the LVS reference (bulks on Vss), and `pre_eq` (73.6 dB) matches it.

## 6.2 Corners

**Corner sets:**
- **PVT:** 5 MOS corners × 4 temperatures × 3 supplies.
- **PDK resistor/capacitor corners:** all 19 `<fet>_<res><cap>` combinations provided by the PDK. `sf_lh` does not exist in the PDK.
- **Combined adverse cases:** 64 cases, R9/R5 ±30 % × ss/ff/sf/fs × the temperature/supply extremes.

**Resistor sensitivity library.** The ±30 % cases use a simulation-only library (`simulation/rlib/`), calibrated against the PDK's modelled range (R9 ±14.9 %, R5 −13.8/+13.3 %). The ±30 % range is an assumption, not a foundry tolerance.

| Metric | Worst | Condition |
|---|---|---|
| A0 | 57.2 dB | sf, R9 −29 %, R5 −30 %, −40 °C, 1.62 V |
| GBW | 12.0 MHz | ss_hh, 125 °C, 1.62 V |
| PM (5 pF) | 60.3° | sf_ll, −40 °C, 1.98 V |
| GM | 18.9 dB | — |
| IDD | 112 – 407 µA | — |
| ICMR (contained in) | 0.351 – 1.017 V | 1.62 V corners |
| Swing, 100 kΩ (contained in) | 0.045 – 1.434 V | — |
| Slew rise / fall | 8.9 / 6.5 V/µs | — |
| CMRR / PSRR+ / PSRR− | 48.7 / 54.8 / 47.7 dB | — |
| Short-circuit current | 0.41–2.07 mA source, ≥ 0.12 mA sink | — |

Every signal-path transistor stays in saturation in every condition.

![R9 sensitivity](../images/plots/res_sensitivity_R9.png)

![R5 sensitivity](../images/plots/res_sensitivity_R5.png)

## 6.3 Monte Carlo (tt_mm, N = 1000, paired seeds)

| Netlist | Vos mean | Vos σ (95 % CI) | P0.13 … P99.87 |
|---|---|---|---|
| pre-layout | −0.14 mV | 4.57 mV (4.38–4.78) | −13.4 … +14.1 mV |
| post-layout | −0.22 mV | 4.45 mV (4.27–4.66) | −13.5 … +11.1 mV |

- The pre/post difference is not significant (variance-ratio p ≈ 0.40).
- IDD is 197.6 ± 19.1 µA.
- **Layout effect:** the systematic layout-induced offset (≈ 12 µV) and the gradient effects (≤ 10 µV) are negligible compared with random mismatch.

![Monte Carlo offset](../images/plots/mc_offset_N1000.png)

## 6.4 Operating envelope through the Tiny Tapeout analog path

Phase margin of a unity-gain follower vs external load (tt, 27 °C; worst PVT in brackets):

| CL | core-only | switch only | 250 Ω / 2 pF | 500 Ω / 5 pF |
|---|---|---|---|---|
| 0.5 pF | 80.7° | 79.1° (79.1°) | 69.5° | 53.3° (52.8°) |
| 2 pF | 74.3° | 72.4° (72.2°) | 63.0° | 48.8° (48.3°) |
| 5 pF | 63.6° | 61.6° (61.2°) | 53.3° | 42.2° (41.8°) |
| 10 pF | 51.8° | 50.0° (49.5°) | 43.4° | 35.4° (35.0°) |
| 20 pF | 39.7° | 38.3° (37.8°) | 33.6° | 28.2° (27.8°) |

**Cross-check.** The full-wrapper extraction reproduces the core + path model to within 0.2° of phase margin.

**Spec-bound path (500 Ω / 5 pF):** overshoot is 24–43 % and closed-loop peaking is 3.0–6.9 dB.

**Source impedance:**
- Rs ≤ 1 kΩ is benign.
- Rs = 10 kΩ limits the closed-loop bandwidth to ≈ 3.8 MHz.

![Envelope vs load](../images/plots/envelope_vs_load.png)

![Phase-margin map](../images/plots/envelope_pm_map.png)

## 6.5 Startup and DC operating points

**Supply-sequence runs.** 242 runs all reach the normal bias point:
- supply ramps from 1 ns to 10 ms;
- 5 power cycles;
- 5 fast-edge cycles;
- brown-outs to 0.3/0.6/0.9/1.2 V;
- PVT extremes and R9/R5 ±30 %, on both the schematic and the layout netlist.

**The high-current DC solution.**
- An open-loop DC sweep at its extreme converged to a high-current solution (IDD ≈ 2.5 mA).
- `.nodeset` forcing found 0 such equilibria in 44 attempts.
- 712 transients started from forced states all returned to the normal bias within 30 µs.
- *[Corrected 2026-11-28]* An earlier version said the solution is "dynamically unstable". That is superseded.
  - A 300 µs transient started from the same kind of solution (sf, 27 °C, 1.62 V; IDD 2.66 mA) stays there. It is an equilibrium of the simulated equations.
  - It is **non-physical**: 83 node voltages lie outside the 0 … 1.62 V rails (R9 terminal −4.76 V, VGND mesh nodes ≈ −3.3 V).
  - It is **unreachable from any physical state**: every forced-state transient (616 at wrapper level, 712 at core level) and every supply sequence returns to the normal bias.
  - It is identical in rev3 and rev4C. See `LOGO_REGRESSION_REPORT.md` §7.2.

![Startup](../images/plots/startup.png)

# 7. Recommended operating conditions (from simulation)

| Parameter | Range |
|---|---|
| VDPWR | 1.62 – 1.98 V |
| Temperature | −40 to 125 °C (simulated) |
| Input common-mode | 0.40 – 1.00 V (all corners); 0.25 – 1.40 V at 1.8 V, 27 °C |
| Output swing | 0.10 – 1.40 V, ≥ 10 kΩ load |
| Output current | source ≤ 0.3 mA; sink ≤ 0.1 mA |
| Load capacitance (unity gain) | ≤ 2 pF at the worst-case path; ≤ 5 pF if the path is ≤ 250 Ω / 2 pF; larger loads only with gain ≥ 2 or an isolation resistor |
| Source impedance | ≤ 1 kΩ for full bandwidth |
| Offset | \|Vos\| < 14 mV (3σ) |

# 8. Risks and limitations

1. **R9 width (0.6 µm, `res_xhigh_po`).**
   - The generic width is permitted, but it is not an e-test-characterized width.
   - Silicon spread of the bias current is therefore uncertain.
   - Simulation stays robust within ±30 % (IDD 147–294 µA at tt, PM ≥ 60.8°).
   - Measure IDD first.
2. **Analog pin path.** The real path impedance lies between "switch only" and the specification bound, and it dominates the stability margin at unity gain.
3. **Random offset.** σ ≈ 4.5 mV, with no trimming.
4. **Switch model provenance.**
   - The switch model was extracted from the `tt_asw_3v3` layout of the published SKY shuttles.
   - Its tree is identical across ttsky25a through ttsky26c.
   - The ttsky26d multiplexer is not yet published.
5. **Simulation only.** No silicon data exists yet.
6. **rev4C electrical regression: complete (2026-11-29).** All 10 families give results equivalent to rev3 within their thresholds; see `documentation/LOGO_REGRESSION_REPORT.md`.
7. **Logo after fill.** The chip-level dummy fill places met4 squares in the gaps of the logo. This lowers its visual contrast; it has no electrical effect.

# 9. Reproduction

See `README.md` § "Reproducing the results". The flow needs:
- Magic, Netgen, Xschem, ngspice and KLayout;
- the shuttle PDK `0536d02d`, installed with ciel.

`scripts/reproduce_layout.sh` regenerates and verifies the layout without touching the production files.

# Appendix: provenance

- **File provenance:** `documentation/SOURCES.md` lists every repository file with its source path in the original project and its SHA-256.
- **Portability changes:** `documentation/PORTABILITY_CHANGES.md` lists the path-only edits made to script copies.
- **Engineering record:** `documentation/engineering_record/` holds the dated working documents.
  - They include the history of rev2. Rev2 failed the official analog-pin check; that was fixed in rev3.
  - They also hold earlier simulation results, later superseded (local PDK, DC-sweep ICMR, N = 200 Monte Carlo).
  - Where the engineering record differs from this report, this report applies. For rev4C, `LOGO_REGRESSION_REPORT.md` and `SILICON_ART_REPORT.md` also apply.

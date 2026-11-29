# Logo regression report: rev3 → rev4C (DUTh-FET met4 silicon art)

**Status: COMPLETE — rev4C approved for production by the owners on 2026-11-29.** Last updated 2026-11-29 04:40 CET.
- rev4C is the **production revision**, submitted through https://github.com/JasonDim/ttsky26d-duth-opamp.
- rev3 (`e01290a6…a774ff`) is the verified fallback, published on `main` (tag `rev3-fallback`).

## Summary
- **Physical.** Only the floating met4 logo is added (layer-by-layer XOR). DRC 0, LVS unique match, antenna 0, official precheck 17/17 (local and in GitHub Actions CI), fill-compatible, reproducible from the repository sources. The R9 rpm.1 Magic finding is an artefact of reading GDS without mask hints, identical in rev3.
- **Netlist.** C-only extraction exactly equivalent. R+C extraction numerically equivalent: one VGND mesh element +0.59 %, max effective VGND ΔR 0.005 Ω. The logo couples only to VGND (66.3 fF).
- **Electrical.** All 10 regression families are complete; every compared metric passes its threshold, and no metric is above the investigation threshold:
  - nominal, 1 ms ramp (paths none/A/B), startup waveforms, PVT (60);
  - DC point and startup (616 forced states, 121 supply sequences);
  - R/C corners (57), load (72), resistor sensitivity (77), Monte Carlo (1000), envelope (308).
- **Equivalence.** rev3 ↔ rev4C largest raw-waveform deviation 34 µV over all PVT corners; Monte Carlo paired max ΔVos 3.0 µV; σ(Vos) 4.405 mV in both.
- **No new startup or stability failure.** The only anomalies are a known non-physical DC solution of the device models: nodes out of the rails, down to −10.8 V. It is reached only by unconditioned DC solves, identically in rev3 and rev4C, and never from any physical state.
  - It affected 1 PVT settle deck, 2 of 1000 Monte Carlo seeds and 1 resistor-sensitivity condition.
  - Each was re-evaluated from a physical power-up, and all are normal and identical in both revisions (§7.2 and the family rows).

**Classification:**
- **VERIFIED** — re-checked from primary output files on 2026-11-28.
- **REPORTED** — taken from an earlier log, not re-run.
- **INCOMPLETE** — started or planned, with no final result.

## 1. What changed

| | rev3 (fallback) | rev4C (production) |
|---|---|---|
| GDS SHA-256 | `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff` | `6617a711d6c15f89465c7318455287252b473e17da93feed6b135e0d63b9d707` |
| LEF SHA-256 | `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631` | `7722b74fe889283388bebb7018347cc9ec393973b4607a5b4095c5ae93175155` |
| Cells | 19 + top | 19 + top + `tt_um_duth_opamp_logo` |
| Artwork | — | DUTh-FET logo, met4.drawing 71/20 only. 87.6 × 87.6 µm, 53 polygons, 2832.68 µm². Bbox (65.7, 93.2)–(153.3, 180.8) µm; instance at (64.7, 92.0), R0. Electrically floating; no fill blocker. |

**Nothing else changed:** no amplifier geometry, schematic, power routing, pin, label or LEF PIN definition. The evidence is in §2.

## 2. Physical verification (all VERIFIED from logs unless marked)

Evidence: [`verification/logo_rev4C/`](../verification/logo_rev4C) and [`verification/precheck/local_ttsky26d_21568ef7_rev4C/`](../verification/precheck/local_ttsky26d_21568ef7_rev4C).

| Check | rev3 | rev4C | Result |
|---|---|---|---|
| Layer-by-layer XOR (all layers, polygons and labels) | — | Only 71/20 changes, +2832.680 µm²; removed 0.000 µm² everywhere. Added met4 == logo polygons exactly. 180 labels identical. No cell removed. Top-level instances other than the logo unchanged. | **ONLY_LOGO_ADDED** ([`compare_rev3.txt`](../verification/logo_rev4C/compare_rev3.txt)) |
| Clearances from the logo | — | 7.7 µm to met4 (the VGND stripe) and to the right tile edge; ≥ 38.4 µm to met3/met2/met1; 0 overlap | PASS |
| Magic `drc(full)` during the build (.mag, every cell) | 0 | 0 | PASS |
| Magic `drc(full)`, exported GDS, every cell, *without* `gds maskhints` | 3 (rpm.1, R9) | 3 (rpm.1, R9; identical) | no new finding (§5) |
| Magic `drc(full)`, exported GDS, every cell, *with* `gds maskhints yes` (as the official precheck reads) | **0** | **0** | PASS ([`rpm1_maskhints/`](../verification/logo_rev4C/rpm1_maskhints)) |
| KLayout `sky130A_mr.drc` (shuttle PDK) FEOL + BEOL + offgrid | 0 | 0 | PASS |
| KLayout floating-metal option (informational; not enabled by the precheck) | 24 (template pins) | 77 (24 + 53 logo polygons) | expected |
| Core LVS vs Xschem reference | match uniquely | match uniquely | PASS |
| Wrapper LVS (.mag extraction) | match uniquely | match uniquely, 0 property errors | PASS |
| Wrapper LVS, exported GDS re-extracted | match uniquely | match uniquely, 0 property errors | PASS |
| Extracted device inventory (core and wrapper) | 47 | 47, identical model, connectivity and parameters | PASS |
| Logo nets in the LVS netlist | — | none | PASS |
| Shorted-port warnings | 24, all VGND (tied digital outputs) | 24, all VGND | identical |
| Antenna (Magic `antennacheck`, exported GDS) | 0 | 0 violation messages | PASS |
| LEF | — | SIZE 161.000 × 225.760 identical; 53 PIN blocks identical; met4 OBS extended to x = 153.3 µm, fully covering the logo | PASS ([`lef_check.txt`](../verification/logo_rev4C/lef_check.txt)) |
| **Official TT precheck** (tt-support-tools `21568ef7`, as used by `tt-gds-action@ttsky26d`) | 17/17 | **17/17 PASS**; Magic DRC COUNT 0 | PASS |
| Reproducibility | rebuild XOR identical | Rebuild from this repository: core DRC 0, core LVS match, wrapper DRC 0, logo regenerated from the PNG with identical geometry, logo-wrapper DRC 0, wrapper LVS match, XOR vs candidate GDS identical on 26 layers, rebuilt LEF byte-identical | PASS ([`reproduce/`](../verification/logo_rev4C/reproduce)) |

## 3. Extracted-netlist equivalence

Script: [`pex_equivalence.py`](../verification/logo_rev4C/netlist_equivalence/pex_equivalence.py).
- Element names are stripped and two-terminal node order is canonicalised.
- Elements touching a logo node (`m4_<x>_<y>#`) are separated out.
- The rest are compared exactly, and again with VGND sub-node labels (`VGND.tN`) wildcarded.

### 3.1 C-only extraction: **EXACT equivalence** (VERIFIED)

| | rev3 | rev4C |
|---|---|---|
| Elements | 140 | 294 = 140 + 154 logo capacitors |
| Non-logo elements differing | — | **0** (byte-identical lines, no wildcarding needed) |
| Devices | 47 | 47, identical |
| Logo capacitors | — | 53 to VGND (66.32 fF total) + 101 logo↔logo; **0 to any signal, bias or supply net** |

### 3.2 R+C extraction: **not exactly equivalent; numerically equivalent** (VERIFIED)

| Item | Result |
|---|---|
| Elements | rev3 5950; rev4C 6104 = 5950 non-logo + 154 logo capacitors. The logo has **no resistors and no devices**. |
| Devices | 47 = 47, identical model, terminals and parameters. The only difference is the labels of VGND sub-nodes (110 lines). |
| Capacitors on functional nets | identical on all 96 net-pair groups |
| Resistors | 5694 net-pair groups. **One VGND mesh resistor differs: 3873.34 Ω → 3896.22 Ω (+22.88 Ω, +0.59 %).** It appears 25 times, because Magic emits the VGND mesh once per aliased port (VGND plus the 24 tied `uo_out`/`uio_out`/`uio_oe`). Every other resistor value is identical. |
| Effective resistance, VGND port → each of the 29 device terminals on VGND (`vgnd_resistance.py`) | 260 vs 260 resistors; **max \|ΔR\| = 0.005 Ω**, median R 98.4 Ω. Re-run on 2026-11-28; output identical to the stored result. |

**Interpretation:**
- The VGND metal geometry is identical (XOR), so the 0.59 % change in one mesh element is an artefact of how Magic `extresist` divides the plane. It is not a physical change.
- Its effect on any device terminal is 5 mΩ, 0.005 % of the median path resistance.
- The capacitive load of the logo sits entirely on VGND.

### 3.3 Why the VGND extraction differed at all (VERIFIED)

- Variant A (100 µm logo, 2.5 µm from the VGND stripe) changed the extracted VGND mesh much more: 254 vs 260 resistors, and +70.9 Ω on one R5 terminal path ([`vgnd_resistance_rev3_vs_A_superseded_variant.txt`](../verification/logo_rev4C/netlist_equivalence/vgnd_resistance_rev3_vs_A_superseded_variant.txt)).
- **Control experiment (VERIFIED, re-analysed 2026-11-28).** rev3 plus one isolated 2 × 2 µm met4 square at (150–152, 205–207) µm, extracted with the same script ([`control_dot_equivalence.json`](../verification/logo_rev4C/netlist_equivalence/control_dot_equivalence.json)):
  - all 47 devices and every R and C value are identical;
  - only 22 lines differ, and only in VGND sub-node *labels*;
  - effective VGND ΔR = 0.000 Ω.
  - So adding unconnected met4 changes the extractor's node numbering even when it is far from VGND, without changing any value.
- rev4C sits 7.7 µm from the stripe. There, the effect is the single 0.59 % mesh element in §3.2; at 2.5 µm (variant A) it was much larger.
- The VGND metal is geometrically identical in all three cases (XOR), so these value changes come from extraction, not from the physical conductor.
- **Inference (not separately proven):** the mechanism is Magic `extresist` decomposing the met4 plane into different tiles when large met4 shapes are nearby.
- Either way, it is bounded by the measured 0.005 Ω effective difference.

## 4. Floating-metal simulation methodology

- **The problem:** the logo polygons have no DC path, so ngspice reports a singular matrix.
- **The fix, for simulation only:** each of the 53 logo nodes gets a 1 TΩ resistor to VGND, in a *copy* of the netlist (`simulation/models/tt_um_duth_opamp_pex_rc_simshunt.spice`). The layout has no such connection.
- **Sensitivity:** with 1000 TΩ instead of 1 TΩ, no nominal metric moved beyond the regression thresholds ([`compare_C_vs_C_shunt1e15.md`](../verification/logo_rev4C/regression/compare_C_vs_C_shunt1e15.md)).
  - In the 1000 TΩ run, the 1 ms ramp (`su_vslow`) timed out at the harness limit for paths none and A. It completed for path B.
- **Controlled comparison:** rev3 and rev4C are both simulated as the full wrapper R+C extraction (`wrap_rc`), with identical testbenches, conditions and simulator settings. Each revision runs in its own working directory.

**Regression thresholds.** These are investigation thresholds, not circuit specifications:
- 1 % relative for linear metrics;
- 0.1 dB for dB metrics;
- 0.1° for phase margin;
- 10 µV for systematic offset;
- max(10 mV, 1 %) for voltages;
- max(1 ns, 1 %) for times;
- 0.5 %-points for overshoot.

## 5. R9 rpm.1 finding

| Finding | Status |
|---|---|
| Magic reports `Width of RPM/URPM < 1.27um (rpm.1)` in `r2_R9` (and in its parents) when the exported GDS is read **without** `gds maskhints`. **Identical in rev3 and rev4C.** | VERIFIED |
| The same GDS read **with** `gds maskhints yes` gives 0 errors in every cell, for both revisions. The rule is **active** in the local shuttle-PDK tech file (`cifwidth rpm_generate 1270` at line 4427 of `sky130A.tech`). | VERIFIED |
| The official precheck `magic_drc.tcl` (tt-support-tools `21568ef7`) reads the GDS with `gds maskhints yes`. Its Magic DRC count for rev4C is 0. | VERIFIED |
| The TT shuttle CI (`TinyTapeout/tinytapeout-sky-26a`, `.github/workflows/gds.yaml`) also comments out `cifwidth rpm_generate 1270` in `sky130A.tech`, with the step name "Disable rpm.1 check in sky130A.tech (false positives)". It cites librelane#928 and open_pdks PR #504. | VERIFIED (fetched 2026-11-28) |

**What librelane #928 is.**
- It is an **open enhancement issue**: "Use `gds maskhints yes` when reading GDS in magic".
- It describes the cause. Without mask hints, Magic regenerates the rpm/urpm layers from the resistor device and makes them narrower than the drawn ones.
- It is **not a foundry waiver** and not an official rule exception.

**Conclusion:**
- The drawn URPM in R9 is rule-conformant; that is how R9 passes when read with mask hints.
- The finding is an artefact of how Magic reads the GDS, and drawing the logo did not create or change it.
- The pass in the official precheck relies on the maskhints read, not on the CI's rule-disable step.

## 6. Manufacturing density and dummy fill (VERIFIED)

**Drawn density** ([`density_rev3_vs_C_20261128.txt`](../verification/logo_rev4C/density/density_rev3_vs_C_20261128.txt)):
- Every layer is identical except met4: 1900.5 → 4733.2 µm², i.e. 5.23 → 13.02 % of the tile, and the peak 50 µm window 36.8 → 37.9 %.
- No met5.

**After local fill generation** (Magic `generate_fill`, [`fill_check_C.json`](../verification/logo_rev4C/fill/fill_check_C.json)):

| Layer | rev3 tile % / max 50 µm window % | rev4C | fill–design spacing violations | fill–design overlap |
|---|---|---|---|---|
| diff/tap | 47.4 / 52.7 | 47.4 / 52.7 | 0 | 0 |
| poly | 10.7 / 18.4 | 10.7 / 18.4 | 0 | 0 |
| li1 | 54.1 / 59.8 | 54.1 / 59.8 | 0 | 0 |
| met1 | 51.9 / 54.8 | 51.9 / 54.8 | 0 | 0 |
| met2 | 52.3 / 54.9 | 52.3 / 54.9 | 0 | 0 |
| met3 | 48.5 / 59.2 | 48.5 / 59.2 | 0 | 0 |
| met4 | 48.9 / 60.8 | 49.4 / 60.8 | 0 | 0 |

**Fill inside the logo:**
- Fill met4 inside the logo bounding box totals 1432 µm². It lies in the gaps between logo features and lowers the visual contrast of the art.
- This is cosmetic. No fill blocker is used, as requested.
- The chip-level metal limit (metal ≤ 60 % in 700 µm windows) is far from reached.

## 7. Electrical regression (R+C full wrapper, shuttle PDK)

Working directories (engineering record):
- `opamp_research/layout/rev4_logo/sim/regression/` — the first campaign, interrupted 2026-11-26 16:28; kept unchanged;
- `…/sim/regression_resume_20261128/` — the resumed campaign, started 2026-11-28 13:55.

| Family | Conditions | Status | Result |
|---|---|---|---|
| nominal (tt, 27 °C, 1.8 V, 5 pF; paths none / A = extracted TT switch / B = 500 Ω + 5 pF bound) | 3 | **COMPLETE** | All 47 metrics identical within thresholds; max relative Δ 0.003 % (systematic offset, 0.39 nV) ([`compare_rev3_vs_C.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C.md)) |
| nominal, C-only extraction | 3 | **COMPLETE** | identical ([`compare_rev3_conly_vs_C_conly.md`](../verification/logo_rev4C/regression/compare_rev3_conly_vs_C_conly.md)) |
| 1 ms supply ramp, path none | 1 | **COMPLETE** | identical: IDD 197.04 µA, Vout 0.9000 V, net4 0.6683 V, t90 794.4 µs |
| 1 ms supply ramp, paths A/B (`vslow_AB`) | 2 | **COMPLETE** | Both revisions start correctly on both paths, with 0 errors and 0 null values: IDD 197.037 µA, Vout 0.90001 V, net4 0.66831 V, identical. t90 794.447 / 794.440 µs (A / B); largest difference 0.1 ns ([`compare_rev3_vs_C_vslow_AB.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_vslow_AB.md)) |
| pvt (5 corners × −40/27/85/125 °C × 1.62/1.8/1.98 V; 18 tests per corner) | 60 | **COMPLETE** (one metric not measured; explained) | 60/60 corners in both revisions, 0 simulator errors. **All 45 metrics PASS** the thresholds ([`compare_rev3_vs_C_pvt.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_pvt.md)).<br>Raw waveforms over all 60 corners: max absolute Δ 34 µV (Bode); relative ≤ 1.1 × 10⁻⁶ of range for all outputs except ICMR-dn (5.7 × 10⁻⁴, i.e. 15.5 µV) and the case below ([`raw_waveform_diff_after_pvt.md`](../verification/logo_rev4C/regression/raw_waveform_diff_after_pvt.md)).<br>**`settle_1pct_ns` is null at sf/27 °C/1.62 V in both revisions.** In that deck the ngspice DC solve (no `uic`) lands on the known alternative high-current equilibrium: IDD 2.66 mA, Vout 0.099 V (previously recorded for rev3 in `engineering_record/SUBMISSION_READINESS.md`), so no step response is measured.<br>Diagnostic ([`diag_settle_sf27_162/`](../verification/logo_rev4C/regression/diag_settle_sf27_162)): the same step after a physical 10 µs power-up from 0 V settles in 54.75 ns (1 %) / 68.25 ns (0.1 %) with 3.2 % overshoot, identical in rev3 and rev4C (max ΔVout 3 nV). It matches the core-level PVT for this corner (55.25 / 68.75 ns). The power-up tests of this corner (100 ns and 10 µs ramps) reach Vout 0.8100 V and IDD 187.4 µA. Whether the alternative equilibrium can persist in a transient is tested by the dcpoint family. |
| dcpoint (11 conditions: normal operating point; DC solutions in follower/open-loop; 616 transients from forced initial states; 121 supply sequences) | 11 / 22 / 616 / 121 | **COMPLETE** | Both revisions: 0 errors. **616/616 forced-state transients and 121/121 supply sequences end at the normal bias.** IDD at the end 112.15–409.88 µA, against a normal range of 112.65–409.50 µA. 0 high-current DC solutions in the dcsol set.<br>rev3 ↔ rev4C max |Δ|: IDD 0.1 nA (3.8 × 10⁻⁷), peak transient IDD 1 nA, net4 0.1 µV ([`compare_rev3_vs_C_dcpoint.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_dcpoint.md)).<br>**Open point (identical in rev3 and rev4C; not a logo regression):** the alternative high-current DC solution found in the PVT settle deck at sf/27 °C/1.62 V (IDD 2.66 mA, Vout 0.099 V) was held for the full 12 µs of that transient. It is shown to be a **non-physical solution of the model equations, unreachable from any physical state** (§7.2). |
| load (CL 0.5–20 pF × paths none/A/B, full tests; series isolation R 1/10/100 kΩ on paths A/B; corner stability ss/ff/sf/fs × −40/125 °C × 1.62/1.98 V × 0.5/5/20 pF at the 500 Ω/5 pF bound) | 18 + 6 + 48 = 72 | **COMPLETE** | 72/72 conditions in both revisions, 0 errors. **All 26 metrics PASS** ([`compare_rev3_vs_C_load.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_load.md)).<br>Null values (identical in both revisions) are exactly the tests these subsets do not request: operating point, slew and startup for the isolation-R and corner-stability subsets, and open-loop AC for the isolation-R subset. Checked per condition: 0 requested metrics missing.<br>Worst-case phase margin at the path bound over corners and loads: 27.86° (20 pF) … 55.51°, identical. This is consistent with the documented ≤ 2 pF unity-gain load recommendation. |
| rccorners (19 PDK R/C corner combinations × 3 T/V points: 27 °C/1.8 V, −40 °C/1.98 V, 125 °C/1.62 V) | 57 | **COMPLETE** | 57/57 conditions in both revisions, 0 errors, 0 null values. **All 30 metrics PASS** ([`compare_rev3_vs_C_rccorners.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_rccorners.md)) |
| res (R9 ±10/20/30 %, R5 ±30 % and combinations at tt; plus 64 adverse cases: ss/ff/sf/fs × R9/R5 ±30 % × −40/125 °C × 1.62/1.98 V) | 13 + 64 = 77 | **COMPLETE** (one condition re-evaluated, below) | 77/77 in both revisions. **All 37 metrics PASS** ([`compare_rev3_vs_C_res.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_res.md)). The ICMR/swing nulls (64) are the adverse subset, which does not request those tests (by design).<br>**sf, R9 +30 %, R5 +30 %, 125 °C, 1.62 V:** in both revisions the unconditioned DC solve converged to the non-physical high-current solution (IDD 2.68 mA), so `ac`/`clac` failed and the op-derived values are invalid. Its power-up tests (100 ns, 10 µs, 1 ms) all reach the normal state: IDD 183.8 µA, Vout 0.8100 V; settle 62.75 ns.<br>Re-evaluated with `.nodeset` from the physical power-up end state ([`diag_res_sf_r130_125_162/`](../verification/logo_rev4C/regression/diag_res_sf_r130_125_162)): IDD 183.81 µA, A0 68.53 dB, UGF 11.45 MHz, PM 64.73°, GM 24.2 dB, closed-loop BW 18.08 MHz. Identical in rev3 and rev4C, and consistent with the core-level campaign (68.49 dB, 11.41 MHz, 64.57°, 18.05 MHz). |
| mc (tt_mm, N = 1000, same seeds for both revisions; follower at VCM 0.9 V) | 1000 | **COMPLETE** (after the artefact correction below) | **σ(Vos) = 4.405 mV in both revisions**; mean 0.009 mV, IDD 198.3 ± 19.8 µA, max |Vos| 13.99 mV. **Paired max |ΔVos| rev4C − rev3 = 3.0 µV.** Consistent with the core-level 4.45 mV.<br>**Correction applied and disclosed.** The harness takes each sample from an unconditioned DC solve. Seed 495 (both revisions) and seed 999 (rev3 only) converged to the non-physical high-current solution: IDD 3.9 mA, 84 nodes below −0.1 V, down to −10.8 V. This inflated the raw σ to 31.8 / 22.8 mV.<br>Those seeds were re-simulated after a physical power-up: 3.123 mV and 1.775 mV, identical in both revisions. Seed 999 cross-check: rev4C's DC solve landed on the physical solution, equal to the power-up value within 2 nV. No seed is excluded ([`diag_mc_outliers/`](../verification/logo_rev4C/regression/diag_mc_outliers)). |
| waves (20 µs startup waveforms; paths none/B at tt 27 °C 1.8 V, ss −40 °C 1.62 V, ff 125 °C 1.98 V) | 6 | **COMPLETE** | Identical sample grids, 0 errors. Max \|ΔIDD\| 51 pA; max \|ΔVout\| 18 nV over the whole waveform ([`compare_waves_rev3_vs_C.md`](../verification/logo_rev4C/regression/compare_waves_rev3_vs_C.md)) |
| envelope (CL 0.5–20 pF × path none / A / generic R 150–500 Ω × C 1–5 pF; plus all corners × −40/125 °C × 1.62/1.98 V × 5 loads on path A and on the 500 Ω/5 pF bound) | 308 | **COMPLETE** | 308/308 in both revisions, 0 errors, 0 null values. **All 11 metrics PASS** ([`compare_rev3_vs_C_envelope.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_envelope.md)).<br>Worst phase margin at the 500 Ω/5 pF bound over 21 conditions each: 48.43° (2 pF), 41.89° (5 pF), 27.86° (20 pF), identical in both revisions and consistent with the published envelope. |

### 7.2 The alternative high-current DC solution (identical in rev3 and rev4C)

Evidence: [`regression/diag_settle_sf27_162/`](../verification/logo_rev4C/regression/diag_settle_sf27_162).

**Where it appeared.**
- In the PVT settle deck at sf/27 °C/1.62 V (follower, VIN = 0.76 V), the ngspice DC solve (no `uic`) converged to IDD 2.66 mA and Vout 0.0988 V.
- In both revisions it gives the identical solution, to 5 digits.

**Persistence.**
- A 300 µs transient started from that solution stays there: Vout 0.0988 V and IDD 2.66 mA at 10, 50, 100 and 300 µs, in both revisions.
- So it is an equilibrium of the simulated equations. The earlier engineering record called it "dynamically unstable". That wording is **not supported** by this test and is superseded here.

**It is not a physical state.** In that solution:
- **83 node voltages lie below −0.1 V**, although the supply is 0 … 1.62 V:
  - R9 terminal −4.76 V;
  - MS3 drain −3.78 V;
  - VGND mesh nodes about −3.3 V;
  - an internal resistor terminal −10.7 V;
- one node lies at +5.97 V ([`out_of_rail_nodes.txt`](../verification/logo_rev4C/regression/diag_settle_sf27_162/out_of_rail_nodes.txt)).

A circuit of MOSFETs, resistors and capacitors supplied between 0 and 1.62 V cannot hold DC node voltages outside the rails. Holding the extracted ground mesh at −3.3 V would also need currents many orders of magnitude above 2.66 mA. It is a spurious solution of the device models evaluated far outside their valid range.

**It is not reachable from a physical state** (all identical in rev3 and rev4C):
- 616/616 transients from forced initial states, with every node within the rails, return to the normal bias.
- 121/121 supply sequences and all power-up tests (100 ns, 10 µs, 1 ms ramps; paths none/A/B) reach the normal bias.
- At the same corner, the step response after a physical power-up is normal: 54.75 ns to 1 %.

**Conclusion.** This is not a design defect and not a logo regression. It is a simulator artefact that only a DC solve without initial conditions can produce, which is why measurements must not start from an unconditioned DC solve at this corner. No action on the layout is required.

### 7.1 Simulation integrity checks (VERIFIED)

**Determinism.**
- For every condition and test where both runs finished, the raw outputs of the interrupted 2026-11-26 run and the resumed 2026-11-28 run were compared.
- All **202 non-empty output files are byte-identical** (rev3 109, C 93).
- So the simulations are reproducible. The interrupted run's non-empty outputs were valid; only its zero-byte files, written at the moment of interruption, were corrupt, and those are rerun.

**Raw-waveform equivalence rev3 ↔ rev4C** ([`raw_waveform_diff.py`](../verification/logo_rev4C/regression/scripts/raw_waveform_diff.py)). Interim, over every condition finished so far, including PVT corners:
- The worst deviation of any simulated waveform (Bode, noise, ICMR/swing sweeps, transient ICMR/swing, settling) is **3.95 × 10⁻⁵ of the signal range** (5.65 µV, DC ICMR sweep at ss/−40 °C/1.62 V).
- Every other output deviates by ≤ 1.1 × 10⁻⁶ of its range.
- Time and frequency points are identical in every pair.
- This is the expected consequence of §3.2: numerically equivalent, not bit-identical.

**Null results are not passes.**
- `compare_results.py` skips metrics that are null in either revision. Every family is therefore also checked with [`completeness_check.py`](../verification/logo_rev4C/regression/scripts/completeness_check.py), which flags missing conditions, simulator errors and null metrics.
- A family is reported as COMPLETE only with none of them.
- In the 2026-11-26 run, the 1 ms-ramp results for paths A/B were null without an error entry. These are artefacts of the processes being stopped for memory, not results; the same artefact was reproduced on 2026-11-28 when a run was stopped. The family is rerun (vslow_AB).

**Harness incidents in the resumed campaign** (documented in `scripts/NOTES.txt` and in the engineering record):
- Two startup races occurred between concurrent processes initialising the same working directory.
- C pvt failed to start and was restarted.
- rev3 vslow_AB loaded the unpatched simulation library: no `save` limit and a 1800 s timeout. It was stopped and restarted after the patch was verified in every deck.
- No result from an affected process is used.

## 8. Limitations and open points
- **Simulation harness:** samples taken from an unconditioned DC solve can land on the non-physical high-current solution (§7.2). Affected samples were identified by IDD > 1 mA or out-of-rail nodes, and re-evaluated from a physical power-up. Future campaigns should initialise operating points from a power-up transient or with `.nodeset`.
- **Resolved 2026-11-28; re-verified 2026-11-29:** the official GitHub Actions precheck, with the CI's nix-built Magic, passes 17/17 with Magic DRC count 0 for rev3 (tag `rev3-fallback`, commit `00a86ac`, [run 46299663266](https://github.com/JasonDim/duth-sky130-opamp-tinytapeout/actions/runs/46299663266)) and for rev4C (`main` / tag `rev4C-production`, commit `68c821b`, [run 46299663332](https://github.com/JasonDim/duth-sky130-opamp-tinytapeout/actions/runs/46299663332)). The GDS/LEF in the CI submission artifacts are byte-identical to the verified checksums.
  - The first CI runs (46155693786 for rev3, 46156231420 and 46297679000 for rev4C, also 17/17) ran on the commit hashes from before the 2026-11-29 history rewrite. That rewrite removed automated co-author trailers from the commit messages only; the file trees are identical.
  - The official fabrication submission was verified independently in https://github.com/JasonDim/ttsky26d-duth-opamp ([run 46294997424](https://github.com/JasonDim/ttsky26d-duth-opamp/actions/runs/46294997424), 17/17).
- Logo appearance after foundry fill and under the TT met5 power grid can only be judged on silicon.
- Simulation results are not measurements.

## 9. Acceptance criteria (from the owner) — current status

| Criterion | Status |
|---|---|
| No new physical verification violations | MET (§2, §5) |
| Unique LVS match | MET |
| Official local precheck 17/17 | MET (also in GitHub Actions CI, 17/17) |
| No material electrical degradation | MET: all families complete, every metric within threshold, raw waveforms ≤ 34 µV apart (§7) |
| No new startup or stability failures | MET: 616/616 forced-state, 121/121 supply-sequence and all power-up tests normal; stability at the path bound identical (§7, §7.2) |
| Satisfactory regression evidence | MET: 10/10 families with completeness checks; artefacts disclosed and resolved |
| Consistent documentation and manifests | MET at commit (MANIFEST and SOURCES_rev4C regenerated; links checked) |
| Owner's explicit final approval | **GIVEN** (2026-11-29) |

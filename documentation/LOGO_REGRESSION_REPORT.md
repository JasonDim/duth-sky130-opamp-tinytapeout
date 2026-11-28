# Logo regression report: rev3 → rev4C (DUTh-FET met4 silicon art)

**Status: IN PROGRESS.** Last updated 2026-11-28 15:45 CET.
- rev4C is a **release candidate. It is not approved for production.**
- rev3 (`e01290a6…a774ff`) is the verified fallback.
- Sections marked **INCOMPLETE** are not passed.

**Classification:**
- **VERIFIED** — re-checked from primary output files on 2026-11-28.
- **REPORTED** — taken from an earlier log, not re-run.
- **INCOMPLETE** — started or planned, with no final result.

## 1. What changed

| | rev3 (fallback) | rev4C (candidate) |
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
| pvt (5 corners × −40/27/85/125 °C × 1.62/1.8/1.98 V; 18 tests per corner) | 60 | **COMPLETE** (one metric not measured; explained) | 60/60 corners in both revisions, 0 simulator errors. **All 45 metrics PASS** the thresholds ([`compare_rev3_vs_C_pvt.md`](../verification/logo_rev4C/regression/compare_rev3_vs_C_pvt.md)).<br>Raw waveforms over all 60 corners: max absolute Δ 34 µV (Bode); relative ≤ 1.1 × 10⁻⁶ of range for all outputs except ICMR-dn (5.7 × 10⁻⁴, i.e. 15.5 µV) and the case below ([`raw_waveform_diff_after_pvt.md`](../verification/logo_rev4C/regression/raw_waveform_diff_after_pvt.md)).<br>**`settle_1pct_ns` is null at sf/27 °C/1.62 V in both revisions.** In that deck the ngspice DC solve (no `uic`) lands on the known alternative high-current equilibrium: IDD 2.66 mA, Vout 0.099 V (previously recorded for rev3 in `SUBMISSION_READINESS.md`), so no step response is measured.<br>Diagnostic ([`diag_settle_sf27_162/`](../verification/logo_rev4C/regression/diag_settle_sf27_162)): the same step after a physical 10 µs power-up from 0 V settles in 54.75 ns (1 %) / 68.25 ns (0.1 %) with 3.2 % overshoot, identical in rev3 and rev4C (max ΔVout 3 nV). It matches the core-level PVT for this corner (55.25 / 68.75 ns). The power-up tests of this corner (100 ns and 10 µs ramps) reach Vout 0.8100 V and IDD 187.4 µA. Whether the alternative equilibrium can persist in a transient is tested by the dcpoint family. |
| dcpoint (DC solutions, forced initial conditions, supply sequences) | — | **INCOMPLETE (queued)** | — |
| load (CL 0.5–20 pF × paths; isolation R; corner stability at the 500 Ω/5 pF bound) | 72 | **INCOMPLETE (queued)** | — |
| rccorners (19 R/C corner combinations × 3 T/V) | 59 | **INCOMPLETE (queued)** | — |
| res (R9/R5 ±30 %, alone and with adverse corners) | 77 | **INCOMPLETE (queued)** | — |
| mc (tt_mm, N = 1000, same seeds for both revisions) | 1000 | **INCOMPLETE (queued)** | — |
| waves (20 µs startup waveforms; paths none/B at tt 27 °C 1.8 V, ss −40 °C 1.62 V, ff 125 °C 1.98 V) | 6 | **COMPLETE** | Identical sample grids, 0 errors. Max \|ΔIDD\| 51 pA; max \|ΔVout\| 18 nV over the whole waveform ([`compare_waves_rev3_vs_C.md`](../verification/logo_rev4C/regression/compare_waves_rev3_vs_C.md)) |
| envelope (load × path R/C grid, plus corners) | 308 | **INCOMPLETE (queued)** | — |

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
- The electrical families in §7 marked INCOMPLETE are **not passed**. This report is updated as they finish.
- The CI precheck uses a nix-built Magic; the local runs used Magic 8.3.685. This applies equally to rev3.
- Logo appearance after foundry fill and under the TT met5 power grid can only be judged on silicon.
- Simulation results are not measurements.

## 9. Acceptance criteria (from the owner) — current status

| Criterion | Status |
|---|---|
| No new physical verification violations | MET (§2, §5) |
| Unique LVS match | MET |
| Official local precheck 17/17 | MET |
| No material electrical degradation | **PENDING** (nominal MET; corner families running) |
| No new startup or stability failures | **PENDING** (dcpoint, vslow_AB, load, waves) |
| Satisfactory regression evidence | **PENDING** |
| Consistent documentation and manifests | in progress |
| Owner's explicit final approval | **NOT GIVEN** |

# Handover — 2026-11-24 (supersedes the circuit-specific parts of sky130_opamp_magic_project_handover.md)

**State:** The DUTh op-amp at commit `995c706` has been physically reproduced in Magic and wrapped in the official TT `tt_analog_1x2` template.

| Check | Result | Evidence |
|---|---|---|
| Core Magic DRC, `drc(full)` | 0 | `layout/rev2_995c706/drc/duth_opamp_core_drc.txt` |
| Primitives (17 cells), `drc(full)` | 0 each | `tt_submission/mag/drc_prims.tcl` run |
| Wrapper Magic DRC, `drc(full)` | 0 | `tt_submission/drc_wrapper.txt` |
| TT precheck Magic DRC script on GDS | COUNT 0 | `tt_submission/precheck_local/magic_drc.txt` |
| **Full official TT precheck (ttsky26d flow, shuttle PDK 0536d02d)** | **16/17 PASS; Analog pin check FAIL (ua[3..7] tie metal)** | `tools/precheck_reports_ttsky26d_baseline/results.md` |
| KLayout `sky130A_mr.drc` on GDS (FEOL+BEOL+offgrid) | 0 | `tt_submission/drc_klayout/tt_um_duth_opamp_mr.lyrdb` |
| Core LVS vs Xschem reference | "Circuits match uniquely", no property errors, 17 devices / 13 nets | `layout/rev2_995c706/lvs/duth_opamp_core_lvs.out` |
| Wrapper LVS | match uniquely, no property errors | `tt_submission/lvs/tt_um_duth_opamp_lvs.out` |
| LVS from the exported GDS (round trip) | match uniquely, no property errors | GDS re-read and re-extracted in a scratch session |
| LVS negative controls | W change → property error; net swap → mismatch; ua swap → pin failure | — |

## Reproduce
```bash
cd /foss/designs/opamp_research/layout/rev2_995c706
scripts/run_build.sh          # regenerate core (no save), DRC + extract
scripts/run_lvs_core.sh       # Netgen LVS; prints LVS_CORE=PASS/FAIL
python3 -I ../../xschem/netlists_995c706/make_lvs_ref.py ../../xschem/netlists_995c706
```
Save mode refuses to overwrite `duth_opamp_core.mag`. To save, first move the current file into `checkpoints/`.

Wrapper: `tt_submission/mag/build_wrapper.tcl`. It needs the env vars `PADY` and `VOUTY` (see `pad_coords.env`) and refuses to overwrite an existing wrapper.

## Verification phase 2 (2026-11-24, afternoon) — see VERIFICATION_SUMMARY.md
- Baseline frozen: `archive/baseline_rev2_995c706_20261124_124333.tar` (SHA-256 9a3bfacd…), checksums in `BASELINE_CHECKSUMS_20261124_124333.sha256`.
- Official precheck: venv `tools/precheck_venv` (run with `env -u PYTHONPATH`), PDK `tools/pdk_ttsky26d`, tools `tools/tt-support-tools@7d2d2ef5`, staging `tools/precheck_run/`.
  - **Result: FAIL, Analog pin check only.** The unused ua[3..7] must carry no metal.
  - Removing the ua tie (6 lines in `build_wrapper.tcl`) gives 17/17 PASS. This was proven in scratch only and is **not applied; it awaits approval**.
- PEX: `layout/rev2_995c706/pex/` (RC and C-only), kept separate from the LVS netlist.
- Post-layout sim (tt, 27 °C, CL 5 pF): A0 72.5 dB, UGF 14.2 MHz (−4.5 % vs schematic), PM 63.6°, IDD 196 µA (353 µW), SR 13.6/11.4 V/µs, settling 1 % in 50 ns.
  - Startup is verified from an all-zero state, for both fast and slow VDD ramps.
  - Monte Carlo σ(Vos) = 4.84 mV.
- Layout review: no material benefit from common-centroid placement at this mismatch level. Optional improvements: dummies and a second rail via stack.
- R9 xhigh_po: generic W is allowed by the PDK docs, but the e-test specs are TBD and the model has no corner variation, so the bias current spread is unknown.
- Images: `documentation/images/01..05_*.png`.

## Final phase (rev3 production, 2026-11-24 evening) — see SUBMISSION_READINESS.md
- **Production = rev3, frozen.** The only change vs rev2 is the removal of the ua[3..7] tie metal (approved).
  - Official TT precheck 17/17 PASS on the production GDS.
  - GDS `e01290a6…a774ff`, LEF `e0ce8320…6e631`, re-verified identical at the end.
  - Archive: `archive/rev3_production_frozen_20261124_165136.tar`.
  - rev2 is preserved in `tt_submission/rev2_baseline_20261124/`.
- **Reproduce the wrapper:** `tt_submission/mag/build_wrapper_rev3.tcl` (env `PADY`/`VOUTY` from `pad_coords.env`), then `export.tcl`.
- **Precheck:**
  - Stage as in `tools/precheck_run_rev3/`.
  - Run from `tools/tt-support-tools/precheck` with `env -u PYTHONPATH PYTHONNOUSERSITE=1 PDK_ROOT=tools/pdk_ttsky26d PDK=sky130A tools/precheck_venv/bin/python precheck.py --gds …`.
- **Simulation framework:** `simulation/final_995c706/`, built on `simlib.py` (shuttle PDK; DUT kinds pre / pre_eq / post_rc / wrap_rc; path models none / A / B / G). Its run scripts:
  - `run_nominal.py`, `run_pvt.py`, `run_rccorners.py`, `run_res.py` (sensitivity library `rlib/`, simulation-only)
  - `run_load.py`, `run_envelope.py`, `run_dcpoint.py`, `run_mc.py`
  - `run_fix.py` and `run_tr.py`: corrected slew/ICMR/swing
  - analysis: `analyze.py`, `analyze2.py`
- **Simulation gotchas:**
  - ngspice must run single-threaded in parallel jobs (`set num_threads=1`).
  - Don't trust DC-sweep ICMR/swing: use the transient tests `icmr_tr` / `swing_tr`.
- **Analog path:** the official `tt_asw_3v3` was extracted from the `tt-multiplexer` layout (`tools/tt_asw_3v3_ttsky26c/`). Its tree is identical across all SKY releases; ttsky26d is unpublished (OPEN).
- **Key results:**
  - Worst-case PM 60.3° core-only.
  - Unity-gain CL ≤ 2 pF recommended at the spec-bound path.
  - ICMR 0.40–1.00 V and swing 0.10–1.40 V recommended (all corners).
  - σ(Vos) 4.45 mV (N = 1000).
  - Startup is robust (954 forced and supply runs, 0 failures).
  - The high-current DC solution is dynamically unstable and not persistent.

## Open items / blockers (final)
**Mandatory Tiny Tapeout:**
1. `info.yaml` author.
2. GitHub repository plus CI (`gds`/`precheck` @ttsky26d, with nix Magic).
3. Shuttle confirmation, tile and 3-pin purchase, and submission (user actions; none taken).
4. Top-module uniqueness, confirmed at submission.

**Informational / OPEN:** ttsky26d switch identity (high confidence).

**Recommended (analog):**
1. Keep the board-side load ≤ 2 pF at unity gain, or use gain ≥ 2 / an isolation resistor.
2. Measure IDD first on silicon (R9 generic-width spread is uncharacterized).
3. Expect σ(Vos) ≈ 4.5 mV.
4. Do not apply the power-routing what-if (not material).

Nothing has been committed, pushed, purchased or submitted. Xschem is unmodified, and both Magic sessions are untouched.

## Earlier open items (historical, superseded by the list above)

1. **R5/R9 widths** (1.0 / 0.6 µm) are not foundry-characterized widths. They are drawn as the schematic specifies, at your decision. Check with the course and TT whether this is acceptable.
2. **Full TT precheck** has now been run. It FAILS the Analog pin check because of the ua[3..7] tie metal; the fix awaits approval (see above).
3. **Shuttle** is not confirmed. The template workflows are pinned to `ttsky26d`.
4. **Author fields:** `info.yaml` author is `TODO-author`; discord is empty.
5. **`ua[3..7]` tied to VGND:** the precheck REJECTS this, so the tie must be removed (pending approval).
6. Post-layout simulation is done at tt/27 °C only. Corners, temperature and the pad-switch model are still open.
7. **Magic PID 6994** (github_v1, obsolete) may hold unsaved edits. Save it yourself if you want them before closing it.
8. Nothing has been committed, pushed, submitted or purchased.

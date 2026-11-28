# Verification summary — DUTh op-amp rev2 (commit 995c706), 2026-11-24

**Baseline:** `archive/baseline_rev2_995c706_20261124_124333.tar`.
- SHA-256 `9a3bfacdfce0018fd3cfa109495af308692a19ec301b02e05c9657267e1fce14`; restore-tested.
- Per-file checksums are in `documentation/BASELINE_CHECKSUMS_20261124_124333.sha256` (51 files).
- The layout, schematics and GDS are **unchanged** in this phase.

## 1. Physical verification

| Check | Result |
|---|---|
| Magic `drc(full)`: core, wrapper, 17 primitives | 0 / 0 / 0 |
| KLayout `sky130A_mr` (local PDK) | 0 |
| Core LVS vs Xschem reference | match uniquely, 0 property errors |
| Wrapper LVS | match uniquely, 0 property errors |
| LVS from the exported GDS | match uniquely, 0 property errors |
| **Official TT precheck** (ttsky26d flow) | **16 / 17 pass — Analog pin check FAILS** |

### Official precheck run
- **Tools:** tt-support-tools `7d2d2ef5` (the `main` used by `tt-gds-action/precheck@ttsky26d`), with sky130A PDK `0536d02d875c8f67dd7cca3902ac457e62f20005` installed by ciel into `tools/pdk_ttsky26d`.
- **Python:** an isolated venv `tools/precheck_venv` (official pins: gdstk 0.9.52, numpy 1.26.4, yowasp-yosys 0.63; klayout-py 0.30.14). `PYTHONPATH` is unset, because the IIC-OSIC `PYTHONPATH` otherwise leaks system packages into any venv.
- **KLayout CLI:** 0.30.12, the same version CI installs.
- **Magic:** local 8.3.685. CI uses the nixpkgs build, and Nix is not available here, so this is the one tool difference from CI.
- **Reports:** `tools/precheck_reports_ttsky26d_baseline/`. A second run against the local IIC-OSIC PDK gave identical results (`tools/precheck_reports_localpdk_baseline/`).

| Check | Result |
|---|---|
| Magic DRC | PASS |
| KLayout FEOL | PASS |
| KLayout BEOL | PASS |
| KLayout offgrid | PASS |
| KLayout pin label overlapping drawing | PASS |
| KLayout zero area | PASS |
| KLayout Checks | PASS |
| Pin check | PASS |
| Boundary check | PASS |
| Power pin check | PASS |
| Layer check | PASS |
| Cell name check | PASS |
| urpm/nwell check | PASS |
| hvtp/nwell check | PASS |
| lvtn/nwell check | PASS |
| **Analog pin check** | **FAIL:** "Analog pin `ua[3]` is connected to some metal but `analog_pins` is set to 3 … remove any metal or via adjacent to `ua[3]`." The check aborts at the first offending pin; ua[4..7] carry the same tie. |
| Verilog syntax check | PASS |

- Skipped checks: none for sky130A. The gf180/IHP-only checks are not applicable.
- Warnings: only Magic's `RLIMIT_NOFILE` and "Calma reading is not undoable".

**Root cause:** the official precheck requires unused `ua[n ≥ analog_pins]` to have *no* metal. This contradicts the spec-page sentence on floating pins that I followed earlier.

**Proposed fix (awaiting approval):** delete the ua[3..7] tie: the met3 bus at y=3, the five met4 stubs and via3s, and the VGND stripe extension below y=5. This is 6 lines in `build_wrapper.tcl`. The digital-output ties are unaffected.
- What-if proof, run in scratch only: with exactly that change, the official precheck reports **17/17 PASS** and wrapper DRC is 0.

## 2. Parasitic extraction
- **Netlists:** `layout/rev2_995c706/pex/duth_opamp_core_pex_rc.spice` (R+C: 383 R, 129 C) and `..._pex_c.spice` (C only), from `scripts/pex_core.tcl`. A flattened copy is built in memory and never saved.
- These are separate from the LVS netlist `extract/duth_opamp_core.spice`.
- Total extracted C is 363 fF.
- The first extraction used `ngspice(si)` units, which is incompatible with `.option scale=1e-6` in the sky130 lib. It was re-extracted in the default µm style.
- **Scope:** core only. The wrapper met3/met4 routes and the TT analog pad path (<500 Ω, <5 pF, the `tt_asw_3v3` switch) are not included.

## 3. Pre- vs post-layout (identical testbenches)
- **Pre-layout:** the unchanged `opamp_for_symbol.sch` Xschem netlist.
- **Post-layout:** the Magic RC and C-only extractions.
- **Conditions:** tt, 27 °C, VDD 1.8 V, VCM 0.9 V, CL 5 pF, `.option wnflag=1`.
- **Scripts:** `simulation/postlayout_995c706/run_sims.py`; results are in `results.json`.

| Metric | Pre | Post RC | Post C | Δ (RC vs pre) |
|---|---|---|---|---|
| Supply current | 196.3 µA | 196.2 µA | 196.0 µA | −0.0 % |
| Power | 353.3 µW | 353.1 µW | 352.8 µW | −0.0 % |
| Systematic offset (unity follower) | 3.2 µV | 14.9 µV | 3.7 µV | +11.7 µV (interconnect IR drop) |
| Open-loop gain A0 | 72.45 dB | 72.47 dB | 72.48 dB | 0.0 |
| −3 dB frequency | 3.91 kHz | 3.75 kHz | 3.74 kHz | −4.3 % |
| UGF | 14.89 MHz | 14.22 MHz | 14.26 MHz | −4.5 % |
| GBW (A0·f−3dB) | 16.4 MHz | 15.7 MHz | 15.7 MHz | −4.1 % |
| Phase margin | 63.6° | 63.6° | 64.1° | −0.1 % |
| Gain margin | 23.0 dB | 23.1 dB | 23.0 dB | +0.2 % |
| CMRR (1 Hz) | 68.4 dB | 68.3 dB | 68.5 dB | −0.2 % |
| PSRR+ (1 Hz) | 83.3 dB | 83.7 dB | 83.4 dB | +0.5 % |
| PSRR− (1 Hz) | 71.5 dB | 73.5 dB | 73.7 dB | see note b |
| Input noise @1 kHz | 279.6 nV/√Hz | 279.8 | 279.5 | +0.1 % |
| Input noise @100 kHz | 29.8 nV/√Hz | 29.8 | 29.8 | +0.1 % |
| Input noise @1 MHz | 22.6 nV/√Hz | 22.6 | 22.6 | +0.4 % |
| Input noise integrated, 1 Hz–100 MHz | 788 µVrms | 811 | 803 | +2.9 % |
| ICMR (follower, \|Vout−Vin−Vos\| ≤ 10 mV) | 0.08–1.424 V | 0.08–1.428 V | 0.08–1.426 V | — |
| Output swing (open-loop gain ≥ 10 % of peak) | 0.123–1.608 V | 0.130–1.612 V | 0.123–1.609 V | — |
| Slew rate, rise / fall (1 V step, follower) | 14.2 / 12.1 V/µs | 13.6 / 11.4 | 13.8 / 11.3 | −3.7 / −6.0 % |
| Settling to 1 % / 0.1 % (100 mV step) | 47 / 56 ns | 50 / 59 ns | 50 / 60 ns | +6 % |
| Overshoot (100 mV step) | 4.2 % | 4.3 % | 3.9 % | — |
| Startup: VDD 0→1.8 V in 100 ns, all nodes start at 0 (uic) | starts; IDD 196.3 µA, net4 0.666 V | starts; 196.1 µA, 0.668 V | starts | — |
| Startup: VDD ramp over 100 µs (uic) | starts, tracks the ramp | starts | starts | — |

Notes:
- **(a)** Monte Carlo (pre-layout, `tt_mm`, 200 samples) gives **random offset σ = 4.84 mV** (range −13.8 to +15.1 mV) and IDD σ = 18.8 µA (9.5 %). Random mismatch dominates the layout-induced systematic shift by more than 300×.
- **(b)** In the pre-layout schematic, the M1/M2 and R5 bulks sit on global node `0`, not on the `Vss` pin. PSRR− (AC on Vss) therefore excites the bulks only in the post-layout netlist, and the 2 dB difference reflects that schematic artefact, not a layout effect.
- **(c)** In the device operating points (pre-layout, `simulation/postlayout_995c706/devop/`), every signal-path device is saturated.
  - MS2 is in triode (Vds = 67 mV), as intended: it holds the startup node net6 low once biased.
  - MS3 carries ≈0 A after startup, so the startup path is off.
  - MN2 runs at Vgs ≈ Vth, as usual for a beta-multiplier.
- **(d)** Nothing failed or was unavailable. The noise spot values needed `wrdata` plus interpolation, because ngspice `meas` does not support noise analysis.
- **(e)** Not covered: process corners other than tt, temperature, the wrapper route parasitics, and the TT pad switch.

## 4. Layout quality review (no geometry changed)

| Topic | Finding | Material? |
|---|---|---|
| **Input pair M1/M2** | Single-finger devices with identical orientation, translationally symmetric, 5 µm apart, each in its own p+ guard ring tied to Vss. They are not common-centroid. | **No.** A 1–2 mV/mm Vth gradient over 5 µm gives ≤10 µV, against σ_random = 4.84 mV. Common-centroid would only matter after trimming. |
| **Mirror M3/M4** | Same situation: symmetric, separate rings. The diode-side M3 drain route is longer than M4's. | No (included in the 11.7 µV post-layout offset). |
| **net4 mirror family** (MN1, M5 nf3, M6 nf13, MN2 nf4) | Side by side in one row, same orientation, shared rail. No interdigitation; the M6/M5 ratio relies on matching across about 20 µm. | Minor. It affects the stage-2 current, not the offset; the M6:MN1 ratio error ~ σ(Vth)·gm/I is the random term. |
| **Diffusion sharing** | Multi-finger devices share S/D internally. Separate devices share nothing. | — |
| **Dummies** | None. The end fingers of M5/M6/MN2/M7 see different STI and poly-density context from inner fingers. | Small. Dummies would add LVS devices; they can be included as properly-tied dummies if required. |
| **Guard rings and well contacts** | Every device has a full ring: p+ tied to Vss along the rail, n+ tied to Vdd. LVT and resistor rings are tied to Vss. | OK |
| **Supply routing** | met1 rails of 0.66–0.70 µm, landing on 2 µm met4 stripes through via stacks at the left end only. The far end (M6/R5) is about 55 µm away on met1. The RC netlist shows this as a +11.7 µV offset. | Low. A second via stack or wider rails would improve it. |
| **Coupling** | Vout–net5 is 78.6 fF (MiM top-plate metal4 over bottom-plate/Vout metal), adding about 4 % to the effective Cc and accounting for the 4 % UGF drop. Vout–net3 is 7.3 fF; Vout–net4 is 6.1 fF (net4 is low-impedance). All input couplings are ≤0.5 fF. | OK |
| **Inputs routed over the core** | met4 VinN/VinP verticals pass over the stage-1 area. Extracted coupling to internal nets is ≤0.45 fF. | OK |

### Non-standard resistor widths
- **Official documentation** (skywater-pdk.readthedocs.io/en/main/rules/device-details.html), quoted verbatim:
  - "The resistors have 5 different fixed widths, plus a variable W/L option."
  - "A generic version of the poly resistor is also available, which permits user inputs for W and L."
  - For xhigh_po: "Electrical and e-test specs are still TBD."
  - So generic W is permitted, but the fixed widths are the characterized e-test configurations.
- **Installed models** (`continuous/models_resistors.spice`) are scalable in W. They include an explicit current-crowding term for w < 0.69 µm, which applies to R9.
  - Simulated values: R5 = 705 Ω (697–712 Ω across ss/ff); R9 = 5.36 kΩ.
  - **The xhigh_po model shows no process-corner variation** (identical in tt/ss/ff), so R9 corner spread is not modelled.
- **Effect on the circuit:**
  - R9 sets the beta-multiplier current (I ∝ 1/R9²). An uncharacterized ±20 % sheet-resistance spread would move every bias current by about −30 % to +56 %.
  - R5 ≈ 1/gm7 (686 Ω) places the compensation zero near infinity, so R5 error mostly moves the zero rather than the PM.
- **Physical:** R9 needed a URPM mask hint to meet rpm.1. The PDK's own 0p35/0p69 xhigh cells show the same report when isolated, and the precheck urpm/nwell and Magic/KLayout DRC checks all pass.

## 5. Remaining risks
1. **Precheck failure on ua[3..7]** — the fix is identified and proven in scratch; it awaits your approval.
2. **R9 xhigh_po:** uncharacterized width, and the model has no corner variation. The bias current spread in silicon is unknown.
3. Only the tt corner at 27 °C has been simulated. The TT analog-switch path (≤500 Ω, ≤5 pF) is not included and will add load to Vout.
4. Magic in CI is the nixpkgs build; the local run used 8.3.685.

## 6. Recommended improvements (none applied; each needs approval)
1. **Required:** remove the ua[3..7] tie metal.
2. Add a second Vss/Vdd via stack at the right end of the core rails (M6/M7 side).
3. Optionally add tied dummies at the ends of M5/M6/M7/MN2 and around M1/M2. Common-centroid M1/M2 is optional, with negligible benefit at σ = 4.8 mV.
4. Run corner (ss/ff/sf/fs, −40/125 °C) and post-layout Monte Carlo before tapeout, and include a model of the TT pad path.
5. Ask the course or the PDK maintainers about using the generic xhigh_po at W=0.6 µm, or consider (as a schematic change outside this project's scope) a fixed width such as 0.69 µm.

## Images (`documentation/images/`, rendered from the Magic-exported GDS with sky130A.lyp)
- `01_wrapper_full.png` (3000×4298)
- `02_core_detail.png` (4800×2326)
- `03_device_placement.png` (4800×2326; names from the .mag `use` lines)
- `04_bias_startup.png` (3600×5262)
- `05_pins_power_routing.png` (3000×4298)
- Regenerate with `documentation/images/render_layout.py`.

---

# Final phase (rev3, 2026-11-24 evening) — supersedes sections 1–6 above where they differ

## A. Production rev3
- **Approved change:** the ua[3..7] tie metal was removed; this was the only geometry change.
- **Production checks:** Magic `drc(full)` 0 (wrapper, core, 17 primitives); KLayout `sky130A_mr` with the shuttle-PDK deck 0; core, wrapper and GDS-round-trip LVS match uniquely with 0 property errors (also with the shuttle-PDK extraction tech).
- **Official TT precheck on the production GDS: 17/17 PASS.**
- **Frozen baseline:** GDS `e01290a6…a774ff`, LEF `e0ce8320…6e631`, archived in `archive/rev3_production_frozen_20261124_165136.tar`.
- **Details:** `TINYTAPEOUT_COMPLIANCE_REPORT.md`, `TINYTAPEOUT_COMPLIANCE_CHECKLIST.csv`, `SUBMISSION_READINESS.md`.

## B. Corrections to earlier statements
1. **"The xhigh_po model has no process-corner variation" is wrong.** The PDK models resistor/cap corners in separate sections (`<fet>_<res><cap>`, for example `ss_hh`): R9 ±14.9 % and R5 −13.8/+13.3 %. The plain tt/ss/ff/sf/fs sections keep resistors nominal. One combination, `sf_lh`, is not provided by the PDK. All 19 available combinations were simulated.
2. **The earlier simulations used the local IIC-OSIC PDK** (open_pdks 1689ac3f), whose combined models differ from the shuttle PDK 0536d02d. All final results use the shuttle PDK. PEX was re-extracted with the shuttle tech and is identical element-for-element.
3. **The earlier slew numbers (VCM ± 0.4 V step) are invalid at 1.62 V,** because the step exceeded the ICMR. Slew now uses a 0.5→1.0 V step with 20–80 % thresholds.
4. **DC-sweep ICMR and output swing can follow a non-physical branch** of the bias loop. Authoritative values now come from transient ramps:
   - ICMR: unity follower, slow ramp, 10 mV criterion.
   - Swing: inverting unity-gain stage, 100 kΩ, 10 mV criterion.
   - At tt the ICMR lower limit is **0.23 V, not 0.08 V**.
5. **The Monte Carlo σ gap at N = 200 (4.84 vs 4.13 mV) was sampling noise.** At N = 1000: 4.57 vs 4.45 mV, p ≈ 0.40.
6. **The ngspice performance issue:** system `spinit` sets `num_threads=8`, which oversubscribed the parallel runs. All decks now set `num_threads=1`.

## C. Results summary (post-layout R+C, shuttle PDK)
- **Pre vs post nominal:** `plots/nominal_table.md`.
- **Worst cases:** `plots/tables.md`. Over 120 PVT, 114 resistor/cap-corner and 64 combined adverse conditions: A0 ≥ 57.2 dB, GBW ≥ 12.0 MHz, PM ≥ 60.3° (core, 5 pF), GM ≥ 18.9 dB, IDD 112–407 µA, ICMR ⊇ 0.351–1.017 V, swing ⊇ 0.045–1.434 V (100 kΩ), slew ≥ 8.9/6.5 V/µs, CMRR ≥ 48.7 dB, PSRR+ ≥ 54.8 dB, PSRR− ≥ 47.7 dB, short-circuit current 0.41–2.07 mA source / ≥ 0.12 mA sink.
- **Startup:** no failures in any condition, and all signal-path devices are saturated.
- **R9 / R5 sensitivity:** `plots/res_sensitivity_R9.png` and `plots/res_sensitivity_R5.png`.
  - The PDK-modelled range is shaded; ±30 % is an assumed range, not a characterized tolerance.
  - R9 ±29 % gives IDD 147–294 µA, UGF 11.9–17.9 MHz and PM 62.6–65.3°.
  - R5 ±30 % gives PM 61.7–65.4°.
- **Operating envelope** through the analog path (core-only / extracted switch / full path up to 500 Ω, 5 pF, switch counted once): `plots/envelope_vs_load.png`, `plots/envelope_pm_map.png`, `plots/tables2.md`. Unity-gain PM ≥ 45° requires CL ≤ 2 pF at the spec bound (worst PVT 48.3°), or ≤ 10 pF for switch-only.
- **Monte Carlo (N = 1000):** `plots/mc_offset_N1000.png`, with mean/σ confidence intervals and P0.13…P99.87 in `plots/tables2.md`.
- **Second DC operating point:** 0 equilibria found under forcing; 712/712 forced-state transients and 242/242 supply-sequence runs return to the normal bias. The state is dynamically unstable and not persistent in any tested condition. See `plots/startup.png`.
- **Power-routing what-if (scratch only):** not material (offset −9 µV, everything else < 0.5 %); not applied.
- **Layout images for rev3:** `images/rev3/01..05_*.png`.

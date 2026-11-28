# Tiny Tapeout compliance report — tt_um_duth_opamp rev3 (2026-11-24)

**Scope:** SKY130 analog project, 1x2 tiles, 3 analog pins, 1.8 V only. The production files are `tt_submission/` (rev3).

**Target flow:** `ttsky26d`.
- Template workflows: `tt-gds-action/*@ttsky26d`.
- Precheck: tt-support-tools `main` = `7d2d2ef5261eb1df16d0bc342834d48a8a276881`.
- Shuttle PDK: sky130A `0536d02d875c8f67dd7cca3902ac457e62f20005`.

The per-requirement list, with official sources and evidence, is in `TINYTAPEOUT_COMPLIANCE_CHECKLIST.csv` (R01–R26).

## 1. Production revision
- **rev3** differs from rev2 only in the approved removal of the ua[3..7] ground-tie metal: the met3 bus, five met4 stubs, five via3s and the VGND stripe extension below y=5 µm.
  - The script diff is `tt_submission/mag/build_wrapper.tcl` → `build_wrapper_rev3.tcl`.
  - The core, the primitives, ua[0..2] routing, the 24 digital-output ties and the stripes are unchanged.
- **Preserved:** rev2 production files are in `tt_submission/rev2_baseline_20261124/` (with SHA-256 list) and in `archive/baseline_rev2_995c706_20261124_124333.tar`.
- **rev3 checksums:**
  - GDS `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff`
  - LEF `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631`

## 2. Verification of the actual production files (rev3)

| Check | Tool / setup | Result | Evidence |
|---|---|---|---|
| Magic DRC, full hierarchy (`drc(full)`): wrapper, core, 17 primitives | Magic 8.3.685 | 0 / 0 / 0 | `tt_submission/mag/export_rev3.log`, `build_wrapper_rev3.log` |
| KLayout `sky130A_mr.drc` (FEOL+BEOL+offgrid), **shuttle-PDK deck** | KLayout 0.30.12 | 0 items | `tt_submission/drc_klayout/tt_um_duth_opamp_mr_rev3_ttsky26dpdk.lyrdb` |
| Core LVS vs the Xschem-derived reference | Netgen 1.5.324, sky130A_setup.tcl | match uniquely, 0 property errors | `layout/rev2_995c706/lvs/duth_opamp_core_lvs.out` |
| Wrapper LVS (rev3 reference) | Netgen | match uniquely, 0 property errors, 0 mismatches | `tt_submission/lvs/tt_um_duth_opamp_lvs.out` |
| LVS from the exported production GDS | Magic GDS read → extract → Netgen | match uniquely, 0 property errors | `tt_submission/lvs/gds_roundtrip/rt.out` |
| Core and wrapper LVS with the **shuttle-PDK** Magic tech | PDK 0536d02d magicrc | match uniquely, 0 property errors | `tt_submission/lvs/shuttlepdk/{core,wrap}.out` |
| **Official TT precheck on the production GDS** | see §4 | **17/17 PASS** ("Precheck passed", exit 0) | `tools/precheck_reports_rev3_production/results.md`, `results.xml`, `precheck_rev3.log` |

### Official precheck, individual results (rev3 production)

| # | Check | Result |
|---|---|---|
| 1 | Magic DRC | PASS |
| 2 | KLayout FEOL | PASS |
| 3 | KLayout BEOL | PASS |
| 4 | KLayout offgrid | PASS |
| 5 | KLayout pin label overlapping drawing | PASS |
| 6 | KLayout zero area | PASS |
| 7 | KLayout Checks | PASS |
| 8 | Pin check | PASS |
| 9 | Boundary check | PASS |
| 10 | Power pin check | PASS |
| 11 | Layer check | PASS |
| 12 | Cell name check | PASS |
| 13 | urpm/nwell check | PASS |
| 14 | hvtp/nwell check | PASS |
| 15 | lvtn/nwell check | PASS |
| 16 | Analog pin check | PASS (rev2: FAIL) |
| 17 | Verilog syntax check | PASS |

- Skipped: none for sky130A. The gf180mcuD and IHP-specific checks don't apply to this technology.
- Warnings in the log: only Magic's `RLIMIT_NOFILE` and "Calma reading is not undoable".
- Inputs were staged exactly as `tt-gds-action/custom_gds@ttsky26d` does: `info.yaml`, `LICENSE`, `docs/`, `tt_submission/{<top>.gds, .oas, .lef, .v, pdk.json, commit_id.json}`. The staged GDS is byte-identical to `tt_submission/gds/`.

## 3. Discrepancy: floating-pin documentation vs. the analog precheck
- **The spec page says** (https://tinytapeout.com/specs/analog/): "If you end up with pins which are not being driven and are floating, please either connect them to GND or use `conb` cells". It also says, for digital outputs: "Connect any unused `uo_out`, `uio_out` and `uio_oe` pins to GND."
- **The executable precheck says** (`precheck.py analog_pin_check()`, tt-support-tools `7d2d2ef5`):
  - It requires that every `ua[n]` with `n >= analog_pins` has **no** metal within a 0.1–0.5 µm ring around the pin and **no** via on the pin.
  - Otherwise it fails with: "Analog pin `ua[3]` is connected to some metal but `analog_pins` is set to 3 … remove any metal or via adjacent to `ua[3]`".
  - It also requires a non-empty `pinout` description for every connected `ua` pin, and an empty one for unconnected pins.
  - Per the spec page, unpaid analog pins "will not be connected" to pads.
- **How it was resolved:**
  - The ground rule is applied to the **digital outputs only**: 24 pins tied to VGND, which the precheck passes.
  - Unused **analog** pins `ua[3..7]` carry **no metal**, as the precheck requires.
  - rev2, which grounded ua[3..7], failed precheck check 16. rev3 passes it.
  - This is recorded as a documentation ambiguity. The precheck is the enforced gate.

## 4. Tool environment vs. CI

| Item | CI (`ttsky26d`) | Local run | Status |
|---|---|---|---|
| tt-support-tools | `main` | `7d2d2ef5` (= main at run time) | same |
| PDK | ciel sky130A `0536d02d` | ciel sky130A `0536d02d` in `tools/pdk_ttsky26d` | same |
| KLayout CLI | 0.30.12 (TT deb) | 0.30.12 | same |
| Python packages | `pip install -r precheck/requirements.txt` (Python 3.11) | same pins in an isolated venv (Python 3.12) | equivalent |
| Magic | nixpkgs build from `default.nix` | IIC-OSIC 8.3.685 | **deviation** (Nix is unavailable). Magic DRC also passes in Magic `drc(full)` and in the KLayout decks |

**Local environment notes:**
- The IIC-OSIC `PYTHONPATH` must be unset for the venv (`env -u PYTHONPATH`), or system packages shadow the pinned ones.
- ngspice's system `spinit` sets `num_threads=8`, so every simulation deck sets `num_threads=1` for parallel runs.

## 5. Electrical requirements (published analog-path limits)
- **Limits** (https://tinytapeout.com/specs/analog/, "Specifications and limitations – sky130A"): resistance < 500 Ω, capacitance < 5 pF, max current 4 mA.
- **Switch:** "There is an analog switch (`tt_asw_3v3`) placed between the analog pins of your project and the output pads".
- **Model source:** no SPICE model is published. The official layout (`TinyTapeout/tt-multiplexer`, branch `ttsky26c` = `8fbe6cd3`, `asw/sky130/tt_asw_3v3`) was extracted with Magic (R+C) into `tools/tt_asw_3v3_ttsky26c/pex_shuttlepdk/`.
  - On state (VAPWR 3.3 V, VDPWR 1.8 V, ctrl 1.8 V, the official `tb_rdson` conditions): **Ron 36–72 Ω** over 0–1.8 V (51 Ω at 0.9 V), about **0.32 pF** node capacitance.
- **Path models used in simulation:**
  - (A) the extracted switch on each used ua pin.
  - (B) A plus the remainder of the path at the published bounds, making the totals 500 Ω and 5 pF.
- **Switch identity for ttsky26d** (R28, OPEN):
  - The git tree of `asw/sky130/tt_asw_3v3` is `3ef9f2df598acea0db633608d0d74bf796220be2`. It is identical in `ttsky25a-release`, `ttsky25b-release`, `ttsky26a-release`, `ttsky26b-release`, `ttsky26c-release` and `main`; its last change was 2025-07-18.
  - `tt-multiplexer` has no `ttsky26d` branch or tag, and no public ttsky26d shuttle repository was found.
  - Conclusion: very likely identical, but not provable until Tiny Tapeout publishes the ttsky26d multiplexer pin.
- **Electrical results:**
  - **Output current:** short-circuit source current is at most 2.07 mA and sink current at most 0.154 mA over every corner, below the 4 mA limit (R05a PASS).
  - **Stability envelope:** loads 0.5–20 pF, total path R up to 500 Ω and C up to 5 pF, source impedance, and power-up. See `SUBMISSION_READINESS.md` §4–§6 and `plots/`.
  - **At the published path bound,** a unity-gain follower keeps PM ≥ 45° only for external loads ≤ 2 pF (worst PVT 48.3°). This is an operating recommendation, not a compliance failure.

## 6. Metadata and files
- **Settings:** `info.yaml` has `yaml_version 6`, `tiles "1x2"`, `analog_pins 3`, `uses_vapwr false`, `language "Analog"`, `clock_hz 0`, and `top_module "tt_um_duth_opamp"`.
- **Pinout:** ua[0] "VinP (non-inverting input)", ua[1] "VinN (inverting input)", ua[2] "Vout", ua[3..5] empty.
- **Files:** `src/project.v` is a blackbox `tt_um_duth_opamp`, and `docs/info.md` is filled in. GDS and LEF are in `gds/` and `lef/` and named after the top module.
- **Open:** `author` is `TODO-author`, and top-module uniqueness can only be confirmed by Tiny Tapeout at submission.

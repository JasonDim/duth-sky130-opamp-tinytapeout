# Portability changes in repository copies

The original project files are unchanged. The copies listed below differ from their sources only by the
path substitutions shown (absolute local paths -> `$REPO`, `$BUILD`, `$PDK_ROOT`).
Every other file in the repository is a byte-identical copy (see `MANIFEST.sha256` and `SOURCES.md`).

| Repository file | Change |
|---|---|
| `design/scripts/gen_primitives.tcl` | absolute core layout path -> $BUILD/magic (working copy) |
| `design/scripts/add_r9_urpm_hint.tcl` | absolute core layout path -> $BUILD/magic (working copy) |
| `design/scripts/pex_core_shuttlepdk.tcl` | absolute core layout path -> $BUILD/magic (working copy) |
| `design/scripts/pex_core.tcl` | absolute core layout path -> $BUILD/magic (working copy) |
| `design/scripts/build_core.py` | generated Tcl header: absolute path -> $BUILD/magic |
| `design/scripts/build_core.tcl` | absolute core layout path -> $BUILD/magic (working copy) |
| `design/scripts/run_build.sh` | absolute core layout path -> $BUILD/magic |
| `design/scripts/run_build.sh` | PDK path -> $PDK_ROOT |
| `design/scripts/run_build.sh` | PDK_ROOT must be set |
| `design/scripts/run_lvs_core.sh` | absolute core layout path -> $BUILD/magic |
| `design/scripts/run_lvs_core.sh` | reference netlist path -> $REPO |
| `design/scripts/run_lvs_core.sh` | PDK path -> $PDK_ROOT |
| `design/scripts/build_wrapper_rev3.tcl` | absolute wrapper mag path -> $BUILD/magic (working copy) |
| `design/scripts/export.tcl` | absolute wrapper mag path -> $BUILD/magic (working copy) |
| `design/scripts/extract_wrapper.tcl` | absolute wrapper mag path -> $BUILD/magic (working copy) |
| `design/scripts/pex_wrapper_shuttlepdk.tcl` | absolute wrapper mag path -> $BUILD/magic (working copy) |
| `design/scripts/drc_prims.tcl` | absolute glob path -> $BUILD/magic |
| `simulation/simlib.py` | project root -> $REPO (default: repository root) |
| `simulation/simlib.py` | shuttle PDK library -> $PDK_ROOT/sky130A (install sky130 0536d02d with ciel) |
| `simulation/simlib.py` | netlist path |
| `simulation/simlib.py` | PEX path |
| `simulation/simlib.py` | switch model path |
| `simulation/simlib.py` | scratch what-if netlist (not production, not included) -> optional env var |
| `documentation/scripts/render_layout_rev3.py` | absolute GDS/MAG/lyp paths -> `$REPO`/`$PDK_ROOT`; output to `build/images/` |

Not copied: `run_chain.sh` (one-off local job chain with an absolute path; the run order is documented in `simulation/README.md`).

**Files that keep absolute paths on purpose:**
- `design/xschem/reference_995c706/*.sch` are the authoritative course schematics and are byte-identical. They reference `/foss/pdks/...` symbols and models, as in the IIC-OSIC-TOOLS container the course uses.
- Logs, LVS/DRC reports, the generated `simulation/rlib/cal/*.cir` decks and the Xschem netlists are records of the original runs, so their paths document where they ran.

**Additional simulation portability edits:**
- `simulation/rlib/res_sensitivity.lib.spice` is replaced by the template `res_sensitivity.lib.spice.in`. In the template, `@RLIB@` and `@PDK_ROOT@` replace the absolute paths.
  - `simlib.py` writes the concrete library to `build/rlib/` at run time (`_materialize_rlib`).
  - Its content is otherwise identical.
- In `simulation/simlib.py`, the PDK root is read from `SKY130_PDK_ROOT`, falling back to `PDK_ROOT`.

**Check:** a nominal post-layout run from a scratch copy of this repository reproduced the stored `results_nominal.json` values exactly.

**rev4C (logo) simulation netlist.**
- `simulation/simlib.py` points `WRAP_RC` at `simulation/models/tt_um_duth_opamp_pex_rc_simshunt.spice`.
- That file is the R+C wrapper extraction (`verification/extracted/tt_um_duth_opamp_pex_rc.spice`) plus 53 simulation-only 1 TΩ resistors, one from each floating logo node to VGND.
- Without them, ngspice reports a singular DC matrix on those nodes.
- The layout has no such connection. Changing the value to 1000 TΩ moves no metric beyond the regression thresholds (`documentation/LOGO_REGRESSION_REPORT.md`).

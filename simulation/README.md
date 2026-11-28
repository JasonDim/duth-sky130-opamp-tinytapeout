# Simulation framework

- `simlib.py`: the testbench engine. It defines the DUT netlists (`pre`, `pre_eq`, `post_rc`, `wrap_rc`) and the analog-path models (`A` = extracted `tt_asw_3v3` switch; `B` = switch plus remainder up to 500 Ω / 5 pF).
  - Requires `SKY130_PDK_ROOT` (or `PDK_ROOT`) pointing at the shuttle PDK (sky130A `0536d02d`).
  - Runs one single-threaded ngspice process per condition. Run directories go to `simulation/runs/`, which is git-ignored.

| Script | Results | Content |
|---|---|---|
| `run_nominal.py` | `results_nominal.json` | nominal metrics for all DUT/path variants |
| `run_pvt.py` | `results_pvt.json` | 5 MOS corners × 4 T × 3 VDD |
| `run_rccorners.py` | `results_rccorners.json` | the 19 PDK resistor/capacitor corner combinations |
| `run_res.py` | `results_res.json` | R9/R5 ±30 % (sensitivity library `rlib/`, assumed range) |
| `run_load.py`, `run_envelope.py` | `results_load.json`, `results_envelope.json` | load / analog-path stability envelope |
| `run_mc.py N` | `results_mc_N1000.json` | Monte Carlo (`tt_mm`), paired seeds pre/post |
| `run_dcpoint.py`, `run_startup_waves.py` | `results_dcpoint.json`, `startup_waves.json` | startup and forced-state tests, second DC point |
| `run_tr.py`, `run_fix.py` | update the JSON files | transient ICMR/swing (authoritative) and corrected slew test |
| `analyze.py`, `analyze2.py`, `tables.py` | `report/` | plots and Markdown tables |

**Notes:**
- `results_pwr.json` is a what-if for a power-routing variant that was evaluated and **not applied**. Its netlist is not included; set `WRAP_PWR` to reproduce it.
- `results_mc.json` / `results_mc_N200.json` are the earlier N = 200 run, superseded by N = 1000.
- DC-sweep ICMR/swing entries in the JSON are kept but marked superseded; use the transient values.

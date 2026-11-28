# Verification evidence (production rev3)

| Folder | Content |
|---|---|
| `drc/` | Magic `drc(full)` (core, wrapper and all cells); KLayout `sky130A_mr.drc` report (shuttle PDK) |
| `lvs/` | Netgen LVS core and wrapper; GDS round-trip LVS; shuttle-PDK extraction LVS; wrapper reference netlist |
| `extracted/` | LVS-extracted netlists; R+C and C-only PEX netlists (shuttle-PDK tech) used for post-layout simulation |
| `antenna/` | Magic `antennacheck` on the production GDS (0 violations) |
| `precheck/local_ttsky26d_7d2d2ef5/` | official precheck, tt-support-tools `7d2d2ef5` (2026-11-24), 17/17 |
| `precheck/local_ttsky26d_21568ef7/` | official precheck, tt-support-tools `21568ef7` (current `main`, 2026-11-26), 17/17 |
| `density/` | manufacturing-density and utilization audit |

**How the local precheck was run.** The precheck used the official `precheck.py` with the shuttle PDK `0536d02d`, an isolated venv with the official pins, KLayout 0.30.12 and Magic 8.3.685. CI uses a nix-built Magic; its result is recorded in the GitHub Actions run.

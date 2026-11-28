# Local audit — 2026-11-24

## Environment
- Magic 8.3.685, Xschem 3.4.8RC, Netgen 1.5.324, ngspice-47, KLayout (python module available), open_pdks 1689ac3f.
- The shell defaults to `PDK=ihp-sg13g2`. All rev2 scripts export `PDK=sky130A` and pass the explicit sky130A rcfile.
- The project is not a git repository. `tt_submission/` is a new local-only git repo: no remote, no commits.

## Live Magic sessions (left untouched)
| PID | Started | cwd | Content |
|---|---|---|---|
| 1364 | 2026-11-20 | `layout/` | Legacy 8-MOS cells. The archive recovery **succeeded** on 2026-11-23 14:43 into `/foss/designs/opamp_magic_recovered_20261123_144316/cells/` (49 cells, 9 differing from disk). |
| 6994 | 2026-11-23 16:38 | `layout/github_v1/` | `opamp_github_layout_v1.mag`, an obsolete circuit. It may hold unsaved edits made after 20:26. |

## Backups
- `/foss/designs/opamp_research_backup_20261124_115414.tar`
  - SHA-256 `1084092a6a8c7246aaa86c6c80a4df75e19f06407891ba9d2462d973b22dced6`
  - 355 entries; restore-tested into `/foss/designs/backup_verify_20261124_115414/` with `diff -r` identical.
- The same tar is copied to `archive/2026-11-24_pre_rev2.tar`.
- `documentation/PROTECTED_HASHES.sha256` lists 285 entries. 284 pre-existing files were re-verified unchanged at the end. The 285th entry is the manifest file itself and can't self-match.

## Classification
| Item | Status |
|---|---|
| `layout/opamp_m3_w2_probe.mag` and legacy masters, all `layout/*` | Protected legacy: old 8-MOS PMOS-input circuit, **superseded** for the active revision |
| `layout/github_v1/` (Nov 23, undocumented) | **Superseded**: built for blob 78bcbc48 (M8/IBIAS, M5 W=12, M6/M7 nf10, C1 25×30, R5 drawn 1.41×1.41, DNW). Kept in place because PID 6994 holds it open |
| `xschem/layout_reference_audit/` (Nov 23, undocumented) | **Superseded**: LVS refs for the old revision |
| `xschem/IC_Design_Course_DUTh` (clone at 3a2b94d), `xschem/reference_work/` | Stale but protected; not modified |
| Script patterns (`github_v1/scripts/*`, `audit_opamp_magic.tcl`) | **Reused as patterns**: guarded saves, DRC+extract after each step |

## New active work (all in new paths)
- `xschem/reference_995c706/`: pinned upstream exports (read-only), with `MANIFEST.txt`.
- `xschem/netlists_995c706/`: raw Xschem netlists and logs, `make_lvs_ref.py`, and `duth_opamp_core_lvs.spice`.
- `layout/rev2_995c706/`: `r2_*` primitives, `duth_opamp_core.mag`, `scripts/`, `logs/`, `drc/`, `extract/`, `lvs/`, `checkpoints/`.
- `tt_submission/`: TT scaffold, wrapper, GDS/LEF, LVS, KLayout DRC, and local precheck Magic DRC.

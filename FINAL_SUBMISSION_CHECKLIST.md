# Final submission checklist: tt_um_duth_opamp (rev4C production; rev3 fallback)

**Status as of 2026-11-29 20:00 CET.** rev4C approved for production (P8). The official submission repository is **https://github.com/JasonDim/ttsky26d-duth-opamp** (generated from the official template; its own CI is green). Tile purchase and submission are the owners' step (B11).

**Shuttle and deadlines:**
- Target shuttle: TTSKY26d, subject to allocation; TTSKY26e is the alternative.
- tinytapeout.com/chips (checked 2026-11-28) lists both TTSKY26d and TTSKY26e as open, **closing 2026-11-30**. No time of day is given.
- The owner's internal deadline is 2026-11-29.

**Legend:**
- ✅ done and verified;
- ⏳ in progress, or waiting for the owner;
- 🔲 can only happen on GitHub or at Tiny Tapeout;
- ❌ open problem.

## P. Production acceptance of rev4C (owner's criteria)
| # | Criterion | Status | Evidence |
|---|---|---|---|
| P1 | No new physical verification violations | ✅ | `documentation/LOGO_REGRESSION_REPORT.md` §2, §5 |
| P2 | Unique LVS match (core, wrapper, GDS round trip) | ✅ | `verification/logo_rev4C/lvs/` |
| P3 | Official local precheck 17/17 | ✅ | `verification/precheck/local_ttsky26d_21568ef7_rev4C/results.md` |
| P4 | No material electrical degradation | ✅ | all 10 regression families complete; every metric within threshold (report §7) |
| P5 | No new startup or stability failures | ✅ | 1 ms ramps, waveforms, 616 forced-state, 121 supply-sequence runs normal; load/envelope stability identical (report §7, §7.2) |
| P6 | Satisfactory regression evidence | ✅ | `documentation/LOGO_REGRESSION_REPORT.md`, `verification/logo_rev4C/regression/` |
| P7 | Consistent documentation and manifests | ✅ | MANIFEST and SOURCES_rev4C regenerated at commit; links checked |
| P8 | **Owner's explicit final approval** | ✅ | given 2026-11-29 |

**Fallback.** Until P8 is given, **rev3** is the submission fallback. Its files are identical in `/foss/designs/duth-sky130-opamp-tinytapeout` (frozen) and in the archive `rev3_production_frozen_20261124_165136.tar`.

## A. Submission layout
| # | Item | Status | Evidence |
|---|---|---|---|
| A1 | `gds/` and `lef/` byte-identical to the verified production files (GDS `6617a711…b9d707`, LEF `7722b74f…175155`) | ✅ | `scripts/production.sha256` |
| A2 | Schematic, devices, compensation, power routing, pins and analog connections unchanged from rev3 | ✅ | XOR (only 71/20 added), LVS, device compare |
| A3 | Layout reproducible from repository sources (core, wrapper, logo from the PNG) | ✅ | 2026-11-28: XOR identical on 26 layers; LEF byte-identical; `verification/logo_rev4C/reproduce/` |
| A4 | No fill blocker; no met5 | ✅ | layer list, XOR |

## B. Tiny Tapeout requirements
| # | Requirement | Status | Evidence |
|---|---|---|---|
| B1 | Official `ttsky-analog-template` structure, workflows unmodified (`@ttsky26d`) | ✅ | `.github/workflows/` |
| B2 | `tiles: "1x2"`, `analog_pins: 3`, `uses_vapwr: false`, `clock_hz: 0`, `language: "Analog"`, yaml_version 6 | ✅ | `info.yaml` |
| B3 | Pinout ua[0] VinP, ua[1] VinN, ua[2] Vout; ua[3..5] empty | ✅ | `info.yaml`; precheck analog-pin check |
| B4 | Unused analog pins ua[3..7] carry no metal | ✅ | Required by the precheck: `analog_pin_check` fails any ua[n] with n ≥ `analog_pins` that has metal or a via within 0.5 µm of the pin. Not changed. |
| B5 | Unused digital outputs tied to VGND | ✅ | LVS (24 shorted-port warnings, all VGND) |
| B6 | Top module `tt_um_duth_opamp` unique on the shuttle | ✅ (so far) | Not in the TT index of released shuttles, nor in `TinyTapeout/tinytapeout-sky-26d` (245 projects) or `-26e` (148), checked 2026-11-28 14:13 UTC. Names are first-come; final confirmation is at submission. |
| B7 | `author` in `info.yaml`; copyright line in `src/project.v` | ✅ | Pantelis Fraidakis, Iason Dimopoulos (DUTh-FET Lab, DUTh) |
| B8 | Documentation check and datasheet build (`tt_tool.py --check-docs`, `--create-pdf`) | ✅ | local pass (2026-11-28); `documentation/datasheet_local_build.pdf` |
| B9 | GitHub Actions `gds` / `precheck` / `viewer` / `docs` green | ✅ | **Submission repo** https://github.com/JasonDim/ttsky26d-duth-opamp: [gds run 46294997424](https://github.com/JasonDim/ttsky26d-duth-opamp/actions/runs/46294997424) — precheck 17/17, Magic DRC count 0, artifact GDS/LEF = 6617a711/7722b74f, `commit_id` = this submission repo; [docs run 46294997411](https://github.com/JasonDim/ttsky26d-duth-opamp/actions/runs/46294997411) — datasheet PDF. Research repo: rev3 and rev4C runs green as well. |
| B10 | GitHub Pages enabled (Source: GitHub Actions) | ✅ | submission: https://jasondim.github.io/ttsky26d-duth-opamp/ (serves GDS 6617a711); research: https://jasondim.github.io/duth-sky130-opamp-tinytapeout/ |
| B11 | Tile and pin purchase (1x2 = 2 × 70 €; 3 analog pins = 40 + 40 + 100 €), then submission at app.tinytapeout.com of **https://github.com/JasonDim/ttsky26d-duth-opamp only** (one submission of `tt_um_duth_opamp`) | 🔲 | **owners only. Not done.** |

## C. Engineering deliverables
| # | Item | Status | Location |
|---|---|---|---|
| C1 | Xschem schematics @ 995c706, byte-identical (git blob IDs verified) | ✅ | `design/xschem/reference_995c706/` (redistribution: see E3) |
| C2 | Technical report (rev4C revision) | ✅ | `documentation/TECHNICAL_REPORT.md` / `.pdf` |
| C3 | Logo regression report | ✅ | `documentation/LOGO_REGRESSION_REPORT.md` |
| C4 | Silicon art report | ✅ | `documentation/SILICON_ART_REPORT.md` |
| C5 | Images: 2D tile and logo, 3D views | ✅ | `images/logo/`, `images/3d/12–15_*` |
| C6 | Interactive 3D viewer: tile via the `gds` workflow (GitHub Pages, deployed from `main`); core via `layout_views/duth_opamp_core.gds` | ✅ rev3 live; rev4C after promotion | links in README |

## D. Repository hygiene
| # | Item | Status |
|---|---|---|
| D1 | No PDKs, virtual environments, tokens, run directories or archives | ⏳ re-scan before commit |
| D2 | `MANIFEST.sha256` regenerated and verified | ⏳ last step |
| D3 | `documentation/SOURCES.md` lists the rev4C files | ⏳ |
| D4 | No personal data beyond the confirmed author names | ⏳ |

## E. Publication (resolved 2026-11-28)
- Authors: Pantelis Fraidakis, Iason Dimopoulos. Affiliation: DUTh-FET Lab, Democritus University of Thrace.
- Repository: https://github.com/JasonDim/duth-sky130-opamp-tinytapeout (public), owner `JasonDim`. Commit identity: Iason Dimopoulos (GitHub noreply).
- Permissions:
  - course schematics and derived files: published with permission of Pantelis Fraidakis (`Panteloukos`);
  - DUTh-FET logo: published with the laboratory's authorization.
  - Neither is relicensed (see `NOTICE.md`).
- Git:
  - `main` = rev3 (tag `rev3-fallback`);
  - rev4C promoted to `main` after the owner's approval (2026-11-29); tag `rev4C-production`.
- Official submission repository: https://github.com/JasonDim/ttsky26d-duth-opamp (generated from `TinyTapeout/ttsky-analog-template`; tag `ttsky26d-rev4C`). It is the only repository to be submitted.

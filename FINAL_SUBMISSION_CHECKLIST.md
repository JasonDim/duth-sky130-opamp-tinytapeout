# Final submission checklist: tt_um_duth_opamp (rev3 — verified fallback baseline)

**Status as of 2026-11-28.** rev3 is the verified fallback. The preferred candidate rev4C (rev3 + floating met4 logo) is prepared separately.

**Target shuttle (to be confirmed):** TTSKY26d.
- tinytapeout.com/chips lists TTSKY26d and TTSKY26e as open for submission, both **closing 2026-11-30**.
- `tt-gds-action` tags `ttsky26d` and `ttsky26e` point to the same commit (`df73a1e7`).

**Legend:**
- ✅ done and verified;
- ⏳ waiting for the owner's decision or action;
- 🔲 can only happen on GitHub or at Tiny Tapeout.

## A. Production design (frozen)
| # | Item | Status | Evidence |
|---|---|---|---|
| A1 | Production GDS SHA-256 `e01290a6…a774ff`, LEF `e0ce8320…6e631`, byte-identical to the precheck input | ✅ | `scripts/production.sha256` |
| A2 | Schematic, device sizes, compensation, power routing and analog pin connections unchanged since freeze | ✅ | LVS; rebuild XOR is identical |
| A3 | Layout reproducible from repository sources (`scripts/reproduce_layout.sh`) | ✅ | wrapper .mag identical; GDS XOR empty on 26 layers; core and wrapper LVS match |

## B. Tiny Tapeout requirements
| # | Requirement | Status | Evidence |
|---|---|---|---|
| B1 | Official `ttsky-analog-template` structure: workflows, `info.yaml` (yaml_version 6), `src/project.v`, `docs/info.md`, `gds/`, `lef/`, LICENSE | ✅ | template @ `301590bc`; workflows unmodified (`@ttsky26d`) |
| B2 | `tiles: "1x2"`, `analog_pins: 3`, `uses_vapwr: false`, `clock_hz: 0`, `language: "Analog"` | ✅ | `info.yaml` |
| B3 | Pinout: ua[0] VinP, ua[1] VinN, ua[2] Vout; ua[3..5] empty | ✅ | `info.yaml`, precheck analog pin check |
| B4 | Top module starts with `tt_um_` and matches the GDS/LEF/Verilog names | ✅ | precheck |
| B5 | Top module **unique on the shuttle** | ⏳ | `tt_um_duth_opamp` is generic. TT recommends including the GitHub username, but a rename changes the GDS cell name, so it is not done unless you approve. |
| B6 | `author` in `info.yaml`; copyright line in `src/project.v` | ✅ | Pantelis Fraidakis, Iason Dimopoulos (DUTh-FET Lab) |
| B7 | Official precheck (local) with tt-support-tools `7d2d2ef5` and current `main` `21568ef7` | ✅ 17/17 both | `verification/precheck/` |
| B8 | Documentation check `tt_tool.py --check-docs` and datasheet build (`--create-pdf`, Typst 0.13.1) | ✅ (local) | run on a scratch copy; passed |
| B9 | GitHub Actions: `gds`, `precheck`, `viewer` (Pages), `docs` | 🔲 | after publication |
| B10 | GitHub Pages enabled ("Settings → Pages → Source: GitHub Actions") | 🔲 | required by the viewer job |
| B11 | Tile and pin purchase, then submission on app.tinytapeout.com: 1x2 tile (2 × 70 €) + 3 analog pins (40 + 40 + 100 €) | 🔲 | owner only. **Not done.** |

## C. Engineering and academic deliverables
| # | Item | Status | Location |
|---|---|---|---|
| C1 | Authoritative Xschem schematics and symbols (995c706) | ✅ | `design/xschem/reference_995c706/`. **Licence: see E1.** |
| C2 | Independent netlists, LVS reference and its derivation | ✅ | `design/xschem/netlists/` |
| C3 | Editable Magic layout (wrapper, core, 17 primitives) and build scripts | ✅ | `design/magic/`, `design/scripts/` |
| C4 | DRC, LVS, antenna and precheck reports; LVS and PEX netlists | ✅ | `verification/` |
| C5 | Simulation scripts and results (nominal, PVT, R/C corners, R9/R5 sensitivity, MC N = 1000, envelope, startup) | ✅ | `simulation/` (reproduction spot-check exact) |
| C6 | Manufacturing-density audit | ✅ | `verification/density/` |
| C7 | Technical report (PDF + Markdown) | ✅ | `documentation/TECHNICAL_REPORT.pdf` |
| C8 | 2D/3D layout images, schematic image, plots | ✅ | `images/` |
| C9 | Interactive 3D viewer: tile via GitHub Pages; core via `layout_views/duth_opamp_core.gds` | 🔲 | links are filled in after publication |

## D. Repository hygiene
| # | Item | Status |
|---|---|---|
| D1 | No PDKs, virtual environments, Node modules, browsers, simulation run directories, archives or obsolete revisions | ✅ (17 MB, 370 files) |
| D2 | No credentials or tokens (pattern scan) | ✅ |
| D3 | Portability edits only in copies, and documented | ✅ `documentation/PORTABILITY_CHANGES.md` |
| D4 | Provenance of every copied file | ✅ `documentation/SOURCES.md`, `MANIFEST.sha256` |

## E. Open decisions (owner)
1. **Course schematic licence.** The DUTh course repository has no licence file, so redistribution needs the course author's permission. Two options:
   - with permission, keep `design/xschem/reference_995c706/` and the netlists;
   - otherwise, publish without them and fetch them by commit hash.
2. **Author names, GitHub owner, visibility.** These are needed for `info.yaml`, `src/project.v`, the README links, and the remote.
3. **Shuttle:** TTSKY26d or TTSKY26e (both close 2026-11-30).
4. **Top-module rename for uniqueness** (B5). This would mean renaming the cell, and re-running export, LVS and precheck.

## F. Known technical limitations (not compliance issues)
- **R9 width:** the generic width `res_xhigh_po` 0.6 µm is not characterized, so the bias current spread is uncertain. Measure IDD first.
- **Load at unity gain:** keep the load ≤ 2 pF at the worst-case pin path (500 Ω / 5 pF). Use gain ≥ 2 or an isolation resistor for probing.
- **Offset:** random σ ≈ 4.5 mV, with no trim.
- **Precheck environment:** the CI precheck uses a nix-built Magic. Locally, Magic 8.3.685 was used.

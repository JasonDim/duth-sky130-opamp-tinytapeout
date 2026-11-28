# Silicon art: DUTh-FET logo, rev4_logo — selected variant C (release candidate)

**Revision history:**
- **2026-11-28 (this version):**
  - Adds variant C (90 µm design size, 87.6 µm drawn), the owner's preferred candidate (§0).
  - Moves all verification of C to `LOGO_REGRESSION_REPORT.md`.
  - The 2026-11-26 text (variants A and B) is kept unchanged below §0, and as `SILICON_ART_REPORT_pre_20261128_variants_AB.md`.
- **2026-11-26:** variants A (100 µm) and B (100 µm + inscription).

**Status:**
- rev4C is a **release candidate**, staged in `/foss/designs/duth-sky130-opamp-tinytapeout_rev4C_staging`.
- **rev3 remains the verified fallback.** Promotion needs the electrical regression to finish and the owner's explicit approval.
- Nothing in `tt_submission/` or in the rev3 repository `/foss/designs/duth-sky130-opamp-tinytapeout` was modified.
- Nothing was committed, pushed, published, purchased or submitted.

## 0. Variant C (selected candidate, 2026-11-26/28)

**Why C.** The owner asked for:
- a logo of about 80–90 µm instead of 100 µm;
- the logo alone, with no lettering;
- no fill blocker;
- no change to any functional circuitry.

C meets all four. It also sits 7.7 µm from the VGND stripe instead of 2.5 µm. At 2.5 µm, variant A had perturbed the extracted VGND mesh (`LOGO_REGRESSION_REPORT.md` §3.3).

**Candidates generated for the smaller size** (same generator `gen_logo.py`, 0.2 µm grid; files `layout/rev4_logo/candidates/logo_85*`, `logo_90*`):

| Candidate | Drawn size (µm) | Clean-up (min width/space) | Polygons / vertices | Metal (µm²) | Self-check violations | Verdict |
|---|---|---|---|---|---|---|
| 85 µm, 0.6 µm | 82.8 × 82.8 | 0.6 µm | 47 / 2610 | 2546.6 | 96 | rejected |
| 85 µm, 0.8 µm | 82.8 × 82.8 | 0.8 µm | 55 / 3276 | 2521.3 | 0 | clean; finer connector lines start to merge |
| 90 µm, 0.6 µm | 87.6 × 87.6 | 0.6 µm | 47 / 2746 | 2853.2 | 91 | rejected |
| **90 µm, 0.8 µm = C** (`logo_90.gds`) | **87.6 × 87.6** | **0.8 µm** | **53 / 3412** | **2832.68** | **0** | **selected** |

**C as built** (`layout/rev4_logo/variants/C_logo90/`, repository `design/logo/`):
- **Cell and layer:** cell `tt_um_duth_opamp_logo`, met4.drawing 71/20 only, with no labels, boundary or devices.
- **Placement:** instance at (64.7, 92.0) µm, R0 (`placement.env`); bbox in the tile (65.7, 93.2)–(153.3, 180.8) µm.
- **Clearances:**
  - 7.7 µm to the VGND met4 stripe and to the right tile edge;
  - ≥ 38.4 µm to met3, met2 and met1;
  - 44.96 µm to the top edge, 93.2 µm to the bottom edge.
- **Electrical:** floating. It couples only to VGND (53 capacitors, 66.32 fF) and to itself; there is 0 coupling to any signal, bias or supply net.
- **Checksums:** GDS `6617a711d6c15f89465c7318455287252b473e17da93feed6b135e0d63b9d707`; LEF `7722b74fe889283388bebb7018347cc9ec393973b4607a5b4095c5ae93175155`. The LEF differs from rev3 only in the met4 OBS, which extends to x = 153.3 µm.
- **Images:**
  - 2D: `layout/rev4_logo/images/C_logo90_tile_all_layers.png`, `C_logo90_tile_metal_routing.png`, `C_logo90_logo_closeup.png`, `side_by_side_rev3_C.png`;
  - 3D: `3d/screenshots/*rev4C*`;
  - repository copies are in `images/logo/` and `images/3d/12–15_*`.
- **Reproducible:**
  - The repository script `scripts/reproduce_layout.sh` regenerates the logo from the PNG with identical geometry.
  - It rebuilds the wrapper, and the XOR against the candidate GDS is identical on 26 layers (VERIFIED 2026-11-28).

**Verification of C:**
- **Physical:** XOR, DRC, LVS, antenna, precheck 17/17, density/fill, and the rpm.1 analysis with maskhints.
- **Netlist and electrical:** exact C-only netlist equivalence; numerical R+C equivalence (max effective VGND ΔR 0.005 Ω); the electrical regression.
- All of it is in **`LOGO_REGRESSION_REPORT.md`**.
- §1–§9 below are the 2026-11-26 record for variants A and B. Their methods (generation, isolation, density, fill, visualization) apply unchanged to C.

---

*The 2026-11-26 text follows unchanged (variants A and B).*

**Location:** all rev4_logo files are in `layout/rev4_logo/`.

| Item | rev3 production (unchanged; verified before and after) | rev4_logo A (recommended candidate) | rev4_logo B (with inscription) |
|---|---|---|---|
| GDS SHA-256 | `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff` | `6eafebe4d9ae033e…3a50f46a` | `7bc04aa2b8845b4c…6b03368930e8b3d717aabc311cbba5` |
| LEF SHA-256 | `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631` | `86e529c1f1bdc4fd…d7925b64a3` | `374e3aa2897dfdb6…f2f432740b3756378a32cda5034c` |

## 1. Rules and sources

| Topic | Source | Finding |
|---|---|---|
| Art layer for SKY130 | TT guide https://tinytapeout.com/guides/creating-silicon-art/; tt-support-tools `tech.py` (`logo_layer = (71, 20)  # met4.drawing`, `logo_pixel_size = 0.5`) | **met4 (71/20)**, the layer TT uses for its own chip logo. The guide: "Your art will be covered by the top metal layer. This layer is reserved for Tiny Tapeout power distribution." |
| met5 | https://tinytapeout.com/specs/analog/ | Forbidden for analog projects. **Not used.** |
| Connection | TT guide | Art "has no inputs, outputs, or power connections". TT's own logo is floating met4 (`logo.py`). |
| met4 rules | `sky130A_mr.drc` (shuttle PDK 0536d02d) | m4.1 width ≥ 0.30 µm; m4.2 space ≥ 0.30 µm; m4.5ab space ≥ 0.40 µm next to > 3 µm metal; m4.4a area ≥ 0.24 µm²; m4.7 hole ≥ 0.2 µm²; 5 nm grid. Magic `drc(full)` applies the equivalent rules. |
| Floating-metal rule | `sky130A_mr.drc` option `floating_met` (default **off**; the TT precheck does not enable it) | When enabled for information, it reports 24 items on **rev3** already: the unused template pins (ui_in, uio_in, clk, ena, rst_n, ua[3..7]) are floating met4 by design. The logo adds its polygons to that list. This is not a precheck check (§5). |
| Analog spec on art | https://tinytapeout.com/specs/analog/ | Says nothing about art or logos. |

## 2. Geometry generation (`layout/rev4_logo/scripts/gen_logo.py`)

1. **Input:** `documentation/duth_fet_logo.png`, 256 × 256 RGBA. The logo is a single colour on a transparent background, so the **alpha channel** is the mask.
2. **Rasterisation:** Lanczos resampling onto a square grid of **0.2 µm pixels** (a multiple of the 5 nm manufacturing grid), then a 50 % threshold.
   - The output is Manhattan only, with no curves and no off-grid vertices, following the TT guide's advice against curved helpers.
3. **Clean-up:**
   - opening with a 0.8 µm disk removes every feature narrower than 0.8 µm (raster artefacts, slivers);
   - closing with a 0.8 µm disk fills every gap or notch narrower than 0.8 µm;
   - a final 0.6 µm square opening/closing removes single-pixel bumps and notches;
   - islands and holes < 2 µm² are removed.
   - The resulting minimum width and spacing (≥ 0.8 µm) are well above the 0.30/0.40 µm rules.
4. **Polygons and cell:**
   - Pixel runs are merged into polygons with KLayout.
   - They are written as one cell, **`tt_um_duth_opamp_logo`**. The name carries the project prefix so it stays unique when the shuttle merges all GDS.
   - The cell contains met4.drawing 71/20 only: no boundary, no labels, no devices.
5. **Self-check:** KLayout width / space / wide-space / area / hole / notch / off-grid checks are run on the result, and all are 0 for the selected candidates.
6. **Inscription (variant B):** "DUTh-FET 2026" is rendered in DejaVu Sans Bold, 9 µm high, 5 µm below the logo, and goes through the same clean-up.

### Candidates (previews: `layout/rev4_logo/candidates/candidates_overview.png`)

| Candidate | Size (µm) | Polygons / vertices | Metal (µm²) | Fill | Self-check | Visual |
|---|---|---|---|---|---|---|
| 60 µm, 0.8 µm clean-up | 58.6 × 58.4 | 53 / 2522 | 1234 | 36 % | 0 | **thin connector lines lost** |
| 80 µm, 0.8 µm clean-up | 78.0 × 78.0 | 54 / 3090 | 2237 | 37 % | 0 | some connector lines lost |
| 60/80 µm, 0.1 µm grid, 0.5 µm clean-up | — | — | — | — | **20–23 width/space violations** | rejected |
| **100 µm (A)** | **97.6 × 97.4** | 53 / 3688 | **3525** | 37 % | **0** | **all details preserved** (chip outline, pins, internal circuit, diagonal FET/resistor symbol) |
| 100 µm + "DUTh-FET 2026" (B) | 98.4 × 112.2 | 65 / 4538 | 3887 | 35 % | 0 | all details plus legible inscription |

**Choice:** the 100 µm size is the largest that fits the free area, and it is the only size that keeps every logo detail at rule-safe feature sizes.

**Editable geometry:**
- `variants/*/mag/tt_um_duth_opamp_logo.mag` (Magic);
- `candidates/logo_100*.gds` (KLayout/GDS), with the generator parameters in `candidates/*.json`.

## 3. Placement (`variants/*/placement.env`, `scripts/build_wrapper_rev4_logo.tcl`)

**Free area.** In rev3, the largest region free of every metal is x = 58–161 µm, y = 54.5–219.2 µm (on met4/met3). It lies between:
- the VGND stripe at x = 56–58 µm;
- the core, which tops out at y = 54.5 µm;
- the digital-output tie bus and pin stubs at y ≥ 219.2 µm.

| | Variant A | Variant B |
|---|---|---|
| Instance | `Xlogo` of `tt_um_duth_opamp_logo` at (59.5, 87.1) µm, R0 | at (59.5, 80.5) µm, R0 |
| Logo bbox in tile | (60.5, 88.3)–(158.1, 185.7) µm | (60.5, 80.9)–(158.9, 193.1) µm |
| Clearance to VGND stripe (nearest metal) | **2.5 µm** | **2.5 µm** |
| Clearance to met3 / met2 / met1 | 33.5 / 34.9 / 33.9 µm | 26.1 / 27.2 / 26.5 µm |
| Clearance to analog routes and core | ≥ 33 µm (core top 54.5 µm) | ≥ 26 µm |
| Distance to tile edge (right / top) | 2.9 / 40.1 µm | 2.1 / 32.7 µm |

## 4. Electrical isolation and implications

**Choice: isolated (floating) met4, with no connection to anything.**
- This follows the TT guide and TT's own SKY130 logo.
- Tying it to VGND would need via/metal connections near the VGND stripe. That brings no benefit and adds area to the ground net.
- Nothing connects the logo to VDPWR, the analog pins, the bias nodes or any signal.

**Capacitive coupling** (Magic C extraction of the full wrapper, shuttle-PDK tech):
- The logo couples only to **VGND/substrate**: 78.7 fF for A, 90.8 fF for B, plus 6–7 fF between its own polygons.
- The capacitance of every functional net is **identical to rev3** (257.445 fF in the C-only extraction, every value equal).
- Coupling from the logo to VinP, VinN, Vout or any bias/internal node is **0** (not extracted, because the nearest such metal is ≥ 26 µm away).

**Antenna:**
- The logo connects to no gate or diffusion, so it cannot add antenna charge to any device.
- Magic `antennacheck` on the exported rev4 GDS reports **0 violations**.

**Density** (merged area, 161 × 225.76 µm tile):

| Layer | rev3 | A | B |
|---|---|---|---|
| met4 | 1900 µm² (5.2 % of tile; ≤ 36.8 % in any 50 µm window) | 5425 µm² (14.9 %; ≤ 40.2 %) | 5788 µm² (15.9 %; ≤ 39.6 %) |
| All other layers | — | identical to rev3 | identical to rev3 |

- These values are far below the chip-level metal maximum: clear area ≥ 0.40, i.e. metal ≤ 60 %, in 700 µm windows (`sky130_tapeout_drc/met_density.lydrc`).
- Chip fill (`generate_fill`, Magic `wafflefill`) keeps its keep-out distance from the logo metal. Lower-layer fill may be placed under the logo, and the TT met5 PDN may cross over it (see the TT guide).

**Fill blockers:**
- Not used. A met4 fill blocker over the logo (`cmm4.waffleDrop` 112/4 or `met4.blockage` 71/10, both allowed by the precheck layer list) would keep fill out of the gaps inside the logo.
- It is optional and was not added. See `MANUFACTURING_DENSITY_AUDIT.md` §6.

**LEF:**
- The pin-only LEF (`lef write -hide -pinonly`, the same command as rev3) changes only in its **OBS** rectangles: the met4 obstruction now extends to x = 158.1 µm to cover the logo.
- All PIN definitions, SIZE and FOREIGN are identical to rev3.
- An obstruction update is therefore needed. It is generated automatically, and it is part of the rev4 LEF.

## 5. Verification

Scripts: `scripts/verify_variant.sh` and `scripts/compare_rev3.py`. Outputs: `variants/*/verify/`.

| Check | rev3 baseline (same method) | A | B |
|---|---|---|---|
| Layer-by-layer XOR vs rev3: only additions are logo polygons on 71/20; nothing removed; all 19 rev3 cells and instances identical; 180 labels identical | — | **ONLY_LOGO_ADDED** | **ONLY_LOGO_ADDED** |
| Magic `drc(full)`, every cell, during the build (.mag) | 0 | **0** | **0** |
| Magic `drc(full)`, every cell, from the exported GDS (shuttle tech) | 3 (rpm.1 at R9, reported in r2_R9 and in its parents; see note) | 3 (identical) | 3 (identical) |
| KLayout `sky130A_mr.drc` (shuttle PDK) FEOL + BEOL + offgrid | 0 | **0** | **0** |
| KLayout floating-metal option (informational; not a precheck rule) | 24 (template pins) | 77 | 89 |
| Wrapper LVS (Magic extraction of .mag vs rev3 reference, Netgen) | match | **match uniquely, 0 property errors** | **match uniquely, 0 property errors** |
| LVS after re-extraction of the exported GDS | match | **match uniquely** | **match uniquely** |
| Core LVS | match | core cell geometrically identical to rev3 (XOR), so the rev3 core LVS applies unchanged | same |
| Logo nets in the LVS netlist | — | none (floating metal has no device or port) | none |
| Shorted-port warnings | 24, all VGND | 24, all VGND | 24, all VGND |
| Antenna (Magic `antennacheck`) | 0 | **0** | **0** |
| **Official TT precheck** (tt-support-tools `21568ef7`, the version `tt-gds-action/precheck@ttsky26d` uses today) | 17/17 | **17/17 PASS** | **17/17 PASS** |

**Note on rpm.1.**
- When the production GDS is re-read with the shuttle-PDK Magic tech, rule rpm.1 fires at the URPM hint inside R9, in rev3 exactly as in rev4.
- This is the known false positive that the TT shuttle flow itself disables (`tinytapeout-sky-26a/.github/workflows/gds.yaml`: "Workaround for analog rpm.1 false positives", librelane#928).
- *[Correction 2026-11-28]* librelane#928 is an **open enhancement issue** ("Use `gds maskhints yes` when reading GDS in magic"). It is **not a foundry waiver or official rule exception**.
  - The official precheck passes because it reads the GDS with `gds maskhints yes`.
  - With mask hints, the exported-GDS DRC is 0 in every cell for rev3 and for rev4C, with the rule active.
  - See `LOGO_REGRESSION_REPORT.md` §5.
- The official precheck Magic DRC passes. Drawing the logo did not create or change this result.

## 6. Parasitics and post-layout simulation vs rev3

**Setup:**
- Testbench and tests identical to the rev3 nominal set (`simulation/final_995c706/simlib.py`, tt, 27 °C, 1.8 V, CL = 5 pF).
- Paths simulated: none, the extracted switch (A), and the 500 Ω / 5 pF bound (B).
- Files: `layout/rev4_logo/sim/`.

**Simulation-only shunts.** The floating logo nodes have no DC path, which gives ngspice a singular DC matrix. For simulation only, each logo node gets a 1 TΩ resistor to VGND (53 nodes for A, 65 for B, in copies of the netlists). The layout has no such connection.

| Extraction | Result |
|---|---|
| **C-only wrapper extraction** (isolates the capacitive effect of the logo) | **Every metric identical to rev3** for variant A, in both paths: IDD 196.025 µA, A0 72.481 dB, UGF 14.266 MHz, PM 64.11° (42.60° at the 500 Ω / 5 pF bound), CMRR, PSRR, noise, slew, settling and overshoot. Variant B: identical to ≤ 0.03 µV (systematic offset) and ≤ 0.001 dB. |
| R+C wrapper extraction (same script as rev3) | Differences of ≤ 0.4 % IDD, ≤ 0.16 % UGF/GBW, ≤ 0.07 % PM (e.g. PM 63.79° → 63.75° core path, 42.37° → 42.35° at the bound), systematic offset 11.5 → 18.5 µV |

**Why the R+C run differs.** These differences come **only from the resistor network of VGND** and its 24 tied digital-output aliases:
- In the rev4 run, `extresist` split the unchanged VGND met4 stripe and tie bus into a different number of segments. The logo's met4 tiles change Magic's tile decomposition of the plane.
- Every analog net's resistor network and every capacitance to a functional net is identical, and the VGND geometry is identical (XOR).
- So this is extraction discretization, not a physical effect.
- It is comparable to the spread between independent extractions of the same rev3 geometry: core-only extraction 196.2 µA vs wrapper extraction 197.0 µA.
- A fresh re-extraction of rev3 with the same script reproduced the stored rev3 netlist exactly (5807 R, 96 C), so the difference is not drift in the tools.

**Conclusion:** the artwork has **no electrical effect** on the amplifier within simulation resolution.

## 7. Visualization (`layout/rev4_logo/images/`, `layout/rev4_logo/3d/`)

**2D KLayout renderings** (3000 px wide, PDK `sky130A.lyp`):
- `A_logo100_tile_all_layers.png`, `B_logo100_text_tile_all_layers.png`;
- `*_tile_metal_routing.png` (met2/met3/via3/met4/pins/capm only, showing the logo vs the functional routing and the 2.5 µm clearance);
- `*_logo_closeup.png`;
- `side_by_side_rev3_A_B.png`.

**3D screenshots** (3640 × 2340, same camera for rev3 / A / B):
- `3d/screenshots/01_rev3_wrapper_perspective.png`, `02_rev4A_…`, `03_rev4B_…`;
- `04/05_*_logo_closeup.png`;
- `06/07_*_metal_layers_only.png`;
- `08_rev4A_gds_viewer_wrapper.png`;
- `09_side_by_side_3d_rev3_A_B.png`.
- All loaded with 0 console errors.

**Interactive local 3D model:**
- Start it with `layout/rev4_logo/3d/serve.sh`, then open http://127.0.0.1:8766/.
- It serves variants A and B (legacy glTF viewer and official GDS viewer), the logo cell alone, and rev3 as reference.
- The rev3 viewer on port 8765 is unchanged.

## 8. Recommendation and open points

> *[Superseded 2026-11-28]* The recommendation below (variant A) was made before variant C existed. The current candidate is **C** (§0). Variant A is not used, because its 2.5 µm spacing to VGND perturbed the extracted VGND mesh.

**Candidate.**
- **rev4_logo A (100 µm logo, floating met4)** is technically clean. The precheck passes 17/17, DRC and LVS are clean, only the logo is added, and there is no electrical effect.
- Variant B is equally clean, if the inscription is wanted.

**Promotion to production is not done** and needs your approval after reviewing the images. Promoting would mean:
- replacing GDS and LEF in the submission repository (both files change; the LEF only in OBS);
- re-running the official CI precheck there;
- regenerating the README images and the 3D viewer content.

**Not verified locally:**
- the appearance after foundry fill and the TT met5 PDN overlay;
- the nix-built Magic used by CI. The precheck used local Magic 8.3.685, as for rev3.

**rev3 remains the final submission design** until you approve.

## 9. Reproduction

```bash
cd /foss/designs/opamp_research/layout/rev4_logo
PY="env -u PYTHONPATH ../../tools/3d_viewer_env/py/bin/python -I"
$PY scripts/gen_logo.py ../../documentation/duth_fet_logo.png candidates/logo_100.gds --size 100
$PY scripts/gen_logo.py ../../documentation/duth_fet_logo.png candidates/logo_100_text.gds --size 100 --text "DUTh-FET 2026" --text-h 9 --gap 5
# build (copies of the rev3 .mag files in variants/<v>/mag; see placement.env), then:
bash scripts/verify_variant.sh variants/A_logo100
python3 scripts/render_rev4.py                       # 2D images
$PY scripts/density.py ../../tt_submission/gds/tt_um_duth_opamp.gds variants/*/gds/tt_um_duth_opamp.gds
```

**Records of the attempts:**
- `variants/_attempt1_pathnames/` holds the first build attempt. Absolute paths in Magic `load`/`save` made Magic name the cells after their full file paths, so that attempt was redone with plain cell names.
- `candidates/logo_*_fine*` are the rejected fine-grid 60/80 µm variants.

# Manufacturing-density and layout-utilization audit — tt_um_duth_opamp rev3 (frozen)

**Date:** 2026-11-25. **Type:** read-only.
- No geometry, fill, schematic or production file was modified.
- Every computation used the production GDS read-only, or scratch copies of it.
- Production checksums were verified at the start and end (§9).

**Evidence classes used below:**
- **[VERIFIED-OFFICIAL]** quoted or read from an official TT/SkyWater/PDK source, with its location;
- **[VERIFIED-MEASURED]** computed here from the production GDS;
- **[ASSUMPTION]** an inference that is not stated by an official source.

## 1. Is there a minimum functional-area utilization for TT analog projects?
**No such requirement was found.**

- **Official documentation** [VERIFIED-OFFICIAL]:
  - https://tinytapeout.com/specs/analog/ defines the tile sizes ("1x2 tiles = 160x225um"), "Projects with analog pins must be two tiles high", the pin, power and metal5 rules, and nothing about minimum utilization or fill.
  - https://tinytapeout.com/faq/ discusses only the *digital* OpenLane placement target ("Why is target density set to 60%?"), which is a maximum placement density for synthesized logic, not a minimum.
- **Official precheck** [VERIFIED-OFFICIAL]: tt-support-tools `precheck/precheck.py` @7d2d2ef5, used by `tt-gds-action/precheck@ttsky26d`, contains no utilization or area-usage check. Its 17 sky130 checks all passed on rev3 (`tools/precheck_reports_rev3_production/`).
- **Conclusion:** 11 % core utilization of a purchased 1x2 tile is **not a compliance issue**. It is unused allocated area.

## 2. Measured utilization and physical layer density [VERIFIED-MEASURED]
- **Areas:**
  - Tile: 161.00 × 225.76 µm = **36,347.4 µm²**.
  - Core (`Xcore`) bounding box: 95.58 × 42.00 µm = **4,014.4 µm² = 11.04 % of the tile**. This is *bounding-box utilization*, not layer density.
- **Method:** physical density = merged polygon area of the layer over the reference area, computed with KLayout on the flattened production GDS. The "max local" column is the highest density in any 50 × 50 µm window, stepped by 25 µm (the SkyWater m*.13/14 window).

| Layer | Merged area (µm²) | Density over tile | Density over core bbox | Max local (50 µm window) |
|---|---|---|---|---|
| diff (65/20) | 368.1 | 1.01 % | 9.17 % | 11.5 % |
| tap (65/44) | 63.4 | 0.17 % | 1.58 % | 1.6 % |
| poly (66/20) | 287.7 | 0.79 % | 7.17 % | 8.8 % |
| li1 (67/20) | 147.0 | 0.40 % | 3.66 % | 4.2 % |
| met1 (68/20) | 198.1 | 0.55 % | 4.94 % | 4.7 % |
| met2 (69/20) | 57.0 | 0.16 % | 1.42 % | 1.5 % |
| met3 (70/20) | 1,169.4 | 3.22 % | 26.54 % | 42.2 % (MiM bottom plate) |
| met4 (71/20) | 1,900.5 | 5.23 % | 27.59 % | 36.8 % (MiM top plate, stripes, routes) |
| met5 (72/20) | 0 | 0 % | 0 % | 0 % (forbidden by TT) |
| capm (89/44) | 900.0 | 2.48 % | 22.42 % | 36.0 % |
| nwell (64/20) | 280.1 | 0.77 % | 6.98 % | 10.3 % |

The project's own density is **far below** every full-chip minimum in §3. That is expected for a single-block analog tile, and §3 explains why it is not the project's responsibility.

## 3. How fill, CMP density and tap density are handled for SKY130 Tiny Tapeout shuttles
The `ttsky26d` shuttle-assembly repository is not public (no `tinytapeout-sky-26d` or `ttsky26d` ref found). The evidence comes from the published preceding SKY130 shuttle-assembly repositories:
- `TinyTapeout/tinytapeout-sky-26a` @071ada00 (2026-06-10)
- `TinyTapeout/tinytapeout-sky-25a` @287b3332 (2026-10-22)

**Applying it to ttsky26d is an [ASSUMPTION]**, but the flow is identical across both published shuttles.

| Aspect | Evidence [VERIFIED-OFFICIAL] |
|---|---|
| **Who inserts dummy fill** | `.github/workflows/precheck.yaml` (sky-26a lines ~150–157, sky-25a ~140–146), step "Create final .oas file": `make openframe`, **`make generate_fill`**, `make final`. This runs on the *full assembled chip* (`caravel_$USER_ID`) using ChipFoundry `caravel`. The fill engine is the PDK's `libs.tech/magic/generate_fill.py` with Magic CIF style `wafflefill(tiled)` (sky130A.tech, shuttle PDK 0536d02d, line ~1843). |
| **Full-chip density checks** | The same workflow runs on the filled chip: "FOM Density DRC" (`sky130_tapeout_drc/fom_density.drc`: cfom.pd.1d ≥ 0.33, cfom.pd.1e ≤ 0.57); "Poly Density DRC" (cpoly.pd.1d ≥ 0.08, ≤ 0.38); "Metal Density DRC" (`met_density.lydrc`: li1/m1–m4 clear-area 0.40–0.65, i.e. metal 35–60 %; m5 clear-area 0.24–0.55); and "Tiled Metal Density DRC". All of these use 700 µm windows stepped by 70 µm. |
| **Project-level density patching** | `gds.yaml` "Patch projects for poly density issue" replaces decap cells only in OpenLane2/LibreLane digital projects; it explicitly skips "analog and mixed-signal projects". |
| **Project fill blockers are accommodated** | sky-26a `gds.yaml`: "Drop obsm5 from the met5.2 rule to allow tt_um_oscillating_bones fill blockers". A shipped project used fill blockers and the shuttle flow adapted to them. |
| **Tool-flow note** | sky-26a `gds.yaml` also disables Magic `rpm.1` ("Workaround for analog rpm.1 false positives", librelane #928, open_pdks PR 504). This is the same rule for which a URPM mask hint was added to R9 in this project. That hint is real, rule-conformant implant geometry; it is now redundant for the shuttle DRC but harmless. |
| **SkyWater rule basis** | https://skywater-pdk.readthedocs.io/en/main/rules/periphery.html: m1–m4.pd.1 "Min … Pattern_density" 0.7 (700 µm window, 70 µm step; flags "RR AL"); m1–m4.13 max PD 0.77 (50 µm window, 25 µm step; flag "CU", copper flows only). The TT shuttle applies its own 35–60 % metal window via the tapeout DRC above. |
| **Tap density / latch-up** | Magic sky130A.tech: layer `LOWTAPDENSITY` (81/14) is generated only at the *chip top* ("Clear 200um for pads + 50um for required high tap density"). Elsewhere the standard tap-distance rule applies. This project's Magic `drc(full)`, which includes the tap/latch-up spacing rules, reports 0. Every device sits in its own tap guard ring (64 tap shapes). |

**Is unused area left empty on silicon?**
- The fill style starts from `topbox`, the full extent of each flattened tile, and fills everywhere not obstructed.
- So the empty 89 % of this tile **will receive chip-level dummy fill** on FOM, poly, li1 and met1–met4 (met5 belongs to the TT top-level PDN).
- [VERIFIED-OFFICIAL for the mechanism; ASSUMPTION that ttsky26d uses the same flow.]

## 4. Responsibility for dummy fill
- **The individual analog project designer:** **not required**.
  - No TT document asks for it, and the project precheck contains no density check.
  - The shuttle flow inserts fill and checks density on the full chip.
- **Tiny Tapeout full-chip integration flow:** **yes.** `make generate_fill` plus the full-chip FOM/poly/metal density DRC, run in the shuttle-assembly CI.
- **The foundry:** may apply its own data preparation (OPC, waffle drop). That is not documented in the sources read. [ASSUMPTION/NOT FOUND]
- **Corroboration in the official precheck code:** the gf180 rule deck excludes density because "user projects rely on the metal fill that is added after precheck to meet it" (`precheck.py`, `klayout_gf180mcuD_drc`). [VERIFIED-OFFICIAL for gf180; by analogy for sky130]

## 5. Do the project DRC and precheck cover density and antenna?
- **Official TT precheck, sky130** [VERIFIED-OFFICIAL, `precheck.py` @7d2d2ef5]:
  - It runs Magic DRC plus KLayout `sky130A_mr.drc` with **`feol`, `beol` and `offgrid` only**.
  - The `sky130A_mr.drc` deck contains **no density rules** (0 occurrences of "density").
  - The precheck's **"Antenna check" entry is restricted to `techs: ["gf180mcuD"]`**.
  - **Density and antenna are therefore not part of the sky130 project precheck.**
- **Project-level Magic `drc(full)`** (0 errors): the default DRC style does not evaluate the separate density style (`style density`), so it doesn't cover chip density.
- **Antenna** [VERIFIED-MEASURED]:
  - Magic `antennacheck` (shuttle-PDK tech, which holds sky130 antenna parameters such as `antenna poly sidewall 50`, `antenna li sidewall 75 0 450`), run on a scratch copy of the production GDS, reports **0 antenna violations** ("antennacheck finished", no violation lines).
  - The gate nets with the longest routes (VinN/VinP: met3/met4 to ua pins) have an estimated metal-to-gate area ratio of about 6–7 per layer against 3.84 µm² gates. That is far below SKY130 metal antenna limits, but it is an [ASSUMPTION]: a hand estimate, not a deck figure.
  - At chip level the analog pins also connect to the TT analog switch and pad structures, which provide diffusion paths.
- **Full-chip verification:** density is checked in the shuttle-assembly CI (§3). No separate full-chip antenna step appears in the published workflows.
  - Antenna for analog blocks therefore rests on the project-level check above. [VERIFIED-OFFICIAL that the workflows list FOM/poly/metal density but no antenna; ASSUMPTION that none is run elsewhere]

## 6. Could automatic fill affect sensitive nodes or the MiM capacitor?

**Keep-out distances of the fill engine** (`wafflefill(tiled)`, units nm, shuttle PDK) [VERIFIED-OFFICIAL]:
- FOM fill keeps ≥ 0.5 µm from diff/poly; poly fill ≥ 1.0 µm.
- li1 fill keeps 2.8 µm (coarse) and 0.3 µm (fine) from li1.
- met1/met2 fill keeps 3.0/2.8 µm (coarse/medium) and **0.3 µm (fine)** from same-layer metal; met3 fine keeps **0.2 µm**.
- Obstructions honoured: `fillblock`, `obsm1–5`, `obsli`, `obsactive`, and `glass`.
- There is **no MiM- or capm-specific exclusion**.

**Expected effects** [ASSUMPTION: qualitative, based on the geometry; the assembled-chip fill is not available for extraction]:
- **MiM C1:**
  - met3 (bottom plate) and met4 (top plate, contact array) fully cover the capacitor footprint, so no met3/met4 fill can be placed there.
  - met1/met2/li1 fill may be placed *under* the bottom plate. That adds floating-fill capacitance only to the **bottom plate = Vout**, a low-impedance output node, and does not change C1 itself (the capm–met3 dielectric).
  - met5 above the capacitor belongs to the TT PDN.
- **Input nodes (VinN/VinP gates and their met3/met4 routes):**
  - Floating fill within 0.2–0.3 µm adds femtofarad-level coupling.
  - These nodes are driven through the pad/switch path, with < 500 Ω and 5 pF per the spec, which dominates.
  - Asymmetric fill between the two input routes could add a small *dynamic* imbalance but no DC offset (fill is floating; no DC path).
- **Bias/startup nets** (net4/net6/net7/net8; impedance ~1/gm ≈ kΩ): fF-scale coupling to floating fill is negligible compared with device capacitances and does not affect the DC operating point.
- **Stage-1 output / compensation node (net3, net5):** fF vs. Cc ≈ 2 pF, so a < 0.1 % effect on pole/zero placement.

**Are fill-exclusion layers permitted?**
- The project could include fill-obstruction layers. The official precheck's layer whitelist (`precheck/tech_data.py`, `valid_layers_sky130A`) **allows**:
  - waffleDrop: `cfom.waffleDrop` 22/24, `cp1m.waffleDrop` 33/24, `cmm1–5.waffleDrop` 62/24, 105/52, 107/24, 112/4, 117/4 (the GDS layers written by Magic's FILLOBS*);
  - blockage: `li1/met1–4.blockage` 67–71/10.
- The shuttle flow has accommodated a project's fill blockers (§3).
- **Caveat:** a SkyWater rule flags 700 µm windows that are "covered by cmm1 waffleDrop" with metal density below 70 %, so large blockers can create full-chip density problems.
- **Recommendation:** fill exclusion is **not required** for this design. At most, small, targeted blockers around the input routes and the compensation node could be considered in a *future* revision, after consulting the TT team. Nothing has been added (as instructed).

## 7. Independent inventory of the production GDS [VERIFIED-MEASURED]
- **GDS:** 19 cells, one top (`tt_um_duth_opamp`) → `duth_opamp_core` (`Xcore`) → 17 named primitive instances (XM1–XM7, XMN1/2, XMP1/2, XMS1–3, XR5, XR9, XC1). That is 10,424 shapes unflattened. No met5 or via4.
- **Extraction of the exported production GDS** (`tt_submission/lvs/gds_roundtrip/rt.spice`): **47 physical devices**:
  - 2 × nfet_01v8_lvt (M1, M2);
  - 23 × nfet_01v8 (M5 3 + M6 13 + MN1 1 + MN2 4 + MS2 1 + MS3 1);
  - 19 × pfet_01v8 (M3, M4, M7 14, MP1, MP2, MS1);
  - 1 × res_high_po (R5), 1 × res_xhigh_po (R9), 1 × cap_mim_m3_1 (C1).
  - 17 core instances, 13 core nets.
- **LVS:** Netgen against the Xschem-derived reference gives "Circuits match uniquely" (device and net counts equal).
- **3D models:** `documentation/3d_viewer/models/verification.json`: all 23 converted layers in both models match the GDS bounding boxes exactly (0.000 µm), and all named instances are present.
- **Conclusion:** no geometry is missing. The 3D visualization is complete for every drawn layer, except the label/pin purposes, which are intentionally omitted.

## 8. Verdict on the large unused area
| Question | Answer |
|---|---|
| Compliance violation? | **No.** There is no official minimum utilization, and the official precheck passes 17/17. [VERIFIED-OFFICIAL] |
| Manufacturing concern? | **No**, under the published SKY130 TT flow. Empty tile area is filled at chip level, and density is checked on the assembled chip with 700 µm windows that are larger than the whole tile. [VERIFIED-OFFICIAL mechanism; ASSUMPTION it is unchanged for ttsky26d] |
| What it is | **Unused allocated area.** The 1x2 tile is the minimum analog size ("Projects with analog pins must be two tiles high"), so no smaller allocation was possible. |
| Residual risk | Chip-level fill adds small floating-fill parasitics near the analog nodes (§6, negligible by estimate). The actual ttsky26d fill and its density results can only be seen in the shuttle CI after submission. |

## 9. Integrity
- **Production files:**
  - `tt_submission/gds/tt_um_duth_opamp.gds`: SHA-256 `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff`.
  - `tt_submission/lef/tt_um_duth_opamp.lef`: SHA-256 `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631`.
  - **Both are unchanged** (verified at the start and end of this audit).
- **No changes made:** no fill was added, no geometry modified, the Xschem schematic is unchanged, and the production GDS was not regenerated.
- **Scratch-only analysis:** the antenna check ran on a scratch copy outside the project.
- **Sources read:**
  - tt-support-tools @7d2d2ef5;
  - tinytapeout-sky-26a @071ada00 and tinytapeout-sky-25a @287b3332 (cloned read-only to scratch);
  - tt-multiplexer @ttsky26c (8fbe6cd3);
  - shuttle PDK sky130A 0536d02d (`tools/pdk_ttsky26d`);
  - the TT and SkyWater web pages cited above.

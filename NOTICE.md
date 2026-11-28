# Notices, licences and third-party material

This repository holds three kinds of material under **different terms**. Only part 1 is licensed by the authors of this project.

## 1. Original contributions of this project — Apache-2.0

Copyright 2026 Pantelis Fraidakis and Iason Dimopoulos, DUTh-FET Lab, Democritus University of Thrace (DUTh).
Licensed under the Apache License 2.0 (see [`LICENSE`](LICENSE)).

This covers:
- the physical design: Magic layout of the core, primitives and wrapper in `design/magic/`, and `gds/` and `lef/`, except the logo cell (part 3);
- all scripts: build, verification, extraction, simulation, logo generator, analysis;
- the simulation framework and results;
- the verification reports;
- the documentation (README, technical report, datasheet text, reports);
- the images of the amplifier layout and plots, except those noted in parts 2 and 3.

## 2. DUTh IC Design Course material — not licensed by this project

| Files | Origin | Terms |
|---|---|---|
| `design/xschem/reference_995c706/` | unmodified copies from https://github.com/Panteloukos/IC_Design_Course_DUTh, commit `995c706f531da82804771ebe006d9f40808a73f0` | Copyright the course authors. The upstream repository has no licence file. Published with permission of Pantelis Fraidakis (GitHub `Panteloukos`), recorded 2026-11-28; not relicensed ([NOTICE](design/xschem/reference_995c706/NOTICE.md)) |
| `design/xschem/netlists/*.spice`, `*.log`; `verification/lvs/tt_um_duth_opamp_ref.spice`; `images/schematic/opamp_for_symbol_995c706.*` | generated or rendered from those schematics | same terms as the schematics; published with the same permission ([NOTICE](design/xschem/netlists/NOTICE.md), [NOTICE](images/schematic/NOTICE.md)) |

**The circuit.**
- The amplifier circuit (topology, device sizes, compensation) is the course design. This project reproduces it unchanged and credits the course as its source.
- The physical implementation (layout) is original work of this project.

## 3. DUTh-FET Lab artwork — not licensed by this project

| Files | Terms |
|---|---|
| `design/logo/duth_fet_logo.png`, `images/branding/duth_fet_lab_logo.png`; the logo cell `tt_um_duth_opamp_logo` (in `design/logo/*.gds`, `design/magic/tt_um_duth_opamp_logo.mag` and in `gds/tt_um_duth_opamp.gds`); images showing it (`images/logo/`, `images/3d/12–15_*`) | Copyright DUTh-FET Lab, Democritus University of Thrace. The logo is a mark of the laboratory; no licence to use it is granted. Published with the authorization of DUTh-FET Lab, confirmed by the project authors on 2026-11-28; not relicensed ([NOTICE](design/logo/NOTICE.md)) |

## 4. Other third-party material (Apache-2.0 upstream)

| Material | Origin | Licence |
|---|---|---|
| `design/def/tt_analog_1x2.def`, `design/def/magic_init_project.tcl.orig`, `.github/workflows/`, `test/requirements.txt`, the `src/project.v` template, `LICENSE` text | Tiny Tapeout (tt-support-tools, ttsky-analog-template) | Apache-2.0 |
| `simulation/models/tt_asw_3v3_pex_rc.spice` | Magic extraction of `tt_asw_3v3` from https://github.com/TinyTapeout/tt-multiplexer | Apache-2.0 (upstream) |
| `simulation/rlib/` (resistor sensitivity library) | derived from SKY130 PDK model parameters | Apache-2.0 (SkyWater PDK) |
| PDK device cells instantiated in the layout | SkyWater SKY130 PDK via open_pdks | Apache-2.0 |

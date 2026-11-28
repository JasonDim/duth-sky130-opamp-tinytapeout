# Reference revision and schematic comparison

**Pinned:** https://github.com/Panteloukos/IC_Design_Course_DUTh commit `995c706f531da82804771ebe006d9f40808a73f0` (2026-11-24 02:01 +0200).

The blob hashes are in `xschem/reference_995c706/MANIFEST.txt`:

| File | Blob |
|---|---|
| opamp.sch | d8d9323f |
| opamp_for_symbol.sch | fe53962e |
| opamp_for_symbol.sym | dcf26144 |
| opamp_testbench.sch | 083634ae |
| opamp.sym | 17c571dd (not listed in the task file) |

The previous reference blob 78bcbc48, from the local clone at 3a2b94d, is obsolete.

## Netlisting
Run with `xschem --rcfile /foss/pdks/sky130A/libs.tech/xschem/xschemrc -n -s -q -x -r`. The schematics' SHA-256 values were identical before and after. Outputs and logs are in `xschem/netlists_995c706/`.

## opamp.sch vs opamp_for_symbol.sch
The two schematics have the same 17 devices, models, W/L/nf/mult and nets, except for the ground name:
- **opamp.sch:** every ground is the global node `0`. It also contains testbench elements Vdd, Vp, Vn, CL=5p and analysis code.
- **opamp_for_symbol.sch:** M5, M6, MN1, MN2, MS2, MS3 and R9 connect to the `Vss` pin, but the M1/M2 bulks and the R5 bulk stay on the global `0` (gnd.sym instances l12 and l3).
- The 65 stale `lab=Vdd` wire labels in opamp_for_symbol.sch are cosmetic. Xschem recomputes the connectivity, and those wires netlist as Vss.
- `opamp_testbench.sch` netlists with `x1 - opamp_for_symbol IS MISSING` (symbol path not resolved). It is simulation-only, so this is not a blocker.

**Decision (user, 2026-11-24): merge `0` into `Vss`.** Without DNW, these bulks are the p-substrate, which is physically the same node as Vss.

The transform is `make_lvs_ref.py`:
- Primary source: opamp_for_symbol, with the subckt renamed `duth_opamp_core` and `0`→`Vss`. Nothing else changes.
- Cross-check: opamp.sch with Vdd/Vp/Vn/CL removed and `0`→`Vss` gives an **identical** device set.

## Device inventory (MOS order D G S B)
| Inst | Model | D | G | S | B | W/L | nf | m |
|---|---|---|---|---|---|---|---|---|
| M1 | nfet_01v8_lvt | net2 | VinN | net1 | Vss | 4.8/0.8 | 1 | 1 |
| M2 | nfet_01v8_lvt | net3 | VinP | net1 | Vss | 4.8/0.8 | 1 | 1 |
| M3 | pfet_01v8 | net2 | net2 | Vdd | Vdd | 11.2/0.8 | 1 | 1 |
| M4 | pfet_01v8 | net3 | net2 | Vdd | Vdd | 11.2/0.8 | 1 | 1 |
| M5 | nfet_01v8 | net1 | net4 | Vss | Vss | 8/0.8 | 1 | 3 |
| M6 | nfet_01v8 | Vout | net4 | Vss | Vss | 8/0.8 | 1 | 13 |
| M7 | pfet_01v8 | Vout | net3 | Vdd | Vdd | 104 total/0.8 | 14 | 1 |
| MN1 | nfet_01v8 | net4 | net4 | Vss | Vss | 8/0.8 | 1 | 1 |
| MN2 | nfet_01v8 | net7 | net4 | net8 | Vss | 8/0.8 | 1 | 4 |
| MP1 | pfet_01v8 | net7 | net7 | Vdd | Vdd | 3.2/0.8 | 1 | 1 |
| MP2 | pfet_01v8 | net4 | net7 | Vdd | Vdd | 3.2/0.8 | 1 | 1 |
| MS1 | pfet_01v8 | net6 | net6 | Vdd | Vdd | 0.5/8 | 1 | 1 |
| MS2 | nfet_01v8 | net6 | net4 | Vss | Vss | 1.6/0.8 | 1 | 1 |
| MS3 | nfet_01v8 | net7 | net6 | Vss | Vss | 0.5/0.8 | 1 | 1 |
| R5 | res_high_po (r0 r1 b) | net3 | net5 | | Vss | 1/1 | | |
| R9 | res_xhigh_po (r0 r1 sub) | Vss | net8 | | Vss | 0.6/1.45 | | |
| C1 | cap_mim_m3_1 (c0 c1) | c0=net5 (top plate) | c1=Vout (bottom met3) | | | 30×30 | | MF=1 |

## Layout realisation choices (LVS-equivalent; Netgen merges parallel devices with `w add` and ignores nf/mult)
- **M7:** 14 fingers × 7.43 µm = 104.02 µm (+0.02 %). 104/14 is off the 5 nm grid.
- **M5/M6/MN2:** drawn as nf = 3/13/4 fingers of W=8, instead of separate m copies, because the generator stacks `m` copies vertically (M6 would be 119 µm tall). The extracted result is 3/13/4 parallel W=8 L=0.8 devices.
- **R5/R9:** exact W/L. They extract as the generic `res_high_po w=1 l=1` and `res_xhigh_po w=0.6 l=1.45`. These widths are not foundry-characterized (the standard widths are 0.35/0.69/1.41/2.85/5.73).
- **R9 URPM implant:** widened to 1.40 µm with a `MASKHINTS_URPM` property in `r2_R9`, to satisfy rpm.1 (≥1.27 µm). This is the PDK's mask-hints mechanism. The resistor body is unchanged. The PDK's own xhigh_po_0p35/0p69 cells show the same rpm.1 report when isolated.

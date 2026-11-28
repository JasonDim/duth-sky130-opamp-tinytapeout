# Derived material — NOT covered by this repository's Apache-2.0 licence

**What is here.**
- `opamp_for_symbol.spice`, `opamp.spice` and `opamp_testbench.spice` (and their `.log` files) are Xschem netlists generated from the course schematics in `../reference_995c706/`.
- `duth_opamp_core_lvs.spice` is derived from `opamp_for_symbol.spice` by `make_lvs_ref.py`.
- `../../../verification/lvs/tt_um_duth_opamp_ref.spice` is the wrapper LVS reference built from it.

**Terms.**
- These netlists describe the course circuit and follow the terms of the schematics. Redistribution status: **Published with permission** of Pantelis Fraidakis (GitHub `Panteloukos`), author of the course schematics, recorded on 2026-11-28. **Not** relicensed under Apache-2.0.
- `make_lvs_ref.py` and `NETLIST_HASHES.txt` are original work of this project (Apache-2.0).

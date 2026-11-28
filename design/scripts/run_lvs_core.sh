#!/bin/bash
set -euo pipefail
R=$BUILD/magic
REF=$REPO/design/xschem/netlists/duth_opamp_core_lvs.spice
cd $R/lvs
timeout 300 netgen -batch lvs "$R/extract/duth_opamp_core.spice duth_opamp_core" "$REF duth_opamp_core" \
  $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl $R/lvs/duth_opamp_core_lvs.out > $R/lvs/netgen_core.log 2>&1
grep -E 'Circuits match|do not match|Netlists match|Netlist mismatch|Property errors|pins|Final result' $R/lvs/duth_opamp_core_lvs.out | tail -12
# gate: unique match AND no property errors AND no mismatch
O=$R/lvs/duth_opamp_core_lvs.out
if grep -q 'Final result: Circuits match uniquely' $O && ! grep -qiE 'property errors|do not match|mismatch' $O; then echo "LVS_CORE=PASS"; else echo "LVS_CORE=FAIL"; exit 1; fi

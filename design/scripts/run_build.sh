#!/bin/bash
# usage: scripts/run_build.sh [save]   -- regenerates the core; 'save' writes duth_opamp_core.mag (never overwrites)
set -euo pipefail
R=$BUILD/magic
export PDK=sky130A PDK_ROOT=${PDK_ROOT:?set PDK_ROOT (see README)}
cd $R; mkdir -p work
python3 -I scripts/build_core.py > logs/build_core_py.log
rm -f work/*.ext
if [ "${1:-}" = save ]; then export CORE_SAVE=1; fi
timeout 600 magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc scripts/build_core.tcl < /dev/null > logs/build_core.log 2>&1 || { echo "magic failed"; tail -20 logs/build_core.log; exit 1; }
grep -E 'DRC_TOP_TOTAL|SAVED|STOP|rror' logs/build_core.log || true

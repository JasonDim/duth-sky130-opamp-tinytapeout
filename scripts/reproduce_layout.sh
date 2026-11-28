#!/bin/bash
# Reproduce the physical verification of tt_um_duth_opamp rev3 from the editable Magic sources.
# Everything is generated in $BUILD (default: <repo>/build). The production gds/ and lef/ are never written.
#
#   export PDK_ROOT=/path/to/pdks        # contains sky130A/ (see README "Dependencies")
#   scripts/reproduce_layout.sh
#
# Steps: (1) core regenerated from the 17 PDK-generated primitives, Magic drc(full) + extraction (no save);
#        (2) core LVS vs the Xschem-derived reference; (3) wrapper rebuilt from the official tt_analog_1x2 DEF;
#        (4) GDS/LEF export; (5) wrapper extraction + LVS; (6) geometric XOR of the rebuilt GDS vs the production GDS.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd); export REPO
export BUILD=${BUILD:-$REPO/build}
: "${PDK_ROOT:?set PDK_ROOT to the directory that contains sky130A}"
export PDK=sky130A
RC=$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc
SETUP=$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl
for t in magic netgen python3 klayout; do command -v $t >/dev/null || { echo "missing tool: $t"; exit 1; }; done
if [ -e "$BUILD/magic" ]; then echo "STOP: $BUILD/magic exists; remove it or set BUILD to a new directory"; exit 1; fi

mkdir -p "$BUILD"/magic/{work,drc,extract,lvs,logs,pex_shuttlepdk,scripts} "$BUILD"/{def,gds,lef,lvs,pex_shuttlepdk}
cp "$REPO"/design/magic/*.mag "$REPO"/design/magic/pad_coords.env "$BUILD/magic/"
cp "$REPO"/design/scripts/* "$BUILD/magic/scripts/"
cp "$REPO"/design/def/* "$BUILD/def/"
# the wrapper is rebuilt from the DEF; keep the committed one aside for comparison
mv "$BUILD/magic/tt_um_duth_opamp.mag" "$BUILD/tt_um_duth_opamp.committed.mag"
M="magic -dnull -noconsole -rcfile $RC"

echo "== (1) core: regenerate, drc(full), extract"
( cd "$BUILD/magic" && bash scripts/run_build.sh )
echo "== (2) core LVS"
( cd "$BUILD/magic" && bash scripts/run_lvs_core.sh )

echo "== (3) wrapper from tt_analog_1x2.def"
set -a; . "$BUILD/magic/pad_coords.env"; set +a
( cd "$BUILD/magic" && timeout 600 $M scripts/build_wrapper_rev3.tcl < /dev/null > logs/build_wrapper_rev3.log 2>&1 )
grep -E 'DRC|rror' "$BUILD/magic/logs/build_wrapper_rev3.log" | tail -5 || true
echo "== (4) export GDS/LEF to $BUILD/gds, $BUILD/lef"
( cd "$BUILD/magic" && timeout 600 $M scripts/export.tcl < /dev/null > logs/export.log 2>&1 )
grep -E 'DRCFULL_ALLCELLS_TOTAL|EXPORTED' "$BUILD/magic/logs/export.log"

echo "== (5) wrapper extraction + LVS"
( cd "$BUILD/magic" && timeout 600 $M scripts/extract_wrapper.tcl < /dev/null > logs/extract_wrapper.log 2>&1 )
( cd "$BUILD/lvs" && timeout 300 netgen -batch lvs "tt_um_duth_opamp.spice tt_um_duth_opamp" \
    "$REPO/verification/lvs/tt_um_duth_opamp_ref.spice tt_um_duth_opamp" "$SETUP" tt_um_duth_opamp_lvs.out > netgen.log 2>&1 )
grep 'Final result' "$BUILD/lvs/tt_um_duth_opamp_lvs.out"

echo "== (6) XOR rebuilt vs production GDS"
python3 "$REPO/scripts/gds_xor.py" "$BUILD/gds/tt_um_duth_opamp.gds" "$REPO/gds/tt_um_duth_opamp.gds"
echo "== production checksums (must be unchanged)"
( cd "$REPO" && sha256sum -c scripts/production.sha256 )

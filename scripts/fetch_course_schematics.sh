#!/bin/bash
# Fetch the DUTh IC Design Course schematics at the pinned commit into design/xschem/reference_995c706/
# and verify them against MANIFEST.txt (git blob IDs and SHA-256). Use this if the schematics are not
# redistributed in this repository.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd); D="$REPO/design/xschem/reference_995c706"
C=995c706f531da82804771ebe006d9f40808a73f0
mkdir -p "$D"
for f in nmos_characterization.sch nmos_lvt_characterization.sch opamp.sch opamp.sym opamp_for_symbol.sch opamp_for_symbol.sym \
         opamp_testbench.sch pmos_characterization.sch untitled.sch; do
  curl -fsSL "https://raw.githubusercontent.com/Panteloukos/IC_Design_Course_DUTh/$C/parameter_extraction/$f" -o "$D/$f"
done
cd "$D"
if [ -f MANIFEST.txt ]; then
  sed -n '/# sha256/,$p' MANIFEST.txt | grep -v '^#' | sha256sum -c -
else
  echo "MANIFEST.txt not present; recorded SHA-256 values are in documentation/SOURCES.md"
fi

#!/bin/bash
# Local datasheet build, mirroring the 'docs' GitHub workflow (tt-gds-action/docs): tt-support-tools is placed at ./tt
# inside a scratch copy of the repository, then tt_tool.py --check-docs and --create-pdf run from the project root.
# Needs: tt-support-tools checkout (TT_TOOLS), its Python requirements, pandoc and typst 0.13.x on PATH.
#   TT_TOOLS=/path/to/tt-support-tools documentation/scripts/build_datasheet_local.sh
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
: "${TT_TOOLS:?set TT_TOOLS to a tt-support-tools checkout}"
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cp -a "$REPO" "$W/repo"; rm -rf "$W/repo/.git"; cp -a "$TT_TOOLS" "$W/repo/tt"; rm -rf "$W/repo/tt/.git"
cd "$W/repo"; git init -q; git add -A; git -c user.name=build -c user.email=build@localhost commit -qm build
python3 tt/tt_tool.py --check-docs
python3 tt/tt_tool.py --create-pdf
cp datasheet.pdf "$REPO/documentation/datasheet_local_build.pdf"
echo "written: documentation/datasheet_local_build.pdf"

#!/usr/bin/env bash
# Usage: bash source/build.sh <version-name>   e.g. Craps_V2
# Builds the SVG, renders it with Chrome at 2000x1275, runs verify_svg and compare into versions/<name>/.
set -eu
S=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics
V="versions/$1"; mkdir -p "$V"
uv run --no-project --isolated python -I source/make_graphic.py "$V"
bash $S/scripts/render.sh "$V/craps-table.svg" "$V/craps-table.png" 2000 1275
bash $S/scripts/run.sh verify_svg.py "$V/craps-table.svg" --features "$V/features.json" > "$V/verify.json" || true
bash $S/scripts/run.sh compare.py reference/cropped.png "$V/craps-table.png" "$V" --min-ink-iou 0.80 --min-edge-f 0.25 --max-color-diff 0.08 > "$V/compare.json" || true
python3 - "$V" <<'P'
import json,sys
v=sys.argv[1]
for r in json.load(open(v+'/verify.json')): print(r['id'],r['result'],r['actual'])
print(open(v+'/compare.json').read())
P

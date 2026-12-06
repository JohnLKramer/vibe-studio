#!/usr/bin/env bash
# Usage: bash source/check.sh <version-dir>   (run from the delivery folder)
set -u
S=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics/scripts
V=$1
bash $S/render.sh $V/joker.svg $V/joker.png 600 900 transparent >/dev/null
bash $S/run.sh compare.py reference/cropped.png $V/joker.png $V/sheet --min-ink-iou 0.60 --min-edge-f 0.30 --max-color-diff 0.10 | tee $V/compare_whole.json
mkdir -p /tmp/g4band
uv run --no-project --isolated --with pillow==13.0.0 python -I source/crop_band.py reference/cropped.png /tmp/g4band/ref.png
uv run --no-project --isolated --with pillow==13.0.0 python -I source/crop_band.py $V/joker.png /tmp/g4band/ren.png
bash $S/run.sh compare.py /tmp/g4band/ref.png /tmp/g4band/ren.png $V/sheet_band --min-ink-iou 0.60 --min-edge-f 0.40 --max-color-diff 0.10 | tee $V/compare_band.json

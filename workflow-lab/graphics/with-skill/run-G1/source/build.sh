#!/usr/bin/env bash
# Usage: bash source/build.sh <version-folder-name>   e.g. Company_Globe_V1
set -eu
SK=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/versions/$1"; mkdir -p "$V"
( cd "$ROOT" && uv run --no-project --isolated python -I source/make_graphic.py "$V" )
cd "$SK"
bash scripts/run.sh verify_svg.py "$V/company-globe.svg" --features "$V/features.json" > "$V/verify.json" || true
bash scripts/render.sh "$V/company-globe.svg" "$V/company-globe.png" 240 270 transparent
bash scripts/render.sh "$V/company-globe.svg" "$V/company-globe@2x.png" 480 540 transparent
bash scripts/render.sh "$V/company-globe.svg" "$V/company-globe@4x.png" 960 1080 transparent
bash scripts/run.sh compare.py "$ROOT/reference/cropped.png" "$V/company-globe@2x.png" "$V" --min-ink-iou 0.80 --min-edge-f 0.45 --max-color-diff 0.06 > "$V/compare.json" || true
cat "$V/verify.json" "$V/compare.json"

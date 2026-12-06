#!/bin/bash
# Usage: bash source/build.sh <Version name e.g. V1>. Builds, verifies, renders and compares into versions/KingOfHearts_<V>/
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; SK=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics
V="$ROOT/versions/KingOfHearts_$1"; mkdir -p "$V"
cd "$ROOT" && uv run --no-project --isolated python -I source/make_graphic.py "$V" >/dev/null || exit 2
cd "$SK"
bash scripts/run.sh verify_svg.py "$V/king-of-hearts.svg" --features "$V/features.json" > "$V/verify.json"; echo "verify exit $?"
bash scripts/render.sh "$V/king-of-hearts.svg" "$V/king-of-hearts.png" 482 740 transparent >/dev/null
bash scripts/render.sh "$V/king-of-hearts.svg" "$V/king-of-hearts-241.png" 241 370 transparent >/dev/null
bash scripts/run.sh compare.py "$ROOT/reference/cropped.png" "$V/king-of-hearts.png" "$V" --min-ink-iou 0.60 --min-edge-f 0.30 --max-color-diff 0.14 > "$V/compare-whole.json"; echo "whole exit $?"; python3 -c "import json;d=json.load(open('$V/compare-whole.json'));print(d['metrics'],d['failed'])"
mkdir -p "$V/idx" "$V/head"
bash scripts/run.sh compare.py "$ROOT/reference/cropped.png" "$V/king-of-hearts.png" "$V/idx" --region 13 26 60 145 --min-ink-iou 0.70 --min-edge-f 0.45 --max-color-diff 0.12 > "$V/compare-idx.json"; python3 -c "import json;d=json.load(open('$V/compare-idx.json'));print('idx',d['metrics'],d['failed'])"
bash scripts/run.sh compare.py "$ROOT/reference/cropped.png" "$V/king-of-hearts.png" "$V/head" --region 163 61 200 170 --min-ink-iou 0.45 --min-edge-f 0.20 --max-color-diff 0.15 > "$V/compare-head.json"; python3 -c "import json;d=json.load(open('$V/compare-head.json'));print('head',d['metrics'],d['failed'])"

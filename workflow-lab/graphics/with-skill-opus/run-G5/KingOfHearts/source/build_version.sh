#!/usr/bin/env bash
# Usage: bash source/build_version.sh <version-folder-name>
# Builds one version: generator -> SVG, Chrome render at 654x1000 and 327x500, every check.
# Run from the delivery folder. Output of every check goes to <version>/checks.txt.
set -u
S=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics/scripts
V="versions/$1"
[ -e "$V" ] && { echo "ERROR: $V exists; never overwrite a version" >&2; exit 2; }
uv run --quiet --no-project --isolated python -I source/make_graphic.py "$V" || exit 2
cp reference/features.json "$V/"
bash $S/render.sh "$V/king-of-hearts.svg" "$V/king-of-hearts.png" 654 1000 >/dev/null || exit 2
bash $S/render.sh "$V/king-of-hearts.svg" "$V/king-of-hearts@327.png" 327 500 >/dev/null || exit 2
{
echo "== verify_svg"; bash $S/run.sh verify_svg.py "$V/king-of-hearts.svg" --features reference/features.json; echo "exit $?"
echo "== whole"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts.png" "$V" --min-ink-iou 0.55 --min-edge-f 0.30 --max-color-diff 0.12; echo "exit $?"
echo "== whole@327"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts@327.png" "$V/sheet327" --min-ink-iou 0.55 --min-edge-f 0.30 --max-color-diff 0.12; echo "exit $?"
echo "== R1 index"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts.png" "$V/R1" --region 10 35 85 200 --min-ink-iou 0.75 --min-edge-f 0.50 --max-color-diff 0.10; echo "exit $?"
echo "== R2 big heart"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts.png" "$V/R2" --region 100 115 135 150 --min-ink-iou 0.85 --min-edge-f 0.50 --max-color-diff 0.10; echo "exit $?"
echo "== R4 head"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts.png" "$V/R4" --region 190 82 270 220 --min-ink-iou 0.40 --min-edge-f 0.25 --max-color-diff 0.15; echo "exit $?"
echo "== R5 figure"; bash $S/run.sh compare.py reference/cropped.png "$V/king-of-hearts.png" "$V/R5" --region 103 83 451 831 --min-ink-iou 0.45 --min-edge-f 0.25 --max-color-diff 0.15; echo "exit $?"
} > "$V/checks.txt" 2>&1
grep -E '^==|"ink_iou"|"edge_f"|"color_diff"|"failed"|^exit|FAIL' "$V/checks.txt" | grep -v -- '--' | tr -d ' '

#!/usr/bin/env bash
# Usage: bash source/check.sh <version_dir>
# Builds the SVG into the version folder, renders it, verifies structure and feature counts,
# and compares the whole card and every region in SPEC.md against reference/cropped.png.
# Thresholds here are copied from SPEC.md; change them there first.
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
S="$HERE/../../../../skills/producing-flat-graphics/scripts"
V="$1"
mkdir -p "$V"
uv run --no-project --isolated python -I "$HERE/source/make_graphic.py" "$V" || exit 2
bash "$S/run.sh" verify_svg.py "$V/king-of-hearts.svg" --features "$V/features.json" > "$V/verify.json"; echo "verify exit=$?"
bash "$S/render.sh" "$V/king-of-hearts.svg" "$V/king-of-hearts.png" 964 1475 transparent >/dev/null || exit 2
echo "--- whole"
bash "$S/run.sh" compare.py "$HERE/reference/cropped.png" "$V/king-of-hearts.png" "$V" \
  --min-ink-iou 0.50 --min-edge-f 0.40 --max-color-diff 0.14 | tr -d '\n '; echo " exit=${PIPESTATUS[0]}"
while read -r name x y w h iou ef cd; do
  echo "--- $name"
  bash "$S/run.sh" compare.py "$HERE/reference/cropped.png" "$V/king-of-hearts.png" "$V/region_$name" \
    --region "$x" "$y" "$w" "$h" --min-ink-iou "$iou" --min-edge-f "$ef" --max-color-diff "$cd" | tr -d '\n '; echo " exit=${PIPESTATUS[0]}"
done <<'EOF'
index 20 50 140 300 0.60 0.45 0.12
heart 160 160 190 230 0.75 0.50 0.12
crown 270 105 440 125 0.55 0.40 0.14
face 340 190 350 290 0.35 0.30 0.16
EOF

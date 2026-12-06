#!/usr/bin/env bash
# Usage: bash scripts/render.sh <in.svg> <out.png> <width> <height> [transparent]
# Renders an SVG to a PNG of exactly width x height with headless Chrome, the one
# renderer this skill trusts. ImageMagick, Quick Look and rsvg draw some SVG
# differently; a render from them is not evidence.
# The SVG is wrapped in a page that sizes it to the window, so the PNG matches
# the size you ask for whatever the SVG's own width and height say.
# Add "transparent" to keep the alpha channel (default is a white page).
# Exits non-zero if Chrome or the SVG is missing or no PNG was written.
set -eu
if [ "$#" -lt 4 ]; then echo "usage: bash scripts/render.sh <in.svg> <out.png> <width> <height> [transparent]" >&2; exit 2; fi
IN="$1"; OUT="$2"; W="$3"; H="$4"; MODE="${5:-}"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
case "$W$H" in *[!0-9]*) echo "ERROR: width and height must be whole pixels" >&2; exit 2;; esac
[ -f "$CHROME" ] || { echo "ERROR: Chrome not found at $CHROME. Install it or set CHROME." >&2; exit 1; }
[ -f "$IN" ] || { echo "ERROR: svg not found: $IN" >&2; exit 1; }
IN_ABS="$(cd "$(dirname "$IN")" && pwd)/$(basename "$IN")"
OUT_ABS="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/flat-render.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
BG="#ffffff"; BGARG=""
if [ "$MODE" = "transparent" ]; then BG="transparent"; BGARG="--default-background-color=00000000"; fi
cat > "$TMP/page.html" <<HTML
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:$BG}img{display:block;width:${W}px;height:${H}px}</style><img src="file://$IN_ABS">
HTML
rm -f "$OUT_ABS"
"$CHROME" --headless=new --disable-gpu --no-first-run --no-default-browser-check \
  --user-data-dir="$TMP/profile" --hide-scrollbars --force-device-scale-factor=1 $BGARG \
  --window-size="$W,$H" --virtual-time-budget=3000 --screenshot="$OUT_ABS" "file://$TMP/page.html" >/dev/null 2>&1
[ -s "$OUT_ABS" ] || { echo "ERROR: Chrome did not write $OUT_ABS" >&2; exit 1; }
echo "$OUT_ABS"

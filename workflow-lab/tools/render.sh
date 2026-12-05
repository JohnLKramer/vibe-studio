#!/bin/bash
# Usage: bash render.sh <in.svg> <out.png> <width> <height>
# Renders an SVG to PNG with headless Chrome so you can view it with the Read tool.
set -euo pipefail
in="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --hide-scrollbars \
  --window-size="$3,$4" --screenshot="$out" "file://$in" >/dev/null 2>&1
test -s "$out" || { echo "render failed" >&2; exit 1; }
echo "$out"

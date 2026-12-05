#!/bin/bash
# Usage: bash crop.sh <in.svg> <out.png> <x> <y> <w> <h>
# Renders the region (x, y, w, h) of an SVG's user space, scaled up to fill 1024x1024,
# so you can inspect one part of a drawing at high zoom with the Read tool.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
tmp="$(mktemp -d)"
python3 -I - "$1" "$tmp/crop.svg" "$3" "$4" "$5" "$6" <<'PY'
import re, sys
src, dst, x, y, w, h = sys.argv[1:7]
s = open(src).read()
m = re.search(r'<svg\b[^>]*>', s)
if not m or 'viewBox="' not in m.group(0):
    sys.exit("no viewBox on the root svg element")
tag = m.group(0)
tag = re.sub(r'\s(width|height|viewBox)="[^"]*"', '', tag)
tag = tag[:-1] + f' viewBox="{x} {y} {w} {h}" width="1024" height="1024">'
open(dst, "w").write(s[:m.start()] + tag + s[m.end():])
PY
bash "$here/render.sh" "$tmp/crop.svg" "$2" 1024 1024

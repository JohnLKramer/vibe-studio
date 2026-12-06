#!/usr/bin/env bash
# usage: bash source/build.sh <version_dir> [--seed]   (run from the delivery folder)
set -eu
S=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics
V="$1"; shift
uv run --no-project --isolated python -I source/make_graphic.py "$V" "$@"
for sz in "300 458" "600 916" "1200 1832"; do set -- $sz; bash $S/scripts/render.sh "$V/joker.svg" "$V/joker_$1.png" $1 $2 transparent >/dev/null; done
cp "$V/joker_600.png" "$V/joker.png"

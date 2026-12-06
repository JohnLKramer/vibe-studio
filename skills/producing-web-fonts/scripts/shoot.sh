#!/usr/bin/env bash
# Usage: bash scripts/shoot.sh <page.html> <out.png> <width> <height>
# Renders a page (such as a specimen from make_specimen.py) to a PNG with headless Chrome.
# Chrome comes from CHROME if set, else the standard macOS install path.
# Each run uses a fresh throwaway Chrome profile, removed afterwards.
# Exits non-zero if Chrome is missing, the page is missing, or no PNG was written.
set -eu

if [ "$#" -ne 4 ]; then
  echo "usage: bash scripts/shoot.sh <page.html> <out.png> <width> <height>" >&2
  exit 2
fi
PAGE="$1"
OUT="$2"
WIDTH="$3"
HEIGHT="$4"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
# Page time Chrome lets pass before the screenshot, so web fonts finish loading.
VIRTUAL_TIME_MS=5000

if [ ! -f "$CHROME" ]; then
  echo "ERROR: Chrome not found at $CHROME. Install Google Chrome or set CHROME to its binary." >&2
  exit 1
fi
if [ ! -f "$PAGE" ]; then
  echo "ERROR: page not found: $PAGE" >&2
  exit 1
fi
case "$WIDTH$HEIGHT" in
  *[!0-9]*)
    echo "ERROR: width and height must be whole numbers of pixels, got $WIDTH and $HEIGHT" >&2
    exit 2
    ;;
esac

PAGE_URL="file://$(cd "$(dirname "$PAGE")" && pwd)/$(basename "$PAGE")"
OUT_DIR="$(cd "$(dirname "$OUT")" && pwd)"
OUT_PATH="$OUT_DIR/$(basename "$OUT")"
# A template path works with both BSD (macOS) and GNU mktemp; -t does not.
PROFILE="$(mktemp -d "${TMPDIR:-/tmp}/chrome-profile.XXXXXX")"
trap 'rm -rf "$PROFILE"' EXIT

# Remove an old PNG first, so a stale file cannot pass the check below.
rm -f "$OUT_PATH"
"$CHROME" --headless=new --disable-gpu --no-first-run --no-default-browser-check \
  --user-data-dir="$PROFILE" --hide-scrollbars --force-device-scale-factor=1 \
  --window-size="$WIDTH,$HEIGHT" --virtual-time-budget="$VIRTUAL_TIME_MS" \
  --screenshot="$OUT_PATH" "$PAGE_URL"

if [ ! -s "$OUT_PATH" ]; then
  echo "ERROR: Chrome did not write $OUT_PATH" >&2
  exit 1
fi
echo "$OUT_PATH"

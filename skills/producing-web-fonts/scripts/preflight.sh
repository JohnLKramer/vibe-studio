#!/usr/bin/env bash
# Verifies the tools the web font workflow needs and prints each one with its version.
# Exits non-zero with install steps if uv or Google Chrome is missing, or if the
# Python font libraries cannot be loaded through uv. hb-view is optional: its
# version is printed when it is installed, but no script uses it yet.
set -u
MISSING=0

if command -v uv >/dev/null 2>&1; then
  echo "uv: $(command -v uv) ($(uv --version))"
else
  MISSING=1
  cat >&2 <<'MSG'
uv is not installed. Every script in this skill runs through it.
Ask the user to install it, then re-run this script:
  macOS:   brew install uv
  Linux:   curl -LsSf https://astral.sh/uv/install.sh | sh
  Windows: winget install astral-sh.uv
MSG
fi

MAC_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME_SET="${CHROME:-}"
CHROME="${CHROME:-}"
if [ -z "$CHROME" ]; then
  for candidate in google-chrome google-chrome-stable chromium chromium-browser; do
    if command -v "$candidate" >/dev/null 2>&1; then
      CHROME="$(command -v "$candidate")"
      break
    fi
  done
fi
if [ -z "$CHROME" ] && [ -x "$MAC_CHROME" ]; then
  CHROME="$MAC_CHROME"
fi
if [ -n "$CHROME" ] && [ -x "$CHROME" ]; then
  echo "chrome: $CHROME ($("$CHROME" --version 2>/dev/null | head -1))"
  # verify_browser.py and shoot.sh look only at CHROME and the macOS path, not PATH.
  if [ -z "$CHROME_SET" ] && [ "$CHROME" != "$MAC_CHROME" ]; then
    echo "chrome: not at the macOS default path, so set CHROME before running the browser scripts:"
    echo "  export CHROME=\"$CHROME\""
  fi
else
  MISSING=1
  cat >&2 <<'MSG'
Google Chrome is not installed (or CHROME does not point to an executable).
It is needed for the browser checks and shaped specimens.
Ask the user to install it, then re-run this script:
  macOS:   brew install --cask google-chrome   (or download from https://www.google.com/chrome/)
  Linux:   install the google-chrome-stable package from https://www.google.com/chrome/
If Chrome is installed somewhere unusual, set CHROME=/path/to/chrome.
MSG
fi

if command -v hb-view >/dev/null 2>&1; then
  echo "hb-view: $(command -v hb-view) ($(hb-view --version | head -1))"
else
  echo "hb-view: not found (optional)"
fi

if command -v uv >/dev/null 2>&1; then
  if LIBS="$(uv run --quiet --no-project --isolated \
      --with fonttools==4.69.1 --with brotli==1.2.1 --with opentype-sanitizer==9.2.0 --with pillow==13.0.0 --with numpy==2.5.5 \
      python -I -c '
import importlib.metadata as m
from PIL import features
for pkg in ("fonttools", "brotli", "opentype-sanitizer", "pillow", "numpy"):
    print(f"{pkg}: {m.version(pkg)}")
if not features.check("freetype2"):
    raise SystemExit("ERROR: pillow was built without FreeType; glyph rendering needs it.")
' 2>&1)"; then
    printf '%s\n' "$LIBS"
  else
    MISSING=1
    printf '%s\n' "$LIBS" >&2
    cat >&2 <<'MSG'
The Python font libraries could not be loaded through uv.
uv fetches them on demand, so check the network connection and re-run this script.
MSG
  fi
fi

if [ "$MISSING" -ne 0 ]; then
  cat >&2 <<'MSG'
Note: do not install the Homebrew package named ots; it is an unrelated tool.
The OpenType Sanitizer this skill uses is the PyPI package opentype-sanitizer,
which uv loads automatically.
MSG
  exit 1
fi
echo "preflight: all tools present"

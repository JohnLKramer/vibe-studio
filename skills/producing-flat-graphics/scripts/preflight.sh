#!/usr/bin/env bash
# Verifies the tools the flat graphics workflow needs and prints each one with its version.
# Exits non-zero with install steps if uv or Google Chrome is missing, or if the
# Python libraries cannot be loaded through uv.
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
CHROME="${CHROME:-}"
if [ -z "$CHROME" ]; then
  for candidate in google-chrome google-chrome-stable chromium chromium-browser; do
    if command -v "$candidate" >/dev/null 2>&1; then CHROME="$(command -v "$candidate")"; break; fi
  done
fi
if [ -z "$CHROME" ] && [ -x "$MAC_CHROME" ]; then CHROME="$MAC_CHROME"; fi
if [ -n "$CHROME" ] && [ -x "$CHROME" ]; then
  echo "chrome: $CHROME ($("$CHROME" --version 2>/dev/null | head -1))"
  if [ "$CHROME" != "$MAC_CHROME" ]; then
    echo "chrome: not at the macOS default path, so set CHROME before running render.sh:"
    echo "  export CHROME=\"$CHROME\""
  fi
else
  MISSING=1
  cat >&2 <<'MSG'
Google Chrome is not installed (or CHROME does not point to an executable).
It is the one renderer this skill trusts. Ask the user to install it, then re-run this script.
MSG
fi

if command -v uv >/dev/null 2>&1; then
  if LIBS="$(uv run --quiet --no-project --isolated --with fonttools==4.69.1 --with pillow==13.0.0 --with numpy==2.5.5 \
      python -I -c '
import importlib.metadata as m
for pkg in ("fonttools", "pillow", "numpy"):
    print(f"{pkg}: {m.version(pkg)}")
' 2>&1)"; then
    printf '%s\n' "$LIBS"
  else
    MISSING=1
    printf '%s\n' "$LIBS" >&2
    echo "The Python libraries could not be loaded through uv. Check the network and re-run." >&2
  fi
fi

if [ "$MISSING" -ne 0 ]; then exit 1; fi
echo "preflight: all tools present"

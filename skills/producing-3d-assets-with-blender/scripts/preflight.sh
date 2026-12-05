#!/usr/bin/env bash
# Verifies the tools the 3D asset workflow needs.
# Prints BLENDER=<path> on success. Exits non-zero with install steps if Blender is missing.
set -u
BLENDER="${BLENDER:-}"
if [ -z "$BLENDER" ]; then
  if command -v blender >/dev/null 2>&1; then
    BLENDER="$(command -v blender)"
  elif [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
    BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
  fi
fi

if [ -z "$BLENDER" ]; then
  cat >&2 <<'MSG'
Blender is not installed. This workflow cannot run without it.
Ask the user to install it, then re-run this script:
  macOS:   brew install --cask blender   (or download from https://www.blender.org/download/)
  Linux:   sudo snap install blender --classic
  Windows: winget install BlenderFoundation.Blender
If Blender is installed somewhere unusual, set BLENDER=/path/to/blender.
MSG
  exit 1
fi

if [ ! -x "$BLENDER" ]; then
  echo "ERROR: BLENDER=$BLENDER is not an executable file." >&2
  exit 1
fi

VER="$("$BLENDER" --version 2>/dev/null | head -1)"
echo "blender: $BLENDER ($VER)"
MAJOR="$(echo "$VER" | sed -E 's/^Blender ([0-9]+)\..*/\1/')"
if [ "${MAJOR:-0}" -lt 4 ]; then
  echo "ERROR: Blender 4.2 or newer is required (the scripts use the 4.2+ API)." >&2
  exit 1
fi

if command -v node >/dev/null 2>&1; then
  echo "node: $(node -v)"
else
  echo "WARNING: node not found. The browser viewer and GLB validation need Node 20+." >&2
fi
echo "BLENDER=$BLENDER"

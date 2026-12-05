#!/usr/bin/env bash
# Usage: bash blender_run.sh <script.py> [script args...]
# Runs a bpy script headless from factory settings.
# A Python exception in the script makes this exit non-zero (plain `blender -b` exits 0).
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)"
PREFLIGHT="$(bash "$DIR/preflight.sh")"
BLENDER="$(printf '%s\n' "$PREFLIGHT" | sed -n 's/^BLENDER=//p')"
SCRIPT="$1"
shift
exec "$BLENDER" -b --factory-startup --python-exit-code 1 --python "$SCRIPT" -- "$@"

#!/usr/bin/env bash
# Usage: bash scripts/run.sh <script.py> [script args...]
# Runs one of this skill's scripts in an isolated uv environment.
# Never run them with bare python3: the system Python has none of these libraries.
# Exit 2 means the script could not run. Exit 1 means a check failed.
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)"
if [ "$#" -lt 1 ]; then echo "usage: bash scripts/run.sh <script.py> [args...]" >&2; exit 2; fi
SCRIPT="$1"; shift
if ! command -v uv >/dev/null 2>&1; then echo "ERROR: uv is not installed. Run bash scripts/preflight.sh." >&2; exit 2; fi
if [ ! -f "$DIR/$SCRIPT" ]; then echo "ERROR: no script named $SCRIPT in $DIR." >&2; exit 2; fi
# Pinned to the versions the tests used. Change here and in preflight.sh together.
exec uv run --no-project --isolated --with fonttools==4.69.1 --with pillow==13.0.0 --with numpy==2.5.5 \
  python -I "$DIR/$SCRIPT" "$@"

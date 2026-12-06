#!/usr/bin/env bash
# Usage: bash scripts/run.sh <script.py> [script args...]
# Runs one of this skill's scripts in an isolated uv environment with the font libraries.
# Never run the scripts with bare python3: the system Python has none of these libraries.
set -eu
# Exit 2 here means the script could not run, as for the scripts themselves.
# Exit 1 is kept for a check that failed.
DIR="$(cd "$(dirname "$0")" && pwd)"

if [ "$#" -lt 1 ]; then
  echo "usage: bash scripts/run.sh <script.py> [args...]" >&2
  exit 2
fi
SCRIPT="$1"
shift

if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: uv is not installed. Run bash scripts/preflight.sh for install steps." >&2
  exit 2
fi
if [ ! -f "$DIR/$SCRIPT" ]; then
  echo "ERROR: no script named $SCRIPT in $DIR." >&2
  exit 2
fi

# The versions are pinned to the ones the skill's tests and runs used. Change them
# here and in preflight.sh together, then re-run both test folders.
exec uv run --no-project --isolated \
  --with fonttools==4.69.1 --with brotli==1.2.1 --with opentype-sanitizer==9.2.0 --with pillow==13.0.0 --with numpy==2.5.5 \
  python -I "$DIR/$SCRIPT" "$@"

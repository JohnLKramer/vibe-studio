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

# The versions are pinned in pins.sh, shared with preflight.sh.
. "$DIR/pins.sh"
exec uv run --no-project --isolated \
  "${PIN_ARGS[@]}" \
  python -I "$DIR/$SCRIPT" "$@"

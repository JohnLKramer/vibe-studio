#!/usr/bin/env bash
# Usage: bash tools/py.sh <script.py> [args] -- run a helper in an isolated uv environment with pillow and numpy.
set -eu
exec uv run --quiet --no-project --isolated --with pillow==13.0.0 --with numpy==2.5.5 python -I "$@"

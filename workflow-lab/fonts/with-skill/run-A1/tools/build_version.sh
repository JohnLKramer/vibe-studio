#!/usr/bin/env bash
# Usage: bash tools/build_version.sh <version name, e.g. PlinthLabel_V1>
# Generates the JSON source, compiles it into versions/<name>/ (refusing to overwrite),
# snapshots the generator, copies the fonts to the delivery root, and runs every check,
# saving each check's JSON output in the version folder.
set -u
SKILL=/tmp/skill-g1/producing-web-fonts
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$1"
OUT="$ROOT/versions/$V"
if [ -e "$OUT/PlinthLabel-Bold.ttf" ]; then echo "ERROR: $OUT already holds a build; version folders are never overwritten" >&2; exit 2; fi
cd "$ROOT"
set -e
uv run --no-project --isolated python -I source/make_font.py >/dev/null
mkdir -p "$OUT/source"
cp source/make_font.py "$OUT/source/"
cp source/build/PlinthLabel-Bold.json "$OUT/source/"
bash "$SKILL/scripts/run.sh" compile_font.py source/build/PlinthLabel-Bold.json "$OUT"
cp "$OUT/PlinthLabel-Bold.ttf" "$OUT/PlinthLabel-Bold.woff2" "$ROOT/"
cp fonts.css "$OUT/"
set +e
status=0
run() { local name="$1"; shift; bash "$SKILL/scripts/run.sh" "$@" > "$OUT/check-$name.json"; local rc=$?; echo "$name exit $rc"; [ $rc -ne 0 ] && status=1; }
run structure verify_structure.py "$OUT/PlinthLabel-Bold.ttf" "$OUT/PlinthLabel-Bold.woff2"
run contents verify_contents.py "$OUT/PlinthLabel-Bold.ttf" checks/requirements.json
run metadata verify_metadata.py "$OUT/PlinthLabel-Bold.ttf" checks/metadata.json
run browser verify_browser.py "$ROOT/PlinthLabel-Bold.woff2" "Plinth Label" "PLINTH LABEL 0123456789" --css fonts.css
uv run --no-project --isolated --with fonttools python -I tools/self_intersect.py "$OUT/PlinthLabel-Bold.ttf" > "$OUT/check-self-intersect.txt"; echo "self-intersect exit $?"
(cd "$OUT" && shasum -a 256 PlinthLabel-Bold.ttf PlinthLabel-Bold.woff2 > SHA256SUMS)
cat "$OUT/SHA256SUMS"
exit $status

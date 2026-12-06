#!/usr/bin/env bash
# usage: bash source/measure.sh <version_dir>  -> prints one line of metrics per region, writes sheets
S=/Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics
V="$1"
run() { name="$1"; shift; out=$(bash $S/scripts/run.sh compare.py reference/cropped.png $V/joker_600.png $V/sheet_$name "$@" 2>&1); echo "$name: $(echo "$out" | tr -d '\n ' | sed 's/"thresholds.*"failed"/ failed/;s/"sheet.*//')"; }
run card --min-ink-iou 0.55 --min-edge-f 0.30 --max-color-diff 0.08
run lettering --region 70 95 400 160 --min-ink-iou 0.60 --min-edge-f 0.40 --max-color-diff 0.12
run monogram --region 5 25 80 165 --min-ink-iou 0.50 --min-edge-f 0.35 --max-color-diff 0.12
run king --region 60 225 400 520 --min-ink-iou 0.40 --min-edge-f 0.25 --max-color-diff 0.12
cp $V/sheet_card/sheet.png $V/sheet.png

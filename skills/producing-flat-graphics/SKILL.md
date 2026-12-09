---
name: producing-flat-graphics
description: Use when asked to draw, recreate, redraw or vectorize a specific existing image as a flat graphic - a logo, lettering, a card, a table or board layout, a badge or illustration shown in a screenshot or photo - as SVG for a website, or when "pick one item from this photo and draw it" or "make it look like this image" is mentioned.
---

# Producing Flat Graphics

## Overview

A generator script draws every shape from shared parameters and writes an SVG. `render.sh` turns it into a PNG with Chrome, and `compare.py` measures that PNG against the reference.

**Core principle:** the editable generator in `source/` is the source of truth. The SVG and PNG are deliverables you verify. A graphic is done when it parses, holds no live text, renders in Chrome, matches the reference by a number you set in the spec, has the same count of every countable feature, and the user has approved the look.

The user decides what counts as close, how to treat faces and engraving, and the provenance. You decide tooling, file structure and numeric tuning.

This skill is for drawing a **specific image**. For a graphic invented from a prompt, use designing-visuals-with-agents. For a typeface, use producing-web-fonts.

**REQUIRED BACKGROUND:** superpowers:brainstorming for the interview. Where this skill and it disagree, this skill wins.

## Start

Run `bash scripts/preflight.sh`. If it exits non-zero, show the user its install instructions and stop. Keep its output: the versions go into `VERIFICATION.md`.

Run every script through `bash scripts/run.sh <script.py> ...`, except `render.sh`, which you run directly. Run the generator with `uv run --no-project --isolated python -I source/make_graphic.py > /tmp/flat-gen.log 2>&1; echo "exit=$?"; tail -n 20 /tmp/flat-gen.log`, adding `--with <package>` for each package it imports outside the standard library, and list them in the README rebuild step. Never call the system Python for these scripts.

Paths in `scripts/`, `reference/` and `examples/` are relative to this skill's folder. Everything else is relative to the delivery folder, whose layout and templates are in `reference/spec-and-delivery.md`. **Make the delivery folder before writing any code, and keep the generator and every script you write inside it.** A generator in `/tmp` is a lost source.

## Phases

| # | Phase | Do | Done when |
|---|---|---|---|
| 1 | Brief and provenance | Copy the reference into `reference/`. Interview for what the image does not answer: where it is used, sizes, whether the background is transparent, how close is close. Ask the provenance question and the hard-region question (below). If the reference holds several candidates, pick the subject as in `reference/hard-regions.md`. | `PROVENANCE.md` exists with the mode, and the subject is named. |
| 2 | Spec | Write `SPEC.md`: regions, every piece of text, every countable feature with its count read from the reference, hard-region decisions, colors sampled from pixels, and compare thresholds. | `SPEC.md` is shown to the user. |
| 3 | Seed region | Draw the one region most likely to go wrong, with its own text. Render, compare, show. | The user approves the seed in a message. Your review does not count. |
| 4 | Draw | Extend the generator to every region. After each edit render, compare, and read the sheet. | You have looked at the final render and sheet after your last edit. |
| 5 | Verify | Run the checks and the Presentation step. Fill in `VERIFICATION.md`, including its defect list. | Every row in `SPEC.md` has a recorded result, and every row of the defect list has a disposition. |
| 6 | Deliver and freeze | Save the build in `versions/<Name>_V<n>/`. Write `README.md`. | Every deliverable exists. |

Do not start a phase until the previous phase's exit is met. When a Phase 5 check fails, change the generator, save the repair as a new version folder (the failed one stays), and go back to Phase 4. Each region gets at most 3 repair rounds. A region still below its threshold after round 3 goes to Phase 6 with the status in `reference/verification.md`.

## Defect list and status

Read the "Defect list and status" section of `reference/verification.md` when you start Phase 5. It holds the disposition table and the `TARGET NOT REACHED` rule.

## Drawing rules

- **Draw it; never trace it.** Do not run an auto-tracer (potrace, vtracer, `magick -trace`), do not embed the reference or any raster, and do not copy path data from another SVG. Read the reference by looking at crops and by sampling pixel colors and positions, then write the shapes.
- **All text is outlines.** The graphic holds no `<text>` and names no `font-family`. Draw the letters from the generator, or outline a font file with `bash scripts/run.sh outline_text.py` only when the provenance gate allows that font. A reference whose letters are a recognizable face is recorded in `PROVENANCE.md` as Reference-matched; do not open that face's file.
- **Count what can be counted.** Dice pips, stars, feathers, rivets, card pips, windows: read the count from the reference and write it in `SPEC.md`. Tag each drawn instance `data-feature="<name>"` and `verify_svg.py --features` compares the counts.
- **Draw the hard region first.** The region where you would be tempted to simplify (a face, engraving, a damask pattern, hand lettering) is the seed. If it cannot reach the target, you learn that before the easy regions are done.
- **Count basis.** `SPEC.md` marks each count `Counted on <crop file>` or `Estimated`. A count marked Estimated is reported as estimated, and its `--features` row is not evidence that the drawing matches the reference.
- **Regions.** A region with its own threshold in `SPEC.md` is measured with `compare.py --region X Y W H`, not with a script of your own.
- **One renderer.** Chrome through `render.sh` is the only render that counts. If ImageMagick, Quick Look or rsvg draw the file differently, note that in `VERIFICATION.md` and keep going; do not edit the SVG to please them.

## Checks

```
bash scripts/run.sh verify_svg.py <name.svg> --features <features.json> > /tmp/flat-verify.json; echo "exit=$?"; jq -c '.[] | {id,result,expected,actual}' /tmp/flat-verify.json
bash scripts/render.sh <name.svg> <name.png> <width> <height> [transparent]
bash scripts/run.sh compare.py <reference-cropped.png> <name.png> <specimens/> --min-ink-iou X --min-edge-f X --max-color-diff X > /tmp/flat-compare.json; echo "exit=$?"; jq -c '{metrics,failed,sheet}' /tmp/flat-compare.json
```

Each script prints JSON (the commands above save it under `/tmp` and print one line per row). Exit 0 means no check failed, 1 means one failed, 2 means the script could not run: fix the cause and run it again. Exit 2 is never a pass. Crop the reference to the subject (one card from a photo) before comparing. Set the thresholds in `SPEC.md` in Phase 2, before drawing, never after you see the numbers. The metrics and what they miss are in `reference/verification.md`.

Write every result into `VERIFICATION.md` with the input, the expected result, the actual result copied from the output, and PASS or FAIL. After any edit to the generator, run every check again and re-render every sheet you cite.

## Presentation step

Read the "Presentation step" section of `reference/verification.md` when you start Phase 5.

## When the user cannot be reached

Read the "When the user cannot be reached" section of `reference/provenance.md` when you cannot get a user message for the Phase 1 questions or the Phase 3 approval.

## Deliverables (all required)

1. `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`, `README.md`
2. `source/make_graphic.py` and everything it needs to run
3. `reference/`, the inputs, and the cropped reference used for comparison
4. `versions/`, every revision including failed ones, each with its SVG, PNG and sheet
5. The final `<name>.svg` and a `<name>.png` at each stated size
6. `specimens/`, the comparison sheets

## Common mistakes, rationalizations and red flags

Read `reference/pitfalls.md` when you start Phase 4 and again before Phase 6.

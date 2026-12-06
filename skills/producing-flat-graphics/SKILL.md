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

Run every script through `bash scripts/run.sh <script.py> ...`, except `render.sh`, which you run directly. Run the generator with `uv run --no-project --isolated python -I source/make_graphic.py`, adding `--with <package>` for each package it imports outside the standard library, and list them in the README rebuild step. Never call the system Python for these scripts.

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

Do not start a phase until the previous phase's exit is met. When a Phase 5 check fails, change the generator, save the repair as a new version folder (the failed one stays), and go back to Phase 4. Each region gets at most 3 repair rounds. A region still below its threshold after round 3 goes to Phase 6 with the status below.

## Defect list and status

Phase 5 produces a defect list in `VERIFICATION.md`, one row per defect seen on the sheet, in your own reading, or reported by the critic. Every row has exactly one disposition:

| Disposition | Requires |
|---|---|
| Fixed in V<n> | the version folder where the sheet no longer shows it |
| Allowed by SPEC row <n> | a hard-region decision (Stylized or Leave out) that covers it |
| Rejected: <evidence> | the reference crop that shows the defect is not real |
| Unfixed at repair limit | the region, the metric, the number and the threshold |

A critic's finding is a row like any other: test it against the reference, then give it a disposition. A defect with no disposition blocks Phase 6. If any row is Unfixed at repair limit, the first line of `README.md` and of your final report reads `TARGET NOT REACHED: <region> <metric> <actual> vs <threshold>` for each one, above any `DRAFT` line.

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
bash scripts/run.sh verify_svg.py <name.svg> --features <features.json>
bash scripts/render.sh <name.svg> <name.png> <width> <height> [transparent]
bash scripts/run.sh compare.py <reference-cropped.png> <name.png> <specimens/> --min-ink-iou X --min-edge-f X --max-color-diff X
```

Each script prints JSON. Exit 0 means no check failed, 1 means one failed, 2 means the script could not run: fix the cause and run it again. Exit 2 is never a pass. Crop the reference to the subject (one card from a photo) before comparing. Set the thresholds in `SPEC.md` in Phase 2, before drawing, never after you see the numbers. The metrics and what they miss are in `reference/verification.md`.

Write every result into `VERIFICATION.md` with the input, the expected result, the actual result copied from the output, and PASS or FAIL. After any edit to the generator, run every check again and re-render every sheet you cite.

## Presentation step

1. Render the final PNG at each size the spec names and build `specimens/sheet.png` with `compare.py`.
2. Read the sheet for stated properties: missing regions, wrong counts, text that is not the right words, defects at the edges, shapes clipped by the frame.
3. When a subagent tool exists, dispatch one fresh critic. Give it the reference and the render only: not the generator, the spec or the history. Ask for a summary under 150 words of what differs. Record it in `VERIFICATION.md` with what changed because of it. Its findings are advice, never approval.
4. Show the reference and the render side by side to the user and ask for approval. The look is approved only when the user says so in a message.

## When the user cannot be reached

Neither your review nor the critic's is approval. Choose defaults, mark each one Default in `SPEC.md`, record the Phase 3 approval as `not approved (DRAFT)` in `VERIFICATION.md`, and continue through Phase 6 as a **draft**. When the mode is Reference-matched, copy the provenance statement into `README.md` under the status line, since no one heard it. The first line of `README.md` and the first line of your final report both read `DRAFT: look not approved by the user`. The hard-region decision defaults to stylized (`reference/hard-regions.md`). In `PROVENANCE.md` record the mode the brief describes, marked "Default: the user could not be reached", and under its status line say the files are not cleared for publishing until the user confirms the source. Never write "approved" for something the user has not approved.

## Deliverables (all required)

1. `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`, `README.md`
2. `source/make_graphic.py` and everything it needs to run
3. `reference/`, the inputs, and the cropped reference used for comparison
4. `versions/`, every revision including failed ones, each with its SVG, PNG and sheet
5. The final `<name>.svg` and a `<name>.png` at each stated size
6. `specimens/`, the comparison sheets

## Common mistakes

| Mistake | Fix |
|---|---|
| Generator saved in `/tmp` or not at all | Make the delivery folder first; the generator lives in `source/`. |
| "Matches by eye" as the whole check | Run `compare.py` against thresholds set in the spec, and read the sheet. |
| `<text>` with Georgia or Helvetica | Outline it, or draw the letters. `verify_svg.py` fails it. |
| Counting pips or feathers by memory | Write the count in `SPEC.md` from the reference; let `--features` check it. |
| Describing a visible defect in the README instead of fixing it | Give it a disposition in the defect list: Fixed, Allowed by a spec row, Rejected with evidence, or Unfixed at repair limit with `TARGET NOT REACHED`. |
| Critic findings read and then ignored | Each finding is a row in the defect list. |
| Picking a card that is mostly hidden | Follow `reference/hard-regions.md`: list candidates, pick a fully visible one, say why. |
| Embedding the reference or auto-tracing it | Draw from the generator. |
| Trusting a render from ImageMagick or Quick Look | Use `render.sh`. |
| Sheet or PNG older than the SVG | Re-render after the last edit. |

## Rationalizations

| Excuse | Reality |
|---|---|
| "It's a close match" | Say how close with `compare.py` numbers against the spec's thresholds. |
| "The generator is in /tmp, the SVG is the deliverable" | A revision then starts from scratch. Source lives in `source/`. |
| "System fonts are fine, it's a website" | The page renders in whatever the visitor has. Outline the text. |
| "The user isn't here, so my choices are final" | Your review is not approval. Ship a labelled DRAFT. |
| "Faces can't be drawn in SVG, so I'll note it at the end" | Ask the hard-region question in Phase 1 and record the answer. |
| "All checks pass" | A count is not a record. Write each result with expected and actual values. |

## Red flags

- You are about to write a script, generator or source file outside the delivery folder.
- You are about to write "matches", "close" or "approved" and have no `compare.py` output, or the user has not said so in a message.
- A render, sheet or PNG you cite is older than the SVG it shows.
- The SVG contains `<text>`, `<image>`, or a `font-family`.
- You can see a defect in the render and are about to describe it in the report instead of giving it a row and a disposition.
- You are on a fourth repair round for one region.
- A countable feature has no count in `SPEC.md`.

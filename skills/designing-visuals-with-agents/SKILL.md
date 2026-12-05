---
name: designing-visuals-with-agents
description: Use when a human gives a visual-design brief ("a business card for Joji", "a rusty can", "an 80s grid with 3D blocks") to be drawn as SVG through several agents and the human's judgment, or when a single-agent attempt came out flat, generic, or read an adjective as a style.
---

# Designing Visuals With Agents

## Overview

One agent, one pass, gives flat and literal work ("creative" becomes bright
colors). Quality comes from the process: distinct concepts, a human choosing
by eye, a critic tied to the brief, and a reviser who judges instead of
obeying. **The human judges images, never prompts.** Spend their attention on
sketches and finished designs, in short reads.

## Step 0: say the limits, classify the brief

Agents drawing SVG are good at objects, patterns, type, materials and
lighting. They are unreliable at realistic faces, animals, limbs, and
consistent 3D perspective. If the brief needs those, tell the human before
starting and offer a stylized shape language. Do not run repair rounds on
faces: they did not converge.

The brief is **closed** if it states what the image contains (named subject
and elements), **open** if the central idea is undecided. Longer briefs tend
to be closed.

## Open brief

1. Launch about 6 agents, each with a different lens (person, object,
   humor or story, type-first, era or genre, surprising material). Same-lens
   agents converge, so give every candidate its own lens.
2. Each writes a one-sentence concept, a prompt, and a rough sketch SVG.
3. `python3 scripts/make_contact_sheet.py <funnel_dir> "<brief>"` builds the
   pick page. The human picks 2 or 3 from sketch and concept sentence.
4. Each pick gets a designer given the prompt and the sketch: "the sketch
   fixes the concept and composition; you may upgrade the execution."
   Expect the design to match the sketch more often than to beat it.

## Closed brief

One prompt agent, one designer, one critic, one reviser. Revision lifted
objects and styling clearly (axolotl, can). It did not lift figures. Run at
most 2 rounds and stop when the human's scores stop moving.

## Rules for every agent

- Designers and revisers render and look at their own work after the last
  edit: `bash scripts/render.sh in.svg out.png 1024 1024`. To check one part,
  `bash scripts/crop.sh in.svg out.png x y w h` zooms a region.
- Keep every original. Revisions go to new files.
- Prompt, critic and reviser wording is in [templates.md](templates.md).
  Critics score with [rubric.md](rubric.md) and lead with a summary under 150
  words; they still run long, so show the human only the summary.

## Showing the human

Blind pages for judging: `python3 scripts/make_review.py <lab_dir> <name> [briefs.json]`
shuffles labels, autosaves, and keeps the key in a separate file you do not
open until the scores are in. Scale 1 worst, 5 best, labeled on the page.

## Status of this draft

Backed by data: lenses diversify, sketch input never hurt, revision helps
objects, critic and reviser with a summary-first critique. **Untested:**
the invented-specifics guard in the prompt template, material-fidelity check,
reference images, and any run of this skill as written.

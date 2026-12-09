---
name: producing-3d-assets-with-blender
description: Use when asked to create, model, or revise a 3D object, prop, or scene for a website or browser game (dice, chips, cards, game pieces, environment objects) that must end up as a GLB/glTF in Three.js, or when Blender, bpy, Rapier, or a roll/physics animation is mentioned.
---

# Producing 3D Assets with Blender

## Overview

Blender builds the asset from scripts. A GLB carries it to the browser. Three.js shows it. Rapier, when needed,
makes it move. An asset is done when it has been looked at, validated, and loaded in a real browser, and the user
has approved how it looks.

**Core principle:** the `.blend` is the editable source, the GLB is a deliverable you verify, and the browser
shows outcomes the game decided. It never decides them.

**REQUIRED BACKGROUND:** superpowers:brainstorming for the interview. Where this skill and it disagree, this skill wins.

## Start

Run `bash scripts/preflight.sh`. If it exits non-zero, show the user its install instructions and stop.
All Blender work goes through `bash scripts/blender_run.sh <script.py> --flag value ...` (headless, exits
non-zero on Python errors; the wrapper adds the `--` separator itself, so do not pass one).
Run it as `bash scripts/blender_run.sh <script.py> --flag value ... > /tmp/blender-<script>.log 2>&1; echo "exit=$?"; tail -n 40 /tmp/blender-<script>.log`.
If exit is not 0, run `grep -nE 'Error|Traceback' /tmp/blender-<script>.log | head -n 20` and read the log around those lines.
Paths below are relative to this skill's folder.

## Phases

| # | Phase | Do | Done when |
|---|---|---|---|
| 1 | Brief | Interview only for look decisions that have no reference or default (style, materials, colors, proportions, details). Ask whether a reference is to be reproduced or only matched. Classify: static, interactive, animated, or scene. | Every look item is marked Approved, Reference, or Default in the spec. |
| 2 | Spec | Fill in the spec template from `reference/spec-and-delivery.md` and save it as `SPEC.md`. List what will not export cleanly (`reference/gltf-export-gotchas.md`). | `SPEC.md` exists and the user has been shown it. |
| 3 | Build | Write parameterized `bpy` modules (start from `examples/dice/make_dice.py`). Save the `.blend`. | The script runs headless and saves `source/<name>.blend`. |
| 4 | Review | `render_previews.py` (several views, `--floor`). Read every PNG yourself, and read every PNG again after each re-render. Fix, re-render, repeat. Then show the user. | The user has approved the look in a message. |
| 5 | Export | `export_glb.py`, then `node scripts/validate_glb.mjs <file.glb> > /tmp/glb-validate.log 2>&1; echo "exit=$?"; grep -nE '^(PASS|FAIL|INFO)' /tmp/glb-validate.log \| head -n 40`. Read the `--- scene inventory ---` section of the log only when checking spec node names or writing the README node tree. | Validator and budgets pass, and every node and material name in the spec is in the output. |
| 6 | Browser | Start from `examples/dice/web/`. Load the GLB, screenshot it, read the screenshot, exercise every interaction the spec lists. | Each spec behavior has been seen working in a browser. |
| 7 | Deliver | Folder layout and README from `reference/spec-and-delivery.md`. | Every deliverable below exists. |

Do not export before the Phase 4 approval, and do not call the asset finished before Phase 6.

**When the user cannot be reached** (a non-interactive run, or no reply), your own review is not approval.
Choose defaults, mark each one Default in `SPEC.md`, and continue through Phase 7 as a **draft**. The first
line of `README.md` and the first line of your final report both read `DRAFT: look not approved by the user`.
Never write "approved" for something the user has not approved.

## Deliverables (all required)

1. `SPEC.md`, the filled-in spec
2. `source/<name>.blend`
3. `<name>.glb`
4. `previews/*.png`, rendered from the saved `.blend`
5. A browser viewer when anything is interactive
6. `README.md` from the template, including the node tree, triangle count, and known limitations

## Phase 4: reviewing previews

Open each preview image and look at it. Check: silhouette and proportions, bevels, material color after tone
mapping (it can differ from the swatch you chose), whether details that should be recessed or raised actually
read that way, lighting and shadow, and agreement with any reference. Describe what you see, name what is wrong,
fix it. Previews are Cycles renders; the browser's lighting is different, so recheck color in Phase 6.

## Outcomes decided elsewhere (dice, coins, cards)

The game server decides the result. Read `reference/roll-physics.md`. The short version: simulate a real throw
of symmetric bodies, then relabel the resting face with a cube symmetry so it shows the requested value.
`examples/dice/web/` implements and tests it. Do not retry throws until one matches and do not snap to a pose.

## Common mistakes

| Mistake | Fix |
|---|---|
| Only the GLB is delivered | Save and deliver the `.blend`; render previews from it. |
| Choosing colors and style yourself | The user decides the look. Offer defaults, mark them Default, get approval. |
| Trusting a clean export | Run `validate_glb.mjs` and load the file in the viewer. |
| Judging materials from Blender previews | Recheck in Three.js: lights, environment and tone mapping differ. |
| Browser code hardcodes face or node data | Put it in custom properties (`extras`) and read `userData`. |
| UI or camera covering part of the play area | Check the screenshot; keep controls out of the tray. |
| Leaving servers or browser sessions running | Stop the dev server and close agent browser sessions before finishing. |

## Rationalizations

| Excuse | Reality |
|---|---|
| "The user isn't here, so my review counts as approval" | It does not. Ship as a labelled DRAFT. |
| "The choices are in the README, a spec file is redundant" | Phase 2 needs `SPEC.md` so the next person can see and change what was decided. |
| "I only changed a color, I don't need to re-open the other previews" | Open every re-rendered image. Lighting and reflections change everywhere. |
| "The tests printed PASS in the tail" | Write the output to `/tmp/<name>.log` and run `grep -nE 'PASS\|FAIL' /tmp/<name>.log \| head -n 40`. Every check must show PASS. On any FAIL, read the log lines around it. |
| "It exported without errors, so it's done" | Validate it and load it in the viewer. |

## Red flags

- You are about to write "approved", "final", or "done" and the user has not said so.
- You have not opened a preview image since the last render.
- A deliverable from the list above does not exist yet.

# Verification
Preflight: uv 0.10.7, Google Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5. macOS (Darwin 25.6.0). Date 2026-12-05.
File checked: versions/Craps_V7/craps-table.svg (last edit: odds caption and ANY CRAPS position tweaks). Final files in the folder root are copies of V7.
Versions: V1 (invalid XML, duplicate attribute, kept as failed), V2 to V6 (iterations), V7 (final).

| Check id | Input or action | Expected | Actual | Result |
|---|---|---|---|---|
| well-formed | verify_svg.py V7 | parses, root svg | svg | PASS |
| viewbox | same | positive viewBox | 0 0 2000 1275 | PASS |
| no-live-text | same | none | none | PASS |
| no-font-reference | same | none | none | PASS |
| self-contained | same | none | none | PASS |
| features center-die | --features | 16 | 16 | PASS |
| features center-pip | | 56 | 56 | PASS |
| features bar-die | | 12 | 12 | PASS |
| features bar-pip | | 72 | 72 | PASS |
| features place-box | | 6 | 6 | PASS |
| features place-divider | | 7 | 7 | PASS |
| features field-ring | | 4 | 4 | PASS |
| features field-bullet | | 8 | 8 | PASS |
| render 2000x1275 | render.sh | PNG written | versions/Craps_V7/craps-table.png | PASS |
| render 1000x638 | render.sh | PNG written | versions/Craps_V7/craps-table-1000.png | PASS |
| compare ink_iou | compare.py, threshold >= 0.80 | >= 0.80 | 0.575 | FAIL |
| compare edge_f | threshold >= 0.25 | >= 0.25 | 0.7634 | PASS |
| compare color_diff | threshold <= 0.08 | <= 0.08 | 0.0661 | PASS |
| text words present, nothing clipped | read specimens/sheet.png | all words in SPEC Text table | all present, none clipped; small captions (PLACE BET PAYS, Pays Double) are tiny | Observed |

The ink_iou failure, split with an ad hoc script (not part of the skill) on the same images: the cloth outside the table scores 0.50 and the table area 0.71. The cloth failure comes from the stylized damask: its dark and light areas do not fall where the reference's do. The table area (0.71) is also under 0.80: lettering is in a plain stroke font, and gold lines, dice and gradients are close but not pixel-aligned. The threshold was not lowered after the fact.

Critic (fresh agent, given reference and render only): layout, words and counts match. Differences: background motif is sparser and a different pattern with an emptier band top and bottom; gold lines thinner, flatter and more saturated than the glossy double borders; felt flatter, no drop shadow; condensed lettering for COME, HORN BET, odds; "30 TO 1" and "15 TO 1" sit slightly lower in the reference; tiny captions less legible; center box outline thinner. No clipping or overlap seen. Changed because of it: nothing after V7 (these are the stylization decisions and one known gap). Advice only, not approval.

User approves the look: not given (DRAFT).

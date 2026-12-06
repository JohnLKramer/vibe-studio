# Verification (DRAFT)
Preflight: uv 0.10.7, Google Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5. All tools present.
OS: Darwin 25.6.0. Date: 2026-12-05. File: `joker.svg` (copy of `versions/Joker_V3/joker.svg`). Last edit: V3 (striped forearm, wider hips, title moved up 7 units). Results below were run on V3.

| Check id | Input or action | Expected | Actual (copied) | Result |
|---|---|---|---|---|
| well-formed | verify_svg.py V3 | root is svg | svg | PASS |
| viewbox | same | positive viewBox | 0 0 600 900 | PASS |
| no-live-text | same | no text elements | none | PASS |
| no-font-reference | same | no font-family | none | PASS |
| self-contained | same | no raster/script/outside ref | none | PASS |
| features:crown-point | --features | 4 | 4 | PASS |
| features:index-mark | same | 2 | 2 | PASS |
| features:milestone-digit | same | 3 | 3 | PASS |
| features:sleeve-spade | same | 6 | 6 | PASS |
| features:title-letter | same | 5 | 5 | PASS |
| features:wheel | same | 2 | 2 | PASS |
| render | render.sh at 600x900 and 300x450, transparent | PNG written | joker.png, joker@300.png written | PASS |
| compare whole card (600x900) | compare.py cropped.png vs joker.png, --min-ink-iou 0.60 --min-edge-f 0.30 --max-color-diff 0.10 | all within | ink_iou 0.3581, edge_f 0.8213, color_diff 0.1321; failed: ink_iou, color_diff | FAIL |
| compare band, rows 0-270 | same crop of both, edge_f >= 0.40 | all within | ink_iou 0.3722, edge_f 0.75, color_diff 0.0923; failed: ink_iou | FAIL |
| compare at 300x450 (no thresholds, report only) | compare.py | report | ink_iou 0.3942, edge_f 0.9446, color_diff 0.1276 | Observed |
| ink-iou history | V1 / V2 / V3 whole card | rising | 0.3244 / 0.3549 / 0.3581 | Observed |
| text and clipping | read specimens/sheet_whole.png and sheet_band.png | JOKER reads right, nothing clipped | JOKER and 808 read correctly; nothing clipped by the frame | Observed |

Notes on the failures. The thresholds were fixed in SPEC.md before drawing and are not changed. paper color matches (margin diff 0.016 to 0.04); the color_diff comes from the artwork, where my ink sits in different places than the engraving. edge_f is high because the photo's edge map is noisy and the render is dense with lines, so it says little. With three versions the ink overlap moved by 0.03; further gain needs a faithful redraw of the engraving, which the spec decided not to do (Stylized). Treat requirements 4 and 5 as not met.
Chrome is the only renderer used.

## Critic (fresh agent, given only the reference and the render)
Summary: background darker tan with a visible rounded border while the reference is cream edge to edge; corner mark reads as a bare "$" with a bar rather than an interlocked S and I; JOKER heavier and slanted with the R dropping lower; crown spiky, face a crude mask, sleeves blobby, right arm messy; bicycle frame, handlebars and rear wheel tangled, leg and foot merge with wheel; milestone is a boxy cube; ground and grass are stray dashes and ticks; overall crude and unfinished.
What changed because of it: nothing further was changed after the critic ran. Its findings match what the numbers show and are listed in README under known differences. The darker paper is the sampled photo color (#d5d0b8), and the rounded edge is the card outline, both chosen on purpose. Its advice is not approval.

## User approves the look
not given (DRAFT)

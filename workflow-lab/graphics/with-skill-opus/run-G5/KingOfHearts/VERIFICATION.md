# King of Hearts verification

Preflight: uv 0.10.7 (Homebrew 2026-02-27); Google Chrome 158.0.8127.108; fonttools 4.69.1; pillow 13.0.0; numpy 2.5.5. "preflight: all tools present".
OS: macOS 26.6.2. Date: 2026-12-05.
SVG: `king-of-hearts.svg`, byte-identical to `versions/KingOfHearts_V5/king-of-hearts.svg`. Last edit: V5 (paper colour reverted to #e1dabb, heart lower curve straightened, big heart moved to cx 168, hair strokes 3.0 wide).
Every result below was copied from `versions/KingOfHearts_V5/checks.txt`, made by `source/build_version.sh` from the final generator.

## Version history
| Version | Change | Result |
|---|---|---|
| V1_seed | head and crown only (Phase 3 seed) | R4 ink_iou 0.3326, edge_f 0.9162, color_diff 0.1763. FAIL. The region also takes in the big heart and fist, which the seed leaves out. Seed approval: not approved (DRAFT) |
| V2 | full card | whole 0.5377 / 0.7624 / 0.1492. FAIL ink and color |
| V3 | repair 1: sampled colours (medians), left robe redrawn from the evenly lit bottom copy, index and big heart turned about their own measured centres | whole 0.563 / 0.765 / 0.1513 |
| V4 | repair 2: paper set to the median of all margins #cdc7b0, hair curves, heart shift | whole ink fell to 0.4732: the darker paper lowered the image mean, so the yellow stopped counting as ink. Paper reverted in V5 |
| V5 | repair 3: paper back to #e1dabb, straighter heart sides, thicker hair | final; results below |

## Checks (V5, final)
| Check id | Input or action | Expected | Actual (copied) | Result |
|---|---|---|---|---|
| well-formed | verify_svg.py king-of-hearts.svg | root is svg | svg | PASS |
| viewbox | verify_svg.py | positive viewBox | 0 0 654 1000 | PASS |
| no-live-text | verify_svg.py | none | none | PASS |
| no-font-reference | verify_svg.py | none | none | PASS |
| self-contained | verify_svg.py | no raster, script, outside ref | none | PASS |
| features:index_k | --features reference/features.json | 2 | 2 | PASS |
| features:index_heart | same | 2 | 2 | PASS |
| features:big_heart | same | 2 | 2 | PASS |
| features:crown_spray | same | 6 | 6 | PASS |
| features:crown_dot | same | 4 | 4 | PASS |
| features:hand | same | 4 | 4 | PASS |
| features:beard_spiral | same | 6 | 6 | PASS |
| features:ermine_drop | same | 18 | 18 | PASS |
| features:ermine_drop_shoulder | same | 18 (Estimated) | 18 | PASS, but the count is Estimated, so this is not evidence |
| render 654x1000 | render.sh | PNG written | king-of-hearts.png | PASS |
| render 327x500 | render.sh | PNG written | king-of-hearts@327.png | PASS |
| whole ink_iou | compare.py, 654x1000 | >= 0.55 | 0.5653 | PASS |
| whole edge_f | same | >= 0.30 | 0.7662 | PASS |
| whole color_diff | same | <= 0.12 | 0.151 | FAIL |
| whole@327 | compare.py, 327x500 | 0.55 / 0.30 / 0.12 | 0.5783 / 0.9333 / 0.1453 | FAIL color_diff |
| R1 index | --region 10 35 85 200 | 0.75 / 0.50 / 0.10 | 0.834 / 0.8152 / 0.0556 | PASS |
| R2 big heart | --region 100 115 135 150 | 0.85 / 0.50 / 0.10 | 0.862 / 0.6209 / 0.061 | PASS |
| R4 head | --region 190 82 270 220 | 0.40 / 0.25 / 0.15 | 0.3894 / 0.9338 / 0.1767 | FAIL ink_iou, color_diff |
| R5 figure | --region 103 83 451 831 | 0.45 / 0.25 / 0.15 | 0.442 / 0.8242 / 0.1988 | FAIL ink_iou, color_diff |
| text reads K + heart at both corners | specimens/sheet.png | K over heart, turned at bottom right | as expected | Observed |
| nothing clipped at card or frame edge | specimens/sheet.png | no clipping | none seen | Observed |

Notes: edge_f is high everywhere (0.62 to 0.93) because the photo's paper grain puts few edges above the threshold in the reference. It is weak evidence here. Only Chrome renders were used.

## Defect list
| Defect | Seen by | Disposition | Evidence |
|---|---|---|---|
| Hard horizontal seam at the frame centre (y about 498): robe panels, the yellow band and the arcs stop and do not continue | me, critic | Unfixed at repair limit | R5 figure ink_iou 0.442 vs 0.45 after 3 repair rounds (V3 to V5) |
| Head simplified: fewer beard curls, thin moustache, minimal eyes and brows, straighter hair | me, critic | Unfixed at repair limit (also stylized by SPEC R4) | R4 head ink_iou 0.3894 vs 0.40, color_diff 0.1767 vs 0.15 |
| Figure colour differs from the photo | compare.py | Unfixed at repair limit | R5 color_diff 0.1988 vs 0.15; whole color_diff 0.151 vs 0.12. Most of it comes from patterns that are not in the same place and from the photo's light falloff |
| Robe drawn black where the photo shows olive/green on the left | critic | Rejected: the olive is a light sheen on the photo. The evenly lit copy of the same area, turned (`reference/g_rot_left.png`), shows black ink. Median dark pixel 430,300-555,500 is #222216 | reference/g_rot_left.png |
| Sword: thin rod for the crossguard, the blade reads as an outlined bar | critic, me | Allowed by SPEC row R5 (Stylized) | crossguard drawn as a 7 px curve |
| Background beige where the reference looks near-white | critic | Rejected: the paper median outside the frame at 20,250-95,800 is #e1dabb, the colour used. The photo is not white. The right margin samples darker still (#ccc8b4) | probe samples in SPEC.md Colors |
| Fine robe patterns simplified (zigzags, triangles, arcs) | me | Allowed by SPEC row R5 (Stylized) | |

## Critic
Fresh subagent, given only `reference/cropped.png` and the V5 render. Summary: a hard seam at y about 497; robe near-black where the reference is olive with more yellow and blue; the beard lacks large spirals; the eyes and brows are minimal; the sword is a thin rod and bar; the background is beige where the reference is near-white. What changed because of it: nothing in the drawing, because every region was already at its repair limit. Each finding is a row in the defect list above.

## User approves the look
not given (DRAFT). The user could not be reached. Seed (Phase 3) approval: not approved (DRAFT).

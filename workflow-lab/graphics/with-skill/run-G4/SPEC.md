# Joker card spec
Status: DRAFT (look not approved by the user; the user could not be reached)

## Subject
The Joker playing card from the photo, drawn as a flat graphic. Source: `reference/reference.png`.

| Candidate | Fully visible? | Note |
|---|---|---|
| Joker (right of the two front cards) | yes | whole outline, both index marks, title, artwork on screen; on top of the other cards |
| Ace of spades "Big Bicycle 8082 / Jumbo size" (left front card) | no | its right edge is covered by the Joker |
| King of hearts (right, in the fan) | no | cut off by the photo frame and overlapped |
| 8 of hearts, 7 of clubs, 3, 6, K and the others | no | only corner indexes show |

Chosen: the Joker. Reason: the only card fully on screen with every region visible.
Crop: perspective-straightened from photo corners TL (694,626) TR (1248,652) BR (1285,1528) BL (684,1502) to 600x900 (`reference/cropped.png`, `source/straighten_ref.py`).

## Use
Website card image. PNG sizes: 600x900 and 300x450. Transparent background: yes (outside the rounded corners). Default, not asked.

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Card | rounded rectangle, cream paper, thin edge | no | drawn | Reference |
| Index marks | "SI$" mark top-left, same turned half a turn bottom-right | no (lettering) | drawn | Reference |
| Title | the word JOKER with curled J | yes (hand lettering) | Stylized: letter shapes with thick stems and thin hairlines | Default |
| King | crown, face, hair, beard, tunic, sleeves with spades | yes (face, figure, engraving) | Stylized | Default |
| Bicycle | two wheels, spokes, frame, handlebar, striped trousers, shoe | yes (engraving) | Stylized | Default |
| Ground and milestone | grass tufts, hatching, stone with 808 | yes (hatching) | Stylized: a handful of strokes per tuft, same direction | Default |

## Text
| Text | Where |
|---|---|
| JOKER | upper middle, across the top, slightly sloping down to the right |
| 808 | on the front face of the milestone, lower right of the artwork |
| SI$ mark (S, I and a stem drawn as shapes) | top-left corner and bottom-right corner |

All text is drawn as shapes; the file has no `<text>`.

## Countable features
| Feature (data-feature) | Count in reference | How counted |
|---|---|---|
| index-mark | 2 (top-left, bottom-right) | reference/reference.png, whole card |
| title-letter | 5 (J, O, K, E, R) | cropped.png |
| crown-point | 4 (left end, two humps, right end) | zoom of cropped.png (150,225)-(460,480) |
| sleeve-spade | 6 (3 on the left sleeve, 3 on the right) | same zoom |
| wheel | 2 | cropped.png |
| milestone-digit | 3 (8, 0, 8) | cropped.png |

Not counted, on purpose: spokes and hatching strokes. They are dense and partly hidden, so they are drawn as a stylized approximation (about 18 spokes on the front wheel, 12 on the rear) and the check does not claim a match.

## Colors (sampled from cropped.png, 10x10 px means)
| Role | Hex | Where |
|---|---|---|
| Paper | #d5d0b8 | (300,850), (300,780), (100,300), (550,150) gave #d5d0ba, #d5d0b7, #d9d3bd, #d1ccb2 |
| Ink | #1b160f | median of all pixels with mean RGB below 90 |

## Thresholds
Set before drawing. The reference is a photo with texture and lighting and the artwork is engraved hatching, so flat vector will not reach the logo-level numbers (`reference/verification.md`).

| Scope | ink_iou >= | edge_f >= | color_diff <= | Reason |
|---|---|---|---|---|
| Whole card | 0.60 | 0.30 | 0.10 | lowered from 0.85/0.60/0.08: stylized artwork, photographed paper |
| Title and index band (cropped.png rows 0-270) | 0.60 | 0.40 | 0.10 | lettering is simpler than the artwork but still hand-drawn |

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, no `<text>`, no `<image>`, no font-family | verify_svg.py | tool |
| 2 | Feature counts match the table | verify_svg.py --features | tool |
| 3 | Renders in Chrome at 600x900 and 300x450 | render.sh | tool |
| 4 | Whole-card compare meets thresholds | compare.py | tool |
| 5 | Title/index band compare meets thresholds | compare.py on crops | tool |
| 6 | Text is the right words, nothing clipped | read sheet | Observed |
| 7 | Fresh critic's differences recorded | critic summary | advice only |
| 8 | User approves the look | user message | not given (DRAFT) |

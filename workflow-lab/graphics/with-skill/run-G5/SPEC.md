# King of Hearts card spec
Status: DRAFT (user not reachable; every choice marked Default)

## Subject
The King of Hearts playing card shown in reference.png, the front card of a stack.
| Candidate | Fully visible |
|---|---|
| King of Hearts (front card, K and heart indices both corners) | yes |
| Cards behind it (a court card top, edges of a stack) | no, only edges or a sliver |
Chosen: King of Hearts, the only fully visible card. Crop box in reference.png: x 104..1058, y 62..1535 (954 x 1473). Cards behind show in the crop's rounded corners and a sliver at the top edge; they are not drawn.

## Use
Website graphic. PNGs at 954 x 1473 and 477 x 737. Transparent background: yes (outside the rounded card). Source: Default.

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Card | cream rounded rectangle, radius ~42 | no | Faithful | Reference |
| Indices | K and small heart, top left; same turned half a turn, bottom right | no (lettering, drawn from polygons) | Faithful | Reference |
| Big hearts | one beside each crown | no | Faithful | Reference |
| Frame | blue quadrilateral (153,117) (812,117) (835,1345) (158,1345) | no | Faithful | Reference |
| Crown | yellow trapezoid, red and black band, leaves and dots | no | Faithful | Reference |
| Face, beard, hair | the king's face, eyes, nose, moustache, curls, hair strands | YES (face and hatching) | Stylized | Default |
| Sword and fist | gold hilt, fist | YES (hand) | Stylized | Default |
| Arms and hands | white ermine sleeves with drops, two hands | YES (hands) | Stylized | Default |
| Robe | coloured panels, zigzags, arcs | YES (dense pattern) | Stylized | Default |
The figure is two halves, one the other turned half a turn about (493,726). Each layer is written once and emitted twice.

## Text
"K" appears twice, at the top left (x 40..132, y 66..200) and, turned half a turn, at the bottom right. Drawn from polygons; no live text.

## Countable features
Counts are for the whole card (two halves, two corners). Per-half count in brackets.
| Feature (data-feature) | Count in reference | How counted |
|---|---|---|
| index-heart | 2 | one small heart at each corner |
| pip-heart | 2 | one big heart per half |
| crown-leaf | 18 (9 per crown) | three clusters of three leaves per crown, zoom of crown (source/tools/zoom.py, 1.7x) |
| crown-dot | 4 (2 per crown) | a dot between clusters |
| hair-strand | 26 (13 per head) | rowscan.py along y=300 and y=340 across x 500..700 found 13 dark lines |
| curl | 10 (5 per head) | zoom of beard: hook, upper spiral, lower-left spiral, centre spiral, big right spiral |
| ermine-drop | 28 (14 per half) | blobs.py counted 10 on the long arm; 4 on the sleeve counted by eye |
| finger-line | 14 (7 per half) | 3 on the fist, 4 on the open hand |
| robe-dot | 6 (3 per half) | white dots on the red and black arc at the right |
| bar-dot | 3 | three white dots on the centre bar |
Counts of the ermine drops and finger lines are estimates, marked Default.

## Colors
Sampled from reference/cropped.png (source/tools/region.py and sample.py, 9x9 or area medians):
card margin #e4dcb9 at (20..35, 400..1000); frame interior #d4cfb7 at (160..300,130..170); big heart #d54340 at (200..300,220..330); small heart #d5403f at (85,270); black band #1e1a20 at (500,208); blue band #1e385a at (780,520); drops, red band and yellow from the same crop by eye. Paper in the SVG: #e1dbc0, panel #d7d3be, red #d44340, yellow #e4cb34, blue #2f4a8c, ink #1f1d1a. The reference is a photo with texture and a gradient; flat fills are a Default.

## Thresholds (set before the first measurement)
Whole card (a photo of a printed card, stylized figure; edge_f can not match a flat logo's): ink_iou >= 0.60, edge_f >= 0.20, color_diff <= 0.13.
Corner index region only (K and heart, x 20..150, y 50..340, cropped from both images): ink_iou >= 0.70, edge_f >= 0.30, color_diff <= 0.10. Lowered thresholds apply to the stylized figure only; the index is Faithful.

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, no <text>, no <image>, no font-family | verify_svg.py | Tool |
| 2 | Countable features match the table | verify_svg.py --features | Tool |
| 3 | Renders in Chrome at both sizes | render.sh | Tool |
| 4 | Whole card meets the thresholds | compare.py | Tool |
| 5 | Index region meets its thresholds | compare.py on crops | Tool |
| 6 | Letter K reads as K; nothing clipped; both halves present and turned | Read sheet | Observed |
| 7 | Figure reads as a king with crown, sword, two hands, sleeves | Read sheet and critic | Observed |
| 8 | User approves the look | user message | not given (DRAFT) |

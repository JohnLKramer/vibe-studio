# Craps table spec
Status: DRAFT (user not reachable; every choice below marked Default)

## Subject
The whole image: a craps table layout (gold-lined bet areas on green felt) on a green damask cloth. No item was picked from a larger image, so there is no candidate table. Crop box: the full image, 0,0,2000,1275 (`reference/cropped.png` is identical to the reference).

## Use
Website image. Sizes: 2000 x 1275 and 1000 x 638 PNG, plus the SVG (viewBox 0 0 2000 1275). Background is part of the picture, so not transparent. (Default)

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Damask cloth | tonal damask in two greens, repeat about 500 x 585 px | yes (dense pattern) | Stylized: one tile of leaves, a flower and a bud in `<pattern>`; position of repeat follows the reference | Default |
| Table outline | gold outline, chamfered top corners, big rounded bottom corners | no | Faithful | Default |
| Pass line rails | two curved bands left and right, with vertical and bottom text | no | Faithful | Default |
| Place numbers row | 6 boxes, numbers 4 5 Six 8 Nine 10, small caption under each | no (numerals are stylized strokes) | Faithful geometry, letterforms from a plain stroke font | Default |
| Come / Don't Come Bar | COME text, bar box with 2 dice | no | Faithful | Default |
| Field | numbers, bullets, 2 and 12 rings, Pays Double arcs | no | Faithful | Default |
| Center panel | Any Seven, 16 dice with odds, Horn Bet, Any Craps | no | Faithful | Default |

## Text
Letters are drawn by the generator as stroked outlines in its own plain stroke font. They do not copy the lettering in the reference, which has several serif and italic faces (stylized).
| Text | Where |
|---|---|
| PASS LINE | left rail, vertical, reading downward; right rail the same; bottom of each side, white |
| Don't Pass Bar | left vertical (reads downward), right vertical (reads upward), bottom of each side |
| Don't / Come / Bar | three lines in each Don't Come Bar box |
| COME | large red, once per side |
| 4, 5, Six, 8, Nine, 10 | place boxes, gold |
| PLACE BET PAYS 9 TO 5 / 7 TO 5 / 7 TO 6 / 7 TO 6 / 7 TO 5 / 9 TO 5 | under the six boxes, tiny |
| Pays Double | arc over each 2 and 12 ring (4 times) |
| 2, 3, 4, 9, 10, 11, 12, FIELD | field strip, once per side |
| 4 TO 1, ANY SEVEN, 4 TO 1 | top of center panel |
| 9 TO 1, 9 TO 1, 7 TO 1, 7 TO 1 | under the four yellow dice rows (left col rows 1-2 are 9 TO 1, right col rows 1-2 are 7 TO 1) |
| 30 TO 1, 15 TO 1, 30 TO 1, 15 TO 1 | under the red dice rows |
| HORN / BET | horn box |
| 7 TO 1, ANY, CRAPS, 7 TO 1 | bottom of center panel |

## Countable features
Read from `reference/reference.png` by zooming on the dice (crops in /tmp during Phase 2).
| Feature (data-feature) | Count in reference | How counted |
|---|---|---|
| center-die | 16 (8 yellow, 8 red, in 8 pairs) | center panel zoom |
| center-pip | 56 (yellow 3+3+5+5+4+4+2+2 = 28; red 1+1+1+2+6+6+6+5 = 28) | center panel zoom |
| bar-die | 12 (2 in each Don't Come Bar box = 4, 2 beside each vertical Don't Pass Bar = 4, 2 at each bottom Don't Pass Bar = 4) | side and bottom zoom |
| bar-pip | 72 (every one of those dice shows a six) | zoom: 6 pips each |
| place-box | 6 | top row |
| field-ring | 4 (2 and 12, each side) | field zoom |
| field-bullet | 8 (4 between the numbers on each side) | field zoom |
| place-divider | 7 (vertical gold lines in the place row at x = 375, 583, 791, 1000, 1209, 1417, 1625) | top row |

## Colors
Sampled with pixel positions (x,y) from the reference: cloth #019958 (100,100) and #007a42 (60,60); gold line #e4b133 (1000,343) and #f1c125 (250,430); felt top of place row #005b2e (900,350) to #007540 (455,480); felt COME area #009555 (600,700) / #009856 (305,665); felt field #00864d (355,780) to #01723e (855,890); lower rail #00824b (280,800); center panel #0a7f4d (900,530) and #00633a; red die and text #e42b31 (345,710); white pips #fef9fe (860,830); yellow die #f8d51c; black text #180a00.

## Thresholds
Set before drawing, whole image: ink_iou >= 0.80, edge_f >= 0.25 (lowered from 0.60: the stylized damask is about 60 percent of the frame and its edges will not line up), color_diff <= 0.08.

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, viewBox, no text, no font, self-contained | verify_svg.py | tool |
| 2 | Counts above match | verify_svg.py --features | tool |
| 3 | Chrome renders at 2000x1275 and 1000x638 | render.sh | tool |
| 4 | Thresholds above | compare.py | tool |
| 5 | Every word in the Text table present and readable, nothing clipped | read sheet | Observed |
| 6 | User approves the look | message from user | not given (DRAFT) |

# King of Hearts spec
Status: DRAFT (the user could not be reached during this run; every decision marked Default is mine)

## Subject
A King of Hearts court card (the "suicide king" design: a king seen from the front holding a sword behind his head) from a bridge-size deck, photographed on a black background lying on top of a second card.

Candidates in `reference/reference.png`:

| Item | Where | Fully visible |
|---|---|---|
| King of Hearts (top card, indices "K" and heart in both corners) | photo x 102-1066, y 60-1535 | yes |
| Second court card underneath (crown and shoulder only) | photo top edge, y 0-70, and left edge | no |

Chosen: the King of Hearts, because it is the only fully visible card. Crop box for comparison: photo (102, 60, 1066, 1535) -> `reference/cropped.png`, 964 x 1475 px. The card is photographed almost square-on; the small perspective lean is not corrected. (Default)

## Use
A flat graphic for a website. Sizes: 964 x 1475 (1:1 with the crop, used for comparison) and 482 x 738 (half, for the page). Transparent background outside the card's rounded rectangle. (Default)

Coordinates below are in card pixels of `reference/cropped.png`, which is also the SVG viewBox (0 0 964 1475). The inner frame is x 155-818, y 119-1345, centre (486.5, 732). The whole design inside the frame is symmetric under a half turn about that centre, so the generator draws the upper half and rotates it, with a point-symmetric clip boundary through the centre.

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Card body | Cream card with rounded corners | no | Faithful | Default |
| Frame | Thin dark-blue rectangle x 155-818, y 119-1345 | no | Faithful | Default |
| Index (x2) | Red serif "K" above a small red heart, top-left and (rotated) bottom-right | no | Faithful | Default |
| Large heart (x2) | Red heart inside the frame at top-left (168-338, 170-380) and rotated at bottom-right | no | Faithful | Default |
| Crown (x2) | Yellow band at the frame top with black leaf sprays and dots, scalloped lower edge, red stripe and black stripe below | no | Faithful (sprays simplified to 3 leaves) | Default |
| Face and hair (x2) | Face with sad eyes, nose, mustache, beard; white hair falling to the right with fine blue hatching and spiral curls | yes (face, hatching) | Stylized: outline, eyes, brows, nose, mustache, mouth as a few blue strokes; hatching as about 12 curved lines; 4 spiral curls | Default |
| Sword and fist (x2) | Blade from the frame top down-right to a yellow crossguard, yellow handle with pommel, fist with 4 knuckles, wrist with yellow bracelet | yes (hand) | Stylized: fist as a rounded shape with 4 knuckle strokes | Default |
| Sword sleeve (x2) | Trapezoid of yellow/black chevrons, 2 white chevrons, red stripe; then a blue band across the right side with a red line under it | no | Faithful (3 chevron rows) | Default |
| White sleeve, hand and stole (x2) | White ermine sleeve from upper left to an open hand (4 fingers, thumb) and a white stole hanging down the centre, ermine drops on both | yes (hand) | Stylized: hand as a rounded palm with 4 finger strokes; drops drawn as tear shapes with the counts below | Default |
| Robe (x2) | Red robe with yellow and black diagonal bands, a black band with white dots and red triangles, a white zigzag panel at the frame edge, a yellow chevron ornament at the shoulder | yes (dense pattern) | Stylized: bands and triangles as flat shapes, the chevron ornament as 3 nested yellow chevrons | Default |
| Collar | Black V collar with red inside, under the beard | no | Faithful | Default |

## Text
| Text | Where |
|---|---|
| K | top-left index, x 43-138, y 65-195, red serif capital |
| K | bottom-right index, the same glyph turned a half turn, x 826-921, y 1280-1410 |

No other text appears on the card.

## Countable features
| Feature (data-feature value) | Count in reference | Basis |
|---|---|---|
| index-k | 2 | Counted on reference/crops/index_tl.png and index_br.png |
| index-heart | 2 | Counted on reference/crops/index_tl.png and index_br.png |
| pip | 2 | Counted on reference/cropped.png |
| crown-spray | 8 (4 per crown) | Counted on reference/crops/z_crown.png |
| crown-dot | 6 (3 per crown) | Counted on reference/crops/z_crown.png |
| drop-sleeve | 10 (5 per white sleeve) | Counted on reference/crops/z_sleeve_ul.png and z_forearm_lr.png |
| drop-stole | 20 (10 per stole) | Counted on reference/crops/z_stole_c.png and z_stole_r.png |
| curl | 8 (4 per half) | Counted on reference/crops/z_hair.png |
| eye | 4 (2 per face) | Counted on reference/crops/z_hair.png |
| hand | 4 (2 per half: fist and open hand) | Counted on reference/cropped.png |
| finger | 8 (4 per open hand) | Counted on reference/crops/z_hand_l.png |
| robe-dot | 8 (4 per robe band) | Counted on reference/crops/z_robe_r.png |
| white-chevron | 4 (2 per sword sleeve) | Counted on reference/crops/z_sword_sleeve.png |
| sword | 2 | Counted on reference/cropped.png |

## Colors
Sampled from `reference/cropped.png` (5x5 mean), then flattened to one ink per color since the photo is unevenly lit:

| Name | Sampled | Used |
|---|---|---|
| paper | #ddd5b8 at (90, 500); #cdc9b5 at (880, 900) | #ddd5b8 |
| red | #c21c2b at photo (840, 1240); #c9473d at (80, 120) | #c8232f |
| yellow | #e4ca3a at photo (330, 650); #ddce51 at (230, 620) | #e0cc3e |
| blue | #1b304b at (740, 500); #2c3a55 at photo (840, 560) | #1f3350 |
| line ink | #42434c at photo (700, 420), darkest #070709 | #2a3352 |
| black fill | #262a22 (crown band, robe) | #262a22 |
| white (ermine, blade) | #d8d5cb estimated from #bab7af at photo (420, 560) in shadow | #ecebe3 |

## Thresholds
Set before drawing. The reference is a photograph of a densely engraved court card with paper texture, so the numbers are low; every hard region is stylized.

| Region (`--region X Y W H` at 964x1475) | ink_iou >= | edge_f >= | color_diff <= | Reason |
|---|---|---|---|---|
| Whole card | 0.50 | 0.40 | 0.14 | photo texture, stylized faces and robes |
| Index top-left (20 50 140 300) | 0.60 | 0.45 | 0.12 | flat type and a heart; photo lighting |
| Large heart (160 160 190 230) | 0.75 | 0.50 | 0.12 | one flat shape |
| Crown (270 105 440 125) | 0.55 | 0.40 | 0.14 | simplified sprays |
| Face and hair (340 190 350 290) | 0.35 | 0.30 | 0.16 | Stylized hard region |

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, has a viewBox, holds no text, fonts, rasters or outside references | verify_svg.py | automated |
| 2 | Every countable feature has the count above | verify_svg.py --features | automated |
| 3 | Whole card meets its thresholds | compare.py | automated |
| 4 | Each region meets its thresholds | compare.py --region | automated |
| 5 | Both indices read "K" with a heart below, the bottom one turned a half turn | read the sheet | Observed |
| 6 | Nothing is clipped by the card edge; the rotated half joins the upright half without a gap | read the sheet at 2 sizes | Observed |
| 7 | Renders in Chrome at 964x1475 and 482x738 with a transparent background | render.sh | automated |
| 8 | User approves the look | user message | not given (DRAFT) |

# Joker card spec
Status: DRAFT (look not approved by the user; the user could not be reached. Every choice marked Default is mine.)

## Subject
The Joker card (printed "JOKER", king on a penny-farthing-style bicycle, "808" milestone, two US monograms) from the Big Bicycle 8082 Jumbo deck.

| Candidate | Fully visible? | Note |
|---|---|---|
| Ace of Spades ("BIG BICYCLE 8082", big spade, "JUMBO SIZE", "THE U.S. PLAYING CARD CO. / CINCINNATI, U.S.A.", "B 2252"), left front | No | Its right edge is covered by the Joker, and the spade/medallion is dense |
| Joker, right front | Yes (all four edges and corners, all artwork, all text) | |
| King of Hearts, right (K, heart, face) | No | Cut off by the frame and covered by the Joker |
| Fan of ~30 cards behind | No | Only index corners show |

Chosen: the Joker. Reason: it is the only card with all four edges and every region on screen.
Crop box (corners of the rounded card in reference/original.png, TL, TR, BR, BL): (692,626) (1255,646) (1288,1535) (682,1525). Straightened by perspective warp to 600 x 916 (`source/crop_reference.py`) -> reference/cropped.png.

## Use
Default (no answer): web hero/inline illustration. SVG viewBox 600 x 916. PNGs at 300x458, 600x916, 1200x1832. Transparent background outside the card: yes (PNG rendered transparent; compare flattens on white).

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Card | rounded rectangle, paper fill, thin edge | no | Faithful | Default |
| Lettering | "JOKER" with swash J curl, tilted about 4 degrees | yes (hand lettering) | Faithful, drawn from parameters | Default |
| Monograms | two "US" corner marks, the second a half turn from the first | yes (interlocked letters) | Stylized: two stems, serifs, crossbar, S, bottom U | Default |
| King and bicycle | crowned king in puffed sleeves with spades, striped vest and trousers, riding a bicycle | yes (face, engraving, hatching) | Stylized (skill default): bold shapes, a handful of hatch strokes, face reduced to eye, nose, moustache, beard | Default |
| Ground | grass tufts and ground hatching | yes (hatching) | Stylized: a few strokes per tuft | Default |
| Milestone | block with "808" | no | Faithful | Default |

## Text
| Text | Where |
|---|---|
| JOKER | upper middle, tilted, outlines only |
| 808 | milestone front face, lower right |
No other printed words. The monogram is a mark, not words.

## Countable features
| Feature (data-feature) | Count in reference | Basis |
|---|---|---|
| letter | 5 (J O K E R) | Counted on reference/cropped.png |
| monogram | 2 | Counted on reference/cropped.png |
| sleeve_spade | 6 (3 on each puffed sleeve) | Counted on reference/cropped.png (zoom of the king) |
| wheel | 2 | Counted on reference/cropped.png |
| milestone_digit | 3 (8, 0, 8) | Counted on reference/cropped.png |
| crown_peak | 3 | Estimated |
| spoke_front | 28 | Estimated (spokes too fine to count with certainty) |
| spoke_rear | 24 | Estimated |

Rows marked Estimated are not evidence that the drawing matches the reference.

## Colors
Sampled from reference/cropped.png, mean of box (x,y,w,h):
- paper: (219,213,189) at (20,400,40,100); (215,210,186) at (200,800,100,80); (198,193,173) at (400,260,100,100) (shaded); (209,204,180) at (300,20,100,40). Card color = mean of these, #d4ceb4.
- ink: darkest 1 percent of pixels average (6,4,1). Ink = #0a0805.
No red or other colors on this card.

## Thresholds (set before drawing)
| Region (x y w h in the 600x916 render) | ink_iou >= | edge_f >= | color_diff <= |
|---|---|---|---|
| Whole card | 0.55 | 0.30 | 0.08 |
| Lettering 70 95 400 160 | 0.60 | 0.40 | 0.12 |
| Monograms top-left 5 25 80 165 | 0.50 | 0.35 | 0.12 |
| King and bicycle, stylized 60 225 400 520 | 0.40 | 0.25 | 0.12 |
Reason for the lowered values: engraved and photographic references reached 0.36 to 0.58 in the skill's trial runs (reference/verification.md). The reference is a photo with lighting and paper texture, so edge_f cannot reach flat-logo numbers.

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, has viewBox, no text, no font-family, self-contained | verify_svg.py | Tool |
| 2 | Counts match the table | verify_svg.py --features | Tool (Counted rows) / not evidence (Estimated rows) |
| 3 | Renders in Chrome at 3 sizes | render.sh | Tool |
| 4 | Whole card and each region meet the thresholds | compare.py (--region) | Tool |
| 5 | JOKER reads as JOKER, nothing clipped, king and bicycle readable | Sheet | Observed |
| 6 | User approves the look | not given | DRAFT |

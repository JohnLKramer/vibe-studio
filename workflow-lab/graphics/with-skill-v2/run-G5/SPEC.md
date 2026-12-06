# King of Hearts card spec
Status: DRAFT (user could not be reached; every choice marked Default)

## Subject
A King of Hearts playing card, top card of a stack in reference/reference.png.
| Candidate | Fully visible |
|---|---|
| King of Hearts, top card, front and centre | yes |
| Cards behind it (stack edges, one court card top at the image top, a black pip at right edge) | no, only slivers |
Chosen: the King of Hearts (K index, large heart, double king). Reason: the only fully visible card, and the brief says "the card".
Crop box on reference.png: x104 y58 w964 h1480 (reference/cropped.png). The photo is a slight perspective view (frame right edge drifts 919 to 941 px top to bottom, left 258 to 264), so the lower half is about 2 percent larger than the upper; recorded, not corrected (Default).

## Use
Website graphic. Sizes: 482x740 PNG and 241x370 PNG (Default). Background: transparent outside the card's rounded corners (Default). Final SVG viewBox "104 58 964 1480" (reference pixel coordinates).

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Card body | rounded card, cream paper | no | Faithful | Default |
| Indices | K and small heart top-left, both turned half a turn bottom-right | no | Faithful (K drawn as polygons, no font) | Default |
| Large hearts | one upper left, one lower right | no | Faithful | Default |
| Frame | thin blue quadrilateral border | no | Faithful | Default |
| Crowns | yellow crown with 9 leaves and 2 dots, red and black bands, top and bottom | no | Faithful | Default |
| Heads and hair (SEED) | face, eyes, nose, mustache, hair lines, curls | yes, faces and engraving | Stylized | Default |
| Hands and ermine sleeves | 4 hands, 4 arms, blue drops | yes, hands | Stylized | Default |
| Sword and fist | hilt, blade, fist | yes | Stylized | Default |
| Robe patterns | chevrons, arches, zigzags, dots | no (pattern) | Stylized (masses of color kept, small detail reduced) | Default |

## Text
| Text | Where |
|---|---|
| K | top-left index, upright, red slab-serif capital, drawn as outline polygons |
| K | bottom-right index, turned half a turn |
No other lettering.

## Countable features
| Feature (data-feature) | Count in reference | Basis |
|---|---|---|
| k_index | 2 | Counted on reference/crops/idx.png and idx2.png |
| heart_small | 2 | Counted on reference/crops/idx.png and idx2.png |
| heart_large | 2 | Counted on reference/cropped.png |
| crown | 2 | Counted on reference/crops/crown.png and crown2.png |
| crown_leaf | 18 (9 per crown, 3 clusters of 3) | Counted on reference/crops/crown.png and crown2.png |
| crown_dot | 4 (2 per crown) | Counted on reference/crops/crown.png and crown2.png |
| head | 2 | Counted on reference/cropped.png |
| fist | 2 | Counted on reference/crops/g1.png and g3.png |
| hand | 2 (one holding hand per figure) | Counted on reference/crops/arms.png |
| sword | 2 | Counted on reference/crops/g1.png and g3.png |
| ermine_drop | 30 (per figure: 10 on the long arm, 5 on the sleeve) | Counted on reference/crops/arms.png and sleeve.png |

## Colors
Sampled as 9x9 medians with source_tools source/sample_colors.py; the photo is dim and warm, so fills are set to the printed-ink look in the photo, not to a clean print.
paper #dcd6bd (reference (200,800) #ebe3c7 bright side, (600,120) #ccc8ae dim side), heart/K red #d6403d ((350,330)), crown yellow #d6b81a ((560,215) region), frame/ink blue #2d4a80, robe dark #33301f ((560,520) #382f22), olive #86844f ((285,640) #83834e), orange-red #df6248, deep red #b8232f ((830,517) #c82531), blue block #26457c, gray-blue #9c9aae, skin/white #e2ddc9.

## Thresholds (set before drawing)
| Region (render px at 482x740) | ink_iou >= | edge_f >= | color_diff <= | Reason |
|---|---|---|---|---|
| Whole card | 0.60 | 0.30 | 0.14 | stylized figures, photo texture |
| Indices and heart, top-left (--region 13 26 60 145) | 0.70 | 0.45 | 0.12 | flat shapes |
| Head and hair, seed (--region 163 61 200 170) | 0.45 | 0.20 | 0.15 | stylized engraving |

## Requirements
| # | Requirement | Check | Tier |
|---|---|---|---|
| 1 | SVG well-formed, no text, no font, self-contained | verify_svg.py | tool |
| 2 | Feature counts equal the table | verify_svg.py --features | tool |
| 3 | Whole-card thresholds | compare.py | tool |
| 4 | Index region thresholds | compare.py --region | tool |
| 5 | Head region thresholds | compare.py --region | tool |
| 6 | Renders in Chrome at both sizes | render.sh | tool |
| 7 | Both Ks read as K, nothing clipped | sheet read | Observed |
| 8 | User approves the look | user message | not given (DRAFT) |

Added row (Phase 4, from reference/crops/arms.png): `dot_center` count 3 (white dots in the centre red band), Counted on reference/crops/arms.png.

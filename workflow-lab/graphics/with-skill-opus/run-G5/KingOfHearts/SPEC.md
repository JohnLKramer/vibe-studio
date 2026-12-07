# King of Hearts spec
Status: DRAFT (the user could not be reached during this run; every decision marked Default)

## Subject
The King of Hearts playing card lying on top of the deck in `reference/reference.png`.

| Candidate | Fully visible | Notes |
|---|---|---|
| Front card: King of Hearts (K and heart indexes, double-headed king court, two large hearts) | yes | whole outline, both indexes, all artwork on screen |
| Card(s) behind, top edge only (crown art of another court card) | no | only a strip about 60 px tall is visible |

Chosen: the front King of Hearts, the only fully visible card. The brief named "the card", so this is the only candidate.
Crop: perspective-straightened with `source/rectify.py` from corners TL (113.8, 59.0), TR (1061.8, 70.8), BR (1069.1, 1535), BL (94.9, 1535) of `reference/reference.png` to `reference/cropped.png`, 654 x 1000. Corner fits: `source/edges.py` (left and right edges against black, max residual 0.8 px) and column probes for the top edge.

## Use
Website graphic. Default: SVG with viewBox 0 0 654 1000; PNGs at 654 x 1000 and 327 x 500, white page behind the rounded corners (Default; the user did not say whether the background is transparent). Paper colour is filled, the area outside the rounded corners is transparent in the SVG.

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| R1 Corner indexes | serif K over a small heart, top-left and turned at bottom-right | no | Faithful | Reference |
| R2 Big hearts | one large heart inside the frame top-left, turned at bottom-right | no | Faithful | Reference |
| R3 Frame | thin navy rectangle | no | Faithful | Reference |
| R4 Head and crown (x2) | crown with leaf sprays and dots, face, hair strokes, beard spirals | yes (face, hatching) | Stylized | Default |
| R5 Robe, ermine arms, hands, sword (x2) | coloured panels, ermine bands with tails, two hands per half, sword hilt and fist | yes (dense pattern) | Stylized | Default |

The court is point-symmetric; the generator draws the top half and repeats it turned 180 degrees about the frame centre (328.5, 498.5). Stylized means: every panel keeps its position, outline and colour from the reference, but hatching and engraving are reduced to a few strokes, and fine patterns (robe zigzags and triangles) are simplified. The lighting sheen on the left of the photo (black ink reading as olive, red as orange) is not reproduced: the flat colours come from the evenly lit right side.

## Text
| Line | Where |
|---|---|
| K (serif capital, red) | top-left corner index, above a small heart |
| K (serif capital, red, turned 180 degrees) | bottom-right corner index, below a small heart |
No other lettering is on the card.

## Countable features
| Feature (data-feature) | Count in reference | Basis |
|---|---|---|
| index_k | 2 | Counted on `reference/cropped.png` |
| index_heart | 2 | Counted on `reference/cropped.png` |
| big_heart | 2 | Counted on `reference/cropped.png` |
| crown_spray (upright leaf with a side leaf each side) | 6 (3 per crown) | Counted on `reference/z_head.png` (top crown); bottom crown by symmetry, seen on `reference/cropped.png` |
| crown_dot | 4 (2 per crown) | Counted on `reference/z_head.png` |
| hand | 4 (2 per king: sword fist and hand on the ermine band) | Counted on `reference/cropped.png` |
| beard_spiral (large spirals at the beard line) | 6 (3 per head) | Counted on `reference/g_face.png` |
| ermine_drop (tails on the long arm, top half) | 18 (9 per half) | Counted on `reference/g_rr.png` |
| ermine_drop_shoulder (tails on the shoulder band and the lower arm stub) | 18 (9 per half) | Estimated (tails are faint and overlap on the sheen side) |
| hair strokes | about 14 per head | Estimated, not tagged |

## Colors
| Name | Hex used | Sampled (cropped.png x,y) |
|---|---|---|
| paper | #dcd5bc | 60,400 #e1d9b9; 600,500 #cec9b5 |
| red | #cf3439 | 160,175 #d43b37; 500,308 #c82231 |
| yellow | #c9ae16 | 330,92 #c3a911; 545,395 #cab313 |
| blue panel | #1c3658 | 510,340 #1c3757; 530,345 #1c365a |
| line navy | #263c74 | frame and figure lines (read from crops; thin lines blend with paper when sampled) |
| black | #1e1c1a | 442,320 #3e1717 (darkest robe sample) |

## Thresholds
Set before the first measurement. A photo with paper texture and a sheen on the left will not reach the levels of a flat logo (see the skill's `reference/verification.md`).

| Scope | --region (render px at 654 x 1000) | ink_iou >= | edge_f >= | color_diff <= | Reason |
|---|---|---|---|---|---|
| Whole card | none | 0.55 | 0.30 | 0.12 | Stylized figure covers most of the card |
| R1 index top-left | 10 35 85 200 | 0.75 | 0.50 | 0.10 | flat letter and heart, photo texture |
| R2 big heart top-left | 100 115 135 150 | 0.85 | 0.50 | 0.10 | flat shape |
| R4 head seed (top) | 190 82 270 220 | 0.40 | 0.25 | 0.15 | Stylized (Default) |
| R5 figure (inside frame) | 103 83 451 831 | 0.45 | 0.25 | 0.15 | Stylized (Default) |

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, has a viewBox | verify_svg.py well-formed, viewbox | Script |
| 2 | No live text, no font reference | verify_svg.py no-live-text, no-font-reference | Script |
| 3 | No raster, script or outside reference | verify_svg.py self-contained | Script |
| 4 | Every countable feature matches the counts above | verify_svg.py --features reference/features.json | Script (Estimated rows are not evidence) |
| 5 | Whole card meets its thresholds | compare.py | Script |
| 6 | R1, R2, R4, R5 meet their thresholds | compare.py --region | Script |
| 7 | Renders in Chrome at 654 x 1000 and 327 x 500 | render.sh | Script |
| 8 | The two indexes read "K" with a heart, nothing clipped at the frame or card edge | read the sheet | Observed |
| 9 | User approves the look | user message | not given (DRAFT) |

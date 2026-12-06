# Company globe logo spec
Status: DRAFT (user not reachable; every choice marked Default)

## Subject
A company logo: blue globe with white continents, three tapered cyan arcs on its right and bottom, and the word COMPANY below. Only one candidate in the image.
Excluded from the subject: the baked-in grey/white checkerboard (fake transparency) and the "Designed by Pngtree" watermark (not part of the logo). Default.
Crop box in reference (x0,y0,x1,y1): 60,35,300,305 (240x270).

## Use
Website logo. PNG sizes: 240x270, 480x540, 960x1080. Background transparent: yes (Default; the checkerboard in the reference stands for transparency). Comparison renders are flattened on white.

## Regions
| Region | Contents | Hard region? | Decision | Source |
|---|---|---|---|---|
| Globe disc | blue circle, centre ~(171,142.5), r ~66.5 in reference px | no | Faithful | Reference |
| Continents | white land: North America, South America, Africa, Eurasia, UK island; Mediterranean as blue sea | yes (map art) | Stylized: smooth hand-placed outlines, same placement and proportions, no fine coastline detail | Default |
| Arcs | three tapered crescents, light cyan inner, cyan middle, dark teal outer | no | Faithful | Reference |
| Wordmark | COMPANY, thin sans caps, x 79..284, y 260..295, drawn as stroked outlines | no | Faithful in layout, letters drawn by hand | Reference |

## Text
| Text | Where |
|---|---|
| COMPANY | below the globe, centred near x=181 |
Watermark text is left out (Default).

## Countable features
| Feature | Count in reference | How counted |
|---|---|---|
| arc | 3 | reference/original.png, 4x crop of the globe |
| letter | 7 (C O M P A N Y) | 4x crop of the wordmark |
| continent | 5 white land shapes (north-america, south-america, africa, eurasia, uk) | 4x crop of the globe |

## Colors (sampled, reference px)
disc #60AEFF at (150,150); arc inner #5DCBE4 at (190,60); arc middle #39CFF4 at (260,120); arc outer #2085AA (darkest of 265..290,100..200); text ~#2B64C4 (darkest sampled 30,64,116 is anti-alias blend, so the saturated blue is used).

## Thresholds (set before drawing)
ink_iou >= 0.80 | edge_f >= 0.45 | color_diff <= 0.06
Lowered from the usual 0.85 / 0.60 because the continents are stylized and the reference is a blurry upscaled raster with JPEG-like noise, whose thin text edges will not match line for line.

## Requirements
| # | Requirement | Check | Evidence tier |
|---|---|---|---|
| 1 | SVG parses, no text/image/font-family | verify_svg.py | tool |
| 2 | 3 arcs, 7 letters, 5 continents | verify_svg.py --features | tool |
| 3 | Renders in Chrome at three sizes | render.sh | tool |
| 4 | ink_iou, edge_f, color_diff meet thresholds | compare.py | tool |
| 5 | Wordmark reads COMPANY; nothing clipped; no checkerboard or watermark | sheet read | Observed |
| 6 | Critic summary | fresh agent, if available | advice |
| 7 | User approves the look | user message | not given (DRAFT) |

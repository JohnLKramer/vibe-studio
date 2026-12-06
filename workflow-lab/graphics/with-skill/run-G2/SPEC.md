# Angel spec
Status: DRAFT (look not approved)

## Subject
Lettering logo "angel" with two wings, five diamonds, sparkles, drips. Whole image is the subject; crop = full image (reference/cropped.png).
## Use
Website logo. 495x360 and 990x720 PNG, transparent background (Default).
## Regions
| Region | Contents | Hard? | Decision | Source |
|---|---|---|---|---|
| Lettering | 5 bubble letters, black extrusion, inner line, cracks | yes | Stylized (stroked centre lines) | Default |
| Wings | 2 wings, 8 feathers each | yes | Stylized | Default |
| Ornaments | diamonds, sparkles, dots, splash, drips | no | Reference | Default |
## Text
"angel" (lowercase a n g e, capital L), drawn as paths.
## Countable features (counted by eye from reference/reference.png; feathers are approximate)
letter 5, diamond 5, sparkle 7, dot 6, drip 6, feather 16
## Colors
Black #000000, white #ffffff (reference is two-tone; checked visually, not sampled per pixel).
## Thresholds (set before the first measurement)
ink_iou >= 0.75 | edge_f >= 0.40 | color_diff <= 0.12
## Requirements
Parses, no live text, features counts match, thresholds met, user approves the look.

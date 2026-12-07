# King of Hearts verification

Preflight (`bash scripts/preflight.sh`, copied):
```
uv: /opt/homebrew/bin/uv (uv 0.10.7 (Homebrew 2026-02-27))
chrome: /Applications/Google Chrome.app/Contents/MacOS/Google Chrome (Google Chrome 158.0.8127.108 )
fonttools: 4.69.1
pillow: 13.0.0
numpy: 2.5.5
preflight: all tools present
```
OS: macOS 26.6.2 (25G83). Date: 2026-12-06.
SVG: `king-of-hearts.svg`, copied from `versions/KingOfHearts_V7/`. Last edit to the generator: V7, the rotated
half's clip polygon offset 1.5 px across the seam (`clip_polygon(1.5)`). Every check below was run on V7 after
that edit by `bash source/check.sh versions/KingOfHearts_V7`; the whole-card sheet and region sheets in
`specimens/` are copies of V7's.

Phase 3 seed (face and hair) approval: not approved (DRAFT). The user could not be reached.

## Checks on V7

| Check id | Input or action | Expected | Actual (copied) | Result |
|---|---|---|---|---|
| well-formed | verify_svg.py king-of-hearts.svg | root element is svg | svg | PASS |
| viewbox | same | viewBox with positive width and height | 0 0 964 1475 | PASS |
| no-live-text | same | no text elements | none | PASS |
| no-font-reference | same | no font-family | none | PASS |
| self-contained | same | no raster, script, or outside reference | none | PASS |
| features:index-k | --features features.json | 2 | 2 | PASS |
| features:index-heart | same | 2 | 2 | PASS |
| features:pip | same | 2 | 2 | PASS |
| features:crown-spray | same | 8 | 8 | PASS |
| features:crown-dot | same | 6 | 6 | PASS |
| features:drop-sleeve | same | 10 | 10 | PASS |
| features:drop-stole | same | 20 | 20 | PASS |
| features:curl | same | 8 | 8 | PASS |
| features:eye | same | 4 | 4 | PASS |
| features:hand | same | 4 | 4 | PASS |
| features:finger | same | 8 | 8 | PASS |
| features:robe-dot | same | 8 | 8 | PASS |
| features:white-chevron | same | 4 | 4 | PASS |
| features:sword | same | 2 | 2 | PASS |
| render-964 | render.sh king-of-hearts.svg 964 1475 transparent | PNG 964x1475 RGBA, corner alpha 0 | (964, 1475) RGBA corner alpha 0 centre alpha 255 | PASS |
| render-482 | render.sh king-of-hearts.svg 482 738 transparent | PNG 482x738 RGBA, corner alpha 0 | (482, 738) RGBA corner alpha 0 | PASS |
| compare-whole | compare.py reference/cropped.png king-of-hearts.png | ink_iou >= 0.50, edge_f >= 0.40, color_diff <= 0.14 | ink_iou 0.3956, edge_f 0.657, color_diff 0.1898; failed ["ink_iou","color_diff"] | FAIL |
| compare-index | --region 20 50 140 300 | ink_iou >= 0.60, edge_f >= 0.45, color_diff <= 0.12 | ink_iou 0.7398, edge_f 0.6724, color_diff 0.09; failed [] | PASS |
| compare-heart | --region 160 160 190 230 | ink_iou >= 0.75, edge_f >= 0.50, color_diff <= 0.12 | ink_iou 0.8173, edge_f 0.5179, color_diff 0.103; failed [] | PASS |
| compare-crown | --region 270 105 440 125 | ink_iou >= 0.55, edge_f >= 0.40, color_diff <= 0.14 | ink_iou 0.4137, edge_f 0.8064, color_diff 0.2304; failed ["ink_iou","color_diff"] | FAIL |
| compare-face | --region 340 190 350 290 | ink_iou >= 0.35, edge_f >= 0.30, color_diff <= 0.16 | ink_iou 0.2786, edge_f 0.8364, color_diff 0.2802; failed ["ink_iou","color_diff"] | FAIL |
| text reads | specimens/sheet.png, both corners | "K" over a heart, bottom one turned a half turn | both indices read K with a heart; bottom one rotated | Observed |
| nothing clipped | specimens/sheet.png and king-of-hearts-482.png | no shape cut by the card edge; halves join | nothing cut by the card edge; halves join; a 1 px hairline on the diagonal seam (defect 3) | Observed |
| other renderers | not used | - | only Chrome via render.sh was used | - |

## Version history (whole card / crown / face ink_iou)

| Version | Change | whole | crown | face | index | heart |
|---|---|---|---|---|---|---|
| V1 | first full draw | 0.4216 | 0.4593 | 0.3021 | 0.5902 | 0.8132 |
| V2 | lighter paper, bowed crown, more hatching, robe more yellow and black | 0.3867 | 0.3692 | 0.2585 | 0.5902 | 0.8037 |
| V3 | crown sag 6 px, hatching spread, heart reshaped, nostril untagged | 0.3897 | 0.4308 | 0.3150 | 0.5807 | 0.7128 |
| V4 | heart, K and index heart from measured boxes; face widened, features moved right; crown stripes lower | 0.3949 | 0.4137 | 0.2786 | 0.7398 | 0.8173 |
| V5 | red cover stroke under the seam | 0.3950 | same | same | same | same |
| V6 | yellow cover on the central seam segment; fist narrowed, pommel visible | 0.3956 | same | same | same | same |
| V7 | cover strokes removed; rotated half's clip overlaps the seam by 1.5 px | 0.3956 | 0.4137 | 0.2786 | 0.7398 | 0.8173 |

Repair rounds used: crown 3 (V2, V3, V4), face 3 (V2, V3, V4), heart 2 (V3, V4), index 1 (V4), robe 1 (V2),
seam 3 (V5, V6, V7), sword 1 (V6). Whole card: the same rounds; no further region had a change that would move it.

## Defect list

| # | Defect | Seen by | Disposition | Evidence |
|---|---|---|---|---|
| 1 | Crown region below threshold: sprays and scallops simplified, band proportions differ | sheet, me, critic ("crown is dark feather/leaf clusters on yellow") | Unfixed at repair limit: crown, ink_iou 0.4137 vs 0.55, color_diff 0.2304 vs 0.14 | specimens/sheet_crown.png |
| 2 | Face region below threshold: eyes, brows, beard and hatching are a stylized reading, not the engraving | sheet, me, critic | Unfixed at repair limit: face, ink_iou 0.2786 vs 0.35, color_diff 0.2802 vs 0.16 | specimens/sheet_face.png; SPEC row "Face and hair" is Stylized, but the lowered threshold was still missed |
| 3 | 1 px hairline along the diagonal seam segment from (508, 654) through the centre to (465, 810) at 964 px; not visible at 482 px | me (seam_zoom.png) | Unfixed at repair limit: seam, visual, 1 px hairline vs none. Cause found after round 3: the robe base polygon in `robe()` has vertices exactly on the boundary, so its own anti-aliased edge leaves the gap; the clip overlap in V7 cannot cover it. Fix for the next revision: extend that polygon 3 px past the boundary (the clip trims it). | specimens/seam_zoom.png (diagonal), specimens/seam_zoom_left.png (horizontal part, no seam) |
| 4 | Whole card below threshold | compare | Unfixed at repair limit: whole card, ink_iou 0.3956 vs 0.50, color_diff 0.1898 vs 0.14. Driven by defects 1, 2 and the stylized robe (row 7). | specimens/sheet.png |
| 5 | Sword handle and pommel hidden behind the fist (critic: "no crossguard, no blade") | critic, me | Fixed in V6 (fist narrowed, pommel moved to x 810). The blade and crossguard were present in every version: see specimens/critic_check_sword.png for V7. | specimens/critic_check_sword.png |
| 6 | Critic: "hands are rounded blobs with no finger lines" | critic | Rejected: the open hand has 4 finger strokes and a thumb stroke (features:finger = 8 PASS); visible in specimens/critic_check_hand.png | specimens/critic_check_hand.png |
| 7 | Robe pattern differs from the reference (critic: "vertical stripes, scattered triangles/dots; reference has concentric arcs") | critic, me | Allowed by SPEC row "Robe" (Stylized) | SPEC.md Regions |
| 8 | Critic: "left strip about 20 drops, right about 12; 5 chevrons each cuff" | critic | Rejected: counts on the reference are 10 drops per stole, 5 per sleeve, 2 white chevrons per cuff (SPEC.md, counted on crops); the render has exactly those counts (features rows PASS) | SPEC.md Countable features; verify.json |
| 9 | Critic: "render background is beige, reference is white" | critic | Rejected: the reference paper samples #ddd5b8 at (90, 500) and #cdc9b5 at (880, 900); the render paper is #e2dbc0, lighter than both | SPEC.md Colors |
| 10 | Critic: "top-left heart larger and lower; K thicker serifs" | critic | Rejected for the heart: V4 heart is drawn to the measured red-pixel box x 165-344, y 178-376 and the region passes (ink_iou 0.8173). Serif weight: Allowed, the K is a measured redraw, not a font (index region passes, ink_iou 0.7398) | specimens/sheet_heart.png, specimens/sheet_index.png |
| 11 | Critic: "hair only on the right side; left side bare" | critic | Rejected: the reference mane is on the right only; the left has thin strands and a temple curl, which the render has | reference/crops/z_hair.png |
| 12 | Critic: "visible horizontal break at mid-card; stripes do not align across halves" | critic | Rejected as stated: the boundary is point-symmetric and the horizontal part shows no seam (seam_zoom_left.png). The diagonal hairline is defect 3. | specimens/seam_zoom_left.png |
| 13 | Dark photo background in the reference crop's corners vs transparent corners in the render | compare sheet | Rejected: a property of the photo, not of the card | reference/cropped.png corners |

## Critic

A fresh subagent was given only reference/cropped.png and king-of-hearts.png (the V5 render at the time) and
asked for differences in under 150 words. Its summary, verbatim, is the list behind defects 1, 2, 5 to 12.
What changed because of it: defect 5 (fist narrowed, pommel visible) in V6. Its other findings were tested
against the reference and rejected or allowed as recorded above; its advice is not approval.

## User approves the look

Not given (DRAFT). The user could not be reached during this run.

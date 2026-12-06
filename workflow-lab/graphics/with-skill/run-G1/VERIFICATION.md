# Verification
Preflight: uv 0.10.7, Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5 (all present). OS: macOS (Darwin 25.6.0). Date: 2026-12-05.
File checked: company-globe.svg (identical to versions/Company_Globe_V10/company-globe.svg). Last edit: Mediterranean outline thinned (V10). All checks below were rerun on V10 by source/build.sh.
Sheet: specimens/sheet.png (reference | render | difference).

| Check id | Input or action | Expected | Actual (copied) | PASS/FAIL/Observed |
|---|---|---|---|---|
| well-formed | company-globe.svg | root element is svg | svg | PASS |
| viewbox | company-globe.svg | viewBox with positive width and height | 60 35 240 270 | PASS |
| no-live-text | company-globe.svg | no text elements | none | PASS |
| no-font-reference | company-globe.svg | no font-family | none | PASS |
| self-contained | company-globe.svg | no raster, script, or outside reference | none | PASS |
| features:arc | company-globe.svg | 3 | 3 | PASS |
| features:continent | company-globe.svg | 5 | 5 | PASS |
| features:letter | company-globe.svg | 7 | 7 | PASS |
| compare ink_iou | cropped.png vs 480x540 render | >= 0.80 | 0.8054 | PASS |
| compare edge_f | same | >= 0.45 | 0.919 | PASS |
| compare color_diff | same | <= 0.06 | 0.0303 | PASS |
| render | render.sh at 240x270, 480x540, 960x1080, transparent | PNGs of exact size | sizes (240,270),(480,540),(960,1080), RGBA | PASS |
| text words | read sheet.png | letters read COMPANY | reads COMPANY | Observed (self-review) |
| clipping, checkerboard, watermark | read sheet.png | none | none seen | Observed (self-review) |
| continent look | read sheet.png | stylized, same placement | placement and proportions close; coastlines smooth and simplified; Mediterranean is a simple blob | Observed (stylized by decision) |

Thresholds were fixed in SPEC.md before drawing and not changed. ink_iou went 0.716 (V1) to 0.805 (V10). The margin over 0.80 is small.
Other renderers: not used.

## Critic (fresh agent, given reference and render only)
Summary: said continents are less detailed (thin South America, narrow Eurasia, single-wedge Africa), edges rough, globe "lower", arcs "heavier" with a fourth bottom arc, text larger with splayed Y.
What changed: nothing. The detail point is the Stylized decision. Arc weights and positions were measured from reference pixels (polar tables in the generator) and the reference has three arcs, not four: the "bottom arc" is the lower end of the third arc. Text extents were measured from reference column runs. The lower globe and splayed Y claims do not match the difference image. The critic's findings are advice, not approval.

## User approves the look
not given (DRAFT)

# Verification (SVG: king-of-hearts.svg = versions/KingOfHearts_V5; last edit: paper gradient and red tint)
Preflight: uv: /opt/homebrew/bin/uv (uv 0.10.7 (Homebrew 2026-02-27));chrome: /Applications/Google Chrome.app/Contents/MacOS/Google Chrome (Google Chrome 158.0.8127.108 );fonttools: 4.69.1;pillow: 13.0.0;numpy: 2.5.5;preflight: all tools present;. OS Darwin 25.6.0. Date 2026-12-05.

| Check | Input | Expected | Actual | Result |
|---|---|---|---|---|
| verify_svg all | V5 svg + features.json | 15 rows PASS | 15 PASS, 0 FAIL (no text, no font, no raster; counts bar-dot 3, crown-dot 4, crown-leaf 18, curl 10, ermine-drop 28, finger-line 14, hair-strand 26, index-heart 2, pip-heart 2, robe-dot 6) | PASS |
| Chrome render 954x1473 and 477x737 | render.sh | PNG written | both written | PASS |
| compare whole card | cropped.png vs V5 png | ink_iou>=0.60, edge_f>=0.20, color_diff<=0.13 | ink_iou 0.4656, edge_f 0.615, color_diff 0.1443 | FAIL (ink_iou, color_diff) |
| compare index region x20..150,y50..340 | crops | ink_iou>=0.70, edge_f>=0.30, color_diff<=0.10 | 0.6719, 0.6066, 0.0756 | FAIL (ink_iou) |
| compare 477 render | cropped vs 477 png (no thresholds) | report | 0.4786, 0.8273, 0.1406 | Observed |
| Counts vs reference | SPEC table | drop and finger counts are estimates | generator count equals spec, but the spec counts are estimates | Observed |
| K reads as K, halves present and turned, nothing clipped | specimens/sheet.png | yes | yes | Observed (self-review) |
| Figure reads as king | sheet | yes | crown, sword, hands, sleeves present but crude | Observed (self-review) |

Thresholds were set in SPEC.md before the first measurement and not changed. Earlier versions V2 to V4 measured ink_iou about 0.464 and color_diff 0.155 to 0.160. The remaining ink_iou gap is mostly fine hatching and robe pattern detail in the stylized region; color_diff is mostly the robe (0.23 there).

Critic (fresh agent, reference and render only), summary: costume replaced by flat blocks with a hard mid seam and stray rectangles; faces simplified; sword a thin squiggle with a loose dot and a detached gray wedge; sleeves plain with fewer, larger drops; crown simplified; background gradient and slightly skewed frame; hearts and K roughly match. Changed because of it: nothing yet. These are listed as unfixed defects in README.md; the critic's findings are advice, not approval.

User approves the look: not given (DRAFT)

# Verification
Tools (reference/preflight.txt): uv 0.10.7, Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5. macOS Darwin 25.6.0, 2026-12-05.
File: king-of-hearts.svg (= versions/KingOfHearts_V12/king-of-hearts.svg). Last edit: V12 (crown yellow per half). Sheet and PNGs rendered after that edit. Versions V1-V11 kept (V11 and earlier are the failed or superseded builds).

| Check id | Input | Expected | Actual | Result |
|---|---|---|---|---|
| verify_svg all (well-formed, viewBox, no-live-text, no-font-reference, self-contained) | king-of-hearts.svg | 5 PASS | 5 PASS (versions/KingOfHearts_V12/verify.json) | PASS |
| features | features.json | k_index 2, heart_small 2, heart_large 2, crown 2, crown_leaf 18, crown_dot 4, head 2, fist 2, hand 2, sword 2, ermine_drop 30, dot_center 3 | all equal (12 rows PASS) | PASS |
| render | render.sh 482x740 and 241x370 transparent | PNGs written | both written | PASS |
| whole card ink_iou >= 0.60 | compare.py | >= 0.60 | 0.5594 | FAIL |
| whole card edge_f >= 0.30 | compare.py | >= 0.30 | 0.877 | PASS |
| whole card color_diff <= 0.14 | compare.py | <= 0.14 | 0.1221 | PASS |
| index region ink_iou / edge_f / color_diff (13 26 60 145) | compare.py --region | >= 0.70 / >= 0.45 / <= 0.12 | 0.7858 / 0.9195 / 0.0448 | PASS |
| head region ink_iou (163 61 200 170) | compare.py --region | >= 0.45 | 0.3247 | FAIL |
| head region edge_f | | >= 0.20 | 0.9699 | PASS |
| head region color_diff | | <= 0.15 | 0.1921 | FAIL |
| K letters read as K, nothing clipped | specimens/sheet.png | yes | yes, both Ks readable, frame not clipped | Observed (self-review) |
| Count basis | counts read from reference crops | Counted | crown leaves, drops, hearts, Ks counted; all marked Counted in SPEC | Observed |
| Renderer | Chrome only | | no other renderer used | PASS |
| edge_f caveat | | | edge_f is high everywhere because the 3 px tolerance matches dense line work; it is weak evidence | Observed |
| User approves the look | | user message | not given (DRAFT) | not approved |

Phase 3 seed approval: not approved (DRAFT). The head was drawn first as the seed (V1), then the whole card.

## Critic (fresh agent, reference and render only)
Summary: beige ground and muddy robe with a mid-height colour band; king smaller and squashed; flat face and crude nose/mouth; blue hatching in beard; thin sword, missing guard/pommel, blocky fist; fewer drops; plain hands; robe patterns generic; lower half not a true copy, sword on wrong side; thin skewed frame; blocky Ks and small, misplaced hearts; simplified crown bands.
Changed because of it: nothing in the drawing (each finding tested below, see rows). It said the work was a rough, stylized copy; that is true.

## Defect list
| Defect | Seen by | Disposition | Evidence |
|---|---|---|---|
| Horizontal colour seam at y=789 in the robe, muddy olive/lavender patches | sheet, me, critic | Unfixed at repair limit | robe region, whole-card ink_iou 0.5594 vs 0.60 |
| Ground looks beige | critic | Rejected: reference paper mean luminance is about 205 (region_stats, paper boxes) and the render paper matches; reference photo is cream-grey, not white | reference/cropped.png |
| King smaller, squashed | critic | Rejected: crown spans x393-795 in reference and render (grid crops g1.png); positions measured | reference/crops/g1.png |
| Flat face, crude nose and mouth | sheet, critic | Allowed by SPEC row "Heads and hair" (Stylized) | SPEC |
| Beard and hair as blue lines, not white strands | critic | Allowed by SPEC row "Heads and hair" | SPEC |
| Thin sword, no guard or pommel detail, boxy fist | sheet, critic | Allowed by SPEC row "Sword and fist" (Stylized; hilt and pommel ring are drawn, thinner than the reference) | SPEC |
| Plain hands | sheet, critic | Allowed by SPEC row "Hands and ermine sleeves" | SPEC |
| Fewer ermine drops | critic | Rejected: 30 counted in reference (arms.png, sleeve.png), 30 in render, features PASS | verify.json |
| Robe patterns generic | sheet, critic | Allowed by SPEC row "Robe patterns" (Stylized) | SPEC |
| Lower half not a true copy, sword on the wrong side | critic | Rejected for the sword: reference lower sword is at left (g3.png), render lower sword is at left; lower half is a half turn with shear and lighter palette by design (reference is lit from the left) | reference/crops/g3.png, sheet.png |
| Frame thin and skewed | critic | Rejected: reference frame measured as a skewed quad (919 to 941 right edge) and drawn so | SPEC Subject |
| K blocky, hearts small or misplaced | critic | Rejected: red-pixel boxes from the reference match the drawn boxes; index region passes (0.7858 / 0.9195 / 0.0448). Large-heart lobe shape differs slightly (cosmetic) | sheet-idx.png |
| Crown bands simplified | critic | Allowed by SPEC row "Crowns"? No: crown is Faithful. Unfixed at repair limit | head region ink_iou 0.3247 vs 0.45 |
| Head region below threshold | measured | Unfixed at repair limit | head ink_iou 0.3247 vs 0.45, color_diff 0.1921 vs 0.15 |

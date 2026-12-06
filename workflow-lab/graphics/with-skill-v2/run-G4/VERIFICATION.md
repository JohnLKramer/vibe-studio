# Verification
Preflight: uv 0.10.7, Google Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5 (preflight.txt). macOS Darwin 25.6.0, 2026-12-05.
File: joker.svg (copy of versions/Joker_V6/joker.svg). Last generator edit: V6 (left sleeve moved inward, wheel tags). All numbers below are from V6.

| Check | Input | Expected | Actual | Result |
|---|---|---|---|---|
| well-formed, viewBox, no-live-text, no-font-reference, self-contained | verify_svg.py joker.svg | all pass | all PASS; viewBox 0 0 600 916 | PASS |
| features letter/monogram/sleeve_spade/wheel/milestone_digit | --features | 5/2/6/2/3 | 5/2/6/2/3 | PASS (Counted rows) |
| features crown_peak, spoke_front, spoke_rear | --features | 3/28/24 | 3/28/24 | PASS but Estimated rows: not evidence |
| render at 300x458, 600x916, 1200x1832 | render.sh transparent | PNG written | joker_300/600/1200.png exist | PASS |
| Whole card | compare.py | ink_iou>=0.55 edge_f>=0.30 color<=0.08 | 0.4031 / 0.8856 / 0.1206 | FAIL (ink_iou, color_diff) |
| Lettering 70 95 400 160 | --region | >=0.60 / >=0.40 / <=0.12 | 0.5531 / 0.8726 / 0.0933 | FAIL (ink_iou) |
| Monogram 5 25 80 165 | --region | >=0.50 / >=0.35 / <=0.12 | 0.4451 / 0.8422 / 0.2055 | FAIL (ink_iou, color_diff) |
| King 60 225 400 520 | --region | >=0.40 / >=0.25 / <=0.12 | 0.372 / 0.9147 / 0.224 | FAIL (ink_iou, color_diff) |
| Sheet read (specimens/sheet.png) | eyes | JOKER reads, nothing clipped, king and bike readable | JOKER, 808, both marks present, nothing clipped | Observed |
| Chrome only renderer | | | no other renderer used | n/a |

Note: edge_f is high everywhere because the photo's noise and dense hatching fill the edge map; it says little here.
Repair rounds: lettering V3, V4, V5 (V2 weights restored, best); monogram V3, V4, V5; king V3, V5, V6. Limit reached.

## Defect list
| Defect | Seen by | Disposition | Evidence |
|---|---|---|---|
| Lettering ink_iou 0.5531 vs 0.60 | sheet | Unfixed at repair limit | lettering, ink_iou, 0.5531 vs 0.60 |
| Monogram ink_iou 0.4451 vs 0.50, color_diff 0.2055 vs 0.12; S shape not the ornate original | sheet, critic | Unfixed at repair limit | monogram, ink_iou, 0.4451 vs 0.50 |
| King ink_iou 0.372 vs 0.40, color_diff 0.224 vs 0.12 | sheet | Unfixed at repair limit | king, ink_iou, 0.372 vs 0.40 |
| Whole card ink_iou 0.4031 vs 0.55, color_diff 0.1206 vs 0.08 | sheet | Unfixed at repair limit | card, ink_iou, 0.4031 vs 0.55 |
| JOKER letters blocky, K heavy, R leg heavy (critic) | critic, me | Unfixed at repair limit | lettering region, see above |
| Beard a solid blob, face crude, hair simplified (critic) | critic | Allowed by SPEC row "King and bicycle" (Stylized) | |
| Sleeves as hatched ovals, vest plain, legs blocky, frame/handlebar simplified (critic) | critic | Allowed by SPEC row "King and bicycle" (Stylized) | |
| Grass vertical, ground dashes, milestone right face cut (critic) | critic | Allowed by SPEC row "Ground" (Stylized) | |
| Flat beige vs cream photo, grey border (critic) | critic | Rejected: paper is flat by design; sampled median paper (211,206,183) vs fill #d4ceb4 within 3 levels; edge stroke is the intended card outline | reference/cropped.png sample |
| Spokes over-dense (critic) | critic | Allowed by SPEC (spoke counts Estimated, 28 and 24) | |

Critic (fresh agent, saw only reference and render): background and border differences, S marks distorted, JOKER slab-like, king crude, legs blocky, ground and milestone simplified. Changed because of it: nothing further was edited; findings are recorded above because all regions were at the repair limit.

User approves the look: not given (DRAFT).

# Verification
Preflight: uv 0.10.7, Chrome 158.0.8127.108, fonttools 4.69.1, pillow 13.0.0, numpy 2.5.5. macOS Darwin 25.6.0, 2026-12-05. File: angel.svg (= versions/Angel_V4, last edit: revert to V2 parameters).

| Check | Input | Expected | Actual | Result |
|---|---|---|---|---|
| verify_svg well-formed, viewBox, no text, no font, self-contained | angel.svg | all pass | all PASS (versions/Angel_V4/verify.json) | PASS |
| features | letter 5, diamond 5, sparkle 7, dot 6, drip 6, feather 16 | match | all match | PASS |
| compare ink_iou | reference/cropped.png vs angel.png | >= 0.75 | 0.3844 | FAIL |
| compare edge_f | same | >= 0.40 | 0.7451 | PASS |
| compare color_diff | same | <= 0.12 | 0.1275 | FAIL |
| Sheet read (specimens/sheet.png) | | looks like reference | Observed: reads as "ongel" (the a looks like an o); wings are spiky leaf shapes, not layered feathers; letters thinner and rounder than the hand-drawn reference; drips and ornaments are placed right | FAIL (Observed) |

Version history: V1 0.398/0.776/0.129, V2 0.384/0.745/0.128, V3 (thicker letters, wider feathers) 0.353/0.744/0.133 worse, V4 = V2 parameters. V3's first attempt used a failed sed edit and was discarded.
Critic subagent: not dispatched. User approval of the look: not given (DRAFT).

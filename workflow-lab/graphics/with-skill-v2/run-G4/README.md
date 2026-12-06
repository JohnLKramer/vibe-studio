TARGET NOT REACHED: lettering ink_iou 0.5531 vs 0.60
TARGET NOT REACHED: monogram ink_iou 0.4451 vs 0.50
TARGET NOT REACHED: king ink_iou 0.372 vs 0.40
TARGET NOT REACHED: card ink_iou 0.4031 vs 0.55
DRAFT: look not approved by the user

Provenance: Reference-matched (Default: the user could not be reached). "Imitating the look of existing artwork raises questions that this skill cannot answer, such as trademarks and copyright in logos, card designs and lettering. You are responsible for resolving them. PROVENANCE.md records what the reference was." Not cleared for publishing until the user confirms the source.

# Joker card
A flat SVG redraw of the Joker from the Big Bicycle 8082 Jumbo deck, picked from reference.png (the only card fully visible). 600 x 916 viewBox, transparent outside the rounded corners, no text or fonts (all lettering is paths).

Files: joker.svg; joker_300.png, joker_600.png, joker_1200.png; SPEC.md, PROVENANCE.md, VERIFICATION.md; source/make_graphic.py (generator), source/crop_reference.py, source/build.sh, source/measure.sh; reference/; versions/Joker_V1..V6; specimens/.
Use: inline `<svg>`, `<img src="joker.svg" width="300">`, or a CSS background.
Known limitations: the king, bicycle and ground are stylized (bold shapes, a few hatch strokes), not engraving; the letters are simplified serifs; the US marks are simplified. Spoke and crown counts are estimates. Metrics are in VERIFICATION.md.
Rebuild (from this folder): `uv run --no-project --isolated python -I source/make_graphic.py versions/Joker_V7` (standard library only; `bash source/build.sh <dir>` also renders PNGs).

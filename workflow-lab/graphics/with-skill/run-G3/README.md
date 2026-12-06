DRAFT: look not approved by the user

# Craps table layout
A flat SVG redraw of `reference/reference.png`: a craps table (place numbers, Come, Don't Come Bar, Field, Pass Line rails, center proposition panel with 16 dice) on a green damask cloth, 2000 x 1275.

Files: `craps-table.svg`, `craps-table-2000.png`, `craps-table-1000.png`, `source/make_graphic.py` (generator), `source/build.sh`, `reference/`, `versions/Craps_V1..V7` (V1 is invalid, kept), `specimens/sheet.png`, `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`.

Use: inline the SVG, `<img src="craps-table.svg">`, or as a CSS background. It has a viewBox, so it scales.

Known limitations (all from stylized decisions in SPEC.md):
- The damask cloth is stylized: a simple leaf, flower and bud tile, not the reference's engraved pattern.
- All lettering is drawn in a plain stroke font, so it does not copy the reference's serif and italic faces.
- Gold lines are flat and single, with no gloss or drop shadow.
- ink_iou is 0.575 against the 0.80 threshold set in SPEC.md (fails); edge_f and color_diff pass.

Rebuild: `uv run --no-project --isolated python -I source/make_graphic.py build` (standard library only), then `bash source/build.sh <Name_Vn>` to render and compare.

Provenance: Reference-matched, mode chosen by default because the user could not be reached. Not cleared for publishing until the user confirms the source.

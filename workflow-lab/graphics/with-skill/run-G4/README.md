DRAFT: look not approved by the user

# Joker card (flat graphic)
A flat SVG redraw of the Joker playing card in `reference/reference.png`: the SI$ index marks, the word JOKER, a king on a bicycle, and the 808 milestone. The art is stylized, not a faithful copy of the engraving. Two automatic checks (ink overlap and color difference) did NOT meet the thresholds in SPEC.md; see VERIFICATION.md.

## Files
- `joker.svg` final graphic, 600x900 units, transparent outside the card corners, no text or fonts
- `joker.png` 600x900, `joker@300.png` 300x450
- `source/make_graphic.py` generator; `source/check.sh` runs render and compares; `source/straighten_ref.py` makes `reference/cropped.png`
- `reference/` photo and straightened crop; `versions/Joker_V1..V3` each with SVG, PNG, sheets and compare JSON (V1 and V2 kept); `specimens/` latest sheets
- `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`

## Use
Inline: paste the SVG. Image: `<img src="joker.svg" width="300" alt="Joker playing card">`. CSS: `background-image: url(joker.svg)`. Use the PNGs where SVG is not wanted.

## Known differences (stylized by default, not approved)
King, bicycle, grass and ground are simplified shapes and strokes. Spokes and hatching counts are approximate and not checked. The SI$ mark is a simplified S on an I. JOKER is drawn letter shapes, not the original face.

## Rebuild
`uv run --no-project --isolated python -I source/make_graphic.py build` (standard library only), then `bash source/check.sh <dir>` for the checks.

## Provenance
Reference-matched, default (the user could not be reached). Not cleared for publishing until the user confirms the source; see PROVENANCE.md.

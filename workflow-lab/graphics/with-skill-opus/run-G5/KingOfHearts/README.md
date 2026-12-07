TARGET NOT REACHED: R4 head ink_iou 0.3894 vs 0.40
TARGET NOT REACHED: R4 head color_diff 0.1767 vs 0.15
TARGET NOT REACHED: R5 figure ink_iou 0.442 vs 0.45
TARGET NOT REACHED: R5 figure color_diff 0.1988 vs 0.15
TARGET NOT REACHED: whole card color_diff 0.151 vs 0.12
DRAFT: look not approved by the user

Provenance (Reference-matched, Default: the user could not be reached). The user has not heard this statement:
> Imitating the look of existing artwork raises questions that this skill cannot answer, such as trademarks and copyright in logos, card designs and lettering. You are responsible for resolving them. PROVENANCE.md records what the reference was.

These files are not cleared for publishing until the user confirms the source.

# King of Hearts, flat graphic

A flat SVG redraw of the King of Hearts card in `reference/reference.png`. The corner indexes, the big hearts and the frame are drawn faithfully. The double-headed king is stylized: panels, colours and positions follow the reference, but the engraving is reduced to a few strokes.

## Files
- `king-of-hearts.svg`: the graphic. viewBox 0 0 654 1000, no text, no fonts, no raster.
- `king-of-hearts.png` (654 x 1000) and `king-of-hearts@327.png` (327 x 500): Chrome renders on a white page.
- `source/make_graphic.py`: the generator, which is the source of truth. Helpers: `rectify.py`, which straightens the reference, plus `edges.py`, `probe.py`, `crops.py`, `grid.py`, `inkdiff.py` and `build_version.sh`, which builds a version and runs every check.
- `reference/`: the original photo, `cropped.png` used for comparison, the reading crops, and `features.json` with the counts read from the reference.
- `versions/`: V1_seed to V5, failed versions included. `specimens/`: the latest sheets.
- `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`.

## Use
Inline the SVG, or use `<img src="king-of-hearts.svg" width="327" height="500" alt="King of Hearts">`, or set it as a CSS `background-image`. It scales to any size at the 0.654 aspect ratio. The area outside the rounded corners is transparent.

## Known limitations
- The king is stylized (SPEC R4, R5, Default): a simple face and beard, a thin sword crossguard, and simplified robe patterns.
- A visible seam runs across the frame centre, where the top half and its turned copy meet (Unfixed at repair limit, see VERIFICATION.md).
- The colours are flat values sampled from the evenly lit parts of the photo. The photo's sheen on the left is not reproduced.

## Rebuild
From this folder:
```
uv run --no-project --isolated python -I source/make_graphic.py <out_dir>
bash source/build_version.sh <NewVersionName>     # build, render both sizes, run every check
```
The generator imports only the standard library. The checks use the skill's scripts in `skills/producing-flat-graphics/scripts/`.

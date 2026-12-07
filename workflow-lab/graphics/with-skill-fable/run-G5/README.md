TARGET NOT REACHED: crown ink_iou 0.4137 vs 0.55, color_diff 0.2304 vs 0.14
TARGET NOT REACHED: face ink_iou 0.2786 vs 0.35, color_diff 0.2802 vs 0.16
TARGET NOT REACHED: whole card ink_iou 0.3956 vs 0.50, color_diff 0.1898 vs 0.14
TARGET NOT REACHED: seam 1 px hairline on the diagonal segment vs none
DRAFT: look not approved by the user

> Imitating the look of existing artwork raises questions that this skill cannot answer, such as trademarks and
> copyright in logos, card designs and lettering. You are responsible for resolving them. PROVENANCE.md records
> what the reference was.

Mode: Reference-matched (default; the user could not be reached). Not cleared for publishing until the user
confirms the source and the mode.

# King of Hearts

A flat SVG redraw of the King of Hearts court card photographed in `reference/reference.png`: cream card with
rounded corners, dark-blue inner frame, red serif K and heart in two corners, two large heart pips, and the
conventional king with a sword behind his head, drawn once and repeated with a half turn. Faces, hands, hair
hatching and the robe pattern are stylized (see SPEC.md Regions).

## Files

- `king-of-hearts.svg` - the graphic, viewBox 0 0 964 1475, no text, no fonts, no rasters
- `king-of-hearts.png` - 964 x 1475, transparent outside the card
- `king-of-hearts-482.png` - 482 x 738, transparent outside the card
- `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md` - the record
- `source/make_graphic.py` - the generator (source of truth); `source/check.sh` - runs every check on a version;
  `source/probe_reference.py` - how positions, colors and crops were read from the photo
- `reference/` - the photo, `cropped.png` (the card cut from it, used for comparison) and `crops/` used for counting
- `versions/KingOfHearts_V1` to `_V7` - every build, each with svg, png, features.json, verify.json and sheets
- `specimens/` - V7 comparison sheets (whole card and four regions), seam zooms, critic-check crops

## Using the SVG

Inline: paste the file's contents into the page; it scales to its container. As an image:
`<img src="king-of-hearts.svg" width="241" height="369" alt="King of Hearts">` (any size with the 964:1475
ratio). As a CSS background: `background: url(king-of-hearts.svg) center / contain no-repeat;`. The PNGs are
964 x 1475 and 482 x 738 with alpha outside the card.

## Known limitations

- Face and hair, hands and the robe pattern are stylized by the spec's default hard-region decision. The crown
  and face regions and the whole card did not reach their compare thresholds after three repair rounds each.
- A 1 px hairline shows along the diagonal seam segment at 964 px (not at 482 px). VERIFICATION.md defect 3
  records the cause and the one-line fix for the next revision.

## Rebuild

```
uv run --no-project --isolated python -I source/make_graphic.py versions/KingOfHearts_V8
```
The generator imports only the standard library (no `--with` packages). `bash source/check.sh versions/KingOfHearts_V8`
rebuilds, renders with Chrome and runs every check; it expects the skill at `../../../../skills/producing-flat-graphics`.

## Provenance

Reference-matched to a photographed King of Hearts (maker unknown); see PROVENANCE.md. No tracing, no embedded
raster, no path data or font outlines from any other file.

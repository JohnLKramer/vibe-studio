DRAFT: look not approved by the user

# Company globe logo
A flat redraw of the supplied generic "COMPANY" logo: blue globe with white continents, three tapered cyan arcs, and the word COMPANY. Transparent background. The checkerboard and the "Designed by Pngtree" watermark in the reference are not drawn.

## Files
- company-globe.svg: the graphic (viewBox 60 35 240 270, no text, no fonts, no raster)
- company-globe-240x270.png, company-globe-480x540.png, company-globe-960x1080.png: transparent PNGs
- SPEC.md, PROVENANCE.md, VERIFICATION.md, specimens/sheet.png, versions/ (V1 to V10, all kept), reference/ (original.png, cropped.png)
- source/make_graphic.py (generator), source/build.sh (builds, renders and measures a version)

## Use
Inline: paste the SVG into the page. Image: `<img src="company-globe.svg" alt="Company logo" width="240">`. CSS: `background-image: url(company-globe.svg)`. The aspect ratio is 240:270.

## Known limitations
Continents are stylized (default decision): placement and proportions follow the reference, coastline detail is simplified, and Greenland and small islands are left out. The wordmark is hand-drawn thin sans letters, not the original typeface.

## Rebuild
`bash source/build.sh Company_Globe_V11` (the generator itself: `uv run --no-project --isolated python -I source/make_graphic.py <out_dir>`; standard library only, no --with packages). build.sh calls the skill scripts in /Users/john.kramer/source/personal/vibe-studio/skills/producing-flat-graphics.

## Provenance
Reference-matched, default because the user could not be reached. Not cleared for publishing until the user confirms the source. See PROVENANCE.md.

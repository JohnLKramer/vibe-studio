# Isobar Symbols verification

**Build under test:** IsobarSymbols_V1a
**Known-good version:** IsobarSymbols_V1a (all script checks pass; the look is not approved: DRAFT)

## Files checked (SHA-256)
- IsobarSymbols-Regular.ttf: d01de5e78dc6ca1c37160c8d5bccf67cc85157b49ae62a4bb6419ef9b7683c7d
- IsobarSymbols-Regular.woff2: 92094a3b095648835cdc96db7d54006febbbbc8630cdfebea659ce4eb8df1cd0
- The delivered files in the folder root, versions/IsobarSymbols_V1a/ and specimens/IsobarSymbols-Regular.woff2 have these same hashes.

## Test environment
- Date: 2026-12-05
- Operating system and version: macOS 26.6.2 (build 25G83)
- Browser and version: Google Chrome 158.0.8127.108, headless
- Tools and versions: uv 0.10.7, fonttools 4.69.1, brotli 1.2.1, opentype-sanitizer 9.2.0, pillow 13.0.0 (FreeType), numpy 2.5.5, hb-view 14.6.0 (from preflight.sh); generator also uses skia-pathops 0.9.2

## Results

Raw JSON output of every script is saved in versions/IsobarSymbols_V1a/verify_*.json. Each block below copies the expected and actual text from that output.

### R1: `parses-fonttools`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: fontTools reads every table of IsobarSymbols-Regular.ttf
- Actual: 11 glyphs read
- Check id: `parses-fonttools`
- Evidence tier: 5
- Result: PASS

### R1: `parses-ots`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: the OpenType Sanitizer accepts IsobarSymbols-Regular.ttf and IsobarSymbols-Regular.woff2
- Actual: both files sanitized
- Check id: `parses-ots`
- Evidence tier: 5
- Result: PASS

### R2: `woff2-roundtrip-glyphs`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: IsobarSymbols-Regular.woff2 decompresses to the same glyph names and outlines as IsobarSymbols-Regular.ttf
- Actual: 11 glyphs match
- Check id: `woff2-roundtrip-glyphs`
- Evidence tier: 5
- Result: PASS

### R3: `notdef-present`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: glyph ID 0 is named .notdef
- Actual: glyph ID 0 is '.notdef'
- Check id: `notdef-present`
- Evidence tier: 5
- Result: PASS

### R3: `no-overlapping-contours`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: no two contours in a glyph fill the same area
- Actual: no overlaps found
- Check id: `no-overlapping-contours`
- Evidence tier: 5
- Result: PASS

### R3: `winding-consistent`
- Input or action: `bash scripts/run.sh verify_structure.py IsobarSymbols-Regular.ttf IsobarSymbols-Regular.woff2`
- Expected: outer contours clockwise, holes counter-clockwise
- Actual: all contours follow the convention
- Check id: `winding-consistent`
- Evidence tier: 5
- Result: PASS

### S1: `cmap-coverage`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: cmap maps all 10 required codepoints
- Actual: all required codepoints mapped
- Check id: `cmap-coverage`
- Evidence tier: 4
- Result: PASS

### R5: `no-empty-glyphs`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: every glyph has an outline except []
- Actual: no unexpected empty glyphs
- Check id: `no-empty-glyphs`
- Evidence tier: 4
- Result: PASS

### R6: `metrics-match`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: unitsPerEm=1000, ascender (hhea)=800, descender (hhea)=-200, ascender (OS/2 typo)=800, descender (OS/2 typo)=-200, xHeight not applicable, capHeight not applicable
- Actual: unitsPerEm=1000, ascender (hhea)=800, descender (hhea)=-200, ascender (OS/2 typo)=800, descender (OS/2 typo)=-200
- Check id: `metrics-match`
- Evidence tier: 4
- Result: PASS

### R6: `advances-present`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: every glyph has a positive advance width in hmtx
- Actual: 11 glyphs have advances
- Check id: `advances-present`
- Evidence tier: 5
- Result: PASS

### S2: `within-symbol-box`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: every symbol's bounds inside x 150..950, y -100..700
- Actual: all symbols inside the box
- Check id: `within-symbol-box`
- Evidence tier: 4
- Result: PASS

### S4: `uniform-advance`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: every glyph except ['.notdef'] has the same advance width
- Actual: all 10 glyphs have advance 1100
- Check id: `uniform-advance`
- Evidence tier: 4
- Result: PASS

### S3: `vertical-alignment`
- Input or action: `bash scripts/run.sh verify_contents.py IsobarSymbols-Regular.ttf requirements.json`
- Expected: every glyph's bounding-box vertical centre within 1 units of y = 300
- Actual: all 10 glyphs within tolerance
- Check id: `vertical-alignment`
- Evidence tier: 4
- Result: PASS

### R13: `metadata-names`
- Input or action: `bash scripts/run.sh verify_metadata.py IsobarSymbols-Regular.ttf metadata.json`
- Expected: family (name ID 16, or 1 when 16 is absent)='Isobar Symbols', style (name ID 17, or 2 when 17 is absent)='Regular', family (name ID 1)='Isobar Symbols', style (name ID 2)='Regular', version (name ID 5)='Version 1.000', version (head fontRevision)='1.000'
- Actual: family (name ID 16, or 1 when 16 is absent)='Isobar Symbols', style (name ID 17, or 2 when 17 is absent)='Regular', family (name ID 1)='Isobar Symbols', style (name ID 2)='Regular', version (name ID 5)='Version 1.000', version (head fontRevision)='1.000'
- Check id: `metadata-names`
- Evidence tier: 5
- Result: PASS

### R13: `metadata-weight-and-italic`
- Input or action: `bash scripts/run.sh verify_metadata.py IsobarSymbols-Regular.ttf metadata.json`
- Expected: usWeightClass=400, italic (OS/2 fsSelection bit 0)=False, italic (head macStyle bit 1)=False, italicAngle (post)=0.0
- Actual: usWeightClass=400, italic (OS/2 fsSelection bit 0)=False, italic (head macStyle bit 1)=False, italicAngle (post)=0.0
- Check id: `metadata-weight-and-italic`
- Evidence tier: 5
- Result: PASS

### R13: `metadata-license-and-embedding`
- Input or action: `bash scripts/run.sh verify_metadata.py IsobarSymbols-Regular.ttf metadata.json`
- Expected: fsType (OS/2)=2, copyright (name ID 0)='No copyright holder named by the user; see PROVENANCE.md', license (name ID 13)='No licence chosen by the user; see PROVENANCE.md'
- Actual: fsType (OS/2)=2, copyright (name ID 0)='No copyright holder named by the user; see PROVENANCE.md', license (name ID 13)='No licence chosen by the user; see PROVENANCE.md'
- Check id: `metadata-license-and-embedding`
- Evidence tier: 5
- Result: PASS

### R7: `font-loads`
- Input or action: `bash scripts/run.sh verify_browser.py IsobarSymbols-Regular.woff2 "Isobar Symbols" "<the ten symbols>" --css fonts.css`
- Expected: the @font-face rule for "Isobar Symbols" reaches status "loaded" in Chrome
- Actual: face statuses: ['loaded']
- Check id: `font-loads`
- Evidence tier: 5
- Result: PASS

### R7: `fonts-check-true`
- Input or action: `bash scripts/run.sh verify_browser.py IsobarSymbols-Regular.woff2 "Isobar Symbols" "<the ten symbols>" --css fonts.css`
- Expected: document.fonts.check("48px \"Isobar Symbols\"") is true and a face named "Isobar Symbols" is loaded
- Actual: check returned true; faces named "Isobar Symbols": ['loaded']
- Check id: `fonts-check-true`
- Evidence tier: 5
- Result: PASS

### R7: `differs-from-serif-fallback`
- Input or action: `bash scripts/run.sh verify_browser.py IsobarSymbols-Regular.woff2 "Isobar Symbols" "<the ten symbols>" --css fonts.css`
- Expected: the sample is a different width in "Isobar Symbols" than in plain serif
- Actual: 528.00px in the font, 480.00px in serif
- Check id: `differs-from-serif-fallback`
- Evidence tier: 5
- Result: PASS

### R7: `differs-from-monospace-fallback`
- Input or action: `bash scripts/run.sh verify_browser.py IsobarSymbols-Regular.woff2 "Isobar Symbols" "<the ten symbols>" --css fonts.css`
- Expected: the sample is a different width in "Isobar Symbols" than in plain monospace
- Actual: 528.00px in the font, 403.59px in monospace
- Check id: `differs-from-monospace-fallback`
- Evidence tier: 5
- Result: PASS

### R8: `style-maps-weight-and-style`
- Input or action: `bash scripts/run.sh verify_browser.py IsobarSymbols-Regular.woff2 "Isobar Symbols" "<the ten symbols>" --css fonts.css`
- Expected: the @font-face rule for IsobarSymbols-Regular.woff2 declares font-weight 400 and font-style normal (from OS/2 usWeightClass and the italic flag), and asking for normal 400 "Isobar Symbols" loads a face with that weight and style
- Actual: rules for IsobarSymbols-Regular.woff2 declare (weight, style): [('400', 'normal')]; faces Chrome loaded (status, weight, style): [('loaded', '400', 'normal')]
- Check id: `style-maps-weight-and-style`
- Evidence tier: 5
- Result: PASS
### S4 (value comparison)
- Input or action: the advance reported by `uniform-advance` compared with SPEC.md
- Expected: 1100
- Actual: "all 10 glyphs have advance 1100"
- Evidence tier: 4
- Result: PASS

### R9. Specimens
- Input or action: specimens/symbols-grid.png, specimens/seed-grid.png and specimens/text.png, rendered in Chrome by shoot.sh from the V1a WOFF2 and read by the agent
- Expected: no clipped or missing symbols, no fallback (emoji) glyphs, separate parts not touching at 48 px
- Actual: all ten symbols drawn in the font's style in every row (no colour emoji fallback); nothing clipped; at 48 px the sun and cloud of U+26C5 and the cloud and precipitation of U+1F327, U+1F328, U+26C8 and U+1F32B are separated by visible white space
- Evidence tier: 3 (observation)
- Result: PASS

### R10. One stroke weight
- Input or action: `uv run --no-project --isolated --with fonttools python -I versions/IsobarSymbols_V1a/measure_strokes.py IsobarSymbols-Regular.ttf`, plus a measurement of the umbrella shaft's long vertical edges, both from the compiled TTF
- Expected: stroked parts 72 units wide
- Actual: sun horizontal rays 72 (the 81 also reported comes from rounded points on diagonal rays, not a stroke width); fog bars 72; snowflake vertical arm 72; umbrella shaft edges at x 514 and 586 = 72
- Evidence tier: 4 (known reference: the 72 in SPEC.md)
- Result: PASS (rain streaks, diagonal rays and diagonal snowflake arms were not measured)

### R11. Symbols can be told apart at 16 px
- Input or action: 16 px row of specimens/text.png, read by the agent; fresh critic
- Expected: ten visibly different silhouettes
- Actual: at 16 px, cloud with rain, cloud with snow and thunder cloud and rain have almost the same silhouette (a heavy cloud with small marks under it). The fresh critic reported the same for 12 and 16 px.
- Evidence tier: 3, and 2 (critic)
- Result: FAIL (listed under known limitations in README.md)

### R12. The user approves the look
- Input or action: specimens were not shown to the user; the user could not be reached in this run
- Expected: the user approves in a message
- Actual: no reply: DRAFT
- Evidence tier: user approval
- Result: FAIL (not approved; DRAFT)

## Not applicable
- S5 kerning and the kerning-pair sheet: symbols-only face with uniform advances; SPEC.md lists no kerning pairs, and the source has an empty kerning list.
- R14 regression: no earlier known-good version. V1 failed `differs-from-serif-fallback` and so never became known-good, and V1a is a repair of the first version. regress.py was not run. versions/IsobarSymbols_V1a/change_set.json was written before the V1a edit and declares every glyph (their advance and position change) and no metric, codepoint or kerning change.

## Failed version
- IsobarSymbols_V1 (kept in versions/): `differs-from-serif-fallback` FAIL, actual "480.00px in the font, 480.00px in serif". Every other check passed (see versions/IsobarSymbols_V1/verify_*.json). Fixed in V1a by widening the advance from 1000 to 1100 units. After the fix, every check was run again on V1a and every specimen was rendered again.

## Fresh critic
- Input: specimens/symbols-grid.png and specimens/text.png as rendered from V1 (before the advance change), and the brief only
- Summary (under 150 words): "1. Rain (U+1F327), snow-dots (U+1F328) and thunder (U+26C8) use the same heavy cloud with small marks under it; at 12 and 16 px they look like three identical blobs, and the bolts look like rain streaks. The dots on U+1F328 read as drizzle or hail, not snow. 2. Weight is uneven: cloud, moon and compound clouds are heavy solid shapes; sun and snowflake are thinner strokes; the umbrella is much lighter. 3. Partly cloudy (U+26C5): the small sun's rays crowd the cloud and turn to mush at 12 px; its sun is lighter than the standalone sun. 4. Size is inconsistent: the plain cloud is small, wide and sits low; the moon looks oversized; the umbrella is tall and narrow. 5. Fog (U+1F32B): the lines nearly touch the cloud; at small sizes it reads as an underlined cloud. 6. In running text the compound symbols rise above cap height; side spacing is too tight at 12 px."
- What changed because of it: point 6, side spacing, was addressed as part of the V1a advance change (1000 to 1100 units). Points 1 to 5 were not changed; they are design decisions for the user and are listed as known limitations in README.md. This is advice, not approval.

## Scope
- Checked: structure, contents, behaviour and metadata of IsobarSymbols-Regular (V1a) at tiers 4 and 5 through the skill's scripts; specimens at tier 3; one fresh critique at tier 2 (made on the V1 rendering, whose shapes are identical to V1a).
- Self-review only: whether the symbols look right or read as their weather meanings (tier 1; not a pass).
- Not checked: hinting; print output (no printed proof was made); rendering in browsers other than Chrome, and on Windows or Linux; behaviour when the text contains an emoji variation selector (U+FE0F) after a symbol.
- This record does not claim that the font is bug-free, hinted, complete for any script not listed in SPEC.md, or cleared for any use.

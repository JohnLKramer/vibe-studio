# Isobar Symbols spec

**Status:** DRAFT. The user could not be reached during this run, so every look item and all four user decisions below are Defaults chosen by the agent, not approvals.

**Brief (the user's words):** "ten weather symbols as a font", for use on a website and in print.

**Use:** both (web and print)
**Styles:** Regular 400 normal (Default: the brief names no styles)
**Provenance mode:** Original (Default: the user could not be reached; details in PROVENANCE.md)
**Family name:** Isobar Symbols (Default)

## Look (mark each one Approved, Reference, or Default)
- Symbols and what each one means: the ten listed under Codepoints below. Default (the brief says "ten weather symbols" without naming them).
- Fill style: solid filled shapes for bodies (clouds, moon, umbrella canopy, bolt), round-capped strokes for rays, rain, snowflake arms, fog bars and the umbrella handle; the sun disc is an outlined ring. Default.
- Stroke weight: 72 units at 1000 units per em, round caps and joins. Default.
- Gap between separate parts (sun and cloud, cloud and precipitation): 52 units. Default.
- Seed set: cloud (filled), sun (outlined ring), snowflake (stroke only), cloud with rain (diagonal strokes), thunder cloud and rain (composite of several parts). Default; not approved by the user.

## Parameters
- unitsPerEm / ascender / descender: 1000 / 800 / -200
- Symbol box (font units): x 150 to 950, y -100 to 700 (V1 had x 100 to 900; changed in V1a, see below)
- Side margin between the symbol box and the advance: 150 units each side (V1: 100)
- Vertical alignment: centred on the axis at y = 300 (tolerance 1 unit, for rounding to whole units)
- Advance width: uniform 1100 units (V1: 1000)
- x-height and cap height: not applicable

## Codepoints (every symbol, one line each)
- U+2600 sun: sunny / clear day; Unicode character (BLACK SUN WITH RAYS)
- U+2601 cloud: cloudy / overcast; Unicode character (CLOUD)
- U+2602 umbrella: rain expected, take an umbrella; Unicode character (UMBRELLA)
- U+26C5 sun_behind_cloud: partly cloudy; Unicode character (SUN BEHIND CLOUD)
- U+26C8 thunder_cloud_rain: thunderstorm; Unicode character (THUNDER CLOUD AND RAIN)
- U+2744 snowflake: freezing / snow; Unicode character (SNOWFLAKE)
- U+1F319 crescent_moon: clear night; Unicode character (CRESCENT MOON)
- U+1F327 cloud_rain: rain; Unicode character (CLOUD WITH RAIN)
- U+1F328 cloud_snow: snow showers; Unicode character (CLOUD WITH SNOW)
- U+1F32B fog: fog / mist; Unicode character (FOG)

No other characters (no space, letters or digits) are in the set. Default.

## Licence, embedding and version (mark each one Approved or Default)
- Licence text written into the font (`license`, name ID 13): "No licence chosen by the user; see PROVENANCE.md". Default.
- Copyright text written into the font (`copyright`, name ID 0): "No copyright holder named by the user; see PROVENANCE.md". Default.
- Embedding permission (`fsType`): 2, restricted licence embedding. Default.
- Version (`version`): 1.000. Default.

## Requirements

### R1. The TTF and WOFF2 parse in two independent parsers
- Category: Structure
- Expected: fontTools and the OpenType Sanitizer both accept the files
- Evidence: `parses-fonttools` and `parses-ots`, tier 5

### R2. The WOFF2 holds the same glyphs as the TTF
- Category: Structure
- Expected: same glyph names and outlines
- Evidence: `woff2-roundtrip-glyphs`, tier 5

### R3. Outlines are sound
- Category: Structure
- Expected: `.notdef` is glyph 0; no overlapping contours; outer contours clockwise, holes counter-clockwise
- Evidence: `notdef-present`, `no-overlapping-contours` and `winding-consistent`, tier 5

### S1. Every listed codepoint is mapped
- Category: Contents
- Expected: the cmap maps all 10 codepoints listed above
- Evidence: `cmap-coverage`, tier 4

### R5. No glyph is empty
- Category: Contents
- Expected: every glyph has an outline (no exceptions)
- Evidence: `no-empty-glyphs`, tier 4

### R6. Metrics match this spec
- Category: Contents
- Expected: unitsPerEm 1000, ascender 800, descender -200; x-height and cap height not applicable
- Evidence: `metrics-match`, tier 4; `advances-present`, tier 5

### S2. Every symbol sits inside the symbol box
- Category: Contents
- Expected: every glyph's bounds inside x 150..950, y -100..700
- Evidence: `within-symbol-box`, tier 4

### S3. Vertical alignment
- Category: Contents
- Expected: every symbol's bounding-box centre is within 1 unit of y = 300
- Evidence: `vertical-alignment`, tier 4; `symbols-grid` specimen read by the agent, tier 3

### S4. Uniform advance
- Category: Contents
- Expected: every symbol's advance width is 1100, except .notdef
- Evidence: `uniform-advance`, tier 4, with the advance it reports compared with 1000

### R7. The face loads in Chrome and is not substituted
- Category: Behavior
- Expected: the face loads; `document.fonts.check` is true; the sample of all ten symbols renders at a different width than in serif and monospace
- Evidence: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback` and `differs-from-monospace-fallback`, tier 5

### R8. The face maps to its weight and style in the delivered CSS
- Category: Behavior
- Expected: IsobarSymbols-Regular.woff2 is declared font-weight 400 and font-style normal, and Chrome loads it for that request
- Evidence: `style-maps-weight-and-style`, run with `verify_browser.py --css fonts.css`, tier 5

### R9. Specimens
- Category: Presentation
- Expected: the symbols grid and the text specimen at 12, 16 and 48 px show no clipped or missing symbols and no fallback glyphs; parts meant to be separate (sun and cloud, cloud and precipitation) do not touch at 48 px
- Evidence: manual: `symbols-grid` and `text` specimens rendered in Chrome by shoot.sh, read by the agent for these stated properties, tier 3; fresh critic, tier 2

### R10. Weather-icon look, observable part: one stroke weight
- Category: Presentation
- Expected: the stroked parts (sun rays, rain streaks, snowflake arms, fog bars, umbrella shaft) are 72 units wide
- Evidence: manual: widths measured from the compiled TTF outlines with fontTools, tier 4

### R11. Weather-icon look, observable part: the symbols can be told apart at 16 px
- Category: Presentation
- Expected: in the 16 px row of the text specimen, each of the ten symbols has a visibly different silhouette
- Evidence: manual: text specimen read by the agent, tier 3; fresh critic, tier 2

### R12. The user approves the look
- Category: Presentation
- Expected: the user says in a message that the look is approved
- Evidence: the user's message, quoted with its date. No tier substitutes for it.

### R13. Names, weight, version, licence and embedding match this spec and PROVENANCE.md
- Category: Metadata
- Expected: family Isobar Symbols, style Regular, version 1.000, weight class 400, italic no, italic angle 0, copyright and licence text as above, fsType 2
- Evidence: `metadata-names`, `metadata-weight-and-italic` and `metadata-license-and-embedding`, tier 5

### R14. No unintended change from the known-good version (from V2 on)
- Category: Structure
- Expected: nothing outside the declared change set changed
- Evidence: `regress.py` checks, tier 5; not applicable for V1

### S5. Kerning
- Category: Presentation
- Expected: not applicable; no pairs are listed

## Revision note
- V1 failed `differs-from-serif-fallback`: with a 1000-unit (1 em) advance the ten-symbol sample was exactly as wide as Chrome's serif fallback, which draws these emoji codepoints 1 em wide, so the check could not tell the font from a fallback. V1a widens the advance to 1100 units and the side margin to 150 units; the drawings are unchanged in shape and only move 50 units right. This also gives more space between symbols at small sizes, which the fresh critic flagged. The parameter change is a Default made by the agent.

## Not applicable
- Kerning-pair sheet (S5): symbols-only face with uniform advances; the spec lists no kerning pairs.
- x-height and cap height: symbols-only face; a symbol box and axis are declared instead.
- R14 regression: V1 is the first version, there is no earlier known-good version.

## Deliverables
- SPEC.md, PROVENANCE.md, source/, versions/, IsobarSymbols-Regular.ttf and .woff2, fonts.css, specimens/, VERIFICATION.md, README.md

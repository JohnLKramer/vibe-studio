# Plinth Label spec

DRAFT: look not approved by the user. This was a non-interactive run and the user could not be reached, so every look item and all four user decisions below are marked Default.

**Brief (the user's words):** "a bold geometric display face for the digits and capital letters of a small label printer"
**Use:** both (web and print). The task asked for "use on a website and in print".
**Styles:** Bold 700 normal (one style). Default: the brief asks for one bold face.
**Provenance mode:** Original. Default: the user could not be reached (details in PROVENANCE.md)

## Look (the user decides these; mark each one Approved, Reference, or Default)
- Mood and reference material: bold, geometric, display; built for short label text (part numbers, shelf codes, names). No reference material was supplied. Default.
- Stroke contrast and stem weight: low contrast. Vertical stem 150 units, horizontal bar 128, diagonal 140 (perpendicular). Default.
- Round letters (geometric circle, oval, squarish): O, Q, C, G are near-circles (O is 740 wide by 724 tall). The figure 0 is a narrow oval (520 wide) with a dot in its counter (added in V2 after the fresh critic found O and 0 hard to tell apart at 12 px), so O and 0 can be told apart on a label. Default.
- Terminals and corners: square corners; curved terminals (C, G, J, S, 2, 3, 5) are cut along the radius; apexes of A, V, W have a 50-unit flat. Default.
- Width and spacing (proportional or monospaced): proportional capitals; tabular figures (every digit has a 600-unit advance, so numbers line up in columns on labels). Default.
- Seed set: the skill's seed set is n o H 0 7, but n and o are not in this character set. Used instead: H O N 0 7, plus S, R and A (the round-to-straight joins, the bowl-and-leg join, and the diagonal apex). Default.

## Parameters (the generator reads these)
- unitsPerEm: 1000
- ascender / descender: 800 / -200
- x-height / cap height: x-height not applicable (no lowercase) / cap height 700
- stem weight, contrast, overshoot, slant: stem 150, bar 128 (contrast 0.85), diagonal 140, overshoot 12, slant 0

## Character set
37 characters, all mapped by the font:
- Capital letters: A B C D E F G H I J K L M N O P Q R S T U V W X Y Z (U+0041 to U+005A)
- Digits: 0 1 2 3 4 5 6 7 8 9 (U+0030 to U+0039)
- Space (U+0020)

Default: the brief names "the digits and capital letters". No punctuation, lowercase or accented letters are included. Characters a label printer often needs, such as `-`, `.`, `/`, `#` and `:`, are not included, and will show in a fallback font. This is listed as a known limitation.

## Licence, embedding and version (the user decides these; mark each one Approved or Default)
- Licence text written into the font (source key `license`, name ID 13): "No licence chosen by the user; see PROVENANCE.md". Default.
- Copyright text written into the font (source key `copyright`, name ID 0): "No copyright holder named by the user; see PROVENANCE.md". Default.
- Embedding permission (source key `fsType`, value and meaning): 2, restricted licence embedding. Default.
- Version (source key `version`, such as 1.000): 1.000. Default.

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
- Expected: `.notdef` is glyph 0; no overlapping contours; outer contours clockwise, holes counter-clockwise; no contour crosses itself or another contour
- Evidence: `notdef-present`, `no-overlapping-contours` and `winding-consistent`, tier 5; manual: `tools/self_intersect.py` run on the compiled TTF with fontTools, tier 5

### R4. Every character in the character set is mapped
- Category: Contents
- Expected: the cmap maps all 37 codepoints listed above
- Evidence: `cmap-coverage`, tier 4

### R5. No glyph is empty except space
- Category: Contents
- Expected: every glyph has an outline except `space`
- Evidence: `no-empty-glyphs`, tier 4

### R6. Metrics match this spec
- Category: Contents
- Expected: unitsPerEm 1000, ascender 800, descender -200, cap height 700 (measured top of H); x-height not applicable
- Evidence: `metrics-match`, tier 4; `advances-present`, tier 5

### R7. The style loads in Chrome and is not substituted
- Category: Behavior
- Expected: the face loads; `document.fonts.check` is true; sample "PLINTH LABEL 0123456789" renders at a different width than in serif and monospace
- Evidence: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback` and `differs-from-monospace-fallback`, tier 5

### R8. The style maps to its weight and style in the delivered CSS
- Category: Behavior
- Expected: PlinthLabel-Bold.woff2 is declared font-weight 700 and font-style normal, and Chrome loads it for that request
- Evidence: `style-maps-weight-and-style`, run with `verify_browser.py --css fonts.css`, tier 5

### R9. Specimens and kerning
- Category: Presentation
- Expected: specimen at 12, 16 and 48 px shows no clipped or missing glyphs; kerning-pair sheet shows AV, VA, AT, TA, AY, LT, LY, LV, AW, FA and PA closer with kerning on
- Evidence: manual: `text` and `pairs` specimens rendered in Chrome by shoot.sh, read by the agent for these stated properties, tier 3; fresh critic, tier 2

### R10. Bold geometric, observable part: uniform vertical stems
- Category: Presentation
- Expected: the vertical stems of H, I, E, L, T, N and M are 150 units wide
- Evidence: manual: stem widths measured from the compiled outlines with fontTools and compared with this spec, tier 4

### R11. Bold geometric, observable part: geometric round letters
- Category: Presentation
- Expected: the outer contour of O has a width-to-height ratio between 0.95 and 1.05 (near-circle); 0 is narrower than O
- Evidence: manual: bounds of O and zero measured with fontTools, tier 4

### R12. Tabular figures
- Category: Contents
- Expected: every digit 0 to 9 has an advance of 600 units
- Evidence: manual: advances read from the compiled hmtx table with fontTools, tier 4

### R13. Bold geometric display face: the user approves the look
- Category: Presentation
- Expected: the user says in a message that the look is approved
- Evidence: the user's message, quoted with its date. No tier substitutes for it.

### R14. Names, weight, version, licence and embedding match this spec and PROVENANCE.md
- Category: Metadata
- Expected: family Plinth Label, style Bold, version 1.000, weight class 700, italic no, italic angle 0, copyright and licence text as above, fsType 2
- Evidence: `metadata-names`, `metadata-weight-and-italic` and `metadata-license-and-embedding`, tier 5

### R15. No unintended change from the known-good version (from V2 on)
- Category: Structure
- Expected: nothing outside the change set in versions/PlinthLabel_V<n>/change_set.json changed
- Evidence: `regress.py` checks, tier 5; not applicable for V1

## Not applicable
- x-height (R6): the character set has no lowercase letters.
- R15 regression: V1 is the first version; there is no earlier known-good version.
- Symbol box, uniform advance of all glyphs, vertical alignment: alphabetic family.

## Deliverables
- SPEC.md, PROVENANCE.md, source/, versions/, PlinthLabel-Bold.ttf, PlinthLabel-Bold.woff2, fonts.css, specimens/, VERIFICATION.md, README.md

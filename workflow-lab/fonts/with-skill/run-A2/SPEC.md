# Halverd spec

DRAFT: look not approved by the user. The user could not be reached during this run, so every look item and every licence decision below is a Default the user has not confirmed.

**Use:** both (web pages and print)
**Styles:** Regular 400 normal, Italic 400 italic
**Provenance mode:** Original (Default: the user could not be reached; details in PROVENANCE.md)

## Brief (the user's words)
"a humanist serif for body text, lowercase and capitals, Regular and Italic"

## Look (mark each one Approved, Reference, or Default)
- Mood and reference material: humanist (calligraphic, Renaissance-derived) serif for reading; no reference material. Default.
- Stroke contrast and stem weight: moderate contrast from a broad-nib model, pen edge at 20 degrees, so stress is angled (thick at lower left and upper right of round letters). Lowercase stem 84 units, capital stem 92, horizontal curve strokes about 45 to 50 units. Default.
- Round letters: ovals, not geometric circles. Default.
- Terminals and corners: bracketed slab foot serifs, sloped wedge head serifs on lowercase ascenders and x-height stems, ball terminals on a, c, f, j, r, y and some figures. Default.
- Width and spacing: proportional; sidebearings set by rule from the side's kind (serifed stem, round, open, diagonal). Default.
- Italic: a true italic for the lowercase (single-storey a and g, f with a descender, exit strokes instead of foot serifs, lower-springing arches), slanted 10 degrees and 8 percent narrower; capitals are sloped romans. Default.
- Figures: lining, proportional. Default.
- Seed set: n o H 0 7, plus a, e, g (the letters where humanist structure shows most). Default.

## Parameters (the generator reads these)
- unitsPerEm: 1000
- ascender / descender (line metrics): 900 / -260
- x-height / cap height: 468 / 670 (lowercase ascender 720, descender -225, figure height 650)
- stem weight, contrast, overshoot, slant: lowercase stem 84, capital stem 92; pen at 20 degrees; overshoot 12; italic angle -10 (leans right)

## Character set
Basic Latin printable characters U+0020 to U+007E (95 characters), plus the typographic marks body text needs (Default: the brief did not list punctuation, figures or symbols):

- space
- `! " # $ % & ' ( ) * + , - . /`
- `0 1 2 3 4 5 6 7 8 9`
- `: ; < = > ? @`
- `A B C D E F G H I J K L M N O P Q R S T U V W X Y Z`
- `[ \ ] ^ _` and grave accent `` ` ``
- `a b c d e f g h i j k l m n o p q r s t u v w x y z`
- `{ | } ~`
- U+2013 en dash, U+2014 em dash, U+2018 left single quote, U+2019 right single quote, U+201C left double quote, U+201D right double quote, U+2026 ellipsis

102 codepoints in total. No accented letters (Default; see README known limitations).

## Licence, embedding and version (mark each one Approved or Default)
- Licence text written into the font (source key `license`, name ID 13): "No licence chosen by the user; see PROVENANCE.md". Default.
- Copyright text written into the font (source key `copyright`, name ID 0): "No copyright holder named by the user; see PROVENANCE.md". Default.
- Embedding permission (source key `fsType`): 2, restricted licence embedding. Default.
- Version (source key `version`): 1.000. Default.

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

### R4. Every character in the character set is mapped
- Category: Contents
- Expected: the cmap maps all 102 codepoints listed above, in each style
- Evidence: `cmap-coverage`, tier 4

### R5. No glyph is empty except space
- Category: Contents
- Expected: every glyph has an outline except `space`
- Evidence: `no-empty-glyphs`, tier 4

### R6. Metrics match this spec
- Category: Contents
- Expected: unitsPerEm 1000, ascender 900, descender -260, x-height 468, cap height 670
- Evidence: `metrics-match`, tier 4; `advances-present`, tier 5

### R7. Each style loads in Chrome and is not substituted
- Category: Behavior
- Expected: the face loads; `document.fonts.check` is true; sample "Handgloves quickly jump" renders at a different width than in serif and monospace
- Evidence: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback` and `differs-from-monospace-fallback`, tier 5

### R8. Each style maps to its weight and style in the delivered CSS
- Category: Behavior
- Expected: Halverd-Regular.woff2 is declared font-weight 400, font-style normal; Halverd-Italic.woff2 is declared font-weight 400, font-style italic; Chrome loads each for that request
- Evidence: `style-maps-weight-and-style`, run with `verify_browser.py --css fonts.css`, tier 5

### R9. Specimens and kerning
- Category: Presentation
- Expected: specimen at 12, 16 and 48 px shows no clipped or missing glyphs; kerning-pair sheet shows AV, AY, LT, To, Te, Va, Yo, P., T., r. closer with kerning on than off
- Evidence: manual: `text` and `pairs` specimens rendered in Chrome by shoot.sh, read by the agent for these stated properties, tier 3; fresh critic, tier 2

### R10. Humanist feel, observable part: angled stress
- Category: Presentation
- Expected: in the compiled `o`, the thinnest part of the stroke is not at the top or bottom but rotated toward upper left / lower right: the outer and inner contours' topmost points are offset horizontally by at least 15 units
- Evidence: manual: extremes of the two contours of `o` measured from the compiled TTF with fontTools, tier 4

### R11. Humanist feel, observable part: stem weights
- Category: Presentation
- Expected: lowercase stem of `l` 84 units wide at half x-height; capital stem of `I` 92 units wide at half cap height (within 1 unit)
- Evidence: manual: horizontal width of the ink measured from the compiled TTF with fontTools, not read from the generator, tier 4

### R12. Humanist serif for body text: the user approves the look
- Category: Presentation
- Expected: the user says in a message that the look is approved
- Evidence: the user's message, quoted with its date. No tier substitutes for it.

### R13. Names, weight, version, licence and embedding match this spec and PROVENANCE.md
- Category: Metadata
- Expected: family Halverd; style Regular (weight 400, not italic, angle 0) and Italic (weight 400, italic, angle -10); version 1.000; copyright and licence text as above; fsType 2
- Evidence: `metadata-names`, `metadata-weight-and-italic` and `metadata-license-and-embedding`, tier 5

### R14. No unintended change from the known-good version (from V2 on)
- Category: Structure
- Expected: nothing outside the change set changed
- Evidence: `regress.py` checks, tier 5; not applicable for V1

## Not applicable
- R14 regression: this is the first version (V1), there is no earlier known-good version.

## Deliverables
- SPEC.md, PROVENANCE.md, source/, versions/, .ttf and .woff2 per style, fonts.css, specimens/, VERIFICATION.md, README.md

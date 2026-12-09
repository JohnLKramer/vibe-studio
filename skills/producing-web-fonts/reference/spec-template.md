## Font spec (write before drawing, show to the user)

Every requirement is one block with an Evidence field. The Evidence field names the check that will prove the requirement and the evidence tier that check reaches. A check from a script is named by its check id. A check with no script is described in words, starting with "manual:". A requirement with no Evidence entry is a question for the user, not a skipped row.

A subjective requirement, such as "feels like an art deco poster", is split into observable parts plus one human-approval row. The example under Presentation shows how.

```markdown
# <Family> spec

**Use:** web | print | both
**Styles:** <for example Regular 400 normal, Bold 700 normal>
**Provenance mode:** Original | Open licence | Reference-matched (details in PROVENANCE.md)

## Look (the user decides these; mark each one Approved, Reference, or Default)
- Mood and reference material:
- Stroke contrast and stem weight:
- Round letters (geometric circle, oval, squarish):
- Terminals and corners:
- Width and spacing (proportional or monospaced):
- Seed set: n o H 0 7, plus up to three the style depends on:

## Parameters (the generator reads these)
- unitsPerEm:
- ascender / descender:
- x-height / cap height:
- stem weight (vertical strokes), contrast, slant:
- horizontal stroke weight, as a fraction of the stem weight (see "Optical corrections" in glyph-model.md):
- diagonal stroke weight, as a fraction of the stem weight:
- overshoot: round shapes <n> units, pointed shapes <n> units:

## Character set
- <list every character, or name the set and list it in full; the requirements file uses this list>

## Licence, embedding and version (the user decides these; mark each one Approved or Default)
- Licence text written into the font (source key `license`, name ID 13):
- Copyright text written into the font (source key `copyright`, name ID 0):
- Embedding permission (source key `fsType`, value and meaning):
- Version (source key `version`, such as 1.000):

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
- Expected: the cmap maps every codepoint listed above
- Evidence: `cmap-coverage`, tier 4

### R5. No glyph is empty except space
- Category: Contents
- Expected: every glyph has an outline except <names>
- Evidence: `no-empty-glyphs`, tier 4

### R6. Metrics match this spec
- Category: Contents
- Expected: unitsPerEm <n>, ascender <n>, descender <n>, x-height <n>, cap height <n>
- Evidence: `metrics-match`, tier 4; `advances-present`, tier 5

### R7. Each style loads in Chrome and is not substituted
- Category: Behavior
- Expected: the face loads; `document.fonts.check` is true; sample "<text>" renders at a different width than in serif and monospace
- Evidence: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback` and `differs-from-monospace-fallback`, tier 5

### R8. Each style maps to its weight and style in the delivered CSS
- Category: Behavior
- Expected: <file> is declared font-weight <n> and font-style <normal|italic>, and Chrome loads it for that request
- Evidence: `style-maps-weight-and-style`, run with `verify_browser.py --css fonts.css`, tier 5

### R9. Specimens and kerning
- Category: Presentation
- Expected: specimen at 12, 16 and 48 px shows no clipped or missing glyphs; kerning-pair sheet shows <pairs> closer with kerning on
- Evidence: manual: `text` and `pairs` specimens rendered in Chrome by shoot.sh, read by the agent for these stated properties, tier 3; fresh critic, tier 2

### R10. Art deco feel, observable part: uniform stem weight
- Category: Presentation
- Expected: every vertical stem is <n> units wide
- Evidence: manual: stem widths measured from the compiled outlines with fontTools and compared with this spec, not read from the generator's parameters, tier 4

### R11. Art deco feel, observable part: geometric round letters
- Category: Presentation
- Expected: the outer contour of o is a circle within <n> units
- Evidence: manual: bounds of o measured with fontTools, tier 4

### R12. Art deco feel: the user approves the look
- Category: Presentation
- Expected: the user says in a message that the look is approved
- Evidence: the user's message, quoted with its date. No tier substitutes for it.

### R13. Names, weight, version, licence and embedding match this spec and PROVENANCE.md
- Category: Metadata
- Expected: family <name>, style <name>, version <n.nnn>, weight class <n>, italic <yes|no>, italic angle <n>, copyright and licence text as above, fsType <n>
- Evidence: `metadata-names`, `metadata-weight-and-italic` and `metadata-license-and-embedding`, tier 5

### R14. No unintended change from the known-good version (from V2 on)
- Category: Structure (regress.py reports each of its checks under its own category; see verification.md)
- Expected: nothing outside the change set in versions/<Family>_V<n>/change_set.json changed
- Evidence: `regress.py` checks, tier 5 (see regression.md); not applicable for V1

## Not applicable
- <category or requirement>: <reason, for example "kerning-pair sheet: monospaced face, the spec lists no kerning pairs">

## Deliverables
- SPEC.md, PROVENANCE.md, source/, versions/, .ttf and .woff2 per style, fonts.css, specimens/, VERIFICATION.md, README.md
```

### Symbols-only variant

A symbols-only family has no alphabet. Replace the Look, Parameters, Character set and metrics parts of the template with these, and keep the rest.

```markdown
## Look (mark each one Approved, Reference, or Default)
- Symbols and what each one means:
- Fill style (filled, outlined, stroke only):
- Stroke weight:
- Seed set: one filled, one outlined, one stroke-only, one diagonal or curved, one composite:

## Parameters
- unitsPerEm / ascender / descender:
- Symbol box (font units): x <min> to <max>, y <min> to <max>
- Optical margin inside the em: <n> units
- Vertical alignment: centred on the math axis at y = <n> | sitting on the baseline
- Advance width: uniform <n> units | proportional (say why)
- x-height and cap height: not applicable

## Codepoints (every symbol, one line each)
- U+<XXXX> <glyph name>: <meaning>; Unicode character | Private Use Area

### S1. Every listed codepoint is mapped
- Category: Contents
- Expected: the cmap maps every codepoint in the list above
- Evidence: `cmap-coverage`, tier 4

### S2. Every symbol sits inside the symbol box
- Category: Contents
- Expected: every glyph's bounds inside x <min>..<max>, y <min>..<max>
- Evidence: `within-symbol-box`, tier 4

### S3. Vertical alignment
- Category: Contents
- Expected: every symbol's bounding-box centre is within <n> units of y = <axis>
- Evidence: `vertical-alignment`, tier 4; `symbols-grid` specimen read by the agent, tier 3

### S4. Uniform advance
- Category: Contents
- Expected: every symbol's advance width is <n>, except .notdef and <names in emptyOk>
- Evidence: `uniform-advance`, tier 4, with the advance it reports compared with <n>

### S5. Kerning
- Category: Presentation
- Expected: not applicable unless pairs are listed here
```

## Contents requirements file

`verify_contents.py` reads the values above from a JSON file. Write it from `SPEC.md`, never from the generator. For an alphabetic family:

```json
{
  "codepoints": [32, 48, 55, 72, 110, 111, 120],
  "unitsPerEm": 1000,
  "ascender": 800,
  "descender": -200,
  "xHeight": 500,
  "capHeight": 700,
  "emptyOk": ["space"],
  "symbolBox": null
}
```

For a symbols-only family, `xHeight` and `capHeight` are null and `symbolBox` is `[xMin, yMin, xMax, yMax]`. Add the optional keys for S3 and S4:

```json
{
  "codepoints": [57344, 57345, 57346, 57347, 57348],
  "unitsPerEm": 1000,
  "ascender": 800,
  "descender": -200,
  "xHeight": null,
  "capHeight": null,
  "emptyOk": [],
  "symbolBox": [100, -100, 900, 700],
  "uniformAdvance": true,
  "verticalAlign": {"axis": 300, "tolerance": 0}
}
```

Leave out `uniformAdvance` for proportional widths, and `verticalAlign` for symbols that sit on the baseline.

## Metadata requirements file

`verify_metadata.py` reads R13 from a JSON file, one per style. Write it from `SPEC.md` and `PROVENANCE.md`, never from the generator:

```json
{
  "family": "Mini Alpha",
  "style": "Bold",
  "weightClass": 700,
  "italic": false,
  "italicAngle": 0,
  "fsType": 2,
  "copyright": "No copyright holder named by the user; see PROVENANCE.md",
  "license": "No licence chosen by the user; see PROVENANCE.md",
  "version": "1.000"
}
```


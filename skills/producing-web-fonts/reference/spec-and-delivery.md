# Spec and delivery templates

This file holds the templates for `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`, the delivery `README.md` and the `@font-face` CSS. Fill in every one. A section left blank is a decision nobody made.

Check ids and evidence tiers are defined in `verification.md`. Provenance modes and the licence questions are in `provenance.md`. Version names and change sets are in `regression.md`.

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

## Provenance record (PROVENANCE.md)

```markdown
# <Family> provenance

**Mode:** Original | Open licence | Reference-matched
**Recorded:** <date>, from the user's message of <date> | Default: the user could not be reached

## Source
- Original: the user's description, and the user's statement that no existing font was used:
- Open licence: source font name, where obtained, licence name and version, source copyright notice, reserved font names, licence file in this folder:
- Reference-matched: reference font name and maker if known, reference images in references/, where they came from, features being matched:

## Statement given (Reference-matched only)
- Date:
- Wording: "Imitating the look of an existing font raises questions that this skill cannot answer. You are responsible for resolving them. PROVENANCE.md records what the reference was."

## Outlines
- How the outlines were made: drawn by the generator in source/ from the parameters in SPEC.md
- No outlines were traced, converted or copied from a font file: yes | Open licence mode, see Source

## Licence, embedding and version
- Licence text in the font (name ID 13), and who chose it: Approved by the user | Default
- Copyright text in the font (name ID 0), and who gave it: Approved by the user | Default
- Embedding permission: fsType <n> (<meaning>), Approved by the user | Default
- Version: <n.nnn>, Approved by the user | Default
- Cleared for embedding in web pages: yes | no (no web files are delivered) | not confirmed (DRAFT)
```

The "Cleared for embedding in web pages" line is the user's decision. It is not derived from the fsType value. See "Cleared for embedding in web pages" in `provenance.md`.

## Test record (VERIFICATION.md)

Every requirement gets one block with all six fields. A block that says only PASS is not accepted.

```markdown
# <Family> verification

**Build under test:** <Family>_V<n>
**Known-good version:** <Family>_V<n> | none (a required check failed)

## Files checked (SHA-256)
- <Family>-Regular.ttf: <hash>
- <Family>-Regular.woff2: <hash>

## Test environment
- Date:
- Operating system and version:
- Browser and version: Google Chrome <version>, headless
- Tools and versions: uv <v>, fonttools <v>, brotli <v>, opentype-sanitizer <v>, pillow <v> (FreeType), numpy <v>, hb-view <v> (only if preflight.sh found it)
  (copy these from the output of preflight.sh)

## Results

### R4. Every character in the character set is mapped
- Input or action: `bash scripts/run.sh verify_contents.py <Family>-Regular.ttf requirements.json`
- Expected: cmap maps all <n> required codepoints
- Actual: <the check's actual text, copied>
- Check id: `cmap-coverage`
- Evidence tier: 4 (known reference)
- Result: PASS | FAIL

### R12. The user approves the look
- Input or action: specimens/<file>.png shown to the user on <date>
- Expected: the user approves in a message
- Actual: "<the user's words>" (<date>) | no reply: DRAFT
- Check id: manual: the user's approval message
- Evidence tier: user approval
- Result: PASS | FAIL | NOT APPROVED (DRAFT)

## Not applicable
- <category or requirement>: <reason>

## Regression (from V2 on)
- Compared: <Family>_V<old> against <Family>_V<new>, style <style>
- Change set: versions/<Family>_V<new>/change_set.json, written before the revision; extended after the check: no | yes, by the user's message of <date>
- Result per check id, with every offending glyph and its old and new values

## Fresh critic
- Input: <specimen image> and the brief only
- Summary (under 150 words): <copied>
- What changed because of it: <changes, or none>. This is advice, not approval.

## Scope
- Checked: <what the results above cover, at the tiers they reached>
- Self-review only: <requirements that reached only tier 1>
- Not checked: hinting; print output; scripts other than those listed in SPEC.md; <anything else not run>
- This record does not claim that the font is bug-free, hinted, complete for any script not listed in SPEC.md, or cleared for any use.
```

## README (in the delivered folder)

The status line is the first line of the README and of the final report, above the title. It reads `Approved by <name> on <date>` only if the user approved the look in a message. Otherwise it reads `DRAFT: look not approved by the user`. The agent never writes "approved" for something the user has not approved.

```markdown
Approved by <name> on <date> | DRAFT: look not approved by the user

# <Family>

**Embedding permission:** fsType <n> (<meaning>), <chosen by the user on <date> | a default the user has not confirmed>. The user must confirm this before publishing the font.

<DRAFT run only:> **Not cleared for use or embedding:** these files are for review. They are not cleared for use or embedding until the user confirms the licence and the fsType.

## Contents
- <Family>-<Style>.ttf: desktop and print font, <n> glyphs.
- <Family>-<Style>.woff2: web font for the same style.
- fonts.css: the @font-face rules for every style.
- source/: the generator and its parameters. Do not edit the JSON sources by hand.
- versions/: every revision, including failed ones. Known-good version: <Family>_V<n>.
- specimens/: <each image and what it shows, including the kerning-pair sheet>
- SPEC.md, PROVENANCE.md, VERIFICATION.md.

## Using it on a web page
<link fonts.css, then set font-family: "<Family>" and the weight and style per face>

## Meaning of the symbols (symbols-only families with Private Use Area characters)
Characters from U+E000 to U+F8FF, and those in the supplementary private use planes (U+F0000 and above), have no meaning to screen readers or search engines. Keep the visible text or a label next to every use of this font, for example a visually hidden text label, and mark the symbol itself aria-hidden="true".

## Implemented
- <what works, and the VERIFICATION.md requirement that shows it>

## Known limitations
- <anything skipped, approximated, failed or untested, stated plainly>
- <every Default decision the user has not confirmed>

## How to rebuild
1. `bash <skill>/scripts/preflight.sh`
2. `uv run --no-project --isolated --with <package> python -I source/make_font.py` to write the JSON sources, with one `--with` for each package the generator imports, and none if it uses only the standard library. Packages used: <each package, or none>
3. `bash <skill>/scripts/run.sh compile_font.py source/build/<Family>-<Style>.json <out_dir>` for each style
4. Re-run the checks in VERIFICATION.md against the new files.
```

Leave the "Meaning of the symbols" section out for an alphabetic family, and for a symbols family that uses only standard Unicode characters.

If the user has explicitly marked a face as not cleared for embedding in web pages, the README says so under the status line, and the WOFF2 and CSS for that face are not delivered. The fsType value never decides this. A DRAFT run, where the user could not be reached, still delivers the TTF, WOFF2 and CSS for review, with the "Not cleared for use or embedding" line. See "Cleared for embedding in web pages" in `provenance.md`.

## CSS (fonts.css)

One rule per style. The weight and style must match the font's OS/2 weight class and italic flag, which `style-maps-weight-and-style` checks.

Leave out the rule for a face only when the user has explicitly marked that face not cleared for embedding in web pages. The fsType value never decides this, and a DRAFT run keeps every rule. See "Cleared for embedding in web pages" in `provenance.md`.

```css
@font-face {
  font-family: "<Family>";
  src: url("<Family>-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

For a symbols-only family, add `unicode-range` with the family's codepoints, so the browser uses the font only for those characters.

## Folder layout

```
fonts/<family>/
  SPEC.md
  PROVENANCE.md
  source/make_font.py
  source/build/<Family>-<Style>.json
  versions/<Family>_V1/
  versions/<Family>_V2/change_set.json
  <Family>-<Style>.ttf
  <Family>-<Style>.woff2
  fonts.css
  specimens/*.html, specimens/*.png
  references/        # Reference-matched mode only: the reference images
  VERIFICATION.md
  README.md
```

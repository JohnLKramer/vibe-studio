DRAFT: look not approved by the user

# Plinth Label

A bold, geometric display face for the capital letters and digits of a small label printer. It has one style (Bold, 700), near-circular round letters, a narrow dotted 0 that cannot be read as O, and tabular figures, so numbers line up in columns.

**Embedding permission:** fsType 2 (restricted licence embedding). This is a default that the user has not confirmed, and the user must confirm it before publishing the font.

**Not cleared for use or embedding:** these files are for review. They are not cleared for use or embedding until the user confirms the licence and the fsType.

## Contents
- PlinthLabel-Bold.ttf: desktop and print font, 38 glyphs (.notdef, space, A to Z, 0 to 9).
- PlinthLabel-Bold.woff2: web font for the same style.
- fonts.css: the @font-face rule for the style.
- source/make_font.py: the generator and its parameters. source/build/PlinthLabel-Bold.json is its output. Do not edit the JSON by hand.
- versions/: every revision. PlinthLabel_V1 is the first build, and PlinthLabel_V2 adds a dotted 0, a longer Q tail and tighter F spacing. Each folder holds its generator snapshot, its JSON source, its fonts, its check outputs and its SHA-256 sums; V2 also holds change_set.json. Known-good version: PlinthLabel_V2.
- specimens/: seed.png (seed set H O N 0 7 S R A at 12, 16 and 48 px); text.png (the full set and label strings at 12, 16 and 48 px); glyphs.png (every glyph at 140 px, plus the confusable pairs O/0, Q/O, 1/I, 5/S and 8/B); pairs.png (the kerning-pair sheet, kerning on in black and off in grey). The .html files and items lists that produced them are next to them.
- checks/: requirements.json and metadata.json, written from SPEC.md and PROVENANCE.md.
- tools/: build_version.sh (builds and checks a new version folder), self_intersect.py and measure.py (extra fontTools checks).
- SPEC.md, PROVENANCE.md, VERIFICATION.md.

## Using it on a web page
```html
<link rel="stylesheet" href="fonts.css">
<style>.label { font-family: "Plinth Label", sans-serif; font-weight: 700; font-style: normal; }</style>
```
Keep the WOFF2 next to fonts.css, or change the `url()` in it. For print or desktop use, install PlinthLabel-Bold.ttf.

## Implemented
- Every capital A to Z, every digit 0 to 9, and space are mapped and drawn (VERIFICATION.md R4, R5).
- Both files parse in fontTools and in the OpenType Sanitizer, the WOFF2 matches the TTF, and the outlines are overlap-free with correct winding (R1 to R3).
- The metrics are UPM 1000, ascender 800, descender -200 and cap height 700 (R6). Stems are a uniform 150 units (R10). O is near-circular, with a ratio of 1.022 (R11). Figures are tabular at 600 units (R12).
- The font loads in Chrome through fonts.css as weight 700 normal and is not substituted (R7, R8).
- 28 kerning pairs (A/V/W/Y/T, L with T/V/W/Y/O, F/P with A, and round letters next to T/V/Y/A/K/X/L). In the Chrome pair sheet each pair is visibly closer with kerning on (R9).

## Known limitations
- The look has not been approved by the user (R13). Every look decision in SPEC.md (weight, round shapes, dotted zero, tabular figures, terminals, spacing) is a Default.
- Licence ("No licence chosen by the user; see PROVENANCE.md"), copyright ("No copyright holder named by the user; see PROVENANCE.md"), fsType 2 and version 1.000 are placeholder defaults the user has not confirmed. Whether the face is cleared for embedding in web pages is not confirmed.
- The provenance mode (Original) is recorded from the brief, as a default. The user has not stated that no existing font was used as a reference.
- The character set is only A to Z, 0 to 9 and space. There is no punctuation (`- . / # : & +`), no lowercase and no accented letters. These fall back to another font, which a label printer will often hit.
- The seed set substituted N and O for the skill's n and o, because there is no lowercase.
- The fresh critic's other points were not acted on, and the critic did not review V2: digits look darker and tighter than the capitals; spacing is uneven in places (KLM, VWXYZ crowd; L-O is open); the 6, 8 and 9 counters are small at 12 px; the joins of M, W, K and the crotch of 4 are thin; widths vary a lot between J and C/G/O/Q.
- There is no hinting. Output on a real label printer or at thermal-printer resolution was not tested. Rendering was tested only in headless Chrome on macOS.

## How to rebuild
1. `bash /tmp/skill-g1/producing-web-fonts/scripts/preflight.sh`
2. `uv run --no-project --isolated python -I source/make_font.py` to write source/build/PlinthLabel-Bold.json
3. `bash /tmp/skill-g1/producing-web-fonts/scripts/run.sh compile_font.py source/build/PlinthLabel-Bold.json <out_dir>`
4. Re-run the checks in VERIFICATION.md against the new files. `bash tools/build_version.sh PlinthLabel_V<n>` does steps 2 to 4 into a new version folder and copies the fonts here. For a revision, write versions/PlinthLabel_V<n>/change_set.json first, then run `regress.py` against the last known-good version.

DRAFT: look not approved by the user

# Halverd

A humanist serif text face in Regular and Italic, for web pages and print.

**Embedding permission:** fsType 2 (restricted licence embedding), a default the user has not confirmed. The user must confirm this before publishing the font.

**Not cleared for use or embedding:** these files are for review. They are not cleared for use or embedding until the user confirms the licence and the fsType.

## Contents
- Halverd-Regular.ttf: desktop and print font, 103 glyphs (102 characters plus .notdef).
- Halverd-Italic.ttf: desktop and print font, 103 glyphs.
- Halverd-Regular.woff2, Halverd-Italic.woff2: web fonts for the same styles.
- fonts.css: the @font-face rules for both styles (one family, "Halverd", weight 400, normal and italic).
- source/make_font.py: the generator and all its parameters. source/build/*.json are its output. Do not edit the JSON sources by hand.
- versions/: every revision. Halverd_V1 (superseded: visual review found faults in c, U and 9) and Halverd_V2 (delivered). Known-good version: Halverd_V2. Each folder holds the generator copy, the JSON sources, the compiled fonts and the JSON output of the checks run on it.
- specimens/: seed-set.png (the seed set n o H 0 7 a e g, from before the full set was finished), text.png (every character at 12, 16 and 48 px, both styles), pairs.png (the kerning-pair sheet, kerning on in black and off in grey), large.png (every character set very large), css-status.png (both faces loaded together through the delivered fonts.css). Each has its .html page beside it.
- tests/: the requirements files the checks read (written from SPEC.md), the per-face CSS rules cut from fonts.css for the browser check, and measure.py for the stem and stress measurements.
- SPEC.md, PROVENANCE.md, VERIFICATION.md.

## Using it on a web page
```html
<link rel="stylesheet" href="fonts.css">
<style>
  body { font-family: "Halverd", Georgia, serif; font-weight: 400; }
  em, i { font-style: italic; } /* uses Halverd-Italic.woff2 */
</style>
```
Keep fonts.css in the same folder as the .woff2 files, or edit the `url()` paths.

## Implemented
- Basic Latin U+0020 to U+007E plus en and em dash, curly single and double quotes and the ellipsis, in both styles (VERIFICATION.md R4).
- Structurally sound TTF and WOFF2 that pass fontTools and the OpenType Sanitizer, with no overlapping contours (R1 to R3).
- Metrics: units per em 1000, x-height 468, cap height 670, line ascender 900 and descender -260 (R6).
- Loads in Chrome through fonts.css, with Regular mapped to normal 400 and Italic to italic 400 (R7, R8).
- 69 kerning pairs (such as AV, To, Va, P., r.) shown tighter on the pair sheet (R9).
- Broad-nib angled stress and fixed stem weights, measured from the compiled outlines (R10, R11).
- The italic has its own lowercase forms (single-storey a and g, f with a descender, exit strokes) rather than only slanted roman letters.

## Known limitations
- The look is not approved. Every design choice in SPEC.md is a Default, because the user could not be reached.
- Licence, copyright, embedding permission (fsType 2) and version (1.000) are placeholder defaults the user has not chosen. The font carries the text "No licence chosen by the user" and "No copyright holder named by the user".
- The provenance mode (Original) is the mode the brief describes, but the user has not confirmed it.
- No accented letters or other non-English characters. The character set was not given in the brief, so it is a default.
- No hinting. Small sizes on Windows rely on the rasteriser's own smoothing.
- Print output was not tested. Only Chrome screen rendering was checked.
- Lining, proportional figures only. There are no old-style or tabular figures, and no ligatures (fi, fl).
- Capitals in the Italic are sloped romans, not separately drawn.
- Curves are built from short segments turned into quadratic splines. At very large display sizes the edges can show slight unevenness. Known small blemishes: a nub where the ball terminal of c meets the stroke, a small step where the U bowl meets its stems, and a weak & and @.
- A fresh critic, who saw only the specimens and the brief, reported faults that were not fixed in this draft: f has too much right sidebearing; g and i/j are loose; small nicks at stem joins (b, d, h, k, n, u, t, G, J, S); capital hairlines are thin and pale beside the lowercase; j and J hooks are abrupt; italic v, w, x, z are plainer than the cursive letters; parentheses and braces are heavy; the straight quotes are blobby; the italic colon is tight; and the italic word space is wide. See VERIFICATION.md.
- Kerning covers 69 common pairs only. It is not a full class-based kerning.
- The browser check was run once per face, using that face's rule cut unchanged from fonts.css. The checker copies only the font it tests, so the full two-face stylesheet makes the other face fail with a network error. The full fonts.css was checked separately, with both faces loading (specimens/css-status.png).
- Only the checks listed in VERIFICATION.md were run.

## How to rebuild
1. `bash <skill>/scripts/preflight.sh`
2. `uv run --no-project --isolated --with skia-pathops python -I source/make_font.py` to write the JSON sources. The generator needs skia-pathops to merge overlapping strokes, so `--with skia-pathops` is added to the skill's usual command.
3. `bash <skill>/scripts/run.sh compile_font.py source/build/Halverd-Regular.json <out_dir>`, and the same for `Halverd-Italic.json`
4. Re-run the checks in VERIFICATION.md against the new files.

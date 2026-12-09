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

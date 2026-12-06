DRAFT: look not approved by the user

# Isobar Symbols

Ten weather symbols in one font (Regular), for web pages and print. Each symbol is on its standard Unicode weather character.

**Embedding permission:** fsType 2 (restricted licence embedding), a default the user has not confirmed. The user must confirm this before publishing the font.

**Not cleared for use or embedding:** these files are for review. They are not cleared for use or embedding until the user confirms the licence and the fsType.

## The symbols

| Character | Glyph | Meaning |
|---|---|---|
| U+2600 ☀ | sun | sunny, clear day |
| U+1F319 🌙 | crescent_moon | clear night |
| U+2601 ☁ | cloud | cloudy |
| U+26C5 ⛅ | sun_behind_cloud | partly cloudy |
| U+1F327 🌧 | cloud_rain | rain |
| U+1F328 🌨 | cloud_snow | snow showers |
| U+26C8 ⛈ | thunder_cloud_rain | thunderstorm |
| U+2744 ❄ | snowflake | freezing, snow |
| U+1F32B 🌫 | fog | fog, mist |
| U+2602 ☂ | umbrella | take an umbrella |

## Contents
- IsobarSymbols-Regular.ttf: desktop and print font, 11 glyphs (the ten symbols and .notdef).
- IsobarSymbols-Regular.woff2: web font for the same style.
- fonts.css: the @font-face rule, limited by `unicode-range` to the ten characters.
- source/: the generator `make_font.py` and the JSON source it writes (`source/build/`). Do not edit the JSON by hand.
- versions/: every revision. IsobarSymbols_V1 failed one browser check and is kept. Known-good version: IsobarSymbols_V1a. Each folder holds the generator, the source, the fonts, the CSS and the JSON output of every check.
- specimens/: `symbols-grid.png` (every symbol with its codepoint), `seed-grid.png` (the proposed seed set: cloud, sun, snowflake, rain, thunderstorm), `text.png` (the symbols at 12, 16 and 48 px, alone and in a line of text). There is no kerning-pair sheet: the font has no kerning (see Known limitations).
- requirements.json and metadata.json: the expected values the checks compare against, written from SPEC.md and PROVENANCE.md.
- SPEC.md, PROVENANCE.md, VERIFICATION.md.

## Using it on a web page

```html
<link rel="stylesheet" href="fonts.css">
<span class="wx" aria-hidden="true">&#x26C5;</span><span class="visually-hidden">Partly cloudy</span>
```

```css
.wx { font-family: "Isobar Symbols", sans-serif; }
```

Keep `fonts.css` next to the WOFF2, or change its `url()`. Because of `unicode-range`, the font only applies to the ten symbols, so it can be listed first in a stack with a text font.

## Meaning of the symbols
These are standard Unicode characters, but screen readers announce them by their Unicode names (for example "sun behind cloud"), which may not be the wording you want, and some read emoji names. Keep visible text or a label next to every use, and mark the symbol itself `aria-hidden="true"`.

Several of these characters are emoji. If text has an emoji variation selector (U+FE0F) after a symbol, some browsers and systems may show the colour emoji instead of this font. This was not tested.

## Implemented
- All ten symbols mapped and drawn, with no empty glyphs (VERIFICATION.md S1, R5).
- Files parse in fontTools and the OpenType Sanitizer; the WOFF2 holds the same glyphs as the TTF; no overlapping contours; correct winding (R1 to R3).
- Every symbol inside the symbol box, centred on y = 300, with a uniform 1100-unit advance (S2 to S4).
- Loads in headless Chrome through fonts.css and is not replaced by a fallback font (R7, R8).
- Names, version, weight, copyright, licence and fsType match SPEC.md (R13).
- Round-capped strokes measured at 72 units (R10).

## Known limitations
- DRAFT: no one but the agent has looked at the design. Every look choice (which ten symbols, filled style, stroke weight, family name, single Regular style) is a Default in SPEC.md.
- Licence, copyright notice, fsType 2 and version 1.000 are placeholders the user has not chosen (Default in SPEC.md and PROVENANCE.md). The licence and copyright text in the font say that no choice was made.
- Cleared for embedding in web pages: not confirmed (DRAFT).
- At 12 and 16 px, cloud with rain, cloud with snow and thunder cloud and rain are hard to tell apart (VERIFICATION.md R11, FAIL). The fresh critic also noted: snow dots read as hail, uneven visual weight between solid and stroked symbols, the small sun in "partly cloudy" crowds the cloud at 12 px, the plain cloud looks small next to the moon, and the fog bars read as an underlined cloud. None of these were changed, because they are design decisions for the user.
- Kerning not applicable: uniform advance symbols, no pairs specified; no kerning-pair sheet.
- No hinting. Not tested in print, in browsers other than Chrome, or on Windows or Linux.
- No space or text characters are included.

## How to rebuild
1. `bash /tmp/skill-g3/producing-web-fonts/scripts/preflight.sh`
2. `uv run --no-project --isolated --with skia-pathops --with fonttools python -I source/make_font.py` to write `source/build/IsobarSymbols-Regular.json` (the generator needs skia-pathops for boolean shape operations and fontTools pens, hence the two `--with` flags)
3. `bash /tmp/skill-g3/producing-web-fonts/scripts/run.sh compile_font.py source/build/IsobarSymbols-Regular.json versions/IsobarSymbols_V<next>` and copy the TTF and WOFF2 to the folder root
4. Re-run the checks listed in VERIFICATION.md against the new files, and `regress.py` against IsobarSymbols_V1a with a change set written before the edit.

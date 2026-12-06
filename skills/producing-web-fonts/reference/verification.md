# Verification

This file says how strong each kind of evidence is, which script check proves which requirement, and the rules that stop evidence from being weaker than it looks. The `SPEC.md` Evidence field and the `VERIFICATION.md` record both use these names. The templates are in `spec-and-delivery.md`.

## Evidence tiers

An evidence tier says how strong a piece of verification is. From weakest to strongest:

1. **Self-review.** The agent looked at its own output or reviewed its own code.
2. **Fresh review.** A separate agent saw only the finished artifact and the requirement, with no creation history, and reported what it found.
3. **Observation.** The user or agent observed the behavior directly, for example by loading the font in a real browser and reading the screenshot.
4. **Known reference.** The result was compared to an independently known value, such as the units per em in the spec, or the character list the user supplied.
5. **Format-aware tool.** Software that implements the font format parsed, measured or rendered the file, such as `fontTools`, the OpenType Sanitizer or a browser.

The final report states the tier for each requirement. A claim that rests on tier 1 is reported as a self-review, not as verified.

A requirement may name a tier in its Evidence field only if the agent can actually reach that tier. If the tool for a tier is missing, the Evidence field names the tier that is reachable, and the report says which higher tier was not reached and why.

Reading a Chrome screenshot of the delivered file for one stated, observable property, such as "no glyph is clipped" or "AV is closer with kerning on", is tier 3. Judging whether the design looks right, or matches the mood of the brief, is tier 1 no matter how carefully it is done. A tier 1 judgment never passes a look requirement. Only the user's approval does.

## How the scripts report

Each check script prints a JSON list. Every item has these keys: `id`, `category`, `tier`, `expected`, `actual` and `status`. The status is `PASS`, `FAIL` or `N/A`.

Each script exits 0 when no check fails, 1 when any check fails, and 2 when it cannot run, for example because a file is missing or an input is malformed. Exit 2 is not a failed check and not a pass. The agent fixes the cause and runs the script again.

Run every script through `run.sh`, never with bare `python3`:

```
bash scripts/run.sh verify_structure.py <font.ttf> <font.woff2>
bash scripts/run.sh verify_contents.py <font.ttf> <requirements.json>
bash scripts/run.sh verify_metadata.py <font.ttf> <metadata.json>
bash scripts/run.sh verify_browser.py <font.woff2> <family> <sample> [--css fonts.css] [--chrome PATH]
bash scripts/run.sh regress.py <old.ttf> <new.ttf> <change_set.json>
```

Run the structure, contents, metadata and browser checks once for each style. `regress.py` is described in `regression.md`.

`verify_browser.py` builds its own `@font-face` rule from the font unless `--css` names a stylesheet. Pass the delivered `fonts.css` with `--css`, so the check tests the CSS the user gets. The stylesheet may declare every style. Each `url(...)` is resolved from the stylesheet's own folder, and every file it names is copied next to the test page at the same relative path, so every face can load. If a named file is missing, a `url(...)` is not a path inside the stylesheet's folder (an absolute path, a scheme such as `https:`, `file:` or `data:`, a `//host` path, or a path that leaves the folder, including through `..`, `%2e%2e` or a symlink), or the stylesheet has an `@import`, the script stops with exit 2 and names the url. Run the script once per style; each run judges the face whose `url(...)` names that style's file, and measures the text at that style's weight and style. The file the stylesheet loads under that name must be the WOFF2 named on the command line, or a byte-identical copy of it (same SHA-256). Otherwise the script stops with exit 2 and names both files, so a stale copy next to `fonts.css` is never tested in place of the new build.

The requirements file for `verify_contents.py` is one JSON object with exactly these keys: `codepoints` (list of int), `unitsPerEm`, `ascender`, `descender` (zero or negative), `xHeight` and `capHeight` (int, or null for a symbols-only family), `emptyOk` (glyph names allowed to have no outline, such as `"space"`), and `symbolBox` (`[xMin, yMin, xMax, yMax]`, or null for an alphabetic family). It may also have two optional keys, for symbols-only families or any family whose spec asks for them:

- `uniformAdvance`: `true` runs `uniform-advance`. `false`, for proportional widths, runs no check.
- `verticalAlign`: `{"axis": <int>, "tolerance": <int>}` runs `vertical-alignment`.

When an optional key is absent, its check is not run and not listed in the output.

The requirements file for `verify_metadata.py` is one JSON object with exactly these keys: `family` and `style` (strings), `weightClass` (int), `italic` (true or false), `italicAngle` (number), `fsType` (int), `copyright` and `license` (non-empty strings), and `version` (a string such as `"1.000"`).

The agent writes both files from `SPEC.md` and `PROVENANCE.md`. They must not be written from the generator's parameters or from the compiled font, because then the check compares the generator with itself.

## The verification matrix

Each requirement belongs to one of five categories: Structure, Contents, Behavior, Presentation and Metadata. A category that does not apply is recorded as not applicable, with the reason. It is never skipped silently. For example, kerning in a monospaced or symbols-only face is recorded as "Presentation, kerning-pair sheet: not applicable, the spec lists no kerning pairs".

The checks below are every check id the scripts report. The category and tier are the ones the script writes into its output.

### Structure

The file parses in two independent parsers. The WOFF2 decompresses to the same glyphs as the TTF. A `.notdef` glyph exists. Outlines have no unintended overlapping contours and use a consistent winding direction.

| Check id | Script | Tier |
|---|---|---|
| `parses-fonttools` | verify_structure.py | 5 |
| `parses-ots` | verify_structure.py | 5 |
| `woff2-roundtrip-glyphs` | verify_structure.py | 5 |
| `notdef-present` | verify_structure.py | 5 |
| `no-overlapping-contours` | verify_structure.py | 5 |
| `winding-consistent` | verify_structure.py | 5 |

- `parses-fonttools` proves that fontTools reads every table of the TTF and draws every glyph.
- `parses-ots` proves that the OpenType Sanitizer accepts both the TTF and the WOFF2. This is the second parser. The compiler uses fontTools, so `parses-fonttools` alone does not satisfy the two-parser requirement.
- `woff2-roundtrip-glyphs` proves that the WOFF2 is really WOFF2 and decompresses to the same glyph names and the same outlines as the TTF.
- `notdef-present` proves that glyph ID 0 is named `.notdef`.
- `no-overlapping-contours` proves that no two contours in a glyph fill the same area. It samples a grid of 1/200 em where contour boxes meet, so an overlap thinner than that can be missed. It does not check a single contour that crosses itself.
- `winding-consistent` proves that outer contours run clockwise and holes run counter-clockwise. It also fails, naming the glyph, on a contour with fewer than 3 points or with zero area, because such a contour has no direction.

### Contents

The cmap covers the required characters. No glyph is empty except those meant to be. Units per em, x-height, cap height, ascender and descender match `SPEC.md`. Every glyph has an advance width. For a symbols-only family, every symbol sits inside the symbol box, every symbol has the same advance unless the spec allows proportional widths, and every symbol is centred on the stated axis.

| Check id | Script | Tier |
|---|---|---|
| `cmap-coverage` | verify_contents.py | 4 |
| `no-empty-glyphs` | verify_contents.py | 4 |
| `metrics-match` | verify_contents.py | 4 |
| `advances-present` | verify_contents.py | 5 |
| `within-symbol-box` | verify_contents.py | 4 |
| `uniform-advance` | verify_contents.py | 4 |
| `vertical-alignment` | verify_contents.py | 4 |

- `cmap-coverage` proves that every codepoint in the requirements file is mapped. It lists the missing ones as `U+XXXX`.
- `no-empty-glyphs` proves that every glyph has an outline, except the names in `emptyOk`.
- `metrics-match` proves that units per em, the hhea and OS/2 typo ascender and descender, and the measured tops of `x` and `H` equal the values in the requirements file. The x-height and cap height are measured from the outlines, not read from the OS/2 fields.
- `advances-present` proves that every glyph has a positive advance width.
- `within-symbol-box` proves that every symbol's bounds lie inside the declared symbol box. `.notdef` is not held to the box. For an alphabetic family it reports `N/A`.
- `uniform-advance` proves that every glyph has the same advance width, except `.notdef` and the names in `emptyOk`. On a failure it lists each advance with the glyphs that have it. It runs only when `uniformAdvance` is `true`. It does not compare the advance with a number in `SPEC.md`, so the agent copies the value it reports into `VERIFICATION.md` and checks that it matches the spec.
- `vertical-alignment` proves that every glyph with an outline, except `.notdef`, has its bounding-box vertical centre within `tolerance` units of `axis`. On a failure it names each glyph, its centre and how far it is from the axis. It runs only when `verticalAlign` is given. It has no per-glyph exceptions: a symbol that is off the axis is moved in the generator, not excused in the spec.

### Behavior

In headless Chrome, the font loads through `@font-face`, `document.fonts.check` returns true, and sample text renders at a width different from the fallback fonts, which shows that the browser did not silently substitute. Each style maps to the correct weight and style in CSS.

| Check id | Script | Tier |
|---|---|---|
| `font-loads` | verify_browser.py | 5 |
| `fonts-check-true` | verify_browser.py | 5 |
| `differs-from-serif-fallback` | verify_browser.py | 5 |
| `differs-from-monospace-fallback` | verify_browser.py | 5 |
| `style-maps-weight-and-style` | verify_browser.py | 5 |

- `font-loads` proves that every `@font-face` rule whose `url(...)` names the file under test reaches the status "loaded" in Chrome. It fails when no rule loads that file. Other faces in the stylesheet do not affect it.
- `fonts-check-true` proves that `document.fonts.check`, asked for the font's own weight and style, returns true and that a loaded face has exactly the requested family name. The second half matters, because `document.fonts.check` also returns true when nothing needs loading.
- `differs-from-serif-fallback` and `differs-from-monospace-fallback` prove that the sample text is a different width in the font than in plain serif and plain monospace, all measured at the font's own weight and style. So in a stylesheet with several faces, a Bold run measures the Bold face, and a glyph the Bold lacks falls back and can fail the check. For a symbols-only family, the sample must be the family's own characters, such as its Private Use Area characters.
- `style-maps-weight-and-style` proves that the `@font-face` rule declares the weight and style the font says it has, and that Chrome, asked for that weight and style, loads that face. The weight is OS/2 `usWeightClass`. The style is italic when the OS/2 `fsSelection` italic bit is set or the post table's italic angle is not zero, so an oblique face counts as italic. `make_specimen.py` declares faces by the same rule.

### Presentation

The agent reads a specimen at small, medium and large sizes, and a kerning-pair sheet rendered by Chrome, so that kerning is applied. The user approves the look.

| Check id | Script | Tier |
|---|---|---|
| `pixels-unchanged-outside-change-set` | regress.py | 5 |

- `pixels-unchanged-outside-change-set` proves that every glyph outside a revision's change set renders the same as in the known-good version. It applies only to a revision after the first. See `regression.md`.

The other Presentation evidence has no check id. `make_specimen.py` writes the specimen pages (`text` for sizes 12, 16 and 48 px, `pairs` for the kerning-pair sheet with kerning on and off, `symbols-grid` for symbols) and `shoot.sh` renders them to PNG in Chrome. The agent reads the PNGs for stated properties (tier 3). The fresh critic gives a tier 2 critique. The user's approval message is the only evidence that passes the look row.

### Metadata

Family and style names, weight class, italic angle, version, licence text and embedding-permission flags are present and match `SPEC.md` and `PROVENANCE.md`.

| Check id | Script | Tier |
|---|---|---|
| `metadata-names` | verify_metadata.py | 5 |
| `metadata-weight-and-italic` | verify_metadata.py | 5 |
| `metadata-license-and-embedding` | verify_metadata.py | 5 |

- `metadata-names` proves that the family and style names match. It reads name IDs 16 and 17, or IDs 1 and 2 when the font has no 16 and 17. For the four legacy styles (Regular, Bold, Italic, Bold Italic) it also checks IDs 1 and 2 directly. It also proves that name ID 5 starts with `Version <version>` and that the head table's font revision is the same number.
- `metadata-weight-and-italic` proves that the OS/2 weight class, the italic bit in OS/2 `fsSelection` (bit 0), the italic bit in head `macStyle` (bit 1) and the post table's italic angle match.
- `metadata-license-and-embedding` proves that OS/2 `fsType`, the copyright text (name ID 0) and the licence text (name ID 13) match. A record the font does not have is reported as "missing".

Each failure names the field, the value found and the value expected.

### Regression checks

`regress.py` reports these ids in addition to `pixels-unchanged-outside-change-set`. All are tier 5.

| Check id | Category |
|---|---|
| `self-test-zero-diff` | structure |
| `outlines-unchanged-outside-change-set` | structure |
| `metrics-unchanged-outside-change-set` | contents |
| `cmap-unchanged-outside-change-set` | structure |
| `kerning-unchanged-outside-change-set` | structure |

`regression.md` says what each one proves and how to read its failures.

## Independence rules

- The agent must not mark a requirement as passed on tier 1 alone if a higher tier is available.
- For Presentation checks, a separate agent receives the specimen image and the brief only, and returns a critique. The agent makes no claim of approval based on that critique. Only the user approves a look.
- A tool that was used to generate a value must not be the only tool that verifies it. The compile library's own parse of the file does not count as the second parser. A requirements file copied from the generator does not count as a known reference.

## The fresh critic

The fresh critic is one separate agent, dispatched for Presentation checks when a subagent tool is available.

- It receives the specimen image and the brief only. It must not receive the generator, the spec's Evidence fields, earlier critiques or the creation history.
- It returns a summary under 150 words of what it sees, including faults such as touching letters, pinched counters, uneven weight or symbols that cannot be told apart at small sizes.
- Its findings are advice. They are recorded as tier 2 evidence. They are never approval, and the agent must not write "approved" because the critic found nothing wrong.

If no subagent tool is available, the record says that tier 2 was not reached.

## The renderer rule

Each comparison uses one renderer for both versions being compared.

- Per-glyph checks use Pillow with FreeType. `regress.py` does this.
- Anything that depends on kerning or shaping uses Chrome or `hb-view`. The specimens from `make_specimen.py` are rendered by Chrome through `shoot.sh`.
- A diff between a Pillow image and a Chrome image is invalid, because their anti-aliasing differs.

## The stale-evidence rule

Evidence counts only for the files that are delivered. Any edit to a glyph, a parameter, the generator, the CSS or a compile setting makes every earlier result stale.

- After the last edit, the agent re-runs every check and re-renders every specimen it cites.
- `VERIFICATION.md` records the build the checks ran against: the version name and the SHA-256 of every delivered TTF and WOFF2 (`shasum -a 256 <file>`).
- Before delivering, the agent compares those hashes with the delivered files. If any differ, the evidence is stale and the checks run again.
- A screenshot or specimen older than the font it shows is not evidence for that font.

## Known limitations of the scripts

- `verify_metadata.py` does not check the full name (name ID 4), the PostScript name (name ID 6) or the unique ID (name ID 3). It reads each name record in English, preferring the Windows record.
- `vertical-alignment` measures the bounding box, not the optical centre. A shape that looks off centre while its box is centred passes. The `symbols-grid` specimen, read by the agent, covers that (tier 3).
- `hb-view` is optional. `preflight.sh` prints its version when it is installed and does not fail when it is missing, because no script uses it yet.
- `verify_browser.py` finds the stylesheet's `url(...)` and `@import` references with a pattern, not a CSS parser. It refuses the forms it recognises (a path that leaves the stylesheet's folder, `file:`, `data:`, an absolute or remote address, a scheme-relative `//host` address, an `@import` written with a space). It does not catch an `@import` written without a space, CSS escapes inside `url`, `@import` or `url` names, or a `local(...)` source. A `local(...)` source can let an installed font stand in for the file under test, so write the stylesheet with a `url(...)` source only. These gaps matter only for a stylesheet someone else wrote; the agent writes its own.

# Known-good versions and regression

A revision must not silently change what an earlier approved version did. This file says how revisions are kept, how the agent declares what a revision is meant to change, and how `regress.py` finds everything else that changed.

A known-good version is a font file that passed its recorded checks. It is a different thing from the typographic baseline, the line letters sit on.

## Naming versions

Each full revision is saved as `versions/<Family>_V<n>/`, where `<Family>` is the family name with spaces removed, such as `versions/MiniAlpha_V1/`. A version folder is never overwritten.

- The first revision is `V1`, the next full revision `V2`, and so on.
- A repair of a failed revision is a lettered revision. A repair of `V2` is `V2a`, the next repair `V2b`. The failed `V2` stays in `versions/`.
- Only a revision that passed becomes the known-good version. `VERIFICATION.md` and the README name it, for example "Known-good version: MiniAlpha_V2a".

Each version folder holds the generator and its parameters as they were, the JSON sources, the compiled TTF and WOFF2 files, the change set (from `V2` on), and the JSON output of every check run against it.

## The declared change set

Before each revision after the first, the agent writes down the change set. The change set is what the user's request is meant to change: which glyphs, codepoints, global metrics and kerning pairs. It is written before any glyph is edited, and saved as `change_set.json` in the new version folder.

A request to add Bold, for example, has a change set of the new Bold font and nothing in Regular. The Regular comparison then runs with an empty change set.

The change set is one JSON object with exactly these four keys:

```json
{
  "glyphs": ["n", "m"],
  "codepointsAdded": [109],
  "metrics": [],
  "kerning": [["n", "o"]]
}
```

- `glyphs` is a list of glyph names whose outline or advance width may change, or that may be added or removed. Each name must exist in the old font or the new one.
- `codepointsAdded` is a list of codepoints, as integers, that are new in this revision.
- `metrics` is a list of global metric keys that may change. The keys are `unitsPerEm`, `ascender`, `descender`, `xHeight` and `capHeight`. `ascender` covers the hhea ascent and the OS/2 typo and Windows ascent; `descender` covers the matching descent fields.
- `kerning` is a list of `[left, right]` glyph-name pairs whose kerning value may change, appear or disappear. Each pair must be a kerning pair in the old font or the new one.

A missing key or an unknown key stops the script with exit 2. Use an empty list for a key with nothing to declare.

## Rules learned while building the check

- A change to the top of `x` or `H` is a global metric change. The compiler sets the OS/2 x-height from the top of `x` and the cap height from the top of `H`, so redrawing, adding or removing either glyph can move them. List `xHeight` or `capHeight` in `metrics` when the change does that, as well as the glyph in `glyphs`.
- A glyph listed in `glyphs` does not also allow its kerning pairs to change. List each pair that may change in `kerning`. Removing a glyph removes its pairs, so those pairs must be listed too.
- Every codepoint in `codepointsAdded` must be mapped in the new font and absent from the old one. A codepoint that the old font already maps is not new, and the script stops with exit 2.
- The pixel check renders every glyph alone at 256 pixels per em with Pillow (FreeType), with no kerning or shaping. A glyph counts as changed when any pixel differs by more than 16 out of 255. Before comparing, the script renders the old font twice. That self-test must show zero changed glyphs, or the script stops with exit 2.

## Running the check

After compiling a revision, run the check once for every style that has an earlier known-good version:

```
bash scripts/run.sh regress.py versions/MiniAlpha_V1/MiniAlpha-Regular.ttf versions/MiniAlpha_V2/MiniAlpha-Regular.ttf versions/MiniAlpha_V2/change_set.json
```

A new style with no earlier version, such as a first Bold, has nothing to compare against. It gets the full verification matrix instead.

A requirement that failed in a revision is retested first. Then the full earlier test set runs again.

## What the check compares

Glyphs are matched by name and by codepoint, never by glyph index, so a changed glyph order is not a difference.

- `self-test-zero-diff` proves the pixel renderer gives the same image twice for the old font. If it fails, the script stops before any comparison.
- `outlines-unchanged-outside-change-set` proves that every glyph outside the change set has exactly the same outline, compared through fontTools with composite glyphs decomposed. It also fails for a glyph added or removed outside the change set. This is the primary check and needs no threshold.
- `pixels-unchanged-outside-change-set` proves that every glyph outside the change set renders the same, within the threshold above. It is a second check on the outline comparison.
- `metrics-unchanged-outside-change-set` proves that global metrics not listed in `metrics` are unchanged, and that every glyph outside the change set keeps its advance width.
- `cmap-unchanged-outside-change-set` proves that every codepoint maps to the same glyph name, except added codepoints and glyphs in the change set.
- `kerning-unchanged-outside-change-set` proves that every kerning pair outside the change set keeps its value, and that no pair appears or disappears.

The check does not compare the line gap, the name table or GSUB substitutions. The name table, weight, italic flags and embedding permission of each new version are checked by `verify_metadata.py` against `SPEC.md`, as for any build.

## Reading a failure

Exit 1 means at least one check failed. Each failed check's `actual` field lists every offending item with its old and new values. For example:

- `'n': old 2 contours, 14 points, control box [60, 0, 500, 510], new 2 contours, 14 points, control box [60, 0, 500, 520]` from the outline check.
- `'n': 412 pixels differ by more than 16 (max 255); ink old 9120 px, new 9480 px` from the pixel check.
- `xHeight (OS/2.sxHeight): old 500, new 510` or `'n' advance: old 560, new 580` from the metrics check.
- `U+006F: old 'o', new 'o.alt'` from the cmap check.
- `['A', 'V']: old -60, new -40` from the kerning check. "none" means the pair had no kerning value in that font.

Any difference outside the declared change set is a regression. The agent reports each one with the glyph, the old value and the new value. It must not accept a regression as intended.

The agent must not add an item to the change set after seeing it fail, because that turns the check into a record of whatever changed. Only the user can extend a change set. When the user does, `VERIFICATION.md` records that the change set was extended after the check, what was added, and the user's message that allowed it.

Exit 2 means the check could not run. The message names the cause, such as a change-set glyph that is in neither font. Fix the cause and run it again. Exit 2 is never recorded as a pass.

When a regression is real, the agent repairs it as a lettered revision, recompiles, and runs the check again against the same known-good version.

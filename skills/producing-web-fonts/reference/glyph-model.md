# The glyph model and the font source format

This file describes how glyphs are defined and the JSON source file that `scripts/compile_font.py` turns into a TTF and a WOFF2.

## Glyphs come from shared parameters

Define every glyph from a shared set of parameters, not as a separate drawing. The parameters are stem weight, x-height, cap height, ascender and descender length, contrast between thick and thin strokes, corner and terminal style, and slant for italics.

Each glyph is a function of those parameters plus its own shape rules. A rule such as "all stems are 80 units wide" then becomes something a script can check.

The generator is a script in the delivery's `source/` folder. It reads the parameters and writes the JSON source described below. Run it again for every revision, so that a change to a parameter regenerates every glyph that uses it. Do not edit the JSON source by hand.

## Optical corrections

Readers see strokes and shapes as heavier, longer or lower than they measure. A font drawn to equal measurements looks uneven, so the generator applies four corrections, each as a named parameter in `SPEC.md`:

- **Horizontal strokes are thinner than vertical stems.** A crossbar as thick as the stems looks heavier. Letters affected include A, E, F, H, L, T, f, t and z. Start with a horizontal weight of about 0.9 of the stem and adjust it by eye on the specimen.
- **Diagonal strokes sit between the two.** A diagonal drawn as thick as a vertical looks a little heavier than the vertical and lighter than the horizontal. Affected letters include K, N, R, V, W, X, Y, k, v, w, x, y and 7. Start between the horizontal and vertical weights.
- **Round shapes overshoot flat ones.** The tops and bottoms of o, e, s, C, O, S and 0 extend past the x-height, cap height and baseline by a small amount, so they look the same height as flat letters.
- **Pointed shapes overshoot more than round ones.** A, V, W, v and w that end in a sharp point extend further than round shapes do: start with about 1.5 times the round overshoot, and never less than it. A point flattened to a stem width needs less, in proportion to its flat width.

Where two strokes cross, as in x, X, k, K and #, offset the bars slightly so they look joined, not misaligned.

These are judged on the rendered specimen, not computed from the numbers. A spec row such as "every vertical stem is 80 units wide" measures only vertical stems.

## Building a font

Compile a source file with:

```
bash scripts/run.sh compile_font.py <source.json> <out_dir>
```

The script writes `<Family>-<Style>.ttf` and `<Family>-<Style>.woff2` into `out_dir`, with spaces removed from the family and style. It prints both paths.

From Python, call `compile_font(src_path, out_dir)`. It returns `{"ttf": Path, "woff2": Path}`.

The script checks the whole source before it builds anything. If a key is missing, has the wrong type, or names a glyph that does not exist, it raises `ValueError` with a message naming that key, and the command exits non-zero. It never fills in a missing value.

`fsType`, `copyright`, `license` and `version` are decisions the user makes, not the agent. The compiler has no default for any of them, so a source without one fails. The agent asks the user for them, as `provenance.md` describes, records the answers in `SPEC.md` and `PROVENANCE.md`, and the generator copies them into the source.

## The source file

The source is one JSON object with these keys. All of them are required, and no other keys are allowed.

- `family`: the family name, such as `"Halden Text"`.
- `style`: the style name, such as `"Regular"` or `"Bold Italic"`. A style containing "Italic" sets the italic flags.
- `unitsPerEm`: the size of the em square in font units, usually 1000.
- `ascender`: the top of the line in font units, a positive number.
- `descender`: the bottom of the line in font units, zero or negative.
- `weight`: the weight class, from 1 to 1000. 400 is Regular and 700 is Bold. A weight of 700 or more sets the bold flags.
- `italicAngle`: the slant in degrees. It is negative for a font that leans right, and 0 for upright.
- `fsType`: the embedding permission, written into the OS/2 table. It is 0 (installable), 2 (restricted), 4 (preview and print) or 8 (editable), optionally plus 0x100 (no subsetting) and 0x200 (bitmap embedding only). Any other value is refused.
- `copyright`: the copyright text, written into name ID 0. It must not be empty.
- `license`: the licence text, written into name ID 13 (the licence description). It must not be empty.
- `version`: the version, a number with exactly three decimals such as `"1.000"`. It is written into name ID 5 as `"Version 1.000"` and into the head table's font revision.
- `glyphs`: an object mapping each glyph name to its definition.
- `kerning`: a list of pairs. Use an empty list when there are none.

### Glyphs

Each glyph has three keys:

- `unicode`: the character it maps to, as an integer (`72` for H), or `null` for a glyph with no character.
- `advance`: the advance width in font units.
- `contours`: a list of closed contours. A glyph with no outline, such as `space`, has an empty list.

A glyph named `.notdef` is required. It is the glyph shown for a character the font does not have. Each character can map to only one glyph.

### Contours

A contour is a list of points. Each point is `[x, y, onCurve]`, where `x` and `y` are integers in font units and `onCurve` is `true` or `false`.

These are TrueType quadratic outlines. A point with `onCurve: true` lies on the outline. A point with `onCurve: false` is a control point that pulls the curve between its neighbours. Two control points in a row have an implied on-curve point halfway between them.

Every contour is closed: the last point joins the first. Each contour must have at least 3 points, and at least one of them on-curve. A contour of 1 or 2 points is a dot or a line with no area. `compile_font.py` stops on a contour that breaks either rule.

Draw outer contours clockwise and holes counter-clockwise. That is the TrueType convention, and renderers use it to decide which areas are filled.

`skia-pathops` returns the opposite direction, the PostScript convention. If the generator merges overlaps with it, reverse every contour before writing the JSON, for example by drawing the result through `fontTools.pens.reverseContourPen.ReverseContourPen`. Without that step, `verify_structure.py` fails `winding-consistent`.

This square is a filled box 400 units wide and 700 tall:

```json
[[100, 0, true], [100, 700, true], [500, 700, true], [500, 0, true]]
```

### Kerning

Each kerning entry is `[leftName, rightName, value]`. The value is in font units and is negative to pull a pair closer. Both names must be glyphs in `glyphs`. The pairs are written as a `kern` feature in the GPOS table, which is what browsers read.

## Symbols-only families

A family of symbols, such as mathematical or ornamental marks, has no x-height or cap height. Its spec declares a symbol box instead.

The symbol box is the region of the em square that every symbol must sit inside, with a fixed optical margin on each side. The spec records the box in font units, for example "x from 50 to 950, y from -100 to 700". It also records how symbols align vertically: centred on the math axis, or sitting on the baseline. `within-symbol-box` then confirms that every glyph's bounds fall inside the box.

For symbols centred on an axis, `vertical-alignment` checks that every symbol's bounding-box centre is within a stated tolerance of the axis. Draw each symbol so that its box centre is on the axis. A shape whose outline is lopsided, such as an arrow whose head is wider than its tail, needs to be moved after it is drawn. `examples/mini-symbols/make_font.py` does this for its arrow. The check has no per-glyph exceptions.

The other differences from an alphabetic family are these:

- Each symbol maps to a character. Use the Unicode character when one exists. Otherwise use the Private Use Area, from U+E000 to U+F8FF. The spec lists every codepoint with its glyph name, and the cmap check compares the font against that list.
- Every symbol has the same advance width unless the spec allows proportional widths. `uniform-advance` checks it.
- Kerning is recorded as not applicable unless the spec lists pairs. The source still needs `"kerning": []`.

The source format is the same as for an alphabetic family. The generator's parameters change: instead of x-height and cap height, use the symbol box, the stroke weight, and the margin.

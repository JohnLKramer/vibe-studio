# Summary of five type design readings

This note summarizes one Google Fonts Knowledge article and four chapters of the book *Design With FontForge*. The Google article gives the overall process of making a font. The four chapters go into the practical details: the em square, optical illusions, the first letters to draw, and spacing and kerning.

Sources:
- Google Fonts Knowledge, "How typefaces are designed & fonts are made" (guest article by Jamie Clarke, CC BY-SA 4.0): https://fonts.google.com/knowledge/introducing_type/how_typefaces_are_designed_and_fonts_are_made
- Design With FontForge (CC BY-SA 3.0), chapters:
  - http://designwithfontforge.com/en-US/The_EM_Square.html
  - http://designwithfontforge.com/en-US/Trusting_Your_Eyes.html
  - http://designwithfontforge.com/en-US/Creating_Your_Types_Dna.html
  - http://designwithfontforge.com/en-US/Spacing_Metrics_and_Kerning.html

Fetched 2026-12-07. The automatic fetch tool could not read these pages (the FontForge site has no valid HTTPS certificate, and the Google page is rendered by JavaScript). I downloaded the FontForge pages over plain HTTP, as given, and read the Google page in a headless browser.

## How typefaces are designed and fonts are made (Google Fonts)

#### Who makes typefaces and why

Type designers make typefaces, and many work at type foundries. Modern fonts support more languages and OpenType features than 20th-century fonts, which means more work per font. A typeface can start from a designer's idea (reviving a historical face, following a trend, filling a market gap) or from a commission. A commissioned typeface is often for the exclusive use of the client.

The article argues that new typefaces are still worth making, because each one gives text a different visual tone of voice. Typefaces also make visual hierarchy possible, such as darker headings and differentiated captions.

#### The brief

Experienced designers write a design brief first. It answers five questions:
- What will the typeface be used for (long reading text or short display headlines)?
- What specific requirements does it have (very small sizes, an e-reader, virtual reality)?
- Which languages and characters must it support, including alternates such as small caps?
- How many weights and styles are needed (regular, italic, bold and bold italic are the usual expectation)?
- What existing fonts compete with it, and is the new design distinct enough to justify making it?

Writing the brief down keeps the project from growing beyond its goals, which would increase production time a lot.

#### The process

1. **Sketching.** Designers draw key letters by hand to find the shapes and relationships that make a harmonious group. They often start with lowercase "n" and "o", or with words like "adhesion" or "videospan". Capitals follow, with "H" and "O" giving key dimensions. Consistency is the main goal, and earlier letters often need adjusting as more glyphs are drawn.
2. **Drawing.** Sketches are digitized as Bézier curves: points at the start and end of each line, plus off-curve control points that shape it. These vector outlines form each glyph. Popular editors are FontLab, Glyphs, and Robofont.
3. **Spacing and kerning.** Each glyph gets space on either side, called sidebearings, so that groups of glyphs share a matching rhythm. After all glyphs are drawn, the designer checks every glyph combination and adds kerning for pairs like "VA". Kerning data is stored in the font file.
4. **Masters and interpolation.** For a family with several weights or widths, the designer can draw only the extremes (for example the lightest and heaviest weight). Software generates the in-between styles by interpolation. The hand-drawn extremes are called masters.
5. **Programming.** In OpenType, designers code layout features that substitute or adjust glyphs, either automatically (for example swapping accented glyphs for a language setting) or when the user turns a feature on (stylistic alternates).
6. **Mastering and export.** Mastering means checking that the font has no errors and works correctly. The font is then exported as TTF or OTF.

#### Distribution and licensing

Fonts are sold or given away through creators' own sites, third-party libraries, subscriptions, or software bundles. Every font has a license, even a free one. Licenses are either libre (open source, permitting redistribution and remixing) or proprietary (more restrictive, typical of commercial fonts). Designers and foundries make specimens to show the typeface's features and uses.

#### Terms defined in the article

- **Typeface** and **font**: a typeface is what you see; a font is what you use.
- **Character**: a single unit of language, such as a letter. Closely related to a glyph but not the same.
- **Style**: regular, italic, oblique, and small caps are styles within one typeface.
- **Spaces**: glyphs with no visible strokes but a specific width.
- **Masters**: a complete set of glyphs in one style, used to create intermediate weights.

## The EM Square (FontForge)

The em square is also called the "em size" or UPM (units per em). In metal type, the em was the height of the type piece, taken from the width of a capital "M" so the block was square. Point size is based on it: 10-point type has a 10-point em.

In digital fonts, the em is a number of units:
- OpenType fonts usually use 1000 units per em.
- TrueType fonts conventionally use a power of two, typically 1024 or 2048.

When text is set, the em is scaled to the point size. So a capital "H" that is 700 units high is 7 pt high in 10 pt type.

In FontForge, the em size is set under Elements > Font Info > General. That value is split between the ascender (above the baseline) and descender (below it). You then draw to fit the baseline, cap height, and x-height inside that square. Later, the "Blue Values" on the PS Private tab (used for PostScript outlines and the autohinter) need to be set by hand to account for overshoots and undershoots. FontForge can guess initial values from your outlines.

## Trusting Your Eyes (FontForge)

Font design is repeated testing of many small choices: can the font be read, does it feel right, and does it do the jobs you want. Measuring parts and spacing is useful but has limits, because every reader is subject to optical illusions. You correct for them by changing the shapes until they look right, and you should feel confident doing so.

#### Illusions to correct

- **Horizontal versus vertical weight.** A letter with horizontal and vertical strokes of exactly equal thickness looks wrong; the horizontal bar looks heavier, so it is made thinner. Affected glyphs include A, E, F, L, H, f, t, and z.
- **Diagonal thickness.** A diagonal bar of the same width looks a little heavier than a vertical and a little thinner than a horizontal. Make it lighter than the vertical, but not as light as the horizontal. Affected glyphs include k, K, N, Q, R, v, V, w, W, x, X, y, Y, 7, and 2.
- **Length and perceived angle.** Long diagonals have to slant less than short ones to look like they have the same slant. This matters for italics.
- **Crossing diagonals.** Bars that cross another stroke look misaligned unless they are offset. Affected glyphs include x, X, k, K, ×, and #.
- **Perceived height.** Round glyphs must overshoot the height of flat glyphs a little, and pointed glyphs must overshoot more. The sharper the shape, the more overshoot it needs. Affected glyphs include O, Q, C, S, A, V, and W.

#### Fitness for purpose

No font can be judged apart from how it is used. The chapter advises testing from the start and continuing until the project is done. Early tests are simple. Later tests should keep pace with the questions you are asking, and ideally compare two or three options. If the font will be used in many ways or in many print and screen settings, test across all of them, including printed samples. Sometimes you will have to undo a choice that seemed to work. That is normal.

## Creating Your Type's DNA (FontForge)

After a solid "o" and "n", resist the urge to draw all the letters quickly. Fast expansion makes the project harder to manage and slower. First build a small set of letters that carry the structural traits of the rest of the design. The set is small, so global changes are easy.

#### Choosing the letters

Two things guide the choice: how much a letter tells you about other letters, and how often it is used (frequent letters make better test words).
- "o" is good for spacing but does not help much in designing other letters, not even "b" or "d".
- "n" helps make "m", "h", and "u".

Two ready-made sets are used in teaching and practice:
- "adhesion", from the type design MA course at the University of Reading, UK.
- "videospan", used by the foundry Type Together.

You can build your own set. The chapter lists what each candidate adds:
- **a**: very common starting choice; hints at the terminals of "s".
- **d**: informs "b", "p", and "q".
- **e**: very common in English; starts "c".
- **h**: quick to build from "n", and adds an ascender to the test texture.
- **i**: common; hints at "j".
- **s**: adds visual variety, is unusually hard to get right (so start early), and its terminals hint at "a", "c", "f", "j", and "y".
- **v**: hints at "y" and "w".

Refine these letters by testing words made from them, paying close attention to spacing and the relationship between counters and spaces.

#### Test text

- Dummy text generators (blind text) build test strings quickly. The chapter lists LibreText, Adhesion Text, the JAF Generator, and Typable.
- Once you have about a dozen letters, use real text. Reading real text shows how the design performs, so get to this stage quickly.
- Beware the "stale text effect": text you reuse becomes so familiar that you stop perceiving how the font is doing. With a full alphabet, set your operating system, email, or browser font to your font to get fresh text.

## Spacing, Metrics and Kerning (FontForge)

Spacing is part of the design, and good spacing is needed for a font to work. The space between two glyphs is the right sidebearing of the first plus the left sidebearing of the second. For example, the lowercase "a" in Open Sans has a right sidebearing of 166 units and a left sidebearing of 94 units.

#### FontForge Metrics Window

Open it from the Window menu or with Ctrl+K. You can edit sidebearings by dragging a boundary, dragging a glyph (this changes only the left sidebearing), typing a value in the table, using the arrow keys, or using the Metrics menu. Up and down change a value, and Alt+arrows move between fields. Metrics menu commands include Center in Width, Set Width, Set LBearing, and Set RBearing, plus a Window Type setting (Advance Width Only, Kerning Only, or Both).

#### Principles

- Symmetric glyphs (A H I M N O T U V W X Y, o v w x) usually have equal left and right sidebearings. This is a general rule, not a hard one.
- Trust your eyes: "design, look, adjust, look again." Equal measured spacing can look unequal, as with "H" and "O".

#### A basic method for lowercase

1. Space a string of "o" characters until the white space between them balances the white space inside them. Left and right sidebearings of "o" should be equal, except in slanted or italic fonts.
2. Add "n" and adjust its sidebearings to fit the rhythm of the "o" string. The right sidebearing of "n" is always smaller than its left, and the sidebearings of "o" are smaller than those of "n".
3. Reuse those values as starting points:
   - Left sidebearing of "o" for "c", "d", "e", and "q".
   - Right sidebearing of "o" for "b" and "p".
   - Right sidebearing of "n" for "h" and "m".
   - Left sidebearing of "n" for "b", "h", "k", "m", "p", and "r".
4. Space the remaining lowercase glyphs against strings of "n" and "o".

#### Uppercase

Use the same approach. Start with "Hooooo", adjust the right sidebearing of "H" against the "o" string, set the left sidebearing equal to it, then space "O" against "H". Strings like "naxna", "auxua", "noxno", and "Hxndo" help for other letters. Expect further fine-tuning.

#### Kerning

Kerning adjusts spacing for specific pairs, on top of sidebearings. Typical pairs that need it are "WA", "Wa", "To", and "Av". FontForge offers two ways to set kerning:
- **Individual pairs.** Drag the right-hand glyph with the kern handle between two glyphs in the Metrics Window, or edit the value in the table.
- **Classes.** A kern class groups glyphs that get the same kerning value. For example, a class "o_left_bowl" containing "o", "c", "d", "e", "q" gets the same kerning after "T". Classes save a lot of time and are stored as a GPOS pair-position lookup. To set one up, go to Element > Font Info > Lookups > GPOS, add a Pair Position (Kerning) lookup using the "Horizontal Kerning" option, add a subtable, and choose "Use a matrix of kerning classes".

FontForge can guess values for the classes (autokern). Expect trial and error, and expect to adjust them by hand afterward. Manual adjustment is done in the kerning-by-classes dialog, in the Metrics Window, or with Kern Pair Closeup. The chapter warns that the class dialog can misbehave, so click OK now and then to save your work. It also notes that some experienced users avoid the Metrics Window for class kerning because it keeps asking whether to kern the class or the pair.

## Overlap between the sources

All five sources agree on a few points:
- Start with "n" and "o" (or a small set like "adhesion" or "videospan"), then expand.
- Spacing is designed together with the letters, and kerning comes after spacing.
- Kerning is stored in the font as lookup data.
- The designer's judgment of how it looks outranks measurement.

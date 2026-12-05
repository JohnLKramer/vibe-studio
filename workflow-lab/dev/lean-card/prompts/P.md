# Illustrator prompt: Joji Johnson business card (flat SVG, one image)

## 1. Concept
The card is built on a designer's own desk habit: Joji's name is set as a live type-specimen "proof sheet" in which he has visibly audited his own name, trying the same four letters (J-O-J-I) in many typefaces and picking the winner. This proves he sweats letterforms and makes decisions, which an effect like "flashy" can't show.

## 2. Invented specifics
- Name: James "Joji" Johnson. Display name on card: JOJI JOHNSON. "James" appears small, in the proof sheet's margin notes, as in "James -> Joji, approved."
- Title: Graphic Designer & Letter Nerd
- Tagline (handwritten margin note): "kerned by hand, always"
- Contact: joji@jojijohnson.design / 415 555 0142 / jojijohnson.design
- Mark: a tiny registration crosshair circle with a dot, used as his logo.
- Margin annotations in a red-pencil hand style: a circled winner, a strikethrough on rejected options, a "keep" tick, a proof stamp "APPROVED J.J."
- Specimen labels in tiny mono type: "Aa 01", "Aa 02" ... naming no real foundries.

## 3. Composition
Landscape 3.5:2 ratio, 1050x600 viewBox, with a 24px safe margin.
- Background: warm proof-paper off-white #F4EFE4 with a faint 24px grid of #E3DCCB lines and corner crop marks in #1B1B1F.
- Left 55 percent: a stacked column of 5 rows of "JOJI" in five clearly different, hand-drawn-as-SVG-paths letterform styles (heavy geometric sans, high-contrast serif, rounded monoline, slab, outlined/inline). The top four are small (about 38px tall), in ink #1B1B1F, and four are struck through with a thin red line #E5322D. The fifth, bottom row is the winner. It is huge (about 190px tall), letters filled in tangerine #FF6A2B with a cobalt #2438E8 offset shadow shifted 8px right and down, and a hot pink #FF3E9A dot on the "J" and "I". Circle the winner with a loose, slightly imperfect red-pencil ellipse that overshoots at its closing point.
- Right 45 percent: the contact block on a clean area, left-aligned. Name "Joji Johnson" in a bold grotesque 30px, title in 14px mono, then three contact lines in 13px mono, with small cobalt bullet squares as markers. The registration-mark logo sits top right.
- Focal point: the giant orange JOJI. Reading order: giant JOJI, then the name and title, then the contact lines, then the margin notes.
- Palette: #F4EFE4 paper, #1B1B1F ink, #FF6A2B tangerine, #2438E8 cobalt, #FF3E9A pink, #E5322D red pencil. Use tangerine, cobalt and pink only on the winner, so color itself says "this one."
- Materials: flat vector with one gentle paper feel. Add a slight 1px misregistration offset on the cobalt shadow, a subtle paper-grain noise via a feTurbulence filter at under 6 percent opacity, and a soft 2px drop shadow under a "APPROVED J.J." stamp (rotated -8 degrees, red, rough edges) overlapping the lower-right of the sheet. A strip of translucent masking tape in #F2D98A at 70 percent opacity can hold the top-left corner.

## 4. Craft notes
- Draw all letterforms as real paths with deliberate quirks (a slightly different terminal on each style), so each row reads as a distinct typeface, not a font swap.
- Uneven hand-made marks: strikethroughs are slightly tilted and not identical in length, and the pencil circle's stroke width varies. Keep the rotations small and varied (-3 to +2 degrees).
- Consistent baseline grid; the left edges of the rows align exactly. Rejected rows sit at #1B1B1F at 55 percent opacity so they recede.
- Keep contrast high: dark ink on paper for all contact text, with a minimum of 12px. Keep at least 30 percent of the card empty. No more than three annotation notes, so the card feels calm, and the loud color is confined to one hero element.
- Convert all text to outlines or use safe web fonts (Helvetica Neue, Courier New, Georgia) with fallbacks.

## 5. Avoid
- A rainbow gradient or neon splash background that shouts "creative" without showing any decisions.
- A paint palette, pencils-and-ruler icons, or a lightbulb as the creative symbol.
- A generic geometric-shapes collage (circles, triangles, squiggles) with the name centered on top.

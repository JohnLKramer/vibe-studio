# Hard regions and choosing a subject

## Choosing one item from a photo

When the brief says "pick one" (one card from a fan, one logo from a sheet, one tile from a board), the choice is the first piece of work, and it is recorded.

1. List every candidate you can see: for a fan of cards, each index or face that is at least partly visible, and where it sits.
2. Mark each candidate **fully visible** only if every region you must draw is on screen: the whole outline, the index, the artwork, the text. A card showing only a corner index is not fully visible.
3. Pick a fully visible candidate. If none is fully visible, tell the user and ask; do not draw the hidden parts from memory or from what such a card usually looks like.
4. Write the table in `SPEC.md`: the candidates, which are fully visible, the one chosen, and the reason in one line. Name the chosen item by what it is (for a card, rank and suit and the printed text on it), not as "the one on the left".
5. Crop the reference to that item for `compare.py`. Straighten it if it is rotated or in perspective, and record the crop box.

The user's "pick one" hands you the choice, not the record of it. If the user names an item, use that one.

## Faces, figures and engraved or hatched art

Agents drawing SVG are reliable at objects, patterns, type and flat color, and unreliable at realistic faces, hands, animals, and dense engraving. Do not discover this in Phase 4. If the reference has any of these, ask the user in Phase 1, and record the answer for each such region in `SPEC.md`:

- **Stylized (default).** A deliberate flat shape language: a few bold shapes that read as the same figure at card size, with the hatching reduced to a handful of strokes in the same direction. The region's compare threshold is lowered in the spec, and the README says it is stylized.
- **Faithful.** The generator draws the hatching, curls and features from parameters (line spacing, angle, curvature) to match the reference's line weight and density. Say plainly that this often fails to converge; set a limit of two repair rounds, then report the region as stylized with the numbers.
- **Leave out.** The region is blank or a plain silhouette.

Whatever is chosen, the region's outline, position and proportions still follow the reference, and the countable features inside it (curls, drops, stars) still have counts.

## Dense patterns and backgrounds

A repeating pattern (damask, dots, rays) is drawn as one tile in `<defs>` plus a `<pattern>` fill, sized from the reference by measuring one repeat. Check the tile edge in a render at 2x: a pattern cut off at the bottom of the frame is a defect.

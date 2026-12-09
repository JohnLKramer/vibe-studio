## Common mistakes

| Mistake | Fix |
|---|---|
| Generator saved in `/tmp` or not at all | Make the delivery folder first; the generator lives in `source/`. |
| "Matches by eye" as the whole check | Run `compare.py` against thresholds set in the spec, and read the sheet. |
| `<text>` with Georgia or Helvetica | Outline it, or draw the letters. `verify_svg.py` fails it. |
| Counting pips or feathers by memory | Write the count in `SPEC.md` from the reference; let `--features` check it. |
| Describing a visible defect in the README instead of fixing it | Give it a disposition in the defect list: Fixed, Allowed by a spec row, Rejected with evidence, or Unfixed at repair limit with `TARGET NOT REACHED`. |
| Critic findings read and then ignored | Each finding is a row in the defect list. |
| Picking a card that is mostly hidden | Follow `reference/hard-regions.md`: list candidates, pick a fully visible one, say why. |
| Embedding the reference or auto-tracing it | Draw from the generator. |
| Trusting a render from ImageMagick or Quick Look | Use `render.sh`. |
| Sheet or PNG older than the SVG | Re-render after the last edit. |

## Rationalizations

| Excuse | Reality |
|---|---|
| "It's a close match" | Say how close with `compare.py` numbers against the spec's thresholds. |
| "The generator is in /tmp, the SVG is the deliverable" | A revision then starts from scratch. Source lives in `source/`. |
| "System fonts are fine, it's a website" | The page renders in whatever the visitor has. Outline the text. |
| "The user isn't here, so my choices are final" | Your review is not approval. Ship a labelled DRAFT. |
| "Faces can't be drawn in SVG, so I'll note it at the end" | Ask the hard-region question in Phase 1 and record the answer. |
| "All checks pass" | A count is not a record. Write each result with expected and actual values. |

## Red flags

- You are about to write a script, generator or source file outside the delivery folder.
- You are about to write "matches", "close" or "approved" and have no `compare.py` output, or the user has not said so in a message.
- A render, sheet or PNG you cite is older than the SVG it shows.
- The SVG contains `<text>`, `<image>`, or a `font-family`.
- You can see a defect in the render and are about to describe it in the report instead of giving it a row and a disposition.
- You are on a fourth repair round for one region.
- A countable feature has no count in `SPEC.md`.

# Verification

## What each metric tells you

`compare.py` reports three numbers between the cropped reference and the render, at the render's size.

| Metric | Catches | Misses |
|---|---|---|
| `ink_iou` | wrong silhouette, missing or extra dark regions, shifted layout | color, fine detail inside a dark area |
| `edge_f` | missing detail, wrong lettering shape, blurred or simplified line work (edges within 3 px count as matched) | fills with no outline |
| `color_diff` | wrong palette, a missing large fill | small shape errors |

None of them proves the text says the right words or that the counts are right. Those are checked by reading the sheet and by `verify_svg.py --features`.

## Setting thresholds

Set them in `SPEC.md` in Phase 2. A threshold set after the first measurement is a description of the result, not a requirement. A reasonable starting point for a close redraw: `ink_iou` 0.85, `edge_f` 0.60, `color_diff` at most 0.08. Lower them per region for a region the user chose to stylize, and write the lowered value next to the decision. A photo reference with texture and lighting will never reach the same `edge_f` as a flat logo; say so in the spec.

## What the trial runs reached

In the skill's trial runs (`workflow-lab/graphics/with-skill/`), a flat two-color logo reached `ink_iou` 0.81 after ten versions. Engraved, photographic or dense subjects (a card with a face, a table on a damask cloth, hand-inked lettering) reached 0.36 to 0.58 against thresholds of 0.60 to 0.80. Set thresholds with that in mind, and expect the repair limit to be the usual end of a hard region.

## Evidence in `VERIFICATION.md`

Every row names the check, the input, the expected value, the actual value copied from the output, and PASS or FAIL. Rows that need your eyes (text reads correctly, nothing clipped) are marked Observed and cite the sheet file. A claim resting only on Observed rows is reported as self-review, not as verified. The user's approval is a separate row and is filled in only by a message from the user.

A result counts only for the SVG you deliver. After any edit, rerun every check and re-render every sheet you cite.

## The defect list

After the sheet is read and the critic has answered, `VERIFICATION.md` gets a table: `Defect | Seen by (sheet, me, critic) | Disposition | Evidence`. The dispositions and what each requires are in the "Defect list and status" section below. The list is part of the record even when it is empty; an empty list says "no defects seen on <sheet file>".

## Defect list and status

Phase 5 produces a defect list in `VERIFICATION.md`, one row per defect seen on the sheet, in your own reading, or reported by the critic. Every row has exactly one disposition:

| Disposition | Requires |
|---|---|
| Fixed in V<n> | the version folder where the sheet no longer shows it |
| Allowed by SPEC row <n> | a hard-region decision (Stylized or Leave out) that covers it |
| Rejected: <evidence> | the reference crop that shows the defect is not real |
| Unfixed at repair limit | the region, the metric, the number and the threshold |

A critic's finding is a row like any other: test it against the reference, then give it a disposition. A defect with no disposition blocks Phase 6. If any row is Unfixed at repair limit, the first line of `README.md` and of your final report reads `TARGET NOT REACHED: <region> <metric> <actual> vs <threshold>` for each one, above any `DRAFT` line.

## Presentation step

1. Render the final PNG at each size the spec names and build `specimens/sheet.png` with `compare.py`.
2. Read the sheet for stated properties: missing regions, wrong counts, text that is not the right words, defects at the edges, shapes clipped by the frame.
3. When a subagent tool exists, dispatch one fresh critic. Give it the reference and the render only: not the generator, the spec or the history. Ask for a summary under 150 words of what differs. Record it in `VERIFICATION.md` with what changed because of it. Its findings are advice, never approval.
4. Show the reference and the render side by side to the user and ask for approval. The look is approved only when the user says so in a message.

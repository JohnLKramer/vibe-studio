# Spec and delivery templates

## Delivery folder

```
<Name>/
  SPEC.md  PROVENANCE.md  VERIFICATION.md  README.md
  source/make_graphic.py          the generator; every shape comes from its parameters
  reference/                      original images, and cropped.png used for comparison
  versions/<Name>_V1/             <name>.svg, <name>.png, sheet.png, features.json
  specimens/                      latest sheets
  <name>.svg  <name>.png          the final deliverables, copied from the latest passing version
```

Never overwrite a version folder. `examples/mini-card/make_graphic.py` is a small generator to start from.

## SPEC.md

```
# <Name> spec
Status: DRAFT | Approved by user on <date, message quoted>

## Subject
What it is, in one line. If chosen from a larger image: the candidate table (item, fully visible yes/no),
the chosen item, the reason, the crop box.

## Use
Where it is shown, sizes in pixels (one PNG per size), transparent background yes/no.

## Regions
| Region | Contents | Hard region? | Decision (Stylized/Faithful/Leave out) | Source: Approved/Reference/Default |

## Text
Every word and character that appears, exactly as printed, one row per line, with where it sits.

## Countable features
| Feature (data-feature value) | Count in reference | Basis: `Counted on <crop file>` or `Estimated` |

## Colors
Hex values sampled from the reference with the pixel coordinates they came from.

## Thresholds
ink_iou >= | edge_f >= | color_diff <=  (per region, if lowered, with the reason)

## Requirements
| # | Requirement | Check | Evidence tier |
Observable parts only. Anything subjective is split into parts plus one row "User approves the look".
```

## PROVENANCE.md

```
Mode: Original | Open licence | Reference-matched   (Default: ... if the user could not be reached)
Reference: item, maker if known, files, source of the images, matched features
Licence / attribution: (Open licence only)
Statement given (Reference-matched): the sentence, and the date
Cleared for publishing on a website: yes | no | not confirmed (DRAFT)
```

## VERIFICATION.md

Header: preflight output (tool versions), OS, date, the SVG's file name and a note of the last edit. Then one row per check:

```
| Check id | Input or action | Expected | Actual (copied) | PASS/FAIL/Observed |
```

Then the defect list (table in `verification.md`), the critic's summary and what changed because of it, and the row "User approves the look" with the user's message quoted or "not given (DRAFT)".

## README.md

First lines: one `TARGET NOT REACHED: <region> <metric> <actual> vs <threshold>` line for each defect that is Unfixed at repair limit, then the status (`DRAFT: look not approved by the user`, or `Approved by the user on <date>`). Then: what the graphic is, file list, how to use the SVG (inline, `<img>`, CSS background) and which sizes the PNGs are, known limitations (only what the spec's hard-region decision allows), how to rebuild (the exact `uv run` command with every `--with` package), and the provenance line.

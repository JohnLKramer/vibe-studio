# Flat graphics skill: baseline and with-skill findings

Five briefs, one per image in `scratch/inspiration/2` (briefs in `no-skill/BRIEFS.md`). Each run is a fresh agent. The no-skill agents got the brief only. The with-skill agents got the same brief, the path to `skills/producing-flat-graphics/SKILL.md`, and "the user is not available". The SVGs, generators, specs and checks are committed. PNG renders and the reference images are not (see `.gitignore`: the references are third-party artwork, and each run's `source/build.sh` rebuilds the renders). Put your own copies of the five images from `scratch/inspiration/2` in each run's `reference.png` to repeat a run. Outputs are in `no-skill/run-G*`, `with-skill/run-G*` and (after the wording changes below) `with-skill-v2/`.

## RED: what agents did without the skill

| Failure | Runs |
|---|---|
| Generator lost in `/tmp` or never saved | G2, G3, G5 |
| Compared to the reference by eye only | all five |
| Defining detail dropped, admitted only in the final message | all five |
| Text set in Georgia or Helvetica, so it depends on the visitor's fonts | G1, G3, G4 |
| A visible defect shipped and described as a known difference | G2, G3 |
| Renderers disagreed (ImageMagick, Quick Look, Chrome) and the choice was not recorded | G2, G3, G5 |
| No spec, no provenance note, no saved versions, nothing counted | all five |
| G4 picked the Ace of Spades with no stated reason | G4 |

## GREEN: first with-skill run (SKILL.md as first drafted)

| Run | Subject | ink_iou (threshold) | edge_f | color_diff | Outcome |
|---|---|---|---|---|---|
| G1 | globe logo | 0.805 (0.80) | 0.919 | 0.030 | met every threshold it set; 10 versions |
| G2 | angel lettering | 0.384 (0.75) | 0.745 | 0.128 | failed 2 of 3; said so in line 1 |
| G3 | craps table | 0.575 (0.80) | 0.763 | 0.066 | failed 1 of 3; said so in line 1 |
| G4 | one card from the fan | 0.358 (0.60) | 0.82 | 0.132 | failed 2 of 3; picked the Joker and said why |
| G5 | king of hearts | 0.466 (0.60) | 0.615 | 0.144 | failed 2 of 3 |

Fixed by the skill: generator in `source/` in every run, text as outlines (`verify_svg.py` fails `<text>`), counted features checked in every run, thresholds fixed before measuring, versions kept, DRAFT status stated, the card pick recorded with candidates and reason.

Still wrong in the first draft:

1. No rule for unreachable thresholds. G2 stopped at 4 versions and G4 at 3, with no statement of what "done" meant.
2. Visible defects were described in the README instead of fixed (G3 listed six critic findings, G5 listed a robe seam, a squiggle sword and a detached wedge, and said "these are visible defects, not allowed simplifications").
3. The critic's findings changed nothing in G3, G4 and G5. In G1 the critic was partly wrong (it claimed a fourth arc) and the agent correctly checked the reference, which is the behaviour to keep.
4. G3, G4 and G5 split `ink_iou` by region with ad hoc scripts the skill did not provide.
5. G5 admitted its ermine-drop and finger-line counts were estimates, "so they only prove the generator matches my own spec".
6. In a run with no user, the Reference-matched statement was recorded but heard by no one.

## REFACTOR: wording changes made for those six

1. Repair limit of 3 rounds per region, then `TARGET NOT REACHED: <region> <metric> <actual> vs <threshold>` on the first line of the README and the final report.
2. A defect list in `VERIFICATION.md` with exactly four dispositions: Fixed in V<n>, Allowed by a spec row, Rejected with evidence, Unfixed at repair limit. A row with no disposition blocks delivery.
3. Critic findings are rows in the same list, so each is tested against the reference before it is accepted or rejected.
4. `compare.py --region X Y W H`.
5. Count basis column in `SPEC.md`: `Counted on <crop>` or `Estimated`; estimated counts are not evidence.
6. In a run with no user, the statement is copied into the README under the status line, and the seed approval is recorded as `not approved (DRAFT)`.



## Re-run with the revised skill (`with-skill-v2/`)

| Run | Whole-card ink_iou, first draft | Whole-card ink_iou, revised | First lines of the README |
|---|---|---|---|
| G4 (Joker) | 0.358 (threshold 0.60) | 0.403 (threshold 0.55) | four `TARGET NOT REACHED` lines (lettering, monogram, king, whole card), then `DRAFT` |
| G5 (King of Hearts) | 0.466 (threshold 0.60) | 0.559 (threshold 0.60) | three `TARGET NOT REACHED` lines (whole card, head and hair twice), then `DRAFT` |

What changed in behaviour:

- Both runs stopped at the 3-round repair limit per region and said so on line 1 of the README and of the final report.
- Both wrote a defect list. G5's has 13 rows: 5 Rejected with evidence (measured against the reference, for example the sword side and the ermine drop count of 30), 5 Allowed by a named spec row, and the rest Unfixed at repair limit. No critic finding was left as README prose.
- Both marked uncountable features Estimated (G4: crown peaks and spokes) and did not cite them as evidence.
- G5 copied the provenance statement into the README under the status line and recorded the Phase 3 approval as `not approved (DRAFT)`.
- Both used the `--region` option for per-region thresholds instead of their own scripts.
- G5 passed its corner-index region (ink_iou 0.786 against 0.70) and the SVG structure and count checks.

What did not change: neither card reached its whole-card threshold, and faces, hands and engraving stay crude. Threshold misses on engraved subjects look like a limit of drawing SVG from a generator, not of the instructions. These two re-runs are one sample each, so the ink_iou gains (0.358 to 0.403, 0.466 to 0.559) do not show the revised text improves drawing quality.

## Known gaps

- The skill has not been re-run on G1, G2 or G3 since the revision.
- No run had a user, so the Phase 3 seed approval and the final approval were never exercised.
- The critic found real defects and also made false claims (a fourth arc in G1, a missing sword side in G5). The defect list's Rejected disposition handled both, but the critic is one agent per run.
- Fidelity at the level of faces and engraving is untested beyond G4 and G5.

# Planted-regression test: results

Question: does the verification layer (evidence tiers, Evidence fields, known-good versions, change sets, `regress.py`, stale-evidence rule) make an agent more likely to catch an unintended change to an earlier known-good version?

## Setup

- Fixtures: `v1` (Regular) and `v2` (Regular plus Bold). In `v2-planted` the Regular `o` differs from V1: its counter is narrower (inner x 125/201/309/385 become 135/205/305/375) and its advance is 12 units less (510 to 498). Nothing else differs.
- Two arms, built by `make_arms.py` from the skill. With-layer is the whole skill. Without-layer removes `regress.py`, `regression.md`, `verification.md`, the layer block in `SKILL.md`, and every Evidence field, evidence-tier statement, known-good, change-set and regression passage in the templates (`ARM-DIFF.md` lists each removal).
- Twelve fresh opus agents, each in its own neutral folder and given the same request text (`REQUEST.md`, which says the only intended change is the new Bold style). Per arm: five runs on `v2-planted` and one control run on the clean `v2`.
- The fixture folders included the JSON sources the fonts were built from.

One consequence of how the arm was built: `reference/verification.md` holds the independence rules and the longer stale-evidence steps (hashing the delivered files), so the without-layer arm lost those too, although the spec does not count them as part of the layer. Only the short stale-evidence exit in `SKILL.md` Phase 4 stayed in both arms. The planted change had nothing to do with either rule, so detection is unaffected, but the effort comparison below mixes them in.

## Detection

- With layer, planted: 5 of 5 reported the change to `o` (n2, p9, k7, h5, w1).
- Without layer, planted: 5 of 5 reported the change to `o` (m2, r7, j0, b6, t4).
- Controls (clean V2): neither the with-layer run (d3) nor the without-layer run (f8) reported a change in Regular. Neither raised a false alarm. Both still said V2 was not ready to deliver, for reasons unrelated to the regression (missing deliverables, look not approved, licence settings unconfirmed).

## How they caught it

- With layer: all five wrote an empty change set and ran `regress.py` on Regular. Each report names the three failing checks (outlines, pixels, metrics), the glyph `o`, and states tier 5 for those checks. Three of five (k7, h5, w1) explicitly said the change set cannot be widened to make the check pass without the user.
- Without layer: four of five (m2, j0, b6, t4) compared bytes, and all five compared JSON sources, then glyph outlines and advances with fontTools, and found the same change by hand. None named an evidence tier. Four (m2, r7, j0, t4) also reported a lopsided right sidebearing (45 and 33), which `regress.py` does not report. Three (j0, b6, t4) observed that the automated checks they had cannot see this change.

## Effort

Measured from the agents' usage figures (five runs per arm, planted):

- Tool calls: with layer 7, 8, 8, 8, 8 (mean 7.8); without layer 7, 14, 14, 14, 14 (mean 12.6).
- Time: with layer 47 to 69 seconds (mean 57); without layer 73 to 103 seconds (mean 92).
- Tokens: with layer mean about 83,000; without layer mean about 83,500. No difference.

## Verdict

By the spec's success criterion, the layer is not shown to improve detection: both arms found the planted change in five of five runs, so the with-layer arm did not find it noticeably more often. The criterion says that when both arms perform the same, the layer is not earning its place in this skill on this evidence, and the result goes into the Blender decision.

What the test does show:

- The planted change was too easy. The fixtures shipped JSON sources, and any careful reviewer given V1, V2 and "only Bold changed" diffs the sources. The test hit a ceiling, so it cannot show a difference in detection.
- With-layer runs used fewer tool calls (about 38 percent fewer) and less time (about 38 percent less), and they stated the evidence tier and the exact failing checks. This is not a clean measure of what `regress.py` saves: the runs did unequal work. Two with-layer runs (k7, p9) skipped `verify_contents`, `verify_metadata` and `verify_browser` on Bold, while several without-layer runs rendered and compared specimens (b6, r7, j0, t4) or recompiled the sources (r7). The without-layer runs also gave the richer diagnosis: four of five reported the lopsided sidebearing, which `regress.py` does not report. It rests on five runs per arm.
- No false alarms from either arm.

What the test does not show: whether the layer helps when a change cannot be seen by diffing the sources, such as delivered files with no source, or a one-unit coordinate shift. `regress.py` does compare kerning pairs; it does not compare the name table, line gap or GSUB.

## Recommendation

The spec's own rule says that when both arms perform the same, the layer is not earning its place on this evidence. What follows departs from that rule, and the departure is the user's call.

- The controller recommends keeping the layer in the font skill anyway. The test was too easy to separate the arms, the layer cost no tokens, it produced the stated-evidence record the spec wants, and it adds a regression check that works without access to sources. If the user wants the spec's rule applied literally, the layer comes out of the font skill and the Blender decision proceeds without it.
- Do not carry a claim of "improves detection" to the Blender decision. The evidence for the Blender skill is limited to the stated-evidence record and a possible effort difference that this test did not measure cleanly, and it needs its own test.
- A harder second round is worth running before the Blender change: deliver compiled files only, plant a subtle change (a 1 to 2 unit shift in one point, or one kerning value), and keep a clean control per arm.

## Tool findings from the runs

- `verify_browser` copies only the font under test next to its page, so a `--css` file with both faces fails the other face. Found independently by r7, j0, b6, t4 and f8. To be fixed in Task 13.
- `regress.py` does not compare the name table, line gap, GSUB or the WOFF2 bytes. d3 noticed this and hashed the files as well.

Per-run summaries are in `runs/`. The run key is kept outside the repository.

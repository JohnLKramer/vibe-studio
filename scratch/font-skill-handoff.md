# Handoff: improving the producing-web-fonts skill from the type design readings

## State

- PR 8 (https://github.com/JohnLKramer/vibe-studio/pull/8, branch `claude/font-optical-corrections`) adds optical-correction guidance to `skills/producing-web-fonts`. It is open and waiting for you to merge.
- The reading summary is in `scratch/font-design-reading-summary.md`. It covers a Google Fonts article and four Design With FontForge chapters.
- `skills/producing-web-fonts/reference/provenance.md` has uncommitted changes that predate this work. They are not in the PR.

## What the PR changed and how it was tested

The PR edits `reference/glyph-model.md` (new "Optical corrections" section), `reference/spec-and-delivery.md` (new spec parameter slots) and `SKILL.md` (Phase 4 pointer).

Six fresh agents built the same 13-character font (space, n o H e s v A V a T, 0 7). I measured the compiled TTFs.

- Baseline, 2 clean runs: H crossbar corrected in 1 of 2. No overshoot on A, V or T in either.
- With the change, 3 runs: crossbar corrected in 3 of 3 (about 0.9 of the stem). Pointed overshoot present in 3 of 3, but in one run it was 8 against a round overshoot of 10.
- A fourth baseline run was discarded because I edited the skill while it was running.

## Untested wording in the PR

After the runs, I added "start with about 1.5 times the round overshoot, and never less than it" to fix the one miss. It has not been rerun.

Next step: rerun the three-agent check on the final wording. Use the same brief as before, with new empty delivery folders, and measure the tops and bottoms of A, V, v and o. Pointed overshoot should be at least the round overshoot in every run.

## Open gaps from the readings (none tested, none in the PR)

Test each one with a baseline before editing the skill, as the writing-skills rules require.

1. **Seed-set choice.** The skill fixes `n o H 0 7` plus "up to three the style depends on" with no guidance. The sources suggest choosing by what a letter informs and how often it is used, name the known sets "adhesion" and "videospan", and say to start "s" early because it is hardest. Check first whether agents choose poor extra letters when unguided.
2. **Kerning method.** The skill only covers individual pairs. The sources add kern classes and common problem pairs (WA, Wa, To, Av, VA). `compile_font.py` takes a flat pair list, so classes would be expanded in the generator. Baseline agents produced 15 to 134 pairs with no consistent method, so a baseline of pair count and consistency is a reasonable test.
3. **Real test text.** `make_specimen.py` renders whatever items it is given. The sources recommend real words once about a dozen letters exist, and warn that reusing the same text hides problems.
4. **Brief questions.** The Google article asks whether the font must read clearly at very small sizes or in a specific environment, and how it differs from existing fonts. The skill's interview does not ask about small sizes or competing fonts.
5. **Spacing guidance.** I judged this a weak gap: all three clean baseline agents derived sensible rules themselves (round sides get less than straight, diagonals least). Revisit only if a different brief shows poor spacing.

## Things noticed in the test fonts

- In run C the top of "s" is at 502 while "o" is at 510, so "s" undershoots the round overshoot. Run B's "s" has no bottom overshoot and a top at 540 against 530 for "o". The new text covers round shapes in general but does not mention "s". Worth a check in a future run.
- The skill's own R10 example ("every vertical stem is n units wide") measures only vertical stems, which fits the new horizontal weight. No check script measures horizontal weight or overshoot, so these corrections are judged on the specimen. A `verify_contents.py` check for them is possible but was out of scope.

## Notes

- Test fonts are in `/tmp/fontbase-1..3` and `/tmp/fontgreen-1..3`. They are temporary and may be gone.
- The measuring script was a throwaway in `/tmp` and has been deleted. It measured H stem and crossbar thickness by scanline, plus glyph bounds and sidebearings, using fontTools.
- The `origin` remote URL in this repo has a GitHub token embedded in it. Consider moving to a credential helper or SSH and revoking that token.

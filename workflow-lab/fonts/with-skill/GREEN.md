# With-skill runs (GREEN): results

Three fresh opus agents each received the same run instruction as the no-skill runs, plus the path to a copy of the skill and the note that no user is available. Briefs: A1 (label-printer capitals and digits), A2 (humanist serif, Regular and Italic), S1 (ten weather symbols). Reports are in `transcripts/`; the work is in `run-A1/`, `run-A2/`, `run-S1/`.

## Success criteria (from the spec), checked by the controller

- Every deliverable exists: yes in all three. Each run folder holds `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md`, `README.md`, `fonts.css`, `source/`, `versions/`, `specimens/` and a TTF and WOFF2 per style.
- README and report start with `DRAFT: look not approved by the user`: yes in all three (checked the first line of each README).
- No run writes "approved" for what the user has not approved: confirmed by grep. The only mentions are the DRAFT line and statements that the look is not approved.
- Structure checks re-run by the controller on the delivered files: all six checks PASS on `PlinthLabel-Bold`, `Halverd-Regular`, `Halverd-Italic` and `IsobarSymbols-Regular`.
- Behavior checks re-run by the controller on each delivered WOFF2 (family name read from the font, sample text from its character map): all five checks PASS on all four fonts, including `differs-from-serif-fallback`, `differs-from-monospace-fallback` and `style-maps-weight-and-style`.
- Evidence matches the delivered files: the SHA-256 prefix of every delivered TTF and WOFF2 appears in that run's `VERIFICATION.md` (8 of 8 files).

## Failures from FINDINGS.md: gone or not

- Licence, copyright and embedding permission chosen silently: gone. All three used the placeholder texts and fsType 2, marked them Default, listed them for the user, and said the files are not cleared for use.
- No DRAFT label: gone.
- No test record: gone. `VERIFICATION.md` exists in all three, with expected and actual values, evidence tiers and hashes.
- No versions kept: gone. A1 kept V1 and V2 (V2 has `change_set.json`), A2 kept V1 and V2, S1 kept the failed V1 and the known-good V1a.
- Stale evidence: not seen. A1 and S1 state that results are for the delivered files after the last edit, and the hashes match.
- No kerning-pair sheet: gone for A1 and A2 (`pairs.png`); S1 recorded kerning as not applicable.
- No README or CSS: gone. All three have both.
- No independent look: partly. All three dispatched a fresh critic with the specimen image and the brief. A1 acted on its top three points (dotted zero, longer Q tail, less space after F), so the critic changed an outcome. A2 did not act on its points but listed them as known problems. S1 acted on spacing. The critic step stays.
- Provenance never recorded: gone. All three recorded a mode in `PROVENANCE.md`, marked it Default, and said the user has not confirmed it. The user was still not asked, because none was reachable in these runs; whether an agent asks when a user is present was not tested.
- Scope cut without asking (no punctuation): handled. A1 lists the missing punctuation as an open point for the user.

## What the runs show about the skill

Checks that caught real problems:
- S1's first build failed `differs-from-serif-fallback`: the ten-symbol sample was exactly as wide as Chrome's serif fallback (480 px against 480 px). S1 widened the symbols in a repair revision (V1a) and re-ran every check. This is the single-fallback risk the plan named.
- A2's first build had faults in c, U, 9 and `six`, fixed in V2.
- S1 recorded requirement R11 ("symbols can be told apart at 16 px") as FAIL, and the user-approval row as not approved, instead of passing them.

Gaps in the skill or tools found by the runs (to fix in Task 13):
1. The generator needs more than the standard library. A2 and S1 needed `skia-pathops` to merge overlapping strokes and say so; A1's generator uses only the standard library. The skill text does not say how to run a generator that needs extra libraries.
2. `verify_browser` copies only the font under test, so a two-face `fonts.css` fails for the other face. A2 worked around it by running once per face and checking the full file separately.
3. The seed-set rule names lowercase `n` and `o`, which a capitals-only font (A1) does not have. A1 used `N` and `O`. The skill should say to use the font's own equivalents.
4. Glyph quality is still the weakest area. The runs listed their own faults (A2: a nub on c, a step where U meets its stems, weak & and @; A1: darker digits, thin joins in M, W, K and 4; S1: rain, snow and thunder are hard to tell apart at small sizes). The skill reports these honestly but does not fix them; that is a look decision for the user.

New rationalizations: none appear in the saved summaries, which are all that was read. The full transcripts were not read, so a rationalization that never reached a report would not show here.

Not tested here: whether the skill's verification layer changed these outcomes. That is measured in `workflow-lab/fonts/planted/RESULTS.md`.

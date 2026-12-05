# Baseline human feedback (single agent, brief only, SVG)

Renderer: headless Chrome. Agents did not render or view their own output.

## 1. axolotl.svg
- Got the brief. Roughly right vibe, but pretty flat and not that evocative.

## 2. joji-card.svg (worst)
- Agent took "creative" to mean bright colors and freedom from standard designs.
- Lesson: the card should show Joji's craft, not just look loud.

## 3. rusty-can.svg
- Not terrible. Okay vibe. Very flat.
- Wanted an invented brand name, not just the generic words "transmission fluid".

## Patterns
- Flat output, with no depth, texture or point of view.
- Surface reading of an adjective in the brief (creative = colorful).
- Implied specifics not invented (brand name).

# Baseline v2 (same agent, self-render allowed) -> dev/baseline-v2/
- Feedback otherwise unchanged from v1.
- Axolotl (1) and can (3) are less flat. Self-rendering helps texture/depth.
- Card (2) still the worst: same "creative = bright colors" reading.
- Can still has no invented brand name.
- Conclusion: self-render fixes flatness only. Concept-level failures (card, brand) remain for workflow stages to fix.

# run-card-01 (workflow pilot, brief 2)
- Cards look much better; reads as graphic designer.
- Misregistered color plates: clever but difficult on the eyes (legibility/comfort criterion for rubric).
- PROCESS: two independent prompts converged on the same concept (misregistered CMY plates). Not acceptable for an underspecified brief like the card; convergence is fine for well-specified briefs (axolotl, can).
- Action: assign different lenses to prompt agents when the brief leaves the central idea open. Test with control vs lens (concept-only).

# run-card-02 (person lens A, object lens B)
- Both fix the brief; more grounded identity, more intentional than baseline and run 1.
- Prefers B (die-cut j card): surprisingly clean and sharp with a distinct point of view; bold colors; rounded corner feels stylish but clean.
- Divergence achieved. "These are very good."
- Process: lens assignment works. Word limits in prompt-agent instructions are not binding (484, 518 vs 450).

# run-card-02 stage 4 (evaluators E1, E2) process feedback
- Critiques partly valid. Evaluators flagged convention-conformance issues that are not real problems for a graphic designer's card:
  - "second j descender crowds the contact block" - true, but not a real problem for this brief.
  - "nickname missing from name line" - invalid; it is the front-and-center wordmark.
- All agreed critiques of card A (muddy beige ghost drafts, unexplained no-symbol, not flashy) are valid.
- 1,350 words per evaluator is too long to read, but the orchestrator summary was valuable. => evaluators should lead with a short summary.
- E2's reasoning for preferring A (concept, distinctiveness) is "not totally wrong" even though user preferred B.
- OPEN QUESTION (user is curious): do agents fixing critiques reduce originality in favor of legibility and design standards? Measure via final blind eval (Distinctiveness, Creativity) of originals vs revisions.

# run-card-02 stage 5 (revisions) feedback
- Preference after revision: B revised (best of four).
- Both revisions helped. A helped a lot; B helped but was already very strong.
- A revision lost nothing the original had.
- Revisers judged critique well; user "very impressed". Revisers accepted valid points, rejected points that would dilute concept, kept originality.

# Blind review (review/index.html, key in review-key.json), decoded 2026-12-04
## Axolotl (scores as entered; scale direction UNCONFIRMED, see below)
- R baseline v2: 3. Simpler, not so creative, flatter, but nothing wrong; most directly meets the brief.
- P B revised: 2.
- K B original: 5. Stars look like random lights; too fuzzy and blurry.
- Q A original: 4. Eyes shaped wrong.
- M A revised: 1. Eyes great, mushrooms very cute; stars look like random lights.
- If 1 = best (notes fit this): A revised > B revised > baseline > A original > B original.
- If 5 = best (as the page said): the order is nearly reversed and contradicts the notes.
## Can (given in prose, not via the page)
- Ranking: Q (A revised) > X (A original) > P (B revised) ~ K (B original). User correctly guessed Q refines X and P refines K.
- M (baseline v2): "very superior on the rusted texture", but nothing else on the can. Not ranked.
- Q: good light and shade, but odd floating lights.
## Process
- Workflow outputs add content (brand, shelf, label) but lose the baseline's rust texture quality.
- The page recorded no favorite for either brief and no can scores; unknown whether the page lost them or they were skipped.

## CONFIRMED by user (2026-12-04): axolotl scores use 1 = best
- Axolotl order: M (A revised) > P (B revised) > R (baseline v2) > Q (A original) > K (B original).
- Matches judges on the top three (A revised, B revised, baseline). Differs only on last two (judges: B original 4th, A original 5th).
- Both revisions rank above both originals for user and for judges, on the axolotl and the can.

# Blind review round 2 (review-round2, key review-round2-key.json), decoded 2026-12-04. Scale 1 worst, 5 best.
Conditions: baseline v2 | full A rev | full B rev | lean original | lean revised
- Card: baseline 1 (kid's doodle), lean orig 3, lean rev 3 (a bit cleaner, similar), full A rev 4 ("fun, bright, creative, not as clean"), full B rev 5 favorite ("very sharp, clean colors, definite viewpoint"; grey/cream j-dot not quite right).
- Axolotl: lean orig 2, baseline 3, lean rev 3, full B rev 4, full A rev 4 favorite.
- Can: baseline 3 ("rust texture is great, the rest is not"), lean orig 3 ("too flat"), full A rev 3, full B rev 3, lean rev 4 favorite ("good texture, creative name").
- Mean user score: full B 4.0, full A 3.67, lean rev 3.33, lean orig 2.67, baseline 2.33.
- Mean judge rank (1 best, 6 judgments): full A 1.67, lean rev 1.83, full B 3.33, lean orig 3.67, baseline 4.5.
- Agreement: baseline worst or tied worst for both. Disagreement: user favors full B; judges rank it mid. Judges rate lean rev high on card (rank 1-2); user rated it 3.

# Iteration arm, hamster (E-closed) and fireside (E1), decoded 2026-12-05
Runs: dev/iter-hamster, dev/iter-fireside. One prompt, one design, one critic, two revision rounds (r1, r2). Critic template now leads with a summary and ties every defect to the brief (critiques still ~1,400 words).
## review-round3 (key review-round3-key.json). Scale 1 worst, 5 best.
- Hamster: original 2, r1 2 (favorite), r2 2. Notes: "very flat and uninteresting. The legs don't look right." (one note, same on all three)
- Fireside: original 2 (favorite), r1 2, r2 2. Original: "dog is reasonable, man not so much". r1: "man's features aren't great, dog is a blob, lighting and fire right". r2: "best man but not good, dog is a blob."
- Two critique-revise rounds did not move either brief. On the fireside, revisions broke the dog (the critic had asked for a fix).
- Contrast: revision helped clearly on axolotl and can. Hypothesis: it helps on objects and styling, stalls on figure anatomy (people, animals, limbs).
## review-round4 (key review-round4-key.json): part-focused anatomy repair (isolated drawing, zoomed crop checks)
- Hamster legs: repair 3, favorite. "Limbs are better. Not great but better." Starting point not scored.
- Fireside man: repair 2, starting point 2. Repair: "eyes look weird; a beard and a mustache makes no sense." Starting point: "simple, flat, uninspiring."
- Result: part-focused repair helps on simple limbs, does not fix a human face. Faces are the failure that survived every arm.

# Open-brief funnel, "A crazy 80s looking grid and wild colored 3d blocks" (dev/funnel-80s), decoded 2026-12-05
Six lens candidates (c1 arcade, c2 Memphis, c3 early CGI, c4 toy blocks, c5 type-led poster, c6 chrome), each a concept sentence, prompt and sketch. Lenses produced six distinct ideas.
## Contact sheet picks
- Picked c1 ("second best, perspective not as good"), c2 ("more fun, a real point of view, the grid worked better"), c4 ("the lego idea is fun, good colors").
- Dropped c3 ("perspective weird and forced"), c5 ("the block 8 is weird"), c6 ("chrome blocks kinda cheesy").
## review-round5 (key review-round5-key.json): prompt plus sketch vs prompt only, per pick. Scale 1 worst, 5 best.
- c1: sketch-fed 2 (favorite), prompt-only 1. "Wonky cubes are off kilter" / "even wonkier."
- c2: sketch-fed 4, prompt-only 4 (favorite). "Similar, nice and bright and fun."
- c4: sketch-fed 3 (favorite), prompt-only 2. "Why is the board glowing? Why is there a pencil?" / "the board works even less."
- User's summary: on c1 and c4 the full designs were worse than the approved sketch; on c2 slightly better, not by much.
- Reading: the sketch as an input never hurt (beat prompt-only twice, tied once, n=3). Designers did not upgrade the sketch's execution. Unrequested details (glowing baseplate, pencil) came from the prompt agent's invented specifics. Perspective and 3D consistency fails like figures do.

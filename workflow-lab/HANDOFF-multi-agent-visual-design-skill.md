# Handoff: multi-agent visual design skill

## Start here (2026-12-05, end of session 2)

Outcome so far: useful but not very fruitful. The process beat a single agent on objects and styled subjects. It did not fix figures (faces, animals, limbs) or 3D perspective, and a part-focused repair did not fix a face. Open-brief lens candidates plus a sketch pick worked well as a way to spend the human's attention; the full designs rarely beat the approved sketch.

A first draft skill now exists, untested: `skills/designing-visuals-with-agents/` (SKILL.md, templates.md, rubric.md, scripts/). Its Status section lists what is data-backed and what is untested.

Repo state: merged to `main` in PR #2 (2026-12-05, no conflicts; the branch had already merged `main`, which also carries the unrelated `designing-web-animations` and `producing-3d-assets-with-blender` skills; leave those alone). Start new work on a fresh branch off `main`. The review-round-1 key (`review-round1/key.json`) was not committed, so round 1 cannot be decoded from the repo; its result is summarized in the findings below.

Next steps, in order:
1. Run the draft skill with fresh agents on the dev briefs and compare with the scored baselines (writing-skills GREEN step). Do not edit the draft before that run.
2. Fix `skills/.../scripts/make_review.py`, which still assumes the `workflow-lab/dev/...` layout.
3. Test the invented-specifics guard (each invented item names the concept part it serves) against the no-guard prompt on the toy-block brief, where unrequested details (glowing baseplate, pencil) appeared.
4. Reference-image modes with `scratch/inspiration/` (not in the PR; ask the user for the images again). Then holdout.

What is in the PR: the skill, `workflow-lab/` tools and notes, and run data as SVG and markdown only. PNG renders, `review-round*/` pages and `scratch/` are left out. Regenerate any PNG with `bash workflow-lab/tools/render.sh in.svg out.png 1024 1024`. Blind-review keys for rounds 3 to 5 are in the repo; decoded scores are in `dev/baseline/HUMAN_FEEDBACK.md`.

The sections below are the original handoff plus later updates.

Read this first. Then read `templates.md` (the agent prompts used so far) and `dev/baseline/HUMAN_FEEDBACK.md` (the human's feedback, verbatim in places).

## Goal

Build a skill, following `superpowers:writing-skills` (RED-GREEN-REFACTOR), that turns a high-level visual-design brief into a good image through several agents plus the human's judgment. The aim is the best design and useful creative exploration per dollar and per unit of human attention. The original spec is in the first message of the session that produced this file; its key points are repeated below.

Original spec in brief: independent prompt agents, independent designers, independent evaluators who never see the prompts, independent revisers who judge the critique rather than obey it, a final blind evaluation, human review of designs and of the process. Keep originals, never overwrite. Keep separate development and holdout briefs. Test whether each agent role earns its cost.

## State: nothing is drafted yet

No `SKILL.md` exists. Everything so far is baseline data and findings. The existing skill `skills/designing-web-animations/` is a different skill (an interview for animations). Do not edit it.

Per the writing-skills Iron Law the baselines are done for the dev briefs. Next is a minimal draft that addresses the failures below, then a run WITH the skill compared against the baseline.

## Environment facts

- Images are SVG written by agents and rendered with `bash tools/render.sh <in.svg> <out.png> <w> <h>` (headless Chrome). The user chose SVG only. `GEMINI_API_KEY` is set but the user declined API image generation.
- ImageMagick here has no librsvg and no default font. Do not use it to render SVG. Use Chrome.
- Agents ignore word limits ("under 450 words" gave 484 and 518). Do not rely on them.
- Background-agent notices that say "didn't finish before the previous session ended" were spurious. The work had completed. Check the files.
- Agents must be allowed to render and view their own work. The baseline was rerun with this allowed (v2) so the comparison is fair. Keep it allowed in every condition.

## Decisions the user has made

1. **Two regimes.** An **open** brief (central idea undecided, e.g. the business card) needs many candidates, weeded down by the human. A **closed** brief (subject and content pinned down, e.g. the axolotl) needs few candidates and more revision rounds. Work on the two separately.
2. **Open-brief funnel:** about 6 lens-driven candidates, each a concept sentence plus a quick sketch. The human picks 2 or 3 from a contact sheet. Only the picks get a full design. The user cannot visualize a prompt, so the sketch is what they judge. The prompt is plumbing.
3. **The approved sketch is an input to the full designer.** Designer instruction (the user called this guidance critical): *the sketch fixes the concept and composition; the designer is free to upgrade the execution.* The risk is that the designer traces the sketch's flaws. Test sketch plus prompt against prompt alone.
4. **No second critic.** One critic per design. The user does not see a use for two anywhere.
5. **Final blind judging is a training-harness tool.** At runtime the human is the final judge.
6. **Reference images** are an optional extra input with two modes. *Mood and feel* inspires an open brief. *Draw this with a few changes* anchors a closed brief. Add it to the tool's shape and mark it untested, so the user can send feedback.
7. **Real briefs will be more elaborate** than the dev briefs. The user thinks the small briefs are a reasonable proxy. Check this with one or two elaborate briefs in holdout. A longer brief tends to be more closed.
8. The next piece of work is by a fresh agent. The user wants to stay involved in the training and assessment.

## What the data showed

Conditions: baseline (one agent, one pass, can self-render), full workflow (2 prompts, 2 designs, 2 evaluators who saw both images, 2 revisers, 2 blind judges; about 10 agents per brief), lean (1 prompt, 1 design, 1 evaluator, 1 reviser; about 4 agents).

Blind round 2, three dev briefs, human scores 1 (worst) to 5 (best), judges' rank 1 (best) to 5, mean over 6 judgments:

| Condition | Human mean | Judge mean rank |
|---|---|---|
| Full, A revised | 3.67 | 1.67 |
| Lean revised | 3.33 | 1.83 |
| Full, B revised | 4.00 | 3.33 |
| Lean original | 2.67 | 3.67 |
| Baseline | 2.33 | 4.50 |

Human favorites: card = full B revised, axolotl = full A revised, can = lean revised.

Findings, with confidence:
- Every workflow variant beat the baseline. Solid.
- Revision is where most of the gain comes from. Both revisions ranked above both originals in round 1, and lean revised beat lean original in 5 of 6 judge rankings. Fairly solid.
- Judges and human disagree most on the open brief. The human preferred the bold, clean object concept (full B, card). Judges ranked it 3rd and 4th and preferred a "revision history" concept. Judges seem to favor the safe, legible story. This is one brief, so treat it as a lead.
- Two independent prompt agents with identical instructions converge on one concept (5 of 5 on the card: misregistered CMY plates). Assigning different lenses (person, object) produced different concepts. Two agents on the same lens converged. So diversity must be engineered per candidate.
- Closed briefs: concepts converged and the user expected that. The differences were execution faults (grumpy face, unreadable label, flat can). Evaluate-and-revise fixed them.
- Revisers judged critique well (the user was "very impressed"). They rejected advice that would dilute the concept.
- No score for Creativity or Distinctiveness fell from original to revision. The axolotl A reviser itself said its face drifted toward generic kawaii. Revision drift over several rounds is untested.
- Evaluators included convention-checks that are not real defects for the brief ("the J descender crowds the contact text", "the nickname is missing from the name line"). The user said these do not matter for a graphic designer's card.
- Evaluators wrote about 1,350 words. The user found that too long. Their one-paragraph summary was valued. Lead with a short summary.
- Unresolved: the baseline's rust texture on the can was better than the workflow's. The workflow added brand and context but lost material quality. A material-fidelity criterion for the critic or reviser is untested.

## Failure types from the baselines (for choosing guidance form)

| Observed failure | Type | Form to use |
|---|---|---|
| Reads an adjective as a style ("creative" = bright colors) | Output shape wrong | Recipe: state the single idea and what it proves about the subject |
| Leaves out implied specifics (no invented brand name) | Missing element | Required slot in the prompt template ("Invented specifics") |
| Flat, no material depth | Execution | Self-render and review loop; possible material-fidelity check |
| Evaluator flags convention instead of brief failure | Output shape wrong | Recipe: every defect is stated against the brief, not against convention |
| Identical prompt agents converge | Process | Engineer diversity: assign a distinct lens per candidate |

Do not reach for prohibition lists and rationalization tables by default. `writing-skills` explains why. Micro-test the wording of any behavior-shaping guidance against a no-guidance control with 5 or more reps.

## Briefs

Rule: the holdout set is sealed. Do not generate for it until a draft skill is stable. Briefs are quoted exactly.

Proposed split (the user has not yet approved this; it is my proposal):

| Regime | Dev | Holdout (sealed) |
|---|---|---|
| Open | "A fun, flashy business card for James \"Joji\" Johnson. One look at Joji's card tells us what a very creative graphic designer he is." (already run) | "The most elegant looking woman you have ever seen" |
| Open | "A crazy 80s looking grid and wild colored 3d blocks" | "A sleek, modern logo for Global Bank-the world leader in both retail and investment banking." |
| Open | "A child's bad dream" | "The newest smartphone realeased by Haumei electronics." |
| Closed | "A small pink axolotl sitting on a mushroom looking kawaii." (already run) | "A muscular bald eagle with his chest puffed out. He looks fierce." |
| Closed | "A rusty transmission fluid can that looks like it is decades old." (already run) | "One of Santa's elves making a baseball bat on a lathe" |
| Closed | "A hamster running on a wheel. He's running so fast smoke is coming out of the wheel. He's in a glass cage with a ball and a fake plastic plant." | "A cute pink little girl's shirt. It has sequins and jewels on the sleeves and nexk and a cute kitten sitting on a heart." |

Notes on the briefs:
- The bank logo and the phone were open-ish holdouts from the start. The phone is the most open: the design is undefined.
- The hamster and the shirt name several elements that must all appear. A named element must appear as itself (this principle comes from the `designing-web-animations` skill).
- Elaborate briefs and reference cases arrived (see the next two sections). **Reference image files are still missing**: ask the user for the paths.

## Elaborate briefs (received)

Quoted exactly. Both name many elements that must appear, so they are closed. They proxy the longer briefs the user expects in real use. Not yet assigned to dev or holdout; propose one of each and ask.

- E1: "Beared man in a blue flannel shirt, sitting in a leather chair by a fire with a dog curled up on a braown rug. The floor is wooden. The scene is a bit dim as the fire is the primary illumination."
- E2: "20 sided DnD dice on 19 on a table with two character sketch sheets, a wizard and a paladin-these are very strong characters. The sheets are drawn in pencil and slightly askew. The die is translucent purple."

Ambiguities to settle with the user before running: "Beared" is probably "Bearded". E2 says "dice on 19", probably a d20 showing 19. Do not silently correct them, because a brief's typos are part of the real input. Ask, or run the brief verbatim and note it.

## Reference-image cases (received, images missing)

- Open reference (mood and feel): "Sign that hangs on old brick house in reference". The reference image is a photo or picture of an old brick house with a hanging sign. The user wants the mood used for an open brief. No image path given.
- Specific reference (anchor): "Dwarf holding halberd above his head but he has a red beard". The reference image shows a dwarf holding a halberd overhead. The user wants it redrawn with one change, a red beard. No image path given.

Both are untested. How an agent reads an image: the Read tool shows images, so a designer or sketch agent can open the file. Whether an agent can copy a pose faithfully from it is unknown.
- A proposed openness test, untested: does the brief state what the image contains? The axolotl and the can do. The card does not.

## Experiments queued

1. **Open-brief funnel (dev open briefs).** About 6 lens agents each write a concept sentence, a prompt and a rough SVG sketch. Build a one-page contact sheet. The human picks 2 or 3. For each pick, run two designers, one with the prompt only and one with prompt plus sketch. The human says which is closer to what they picked and which is better. Candidate lenses: the person, the object, humor or story, type-first, abstract pattern, a surprising material.
2. **Closed-brief iteration (dev closed briefs).** One prompt, one design, one critic, up to 3 revision rounds. Show the human after round 2. Look for drift toward the generic and for diminishing returns. Add a material-fidelity check to the critic and reviser in a separate arm. Do not mix it into the first arm, or you cannot tell which change did what.
3. **Reference-image modes.** Add after the first two are stable.
4. **Holdout.** Only after a draft is stable. Compare against the baseline on the same briefs.
5. A skill draft is also needed. Start from the failure table above.

## Human feedback patterns to carry

- Wants judging to start with a short summary. Long agent outputs are not read.
- Prefers clean, sharp work with a distinct viewpoint and bold color. Dislikes visual strain and "random kid's doodle" looks.
- Cares about the material quality of an object (rust texture).
- The first blind page produced confusing results (scale direction was mixed up, and it recorded no favorites or can scores; cause unknown). Round 2's page labels the scale and autosaves. Keep that.

## Where things are

- `tools/render.sh` render an SVG with headless Chrome.
- `tools/rubric.md` the 8-dimension rubric (the original 7 plus "Visual comfort", added after the human found the print-plate cards hard on the eyes).
- `tools/make_review.py` build a blind review page: `python3 -I tools/make_review.py <lab_dir> <out_name>`. It writes `<out_name>/index.html` and `<out_name>-key.json`.
- `dev/baseline/` and `dev/baseline-v2/` single-agent baselines (v1 could not render; v2 can).
- `dev/run-card-01/` first card pilot (print-plate concept) and `dev/run-card-01/diversity-test/` (7 concept-only agents).
- `dev/run-card-02/` card run with person and object lenses. `dev/run-axolotl-01/`, `dev/run-can-01/` full workflow. Each has `prompts/`, `design-*.svg`, `evals/`, `revisions/` (with logs), `final-in/` or `final2-in/` and the matching `*-key.txt`.
- `dev/lean-card/`, `dev/lean-axolotl/`, `dev/lean-can/` the lean arm.
- `review-round1/` (key in `review-round1/key.json`) and `review-round2/` (key in `review-round2-key.json`) blind pages for the human.
- `dev/baseline/HUMAN_FEEDBACK.md` all human feedback, decoded.


## Update 2026-12-05: closed-brief iteration result and a capability limit

Ran experiment 2 on the hamster and the fireside brief (E1, "Bearded man ... dog ... fire"; typos fixed at the user's choice). Details and scores are in `dev/baseline/HUMAN_FEEDBACK.md`.

- Dev/holdout split approved as proposed. E1 is dev, E2 (d20 and character sheets) is holdout. Reference images: `scratch/inspiration/old-brick-house.jpg`, `dwarf.jpg`, `Halberd-Satin.webp` (also an unmentioned `texas-rat-snake.jpg`). Untested.
- Two critique-revise rounds did not improve either brief (all scores 2). The critic's asks for a better dog and man made them worse.
- A part-focused repair (draw the part alone, check at high zoom with `tools/crop.sh`) improved the hamster's legs (3, "better, not great"). It did not fix the human face (2, odd eyes, beard plus mustache).
- **The user's conclusion: these agents cannot draw convincing human features, and by extension animals, in hand-written SVG. Acknowledge the limit and move on.** The skill should say so, steer figure-heavy briefs to a stylized shape language or to objects, and tell the user early.
- New tools: `tools/crop.sh` (zoomed region render), `tools/make_review.py` takes an optional briefs JSON as a third argument.
- Next in the queue: experiment 1 (open-brief funnel) on a dev open brief that needs no faces or animals ("crazy 80s grid and 3d blocks").

## Update 2026-12-05 (later): open-brief funnel result

Ran experiment 1 on the 80s grid brief. Full notes in `dev/baseline/HUMAN_FEEDBACK.md`. New tools: `tools/make_contact_sheet.py` (pick page for the funnel), `make_review.py` accepts a per-section `reference` image.

- Six lens agents gave six distinct concepts. The human picked 3 from the sheet by sketch and concept sentence, which worked as a way to spend attention.
- Sketch plus prompt beat prompt alone on 2 of 3 picks and tied on 1 (n=3). Full designs were worse than the sketch on 2 of 3. "Free to upgrade the execution" did not deliver an upgrade.
- The prompt agent's invented specifics added unrequested elements (glowing baseplate, desk pencil). A guard is needed, probably a recipe: every invented specific must serve the one idea or be cut.
- 3D perspective consistency is unreliable, like figure anatomy.
- Not yet run: reference-image modes, holdout, a skill draft.

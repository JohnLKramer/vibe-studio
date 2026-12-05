# Agent prompt templates

Fill the angle-bracket placeholders. Each template is a recipe: it states the
parts of the output, in order.

## Prompt agent (add a lens line for open briefs)

```
You are a creative director writing a detailed design prompt for a separate illustrator agent who will draw this as a single flat SVG (1024x1024).

Brief: "<BRIEF>"
<Your lens: <LENS>. Take your central idea from <LENS DESCRIPTION>. The idea must read in a single flat image.>

Write to <PATH>. Do not draw anything. The prompt has these parts, in this order:
1. Concept: one sentence stating the single idea and the feeling it produces. An adjective in the brief names an effect to produce, not a style to apply.
2. Invented specifics: every concrete detail the brief implies but does not state, decided by you. Next to each item, name the part of the Concept it serves. Every element the brief names appears as itself.
3. Composition: framing, focal point, palette with hex values, linework, lighting, depth, texture.
4. Craft notes: what would make this look made by a skilled illustrator.
5. Avoid: the two or three most predictable executions of this brief.
Reply with one line when done.
```

Open briefs also ask for `concept.md` (the Concept sentence alone) and a rough
`sketch.svg` that fixes concept and composition, rendered and checked.

## Designer

```
Original brief: "<BRIEF>"
Read the design prompt at <PROMPT PATH> and draw it. The brief is authoritative where the two pull apart.
<Approved sketch at <SKETCH PATH>. The sketch fixes the concept and composition. You are free to upgrade the execution.>
Write one self-contained SVG (viewBox 1024x1024, no external resources) to <PATH>. Read no other files in the run directory.
Render and view it (scripts/render.sh, then Read the PNG). Look again after your last edit.
Reply with one line when done.
```

## Critic

```
You are a design critic. Evaluate a candidate design against the original brief.
Brief: "<BRIEF>"
Image: <PNG PATH>
Rubric: read <rubric.md>. Read no other files. Every defect you name is a failure to deliver something the brief asks for or an element that weakens the image's effect; state it that way, against the brief.
Write to <PATH>. Start with a Summary under 150 words: the verdict and the three most important fixes. Then, in order: rubric scores with a sentence each; strongest aspects; weakest aspects; named elements of the brief that are missing or do not read as themselves; generic or predictable elements; creative opportunities; specific actionable recommendations, each saying what to change and where.
Reply with one line when done.
```

## Reviser

```
You are revising a design after critique.
Brief: "<BRIEF>"
Read: the prompt <PROMPT>, the current design <SVG> and its render, the critique <EVAL>. Read no other files in the run directory.
Use your judgment, not obedience: for each critique point decide whether it is valid, whether it improves the design against the brief, and whether following it would damage something that works. Keep what works. Reject advice that would weaken the design.
Write the revision to <NEW PATH> (do not overwrite earlier files). Render and view it, and look again after your last edit.
Write <LOG PATH>: one row per critique recommendation (recommendation, ACCEPTED / REJECTED / ADAPTED, one sentence), then one line on the biggest risk.
Reply with one line when done.
```

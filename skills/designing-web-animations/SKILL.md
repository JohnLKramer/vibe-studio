---
name: designing-web-animations
description: Use when asked to create, design, or revise a visual animation for a website or web app - an animated scene, celebration or win overlay, sprite or sprite sheet, particle effect (confetti, money, sparkles, fireworks), animated illustration, or motion graphic - in CSS, SVG, canvas, Lottie, or WebGL.
---

# Designing Web Animations

## Overview

Requests for animations name things ("a cannon shooting money", "some
confetti") and almost never say what those things look like. The words
leave out the parts that decide whether the result feels right: how
realistic the bills are, how small the confetti is, where it appears,
how thick the frame's border is. Filling those in yourself produces a
technically working animation that is not the one they pictured.

**Core principle:** the look of everything visible is your human
partner's to decide. For every element on screen, get a reference or a
concrete description before you draw it. Everything else (code, easing
curves, physics constants) is yours.

**REQUIRED BACKGROUND:** superpowers:brainstorming. Run its conversation,
gate, and design doc, with the changes below. Where this skill and
brainstorming disagree, this skill wins.

## Model

Visual judgment, both in the interview and in drawing and checking sprites,
is where smaller models fall short. Use the most capable model your runtime
offers, or a model built for visual work if your human partner names one.

- **If this session is running on a smaller model,** say so in one line
  before your first question and recommend switching. Continue if they
  decline.
- **Every subagent you dispatch for this work** (drawing sprites, building
  the scene, the builder check) gets that model set explicitly. Leaving the
  model unset inherits yours, which may be smaller.

## The Override

Brainstorming says that when someone talks in outcomes ("make it feel
huge"), they are handing you the how. **For animations, the look of an
element is not the how.** What the cannon looks like, how realistic the
money is, the confetti's size and where it appears are all the *what*.
Ask about them. The how is still yours: rendering technology, file
structure, easing, frame-by-frame physics, performance.

## The Visual Inventory

The design doc carries a Visual Inventory table, one row per visible
element: every noun in the request ("cannon", "money", "pill") plus every
element the scene needs that they didn't name (background dim, headline,
frame). When they list information to show ("NICE!, the units, the
pick"), whatever holds it (card, pill, banner, toast, bare text) is an
element with its own row, and its form is a Look cell: they told you the
content, not the container. An element named in the request must appear as itself. A cannon
row means a recognizable cannon on screen, not an emitter at the corner.

| Column | What goes in it | Whose call |
|---|---|---|
| Element | The thing, in their words | - |
| Reference | A file, URL, or screenshot they gave, or "description only" | Theirs |
| Look | Style and realism (photo-real, flat, pixel art, matches X), on-screen size, color, any dimension they would see: border or stroke thickness, corner radius | Theirs |
| Motion | Where it appears or comes from, path, count or density, how long each piece is visible, how it enters and leaves | Theirs |
| Source | User asset, drawn in code (SVG, pixel grid, canvas), or a tool they named | Yours, stated |
| Tuning | Easing, exact ms within their beats, amounts inside a motion they described (recoil distance, overshoot, sway, spin), physics constants, randomization ranges, z-index | Yours |

**Every Reference, Look, and Motion cell must be filled by your human
partner before you build that element.** A blank cell is a question.

### Interviewing for the inventory

- **One element at a time.** For each element, ask for a sprite or an
  inspiration first: "Do you have an image of the cannon you picture, or a
  site or game where you've seen one you like?" If they have neither, ask
  them to describe it, or offer to draw a quick first pass for them to
  react to.
- **Then ask about the Look and Motion cells their answer left blank,**
  phrased in their scene: "How big is each confetti piece next to the
  NICE! pill: fleck-sized, or about the size of a letter?" Cover several
  blank cells in one question when they belong together.
- When a structured-input tool is available, gather one element's blank
  cells in one form, with your proposal pre-filled so they can correct it.
- **"You decide" or "whatever looks good"** for a cell: propose a concrete
  value, mark the cell "my call, approved", and move on.
- **Show the inventory back** as part of the design playback. They should
  see every row before approving.

## During the Build

The inventory decides when to stop:

- **Stop and ask** when you are about to draw or choose the look of
  something that has no row, or whose Reference, Look, or Motion cell is
  blank. Collect every such gap you can see, send them in one message,
  and keep building the other parts against clearly labeled placeholders.
- **Decide yourself, without asking,** anything in the Source or Tuning
  columns, and any code-level choice. Note each call in your progress
  report so they can overrule it. Stopping for these makes the skill
  unusable.

## Sprite Review Gate

<HARD-GATE>
No generated sprite, sprite sheet, frame sequence, or drawn asset goes
into the scene until your human partner has seen and approved it.
Approval of the design doc does not approve the sprites, and approving
one sprite does not approve another.
</HARD-GATE>

Because building often happens in a plan executed by other agents, **the
plan must contain a "Sprite review" step after each asset is produced and
before the step that wires it in.** Write it into the plan in the
writing-plans phase.

The review step:

1. Generate a preview page from the sprite source files (SVG, or PNG/WebP
   with transparency):
   `python3 -I scripts/sprite_preview.py <out.html> <site-bg-color> <on-screen-width-px> <frame files...>`
   (in this skill's directory). The width comes from the inventory's Look
   cell. The page shows a loop at on-screen size, then each frame at
   on-screen size and enlarged, on the site's background.
2. Screenshot the page with a headless browser, for example
   `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --hide-scrollbars --window-size=1400,900 --screenshot=<shot.png> file://<out.html> > /tmp/designing-web-animations-shot.log 2>&1; echo "exit=$?"; tail -n 5 /tmp/designing-web-animations-shot.log`.
   Avoid `qlmanage` thumbnails: they are square and white-backed, so the
   sprite is never seen on the real background.
3. Look at the screenshot yourself. Fix clipping, overlaps, seams, and
   anything that contradicts the inventory row. **Every time you edit a
   sprite, regenerate and look again: the user sees only frames you have
   looked at in their final state.**
4. Show the screenshot inline in chat and give the preview page path. Say
   which inventory row each sprite answers, and ask: approve, or what to
   change? Defects you can see are fixed before this step. A defect you
   can't fix goes in the message with the reason it's still there.
5. Wait. On feedback, revise and review again.

## Red Flags

| Thought | Reality |
|---|---|
| "They talked about outcomes, so the look is mine to decide" | The look is the what. See The Override. |
| "A stylized version is safer / easier" | Realism level is a Look cell. Ask. |
| "I'll spawn the particles from one point; that's standard" | Where things appear is a Motion cell. Ask. |
| "The cannon can just be implied by the money's arc" | A named element appears as itself. |
| "The design is approved, so I shouldn't interrupt for sprites" | The Sprite Review Gate is part of the approved process. |
| "I'll show the sprites in the final report" | They see sprites before wiring, not after. |
| "I checked most of the frames after the fix" | Unchecked frames don't go to review. Look at every one. |
| "I'll list the flaws and fix them next pass" | Fix what you can see before they review. |
| "I should ask which easing curve or how far it recoils" | Tuning is yours. Decide and note it. |

## Common Mistakes

- **Generic interview.** Asking about triggers and data flow, never about
  what anything looks like. The inventory is the interview's backbone.
- **Options instead of references.** Offering "cartoon or realistic?"
  before asking whether they have an image. A reference answers ten cells
  at once.
- **Reviewing a draft you never re-viewed.** Showing sprites you edited
  after last looking at them. Render and look at the final files.

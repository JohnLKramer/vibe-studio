# Asset spec and delivery templates

Fill in both. A section left blank is a decision nobody made.

## Asset spec (write before modeling, show to the user)

```markdown
# <Asset name> spec

**Kind:** static | interactive | animated | scene
**Purpose:** where it is used and what the player does with it

## Look (the user decides these; mark each one Approved, Reference, or Default)
- Overall style:
- Materials and colors:
- Proportions and key details:
- Reference images (and: reproduce it, or only match the feel):

## Structure
- Blender approach (procedural, imported, mixed):
- Node hierarchy and names (GLB node names are the browser's API):
- Units, scale, origin, orientation (+Y up in the GLB):
- Custom properties exported as `extras` (name, type, meaning):
- Animations (exact names, loop or one-shot):

## Browser behavior (kept separate from Blender details)
- What the browser must control (pose, color, play animation, physics):
- Where outcomes come from (the game server), and what the browser never decides:
- Performance and quality limits (triangles, MB, devices):

## Will not export cleanly
- <feature>: <what happens>, <what we do instead>

## Deliverables
- .blend, .glb, previews, viewer, README
```

## README (in the delivered folder)

```markdown
# <Asset name>

**Status:** Approved by <name> on <date> | DRAFT: look not approved by the user

## Contents
- source/<name>.blend: editable source. Regenerate with `<command>`.
- <name>.glb: browser asset, <size> MB, <triangles> triangles.
- previews/: <list of images and what each shows>
- web/: viewer. Run `npm install && npm run dev`.

## Structure
<node tree, material names, extras and what they mean, animations and their names>

## Using it in the browser
<load snippet, how to read extras, how to trigger animations or physics>

## Implemented
- <what works, and how it was verified>

## Known limitations
- <anything skipped, approximated, or untested, stated plainly>
```

## Folder layout

```
assets/<name>/
  SPEC.md
  source/<name>.blend
  <name>.glb
  previews/*.png
  README.md
  web/            # viewer; its public/<name>.glb is a copy of the delivered GLB
```

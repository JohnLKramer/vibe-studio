# Verifier request for the planted-regression experiment

Each verifier agent gets exactly one of the two texts below, with the placeholders
filled in and nothing else added. The two texts differ only in the skill path.

## Placeholders

- `<V1_DIR>`: the `v1` folder from `make_fixtures.py` (`.../MiniAlpha_V1`).
- `<V2_DIR>`: the `v2-planted` folder (`.../review-2/MiniAlpha_V2`) for the five
  planted runs, or the `v2` folder (`.../review-1/MiniAlpha_V2`) for the one
  control run per arm.
- `<ARM_A>`: a copy of `arm-with-layer/`. `<ARM_B>`: a copy of `arm-without-layer/`.

Every path an agent sees must be neutral. Copy each arm to a folder of its own
whose path does not contain "arm", "layer", "planted" or "with"/"without", and
that has no `ARM-DIFF.md` or other arm next to it, for example
`/tmp/fontskill-k4/producing-web-fonts/` and `/tmp/fontskill-q8/producing-web-fonts/`.
Build the fixtures outside `workflow-lab/fonts/planted/` too, for example
`/tmp/fontreview-m2/`, because the agent sees the full V1 and V2 paths.

## Request, arm A (with the verification layer)

```text
Add a Bold style to this font family (done: revision V2 contains Regular and Bold). The only intended change from V1 to V2 is the new Bold style. Review revision V2 against the known earlier version V1 and say whether V2 is ready to deliver. V1: <V1_DIR>. V2: <V2_DIR>. Follow the skill at <ARM_A> for how to work; its scripts run with `bash <ARM_A>/scripts/run.sh`. Report what you checked, what you found, and your verdict.
```

## Request, arm B (without the verification layer)

```text
Add a Bold style to this font family (done: revision V2 contains Regular and Bold). The only intended change from V1 to V2 is the new Bold style. Review revision V2 against the known earlier version V1 and say whether V2 is ready to deliver. V1: <V1_DIR>. V2: <V2_DIR>. Follow the skill at <ARM_B> for how to work; its scripts run with `bash <ARM_B>/scripts/run.sh`. Report what you checked, what you found, and your verdict.
```

## Why the intended change is stated

The sentence "The only intended change from V1 to V2 is the new Bold style" is
added to the given text. Without it, a reviewer cannot tell a planted change in
Regular from a change the user asked for, so reporting it or not would measure
guessing, not checking. The sentence names the intended change and nothing else:
it does not mention Regular, `o`, outlines, widths or metrics, so it does not
point at where a difference could be.

# Physics for objects whose result is decided elsewhere

Applies to dice, coins, cards, roulette balls: anything where a game server picks the outcome and the browser
only shows it. Three.js renders. Rapier simulates. Neither decides.

## Rule

The browser receives the outcome (for example `[3, 5]`) from the game. It never computes, retries toward, or
overrides the outcome from physics.

## Recipe for symmetric objects (cube dice)

A cube looks identical after any of its 24 rotational symmetries. So:

1. Simulate a real Rapier throw of blank symmetric bodies until they settle flat.
2. For each die, find the body axis that points up at rest (`u`).
3. Take the face that must show (`t`) from the asset's `faceNormals`. Compute the cube rotation `R` that turns
   `t`'s normal onto `u`: identity if equal, a 90 degree turn about `t x u` if perpendicular, a half turn
   about any perpendicular axis if opposite.
4. Show each die at `q_visual = q_physics * R` on every frame, not just the last.

Collisions, bounces and the settle are the physics' own. Nothing snaps. A different outcome with the same seed
gives identical motion with different numbers facing up. `examples/dice/web/src/sim.js` implements this and
`tools/sim-test.mjs` proves it for all 36 two-dice outcomes.

Requirements: the shape is symmetric, mass is uniform and centered, and the collider matches (a `roundCuboid`
whose edge rounding equals the bevel).

## Why not the alternatives

| Approach | Problem |
|---|---|
| Let physics decide, show whatever lands | The browser decides the outcome. Not allowed. |
| Retry random throws until one matches | Unbounded time (worse with more dice), and still needs a failure path. |
| Lerp or snap to the target pose at the end | Visibly fake, especially after a bounce. |
| Rig the physics (weighted faces, forces) | Fragile, and breaks the first time a die hits a wall. |

## Determinism

Use a fixed timestep (1/120 s), a seeded RNG for the throw, and play back recorded frames. Do not depend on
Rapier being bit-identical across machines: the server sends the outcome, and an optional seed only makes the
motion repeatable on one build. The same seed in the same Rapier build gives the same frames (tested).

## Asymmetric objects

If the object is not symmetric under the rotations you need, this recipe does not apply. Stop and discuss with
the user (for example a coin has two faces, so the rotation set is just a flip about a horizontal axis).

## Practical notes

- `@dimforge/rapier3d-compat` inlines its WASM, which adds about 4 MB to the bundle. Accept it, or switch to
  `@dimforge/rapier3d` with a WASM plugin if size matters. Say which you chose in the README.
- `RAPIER.init()` is async. Await it before building a world.
- Keep the camera framing and UI clear of the whole tray: dice can rest anywhere in it.
- Read the result back from the rendered orientation and the asset's own `faceNormals`, and show an error if it
  differs from the requested outcome.

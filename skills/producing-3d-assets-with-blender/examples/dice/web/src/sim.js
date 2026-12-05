// Dice roll physics. Pure module (no three.js), runs in Node and in the browser.
//
// The game decides the result. This module makes it look physical without ever deciding it:
//   1. Simulate a real Rapier throw of BLANK symmetric rounded cubes until it settles flat.
//   2. Relabel each die with a rotation R from the cube's 24 symmetries so the face that happened to land up
//      carries the requested number. R is applied to the visual orientation on every frame (q_visual = q_phys * R).
// A cube is identical under those rotations, so collisions, bounces and the settle are exactly what the physics
// produced. Nothing snaps and nothing is retried to "find" an outcome. The same seed gives the same motion.

export const DIE_HALF = 0.5;
export const BORDER = 0.085; // matches the bevel in make_dice.py
export const TRAY_HALF = 5;
export const DT = 1 / 120;
const MAX_STEPS = 120 * 8;
const SETTLE_STEPS = 24;
const MAX_SEED_TRIES = 60; // only for throws that cock on an edge or never settle, not for outcomes

export function mulberry32(a) {
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const quatMul = (a, b) => ({
  x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
  y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
  z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
  w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
});

export function rotate(q, v) {
  const { x, y, z, w } = q;
  const tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]);
  return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)];
}

/** Which labelled face points most nearly up. Used to read the result back from what is rendered. */
export function topFace(q, faceNormals) {
  let best = null, bestDot = -2;
  for (const [value, n] of Object.entries(faceNormals)) {
    const d = rotate(q, n)[1];
    if (d > bestDot) { bestDot = d; best = +value; }
  }
  return { value: best, alignment: bestDot };
}

/** The body-frame axis (one of +-x, +-y, +-z) that points up for orientation q, plus how well it aligns. */
function naturalTopAxis(q) {
  const inv = { x: -q.x, y: -q.y, z: -q.z, w: q.w };
  const up = rotate(inv, [0, 1, 0]);
  let i = 0;
  for (let a = 1; a < 3; a++) if (Math.abs(up[a]) > Math.abs(up[i])) i = a;
  const axis = [0, 0, 0];
  axis[i] = Math.sign(up[i]);
  return { axis, alignment: Math.abs(up[i]) };
}

/** Proper rotation (a cube symmetry) taking axis-aligned unit vector a onto axis-aligned unit vector b. */
export function symmetryRotation(a, b) {
  const d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  if (d > 0.5) return { x: 0, y: 0, z: 0, w: 1 };
  if (d < -0.5) { // opposite faces: half turn about any axis perpendicular to a
    const p = [0, 0, 0];
    p[a.findIndex((c) => c === 0)] = 1;
    return { x: p[0], y: p[1], z: p[2], w: 0 };
  }
  const c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const s = Math.SQRT1_2;
  return { x: c[0] * s, y: c[1] * s, z: c[2] * s, w: s };
}

function buildWorld(RAPIER) {
  const world = new RAPIER.World({ x: 0, y: -32, z: 0 });
  world.timestep = DT;
  const ground = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  world.createCollider(RAPIER.ColliderDesc.cuboid(TRAY_HALF + 1, 0.5, TRAY_HALF + 1).setTranslation(0, -0.5, 0).setFriction(0.8).setRestitution(0.3), ground);
  const wall = (x, z, hx, hz) => world.createCollider(RAPIER.ColliderDesc.cuboid(hx, 2, hz).setTranslation(x, 2, z).setFriction(0.3).setRestitution(0.4), ground);
  wall(TRAY_HALF + 0.5, 0, 0.5, TRAY_HALF + 1); wall(-TRAY_HALF - 0.5, 0, 0.5, TRAY_HALF + 1);
  wall(0, TRAY_HALF + 0.5, TRAY_HALF + 1, 0.5); wall(0, -TRAY_HALF - 0.5, TRAY_HALF + 1, 0.5);
  return world;
}

function randomQuat(rand) {
  const u1 = rand(), u2 = rand(), u3 = rand();
  const a = Math.sqrt(1 - u1), b = Math.sqrt(u1);
  return { x: a * Math.sin(2 * Math.PI * u2), y: a * Math.cos(2 * Math.PI * u2), z: b * Math.sin(2 * Math.PI * u3), w: b * Math.cos(2 * Math.PI * u3) };
}

function throwDie(RAPIER, world, rand, index, count) {
  const h = DIE_HALF - BORDER;
  const spread = (index - (count - 1) / 2) * 1.8;
  const body = world.createRigidBody(
    RAPIER.RigidBodyDesc.dynamic()
      .setTranslation(spread + (rand() - 0.5) * 0.8, 2.5 + rand() * 1.5, -3.8 + rand())
      .setRotation(randomQuat(rand))
      .setLinvel((rand() - 0.5) * 4, -1 - rand() * 2, 3.5 + rand() * 3.5)
      .setAngvel({ x: (rand() - 0.5) * 36, y: (rand() - 0.5) * 36, z: (rand() - 0.5) * 36 })
      .setCanSleep(false)
  );
  world.createCollider(RAPIER.ColliderDesc.roundCuboid(h, h, h, BORDER).setFriction(0.6).setRestitution(0.35).setDensity(1.0), body);
  return body;
}

/** One physical throw of `count` blank dice. Returns { frames, topAxes } or null if it cocked or never settled. */
export function simulateThrow(RAPIER, seed, count) {
  const rand = mulberry32(seed);
  const world = buildWorld(RAPIER);
  const bodies = Array.from({ length: count }, (_, i) => throwDie(RAPIER, world, rand, i, count));
  const frames = [];
  let still = 0;
  for (let step = 0; step < MAX_STEPS; step++) {
    world.step();
    const f = new Float32Array(count * 7);
    let moving = false;
    bodies.forEach((b, i) => {
      const t = b.translation(), r = b.rotation(), lv = b.linvel(), av = b.angvel();
      f.set([t.x, t.y, t.z, r.x, r.y, r.z, r.w], i * 7);
      if (Math.hypot(lv.x, lv.y, lv.z) > 0.04 || Math.hypot(av.x, av.y, av.z) > 0.08) moving = true;
    });
    frames.push(f);
    still = moving ? 0 : still + 1;
    if (still >= SETTLE_STEPS) {
      const topAxes = [];
      for (let i = 0; i < count; i++) {
        const o = i * 7;
        const { axis, alignment } = naturalTopAxis({ x: f[o + 3], y: f[o + 4], z: f[o + 5], w: f[o + 6] });
        if (alignment < 0.995 || f[o + 1] > 0.6) { world.free(); return null; } // leaning on something: reject this throw
        topAxes.push(axis);
      }
      world.free();
      return { frames, topAxes };
    }
  }
  world.free();
  return null;
}

/** Apply the relabelling rotations to every frame. Positions are untouched; orientations get q_phys * R. */
export function relabel(frames, topAxes, targets, faceNormals) {
  const rots = targets.map((t, i) => {
    const n = faceNormals[t];
    if (!n) throw new Error(`No face normal for requested value ${t}`);
    return symmetryRotation(n.map(Math.round), topAxes[i]); // R takes the target face's normal onto the face that landed up
  });
  return frames.map((f) => {
    const out = new Float32Array(f.length);
    for (let i = 0; i < targets.length; i++) {
      const o = i * 7;
      const q = quatMul({ x: f[o + 3], y: f[o + 4], z: f[o + 5], w: f[o + 6] }, rots[i]);
      out.set([f[o], f[o + 1], f[o + 2], q.x, q.y, q.z, q.w], o);
    }
    return out;
  });
}

/**
 * Build the animation for a result the game already decided.
 * `targets`: face values from the game, e.g. [3, 5]. `seed`: optional, so a replay reproduces the same motion.
 * Throws if no throw settles flat (a physics-tuning problem, never an outcome problem).
 */
export function buildRoll(RAPIER, targets, faceNormals, { seed = (Math.random() * 2 ** 31) | 0 } = {}) {
  for (let attempt = 0; attempt < MAX_SEED_TRIES; attempt++) {
    const sim = simulateThrow(RAPIER, seed + attempt, targets.length);
    if (sim) return { frames: relabel(sim.frames, sim.topAxes, targets, faceNormals), physFrames: sim.frames, seed: seed + attempt, attempts: attempt + 1 };
  }
  throw new Error(`No throw settled flat in ${MAX_SEED_TRIES} tries from seed ${seed}; check the tray and throw parameters`);
}

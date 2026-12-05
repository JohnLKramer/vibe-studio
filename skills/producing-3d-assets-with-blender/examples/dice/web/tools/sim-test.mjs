// Node test for the roll logic: node tools/sim-test.mjs [path/to/dice.glb]
// Proves: every outcome lands as requested, motion does not depend on the outcome, same seed => same motion.
import fs from 'node:fs';
import RAPIER from '@dimforge/rapier3d-compat';
import { buildRoll, topFace } from '../src/sim.js';

const glb = fs.readFileSync(process.argv[2] ?? new URL('../public/dice.glb', import.meta.url));
const json = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
const faceNormals = JSON.parse(json.nodes.find((n) => n.name === 'Die_1').extras.faceNormals);

await RAPIER.init();
let bad = 0;
const t0 = performance.now();
for (let a = 1; a <= 6; a++) {
  for (let b = 1; b <= 6; b++) {
    const roll = buildRoll(RAPIER, [a, b], faceNormals, { seed: 1000 + a * 7 + b });
    const last = roll.frames.at(-1);
    const shown = [0, 1].map((i) => topFace({ x: last[i * 7 + 3], y: last[i * 7 + 4], z: last[i * 7 + 5], w: last[i * 7 + 6] }, faceNormals));
    const ok = shown.every((s, i) => s.value === [a, b][i] && s.alignment > 0.995);
    if (!ok) { bad++; console.log(`FAIL wanted ${a},${b} got ${shown.map((s) => s.value)}`); }
  }
}
console.log(`${bad === 0 ? 'PASS' : 'FAIL'} all 36 outcomes land as requested (${(performance.now() - t0).toFixed(0)} ms total)`);

const r1 = buildRoll(RAPIER, [1, 1], faceNormals, { seed: 42 });
const r2 = buildRoll(RAPIER, [6, 4], faceNormals, { seed: 42 });
const sameMotion = r1.physFrames.length === r2.physFrames.length && r1.physFrames.every((f, i) => f.every((v, j) => v === r2.physFrames[i][j]));
console.log(`${sameMotion ? 'PASS' : 'FAIL'} same seed gives identical physical motion for different outcomes`);
const samePositions = r1.frames.every((f, i) => [0, 1].every((d) => [0, 1, 2].every((k) => f[d * 7 + k] === r2.frames[i][d * 7 + k])));
console.log(`${samePositions ? 'PASS' : 'FAIL'} relabelling never moves a die`);
process.exit(bad || !sameMotion || !samePositions ? 1 : 0);

// Dice-specific GLB checks: node tools/validate-dice.mjs [path/to/dice.glb]
// Reads the exported GLB (not the .blend), so it checks what the browser will actually receive.
// Checks pip counts per face, canonical pip patterns, opposite faces summing to 7, handedness, outward winding.
import fs from 'node:fs';

const file = process.argv[2] ?? new URL('../public/dice.glb', import.meta.url);
const buf = fs.readFileSync(file);
const jsonLen = buf.readUInt32LE(12);
const json = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
const bin = buf.subarray(20 + jsonLen + 8);

const read = (i) => {
  const a = json.accessors[i], bv = json.bufferViews[a.bufferView];
  const n = { SCALAR: 1, VEC2: 2, VEC3: 3 }[a.type];
  const T = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array }[a.componentType];
  const start = bin.byteOffset + (bv.byteOffset ?? 0) + (a.byteOffset ?? 0);
  return new T(bin.buffer.slice(start, start + a.count * n * T.BYTES_PER_ELEMENT));
};
let failed = false;
const check = (ok, msg) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${msg}`); if (!ok) failed = true; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);

const node = json.nodes.find((n) => n.name === 'Die_1');
const normals = JSON.parse(node.extras.faceNormals);
const prims = json.meshes[node.mesh].primitives;
const matOf = (p) => json.materials[p.material].name;
const bodyPrim = prims.find((p) => matOf(p) === 'DieBody');
const pipPrim = prims.find((p) => matOf(p) === 'PipInlay');
check(!!bodyPrim && !!pipPrim, 'mesh has DieBody and PipInlay primitives');

// Body is a unit cube centred on the origin.
const bp = read(bodyPrim.attributes.POSITION);
const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
for (let i = 0; i < bp.length; i++) { lo[i % 3] = Math.min(lo[i % 3], bp[i]); hi[i % 3] = Math.max(hi[i % 3], bp[i]); }
check(hi.every((v, i) => Math.abs(v - 0.5) < 1e-3 && Math.abs(lo[i] + 0.5) < 1e-3), 'body bounds are a unit cube centred on the origin');

// Outward winding: signed volume of the body must be positive.
const bi = read(bodyPrim.indices);
let vol = 0;
for (let t = 0; t < bi.length; t += 3) {
  const [a, b, c] = [0, 1, 2].map((o) => [bp[3 * bi[t + o]], bp[3 * bi[t + o] + 1], bp[3 * bi[t + o] + 2]]);
  vol += dot(a, cross(b, c)) / 6;
}
check(vol > 0.9 && vol < 1.0, `body signed volume ${vol.toFixed(3)} (positive means outward winding)`);

// Pips: weld the inlay primitive into connected pieces; each piece is one pip.
const pos = read(pipPrim.attributes.POSITION), idx = read(pipPrim.indices);
const parent = [], ids = new Map(), vid = new Array(pos.length / 3);
const find = (x) => (parent[x] === x ? x : (parent[x] = find(parent[x])));
for (let i = 0; i < vid.length; i++) {
  const k = [0, 1, 2].map((a) => Math.round(pos[3 * i + a] * 1e4)).join(',');
  if (!ids.has(k)) { ids.set(k, parent.length); parent.push(parent.length); }
  vid[i] = ids.get(k);
}
for (let t = 0; t < idx.length; t += 3) for (const o of [1, 2]) { const a = find(vid[idx[t]]), b = find(vid[idx[t + o]]); if (a !== b) parent[b] = a; }
const comps = new Map();
for (let i = 0; i < vid.length; i++) {
  const r = find(vid[i]);
  const c = comps.get(r) ?? { s: [0, 0, 0], n: 0 };
  for (let a = 0; a < 3; a++) c.s[a] += pos[3 * i + a];
  c.n++; comps.set(r, c);
}
const pips = [...comps.values()].map((c) => c.s.map((v) => v / c.n));
check(pips.length === 21, `21 pips in total (found ${pips.length})`);

const faceKey = (n) => { const ax = n.findIndex((c) => Math.abs(c) > 0.5); return (n[ax] > 0 ? '+' : '-') + 'xyz'[ax]; };
const byFace = {};
for (const p of pips) {
  let ax = 0;
  for (let a = 1; a < 3; a++) if (Math.abs(p[a]) > Math.abs(p[ax])) ax = a;
  (byFace[(p[ax] > 0 ? '+' : '-') + 'xyz'[ax]] ??= []).push(p);
}
const count = {};
for (const [v, n] of Object.entries(normals)) {
  count[v] = (byFace[faceKey(n)] ?? []).length;
  check(count[v] === +v, `face ${v} carries ${count[v]} pips`);
}
for (const [a, b] of [[1, 6], [2, 5], [3, 4]]) {
  const na = normals[a], nb = normals[b];
  check(count[a] + count[b] === 7 && dot(na, nb) < -0.99, `opposite faces ${a} and ${b} sum to 7 and face away from each other`);
}

// Canonical pip positions on the 3x3 grid (spacing 0.25), in the face's own 2D coordinates.
for (const [v, n] of Object.entries(normals)) {
  const key = faceKey(n), ax = 'xyz'.indexOf(key[1]);
  const set = new Set(byFace[key].map((p) => [0, 1, 2].filter((a) => a !== ax).map((a) => Math.round(p[a] / 0.25)).join(',')));
  const corners = ['-1,-1', '-1,1', '1,-1', '1,1'];
  const diag = (set.has('-1,-1') && set.has('1,1')) || (set.has('-1,1') && set.has('1,-1'));
  const ok = {
    1: set.size === 1 && set.has('0,0'),
    2: set.size === 2 && diag,
    3: set.size === 3 && diag && set.has('0,0'),
    4: set.size === 4 && corners.every((c) => set.has(c)),
    5: set.size === 5 && corners.every((c) => set.has(c)) && set.has('0,0'),
    6: set.size === 6 && corners.every((c) => set.has(c)) && ((set.has('-1,0') && set.has('1,0')) || (set.has('0,-1') && set.has('0,1'))),
  }[v];
  check(ok, `face ${v} pip pattern is canonical`);
}

// Handedness: 1, 2, 3 must run counter-clockwise around their shared corner seen from outside (Western die).
const trip = dot(normals['1'], cross(normals['2'], normals['3']));
check(trip > 0.99, `handedness n1 . (n2 x n3) = ${trip.toFixed(2)} (+1 is the standard right-handed die)`);
process.exit(failed ? 1 : 0);

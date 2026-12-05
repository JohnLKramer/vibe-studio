// Usage: node validate_glb.mjs <file.glb> [--max-tris 50000] [--max-mb 5]
// Prints an inventory of the GLB and fails (exit 1) on budget breaches or glTF spec errors.
// Spec validation uses the `gltf-validator` npm package, which must be installed in the directory you run this from.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const args = process.argv.slice(2);
const file = args.find((a) => !a.startsWith('--'));
const opt = (name, dflt) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? Number(args[i + 1]) : dflt;
};
if (!file) { console.error('usage: node validate_glb.mjs <file.glb> [--max-tris N] [--max-mb N]'); process.exit(2); }
const maxTris = opt('max-tris', 50000);
const maxMb = opt('max-mb', 5);

const buf = fs.readFileSync(file);
if (buf.toString('ascii', 0, 4) !== 'glTF') { console.error('FAIL not a GLB file (bad magic)'); process.exit(1); }
const jsonLen = buf.readUInt32LE(12);
const gltf = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));

let failed = false;
const check = (ok, msg) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${msg}`); if (!ok) failed = true; };
const note = (msg) => console.log(`INFO ${msg}`);

const sizeMb = buf.length / 1048576;
check(sizeMb <= maxMb, `file size ${sizeMb.toFixed(2)} MB (budget ${maxMb} MB)`);

let tris = 0;
for (const mesh of gltf.meshes ?? []) {
  for (const p of mesh.primitives) {
    const count = p.indices !== undefined ? gltf.accessors[p.indices].count : gltf.accessors[p.attributes.POSITION].count;
    tris += count / 3;
  }
}
// Instanced meshes render once per node that references them.
let drawnTris = 0;
for (const n of gltf.nodes ?? []) {
  if (n.mesh === undefined) continue;
  for (const p of gltf.meshes[n.mesh].primitives) {
    const count = p.indices !== undefined ? gltf.accessors[p.indices].count : gltf.accessors[p.attributes.POSITION].count;
    drawnTris += count / 3;
  }
}
check(drawnTris <= maxTris, `triangles drawn per frame ${drawnTris} (unique ${tris}, budget ${maxTris})`);

console.log('--- scene inventory ---');
const nodes = gltf.nodes ?? [];
const printNode = (i, depth) => {
  const n = nodes[i];
  const bits = [];
  if (n.mesh !== undefined) bits.push(`mesh:${gltf.meshes[n.mesh].name}`);
  if (n.extras) bits.push(`extras:${Object.keys(n.extras).join(',')}`);
  console.log(`${'  '.repeat(depth)}${n.name ?? `(unnamed #${i})`} ${bits.join(' ')}`);
  (n.children ?? []).forEach((c) => printNode(c, depth + 1));
};
for (const s of gltf.scenes ?? []) (s.nodes ?? []).forEach((i) => printNode(i, 0));
const unnamed = nodes.filter((n) => !n.name).length;
check(unnamed === 0, `all ${nodes.length} nodes are named`);
note(`materials: ${(gltf.materials ?? []).map((m) => m.name).join(', ') || 'none'}`);
note(`textures: ${(gltf.textures ?? []).length}, images: ${(gltf.images ?? []).length}`);
note(`animations: ${(gltf.animations ?? []).map((a) => a.name).join(', ') || 'none'}`);
note(`extensionsUsed: ${(gltf.extensionsUsed ?? []).join(', ') || 'none'}`);
const unnamedMats = (gltf.materials ?? []).filter((m) => !m.name).length;
check(unnamedMats === 0, 'all materials are named');
for (const img of gltf.images ?? []) check(img.bufferView !== undefined || !!img.uri, `image ${img.name ?? ''} has data`);

// The Khronos validator is a library, resolved from the project you run this in (not from the skill folder).
let validator;
try {
  validator = createRequire(path.join(process.cwd(), 'noop.js'))('gltf-validator');
} catch {
  console.log('FAIL gltf-validator is not installed here. Run `npm install --save-dev gltf-validator` in the asset project, then re-run.');
  process.exit(1);
}
const report = await validator.validateBytes(new Uint8Array(buf));
check(report.issues.numErrors === 0, `Khronos validator: ${report.issues.numErrors} errors, ${report.issues.numWarnings} warnings, ${report.issues.numInfos} infos`);
if (report.issues.numErrors || report.issues.numWarnings) console.log(JSON.stringify(report.issues.messages, null, 1));
process.exit(failed ? 1 : 0);

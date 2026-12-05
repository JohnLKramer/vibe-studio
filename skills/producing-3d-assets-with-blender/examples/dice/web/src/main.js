import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import RAPIER from '@dimforge/rapier3d-compat';
import { buildRoll, topFace, DT, TRAY_HALF } from './sim.js';

const resultEl = document.getElementById('result');
const fail = (msg) => { resultEl.textContent = msg; resultEl.classList.add('err'); throw new Error(msg); };

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.appendChild(renderer.domElement);

// glTF carries no lights or world: the page supplies them.
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b1a14);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.7;
const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
camera.position.set(0, 12.5, 8);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 0);
controls.update();
const sun = new THREE.DirectionalLight(0xfff2dd, 2.2);
sun.position.set(4, 12, 5);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 30 });
sun.shadow.bias = -0.0005;
scene.add(sun);

const felt = new THREE.Mesh(new THREE.PlaneGeometry(TRAY_HALF * 2 + 4, TRAY_HALF * 2 + 4), new THREE.MeshStandardMaterial({ color: 0x0f5a36, roughness: 0.95 }));
felt.rotation.x = -Math.PI / 2;
felt.receiveShadow = true;
scene.add(felt);
const rim = new THREE.MeshStandardMaterial({ color: 0x4a2a14, roughness: 0.6 });
for (const [x, z, w, d] of [[TRAY_HALF + 0.5, 0, 1, TRAY_HALF * 2 + 2], [-TRAY_HALF - 0.5, 0, 1, TRAY_HALF * 2 + 2], [0, TRAY_HALF + 0.5, TRAY_HALF * 2 + 2, 1], [0, -TRAY_HALF - 0.5, TRAY_HALF * 2 + 2, 1]]) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, 1, d), rim);
  m.position.set(x, 0.5, z);
  m.castShadow = m.receiveShadow = true;
  scene.add(m);
}

function resize() {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.fov = innerWidth < innerHeight ? 60 : 42;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);
resize();

await RAPIER.init();
const gltf = await new GLTFLoader().loadAsync(`${import.meta.env.BASE_URL}dice.glb`);
const dice = ['Die_1', 'Die_2'].map((n) => gltf.scene.getObjectByName(n) ?? fail(`GLB is missing node ${n}`));
// Face normals come from the asset, never hardcoded here.
const faceNormals = JSON.parse(dice[0].userData.faceNormals ?? fail('GLB node has no faceNormals extras'));
dice.forEach((d, i) => {
  d.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  d.position.set(i ? 1.4 : -1.4, 0.5, 0);
  scene.add(d);
});

/** Static pose: rotate the die so face `value` points up (inspection without a roll). */
function showFace(die, value) {
  const n = faceNormals[value] ?? fail(`No face ${value}`);
  die.quaternion.setFromUnitVectors(new THREE.Vector3(...n), new THREE.Vector3(0, 1, 0));
}
const readFaces = () => dice.map((d) => topFace({ x: d.quaternion.x, y: d.quaternion.y, z: d.quaternion.z, w: d.quaternion.w }, faceNormals).value);
dice.forEach((d, i) => showFace(d, i ? 5 : 3));

const state = { done: true, targets: null, shown: null, seed: null };
window.__dice = state; // test hook: window.__dice.roll([3, 5])
let playback = null;
const ui = Object.fromEntries(['a', 'b', 'show', 'roll', 'rand'].map((id) => [id, document.getElementById(id)]));
for (const s of [ui.a, ui.b]) for (let v = 1; v <= 6; v++) s.add(new Option(v, v));
ui.a.value = 3; ui.b.value = 5;

/** `targets` is the game's decision (from your server in production). The browser only animates it. */
function roll(targets, seed) {
  if (!state.done) return;
  if (!targets.every((v) => Number.isInteger(v) && v >= 1 && v <= 6)) fail(`Invalid roll request ${targets}`);
  const built = buildRoll(RAPIER, targets, faceNormals, seed === undefined ? {} : { seed });
  Object.assign(state, { targets, shown: null, seed: built.seed, done: false });
  ui.a.value = targets[0]; ui.b.value = targets[1];
  playback = { frames: built.frames, t: 0, targets };
  ui.roll.disabled = ui.rand.disabled = ui.show.disabled = true;
  resultEl.classList.remove('err');
  resultEl.textContent = 'Rolling...';
}
state.roll = roll;
ui.show.onclick = () => { dice.forEach((d, i) => { d.position.set(i ? 1.4 : -1.4, 0.5, 0); showFace(d, +[ui.a, ui.b][i].value); }); resultEl.textContent = 'Showing requested faces'; };
ui.roll.onclick = () => roll([+ui.a.value, +ui.b.value]);
ui.rand.onclick = () => { // stand-in for the server's draw; real games must draw server-side
  const r = new Uint32Array(2);
  crypto.getRandomValues(r);
  const t = [(r[0] % 6) + 1, (r[1] % 6) + 1];
  ui.a.value = t[0]; ui.b.value = t[1];
  roll(t);
};

function apply(f) {
  dice.forEach((d, i) => { const o = i * 7; d.position.set(f[o], f[o + 1], f[o + 2]); d.quaternion.set(f[o + 3], f[o + 4], f[o + 5], f[o + 6]); });
}
function finish() {
  const { frames, targets } = playback;
  apply(frames[frames.length - 1]);
  playback = null;
  const shown = readFaces(); // read back from what is rendered
  Object.assign(state, { shown, done: true });
  ui.roll.disabled = ui.rand.disabled = ui.show.disabled = false;
  if (shown.some((v, i) => v !== targets[i])) fail(`Result mismatch: game wanted ${targets}, dice show ${shown}`);
  resultEl.textContent = `${shown[0]} + ${shown[1]} = ${shown[0] + shown[1]}`;
}

let acc = 0, prev = performance.now();
function tick(now) {
  acc += Math.min((now - prev) / 1000, 0.1);
  prev = now;
  if (playback) {
    while (acc >= DT && playback) { acc -= DT; playback.t++; if (playback.t >= playback.frames.length - 1) finish(); }
    if (playback) apply(playback.frames[playback.t]);
  } else acc = 0;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

const params = new URLSearchParams(location.search);
if (params.get('auto')) roll(params.get('auto').split(',').map(Number), params.has('seed') ? +params.get('seed') : undefined);

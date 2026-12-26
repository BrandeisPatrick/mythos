// The 3D battle scene: a stone ring at dusk where two monsters face each other. Used by the game and the arena page.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { loadMonster, addLights } from './toon.js';

const BASE = 'assets/monsters/', GAP = 3.7; // each monster's distance from the centre, metres
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const lerp = THREE.MathUtils.lerp, smooth = THREE.MathUtils.smoothstep;

export function createStage(canvas) {
// ------------------------------------------------------------ stage
const renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: false, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 1, 0.1, 300);
scene.fog = new THREE.Fog('#8a4440', 22, 70);
const key = addLights(scene);
key.position.set(-5, 10, 8);

scene.add(new THREE.Mesh(new THREE.SphereGeometry(140, 32, 20), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `varying vec3 p;
    void main(){
      vec3 top = vec3(0.006,0.035,0.05), mid = vec3(0.03,0.12,0.14), low = vec3(0.4,0.1,0.07), sun = vec3(0.95,0.5,0.22);
      float h = p.y;
      vec3 c = mix(low, mid, smoothstep(-0.02, 0.17, h)); c = mix(c, top, smoothstep(0.15, 0.6, h));
      float d = distance(p, normalize(vec3(0.24, 0.1, -1.0)));
      c = mix(c, sun, smoothstep(0.093, 0.091, d)); c += sun * 0.14 * smoothstep(0.5, 0.08, d);
      float band = sin(h * 95.0 + sin(p.x * 5.0) * 2.5); // flat painted cloud bars
      c = mix(c, low * 0.75, smoothstep(0.55, 0.62, band) * smoothstep(0.02, 0.06, h) * smoothstep(0.24, 0.12, h) * 0.75);
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }`,
})));

function ringTexture() {
  const S = 1024, c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = c.height = S; g.translate(S / 2, S / 2);
  g.fillStyle = '#7d5a62'; g.fillRect(-S, -S, 2 * S, 2 * S);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const R = [0, 90, 170, 260, 350, 430, 512];
  for (let r = 1; r < R.length; r++) {
    const n = 6 + r * 6;
    for (let i = 0; i < n; i++) {
      const a = ((i + (r % 2) / 2) / n) * 2 * Math.PI, b = a + (2 * Math.PI) / n;
      g.beginPath(); g.arc(0, 0, R[r], a, b); g.arc(0, 0, R[r - 1], b, a, true); g.closePath();
      g.fillStyle = `hsl(${342 + rnd() * 14},${15 + rnd() * 7}%,${30 + rnd() * 6}%)`; g.fill();
      g.strokeStyle = '#39232c'; g.lineWidth = 3; g.stroke();
    }
  }
  g.lineWidth = 7; g.strokeStyle = '#b98662';
  for (const r of [216, 470]) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); }
  g.lineWidth = 4;
  for (let i = 0; i < 6; i++) { // one mark for each of the six elements
    g.save(); g.rotate((i * Math.PI) / 3); g.beginPath(); g.moveTo(0, -216); g.lineTo(30, -300); g.lineTo(0, -470); g.lineTo(-30, -300); g.closePath(); g.stroke(); g.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const stone = (color, map) => new THREE.MeshToonMaterial({ color, map: map ?? null, gradientMap: null });
const disc = new THREE.Mesh(new THREE.CircleGeometry(8.2, 72).rotateX(-Math.PI / 2), stone('#ffffff', ringTexture()));
disc.receiveShadow = true; scene.add(disc);
const lip = new THREE.Mesh(new THREE.CylinderGeometry(8.2, 8.6, 0.7, 72, 1, true), stone('#4a2c36'));
lip.position.y = -0.36; scene.add(lip);
const land = new THREE.Mesh(new THREE.CircleGeometry(120, 48).rotateX(-Math.PI / 2), stone('#5e3338'));
land.position.y = -0.7; land.receiveShadow = true; scene.add(land);
const columns = [];
for (let i = 0; i < 16; i++) { // broken temple columns around the ring
  const a = (i / 16) * 2 * Math.PI + 0.2, h = [6.5, 3.2, 7.4, 1.6, 5.2][i % 5], r = 13 + (i % 3) * 2.5;
  const c = new THREE.Group(), m = stone('#56323a');
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.74, h, 10), m); shaft.position.y = h / 2;
  const foot = new THREE.Mesh(new THREE.BoxGeometry(2, 0.5, 2), m); foot.position.y = 0.2;
  c.add(shaft, foot);
  if (h > 5) { const cap = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.6, 1.9), m); cap.position.y = h + 0.3; cap.rotation.y = 0.1 * i; c.add(cap); }
  c.position.set(Math.sin(a) * r, -0.7, Math.cos(a) * r); c.rotation.y = -a; columns.push([c, a]); scene.add(c);
}

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.42, 0.5, 0.92);
composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); composer.addPass(new OutputPass());

// ------------------------------------------------------------ camera
const view = { yaw: 0, pitch: 0.16, spin: 0, tilt: 0, zoom: 1, look: new THREE.Vector3(0, 1.5, 0), shake: 0 };
const shot = { yaw: 0, zoom: 1, look: new THREE.Vector3(0, 1.5, 0) }; // where the camera wants to be
let home = { yaw: -0.3, dist: 14 };
function resize() {
  const w = innerWidth, h = innerHeight, a = w / h;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false);
  composer.setPixelRatio(Math.min(devicePixelRatio, 2)); composer.setSize(w, h);
  camera.aspect = a;
  // Wide screens see the duel from the side, tall ones from behind your own monster.
  const tall = 1 - smooth(a, 0.6, 1.5);
  home = { yaw: lerp(-0.28, -1.12, tall), dist: lerp(13.6, 23, tall) };
  camera.setViewOffset(w, h, 0, h * 0.09, w, h); // leave room for the hand of cards
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();
let drag = null;
canvas.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', (e) => {
  if (!drag) return;
  view.spin -= (e.clientX - drag[0]) * 0.006; view.tilt = THREE.MathUtils.clamp(view.tilt + (e.clientY - drag[1]) * 0.004, -0.12, 0.7);
  drag = [e.clientX, e.clientY];
});
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { drag = null; });
canvas.addEventListener('wheel', (e) => { view.wheel = THREE.MathUtils.clamp((view.wheel ?? 1) * (1 + e.deltaY * 0.001), 0.55, 1.5); }, { passive: true });

// ------------------------------------------------------------ monsters
const cache = new Map(), side = { you: null, foe: null };
let clock = 0, busy = false;
const load = (c) => {
  if (!cache.has(c.slug)) {
    const p = loadMonster(`${BASE}${c.slug}/${c.web ?? c.model}`, c);
    cache.set(c.slug, p); p.catch(() => cache.delete(c.slug));
  }
  return cache.get(c.slug);
};
function play(m, name, fade = 0.12) {
  const a = m.clips[name];
  a.reset(); a.setLoop(m.info.clips[name].loop ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.play();
  if (m.now && m.now !== a) m.now.crossFadeTo(a, fade, false);
  m.now = a;
}
// Stand monsters on the ring. Pass null to leave a side empty. The same card on both sides gets a second model.
async function place(you, foe) {
  const want = [you && await load(you), foe && await (you && foe && you.slug === foe.slug ? twin(foe) : load(foe))];
  for (const w of ['you', 'foe']) if (side[w]) scene.remove(side[w].root);
  want.forEach((m, i) => {
    const w = i ? 'foe' : 'you', s = i ? 1 : -1;
    side[w] = m;
    if (!m) return;
    Object.assign(m, { dir: -s, home: s * GAP, push: 0, pushV: 0, dashEnd: 0, gone: 0, born: clock, now: null });
    m.root.position.set(m.home, 0, 0); m.root.rotation.y = -s * Math.PI / 2; m.root.visible = true;
    flash(m, 0); scene.add(m.root); m.mixer.stopAllAction(); play(m, 'idle'); m.now.time = Math.random() * m.now.getClip().duration;
  });
  queue.length = 0; busy = false; Object.assign(shot, { yaw: 0, zoom: 1 }); shot.look.set(0, 1.5, 0);
}
const twin = (c) => { const k = c.slug + '#2'; if (!cache.has(k)) cache.set(k, loadMonster(`${BASE}${c.slug}/${c.web ?? c.model}`, c)); return cache.get(k); };

// ------------------------------------------------------------ hits
const bits = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.055).scale(0.7, 2.4, 0.7), new THREE.MeshBasicMaterial({ color: '#fff' }), 70);
bits.frustumCulled = false; scene.add(bits);
const chips = Array.from({ length: 70 }, () => ({ p: new THREE.Vector3(0, -50, 0), v: new THREE.Vector3(), life: 0, s: 1 }));
let nextChip = 0;
function burst(x, y, color, n) {
  for (let i = 0; i < n; i++) {
    const c = chips[nextChip = (nextChip + 1) % 70];
    c.p.set(x, y + (Math.random() - 0.5), (Math.random() - 0.5) * 0.8);
    c.v.set((Math.random() - 0.5) * 9, Math.random() * 7, (Math.random() - 0.5) * 9); c.life = 0.5 + Math.random() * 0.5; c.s = 0.6 + Math.random() * 1.6;
    bits.setColorAt(nextChip, new THREE.Color(color).lerp(new THREE.Color('#fff'), Math.random() * 0.7).multiplyScalar(1.25));
  }
  bits.instanceColor.needsUpdate = true;
}
function flash(m, k) {
  m.root.traverse((o) => { if (o.isMesh && o.material.emissive) { o.material.emissive.set('#fff'); o.material.emissiveIntensity = k; } });
}

const queue = []; // [time, function]
const at = (t, f) => queue.push([clock + t, f]);
function shatter(m) {
  m.gone = clock; view.shake = calm ? 0 : 0.3; flash(m, 1.2);
  const h = m.info.size[2];
  for (let y = 0.3; y < h; y += h / 5) burst(m.root.position.x, y, m.info.accent, 13);
}
// who: 'you' or 'foe' attacks. guard: the other side is defending. fall: which sides are destroyed, e.g. ['foe'].
// Resolves when the scene is over. onHit fires at the moment of impact.
function fight({ who = 'you', guard = false, fall = [], onHit } = {}) {
  const attacker = side[who], target = side[who === 'you' ? 'foe' : 'you'];
  if (busy || !attacker) return Promise.resolve();
  busy = true;
  const A = attacker.info.clips.attack, melee = attacker.info.range === 'melee';
  const D = guard && target ? target.info.clips.defend : null;
  // Line the blow up with the middle of the guard.
  const mid = D ? (D.guard[0] + D.guard[1]) / 2 : 0, a0 = D ? Math.max(0, mid - A.hit) : 0, d0 = D ? Math.max(0, A.hit - mid) : 0;
  const hit = a0 + A.hit;
  let end = Math.max(a0 + A.seconds, D ? d0 + D.seconds : hit + 0.8);
  if (fall.length) end = Math.max(end, hit + 1.6);
  at(a0, () => play(attacker, 'attack'));
  if (D) at(d0, () => play(target, 'defend'));
  if (melee) { attacker.dashFrom = clock + a0 + Math.max(0, A.hit - 0.42); attacker.dashHit = clock + hit; attacker.dashEnd = clock + a0 + A.seconds; }
  const tx = -attacker.home;
  if (!calm) {
    const focus = (x, zoom, turn) => { shot.look.set(x * 0.62, 1.7, 0); shot.zoom = zoom; shot.yaw = turn; };
    at(0, () => focus(attacker.home, 0.72, attacker.dir * 0.42));
    at(hit - 0.16, () => (melee ? focus(tx, 0.8, -attacker.dir * 0.1) : focus(tx * 0.25, 0.95, attacker.dir * 0.16))); // keep both ends of a beam in view
    at(hit + (fall.length ? 1.2 : 0.75), () => { shot.look.set(0, 1.5, 0); shot.zoom = 1; shot.yaw = 0; });
  }
  at(hit, () => {
    burst(tx - attacker.dir * (D ? 1.3 : 0.5), target ? Math.min(target.info.size[2] * 0.5, 1.7) : 1.4, attacker.info.accent, D ? 26 : 44);
    if (target) { target.pushV = attacker.dir * (D ? 2.2 : 5); if (!D) flash(target, 0.32); }
    if (!calm) view.shake = D ? 0.2 : 0.42;
    onHit?.();
  });
  if (target && !D) at(hit + 0.09, () => flash(target, 0));
  for (const w of fall) if (side[w]) at(hit + (w === who ? 0.55 : 0.4), () => shatter(side[w]));
  at(a0 + A.seconds, () => { if (!fall.includes(who)) play(attacker, 'idle', 0.25); });
  if (D) at(d0 + D.seconds, () => play(target, 'idle', 0.25));
  return new Promise((ok) => at(end + 0.05, () => { busy = false; ok(); }));
}

// ------------------------------------------------------------ loop
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), E = new THREE.Euler();
let last = 0;
function step(dt) {
  clock += dt;
  for (let i = 0; i < queue.length; i++) if (queue[i][0] <= clock) { queue.splice(i--, 1)[0][1](); }
  for (const m of [side.you, side.foe]) {
    if (!m) continue;
    m.mixer.update(dt);
    m.pushV = (m.pushV ?? 0) * Math.exp(-7 * dt); m.push = ((m.push ?? 0) + m.pushV * dt) * Math.exp(-1.8 * dt);
    let dash = 0;
    if (clock < (m.dashEnd ?? 0)) dash = clock < m.dashHit ? smooth(clock, m.dashFrom, m.dashHit - 0.06) : 1 - smooth(clock, m.dashHit + 0.45, m.dashEnd);
    m.root.position.x = m.home + m.push + m.dir * dash * (2 * GAP - 3.9);
    const k = smooth(clock - m.born, 0, 0.35), g = m.gone ? smooth(clock - m.gone, 0.05, 0.4) : 0;
    m.root.scale.setScalar((calm ? 1 : 0.6 + 0.4 * k + 0.12 * Math.sin(k * Math.PI)) * (1 - g) + 1e-4); m.root.visible = g < 1;
  }
  chips.forEach((c, i) => {
    c.life -= dt; c.v.y -= 16 * dt; c.p.addScaledVector(c.v, dt);
    if (c.p.y < 0.05 && c.life > 0) { c.p.y = 0.05; c.v.y *= -0.4; }
    M.compose(c.p, Q.setFromEuler(E.set(clock * 7 + i, clock * 5, i)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 4) : 0)); bits.setMatrixAt(i, M);
  });
  bits.instanceMatrix.needsUpdate = true;
  const f = 1 - Math.exp(-5.5 * dt);
  view.yaw = lerp(view.yaw, shot.yaw, f); view.zoom = lerp(view.zoom, shot.zoom, f); view.look.lerp(shot.look, f); view.shake *= Math.exp(-6 * dt);
  const y = home.yaw + view.yaw + view.spin + (calm ? 0 : Math.sin(clock * 0.25) * 0.05), p = view.pitch + view.tilt, d = home.dist * view.zoom * (view.wheel ?? 1);
  camera.position.set(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)).multiplyScalar(d).add(view.look);
  camera.position.x += Math.sin(clock * 71) * view.shake; camera.position.y = Math.max(0.35, camera.position.y + Math.cos(clock * 93) * view.shake);
  camera.lookAt(view.look);
  for (const [c, a] of columns) c.visible = Math.cos(a - y) < 0.35; // none between the camera and the ring
}
let running = false;
function frame(t) {
  if (!running) return;
  const dt = Math.min((t - last) / 1000, 0.05); last = t;
  step(dt); composer.render();
  requestAnimationFrame(frame);
}
return {
  side, load, place, fight,
  get busy() { return busy; },
  run() { if (running) return; running = true; resize(); requestAnimationFrame((t) => { last = t; frame(t); }); },
  stop() { running = false; },
  // Jump to the end of the fight.
  skip() { for (let i = 0; busy && i < 900; i++) step(1 / 60); },
  // For automated checks: advance by hand and draw one frame.
  step(s) { for (let t = 0; t < s - 1e-9; t += 1 / 60) step(1 / 60); composer.render(); },
};
}


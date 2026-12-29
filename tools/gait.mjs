// How a body moves, away from the table: one clip from the side and from above, on a squared floor, in even light. For the question whether a tail, a step, a stroke makes sense.
//   node tools/gait.mjs <slug,slug...> [clips=idle] [n=12] [every=0.1] [w=300] [views=side,top] [span=6] [try=build/new] [with=<another checkout>] [frames=1: single pictures for a film] [out=build/gait]
// with=: the same monster out of another checkout stands in the rows below, same start, same scale. A clip that is not there is left out.
// It also says in numbers what the tail does: sideways and up and down (metres at the tip), how much later the tip turns than the root, the lowest point of it.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [slugs, ...rest] = process.argv.slice(2);
const o = { clips: 'idle', n: 12, every: 0.1, w: 300, views: 'side,top', span: 6, out: 'build/gait', ...Object.fromEntries(rest.map((x) => x.split('='))) }, out = path.resolve(root, o.out); fs.mkdirSync(out, { recursive: true });
const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 800, height: 800 } }); p.on('pageerror', (e) => console.log('ERROR', e.message));
const three = `${s.url}/node_modules/three`;
await p.route('**/gait.html', (r) => r.fulfill({ contentType: 'text/html', body: `<script type="importmap">{"imports":{"three":"${three}/build/three.module.js","three/addons/":"${three}/examples/jsm/"}}</script><canvas id="c"></canvas><script type="module">
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
const R = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, preserveDrawingBuffer: true }), L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); R.setClearColor('#e9ebee');
window.shoot = async (urls, clip, o) => {
  const w = +o.w, h = Math.round(w * 0.62), views = o.views.split(','), n = +o.n, sheet = document.createElement('canvas'), many = [], says = [];
  for (const [label, url] of urls) {
    const g = await L.loadAsync(url), S = new THREE.Scene(), a = g.animations.find((x) => x.name === clip); if (!a) continue;
    S.add(g.scene, new THREE.HemisphereLight('#ffffff', '#9aa0aa', 2.6)); const sun = new THREE.DirectionalLight('#ffffff', 2); sun.position.set(2, 5, 3); S.add(sun);
    const grid = new THREE.GridHelper(40, 40, '#aeb4bd', '#c7ccd3'); S.add(grid);
    g.scene.traverse((x) => { x.frustumCulled = false; if (x.isMesh && [x.material].flat().every((m) => /^fx/.test(m.name))) x.visible = o.fx === '1'; });
    const M = new THREE.AnimationMixer(g.scene); M.clipAction(a).play(); many.push({ label, S, M, a, g });
    const tail = []; g.scene.traverse((x) => { if (x.isBone && /^tail\\d/.test(x.name)) tail.push(x); }); tail.sort((x, y) => parseInt(x.name.slice(4)) - parseInt(y.name.slice(4)));
    if (tail.length) { const tip = [], ang = tail.map(() => []), q = new THREE.Vector3(), r = new THREE.Vector3(), N = Math.round(a.duration * 30); let low = 9;
      for (let i = 0; i <= N; i++) { M.setTime(Math.min(i / 30, a.duration - 1e-4)); g.scene.updateMatrixWorld(true); const e = tail.at(-1); q.set(0, 0.35, 0).applyMatrix4(e.matrixWorld); r.setFromMatrixPosition(tail[0].matrixWorld); tip.push([q.x - r.x, q.y - r.y]); low = Math.min(low, q.y); tail.forEach((t, k) => { const u = new THREE.Vector3(0, 1, 0).transformDirection(t.matrixWorld); ang[k].push(Math.atan2(u.x, -u.z) * 57.3); }); }
      const spread = (l) => Math.max(...l) - Math.min(...l), peak = (l) => l.indexOf(Math.max(...l)) / 30;
      says.push(label + ' ' + clip + ': tail tip sideways ' + spread(tip.map((t) => t[0])).toFixed(2) + ' m, up and down ' + spread(tip.map((t) => t[1])).toFixed(2) + ' m, lowest ' + low.toFixed(2) + ' m; each joint swings ' + ang.map((l) => spread(l).toFixed(0)).join(' ') + ' degrees, furthest left at ' + ang.map((l) => peak(l).toFixed(2)).join(' ') + ' s'); }
  }
  if (!many.length) return null;
  sheet.width = w * n; sheet.height = h * views.length * many.length; const x = sheet.getContext('2d'); R.setSize(w * 2, h * 2, false); const span = +o.span, frames = [];
  for (let i = 0; i < n; i++) { let row = 0; for (const m of many) { const t = i * +o.every; m.M.setTime(m.a.duration > t || clip === 'idle' || clip === 'walk' || clip === 'back' ? t % m.a.duration : m.a.duration - 1e-4);
    for (const v of views) { const c = new THREE.OrthographicCamera(-span / 2, span / 2, span * 0.31, -span * 0.31, 0.1, 60), up = v === 'top' ? 0 : span * 0.31 - 0.35;
      if (v === 'top') { c.position.set(0, 30, 0); c.up.set(1, 0, 0); c.lookAt(0, 0, 0); } else { c.position.set(-30, up, 0); c.lookAt(0, up, 0); }
      R.render(m.S, c); x.drawImage(R.domElement, i * w, row * h, w, h); x.fillStyle = '#111'; x.font = '12px sans-serif'; if (!i || o.frames === '1') x.fillText(m.label + ' ' + clip + ' ' + v, i * w + 6, row * h + 26); x.fillText(t.toFixed(2), i * w + 6, row * h + 13); x.strokeStyle = '#fff'; x.strokeRect(i * w, row * h, w, h); row++; } } }
  return { url: sheet.toDataURL(o.frames === '1' ? 'image/png' : 'image/jpeg', 0.9), says };
}; window.ready = 1;</script>` }));
const other = o.with ? path.resolve(o.with) : null; if (other) await p.route('**/other/**', (r) => { const f = path.join(other, new URL(r.request().url()).pathname.replace(/^.*\/other\//, '')); return fs.existsSync(f) ? r.fulfill({ path: f, contentType: 'model/gltf-binary' }) : r.abort(); });
try {
  await p.goto(`${s.url}/gait.html`); await p.waitForFunction(() => window.ready);
  for (const slug of slugs.split(',')) for (const clip of o.clips.split(',')) {
    const draft = o.try && fs.existsSync(path.join(root, o.try, `${slug}.glb`)), rows = [...(other ? [['before', `${s.url}/other/assets/monsters/${slug}/${slug}_web.glb`]] : []), [slug, draft ? `${s.url}/${o.try}/${slug}.glb` : `${s.url}/assets/monsters/${slug}/${slug}_web.glb`]];
    const r = await p.evaluate(([u, c, o]) => window.shoot(u, c, o), [rows, clip, o]); if (!r) { console.log('--', slug, 'has no', clip); continue; }
    fs.writeFileSync(path.join(out, `${slug}_${clip}.${o.frames === '1' ? 'png' : 'jpg'}`), Buffer.from(r.url.split(',')[1], 'base64')); for (const x of r.says) console.log(slug, x);
  }
} finally { await b.close(); s.close(); }

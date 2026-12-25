// Measures every monster as the game shows it, in metres of the model: how large it looks from the table's camera, how wide and tall its body is without thin
// weapons, how far its shield stands before it while it defends, and where its body is at the hit. The game takes size and distance in a fight from this.
//   node tools/measure.mjs [slug ...]     only what is new or changed, or just these; writes assets/monsters/measure.json (tools/pack.py puts it into index.json)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), DIR = path.join(root, 'assets/monsters'), FILE = path.join(DIR, 'measure.json');
const old = fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE, 'utf8')) : {}, only = process.argv.slice(2), out = {};
const slugs = fs.readdirSync(DIR).filter((s) => fs.existsSync(path.join(DIR, s, `${s}_web.glb`)) && fs.existsSync(path.join(DIR, s, `${s}.json`))).sort();
const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 300, height: 300 } });
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
await p.route('**/measure.html', (r) => r.fulfill({ contentType: 'text/html', body: `<!doctype html>${fs.readFileSync(path.join(root, 'index.html'), 'utf8').match(/<script type="importmap">[\s\S]*?<\/script>/)[0]}<body></body>` }));
await p.goto(`${s.url}/measure.html`);
await p.evaluate(async () => {
  const THREE = await import('three'), { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'), { MeshoptDecoder } = await import('three/addons/libs/meshopt_decoder.module.js');
  const N = 256, WIDE = 14, gl = new THREE.WebGLRenderer(), to = new THREE.WebGLRenderTarget(N, N), cam = new THREE.OrthographicCamera(-WIDE / 2, WIDE / 2, WIDE / 2, -WIDE / 2, 0.1, 60), scene = new THREE.Scene(), px = new Uint8Array(N * N * 4), loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const white = new THREE.MeshBasicMaterial({ color: '#fff', side: THREE.DoubleSide }); scene.overrideMaterial = white; scene.background = new THREE.Color('#000');
  // A black and white picture from there; yaw 0 looks at the front, 90 from its left side. x runs to the right, y upwards from the floor.
  const look = (yaw, pitch) => {
    const a = yaw * Math.PI / 180, q = pitch * Math.PI / 180, at = new THREE.Vector3(0, 3, 0); cam.position.set(Math.sin(a) * Math.cos(q) * 30, Math.sin(q) * 30, Math.cos(a) * Math.cos(q) * 30).add(at); cam.lookAt(at);
    gl.setRenderTarget(to); gl.render(scene, cam); gl.readRenderTargetPixels(to, 0, 0, N, N, px); const cols = new Array(N).fill(0), rows = new Array(N).fill(0); let n = 0; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (px[(y * N + x) * 4] > 127) { cols[x]++; rows[y]++; n++; } return { cols, rows, n };
  };
  const M = WIDE / N, side = (i) => (i + 0.5) * M - WIDE / 2, up = (i) => (i + 0.5) * M - WIDE / 2 + 3;
  // From where to where something substantial stands: lines with at least this share of the fullest one.
  const span = (l, part) => { const t = Math.max(...l) * part; let a = l.findIndex((x) => x > 0 && x >= t), z = l.length - 1; while (z > a && !(l[z] > 0 && l[z] >= t)) z--; return [a, z]; };
  window.measure = async (url, clips) => {
    const g = await loader.loadAsync(url), o = g.scene, mix = new THREE.AnimationMixer(o); scene.add(o); o.traverse((x) => { x.frustumCulled = false; });
    const light = []; o.traverse((x) => { if (x.isMesh && /^(fx|glow)/.test(x.name)) light.push(x); }); const pose = (name, t) => { const c = g.animations.find((x) => x.name === name); if (!c) return false; mix.stopAllAction(); const a = mix.clipAction(c); a.play(); mix.setTime(Math.min(t, c.duration - 0.001)); o.updateMatrixWorld(true); return true; };
    const solid = (on) => { for (const x of light) x.visible = !on; }, r = (x) => Math.round(x * 100) / 100, res = {};
    solid(true); pose('idle', 0.01); const front = look(0, 0), left = look(90, 0), top = look(0, 42), w = span(front.cols, 0.16), h = span(front.rows, 0.1), d = span(left.cols, 0.16);
    Object.assign(res, { area: r(top.n * M * M), wide: r(side(w[1]) - side(w[0]) + M), tall: r(up(h[1]) + M / 2), deep: r(side(d[1]) - side(d[0]) + M) });
    // From its left (yaw 90) its front points to the left of the picture: z = -x.
    const ahead = (l, part) => { const [a] = span(l, part); return -side(a); };
    if (clips.defend?.guard && pose('defend', (clips.defend.guard[0] + clips.defend.guard[1]) / 2)) { solid(false); const c = look(90, 0).cols, need = Math.max(...left.cols) * 0.35; let a = c.findIndex((x) => x >= need); if (a < 0) a = N / 2; res.guard = r(Math.max(0, -side(a))); solid(true); }
    if (clips.attack?.hit && pose('attack', clips.attack.hit)) { const c = look(90, 0).cols, n = c.reduce((x, y) => x + y, 0); let sum = 0; for (let i = 0; i < N; i++) sum += c[i] * side(i); res.body = n ? r(-sum / n) : 0; res.nose = n ? r(ahead(c, 0.45)) : 0; }
    scene.remove(o); mix.uncacheRoot(o); o.traverse((x) => { if (x.isMesh) { x.geometry.dispose(); x.material.map?.dispose(); x.material.normalMap?.dispose(); x.material.dispose(); } }); return res;
  };
});
let n = 0;
for (const slug of slugs) {
  const f = path.join(DIR, slug, `${slug}_web.glb`), id = crypto.createHash('sha1').update(fs.readFileSync(f)).digest('hex').slice(0, 10);
  if (old[slug]?.id === id && !only.includes(slug)) { out[slug] = old[slug]; continue; }
  if (only.length && !only.includes(slug)) { if (old[slug]) out[slug] = old[slug]; continue; }
  const info = JSON.parse(fs.readFileSync(path.join(DIR, slug, `${slug}.json`), 'utf8'));
  try { out[slug] = { id, ...(await p.evaluate(([u, c]) => measure(u, c), [`${s.url}/assets/monsters/${slug}/${slug}_web.glb`, info.clips])) }; n++; console.log(slug, JSON.stringify(out[slug])); } catch (e) { console.log('FAILED', slug, e.message.slice(0, 200)); process.exitCode = 1; }
}
fs.writeFileSync(FILE, `{\n${Object.entries(out).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
console.log(n, 'measured,', Object.keys(out).length, 'in the file');
await b.close(); s.close();

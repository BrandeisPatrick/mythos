// How a monster moves, as a strip of pictures at even times, from a camera that stands still. It is the real world of the game (world.js), step by step.
//   node tools/motion.mjs <slug,slug...> [clips=idle,attack,hit,fall,summon,walk] [n=10] [w=230 h=230] [every=<seconds between two pictures>] [yaw=60] [rev=<commit>] [try=build/line] [out=<folder>]
// clips=fuse from=<slug>+<slug> [wide=9]: two become one. both=1: a shooter and his target in one picture. rev: the code of an earlier commit (only game/*.js), to compare: before and after. Each strip is also measured: how fast the body turns in itself, picture by picture.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [slugs, ...rest] = process.argv.slice(2);
const o = { clips: 'idle,attack,hit,summon', n: 10, w: 230, h: 230, yaw: 60, foe: 'vargrim', ground: 'arena', query: '', slugs, ...Object.fromEntries(rest.map((x) => x.split('='))) }, out = path.resolve(o.out ?? path.join(root, 'build/motion')); fs.mkdirSync(out, { recursive: true });
const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 720, height: 720 } }), errs = [];
p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|404/.test(m.text()) && errs.push(m.text().slice(0, 300)));
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
if (o.try) { // models fresh from Blender (built with --try), before they are packed
  const own = slugs.split(',').filter((x) => fs.existsSync(path.join(root, o.try, `${x}.glb`))), list = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json')));
  for (const c of list) if (own.includes(c.slug)) c.clips = JSON.parse(fs.readFileSync(path.join(root, o.try, `${c.slug}.json`))).clips;
  await p.route('**/assets/monsters/index.json*', (r) => r.fulfill({ json: list })); for (const x of own) await p.route(`**/${x}_web.glb*`, (r) => r.fulfill({ path: path.join(root, o.try, `${x}.glb`), contentType: 'model/gltf-binary' }));
}
if (o.rev) await p.route('**/game/*.js', (r) => { const f = `game/${path.basename(new URL(r.request().url()).pathname)}`; try { return r.fulfill({ body: execFileSync('git', ['show', `${o.rev}:${f}`], { cwd: root, maxBuffer: 1e8 }), contentType: 'text/javascript' }); } catch { return r.abort(); } });
try {
  await p.goto(`${s.url}/index.html?${o.query}`); await p.waitForFunction(() => window.game?.world, null, { timeout: 60000 });
  await p.evaluate(async (o) => {
    const w = game.world; w.stop(); game.pace = 0.01; const C = Object.fromEntries((await (await fetch('assets/monsters/index.json')).json()).map((c) => [c.slug, c])), none = () => Array(5).fill(null); let id = 0; for (const k of o.slugs.split(',')) C[k] ??= { ...(await (await fetch(`assets/monsters/${k}/${k}.json`)).json()), web: `${k}_web.glb` }; // also those that are not in the list yet
    await w.setGround(o.ground); const set = (f) => w.sync({ side: f.map((x) => ({ field: x, back: none(), grave: [] })), cards: C }), put = (slug, pos = 'atk') => ({ id: `m${id++}`, slug, pos, hidden: false });
    const P = w.camera.position.clone().constructor, look = (at, wide, yaw, up = 0.16) => { const c = w.camera; c.aspect = o.w / o.h; c.fov = 28; c.updateProjectionMatrix(); const far = wide / 2 / Math.tan(14 * Math.PI / 180) / Math.min(1, c.aspect); c.position.set(at.x + Math.sin(yaw) * Math.cos(up) * far, at.y + Math.sin(up) * far, at.z + Math.cos(yaw) * Math.cos(up) * far); c.lookAt(at); c.updateMatrixWorld(); };
    const rest = (ms) => new Promise((ok) => setTimeout(ok, ms));
    window.strip = async (slug, clip) => {
      const f = [none(), none()]; set(f); await w.go(2.5, 0.05); const n = +o.n, sheet = document.createElement('canvas'); sheet.width = +o.w * n; sheet.height = +o.h; const g = sheet.getContext('2d'); let i = 0, first = true, was = new Map(), turn = [], sum = 0, count = 0;
      const me = () => w.field[0][2]?.m ?? window.hero; let cam = null;
      const every = +(o.every ?? { idle: 0.3, fuse: 0.17, attack: 0.16, hit: 0.13, summon: 0.22, walk: 0.1, fall: 0.13, defend: 0.2 }[clip] ?? 0.15), DT = 1 / 60;
      const measure = () => { const m = me(); if (!m?.root) return; m.root.traverse((x) => { if (!x.isBone || /^fx/.test(x.name)) return; const q = was.get(x); if (q) { const c = x.quaternion, e = c.dot(q) < 0 ? -1 : 1; sum += 4 * Math.asin(Math.min(1, Math.hypot(c.x - e * q.x, c.y - e * q.y, c.z - e * q.z, c.w - e * q.w) / 2)); count++; q.copy(x.quaternion); } else was.set(x, x.quaternion.clone()); }); };
      const snap = () => { cam(); w.draw(); const c = document.querySelector('canvas'), k = Math.min(c.width / +o.w, c.height / +o.h), cw = +o.w * k, ch = +o.h * k; g.drawImage(c, (c.width - cw) / 2, (c.height - ch) / 2, cw, ch, i * +o.w, 0, +o.w, +o.h); g.fillStyle = '#000a'; g.fillRect(i * +o.w, 0, 44, 15); g.fillStyle = '#fff'; g.font = '11px system-ui'; g.fillText((i * every).toFixed(2), i * +o.w + 4, 11); i++; };
      const run = async (hook) => { for (let t = 0; i < n; t += DT) { if (t >= i * every - 1e-6) { snap(); turn.push(count ? +(sum / count * 60 * 57.3).toFixed(0) : 0); sum = count = 0; } w.step(DT); measure(); await rest(0); hook?.(t); } };
      const c = w.camera, side = (at, wide, yaw) => () => { const a = c.aspect; look(at, wide, yaw); c.aspect = a; c.aspect = document.querySelector('canvas').width / document.querySelector('canvas').height; c.updateProjectionMatrix(); };
      const card = put(slug), big = (m) => Math.max(m.tall, m.wide) * 1.25, mid = (m, x = 0) => new P(m.root.position.x, m.tall * 0.5, m.root.position.z + x), Y = +o.yaw * Math.PI / 180;
      if (clip === 'fuse') { // from=<slug>+<slug>: two of them become this one
        const [q, r] = o.from.split('+'); f[0][1] = put(q); f[0][3] = put(r); await w.preload([C[slug]]); set(f); await Promise.all(w.field.flat().filter(Boolean).map((x) => x.body)); await w.go(5, 1 / 30);
        const e = w.field[0]; cam = side(new P(0, 1, e[1].at.z), +(o.wide ?? 9), +o.yaw * Math.PI / 180 - 0.6); w.fuse(0, [1, 3], 2, (came) => { f[0] = none(); if (came) f[0][2] = card; set(f); }, false, C[slug]); await run();
      } else if (clip === 'summon') { await w.preload([C[slug]]); f[0][2] = card; set(f); await w.field[0][2].body; for (let k = 0; k < 400 && !w.field[0][2].ready; k++) { w.step(DT); await rest(0); } const m = me(); cam = side(mid(m), big(m) * 1.1, m.face + 0.7); await run(); }
      else {
        const foe = put(o.foe); if (clip === 'hit' || clip === 'fall' || clip === 'attack') f[1][2] = foe; f[0][2] = card; set(f); await Promise.all(w.field.flat().filter(Boolean).map((x) => x.body)); await w.go(5, 1 / 30); const m = me(); window.hero = m; measure();
        if (['tie', 'untie', 'defend'].includes(clip) && m.clips[clip]) { cam = side(mid(m), big(m) * 1.1, m.face + 0.7); m.now.stop(); (m.now = m.clips[clip]).reset().play(); await run(); }
        if (clip === 'idle') { cam = side(mid(m), big(m), m.face + 0.7); await run(); }
        if (clip === 'walk') { cam = side(mid(m), big(m) * 1.2, m.face + 0.7); m.turn = m.face + 1.6; await run((t) => { if (t > 0.5) m.turn = m.face; }); }
        if (clip === 'attack') { const z = w.field[1][2].at.z, melee = C[slug].range === 'melee' || +o.both; cam = side(new P(0, m.tall * 0.45, melee ? (w.field[0][2].at.z + z) / 2 : w.field[0][2].at.z - 1), Math.max(big(m), melee ? 8.5 : 6), Math.PI / 2 - 0.15); const go = w.fight([0, 2], [1, 2], { fall: [], close: false }); for (let k = 0; k < 300 && m.now !== m.clips.attack; k++) { w.step(DT); await rest(0); } await run(); let over = false; go.then(() => { over = true; }); for (let k = 0; k < 240 && !over; k++) { w.step(0.05); await rest(0); } }
        if (clip === 'hit' || clip === 'fall') { cam = side(mid(m), big(m) * 1.15, Math.PI / 2 - 0.15); w.fight([1, 2], [0, 2], { fall: clip === 'fall' ? ['b'] : [], close: false }); const hit = w.field[1][2].m, a = () => hit.now === hit.clips.attack; for (let k = 0; k < 300 && !a(); k++) { w.step(DT); await rest(0); } const h = C[o.foe].clips.attack; const lead = h.hit / hit.mixer.timeScale - (clip === 'fall' ? 0.1 : 0.35); for (let t = 0; t < lead; t += DT) { w.step(DT); await rest(0); } await run(); await w.go(4, 0.05); }
      }
      window.hero = null; return { url: sheet.toDataURL('image/png'), turn };
    };
  }, o);
  for (const slug of slugs.split(',')) for (const clip of o.clips.split(',')) {
    const r = await p.evaluate(([a, b]) => strip(a, b), [slug, clip]), f = path.join(out, `${slug}_${clip}.png`); fs.writeFileSync(f, Buffer.from(r.url.split(',')[1], 'base64')); console.log(`${slug} ${clip}`.padEnd(24), 'degrees a second:', r.turn.join(' '));
  }
  if (errs.length) { console.log('ERRORS', [...new Set(errs)].join('\n')); process.exitCode = 1; }
} catch (e) { console.log('FAILED', e.message, errs.join('\n')); process.exitCode = 1; } finally { await b.close(); s.close(); }

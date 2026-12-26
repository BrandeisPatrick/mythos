// How figures come together and go apart, as a strip of pictures: the real moves of the world (game/story.js) on the table, step by step.
//   node tools/story.mjs <join|part>:<what is on the table, one a zone>:<the new one or the parts>:<zone> ... [n=12 every=0.16 w=240 h=170 query=tier=weak out=<file>]
//   e.g.  node tools/story.mjs join:bun+patty:burger:0 join:bun+patty*:burger:1 part:burger:bun+patty:2      with a star it comes from the hand, with ^ out of the own graveyard, with ~ out of the rival's (then decks=Dino,Fish says whose these are)
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';
const root = path.resolve(import.meta.dirname, '..'), args = process.argv.slice(2), jobs = args.filter((x) => !x.includes('=') || /^(join|part):/.test(x)), o = { n: 12, every: 0.16, w: 240, h: 170, query: '', decks: '', close: '', out: 'build/motion/story.png', ...Object.fromEntries(args.filter((x) => !jobs.includes(x)).map((x) => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)])) };
const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 960, height: 680 } }), errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => /no model/.test(m.text()) && errs.push(m.text().slice(0, 160)));
const waits = path.join(root, 'assets/monsters/_topology'); // the dragons that still wait for their deck
await p.route(/assets\/monsters\/[a-z_]+\//, (r) => { const [, slug, f] = new URL(r.request().url()).pathname.match(/monsters\/([a-z_]+)\/(.*)$/), w = path.join(waits, slug, f); return fs.existsSync(w) ? r.fulfill({ path: w }) : r.continue(); });
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
try {
  await p.goto(`${s.url}/index.html?${o.query}`); await p.waitForFunction(() => window.game?.world, null, { timeout: 60000 });
  const r = await p.evaluate(async ([jobs, o]) => {
    const w = game.world, C = {}, Z = +o.w, Y = +o.h, n = +o.n, sheet = document.createElement('canvas'), g = sheet.getContext('2d'), src = document.querySelector('canvas'), said = [], none = () => Array(5).fill(null), DT = 1 / 60, breath = () => new Promise((ok) => setTimeout(ok)); sheet.width = Z * n; sheet.height = Y * jobs.length; w.stop(); await w.setGround('arena'); let id = 0;
    const put = (slug) => ({ id: `s${id++}`, slug, pos: 'atk', hidden: false }), set = (f) => w.sync({ side: [f, none()].map((x) => ({ field: x, back: none(), grave: [] })), cards: C, ...(o.decks ? { decks: o.decks.split(',') } : {}) });
    for (const [row, job] of jobs.entries()) {
      const [how, a, b, z] = job.split(':'), all = a.split('+'), from = all.filter((k) => !/[*^~]$/.test(k)), held = all.filter((k) => /[*^~]$/.test(k)).map((k) => k.slice(0, -1)), yard = all.filter((k) => /[*^~]$/.test(k)).map((k) => ({ '^': 0, '~': 1 })[k.at(-1)]), to = b.split('+'), f = none(); for (const k of [...from, ...held, ...to]) C[k] ??= { ...(await (await fetch(`assets/monsters/${k}/${k}.json`)).json()), web: `${k}_web.glb`, slug: k };
      set(none()); await w.go(3, 0.05); from.forEach((k, i) => { f[(how === 'part' ? +z : 1) + i] = put(k); }); set(f); await Promise.all(w.field[0].filter(Boolean).map((x) => x.body)); await w.go(4.5, 1 / 30); await w.preload([...from, ...to].map((k) => C[k])); await w.go(0.5, 1 / 30);
      let i = 0, t = 0, over = null, bad = 0; const cam = w.camera, look = () => { cam.fov = 30; cam.aspect = src.width / src.height; cam.updateProjectionMatrix(); cam.position.set(0, 7.5, 15.5); cam.lookAt(0, 0.9, 3); cam.updateMatrixWorld(); };
      const zones = how === 'part' ? [+z, +z + 1, +z - 1, +z + 2, +z - 2, +z + 3].filter((x) => x >= 0 && x < 5) : null;
      const go = how === 'join' ? w.fuse(0, [...from.map((_, i) => 1 + i), ...held.map((k, i) => ({ ...C[k], ...(yard[i] === undefined ? {} : { yard: yard[i] }) }))], +z, () => { const q = none(); q[+z] = put(to[0]); set(q); }, false, C[to[0]]) : w.part(0, +z, to.map((slug, i) => ({ slug, z: zones[i] })), () => { const q = none(); to.forEach((k, i) => { q[zones[i]] = put(k); }); set(q); });
      go.then((x) => { over = [t, x]; }); await breath();
      while (i < n || over === null && t < 6) { if (i < n && t >= i * o.every - 1e-6) { look(); w.draw(); const e = Math.min(src.width / Z, src.height / Y); g.drawImage(src, (src.width - Z * e) / 2, (src.height - Y * e) / 2, Z * e, Y * e, i * Z, row * Y, Z, Y); g.fillStyle = '#fff'; g.fillText(i ? (i * o.every).toFixed(2) : job, i * Z + 4, row * Y + 11); i++; } w.step(DT); t += DT; await breath(); }
      await w.go(1.5, 1 / 30); for (const x of w.field[0]) if (x) { const m = x.m; if (!m || !m.root.visible || m.root.position.distanceTo(x.at) > 0.01 || m.u.uGone.value > 0.001 || Math.abs((m.grow ?? 1) - 1) > 0.001 || (m.now !== m.clips.idle && m.now !== m.clips.stance)) bad++; }
      said.push(`${job}: over after ${over?.[0].toFixed(2)} s${how === 'part' ? `, shown: ${over?.[1]}` : ''}, on the table: ${w.field[0].map((x) => x?.info.slug ?? '-').join(' ')}${bad ? `, NOT AT REST: ${bad}` : ''}`);
    }
    return { url: sheet.toDataURL('image/png'), said };
  }, [jobs, o]);
  const f = path.resolve(root, o.out); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(r.url.split(',')[1], 'base64')); console.log(r.said.join('\n'));
} catch (e) { errs.push(e.message); } finally { await b.close(); s.close(); } if (errs.length) { console.log('ERRORS', [...new Set(errs)].join('\n')); process.exitCode = 1; }

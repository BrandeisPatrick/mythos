// Every attack as the player sees it: through the real camera of the game, against a small enemy (who falls), a huge one (who holds) and with nobody in the way.
//   node tools/fights.mjs <slug,…|all|deck:Fish> [cases=small,huge,direct] [small=quickstep huge=drakhavn] [n=16] [every=0.15] [w=320] [part=1/2] [try=build/line] [out=build/fights]
// cases=arrive: how he comes, from the card to the rest, from the player's seat. since=3: the film begins three seconds later (how he rests).
// Two pictures per monster: <slug>.jpg as the player sees it (two rows for each case) and <slug>_near.jpg, the same moments cut out round the fighters and twice as sharp (near=0: without). mates=1: with a neighbour on either side, mates=3: with three of his own and two of the other's. from=1: the rival strikes, seen from our seat.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [who, ...rest] = process.argv.slice(2), list = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json')));
const o = { cases: 'small,huge,direct', small: 'quickstep', huge: 'drakhavn', n: 16, every: 0.15, w: 320, near: 1, mates: 1, from: 0, since: 0, size: '844x390', ...Object.fromEntries(rest.map((x) => x.split('='))) }, out = path.resolve(root, o.out ?? 'build/fights'); fs.mkdirSync(out, { recursive: true });
let slugs = who === 'all' ? list.map((c) => c.slug) : who.startsWith('deck:') ? list.filter((c) => c.deck === who.slice(5)).map((c) => c.slug) : who.split(','); if (o.part) { const [i, k] = o.part.split('/').map(Number); slugs = slugs.filter((_, j) => j % k === i - 1); }
if (o.skip) slugs = slugs.filter((s) => !fs.existsSync(path.join(out, `${s}.jpg`)));
const [VW, VH] = o.size.split('x').map(Number), s = await serve(), b = await browser(); let bad = 0;
const open = async () => {
  const p = await b.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: +o.near ? 2 : 1 }); p.on('pageerror', (e) => { bad++; console.log('PAGE', e.message.slice(0, 200)); });
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  if (o.try) for (const x of slugs) { const f = path.join(root, o.try, `${x}.glb`); if (!fs.existsSync(f)) continue; { const c = JSON.parse(fs.readFileSync(f.replace('.glb', '.json'))); Object.assign(list.find((q) => q.slug === x), { clips: c.clips, range: c.range, reach: c.reach }); } await p.route(`**/${x}_web.glb*`, (r) => r.fulfill({ path: f, contentType: 'model/gltf-binary' })); }
  if (o.try) await p.route('**/assets/monsters/index.json*', (r) => r.fulfill({ json: list }));
  await p.addInitScript(() => { localStorage['mythos-gfx'] = 'low'; localStorage['mythos-cam'] = 'board'; localStorage['mythos-upright'] = 1; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.world, null, { timeout: 60000 });
  await p.evaluate(async (o) => {
    const w = game.world; w.stop(); game.pace = 0.01; document.querySelectorAll('body > :not(canvas)').forEach((x) => { if (!x.querySelector('canvas')) x.style.display = 'none'; });
    const C = Object.fromEntries((await (await fetch('assets/monsters/index.json')).json()).map((c) => [c.slug, c])), none = () => Array(5).fill(null), wait = (ms) => new Promise((ok) => setTimeout(ok, ms)); let id = 0;
    const T = await import('three'); const L = await import(new URL('viewer/look.js', location.href)), look = {}; const set = (f) => w.sync({ side: f.map((x) => ({ field: x, back: none(), grave: [] })), cards: C }), put = (slug) => ({ id: `m${id++}`, slug, pos: 'atk', hidden: false }), all = () => Promise.all(w.field.flat().filter(Boolean).map((x) => x.body));
    // The part of the picture that holds these monsters, in the shape of one small picture.
    const box = new T.Box3(), v = new T.Vector3(), around = (l, cv) => { let a = 9, b = 9, c = -9, d = -9; for (const m of l) { if (!m) continue; const at = m.at ?? m.root.position, r = m.wide / 2, up = m.tall; for (const [x, y, z] of [[-r, 0, 0], [r, 0, 0], [0, 0, -r], [0, 0, r], [0, up, 0], [-r, up, 0], [r, up, 0]]) { v.set(at.x + x, at.y + y, at.z + z).project(w.camera); a = Math.min(a, v.x); c = Math.max(c, v.x); b = Math.min(b, -v.y); d = Math.max(d, -v.y); } }
      let W = (c - a) / 2 * cv.width * 1.3, H = (d - b) / 2 * cv.height * 1.4; const X = ((a + c) / 2 + 1) / 2 * cv.width, Y = ((b + d) / 2 + 1) / 2 * cv.height; W = Math.max(W, H / 0.72, cv.width * 0.22); H = W * 0.72; return [X - W / 2, Y - H / 2, W, H]; };
    window.film = async (slug) => {
      const ground = o.ground ?? (L.GROUNDS.includes(L.fileOf(C[slug].deck)) ? L.fileOf(C[slug].deck) : 'arena'); if (look.g !== ground) { await w.setGround(ground); look.g = ground; }
      const cases = o.cases.split(','), n = +o.n, cols = Math.ceil(n / 2), cw = +o.w, cv = document.querySelector('canvas'), ch = Math.round(cw * cv.height / cv.width), sheet = document.createElement('canvas'), g = sheet.getContext('2d'); sheet.width = cw * cols; sheet.height = ch * 2 * cases.length; const close = document.createElement('canvas'), h = close.getContext('2d'), nh = Math.round(cw * 0.72); close.width = cw * cols; close.height = nh * 2 * cases.length; h.imageSmoothingQuality = g.imageSmoothingQuality = 'high';
      for (const [q, kind] of cases.entries()) {
        if (kind === 'arrive') { // the entrance, from the card to the rest
          const f = [none(), none()]; if (+o.mates) { f[0][1] = put('hardknock'); f[1][2] = put('salvard'); } set([none(), none()]); await w.go(2.5, 0.05); await w.preload([C[slug]]); set(f); await all(); await w.go(4, 1 / 30); f[0][2] = put(slug); set(f); await all(); const at = w.field[0][2].at;
          for (let i = 0, t = 0; i < n; t += 1 / 30) { if (t >= +o.since + i * +o.every - 1e-6) { w.draw(); const x = (i % cols) * cw, row = q * 2 + Math.floor(i / cols), box_ = around([{ at, wide: 5.5, tall: 3.4 }], cv), say = (i * +o.every).toFixed(2) + (i ? '' : `  ${slug}: ${kind}`); g.drawImage(cv, x, row * ch, cw, ch); h.drawImage(cv, ...box_, x, row * nh, cw, nh); for (const [k, y] of [[g, row * ch], [h, row * nh]]) { k.fillStyle = '#000a'; k.fillRect(x, y, i ? 30 : 150, 13); k.fillStyle = '#fff'; k.font = '10px sans-serif'; k.fillText(say, x + 3, y + 10); } i++; } w.step(1 / 30); await wait(0); }
          continue;
        }
        const f = [none(), none()], me = +o.from ? 1 : 0, z = kind === 'direct' ? 2 : 1; f[me][z] = put(slug); if (kind !== 'direct') f[1 - me][2] = put(o[kind]); if (+o.mates) { f[me][z + 1] = put('hardknock'); if (kind !== 'direct') f[1 - me][3] = put('salvard'); } if (+o.mates > 2) { f[me][z - 1] = put('trileon'); f[me][z + 2] ??= put('ankylord'); if (kind !== 'direct') f[1 - me][1] = put('slicerath'); }
        set([none(), none()]); await w.go(2.5, 0.05); set(f); await all(); await w.go(4, 1 / 30);
        const m = w.field[me][z].m; let over = false; const go = w.fight([me, z], kind === 'direct' ? null : [1 - me, 2], { fall: kind === 'small' ? ['b'] : [], close: true, harm: 1200, crest: L.emblemOf(kind === 'direct' ? 'Fish' : C[slug].deck) }).then(() => { over = true; });
        for (let k = 0; k < 100 && m.now !== m.clips.attack && m.mixer.timeScale === 1 && !over; k++) { w.step(1 / 30); await wait(0); }
        const other = w.field[1 - me][2]?.m, goal = kind === 'direct' ? { at: new T.Vector3(m.root.position.x * 0.3, 0, (me ? 1 : -1) * 6.4), wide: 1.6, tall: 2.2 } : { at: other.root.position.clone(), wide: other.wide, tall: other.tall }; let i = 0; for (let t = 0; i < n; t += 1 / 30) { if (t >= +o.since + i * +o.every - 1e-6) { w.draw(); const x = (i % cols) * cw, y = (q * 2 + Math.floor(i / cols)) * ch; g.drawImage(cv, x, y, cw, ch); g.fillStyle = '#000a'; g.fillRect(x, y, i ? 30 : 150, 13); g.fillStyle = '#fff'; g.font = '10px sans-serif'; g.fillText((i * +o.every).toFixed(2) + (i ? '' : `  ${slug}: ${kind}`), x + 3, y + 10);
          if (+o.near) { const q_ = around([m, goal], cv), y2 = (q * 2 + Math.floor(i / cols)) * nh; h.fillStyle = '#111'; h.fillRect(x, y2, cw, nh); h.drawImage(cv, q_[0], q_[1], q_[2], q_[3], x, y2, cw, nh); h.fillStyle = '#000a'; h.fillRect(x, y2, i ? 30 : 150, 13); h.fillStyle = '#fff'; h.font = '10px sans-serif'; h.fillText((i * +o.every).toFixed(2) + (i ? '' : `  ${slug}: ${kind}`), x + 3, y2 + 10); }
          i++; } w.step(1 / 30); await wait(0); }
        for (let k = 0; k < 200 && !over; k++) { w.step(0.05); await wait(0); }
      }
      return [sheet, ...(+o.near ? [close] : [])].map((c) => c.toDataURL('image/jpeg', 0.86));
    };
  }, o); return p;
};
let p = await open(), t0 = Date.now();
for (const [i, slug] of slugs.entries()) {
  try { const u = await Promise.race([p.evaluate((x) => film(x), slug), new Promise((_, no) => setTimeout(() => no(new Error('too long')), 120000))]); u.forEach((x, j) => fs.writeFileSync(path.join(out, `${slug}${j ? '_near' : ''}.jpg`), Buffer.from(x.split(',')[1], 'base64'))); console.log(slug, ((Date.now() - t0) / 1000 / (i + 1)).toFixed(1), 's each'); }
  catch (e) { bad++; console.log('FAILED', slug, e.message.slice(0, 300)); await p.close(); p = await open(); }
}
await b.close(); s.close(); console.log(bad ? `${bad} faults` : 'ok'); process.exit(bad ? 1 : 0);

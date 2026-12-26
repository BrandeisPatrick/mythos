// Every attack as the player sees it: through the real camera of the game, against a small enemy (who falls), a huge one (who holds) and with nobody in the way.
//   node tools/fights.mjs <slug,…|all|deck:Fish> [cases=small,huge,direct] [small=quickstep huge=drakhavn] [n=16] [every=0.15] [w=320] [part=1/2] [try=build/line] [out=build/fights]
// One picture per monster: two rows for each case. mates=1: with a neighbour on either side. from=1: the rival strikes, seen from our seat.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [who, ...rest] = process.argv.slice(2), list = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json')));
const o = { cases: 'small,huge,direct', small: 'quickstep', huge: 'drakhavn', n: 16, every: 0.15, w: 320, mates: 1, from: 0, size: '844x390', ...Object.fromEntries(rest.map((x) => x.split('='))) }, out = path.resolve(root, o.out ?? 'build/fights'); fs.mkdirSync(out, { recursive: true });
let slugs = who === 'all' ? list.map((c) => c.slug) : who.startsWith('deck:') ? list.filter((c) => c.deck === who.slice(5)).map((c) => c.slug) : who.split(','); if (o.part) { const [i, k] = o.part.split('/').map(Number); slugs = slugs.filter((_, j) => j % k === i - 1); }
if (o.skip) slugs = slugs.filter((s) => !fs.existsSync(path.join(out, `${s}.jpg`)));
const [VW, VH] = o.size.split('x').map(Number), s = await serve(), b = await browser(); let bad = 0;
const open = async () => {
  const p = await b.newPage({ viewport: { width: VW, height: VH } }); p.on('pageerror', (e) => { bad++; console.log('PAGE', e.message.slice(0, 200)); });
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  if (o.try) for (const x of slugs) { const f = path.join(root, o.try, `${x}.glb`); if (!fs.existsSync(f)) continue; list.find((c) => c.slug === x).clips = JSON.parse(fs.readFileSync(f.replace('.glb', '.json'))).clips; await p.route(`**/${x}_web.glb*`, (r) => r.fulfill({ path: f, contentType: 'model/gltf-binary' })); }
  if (o.try) await p.route('**/assets/monsters/index.json*', (r) => r.fulfill({ json: list }));
  await p.addInitScript(() => { localStorage['mythos-gfx'] = 'low'; localStorage['mythos-cam'] = 'board'; localStorage['mythos-upright'] = 1; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.world, null, { timeout: 60000 });
  await p.evaluate(async (o) => {
    const w = game.world; w.stop(); game.pace = 0.01; document.querySelectorAll('body > :not(canvas)').forEach((x) => { if (!x.querySelector('canvas')) x.style.display = 'none'; });
    const C = Object.fromEntries((await (await fetch('assets/monsters/index.json')).json()).map((c) => [c.slug, c])), none = () => Array(5).fill(null), wait = (ms) => new Promise((ok) => setTimeout(ok, ms)); let id = 0;
    const L = await import(new URL('viewer/look.js', location.href)), look = {}; const set = (f) => w.sync({ side: f.map((x) => ({ field: x, back: none(), grave: [] })), cards: C }), put = (slug) => ({ id: `m${id++}`, slug, pos: 'atk', hidden: false }), all = () => Promise.all(w.field.flat().filter(Boolean).map((x) => x.body));
    window.film = async (slug) => {
      const ground = o.ground ?? (L.GROUNDS.includes(L.fileOf(C[slug].deck)) ? L.fileOf(C[slug].deck) : 'arena'); if (look.g !== ground) { await w.setGround(ground); look.g = ground; }
      const cases = o.cases.split(','), n = +o.n, cols = Math.ceil(n / 2), cw = +o.w, cv = document.querySelector('canvas'), ch = Math.round(cw * cv.height / cv.width), sheet = document.createElement('canvas'), g = sheet.getContext('2d'); sheet.width = cw * cols; sheet.height = ch * 2 * cases.length;
      for (const [q, kind] of cases.entries()) {
        const f = [none(), none()], me = +o.from ? 1 : 0, z = kind === 'direct' ? 2 : 1; f[me][z] = put(slug); if (kind !== 'direct') f[1 - me][2] = put(o[kind]); if (+o.mates) { f[me][z + 1] = put('hardknock'); if (kind !== 'direct') f[1 - me][3] = put('salvard'); }
        set([none(), none()]); await w.go(2.5, 0.05); set(f); await all(); await w.go(4, 1 / 30);
        const m = w.field[me][z].m; let over = false; const go = w.fight([me, z], kind === 'direct' ? null : [1 - me, 2], { fall: kind === 'small' ? ['b'] : [], close: true, harm: 1200, crest: L.emblemOf(kind === 'direct' ? 'Fish' : C[slug].deck) }).then(() => { over = true; });
        for (let k = 0; k < 100 && m.now !== m.clips.attack && m.mixer.timeScale === 1 && !over; k++) { w.step(1 / 30); await wait(0); }
        let i = 0; for (let t = 0; i < n; t += 1 / 30) { if (t >= i * +o.every - 1e-6) { w.draw(); const x = (i % cols) * cw, y = (q * 2 + Math.floor(i / cols)) * ch; g.drawImage(cv, x, y, cw, ch); g.fillStyle = '#000a'; g.fillRect(x, y, i ? 30 : 150, 13); g.fillStyle = '#fff'; g.font = '10px sans-serif'; g.fillText((i * +o.every).toFixed(2) + (i ? '' : `  ${slug}: ${kind}`), x + 3, y + 10); i++; } w.step(1 / 30); await wait(0); }
        for (let k = 0; k < 200 && !over; k++) { w.step(0.05); await wait(0); }
      }
      return sheet.toDataURL('image/jpeg', 0.86);
    };
  }, o); return p;
};
let p = await open(), t0 = Date.now();
for (const [i, slug] of slugs.entries()) {
  try { const u = await Promise.race([p.evaluate((x) => film(x), slug), new Promise((_, no) => setTimeout(() => no(new Error('too long')), 120000))]); fs.writeFileSync(path.join(out, `${slug}.jpg`), Buffer.from(u.split(',')[1], 'base64')); console.log(slug, ((Date.now() - t0) / 1000 / (i + 1)).toFixed(1), 's each'); }
  catch (e) { bad++; console.log('FAILED', slug, e.message.slice(0, 300)); await p.close(); p = await open(); }
}
await b.close(); s.close(); console.log(bad ? `${bad} faults` : 'ok'); process.exit(bad ? 1 : 0);

// Checks that the game finds its tier by itself, corrects it, remembers it, rests when nothing happens, and survives a lost graphics context.
//   node tools/tiers.mjs      about a minute; the last line says ok
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), s = await serve(), b = await browser(), errs = []; let bad = 0;
const ok = (what, yes, more = '') => { console.log(yes ? 'ok  ' : 'BAD ', what, more); if (!yes) bad++; };
const c = await b.newContext({ viewport: { width: 420, height: 200 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
await c.addInitScript(() => { Object.defineProperty(Navigator.prototype, 'webdriver', { get: () => false }); const was = WebGL2RenderingContext.prototype.getParameter; WebGL2RenderingContext.prototype.getParameter = function (k) { return k === 0x9246 && sessionStorage.gpu ? sessionStorage.gpu : was.call(this, k); }; }); // the game must believe that somebody plays it
const open = async (more = '') => { const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.stack.slice(0, 600))); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|404|CONTEXT_LOST|Context Lost/i.test(m.text()) && errs.push(m.text().slice(0, 300))); await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); }); await p.goto(`${s.url}/index.html?test${more}`); await p.waitForFunction(() => window.game, null, { timeout: 30000 }); return p; };
const memo = (p) => p.evaluate(() => JSON.parse(localStorage['mythos-tier'] ?? 'null'));
try {
  let p = await open(); await p.evaluate(() => game.begin('Dragon', 'Fish', 3)); const seen = [], ready = p.evaluate(() => game.world.ready.then(() => true)); let up = true; for (let i = 0, last = 0; i < 200; i++) { const x = await p.evaluate(() => game.world.progress); up &&= x >= last; last = x; if (!seen.length || seen.at(-1) !== +x.toFixed(2)) seen.push(+x.toFixed(2)); if (x === 1) break; await p.waitForTimeout(100); }
  ok('progress only rises and ends at 1', up && seen.at(-1) === 1, seen.join(' ')); ok('ready is kept', await ready);
  const m = await memo(p); ok('no graphics card: weak, and written down', m?.tier === 'weak' && await p.evaluate(() => game.world.tier) === 'weak', JSON.stringify(m));
  await p.waitForTimeout(3000); const rate = (n) => p.evaluate((n) => new Promise((done) => { const t0 = performance.now(), f = game.world.draws; const go = () => { if (performance.now() - t0 > n) return done((game.world.draws - f) / (n / 1000)); requestAnimationFrame(go); }; go(); }), n);
  ok('a resting table draws at most 20 a second', await rate(2000) <= 21);
  await p.waitForTimeout(6000); console.log('     step', await p.evaluate(() => game.world.spare)); // how slow it is depends on this computer; the pilot itself is tested in game/tier.test.js
  // every tier while the game runs
  for (const x of ['high', 'low', 'mid', 'auto']) { await p.evaluate((x) => game.world.quality(x), x); await p.waitForTimeout(500); ok(`settings: ${x}`, await p.evaluate(() => game.world.tier) === { high: 'strong', low: 'weak', mid: 'middle', auto: 'weak' }[x]); }
  // the graphics card forgets everything
  await p.evaluate(() => { const gl = document.getElementById('view').getContext('webgl2'), x = window.lose = gl.getExtension('WEBGL_lose_context'); x.loseContext(); }); await p.waitForTimeout(400); await p.evaluate(() => lose.restoreContext()); await p.waitForTimeout(3500);
  ok('the picture comes back', await p.evaluate(() => { game.world.draw(); const v = document.getElementById('view'), c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 42; c.height = 20; g.drawImage(v, 0, 0, 42, 20); const d = g.getImageData(0, 0, 42, 20).data, l = new Set(); for (let i = 0; i < d.length; i += 4) l.add(`${d[i] >> 4} ${d[i + 1] >> 4} ${d[i + 2] >> 4}`); return l.size; }) > 12);
  await p.close();
  // a visit that ended in the middle of a picture asks less the next time
  p = await c.newPage(); await p.goto(`${s.url}/tools/none.html`).catch(() => {}); await p.evaluate(() => { sessionStorage.gpu = 'Adreno (TM) 660'; sessionStorage['mythos-tier'] = 1; localStorage['mythos-tier'] = JSON.stringify({ gpu: 'Adreno (TM) 660', tier: 'middle', step: 0, high: 'strong', sure: false }); });
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.goto(`${s.url}/index.html?test`); await p.waitForFunction(() => window.game, null, { timeout: 30000 }); ok('after a crash: one tier lower, and it stays there', (await memo(p)).tier === 'weak' && (await memo(p)).high === 'weak'); await p.reload(); await p.waitForFunction(() => window.game, null, { timeout: 30000 }); ok('an ordinary reload changes nothing', (await memo(p)).tier === 'weak' && await p.evaluate(() => game.world.tier) === 'weak'); await p.close();
  // the list of the website names the content of every file: a monster is fetched once, and what does not fit its number is never kept
  const git = (f) => execFileSync('git', ['hash-object', f], { cwd: root }).toString().trim().slice(0, 16), list = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json'), 'utf8')); let gets = 0;
  for (const [what, mark, want] of [['a monster is fetched only once', (c) => git(`assets/monsters/${c.slug}/${c.web}`), 1], ['and again when its number is another', (c) => 'deadbeef00000000', 2]]) {
    gets = 0; for (let i = 0; i < 2; i++) { p = await c.newPage(); await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); }); await p.route('**/monsters/index.json', (r) => r.fulfill({ json: list.map((c) => (c.slug === 'ashkarion' ? { ...c, mark: mark(c) } : c)) })); p.on('request', (r) => { if (/ashkarion_web/.test(r.url())) gets++; }); await p.goto(`${s.url}/index.html?test`); await p.waitForFunction(() => window.game?.world, null, { timeout: 30000 }); await p.evaluate(async () => { const l = await (await fetch('assets/monsters/index.json')).json(); for (let i = 0; i < 50 && !game.world.stands('ashkarion'); i++) { game.world.preload([l.find((c) => c.slug === 'ashkarion')]); await new Promise((ok) => setTimeout(ok, 500)); } }); await p.waitForFunction(() => window.game?.world.stands('ashkarion'), null, { timeout: 30000 }); await p.waitForTimeout(700); await p.close(); }
    ok(what, gets === want, `${gets} times`);
  }
  p = await open('&tier=strong'); ok('?tier=strong', await p.evaluate(() => game.world.tier) === 'strong'); await p.close();
} catch (e) { ok(e.message, false); }
if (errs.length) ok('errors', false, [...new Set(errs)].join('\n')); console.log(bad ? 'FAILED' : 'ok'); process.exitCode = bad ? 1 : 0; await b.close(); s.close();

// Plays a duel in a headless browser and saves frames, to check the page without a GPU.
//   node tools/duel.mjs <you> <foe> attack|defend 0,0.4,0.8 [w=1280 h=720 out=build/sheets/duel cols=3]
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..');
const [you, foe, act = 'attack', times = '0', ...rest] = process.argv.slice(2);
const o = { w: 1280, h: 720, out: 'build/sheets/duel', ...Object.fromEntries(rest.map((x) => x.split('='))) };
const s = await serve(), b = await browser();
try {
  const p = await b.newPage({ viewport: { width: +o.w, height: +o.h } }), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  p.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
  // Libraries come from node_modules, so the check needs no network.
  await p.route('https://**/*', (r) => {
    const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/);
    return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort();
  });
  // The page's own clock is frozen; frames are stepped by hand below.
  await p.addInitScript(() => { window.requestAnimationFrame = () => 0; });
  await p.goto(`${s.url}/index.html?you=${you}&foe=${foe}`);
  try { await p.waitForFunction(() => window.duel?.side.foe, null, { timeout: 20000, polling: 100 }); } catch { throw new Error('page did not start: ' + errs.join('\n')); }
  await p.evaluate(() => duel.step(1));
  let last = 0;
  if (act === 'attack') await p.evaluate(() => duel.strike(duel.side.you, duel.side.foe, false));
  if (act === 'defend') await p.evaluate(() => duel.strike(duel.side.foe, duel.side.you, true));
  for (const t of times.split(',').map(Number)) {
    await p.evaluate((d) => duel.step(d), t - last); last = t;
    const f = path.resolve(root, `${o.out}_${you}_${foe}_${act}_${t}.png`);
    fs.mkdirSync(path.dirname(f), { recursive: true });
    await p.screenshot({ path: f }); console.log(f);
  }
  const real = errs.filter((e) => !/ERR_FAILED/.test(e));
  if (real.length) console.log('ERRORS', real.join('\n'));
} finally { await b.close(); s.close(); }

// Leaving a duel: the question, staying, going home, nothing saved afterwards.  node tools/leave.mjs "[[1280,720,1],[390,844,2]]"
import { serve, browser } from './sheet.mjs'; import fs from 'node:fs'; import path from 'node:path';
const s = await serve(), b = await browser(), errs = [], NM = path.resolve('node_modules/three');
for (const [w, h, n] of JSON.parse(process.argv[2])) {
  const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => errs.push(e.message));
  await p.route('https://cdn.jsdelivr.net/npm/three@*/**', (r) => { const f = path.join(NM, new URL(r.request().url()).pathname.replace(/^\/npm\/three@[^/]+/, '')); r.fulfill({ body: fs.readFileSync(f), contentType: 'text/javascript' }); });
  await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => document.querySelectorAll('#decks button').length > 5); await p.evaluate(() => game.begin('Dragon', 'Fish', 3)); await p.waitForTimeout(1500);
  await p.screenshot({ path: `build/sheets/quit_${n}0.png` }); await p.click('#side .gear'); await p.click('#quit'); await p.waitForTimeout(200); await p.screenshot({ path: `build/sheets/quit_${n}1.png` });
  await p.click('#stay'); const on = await p.evaluate(() => !document.body.classList.contains('choosing')); await p.click('#side .gear'); await p.click('#quit'); await p.click('#go'); await p.waitForTimeout(200);
  console.log(n, 'still playing after Keep playing', on, '| home after Leave', await p.evaluate(() => document.body.classList.contains('choosing') && localStorage['mythos-duel-5'] === undefined)); await p.reload(); await p.waitForFunction(() => document.querySelectorAll('#decks button').length > 5); console.log(n, 'reload stays home', await p.evaluate(() => document.body.classList.contains('choosing'))); await p.close();
}
console.log('errors', errs); await b.close(); s.close();

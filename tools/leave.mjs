// Leaving a duel against the computer: straight home, there it waits, also after a reload, and goes on exactly as it was.  node tools/leave.mjs "[[1280,720,1],[390,844,2]]"
import { serve, browser } from './sheet.mjs'; import fs from 'node:fs'; import path from 'node:path';
const s = await serve(), b = await browser(), errs = [], NM = path.resolve('node_modules/three');
for (const [w, h, n] of JSON.parse(process.argv[2])) {
  const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => errs.push(e.message));
  await p.route('https://cdn.jsdelivr.net/npm/three@*/**', (r) => { const f = path.join(NM, new URL(r.request().url()).pathname.replace(/^\/npm\/three@[^/]+/, '')); r.fulfill({ body: fs.readFileSync(f), contentType: 'text/javascript' }); });
  await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game && document.getElementById('load').hidden); await p.evaluate(() => game.begin('Dragon', 'Fish', 3)); await p.waitForTimeout(1500);
  const look = () => p.evaluate(() => JSON.stringify([game.d.turn, game.d.player, game.d.side])), home = () => p.evaluate(() => document.body.classList.contains('choosing')), need = (ok, why) => { console.log(ok ? 'ok  ' : 'FAILED', n, why); if (!ok) errs.push(why); };
  const was = await look(); await p.click('#menu'); await p.click('#quit'); await p.waitForTimeout(300); need(await home(), 'leaving goes home at once'); await p.screenshot({ path: `build/sheets/quit_${n}.png` });
  need(await p.textContent('#play') === 'Continue', 'the start page offers to go on'); await p.click('#all'); need(await p.locator('#decks .waits').getAttribute('data-deck') === 'Dragon', 'the wall shows where a duel waits'); await p.locator('#decks button[aria-pressed=false]').first().click(); need(await p.textContent('#with') === 'Duel', 'another deck starts a new duel'); await p.click('#p-deck [data-back]'); await p.locator('#decks button[data-deck=Dragon]').click(); need(await p.textContent('#with') === 'Continue', 'the deck of the duel brings it back');
  await p.reload(); await p.waitForFunction(() => window.game && document.getElementById('load').hidden); await p.waitForTimeout(300); need(await home() && await p.textContent('#play') === 'Continue', 'after a reload it still waits at home');
  await p.click('#play'); await p.waitForTimeout(800); need(!(await home()) && await look() === was, 'it goes on exactly as it was'); await p.reload(); await p.waitForFunction(() => window.game?.d); await p.waitForTimeout(300); need(!(await home()), 'a reload in the middle of it stays in it'); await p.close();
}
console.log('errors', errs); await b.close(); s.close(); process.exitCode = errs.length ? 1 : 0;

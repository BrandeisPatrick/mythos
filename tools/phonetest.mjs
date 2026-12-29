// Runs the test for a real phone (?phonetest, game/phonetest.js) in seconds: the first screen, the full table, a duel that plays itself, a reload, a crash, a lost
// graphics card, the card at the end. And whether the player's own things stay as they are, and whether nobody meets the test without the switch.
//   node tools/phonetest.mjs [w=844 h=390 dpr=1] [tier=middle] [shots=<folder>]      two to four minutes; the last line says ok
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser, watch } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { w: 844, h: 390, dpr: 1, ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }, s = await serve(), b = await browser(), errs = [], sent = []; let bad = 0;
const ok = (what, yes, more = '') => { console.log(yes ? 'ok  ' : 'BAD ', what, more); if (!yes) { bad++; console.log('FAILED', what); } };
const c = await b.newContext({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +o.dpr, hasTouch: true, isMobile: true, permissions: ['clipboard-read', 'clipboard-write'] });
await c.addInitScript(() => Object.defineProperty(Navigator.prototype, 'webdriver', { get: () => false })); await c.addInitScript(watch); // the game must believe that somebody plays it
const open = async (q) => {
  const p = await c.newPage(); p.asked = []; p.on('pageerror', (e) => errs.push(e.stack.slice(0, 600))); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|404|CONTEXT_LOST|Context Lost/i.test(m.text()) && errs.push(m.text().slice(0, 300)));
  p.on('request', (r) => { p.asked.push(r.url()); if (r.method() !== 'GET') sent.push(`${r.method()} ${r.url()}`); });
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.goto(`${s.url}/index.html${q}`); return p;
};
const shot = async (p, n) => { if (!o.shots) return; fs.mkdirSync(o.shots, { recursive: true }); await p.screenshot({ path: path.join(o.shots, `${o.w}_${n}.png`) }); };
const says = (p, t, ms = 120000) => p.waitForFunction((t) => [...document.querySelectorAll('#pt .bar_')].some((e) => e.textContent.startsWith(t)) && document.querySelector('#pt .cover_')?.hidden !== false, t, { timeout: ms, polling: 100 });
const inside = (p, q) => p.$$eval(q, (l) => l.filter((e) => getComputedStyle(e).display !== 'none').every((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1; }));
// What a player keeps, made up; read again from a page without any script of ours.
const OWN = { 'mythos-tier': JSON.stringify({ gpu: 'mine', tier: 'strong', step: 2, high: 'strong', sure: true }), 'mythos-duel-7': '{"by":"me","names":["Fish","Dragon"]}', 'mythos-deck': 'Fish', 'mythos-hearts': '["Fish"]', 'mythos-won': '{"Dragon":3}', 'mythos-fx': '0' }, url = `?phonetest&quick=1${o.tier ? `&tier=${o.tier}` : ''}`;
const q = await c.newPage(); await q.goto(`${s.url}/tools/none.html`).catch(() => {}); await q.evaluate((own) => { for (const k in own) localStorage.setItem(k, own[k]); }, OWN);
const kept = () => q.evaluate(() => ({ ...localStorage })), state = async () => JSON.parse((await kept()).phonetest ?? 'null'), own = async () => { const l = await kept(); for (const k of Object.keys(l)) if (k.startsWith('phonetest')) delete l[k]; return JSON.stringify(Object.entries(l).sort()) === JSON.stringify(Object.entries(OWN).sort()); };
try {
  let p = await open(url); await p.waitForSelector('#pt .go'); await p.waitForTimeout(1200); await shot(p, '1_start');
  ok('the first screen: all of it is seen, and the button is large enough', await inside(p, '#pt .in > *') && await p.$eval('#pt .go', (e) => e.offsetHeight >= 44)); ok('the game waits for the button', !p.asked.some((u) => /ground\.glb|_web/.test(u)) && !await p.evaluate(() => !!window.game));
  ok('held upright it says so', await p.$eval('#pt .turn', (e) => getComputedStyle(e).display !== 'none') === (+o.h > +o.w));
  await p.click('#pt .go'); await says(p, 'Full table'); const row = await p.evaluate(() => game.world.field.map((l) => l.filter((x) => x?.m).length)); ok('five against five stand there', row.join() === '5,5', row.join()); await p.waitForTimeout(500); await shot(p, '2_table'); ok('the line does not leave the screen', await inside(p, '#pt .bar_'));
  await p.waitForFunction(() => game.world.mode === 'close', null, { timeout: 60000, polling: 50 }).then(async () => { await p.waitForTimeout(+(o.late ?? 300)); await shot(p, '3_fight'); ok('they fight', true); }, () => ok('they fight', false));
  await says(p, 'Duels'); const turn = await p.evaluate(() => JSON.stringify([game.d.names, game.d.turn])); ok('a duel plays itself', await p.waitForFunction((x) => game.log.rows.length > 2 || JSON.stringify([game.d.names, game.d.turn]) !== x, turn, { timeout: 60000 }).then(() => true, () => false)); await shot(p, '4_duel');
  const before = await state(); await p.reload(); await p.waitForFunction(() => window.game && document.querySelector('#pt .bar_'), null, { timeout: 60000 }); await p.waitForTimeout(3000); const after = await state();
  ok('a reload is counted, and the test goes on', after.reloads === 1 && after.crashes === 0 && after.stage !== 'done' && after.time.table >= before.time.table, `${before.stage} to ${after.stage}`); ok('no question in between', !await p.$('#pt .ways_'));
  const cdp = await c.newCDPSession(p); cdp.send('Page.crash').catch(() => {}); await p.waitForEvent('crash', { timeout: 10000 }).catch(() => {}); await p.close().catch(() => {});
  p = await open(url); await p.waitForFunction(() => window.game && document.querySelector('#pt .bar_'), null, { timeout: 60000 }); const third = await state(); ok('a crash is told from a reload', third.reloads === 2 && third.crashes === 1, `${third.reloads} ${third.crashes}`);
  await p.evaluate(() => { const x = window.lose = document.getElementById('view').getContext('webgl2').getExtension('WEBGL_lose_context'); x.loseContext(); setTimeout(() => x.restoreContext(), 600); });
  await p.waitForSelector('#pt .heat', { timeout: 200000 }); const s1 = await state(); await p.waitForTimeout(800); await shot(p, '5_result');
  ok('it ends by itself with all three parts', s1.stage === 'done' && !s1.early && s1.time.again >= 6 && s1.fights > 1, JSON.stringify(s1.time)); ok('a lost graphics card is counted', s1.lost === 1); ok('no fault on the way', s1.errors === 0 && s1.stuck === 0, `${s1.errors} ${s1.stuck}`); ok('the card is shown without the game', !await p.evaluate(() => !!window.game));
  await p.click('#pt .heat button:nth-child(2)'); const code = await p.textContent('#pt code'); ok('the line carries the numbers and the answer', /^PT1\|/.test(code) && /\|A=\d+\/\d+\/\d+ms\/cap\d+@\w+\.\d/.test(code) && /\|B=\d+\//.test(code) && /reloads=2\|crashes=1\|lost=1/.test(code) && /heat=warm$/.test(code), code);
  await p.click('#pt .keys .go'); await p.waitForTimeout(300); ok('Copy copies it', await p.evaluate(() => navigator.clipboard.readText()) === code); await shot(p, '6_answered');
  ok('every key of the card can be reached', await p.evaluate(() => [...document.querySelectorAll('#pt button')].every((e) => { e.scrollIntoView({ block: 'nearest' }); const r = e.getBoundingClientRect(); return e.offsetHeight >= 44 && r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight + 1; })));
  ok("the player's own things are as they were", await own(), Object.keys(await kept()).join(' ')); await p.reload(); await p.waitForSelector('#pt .heat'); ok('after a reload the card is still there', await p.textContent('#pt code') === code);
  await p.click('#pt .keys button:nth-child(2)'); await p.waitForSelector('#pt .ways_'); ok('Again begins anew, and nothing of the test is left', !Object.keys(await kept()).some((k) => k.startsWith('phonetest')));
  await p.click('#pt .go'); await says(p, 'Full table'); await p.waitForTimeout(1500); await p.click('#pt .bar_ button'); await p.waitForSelector('#pt .heat'); ok('stopped early: there is a card all the same', /\|early\|/.test(await p.textContent('#pt code'))); await shot(p, '7_stopped'); await p.close();
  p = await open(''); await p.waitForFunction(() => document.getElementById('load').hidden, null, { timeout: 60000 }); ok('without the switch nothing of it is loaded', !p.asked.some((u) => /phonetest/.test(u)) && await p.evaluate(() => !window.game && !document.getElementById('pt'))); await p.close();
  ok('nothing is sent anywhere', !sent.length, sent.join());
} catch (e) { ok(e.message, false); for (const p of c.pages()) await shot(p, 'failed').catch(() => {}); }
if (errs.length) ok('errors', false, [...new Set(errs)].join('\n')); console.log(bad ? 'FAILED' : 'ok'); process.exitCode = bad ? 1 : 0; await b.close(); s.close();

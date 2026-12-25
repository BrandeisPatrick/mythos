// A duel on a slow line: it must not begin before every file of both decks is on the device, not even when the line breaks in between.
//   node tools/slow.mjs [w=844 h=390 kbit=3000 decks=Kitchen,Bird]
import { serve, browser } from './sheet.mjs'; import fs from 'node:fs'; import path from 'node:path';
const o = Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))), [mine, foe] = (o.decks ?? 'Kitchen,Bird').split(','), w = +(o.w ?? 844), h = +(o.h ?? 390), rate = (+(o.kbit ?? 3000) * 1000) / 8;
const s = await serve(), b = await browser(), NM = path.resolve('node_modules/three'), errs = [], need = (ok, why) => { console.log(ok ? 'ok  ' : 'FAILED', why); if (!ok) errs.push(why); };
const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 }), got = new Set(); p.on('pageerror', (e) => errs.push(e.message)); p.on('requestfinished', (r) => got.add(new URL(r.url()).pathname));
await p.route('https://cdn.jsdelivr.net/npm/three@*/**', (r) => { const f = path.join(NM, new URL(r.request().url()).pathname.replace(/^\/npm\/three@[^/]+/, '')); r.fulfill({ body: fs.readFileSync(f), contentType: 'text/javascript' }); });
await p.addInitScript(() => { localStorage['mythos-gfx'] ??= 'low'; }); const cdp = await p.context().newCDPSession(p); await cdp.send('Network.enable'); const line = (offline) => cdp.send('Network.emulateNetworkConditions', { offline, latency: 80, downloadThroughput: rate, uploadThroughput: rate }); await line(false);
const shot = (n) => p.screenshot({ path: `build/look/slow_${n}_${w}.jpg`, type: 'jpeg', quality: 88 });
const T0 = Date.now(); await p.goto(`${s.url}/index.html`, { waitUntil: 'commit' }); await p.waitForTimeout(2600); await shot('first'); await p.waitForFunction(() => window.game && document.querySelector('#load').hidden, null, { timeout: 60000 }); console.log('start page after', ((Date.now() - T0) / 1000).toFixed(1), 's'); await shot('home');
const t0 = Date.now(); await p.evaluate(([a, c]) => game.begin(a, c, 7, 0, true), [mine, foe]); await p.waitForTimeout(1500); await shot('meet');
await p.click('#ready', { force: true }); await p.waitForTimeout(200); need(await p.isVisible('#meet'), 'a tap does not begin it before everything is here');
await line(true); await p.waitForSelector('#wait:not([hidden])', { timeout: 20000 }); await shot('wait'); need(await p.isVisible('#meet'), 'without a connection it waits and says so'); await line(false);
await p.waitForFunction(() => document.querySelector('#meet').hidden, null, { timeout: 90000 }); const at = ((Date.now() - t0) / 1000).toFixed(1);
const miss = await p.evaluate(() => { const d = game.d; return d.side.flatMap((q) => [...q.hand, ...q.deck, ...q.extra]).filter((c) => c.type === 'monster').map((c) => d.cards[c.slug]).flatMap((c) => [`/assets/monsters/${c.slug}/${c.web}`, `/assets/monsters/${c.slug}/${c.card}`]); });
const gone = [...new Set(miss)].filter((x) => !got.has(x)); need(!gone.length, `all ${new Set(miss).size} files of the monsters are here when it begins (${at} s)${gone.length ? `: ${gone.slice(0, 5)}` : ''}`); await p.waitForTimeout(600); await shot('duel');
const before = got.size; await line(true); const raised = await p.evaluate(async () => { const d = game.d, l = [...new Set(d.side.flatMap((q) => [...q.deck, ...q.extra]).filter((c) => c.type === 'monster').map((c) => c.slug))].slice(-3); const r = game.world.preload(l.map((x) => d.cards[x])); await Promise.race([r.all, new Promise((ok) => setTimeout(ok, 20000))]); return l.map((x) => game.world.stands(x)); });
need(raised.every(Boolean), `with the line cut in the middle of the duel three more monsters still come (${raised})`);
console.log('errors', errs, 'files', before); await b.close(); s.close(); process.exitCode = errs.length ? 1 : 0;

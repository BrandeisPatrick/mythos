// Does a finger get the card it touches? The hand opens and moves under the finger, so every card is touched at three heights, short and longer, closed, open and while the rival plays.
//   node tools/hand.mjs [size=844x390] [notch=1]     about a minute; the 3D picture stands still meanwhile
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { size: '844x390', notch: '', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }, [W, H] = o.size.split('x').map(Number);
const s = await serve(), b = await browser(), errs = []; let fails = 0; const need = (ok, why, more = '') => { if (!ok) fails++; console.log(ok ? 'ok  ' : 'FAILED', o.size, why, more); };
try {
  const c = await b.newContext({ viewport: { width: W, height: H }, hasTouch: true, isMobile: true }), p = await c.newPage(), cdp = await c.newCDPSession(p); p.on('pageerror', (e) => errs.push(e.stack));
  await c.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript(() => { localStorage['mythos-gfx'] = 'low'; }); if (o.notch) await cdp.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: 0, left: 59, right: 59, bottom: 21, topMax: 0, leftMax: 59, rightMax: 59, bottomMax: 21 } });
  await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game && window.load?.over !== false, null, { timeout: 30000 });
  const ids = [700, 701, 702, 703, 704, 705];
  await p.evaluate(() => {
    game.pace = 0.01; game.begin('Dragon', 'Fish', 3); document.getElementById('upright').click(); const d = game.d, A = Object.values(d.cards).filter((x) => x.deck === 'Dragon' && !x.extra && x.role !== 'token').sort((x, y) => x.level - y.level); d.turn = 5; d.player = 0; for (const x of d.side) { x.field.fill(null); x.back.fill(null); }
    d.side[0].hand.splice(0, 9, ...[0, 1, 2, 5].map((i, n) => ({ type: 'monster', slug: A[i % A.length].slug, id: 700 + n })), { type: 'spell', kind: 'mend', id: 704 }, { type: 'spell', kind: 'mirror', id: 705 }); game.draw();
  });
  await p.waitForFunction(() => !game.busy && document.querySelectorAll('#hand button').length === 6, null, { timeout: 20000 }); await p.waitForTimeout(900); await p.evaluate(() => { try { game.world.stop(); } catch {} });
  const T = (type, at) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: at.map(([x, y]) => ({ x, y, id: 1 })) }), wait = (ms) => p.waitForTimeout(ms);
  const box = (id) => p.evaluate((id) => { const r = document.querySelector(`#hand [data-id="${id}"] .card`).getBoundingClientRect(); return { x: r.left + r.width / 2, y0: Math.max(0, r.top), y1: Math.min(innerHeight, r.bottom) }; }, id);
  const got = () => p.evaluate(() => [...document.querySelectorAll('#hand [aria-pressed=true],#hand .seen')].map((e) => +e.dataset.id).filter((x, i, a) => a.indexOf(x) === i)), put = () => p.evaluate(() => { const e = document.querySelector('#hand [aria-pressed=true]'); e?.click(); });
  const touch = async (at, ms) => { await T('touchStart', [at]); await wait(ms); await T('touchEnd', []); await wait(60); }, closed = () => p.waitForFunction(() => !document.getElementById('hand').classList.contains('open')).then(() => wait(280));
  let bad = [];
  for (const ms of [30, 130]) for (const k of [0.15, 0.5, 0.95]) for (const id of ids) { const r = await box(id), at = [r.x, r.y0 + (r.y1 - r.y0) * k]; await touch(at, ms); const g = await got(); if (g.length !== 1 || g[0] !== id) bad.push(`${id} at ${at.map(Math.round)}, ${ms} ms: ${g.join('+') || 'nothing'}`); if (g.length) await put(); await closed(); }
  need(!bad.length, `closed hand: ${36 - bad.length} of 36 touches take the card under the finger`, bad.join('; ')); bad = [];
  { const r = await box(702); await touch([r.x, H - 2], 60); const g = await got(); need(g[0] === 702, 'the last row of the screen still belongs to the hand', `${g}`); if (g.length) await put(); await closed(); }
  for (const [a, z] of [[700, 705], [705, 701], [702, 703], [703, 700], [701, 704]]) { // one is being read, another one is touched where it peeps out
    const r = await box(a); await touch([r.x, (r.y0 + r.y1) / 2], 50); await wait(300); const q = await box(z); await touch([q.x, H - 14 - (o.notch ? 21 : 0)], 50); const g = await got(); if (g.length !== 1 || g[0] !== z) bad.push(`${a} then ${z}: ${g.join('+') || 'nothing'}`); if (g.length) await put(); await closed(); }
  need(!bad.length, 'from the card that is read to another one with one touch', bad.join('; ')); bad = [];
  { // along the open hand
    const r = await box(701), y = (r.y0 + r.y1) / 2; await T('touchStart', [[r.x, y]]); await wait(300); const q = await box(704); for (let i = 1; i <= 12; i++) { await T('touchMove', [[r.x + (q.x - r.x) * i / 12, y]]); await wait(16); } await T('touchEnd', []); await wait(80); const g = await got(); need(g.length === 1 && g[0] === 704, 'sliding along the hand ends on the card under the finger', `${g}`); if (g.length) await put(); await closed(); }
  await p.evaluate(() => { game.d.player = 1; game.draw(); }); await wait(400);
  for (const id of [700, 703, 705]) { const r = await box(id); await touch([r.x, (r.y0 + r.y1) / 2], 60); const g = await got(); if (g[0] !== id) bad.push(`${id}: ${g.join('+') || 'nothing'}`); await touch([W / 2, H * 0.3], 40); await closed().catch(() => bad.push(`${id} stays open`)); }
  need(!bad.length, 'cards are read while the rival plays', bad.join('; '));
} catch (e) { fails++; console.log('FAILED', o.size, e.message); } finally { await b.close(); s.close(); }
console.log('errors', JSON.stringify(errs)); process.exit(fails || errs.length ? 1 : 0);

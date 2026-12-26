// A finger on a phone: drags a card to a zone, an attacker onto its target and onto the rival, taps the empty table.
//   node tools/touch.mjs [w=390 h=760]
import path from 'node:path';
import { serve, browser, watch } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { w: 390, h: 760, ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [], need = (ok, why) => { if (!ok) throw new Error(why); console.log('ok  ', why); };
try {
  const c = await b.newContext({ viewport: { width: +o.w, height: +o.h }, hasTouch: true, isMobile: true }), p = await c.newPage(), cdp = await c.newCDPSession(p);
  await p.addInitScript(watch); p.on('pageerror', (e) => errs.push(e.stack));
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript(() => { localStorage['mythos-cam'] = 'board'; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game, null, { timeout: 20000 });
  // My side: two attackers and small monsters in the hand; the rival: one weak monster.
  const set = async (foes) => { await p.evaluate((foes) => {
    game.pace = 0.01; game.begin('Dragon', 'Fish', 3); document.getElementById('upright').click(); const d = game.d; d.turn = 5; d.player = 0;
    const by = (n) => Object.values(d.cards).filter((c) => c.deck === n && !c.extra && c.role !== 'token').sort((x, y) => x.level - y.level), A = by('Dragon'), m = (c) => ({ id: 900 + Math.random(), slug: c.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 });
    d.side[1].hand.length = d.side[1].deck.length = 0; d.side[1].back.fill(null); d.side.forEach((x) => x.field.fill(null)); d.side[0].field[2] = m(A.at(-1)); if (foes) d.side[1].field[1] = m(by('Fish')[0]);
    d.side[0].hand.splice(0, 9, { type: 'monster', slug: A[0].slug, id: 700 }, { type: 'monster', slug: A.at(-2).slug, id: 701 }, { type: 'spell', kind: 'mend', id: 702 }); for (const x of d.side) x.back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; game.draw();
  }, foes); await p.waitForFunction(() => !document.body.classList.contains('fight') && document.getElementById('f0').children[4].getBoundingClientRect().width > 20, null, { timeout: 20000 }); };
  const at = (q) => p.evaluate((q) => { const r = (typeof q === 'number' ? document.getElementById('f0').children[q] : document.querySelector(q)).getBoundingClientRect(); return [r.x + r.width / 2, (Math.max(0, r.top) + Math.min(innerHeight, r.bottom)) / 2]; }, q); // the middle of what is seen of it
  const tapHand = async (id) => { const [x, y] = await at(`#hand [data-id="${id}"]`); await touch('touchStart', x, y); await p.waitForTimeout(60); await touch('touchEnd'); await p.waitForTimeout(60); }; // a finger, not the middle of a box that lies half below the edge
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y, id: 1 }] });
  const pull = async (from, to, look) => { for (let was = '', now; (now = String(await at(from))) !== was; was = now) await p.waitForTimeout(80); /* the fan of cards has come to rest */ const [a, c] = [await at(from), await at(to)]; await touch('touchStart', ...a); for (let i = 1; i <= 12; i++) { await touch('touchMove', a[0] + ((c[0] - a[0]) * i) / 12, a[1] + ((c[1] - a[1]) * i) / 12); await p.waitForTimeout(12); } if (look) await p.screenshot({ path: path.join(root, `build/sheets/touch_${look}.png`) }); await touch('touchEnd'); await p.waitForTimeout(150); };
  const field = () => p.evaluate(() => game.d.side.map((x) => x.field.map((m) => m && m.slug)));
  await set(true); await pull('#hand [data-id="700"]', 4, 'card');
  need((await field())[0][4], 'a card dragged to the last zone lands there');
  await p.waitForFunction(() => !game.busy); await pull('#hand [data-id="702"]', 1); need(await p.evaluate(() => game.d.side[0].life) === 9000, 'a spell dragged onto the table is played');
  await set(true); await pull('#hand [data-id="701"]', 2); await p.waitForFunction(() => !game.busy); need(await p.evaluate(() => game.d.side[0].field[2]?.id === 701), 'a big monster dragged onto the one given up takes its place');
  await set(true); await pull('#f0 [data-z="2"]', '#f1 [data-z="1"]', 'attack'); await p.waitForFunction(() => !game.busy || game.d.winner !== null); need(!(await field())[1][1] && await p.evaluate(() => game.d.side[1].life < 8000), 'an attacker dragged onto a monster strikes it');
  await set(false); await pull('#f0 [data-z="2"]', '#top'); need(await p.evaluate(() => game.d.side[1].life < 8000), 'an attacker dragged onto the rival strikes directly');
  await set(true); await pull('#hand [data-id="700"]', '#hand [data-id="702"]'); need((await field())[0].filter(Boolean).length === 1, 'a card let go over the hand is not played');
  await p.touchscreen.tap(200, 170); await p.waitForTimeout(400); await tapHand(700); need(await p.evaluate(() => document.querySelectorAll('#acts .act').length === 2 && document.querySelectorAll('#f0 .land').length === 4), 'a tap shows two buttons and four landing zones');
  await p.touchscreen.tap(...(await at('#b0')).map((v, i) => (i ? 170 : 200) || v)); need(await p.evaluate(() => !document.querySelector('#acts .act')), 'a tap on the empty table lets go');
  await tapHand(700); await p.tap('#f0 [data-land="0"]'); need((await field())[0][0], 'a tap on a landing zone summons there');
  { await p.evaluate(() => { game.d.player = 0; game.draw(); }); await p.waitForFunction(() => !game.busy); if (!(await p.evaluate(() => document.querySelector('#hand [aria-pressed=true]')))) await tapHand(701); await p.waitForTimeout(300); // the lifted card and what lies over the hand
    const [name, plate] = await p.evaluate(() => [document.querySelector('#hand [aria-pressed=true] .card').getBoundingClientRect(), document.getElementById('low').getBoundingClientRect()].map((r) => [r.left, r.top, r.right, r.bottom])); need(name[0] >= plate[2] || name[2] <= plate[0] || name[1] >= plate[3] - 1, 'a lifted card is not hidden by the life bar'); }
  // Looking at cards while the other one plays.
  await set(true); await p.evaluate(() => { const d = game.d; d.player = 1; d.side[1].grave.push({ type: 'monster', slug: d.side[1].field[1].slug, id: 801 }, { type: 'spell', kind: 'burn', id: 802 }); d.side[0].back[1] = { type: 'spell', kind: 'mirror', id: 803 }; game.draw(); });
  const shown = () => p.evaluate(() => [document.querySelector('#big .card b')?.textContent ?? '', document.getElementById('lore').textContent, document.querySelectorAll('#acts .act').length].join('|'));
  for (const [q, why] of [['#hand [data-id="701"]', 'a card in the hand'], ['#f1 [data-z="1"]', 'a rival monster'], ['#f0 [data-z="2"]', 'a monster of yours'], ['#b0 .set', 'a set card of yours']]) { await p.touchscreen.tap(200, 170); await p.waitForTimeout(300); if (q.startsWith('#hand')) await tapHand(701); else await p.tap(q); await p.waitForTimeout(80); const r = await shown(); need(/^[^|]+[|][^|]+[|]0$/.test(r), `${why} can be looked at in the rival's turn: ${r}`); await p.screenshot({ path: path.join(root, `build/sheets/look_${why.split(' ')[1]}_${o.w}.png`) }); }
  await p.tap('#life1'); await p.waitForTimeout(150); await p.tap('#backs'); need(await p.evaluate(() => document.querySelectorAll('#cards button').length === 2), 'the graveyard opens'); await p.tap('#cards button:last-child'); need((await shown()).split('|')[1].length > 5, 'a card in it can be looked at'); await p.waitForTimeout(80); await p.screenshot({ path: path.join(root, `build/sheets/look_grave_${o.w}.png`) }); await p.tap('#shut');
  await p.tap('#life1'); need((await shown()).split('|')[1].length > 5, 'the rule of the rival’s deck can be read');
  // The log and the graveyards.
  await p.tap('#life1'); if (await p.isVisible('.yard[data-p="0"]')) { await p.tap('.yard[data-p="0"]'); need(await p.isVisible('#pile') && await p.evaluate(() => document.querySelector('#whose [aria-pressed=true] b').textContent === 'You'), 'a tap on the graveyard on the table opens it'); await p.tap('#whose button:not([aria-pressed=true])'); need(await p.evaluate(() => document.querySelectorAll('#cards button').length === 2), 'one tap changes to the other graveyard'); await p.tap('#shut'); }
  await p.evaluate(() => game.log.note([{ e: 'summon', p: 1, z: 1, hidden: true, slug: 'malleor' }, { e: 'draw', p: 1, card: { type: 'spell', kind: 'burn' } }, { e: 'battle', p: 0, z: 2, target: 1, slug: 'cindermaw', foe: 'gobrilith', pos: 'atk', atk: 2300, against: 1500 }, { e: 'destroy', p: 1, z: 1, slug: 'gobrilith', why: 'battle' }, { e: 'life', p: 1, by: -800, now: 7200 }]));
  await p.tap('#menu'); await p.tap('#book'); const said = await p.evaluate(() => document.getElementById('lines').textContent); need(/Cindermaw/.test(said) && /−800 life/.test(said), 'the log tells of an attack and what came of it'); need(!/Malleor|Ember|drew/.test(said.split('Rival: set')[1]?.split('You:')[0] ?? 'drew'), 'the log keeps the rival’s hidden cards secret');
  await p.tap('#lines .thumb[aria-label^="Gobrilith"]'); need((await shown()).startsWith('Gobrilith'), 'a card in the log can be looked at'); await p.waitForTimeout(80); await p.screenshot({ path: path.join(root, `build/sheets/look_log_${o.w}.png`) }); await p.tap('#log .shut'); need(!(await p.isVisible('#log')), 'the log closes');
  need(!errs.length, 'no errors');
} catch (e) { console.log('FAILED', e.message, [...new Set(errs)].join('\n')); process.exitCode = 1; } finally { await b.close(); s.close(); }

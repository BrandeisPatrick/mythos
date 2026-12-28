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
  await p.addInitScript(() => { localStorage['mythos-cam'] = 'board'; }); await p.goto(`${s.url}/index.html?drawer=0`); /* two taps for a big monster, the way before the drawer; the drawer has a robot of its own */ await p.waitForFunction(() => window.game, null, { timeout: 20000 });
  // My side: two attackers and small monsters in the hand; the rival: one weak monster.
  const set = async (foes) => { await p.evaluate((foes) => {
    game.pace = 0.01; game.begin('Dragon', 'Fish', 3); document.getElementById('upright').click(); const d = game.d; d.turn = 5; d.player = 0;
    const by = (n) => Object.values(d.cards).filter((c) => c.deck === n && !c.extra && c.role !== 'token').sort((x, y) => x.level - y.level), A = by('Dragon'), m = (c) => ({ id: 900 + Math.random(), slug: c.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 });
    d.side[1].hand.length = d.side[1].deck.length = 0; d.side[1].back.fill(null); d.side.forEach((x) => x.field.fill(null)); d.side[0].field[2] = m(A.at(-1)); if (foes) d.side[1].field[1] = m(by('Fish')[0]);
    d.side[0].hand.splice(0, 9, { type: 'monster', slug: A[0].slug, id: 700 }, { type: 'monster', slug: A.at(-2).slug, id: 701 }, { type: 'spell', kind: 'mend', id: 702 }); for (const x of d.side) x.back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; game.draw();
  }, foes); await p.waitForFunction(() => !document.body.dataset.s /* no painting of the pages over the table */ && !document.body.classList.contains('fight') && document.getElementById('f0').children[4].getBoundingClientRect().width > 20, null, { timeout: 20000 }); };
  const at = (q) => p.evaluate((q) => { const r = (typeof q === 'number' ? document.getElementById('f0').children[q] : document.querySelector(q)).getBoundingClientRect(); return [r.x + r.width / 2, (Math.max(0, r.top) + Math.min(innerHeight, r.bottom)) / 2]; }, q); // the middle of what is seen of it
  const frames = () => p.evaluate(() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(ok))))); // three pictures really drawn: on a busy machine 80 ms can pass without one, and what still flies seems to rest
  const tapHand = async (id) => { for (let was = '', now; (now = String(await at(`#hand [data-id="${id}"]`))) !== was; was = now) { await p.waitForTimeout(80); await frames(); } const [x, y] = await at(`#hand [data-id="${id}"]`); await touch('touchStart', x, y); await p.waitForTimeout(60); await touch('touchEnd'); await p.waitForTimeout(60); await frames(); }; // a finger, not the middle of a box that lies half below the edge
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y, id: 1 }] });
  const pull = async (from, to, look) => { for (let was = '', now; (now = String([await at(from), await at(to)])) !== was; was = now) { await p.waitForTimeout(80); await frames(); } /* the fan of cards and the camera have come to rest */ const [a, c] = [await at(from), await at(to)]; await touch('touchStart', ...a); for (let i = 1; i <= 12; i++) { await touch('touchMove', a[0] + ((c[0] - a[0]) * i) / 12, a[1] + ((c[1] - a[1]) * i) / 12); await p.waitForTimeout(12); } if (look) await p.screenshot({ path: path.join(root, `build/sheets/touch_${look}.png`) }); await touch('touchEnd'); await p.waitForTimeout(150); };
  const field = () => p.evaluate(() => game.d.side.map((x) => x.field.map((m) => m && m.slug)));
  await set(true); await pull('#hand [data-id="700"]', 4, 'card');
  need((await field())[0][4], 'a card dragged to the last zone lands there');
  await p.waitForFunction(() => !game.busy); await pull('#hand [data-id="702"]', 1); need(await p.evaluate(() => game.d.side[0].life) === 9000, 'a spell dragged onto the table is played');
  await set(true); await pull('#hand [data-id="701"]', 2); await p.waitForFunction(() => !game.busy); need(await p.evaluate(() => game.d.side[0].field[2]?.id === 701), 'a big monster dragged onto the one given up takes its place');
  await set(true); await pull('#f0 [data-z="2"]', '#f1 [data-z="1"]', 'attack'); await p.waitForFunction(() => !game.busy || game.d.winner !== null); need(!(await field())[1][1] && await p.evaluate(() => game.d.side[1].life < 8000), 'an attacker dragged onto a monster strikes it');
  await set(false); await pull('#f0 [data-z="2"]', '#top'); need(await p.evaluate(() => game.d.side[1].life < 8000), 'an attacker dragged onto the rival strikes directly');
  await set(true); await pull('#hand [data-id="700"]', '#hand [data-id="702"]'); need((await field())[0].filter(Boolean).length === 1, 'a card let go over the hand is not played');
  await p.touchscreen.tap(200, 170); await p.waitForTimeout(400);
  // Measure from the instant the buttons appear. Waiting until the hand has settled misses a jump under a finger.
  await p.evaluate(() => {
    const row = document.getElementById('acts'), watch = new MutationObserver(() => {
      if (!row.querySelector('[data-act=Set]')) return;
      watch.disconnect();
      const record = () => [...row.querySelectorAll('.act')].map((b) => {
        const r = b.getBoundingClientRect(); return [b.dataset.act, Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)];
      });
      const last = performance.now() + 500;
      window.steady = [record()];
      requestAnimationFrame(function sample(t) { window.steady.push(record()); if (t < last) requestAnimationFrame(sample); else window.still = true; });
    });
    watch.observe(row, { childList: true });
  });
  await tapHand(700); need(await p.evaluate(() => [...document.querySelectorAll('#acts .act')].map((b) => b.dataset.act).sort().join() === 'Back,Set,Summon' && document.querySelectorAll('#f0 .land').length === 4), 'a tap shows two moves, the cross and four landing zones');
  await p.waitForFunction(() => window.still);
  need(await p.evaluate(() => window.steady.length > 1 && new Set(window.steady.map((r) => JSON.stringify(r))).size === 1), 'Summon, Set and Back stay where the finger first saw them');
  await p.touchscreen.tap(...(await at('#b0')).map((v, i) => (i ? 170 : 200) || v)); need(await p.evaluate(() => !document.querySelector('#acts .act')), 'a tap on the empty table lets go');
  await tapHand(700); await p.tap('#f0 [data-land="0"]'); need((await field())[0][0], 'a tap on a landing zone summons there');
  { await p.evaluate(() => { game.d.player = 0; game.draw(); }); await p.waitForFunction(() => !game.busy); if (!(await p.evaluate(() => document.querySelector('#hand [aria-pressed=true]')))) await tapHand(701); await p.waitForTimeout(300);
    const clear = async () => {
      const [name, plate] = await p.evaluate(() => [document.querySelector('#hand [aria-pressed=true] .card').getBoundingClientRect(), document.getElementById('low').getBoundingClientRect()].map((r) => [r.left, r.top, r.right, r.bottom])); need(name[0] >= plate[2] || name[2] <= plate[0] || name[1] >= plate[3] - 1, `a lifted card is not hidden by the life bar${name[1] >= plate[3] - 1 ? '' : `: the card ${name.map(Math.round)}, the life ${plate.map(Math.round)}`}`);
    };
    await clear();
    for (let was = '', now; (now = String(await at('#hand [aria-pressed=true] .card'))) !== was; was = now) await p.waitForTimeout(200); // the lifted card, once it has come to rest, and what lies over the hand
    await clear(); }
  { await set(true); await tapHand(701); await p.tap('#acts [data-act=Summon]'); const row = () => p.evaluate((go) => { if (go) document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); const l = [...document.querySelectorAll('#acts > *')].map((e) => e.getBoundingClientRect()), hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2; return [document.querySelector('#acts [data-act=Summon]')?.textContent ?? '', l.some((a, i) => l.slice(i + 1).some((b) => hit(a, b)))]; }, !!row.go);
    const asks = await row(); need(/\?/.test(asks[0]) && !asks[1], `a bad trade is asked about once more: ${asks[0]}`); row.go = true; const calm = await row(); need(/Summon/.test(calm[0]) && !/\?/.test(calm[0]) && !calm[1], 'a touch elsewhere takes the question back, and in the same moment nothing lies over the buttons'); }
  // Looking at cards while the other one plays.
  await set(true); await p.evaluate(() => { const d = game.d; d.player = 1; d.side[1].grave.push({ type: 'monster', slug: d.side[1].field[1].slug, id: 801 }, { type: 'spell', kind: 'burn', id: 802 }); d.side[0].back[1] = { type: 'spell', kind: 'mirror', id: 803 }; game.draw(); });
  const shown = () => p.evaluate(() => [document.querySelector('#big .card b')?.textContent ?? '', document.getElementById('lore').textContent, document.querySelectorAll('#acts .act').length].join('|'));
  for (const [q, why] of [['#hand [data-id="701"]', 'a card in the hand'], ['#f1 [data-z="1"]', 'a rival monster'], ['#f0 [data-z="2"]', 'a monster of yours'], ['#b0 .set', 'a set card of yours']]) { await p.touchscreen.tap(200, 170); await p.waitForTimeout(300); if (q.startsWith('#hand')) await tapHand(701); else await p.tap(q); await p.waitForTimeout(80); const r = await shown(); need(/^[^|]+[|][^|]+[|]0$/.test(r), `${why} can be looked at in the rival's turn: ${r}`); await p.screenshot({ path: path.join(root, `build/sheets/look_${why.split(' ')[1]}_${o.w}.png`) }); }
  const told = (q) => p.evaluate((q) => [...document.querySelectorAll(`:is(.heap,.yard)[data-p="${q}"] span`)].map((e) => { const r = e.getBoundingClientRect(), on = getComputedStyle(e).opacity > 0.9 && r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight; return on ? e.textContent : ''; }).join('|'), q); // the numbers that can be seen on his deck and on his graveyard
  await p.evaluate(() => { game.d.side[1].deck.push(...Array.from({ length: 12 }, (_, i) => ({ type: 'spell', kind: 'burn', id: 830 + i }))); game.draw(); }); await p.waitForFunction(() => !document.body.classList.contains('near'), null, { timeout: 9000 }); await p.waitForTimeout(400); need(await told(1) === '|', `no number on the table unasked: ${await told(1)}`);
  await p.tap('#top'); { let n = ''; for (let i = 0; i < 20 && !/\d\|\d/.test(n); i++) { await p.waitForTimeout(150); n = await told(1); } await p.screenshot({ path: path.join(root, `build/sheets/look_piles_${o.w}.png`) }); need(n === '12|2' || n === '2|12', `a touch on his life shows how many cards lie in his deck and in his graveyard, on the things themselves: ${n}`); } await p.tap('.yard[data-p="1"]'); need(await p.evaluate(() => document.querySelectorAll('#cards button').length === 2), 'the graveyard opens'); await p.tap('#cards button:last-child'); need((await shown()).split('|')[1].length > 5, 'a card in it can be looked at'); await p.waitForTimeout(80); await p.screenshot({ path: path.join(root, `build/sheets/look_grave_${o.w}.png`) }); await p.tap('#shut');
  const tapLife = async () => p.touchscreen.tap(...await at('#life1'));
  await tapLife(); const rule = await shown();
  need(rule.split('|')[1].length > 5, 'the life number opens the rival’s deck rule');
  await tapLife(); need((await shown()).split('|')[1].length === 0, 'the life number closes the same rule');
  await p.tap('#top'); need(await shown() === rule && rule.split('|')[1].length > 5, 'the rule of the rival’s deck can be read');
  // The log and the graveyards.
  await p.tap('#top'); need(await p.isVisible('.yard[data-p="0"]'), 'the home graveyard is visible'); { await p.tap('.yard[data-p="0"]'); need(await p.isVisible('#pile') && await p.evaluate(() => document.querySelector('#whose [aria-pressed=true] b').textContent === 'You'), 'a tap on the graveyard on the table opens it'); await p.tap('#whose button:not([aria-pressed=true])'); need(await p.evaluate(() => document.querySelectorAll('#cards button').length === 2), 'one tap changes to the other graveyard'); await p.tap('#shut'); }
  await p.evaluate(() => game.log.note([{ e: 'summon', p: 1, z: 1, hidden: true, slug: 'malleor' }, { e: 'draw', p: 1, card: { type: 'spell', kind: 'burn' } }, { e: 'battle', p: 0, z: 2, target: 1, slug: 'cindermaw', foe: 'gobrilith', pos: 'atk', atk: 2300, against: 1500 }, { e: 'destroy', p: 1, z: 1, slug: 'gobrilith', why: 'battle' }, { e: 'life', p: 1, by: -800, now: 7200 }]));
  await p.tap('#menu'); await p.tap('#book'); const said = await p.evaluate(() => document.getElementById('lines').textContent); need(/Cindermaw/.test(said) && /−800 life/.test(said), 'the log tells of an attack and what came of it'); need(!/Malleor|Ember|drew/.test(said.split('Rival: set')[1]?.split('You:')[0] ?? 'drew'), 'the log keeps the rival’s hidden cards secret');
  await p.tap('#lines .thumb[aria-label^="Gobrilith"]'); need((await shown()).startsWith('Gobrilith'), 'a card in the log can be looked at'); await p.waitForTimeout(80); await p.screenshot({ path: path.join(root, `build/sheets/look_log_${o.w}.png`) }); await p.tap('#log .shut'); need(!(await p.isVisible('#log')), 'the log closes');
  // The rival strikes and a set card could answer: Pass and Use stand beside it, and nothing that counts is hidden.
  for (const [who, z, traps, how] of [['you', null, [1], 'Pass'], ['a monster of yours', 1, [1], 'Use'], ['you, the card lies in the outermost place', null, [0], 'Pass'], ['you, three cards could answer', null, [0, 1, 3], 'Use']]) {
    await set(true); await p.evaluate(([z, traps]) => { const d = game.d, m = d.side[0].field[2]; d.side[0].field.fill(null); if (z !== null) d.side[0].field[z] = { ...m, slug: d.side[0].hand[0].slug }; for (const [i, q] of traps.entries()) d.side[0].back[q] = { type: 'spell', kind: 'mirror', id: 810 + i }; d.do = () => { delete d.do; d.player = 1; d.turn++; return [{ e: 'turn', p: 1 }, ...d.do({ a: 'attack', z: 1, t: z })]; }; game.act({ a: 'finish' }); }, [z, traps]);
    await p.waitForFunction(() => document.querySelector('#acts.answers [data-act=Use]')); const acts = () => p.evaluate(() => JSON.stringify([...document.querySelectorAll('#acts > *')].map((e) => { const r = e.getBoundingClientRect(); return [e.dataset.act ?? 'words', Math.round(r.left), Math.round(r.top)]; }))); await p.waitForTimeout(400); for (let was = '', now; (now = await acts()) !== was; was = now) await p.waitForTimeout(250);
    const lives = await p.evaluate(() => [0, 1].map((q) => [document.getElementById('life' + q).textContent, String(game.d.side[q].life)])); need(lives.every(([a, b]) => a === b), `both lives are those of this duel, also when the one before was left in the middle of a blow: ${lives.map((x) => x[0]).join(' and ')}`);
    const hides = await p.evaluate(() => { const r = (e, k = 0) => { const q = e.getBoundingClientRect(); return [q.left + q.width * k, q.top, q.right - q.width * k, q.bottom]; }, hit = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 2 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 2, all = [...document.querySelectorAll('#acts > *')], keep = [['your life', r(document.getElementById('low'))], ['his life', r(document.getElementById('top'))], ['the button', r(document.getElementById('end'))], ...[...document.querySelectorAll('#b0 .aim')].map((e) => ['a card that could answer', r(e, 0.12)]), ...[...document.querySelectorAll('#f0 .nums,#f1 .nums')].map((e) => ['a number', r(e)])], out = [];
      for (const [i, e] of all.entries()) { const q = r(e); if (q[0] < 0 || q[1] < 0 || q[2] > innerWidth || q[3] > innerHeight) out.push('off the screen'); for (const [n, k] of keep) if (hit(q, k)) out.push(`${e.dataset.act ?? 'the words'} over ${n}`); for (const x of all.slice(i + 1)) if (hit(q, r(x))) out.push('one over the other'); } return out.join(', '); });
    need(!hides, `the rival strikes ${who}: Pass and Use hide nothing that counts${hides && `: ${hides}`}`); const row = JSON.parse(await acts()); need(row.find((x) => x[0] === 'Pass')[1] < row.find((x) => x[0] === 'Use')[1], 'Pass stands before Use'); if (traps.length > 1) { await p.tap(`#b0 .aim[aria-pressed=false]`); await p.waitForTimeout(200); need(await p.evaluate(() => [...document.querySelectorAll('#b0 .aim')].findIndex((e) => e.getAttribute('aria-pressed') === 'true') === 1), 'a tap on another card that could answer asks about that one'); }
    await p.screenshot({ path: path.join(root, `build/sheets/look_asked_${o.w}_${traps.join('')}${z ?? ''}.png`) }); await p.tap(`#acts [data-act=${how}]`); await p.waitForFunction(() => !document.body.classList.contains('asked')); const left = await p.evaluate(() => game.d.side[0].back.filter((c) => c?.kind === 'mirror').length); need(left === traps.length - (how === 'Use'), how === 'Use' ? 'Use opens it' : 'Pass leaves it where it lies');
  }
  need(!errs.length, 'no errors');
} catch (e) { console.log('FAILED', e.message, [...new Set(errs)].join('\n')); process.exitCode = 1; } finally { await b.close(); s.close(); }

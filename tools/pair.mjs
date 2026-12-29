// Two pages play a whole duel against each other through game/net.js (two tabs, no internet), clicking what players would click.
//   node tools/pair.mjs [trial] [a=Sports b=Kitchen]     trial: Hero against Kitchen, also while their monsters are still being built (tools/trial.mjs)
import path from 'node:path';
import { serve, browser } from './sheet.mjs'; import { index, step as row } from './trial.mjs';

const root = path.resolve(import.meta.dirname, '..'), s = await serve(), b = await browser(), errs = [];
const need = (ok, why) => { if (!ok) throw new Error(why); console.log('ok  ', why); };
const c = await b.newContext({ viewport: { width: 1280, height: 720 } });
await c.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
const trial = process.argv.includes('trial'), arg = (k) => process.argv.find((x) => x.startsWith(`${k}=`))?.slice(2), two = trial ? ['Hero', 'Kitchen'] : arg('a') && arg('b') ? [arg('a'), arg('b')] : null; if (trial) await c.route('**/assets/monsters/index.json', (r) => r.fulfill({ body: JSON.stringify(index), contentType: 'application/json' }));
const open = async (hash = '') => { const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message)); await p.goto(`${s.url}/index.html?net=local${hash}`); await p.waitForFunction(() => window.game, null, { timeout: 20000 }); await p.evaluate(() => { game.pace = 0.01; game.fast = true; }); return p; };
// One sensible click, as in tools/play.mjs.
const step = () => {
  const q = (x) => [...document.querySelectorAll(x)], btn = (t) => q('#acts button').find((x) => x.dataset.act === t), own = q('#f0 button'), aim = q('#f1 .aim'), hand = q('#hand button:not(.no)').filter((x) => game.d.makes('make').length || game.d.side[game.me].hand.find((c) => c.id === +x.dataset.id)?.kind !== 'make');
  if (game.d.winner !== null) return 'done'; if (btn('Pass')) { btn('Pass').click(); return 'click'; } // a set card may answer, also when it is not your turn
  if (game.busy || game.d.player !== game.me) return 'wait';
  const k = game.d.check(); window.same = window.was === k ? window.same + 1 : 0; window.was = k; if (window.same > 12 && !q('#hand .give').length) { document.querySelector('#end').click(); return 'click'; } // a card that leads nowhere
  const box = document.querySelector('#drawer:not([hidden])'); if (box) { (box.querySelector('.dkey.full') ?? document.querySelector('#hand .may:not([aria-pressed=true]),#f0 .may:not([aria-pressed=true])') ?? box.querySelector('.dkey[data-act=Summon]') ?? box.querySelector('.dkey[data-act=Back]')).click(); return 'make'; } // the drawer proposes who pays
  const ace = game.d.hails().length && !document.querySelector('#calls .called') && document.querySelector('.beside[data-k=extra][data-p="0"]'); if (ace) { ace.click(); return 'click'; } // it glows beside the deck: a tap shows it large, the next one calls it
  const verb = ['F Summon','S Summon','X Summon','R Summon'].map(btn).find(Boolean), called = q('#calls .ok'); if (called.length || verb) { (called.length ? verb ?? called.at(-1) : verb).click(); return 'make'; } if (q('#calls .called').length) { btn('Back').click(); return 'click'; }
  const give = q('#hand .give:not([aria-pressed=true])')[0] ?? (!btn('Attack') && btn('Back') ? q('#f1 .aim,#b1 .aim,.beside.aim')[0] : null) ?? own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'); // a card that is given, what a card hits, a monster that is given up
  (give ?? btn(game.d.turn % 5 === 4 ? 'Set' : 'Summon') ?? btn('Play') ?? btn('Power') ?? btn('Wind') ?? btn('Set') ?? (game.d.phase === 'main' ? hand.at(-1) : null) ?? aim[0] ?? btn('Attack') ?? own.find((x) => x.classList.contains('can')) ?? document.querySelector('#end')).click();
  return 'click';
};
try {
  const A = await open(); await A.evaluate((n) => game.take(n ?? game.lobby.decks[0]), two?.[0]); await A.click('#friend'); need(await A.evaluate(() => document.getElementById('code').textContent.length === 5 && document.querySelectorAll('#qr path').length === 1), 'one tap makes the room, its link and its picture');
  const code = await A.textContent('#code'); await A.waitForTimeout(300); await A.screenshot({ path: path.join(root, 'build/sheets/pair_room.png') });
  const says = (p, id, x) => p.waitForFunction(([id, x]) => document.getElementById(id).textContent.includes(x), [id, x], { timeout: 15000 });
  { const p = await open(`#room-${code}`); await says(A, 'waits', 'choosing a deck'); await says(p, 'guest', 'is waiting for you'); need(await p.evaluate(() => document.querySelector('#play .mug img')?.src.includes('look3')), 'the friend sees who invites, the host sees that he is there'); await p.close(); await says(A, 'waits', 'has left'); need(true, 'the host sees that he has left'); }
  { const p = await open('#room-AAAAA'); await says(p, 'guest', 'not here yet'); await p.click('#friend'); need(await p.evaluate(() => document.getElementById('guest').hidden && !location.hash), 'an invitation nobody answers can be put away'); await p.close(); }
  const B = await open(`#room-${code}`); await B.evaluate((n) => game.take(n ?? game.lobby.decks[2]), two?.[1]); await B.click('#play');
  for (const p of [A, B]) await p.waitForFunction(() => game.d && !document.body.classList.contains('choosing'), null, { timeout: 8000 });
  for (const p of [A, B]) await p.evaluate(() => document.getElementById('ready').click());
  need(await A.evaluate(() => game.me) === 0 && await B.evaluate(() => game.me) === 1, `both are in the duel, room ${code}`);
  let n = 0, brought = 0; const click = trial ? row : step; for (; n < 900; n++) { const r = [await A.evaluate(click), await B.evaluate(click)]; brought += r.filter((x) => x === 'make' || x === 'swap').length; if (r.every((x) => x === 'done')) break; if (r.every((x) => x === 'wait' || x === 'done')) await new Promise((ok) => setTimeout(ok, 25)); }
  const [x, y] = [await A.evaluate(() => [game.d.winner, game.d.check(), game.d.turn]), await B.evaluate(() => [game.d.winner, game.d.check(), game.d.turn])];
  need(x[0] !== null && x.join() === y.join(), `the duel ended the same on both pages: side ${x[0]} won in turn ${x[2]}`); if (trial) need(brought > 0, `${brought} times something was brought from beside the deck, or swapped`);
  await A.waitForFunction(() => !document.getElementById('over').hidden); await B.waitForFunction(() => !document.getElementById('over').hidden);
  const t = [await A.textContent('#over h2'), await B.textContent('#over h2')]; need(t.sort().join() === 'Defeat,Victory', 'one sees Victory, the other Defeat');
  const seed = await A.evaluate(() => game.d.seed); await A.click('#again'); await B.waitForFunction(() => document.getElementById('again').classList.contains('lit'), null, { timeout: 5000 });
  need(await A.isDisabled('#again') && await A.textContent('#again') === 'Waiting', 'a rematch: one asks, the button of the other lights up'); await B.click('#again');
  for (const p of [A, B]) await p.waitForFunction((k) => game.d.seed !== k && game.d.winner === null && document.getElementById('over').hidden, seed, { timeout: 8000 });
  const h = () => [game.d.seed, game.d.player, game.d.check(), game.d.me && document.querySelectorAll('#hand button').length > 3].join();
  let same = false; for (let i = 0; i < 50 && !(same = await A.evaluate(h) === await B.evaluate(h)); i++) await A.waitForTimeout(100); // a deck that begins with a question answers it first
  need(same, 'the next duel starts the same on both pages');
  await A.goBack(); need(await A.evaluate(() => !document.getElementById('sure').hidden && !document.body.classList.contains('choosing')), 'the back button asks before it leaves'); await A.goBack(); need(await A.evaluate(() => document.getElementById('sure').hidden && !!game.d), 'back once more goes on with the duel');
  need(!errs.length, 'no errors');
} catch (e) { console.log('FAILED', e.message, [...new Set(errs)].join('\n')); process.exitCode = 1; } finally { await b.close(); s.close(); }

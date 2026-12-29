// Plays the game in a headless browser by clicking what a player would click.
//   node tools/play.mjs duel [w=1280 h=720]     whole duels on the table, without battle scenes, checking the page against the rules
//   node tools/play.mjs duel duels=0 each=3 [part=0/4]   every deck against three others, to the end
//   node tools/play.mjs battle [w= h= guard=1]  one battle scene, with pictures; guard: against a monster in defence
//   node tools/play.mjs vfx [only=a,b]          the elements: six moments of an entrance and a blow
//   node tools/play.mjs every [only=a,b]        every monster strikes from both sides; pictures at the moment of the hit
// index=<file> swaps in another monster list for testing.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser, watch } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [mode = 'duel', ...rest] = process.argv.slice(2);
const o = { w: 1280, h: 720, duels: 2, seed: 7, ...Object.fromEntries(rest.map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [];
const p = await b.newPage({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +(o.dpr ?? 1) });
const shot = async (n) => { const f = path.join(root, 'build/sheets', `game_${o.w}_${n}.png`); fs.mkdirSync(path.dirname(f), { recursive: true }); await p.screenshot({ path: f }); console.log(f); };
const need = (ok, why) => { if (!ok) throw new Error(why); };
try {
  await p.addInitScript(watch); p.on('pageerror', (e) => errs.push(e.message));
  p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|404/.test(m.text()) && errs.push(m.text()));
  p.on('response', (r) => r.status() === 404 && errs.push('missing ' + new URL(r.url()).pathname));
  await p.route('https://**/*', (r) => {
    const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/);
    return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort();
  });
  if (o.index) await p.route('**/assets/monsters/index.json', (r) => r.fulfill({ path: path.resolve(root, o.index), contentType: 'application/json' }));
  await p.goto(`${s.url}/index.html`);
  await p.waitForFunction(() => window.game, null, { timeout: 15000 });
  await shot('decks');
  await p.click('#all'); const names = await p.$$eval('#decks [data-deck]', (l) => l.map((x) => x.dataset.deck));
  await p.click('#decks button'); await p.click('#with'); await p.evaluate(() => document.getElementById('ready').click());
  const idle = () => p.waitForFunction(() => !game.busy || game.d.winner !== null, null, { timeout: 40000, polling: 30 });
  const wide = await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#end,#mat,#info')].every((e) => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1; }));
  need(wide, 'something is off the screen');
  if (mode === 'duel') {
    await p.evaluate(() => { game.pace = 0.01; game.fast = true; });
    const decks = await p.evaluate(() => [...new Set(Object.values(game.d.cards).map((c) => c.deck))]), pairs = [...Array(+o.duels).fill([names[0], names.at(-1)]), ...(o.decks ? decks.map((x, i) => [x, decks[(i + 7) % decks.length]]) : []), ...(o.each ? decks.flatMap((x, i) => [5, 11, 17].slice(0, +o.each).map((k) => [x, decks[(i + k) % decks.length]])) : [])].filter((_, i) => !o.part || i % +o.part.split('/')[1] === +o.part.split('/')[0]); // each=3: every deck plays three others to the end; decks=1: afterwards the opening turns of every deck
    for (let n = 0; n < pairs.length; n++) {
      const whole = n < +o.duels || !!o.each; await p.evaluate(([a, b, q]) => game.begin(a, b, q), [...pairs[n], +o.seed + n]);
      const did = {};
      for (let i = 0; i < (whole ? 400 : 45); i++) {
        await idle();
        if (await p.evaluate(() => game.d.winner !== null)) break;
        // Read the screen, then click one sensible thing.
        const act = await p.evaluate(() => {
          const q = (x) => document.querySelector(x), go = (e, n) => { e.click(); return n; }, btn = (t) => [...document.querySelectorAll('#acts button')].find((x) => x.dataset.act === t);
          const offer = document.querySelector('#pile.elect:not([hidden]) #cards button'); if (offer) { offer.click(); return 'draft'; }
          const own = [...document.querySelectorAll('#f0 button')], aim = [...document.querySelectorAll('#f1 .aim')];
          const give = document.querySelector('#hand .give:not([aria-pressed=true])'); if (give) return go(give, 'give'); // paid with a card, or more than six in the hand
          const hit = !btn('Attack') && document.querySelector('#acts [data-act=Back]') && document.querySelector('#f1 .aim,#b1 .aim,.beside.aim'); if (hit) return go(hit, 'hit');
          const free = own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'); if (free) return go(free, 'choose'); // a fusion with only one possible pair has both chosen already
          if (btn('Summon')) return go(btn(game.d.turn % 5 === 4 ? 'Set' : 'Summon'), 'summon');
          { const on = btn('Snap') ?? btn('Stack'); if (on) return go(on, 'dock'); }
          const box = q('#drawer:not([hidden])'), gives = box && !box.querySelector('.dkey.full') && q('#hand .may:not([aria-pressed=true]),#f0 .may:not([aria-pressed=true])'); if (gives) return go(gives, 'choose'); if (box) return go(box.querySelector('.dkey.full') ?? box.querySelector('.dkey[data-act=Summon]') ?? box.querySelector('.dkey.can[data-act=Set]') ?? box.querySelector('.dkey[data-act=Back]'), box.querySelector('.dkey.full') ? 'pay' : 'shut'); // the drawer proposes who pays
          const ace = game.d.hails().length && !document.querySelector('#calls .called') && document.querySelector('.beside[data-k=extra][data-p="0"]'); if (ace) { ace.click(); return 'ace'; } // it glows beside the deck: a tap shows it large, the next one calls it
          const verb = ['Cook', 'Tie', 'Bond', 'Change', 'Sunrise', 'Bloom', 'Wake', 'Write', 'Unseal', 'Feed'].map(btn).find(Boolean), called = [...document.querySelectorAll('#calls .ok')]; if (called.length) return go(verb ?? called.at(-1), 'call'); if (verb) return go(verb, 'fan'); if (document.querySelector('#calls .called')) return go(btn('Back'), 'back');
          if (btn('Play')) return go(btn('Play'), 'play');
          if (btn('Power')) return go(btn('Power'), 'power');
          if (btn('Wind') && !btn('Summon')) return go(btn('Wind'), 'wind');
          if (btn('Set')) return go(btn('Set'), 'set');
          const empty = !game.d.makes('make').length, hand = [...document.querySelectorAll('#hand button:not(.no)')].filter((x) => !empty || game.d.me.hand.find((c) => c.id === +x.dataset.id)?.kind !== 'make'); // a card that has nothing to call yet stays
          if (game.d.phase === 'main' && hand.length) return go(hand.at(-1), 'hand');
          if (aim.length) return go(aim[0], 'attack');
          if (btn('Attack')) return go(btn('Attack'), 'direct');
          const can = own.find((x) => x.classList.contains('can'));
          if (can) return go(can, 'ready');
          return go(q('#end'), 'end');
        });
        did[act] = (did[act] ?? 0) + 1;
        if (n === 0 && i === 25) await shot('table');
      }
      if (!whole) { console.log('deck', pairs[n].join(' against '), 'turn', await p.evaluate(() => game.d.turn), JSON.stringify(did)); continue; }
      need(await p.evaluate(() => game.d.winner !== null), 'the duel did not end: ' + JSON.stringify(did));
      await p.waitForFunction(() => !document.getElementById('over').hidden, null, { timeout: 5000, polling: 50 });
      const r = await p.evaluate(() => ({ winner: game.d.winner, turn: game.d.turn, life: game.d.side.map((x) => x.life), shown: ['life0', 'life1'].map((x) => +document.getElementById(x).textContent), over: !document.getElementById('over').hidden }));
      need(r.life.join() === r.shown.join(), `the screen shows ${r.shown}, the rules say ${r.life}`);
      console.log('duel', n + 1, pairs[n].join(' against '), JSON.stringify({ ...r, ...did }));
    }
    await shot('over');
  } else if (mode === 'vfx') {
    // The elements: six moments of an entrance and a blow for each monster (only=a,b), build/sheets/game_<w>_vfx_<slug>_<0-5>.png
    const all = await p.evaluate(() => Object.values(game.d.cards).map((c) => c.slug)), list = o.only ? o.only.split(',') : all;
    await p.evaluate(() => { game.pace = 0.01; game.world.stop(); });
    for (const slug of list) {
      await p.evaluate(async ([a, b, g]) => {
        const w = game.world, c = game.d.cards, m = (slug) => ({ id: Math.random(), slug, pos: 'atk', hidden: false }), none = () => [null, null, null, null, null], f = [none(), none()], set = () => w.sync({ side: f.map((x) => ({ field: x, back: none() })), cards: c });
        document.body.classList.remove('choosing'); await w.setGround(g); set(); await w.go(1.2, 0.1); f[1][1] = m(b); set(); await w.field[1][1].body; await w.go(2, 0.1);
        await w.preload([c[a]]); f[0][2] = m(a); set(); await w.field[0][2].body; window.go = w.present(0, 2, true); w.camera; await w.go(0.35, 0.03); w.draw();
      }, [slug, all[(all.indexOf(slug) + 5) % all.length], o.ground ?? 'arena']);
      await shot(`vfx_${slug}_0`);
      for (const [i, t] of [[1, 0.4], [2, 0.5]]) { await p.evaluate(async (t) => { await game.world.go(t, 0.03); game.world.draw(); }, t); await shot(`vfx_${slug}_${i}`); }
      await p.evaluate(async () => { const w = game.world; await w.go(3, 0.05); window.hit = false; window.f = w.fight([0, 2], [1, 1], { fall: ['b'], close: true, onHit: () => { window.hit = true; } }); const h = w.field[0][2].m.card.clips.attack.hit; for (let i = 0; i < 300 && w.field[0][2].m.now !== w.field[0][2].m.clips.attack; i++) await w.go(0.03, 0.03); await w.go(h - 0.12, 0.03); w.draw(); });
      await shot(`vfx_${slug}_3`);
      await p.evaluate(async () => { const w = game.world; for (let i = 0; i < 300 && !window.hit; i++) await w.go(0.03, 0.03); await w.go(0.09, 0.03); w.draw(); });
      await shot(`vfx_${slug}_4`);
      await p.evaluate(async () => { await game.world.go(0.35, 0.03); game.world.draw(); }); await shot(`vfx_${slug}_5`);
      await p.evaluate(async () => { await game.world.go(4, 0.1); });
    }
  } else if (mode === 'every') {
    // Each monster arrives and strikes the next one along; pictures of the entrance and of the hit.
    const all = await p.evaluate(() => Object.values(game.d.cards).map((c) => c.slug)), list = o.only ? o.only.split(',') : all;
    await p.evaluate(() => { game.pace = 0.01; game.world.stop(); });
    for (const slug of list) {
      const other = all[(all.indexOf(slug) + 5) % all.length];
      await p.evaluate(async ([a, b, g, guard]) => {
        const w = game.world, c = game.d.cards, m = (slug, pos = 'atk') => ({ id: Math.random(), slug, pos, hidden: false }), none = () => [null, null, null, null, null], f = [none(), none()];
        document.body.classList.remove('choosing'); await w.setGround(g);
        w.sync({ side: f.map((x) => ({ field: x, back: none() })), cards: c }); await w.go(1.2, 0.1);
        f[0][2] = m(a); f[1][1] = m(b, guard ? 'def' : 'atk'); w.sync({ side: f.map((x) => ({ field: x, back: none() })), cards: c });
        await Promise.all([w.field[0][2].body, w.field[1][1].body]); const go = w.present(0, 2, true); await w.go(1, 0.05); w.draw(); window.go = go;
      }, [slug, other, o.ground ?? 'arena', !!o.guard]);
      await shot(`every_${slug}_summon`);
      await p.evaluate(async (guard) => { const w = game.world; await w.go(2.5, 0.05); let hit = false; const f = w.fight([0, 2], [1, 1], { fall: guard ? [] : ['b'], close: true, onHit: () => { hit = true; } }); for (let i = 0; i < 300 && !hit; i++) await w.go(0.05, 0.05); await w.go(0.05, 0.05); w.draw(); window.f = f; }, !!o.guard);
      await shot(`every_${slug}_hit`);
      await p.evaluate(async () => { await game.world.go(4, 0.1); });
    }
  } else {
    // A set position on the table: both sides filled, one attack.
    await p.evaluate(async ([a, b, g]) => {
      game.pace = 0.01; game.begin(a, b, 3); const w = game.world; w.stop(); const d = game.d; d.turn = 3; d.player = 0;
      const by = (n) => Object.values(d.cards).filter((c) => c.deck === n).sort((x, y) => x.level - y.level), m = (c, o) => ({ id: 900 + Math.random(), slug: c.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, ...o });
      const A = by(a), B = by(b), f0 = d.side[0].field, f1 = d.side[1].field;
      f0[0] = m(A[0]); f0[1] = m(A[1]); f0[2] = m(A.at(-1)); f0[3] = m(A[2], { pos: 'def' }); f1[0] = m(B[0]); f1[1] = m(B[1], { pos: 'def' }); f1[2] = m(B.at(-1)); f1[3] = m(B[2], { hidden: true, pos: 'def' }); d.side[1].back[2] = { kind: 'pit' };
      if (g) await w.setGround(g);
      game.draw(); await Promise.all(w.field.flat().filter(Boolean).map((s) => s.body)); await w.go(2.5, 0.05); w.draw(); game.draw();
    }, [o.a ?? names[0], o.b ?? names.at(-1), o.ground]);
    await shot(`board_${o.ground ?? 'own'}`);
  }
  need(!errs.length, 'errors');
  console.log('ok');
} catch (e) { console.log('FAILED', e.message, '\n' + [...new Set(errs)].join('\n')); process.exitCode = 1; await shot('failed').catch(() => {}); } finally { await b.close(); s.close(); }

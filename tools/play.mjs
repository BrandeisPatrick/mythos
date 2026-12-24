// Plays the game in a headless browser by clicking what a player would click.
//   node tools/play.mjs duel [w=1280 h=720]     whole duels on the table, without battle scenes, checking the page against the rules
//   node tools/play.mjs battle [w= h= guard=1]  one battle scene, with pictures; guard: against a monster in defence
//   node tools/play.mjs every [only=a,b]        every monster strikes from both sides; pictures at the moment of the hit
// index=<file> swaps in another monster list for testing.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), [mode = 'duel', ...rest] = process.argv.slice(2);
const o = { w: 1280, h: 720, duels: 2, seed: 7, ...Object.fromEntries(rest.map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [];
const p = await b.newPage({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +(o.dpr ?? 1) });
const shot = async (n) => { const f = path.join(root, 'build/sheets', `game_${o.w}_${n}.png`); fs.mkdirSync(path.dirname(f), { recursive: true }); await p.screenshot({ path: f }); console.log(f); };
const need = (ok, why) => { if (!ok) throw new Error(why); };
try {
  p.on('pageerror', (e) => errs.push(e.message));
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
  const names = await p.$$eval('#decks button b', (l) => l.map((x) => x.textContent));
  await p.click('#decks button');
  const idle = () => p.waitForFunction(() => !game.busy || game.d.winner !== null, null, { timeout: 40000, polling: 30 });
  const wide = await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#end,#mat,#info')].every((e) => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1; }));
  need(wide, 'something is off the screen');
  if (mode === 'duel') {
    await p.evaluate(() => { game.pace = 0.01; game.fast = true; });
    for (let n = 0; n < +o.duels; n++) {
      await p.evaluate(([a, b, q]) => game.begin(a, b, q), [names[0], names.at(-1), +o.seed + n]);
      const did = {};
      for (let i = 0; i < 400; i++) {
        await idle();
        if (await p.evaluate(() => game.d.winner !== null)) break;
        // Read the screen, then click one sensible thing.
        const act = await p.evaluate(() => {
          const q = (x) => document.querySelector(x), go = (e, n) => { e.click(); return n; }, btn = (t) => [...document.querySelectorAll('#acts button')].find((x) => x.textContent === t);
          const own = [...document.querySelectorAll('#f0 button')], aim = [...document.querySelectorAll('#f1 .aim')];
          if (own.some((x) => x.classList.contains('aim'))) return go(own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'), 'choose');
          if (btn('Summon')) return go(btn(game.d.turn % 5 === 4 ? 'Set' : 'Summon'), 'summon');
          if (btn('Play')) return go(btn('Play'), 'play');
          if (btn('Set')) return go(btn('Set'), 'set');
          const hand = [...document.querySelectorAll('#hand button:not(.no)')];
          if (game.d.phase === 'main' && hand.length) return go(hand.at(-1), 'hand');
          if (btn('Attack')) return go(btn('Attack'), 'direct');
          if (aim.length) return go(aim[0], 'attack');
          const can = own.find((x) => x.classList.contains('can'));
          if (can) return go(can, 'ready');
          return go(q('#end'), 'end');
        });
        did[act] = (did[act] ?? 0) + 1;
        if (n === 0 && i === 25) await shot('table');
      }
      need(await p.evaluate(() => game.d.winner !== null), 'the duel did not end: ' + JSON.stringify(did));
      await p.waitForFunction(() => !document.getElementById('over').hidden, null, { timeout: 5000, polling: 50 });
      const r = await p.evaluate(() => ({ winner: game.d.winner, turn: game.d.turn, life: game.d.side.map((x) => x.life), shown: ['life0', 'life1'].map((x) => +document.getElementById(x).textContent), over: !document.getElementById('over').hidden }));
      need(r.life.join() === r.shown.join(), `the screen shows ${r.shown}, the rules say ${r.life}`);
      console.log('duel', n + 1, JSON.stringify({ ...r, ...did }));
    }
    await shot('over');
  } else if (mode === 'every') {
    // Straight to the stage: each monster attacks the next one along, first from your side and then from the rival's.
    const all = await p.evaluate(async () => {
      const { createStage } = await import('/viewer/topdown.js');
      window.cards = (await (await fetch('assets/monsters/index.json')).json()).filter((c) => c.battle);
      document.getElementById('start').hidden = true; document.body.classList.remove('choosing'); document.body.classList.add('fight');
      window.stage = createStage(document.getElementById('view')); stage.run();
      return cards.map((c) => c.slug);
    });
    const list = o.only ? o.only.split(',') : all;
    for (const slug of list) for (const who of ['you', 'foe']) {
      await p.evaluate(async ([slug, who, guard]) => {
        const i = cards.findIndex((c) => c.slug === slug), a = cards[i], t = cards[(i + 4) % cards.length], T = who === 'you' ? 'foe' : 'you';
        await stage.place(who === 'you' ? a : t, who === 'you' ? t : a, who);
        stage.run();
        await new Promise((ok) => { stage.fight({ who, guard, fall: guard ? [] : [T], onHit: () => setTimeout(() => { stage.stop(); ok(); }, 90) }); });
      }, [slug, who, !!o.guard]);
      await shot(`every_${slug}_${who}`);
      await p.evaluate(() => { stage.run(); stage.skip(); });
    }
  } else {
    // A set position: a strong monster of yours, a defender and a weak one opposite.
    await p.evaluate(([a, b]) => {
      game.begin(a, b, 3); const d = game.d; d.turn = 3; d.player = 0; game.pace = 0.5;
      const by = (n) => Object.values(d.cards).filter((c) => c.deck === n).sort((x, y) => x.level - y.level), m = (c, o) => ({ id: 900 + Math.random(), slug: c.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, ...o });
      const A = by(a), B = by(b);
      d.side[0].field[2] = m(A[1]); d.side[0].field[1] = m(A[0]); d.side[0].field[3] = m(A[0], { pos: 'def' }); d.side[1].field[2] = m(B[0]); d.side[1].field[1] = m(B[2], { pos: 'def', hidden: true }); game.draw();
    }, [names[0], names.at(-1)]);
    await p.click('#f0 button[data-z="2"]'); await shot('aim');
    await p.click(`#f1 button[data-z="${o.guard ? 1 : 2}"]`);
    await p.waitForFunction(() => document.body.classList.contains('fight'), null, { timeout: 30000, polling: 30 });
    if (o.guard) { await p.waitForFunction(() => game.stage.side.foe?.clip === 'defend', null, { timeout: 40000, polling: 30 }); await p.waitForTimeout(+o.guard); }
    else await p.waitForFunction(() => document.getElementById('harm').textContent, null, { timeout: 40000, polling: 30 });
    await shot('battle');
    await p.click('#skip'); await idle(); await shot('after');
  }
  need(!errs.length, 'errors');
  console.log('ok');
} catch (e) { console.log('FAILED', e.message, '\n' + [...new Set(errs)].join('\n')); process.exitCode = 1; await shot('failed').catch(() => {}); } finally { await b.close(); s.close(); }

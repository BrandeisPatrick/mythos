// A saved duel with a clock that has run to seven and a wrapped monster: are they there after a reload? Also takes the phone pictures of the table.
import path from 'node:path';
import { serve, browser } from './sheet.mjs'; import { stacked } from './middle.mjs';
const [w, h, dpr] = process.argv.slice(2).map(Number);
const s = await serve(), b = await browser(), root = process.cwd(), errs = [];
const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, hasTouch: w < 1000 }), p = await c.newPage();
p.on('pageerror', (e) => errs.push(e.stack.slice(0, 400)));
await p.route('https://**/*', (r) => {
  const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/);
  return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort();
});
const open = async () => { await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game); };
await open();
await p.evaluate(() => {
  game.begin('Egypt', 'Clockwork', 3, 0);
  game.world.stop();
  const d = game.d, by = (n) => Object.values(d.cards).filter((x) => x.deck === n).sort((x, y) => x.level - y.level);
  const m = (x, o) => ({ id: 900 + Math.floor(Math.random() * 1e6), slug: x.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, dash: 0, ...o });
  d.turn = 7;
  d.side[1].count = 7; d.side[1].tomb[4] = by('Clockwork')[1].slug;
  d.side[1].field[2] = m(by('Clockwork')[0], { pos: 'def' });
  d.side[1].field[1] = m(by('Clockwork')[3], { pos: 'def' });
  d.side[0].field[2] = m(by('Egypt')[3]);
  d.side[0].field[1] = m(by('Egypt').at(-2));
  d.player = 0;
  game.draw();
  const o = { names: ['Egypt', 'Clockwork'], arena: 'Egypt' };
  for (const k of ['side', 'turn', 'player', 'phase', 'winner', 'ids', 'called', 'studied', 'rolls']) o[k] = d[k];
  sessionStorage['mythos-duel-7'] = localStorage['mythos-duel-7'] = JSON.stringify(o);
});
console.log('saved', await p.evaluate(() => Object.keys(localStorage).join(' ')));
await open();
await p.waitForTimeout(500);
if (await p.isVisible('#upright')) await p.click('#upright');
await p.waitForFunction(() => window.game.d, null, { timeout: 60000, polling: 100 });
await p.evaluate(async () => {
  const w = game.world;
  w.stop();
  await Promise.all(w.field.flat().filter(Boolean).map((x) => x.body));
  await w.go(5, 0.05);
  game.draw();
  await new Promise((ok) => setTimeout(ok, 700));
  await w.go(1, 0.05);
  w.draw();
});
await p.screenshot({ path: `build/look/resume_${w}.png` }); { const x = await p.evaluate(() => [game.world.relics.find((r) => r?.deck === 'Clockwork')?.lit, game.world.field[1][4]?.id, game.d.side[1].tomb.filter(Boolean).length].join(' ')); if (!/^7 tomb \S.* 1$/.test(x)) errs.push(`after the reload: ${x}`); }
{ // the same with an ace that carries whom it took in
  const took = await stacked(p, 'Fish', 'Candy'), side = () => p.evaluate(() => JSON.stringify(game.d.side)), was = await side(); await open(); await p.waitForFunction(() => window.game.d, null, { timeout: 60000, polling: 100 }); await p.waitForTimeout(800); if (await p.isVisible('#upright')) await p.click('#upright');
  if (!took || (await side()) !== was) errs.push(`the duel of a deck that stacks is another one after the reload: ${took}`); const x = await p.evaluate(() => { const z = game.d.side[0].field.findIndex((m) => m?.slug === 'megalorn'); return z >= 0 && !!game.world.field[0][z]; }); if (!x) errs.push('Megalorn does not stand on the table after the reload'); await p.screenshot({ path: `build/look/resume_stack_${w}.png` }); if (!errs.length) console.log('ok   Megalorn is back with', took);
}
console.log(errs.join('\n') || 'ok');
await b.close();
s.close();

// What waits beside the deck: a hero changes form over the row, a dish is cooked with one tap in the hand. Pictures of each step, and a whole duel clicked through on the page.
//   node tools/row.mjs [deck=Hero,Kitchen size=844x390,390x844 out=build/row duel=1]
// Monsters that are not built yet borrow the picture and the figure of another one.
import path from 'node:path'; import fs from 'node:fs'; import { serve, browser } from './sheet.mjs'; import { index, step } from './trial.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { deck: 'Hero,Kitchen', size: '844x390,390x844', out: 'build/row', duel: '', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }; fs.mkdirSync(path.join(root, o.out), { recursive: true });
const s = await serve(), b = await browser(), errs = [], need = (ok, why) => { if (!ok) throw new Error(why); };
async function one(deck, size) {
  const [w, h] = size.split('x').map(Number), phone = Math.min(w, h) < 600, c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: phone, isMobile: phone, deviceScaleFactor: 2 }), p = await c.newPage(); p.on('pageerror', (e) => errs.push(`${deck} ${size} ${e.message}`));
  await c.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await c.route('**/assets/monsters/index.json', (r) => r.fulfill({ body: JSON.stringify(index), contentType: 'application/json' })); await p.addInitScript(() => { localStorage['mythos-cam'] ??= 'board'; localStorage['mythos-gfx'] ??= 'low'; });
  const shot = async (n, ms = 500) => { await p.waitForTimeout(ms); const f = path.join(root, o.out, `${deck}_${size}_${n}.jpg`); await p.screenshot({ path: f, type: 'jpeg', quality: 86 }); console.log(path.relative(root, f)); };
  try {
    await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game, null, { timeout: 20000 });
    if (o.duel) {
      await p.evaluate((n) => { game.pace = 0.01; game.fast = true; game.begin(n, 'Fish', 11); }, deck); if (await p.isVisible('#upright')) await p.click('#upright'); const did = {}; let i = 0;
      for (; i < 700; i++) { const r = await p.evaluate(step); did[r] = (did[r] ?? 0) + 1; if (r === 'done') break; if (r === 'wait') await p.waitForTimeout(20); } need(i < 700, `the duel did not end: ${JSON.stringify(did)}`); need(did.make > 0, `nothing was made: ${JSON.stringify(did)}`); if (deck === 'Kitchen') need(did.swap > 0, `nothing was swapped: ${JSON.stringify(did)}`); console.log(deck, size, 'a whole duel', JSON.stringify(did)); return;
    }
    await p.evaluate((n) => { game.begin(n, 'Fish', 5); }, deck); if (await p.isVisible('#upright')) await p.click('#upright');
    await p.evaluate((n) => { // the middle of a duel
      const d = game.d, m = (slug, x) => ({ id: 900 + Math.random(), slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...x }), foe = Object.values(d.cards).filter((c) => c.deck === 'Fish' && !c.extra).sort((x, y) => x.level - y.level), hand = (...l) => l.map((x, i) => (d.cards[x] ? { type: 'monster', slug: x, id: 700 + i } : { type: 'spell', kind: x, id: 700 + i }));
      d.turn = 5; d.player = 0; d.side[1].field = [null, m(foe[2].slug), m(foe.at(-2).slug), null, null]; d.side[1].life = 5200; d.side[0].back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; d.side[0].back[3] = { type: 'spell', kind: 'mirror', id: 804 };
      if (n === 'Hero') { d.side[0].field = [null, null, m('masquerin'), null, null]; d.side[0].hand = hand('make', 'mend', 'dusk', 'sign', 'equip'); } else { const x = d.me.extra.filter((c) => d.dish(c)).sort((a, b) => d.info(a).needs.length - d.info(b).needs.length)[0], [last, ...rest] = d.info(x).needs; d.side[0].field = [null, null, null, null, null]; rest.forEach((slug, i) => { d.side[0].field[i + 1] = m(slug); }); d.side[0].hand = hand(last, 'mend', 'dusk'); window.dish = { id: x.id, slug: x.slug, needs: [...d.info(x).needs] }; } game.draw();
    }, deck);
    await p.waitForFunction(() => game.world.field.flat().filter(Boolean).every((x) => x.m || x.hidden), null, { timeout: 25000 }).catch(() => {}); await shot('1_quiet', 2500);
    const cook = deck === 'Kitchen', q = cook ? `#hand [data-id="${await p.evaluate(() => window.dish.id)}"]` : '#shelf .lit'; need(await p.$(q), cook ? 'the dish does not lie in the hand although everything is there' : 'no form is lit');
    if (!cook) { await p.evaluate((q) => [...document.querySelectorAll(q)].at(-1).click(), q); await shot('2_touched'); }
    await p.evaluate((q) => [...document.querySelectorAll(q)].at(-1).click(), q); await p.waitForFunction(() => !game.busy, null, { timeout: 30000 }).catch(async () => { console.log('stuck', await p.evaluate(() => [game.world.mode, document.getElementById('banner').innerHTML.slice(0, 80), document.getElementById('lore').textContent, game.d.side[0].field.map((m) => m?.slug), game.world.field[0].map((x) => x?.info.slug)].join(' | '))); await shot('stuck', 0); }); await shot('4_made', 1500);
    if (cook) { const r = await p.evaluate(() => { const f = game.d.side[0].field.filter(Boolean), x = f.find((c) => c.slug === window.dish.slug), l = (a) => [...a].sort().join(); return { is: f.map((c) => c.slug).join(), of: x && l(x.of.map((c) => c.slug)), needs: l(window.dish.needs), hand: game.d.side[0].hand.filter((c) => c.slug).length }; }); need(r.of === r.needs && r.is.split(',').length === 1 && !r.hand, `the dish is not made of its ingredients: ${JSON.stringify(r)}`); }
    await p.waitForFunction(() => game.world.mode === 'board', null, { timeout: 6000 }).catch(() => { throw new Error('the table does not come back after the scene'); }); console.log('ok  ', deck, size, 'made, and the table is back');
  } catch (e) { console.log('FAILED', deck, size, e.message); process.exitCode = 1; } finally { await c.close(); }
}
for (const z of o.size.split(',')) await Promise.all(o.deck.split(',').map((n) => one(n, z))); // two scenes at a time: without a graphics card more would crawl
if (errs.length) { console.log('errors', [...new Set(errs)].join('\n')); process.exitCode = 1; } await b.close(); s.close();

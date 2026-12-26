// The card that calls the great ones (Cook, Tie, Bond, Quick Change), clicked through on the page: touch it, its button, the fan of what can be made, and the one who comes; before that the pile beside the deck without the card. Pictures of each step.
//   node tools/row.mjs [deck=Hero,Kitchen,Topology,Dragon size=844x390,390x844 out=build/row duel=1]
// Monsters that are not built yet borrow the picture and the figure of another one.
import path from 'node:path'; import fs from 'node:fs'; import { serve, browser } from './sheet.mjs'; import { index, step } from './trial.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { deck: 'Hero,Kitchen,Topology,Dragon', size: '844x390,390x844', out: 'build/row', duel: '', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }; fs.mkdirSync(path.join(root, o.out), { recursive: true });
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
      for (; i < 700; i++) { const r = await p.evaluate(step); did[r] = (did[r] ?? 0) + 1; if (r === 'done') break; if (r === 'wait') await p.waitForTimeout(20); } need(i < 700, `the duel did not end: ${JSON.stringify(did)}`); need(did.make > 0, `nothing was made: ${JSON.stringify(did)}`); console.log(deck, size, 'a whole duel', JSON.stringify(did)); return;
    }
    await p.evaluate((n) => { game.begin(n, 'Fish', 5); }, deck); if (await p.isVisible('#upright')) await p.click('#upright');
    await p.evaluate((n) => { // the middle of a duel
      const d = game.d, m = (slug, x) => ({ id: 900 + Math.random(), slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...x }), foe = Object.values(d.cards).filter((c) => c.deck === 'Fish' && !c.extra).sort((x, y) => x.level - y.level), hand = (...l) => l.map((x, i) => (d.cards[x] ? { type: 'monster', slug: x, id: 700 + i } : { type: 'spell', kind: x, id: 700 + i }));
      d.turn = 5; d.player = 0; d.side[1].field = [null, m(foe[2].slug), m(foe.at(-2).slug), null, null]; d.side[1].life = 5200; d.side[0].back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; d.side[0].back[3] = { type: 'spell', kind: 'mirror', id: 804 };
      const [on, held] = { Hero: [['masquerin'], ['mend', 'dusk', 'sign', 'equip']], Kitchen: [['patty', null, 'bun'], ['cheddar', 'sign', 'draw']], Topology: [['torulon', null, 'catenyx'], ['torulon', 'sign', 'equip']], Dragon: [['rimelda'], ['frostvane', 'cindermaw', 'sign']] }[n];
      d.side[0].field = [null, ...on.map((x) => x && m(x)), null, null, null].slice(0, 5); d.side[0].hand = hand(...held); game.draw();
    }, deck);
    await p.waitForFunction(() => game.world.field.flat().filter(Boolean).every((x) => x.m || x.hidden), null, { timeout: 25000 }).catch(() => {}); await shot('1_quiet', 2500);
    const tap = (q, n = 0) => p.evaluate(([q, n]) => { const e = [...document.querySelectorAll(q)].at(n); if (!e) throw new Error(`nothing at ${q}`); e.click(); }, [q, n]), verb = { Hero: 'Change', Kitchen: 'Cook', Topology: 'Tie', Dragon: 'Bond' }[deck], can = () => p.evaluate(() => [...document.querySelectorAll('#calls .called')].map((x) => ({ slug: x.dataset.slug, ok: x.classList.contains('ok'), off: x.querySelectorAll('.parts i:not(.on)').length })));
    if (await p.$('.beside[data-k=extra][data-p="0"]')) { await tap('.beside[data-k=extra][data-p="0"]'); const l = await can(); need(l.length > 1 && l.every((x) => !x.ok && x.off), `without the card nobody may be ready: ${JSON.stringify(l)}`); await tap('#calls .called'); need(!await p.$(`#acts [data-act="${verb}"]`), 'a button without the card'); await shot('2_without'); await tap('#acts [data-act=Back]'); }
    await p.evaluate(() => { game.d.side[0].hand.unshift({ type: 'spell', kind: 'make', id: 690 }); game.draw(); }); await tap('#hand [data-id="690"]'); need(await p.$(`#acts [data-act="${verb}"]`), `the button is not called ${verb}`); await shot('3_card'); await tap(`#acts [data-act="${verb}"]`);
    const fan = await can(), slug = fan.filter((x) => x.ok).at(-1)?.slug; need(slug, `nothing can be made: ${JSON.stringify(fan)}`); await shot('4_fan'); const of = await p.evaluate((slug) => { const d = game.d, x = d.calls().find((y) => y.card.slug === slug); return x.of.map((y) => (y.z === undefined ? d.me.hand.find((c) => c.id === y.id) : d.me.field[y.z]).slug); }, slug);
    await tap(`#calls [data-slug="${slug}"]`, -1); if (fan.length === 1 && await p.$(`#acts [data-act="${verb}"]`)) await tap(`#acts [data-act="${verb}"]`); await p.waitForFunction(() => !game.busy, null, { timeout: 30000 }).catch(async () => { console.log('stuck', await p.evaluate(() => [game.world.mode, document.getElementById('banner').innerHTML.slice(0, 80), game.d.side[0].field.map((m) => m?.slug), game.world.field[0].map((x) => x?.info.slug)].join(' | '))); await shot('stuck', 0); }); await shot('5_made', 1500);
    const r = await p.evaluate(() => ({ on: game.d.side[0].field.filter(Boolean).map((c) => c.slug), hand: game.d.side[0].hand.map((c) => c.slug ?? c.kind) })); need(r.on.includes(slug) && !r.hand.includes('make') && of.filter((x) => x !== slug).every((x) => !r.on.includes(x)), `${slug} does not stand there made of ${of}: ${JSON.stringify(r)}`);
    await p.waitForFunction(() => game.world.mode === 'board', null, { timeout: 6000 }).catch(() => { throw new Error('the table does not come back after the scene'); }); console.log('ok  ', deck, size, 'made, and the table is back');
  } catch (e) { console.log('FAILED', deck, size, e.message); process.exitCode = 1; } finally { await c.close(); }
}
for (const z of o.size.split(',')) { const l = o.deck.split(','); await Promise.all([0, 1].map(async () => { while (l.length) await one(l.shift(), z); })); } // two scenes at a time: without a graphics card more would crawl
if (errs.length) { console.log('errors', [...new Set(errs)].join('\n')); process.exitCode = 1; } await b.close(); s.close();

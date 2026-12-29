// Touch a calling card to see each choice and its price. Inspect without spending, then touch one named move to make it.
// For a deck that lives for its ace (STYLES.X.ace): the ace that waits, with a piece of its price missing; the price complete; the ace large; another one pays instead; the ace that stands; and its power, if it has fuel.
//   node tools/row.mjs [deck=Hero,Kitchen,Topology,Dragon size=844x390,390x844 out=build/row duel=1]
// Monsters that are not built yet borrow the picture and the figure of another one.
import path from 'node:path'; import fs from 'node:fs'; import { serve, browser } from './sheet.mjs'; import { index, step } from './trial.mjs'; import { STYLES } from '../game/rules.js';

const root = path.resolve(import.meta.dirname, '..'), o = { deck: 'Hero,Kitchen,Topology,Dragon', size: '844x390,390x844', out: 'build/row', duel: '', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }; fs.mkdirSync(path.join(root, o.out), { recursive: true });
const s = await serve(), b = await browser(), errs = [], need = (ok, why) => { if (!ok) throw new Error(why); };
// What pays: on the table, in the hand, and what else there has to be. The first one on the table is what still lacks in the first picture.
const PRICE = { Fish: { on: ['serrath', 'rhincora', null, 'malleor'] }, Candy: { on: ['cupalier', 'slicerath', null, 'macarella'], hand: ['krullor'] }, Tech: { on: ['coilopter', 'fluxara'], hand: ['medusync'], mon: { parts: [{ slug: 'solenake', id: 890 }] } }, Pixel: { on: ['gelbit', 'voxalier', null, 'tesserax'], hand: ['pinxel'] },
  Myth: { on: ['amphorax', 'strixaspis', null, 'trileon'], hand: ['make'], stay: true }, Garden: { on: ['girasolde', null, null, 'amanitor'], hand: ['make'], mon: { leaf: 1 } }, Puppet: { on: ['gantodile', 'kernelith', null, 'springald'] }, Norse: { on: ['vargrim', 'hrafnor', null, 'skvaldur'], hand: ['make'], more: { life: 5200 } }, Trooper: { on: ['skirrow', 'meteorn', 'salvard', 'arcwright'] }, Magician: { on: ['blottle', 'blottle', null, 'blottle'], hand: ['make'], mon: { token: true } }, Undead: { on: ['taperling', 'catafalco', 'hushby', 'taperling'] }, Bird: { on: ['balaenor', 'pavorion', null, 'tytonelle'], flies: true },
  Egypt: { on: [], yard: [['papyrath', 'akridos'], []], hand: ['make'] }, Dino: { on: ['pipraptor', null, null, 'domelet'], yard: [[], ['bun', 'patty']], hand: ['make'] }, Racer: { on: ['rimbolo', 'behemotor', null, 'endurion'] }, Sports: { on: ['holdfast', 'quickstep', null, 'hardknock'], hand: ['kickstar'] }, Starship: { on: ['corvantis', 'bombarque', null, 'velocyne'], hand: ['hangarde'] }, Shadow: { on: ['chochinra', 'kurohane', 'origamune', 'shizuren'] }, Clockwork: { on: ['tintamar', null, null, 'tintamar'], hand: ['tickit'], more: { count: 7 }, winds: 10 } };
// Match the exact monsters in both seats. A different or partly loaded row cannot pass.
async function waitForModels(p) {
  try {
    await p.waitForFunction(() => {
      const rows = game.world.field, live = rows.flat().filter(Boolean);
      const bad = live.find((s) => s.failed);
      if (bad) throw new Error('Model failed to load: ' + bad.info.slug);
      return live.length > 0 && live.length === game.d.side.flatMap((s) => s.field).filter(Boolean).length &&
        live.every((s) => {
          const card = game.d.side[s.p].field[s.z];
          return card && card.id === s.id && card.slug === s.info.slug && (card.hidden ? s.hidden : !s.hidden && !!s.m);
        });
    }, null, { timeout: 25000, polling: 100 });
  } catch (error) {
    const state = await p.evaluate(() => ({
      models: game.world.field.map((row) => row.map((s) => s && [s.id, s.info?.slug, !!s.hidden, !!s.m, !!s.ready, !!s.failed])),
      cards: game.d.side.map((s) => s.field.map((m) => m && [m.id, m.slug, !!m.hidden])),
      context: window.boardGraphics,
      files: performance.getEntriesByType('resource').filter((x) => /\.glb($|\?)/.test(x.name))
        .map((x) => [new URL(x.name).pathname.split('/').pop(), x.responseStatus, Math.round(x.duration)]),
    })).catch(() => null);
    throw new Error(error.message + ' ' + JSON.stringify(state));
  }
}
async function ace(p, deck, size, shot) {
  const q = PRICE[deck], slug = STYLES[deck].ace, free = !STYLES[deck].make, beside = '.beside[data-k=extra][data-p="0"]', tap = (x, n = 0) => p.evaluate(([x, n]) => { const e = [...document.querySelectorAll(x)].at(n); if (!e) throw new Error(`nothing at ${x}`); e.click(); }, [x, n]), quiet = () => p.waitForFunction(() => { document.querySelector('#pile.elect:not([hidden]) #cards button')?.click(); return !game.busy && !game.d.ask && game.world.mode === 'board'; }, null, { timeout: 30000, polling: 300 }); // whoever has to choose takes the first
  await p.evaluate(({ on, hand = [], more = {}, mon = {}, yard = [] }) => {
    const d = game.d, m = (slug, i) => ({ id: 900 + i, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 }), card = (x, i) => (d.cards[x] ? { type: 'monster', slug: x, id: 700 + i } : { type: 'spell', kind: x, id: 700 + i });
    window.first = on[0] ? { ...m(on[0], 0), ...mon } : null; if (!on[0]) window.late = yard[0].pop(); yard.forEach((l, p) => { d.side[p].grave = l.map((slug, i) => ({ type: 'monster', slug, id: 740 + 10 * p + i })); }); d.turn = 5; d.player = 0; d.side[1].field = [null, m('bun', 20), m('patty', 21), null, null]; d.side[1].life = 5200; d.side[0].field = [0, 1, 2, 3, 4].map((z) => (z && on[z] ? m(on[z], z) : null)); d.side[0].field[4] = null; d.side[0].back[3] = { type: 'spell', kind: 'mirror', id: 804 }; d.side[0].hand = [...hand, 'mend', 'equip'].map(card); Object.assign(d.side[0], more); game.draw();
  }, q); await waitForModels(p);
  await p.evaluate(() => { game.d.side[0].field.forEach((x, z) => { if (x && z > 1) { (window.kept ??= [])[z] = x; game.d.side[0].field[z] = null; } }); game.draw(); }); await shot('1_waits', 1800);
  if (q.winds) { await tap('#hand [data-id="700"]'); await p.waitForTimeout(900); const lit = await p.evaluate(() => game.world.relics[0].lit); need(lit === q.winds, `the clock shows where it would stand: ${lit}`); need(await p.$('#acts [data-act="Wind"]'), 'a gear can go into the clock'); await shot('1b_wind'); await tap('#hand [data-id="700"]'); }
  await tap(beside); const can = () => p.evaluate(() => [...document.querySelectorAll('#calls .called')].map((x) => ({ slug: x.dataset.slug, ok: x.classList.contains('ok'), off: x.querySelectorAll('.parts i:not(.on)').length }))), l = await can(); need(l.length === 1 && l[0].slug === slug && !l[0].ok && l[0].off, `with a piece missing it is dark: ${JSON.stringify(l)}`); await shot('2_lacks'); await tap(beside);
  await p.evaluate(() => { const f = game.d.side[0].field; f[0] = window.first; if (window.late) game.d.side[0].grave.push({ type: 'monster', slug: window.late, id: 759 }); (window.kept ?? []).forEach((x, z) => { f[z] = x; }); game.draw(); }); await shot('3_ready', 2200); need(await p.evaluate(() => game.d.calls()[0].ok), 'the price is there');
  await tap(beside); need((await can())[0]?.ok, 'and it shines'); const paid = () => p.evaluate(() => [...document.querySelectorAll('#f0 .pays')].map((x) => +x.dataset.z)); const was = await paid(), other = await p.evaluate((l) => [0, 1, 2, 3, 4].find((z) => { const [x] = game.d.calls(0); return game.d.side[0].field[z] && !l.includes(z) && game.d.trade(x.card, x.of, { z }); }), was);
  if (other !== undefined) { await tap(`#f0 [data-z="${other}"]`); const now = await paid(); need(now.includes(other) && now.length === was.length, `another one pays: ${other} for one of ${was} became ${now}`); } if (q.yard?.[1].length > 1) { const food = () => p.evaluate(() => [...document.querySelectorAll('#calls .parts i')].at(-1).title), had = await food(); await tap('.yard[data-p="1"]'); await shot('4_prey'); await tap('#cards button:not([aria-pressed=true])'); need(await food() !== had && await p.isHidden('#pile'), `another one is eaten: ${had}`); } await shot('4_large'); const pays = await paid(); await tap('#calls .ok'); await quiet(); if (q.flies) { await shot('5a_air', 1200); await p.evaluate(() => { const f = game.d.side[1]; f.field.fill(null); f.hand = []; game.d.side[0].back.fill(null); game.draw(); });
    const turn = await p.evaluate(() => game.d.turn);
    need(await p.evaluate(() => game.d.me.field.some((m, z) => m && game.d.canAttack(z) && game.d.direct(z))), 'a bird still on the table could strike');
    await tap('#end');
    need(await p.evaluate((turn) => game.d.turn === turn && document.getElementById('end').dataset.as === 'ask', turn), 'the warning must come before the turn passes');
    await p.waitForTimeout(400); await tap('#end');
    await p.waitForFunction(() => game.d.player === 0 && game.d.turn > 6 && !game.busy, null, { timeout: 40000 }); await quiet(); } await shot('5_stands', 1500);
  need(await p.evaluate(([slug, l, stay]) => { const f = game.d.side[0].field; return f.some((m) => m?.slug === slug) && l.every((z) => (stay ? f[z].column : !f[z] || f[z].slug === slug)); }, [slug, pays, !!q.stay]), 'it stands there, and who paid is gone'); if (await p.evaluate((slug) => { const z = game.d.side[0].field.findIndex((m) => m?.slug === slug); return game.d.canStart(z); }, slug)) { await tap(`#f0 [aria-label*="${await p.evaluate((slug) => game.d.cards[slug].name, slug)}"]`); await shot('6_touched'); await tap('#acts [data-act=Power]'); await p.waitForTimeout(300); if (await p.$('#f1 .aim')) await tap('#f1 .aim'); await quiet(); await shot('7_power', 1200); }
  console.log('ok  ', deck, size, 'called, and the table is back');
}
async function one(deck, size) {
  const [w, h] = size.split('x').map(Number), phone = Math.min(w, h) < 600, c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: phone, isMobile: phone, deviceScaleFactor: 2 }), p = await c.newPage(); p.on('pageerror', (e) => errs.push(`${deck} ${size} ${e.message}`));
  p.on('console', (m) => { if (/^no model for /i.test(m.text())) errs.push(deck + ' ' + size + ' ' + m.text()); });
  await p.addInitScript(() => {
    window.boardGraphics = [];
    for (const type of ['webglcontextlost', 'webglcontextrestored']) {
      document.addEventListener(type, () => window.boardGraphics.push(type), true);
    }
  });
  await c.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await c.route('**/assets/monsters/index.json', (r) => r.fulfill({ body: JSON.stringify(index), contentType: 'application/json' })); await p.addInitScript(() => { localStorage['mythos-cam'] ??= 'board'; localStorage['mythos-gfx'] ??= 'low'; });
  const shot = async (n, ms = 500) => { await p.waitForTimeout(ms); const f = path.join(root, o.out, `${deck}_${size}_${n}.jpg`); await p.screenshot({ path: f, type: 'jpeg', quality: 86, timeout: 120000 }); console.log(path.relative(root, f)); };
  try {
    await p.goto(`${s.url}/index.html?drawer=0`); await p.waitForFunction(() => window.game, null, { timeout: 20000 });
    if (o.duel) {
      await p.evaluate((n) => { game.pace = 0.01; game.fast = true; game.begin(n, 'Fish', 11); }, deck); if (await p.isVisible('#upright')) await p.click('#upright'); const did = {}; let i = 0;
      for (; i < 700; i++) { const r = await p.evaluate(step); did[r] = (did[r] ?? 0) + 1; if (r === 'done') break; if (r === 'wait') await p.waitForTimeout(20); } need(i < 700, `the duel did not end: ${JSON.stringify(did)}`); need(did.make > 0, `nothing was made: ${JSON.stringify(did)}`); console.log(deck, size, 'a whole duel', JSON.stringify(did)); return;
    }
    await p.evaluate((n) => { game.begin(n, 'Fish', 5); }, deck); if (await p.isVisible('#upright')) await p.click('#upright');
    if (STYLES[deck].offer) { await p.waitForSelector('#pile.elect #cards button'); await shot('0_draft'); await p.waitForFunction(() => { document.querySelector('#pile.elect:not([hidden]) #cards button')?.click(); return !game.d.ask && !game.busy; }, null, { polling: 400, timeout: 9000 }); }
    if (STYLES[deck].ace) return await ace(p, deck, size, shot);
    await p.evaluate((n) => { // the middle of a duel
      const d = game.d, m = (slug, x) => ({ id: 900 + Math.random(), slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...x }), foe = Object.values(d.cards).filter((c) => c.deck === 'Fish' && !c.extra).sort((x, y) => x.level - y.level), hand = (...l) => l.map((x, i) => (d.cards[x] ? { type: 'monster', slug: x, id: 700 + i } : { type: 'spell', kind: x, id: 700 + i }));
      d.turn = 5; d.player = 0; d.side[1].field = [null, m(foe[2].slug), m(foe.at(-2).slug), null, null]; d.side[1].life = 5200; d.side[0].back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; d.side[0].back[3] = { type: 'spell', kind: 'mirror', id: 804 };
      const [on, held] = { Hero: [['masquerin'], ['mend', 'dusk', 'sign', 'equip']], Kitchen: [['patty', null, 'bun'], ['cheddar', 'sign', 'draw']], Topology: [['torulon', null, 'catenyx'], ['torulon', 'sign', 'equip']], Dragon: [['rimelda'], ['frostvane', 'cindermaw', 'sign']] }[n];
      d.side[0].field = [null, ...on.map((x) => x && m(x)), null, null, null].slice(0, 5); d.side[0].hand = hand(...held); game.draw();
    }, deck);
    await waitForModels(p); await shot('1_quiet', 2500);
    const tap = (q, n = 0) => p.evaluate(([q, n]) => { const e = [...document.querySelectorAll(q)].at(n); if (!e) throw new Error(`nothing at ${q}`); e.click(); }, [q, n]), verb = { Hero: 'Change', Kitchen: 'Cook', Topology: 'Tie', Dragon: 'Bond' }[deck], can = () => p.evaluate(() => [...document.querySelectorAll('#calls .called')].map((x) => ({ slug: x.dataset.slug, ok: x.classList.contains('ok'), off: x.querySelectorAll('.parts i:not(.on)').length })));
    const state = () => p.evaluate(() => game.d.check()), pile = '.beside[data-k=extra][data-p="0"]', card = '#hand [data-id="690"]', button = '#calls button.called.ok';
    need(await p.isVisible(pile), 'the face-up pile is missing');
    const first = await state();
    await tap(pile);
    const l = await can();
    need(l.length > 1 && l.every((x) => !x.ok && x.off), 'without the card nobody may be ready ' + JSON.stringify(l));
    need(!await p.$(button), 'a call is active without the spell');
    await tap('#calls .called');
    need(!await p.$('#acts [data-act="' + verb + '"]'), 'a button without the card');
    const lock = await p.evaluate(() => document.querySelector('#acts .lock')?.innerText.replace(/\s+/g, ' ').trim());
    need(lock === 'No ' + STYLES[deck].make.name + ' in your hand', 'wrong reason for the missing spell ' + lock);
    if (deck === 'Dragon') {
      await tap('#calls [data-slug=ashkarion]');
      await tap('#acts .piece[data-slug=dravenna]');
      need(await p.isVisible('#large .card[data-slug=dravenna]') && await p.isVisible('#large .source') && await state() === first, 'the missing rider could not be inspected safely');
      await p.keyboard.press('Escape');
    }
    await shot('2_without'); await tap('#acts [data-act=Back]');
    need(await state() === first && !await p.$('#calls .called'), 'opening or closing the pile spent a move');
    await p.evaluate(() => { game.d.side[0].hand.unshift({ type: 'spell', kind: 'make', id: 690 }); game.draw(); });
    const before = await state(), allowed = await p.evaluate(() => game.d.calls().filter((x) => x.ok).map((x) => x.card.id));
    need(deck === 'Dragon' ? allowed.length === 1 : deck === 'Kitchen' ? allowed.length > 1 : allowed.length > 0, 'expected a ready recipe for ' + deck);
    await tap(card);
    need(await p.$(button + '[data-act="' + verb + '"]'), 'the button is not called ' + verb);
    need(!await p.$('#acts [data-act="' + verb + '"]'), 'a second confirmation stands in the way');
    if (deck === 'Kitchen') {
      need(await p.evaluate(() => [...document.querySelectorAll('#f0 .pays')].map((b) => b.dataset.z).join() === '1,3' && !document.querySelector('#hand .kin') && [...document.querySelectorAll('#calls button.called.ok')].every((b) => b.querySelectorAll('.onTable').length === 2)), 'the recipes should light both shared ingredients and no others');
    }
    await shot('3_card');
    const fan = await can(), slug = fan.filter((x) => x.ok).at(-1)?.slug;
    need(slug, 'nothing can be made ' + JSON.stringify(fan));
    const options = await p.evaluate(() => {
      const d = game.d, ready = d.calls().filter((x) => x.ok);
      return ready.map((x) => {
        const b = document.querySelector('#calls button.called.ok[data-as="' + x.card.id + '"]'), label = b?.getAttribute('aria-label');
        const offered = x.of.map(({ z, id }) => z === undefined ? d.me.hand.find((c) => c.id === id) : d.me.field[z]);
        const part = [...b?.querySelectorAll('.parts > i:not(.tool)') ?? []];
        const pictured = offered.every((c, i) => {
          const source = c.id === undefined ? null : part[i]?.querySelector('img')?.src;
          return source?.includes('/' + c.slug + '/') && label?.includes(d.cards[c.slug].name.split(',')[0]);
        });
        return { slug: x.card.slug, id: x.card.id, of: offered.map((c) => c.slug), ids: offered.map((c) => c.id), zone: x.of[0]?.z, verb: b?.querySelector('.callVerb')?.innerText, text: label,
          shown: b?.getBoundingClientRect().height >= 44 && b?.getBoundingClientRect().width >= 44,
          exact: !!b?.querySelector('.parts > i.tool.on') && part.length === offered.length && pictured && !!b.querySelector('.fee') === d.asks(x.card) };
      });
    });
    need(options.length === fan.length && allowed.length === fan.length && await p.evaluate((ids) => { const shown = [...document.querySelectorAll('#calls button.called.ok')].map((e) => Number(e.dataset.as)); return ids.length === shown.length && ids.every((i) => shown.includes(i)); }, allowed) && options.every((x) => x.verb === verb && x.exact && x.shown), 'show each legal price on the first tap ' + JSON.stringify(options));
    need(await state() === before, 'showing a price changed the duel');
    const { id, of, ids, zone } = options.find((x) => x.slug === slug), action = button + '[data-as="' + id + '"]';
    const face = '#calls .callOption:has(' + '.called[data-as="' + id + '"]) .callFace';
    await tap(face);
    if (await p.isHidden('#large')) await tap(face);
    need(await p.isVisible('#large') && await state() === before, 'reading a result should not spend it');
    await p.keyboard.press('Escape'); need(await p.isHidden('#large'), 'the enlarged result stayed open');
    await tap('#acts .mini');
    need(await p.isVisible('#large') && await state() === before, 'reading the spell should not spend it');
    await p.keyboard.press('Escape'); await tap('#acts [data-act=Back]');
    need(await state() === before && !await p.$('#calls .called'), 'Back left a call active');
    await tap(pile);
    need(await p.$(action) && await state() === before, 'the same result is absent from the waiting pile');
    await p.keyboard.press('Escape');
    need(!await p.$('#calls .called') && await state() === before, 'Escape left a call active');
    await tap(card);
    need(await state() === before && await p.$(action), 'the first tap must only show a choice');
    await shot('4_fan');
    await tap(action);
    await p.waitForFunction(() => !game.busy, null, { timeout: 30000 }).catch(async (e) => { await shot('stuck', 0); throw e; });
    await shot('5_made', 1500);
    const exact = await p.evaluate(({ id, ids, zone, deck }) => {
      const s = game.d.side[0], m = s.field.find((c) => c?.id === id);
      if (!m || s.extra.some((c) => c.id === id) || s.hand.some((c) => c.id === 690)) return false;
      if (deck === 'Hero') return s.field[zone] === m && m.under?.id === ids[0];
      return ids.every((k) => !s.field.some((c) => c?.id === k) && !s.hand.some((c) => c.id === k));
    }, { id, ids, zone, deck });
    need(exact, 'a different copy paid or appeared');
    const r = await p.evaluate(() => ({ on: game.d.side[0].field.filter(Boolean).map((c) => c.slug), hand: game.d.side[0].hand.map((c) => c.slug ?? c.kind) })); need(r.on.includes(slug) && !r.hand.includes('make') && of.filter((x) => x !== slug).every((x) => !r.on.includes(x)), `${slug} does not stand there made of ${of}: ${JSON.stringify(r)}`);
    await p.waitForFunction(() => game.world.mode === 'board', null, { timeout: 6000 }).catch(() => { throw new Error('the table does not come back after the scene'); }); console.log('ok  ', deck, size, 'made, and the table is back');
  } catch (e) { console.log('FAILED', deck, size, e.message); process.exitCode = 1; } finally { await c.close(); }
}
for (const z of o.size.split(',')) { const l = o.deck.split(','); await Promise.all(Array.from({ length: process.env.MYTHOS_JOBS === '1' ? 1 : 2 }, async () => { while (l.length) await one(l.shift(), z); })); } // On a shared renderer, run every scene in order.
if (errs.length) { console.log('errors', [...new Set(errs)].join('\n')); process.exitCode = 1; } await b.close(); s.close();

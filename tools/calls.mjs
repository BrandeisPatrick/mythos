// The table of a duel in which somebody is to be called, for robots and pictures: every way of calling, both seats, with and without what it costs.
//   import { page, scene, KINDS } from './calls.mjs'
import path from 'node:path'; import { serve, browser, watch } from './sheet.mjs';
const root = path.resolve(import.meta.dirname, '..');
// One line for each deck that calls somebody: who is called, and what else may lie about so that there is something to choose.
export const KINDS = { Kitchen: 'cheeseburger', Dragon: 'ashkarion', Topology: 'pentavyrn', Hero: 'aurorin', Magician: 'folianix', Myth: 'heliantheon', Garden: 'sylvagrand', Dino: 'regnath', Egypt: 'khepharon', Norse: 'drakhavn', Fish: 'megalorn', Candy: 'torteron', Tech: 'polarion', Pixel: 'draxelor', Puppet: 'maestrigon', Trooper: 'bastigon', Undead: 'obsequia', Bird: 'kondorath', Racer: 'torquebull', Sports: 'overtime', Starship: 'dawnkeel', Shadow: 'kohakura', Clockwork: 'campanorex' };
export const CARD = ['Kitchen', 'Dragon', 'Topology', 'Hero', 'Magician', 'Myth', 'Garden', 'Dino', 'Egypt', 'Norse']; // here a card calls: Cook, Bond, Tie, Quick Change, Write, Sunrise, Bloom, Feeding Time, Unseal, Wake; elsewhere a touch on the ace that waits
export async function page(b, url, { w = 844, h = 390, dpr = 1, query = '', errs = [], tier = 'low', init } = {}) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true, deviceScaleFactor: dpr }), p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', (e) => errs.push(e.stack.slice(0, 600))); await p.addInitScript(watch);
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript((tier) => { localStorage['mythos-cam'] = 'board'; localStorage['mythos-upright'] = 1; localStorage['mythos-gfx'] ??= tier; }, tier); if (init) await p.addInitScript(init);
  await p.goto(`${url}/index.html${query}`); await p.waitForFunction(() => window.game, null, { timeout: 15000 }).catch((e) => { throw new Error(`no game: ${errs.join('\n') || e.message}`); }); return p;
}
// me: the seat; lack: so many of those who pay are missing; more: others stand about who could pay as well; full: no zone is free; hand: they lie in the hand, as far as the rules allow it.
export const scene = async (p, deck, { me = 0, lack = 0, more = 0, full = false, hand = false, foe = deck === 'Fish' ? 'Dragon' : 'Fish', as = KINDS[deck] } = {}) => {
  await p.evaluate(({ deck, foe, me }) => { game.pace = 0.01; game.begin(deck, foe, 3, me); document.getElementById('tilt').hidden = true; }, { deck, foe, me });
  for (let i = 0; i < 150 && ([deck, foe].includes('Sports') || me) && await p.evaluate(() => game.busy); i++) { await p.evaluate(() => document.querySelector('#pile.elect #cards button')?.click()); await p.waitForTimeout(100); } // the first question of this deck: whom to draft; and from the second seat the rival has to finish his first turn before the table is laid
  return p.evaluate(({ deck, me, lack, more, full, hand, foe, as, card }) => {
  const d = game.d, s = d.side[me], o = d.side[1 - me]; let id = 700; d.turn = 5 + me; d.player = me; d.phase = 'main';
  const C = d.cards, kin = Object.values(C).filter((c) => c.deck === deck && !c.extra && c.role !== 'token' && c.level < 7 && c.level > 0).sort((x, y) => x.atk - y.atk), m = (slug, x = {}) => ({ id: id++, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...(C[slug].role === 'token' ? { token: true } : {}), ...(deck === 'Garden' ? { leaf: 1 } : {}), ...x }), c = (slug) => ({ type: 'monster', slug, id: id++ });
  for (const x of d.side) { x.field.fill(null); x.back.fill(null); x.hand.length = x.grave.length = 0; x.ground = null; x.summoned = x.pulled = x.barred = false; x.life = 8000; }
  for (const [i, slug] of Object.values(C).filter((x) => x.deck === foe && !x.extra && x.role !== 'token' && x.level < 5).slice(0, 2).map((x) => x.slug).entries()) o.field[i + 1] = m(slug, { leaf: undefined });
  if (deck === 'Clockwork') s.count = 12 - 4; if (card) s.hand.push({ type: 'spell', kind: 'make', id: id++ }); s.hand.push({ type: 'spell', kind: 'mend', id: id++ });
  const ace = s.extra.find((x) => x.slug === as) ?? s.extra[0], free = () => s.field.indexOf(null), put = (slug, far) => { const z = free(); if (C[slug].role === 'token' || (!far && !hand) || (!far && z >= 0 && !s.field.some(Boolean))) { if (z < 0) return s.hand.push(c(slug)); s.field[z] = m(slug); } else s.hand.push(c(slug)); };
  const yard = { Egypt: s, Dino: o }[deck], need = () => d.recipe(ace, undefined, me).missing; let n = 0;
  for (; n < 9 && need().length; n++) {
    const slug = need()[0]; if (yard && (deck === 'Egypt' || s.field.some(Boolean))) yard.grave.push(c(slug));
    else if (deck === 'Tech' && s.field.some(Boolean)) { const b = s.field.find(Boolean); if ((b.parts?.length ?? 0) < 1) (b.parts ??= []).push({ slug, id: id++ }); else s.hand.push(c(slug)); }
    else { const was = need().length; put(slug); if (need().length === was) { const last = s.field.findLastIndex(Boolean); if (deck !== 'Clockwork') break; void last; break; } }
  }
  for (let i = 0; i < lack; i++) { if (yard && yard.grave.length) yard.grave.pop(); else if (hand && s.hand.at(-1).slug) s.hand.pop(); else { const z = s.field.findLastIndex(Boolean); if (z >= 0) s.field[z] = null; } }
  const others = (deck === 'Kitchen' ? ['bun', 'patty'] : deck === 'Magician' ? [Object.values(C).find((x) => x.role === 'token' && x.deck === deck)?.slug] : kin.map((x) => x.slug)).filter(Boolean);
  for (let i = 0; i < more; i++) { const slug = others[i % others.length]; if (yard && i) yard.grave.push(c(slug)); else if (free() >= 0) s.field[free()] = m(slug); else s.hand.push(c(slug)); }
  if (full) for (let z = 0; z < 5; z++) if (!s.field[z]) s.field[z] = m(others[z % others.length], { leaf: undefined, attacked: true });
  game.draw(); return { ok: d.recipe(ace, undefined, me).ok, field: s.field.map((x) => x?.slug ?? null), hand: s.hand.map((x) => x.slug ?? x.kind), yard: yard?.grave.map((x) => x.slug), missing: need(), why: d.recipe(ace, undefined, me).why };
}, { deck, me, lack, more, full, hand, foe, as, card: CARD.includes(deck) }); };
export const calm = (p) => p.waitForFunction(() => !document.body.dataset.s && !game.busy && !document.body.classList.contains('fight') && game.world.field.flat().every((s) => !s || s.hidden || s.m || s.failed) && document.getElementById('f0').children[4].getBoundingClientRect().width > 10, null, { timeout: 25000 });
export const start = async () => ({ s: await serve(), b: await browser() });
// The decks whose big ones cost some of yours, and a table with one of them in the hand. n: how many stand there.
export const BIG = ['Dragon', 'Topology'];
export const big = async (p, deck, { me = 0, n = 3 } = {}) => { await scene(p, deck, { me }); return p.evaluate(({ deck, me, n }) => {
  const d = game.d, s = d.side[me], C = d.cards, kin = Object.values(C).filter((c) => c.deck === deck && !c.extra && c.role !== 'token' && c.role !== 'form'), low = kin.filter((c) => c.level < 5), l = kin.filter((c) => c.level > 4).sort((a, b) => b.level - a.level); let id = 8000; s.hand = l[0] ? [{ type: 'monster', slug: l[0].slug, id: id++ }, { type: 'monster', slug: low[0].slug, id: id++ }] : [];
  s.field = s.field.map((_, z) => (z < n ? { id: id++, slug: low.filter((c) => !l[0] || !d.bonded?.(c.slug, l[0].slug))[z % low.length]?.slug ?? low[0].slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 } : null)); game.draw(); return { slug: l[0]?.slug, cost: l[0] && d.cost(s.hand[0]), id: 8000, can: l[0] && d.canSummon(s.hand[0]), field: s.field.map((x) => x?.slug ?? null) };
}, { deck, me, n }); };

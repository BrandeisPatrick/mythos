// Nothing becomes one without the deck's own card: Cook, Tie, Bond, Quick Change. What all these decks have in common; what each of them does stands in makes.test.js and powers.test.js.
import test from 'node:test'; import assert from 'node:assert/strict'; import { soon } from './cast.js';
import { Duel, CALL, RULES, STYLES, buildDeck, renew, think, reply, spellOf } from './rules.js'; import { CALLING, facts } from '../viewer/print.js'; import { cleanAction, ACTIONS } from './net.js';

const FAMILY = { Kitchen: 'Cook', Topology: 'Tie', Dragon: 'Bond', Hero: 'Quick Change' }, whole = (n) => buildDeck(soon.filter((c) => c.deck === n), n), open = (way, foe = 'Fish', seed = 7, minds = [reply, reply]) => { const d = new Duel(soon, whole(way), whole(foe), seed, [way, foe]); d.minds = minds; d.begin(); return d; };
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o });
const TWO = { Kitchen: ['bun', 'patty', 'burger'], Topology: ['torulon', 'catenyx', 'trefyrn'], Dragon: ['rimelda', 'frostvane', 'glacendra'] }, MEET = Object.entries(TWO);
const set = (way, inHand, onField = [], o) => { const d = open(way, 'Sports', 7, ['ask', 'ask']), c = spell('make'); d.turn = 3; d.me.hand = [c, ...inHand.map(hand)]; d.foe.hand = []; d.me.field = [0, 1, 2, 3, 4].map((z) => (onField[z] ? mon(onField[z], o) : null)); return { d, c, x: d.me.extra.find((y) => y.slug === TWO[way]?.[2]) }; };

test('a deck that calls has its own name for the card, three copies of it, and one in every first hand', () => {
  for (const [n, s] of Object.entries(STYLES)) { assert.equal(!!s.call && !CALL[s.call].free, !!s.make, n); assert.equal(s.call === 'fusion', n in FAMILY, n); }
  for (const [way, name] of Object.entries(FAMILY)) {
    assert.equal(spellOf('make', way).name, name); assert.ok(spellOf('make', way).text.length < 95, `${way}: one short sentence`); const l = whole(way), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(main.filter((c) => c.kind === 'make').length, RULES.copies);
    for (let s = 0; s < 40; s++) for (const p of [0, 1]) { const d = new Duel(soon, whole(p ? 'Fish' : way), whole(p ? way : 'Fish'), s, p ? ['Fish', way] : [way, 'Fish']), h = d.side[p].hand; assert.equal(h.length, RULES.hand + p * RULES.second, 'among the usual ones, not beside them'); assert.ok(h.some((c) => c.kind === 'make') && h.some((c) => c.kind === 'way') && h.some((c) => c.slug && !d.tier(c)), `${way} ${s}`); }
  }
});
test('only these decks have monsters that wait beside them', () => { for (const n of new Set(soon.map((c) => c.deck))) assert.equal(soon.some((c) => c.deck === n && c.extra), n in FAMILY, n); });
test('without the card nothing becomes one, and the old move without a card is gone', () => {
  for (const [way, [a, b, slug]] of MEET) {
    const { d, x } = set(way, [], [a, b]); d.me.hand = []; assert.equal(d.recipe(x).ok, true, 'everything is there'); const was = d.check(); for (const m of [{ a: 'fuse', id: x.id }, { a: 'fuse', id: x.id, tributes: [0, 1] }, { a: 'play', id: x.id, as: x.id }]) assert.throws(() => d.do(m)); assert.equal(d.check(), was); assert.ok(slug);
  }
  assert.ok(!ACTIONS.has('fuse')); assert.equal(cleanAction({ a: 'fuse', id: 3, tributes: [0, 1] }), null);
});
test('from the hand, from the table, or one from each; it may attack at once, and it is no normal summon', () => {
  for (const [way, [a, b, slug]] of MEET) for (const [inHand, on] of [[[a, b], []], [[], [a, b]], [[a], [null, b]], [[b], [a]]]) {
    const { d, c, x } = set(way, inHand, on), ev = d.do({ a: 'play', id: c.id, as: x.id }), z = d.me.field.findIndex((m) => m?.slug === slug);
    assert.deepEqual(ev.map((e) => e.e).sort(), ['spell', 'summon', ...inHand.map(() => 'drop'), ...on.filter(Boolean).map(() => 'destroy')].sort(), `${way} ${inHand} | ${on}`); assert.equal(ev[0].make, slug); assert.ok(ev.at(-1).fuse && ev.filter((e) => e.e === 'drop').every((e) => e.part) && ev.filter((e) => e.e === 'destroy').every((e) => e.why === 'fuse'));
    assert.equal(d.me.field.filter(Boolean).length, 1); assert.equal(d.me.hand.length, 0); assert.ok(d.canAttack(z)); assert.equal(d.me.summoned, false); assert.equal(d.me.field[z].of?.length ?? d.me.grave.filter((y) => y.slug).length, 2); if (on.length) assert.ok(on[z], 'it stands where one of them stood');
  }
});
test('five of yours on the table and all of it in the hand: there is no place', () => { const { d, c } = set('Kitchen', ['bun', 'patty'], Array(5).fill('cheddar')); assert.equal(d.makes().some((x) => x.slug === 'burger'), false); assert.ok(d.canPlay(c), 'with cheese from the table there is'); });
test('in battle those who have attacked go in first, and the new one waits for the next turn', () => {
  const { d, c, x } = set('Kitchen', ['patty'], ['patty', 'bun', 'patty']); d.me.field[2].attacked = true; d.phase = 'battle'; assert.deepEqual(d.recipe(x).of, [{ z: 1 }, { z: 2 }]); d.do({ a: 'play', id: c.id, as: x.id }); assert.ok(d.canAttack(0)); assert.equal(d.canAttack(1), false); d.finish(); d.finish(); assert.equal(d.canAttack(1), true);
});
test('the card can be stopped: then everybody stays where they are; and whoever arrives can still fall into a trap', () => {
  for (const [way, [a, b, slug]] of MEET) {
    let { d, c, x } = set(way, [a], [b]); d.foe.back[0] = spell('deny'); d.foe.hand = [hand('serrath')]; assert.equal(d.do({ a: 'play', id: c.id, as: x.id }).at(-1).e, 'ask'); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[0].slug, b); assert.equal(d.me.hand[0].slug, a); assert.ok(d.me.extra.includes(x));
    ({ d, c, x } = set(way, [a], [b])); d.foe.back[0] = spell('pit'); d.do({ a: 'play', id: c.id, as: x.id }); assert.equal(d.ask?.when, 'summon'); d.do({ a: 'answer', z: 0 }); assert.ok(!d.me.field.some((m) => m?.slug === slug)); assert.ok(d.me.grave.some((y) => y.slug === slug));
  }
});
test('if what it needs is given away while the card is being answered, nothing happens', () => {
  const { d, c, x } = set('Kitchen', ['bun', 'patty']); d.me.back[0] = spell('deny'); d.foe.back[0] = spell('deny'); d.foe.hand = [hand('serrath')]; const patty = d.me.hand[2]; d.do({ a: 'play', id: c.id, as: x.id }); d.do({ a: 'answer', z: 0 }); assert.equal(d.ask.p, 0); d.do({ a: 'answer', z: 0, id: patty.id });
  assert.ok(d.me.field.every((m) => !m)); assert.ok(d.me.extra.includes(x)); assert.deepEqual(d.me.hand.map((y) => y.slug), ['bun']);
});
test('the computer calls with every one of these decks, and never leaves the greater one lying', () => {
  for (const way of Object.keys(FAMILY)) { let made = 0; for (let s = 1; s <= 12; s++) { const d = open(way, 'Norse', s); for (let i = 0; d.winner === null && i < 900; i++) { const f = think(d), ev = f ? f() : d.finish(); made += ev.some?.((e) => e.p === 0 && (e.fuse || e.form)) ?? 0; } } assert.ok(made >= 12, `${way}: ${made} in 12 duels`); }
  const { d } = set('Kitchen', ['bun', 'patty', 'cheddar']); d.minds = [reply, reply]; think(d)(); assert.ok(d.me.field.some((m) => m?.slug === 'cheeseburger'));
});
test('the only card waits for a much greater dish of which one piece is missing, unless something presses', () => {
  const at = (life, foe, pos = 'def') => { const { d } = set('Kitchen', ['bun', 'patty']); d.minds = [reply, reply]; d.me.life = life; if (foe) d.foe.field[1] = mon(foe, { pos }); d.me.summoned = true; for (let i = 0; i < 9 && d.player === 0 && d.winner === null; i++) { const f = think(d), ev = f ? f() : null; if (!f) return null; if (ev.some((e) => e.fuse)) return ev.find((e) => e.fuse).slug; } return null; };
  assert.equal(at(8000, 'murarin'), null, 'cheese is all that is missing'); assert.equal(at(3000, 'murarin'), 'burger', 'low on life'); assert.equal(at(8000), 'burger', 'nobody in the way: it is worth it at once');
});
test('the greatest of each deck come only from their owner\u2019s second turn on, the smaller ones at once', () => {
  const PARTS = { Kitchen: ['bun', 'patty', 'patty', 'cheddar', 'cheddar'], Topology: ['trefyrn', 'trefyrn', 'torulon', 'catenyx'], Dragon: ['rimelda', 'frostvane', 'dravenna', 'cindermaw'], Hero: ['masquerin'] };
  for (const way of Object.keys(FAMILY)) { const { d } = set(way, way === 'Hero' ? ['masquerin'] : [], PARTS[way]), l = () => d.calls(0), of = (slug) => l().find((x) => x.card.slug === slug); for (const slug of STYLES[way].great) assert.ok(of(slug).ok, slug); d.turn = 2; for (const slug of STYLES[way].great) assert.equal(of(slug).why, 'turn'); if (way !== 'Dragon') assert.ok(l().some((x) => x.ok), `${way}: a smaller one is free`); }
});
test('every way of calling has its edge, sign and word, on the card and on those it calls', () => {
  for (const k of Object.keys(CALL)) assert.ok(CALLING[k]?.rim && CALLING[k].word && (CALLING[k].line || CALLING[k].fill), k);
  for (const way of Object.keys(FAMILY)) { const k = CALLING[STYLES[way].call]; assert.equal(facts({ ...spellOf('make', way), kind: 'make', deck: way }).call, k); for (const c of soon.filter((x) => x.deck === way)) assert.equal(facts(c).call, c.extra || c.slug === 'nodurath' ? k : undefined, c.slug); }
});
test('a duel saved before these cards existed goes on: the deck gets one, and who no longer waits goes into the deck', () => {
  const { d } = set('Kitchen', ['bun', 'patty']), side = d.side[0]; for (const l of ['hand', 'deck', 'grave']) side[l] = side[l].filter((c) => c.kind !== 'make'); d.side[1].extra.push({ type: 'monster', slug: 'quickstep', id: 9999, extra: true });
  const old = Duel.from?.(JSON.parse(JSON.stringify(d))) ?? d; renew(old); assert.equal(old.side[0].hand.filter((c) => c.kind === 'make').length, 1); assert.deepEqual(old.side[1].extra.map((c) => c.slug), ['overtime', 'overtime']); assert.ok(old.side[1].deck.some((c) => c.id === 9999 && !c.extra)); const again = old.side[0].hand.length; renew(old); assert.equal(old.side[0].hand.length, again, 'only once');
});
test('whatever is still needed is a card of this game, on both sides, with any hand', () => {
  for (const way of Object.keys(FAMILY)) for (const some of [[], [0], [0, 1]]) { const { d } = set(way, []), own = soon.filter((c) => c.deck === way && !c.extra).map((c) => c.slug); d.me.hand = some.map((i) => hand(own[i % own.length])); const l = d.calls(0); assert.ok(l.length > 1); for (const x of l) { assert.equal(x.ok, !x.missing.length, `${way} ${x.card.slug}`); for (const slug of x.missing) assert.ok(d.cards[slug] && !d.cards[slug].extra, `${way}: ${slug}`); } }
});

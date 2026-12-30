// What waits beside the deck and is called by the deck's own card: the forms of the hero, the dishes of the kitchen, the knots, the dragon riders.
import test from 'node:test'; import assert from 'node:assert/strict'; import { soon, old, lying, sent } from './cast.js';
import { Duel, NEEDS, LOOPS, buildDeck, think, reply, spellOf, RULES, STYLES, SPELLS } from './rules.js'; import { EFFECTS, effectText } from './effects.js'; import { cleanAction, ACTIONS } from './net.js';
import { why } from './why.js';

const low = { slug: 'low', level: 4, atk: 1500, defense: 1200 }, mid = { slug: 'mid', level: 6, atk: 2400, defense: 2000 }, big = { slug: 'big', level: 8, atk: 3500, defense: 3000 }, foes = [low, mid, big], cards = [...foes, ...soon, ...old]; // the stashed ones still have to work, they are only in no deck
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o }), up = (kind) => ({ ...spell(kind), up: true });
const of = (deck) => cards.filter((c) => c.deck === deck && !c.old), waits = (d, slug) => d.me.extra.push({ type: 'monster', slug, id: ++ids, extra: true }), whole = (n) => buildDeck(of(n), n);
function duel(way, minds = ['ask', 'ask']) { const d = new Duel(cards, whole(way), buildDeck(foes, 'Fish'), 7, [way, 'Fish']); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; d.minds = minds; return d; }
const kinds = (ev) => ev.map((e) => e.e), refused = (d, m) => { const was = d.check(); assert.throws(() => d.do(m)); assert.equal(d.check(), was, 'a refused move changes nothing'); }, id = (d, slug) => d.me.extra.find((c) => c.slug === slug).id;
const count = (d) => { const l = lying(d).map((c) => c.id); assert.equal(new Set(l).size, l.length, 'no card twice'); return l.length; };

test('Cook keeps its shown face-down bun even when there is another in hand', () => {
  const d = duel('Kitchen'), cook = spell('make'), bun = hand('bun'), patty = hand('patty'), set = mon('bun', { hidden: true, pos: 'def' });
  d.me.field[2] = set;
  d.me.hand = [cook, bun, patty];
  const x = d.calls().find((q) => q.card.slug === 'burger');
  assert.ok(x.ok);
  assert.deepEqual(x.of, [{ z: 2 }, { id: patty.id }]);
  assert.equal(d.trade(x.card, x.of, { id: bun.id }), null);
  d.do({ a: 'play', id: cook.id, as: x.card.id });
  assert.deepEqual(d.me.hand, [bun]);
  assert.deepEqual(d.me.field[2].of.map((c) => c.id), [set.id, patty.id]);
});

test('a burger cooked after the first attack says when it can attack', () => {
  const d = duel('Kitchen'), cook = spell('make');
  d.me.hand = [cook, hand('patty'), hand('bun')];
  d.me.field[1] = mon('cheddar');
  d.do({ a: 'attack', z: 1 });
  d.do({ a: 'play', id: cook.id, as: id(d, 'burger') });
  const z = d.me.field.findIndex((m) => m?.slug === 'burger');
  assert.equal(d.canAttack(z), false);
  assert.equal(why(d, z).Attack, 'You already attacked this turn');
  d.finish(); d.finish();
  assert.equal(d.canAttack(z), true);
  assert.equal(why(d, z).Attack, undefined);
});

test('Hero: thirty cards and two of its power, one hero, five forms beside the deck', () => {
  const l = whole('Hero'), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(new Set(main.filter((c) => c.type === 'monster').map((c) => c.slug)).size, 1); assert.equal(l.length - main.length, 5); assert.equal(duel('Hero').me.extra.length, 5);
  assert.equal(spellOf('make', 'Hero').name, 'Quick Change'); assert.equal(effectText('aurorin', 'form'), 'Costs a card from your hand. When the hero takes this form: destroy up to 5 rival cards. Back row first, field spell last.'); assert.match(effectText('galerin', 'form'), /it may attack twice this turn\.$/);
});
const hero = (o = {}, minds) => { const d = duel('Hero', minds), c = spell('make'), c2 = spell('make'); d.me.hand = [c, c2]; d.me.field[1] = mon('masquerin', o); return { d, c, c2 }; };
test('the spell puts a form over the hero: his strength, his place and what he has done stay; the old form waits again', () => {
  const { d, c, c2 } = hero({ plus: 700 }), n = count(d); refused(d, { a: 'play', id: c.id }); refused(d, { a: 'play', id: c.id, as: 1 }); refused(d, { a: 'play', id: c.id, as: id(d, 'lancerin'), z: 2 });
  const ev = d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') }); assert.deepEqual(kinds(ev), ['spell', 'summon']); assert.equal(ev[0].make, 'lancerin'); assert.equal(ev[1].form, 'masquerin'); const m = d.me.field[1]; assert.equal(m.slug, 'lancerin'); assert.equal(d.atk(0, m), d.cards.lancerin.atk + 700); assert.equal(d.me.extra.length, 4); assert.equal(count(d), n);
  d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - d.cards.lancerin.atk - 700); d.do({ a: 'play', id: c2.id, as: id(d, 'cinderin') }); assert.equal(d.canAttack(1), false, 'a new face is no new attack'); assert.ok(d.me.extra.some((x) => x.slug === 'lancerin')); assert.equal(count(d), n);
});
test('no hero, no form; two heroes, and it is chosen which', () => {
  const { d, c } = hero(); d.me.field[1] = null; assert.equal(d.canPlay(c), false); d.me.field[1] = mon('masquerin', { attacked: true }); d.me.field[3] = mon('masquerin'); assert.deepEqual(d.recipe(d.me.extra[0]).of, [{ z: 3 }], 'by itself the one who can still strike');
  d.do({ a: 'play', id: c.id, as: id(d, 'galerin'), z: 1 }); assert.equal(d.me.field[1].slug, 'galerin'); d.me.barred = true; assert.deepEqual(d.makes(), []);
});
test('broken in battle, the plain hero stands there again; a spell takes both', () => {
  const { d, c } = hero(), n = count(d); d.do({ a: 'play', id: c.id, as: id(d, 'galerin') }); d.foe.field[0] = mon('big'); d.foe.field[1] = mon('low'); const all_ = n + 2;
  const ev = d.do({ a: 'attack', z: 1, t: 0 }); assert.deepEqual(kinds(ev), ['battle', 'destroy', 'life', 'rise']); assert.deepEqual([d.me.field[1].slug, d.me.field[1].pos, d.me.grave.at(-1).slug], ['masquerin', 'def', 'galerin']); assert.equal(count(d), all_);
  const e = hero(); e.d.do({ a: 'play', id: e.c.id, as: id(e.d, 'galerin') }); e.d.finish(); const s = spell('smite'); e.d.me.hand = [s]; e.d.do({ a: 'play', id: s.id, at: 1 }); assert.equal(e.d.foe.field[1], null); assert.deepEqual(e.d.foe.grave.map((x) => x.slug).filter(Boolean), ['masquerin', 'galerin']);
  const f = hero(); f.d.do({ a: 'play', id: f.c.id, as: id(f.d, 'galerin') }); f.d.finish(); const r = spell('sign'); f.d.me.hand = [r]; f.d.do({ a: 'play', id: r.id, at: 1 }); assert.equal(f.d.foe.extra.length, 5, 'sent back, the form waits beside the deck'); assert.equal(f.d.foe.hand.at(-1).slug, 'masquerin');
});
test('what the forms do', () => {
  const take = (slug, set) => { const x = hero(); set?.(x.d); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, slug) }); return x; };
  let { d } = take('galerin'); d.do({ a: 'attack', z: 1 }); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 2 * d.cards.galerin.atk); assert.equal(d.canAttack(1), false);
  ({ d } = take('alarin', (x) => { waits(x, 'alarin'); x.foe.field[0] = mon('big'); })); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 1800);
  ({ d } = take('cinderin', (x) => { x.foe.field[0] = mon('low'); x.foe.field[1] = mon('big'); })); assert.equal(d.foe.field[0], null); assert.ok(d.foe.field[1]);
  ({ d } = take('murarin', (x) => { x.do({ a: 'attack', z: 1 }); })); assert.equal(d.me.field[1].pos, 'def', 'also after an attack'); assert.equal(d.canTurn(1), false);
  ({ d } = take('aurorin', (x) => { x.foe.back[0] = spell('mirror'); x.foe.back[1] = spell('mend'); })); assert.equal(d.me.life, RULES.life); assert.ok(d.foe.back.every((b) => !b)); assert.equal(d.me.hand.length, 0, 'the other card is its price');
  const x = hero(); x.d.me.hand = [x.c]; refused(x.d, { a: 'play', id: x.c.id, as: id(x.d, 'aurorin') });
});
test('the change can be stopped, and whoever arrives can be answered', () => {
  let { d, c } = hero(); d.foe.back[0] = spell('deny'); d.foe.hand = [hand('low')]; assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') })), ['spell', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1].slug, 'masquerin'); assert.equal(d.me.extra.length, 5);
  ({ d, c } = hero()); d.foe.back[0] = spell('pit'); assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') })), ['spell', 'summon', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1], null); assert.equal(d.me.grave.length, 3, 'spell, hero and form');
});
test('while a hero stands, a change is drawn instead of the top card', () => {
  const { d } = hero(); d.me.back[0] = up('way'); d.me.hand = []; const deck = d.me.deck.length, c = spell('make'); d.me.grave.push(c); d.finish(); d.finish(); assert.equal(d.me.hand[0], c); assert.equal(d.me.deck.length, deck); d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 1, 'holding one, it draws as usual');
  d.me.hand = []; d.me.grave.push(c); d.me.field[1] = null; d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 2, 'and without a hero');
});
test('Last Stand: a hero comes back, stronger for every form that has fallen', () => {
  const { d } = hero(), c = spell('sign'); d.me.field[1] = null; d.me.hand = [c]; d.me.grave = [hand('masquerin'), d.me.extra.pop(), d.me.extra.pop()]; const ev = d.do({ a: 'play', id: c.id }), z = d.me.field.findIndex(Boolean); assert.deepEqual(kinds(ev), ['spell', 'rise', 'boost']); assert.equal(d.atk(0, d.me.field[z]), d.cards.masquerin.atk + 2 * STYLES.Hero.sign.n); assert.ok(d.canAttack(z)); assert.equal(d.me.field[z].slug, 'masquerin');
});
test('the computer takes the form that helps, and sees the win', () => {
  const play = (d) => { d.minds = [reply, reply]; for (let i = 0; i < 20 && d.winner === null && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } return d; };
  let { d } = hero(); waits(d, 'alarin'); d.foe.field[0] = mon('big'); d.foe.life = 1800; assert.equal(play(d).winner, 0, 'past the wall'); ({ d } = hero()); d.foe.life = 2 * d.cards.galerin.atk; assert.equal(play(d).winner, 0, 'twice'); ({ d } = hero()); d.foe.field[0] = mon('low', { plus: 300 }); play(d); assert.equal(d.side[1].field[0], null, 'burns what stands in the way');
});
const twins = (way, seeds) => { // the computer plays, and every move goes to a second device as plain data
  let made = 0; const others = [...new Set(soon.map((c) => c.deck).filter((n) => n && n !== way && STYLES[n]))];
  for (let seed = 1; seed <= seeds; seed++) {
    const two = seed & 1 ? [way, others[seed % others.length]] : [others[seed % others.length], way], open = () => { const d = new Duel(cards, whole(two[0]), whole(two[1]), seed, two); d.minds = [reply, reply]; d.begin(); return d; }, a = open(), b = open(), n = count(a);
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); const m = sent(a, think(a)); assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(m), m); made += m.as !== undefined;
      a.do(m); b.do(cleanAction(m)); assert.equal(a.check(), b.check()); assert.equal(count(a), n, JSON.stringify(m));
    }
  }
  return made;
};
// ---- Kitchen
const cook = (inHand, onField = []) => { const d = duel('Kitchen'); d.me.back[4] = up('way'); d.me.hand = inHand.map(hand); onField.forEach((slug, z) => { if (slug) d.me.field[z] = mon(slug); }); return d; }, can = (d) => d.makes().map((c) => c.slug).sort();
const make = (d, slug, tell) => { const c = spell('make'); d.me.hand.push(c); const ev = d.do({ a: 'play', id: c.id, as: id(d, slug) }), g = d.me.grave; g.splice(g.findIndex((x) => x.id === c.id), 1); assert.equal(ev[0].make, slug); return tell ? ev : ev.slice(1); }; // plays a card for it that is nowhere else, so that the others can be counted
test('Kitchen: thirty cards and two of its power, three ingredients, three dishes beside the deck', () => {
  const l = whole('Kitchen'), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(new Set(main.filter((c) => c.type === 'monster').map((c) => c.slug)).size, 3); assert.equal(l.length - main.length, 3);
  for (const c of l.filter((x) => x.extra)) assert.ok(NEEDS[c.slug].every((x) => main.some((y) => y.slug === x)), c.slug);
});
test('a dish is cooked from the table and the hand, and holds what is in it until it falls', () => {
  const d = cook(['cheddar', 'bun', 'bun'], [null, null, null, 'patty']), n = count(d); assert.deepEqual(can(d), ['burger', 'cheeseburger']); const pan = spell('make'); d.me.hand.push(pan); refused(d, { a: 'play', id: pan.id, as: id(d, 'clubossus') }); refused(d, { a: 'play', id: pan.id }); d.me.hand.pop();
  const ev = make(d, 'cheeseburger'); assert.deepEqual(kinds(ev), ['drop', 'destroy', 'drop', 'summon'], 'in the order of the recipe'); assert.equal(d.me.field[3].slug, 'cheeseburger'); assert.deepEqual(d.me.field[3].of.map((c) => c.slug).sort(), ['bun', 'cheddar', 'patty']); assert.equal(d.me.hand.length, 1); assert.equal(d.me.grave.length, 0); assert.equal(count(d), n); assert.ok(d.canAttack(3)); assert.equal(d.me.summoned, false);
  d.destroy(0, 3, 'effect'); assert.deepEqual(d.me.grave.map((c) => c.slug).sort(), ['bun', 'cheddar', 'cheeseburger', 'patty']); assert.equal(count(d), n);
});
test('a smaller dish goes in whole; whoever has attacked makes a dish that has', () => {
  const d = cook(['cheddar'], [null, 'patty', 'bun']), n = count(d); make(d, 'burger'); assert.equal(d.me.field[1].slug, 'burger'); assert.deepEqual(can(d), ['cheeseburger']); d.phase = 'battle'; make(d, 'cheeseburger'); assert.equal(d.me.field[1].slug, 'cheeseburger'); assert.equal(d.canAttack(1), false); assert.ok(d.me.extra.some((c) => c.slug === 'burger'), 'its card waits again'); assert.equal(count(d), n);
  const f = cook(['bun', 'cheddar'], ['tomato', 'tomato', 'tomato', 'tomato', 'tomato']); assert.deepEqual(can(f), [], 'all from the hand need a free place');
});
test('taken apart, once a turn, everything is back on the table; who finds no place goes to the hand', () => {
  const d = cook([], ['patty', 'cheddar', 'bun']), n = count(d); make(d, 'cheeseburger'); assert.ok(d.canSplit(0)); const ev = d.do({ a: 'split', z: 0 }); assert.deepEqual(kinds(ev), ['destroy', 'rise', 'rise', 'rise']); assert.deepEqual(d.me.field.filter(Boolean).map((m) => m.slug).sort(), ['bun', 'cheddar', 'patty']); assert.equal(count(d), n); assert.ok([0, 1, 2].every((z) => d.canAttack(z))); make(d, 'burger'); assert.equal(d.canSplit(d.me.field.findIndex((m) => m?.of)), false); refused(d, { a: 'split', z: 0 });
  const f = cook([], ['patty', 'cheddar', 'bun']); make(f, 'cheeseburger'); f.phase = 'battle'; for (const z of [1, 2, 3]) f.me.field[z] = mon('tomato'); f.do({ a: 'split', z: 0 }); assert.equal(f.me.hand.length, 1); assert.equal(f.canAttack(0), false); const g = cook([], ['patty', 'bun']); g.me.back[4] = null; make(g, 'burger'); assert.equal(g.canSplit(0), false, 'only with the spell on the table');
});
test('Order Up brings what the next dish still lacks, the card that cooks among it', () => {
  const d = cook(['bun', 'bun'], ['patty']), c = spell('sign'), pan = spell('make'); d.me.hand.push(c, pan); d.me.deck = ['bun', 'bun', 'patty', 'cheddar', 'cheddar'].map(hand); const ev = d.do({ a: 'play', id: c.id }); assert.deepEqual(ev.filter((e) => e.e === 'draw').map((e) => e.card.slug), ['patty', 'cheddar', 'cheddar']); assert.equal(d.me.deck.length, 2);
  const e = cook(['bun', 'patty']), o = spell('sign'); e.me.hand.push(o); e.me.deck = [hand('bun'), hand('cheddar'), spell('burn'), spell('make')]; assert.deepEqual(e.do({ a: 'play', id: o.id }).filter((x) => x.e === 'draw').map((x) => x.card.slug ?? x.card.kind), ['make', 'cheddar', 'bun'], 'none in the hand: Cook comes first');
});
test('the greatest burger takes two patties and two slices, in burgers or one by one', () => {
  const d = cook(['patty', 'cheddar'], ['cheddar', null, 'bun', 'patty']), n = count(d); assert.deepEqual(can(d), ['burger', 'cheeseburger', 'clubossus']); make(d, 'cheeseburger'); assert.deepEqual(can(d), ['clubossus']); make(d, 'clubossus'); assert.deepEqual(d.me.field.find((m) => m?.of).of.map((c) => c.slug).sort(), ['bun', 'cheddar', 'cheddar', 'patty', 'patty']); assert.equal(d.me.hand.length, 0); assert.equal(count(d), n);
  assert.deepEqual(can(cook(['patty', 'cheddar', 'bun', 'bun', 'cheddar'])), ['burger', 'cheeseburger'], 'one patty is not enough');
});
test('one Cook can make Clubossus from five raw cards without first cooking either burger', () => {
  const d = cook(['bun', 'patty', 'cheddar', 'patty', 'cheddar']), pan = spell('make');
  const ingredients = d.me.hand.map((x) => x.id), dish = id(d, 'clubossus');
  const smaller = [id(d, 'burger'), id(d, 'cheeseburger')];
  d.me.hand.push(pan);
  const n = count(d), ev = d.do({ a: 'play', id: pan.id, as: dish });
  assert.equal(ev.filter((x) => x.e === 'spell').length, 1);
  assert.equal(d.me.hand.length, 0);
  assert.deepEqual(d.me.grave.map((c) => c.id), [pan.id]);
  const ready = d.me.field.find((x) => x?.id === dish);
  assert.deepEqual(ready.of.map((x) => x.id).sort(), ingredients.sort());
  assert.deepEqual([id(d, 'burger'), id(d, 'cheeseburger')], smaller);
  assert.equal(count(d), n);
});
test('the cook serves by itself', () => {
  const d = cook(['bun', 'patty']); d.minds = [reply, reply]; d.me.hand.push(spell('make')); for (let i = 0; i < 6 && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } assert.ok(d.side[0].field.some((m) => m?.of));
});
const knots = (...l) => { const d = duel('Topology'); d.me.back[4] = up('way'); l.forEach((slug, z) => { if (slug) d.me.field[z] = mon(slug); }); return d; };
test('Topology: as many as you like tie into one, from the table and the hand, and their loops add up', () => {
  const l = whole('Topology'); assert.equal(l.filter((c) => !c.extra).length, 32); assert.deepEqual(l.filter((c) => c.extra).map((c) => LOOPS[c.slug]).sort(), [2, 3, 4, 5, 7]); assert.ok(!l.some((c) => !c.extra && LOOPS[c.slug] > 3));
  const d = knots('torulon', null, 'strophane', 'catenyx'), n = count(d); assert.deepEqual(can(d), ['catenyx', 'tetranyx', 'trefyrn'], 'wherever they stand'); assert.deepEqual(kinds(make(d, 'tetranyx')).slice(0, 4), ['destroy', 'destroy', 'destroy', 'summon']); assert.equal(d.me.field.filter(Boolean).length, 1); assert.equal(count(d), n); assert.equal(d.me.grave.length, 0); assert.equal(d.me.field.find(Boolean).of.length, 3);
  assert.deepEqual(can(knots('tetranyx', 'trefyrn')), ['nodurath']); assert.deepEqual(can(knots('tetranyx', 'catenyx')), [], 'six loops: nobody has them'); assert.deepEqual(can(knots('nodurath', 'torulon')), []); assert.deepEqual(can(knots('torulon', 'torulon')), ['catenyx']);
  const h = knots('trefyrn', 'torulon'); h.me.hand = ['trefyrn', 'strophane', 'strophane'].map(hand); assert.deepEqual(can(h), ['catenyx', 'nodurath', 'pentavyrn', 'tetranyx', 'trefyrn']); assert.deepEqual(h.recipe(h.me.extra.find((c) => c.slug === 'nodurath')).of, [{ z: 0 }, { id: h.me.hand[0].id }, { z: 1 }], 'as few as possible, the table before the hand'); make(h, 'nodurath'); assert.equal(h.me.hand.length, 2);
});
test('what is missing is told by who would fill it', () => {
  const d = knots('catenyx'), gap = (x, slug) => x.recipe(x.me.extra.find((c) => c.slug === slug)); assert.deepEqual(gap(d, 'nodurath').missing.map((s) => LOOPS[s]), [3, 2]); assert.deepEqual(gap(d, 'catenyx').missing.map((s) => LOOPS[s]), [1, 1]); assert.equal(gap(d, 'nodurath').ok, false);
  const k = cook(['bun']); assert.deepEqual(gap(k, 'cheeseburger').missing, ['patty', 'cheddar']); assert.deepEqual(gap(k, 'cheeseburger').of, [{ id: k.me.hand[0].id }]); k.player = 1; assert.deepEqual(k.recipe(k.side[0].extra[0], undefined, 0).of.length, 1, 'also while the rival plays');
});
test('a knot of knots comes apart one by one, and falls with all that is in it', () => {
  const d = knots('torulon', 'strophane', 'catenyx'), n = count(d); make(d, 'catenyx'); make(d, 'tetranyx'); assert.equal(count(d), n); const at = () => d.me.field.findIndex((m) => m?.of);
  d.do({ a: 'split', z: at() }); assert.deepEqual(d.me.field.filter(Boolean).map((m) => m.slug), ['catenyx', 'catenyx']); assert.equal(count(d), n); assert.ok(d.me.extra.some((c) => c.slug === 'tetranyx')); assert.equal(d.canSplit(at()), false, 'once a turn'); d.me.pulled = false; d.do({ a: 'split', z: at() }); assert.deepEqual(d.me.field.filter(Boolean).map((m) => LOOPS[m.slug]).sort(), [1, 1, 2]); assert.equal(count(d), n);
  const f = knots('torulon', 'strophane', 'catenyx'), m = count(f); make(f, 'catenyx'); make(f, 'tetranyx'); f.destroy(0, f.me.field.findIndex(Boolean), 'effect'); assert.equal(f.me.grave.length, 5); assert.equal(count(f), m); assert.ok(f.me.grave.every((c) => !c.of));
  const g = knots('torulon', 'strophane', 'catenyx'), k = count(g); make(g, 'catenyx'); make(g, 'tetranyx'); const z = g.me.field.findIndex(Boolean); for (const q of [0, 1, 2, 3, 4]) if (q !== z && q !== 4) g.me.field[q] = mon('catenyx'); g.me.field[4] = null; if (z === 4) g.me.field[3] = null;
  g.do({ a: 'split', z }); g.me.pulled = false; assert.ok(count(g) > k); assert.ok(g.me.field.every(Boolean));
});
test('no place for all of them: the others go to the hand, a knot among them to its own place', () => {
  const d = knots('torulon', 'strophane', 'catenyx', 'torulon'); make(d, 'catenyx'); make(d, 'pentavyrn'); const z = d.me.field.findIndex(Boolean), n = count(d); assert.equal(d.me.field[z].of.length, 3); for (const q of [0, 1, 2, 3, 4]) if (q !== z && q !== (z ? 0 : 1)) d.me.field[q] = mon('trefyrn'); const more = count(d) - n;
  d.do({ a: 'split', z }); assert.equal(count(d), n + more); assert.ok(d.me.field.every(Boolean)); assert.ok(d.me.hand.length && d.me.hand.every((c) => !c.of && !c.extra));
});
test('Loose Ends: two dragons with one loop stand side by side', () => {
  const d = knots(), c = { type: 'spell', kind: 'sign', id: ++ids }; d.me.hand = [c]; d.do({ a: 'play', id: c.id }); const l = d.me.field.map((m, z) => (m ? z : -1)).filter((z) => z >= 0); assert.equal(l.length, 2); assert.equal(l[1] - l[0], 1); assert.deepEqual(can(d), ['catenyx']);
});
test('two devices agree on every change', () => { assert.ok(twins('Hero', 40) > 60); assert.ok(twins('Kitchen', 40) > 60); assert.ok(twins('Topology', 40) > 40); assert.ok(twins('Dragon', 40) > 25); for (const m of [{ a: 'play', id: 3, as: 'x' }, { a: 'play', id: 3, as: -1 }, { a: 'split', z: 7 }, { a: 'fuse', id: 3 }]) assert.equal(cleanAction(m), null); });
test('the log tells what was made of what', async () => {
  const { createLog } = await import('./log.js'), say = (way, x) => { const log = createLog({ d: { ...x.d, cards: Object.fromEntries(cards.map((c) => [c.slug, { ...c, name: c.slug }])) }, names: [way, 'Fish'], me: 0, spellName: (k, p) => spellOf(k, [way, 'Fish'][p]).name, foe: () => 'Rival' }); log.note(x.ev); return log.text().split('\n').map((l) => l.trim()).filter((l) => /^You/.test(l)); };
  let x = { d: cook(['patty'], ['bun']) }; x.ev = make(x.d, 'burger', true); assert.deepEqual(say('Kitchen', x), ['You: Cook: burger. cost: bun. cost: patty']); x.ev = x.d.do({ a: 'split', z: 0 });
  x = hero(); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, 'lancerin') }); assert.deepEqual(say('Hero', x), ['You: Quick Change: lancerin']);
});
test('Last Stand, once set: when the hero is destroyed he may get up at once, in anybody’s turn', () => {
  const set = (x) => { const d = duel('Hero'), c = spell('sign'); d.me.hand = [c]; d.me.field[1] = mon('masquerin', x); assert.ok(d.canSet(c)); d.do({ a: 'set', id: c.id }); return d; };
  let d = set(); d.finish(); d.me.field[0] = mon('big'); d.me.field[2] = mon('mid'); let ev = d.do({ a: 'attack', z: 0, t: 1 }); assert.deepEqual(kinds(ev), ['battle', 'destroy', 'life', 'ask']); assert.equal(d.ask.when, 'fall'); assert.equal(d.ask.p, 0); refused(d, { a: 'attack', z: 2 });
  ev = d.do({ a: 'answer', z: 0, p: 0 }); assert.deepEqual(kinds(ev), ['snare', 'rise']); const m = d.foe.field.find(Boolean); assert.deepEqual([m.slug, m.pos], ['masquerin', 'def']); assert.ok(d.canAttack(2), 'the turn goes on');
  d = set({ under: { type: 'monster', slug: 'masquerin', id: ++ids }, slug: 'galerin' }); d.finish(); d.me.field[0] = mon('big'); assert.ok(!kinds(d.do({ a: 'attack', z: 0, t: 1 })).includes('ask'), 'a broken form is no fallen hero');
  d = set(); d.finish(); const s = spell('smite'); d.me.hand = [s]; assert.ok(kinds(d.do({ a: 'play', id: s.id, at: 1 })).includes('ask')); d.do({ a: 'answer', z: null }); assert.ok(d.foe.field.every((x) => !x));
  d = set(); d.foe.field[0] = mon('big'); assert.ok(kinds(d.do({ a: 'attack', z: 1, t: 0 })).includes('ask'), 'also in his own turn'); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field.find(Boolean).pos, 'atk');
  d = set(); d.finish(); d.me.field[0] = mon('big'); d.me.back[2] = spell('deny'); d.me.hand = [hand('low')]; d.do({ a: 'attack', z: 0, t: 1 }); d.do({ a: 'answer', z: 0 }); assert.equal(d.ask.p, 1); d.do({ a: 'answer', z: 2 }); assert.ok(d.foe.field.every((x) => !x), 'and it can be stopped');
});
test('only a card that can answer something is set', () => { for (const [way, no, yes] of [['Hero', ['make', 'way', 'field', 'mend', 'draw', 'burn'], ['sign', 'mirror', 'deny', 'equip']], ['Kitchen', ['make', 'sign', 'gale', 'revive'], ['dusk', 'bolt', 'hush', 'pit']]]) { const d = duel(way); for (const [l, ok] of [[no, false], [yes, true]]) for (const k of l) { const c = spell(k); d.me.hand = [c]; assert.equal(d.canSet(c), ok, `${way} ${k}`); } } });
test('the computer weighs a word against a hero who gets up', () => {
  for (const n of [1, 4]) { const d = duel('Hero', [reply, reply]); d.me.back[0] = spell('sign'); d.me.back[1] = spell('deny'); d.me.hand = [hand('low'), hand('low'), hand('low')]; d.me.field[1] = mon('masquerin'); d.finish(); d.me.back[2] = spell('deny'); d.me.hand = Array.from({ length: n }, () => hand('low')); d.me.field[0] = mon('big'); assert.ok(kinds(d.do({ a: 'attack', z: 0, t: 1 })).includes('snare')); assert.equal(d.chain, null); }
});
test('a form that costs a card comes also if the last card went for keeping the change alive', () => {
  const { d, c } = hero(), last = hand('masquerin'); d.me.hand = [c, last]; d.me.back[0] = spell('deny'); d.foe.back[0] = spell('deny'); d.foe.hand = [spell('mend')]; d.do({ a: 'play', id: c.id, as: id(d, 'aurorin') }); d.do({ a: 'answer', z: 0 }); d.do({ a: 'answer', z: 0, id: last.id });
  if (d.ask) d.do({ a: 'answer', z: null }); assert.equal(d.me.field[1].slug, 'aurorin'); assert.ok([...d.me.hand, ...d.me.grave].every(Boolean));
});
test('a hero who leaves the lancer draws', () => {
  const { d, c, c2 } = hero(); d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') }); const n = d.me.hand.length, ev = d.do({ a: 'play', id: c2.id, as: id(d, 'cinderin') }); assert.ok(ev.some((e) => e.e === 'effect' && e.slug === 'lancerin')); assert.equal(d.me.hand.length, n, 'one card played, one drawn');
});

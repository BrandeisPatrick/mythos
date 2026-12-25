// What waits beside the deck and is brought by a spell: the forms of the hero, the sandwiches of the kitchen.
import test from 'node:test'; import assert from 'node:assert/strict'; import { guests, all } from './cast.js';
import { Duel, buildDeck, think, reply, spellOf, RULES, STYLES, SPELLS } from './rules.js'; import { EFFECTS, effectText } from './effects.js'; import { cleanAction, ACTIONS } from './net.js';

const low = { slug: 'low', level: 4, atk: 1500, defense: 1200 }, mid = { slug: 'mid', level: 6, atk: 2400, defense: 2000 }, big = { slug: 'big', level: 8, atk: 3500, defense: 3000 }, foes = [low, mid, big], cards = [...foes, ...guests, ...all];
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o }), up = (kind) => ({ ...spell(kind), up: true });
const of = (deck) => cards.filter((c) => c.deck === deck), whole = (n) => buildDeck(of(n), n);
function duel(way, minds = ['ask', 'ask']) { const d = new Duel(cards, whole(way), buildDeck(foes, 'Fish'), 7, [way, 'Fish']); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; d.minds = minds; return d; }
const kinds = (ev) => ev.map((e) => e.e), refused = (d, m) => { const was = d.check(); assert.throws(() => d.do(m)); assert.equal(d.check(), was, 'a refused move changes nothing'); }, id = (d, slug) => d.me.extra.find((c) => c.slug === slug).id;
const count = (d) => { const l = d.side.flatMap((s) => [...s.deck, ...s.hand, ...s.field.filter((m) => !m?.token), ...s.field.map((m) => m?.under), ...s.field.flatMap((m) => m?.parts ?? []), ...(s.sky ?? []).map((q) => q.m), ...s.back, ...s.grave, ...s.extra, s.ground]).filter(Boolean).map((c) => c.id); assert.equal(new Set(l).size, l.length, 'no card twice'); return l.length; };

test('Hero: thirty cards and two of its power, one hero, six forms beside the deck', () => {
  const l = whole('Hero'), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(new Set(main.filter((c) => c.type === 'monster').map((c) => c.slug)).size, 1); assert.equal(l.length - main.length, 6); assert.equal(duel('Hero').me.extra.length, 6);
  assert.equal(spellOf('make', 'Hero').name, 'Quick Change'); assert.match(effectText('aurorin', 'form'), /^Costs a card from your hand\. When the hero takes this form: destroy all cards/); assert.match(effectText('galerin', 'form'), /it may attack twice this turn\.$/);
});
const hero = (o = {}, minds) => { const d = duel('Hero', minds), c = spell('make'), c2 = spell('make'); d.me.hand = [c, c2]; d.me.field[1] = mon('masquerin', o); return { d, c, c2 }; };
test('the spell puts a form over the hero: his strength, his place and what he has done stay; the old form waits again', () => {
  const { d, c, c2 } = hero({ plus: 700 }), n = count(d); refused(d, { a: 'play', id: c.id }); refused(d, { a: 'play', id: c.id, as: 1 }); refused(d, { a: 'play', id: c.id, as: id(d, 'lancerin'), z: 2 });
  const ev = d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') }); assert.deepEqual(kinds(ev), ['spell', 'summon']); assert.equal(ev[0].make, 'lancerin'); assert.equal(ev[1].form, 'masquerin'); const m = d.me.field[1]; assert.equal(m.slug, 'lancerin'); assert.equal(d.atk(0, m), 2400 + 700); assert.equal(d.me.extra.length, 5); assert.equal(count(d), n);
  d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 3100); d.do({ a: 'play', id: c2.id, as: id(d, 'alarin') }); assert.equal(d.canAttack(1), false, 'a new face is no new attack'); assert.ok(d.me.extra.some((x) => x.slug === 'lancerin')); assert.equal(count(d), n);
});
test('no hero, no form; two heroes, and it is chosen which', () => {
  const { d, c } = hero(); d.me.field[1] = null; assert.equal(d.canPlay(c), false); d.me.field[1] = mon('masquerin', { attacked: true }); d.me.field[3] = mon('masquerin'); assert.deepEqual(d.parts(d.me.extra[0]), [{ z: 3 }], 'by itself the one who can still strike');
  d.do({ a: 'play', id: c.id, as: id(d, 'galerin'), z: 1 }); assert.equal(d.me.field[1].slug, 'galerin'); d.me.barred = true; assert.deepEqual(d.makes(), []);
});
test('broken in battle, the plain hero stands there again; a spell takes both', () => {
  const { d, c } = hero(), n = count(d); d.do({ a: 'play', id: c.id, as: id(d, 'galerin') }); d.foe.field[0] = mon('big'); d.foe.field[1] = mon('low'); const all_ = n + 2;
  const ev = d.do({ a: 'attack', z: 1, t: 0 }); assert.deepEqual(kinds(ev), ['battle', 'destroy', 'life', 'rise']); assert.deepEqual([d.me.field[1].slug, d.me.field[1].pos, d.me.grave.at(-1).slug], ['masquerin', 'def', 'galerin']); assert.equal(count(d), all_);
  const e = hero(); e.d.do({ a: 'play', id: e.c.id, as: id(e.d, 'galerin') }); e.d.finish(); const s = spell('smite'); e.d.me.hand = [s]; e.d.do({ a: 'play', id: s.id, at: 1 }); assert.equal(e.d.foe.field[1], null); assert.deepEqual(e.d.foe.grave.map((x) => x.slug).filter(Boolean), ['masquerin', 'galerin']);
  const f = hero(); f.d.do({ a: 'play', id: f.c.id, as: id(f.d, 'galerin') }); f.d.finish(); const r = spell('sign'); f.d.me.hand = [r]; f.d.do({ a: 'play', id: r.id, at: 1 }); assert.equal(f.d.foe.extra.length, 6, 'sent back, the form waits beside the deck'); assert.equal(f.d.foe.hand.at(-1).slug, 'masquerin');
});
test('what the forms do', () => {
  const take = (slug, set) => { const x = hero(); set?.(x.d); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, slug) }); return x; };
  let { d } = take('galerin'); d.do({ a: 'attack', z: 1 }); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 3600); assert.equal(d.canAttack(1), false);
  ({ d } = take('alarin', (x) => { x.foe.field[0] = mon('big'); })); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 1800);
  ({ d } = take('cinderin', (x) => { x.foe.field[0] = mon('low'); x.foe.field[1] = mon('big'); })); assert.equal(d.foe.field[0], null); assert.ok(d.foe.field[1]);
  ({ d } = take('murarin', (x) => { x.do({ a: 'attack', z: 1 }); })); assert.equal(d.me.field[1].pos, 'def', 'also after an attack'); assert.equal(d.canTurn(1), false);
  ({ d } = take('aurorin', (x) => { x.foe.back[0] = spell('mirror'); x.foe.back[1] = spell('mend'); })); assert.equal(d.me.life, RULES.life); assert.ok(d.foe.back.every((b) => !b)); assert.equal(d.me.hand.length, 0, 'the other card is its price');
  const x = hero(); x.d.me.hand = [x.c]; refused(x.d, { a: 'play', id: x.c.id, as: id(x.d, 'aurorin') });
});
test('the change can be stopped, and whoever arrives can be answered', () => {
  let { d, c } = hero(); d.foe.back[0] = spell('deny'); d.foe.hand = [hand('low')]; assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') })), ['spell', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1].slug, 'masquerin'); assert.equal(d.me.extra.length, 6);
  ({ d, c } = hero()); d.foe.back[0] = spell('pit'); assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') })), ['spell', 'summon', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1], null); assert.equal(d.me.grave.length, 3, 'spell, hero and form');
});
test('while a hero stands, a change is drawn instead of the top card', () => {
  const { d } = hero(); d.me.back[0] = up('way'); d.me.hand = []; const deck = d.me.deck.length, c = spell('make'); d.me.grave.push(c); d.finish(); d.finish(); assert.equal(d.me.hand[0], c); assert.equal(d.me.deck.length, deck); d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 1, 'holding one, it draws as usual');
  d.me.hand = []; d.me.grave.push(c); d.me.field[1] = null; d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 2, 'and without a hero');
});
test('Last Stand: a hero comes back, stronger for every form that has fallen', () => {
  const { d } = hero(), c = spell('sign'); d.me.field[1] = null; d.me.hand = [c]; d.me.grave = [hand('masquerin'), d.me.extra.pop(), d.me.extra.pop()]; const ev = d.do({ a: 'play', id: c.id }), z = d.me.field.findIndex(Boolean); assert.deepEqual(kinds(ev), ['spell', 'rise', 'boost']); assert.equal(d.atk(0, d.me.field[z]), 1600 + 2 * STYLES.Hero.sign.n); assert.ok(d.canAttack(z)); assert.equal(d.me.field[z].slug, 'masquerin');
});
test('two heroes never melt into a form', () => { const { d } = hero(); d.me.field[2] = mon('masquerin'); assert.ok(d.me.extra.every((c) => !d.canFuse(c))); });
test('the computer takes the form that helps, and sees the win', () => {
  const play = (d) => { d.minds = [reply, reply]; for (let i = 0; i < 20 && d.winner === null && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } return d; };
  let { d } = hero(); d.foe.field[0] = mon('big'); d.foe.life = 1800; assert.equal(play(d).winner, 0, 'past the wall'); ({ d } = hero()); d.foe.life = 3600; assert.equal(play(d).winner, 0, 'twice'); ({ d } = hero()); d.foe.field[0] = mon('low', { plus: 300 }); play(d); assert.equal(d.side[1].field[0], null, 'burns what stands in the way');
});
const twins = (way, seeds) => { // the computer plays, and every move goes to a second device as plain data
  let made = 0; const others = [...new Set(cards.map((c) => c.deck).filter((n) => n && n !== way && STYLES[n]))];
  for (let seed = 1; seed <= seeds; seed++) {
    const two = seed & 1 ? [way, others[seed % others.length]] : [others[seed % others.length], way], open = () => { const d = new Duel(cards, whole(two[0]), whole(two[1]), seed, two); d.minds = [reply, reply]; d.begin(); return d; }, a = open(), b = open(), n = count(a);
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); let m = null; const names = ['summon', 'play', 'attack', 'turnTo', 'set', 'fuse', 'start', 'pull', 'dock', 'trade', 'do'].filter((k) => a[k]), W = { summon: (id, o) => ({ a: 'summon', id, hidden: !!o?.hidden, tributes: o?.tributes ?? [] }), play: (id, z, at, as) => ({ a: 'play', id, z, at, as }), attack: (z, t) => ({ a: 'attack', z, t: t ?? null }), turnTo: (z) => ({ a: 'turn', z }), set: (id) => ({ a: 'set', id }), fuse: (id, tributes) => ({ a: 'fuse', id, tributes }), start: (z, o) => ({ a: 'power', z, at: o?.at, ...(o?.give === undefined ? {} : { tributes: [o.give] }) }), pull: (t) => ({ a: 'pull', t }), dock: (id, z) => ({ a: 'dock', id, z }), trade: (id, as) => ({ a: 'trade', id, as }), do: (x) => x };
      for (const k of names) a[k] = (...x) => { m = W[k](...x); }; think(a)?.(); for (const k of names) delete a[k]; m = JSON.parse(JSON.stringify(m ?? { a: 'finish' })); assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(m), m); made += m.as !== undefined;
      a.do(m); b.do(cleanAction(m)); assert.equal(a.check(), b.check()); assert.equal(count(a), n, JSON.stringify(m));
    }
  }
  return made;
};
// ---- Kitchen
const cook = (inHand, onField, kind = 'make') => { const d = duel('Kitchen'), c = spell(kind); d.me.back[4] = up('way'); d.me.hand = [c, ...inHand.map(hand)]; onField.forEach((slug, z) => { if (slug) d.me.field[z] = mon(slug); }); return { d, c }; }, can = (d, kind) => d.makes(kind).map((c) => c.slug).sort();
test('Kitchen: thirty cards and two of its power, four ingredients, five sandwiches beside the deck', () => {
  const l = whole('Kitchen'), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(new Set(main.filter((c) => c.type === 'monster').map((c) => c.slug)).size, 4); assert.equal(l.length - main.length, 5);
  for (const c of of('Kitchen').filter((x) => x.role === 'recipe')) { assert.ok(c.needs.length >= 2 && c.needs.length <= 4, c.slug); assert.ok(c.needs.every((x) => main.some((y) => y.slug === x)), c.slug); }
});
test('the ingredients come from the field and the hand and go to the graveyard; the sandwich stands where the first of them lay', () => {
  const { d, c } = cook(['emmentail', 'loafric'], [null, null, null, 'tomatoad']), n = count(d); assert.deepEqual(can(d), ['mantamelt', 'sandwyrm']); refused(d, { a: 'play', id: c.id, as: id(d, 'clubossus') }); refused(d, { a: 'play', id: c.id });
  const ev = d.do({ a: 'play', id: c.id, as: id(d, 'sandwyrm') }); assert.deepEqual(kinds(ev), ['spell', 'drop', 'drop', 'destroy', 'summon', 'effect', 'boost', 'effect', 'draw']); assert.equal(d.me.field[3].slug, 'sandwyrm'); assert.equal(d.atk(0, d.me.field[3]), d.info(d.me.field[3]).atk + EFFECTS.emmentail.n, 'the cheese makes it stronger'); assert.equal(d.me.hand.length, 1, 'the tomato draws'); assert.equal(d.me.grave.length, 4); assert.ok(d.canAttack(3)); assert.equal(count(d), n);
});
test('each ingredient counts once, the ones on the table go first, and all from the hand need a free place', () => {
  let { d } = cook(['loafric', 'loafric'], []); assert.deepEqual(can(d), []); ({ d } = cook(['loafric', 'emmentail'], ['loafric'])); const c = d.me.extra.find((x) => x.slug === 'mantamelt'); assert.deepEqual(d.parts(c)[0], { z: 0 }); assert.ok(d.parts(c)[1].id);
  ({ d } = cook(['loafric', 'emmentail'], ['tomatoad', 'tomatoad', 'tomatoad', 'tomatoad', 'tomatoad'])); assert.deepEqual(can(d), ['sandwyrm'], 'only what takes one from the table');
});
test('Order Up: one ingredient may be missing, not two', () => {
  const { d, c } = cook(['loafric'], ['tomatoad'], 'sign'); assert.deepEqual(can(d), []); assert.deepEqual(can(d, 'sign'), ['bunkertoise', 'mantamelt', 'sandwyrm', 'submoray']); refused(d, { a: 'play', id: c.id, as: id(d, 'clubossus') }); d.foe.field[0] = mon('low'); d.do({ a: 'play', id: c.id, as: id(d, 'submoray') }); assert.equal(d.me.field[0].slug, 'submoray'); assert.equal(d.foe.field[0], null);
});
test('once a turn a card goes for the ingredient that is missing', () => {
  const { d, c } = cook(['loafric', 'loafric'], []), as = id(d, 'mantamelt'), n = count(d), need = d.me.hand[1]; assert.deepEqual(d.spare(d.me.extra.find((y) => y.id === as)).map((y) => y.id), [c.id, d.me.hand[2].id]); refused(d, { a: 'trade', id: need.id, as }); refused(d, { a: 'trade', id: 1, as }); refused(d, { a: 'trade', id: c.id });
  const ev = d.do({ a: 'trade', id: d.me.hand[2].id, as }); assert.deepEqual(kinds(ev), ['style', 'drop', 'draw']); assert.equal(ev[2].card.slug, 'emmentail'); assert.deepEqual(can(d), ['mantamelt']); assert.equal(count(d), n); refused(d, { a: 'trade', id: c.id, as: id(d, 'clubossus') }); d.finish(); d.finish(); assert.ok(d.spare(d.me.extra.find((y) => y.slug === 'clubossus')).length); d.me.back[4] = null; assert.equal(d.spare(d.me.extra.find((y) => y.slug === 'clubossus')).length, 0, 'only with the spell on the table');
});
test('with everything there but the recipe, the swap brings the recipe', () => {
  const { d } = cook(['loafric', 'emmentail', 'emmentail'], []); d.me.hand.shift(); const c = d.me.extra.find((x) => x.slug === 'mantamelt'); assert.equal(d.wanted(c), 'make'); const ev = d.do({ a: 'trade', id: d.me.hand[2].id, as: c.id }); assert.equal(ev[2].card.kind, 'make'); assert.deepEqual(can(d), ['mantamelt']);
});
test('the cook swaps what it has twice, and serves', () => {
  const { d } = cook(['loafric', 'loafric'], []); d.minds = [reply, reply]; d.me.summoned = true; for (let i = 0; i < 6 && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } assert.ok(d.side[0].field.some((m) => m && d.info(m).role === 'recipe'));
});
test('two devices agree on every change', () => { assert.ok(twins('Hero', 40) > 60); assert.ok(twins('Kitchen', 40) > 60); for (const m of [{ a: 'play', id: 3, as: 'x' }, { a: 'play', id: 3, as: -1 }, { a: 'trade', id: 3, as: 1e5 }]) assert.equal(cleanAction(m), null); });
test('the log tells what was made of what', async () => {
  const { createLog } = await import('./log.js'), say = (way, x) => { const log = createLog({ d: { ...x.d, cards: Object.fromEntries(cards.map((c) => [c.slug, { ...c, name: c.slug }])) }, names: [way, 'Fish'], me: 0, spellName: (k, p) => spellOf(k, [way, 'Fish'][p]).name, foe: () => 'Rival' }); log.note(x.ev); return log.text().split('\n').map((l) => l.trim()).filter((l) => /^You/.test(l)); };
  let x = cook(['emmentail'], ['loafric']); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, 'mantamelt') }); assert.deepEqual(say('Kitchen', x).slice(0, 2).map((l) => l.split('. drew')[0]), ['You: play Stack It High', 'You: summon mantamelt. loafric given up. emmentail given up']);
  x = hero(); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, 'lancerin') }); assert.deepEqual(say('Hero', x), ['You: play Quick Change', 'You: summon lancerin']);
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
test('a hero who leaves the lancer draws, a sandwich that falls gives one ingredient back', () => {
  const { d, c, c2 } = hero(); d.do({ a: 'play', id: c.id, as: id(d, 'lancerin') }); const n = d.me.hand.length, ev = d.do({ a: 'play', id: c2.id, as: id(d, 'alarin') }); assert.ok(ev.some((e) => e.e === 'effect' && e.slug === 'lancerin')); assert.equal(d.me.hand.length, n, 'one card played, one drawn');
  const k = cook([], []).d; k.me.field[0] = mon('sandwyrm'); k.me.grave = [hand('loafric'), hand('masquerin')]; k.foe.field[0] = mon('big', { plus: 900 }); k.minds = [reply, reply]; k.finish(); k.do({ a: 'attack', z: 0, t: 0 }); assert.deepEqual(k.side[0].hand.map((x) => x.slug).filter((x) => x === 'loafric'), ['loafric']);
});

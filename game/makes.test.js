// What waits beside the deck and is brought by a spell: the forms of the hero.
import test from 'node:test'; import assert from 'node:assert/strict'; import { guests, all } from './cast.js';
import { Duel, buildDeck, think, reply, spellOf, RULES, STYLES, SPELLS } from './rules.js'; import { EFFECTS, effectText } from './effects.js'; import { cleanAction, ACTIONS } from './net.js';

const low = { slug: 'low', level: 4, atk: 1500, defense: 1200 }, mid = { slug: 'mid', level: 6, atk: 2400, defense: 2000 }, big = { slug: 'big', level: 8, atk: 3500, defense: 3000 }, foes = [low, mid, big], cards = [...foes, ...guests, ...all.filter((c) => !guests.some((g) => g.deck === c.deck))];
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o }), up = (kind) => ({ ...spell(kind), up: true });
const of = (deck) => cards.filter((c) => c.deck === deck), whole = (n) => buildDeck(of(n), n);
function duel(way, minds = ['ask', 'ask']) { const d = new Duel(cards, whole(way), buildDeck(foes, 'Fish'), 7, [way, 'Fish']); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; d.minds = minds; return d; }
const kinds = (ev) => ev.map((e) => e.e), refused = (d, m) => { const was = d.check(); assert.throws(() => d.do(m)); assert.equal(d.check(), was, 'a refused move changes nothing'); }, id = (d, slug) => d.me.extra.find((c) => c.slug === slug).id;
const count = (d) => { const l = d.side.flatMap((s) => [...s.deck, ...s.hand, ...s.field.filter((m) => !m?.token), ...s.field.map((m) => m?.under), ...s.back, ...s.grave, ...s.extra, s.ground]).filter(Boolean).map((c) => c.id); assert.equal(new Set(l).size, l.length, 'no card twice'); return l.length; };

test('Hero: thirty cards and two of its power, one hero, six forms beside the deck', () => {
  const l = whole('Hero'), main = l.filter((c) => !c.extra); assert.equal(main.length, 32); assert.equal(new Set(main.filter((c) => c.type === 'monster').map((c) => c.slug)).size, 1); assert.equal(l.length - main.length, 6); assert.equal(duel('Hero').me.extra.length, 6);
  assert.equal(spellOf('make', 'Hero').name, 'Quick Change'); assert.match(effectText('form_final', 'form'), /^Costs 3000 life\. When the hero takes this form: destroy all cards/); assert.match(effectText('form_swift', 'form'), /it may attack twice this turn\.$/);
});
const hero = (o = {}, minds) => { const d = duel('Hero', minds), c = spell('make'), c2 = spell('make'); d.me.hand = [c, c2]; d.me.field[1] = mon('plain_hero', o); return { d, c, c2 }; };
test('the spell puts a form over the hero: his strength, his place and what he has done stay; the old form waits again', () => {
  const { d, c, c2 } = hero({ plus: 700 }), n = count(d); refused(d, { a: 'play', id: c.id }); refused(d, { a: 'play', id: c.id, as: 1 }); refused(d, { a: 'play', id: c.id, as: id(d, 'form_lance'), z: 2 });
  const ev = d.do({ a: 'play', id: c.id, as: id(d, 'form_lance') }); assert.deepEqual(kinds(ev), ['spell', 'summon']); assert.equal(ev[0].make, 'form_lance'); assert.equal(ev[1].form, 'plain_hero'); const m = d.me.field[1]; assert.equal(m.slug, 'form_lance'); assert.equal(d.atk(0, m), 2300 + 700); assert.equal(d.me.extra.length, 5); assert.equal(count(d), n);
  d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 3000); d.do({ a: 'play', id: c2.id, as: id(d, 'form_wing') }); assert.equal(d.canAttack(1), false, 'a new face is no new attack'); assert.ok(d.me.extra.some((x) => x.slug === 'form_lance')); assert.equal(count(d), n);
});
test('no hero, no form; two heroes, and it is chosen which', () => {
  const { d, c } = hero(); d.me.field[1] = null; assert.equal(d.canPlay(c), false); d.me.field[1] = mon('plain_hero', { attacked: true }); d.me.field[3] = mon('plain_hero'); assert.deepEqual(d.parts(d.me.extra[0]), [{ z: 3 }], 'by itself the one who can still strike');
  d.do({ a: 'play', id: c.id, as: id(d, 'form_swift'), z: 1 }); assert.equal(d.me.field[1].slug, 'form_swift'); d.me.barred = true; assert.deepEqual(d.makes(), []);
});
test('broken in battle, the plain hero stands there again; a spell takes both', () => {
  const { d, c } = hero(), n = count(d); d.do({ a: 'play', id: c.id, as: id(d, 'form_swift') }); d.foe.field[0] = mon('big'); d.foe.field[1] = mon('low'); const all_ = n + 2;
  const ev = d.do({ a: 'attack', z: 1, t: 0 }); assert.deepEqual(kinds(ev), ['battle', 'destroy', 'life', 'rise']); assert.deepEqual([d.me.field[1].slug, d.me.field[1].pos, d.me.grave.at(-1).slug], ['plain_hero', 'def', 'form_swift']); assert.equal(count(d), all_);
  const e = hero(); e.d.do({ a: 'play', id: e.c.id, as: id(e.d, 'form_swift') }); e.d.finish(); const s = spell('smite'); e.d.me.hand = [s]; e.d.do({ a: 'play', id: s.id, at: 1 }); assert.equal(e.d.foe.field[1], null); assert.deepEqual(e.d.foe.grave.map((x) => x.slug).filter(Boolean), ['plain_hero', 'form_swift']);
  const f = hero(); f.d.do({ a: 'play', id: f.c.id, as: id(f.d, 'form_swift') }); f.d.finish(); const r = spell('sign'); f.d.me.hand = [r]; f.d.do({ a: 'play', id: r.id, at: 1 }); assert.equal(f.d.foe.extra.length, 6, 'sent back, the form waits beside the deck'); assert.equal(f.d.foe.hand.at(-1).slug, 'plain_hero');
});
test('what the forms do', () => {
  const take = (slug, set) => { const x = hero(); set?.(x.d); x.ev = x.d.do({ a: 'play', id: x.c.id, as: id(x.d, slug) }); return x; };
  let { d } = take('form_swift'); d.do({ a: 'attack', z: 1 }); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 3400); assert.equal(d.canAttack(1), false);
  ({ d } = take('form_wing', (x) => { x.foe.field[0] = mon('big'); })); d.do({ a: 'attack', z: 1 }); assert.equal(d.foe.life, RULES.life - 1700);
  ({ d } = take('form_ember', (x) => { x.foe.field[0] = mon('low'); x.foe.field[1] = mon('big'); })); assert.equal(d.foe.field[0], null); assert.ok(d.foe.field[1]);
  ({ d } = take('form_bastion', (x) => { x.do({ a: 'attack', z: 1 }); })); assert.equal(d.me.field[1].pos, 'def', 'also after an attack'); assert.equal(d.canTurn(1), false);
  ({ d } = take('form_final', (x) => { x.foe.back[0] = spell('mirror'); x.foe.back[1] = spell('mend'); })); assert.equal(d.me.life, RULES.life - 3000); assert.ok(d.foe.back.every((b) => !b));
  const x = hero(); x.d.me.life = 3000; refused(x.d, { a: 'play', id: x.c.id, as: id(x.d, 'form_final') });
});
test('the change can be stopped, and whoever arrives can be answered', () => {
  let { d, c } = hero(); d.foe.back[0] = spell('deny'); d.foe.hand = [hand('low')]; assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'form_lance') })), ['spell', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1].slug, 'plain_hero'); assert.equal(d.me.extra.length, 6);
  ({ d, c } = hero()); d.foe.back[0] = spell('pit'); assert.deepEqual(kinds(d.do({ a: 'play', id: c.id, as: id(d, 'form_lance') })), ['spell', 'summon', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.field[1], null); assert.equal(d.me.grave.length, 3, 'spell, hero and form');
});
test('while a hero stands, a change is drawn instead of the top card', () => {
  const { d } = hero(); d.me.back[0] = up('way'); d.me.hand = []; const deck = d.me.deck.length, c = spell('make'); d.me.grave.push(c); d.finish(); d.finish(); assert.equal(d.me.hand[0], c); assert.equal(d.me.deck.length, deck); d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 1, 'holding one, it draws as usual');
  d.me.hand = []; d.me.grave.push(c); d.me.field[1] = null; d.finish(); d.finish(); assert.equal(d.me.deck.length, deck - 2, 'and without a hero');
});
test('Last Stand: a hero comes back, stronger for every form that has fallen', () => {
  const { d } = hero(), c = spell('sign'); d.me.field[1] = null; d.me.hand = [c]; d.me.grave = [hand('plain_hero'), d.me.extra.pop(), d.me.extra.pop()]; const ev = d.do({ a: 'play', id: c.id }), z = d.me.field.findIndex(Boolean); assert.deepEqual(kinds(ev), ['spell', 'rise', 'boost']); assert.equal(d.atk(0, d.me.field[z]), 1600 + 2 * STYLES.Hero.sign.n); assert.ok(d.canAttack(z)); assert.equal(d.me.field[z].slug, 'plain_hero');
});
test('two heroes never melt into a form', () => { const { d } = hero(); d.me.field[2] = mon('plain_hero'); assert.ok(d.me.extra.every((c) => !d.canFuse(c))); });
test('the computer takes the form that helps, and sees the win', () => {
  const play = (d) => { d.minds = [reply, reply]; for (let i = 0; i < 20 && d.winner === null && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } return d; };
  let { d } = hero(); d.foe.field[0] = mon('big'); d.foe.life = 1700; assert.equal(play(d).winner, 0, 'past the wall'); ({ d } = hero()); d.foe.life = 3400; assert.equal(play(d).winner, 0, 'twice'); ({ d } = hero()); d.foe.field[0] = mon('low', { plus: 300 }); play(d); assert.equal(d.side[1].field[0], null, 'burns what stands in the way');
});
const twins = (way, seeds) => { // the computer plays, and every move goes to a second device as plain data
  let made = 0; const others = [...new Set(cards.map((c) => c.deck).filter((n) => n && n !== way && STYLES[n]))];
  for (let seed = 1; seed <= seeds; seed++) {
    const two = seed & 1 ? [way, others[seed % others.length]] : [others[seed % others.length], way], open = () => { const d = new Duel(cards, whole(two[0]), whole(two[1]), seed, two); d.minds = [reply, reply]; d.begin(); return d; }, a = open(), b = open(), n = count(a);
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); let m = null; const names = ['summon', 'play', 'attack', 'turnTo', 'set', 'fuse', 'start', 'pull', 'trade', 'do'].filter((k) => a[k]), W = { summon: (id, o) => ({ a: 'summon', id, hidden: !!o?.hidden, tributes: o?.tributes ?? [] }), play: (id, z, at, as) => ({ a: 'play', id, z, at, as }), attack: (z, t) => ({ a: 'attack', z, t: t ?? null }), turnTo: (z) => ({ a: 'turn', z }), set: (id) => ({ a: 'set', id }), fuse: (id, tributes) => ({ a: 'fuse', id, tributes }), start: (z, o) => ({ a: 'power', z, at: o?.at, ...(o?.give === undefined ? {} : { tributes: [o.give] }) }), pull: (t) => ({ a: 'pull', t }), trade: (id, as) => ({ a: 'trade', id, as }), do: (x) => x };
      for (const k of names) a[k] = (...x) => { m = W[k](...x); }; think(a)?.(); for (const k of names) delete a[k]; m = JSON.parse(JSON.stringify(m ?? { a: 'finish' })); assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(m), m); made += m.as !== undefined;
      a.do(m); b.do(cleanAction(m)); assert.equal(a.check(), b.check()); assert.equal(count(a), n, JSON.stringify(m));
    }
  }
  return made;
};
test('two devices agree on every change', () => { assert.ok(twins('Hero', 40) > 60); for (const m of [{ a: 'play', id: 3, as: 'x' }, { a: 'play', id: 3, as: -1 }]) assert.equal(cleanAction(m), null); });

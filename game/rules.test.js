import test from 'node:test';
import assert from 'node:assert/strict';
import { Duel, buildDeck, think, reply, spellOf, RULES, STYLES, SPELLS, TRICKS } from './rules.js';
import { EFFECTS, effectText } from './effects.js';
import { pt } from './points.js'; import { lying, whole } from './cast.js';
import { readFileSync } from 'node:fs';

const cards = [
  { slug: 'small', level: 4, atk: 1800, defense: 1300 }, { slug: 'mid', level: 6, atk: 2400, defense: 2000 },
  { slug: 'boss', level: 8, atk: 2900, defense: 2300 }, { slug: 'wall', level: 4, atk: 800, defense: 2100 },
  { slug: 'kaivorn', level: 4, atk: 1700, defense: 1100 }, { slug: 'shenlao', level: 6, atk: 2300, defense: 2000 }];
let n = 1000; const kindsOf = (ev) => ev.map((e) => e.e);
const mon = (slug, o = {}) => ({ id: ++n, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, ...o });
const inHand = (slug) => ({ id: ++n, type: 'monster', slug }), spell = (kind) => ({ id: ++n, type: 'spell', kind });
function duel(seed = 1) {
  const d = new Duel(cards, buildDeck(cards.slice(0, 3)), buildDeck(cards.slice(0, 3)), seed);
  d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = [];
  return d;
}

test('start: 8000 life, five cards; both players draw from their first turn on', () => {
  const d = new Duel(cards, buildDeck(cards), buildDeck(cards), 5);
  assert.equal(d.side[0].life, 8000); assert.equal(d.side[0].hand.length, 5);
  assert.equal(d.begin()[0].e, 'draw'); assert.equal(d.me.hand.length, 6); d.finish(); assert.equal(d.me.hand.length, 7, 'whoever goes second starts with one more'); assert.equal(d.me.deck.length, 17);
});
test('nobody attacks on the very first turn', () => {
  const d = duel(); d.turn = 1; d.me.field[0] = mon('small');
  assert.equal(d.canAttack(0), false); d.turn = 2; assert.equal(d.canAttack(0), true);
});
test('one summon a turn', () => {
  const d = duel(), a = inHand('small'), b = inHand('small'); d.me.hand = [a, b];
  d.summon(a.id); assert.equal(d.canSummon(b), false); assert.throws(() => d.summon(b.id));
});
test('level 5 and 6 cost one monster, 7 and up cost two', () => {
  const d = duel(), mid = inHand('mid'), boss = inHand('boss'); d.me.hand = [mid, boss];
  assert.equal(d.canSummon(mid), false); d.me.field[0] = mon('small');
  assert.equal(d.canSummon(mid), true); assert.equal(d.canSummon(boss), false);
  assert.throws(() => d.summon(mid.id)); d.me.field[1] = mon('small');
  d.summon(boss.id, { tributes: [0, 1] });
  assert.deepEqual(d.me.field.filter(Boolean).map((m) => m.slug), ['boss']); assert.equal(d.me.grave.length, 2);
});
test('a full field can still summon by tribute, but not without', () => {
  const d = duel(), mid = inHand('mid'), s = inHand('small'); d.me.hand = [mid, s];
  d.me.field = d.me.field.map(() => mon('small'));
  assert.equal(d.canSummon(s), false); d.summon(mid.id, { tributes: [3] }); assert.equal(d.me.field[3].slug, 'mid');
});
test('attack against attack: the weaker falls and its owner loses the difference', () => {
  const d = duel(); d.me.field[0] = mon('mid'); d.foe.field[2] = mon('small');
  d.attack(0, 2); assert.equal(d.foe.field[2], null); assert.equal(d.foe.life, 7400); assert.equal(d.me.life, 8000);
  assert.throws(() => d.attack(0, 2));
});
test('losing an attack hurts the attacker; a tie destroys both', () => {
  let d = duel(); d.me.field[0] = mon('small'); d.foe.field[0] = mon('mid'); d.attack(0, 0);
  assert.equal(d.me.field[0], null); assert.equal(d.me.life, 7400); assert.ok(d.foe.field[0]);
  d = duel(); d.me.field[0] = mon('small'); d.foe.field[0] = mon('small'); d.attack(0, 0);
  assert.equal(d.me.field[0] ?? d.foe.field[0], null); assert.equal(d.me.life + d.foe.life, 16000);
});
test('against defence: no damage through it, the difference back if it holds', () => {
  let d = duel(); d.me.field[0] = mon('mid'); d.foe.field[0] = mon('small', { pos: 'def' }); d.attack(0, 0);
  assert.equal(d.foe.field[0], null); assert.equal(d.foe.life, 8000);
  d = duel(); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall', { pos: 'def', hidden: true });
  const [b] = d.attack(0, 0); assert.equal(b.flipped, true); assert.ok(d.me.field[0]); assert.ok(d.foe.field[0]); assert.equal(d.me.life, 7700);
});
test('direct attacks only on an empty field', () => {
  const d = duel(); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall');
  assert.throws(() => d.attack(0)); d.foe.field[0] = null; d.attack(0); assert.equal(d.foe.life, 6200);
});
test('defenders cannot attack, new arrivals cannot switch', () => {
  const d = duel(); d.me.field[0] = mon('small', { pos: 'def' }); assert.equal(d.canAttack(0), false);
  d.turnTo(0); assert.equal(d.canAttack(0), true); assert.equal(d.canTurn(0), false);
  const a = inHand('small'); d.me.hand = [a]; d.summon(a.id, { hidden: true }); assert.equal(d.canTurn(2), false);
});
test('after the first attack cards can still be played, but whoever arrives then waits a turn', () => {
  const d = duel(), a = inHand('small'), b = spell('mirror'), c = spell('burn'); d.me.hand = [a, b, c]; d.me.field[0] = mon('small'); d.me.field[1] = mon('small');
  d.attack(0); d.play(b.id); d.play(c.id); d.summon(a.id, { zone: 4 }); assert.equal(d.canAttack(4), false); assert.equal(d.canAttack(1), true); assert.equal(d.canTurn(0), false);
  d.attack(1); const life = d.foe.life; d.finish(); d.finish(); assert.equal(d.canAttack(4), true); assert.ok(d.foe.life <= life);
});
test('every opening hand holds the own rule and a monster that can be summoned; a saved duel starts from empty decks', () => {
  assert.doesNotThrow(() => new Duel(cards, [], [], 1, ['Dragon', 'Fish']));
  for (const n of Object.keys(STYLES)) { const own = cards.slice(0, 3);
    for (let i = 0; i < 60; i++) for (const s of new Duel(cards, buildDeck(own, n), buildDeck(own, n), i * 77 + 5, [n, n]).side) { assert.ok(s.hand.length === 5 || s.hand.length === 6); assert.ok(s.hand.some((c) => c.kind === 'way'), n); assert.ok(s.hand.some((c) => c.type === 'monster' && cards.find((x) => x.slug === c.slug).level <= 4), n); } }
});
test('spells', () => {
  const d = duel(); d.me.field[0] = mon('small'); d.foe.field[1] = mon('boss'); d.foe.field[2] = mon('small');
  const hand = ['field', 'equip', 'smite', 'mend', 'burn'].map(spell); d.me.hand = [...hand];
  d.play(hand[0].id); assert.equal(d.atk(0, d.me.field[0]), 2100); assert.equal(d.atk(1, d.foe.field[1]), 2900);
  assert.throws(() => d.play(hand[1].id)); d.play(hand[1].id, 0); assert.equal(d.atk(0, d.me.field[0]), 2800);
  d.play(hand[2].id); assert.equal(d.foe.field[1], null); assert.ok(d.foe.field[2]);
  d.play(hand[3].id); d.play(hand[4].id); assert.equal(d.me.life, 8000); /* the star took 1000, the spring gave it back */ assert.equal(d.foe.life, 7200); assert.equal(d.me.hand.length, 1); // the card that came with the spring
  const s = spell('smite'); d.me.hand = [s]; d.me.life = 1000; assert.equal(d.canPlay(s), false); // nobody can die of the price
});
test('the snare destroys one attacker', () => {
  const d = duel(); d.foe.back[0] = spell('mirror'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('small');
  d.attack(0); assert.equal(d.me.field[0], null); assert.equal(d.foe.life, 8000); d.attack(1); assert.equal(d.foe.life, 6200);
});
test('an empty deck loses, zero life loses', () => {
  let d = duel(); d.foe.deck = []; assert.equal(d.finish().at(-1).e, 'win'); assert.equal(d.winner, 0);
  d = duel(); d.foe.life = 100; d.me.field[0] = mon('small'); d.attack(0); assert.equal(d.winner, 0); assert.equal(d.foe.life, 0);
});
test('400 whole duels between two rivals: always legal, always end, fair', () => {
  const wins = [0, 0]; let turns = 0, bosses = 0;
  for (let seed = 1; seed <= 400; seed++) {
    const d = new Duel(cards, buildDeck(cards.slice(0, 3)), buildDeck(cards.slice(0, 3)), seed); d.begin();
    for (let step = 0; d.winner === null; step++) {
      assert.ok(step < 2000, 'duel does not end');
      const act = think(d), ev = act ? act() : d.finish();
      bosses += ev.filter((e) => e.e === 'summon' && e.slug === 'boss').length;
      for (const p of d.side) {
        const all = p.deck.length + p.hand.length + p.grave.length + p.field.filter(Boolean).length + p.back.filter(Boolean).length + (p.ground ? 1 : 0);
        assert.equal(all, 24, 'cards lost or doubled');
        assert.ok(p.life >= 0);
      }
    }
    wins[d.winner]++; turns += d.turn;
  }
  console.log(`first ${wins[0]} second ${wins[1]}, ${(turns / 400).toFixed(1)} turns, ${(bosses / 400).toFixed(1)} bosses a duel`);
  assert.ok(Math.min(...wins) > 120, `one side wins too often: ${wins}`);
  assert.ok(bosses > 200, 'bosses hardly appear');
});

// ---- the ways of playing
// Both decks' own spells already lie on the table.
function styled(a, b = null) { const d = duel(); [a, b].forEach((x, p) => { d.side[p].style = x; if (x) d.side[p].back[4] = { ...spell('way'), up: true }; }); return d; }
const next = (d) => { d.finish(); return d.finish(); }; // the rival passes; back to the first player
test('new spells: draw, revive, hush, gale', () => {
  const d = duel(), hand = ['draw', 'revive', 'hush', 'gale'].map(spell); d.me.hand = [...hand];
  assert.equal(d.canPlay(hand[1]), false); assert.equal(d.canPlay(hand[3]), false);
  d.play(hand[0].id); assert.equal(d.me.hand.length, 5);
  d.me.grave.push(inHand('small'), inHand('boss')); d.play(hand[1].id); assert.equal(d.me.field[2].slug, 'boss'); assert.equal(d.me.field[2].pos, 'def'); assert.equal(d.canAttack(2), false);
  d.foe.back[1] = spell('mirror'); d.play(hand[3].id); assert.ok(d.foe.back.every((b) => !b));
  d.foe.field[0] = mon('small'); d.play(hand[2].id); d.finish(); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
});
test('the pit takes a strong new monster, not a weak or a hidden one', () => {
  const d = duel(), a = inHand('wall'), b = inHand('small'); d.foe.back[0] = spell('pit'); d.me.hand = [a, b];
  d.summon(a.id); assert.ok(d.me.field[2]); d.me.summoned = false;
  const ev = d.summon(b.id); assert.equal(ev.at(-1).why, 'trap'); assert.equal(d.foe.back[0], null); assert.equal(d.me.field.filter(Boolean).length, 1);
});
test('a deck has its power only while its own spell lies on the table', () => {
  const d = duel(), c = spell('way'), boss = inHand('shenlao'), g = spell('gale'); d.me.style = 'Dragon'; d.me.field[0] = mon('kaivorn'); d.me.hand = [c, boss, spell('way')]; assert.equal(d.cost(boss), 1);
  d.play(c.id); assert.equal(d.cost(boss), 0); assert.equal(d.on(0), true); assert.equal(d.canPlay(d.me.hand[1]), false); d.finish(); d.me.hand = [g]; d.play(g.id); d.finish(); assert.equal(d.cost(boss), 1); assert.equal(d.canPlay(d.me.hand[1]), true);
});
test('the opening hand always holds the deck\u2019s own spell', () => {
  for (let i = 0; i < 40; i++) { const l = buildDeck(cards, 'Fish'), d = new Duel(cards, l, l, i, ['Fish', 'Fish']); for (const p of d.side) { assert.ok(p.hand.some((c) => c.kind === 'way')); assert.equal(p.hand.length, 5 + d.side.indexOf(p)); } }
});
test('Dragon: beside its own rider a dragon needs no tribute', () => {
  const d = styled('Dragon'), c = inHand('shenlao'); d.me.hand = [c]; d.me.field[0] = mon('small'); assert.equal(d.cost(c), 1); d.me.field[0] = mon('kaivorn', { hidden: true }); assert.equal(d.cost(c), 1); d.me.field[0].hidden = false; assert.equal(d.cost(c), 0);
  d.summon(c.id); assert.equal(d.me.field.filter(Boolean).length, 2); assert.equal(d.cost(inHand('boss')), 2);
});
const book = (...two) => { const d = styled(...(two.length ? two : ['Magician'])); d.cards = { ...d.cards, blot: { slug: 'blot', level: 1, atk: 500, defense: 500, deck: 'Magician', role: 'token' } }; return d; }, blots = (s) => s.field.filter((m) => m?.token).length; // an invented ink creature
test('Magician: every spell leaves an ink creature while there is a place; the constellation gives them all up, for life', () => {
  const d = book(), s = [spell('burn'), spell('burn'), spell('sign')], { n } = STYLES.Magician.sign; d.me.field[0] = mon('small'); d.me.hand = [...s]; assert.equal(d.canPlay(s[2]), false, 'without ink there is nothing to give');
  assert.deepEqual(d.play(s[0].id).at(-1), { e: 'summon', p: 0, z: 2, hidden: false, slug: 'blot', token: true }); assert.equal(d.me.hand.length, 2, 'no card for nothing'); assert.deepEqual([d.me.field[2].pos, d.canTurn(2), d.atk(0, d.me.field[0])], ['def', false, 1800]); d.play(s[1].id); assert.equal(blots(d.me), 2);
  const life = d.foe.life, ev = d.play(s[2].id); assert.deepEqual(ev.slice(1).map((e) => [e.e, e.why ?? e.by, e.token ?? e.p]), [['destroy', 'tribute', true], ['destroy', 'tribute', true], ['life', -2 * n, 1]]); assert.equal(d.foe.life, life - 2 * n); assert.equal(blots(d.me), 0, 'and the card itself leaves none'); assert.ok(d.me.field[0]); assert.ok(d.me.grave.every((c) => c.kind));
  const w = book(), way = spell('way'); w.me.back[4] = null; w.me.hand = [way]; w.play(way.id); assert.equal(blots(w.me), 0, 'it works from the next spell on'); const r = book(), back = spell('revive'), burn = spell('burn'), old = inHand('boss'); r.me.field = [mon('small'), mon('small'), null, mon('small'), mon('small')]; r.me.grave = [old]; r.me.hand = [back, burn]; const all_ = lying(r).length;
  r.play(back.id); assert.equal(r.me.field[2].id, old.id, 'whoever is called back has the last place'); assert.equal(lying(r).length, all_); r.play(burn.id); assert.equal(r.foe.life, 8000 - SPELLS.burn.n, 'a full table stops no spell'); assert.equal(blots(r.me), 0);
  for (const [kind, k] of [['hush', 1], ['dusk', 1], ['mirror', 0]]) { const a = book('Fish', 'Magician'); a.minds = ['ask', 'ask']; a.foe.back[0] = spell(kind); a.me.field[0] = mon('small'); a.attack(0); a.do({ a: 'answer', z: 0 }); assert.equal(blots(a.foe), k, `${kind} as an answer`); }
});
test('Fish: whoever is given up is swallowed and makes the great one stronger; when that one falls or goes back they swim free, in defence', () => {
  const { n } = STYLES.Fish, fed = (more = {}) => { const d = styled('Fish'), c = inHand('boss'), two = [mon('small'), mon('wall')]; d.me.field[0] = two[0]; d.me.field[1] = two[1]; d.me.hand = [c]; Object.assign(d.me, more); const ev = d.summon(c.id, { tributes: [0, 1] }); return { d, ev, m: d.me.field[2], ids: two.map((x) => x.id) }; };
  let { d, ev, m, ids } = fed(); assert.deepEqual(ev.at(-1), { e: 'boost', p: 0, z: 2, by: 2 * n, kept: 2 }); assert.deepEqual([d.atk(0, m), d.def(0, m)], [2900 + 2 * n, 2300]); assert.deepEqual(m.belly.map((c) => c.id), ids); assert.equal(d.me.grave.length, 0, 'they lie in no graveyard');
  d.finish(); const s = spell('smite'); d.me.hand = [s]; ev = d.play(s.id, undefined, 2); assert.deepEqual(ev.slice(-2), [{ e: 'rise', p: 0, z: 2, slug: 'small', from: 'belly' }, { e: 'rise', p: 0, z: 1, slug: 'wall', from: 'belly' }]); assert.deepEqual([2, 1].map((z) => [d.foe.field[z].id, d.foe.field[z].pos, d.foe.field[z].plus]), ids.map((id) => [id, 'def', 0])); assert.deepEqual(d.foe.grave.map((c) => c.slug), ['boss']);
  ({ d, ids } = fed()); d.finish(); d.me.field[0] = mon('boss', { plus: 2000 }); ev = d.attack(0, 2); assert.deepEqual(kindsOf(ev), ['battle', 'destroy', 'life', 'rise', 'rise'], 'in battle as well'); ({ d, ids } = fed()); d.foe.field[0] = null; d.bounce(0, 2); d.after(); assert.deepEqual([d.me.hand.map((c) => c.slug), d.me.field.filter(Boolean).map((x) => x.id).sort()], [['boss'], [...ids].sort()]);
  ({ d, ids } = fed()); d.me.field = [mon('small'), mon('small'), d.me.field[2], mon('small'), mon('small')]; d.finish(); const t = spell('smite'); d.me.hand = [t]; d.play(t.id, undefined, 2); assert.equal(d.foe.field[2].id, ids[0]); assert.deepEqual(d.foe.grave.map((c) => c.id).sort(), [d.foe.grave[0].id, ids[1]].sort(), 'who finds no place is lost'); assert.equal(d.foe.grave.length, 2);
  ({ d, m, ids } = fed()); const c = inHand('boss'), third = mon('small'); d.me.field[0] = third; d.me.hand = [c]; d.me.summoned = false; d.summon(c.id, { tributes: [0, 2] }); const great = d.me.field.find(Boolean); assert.deepEqual(new Set(great.belly.map((x) => x.id)), new Set([...ids, third.id, m.id]), 'a great one that is given up brings along whom it holds'); assert.equal(d.atk(0, great), 2900 + 4 * n);
  const e = styled('Fish'), b = inHand('mid'); e.me.back[4] = null; e.me.field[0] = mon('small'); e.me.hand = [b]; e.summon(b.id, { tributes: [0] }); assert.equal(e.atk(0, e.me.field.find(Boolean)), 2400); assert.equal(e.me.grave.length, 1, 'only with the spell on the table');
});
const dust = [['bonelet', 1, 400, 500], ['graveling', 2, 700, 700]].map(([slug, level, atk, defense]) => ({ slug, level, atk, defense, deck: 'Undead', role: 'token' })), servant = (slug) => mon(slug, { token: true, pos: 'def' }); // invented servants
const night = (a = 'Undead', b, more = []) => { const d = styled(a, b); d.cards = Object.fromEntries([...cards, ...dust, ...more].map((c) => [c.slug, c])); return d; };
test('Undead: with every teacher comes a pupil; three pupils, and the headmistress walks in, from the hand or the deck', () => {
  const { n } = STYLES.Undead, room = (k, ...hand) => { const d = night(); for (let i = 0; i < k; i++) d.me.field[[0, 1, 3, 4][i]] = servant('bonelet'); d.me.hand = hand.map(inHand); return d; }; assert.equal(n, 3);
  let d = room(0, 'small'), ids = d.ids, ev = d.summon(d.me.hand[0].id); assert.deepEqual(ev.map((e) => [e.e, e.p, e.z, e.token]), [['summon', 0, 2, undefined], ['style', 0, undefined, undefined], ['summon', 0, 1, true]]); const m = d.me.field[1]; assert.deepEqual([m.pos, m.hidden, m.token, m.id > ids], ['def', false, true, true]); assert.ok(dust.some((c) => c.slug === m.slug)); assert.equal(d.atk(0, m), d.info(m).atk);
  assert.equal(d.canTurn(1), false, 'it has just come'); const at = d.check(); assert.ok(!next(d).some((e) => e.token), 'and none comes by itself'); assert.notEqual(d.check(), at); assert.equal(d.canTurn(1), true, 'then it is a monster like the others'); d.turnTo(1); assert.equal(d.canAttack(1), true);
  d = room(0, 'small'); d.summon(d.me.hand[0].id, { hidden: true }); assert.equal(d.me.field.filter(Boolean).length, 1, 'not for one that is set'); d = room(0, 'mid'); d.me.field[0] = mon('small'); d.summon(d.me.hand[0].id, { tributes: [0] }); assert.equal(d.me.field.filter(Boolean).length, 1, 'nor for a big one'); d = room(0, 'small'); d.me.back[4] = null; d.summon(d.me.hand[0].id); assert.equal(d.me.field.filter(Boolean).length, 1, 'only with the spell on the table');
  d = room(0, 'small'); d.me.field = [mon('small'), mon('small'), null, mon('small'), mon('small')]; assert.deepEqual(kindsOf(d.summon(d.me.hand[0].id)), ['summon'], 'a full room');
  d = room(n - 1, 'small'); d.me.field[4] = null; const deck = d.me.deck.length; ev = d.summon(d.me.hand[0].id); assert.deepEqual(ev.slice(-2), [{ e: 'style', p: 0 }, { e: 'rise', p: 0, z: 4, slug: 'boss', from: 'deck' }]); assert.deepEqual([d.me.field[4].pos, d.canAttack(4), d.me.deck.length, blots(d.me)], ['atk', true, deck - 1, n], 'the pupils stay');
  d = room(n - 1, 'small', 'boss'); const [t, she] = d.me.hand; d.summon(t.id); assert.equal(d.me.field[4].id, she.id, 'she is taken from the hand first'); assert.equal(d.me.hand.length, 0); d = room(n - 1, 'small'); d.me.field[4] = mon('boss'); d.summon(d.me.hand[0].id); assert.equal(d.me.field.filter((x) => x?.slug === 'boss').length, 1, 'there is one headmistress'); d = room(n - 1, 'small'); d.me.deck = d.me.deck.filter((c) => c.slug !== 'boss'); assert.equal(d.summon(d.me.hand[0].id).filter((e) => e.e === 'style').length, 1);
});
test('a servant can be given up, falls for nothing in defence, and leaves no card behind', () => {
  const d = night(), c = inHand('boss'); d.me.hand = [c]; d.me.field[0] = servant('bonelet'); d.me.field[1] = servant('graveling'); assert.deepEqual(d.summon(c.id, { tributes: [0, 1] }).slice(0, 2).map((e) => [e.why, e.token]), [['tribute', true], ['tribute', true]]); assert.equal(d.me.grave.length, 0);
  d.finish(); d.me.field[0] = mon('boss'); d.foe.field[1] = servant('bonelet'); d.attack(0, 1); assert.equal(d.side[0].life, 8000); assert.equal(d.side[0].grave.length, 0);
  const e = night('Fish'), s = spell('sign'), g = inHand('small'); e.me.hand = [s]; e.foe.grave = [g]; e.foe.field[0] = servant('graveling'); assert.deepEqual(e.do({ a: 'play', id: s.id, at: 0 })[1], { e: 'destroy', p: 1, z: 0, slug: 'graveling', why: 'return', token: true }); assert.equal(e.foe.hand.length, 0); assert.deepEqual(e.foe.grave, [g], 'nobody else is taken for it');
});
test('servants lie in no deck and no hand; a deck without any calls the weakest of its small ones at half its strength', () => {
  const l = [...cards.slice(0, 3).map((c) => ({ ...c, deck: 'Undead' })), ...dust]; assert.ok(buildDeck(l, 'Undead').every((c) => !dust.some((x) => x.slug === c.slug)));
  const d = night('Undead', null, [{ slug: 'pup', deck: 'Undead', level: 3, atk: 1300, defense: 1100 }, { slug: 'dog', deck: 'Undead', level: 4, atk: 1800, defense: 1000 }]); assert.deepEqual(d.servants(0).map((c) => c.slug), dust.map((c) => c.slug)); for (const c of dust) delete d.cards[c.slug];
  assert.deepEqual(d.servants(0).map((c) => c.slug), ['pup']); d.servant(0); const m = d.me.field[2]; assert.deepEqual([m.slug, d.atk(0, m), d.def(0, m)], ['pup', 600, 500]); d.me.field = d.me.field.map(() => mon('small')); assert.deepEqual(d.servant(0), []);
});
test('Sports: who attacked makes way for a fresh teammate of the same size', () => {
  const d = styled('Sports'), m = mon('small', { plus: 900 }); d.me.field[0] = m; d.me.field[1] = mon('mid'); d.foe.field[0] = mon('wall'); d.attack(0, 0);
  const ev = d.finish(), n = STYLES.Sports.n; assert.equal(ev.find((e) => e.e === 'destroy').why, 'return'); assert.equal(d.foe.field[0].slug, 'small'); assert.notEqual(d.foe.field[0].id, m.id); assert.equal(d.foe.deck.at(-1).id, m.id);
  assert.equal(d.foe.field[0].pos, 'def'); assert.equal(d.atk(1 - d.player, d.foe.field[0]), 1800 + n); assert.equal(d.def(1 - d.player, d.foe.field[0]), 1300 + n); assert.equal(d.foe.field[1].slug, 'mid');
});
test('Myth: a statue that is attacked and still stands wakes, once: it turns to attack and is stronger for good', () => {
  const { n } = STYLES.Myth, at = (o = {}, slug = 'wall', way = 'Myth') => { const d = styled(null, way); d.foe.field[1] = mon(slug, { pos: 'def', ...o }); d.me.field[0] = mon('small'); d.me.field[2] = mon('small'); return [d, d.attack(0, 1), d.foe.field[1]]; };
  let [d, ev, m] = at(); assert.deepEqual(ev.slice(-3), [{ e: 'style', p: 1 }, { e: 'position', p: 1, z: 1, pos: 'atk', forced: true, slug: 'wall', woke: true }, { e: 'boost', p: 1, z: 1, by: n }]); assert.deepEqual([m.pos, d.atk(1, m), d.def(1, m), d.me.life], ['atk', 800 + n, 2100 + n, 7700]); next(d); next(d); assert.equal(d.atk(1, m), 800 + n, 'for good');
  m.pos = 'def'; ev = d.attack(2, 1); assert.ok(!ev.some((e) => e.woke)); assert.deepEqual([m.pos, d.def(1, m)], ['def', 2100 + n], 'once'); [d, ev, m] = at({ hidden: true }); assert.ok(ev.some((e) => e.woke)); assert.equal(m.hidden, false); [d, ev, m] = at({}, 'small'); assert.equal(d.foe.field[1], null, 'who falls does not wake'); assert.ok(!ev.some((e) => e.woke)); [d, ev, m] = at({}, 'wall', 'Fish'); assert.equal(m.pos, 'def');
  [d] = at(); d.foe.back[0] = spell('hush'); d.foe.field[1] = mon('wall', { pos: 'def' }); d.minds = ['ask', 'ask']; d.attack(2, 1); ev = d.do({ a: 'answer', z: 0 }); assert.ok(!ev.some((e) => e.woke), 'where no blow falls nobody wakes');
});
test('Dino: once a turn, after a battle that is won, the youngest grows up into the next size; nobody goes through a defender', () => {
  let d = styled('Dino'), a = mon('small'), b = mon('mid'); d.me.field[0] = b; d.me.field[1] = a; d.me.field[3] = mon('small', { hidden: true, pos: 'def' }); d.foe.field[0] = mon('wall', { pos: 'def', guard: -2000 }); d.foe.field[1] = mon('wall'); const n = d.me.deck.length, ev = d.attack(0, 0); assert.equal(d.foe.life, 8000, 'through a defender nothing is lost');
  assert.deepEqual(ev.slice(-3), [{ e: 'style', p: 0 }, { e: 'destroy', p: 0, z: 1, slug: 'small', why: 'return' }, { e: 'rise', p: 0, z: 1, slug: 'mid', from: 'deck', grew: 'small' }]); assert.deepEqual([d.me.field[1].pos, d.canAttack(1), d.me.deck.length, d.me.deck.at(-1).id], ['atk', false, n, a.id], 'it eats, and does not strike as well'); assert.ok(d.me.field[3].hidden);
  d.me.field[4] = mon('boss'); assert.ok(!d.attack(4, 1).some((e) => e.grew), 'once a turn'); next(d); assert.equal(d.canAttack(1), true); d.foe.field[0] = mon('wall'); d.me.field[1] = null; assert.equal(d.attack(0, 0).at(-1).slug, 'boss', 'a middle one becomes a giant'); assert.equal(d.me.field[0].slug, 'boss');
  d = styled(null, 'Dino'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.foe.field[0] = mon('boss'); d.foe.field[2] = mon('small', { pos: 'def' }); assert.deepEqual([d.attack(0, 0).at(-1).grew, d.foe.field[2].slug, d.foe.field[2].pos], ['small', 'mid', 'def'], 'also in the rival’s turn, where it stands');
  for (const [mine, theirs] of [[mon('small'), mon('small')], [mon('small'), mon('wall', { pos: 'def' })], [mon('boss'), mon('small')]]) { const x = styled('Dino'); x.me.field[0] = mine; x.foe.field[0] = theirs; assert.ok(!x.attack(0, 0).some((e) => e.grew), 'a tie, a wall that holds, a giant alone'); } const y = styled('Dino'); y.me.field[0] = mon('small'); y.foe.field[0] = mon('wall'); y.me.deck = [inHand('small')]; assert.ok(!y.attack(0, 0).some((e) => e.e === 'style')); assert.equal(y.me.field[0].slug, 'small');
});
test('Shadow: when one turns over the next face-down one in line follows, round the row, on either turn', () => {
  const set = (slug, o) => mon(slug, { pos: 'def', hidden: true, ...o }), night_ = (...two) => { const d = styled(...two); d.cards = { ...d.cards, shizuren: { slug: 'shizuren', level: 4, atk: 1500, defense: 1000 } }; return d; };
  let d = night_('Shadow'); d.me.field = [set('wall'), set('small'), mon('small'), set('shizuren'), null]; let ev = d.turnTo(1); assert.deepEqual(ev.slice(0, 5), [{ e: 'position', p: 0, z: 1, pos: 'atk' }, { e: 'style', p: 0 }, { e: 'position', p: 0, z: 3, pos: 'def', slug: 'shizuren', forced: true }, { e: 'effect', p: 0, z: 3, slug: 'shizuren' }, { e: 'draw', p: 0, card: d.me.hand[0] }]);
  assert.deepEqual(ev.slice(5), [{ e: 'style', p: 0 }, { e: 'position', p: 0, z: 0, pos: 'def', slug: 'wall', forced: true }]); assert.ok(d.me.field.every((m) => !m?.hidden)); assert.deepEqual([0, 1, 3].map((z) => d.canTurn(z)), [true, false, true], 'they have only shown themselves'); assert.equal(d.foe.life, 8000);
  d = night_(null, 'Shadow'); d.me.field[0] = mon('boss'); d.foe.field[4] = set('wall'); d.foe.field[1] = set('small'); ev = d.attack(0, 4); assert.equal(ev.find((e) => e.e === 'battle').flipped, true); assert.equal(d.foe.field[4], null); assert.equal(d.foe.field[1].hidden, false); assert.ok(ev.findIndex((e) => e.forced) < ev.findIndex((e) => e.e === 'battle'));
  d = night_(null, 'Shadow'); d.foe.back[4] = null; d.me.field[0] = mon('boss'); d.foe.field[4] = set('wall'); d.foe.field[1] = set('small'); d.attack(0, 4); assert.ok(d.foe.field[1].hidden, 'only with the spell on the table');
});
test('a monster goes to the chosen zone, never onto a taken one', () => {
  const d = styled(null), a = inHand('small'); d.me.hand = [a]; d.me.field[4] = mon('wall'); assert.throws(() => d.do({ a: 'summon', id: a.id, to: 4 })); assert.equal(d.me.hand.length, 1); d.do({ a: 'summon', id: a.id, to: 3 }); assert.equal(d.me.field[3].slug, 'small');
});
// ---- the signature cards
const sign = (way, set) => { const d = styled(way), c = spell('sign'); d.me.hand = [c]; set?.(d); return { d, c, n: STYLES[way].sign.n, play: (z) => d.do({ a: 'play', id: c.id, z }) }; };
test('Dragon: the call brings the dragon of an open rider out of the deck', () => {
  const { d, c } = sign('Dragon'); d.me.hand = [c]; d.me.deck.push(inHand('shenlao')); assert.equal(d.canPlay(c), false); d.me.field[2] = mon('kaivorn'); const n = d.me.deck.length; d.play(c.id); assert.ok(d.me.field.some((m) => m?.slug === 'shenlao')); assert.equal(d.me.deck.length, n - 1); assert.equal(d.me.summoned, false);
});
test('Fish: the strongest goes back to the hand', () => {
  const { d, c, play } = sign('Fish'); assert.equal(d.canPlay(c), false); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('boss'); const id = d.foe.field[1].id, ev = play(); assert.equal(ev.at(-1).why, 'return'); assert.deepEqual(d.foe.hand, [{ type: 'monster', slug: 'boss', id }]); assert.equal(d.foe.grave.length, 0); assert.ok(d.foe.field[0]);
});
test('Tech: the fallen become parts', () => {
  const { d, c, play } = sign('Tech'); d.me.field[0] = mon('small'); assert.equal(d.canPlay(c), false); d.me.grave.push(inHand('small'), inHand('boss')); const n = d.me.deck.length; assert.throws(() => play()); assert.throws(() => play(1)); play(0); assert.equal(d.atk(0, d.me.field[0]), 1800 + 1500); assert.equal(d.me.deck.length, n + 1); assert.equal(d.me.grave.filter((x) => x.type === 'monster').length, 1);
});
test('Sports: the next size comes in and attacks', () => {
  const { d, play } = sign('Sports'); d.me.field[0] = mon('small'); play(0); assert.equal(d.me.field[0].slug, 'mid'); assert.equal(d.canAttack(0), true); d.me.field[1] = mon('boss'); assert.deepEqual(d.aims({ kind: 'sign' }), [0]);
});
test('Myth: the first light wakes everybody who still sleeps, and they may attack', () => {
  const { d, c, play } = sign('Myth'), { n } = STYLES.Myth; assert.equal(d.canPlay(c), false, 'nobody to wake'); d.me.field[0] = mon('wall', { pos: 'def', awake: true }); assert.equal(d.canPlay(c), false); d.me.field[1] = mon('wall', { pos: 'def' }); d.me.field[2] = mon('small', { pos: 'def', hidden: true }); d.me.field[4] = mon('boss');
  const ev = play(); assert.deepEqual(ev.filter((e) => e.woke).map((e) => e.z), [1, 2, 4]); assert.deepEqual(d.me.field.map((m) => m && [m.pos, m.hidden, m.plus, m.guard ?? 0]), [['def', false, 0, 0], ['atk', false, n, n], ['atk', false, n, n], null, ['atk', false, n, n]]); assert.deepEqual([0, 1, 2, 4].map((z) => d.canAttack(z)), [false, true, true, true]); const s = spell('sign'); d.me.hand = [s]; assert.equal(d.canPlay(s), false, 'each of them once');
});
test('Candy: all rivals weaker, never below nothing', () => {
  const { d, n, play } = sign('Candy', (x) => { x.foe.field[0] = mon('wall', { plus: -700 }); x.foe.field[1] = mon('small'); }); play(); assert.equal(d.atk(1, d.foe.field[1]), 1800 - n); assert.equal(d.atk(1, d.foe.field[0]), 0);
});
test('Undead: servants on all free places, and a card', () => {
  const d = night(), c = spell('sign'); d.me.hand = [c]; d.me.field = [0, 1, 2, 3, 4].map(() => mon('small')); assert.equal(d.canPlay(c), false); d.me.field[0] = d.me.field[3] = null; const ev = d.do({ a: 'play', id: c.id }); assert.deepEqual(ev.map((e) => e.e), ['spell', 'summon', 'summon', 'draw']); assert.equal(d.me.field.filter((m) => m.token && m.pos === 'def').length, 2); assert.equal(d.me.hand.length, 1);
});
test('Dino: two attacks. Racer: past the defenders', () => {
  let { d, play } = sign('Dino', (x) => { x.me.field[0] = mon('boss'); x.foe.field[0] = mon('small'); x.foe.field[1] = mon('small'); }); play(0); d.attack(0, 0); assert.equal(d.canAttack(0), true); d.attack(0, 1); assert.equal(d.canAttack(0), false);
  ({ d, play } = sign('Racer', (x) => { x.me.field[0] = mon('small'); x.foe.field[0] = mon('wall', { pos: 'def' }); })); assert.equal(d.direct(0), false); assert.throws(() => d.attack(0)); play(0); assert.equal(d.direct(0), true); d.attack(0); assert.equal(d.foe.life, 6200 - STYLES.Racer.n); next(d); assert.equal(d.direct(0), false);
});
test('Shadow: a small one from the deck, set', () => {
  const { d, play } = sign('Shadow'), n = d.me.deck.length, ev = play(); assert.equal(ev.at(-1).hidden, true); assert.equal(d.me.deck.length, n - 1); const m = d.me.field.find(Boolean); assert.equal(m.hidden, true); assert.equal(m.pos, 'def');
});
test('Clockwork: for one turn the rival can only set', () => {
  const { d, play } = sign('Clockwork'), a = inHand('small'); play(); d.finish(); d.me.hand = [a]; const was = d.check(); assert.throws(() => d.do({ a: 'summon', id: a.id })); assert.equal(d.check(), was); d.do({ a: 'summon', id: a.id, hidden: true }); assert.ok(d.me.field.find(Boolean).hidden);
  d.finish(); d.finish(); const b = inHand('small'); d.me.hand = [b]; d.do({ a: 'summon', id: b.id }); assert.equal(d.me.field.filter((m) => m && !m.hidden).length, 1, 'one turn only');
});
test('Arcade: two levels at once, up to the last one. Band: loud together, for one turn. Western: all or nothing', () => {
  let { d, n, play } = sign('Arcade', (x) => { x.me.field[0] = mon('small'); x.me.field[1] = mon('small', { hidden: true, pos: 'def' }); }); assert.deepEqual(d.aims({ kind: 'sign' }), [0]); assert.deepEqual(play(0).at(-1), { e: 'lives', p: 0, z: 0, n: 1 + n, was: 1, up: true }); assert.equal(d.atk(0, d.me.field[0]), 1800 + n * STYLES.Arcade.n); d.me.field[0].lv = STYLES.Arcade.most - 1; const more = spell('sign'); d.me.hand = [more]; d.play(more.id, 0); assert.equal(d.me.field[0].lv, STYLES.Arcade.most);
  ({ d, n, play } = sign('Band', (x) => { for (const z of [0, 1, 2]) x.me.field[z] = mon('small'); })); play(); assert.equal(d.atk(0, d.me.field[0]), 1800 + 3 * n); d.finish(); assert.equal(d.atk(0, d.foe.field[0]), 1800);
  const seen = new Set(); for (let i = 1; i < 30; i++) { const c = spell('sign'); d = duel(i); d.side[0].style = 'Western'; d.me.hand = [c]; d.foe.field[1] = mon('boss'); const ev = d.play(c.id), heads = ev.find((e) => e.e === 'coin').heads; seen.add(heads); assert.equal(!d.foe.field[1], heads); assert.equal(d.me.life, heads ? 8000 : 8000 - STYLES.Western.sign.n); } assert.equal(seen.size, 2);
});
test('monsters marked extra stay beside the deck, for later', () => {
  const list = buildDeck([...cards, { slug: 'fused', level: 9, atk: 3500, defense: 3000, extra: true }], 'Tech'); assert.equal(list.length, 33); const d = new Duel(cards, list, buildDeck(cards, 'Tech'), 3, ['Tech', 'Tech']); assert.equal(d.side[0].deck.length + d.side[0].hand.length, 32); assert.deepEqual(d.side[0].extra.map((c) => c.slug), ['fused']); assert.equal(d.side[1].extra.length, 0);
});
test('every style: 30 cards and two of the deck\u2019s own spell, known spells, legal duels to the end', () => {
  for (const [k, s] of Object.entries(STYLES)) {
    assert.equal(s.mix.reduce((a, b) => a + b) + Object.values(s.spells).reduce((a, b) => a + b), 30, k); assert.ok(Object.keys(s.spells).every((x) => SPELLS[x])); assert.ok(s.spells.sign >= 2 && s.spells.sign <= 3 && Math.max(...Object.values(s.spells)) <= RULES.copies, k);
    for (const o of Object.keys(STYLES)) for (let seed = 1; seed <= 4; seed++) {
      const d = new Duel(cards, buildDeck(cards.slice(0, 3), k), buildDeck(cards.slice(0, 3), o), seed, [k, o]); d.begin();
      for (let i = 0; d.winner === null; i++) {
        assert.ok(i < 3000); const f = think(d); if (f) f(); else d.finish();
        assert.ok(whole(d, 64), `${k} against ${o}: cards lost or doubled`); // the dead may change sides
      }
    }
  }
});
test('Candy: cakes that are given up become tiers, and one small one a turn; a lost battle takes only the top one', () => {
  const { n } = STYLES.Candy, d = styled('Candy'), c = inHand('boss'), [a, b, mid] = ['small', 'small', 'mid'].map(inHand), two = [mon('small'), mon('wall')]; d.me.field[0] = two[0]; d.me.field[1] = two[1]; d.me.hand = [c, a, b, mid]; const all_ = lying(d).length, dock = (x) => d.do({ a: 'dock', id: x.id, z: 2 });
  assert.deepEqual(d.summon(c.id, { tributes: [0, 1] }).at(-1), { e: 'boost', p: 0, z: 2, by: 2 * n, kept: 2 }); const m = d.me.field[2]; assert.deepEqual([d.atk(0, m), d.def(0, m), d.me.grave.length], [2900 + 2 * n, 2300 + 2 * n, 0]); assert.equal(d.canDock(mid), false, 'only a small one'); assert.deepEqual(dock(a), [{ e: 'dock', p: 0, z: 2, slug: 'small', id: a.id, by: n }]); assert.throws(() => dock(b), undefined, 'once a turn'); assert.deepEqual([d.atk(0, m), d.def(0, m)], [2900 + 3 * n, 2300 + 3 * n]); next(d); dock(b); assert.equal(lying(d).length, all_);
  d.finish(); d.me.field = [1, 2, 3, 4, 5].map(() => mon('boss', { plus: 3000 })); const ev = d.attack(0, 2); assert.deepEqual(ev.slice(1), [{ e: 'style', p: 0 }, { e: 'shed', p: 0, z: 2, slug: 'small', id: b.id, by: -n }, { e: 'life', p: 0, by: -(5900 - 2900 - 4 * n), now: 8000 - (3000 - 4 * n), blow: true }]); assert.equal(d.atk(0, m), 2900 + 3 * n); assert.equal(d.foe.grave.at(-1).id, b.id);
  d.foe.life = 99999; for (const [z, left] of [[1, 2], [2, 1], [3, 0]]) { d.attack(z, 2); assert.equal(d.foe.field[2].parts.length, left); } assert.deepEqual([d.atk(0, m), d.def(0, m)], [2900, 2300]); d.attack(4, 2); assert.equal(d.foe.field[2], null, 'a plain cake falls'); assert.equal(lying(d).filter((x) => x.id < 5000).length - 5, all_);
  const e = styled('Candy'); e.me.field[0] = mon('small', { parts: [{ slug: 'small', id: 7001 }], plus: n }); e.me.field[1] = mon('wall'); e.foe.field[0] = mon('boss'); e.attack(0, 0); assert.equal(e.me.field[0].parts.length, 0, 'also when it strikes'); e.me.field[0].parts = [{ slug: 'small', id: 7002 }]; const g = inHand('boss'); e.me.hand = [g]; e.summon(g.id, { tributes: [0, 1] }); assert.equal(e.me.field.find(Boolean).parts.length, 3, 'a cake with tiers brings all of them along');
  e.finish(); const s = spell('smite'); e.me.hand = [s]; e.play(s.id, undefined, 2); assert.equal(e.foe.field[2], null); assert.equal(e.foe.grave.filter((x) => x.slug).length, 5, 'without a battle no tier helps'); const o = styled('Candy'); o.me.field[0] = mon('small'); o.me.hand = [inHand('small')]; o.me.back[4] = null; assert.equal(o.canDock(o.me.hand[0]), false);
});
test('Clockwork: every card played is two hours, every gear lost one back; at twelve the bell destroys whoever stands open on the other side', () => {
  const { n, step } = STYLES.Clockwork, d = styled('Clockwork'), own = d.me, [a, b] = ['small', 'small'].map(inHand), [burn, hush] = ['burn', 'hush'].map(spell); own.hand = [a, b, burn, hush]; assert.deepEqual([n, step], [12, 2]);
  assert.deepEqual(d.summon(a.id).at(-1), { e: 'count', p: 0, now: 2 }); d.play(burn.id); assert.equal(own.count, 4); d.set(hush.id); assert.equal(own.count, 4, 'what is only laid down is not played yet'); d.play(hush.id); assert.equal(own.count, 6); own.summoned = false; d.summon(b.id, { hidden: true }); assert.equal(own.count, 8, 'a monster that is set is a card as well');
  d.finish(); d.me.hushed = false; d.me.field[0] = mon('boss'); d.me.field[1] = mon('mid'); d.me.field[2] = mon('wall', { hidden: true, pos: 'def' }); assert.deepEqual(d.attack(0, 2).at(-1), { e: 'count', p: 0, now: 7 }); own.count = n - step; own.back[0] = spell('hush'); d.minds = ['ask', 'ask']; d.attack(1, 1); const ev = d.do({ a: 'answer', z: 0 });
  assert.deepEqual(ev.slice(1), [{ e: 'count', p: 0, now: n }, { e: 'bell', p: 0 }, { e: 'destroy', p: 1, z: 0, slug: 'boss', why: 'effect' }, { e: 'destroy', p: 1, z: 1, slug: 'mid', why: 'effect' }, { e: 'count', p: 0, now: 0, out: true }], 'also in the rival’s turn, and nobody is left to attack'); assert.ok(d.me.field[2], 'what lies face-down hears nothing'); assert.ok(own.field[1]);
  const e = styled('Clockwork'), big = inHand('boss'); e.me.field[0] = mon('small'); e.me.field[1] = mon('small'); e.me.hand = [big]; e.summon(big.id, { tributes: [0, 1] }); assert.equal(e.me.count, 2, 'who is given up is not lost'); e.bounce(0, e.me.field.findIndex(Boolean)); assert.deepEqual(e.after(), []); e.me.count = 0; e.me.field[0] = mon('small'); e.foe.field[0] = mon('boss'); assert.ok(!e.attack(0, 0).some((x) => x.e === 'count'), 'never below nothing'); assert.equal(e.me.count, 0);
  const c = styled('Clockwork'), s = spell('burn'); c.me.back[4] = null; c.me.hand = [s]; c.play(s.id); assert.equal(c.me.count, 0, 'only with the spell on the table');
});
test('Arcade: a level up for a battle won, one down for a battle lost, and only level one falls. Racer: a gear for every attack. Band: once more. Western: heads or tails', () => {
  let d = styled('Arcade'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall'); d.foe.field[1] = mon('boss'); const up_ = STYLES.Arcade.n, hero = d.me.field[0]; assert.deepEqual(d.attack(0, 0).at(-1), { e: 'lives', p: 0, z: 0, n: 2, was: 1, up: true }); assert.equal(d.atk(0, hero), 1800 + up_); next(d); let fall = d.attack(0, 1); assert.deepEqual(kindsOf(fall), ['battle', 'style', 'lives', 'life']); assert.deepEqual(fall[2], { e: 'lives', p: 0, z: 0, n: 1, was: 2, up: false }); assert.equal(d.me.life, 8000 - (2900 - 1800 - up_), 'the life is lost all the same'); assert.equal(d.atk(0, hero), 1800); next(d); d.attack(0, 1); assert.equal(d.me.field[0], null);
  d = styled('Arcade'); d.me.field[0] = mon('small', { lv: STYLES.Arcade.most }); d.foe.field[0] = mon('wall'); assert.ok(!d.attack(0, 0).some((e) => e.e === 'lives'), 'there is a last level'); assert.equal(d.atk(0, d.me.field[0]), 1800 + (STYLES.Arcade.most - 1) * up_); d = styled(null, 'Arcade'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('small', { lv: 2, pos: 'def' }); d.attack(0, 0); assert.deepEqual([d.foe.field[0].lv, d.foe.field[0].pos, d.foe.life], [1, 'def', 8000]); d.attack(1, 0); assert.equal(d.foe.field[0], null); d = styled(null, 'Arcade'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('mid'); d.attack(0, 0); assert.equal(d.foe.field[0].lv, 2, 'also in the rival’s turn');
  d = styled('Racer'); const a = inHand('small'); d.me.hand = [a]; d.summon(a.id); const { n } = STYLES.Racer, m = d.me.field[2]; assert.equal(d.atk(0, m), 1800 + n); const shifts = []; d.foe.life = 99999; for (const g of [2, 3, 3]) { const ev = d.attack(2); assert.equal(d.atk(0, m), 1800 + g * n); assert.equal(d.gear(m), g); shifts.push(ev.find((e) => e.e === 'gear')); next(d); } assert.deepEqual(shifts, [{ e: 'gear', p: 0, z: 2, n: 2, was: 1 }, { e: 'gear', p: 0, z: 2, n: 3, was: 2 }, undefined]); d.finish(); d.finish(); assert.equal(d.atk(0, m), 1800 + n, 'who rests is back in first gear');
  d = styled('Band'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small'); d.foe.field[2] = mon('small'); d.attack(0, 0); assert.equal(d.canAttack(0), true); assert.equal(d.atk(0, d.me.field[0]), 2900 + STYLES.Band.n); d.attack(0, 1); assert.equal(d.canAttack(0), false);
  const seen = new Set(); for (let i = 0; i < 40; i++) { d = duel(i + 1); d.side[0].style = 'Western'; d.side[0].back[4] = { ...spell('way'), up: true }; d.me.field[0] = mon('small'); const ev = d.attack(0); assert.equal(ev[0].e, 'coin'); seen.add(8000 - d.foe.life); } assert.deepEqual([...seen].sort(), [1800, 1800 + STYLES.Western.n]);
});

test('the texts name the numbers that the rules use, as a number or as a word', () => {
  const all = [...Object.entries(STYLES), ...Object.entries(SPELLS), ...Object.entries(STYLES).map(([k, s]) => [`${k} card`, s.sign])];
  const WORDS = { 2: 'two|second|twice', 3: 'three|third', 4: 'four|fourth', 5: 'five|fifth', 12: 'twelve|twelfth' }, says = (s, n) => s.text.includes(String(pt(n))) || (!!WORDS[n] && new RegExp(`\\b(${WORDS[n]})\\b`, 'i').test(s.text)); assert.ok(says({ text: 'the fourth part' }, 4) && !says({ text: 'often' }, 3));
  for (const [k, s] of all) { for (const x of ['n', 'step', 'most']) if (s[x] > (x === 'n' ? 2 : 1) && !(k === 'Arcade' && x === 'most') && k !== 'Pixel') assert.ok(says(s, s[x]), `${k}, ${x} ${s[x]}: ${s.text}`); }
  assert.equal(spellOf('sign', 'Fish').name, STYLES.Fish.sign.name); assert.equal(spellOf('burn', 'Fish'), SPELLS.burn);
});
test('no text of a card is longer than 160 letters', () => {
  const long = [...Object.entries(STYLES), ...Object.entries(SPELLS), ...Object.entries(STYLES).map(([k, s]) => [`${k} card`, s.sign])].filter(([, s]) => s.text.length > 160).map(([k, s]) => `${k}: ${s.text.length} letters`); assert.deepEqual(long, []);
});
test('the screen shows the numbers the rules count with, 2900 and not 29, and every one of them is a full hundred', () => {
  const texts = [...Object.values(STYLES).flatMap((s) => [s.text, s.sign?.text, s.make?.text]), ...Object.values(SPELLS).map((s) => s.text), ...Object.keys(EFFECTS).map((k) => effectText(k))].filter(Boolean);
  for (const t of texts) for (const [n] of t.matchAll(/\d+/g)) assert.ok(+n < 10 || +n % 100 === 0, t);
  assert.deepEqual([2900, 100, -400, 0, 3].map(pt), [2900, 100, -400, 0, 3]);
  const all = JSON.parse(readFileSync(new URL('../assets/monsters/index.json', import.meta.url))); for (const c of all) assert.ok(c.atk % 100 === 0 && c.defense % 100 === 0, c.slug);
  for (const s of [...Object.values(STYLES), ...Object.values(EFFECTS)]) for (const n of [s.n, s.pay, s.most]) assert.ok(!(n >= 100) || n % 100 === 0, `${s.name ?? s.deed} ${n}`);
});
test('no hidden help: whoever is far behind draws one card like anybody else', () => {
  const d = duel(); d.foe.life = 1000; d.finish(); assert.equal(d.me.hand.length, 1);
});

test('Arcade: without the deck’s own spell levels are worth nothing, but they are not lost', () => {
  const { d, play } = sign('Arcade', (x) => { x.me.field[0] = mon('small'); x.me.field[1] = mon('small'); }); play(0); d.play((d.me.hand = [spell('sign')])[0].id, 1); const way = d.me.back[4]; d.me.back[4] = null; assert.equal(d.atk(0, d.me.field[0]), 1800); d.foe.field[0] = mon('boss'); d.attack(0, 0); assert.equal(d.me.field[0], null, 'nothing catches its fall');
  d.me.back[4] = way; assert.equal(d.atk(0, d.me.field[1]), 1800 + STYLES.Arcade.sign.n * STYLES.Arcade.n); d.attack(1, 0); assert.equal(d.me.field[1].lv, STYLES.Arcade.sign.n);
});
test('Garden: nothing to harvest without a seed', () => {
  const { d, c } = sign('Garden'); d.me.field[0] = mon('small'); assert.equal(d.canPlay(c), false); d.me.back[1] = { type: 'monster', slug: 'small', id: 77, up: true, seed: 2 }; assert.equal(d.canPlay(c), true); d.me.field = Array.from({ length: 5 }, () => mon('small')); assert.equal(d.canPlay(c), false, 'nor without a place');
});
test('nothing happens after the end', () => {
  for (const two of [[null, 'Candy'], ['Candy', null]]) { const d = styled(...two); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small', { plus: 1100 }); d.me.field[0].plus = 100; d.foe.life = 100; assert.equal(d.attack(0, 0).at(-1).e, 'win'); }
});
test('a face-down monster that goes back is marked as unknown', () => {
  const { d, play } = sign('Fish'); d.foe.field[0] = mon('boss', { hidden: true, pos: 'def' }); assert.equal(play().at(-1).hidden, true); assert.equal(d.foe.hand.length, 1);
  const e = sign('Sports'); e.d.me.field[0] = mon('small', { hidden: true, pos: 'def' }); assert.equal(e.play(0).find((x) => x.e === 'destroy').hidden, true);
});
test('the rival takes a win that lies on the table', () => {
  const run = (d) => { for (let f = think(d); f && d.winner === null; f = think(d)) f(); return d.winner; };
  let d = duel(); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.me.hand = [inHand('boss')]; d.foe.life = 3500; assert.equal(run(d), 0, 'does not give up both attackers for a bigger one');
  d = duel(); d.me.field[0] = mon('mid'); d.foe.field[0] = mon('wall'); d.foe.field[1] = mon('small'); d.foe.life = 1500; assert.equal(run(d), 0, 'strikes the weak one when that ends the duel');
});
test('the rival wastes nothing plain to see', () => {
  let d = styled('Magician'); d.me.back[4] = null; d.me.ground = spell('field'); d.me.hand = [spell('field')]; assert.equal(think(d), null, 'no second field where it leaves no ink');
  d = duel(); d.me.field[0] = mon('mid', { pos: 'def' }); d.me.hushed = true; assert.equal(think(d), null, 'stays in defence while it cannot attack');
  const low = [...cards, { slug: 'thin', level: 4, atk: 1800, defense: 900 }]; d = new Duel(low, buildDeck(cards), buildDeck(cards), 1); d.begin(); d.turn = 3; d.me.hand = [inHand('thin')]; d.foe.field[0] = mon('mid'); think(d)(); assert.equal(d.me.field.find(Boolean).hidden, true, 'sets a weak one instead of offering it');
  d = styled('Arcade'); d.me.field[0] = mon('small', { lv: 4 }); d.me.hand = [inHand('mid')]; const f = think(d); f?.(); assert.equal(d.me.field[0]?.lv, 4, 'keeps the one that has climbed');
});

// ---- the decks of the second set
test('Trooper: whoever holds out gets the strongest small one of the deck at the start of the turn; the third landing brings the guns', () => {
  const d = styled('Trooper'), { n } = STYLES.Trooper; assert.equal(n, 3); next(d); assert.equal(d.me.count, 0, 'nobody lands on an empty table'); d.me.field[0] = mon('wall', { pos: 'def' }); d.me.deck.unshift(spell('mend'), inHand('wall')); const deck = d.me.deck.length; let ev = next(d); assert.deepEqual(ev.slice(2), [{ e: 'count', p: 0, now: 1 }, { e: 'style', p: 0 }, { e: 'rise', p: 0, z: 2, slug: 'small', from: 'deck' }]); assert.equal(d.me.deck.length, deck - 2);
  assert.deepEqual([d.me.field[2].pos, d.canTurn(2)], ['def', false]); d.foe.field[0] = mon('boss'); d.foe.field[3] = mon('wall', { hidden: true, pos: 'def' }); ev = next(d); assert.deepEqual([d.me.count, d.canTurn(2), d.me.field.filter(Boolean).length], [2, true, 3]); assert.ok(d.foe.field[0]); ev = next(d);
  assert.deepEqual(ev.slice(2).map((e) => [e.e, e.p, e.z ?? e.now]), [['count', 0, 3], ['style', 0, undefined], ['rise', 0, 3], ['guns', 0, undefined], ['destroy', 1, 0], ['destroy', 1, 3], ['count', 0, 0]]); assert.ok(d.foe.field.every((m) => !m), 'also who lies face-down'); assert.equal(d.canAttack(0), false); d.turnTo(0); d.attack(0); assert.equal(d.foe.life, 8000 - 800, 'the way is free'); assert.equal(d.me.count, 0, 'then it begins anew');
  const e = styled('Trooper', 'Starship'); e.me.field[0] = mon('small'); e.foe.field[1] = mon('small'); e.me.count = n - 1; e.finish(); e.me.shield = true; e.finish(); assert.ok(e.foe.field[1], 'behind the shields nobody falls'); e.me.count = 1; e.me.field = [null, null, null, null, null]; next(e); assert.equal(e.me.count, 1, 'an empty table loses time, not the landings before'); e.me.field[0] = mon('small'); e.me.back[4] = null; assert.ok(!next(e).some((x) => x.e === 'rise'));
  const g = styled('Trooper', 'Fish'); g.me.field[0] = mon('small'); g.foe.field[0] = mon('boss', { belly: [inHand('small')] }); g.me.count = n - 1; assert.equal(next(g).at(-1).from, 'belly', 'whoever was swallowed swims free at once');
});
test('Trooper: one is given up, the two strongest open rivals fall', () => {
  const { d, c, play } = sign('Trooper'); d.me.field[1] = mon('small'); d.foe.field[4] = mon('boss', { hidden: true, pos: 'def' }); assert.equal(d.canPlay(c), false); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('mid', { pos: 'def' }); d.foe.field[3] = mon('boss');
  assert.throws(() => play()); assert.throws(() => play(0)); assert.deepEqual(play(1).slice(1).map((e) => [e.e, e.p, e.z, e.why]), [['destroy', 0, 1, 'tribute'], ['destroy', 1, 3, 'spell'], ['destroy', 1, 1, 'spell']]); assert.deepEqual(d.foe.field.map((m) => m?.slug ?? null), ['small', null, null, null, 'boss']);
});
test('Bird: the whole flock may leave, also who has just come; a trap catches it before that, and a duel can be won against an empty sky', () => {
  const d = styled('Bird'), a = inHand('small'); d.me.hand = [a]; d.me.field[0] = mon('small'); d.me.field[1] = mon('boss', { pos: 'def' }); const all_ = lying(d).length; d.summon(a.id); for (const z of [0, 1, 2]) { assert.ok(d.canFly(z)); d.do({ a: 'fly', z }); } assert.ok(d.me.field.every((m) => !m)); assert.equal(lying(d).length, all_);
  d.finish(); d.me.field[3] = mon('small'); d.attack(3); assert.equal(d.foe.life, 6200); const ev = d.finish(); assert.deepEqual(ev.filter((e) => e.e === 'alight').map((e) => e.z), [0, 1, 2]); assert.deepEqual([d.me.field[1].pos, d.canTurn(1)], ['def', true], 'it lands as it took off'); assert.deepEqual([0, 1, 2].map((z) => d.me.field[z].dash), [1, 1, 1].map((x) => x * STYLES.Bird.n));
  const e = styled('Bird'); e.me.field[0] = mon('small'); e.foe.back[0] = spell('mirror'); e.attack(0); assert.equal(e.me.field[0], null); assert.equal(e.canFly(0), false); const f = styled('Bird'); f.me.field[0] = mon('small'); f.do({ a: 'fly', z: 0 }); f.finish(); f.me.field[0] = mon('small'); f.foe.life = 1800; f.attack(0); assert.equal(f.winner, 1);
});
test('Bird: the storm throws all open rivals into defence, and nobody attacks in the next turn', () => {
  const { d, c, play } = sign('Bird'); assert.equal(d.canPlay(c), false); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('mid', { pos: 'def' }); d.foe.field[2] = mon('boss'); d.foe.field[3] = mon('wall', { hidden: true, pos: 'def' });
  const ev = play(); assert.deepEqual(ev.slice(1).map((e) => [e.e, e.p, e.z]), [['position', 1, 0], ['position', 1, 2], ['hush', 1, undefined]]); assert.ok(d.foe.field.every((m) => !m || m.pos === 'def')); assert.equal(d.canPlay(spell('sign')), false, 'not twice for the same turn');
  d.finish(); d.turnTo(2); assert.equal(d.canAttack(2), false); next(d); assert.equal(d.canAttack(2), true);
});
test('Starship: once a turn the mark is laid on an open rival monster; while it lies there that one is weaker for every ship', () => {
  const d = styled('Starship'), { n } = STYLES.Starship, boss = mon('boss'), mid = mon('mid', { pos: 'def' }), pull = (t) => d.do({ a: 'pull', t }), as = (m) => [d.atk(1, m), d.def(1, m)]; d.foe.field[0] = boss; d.foe.field[1] = mid; d.foe.field[2] = mon('wall', { hidden: true, pos: 'def' }); assert.equal(d.canPull(0), false, 'no ship, no aim');
  d.me.field[0] = mon('small'); d.me.field[1] = mon('mid'); d.me.field[2] = mon('wall', { hidden: true, pos: 'def' }); assert.deepEqual([0, 1, 2, 3].map((t) => d.canPull(t)), [true, true, false, false]); const was = d.check(); for (const t of [2, 3, 7, undefined]) assert.throws(() => pull(t)); assert.equal(d.check(), was);
  assert.deepEqual(pull(0), [{ e: 'style', p: 0 }, { e: 'aim', p: 0, z: 1, t: 0, id: boss.id }]); assert.deepEqual([as(boss), as(mid)], [[2900 - 3 * n, 2300 - 3 * n], [2400, 2000]]); assert.throws(() => pull(1), undefined, 'once a turn'); assert.equal(d.canAttack(1), true, 'beside the attack'); d.me.field[2] = null; assert.deepEqual(as(boss), [2900 - 2 * n, 2300 - 2 * n], 'every ship lost is a gun less');
  d.finish(); assert.equal(d.atk(1, boss), 2900 - 2 * n, 'also in the rival’s turn'); assert.throws(() => pull(0), undefined, 'the rival has no such guns'); d.finish(); assert.deepEqual([d.canPull(0), d.canPull(1)], [false, true]); pull(1); assert.deepEqual([as(boss), as(mid)], [[2900, 2300], [2400 - 2 * n, 2000 - 2 * n]], 'there is one mark'); const way = d.me.back[4]; d.me.back[4] = null; assert.deepEqual(as(mid), [2400, 2000]); d.me.back[4] = way;
  d.bounce(1, 1); d.finish(); d.me.field[0] = mon('small'); const c = d.me.hand.find((x) => x.id === mid.id); d.summon(c.id, { tributes: [0] }); assert.equal(d.atk(1, d.me.field.find((m) => m?.id === mid.id)), 2400, 'whoever leaves the table is rid of it'); d.finish(); d.foe.field[0] = mon('wall'); d.me.field = [1, 2, 3, 4, 5].map(() => mon('small')); pull(0); assert.equal(d.atk(1, d.foe.field[0]), 0, 'never below nothing'); assert.equal(d.attack(0, 0).find((e) => e.e === 'battle').against, 0);
});
test('Starship: behind the shields nobody falls until its next turn begins, but life is lost, and what goes back goes back', () => {
  let { d, c, play } = sign('Starship'); d.me.field[0] = mon('small'); d.me.field[1] = mon('wall', { pos: 'def' }); play(); assert.equal(d.canPlay(spell('sign')), false); assert.ok(c);
  d.foe.back[0] = spell('mirror'); d.foe.field[0] = mon('mid'); const ev = d.attack(0, 0); assert.deepEqual(ev.map((e) => e.e), ['snare', 'style', 'battle', 'style', 'life']); assert.equal(ev[1].kind, 'sign'); assert.ok(d.me.field[0]); assert.equal(d.me.life, 7400); assert.ok(d.foe.field[0]);
  d.finish(); d.me.hand = [spell('smite'), spell('sign')]; d.me.style = 'Fish'; d.attack(0, 1); d.play(d.me.hand[0].id, undefined, 1); assert.ok(d.foe.field[0] && d.foe.field[1]); d.play(d.me.hand[0].id, undefined, 0); assert.equal(d.foe.field[0], null, 'back to the hand is not destroyed'); assert.equal(d.foe.hand.length, 1);
  d.finish(); d.me.life = 8000; d.foe.field[0] = mon('boss'); d.finish(); d.attack(0, 1); assert.equal(d.foe.field[1], null, 'the shields are down again');
  ({ d, play } = sign('Starship')); play(); const a = inHand('small'); d.me.hand = [a]; d.foe.back[0] = spell('pit'); d.summon(a.id); assert.ok(d.me.field[2]);
  ({ d, play } = sign('Norse')); d.foe.shield = true; for (const z of [0, 1]) { d.me.field[z] = mon('small'); d.foe.field[z] = mon('small'); } assert.deepEqual(play().slice(1).map((e) => [e.e, e.p]), [['style', 1], ['destroy', 0], ['destroy', 0]], 'said once');
});
test('Puppy: a small one that is summoned brings the weakest small one along, a big or a set one nobody', () => {
  const d = styled('Puppy'), a = inHand('small'), b = inHand('small'), c = inHand('mid'); d.me.hand = [a, b, c]; d.me.deck.push(inHand('wall')); const n = d.me.deck.length;
  assert.deepEqual(d.summon(a.id).map((e) => e.e), ['summon', 'style', 'rise']); assert.deepEqual(d.me.field.map((m) => m && [m.slug, m.pos, m.hidden]), [null, ['wall', 'def', false], ['small', 'atk', false], null, null]); assert.equal(d.me.deck.length, n - 1); assert.equal(d.canTurn(1), false);
  next(d); d.summon(b.id, { hidden: true }); assert.equal(d.me.field.filter(Boolean).length, 3); next(d); d.summon(c.id, { tributes: [1] }); assert.equal(d.me.field.filter(Boolean).length, 3);
  const e = styled('Puppy'), x = inHand('small'); e.me.hand = [x]; e.foe.back[0] = spell('pit'); e.summon(x.id); assert.ok(e.me.field.every((m) => !m), 'whoever is caught calls nobody');
});
test('Puppy: a card for each monster, not more than the text says', () => {
  const { d, c, n, play } = sign('Puppy'); assert.equal(d.canPlay(c), false); d.me.field[0] = mon('small'); play(); assert.equal(d.me.hand.length, 1); d.me.field = [0, 1, 2, 3, 4].map(() => mon('small')); const s = spell('sign'); d.me.hand = [s]; d.play(s.id); assert.equal(d.me.hand.length, n);
});
test('Egypt: whoever the insects beat in battle lies wrapped in its place and blocks it, three at most, and each makes them stronger', () => {
  const { n, most } = STYLES.Egypt, d = styled('Egypt'), a = mon('boss'), foe = d.foe; assert.equal(most, 3); d.me.field[0] = a; d.me.field[1] = mon('boss'); foe.field[0] = mon('mid'); foe.field[1] = mon('small', { pos: 'def' }); const beaten = foe.field[0].id; assert.deepEqual(d.attack(0, 0).slice(-2), [{ e: 'style', p: 0 }, { e: 'wrap', p: 1, z: 0, slug: 'mid' }]);
  assert.deepEqual(foe.tomb, ['mid', null, null, null, null]); assert.equal(foe.grave.at(-1).id, beaten, 'the card itself stays with its owner'); assert.equal(d.atk(0, a), 2900 + n); assert.equal(d.def(0, a), 2300); d.attack(1, 1); assert.equal(d.atk(0, a), 2900 + 2 * n);
  d.finish(); const c = inHand('small'); d.me.hand = [c]; const was = d.check(); for (const to of [0, 1]) assert.throws(() => d.do({ a: 'summon', id: c.id, to })); assert.equal(d.check(), was); d.do({ a: 'summon', id: c.id, to: 3 }); d.attack(3, 0); assert.deepEqual(foe.tomb.map((x) => !!x), [true, true, false, true, false], 'also who runs into one of them'); assert.equal(d.atk(0, a), 2900 + 3 * n); d.finish(); foe.field[2] = mon('small'); d.attack(0, 2); assert.equal(foe.tomb[2], null, 'three are enough'); assert.equal(d.atk(0, a), 2900 + most * n);
  d.finish(); d.me.field[2] = mon('small'); d.me.field[4] = mon('small'); d.me.hand = [c]; d.me.hand[0] = inHand('small'); assert.equal(d.canSummon(d.me.hand[0]), false, 'no room is left'); const b = inHand('boss'); d.me.hand = [b]; assert.ok(d.canSummon(b)); d.summon(b.id, { tributes: [2, 4] }); assert.equal(d.me.field[2].slug, 'boss', 'in the place of those who are given up');
  const e = styled('Egypt'); e.me.field[0] = mon('boss'); e.foe.field[0] = mon('small', { token: true }); assert.ok(!e.attack(0, 0).some((x) => x.e === 'wrap'), 'a servant is dust'); const s = spell('smite'); e.foe.field[1] = mon('small'); e.me.hand = [s]; e.play(s.id, undefined, 1); assert.ok(e.foe.tomb.every((x) => !x), 'only in battle'); const g = styled('Egypt'); g.me.field[0] = mon('boss'); g.foe.field[0] = mon('small'); g.foe.life = 100; g.attack(0, 0); assert.equal(g.winner, 0); assert.ok(g.foe.tomb.every((x) => !x), 'nothing happens after the end');
  const o = styled(null, 'Egypt'); o.me.field[0] = mon('small'); o.me.field[1] = mon('small'); o.foe.field[0] = mon('boss'); o.foe.back[4] = null; o.attack(0, 0); assert.ok(o.me.tomb.every((x) => !x), 'only with the spell on the table');
});
test('Egypt: the scale takes the strongest open one of each side, and life from a side without one', () => {
  let { d, c, n, play } = sign('Egypt'); d.foe.field[0] = mon('boss', { hidden: true, pos: 'def' }); assert.equal(d.canPlay(c), false); d.me.field[0] = mon('small'); d.me.field[1] = mon('mid'); d.foe.field[2] = mon('boss'); d.foe.field[3] = mon('small'); play(); assert.deepEqual([d.me.field[1], d.foe.field[2]], [null, null]); assert.ok(d.me.field[0] && d.foe.field[0] && d.foe.field[3]); assert.equal(d.me.life + d.foe.life, 16000);
  ({ d, c, play } = sign('Egypt')); d.foe.field[2] = mon('boss'); d.me.life = n; assert.equal(d.canPlay(c), false, 'nobody dies of the price'); d.me.life = n + 100; play(); assert.equal(d.foe.field[2], null); assert.equal(d.me.life, 100);
  ({ d, play } = sign('Egypt')); d.me.field[2] = mon('small'); d.foe.life = n; play(); assert.equal(d.winner, 0);
});
test('Norse: stronger for every 1000 life lost, up to a limit, and never for life won', () => {
  const d = styled('Norse'), { n, most } = STYLES.Norse, plus = (life) => { d.me.life = life; return d.atk(0, d.me.field[0]) - 1800; }; d.me.field[0] = mon('small'); d.foe.field[0] = mon('small');
  assert.deepEqual([9000, 8000, 7001, 7000, 4500].map(plus), [0, 0, 0, n, 3 * n]); assert.equal(plus(1), Math.min(most, 7 * n)); assert.ok(STYLES.Norse.text.includes(String(pt(most)))); d.foe.life = 1; assert.equal(d.atk(1, d.foe.field[0]), 1800);
});
test('Norse: the winter takes everybody, on both sides', () => {
  const { d, c, play } = sign('Norse'); assert.equal(d.canPlay(c), false); d.me.field[0] = mon('small'); d.foe.field[1] = mon('boss'); d.foe.field[3] = mon('wall', { hidden: true, pos: 'def' }); const ev = play(); assert.deepEqual(ev.slice(1).map((e) => [e.p, e.z, e.why]), [[1, 1, 'spell'], [1, 3, 'spell'], [0, 0, 'spell']]); assert.ok(d.side.every((s) => s.field.every((m) => !m) && s.grave.some((x) => x.type === 'monster')));
});
test('Puppet: once a turn a puppet pulls a string instead of attacking, the weakest that can: a rival monster strikes another one, or its own player', () => {
  const d = styled('Puppet'), pull = (t) => d.do({ a: 'pull', t }); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('boss', { pos: 'def' }); d.foe.field[2] = mon('wall', { hidden: true, pos: 'def' }); assert.equal(d.canPull(0), false, 'no hand on the strings'); d.me.field[0] = mon('mid'); d.me.field[1] = mon('small'); d.me.field[2] = mon('wall', { hidden: true, pos: 'def' });
  assert.deepEqual([0, 1, 2, 3].map((t) => d.canPull(t)), [true, true, false, false]); const was = d.check(); for (const t of [2, 3, 7, undefined]) assert.throws(() => pull(t)); assert.equal(d.check(), was);
  assert.deepEqual(pull(0), [{ e: 'style', p: 0, z: 1 }, { e: 'feud', p: 1, z: 0, target: 1, slug: 'small', foe: 'boss', pos: 'def', atk: 1800, against: 2300 }, { e: 'life', p: 1, by: -500, now: 7500, src: { p: 0, kind: 'way' } }]); assert.deepEqual([d.canAttack(0), d.canAttack(1)], [true, false]); assert.throws(() => pull(1), undefined, 'once a turn'); d.finish(); assert.throws(() => d.pull(0), undefined, 'the rival has no strings'); assert.equal(d.canAttack(0), true, 'being pulled is no attack of its own');
  d.finish(); d.foe.field[1] = null; assert.deepEqual(pull(0), [{ e: 'style', p: 0, z: 1 }, { e: 'feud', p: 1, z: 0, target: null, slug: 'small', atk: 1800, against: 0 }, { e: 'life', p: 1, by: -1800, now: 5700, src: { p: 0, kind: 'way' } }], 'alone in the open it strikes its own player'); next(d); d.attack(0, 0); d.me.field[1].attacked = true; d.foe.field[0] = mon('small'); assert.equal(d.canPull(0), false, 'whoever has attacked has no hand free'); next(d); assert.ok(d.canPull(0)); d.me.back[4] = null; assert.equal(d.canPull(0), false, 'only with the spell on the table');
});
test('Puppet: a rival monster strikes the strongest other one of its side, and the life is lost there', () => {
  let { d, c, play } = sign('Puppet'); d.foe.field[0] = mon('small'); d.foe.field[2] = mon('boss', { hidden: true, pos: 'def' }); d.foe.field[0].hidden = true; assert.equal(d.canPlay(c), false, 'it needs one that lies open'); d.foe.field[0].hidden = false; assert.deepEqual(d.marks(c), [0]); d.foe.field[1] = mon('mid'); d.foe.field[3] = mon('wall'); assert.deepEqual(d.marks(c), [0, 1, 3]);
  assert.deepEqual(d.do({ a: 'play', id: c.id, at: 0 }).slice(1), [{ e: 'feud', p: 1, z: 0, target: 1, slug: 'small', foe: 'mid', pos: 'atk', atk: 1800, against: 2400 }, { e: 'destroy', p: 1, z: 0, slug: 'small', why: 'spell' }, { e: 'life', p: 1, by: -600, now: 7400, src: { p: 0, kind: 'sign' } }]); assert.equal(d.me.life, 8000);
  const run = (set, at) => { const s = sign('Puppet'); set(s.d.foe.field); s.d.do({ a: 'play', id: s.c.id, at }); return [s.d.foe.field.map((m) => m?.slug ?? 0).slice(0, 2), s.d.foe.life]; };
  assert.deepEqual(run((f) => { f[0] = mon('mid'); f[1] = mon('small', { pos: 'def' }); }, 0), [['mid', 0], 8000], 'through a defender nothing is lost'); assert.deepEqual(run((f) => { f[0] = mon('small'); f[1] = mon('wall', { pos: 'def' }); }, 0), [['small', 'wall'], 7700]); assert.deepEqual(run((f) => { f[0] = mon('small'); f[1] = mon('small'); }, 1), [[0, 0], 8000]);
  ({ d, c } = sign('Puppet')); d.foe.field[1] = mon('mid'); assert.deepEqual(d.do({ a: 'play', id: c.id, at: 1 }).slice(1), [{ e: 'feud', p: 1, z: 1, target: null, slug: 'mid', atk: 2400, against: 0 }, { e: 'life', p: 1, by: -2400, now: 5600, src: { p: 0, kind: 'sign' } }], 'alone it strikes its own player');
  ({ d, c } = sign('Puppet')); d.foe.shield = true; d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small'); assert.equal(d.do({ a: 'play', id: c.id, at: 0 }).filter((e) => e.e === 'style').length, 1); assert.ok(d.foe.field[0] && d.foe.field[1]);
});
test('Puppet: once set, the card turns an attack on the attacker’s own side', () => {
  const set = (more) => { const d = styled('Fish', 'Puppet'), c = spell('sign'); d.minds = ['ask', 'ask']; d.foe.back[0] = c; d.me.field[0] = mon('boss'); d.foe.field[3] = mon('small'); if (more) d.me.field[1] = mon('mid'); return d; };
  let d = set(true), ev = d.attack(0, 3); assert.deepEqual(d.ask.may, [0]); ev = d.do({ a: 'answer', z: 0, p: 1 }); assert.deepEqual(ev.map((e) => [e.e, e.p]), [['snare', 1], ['feud', 0], ['destroy', 0], ['life', 0]]); assert.equal(d.me.life, 7500); assert.equal(d.canAttack(0), false, 'the attack is spent'); assert.ok(d.foe.field[3]); assert.equal(d.foe.grave.at(-1).kind, 'sign');
  d = set(false); d.attack(0, 3); assert.deepEqual(d.ask.may, [0]); ev = d.do({ a: 'answer', z: 0, p: 1 }); assert.deepEqual(ev.map((e) => [e.e, e.p]), [['snare', 1], ['feud', 0], ['life', 0]]); assert.equal(d.me.life, 8000 - 2900, 'one alone strikes its own player'); assert.ok(d.me.field[0] && d.foe.field[3]); assert.equal(d.canAttack(0), false);
  d = styled('Fish', 'Fish'); d.minds = ['ask', 'ask']; d.foe.back[0] = spell('sign'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('mid'); d.attack(0); assert.equal(d.ask, null, 'no other deck has such a card');
});
test('Pixel is Arcade under another name', () => {
  assert.equal(STYLES.Pixel, STYLES.Arcade); const own = cards.slice(0, 3), run = (a) => { const d = new Duel(cards, buildDeck(own, a), buildDeck(own, 'Dino'), 11, [a, 'Dino']); d.begin(); while (d.winner === null) { const f = think(d); f ? f() : d.finish(); } return d.check(); };
  assert.equal(run('Pixel'), run('Arcade')); assert.equal(new Duel(cards, [], [], 1, ['Pixel']).side[0].style, 'Arcade'); assert.equal(spellOf('sign', 'Pixel').name, 'Secret Level');
});
test('Racer: in first gear from the start, and past everybody with the whole force', () => {
  const d = styled('Racer'), a = inHand('small'), s = spell('sign'); d.me.hand = [a, s]; d.foe.field[0] = mon('boss'); d.summon(a.id); d.play(s.id, 2); const [b] = d.attack(2); assert.equal(b.loss, 1800 + STYLES.Racer.n); assert.ok(!b.over); assert.equal(d.foe.life, 8000 - b.loss);
  const e = styled('Racer'), h = inHand('small'); e.me.hand = [h]; e.summon(h.id, { hidden: true }); assert.equal(e.gear(e.me.field[2]), 1);
});
test('the computer plays the new decks with sense', () => {
  const run = (d) => { d.minds = [reply, reply]; for (let i = 0; i < 20 && d.winner === null && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } return d; }, plays = (way, set) => { const { d, c } = sign(way, set); run(d); return !d.side[0].hand.includes(c); };
  let d = styled('Bird'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.foe.field[0] = mon('boss'); run(d); assert.equal(d.side[0].sky.length, 1, 'one is out of reach'); assert.equal(d.side[0].field.filter(Boolean).length, 1, 'and one stays to guard'); d = styled('Bird'); d.me.field[0] = mon('small'); d.me.life = 2000; d.foe.field[0] = mon('boss'); run(d); assert.ok(d.side[0].field[0], 'nobody leaves a player who would fall for it');
  d = styled('Racer'); d.me.field[0] = mon('small', { gear: 3 }); d.foe.field[0] = mon('boss'); d.foe.life = 1800 + 3 * STYLES.Racer.n; assert.equal(run(d).winner, 0, 'sees the win past the wall');
  d = styled('Starship'); d.me.field[0] = mon('mid'); d.me.field[1] = mon('small'); d.foe.field[0] = mon('boss'); d.foe.field[1] = mon('small', { pos: 'def' }); run(d); assert.equal(d.side[1].field[0], null, 'marks the one that stands in the way, and beats it'); assert.equal(d.side[0].field.filter(Boolean).length, 2);
  d = styled('Clockwork'); const f = spell('field'); d.me.ground = spell('field'); d.me.hand = [f]; d.me.count = 10; d.foe.field[0] = mon('boss'); run(d); assert.equal(d.side[1].field[0], null, 'one more card, and the bell strikes'); d = styled('Undead'); d.me.ground = spell('field'); d.me.hand = [spell('field')]; assert.equal(think(d), null);
  d = styled('Tech'); d.me.field[0] = mon('small'); d.me.summoned = true; d.me.hand = ['small', 'small', 'small'].map(inHand); d.foe.field[0] = mon('boss', { plus: 2000 }); run(d); assert.equal(d.side[0].field[0].slug, 'boss', 'four parts are snapped together'); assert.equal(d.side[1].field[0], null);
  assert.equal(plays('Norse', (x) => { x.foe.field[0] = mon('boss'); x.foe.field[1] = mon('mid'); x.me.field[0] = mon('small'); }), true); assert.equal(plays('Norse', (x) => { x.foe.field[0] = mon('small'); x.me.field[0] = mon('boss'); x.me.field[1] = mon('small'); }), false);
  assert.equal(plays('Egypt', (x) => { x.foe.field[0] = mon('boss'); x.me.field[0] = mon('small'); }), true); assert.equal(plays('Egypt', (x) => { x.foe.field[0] = mon('small'); x.me.field[0] = mon('boss'); }), false);
  assert.equal(plays('Trooper', (x) => { x.foe.field[0] = mon('boss'); x.foe.field[1] = mon('mid'); x.me.field[0] = mon('small'); x.me.field[1] = mon('mid'); }), true); assert.equal(plays('Trooper', (x) => { x.foe.field[0] = mon('small'); x.me.field[0] = mon('boss'); }), false);
  assert.equal(plays('Starship', (x) => { x.foe.field[0] = mon('boss'); x.me.field[0] = mon('small'); }), true); assert.equal(plays('Bird', (x) => { x.foe.field[0] = mon('boss'); }), false, 'no storm for nobody');
  d = styled('Puppet'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall', { pos: 'def' }); run(d); assert.equal(d.side[1].life, 8000 - 800, 'a wall alone strikes its own player'); d = styled('Puppet'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('boss'); d.foe.field[1] = mon('mid'); run(d); assert.equal(d.side[1].field[1], null, 'the great one strikes the other'); assert.equal(d.side[1].life, 8000 - 500); assert.equal(d.side[0].life, 8000);
  assert.equal(plays('Puppet', (x) => { x.foe.field[0] = mon('boss'); x.foe.field[1] = mon('mid'); }), true); d = styled('Fish', 'Puppet'); d.foe.back[0] = spell('sign'); d.minds = [reply, reply]; d.me.field[0] = mon('boss'); d.me.field[1] = mon('mid'); d.attack(0); assert.equal(d.me.field[1], null); assert.equal(d.foe.life, 8000);
  d = styled('Fish', 'Starship'); d.me.style = 'Sports'; d.me.hand = [spell('smite')]; d.foe.shield = true; d.foe.field[0] = mon('boss'); d.foe.field[1] = mon('boss'); run(d); assert.equal(d.side[0].hand.length, 1, 'nothing is wasted on the shields');
});
test('every deck has its cards in plain words, its colours and its place, and the log tells what the new cards do', async () => {
  const { DECK, artOf, emblemOf } = await import('../viewer/look.js'), { createLog } = await import('./log.js');
  for (const n of Object.keys(STYLES)) { for (const k of ['way', 'sign']) { const x = spellOf(k, n); assert.match(x.text, /^[A-Z].*\.$/, `${n} ${k}`); assert.doesNotMatch(x.text, /undefined|NaN|ATK|DEF/); assert.ok(x.name); } const [f, ink, place] = DECK[n]; assert.match(f, /^#[0-9a-f]{6}$/); assert.match(ink, /^#/); assert.ok(place); }
  assert.deepEqual(Object.keys(DECK).sort(), Object.keys(STYLES).sort()); assert.equal(artOf('sign', 'Pixel'), 'assets/spells/sign_pixel.webp'); assert.equal(emblemOf('Pixel'), emblemOf('Arcade'));
  const say = (way, set, z) => { const { d, play } = sign(way, set); d.cards = Object.fromEntries(cards.map((c) => [c.slug, { ...c, name: c.slug }])); const log = createLog({ d, names: [way, 'Fish'], me: 0, spellName: (k, p) => spellOf(k, [way, 'Fish'][p]).name, foe: () => 'Rival' }); log.note(play(z)); return log.text().split('\n').at(-1).trim(); }, two = (x) => { x.me.field[0] = mon('small'); x.foe.field[1] = mon('boss'); };
  assert.equal(say('Trooper', two, 0), 'You: play Fire from Orbit. small given up. boss destroyed'); assert.equal(say('Bird', two), 'You: play Feather Storm. boss turns to defence. Rival cannot attack'); assert.equal(say('Norse', two), 'You: play The Long Winter. boss destroyed. small destroyed'); assert.equal(say('Puppet', (x) => { two(x); x.foe.field[2] = mon('mid'); }), 'You: play The Show Goes On. boss strikes mid. mid destroyed. Rival −500 life');
  const d = night(), t = inHand('small'); d.me.hand = [t]; const log = createLog({ d, names: ['Undead', 'Fish'], me: 0, spellName: (k) => k, foe: () => 'Rival' }); d.cards = { small: { ...cards[0], name: 'Miss Small' }, bonelet: { ...dust[0], name: 'Bonelet, the First' } }; log.note([{ e: 'turn', p: 0 }, ...d.summon(t.id)]); assert.deepEqual(log.text().split('\n').slice(-2).map((l) => l.trim()), ['You: summon Miss Small', 'You: way works. Bonelet, the First rises']);
});

// ---- one duel on two screens
const moves = (d) => { // a legal move of any kind, as plain data
  const z = d.me.field.map((m, i) => i), of = (a) => a[Math.floor(dice() * a.length)], all = [];
  for (const c of d.me.hand) {
    if (c.type === 'monster' && d.canSummon(c)) all.push({ a: 'summon', id: c.id, hidden: !d.openly(c) || dice() < 0.4, tributes: z.filter((i) => d.me.field[i]).slice(0, d.cost(c)) });
    if (d.canDock(c)) all.push({ a: 'dock', id: c.id, z: of(d.docks()) }); if (d.canSet(c)) all.push({ a: 'set', id: c.id });
    if (c.type === 'spell' && d.canPlay(c)) all.push({ a: 'play', id: c.id, ...(d.aims(c) ? { z: of(d.aims(c)) } : {}) });
  }
  for (const i of z) {
    if (d.canTurn(i)) all.push({ a: 'turn', z: i }); if (d.canPull(i)) all.push({ a: 'pull', t: i }); if (d.canFly(i)) all.push({ a: 'fly', z: i });
    if (d.canAttack(i)) { const t = z.filter((q) => d.foe.field[q]); all.push({ a: 'attack', z: i, ...(d.direct(i) && (!t.length || dice() < 0.5) ? {} : { t: of(t) }) }); }
  }
  return dice() < 0.25 || !all.length ? { a: 'finish' } : of(all);
};
let roll = 1; const dice = () => (roll = (roll * 16807) % 2147483647) / 2147483647;
test('the same seed and the same moves, sent as text, give the same duel on both sides', () => {
  const names = Object.keys(STYLES);
  for (let seed = 1; seed <= 60; seed++) {
    const two = [names[seed % names.length], names[(seed * 7 + 3) % names.length]], open = () => { const d = new Duel(cards, buildDeck(cards.slice(0, 3), two[0]), buildDeck([...cards.slice(0, 3)].reverse(), two[1]), seed, two); d.begin(); return d; };
    const a = open(), b = open(); assert.equal(a.check(), b.check());
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); const move = moves(a), before = a.check(), ev = a.do(move);
      assert.deepEqual(b.do(JSON.parse(JSON.stringify(move))), ev); assert.equal(a.check(), b.check()); assert.notEqual(a.check(), before); assert.ok(whole(a, 64), `${two}: cards lost or doubled after ${JSON.stringify(move)}`);
    }
  }
});
test('moves that are wrong, or come out of turn, are refused and change nothing', () => {
  const d = duel(), c = inHand('mid'); d.me.hand = [c]; d.me.field[0] = mon('small'); d.foe.field[1] = mon('small', { hidden: true, pos: 'def' });
  const was = d.check();
  for (const m of [undefined, {}, { a: 'destroy' }, { a: 'finish', p: 1 }, { a: 'summon', id: c.id }, { a: 'summon', id: c.id, tributes: 'x' }, { a: 'summon', id: c.id, tributes: [3] }, { a: 'summon', id: 1 }, { a: 'attack', z: 'length' }, { a: 'attack', z: 0 }, { a: 'attack', z: 0, t: 4 }, { a: 'attack', z: 2, t: 1 }, { a: 'turn', z: -1 }, { a: 'play', id: c.id }]) { assert.throws(() => d.do(m), Error, JSON.stringify(m)); assert.equal(d.check(), was, JSON.stringify(m)); }
  d.do({ a: 'summon', p: 0, id: c.id, tributes: [0] }); assert.notEqual(d.check(), was);
  d.winner = 1; assert.throws(() => d.do({ a: 'finish' }));
});

test('a rival that knows fewer tricks seldom plays the others: only before it would throw them away', () => {
  const kinds = (k) => { const seen = {}; for (let s = 0; s < 12; s++) { const d = new Duel(cards, buildDeck(cards.slice(0, 3), 'Candy'), buildDeck(cards.slice(0, 3), 'Fish'), s, ['Candy', 'Fish']); d.begin(); for (let i = 0; d.winner === null && i < 900; i++) { const f = think(d, k), ev = f ? f() : d.finish(); for (const e of ev) if (e.e === 'spell' && !e.from && e.kind !== 'way') seen[e.kind] = (seen[e.kind] ?? 0) + 1; } } return seen; }, sum = (o) => Object.values(o).reduce((a, x) => a + x, 0), none = kinds(0), every = kinds(TRICKS.length);
  assert.equal(none.sign, undefined); assert.ok(sum(none) < 0.7 * sum(every), `${sum(none)} against ${sum(every)}`); assert.ok(Object.keys(every).length > 5);
});

test('pages with different cards are different versions', async () => {
  const net = await import('./net.js'), a = net.mark([['a', 1800]]), b = net.mark([['a', 1900]]), c = net.mark([['a', 1800]]);
  assert.notEqual(a, b); assert.equal(a, c); assert.match(a, /^\d+-[0-9a-z]+$/);
});

test('a duel that is lost stays lost, a ban lasts through the next turn, and who falls does not raise itself', () => {
  const real = [['cabinox', 'Arcade', 3, 1000, 100], ['shagrune', 'Clockwork', 3, 1000, 100], ['ossuard', 'Undead', 3, 1000, 1800], ['skullip', 'Undead', 3, 900, 300], ['tarrok', 'Dino', 4, 1500, 1000], ['hayabane', 'Shadow', 4, 2000, 1000]].map(([slug, deck, level, atk, defense]) => ({ slug, deck, level, atk, defense }));
  const duel = (way) => { const d = new Duel(real, Array.from({ length: 20 }, () => ({ type: 'monster', slug: 'tarrok' })), Array.from({ length: 20 }, () => ({ type: 'monster', slug: 'tarrok' })), 3, ['Dino', way]); d.begin(); d.turn = 3; return d; };
  let d = duel('Arcade'); d.me.life = 800; d.foe.life = 100; d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('cabinox', { pos: 'def', hidden: true }); d.attack(0, 0);
  assert.equal(d.winner, 1); assert.equal(d.side[1].life, 100, 'the blow does not land any more');
  d = duel('Clockwork'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('shagrune', { pos: 'def', hidden: true }); d.attack(0, 0); d.finish(); d.finish(); assert.equal(d.canAttack(0), false, 'it rests in its own next turn'); d.finish(); d.finish(); assert.equal(d.canAttack(0), true);
  d = duel('Undead'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('ossuard'); d.attack(0, 0); assert.ok(d.foe.field.every((m) => !m), 'alone it stays down');
  d = duel('Undead'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('ossuard'); d.foe.grave.push(inHand('skullip')); d.attack(0, 0); assert.deepEqual(d.foe.field.filter(Boolean).map((m) => m.slug), ['skullip']);
});

test('six monsters in every deck, and no card more than three times where all six are drawn', async () => {
  const { soon: all } = await import('./cast.js');
  for (const n of Object.keys(STYLES)) { const own = all.filter((c) => c.deck === n), count = {}; if (!own.length) continue; assert.equal(own.length, 6, n); const most = own.filter((c) => !c.extra && c.role !== 'token').length < 6 ? 6 : 3; for (const c of buildDeck(own, n)) { if (c.extra) continue; const k = c.slug ?? c.kind; count[k] = (count[k] ?? 0) + 1; } for (const [k, x] of Object.entries(count)) assert.ok(x <= most || (STYLES[n].make && own.some((c) => c.slug === k)), `${n}: ${x} times ${k}`); /* one hero: a deck built round so few holds more of them */ }
});

test('two devices notice when a hand, a grave, a mark or a bird in the air differs', () => {
  const set = { count: (s) => { s.count = 5; }, tomb: (s) => { s.tomb[2] = 'mid'; }, mark: (s) => { s.mark = 5; }, sky: (s) => { s.sky = [{ m: mon('small', { id: 9 }), z: 1 }]; }, lv: (s) => { s.field[0].lv = 2; }, belly: (s) => { s.field[0].belly = [{ type: 'monster', slug: 'small', id: 9 }]; }, leaf: (s) => { s.field[0].leaf = 1; }, awake: (s) => { s.field[0].awake = true; } };
  const at = () => { const x = duel(); x.me.field[0] = mon('small'); x.me.field[0].id = 5; return x; }, same = at().check(); assert.equal(at().check(), same); for (const [k, f] of Object.entries(set)) { const x = at(); f(x.me); assert.notEqual(x.check(), same, k); const copy = JSON.parse(JSON.stringify(x.side)), y = at(); y.side = copy; assert.equal(y.check(), x.check(), `${k}: a duel that was kept goes on the same`); }
});
test('Garden: whoever stands in the open grows with every turn, three times at most, and is planted anew when it falls', () => {
  const { n, most, sleep } = STYLES.Garden, d = styled('Garden'), m = mon('small'), set = mon('small', { hidden: true, pos: 'def' }); d.me.field[1] = m; d.me.field[3] = set; d.me.field[4] = mon('wall', { pos: 'def' }); const ev = next(d); assert.deepEqual(ev.slice(2), [{ e: 'style', p: 0 }, { e: 'boost', p: 0, z: 1, by: n, leaf: 1 }, { e: 'boost', p: 0, z: 4, by: n, leaf: 1 }]); assert.deepEqual([d.atk(0, m), d.def(0, m), d.atk(0, set)], [1800 + n, 1300 + n, 1800]);
  for (let i = 0; i < 4; i++) next(d); assert.deepEqual([m.leaf, d.atk(0, m), d.def(0, m)], [most, 1800 + most * n, 1300 + most * n]); assert.ok(!next(d).some((e) => e.leaf)); d.finish(); d.me.field[0] = mon('boss', { plus: 900 }); assert.deepEqual(d.attack(0, 1).at(-1), { e: 'seed', p: 0, z: 0, slug: 'small' }); assert.equal(d.foe.back[0].seed, sleep); assert.deepEqual(d.finish().filter((e) => e.e === 'grown'), [{ e: 'grown', p: 0, z: 0, n: sleep - 1 }]);
  const up_ = next(d).find((e) => e.from === 'seed'); assert.equal(up_.id, m.id); const again = d.me.field[up_.z]; assert.deepEqual([again.plus, again.leaf, d.canAttack(up_.z)], [0, undefined, true], 'a young one again'); next(d); assert.equal(again.leaf, 1); d.me.back[4] = null; next(d); assert.equal(again.leaf, 1, 'only with the spell on the table');
});

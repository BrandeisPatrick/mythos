import test from 'node:test';
import assert from 'node:assert/strict';
import { Duel, buildDeck, think, RULES } from './rules.js';

const cards = [
  { slug: 'small', level: 4, atk: 1800, defense: 1300 }, { slug: 'mid', level: 6, atk: 2400, defense: 2000 },
  { slug: 'boss', level: 8, atk: 2900, defense: 2300 }, { slug: 'wall', level: 4, atk: 800, defense: 2100 }];
let n = 1000;
const mon = (slug, o = {}) => ({ id: ++n, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, ...o });
const inHand = (slug) => ({ id: ++n, type: 'monster', slug }), spell = (kind) => ({ id: ++n, type: 'spell', kind });
function duel(seed = 1) {
  const d = new Duel(cards, buildDeck(cards.slice(0, 3)), buildDeck(cards.slice(0, 3)), seed);
  d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = [];
  return d;
}

test('start: 8000 life, five cards, then one drawn', () => {
  const d = new Duel(cards, buildDeck(cards), buildDeck(cards), 5);
  assert.equal(d.side[0].life, 8000); assert.equal(d.side[0].hand.length, 5);
  d.begin(); assert.equal(d.me.hand.length, 6); assert.equal(d.me.deck.length, 18);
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
test('no summoning once the battle has begun', () => {
  const d = duel(), a = inHand('small'); d.me.hand = [a]; d.me.field[0] = mon('small'); d.attack(0); assert.equal(d.canSummon(a), false);
});
test('spells', () => {
  const d = duel(); d.me.field[0] = mon('small'); d.foe.field[1] = mon('boss'); d.foe.field[2] = mon('small');
  const hand = ['field', 'equip', 'smite', 'mend', 'burn'].map(spell); d.me.hand = [...hand];
  d.play(hand[0].id); assert.equal(d.atk(0, d.me.field[0]), 2300); assert.equal(d.atk(1, d.foe.field[1]), 2900);
  assert.throws(() => d.play(hand[1].id)); d.play(hand[1].id, 0); assert.equal(d.atk(0, d.me.field[0]), 3000);
  d.play(hand[2].id); assert.equal(d.foe.field[1], null); assert.ok(d.foe.field[2]);
  d.play(hand[3].id); d.play(hand[4].id); assert.equal(d.me.life, 9000); assert.equal(d.foe.life, 7200); assert.equal(d.me.hand.length, 0);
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

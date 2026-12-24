import test from 'node:test';
import assert from 'node:assert/strict';
import { Duel, buildDeck, think, RULES, STYLES, SPELLS } from './rules.js';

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

test('start: 8000 life, five cards; only the second player draws at first', () => {
  const d = new Duel(cards, buildDeck(cards), buildDeck(cards), 5);
  assert.equal(d.side[0].life, 8000); assert.equal(d.side[0].hand.length, 5);
  d.begin(); assert.equal(d.me.hand.length, 5); d.finish(); assert.equal(d.me.hand.length, 6); assert.equal(d.me.deck.length, 18);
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

// ---- the ten ways of playing
function styled(a, b = null) { const d = duel(); d.side[0].style = a; d.side[1].style = b; return d; }
const next = (d) => { d.finish(); return d.finish(); }; // the rival passes; back to the first player
test('new spells: draw, revive, hush, gale', () => {
  const d = duel(), hand = ['draw', 'revive', 'hush', 'gale'].map(spell); d.me.hand = [...hand];
  assert.equal(d.canPlay(hand[1]), false); assert.equal(d.canPlay(hand[3]), false);
  d.play(hand[0].id); assert.equal(d.me.hand.length, 5);
  d.me.grave.push(inHand('small'), inHand('boss')); d.play(hand[1].id); assert.equal(d.me.field[2].slug, 'boss'); assert.equal(d.canAttack(2), true);
  d.foe.back[1] = spell('mirror'); d.play(hand[3].id); assert.ok(d.foe.back.every((b) => !b));
  d.foe.field[0] = mon('small'); d.play(hand[2].id); d.finish(); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
});
test('the pit takes a strong new monster, not a weak or a hidden one', () => {
  const d = duel(), a = inHand('wall'), b = inHand('small'); d.foe.back[0] = spell('pit'); d.me.hand = [a, b];
  d.summon(a.id); assert.ok(d.me.field[2]); d.me.summoned = false;
  const ev = d.summon(b.id); assert.equal(ev.at(-1).why, 'trap'); assert.equal(d.foe.back[0], null); assert.equal(d.me.field.filter(Boolean).length, 1);
});
test('Dragon: two-tribute monsters cost one', () => {
  const d = styled('Dragon'), boss = inHand('boss'); d.me.hand = [boss]; d.me.field[0] = mon('small'); assert.equal(d.canSummon(boss), true);
  d.summon(boss.id, { tributes: [0] }); assert.equal(d.me.field.filter(Boolean)[0].slug, 'boss');
});
test('Magician: spells strengthen, the first each turn draws', () => {
  const d = styled('Magician'), s = [spell('burn'), spell('burn')]; d.me.field[0] = mon('small'); d.me.hand = [...s];
  d.play(s[0].id); assert.equal(d.me.hand.length, 2); d.play(s[1].id); assert.equal(d.me.hand.length, 1); assert.equal(d.atk(0, d.me.field[0]), 2200);
});
test('Fish: a small one comes when one falls, once a turn', () => {
  const d = styled(null, 'Fish'), n = d.foe.deck.length; d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small');
  const ev = d.attack(0, 0); assert.equal(ev.at(-1).e, 'rise'); assert.equal(d.foe.deck.length, n - 1); d.attack(1, 1); assert.equal(d.foe.field.filter(Boolean).length, 1);
});
test('Tech grows, Garden drains, Undead rises', () => {
  let d = styled('Tech'); d.me.field[0] = mon('small'); next(d); assert.equal(d.atk(0, d.me.field[0]), 2100); assert.equal(d.def(0, d.me.field[0]), 1600);
  d = styled('Garden'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); next(d); assert.equal(d.foe.life, 7200); assert.equal(d.me.life, 8800);
  d = styled('Undead'); d.me.grave.push(inHand('boss'), inHand('wall')); next(d); assert.equal(d.me.field[2].slug, 'wall'); assert.equal(d.me.field[2].pos, 'def'); assert.equal(d.me.grave.length, 1);
});
test('Garden can win at the start of its turn', () => {
  const d = styled('Garden'); d.me.field[0] = mon('small'); d.foe.life = 200; next(d); assert.equal(d.winner, 0);
});
test('Sports: stronger together. Myth: strong walls. Dino: through defenders. Shadow: ambush', () => {
  let d = styled('Sports'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.me.field[2] = mon('small'); assert.equal(d.atk(0, d.me.field[0]), 2000);
  d = styled(null, 'Myth'); d.me.field[0] = mon('mid'); d.foe.field[0] = mon('wall', { pos: 'def' }); d.attack(0, 0); assert.ok(d.foe.field[0]); assert.equal(d.me.life, 7300);
  d = styled('Dino'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small', { pos: 'def' }); d.attack(0, 0); assert.equal(d.foe.life, 6400);
  d = styled(null, 'Shadow'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('small', { pos: 'def', hidden: true }); d.attack(0, 0); assert.ok(d.foe.field[0]); assert.equal(d.me.life, 7900); assert.equal(d.atk(1, d.foe.field[0]), 2400);
});
test('every style: 30 cards, known spells, legal duels to the end', () => {
  for (const [k, s] of Object.entries(STYLES)) {
    assert.equal(s.mix.reduce((a, b) => a + b) + Object.values(s.spells).reduce((a, b) => a + b), 30, k); assert.ok(Object.keys(s.spells).every((x) => SPELLS[x]));
    for (const o of Object.keys(STYLES)) for (let seed = 1; seed <= 4; seed++) {
      const d = new Duel(cards, buildDeck(cards.slice(0, 3), k), buildDeck(cards.slice(0, 3), o), seed, [k, o]); d.begin();
      for (let i = 0; d.winner === null; i++) {
        assert.ok(i < 3000); const f = think(d); if (f) f(); else d.finish();
        for (const p of d.side) assert.equal(p.deck.length + p.hand.length + p.grave.length + p.field.filter(Boolean).length + p.back.filter(Boolean).length + (p.ground ? 1 : 0), 30, `${k} against ${o}: cards lost or doubled`);
      }
    }
  }
});
test('Candy: who battles it sticks and weakens. Clockwork: patience pays', () => {
  let d = styled(null, 'Candy'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small'); d.attack(0, 0);
  assert.equal(d.atk(0, d.me.field[0]), 2400); next(d); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
  d = styled('Candy'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall', { pos: 'def' }); d.attack(0, 0); d.finish(); d.foe.field[0] && (d.me.field[0].pos = 'atk'); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
  d = styled('Clockwork'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.attack(0); d.finish(); assert.equal(d.atk(0, d.foe.field[0]), 1800); assert.equal(d.atk(0, d.foe.field[1]), 2500);
});
test('Arcade: one extra life. Racer: fast for one turn. Band: once more. Western: heads or tails', () => {
  let d = styled(null, 'Arcade'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('small'); d.attack(0, 0); assert.ok(d.foe.field[0]); assert.equal(d.foe.life, 6900); d.attack(1, 0); assert.equal(d.foe.field[0], null);
  d = styled('Racer'); const a = inHand('small'); d.me.hand = [a]; d.summon(a.id); assert.equal(d.atk(0, d.me.field[2]), 3000); d.finish(); assert.equal(d.atk(0, d.foe.field[2]), 1800);
  d = styled('Band'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small'); d.foe.field[2] = mon('small'); d.attack(0, 0); assert.equal(d.canAttack(0), true); d.attack(0, 1); assert.equal(d.canAttack(0), false);
  const seen = new Set(); for (let i = 0; i < 40; i++) { d = duel(i + 1); d.side[0].style = 'Western'; d.me.field[0] = mon('small'); const ev = d.attack(0); assert.equal(ev[0].e, 'coin'); seen.add(8000 - d.foe.life); } assert.deepEqual([...seen].sort(), [1800, 3000]);
});

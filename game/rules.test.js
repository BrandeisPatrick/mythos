import test from 'node:test';
import assert from 'node:assert/strict';
import { Duel, buildDeck, think, spellOf, RULES, STYLES, SPELLS, TRICKS } from './rules.js';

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
test('after the first attack cards can still be played, but whoever arrives then waits a turn', () => {
  const d = duel(), a = inHand('small'), b = spell('mirror'), c = spell('burn'); d.me.hand = [a, b, c]; d.me.field[0] = mon('small'); d.me.field[1] = mon('small');
  d.attack(0); d.play(b.id); d.play(c.id); d.summon(a.id, { zone: 4 }); assert.equal(d.canAttack(4), false); assert.equal(d.canAttack(1), true); assert.equal(d.canTurn(0), false);
  d.attack(1); const life = d.foe.life; d.finish(); d.finish(); assert.equal(d.canAttack(4), true); assert.ok(d.foe.life <= life);
});
test('every opening hand holds the own rule and a monster that can be summoned; a saved duel starts from empty decks', () => {
  assert.doesNotThrow(() => new Duel(cards, [], [], 1, ['Dragon', 'Fish']));
  for (const n of Object.keys(STYLES)) { const own = cards.slice(0, 3);
    for (let i = 0; i < 60; i++) for (const s of new Duel(cards, buildDeck(own, n), buildDeck(own, n), i * 77 + 5, [n, n]).side) { assert.equal(s.hand.length, 5); assert.ok(s.hand.some((c) => c.kind === 'way'), n); assert.ok(s.hand.some((c) => c.type === 'monster' && cards.find((x) => x.slug === c.slug).level <= 4), n); } }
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
  const d = duel(), c = spell('way'), boss = inHand('boss'), g = spell('gale'); d.me.style = 'Dragon'; d.me.hand = [c, boss, spell('way')]; assert.equal(d.cost(boss), 2);
  d.play(c.id); assert.equal(d.cost(boss), 1); assert.equal(d.on(0), true); assert.equal(d.canPlay(d.me.hand[1]), false); d.finish(); d.me.hand = [g]; d.play(g.id); d.finish(); assert.equal(d.cost(boss), 2); assert.equal(d.canPlay(d.me.hand[1]), true);
});
test('the opening hand always holds the deck\u2019s own spell', () => {
  for (let i = 0; i < 40; i++) { const l = buildDeck(cards, 'Fish'), d = new Duel(cards, l, l, i, ['Fish', 'Fish']); for (const p of d.side) { assert.ok(p.hand.some((c) => c.kind === 'way')); assert.equal(p.hand.length, 5); } }
});
test('Dragon: two-tribute monsters cost one', () => {
  const d = styled('Dragon'), boss = inHand('boss'); d.me.hand = [boss]; d.me.field[0] = mon('small'); assert.equal(d.canSummon(boss), true);
  d.summon(boss.id, { tributes: [0] }); assert.equal(d.me.field.filter(Boolean)[0].slug, 'boss');
});
test('Magician: spells leave runes, runes strengthen, the first each turn draws; the constellation puts half of them out', () => {
  const d = styled('Magician'), s = [spell('burn'), spell('burn'), spell('sign')], n = STYLES.Magician.n; d.me.field[0] = mon('small'); d.me.hand = [...s];
  assert.equal(d.canPlay(s[2]), false);
  d.play(s[0].id); assert.equal(d.me.hand.length, 3); const ev = d.play(s[1].id); assert.deepEqual(ev.find((e) => e.e === 'count'), { e: 'count', p: 0, now: 2 }); assert.equal(d.me.hand.length, 2); assert.equal(d.atk(0, d.me.field[0]), 1800 + 2 * n);
  const life = d.foe.life; d.play(s[2].id); assert.equal(d.foe.life, life - 2 * STYLES.Magician.sign.n); assert.equal(d.me.count, 1); assert.equal(d.atk(0, d.me.field[0]), 1800 + n);
  const t = spell('sign'); d.me.count = 5; d.me.hand = [t]; d.play(t.id); assert.equal(d.me.count, 2);
});
test('Fish: a small one comes when one falls, once a turn', () => {
  const d = styled(null, 'Fish'), n = d.foe.deck.length; d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small');
  const ev = d.attack(0, 0); assert.equal(ev.at(-1).e, 'rise'); assert.equal(d.foe.deck.length, n - 1); d.attack(1, 1); assert.equal(d.foe.field.filter(Boolean).length, 1);
});
test('Tech grows, Garden drains', () => {
  let d = styled('Tech'); d.me.field[0] = mon('small'); next(d); assert.equal(d.atk(0, d.me.field[0]), 1800 + STYLES.Tech.n); assert.equal(d.def(0, d.me.field[0]), 1300 + STYLES.Tech.n);
  d = styled('Garden'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); next(d); assert.equal(d.foe.life, 8000 - 2 * STYLES.Garden.n); assert.equal(d.me.life, 8000 + 2 * STYLES.Garden.n);
  const s = [spell('mend'), spell('sign')]; d.me.hand = [...s]; d.foe.field[0] = mon('small'); const was = d.foe.life; d.play(s[0].id); assert.equal(d.foe.life, was - 1000); d.play(s[1].id); assert.equal(d.foe.life, was - 1000 - 3 * STYLES.Garden.sign.n);
});
test('Undead buries a card each turn, and a small one rises when the field is nearly empty', () => {
  const d = styled('Undead'), n = d.me.deck.length; d.me.deck = d.me.deck.map((c) => ({ ...c, type: 'spell', kind: 'burn', slug: undefined })); d.me.grave.push(inHand('boss'), inHand('wall')); next(d);
  assert.equal(d.me.deck.length, n - 2); assert.equal(d.me.field[2].slug, 'wall'); assert.equal(d.me.field[2].pos, 'def'); assert.equal(d.me.grave.length, 2);
  d.me.field[0] = mon('small'); next(d); assert.equal(d.me.field.filter(Boolean).length, 2); assert.equal(d.me.grave.length, 3);
});
test('Garden can win at the start of its turn', () => {
  const d = styled('Garden'); d.me.field[0] = mon('small'); d.foe.life = 200; next(d); assert.equal(d.winner, 0);
});
test('Sports: who attacked makes way for a fresh teammate of the same size', () => {
  const d = styled('Sports'), m = mon('small', { plus: 900 }); d.me.field[0] = m; d.me.field[1] = mon('mid'); d.foe.field[0] = mon('wall'); d.attack(0, 0);
  const ev = d.finish(), n = STYLES.Sports.n; assert.equal(ev.find((e) => e.e === 'destroy').why, 'return'); assert.equal(d.foe.field[0].slug, 'small'); assert.notEqual(d.foe.field[0].id, m.id); assert.equal(d.foe.deck.at(-1).id, m.id);
  assert.equal(d.foe.field[0].pos, 'def'); assert.equal(d.atk(1 - d.player, d.foe.field[0]), 1800 + n); assert.equal(d.def(1 - d.player, d.foe.field[0]), 1300 + n); assert.equal(d.foe.field[1].slug, 'mid');
});
test('Myth: defenders are harder, and no seal burns without the card', () => {
  const d = styled('Myth'); d.me.field[0] = mon('wall', { pos: 'def' }); d.me.field[1] = mon('wall'); assert.equal(d.def(0, d.me.field[0]), 2100 + STYLES.Myth.n); assert.equal(d.def(0, d.me.field[1]), 2100); next(d); next(d); assert.equal(d.me.count, 0);
});
test('Dino: stronger in attack only, and through defenders', () => {
  const d = styled('Dino'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small', { pos: 'def' }); const [b] = d.attack(0, 0); assert.equal(b.atk, 2900 + STYLES.Dino.n); assert.equal(d.foe.life, 8000 - (2900 + STYLES.Dino.n - 1300)); assert.equal(d.atk(0, d.me.field[0]), 2900);
});
test('Shadow: turning over strikes the strongest within reach, on either turn', () => {
  let d = styled('Shadow'); d.me.field[0] = mon('wall', { pos: 'def', hidden: true }); d.foe.field[1] = mon('small'); d.foe.field[2] = mon('boss');
  assert.equal(d.turnTo(0).at(-1).why, 'ambush'); assert.equal(d.foe.field[1], null); assert.ok(d.foe.field[2]);
  d = styled(null, 'Shadow'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall', { pos: 'def', hidden: true }); const ev = d.attack(0, 0); assert.equal(d.me.field[0], null); assert.ok(!ev.some((e) => e.e === 'battle')); assert.equal(d.me.life, 8000);
  d = styled(null, 'Shadow'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('wall', { pos: 'def', hidden: true }); assert.equal(d.attack(0, 0).find((e) => e.e === 'battle').flipped, true); assert.equal(d.foe.field[0], null);
});
test('a monster goes to the chosen zone, never onto a taken one', () => {
  const d = styled(null), a = inHand('small'); d.me.hand = [a]; d.me.field[4] = mon('wall'); assert.throws(() => d.do({ a: 'summon', id: a.id, to: 4 })); assert.equal(d.me.hand.length, 1); d.do({ a: 'summon', id: a.id, to: 3 }); assert.equal(d.me.field[3].slug, 'small');
});
// ---- the signature cards
const sign = (way, set) => { const d = styled(way), c = spell('sign'); d.me.hand = [c]; set?.(d); return { d, c, n: STYLES[way].sign.n, play: (z) => d.do({ a: 'play', id: c.id, z }) }; };
test('Dragon: one more summon', () => {
  const { d, play } = sign('Dragon'), a = inHand('small'), b = inHand('boss'), c = inHand('small'); d.me.hand.push(a, b, c); d.summon(a.id); assert.equal(d.canSummon(b), false); play(); d.summon(b.id, { tributes: [2] }); assert.equal(d.canSummon(c), false);
  const e = sign('Dragon'), x = inHand('small'), y = inHand('small'); e.d.me.hand.push(x, y); e.play(); e.d.summon(x.id); e.d.summon(y.id); assert.equal(e.d.me.field.filter(Boolean).length, 2);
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
test('Myth: the Seals lie open on the table, a defender lights one each turn, the last one wins', () => {
  const { d, c, n, play } = sign('Myth'); play(); assert.equal(d.me.back.filter((b) => b?.up).length, 2); assert.equal(d.me.grave.length, 0); assert.equal(d.canPlay(spell('sign')), false); next(d); assert.equal(d.me.count, 0);
  d.me.field[0] = mon('wall', { pos: 'def' }); next(d); assert.equal(d.me.count, 1); d.me.count = n - 1; assert.deepEqual(d.finish().at(-1), { e: 'win', p: 0, why: 'seals' }); assert.equal(d.winner, 0); assert.ok(c);
});
test('Myth: a lost defender puts one seal out, a lost card all of them', () => {
  const d = styled(null, 'Myth'); d.foe.back[0] = { ...spell('sign'), up: true }; d.foe.count = 3; d.foe.field[0] = mon('small', { pos: 'def' }); d.foe.field[1] = mon('small'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss');
  assert.deepEqual(d.attack(0, 0).at(-1), { e: 'count', p: 1, now: 2, out: true }); d.attack(1, 1); assert.equal(d.foe.count, 2);
  const e = styled(null, 'Myth'), g = spell('gale'); e.foe.back[0] = { ...spell('sign'), up: true }; e.foe.count = 3; e.me.hand = [g]; e.play(g.id); assert.equal(e.foe.count, 0); assert.equal(e.seals(1), false); assert.equal(e.foe.grave.at(-1).up, undefined);
});
test('Candy: all rivals weaker, never below nothing', () => {
  const { d, n, play } = sign('Candy', (x) => { x.foe.field[0] = mon('wall', { plus: -700 }); x.foe.field[1] = mon('small'); }); play(); assert.equal(d.atk(1, d.foe.field[1]), 1800 - n); assert.equal(d.atk(1, d.foe.field[0]), 0);
});
test('Undead: the strongest of either grave rises and may attack', () => {
  const { d, c, play } = sign('Undead'); assert.equal(d.canPlay(c), false); d.me.grave.push(inHand('mid')); d.foe.grave.push(inHand('boss')); play(); const z = d.me.field.findIndex(Boolean); assert.equal(d.me.field[z].slug, 'boss'); assert.equal(d.foe.grave.length, 0); assert.equal(d.canAttack(z), true);
});
test('Dino: two attacks. Racer: past the defenders', () => {
  let { d, play } = sign('Dino', (x) => { x.me.field[0] = mon('boss'); x.foe.field[0] = mon('small'); x.foe.field[1] = mon('small'); }); play(0); d.attack(0, 0); assert.equal(d.canAttack(0), true); d.attack(0, 1); assert.equal(d.canAttack(0), false);
  ({ d, play } = sign('Racer', (x) => { x.me.field[0] = mon('small'); x.foe.field[0] = mon('wall', { pos: 'def' }); })); assert.equal(d.direct(0), false); assert.throws(() => d.attack(0)); play(0); assert.equal(d.direct(0), true); d.attack(0); assert.equal(d.foe.life, 6200); next(d); assert.equal(d.direct(0), false);
});
test('Shadow: a small one from the deck, set', () => {
  const { d, play } = sign('Shadow'), n = d.me.deck.length, ev = play(); assert.equal(ev.at(-1).hidden, true); assert.equal(d.me.deck.length, n - 1); const m = d.me.field.find(Boolean); assert.equal(m.hidden, true); assert.equal(m.pos, 'def');
});
test('Clockwork: no summoning for one turn', () => {
  const { d, play } = sign('Clockwork'), a = inHand('small'); play(); d.foe.hand = [a]; d.finish(); assert.equal(d.canSummon(a), false); next(d); assert.equal(d.canSummon(a), true);
});
test('Arcade: one more life. Band: loud together, for one turn. Western: all or nothing', () => {
  let { d, n, play } = sign('Arcade', (x) => { x.me.field[0] = mon('small'); }); play(0); assert.equal(d.me.field[0].lives, 2); assert.equal(d.atk(0, d.me.field[0]), 1800 + n);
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
        assert.equal(d.side.flatMap((p) => [...p.deck, ...p.hand, ...p.grave, ...p.field, ...p.back, p.ground]).filter(Boolean).length, 64, `${k} against ${o}: cards lost or doubled`); // the dead may change sides
      }
    }
  }
});
test('Candy: who battles it sticks and weakens. Clockwork: patience pays', () => {
  let d = styled(null, 'Candy'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small'); d.attack(0, 0);
  assert.equal(d.atk(0, d.me.field[0]), 2900 - STYLES.Candy.n); next(d); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
  d = styled('Candy'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('wall', { pos: 'def' }); d.attack(0, 0); d.finish(); d.foe.field[0] && (d.me.field[0].pos = 'atk'); assert.equal(d.canAttack(0), false); next(d); assert.equal(d.canAttack(0), true);
  d = styled('Clockwork'); d.me.field[0] = mon('small'); d.me.field[1] = mon('small'); d.attack(0); d.finish(); assert.equal(d.atk(0, d.foe.field[0]), 1800); assert.equal(d.atk(0, d.foe.field[1]), 1800 + STYLES.Clockwork.n);
});
test('Arcade: one extra life. Racer: fast for one turn. Band: once more. Western: heads or tails', () => {
  let d = styled(null, 'Arcade'); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('small'); d.attack(0, 0); assert.ok(d.foe.field[0]); assert.equal(d.foe.life, 6900); assert.equal(d.atk(1, d.foe.field[0]), 1800 + STYLES.Arcade.n); d.attack(1, 0); assert.equal(d.foe.field[0], null);
  d = styled('Racer'); const a = inHand('small'); d.me.hand = [a]; d.summon(a.id); assert.equal(d.atk(0, d.me.field[2]), 1800 + STYLES.Racer.n); d.finish(); assert.equal(d.atk(0, d.foe.field[2]), 1800);
  d = styled('Band'); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('small'); d.foe.field[2] = mon('small'); d.attack(0, 0); assert.equal(d.canAttack(0), true); assert.equal(d.atk(0, d.me.field[0]), 2900 + STYLES.Band.n); d.attack(0, 1); assert.equal(d.canAttack(0), false);
  const seen = new Set(); for (let i = 0; i < 40; i++) { d = duel(i + 1); d.side[0].style = 'Western'; d.side[0].back[4] = { ...spell('way'), up: true }; d.me.field[0] = mon('small'); const ev = d.attack(0); assert.equal(ev[0].e, 'coin'); seen.add(8000 - d.foe.life); } assert.deepEqual([...seen].sort(), [1800, 1800 + STYLES.Western.n]);
});

test('the texts name the numbers that the rules use, in two short sentences at most', () => {
  const all = [...Object.entries(STYLES), ...Object.entries(SPELLS), ...Object.entries(STYLES).map(([k, s]) => [`${k} card`, s.sign])];
  for (const [k, s] of all) { if (s.n > 2) assert.ok(s.text.includes(String(s.n)), `${k}: ${s.text}`); assert.ok(s.text.length <= 160, `${k}: ${s.text.length} letters`); }
  assert.equal(spellOf('sign', 'Fish').name, STYLES.Fish.sign.name); assert.equal(spellOf('burn', 'Fish'), SPELLS.burn);
});
test('no hidden help: whoever is far behind draws one card like anybody else', () => {
  const d = duel(); d.foe.life = 1000; d.finish(); assert.equal(d.me.hand.length, 1);
});

test('Arcade: the life from the signature card counts without the deck’s own spell', () => {
  const { d, play } = sign('Arcade', (x) => { x.me.field[0] = mon('small'); }); play(0); d.side[0].back[4] = null; d.foe.field[0] = mon('boss'); d.foe.field[1] = mon('boss'); d.foe.field[2] = mon('boss'); d.finish();
  const atk = d.atk(0, d.foe.field[0]), ev = d.attack(0, 0); assert.ok(d.foe.field[0], 'the bought life is used'); assert.equal(ev.find((e) => e.e === 'style').kind, 'sign'); assert.equal(d.atk(0, d.foe.field[0]), atk);
  d.attack(1, 0); assert.equal(d.foe.field[0], null, 'the life of the deck’s own spell is not there');
  const e = styled(null, 'Arcade'); e.foe.field[0] = mon('small', { lives: 2 }); e.me.field = [0, 1, 2, 3, 4].map(() => mon('boss')); e.attack(0, 0); e.foe.back[4] = null; e.attack(1, 0); assert.ok(e.foe.field[0]); e.attack(2, 0); assert.equal(e.foe.field[0], null);
});
test('Fish against Fish: when both fall, both get a new one', () => {
  const d = styled('Fish', 'Fish'); d.me.field[0] = mon('small'); d.foe.field[0] = mon('small'); const ev = d.attack(0, 0); assert.deepEqual(ev.filter((e) => e.e === 'rise').map((e) => e.p).sort(), [0, 1]);
});
test('Garden: no harvest from an empty field', () => {
  const { d, c } = sign('Garden'); assert.equal(d.canPlay(c), false); d.foe.field[0] = mon('small'); assert.equal(d.canPlay(c), true);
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
  let d = styled('Magician'); d.me.back[4] = null; d.me.ground = spell('field'); d.me.hand = [spell('field')]; assert.equal(think(d), null, 'no second field without runes');
  d = duel(); d.me.field[0] = mon('mid', { pos: 'def' }); d.me.hushed = true; assert.equal(think(d), null, 'stays in defence while it cannot attack');
  const low = [...cards, { slug: 'thin', level: 4, atk: 1800, defense: 900 }]; d = new Duel(low, buildDeck(cards), buildDeck(cards), 1); d.begin(); d.turn = 3; d.me.hand = [inHand('thin')]; d.foe.field[0] = mon('mid'); think(d)(); assert.equal(d.me.field.find(Boolean).hidden, true, 'sets a weak one instead of offering it');
  d = styled('Arcade'); d.me.field[0] = mon('small', { lives: 2, plus: 300 }); d.me.hand = [inHand('mid')]; const f = think(d); f?.(); assert.ok(d.me.field[0], 'keeps the one with more lives');
});

// ---- one duel on two screens
const moves = (d) => { // a legal move of any kind, as plain data
  const z = d.me.field.map((m, i) => i), of = (a) => a[Math.floor(dice() * a.length)], all = [];
  for (const c of d.me.hand) {
    if (c.type === 'monster' && d.canSummon(c)) all.push({ a: 'summon', id: c.id, hidden: dice() < 0.4, tributes: z.filter((i) => d.me.field[i]).slice(0, d.cost(c)) });
    if (c.type === 'spell' && d.canPlay(c)) all.push({ a: 'play', id: c.id, ...(d.aims(c) ? { z: of(d.aims(c)) } : {}) });
  }
  for (const i of z) {
    if (d.canTurn(i)) all.push({ a: 'turn', z: i });
    if (d.canAttack(i)) { const t = z.filter((q) => d.foe.field[q]); all.push({ a: 'attack', z: i, ...(d.direct(i) ? {} : { t: of(t) }) }); }
  }
  return dice() < 0.25 || !all.length ? { a: 'finish' } : of(all);
};
let roll = 1; const dice = () => (roll = (roll * 16807) % 2147483647) / 2147483647;
test('the same seed and the same moves, sent as text, give the same duel on both sides', () => {
  const names = Object.keys(STYLES);
  for (let seed = 1; seed <= 60; seed++) {
    const two = [names[seed % 16], names[(seed * 7 + 3) % 16]], open = () => { const d = new Duel(cards, buildDeck(cards.slice(0, 3), two[0]), buildDeck([...cards.slice(0, 3)].reverse(), two[1]), seed, two); d.begin(); return d; };
    const a = open(), b = open(); assert.equal(a.check(), b.check());
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); const move = moves(a), before = a.check(), ev = a.do(move);
      assert.deepEqual(b.do(JSON.parse(JSON.stringify(move))), ev); assert.equal(a.check(), b.check()); assert.notEqual(a.check(), before);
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

test('a rival that knows fewer tricks leaves the others in its hand', () => {
  const kinds = (k) => { const seen = new Set(); for (let s = 0; s < 12; s++) { const d = new Duel(cards, buildDeck(cards.slice(0, 3), 'Dragon'), buildDeck(cards.slice(0, 3), 'Fish'), s, ['Dragon', 'Fish']); d.begin(); for (let i = 0; d.winner === null && i < 900; i++) { const f = think(d, k), ev = f ? f() : d.finish(); for (const e of ev) if (e.e === 'spell' && !e.from) seen.add(e.kind); } } return seen; };
  assert.deepEqual([...kinds(0)].filter((k) => k !== 'way'), []);
  assert.deepEqual([...kinds(2)].filter((k) => !['way', 'field', 'burn'].includes(k)), []);
  assert.ok(kinds(TRICKS.length).size > 5);
});

test('pages with different cards are different versions', async () => {
  const net = await import('./net.js'), a = net.mark([['a', 1800]]), b = net.mark([['a', 1900]]), c = net.mark([['a', 1800]]);
  assert.notEqual(a, b); assert.equal(a, c); assert.match(a, /^\d+-[0-9a-z]+$/);
});

test('a duel that is lost stays lost, a ban lasts through the next turn, who falls does not raise itself, and a stolen monster goes home', () => {
  const real = [['cabinox', 'Arcade', 3, 1000, 100], ['pendulux', 'Clockwork', 3, 1000, 100], ['ossuard', 'Undead', 3, 1000, 1800], ['skullip', 'Undead', 3, 900, 300], ['tarrok', 'Dino', 4, 1500, 1000], ['hayabane', 'Shadow', 4, 2000, 1000]].map(([slug, deck, level, atk, defense]) => ({ slug, deck, level, atk, defense }));
  const duel = (way) => { const d = new Duel(real, Array.from({ length: 20 }, () => ({ type: 'monster', slug: 'tarrok' })), Array.from({ length: 20 }, () => ({ type: 'monster', slug: 'tarrok' })), 3, ['Dino', way]); d.begin(); d.turn = 3; return d; };
  let d = duel('Arcade'); d.me.life = 800; d.foe.life = 100; d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('cabinox', { pos: 'def', hidden: true }); d.attack(0, 0);
  assert.equal(d.winner, 1); assert.equal(d.side[1].life, 100, 'the blow does not land any more');
  d = duel('Clockwork'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('pendulux', { pos: 'def', hidden: true }); d.attack(0, 0); d.finish(); d.finish(); assert.equal(d.canAttack(0), false, 'it rests in its own next turn'); d.finish(); d.finish(); assert.equal(d.canAttack(0), true);
  d = duel('Undead'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('ossuard'); d.attack(0, 0); assert.ok(d.foe.field.every((m) => !m), 'alone it stays down');
  d = duel('Undead'); d.me.field[0] = mon('hayabane'); d.foe.field[0] = mon('ossuard'); d.foe.grave.push(inHand('skullip')); d.attack(0, 0); assert.deepEqual(d.foe.field.filter(Boolean).map((m) => m.slug), ['skullip']);
  d = duel('Undead'); d.side.forEach((s) => { s.style = 'Undead'; }); const c = spell('sign'); d.me.hand = [c]; d.foe.grave.push(inHand('hayabane')); d.phase = 'battle'; d.do({ a: 'play', id: c.id }); const z = d.me.field.findIndex(Boolean); assert.equal(d.canAttack(z), true, 'ready to attack');
  d.destroy(0, z, 'effect'); assert.deepEqual([d.me.grave.filter((x) => x.slug === 'hayabane').length, d.foe.grave.filter((x) => x.slug === 'hayabane').length], [0, 1]);
});

test('no deck of the game holds a card more than three times', async () => {
  const { readFileSync } = await import('node:fs'), all = JSON.parse(readFileSync(new URL('../assets/monsters/index.json', import.meta.url)));
  for (const n of Object.keys(STYLES)) { const own = all.filter((c) => c.deck === n), count = {}; if (own.length < 5) continue; for (const c of buildDeck(own, n)) { const k = c.slug ?? c.kind; count[k] = (count[k] ?? 0) + 1; } for (const [k, x] of Object.entries(count)) assert.ok(x <= 3, `${n}: ${x} times ${k}`); }
});

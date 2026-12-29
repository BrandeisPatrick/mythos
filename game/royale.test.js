import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as X from './royale.js';
import { Duel, SPELLS, STYLES, buildDeck } from './rules.js';

const cards = JSON.parse(readFileSync('assets/monsters/index.json', 'utf8')), copy = (x) => JSON.parse(JSON.stringify(x)), sum = (S) => S.who.reduce((n, w) => n + w.sparks, 0);
const playing = Object.keys(STYLES).filter((n) => n !== 'Arcade' && cards.filter((c) => c.deck === n).length > 4);
// A whole match. choose(S) does something in the day, won(S) says how your duel ends; each(S, events) looks on.
function match(S, { choose = (s) => { const c = X.choices(s)[0]; X.challenge(s, c.who, c.stakes[0]); }, won = () => true, each = () => {}, yes = () => true } = {}) {
  for (let i = 0; i < 400 && S.phase !== 'over'; i++) {
    if (S.phase === 'ask') assert.ok(X.answer(S, yes(S))); else if (S.phase === 'day') choose(S); else if (S.phase === 'duel') each(S, X.settle(S, won(S))); else { const e = X.work(S, Infinity); each(S, e ?? []); }
  }
  assert.equal(S.phase, 'over'); return S;
}
const quick = (f) => { X.know(null); try { return f(); } finally { X.know(null); } }; // without cards chance decides between rivals: fast

test('every deck that plays is at home on exactly one land', () => {
  const l = Object.values(X.LANDS).flatMap((x) => x.home); assert.equal(new Set(l).size, l.length); assert.deepEqual([...l].sort(), [...playing].sort());
  for (const x of Object.values(X.LANDS)) assert.ok(x.home.includes(x.ground) && x.name);
});

test('eight duelists, eight decks, the same few sparks, and somebody on every land', () => {
  for (let seed = 1; seed < 60; seed++) {
    const S = X.create({ deck: playing[seed % playing.length], seed }); assert.equal(new Set(S.who.map((w) => w.deck)).size, 8); assert.ok(S.who.every((w) => w.sparks === X.RULE.sparks && w.out === null && X.LANDS[w.land]));
    assert.ok(X.lands(S).filter((l) => l.id !== X.CROWN).every((l) => l.who.some((n) => n > 0)), 'an empty land at the start'); assert.equal(S.soon.length, X.RULE.sinks[0]); assert.ok(X.fits(S)); assert.deepEqual(copy(S), S);
  }
});

test('the same seed and the same moves give the same match, also when it is kept after every step', () => quick(() => {
  for (let seed = 1; seed < 30; seed++) {
    const a = match(X.create({ deck: 'Fish', seed }), { won: (s) => (s.day + seed) % 3 > 0 }); let S = X.create({ deck: 'Fish', seed });
    for (let i = 0; i < 400 && S.phase !== 'over'; i++) { S = copy(S); assert.ok(X.fits(S), S.phase); if (S.phase === 'ask') X.answer(S, true); else if (S.phase === 'day') { const c = X.choices(S)[0]; X.challenge(S, c.who, c.stakes[0]); } else if (S.phase === 'duel') X.settle(S, (S.day + seed) % 3 > 0); else X.work(S); }
    assert.deepEqual(S, a);
  }
}));

test('sparks only change hands, the sea alone takes some, and there is one winner', () => quick(() => {
  for (let seed = 1; seed < 300; seed++) {
    let paid = 0; const S = match(X.create({ deck: playing[seed % 23], seed }), { won: (s) => (seed + s.day * 7) % 5 > 1, choose: (s) => { const l = X.choices(s); if ((seed + s.day) % 4 === 0 && X.mayRest(s)) return assert.ok(X.rest(s)); const c = l[seed % l.length]; X.challenge(s, c.who, c.stakes[seed % 2]); }, yes: (s) => seed % 3 > 0,
      each: (s, ev) => { for (const e of ev) if (e.is === 'tide') paid += e.n; assert.equal(sum(s) + paid, 8 * X.RULE.sparks); assert.ok(s.who.every((w) => w.sparks >= 0 && (w.sparks > 0 || w.out !== null))); } });
    const places = S.who.map((w) => w.place).sort((a, b) => a - b); assert.deepEqual(places, [1, 2, 3, 4, 5, 6, 7, 8]); assert.equal(S.who[S.winner].place, 1); assert.ok(S.day <= X.RULE.sinks.length); assert.equal(X.over(S).won, S.winner === 0); assert.equal(X.over(S).done, true);
  }
}));

test('nobody is ever left on a land that is gone, what sinks was announced, and at the end only the Crown is dry', () => quick(() => {
  let finals = 0; for (let seed = 1; seed < 200; seed++) { let soon = []; const S = X.create({ deck: 'Norse', seed }); soon = [...S.soon];
    match(S, { won: () => seed % 2 > 0, each: (s, ev) => { for (const e of ev) { if (e.is === 'sink') assert.ok(soon.includes(e.land)); if (e.is === 'day') soon = [...s.soon]; if (e.is === 'final') { finals++; assert.ok([e.a, e.b].every((n) => s.who[n].land === X.CROWN)); } } if (s.phase === 'day' || s.phase === 'ask') for (const n of X.alive(s)) assert.ok(X.dry(s).includes(s.who[n].land)); } });
  } assert.ok(finals > 190);
}));

test('what is not allowed changes nothing', () => {
  const S = X.create({ deck: 'Fish', seed: 5 }), was = copy(S); for (const f of [() => X.challenge(S, 0, 1), () => X.challenge(S, 9, 1), () => X.challenge(S, 1, 0), () => X.challenge(S, 1, 99), () => X.challenge(S, 1, 1.5), () => X.go(S, 'crown'), () => X.go(S, 'atlantis'), () => X.answer(S, true)]) assert.equal(f(), false);
  assert.deepEqual(X.settle(S, true), []); assert.equal(X.side(S), null); assert.equal(X.work(S), null); assert.deepEqual(S, was); assert.equal(X.fits({}), false); assert.equal(X.fits(null), false); assert.equal(X.fits({ ...S, phase: 'night' }), false);
});

test('to look round costs nothing, a challenge brings you to the other and asks for the least stake', () => {
  const S = X.create({ deck: 'Fish', seed: 5 }); assert.ok(X.go(S, 'neon') && X.go(S, 'gale')); const c = X.choices(S)[2]; assert.ok(X.challenge(S, c.who, c.stakes[1])); assert.equal(S.who[0].land, c.land); assert.equal(X.choices(S).length, 0);
  const x = X.side(S); assert.deepEqual(x.decks, ['Fish', S.who[c.who].deck]); assert.deepEqual(x.home, [c.mine, c.theirs]); assert.ok(STYLES[x.ground]); assert.equal(x.stake, c.stakes[1]); assert.equal(x.final, false);
  S.who[0].sparks = 1; S.day = 2; S.phase = 'day'; assert.deepEqual(X.stakes(S, 0, c.who), [1, 1], 'who has less puts in all he has');
});

test('on the last days everything is at stake: the loser is out, and nobody drowns with sparks in hand', () => quick(() => {
  for (let seed = 1; seed < 200; seed++) { let days = 0; const S = match(X.create({ deck: 'Fish', seed }), { won: (s) => (seed + s.day) % 4 > 0, choose: (s) => { const c = X.choices(s)[0]; assert.equal(c.all, s.day >= X.RULE.all); if (c.all) { days++; assert.deepEqual(c.stakes, [s.who[0].sparks, s.who[0].sparks]); } assert.ok(X.challenge(s, c.who, c.stakes[0])); } });
    for (const e of S.log.filter((x) => x.is === 'duel' && x.day >= X.RULE.all)) assert.ok(S.log.some((x) => x.is === 'out' && x.who === (e.won === e.a ? e.b : e.a) && x.day === e.day));
    for (const day of [1, 2, 3, 4]) { const f = S.log.findIndex((e) => e.is === 'final'); if (f >= 0) assert.equal(S.log.slice(0, f).filter((e) => e.is === 'out').length, 6, 'six are out before the final, each by a lost duel or by the sea'); } }
}));

test('when somebody is left over on the last days it is whoever has the most sparks, you too', () => {
  const S = X.create({ deck: 'Fish', seed: 5 }); S.day = 3; S.who[7].out = 2; S.who[7].sparks = 0; assert.equal(X.mayRest(S), true, 'all have three: a tie is yours'); S.who[4].sparks = 5; assert.equal(X.mayRest(S), false); assert.equal(X.rest(S), false); S.who[0].sparks = 6; assert.equal(X.rest(S), true);
  const ev = X.night(S); assert.ok(ev.some((e) => e.is === 'rest' && e.who === 0)); assert.ok(!ev.some((e) => e.is === 'tide')); assert.equal(S.who[0].sparks, 6); assert.equal(X.alive(S).length, 4); S.day = 3; S.phase = 'day'; assert.equal(X.mayRest(S), false, 'an even number: nobody is left over');
});

test('a spark is life: three make the usual 8000, more is more, but not without end', () => {
  const S = X.create({ deck: 'Fish', seed: 5 }); assert.deepEqual(X.choices(S)[0].life, [8000, 8000]); S.who[0].sparks = 1; assert.equal(X.life(S, 0), 6000); S.who[0].sparks = 5; assert.equal(X.life(S, 0), 10000); S.who[0].sparks = 24; assert.equal(X.life(S, 0), 12000);
});

test('a no to a challenger leaves you the day, hiding costs a spark', () => quick(() => {
  let asked = 0; for (let seed = 1; seed < 80; seed++) { const S = X.create({ deck: 'Fish', seed }); X.settle(S, X.challenge(S, 1, 1)); X.night(S); if (S.phase !== 'ask') continue; asked++; const { who, land } = S.ask; assert.equal(land, S.who[0].land); assert.ok(S.who[who].out === null); assert.ok(X.answer(S, false)); assert.equal(S.phase, 'day'); assert.equal(S.ask, null); const had = S.who[0].sparks; assert.ok(X.rest(S)); const ev = X.night(S); assert.ok(ev.some((e) => e.is === 'tide' && e.n === 1)); assert.equal(S.who[0].sparks, had - 1); }
  assert.ok(asked > 10);
}));

test('who is out sees the rest: the others go on until one has won', () => quick(() => {
  let seen = 0; for (let seed = 1; seed < 40; seed++) { const S = X.create({ deck: 'Fish', seed }); S.who[0].sparks = 1; X.challenge(S, 3, 1); X.settle(S, false); assert.equal(X.over(S).won, false); assert.equal(X.over(S).place, 8); assert.equal(X.over(S).done, false); const ev = X.night(S); assert.equal(S.phase, 'over'); assert.equal(ev.at(-1).is, 'end'); assert.ok(X.over(S).done && S.winner > 0); seen += ev.some((e) => e.is === 'final'); } assert.ok(seen > 30);
}));

test('rivals really play, and a night in small pieces is the same night', () => {
  X.know(cards); const start = X.create({ deck: 'Fish', seed: 11 }); X.challenge(start, 2, 1); X.settle(start, true); const a = copy(start), b = copy(start), whole = X.night(a), bits = []; let n = 0; for (let e; (e = X.work(b, 0)); n++) bits.push(...e);
  assert.deepEqual(bits, whole); assert.deepEqual(a, b); assert.ok(n > 60, `${n} pieces`); let c = copy(start); for (let i = 0; i < 40; i++) X.work(c, 0); c = copy(c); X.know(cards); X.night(c); assert.deepEqual(c, a, 'taken up again in the middle of a duel'); X.know(null);
});

test('the home bonus: 300, never added to the spell of the ground, and it is kept with the duel', () => {
  const deck = (n) => buildDeck(cards.filter((c) => c.deck === n), n), d = new Duel(cards, deck('Fish'), deck('Norse'), 3, ['Fish', 'Norse']); d.begin(); const m = { id: 9001, slug: 'gobrilith', pos: 'atk', plus: 0 }, base = [d.atk(0, m), d.def(0, m)];
  d.side[0].home = X.HOME_BONUS; assert.deepEqual([d.atk(0, m), d.def(0, m)], base.map((v) => v + 300)); d.side[0].ground = { kind: 'field', id: 9002 }; assert.equal(SPELLS.field.n, 300); assert.deepEqual([d.atk(0, m), d.def(0, m)], base.map((v) => v + 300), 'not 600');
  d.blow(0, [5]); assert.equal(d.side[0].ground, null); assert.deepEqual([d.atk(0, m), d.def(0, m)], base.map((v) => v + 300), 'the land stays'); const kept = copy(d.side); assert.equal(kept[0].home, 300); d.side[0].home = 0; assert.equal(d.atk(0, m), base[0]); assert.equal(new Duel(cards, deck('Fish'), deck('Norse'), 3, ['Fish', 'Norse']).side[0].home, undefined);
});

test('nobody can hide with the last spark', () => {
  const S = X.create({ deck: 'Fish', seed: 5 }); S.who[0].sparks = 1; assert.equal(X.mayRest(S), false); assert.equal(X.rest(S), false); assert.ok(X.choices(S).length); S.who[0].sparks = 2; assert.equal(X.mayRest(S), true);
});

test('who asks you for a duel stands on your land, and stays there after a no', () => {
  let n = 0; for (let seed = 1; seed < 80; seed++) { const S = X.create({ deck: 'Fish', seed }); X.challenge(S, 1, 1); X.settle(S, true); const ev = X.night(S); if (S.phase !== 'ask') continue; n++; const r = S.ask.who; assert.equal(S.who[r].land, S.who[0].land); assert.equal(S.ask.land, S.who[0].land); assert.equal(ev.at(-1).is, 'ask'); X.answer(S, false); assert.ok(X.choices(S).some((c) => c.who === r && c.land === S.who[0].land)); } assert.ok(n > 10);
});

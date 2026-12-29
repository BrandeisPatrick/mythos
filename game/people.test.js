import test from 'node:test'; import assert from 'node:assert/strict'; import * as X from './royale.js';
// The rules for several people at one match. Everything here is decided by dice; the duels themselves are not played.
const DECKS = Object.values(X.LANDS).flatMap((l) => l.home), dice = (x) => (n) => { x = (x + 0x6d2b79f5) | 0; let t = Math.imul(x ^ (x >>> 15), 1 | x); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) % n; };
export function party(P, seed) { return X.create({ people: Array.from({ length: P }, (_, i) => ({ deck: DECKS[(seed * 3 + i * 5) % 23] })), seed }); }
function step(S, R, opt = {}) { // one person does one thing
  const l = S.people.filter((i) => S.who[i].out === null && !S.done.includes(i)); if (!l.length) return false; const n = l[R(l.length)];
  if (X.running(S, n)) { X.settle(S, R(2) === 0, n); return true; }
  if (S.asks.some((q) => q.to === n)) return X.answer(S, R(3) > 0, n) || X.answer(S, true, n);
  if (S.asks.some((q) => q.who === n)) return false; // he waits for the answer
  const c = X.choices(S, n); if (R(9) === 0 && X.mayRest(S, n)) return X.rest(S, n); if (!c.length) { if (!S.asks.length && !X.mayRest(S, n)) assert.fail(`nothing to do for ${n}: ${JSON.stringify(S)}`); return X.rest(S, n); }
  const q = c[R(c.length)]; opt.each?.(S, n, q); return X.challenge(S, q.who, q.stakes[R(2)], n);
}
const sum = (S) => S.who.reduce((a, w) => a + w.sparks, 0);
test('two to eight people: every match comes to its end, nobody is stuck, nobody duels twice a day, no spark is made', () => {
  for (let P = 1; P <= 8; P++) for (let seed = 1; seed <= 250; seed++) {
    const S = party(P, seed), R = dice(seed * 977 + P); let g = 0, had = sum(S); assert.equal(had, 24); assert.equal(new Set(S.who.map((w) => w.deck)).size, 8);
    while (S.phase !== 'over' && g++ < 3000) { if (S.phase === 'night') X.night(S); else step(S, R); assert.ok(sum(S) <= had); had = sum(S); }
    assert.equal(S.phase, 'over', `${P} people, seed ${seed}: ${JSON.stringify(S)}`); assert.deepEqual(S.who.map((w) => w.place).sort(), [1, 2, 3, 4, 5, 6, 7, 8]);
    for (const day of [1, 2, 3, 4]) { const l = S.log.filter((e) => e.is === 'duel' && e.day === day && e.land !== X.CROWN).flatMap((e) => [e.a, e.b]); assert.equal(new Set(l).size, l.length, 'one duel a day'); }
    assert.ok(S.log.filter((e) => e.is === 'out' && e.day < 9).every((e) => S.who[e.who].out === e.day));
  }
});
test('two who want the same rival: the first one has him', () => {
  const S = party(2, 4), r = X.choices(S, 0).find((c) => c.who > 1).who; assert.equal(X.challenge(S, r, 1, 0), true); assert.equal(X.challenge(S, r, 1, 1), false); assert.ok(!X.choices(S, 1).some((c) => c.who === r || c.who === 0)); assert.equal(X.running(S, 1), null); assert.equal(X.running(S, 0).b, r);
});
test('a friend is asked, and says no for nothing; on the last days only while there is a rival for him', () => {
  const S = party(2, 4); assert.equal(X.challenge(S, 1, 2, 0), true); assert.equal(S.duels.length, 0); assert.equal(X.challenge(S, 0, 1, 1), false, 'first the answer'); assert.equal(X.answer(S, false, 1), true); assert.equal(S.asks.length, 0); assert.ok(X.choices(S, 0).some((c) => c.who === 1));
  X.challenge(S, 1, 2, 0); X.answer(S, true, 1); const a = X.side(S, 0), b = X.side(S, 1); assert.equal(a.me, 0); assert.equal(b.me, 1); assert.equal(a.seed, b.seed); assert.deepEqual(a.decks, b.decks); assert.equal(a.pal && b.pal, true); X.settle(S, true, 1); assert.deepEqual([S.who[0].sparks, S.who[1].sparks], [1, 5]); assert.equal(S.phase, 'night');
  const T = party(2, 4); T.day = 3; for (let i = 2; i < 8; i++) { T.who[i].out = 2; T.who[i].sparks = 0; } X.challenge(T, 1, 3, 0); assert.equal(X.mayRefuse(T, 1), false); assert.equal(X.answer(T, false, 1), false); assert.equal(X.answer(T, true, 1), true);
});
test('the night waits for the last one, and whoever finds nobody sits out for nothing', () => {
  const S = party(8, 9); for (const [a, b] of [[0, 1], [2, 3], [4, 5]]) { X.challenge(S, b, 1, a); X.answer(S, true, b); X.settle(S, true, a); assert.equal(S.phase, 'day'); } X.leave(S, 7); assert.equal(X.rest(S, 6), true); assert.equal(S.phase, 'night');
  const T = party(7, 9); T.who[7].out = 1; for (const [a, b] of [[0, 1], [2, 3], [4, 5]]) { X.challenge(T, b, 1, a); X.answer(T, true, b); X.settle(T, true, a); } assert.equal(X.mayRest(T, 6), true); X.rest(T, 6); const e = X.night(T); assert.ok(e.some((x) => x.is === 'rest' && x.who === 6)); assert.ok(!e.some((x) => x.is === 'tide')); assert.equal(T.who[6].sparks, 3);
});
test('somebody leaves and comes back; the computer takes his seat meanwhile', () => {
  for (let seed = 1; seed < 200; seed++) { const S = party(3, seed), R = dice(seed + 5); let g = 0, away = null; while (S.phase !== 'over' && g++ < 3000) { if (S.phase === 'night') { X.night(S); if (away !== null) { X.back(S, away); away = null; } continue; } if (R(12) === 0 && away === null && S.people.length > 1) { const n = S.people[R(S.people.length)]; if (!X.running(S, n) && S.who[n].out === null) { X.leave(S, n); away = n; assert.ok(S.who[n].manner); continue; } } step(S, R); } assert.equal(S.phase, 'over', `seed ${seed}`); }
});
test('the computer decides the day of whoever does not', () => {
  for (let seed = 1; seed < 200; seed++) { const S = party(4, seed); let g = 0; while (S.phase !== 'over' && g++ < 200) { if (S.phase === 'night') { X.night(S); continue; } const l = S.people.filter((i) => S.who[i].out === null && !S.done.includes(i)), n = l.find((i) => X.running(S, i)); if (n !== undefined) X.settle(S, seed % 3 === 0, n); else assert.ok(l.some((i) => X.decide(S, i)), 'somebody can always go on; the others wait for an answer'); } assert.equal(S.phase, 'over'); }
});
test('seen by each person the match is the same one, with himself as number 0', () => {
  for (let seed = 1; seed < 60; seed++) { const S = party(4, seed), R = dice(seed); let g = 0; while (S.phase !== 'over' && g++ < 400) {
    if (S.phase === 'day') for (const n of S.people) { const V = X.as(S, n), t = (i) => (i === n ? 0 : i === 0 ? n : i); assert.equal(V.who[0].deck, S.who[n].deck); const key = (c, f) => c.map((x) => `${f(x.who)} ${x.land} ${x.stakes} ${x.mine} ${x.theirs}`).sort(); if (V.phase === 'day') assert.deepEqual(key(X.choices(V), (x) => x), key(X.choices(S, n), t)); assert.deepEqual(X.as(X.as({ ...S, phase: S.phase }, n), n).who, S.who); const o = X.over(S, n), v = X.over(V); assert.equal(o?.place, v?.place); assert.equal(V.phase === 'duel', !!X.running(S, n)); }
    if (S.phase === 'night') X.night(S); else step(S, R); } }
});
test('whoever is left alone plays on from the morning against computers only, to the end', () => {
  for (let seed = 1; seed < 120; seed++) { const S = party(4, seed), R = dice(seed); let g = 0; for (let d = 0; d < seed % 4; d++) { const day = S.day; while (S.phase !== 'over' && S.day === day && g++ < 900) S.phase === 'night' ? X.night(S) : step(S, R); } if (S.phase === 'over') continue; const n = S.people.find((i) => S.who[i].out === null); if (n === undefined) continue;
    const V = X.as(S, n, true); assert.equal(V.people, undefined); assert.ok(X.fits(V)); assert.equal(V.who[0].deck, S.who[n].deck); g = 0; while (V.phase !== 'over' && g++ < 90) { if (V.phase === 'ask') X.answer(V, true); if (V.phase === 'day') { const c = X.choices(V)[0]; assert.ok(X.challenge(V, c.who, c.stakes[0])); } if (V.phase === 'duel') X.settle(V, R(2) === 0); if (V.phase === 'night') X.night(V); } assert.equal(V.phase, 'over'); }
});

import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import * as X from './royale.js'; import * as C from './crew.js'; import { deal, table, caught } from './robot.js';
const cards = JSON.parse(fs.readFileSync(new URL('../assets/monsters/index.json', import.meta.url))); C.know(cards); deal(cards); const DECKS = Object.values(X.LANDS).flatMap((l) => l.home), dice = (x) => (n) => { x = (x + 0x6d2b79f5) | 0; let t = Math.imul(x ^ (x >>> 15), 1 | x); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) % n; };
const make = (P, seed) => C.keep({ code: 'ACDEF', seed, seats: Array.from({ length: P }, (_, i) => ({ key: `k${i}`, deck: DECKS[(seed * 3 + i * 5) % 23] })) });
// Several people, a net that loses lines, and a book that is loaded again: all of it with a clock of its own.
function evening(P, seed, { drop = 0, reload = 0, quit = 0, slow = 0, lazy = 0 } = {}) {
  let K = make(P, seed), now = 1000; const R = dice(seed * 131 + P), at = Array.from({ length: P }, () => ({ no: 0, pend: [], on: true, t: null, box: [], until: 0, left: false })), sum = { moves: 0, clock: 0, left: 0, reloads: 0, breaks: 0 };
  const post = () => { while (K.out.length) { const [to, m] = K.out.shift(); at.forEach((c, n) => { if ((to === 'all' || to === n) && c.on) c.box.push(m.k === 'now' ? JSON.parse(JSON.stringify(C.told(K, n, now))) : JSON.parse(JSON.stringify(m))); }); } if (K.last?.by === 'clock' && K.last.id !== sum.c_) { sum.c_ = K.last.id; sum.clock++; } if (K.last?.by === 'left' && K.last.id !== sum.l_) { sum.l_ = K.last.id; sum.left++; } };
  const send = (c, n, op) => { c.pend.push([++c.no, op]); if (c.on) flush(c, n); }, flush = (c, n) => { for (const [no, op] of [...c.pend]) if (!C.put(K, n, no, JSON.parse(JSON.stringify(op)), now)) break; c.pend = c.pend.filter(([no]) => no > K.seats[n].got); post(); };
  post(); let g = 0; while (K.S.phase !== 'over' && g++ < 60000) {
    now += 700; if (reload && R(reload) === 0) { const s = JSON.parse(JSON.stringify(K)); C.know(cards); K = s; sum.reloads++; C.line(K, 0, true, now); }
    if (g % 2) { C.tick(K, now); post(); }
    const n = R(P), c = at[n]; if (n && drop && c.on && R(drop) === 0) { c.on = false; c.until = now + 1000 * (R(10) === 0 ? 90 : 1 + R(20)); C.line(K, n, false, now); sum.breaks++; post(); continue; }
    if (n && quit && !c.left && R(quit) === 0) { c.left = true; c.on = false; C.bye(K, n, now); post(); continue; }
    if (!c.on) { if (!c.left && now > c.until) { c.on = true; c.box = []; C.line(K, n, true, now); post(); flush(c, n); } continue; }
    for (const m of c.box.splice(0)) if (C.hear(c, m)) c.box.push(JSON.parse(JSON.stringify(C.told(K, n, now)))); if (c.box.length) continue;
    const v = c.v; if (!v) continue; const V = X.as(v.S, n); if (lazy && n === 1 && V.phase !== 'duel' && X.persons(K.S).filter((i) => K.S.who[i].out === null).length > 1) continue; // nobody waits for the last one
    if (c.t && !v.duel && c.t.d.winner === null && !c.pend.length) c.t = null; // the book ended it
    if (v.duel && c.t?.D.id !== v.duel.id && !c.pend.length) c.t = { ...table(v.duel, n), D: v.duel };
    if (c.t && c.t.d.winner === null) {
      const { d, me, D, r } = c.t;
      assert.ok(C.follow(D, r), `the table of ${n} and the book differ`); if (d.winner !== null || (d.ask ? d.ask.p : d.player) !== me || (slow && n === 1 && R(slow))) { if (v.half !== null && v.half + 0 > 190000 && n === 1) send(c, n, { a: 'late', duel: D.id }); continue; }
      let m = caught(d), i = D.moves[me].length; try { d.do({ ...m, p: me }); } catch { m = { a: 'finish' }; d.do({ ...m, p: me }); } r.at[me]++; const h = d.check(); D.moves[me].push([m, h]); sum.moves++; send(c, n, { a: 'mv', duel: D.id, i, m, h }); continue;
    }
    if (c.pend.length) continue; const cs = V.phase === 'day' ? X.choices(V) : []; if (V.phase === 'ask') send(c, n, { a: 'answer', yes: !V.may.refuse || R(3) > 0 }); else if (V.phase === 'day') { const to = (i) => (i === n ? 0 : i === 0 ? n : i), q = cs[R(Math.max(1, cs.length))]; if (V.may.rest && (!q || R(8) === 0)) send(c, n, { a: 'rest' }); else if (q) send(c, n, { a: 'challenge', who: to(q.who), stake: q.stakes[0] }); }
  }
  if (K.S.phase !== 'over') console.log('AT', now, g, at.map((c, n) => [n, c.on, c.pend.length, c.no, K.seats[n].got, c.t && [c.t.D.id, c.t.d.winner, c.t.d.player, c.t.d.ask, c.t.D.moves.map((x) => x.length), c.t.r.at]]).map((x) => JSON.stringify(x)).join('\n'), JSON.stringify(Object.values(K.duels).map((D) => [D.id, D.who, D.moves.map((x) => x.length)])));
  assert.equal(K.S.phase, 'over', `stuck: ${P} people, seed ${seed}, ${JSON.stringify({ ...K, S: { ...K.S, log: 0 } }).slice(0, 1500)}`); assert.equal(K.odd ?? 0, 0, 'a move did not fit'); assert.deepEqual(K.S.who.map((w) => w.place).sort(), [1, 2, 3, 4, 5, 6, 7, 8]);
  for (const c of at) for (const m of c.box) C.hear(c, m);
  for (const c of at) if (c.on && c.v) assert.deepEqual(c.v.S, JSON.parse(JSON.stringify(K.S)), 'everybody has the same match at the end'); return { ...sum, min: now / 60000 };
}
const some = (name, P, n, o, see = () => {}) => test(name, () => { const l = []; for (let s = 1; s <= n; s++) l.push(evening(P, s, o)); see(l); });
some('two people play a whole match', 2, 6, {}); some('four people', 4, 4, {}); some('eight people', 8, 3, {});
some('lines break all the time', 3, 6, { drop: 40 }, (l) => assert.ok(l.some((x) => x.breaks > 5)));
some('the maker loads his page again, in duels too', 3, 6, { reload: 60, drop: 80 }, (l) => assert.ok(l.every((x) => x.reloads > 1)));
some('people leave for good', 4, 8, { quit: 150 }, (l) => assert.ok(l.some((x) => x.left)));
some('one is slow: his time runs out and the computer finishes for him', 3, 5, { slow: 60 }, (l) => assert.ok(l.some((x) => x.clock)));
some('one does nothing at all: the others go on without him', 3, 4, { lazy: 1 });
test('a friend who sleeps in a duel between friends: the clock runs as soon as the third one has finished', () => {
  const K = make(3, 5), X_ = X, seat = [0, 0, 0], op = (n, o, t) => C.put(K, n, ++seat[n], o, t); op(0, { a: 'challenge', who: 1, stake: 1 }, 1); op(1, { a: 'answer', yes: true }, 2); assert.equal(Object.keys(K.duels).length, 1); assert.equal(K.half, null); op(2, { a: 'rest' }, 5000); assert.equal(K.half, 5000); let t = 5000; while (t < 5000 + C.T.most - 1000) C.tick(K, t += 1000); assert.equal(K.S.day, 1); C.tick(K, t += 1000); C.tick(K, t += 1000); assert.equal(K.S.day, 2); assert.equal(K.last.by, 'clock'); assert.ok(X_.fits({ ...C.alone(K.dawn, 2) }));
});
test('two friends in the only duel, and one falls asleep: three minutes without a move end it', () => {
  const K = make(2, 5); C.put(K, 0, 1, { a: 'challenge', who: 1, stake: 1 }, 1); C.put(K, 1, 1, { a: 'answer', yes: true }, 1000); let t = 1000; while (t < C.T.clock) C.tick(K, t += 1000); assert.equal(K.S.day, 1); C.tick(K, t += 1000); C.tick(K, t += 1000); assert.equal(K.last.by, 'clock'); assert.equal(K.S.day, 2);
});
const four = () => { const K = make(4, 5), no = [0, 0, 0, 0]; return { K, op: (n, o, t = 1) => C.put(K, n, ++no[n], o, t) }; };
test('two duels that end in the same moment: each of the four hears of his own', () => {
  const { K, op } = four(); op(0, { a: 'challenge', who: 1, stake: 1 }); op(1, { a: 'answer', yes: true }); op(2, { a: 'challenge', who: 3, stake: 1 }); op(3, { a: 'answer', yes: true }); const id = [0, 1, 2, 3].map((n) => C.told(K, n, 1).duel.id); let t = 0; while (K.S.day === 1) C.tick(K, t += 1000); for (const n of [0, 1, 2, 3]) { const m = C.told(K, n, t); assert.equal(m.duel, null); assert.equal(m.last.id, id[n]); assert.equal(m.last.by, 'clock'); }
});
test('who comes back while the computer has his seat waits until the morning', () => {
  const { K, op } = four(); op(0, { a: 'challenge', who: 1, stake: 1 }); op(1, { a: 'answer', yes: true }); C.line(K, 1, false, 1); let t = 0; while (K.S.people.includes(1)) C.tick(K, t += 1000); C.line(K, 1, true, t); const m = C.told(K, 1, t), V = X.as(m.S, 1); assert.equal(m.duel, null); assert.equal(V.phase, 'wait'); assert.equal(V.away, true); assert.equal(V.duel, null); K.out = []; op(1, { a: 'rest' }, t); assert.deepEqual(K.out, [[1, { k: 'now' }]]);
  op(2, { a: 'rest' }, t); op(3, { a: 'rest' }, t); while (K.S.day === 1) C.tick(K, t += 1000); assert.ok(K.S.people.includes(1)); assert.notEqual(X.as(K.S, 1).phase, 'wait');
});
test('the maker sleeps for ten minutes: nobody loses time by it', () => {
  const { K, op } = four(); C.tick(K, 1000); op(0, { a: 'challenge', who: 1, stake: 1 }, 1000); op(1, { a: 'answer', yes: true }, 1000); op(2, { a: 'challenge', who: 3, stake: 1 }, 1000); C.line(K, 3, false, 1000); C.tick(K, 601000); assert.equal(Object.keys(K.duels).length, 1); assert.equal(K.S.asks.length, 1); assert.ok(K.S.people.includes(3)); let t = 601000; while (t < 603000 + C.T.ask) C.tick(K, t += 1000); assert.equal(K.S.asks.length, 0);
});
test('whoever waits hears how far the duel of the others is', () => {
  const { K, op } = four(); op(0, { a: 'challenge', who: 1, stake: 1 }); op(1, { a: 'answer', yes: true }); const D = Object.values(K.duels)[0], G = { v: null }; C.hear(G, JSON.parse(JSON.stringify(C.told(K, 2, 1)))); assert.deepEqual(G.v.how[D.id], [8000, 8000]); C.hear(G, { k: 'how', duel: D.id, how: [8000, 6100] }); assert.deepEqual(G.v.how[D.id], [8000, 6100]);
});
test('a question of the computer waits for its answer, one of a person runs out', () => {
  const { K, op } = four(); const [t0] = [1e6]; C.tick(K, t0); K.S.asks.length = 0; const pc = K.S.who.findIndex((w, i) => !K.S.people.includes(i)); K.S.asks.push({ who: pc, land: K.S.who[0].land, stake: 1, to: 0 }); op(1, { a: 'challenge', who: 2, stake: 1 });
  for (let i = 1; i <= 60; i++) C.tick(K, t0 + i * 1000); assert.deepEqual(K.S.asks.map((q) => q.who), [pc]);
});
test('the line of one breaks just before the last moves of his friend: he still gets to see the end', () => {
  for (let seed = 1; seed < 5; seed++) {
    const K = make(2, seed), G = { v: null }, no = [0, 0], op = (n, o) => C.put(K, n, ++no[n], JSON.parse(JSON.stringify(o)), 1), copy = (x) => JSON.parse(JSON.stringify(x)); op(0, { a: 'challenge', who: 1, stake: 1 }); op(1, { a: 'answer', yes: true });
    const D = Object.values(K.duels)[0], whole = table(copy(D), 0), l = []; while (whole.d.winner === null) { const { d } = whole, p = d.ask ? d.ask.p : d.player; let m = caught(d); try { d.do({ ...m, p }); } catch { m = { a: 'finish' }; d.do({ ...m, p }); } l.push([p, m, d.check()]); }
    const b = l.findLastIndex(([p]) => p === D.who.indexOf(1)), i = [0, 0]; // up to his own last move he hears everything
    l.forEach(([p, m, h], k) => { if (k === b + 1 || (b === l.length - 1 && k === b)) C.hear(G, copy(C.told(K, 1, 1))); op(D.who[p], { a: 'mv', duel: D.id, i: i[p]++, m, h }); }); if (!G.v) C.hear(G, copy(C.told(K, 1, 1)));
    const held = G.v.duel; if (!held) continue; assert.equal(C.ends(held), false); assert.equal(K.last.by, null); C.hear(G, copy(C.told(K, 1, 2))); assert.equal(G.v.duel, null); assert.equal(C.ends(held), true);
  }
});

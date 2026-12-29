// A match of eight with several people. One device, that of whoever made the link, keeps the order: it holds the match, plays every duel along and works out the night.
// Only rules and book-keeping here, no net and no page. K, the book, is plain JSON and survives a reload; whatever came through the net has been checked for its form in room.js.
//   keep(...)            a new book          put(K, seat, n, op, now)   what a person does, each thing with its number: a second time does nothing
//   tick(K, now)         clocks and people who are gone; call it every second       K.out   what is to be sent: [seat or 'all', message]
//   { a: 'challenge', who, stake } { a: 'answer', yes } { a: 'rest' } { a: 'go', land } { a: 'mv', duel, i, m, h }   a move of a duel, its number in the own list and the check of the duel after it
//   { a: 'late', duel }  his time to think is over
import { Duel, buildDeck, reply, think } from './rules.js';
import * as X from './royale.js';

export const T = { ask: 45000, gone: 60000, clock: 180000, most: 600000 }; // ms: how long a question stands; after how long without a line the computer takes over; to think once half the duels are done; and at the very most, moving pictures and all
const NAP = 5000; let CARDS = null, STOCK = {}, build = null; const refs = new Map(); // the duels as they stand, played along; made again from their moves whenever they are missing
export function know(cards, stock = null) { CARDS = cards; STOCK = {}; build = stock; refs.clear(); X.know(cards); }
const deck = (n) => (STOCK[n] ??= build ? build(n) : buildDeck(CARDS.filter((c) => c.deck === n), n));

// ---- a duel out of its moves. D: { id, x: side(S), who: [seat, seat or null], moves: [[move, check], ...] twice, bot: from which move on the computer plays a side, or null }
export function tune(d, D) { d.choice = true; d.minds = D.who.map((w) => (w === null ? reply : 'ask')); d.side.forEach((q, i) => { q.home = D.x.home[i]; q.life = D.x.life[i]; }); }
const fresh = (D) => { const d = new Duel(CARDS, deck(D.x.decks[0]), deck(D.x.decks[1]), D.x.seed, D.x.decks); tune(d, D); d.begin(); return { d, at: [0, 0] }; };
// The computer does one thing for side p, whose seat a person had.
export function stand_in(d, p, tricks) { if (d.ask) { const q = d.ask; return d.do(q.ids ? { a: 'answer', z: null, id: q.ids[0], p } : { a: 'answer', z: reply(d, q), p }); } const f = think(d, tricks); return f ? f() : d.finish(); }
// Goes on as far as the moves reach. each(events) is told what happened. False: a move does not fit.
export function follow(D, r, each = () => {}) {
  const { d, at } = r; for (let i = 0; d.winner === null && i < 5000; i++) {
    const p = d.ask ? d.ask.p : d.player, next = D.moves[p][at[p]];
    if (D.who[p] === null) { const f = think(d, D.x.tricks); each(f ? f() : d.finish()); continue; } // a rival of the computer from the beginning
    if (next) { try { each(d.do({ ...next[0], p })); } catch { return false; } if (d.check() !== next[1]) return false; at[p]++; continue; }
    if (D.bot?.[p] == null) return true; each(stand_in(d, p, D.x.tricks));
  }
  return true;
}
export const ends = (D) => { const r = fresh(D); return follow(D, r) && r.d.winner !== null; }; // do the moves that are known here lead to the end?
const ref = (K, D) => { let r = refs.get(D.id); if (!r) { r = fresh(D); refs.set(D.id, r); if (!follow(D, r)) r.odd = true; } return r; };
function finish(D, r) { const { d } = r; for (let i = 0; d.winner === null && i < 3000; i++) stand_in(d, d.ask ? d.ask.p : d.player, 12); return d.winner ?? 0; } // both sides as computers

// ---- the book
export function keep({ code, seats, seed, lands = [] }) { // seats: [{ key, deck, land }], the maker first
  const S = X.create({ people: seats.map((s) => ({ deck: s.deck, land: s.land ?? null })), seed }), K = { v: 1, code, S, names: seats.map((s) => s.name ?? ''), seats: seats.map((s) => ({ key: s.key, got: 0, lost: null })), duels: {}, half: null, asked: {}, night: null, last: null, ended: {}, seen: null, dawn: null, rev: 0, out: [] };
  news(K, 0); return K;
}
export const running = (K, n) => Object.values(K.duels).find((D) => D.who.includes(n)) ?? null;
const up = (S) => S.people.filter((i) => S.who[i].out === null), idle = (K) => up(K.S).filter((i) => !K.S.done.includes(i));
// After everything that happened: new duels are opened, the night is played, the clock is set, everybody is told.
function news(K, now) {
  const { S } = K; if (S.phase === 'night') {
    K.seats.forEach((s, n) => { if (s.lost === null && !s.bye) X.back(S, n); }); const day = S.day, before = JSON.stringify(S), e = []; for (let l; (l = X.work(S, Infinity)); ) if (l.length) e.push(l); K.night = { day, before: JSON.parse(before), e }; K.half = null; K.asked = {}; // whoever is here again has his seat back in the morning
  }
  for (const d of S.duels) if (!K.duels[d.seed]) { const me = S.people.includes(d.a) ? d.a : d.b, x = X.side(S, me); K.duels[d.seed] = { id: d.seed, x, who: [d.a, d.b].map((i) => (S.people.includes(i) ? i : null)), moves: [[], []], bot: null, at: now }; }
  for (const q of S.asks) K.asked[`${q.who} ${q.to}`] ??= now; for (const k of Object.keys(K.asked)) if (!S.asks.some((q) => `${q.who} ${q.to}` === k)) delete K.asked[k];
  const at = S.day + (S.duels.some((d) => d.land === X.CROWN) ? 0.5 : 0); if (S.phase === 'day' && K.at !== at) { K.at = at; K.dawn = JSON.parse(JSON.stringify(S)); } // the last morning: with it anybody can go on alone
  const l = up(S), one = (i) => { const e = S.log.findIndex((x) => x.is === 'duel' && x.day === S.day && (x.a === i || x.b === i)); return S.done.includes(i) ? (e < 0 ? `p${i}` : `e${e}`) : running(K, i)?.id ?? `p${i}`; }, many = (yes) => new Set(l.filter((i) => S.done.includes(i) === yes).map(one)).size, done = many(true); // two friends in one duel count once
  if (S.phase === 'day' && done && many(false) && done >= many(false)) K.half ??= now; else K.half = null;
  K.rev++; K.out.push(['all', { k: 'now' }]);
}
function settled(K, D, w, by = null) { const n = D.who[0] ?? D.who[1], mine = D.who[0] === null ? 1 : 0; delete K.duels[D.id]; refs.delete(D.id); K.last = { id: D.id, by, w, ...(by === null && D.who.every((i) => i !== null) ? { moves: D.moves, bot: D.bot } : {}) }; /* the last moves of a friend go along: a line may have been broken just then */ for (const i of D.who) if (i !== null) K.ended[i] = K.last; X.settle(K.S, w === mine, n); }
const run = (K, D, now) => { const r = ref(K, D); if (r.odd || !follow(D, r)) { K.odd = (K.odd ?? 0) + 1; settled(K, D, finish(D, r), 'odd'); news(K, now); return; } if (r.d.winner !== null) { settled(K, D, r.d.winner); return news(K, now); } const how = r.d.side.map((q) => q.life); if (how.join() !== D.how?.join()) { D.how = how; K.out.push(['all', { k: 'how', duel: D.id, how }]); } }; // whoever waits sees how far the others are
export function put(K, n, no, op, now) {
  const seat = K.seats[n]; if (!seat || no <= seat.got) return true; if (no !== seat.got + 1) return false; seat.got = no; const { S } = K; let ok = false; // one is missing: it comes again
  if (op.a === 'mv') { const D = K.duels[op.duel], p = D?.who.indexOf(n); if (!D || p < 0 || D.bot?.[p] != null || op.i !== D.moves[p].length) return true; D.moves[p].push([op.m, op.h]); D.at = now; const o = D.who[1 - p]; if (o !== null) K.out.push([o, { k: 'mv', duel: D.id, p, i: op.i, m: op.m, h: op.h }]); run(K, D, now); return true; }
  if (!S.people.includes(n)) { K.out.push([n, { k: 'now' }]); return true; } // the computer has his seat until the morning
  if (op.a === 'late') { const D = K.duels[op.duel]; if (D?.who.includes(n) && K.half !== null) { settled(K, D, finish(D, ref(K, D)), 'clock'); ok = true; } }
  else if (op.a === 'challenge') ok = X.challenge(S, op.who, op.stake, n); else if (op.a === 'answer') ok = X.answer(S, op.yes, n); else if (op.a === 'rest') ok = X.rest(S, n); else if (op.a === 'go') ok = X.go(S, op.land, n);
  if (ok) news(K, now); else K.out.push([n, { k: 'now' }]); return true; // refused: he is told how things stand
}
export function line(K, n, there, now) { const s = K.seats[n]; if (there) { s.lost = null; s.bye = false; K.out.push(['all', { k: 'now' }]); } else if (s.lost === null) { s.lost = now; K.out.push(['all', { k: 'now' }]); } }
export function bye(K, n, now) { const s = K.seats[n]; s.lost ??= now; s.bye = true; tick(K, now); } // he left on purpose: nobody waits for him
export function tick(K, now) {
  const { S } = K, nap = K.seen === null ? 0 : now - K.seen; K.seen = now; if (S.phase === 'over') return;
  if (nap > NAP) { const on = (t) => Math.min(now, t + nap); if (K.half !== null) K.half = on(K.half); for (const k of Object.keys(K.asked)) K.asked[k] = on(K.asked[k]); for (const D of Object.values(K.duels)) D.at = on(D.at); for (const s of K.seats) if (s.lost !== null) s.lost = on(s.lost); } // this device was asleep: nobody could reach it, so nobody's time has run
  K.seats.forEach((s, n) => { if (s.lost === null || !S.people.includes(n) || (!s.bye && now - s.lost < T.gone)) return;
    const D = running(K, n); X.leave(S, n); if (D) { const p = D.who.indexOf(n); if (D.who[1 - p] === null || D.bot?.[1 - p] != null) settled(K, D, finish(D, ref(K, D)), 'left'); else { D.bot ??= [null, null]; D.bot[p] = D.moves[p].length; K.out.push([D.who[1 - p], { k: 'bot', duel: D.id, bot: D.bot }]); news(K, now); return run(K, D, now); } } news(K, now); });
  for (const q of [...S.asks]) if (S.people.includes(q.who) /* a computer waits as long as it takes */ && now - (K.asked[`${q.who} ${q.to}`] ?? now) > T.ask) { if (!X.answer(S, false, q.to)) X.answer(S, true, q.to); news(K, now); }
  for (const D of Object.values(K.duels)) if (K.half === null && D.who.every((i) => i !== null) && !D.bot && now - D.at > T.clock) { settled(K, D, finish(D, ref(K, D)), 'clock'); news(K, now); } // two friends in one duel, and one of them has fallen asleep
  if (K.half !== null && now - K.half > T.clock) for (const n of idle(K)) { if (K.half === null) break; const D = running(K, n); if (D ? now - K.half > T.most : true) { if (!D && !X.decide(S, n)) continue; if (!D) news(K, now); const E = running(K, n); if (E) settled(K, E, finish(E, ref(K, E)), 'clock'); news(K, now); } }
}
// What seat n is told: the match, his duel, the last night and the last morning (whole: only once a day, and after a broken line), and how long half of them have been waiting.
export function told(K, n, now, whole = true) { const R = running(K, n), D = R && R.bot?.[R.who.indexOf(n)] == null ? R : null; return { k: 'now', rev: K.rev, seat: n, got: K.seats[n].got, S: K.S, duel: D, ...(whole ? { night: K.night, dawn: K.dawn } : {}), last: K.ended[n] ?? null, names: K.names, how: Object.fromEntries(Object.values(K.duels).map((x) => [x.id, x.how ?? x.x.life])), half: K.half === null ? null : now - K.half, lost: K.seats.flatMap((s, i) => (s.lost !== null ? [i] : [])) }; }
// Everybody has the last morning: with it he can go on alone.
export const alone = (S, n) => X.as(S, n, true);

// ---- the other side: what a person's device knows. G: { v: what was told last }. True: something is missing, and all of it has to be told again.
export function hear(G, m) {
  const D = G.v?.duel; if (m.k === 'now') { if (G.v && m.rev < G.v.rev) return false; const N = m.duel; if (D && N?.id === D.id) { for (const p of [0, 1]) if (N.moves[p].length > D.moves[p].length) D.moves[p] = N.moves[p]; D.bot = N.bot ?? D.bot; m.duel = D; } else if (D && m.last?.id === D.id && m.last.moves) { for (const p of [0, 1]) if (m.last.moves[p].length > D.moves[p].length) D.moves[p] = m.last.moves[p]; D.bot = m.last.bot ?? D.bot; } if (m.night === undefined) { m.night = G.v?.night ?? null; m.dawn = G.v?.dawn ?? null; } G.v = m; return false; } // the duel stays the same object, a table holds it; own moves may be ahead of the book
  if (m.k === 'how') { if (G.v) G.v.how = { ...G.v.how, [m.duel]: m.how }; return false; }
  if (!D || m.duel !== D.id) return false; if (m.k === 'bot') { D.bot = m.bot; return false; }
  const l = D.moves[m.p]; if (m.i === l.length) l.push([m.m, m.h]); return m.i > l.length;
}

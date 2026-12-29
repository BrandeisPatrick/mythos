// The match: eight duelists on seven lands, and every night the sea takes land away. Only rules here, no page and no picture.
// Everything about a match is the one plain object S: JSON can keep it, and the same seed with the same moves gives the same match.
//
//   S.phase   'day'    you choose: go() as often as you like, then challenge() or rest()
//             'ask'    somebody has come to your land and wants a duel (S.ask): answer()
//             'duel'   your duel is on (S.duel, the final too): side() is what the table needs, settle() what came of it
//             'night'  the others play, the sea rises: work() bit by bit or night() at once, then it is day again, or the final, or over
//             'over'   over() says how it ended
//
// A duelist is a number: 0 is you, 1 to 7 are the rivals. S.who[n] = { deck, manner, land, sparks, won, lost, out }, out: the day on which the last spark went, else null.
// What happened comes as a list of events, in the order in which it is to be shown. They are in S.log too, each with its day:
//   { is: 'duel', a, b, land, stake, won }   won: the number of the winner; stake: the sparks that changed hands       { is: 'tide', who, n }    who hid all day pays n sparks to the sea
//   { is: 'rest', who }                      had nobody to duel with, or need not
//   { is: 'out', who, place }                no spark left                       { is: 'sink', land }      it is gone
//   { is: 'move', who, land, from }          from a land that sank, or by choice { is: 'soon', land }      goes under the coming night
//   { is: 'day', day, stake, all }           the least stake from now on; all: everything is at stake        { is: 'ask', who, land, stake }   { is: 'final', a, b, stake }   { is: 'end', who }
//
// Several people in one match (room.js, crew.js): S.people holds their numbers, without it only 0 is a person and nothing below changes. Then S.phase stays 'day' as long as somebody still duels:
//   S.duels   the duels of people that are on now      S.asks   { who, land, stake, to }: open questions      S.done   who has finished the day      S.free   who sat out for nothing, because nobody was left
// Everything a person does takes his number as the last word, 0 if it is left out. as(S, n) is the same match seen by person n, with himself as 0: what the pages show, and what he plays on with alone.
import { Duel, buildDeck, random, reply, think } from './rules.js';

export const HOME_BONUS = 300;
export const LANDS = { // in their ring; ground: whose table shows this land when nobody at home there is in the duel
  ember: { name: 'Ember Peak', home: ['Dragon', 'Dino', 'Topology'], ground: 'Dragon' }, grove: { name: 'Wild Grove', home: ['Garden', 'Shadow', 'Bird'], ground: 'Garden' },
  ruins: { name: 'Sun Ruins', home: ['Egypt', 'Myth', 'Clockwork'], ground: 'Egypt' }, hollow: { name: 'Night Hollow', home: ['Undead', 'Puppet', 'Magician'], ground: 'Undead' },
  fair: { name: 'Fairground', home: ['Candy', 'Kitchen', 'Sports'], ground: 'Candy' }, neon: { name: 'Neon City', home: ['Racer', 'Pixel', 'Tech', 'Hero'], ground: 'Racer' },
  gale: { name: 'Galehorn', home: ['Fish', 'Norse', 'Starship', 'Trooper'], ground: 'Norse' } };
export const CROWN = 'crown', homeOf = (deck) => Object.keys(LANDS).find((l) => LANDS[l].home.includes(deck)) ?? null, nameOf = (land) => (land === CROWN ? 'The Crown' : LANDS[land].name);
const DECKS = Object.values(LANDS).flatMap((l) => l.home);
// The knobs. least, most: the stakes of the first days; all: from this day on everything is at stake, so that eight become four, two and one, and nobody drowns with sparks in hand;
// tricks: how much your rival knows on each day (17 is everything), last in the final; sinks: how many lands go under in each night, after the last one only the Crown is dry; life: what everybody starts a duel with, and what each spark adds to it: three sparks make the usual 8000.
export const RULE = { players: 8, sparks: 3, least: [1, 1], most: [2, 2], all: 3, sinks: [1, 2, 2, 2], tide: 1, ask: 0.45, life: [5000, 1000, 12000], tricks: [3, 5, 8, 10, 12] };

// ---- chance: the state of the dice lies in S
const roll = (S) => { S.dice = (S.dice + 0x6d2b79f5) | 0; let t = Math.imul(S.dice ^ (S.dice >>> 15), 1 | S.dice); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const pick = (S, l) => l[Math.floor(roll(S) * l.length)], mix = (S, l) => { l = [...l]; for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(roll(S) * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; }, seed = (S) => Math.floor(roll(S) * 2 ** 31);
const tell = (S, e) => { S.log.push({ ...e, day: S.day }); return e; };

// ---- what there is
export const alive = (S) => S.who.flatMap((w, i) => (w.out === null ? [i] : [])), dry = (S) => Object.keys(LANDS).filter((l) => !S.sunk.includes(l));
export const who = (S, land) => alive(S).filter((i) => S.who[i].land === land);
export const lands = (S) => [...Object.keys(LANDS), CROWN].map((id) => ({ id, name: nameOf(id), dry: !S.sunk.includes(id), soon: S.soon.includes(id), home: LANDS[id]?.home ?? [], mine: homeOf(S.who[0].deck) === id, who: who(S, id) }));
const of = (S, table) => table[Math.min(S.day, table.length) - 1];
export const all = (S) => S.day >= RULE.all, least = (S) => of(S, RULE.least);
export const life = (S, n) => Math.min(RULE.life[2], RULE.life[0] + RULE.life[1] * S.who[n].sparks);
// Between which stakes a may choose against b. When everything is at stake that is all a has, and the loser gives all of his own. Whoever has less than the least stake puts in all he has.
export const stakes = (S, a, b) => { if (all(S)) return [S.who[a].sparks, S.who[a].sparks]; const has = Math.min(S.who[a].sparks, S.who[b].sparks), low = Math.min(has, of(S, RULE.least)); return [low, Math.max(low, Math.min(has, of(S, RULE.most)))]; };
export const persons = (S) => S.people ?? [0], human = (S, i) => (S.people ? S.people.includes(i) : !i);
export const bonus = (S, n, land) => (homeOf(S.who[n].deck) === land ? HOME_BONUS : 0);
// Whom you can challenge, land by land: { who, land, stakes: [least, most], all, mine, theirs, life: [yours, theirs] }; mine, theirs: what the ground gives each of you there; all: everything is at stake.
const taken = (S, i) => !!S.people && (S.done.includes(i) || S.duels.some((d) => d.a === i || d.b === i) || S.asks.some((q) => q.who === i || q.to === i)); // he has no time for anybody else today
export const choices = (S, me = 0) => (S.phase !== 'day' || S.who[me].out !== null || taken(S, me) ? [] : alive(S).filter((i) => i !== me && !taken(S, i)).map((i) => ({ who: i, land: S.who[i].land, stakes: stakes(S, me, i), all: all(S), life: [life(S, me), life(S, i)], mine: bonus(S, me, S.who[i].land), theirs: bonus(S, i, S.who[i].land) })));

// ---- a new match. rivals: the seven other decks, if somebody wants to choose them
export function create({ deck, seed: s = Date.now(), land = null, rivals = null, people = null }) { // people: [{ deck, land }], every deck once
  const own_ = people ?? [{ deck, land }], P = own_.length;
  const S = { v: 1, seed: s >>> 0, dice: s | 0, day: 1, phase: 'day', who: [], sunk: [], soon: [], ask: null, duel: null, todo: null, winner: null, log: [] };
  const others = rivals ?? mix(S, DECKS.filter((d) => !own_.some((p) => p.deck === d))).slice(0, RULE.players - P), manners = mix(S, ['careful', 'careful', 'greedy', 'greedy', 'greedy', 'hunter', 'hunter']), one = (d, manner, l) => ({ deck: d, manner, land: l, sparks: RULE.sparks, won: 0, lost: 0, out: null });
  if (people) Object.assign(S, { people: people.map((_, i) => i), duels: [], asks: [], done: [], free: [] });
  S.who = [...own_.map((p) => one(p.deck, null, p.land ?? homeOf(p.deck))), ...others.map((d, i) => one(d, manners[i % manners.length], null))];
  // One rival on each land, some of them at home; so there is somebody wherever you look.
  const free = new Set(Object.keys(LANDS)), order = mix(S, others.map((_, i) => i + P)); let own = 3;
  for (const i of order) { const h = homeOf(S.who[i].deck); if (own && free.has(h)) { S.who[i].land = h; free.delete(h); own--; } }
  const rest = mix(S, [...free]); for (const i of order) S.who[i].land ??= rest.pop() ?? pick(S, Object.keys(LANDS));
  warn(S); return S;
}
const warn = (S) => { const n = RULE.sinks[S.day - 1] ?? 9, l = dry(S); S.soon = []; for (let i = 0; i < n && l.length; i++) { const at = Math.floor(roll(S) * l.length); S.soon.push(l.splice(at, 1)[0]); } return S.soon.map((land) => tell(S, { is: 'soon', land })); };

// ---- your day
export function go(S, land, me = 0) { if (S.phase !== 'day' || !dry(S).includes(land) || taken(S, me)) return false; S.who[me].land = land; return true; }
export function challenge(S, rival, stake, me = 0) {
  if (!choices(S, me).some((c) => c.who === rival)) return false; const [low, high] = stakes(S, me, rival); if (all(S)) stake = low; if (!Number.isInteger(stake) || stake < low || stake > high) return false;
  S.who[me].land = S.who[rival].land; if (S.people && human(S, rival)) { S.asks.push({ who: me, land: S.who[me].land, stake, to: rival }); return true; } return begin(S, me, rival, stake, S.who[me].land); // a person is asked first
}
const begin = (S, a, b, stake, land) => { const d = { a, b, stake, land, seed: seed(S), all: all(S) }; if (S.people) { S.duels.push(d); S.phase = 'day'; return true; } S.duel = d; S.ask = null; S.phase = 'duel'; return true; };
export function answer(S, yes, me = 0) { // No costs nothing: the day is still yours
  if (S.people) { const q = S.asks.find((x) => x.to === me); if (S.phase !== 'day' || !q || (!yes && !mayRefuse(S, me))) return false; S.asks.splice(S.asks.indexOf(q), 1); return yes ? (human(S, q.who) ? begin(S, q.who, me, q.stake, q.land) : begin(S, me, q.who, q.stake, q.land)) : true; }
  if (S.phase !== 'ask') return false; const { who: r, stake, land } = S.ask; if (yes) return begin(S, 0, r, stake, land); S.ask = null; S.phase = 'day'; return true;
}
// On the last days everybody has to duel. So a friend can be refused only as long as there is still a rival of the computer for him.
export const mayRefuse = (S, me = 0) => { if (!S.people || !all(S)) return true; const q = S.asks.find((x) => x.to === me); return !q || !human(S, q.who) || alive(S).filter((i) => !human(S, i) && !taken(S, i)).length > 1; };
// To sit a day out. At first the sea wants its part for it, but it never takes the last spark: who has only one has to duel. On the last days there is nowhere to hide, only: when somebody has to be left over, it is whoever has the most sparks, and then it is free.
const alone = (S, me) => !!S.people && !alive(S).some((i) => i !== me && !taken(S, i)) && !S.asks.length; // all others have their duel: then it costs nothing
export const mayRest = (S, me = 0) => S.phase === 'day' && S.who[me].out === null && !taken(S, me) && (alone(S, me) || (all(S) ? spare(S) === me : S.who[me].sparks > RULE.tide));
export function rest(S, me = 0) { if (!mayRest(S, me)) return false; if (S.people) { if (alone(S, me)) S.free.push(me); S.done.push(me); return evening(S); } dusk(S); return true; }
const evening = (S) => { if (S.phase === 'day' && S.people.every((i) => S.who[i].out !== null || S.done.includes(i)) && !S.duels.length) { S.asks = []; dusk(S); } return true; }; // the last one has finished
const spare = (S) => { const l = alive(S); return all(S) && l.length % 2 ? l.sort((x, y) => S.who[y].sparks - S.who[x].sparks || S.who[y].won - S.who[x].won || x - y)[0] : null; };

// What the table needs for your duel. home: what the ground gives to each side; ground: the deck whose table it is, null: the neutral one; tricks: how much the rival knows.
export const running = (S, me = 0) => (S.people ? S.duels.find((d) => d.a === me || d.b === me) ?? null : S.duel);
export function side(S, me = 0) {
  if (!running(S, me)) return null; const { a, b, stake, land, seed: s } = running(S, me), at = [a, b].find((n) => bonus(S, n, land));
  return { decks: [S.who[a].deck, S.who[b].deck], rival: b === me ? a : b, ...(S.people ? { me: a === me ? 0 : 1, pal: human(S, a) && human(S, b) } : {}), home: [bonus(S, a, land), bonus(S, b, land)], land, ground: land === CROWN ? null : at === undefined ? LANDS[land].ground : S.who[at].deck, seed: s, stake, all: running(S, me).all, final: land === CROWN, life: [life(S, a), life(S, b)], tricks: land === CROWN ? RULE.tricks.at(-1) : of(S, RULE.tricks.slice(0, -1)) };
}
export function settle(S, won, me = 0) { // won: whether you have won
  if (S.people) {
    const d = running(S, me); if (!d) return []; const { a, b, stake, land } = d, w = (a === me) === !!won ? a : b; S.duels.splice(S.duels.indexOf(d), 1); for (const i of [a, b]) if (!S.done.includes(i)) S.done.push(i);
    const out = result(S, a, b, stake, land, w); if (land === CROWN) return [...out, ...end(S, w)]; evening(S); return out;
  }
  if (S.phase !== 'duel') return []; const { a, b, stake, land } = S.duel, out = result(S, a, b, stake, land, won ? a : b); S.duel = null; if (land === CROWN) return [...out, ...end(S, won ? a : b)]; dusk(S); return out;
}
function result(S, a, b, stake, land, w) {
  const l = w === a ? b : a; if (all(S)) stake = S.who[l].sparks; const out = [tell(S, { is: 'duel', a, b, land, stake, won: w })]; S.who[w].won++; S.who[l].lost++; S.who[l].sparks -= stake; S.who[w].sparks += stake; return S.who[l].sparks > 0 ? out : [...out, gone(S, l)];
}
const gone = (S, n) => { const place = alive(S).length; S.who[n].out = S.day; S.who[n].place = place; return tell(S, { is: 'out', who: n, place }); };
const end = (S, w) => { const out = alive(S).filter((i) => i !== w).map((i) => gone(S, i)); S.winner = w; S.who[w].place = 1; S.phase = 'over'; return [...out, tell(S, { is: 'end', who: w })]; };

// ---- the night. S.todo: what is still to be done, so that a match kept in the middle of a night goes on where it was
function dusk(S) {
  S.phase = 'night'; const today = S.log.filter((e) => e.is === 'duel' && e.day === S.day).flatMap((e) => [e.a, e.b]), free = mix(S, alive(S).filter((i) => !human(S, i) && !today.includes(i))), pairs = [];
  const idle = free.length % 2 ? free.splice(free.indexOf([...free].sort((x, y) => S.who[y].sparks - S.who[x].sparks)[0]), 1) : []; // whoever has the most sits out
  // Whoever has the most to say about it goes first: hunters, then the greedy, then the careful.
  free.sort((x, y) => RANK[S.who[x].manner] - RANK[S.who[y].manner]);
  while (free.length > 1) { const a = free.shift(), b = aim(S, a, free); free.splice(free.indexOf(b), 1); const [low, high] = stakes(S, a, b); pairs.push([a, b, bet(S, a, b, low, high), seed(S)]); }
  const hid = persons(S).filter((i) => !today.includes(i) && S.who[i].out === null), pays = hid.filter((i) => !all(S) && !S.free?.includes(i)); idle.unshift(...hid.filter((i) => !pays.includes(i))); S.todo = [...pairs.map((p) => ['duel', ...p]), ...pays.map((i) => ['tide', i]), ...idle.map((i) => ['rest', i]), ['sea'], ['dawn']];
}
const RANK = { hunter: 0, greedy: 1, careful: 2 }, HOMING = { hunter: 0.8, greedy: 0.6, careful: 0.35 };
// Whom a rival goes for, and with how much. The duel is fought where the other one stands.
function aim(S, a, l) {
  const w = S.who[a], big = of(S, RULE.most), worth = (b) => { const o = S.who[b], edge = (bonus(S, a, o.land) - bonus(S, b, o.land)) / 300; return w.manner === 'hunter' ? 3 * (o.sparks <= big) - o.sparks + 2 * edge : w.manner === 'greedy' ? o.sparks + 1.2 * edge : 1.2 * edge - 0.3 * o.sparks; };
  return l.map((b) => [worth(b) + 0.8 * roll(S), b]).sort((x, y) => y[0] - x[0])[0][1];
}
function bet(S, a, b, low, high) { if (low >= high) return low; const m = S.who[a].manner, k = m === 'careful' ? 0 : m === 'greedy' ? 0.5 : 0.8, edge = bonus(S, a, S.who[b].land) > bonus(S, b, S.who[b].land); return Math.min(high, low + (roll(S) < k + 0.2 * edge) * 1 + (m === 'hunter' && roll(S) < 0.35)); }

let CARDS = null, STOCK = {}, on = null; // the list of monsters; the decks built of it; the duel of two rivals that is being played just now
export function know(cards) { CARDS = cards; STOCK = {}; on = null; } // the same list the table has. Without it chance alone decides between two rivals
const stock = (n) => (STOCK[n] ??= buildDeck(CARDS.filter((c) => c.deck === n), n));
// Two rivals really play it out, as two computers. Goes on until `till`; true when somebody has won.
function play(S, [, a, b, , s], till) {
  const key = `${S.seed} ${S.day} ${a} ${b} ${s}`; if (on?.key !== key) { const land = S.who[b].land, n = [S.who[a].deck, S.who[b].deck], d = new Duel(CARDS, stock(n[0]), stock(n[1]), s, n); d.minds = [reply, reply]; [a, b].forEach((x, i) => { d.side[i].home = bonus(S, x, land); d.side[i].life = life(S, x); }); d.begin(); on = { key, d }; }
  const { d } = on; do { if (d.winner !== null) return true; const f = think(d); f ? f() : d.finish(); } while (performance.now() < till); return d.winner !== null;
}
// One piece of the night, at most about ms milliseconds of it. Returns what has happened meanwhile, often nothing yet; null when the night is over.
export function work(S, ms = 6) {
  if (S.phase !== 'night') return null; const till = performance.now() + ms, job = S.todo[0], out = [];
  if (job[0] === 'duel') { const [, a, b, stake, s] = job; let w; if (CARDS) { if (!play(S, job, till)) return []; w = on.d.winner ? b : a; on = null; } else w = random(s)() < 0.5 + (bonus(S, a, S.who[b].land) - bonus(S, b, S.who[b].land)) / 3000 ? a : b; S.todo.shift(); return result(S, a, b, stake, S.who[b].land, w); }
  S.todo.shift(); if (job[0] === 'rest') out.push(tell(S, { is: 'rest', who: job[1] })); else if (job[0] === 'tide') { const w = S.who[job[1]], n = Math.min(w.sparks, RULE.tide); w.sparks -= n; out.push(tell(S, { is: 'tide', who: job[1], n })); if (!w.sparks) out.push(gone(S, job[1])); } else if (job[0] === 'sea') out.push(...sea(S)); else if (job[0] === 'dawn') out.push(...dawn(S)); else if (job[0] === 'final') out.push(...last(S, job, till)); return out;
}
export function night(S) { const out = []; for (let e; (e = work(S, Infinity)); ) out.push(...e); return out; }
function sea(S) {
  const out = []; if (alive(S).length <= 2) return out; for (const land of S.soon) { S.sunk.push(land); out.push(tell(S, { is: 'sink', land })); } S.soon = []; const l = dry(S); if (!l.length) return out;
  for (const i of alive(S)) { const w = S.who[i], from = w.land, h = homeOf(w.deck), wet = !l.includes(from); if (human(S, i) ? !wet : !wet && roll(S) < 0.5) continue; const to = l.includes(h) && !human(S, i) && roll(S) < HOMING[w.manner] ? h : near(S, from, l, i); if (to !== from) { w.land = to; out.push(tell(S, { is: 'move', who: i, land: to, from })); } }
  return out;
}
// You drift to the next dry land in the ring; the rivals spread, so that few lands stand empty.
function near(S, from, l, i) { const ring = Object.keys(LANDS), at = ring.indexOf(from); if (human(S, i)) return [1, 6, 2, 5, 3, 4].map((k) => ring[(at + k) % 7]).find((x) => l.includes(x)); const n = (x) => who(S, x).filter((k) => !human(S, k)).length, few = Math.min(...l.map(n)); return pick(S, l.filter((x) => n(x) === few)); }
function dawn(S) {
  const left = alive(S); if (S.people) S.done = [], S.free = []; if (left.length === 1) return end(S, left[0]); if (left.length === 2 || !dry(S).length) return crown(S);
  if (persons(S).every((i) => S.who[i].out !== null)) { S.day++; const out = [tell(S, { is: 'day', day: S.day, stake: least(S), all: all(S) }), ...warn(S)]; dusk(S); return out; } // you are out: the others go on without you
  S.day++; S.phase = 'day'; S.todo = null; const out = [tell(S, { is: 'day', day: S.day, stake: least(S), all: all(S) }), ...warn(S)], l = left.filter((i) => !human(S, i) && S.who[i].manner !== 'careful');
  for (const me of persons(S)) if (S.who[me].out === null && l.length && roll(S) < RULE.ask) { const mine = S.who[me].land; const r = l.map((i) => [(S.who[i].manner === 'hunter' ? 1 : 0) + roll(S), i]).sort((x, y) => y[0] - x[0])[0][1], [low, high] = stakes(S, r, me), q = { who: r, stake: bet(S, r, me, low, high), land: mine }; l.splice(l.indexOf(r), 1); if (S.people) S.asks.push({ ...q, to: me }); else { S.ask = q; S.phase = 'ask'; } const from = S.who[r].land; if (from !== mine) { S.who[r].land = mine; out.push(tell(S, { is: 'move', who: r, land: mine, from })); } out.push(tell(S, { is: 'ask', ...q, ...(S.people ? { to: me } : {}) })); }
  return out;
}
// The Crown: the two richest, first by sparks, then by won duels. Everybody else has nowhere left to stand.
function crown(S) {
  const l = alive(S).sort((x, y) => S.who[y].sparks - S.who[x].sparks || S.who[y].won - S.who[x].won || (human(S, x) === human(S, y) ? roll(S) - 0.5 : human(S, x) ? -1 : 1)), two = l.slice(0, 2).sort((x, y) => x - y), out = l.slice(2).reverse().map((i) => gone(S, i));
  for (const i of two) S.who[i].land = CROWN; const [a, b] = two, stake = Math.min(S.who[a].sparks, S.who[b].sparks); out.push(tell(S, { is: 'final', a, b, stake })); S.todo = null;
  if (human(S, a)) begin(S, a, b, stake, CROWN); else if (human(S, b)) begin(S, b, a, stake, CROWN); else { S.phase = 'night'; S.todo = [['final', a, b, stake, seed(S)]]; } return out;
}
function last(S, job, till) { const [, a, b, stake, s] = job; let w; if (CARDS) { if (!play(S, job, till)) { S.todo.unshift(job); return []; } w = on.d.winner ? b : a; on = null; } else w = random(s)() < 0.5 ? a : b; S.todo = null; return [...result(S, a, b, stake, CROWN, w), ...end(S, w)].filter((e, i, q) => e.is !== 'out' || q.findIndex((x) => x.is === 'out' && x.who === e.who) === i); }

// How it ended for you; null while you are still in it. done: the others have finished, too, and winner is known.
export const over = (S, me = 0) => (S.winner === me || S.who[me].out !== null ? { won: S.winner === me, place: S.who[me].place, of: S.who.length, day: S.who[me].out ?? S.day, duels: S.who[me].won + S.who[me].lost, wins: S.who[me].won, done: S.phase === 'over', winner: S.winner } : null);
// A match that was kept: may it go on?
export const fits = (S) => { try { return S.v === 1 && S.who.length === RULE.players && S.who.every((w) => DECKS.includes(w.deck) && Number.isInteger(w.sparks) && w.sparks >= 0) && ['day', 'ask', 'duel', 'night', 'over'].includes(S.phase) && (S.phase !== 'duel' || !!S.duel) && (S.phase !== 'night' || S.todo?.length > 0); } catch { return false; } };

// ---- several people
// A person leaves, or comes back: the computer plays his seat, from his next duel on.
export function leave(S, n) { if (!S.people?.includes(n)) return false; S.people = S.people.filter((i) => i !== n); S.who[n].manner = 'greedy'; S.asks = S.asks.filter((q) => q.who !== n && q.to !== n); if (S.phase === 'day' && S.people.length) evening(S); return true; }
export function back(S, n) { if (!S.people || S.people.includes(n) || S.who[n].out !== null) return false; S.people = [...S.people, n].sort((x, y) => x - y); S.who[n].manner = null; return true; }
// The computer decides the day of a person who does not: [rival, stake] of a duel that now runs, or 'rest'.
export function decide(S, n) {
  if (S.phase !== 'day' || S.who[n].out !== null || S.done.includes(n) || running(S, n)) return false; const q = S.asks.find((x) => x.to === n); if (q) return answer(S, true, n); S.asks = S.asks.filter((x) => x.who !== n);
  const l = choices(S, n).sort((x, y) => human(S, x.who) - human(S, y.who) || y.mine - y.theirs - (x.mine - x.theirs) || x.who - y.who)[0]; if (!l || (all(S) && spare(S) === n)) return rest(S, n);
  S.who[n].land = l.land; return begin(S, n, l.who, l.stakes[0], l.land);
}
export const turned = (i, n) => (i === n ? 0 : i === 0 ? n : i), seen = (e, n) => { const o = { ...e }; for (const k of ['a', 'b', 'won', 'who', 'to']) if (Number.isInteger(o[k])) o[k] = turned(o[k], n); return o; };
// What an event does to the match, for a page that is told of the night and shows it piece by piece.
export function apply(S, e) {
  const w = S.who; S.log.push({ day: S.day, ...e }); if (e.is === 'duel') { const l = e.won === e.a ? e.b : e.a; w[e.won].won++; w[l].lost++; w[l].sparks -= e.stake; w[e.won].sparks += e.stake; } else if (e.is === 'tide') w[e.who].sparks -= e.n; else if (e.is === 'out') { w[e.who].out = S.day; w[e.who].place = e.place; }
  else if (e.is === 'sink') { S.sunk.push(e.land); S.soon = S.soon.filter((l) => l !== e.land); } else if (e.is === 'move') w[e.who].land = e.land; else if (e.is === 'soon') S.soon.push(e.land); else if (e.is === 'final') { w[e.a].land = CROWN; w[e.b].land = CROWN; } else if (e.is === 'day') S.day = e.day; else if (e.is === 'end') { S.winner = e.who; w[e.who].place = 1; }
}
// The same match with person n as number 0; whoever was 0 has his number. In a match for one there is a single question and a single duel, and that is what the pages know.
export function as(S, n, solo = false) {
  const to = (i) => turned(i, n), e_ = (e) => seen(e, n), V = JSON.parse(JSON.stringify(S)); V.who = V.who.map((_, i) => S.who[to(i)]).map((w) => ({ ...w })); V.log = V.log.map(e_); V.winner = V.winner === null ? null : to(V.winner);
  const run = running(S, n), q = S.asks?.find((x) => x.to === n), mine = S.asks?.find((x) => x.who === n); V.duel = run ? e_(run) : null; V.ask = q ? e_(q) : null; if (!solo) { V.people = S.people.map(to).sort((x, y) => x - y); V.duels = S.duels.map(e_); V.asks = S.asks.map(e_); V.done = S.done.map(to); V.free = S.free.map(to); V.may = { rest: mayRest(S, n), refuse: mayRefuse(S, n) }; if (!S.people.includes(n)) { V.away = true; V.duel = V.ask = null; if (S.phase === 'day') V.phase = 'wait'; return V; } /* the computer has his seat until the morning */ if (S.phase === 'day') V.phase = run ? 'duel' : q ? 'ask' : mine ? 'asks' : S.who[n].out !== null || S.done.includes(n) ? 'wait' : 'day'; return V; }
  for (const k of ['people', 'duels', 'asks', 'done', 'free']) delete V[k]; V.who[0].manner = null; V.who.forEach((w, i) => { if (i) w.manner ??= 'greedy'; }); if (S.phase === 'day') { if (V.duel?.land === CROWN) { V.phase = 'duel'; if (V.duel.a) [V.duel.a, V.duel.b] = [V.duel.b, V.duel.a]; } else V.duel = null; if (V.ask) { delete V.ask.to; V.phase = 'ask'; } } return V;
}

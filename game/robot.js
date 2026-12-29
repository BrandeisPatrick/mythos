// The person of a test: plays his copy of a duel with the head of the computer. Used by crew.test.js, room.test.js and tools/room.mjs.
import { think, reply, buildDeck, Duel } from './rules.js'; export { reply }; import * as C from './crew.js';
// A person at his table: plays his own copy of the duel, with the head of the computer, and sends every move. The moves of the friend come from the book.
let CARDS = []; export const deal = (cards) => { CARDS = cards; };
export function table(D, n) { const me = D.who.indexOf(n), d = new Duel(CARDS, buildDeck(CARDS.filter((c) => c.deck === D.x.decks[0]), D.x.decks[0]), buildDeck(CARDS.filter((c) => c.deck === D.x.decks[1]), D.x.decks[1]), D.x.seed, D.x.decks); C.tune(d, D); d.begin(); return { d, me, r: { d, at: [0, 0] } }; }
// A move of the computer as a move that can be sent: what think does is caught before the duel hears it.
const paid = (l) => (l ? { ...(l.some((x) => x.z !== undefined) ? { tributes: l.flatMap((x) => (x.z !== undefined ? [x.z] : [])) } : {}), ...(l.some((x) => x.id !== undefined) ? { ids: l.flatMap((x) => (x.id !== undefined ? [x.id] : [])) } : {}) } : {}), slim = (o) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined && v !== null));
const AS = { summon: (id, o = {}) => ({ a: 'summon', id, hidden: o.hidden, tributes: o.tributes, to: o.zone }), play: (id, z, at, as, g) => ({ a: 'play', id, z, at, as, ...paid(g) }), start: (z, o = {}) => ({ a: 'power', z, id: o.id, at: o.at, tributes: o.give === undefined ? undefined : [o.give] }), attack: (z, t) => ({ a: 'attack', z, t }), wind: (o) => ({ a: 'wind', ...o }), split: (z) => ({ a: 'split', z }), dock: (id, z) => ({ a: 'dock', id, z }), turnTo: (z) => ({ a: 'turn', z }), set: (id) => ({ a: 'set', id }), call: (as, g) => ({ a: 'call', as, ...paid(g) }), finish: (ids) => ({ a: 'finish', ids }) };
export function caught(d, tricks = 9) {
  if (d.ask) { const q = d.ask; return slim(q.ids ? { a: 'answer', id: q.ids[0] } : { a: 'answer', z: reply(d, q) }); }
  const f = think(d, tricks); if (!f) return { a: 'finish' }; let m = null; for (const k of Object.keys(AS)) d[k] = (...a) => { m ??= AS[k](...a); return []; }; try { f(); } catch { m = null; } for (const k of Object.keys(AS)) delete d[k]; return m ? slim(m) : { a: 'finish' };
}

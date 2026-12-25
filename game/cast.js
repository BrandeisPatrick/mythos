// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const values = Object.fromEntries(read('tools/values.txt').split('\n').map((l) => l.split(' ')).map(([slug, ...n]) => [slug, n.slice(0, 3).map(Number)]));
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug)).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => { const [level, atk, defense] = values[c.slug] ?? [c.level, c.atk, c.defense]; return { ...c, level, atk, defense, extra: ['fusion', 'form', 'recipe'].includes(c.role), old: true }; });
// The decks as they are, with the numbers of tools/values.txt, also before they are packed.
export const soon = all.map((c) => { const [level, atk, defense] = values[c.slug] ?? [c.level, c.atk, c.defense]; return { ...c, level, atk, defense }; });
// Every card of both sides, wherever it lies: also swallowed by a shark, snapped onto a machine, as a tier of a cake, in a knot or a dish, under a mask, up in the air, or on its way back. Servants are nobody's cards.
const deep = (l) => (l ?? []).flatMap(({ of, ...c }) => [c, ...deep(of)]);
export const lying = (d) => [...d.side.flatMap((s) => [...s.deck, ...s.hand, ...s.back, ...s.grave, ...s.extra, s.ground, ...(s.thrown ?? []).map((x) => x.c),
  ...[...s.field, ...(s.sky ?? []).map((x) => x.m)].filter((m) => m && !m.token).flatMap((m) => [m, m.under, ...(m.parts ?? []), ...(m.belly ?? []), ...deep(m.of)])]), d.chain?.card].filter(Boolean);
// None is lost and none doubled: as many as at the start, each of them once.
export const whole = (d, n) => { const l = lying(d).map((c) => c.id); return l.length === n && new Set(l).size === n; };
// One step of the computer (f: what think() returned) as the plain move that a page would send. The duel itself stays as it is.
const SENT = { summon: (id, { hidden, tributes, zone } = {}) => ({ a: 'summon', id, hidden: !!hidden, tributes: tributes ?? [], to: zone }), play: (id, z, at, as) => ({ a: 'play', id, z, at, as }), attack: (z, t) => ({ a: 'attack', z, t: t ?? null }), turnTo: (z) => ({ a: 'turn', z }), set: (id) => ({ a: 'set', id }), fuse: (id, tributes, to) => ({ a: 'fuse', id, tributes, to }),
  start: (z, { id, give, at } = {}) => ({ a: 'power', z, id, at, tributes: give === undefined ? undefined : [give] }), pull: (t) => ({ a: 'pull', t }), dock: (id, z) => ({ a: 'dock', id, z }), fly: (z) => ({ a: 'fly', z }), split: (z) => ({ a: 'split', z }), do: (m) => m };
export function sent(d, f) {
  let m = null; if (!f) return { a: 'finish' }; for (const k of Object.keys(SENT)) d[k] = (...x) => { m = JSON.parse(JSON.stringify(SENT[k](...x))); return []; };
  try { f(); } finally { for (const k of Object.keys(SENT)) delete d[k]; } return m;
}

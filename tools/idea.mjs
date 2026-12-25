// Does a deck show its idea, and which cards die in the hand?   node tools/idea.mjs [n=8] [seed=1] [only=Hero,Kitchen] [list]
// First number: in how many duels its power or way worked in at least two turns up to turn 8. Then the cards that lie in the hand at the end in more than 40% of the duels in which they were drawn (list: of every card).
// Behind the stroke: the same per copy, without those drawn in the last four turns, which had no time to be played.
import fs from 'node:fs'; import os from 'node:os'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { soon as cast } from '../game/cast.js'; import { Duel, buildDeck, think, reply, STYLES } from '../game/rules.js';
const arg = isMainThread ? process.argv.slice(2) : workerData, opt = (k, v) => arg.find((x) => x.startsWith(`${k}=`))?.slice(k.length + 1) ?? v, N = +opt('n', 8), S = +opt('seed', 1), T = opt('try') ? JSON.parse(fs.readFileSync(opt('try'))) : {}; // try: as in tools/balance.mjs
for (const [k, m] of Object.entries(T.mix ?? {})) STYLES[k].mix = m; for (const [k, o] of Object.entries(T.spells ?? {})) for (const [x, n] of Object.entries(o)) if (n) STYLES[k].spells[x] = n; else delete STYLES[k].spells[x];
for (const [k, n] of Object.entries(T.n ?? {})) STYLES[k].n = n; for (const [k, n] of Object.entries(T.sign ?? {})) STYLES[k].sign.n = n;
const soon = cast.map((c) => { const v = T.values?.[c.slug]; return v ? { ...c, level: v[0], atk: v[1], defense: v[2] } : c; });
const names = Object.keys(STYLES).filter((n) => n !== 'Arcade' && soon.filter((c) => c.deck === n).length > 4), decks = Object.fromEntries(names.map((n) => [n, buildDeck(soon.filter((c) => c.deck === n), n)])), only = opt('only', names.join()).split(',');
// What counts as the idea at work. ev: the events of one step, d: the duel after it, p: whose deck.
const mine = (e, p) => e.p === p, end = (ev, d, p, ok) => ev.some((e) => e.e === 'turn' && e.p !== p) && d.on(p) && d.side[p].field.some((m, z) => m && ok(m, z));
const IDEA = {
  Dragon: (ev, d, p) => ev.some((e) => e.e === 'summon' && mine(e, p) && d.cards[e.slug].level >= 7 && !d.cards[e.slug].extra) && ev.filter((e) => e.why === 'tribute' && mine(e, p)).length === 1, Magician: (ev, d, p) => end(ev, d, p, () => d.side[p].count > 0), Myth: (ev, d, p) => end(ev, d, p, (m) => m.pos === 'def'),
  Topology: (ev, d, p) => end(ev, d, p, (m, z) => d.beside(p, z) > 0), Norse: (ev, d, p) => end(ev, d, p, (m) => !m.hidden && d.lift(p, m) > 0), Dino: (ev, d, p) => d.on(p) && ev.some((e) => e.e === 'battle' && mine(e, p)), Racer: (ev, d, p) => ev.some((e) => e.e === 'gear' && mine(e, p) && e.n > e.was), Fish: (ev, d, p) => ev.some((e) => e.tide && mine(e, p)),
  Bird: (ev, d, p) => ev.some((e) => e.e === 'battle' && mine(e, p) && e.over), Hero: (ev, d, p) => ev.some((e) => e.e === 'summon' && mine(e, p) && e.form), Kitchen: (ev, d, p) => ev.some((e) => mine(e, p) && ((e.e === 'summon' && d.cards[e.slug].role === 'recipe') || e.e === 'style')),
}, shows = (n, ev, d, p) => (IDEA[n] ?? ((l) => l.some((e) => e.e === 'style' && mine(e, p) && !e.kind)))(ev, d, p), key = (c) => c.slug ?? c.kind;
function measure(n) {
  const r = { n, duels: 0, twice: 0, first: 0, sum: 0, card: {} };
  for (const m of names) if (m !== n) for (let k = 0; k < 2 * N; k++) {
    const p = k & 1, two = p ? [m, n] : [n, m], d = new Duel(soon, decks[two[0]], decks[two[1]], S * 1e6 + k * 7919 + n.charCodeAt(1) * 131 + m.charCodeAt(0) * 17, two); d.minds = [reply, reply]; const at = new Set(), had = new Map(); let t = d.turn, ev = d.begin();
    for (;;) { t = Math.max(1, t); if (d.turn - (ev.some((e) => e.e === 'turn') ? 1 : 0) <= 8 && shows(n, ev, d, p)) at.add(t); for (const c of d.side[p].hand) if (!had.has(c.id)) had.set(c.id, [key(c), d.turn]); if (d.winner !== null) break; t = d.turn; const f = think(d); ev = f ? f() : d.finish(); }
    r.duels++; r.twice += at.size > 1; r.first += at.size > 0; r.sum += at.size; const left = new Set(d.side[p].hand.map((c) => c.id)), one = {};
    for (const [id, [k, since]] of had) { const o = one[k] ??= [0, 0, 0]; o[1] ||= left.has(id); if (d.turn - since >= 4) { const x = r.card[k] ??= [0, 0, 0, 0]; x[2]++; x[3] += left.has(id); } }
    for (const [k, o] of Object.entries(one)) { const x = r.card[k] ??= [0, 0, 0, 0]; x[0]++; x[1] += o[1]; }
  }
  return r;
}
if (!isMainThread) { parentPort.on('message', (n) => (n ? parentPort.postMessage(measure(n)) : process.exit())); parentPort.postMessage(null); } else {
  const todo = [...only], got = []; await Promise.all(Array.from({ length: Math.min(os.availableParallelism(), todo.length) }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: arg }); w.on('error', no); w.on('message', (r) => { if (r) got.push(r); const n = todo.shift(); w.postMessage(n ?? null); if (!n) ok(); }); })));
  const pc = (a, b) => `${Math.round((100 * a) / b)}%`; for (const r of got.sort((a, b) => a.twice / a.duels - b.twice / b.duels)) console.log(r.n.padEnd(10), `twice ${pc(r.twice, r.duels).padStart(4)}  once ${pc(r.first, r.duels).padStart(4)}  `, Object.entries(r.card).filter(([, [a, b]]) => a > 20 && (arg.includes('list') || b / a > 0.4)).sort((a, b) => b[1][1] / b[1][0] - a[1][1] / a[1][0]).map(([k, [a, b, c, e]]) => `${k} ${pc(b, a)}/${pc(e, c)}`).join(', ')); process.exit();
}

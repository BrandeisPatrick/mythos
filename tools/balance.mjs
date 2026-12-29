// Every deck plays every other with the rival's own thinking on both sides, to see whether the ways of playing are fair. Defaults to two workers. Set workers=1 for a smaller machine.
//   node tools/balance.mjs [n=60] [seed=1] [only=Dragon,Fish] [pairs=Dragon-Fish,Myth-Pixel] [now] [try=file.json]
// skills=file.json counts effects actually resolved in play, including repeat uses.
// ace: in how many duels the great one a deck lives for has come, by its owner's second, third and fourth turn and ever.
// Each pair plays n duels with either side starting. Monsters that wait for their deck (game/cast.js) play already; now: only those that are in the game.
// try: { values: { slug: [level, atk, defence] }, effects: { slug: 'come draw 1' }, mix: { Deck: [..] }, spells: { Deck: { draw: 2 } }, n: { Deck: 300 }, sign: { Deck: 500 } } to look at changes before they are written down.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { all, soon } from '../game/cast.js'; import { Duel, buildDeck, think, reply, STYLES } from '../game/rules.js'; import { EFFECTS } from '../game/effects.js';

const arg = isMainThread ? process.argv.slice(2) : workerData.arg, opt = (k, v) => arg.find((x) => x.startsWith(`${k}=`))?.slice(k.length + 1) ?? v, N = +opt('n', 60), S = +opt('seed', 1), T = opt('try') ? JSON.parse(fs.readFileSync(opt('try'))) : {};
for (const [slug, l] of Object.entries(T.effects ?? {})) { const [when, deed, n, cost, pay] = l.split(' '); EFFECTS[slug] = { when, deed, n: +n || 0, ...(cost ? { cost, pay: +pay || 0 } : {}) }; }
for (const [k, m] of Object.entries(T.mix ?? {})) STYLES[k].mix = m; for (const [k, o] of Object.entries(T.spells ?? {})) for (const [x, n] of Object.entries(o)) if (n) STYLES[k].spells[x] = n; else delete STYLES[k].spells[x];
for (const [k, n] of Object.entries(T.n ?? {})) STYLES[k].n = n; for (const [k, n] of Object.entries(T.sign ?? {})) STYLES[k].sign.n = n;
const cards = (arg.includes('now') ? all : soon).map(({ slug, deck, role, level, atk, defense, extra, needs }) => { const v = T.values?.[slug] ?? [level, atk, defense]; return { slug, deck, role, level: v[0], atk: v[1], defense: v[2], ...(extra ? { extra } : {}), ...(needs ? { needs } : {}) }; });
const names = Object.keys(STYLES).filter((n) => cards.filter((c) => c.deck === n).length > 4 && n !== 'Arcade'), only = opt('only', names.join()).split(','), decks = Object.fromEntries(names.map((n) => [n, buildDeck(cards.filter((c) => c.deck === n), n)]));
const few = opt('pairs')?.split(',').map((x) => x.split('-')), pairs = names.flatMap((a, i) => names.map((b, j) => [a, b, i, j])).filter(([a, b]) => a !== b && (few ? few.some((x) => x.includes(a) && x.includes(b)) : only.includes(a) || only.includes(b)));

// The ace of a deck: the one it lives for, or the greatest of those that wait beside it.
const ACES = { Topology: ['nodurath'], Dragon: ['ashkarion', 'glacendra'], Hero: ['aurorin'], Kitchen: ['clubossus'] }, great = (e) => { const { deck } = cards.find((c) => c.slug === e.slug), k = LIKE_[deck] ?? deck; return STYLES[k].ace === e.slug || ACES[k]?.includes(e.slug); }, LIKE_ = { Pixel: 'Arcade' };
const optSkill = opt('skills');
function play([a, b, i, j]) {
  const r = { effects: {}, a, b, won: 0, turns: [], why: {}, back: 0, fused: [0, 0], ace: [[0, 0, 0, 0], [0, 0, 0, 0]], held: [0, 0] };
  for (let k = 0; k < N; k++) {
    const d = new Duel(cards, decks[a], decks[b], S * 1e6 + k * 7919 + i * 131 + j * 17, [a, b]), low = [0, 0], came = [0, 0]; d.minds = [reply, reply]; let last = d.begin(), steps = 0;
    while (d.winner === null) {
      const p = d.player, f = think(d); last = f ? f() : d.finish(); if (last.some?.((e) => e.fuse || e.form)) r.fused[p]++; for (const e of last) if (e.slug && great(e) && !e.hidden && ['summon', 'rise', 'alight'].includes(e.e) && !came[e.p]) came[e.p] = Math.ceil(d.turn / 2);
      if (optSkill) for (const e of last) if (e.e === "effect") r.effects[e.slug] = (r.effects[e.slug] ?? 0) + 1;
      const gap = d.side[0].life - d.side[1].life; low[0] = Math.max(low[0], -gap); low[1] = Math.max(low[1], gap); if (++steps > 3000) throw new Error(`${a} against ${b} does not end`);
    }
    for (const p of [0, 1]) if (came[p]) { r.ace[p][3]++; for (const t of [2, 3, 4]) if (came[p] <= t) r.ace[p][t - 2]++; r.held[p] += d.winner === p; }
    const y = last.find((e) => e.e === 'win').why; r.won += !d.winner; r.turns.push(d.turn); r.why[y] = (r.why[y] ?? 0) + 1; r.back += low[d.winner] >= 2000;
  }
  return r;
}
if (!isMainThread) { parentPort.on('message', (p) => (p ? parentPort.postMessage(play(p)) : process.exit())); parentPort.postMessage(null); } else {
  const todo = [...pairs], got = []; await Promise.all(Array.from({ length: Math.min(Math.max(1,parseInt(opt('workers',2),10)||2),os.availableParallelism(),todo.length) }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: { arg } }); w.on('error', no); w.on('message', (r) => { if (r) got.push(r); const p = todo.shift(); w.postMessage(p ?? null); if (!p) ok(); }); })));
  const win = {}, len = {}, fused = {}, why = {}, turns = [], ace = {}; let first = 0, back = 0; for (const n of names) { win[n] = {}; len[n] = []; fused[n] = 0; ace[n] = [0, 0, 0, 0, 0]; }
  for (const r of got) { win[r.a][r.b] = (win[r.a][r.b] ?? 0) + r.won; win[r.b][r.a] = (win[r.b][r.a] ?? 0) + N - r.won; for (const n of [r.a, r.b]) len[n].push(...r.turns); fused[r.a] += r.fused[0]; fused[r.b] += r.fused[1]; [r.a, r.b].forEach((n, p) => { r.ace[p].forEach((x, i) => { ace[n][i] += x; }); ace[n][4] += r.held[p]; }); turns.push(...r.turns); first += r.won; back += r.back; for (const [y, n] of Object.entries(r.why)) why[y] = (why[y] ?? 0) + n; }
  const pc = (n, m) => (100 * win[n][m]) / (2 * N), mean = (l) => l.reduce((x, y) => x + y, 0) / l.length, sum = turns.length, rate = Object.fromEntries(names.map((n) => [n, mean(names.filter((m) => win[n][m] !== undefined).map((m) => pc(n, m)))]));
  if (optSkill) {
    const counted = {};
    for (const c of cards) if (EFFECTS[c.slug]?.skill)
      counted[c.slug] = got.reduce((sum, r) => sum + (r.effects[c.slug] ?? 0), 0);
    fs.writeFileSync(optSkill, JSON.stringify(counted, null, 2) + '\n');
  }
  if (few) { for (const [a, b] of few) console.log(`${a} against ${b}: ${pc(a, b).toFixed(1)}%`); process.exit(); }
  console.log('win % of row against column; ace: seen by own turn 2/3/4/ever, and won with it'.padEnd(73), names.map((n) => n.slice(0, 5).padStart(6)).join(''));
  for (const n of names) console.log(`${n.padEnd(9)} ${rate[n].toFixed(1).padStart(5)}%  ${mean(len[n]).toFixed(1).padStart(5)} turns  ${(fused[n] / len[n].length).toFixed(1)} made  ace ${ace[n].slice(0, 4).map((x) => Math.round(100 * x / len[n].length)).join('/').padEnd(11)} (then ${Math.round(100 * ace[n][4] / Math.max(1, ace[n][3]))}%) `, names.map((m) => (win[n][m] === undefined ? '·' : `${Math.round(pc(n, m))}`).padStart(6)).join(''));
  turns.sort((x, y) => x - y); const l = names.filter((n) => rate[n] < 45 || rate[n] > 55), far = names.flatMap((n, i) => names.slice(i + 1).filter((m) => win[n][m] !== undefined && Math.abs(pc(n, m) - 50) > 20).map((m) => (pc(n, m) > 50 ? [n, m, pc(n, m)] : [m, n, pc(m, n)]))).sort((x, y) => y[2] - x[2]);
  console.log(`${cards.length} monsters, ${sum} duels. Whoever starts wins ${((100 * first) / sum).toFixed(1)}%. Middle half ${turns[sum >> 2]} to ${turns[(sum * 3) >> 2]} turns. Won from 2000 or more life behind ${Math.round((100 * back) / sum)}%. Ends: ${Object.entries(why).map(([y, n]) => `${y} ${((100 * n) / sum).toFixed(1)}%`).join(', ')}`);
  console.log(`outside 45 to 55: ${l.map((n) => `${n} ${rate[n].toFixed(0)}`).join(', ') || 'none'}\npairings beyond 70 : 30 (${far.length}): ${far.map(([a, b, x]) => `${a} over ${b} ${Math.round(x)}`).join(', ')}`); process.exit();
}

// Every deck plays every other with the rival's own thinking on both sides, to see whether the ways of playing are fair.
//   node tools/balance.mjs [n=60] [plan] [seed=1] [only=Dragon,Fish] [rules=file.js] [lend=Dino,Tech]
// Without plan: the decks that have at least three finished monsters. plan: all sixteen, also counting the monsters that
// are only written down in blender/BRIEFS.md yet. Each pair plays n duels with either side starting.
// lend: a deck without monsters of its own borrows those of these decks in turn, a different one in each duel.
import fs from 'node:fs';
import path from 'node:path';
import { guests } from '../game/cast.js';

const root = path.resolve(import.meta.dirname, '..'), arg = process.argv.slice(2), opt = (k, v) => arg.find((x) => x.startsWith(`${k}=`))?.slice(k.length + 1) ?? v;
const N = +opt('n', 60), plan = arg.includes('plan'), S = +opt('seed', 1);
const { Duel, buildDeck, think, reply, STYLES } = await import(path.resolve(root, opt('rules', 'game/rules.js')));
const pick = ({ slug, deck, role, level, atk, defense, extra, needs }) => ({ slug, deck, role, level, atk, defense, ...(extra ? { extra } : {}), ...(needs ? { needs } : {}) });
const cards = JSON.parse(fs.readFileSync(`${root}/assets/monsters/index.json`)).filter((c) => c.web || plan).map(pick);
const there = new Set(cards.map((c) => c.deck)); cards.push(...guests.filter((g) => !there.has(g.deck)).map(pick)); // invented ones, until a deck has its own
if (plan) {
  let deck = '';
  for (const l of fs.readFileSync(`${root}/blender/BRIEFS.md`, 'utf8').split('\n')) {
    const h = l.match(/^###? (\w+)/); if (h) deck = h[1];
    const m = l.match(/^- \*\*(\w+)\*\*.*level (\d), (\d+) \/ (\d+)/);
    if (m && !cards.some((c) => c.slug === m[1])) cards.push({ slug: m[1], deck, level: +m[2], atk: +m[3], defense: +m[4] });
  }
}
if (opt('fuse', '')) for (const n of new Set(cards.map((c) => c.deck))) if (cards.filter((c) => c.deck === n).length > 2) cards.push({ slug: `both${n}`, deck: n, level: +opt('sum', 7), atk: +opt('fuse'), defense: 2500, extra: true }); // a stand-in for each deck's fused monster
const lend = opt('lend', '').split(',').filter(Boolean), own = Object.groupBy(cards, (c) => c.deck), of = (n, k = 0) => ((own[n]?.length ?? 0) >= 3 ? own[n] : own[lend[k % lend.length]] ?? []), names = Object.keys(STYLES).filter((n) => of(n).length >= 3), only = opt('only', names.join()).split(',');
const win = Object.fromEntries(names.map((n) => [n, Object.fromEntries(names.map((m) => [m, 0]))])), len = Object.fromEntries(names.map((n) => [n, []])), why = {}, turns = [];
const fused = {}; let first = 0, all = 0, back = 0;
for (const [i, a] of names.entries()) for (const [j, b] of names.entries()) {
  if (a === b || (!only.includes(a) && !only.includes(b))) continue;
  for (let k = 0; k < N; k++) {
    const d = new Duel(cards, buildDeck(of(a, k), a), buildDeck(of(b, k + 1), b), S * 1e6 + k * 7919 + i * 131 + j * 17, [a, b]), low = [0, 0]; if (reply) d.minds = [reply, reply];
    let last = d.begin(), steps = 0;
    while (d.winner === null) {
      const f = think(d); last = f ? f() : d.finish(); if (last.some?.((e) => e.fuse)) fused[d.player ? b : a] = (fused[d.player ? b : a] ?? 0) + 1;
      const gap = d.side[0].life - d.side[1].life; low[0] = Math.max(low[0], -gap); low[1] = Math.max(low[1], gap);
      if (++steps > 3000) throw new Error(`${a} against ${b} does not end`);
    }
    const w = d.winner ? b : a, l = d.winner ? a : b, y = last.find((e) => e.e === 'win').why;
    win[w][l]++; first += !d.winner; all++; why[y] = (why[y] ?? 0) + 1; back += low[d.winner] >= 2000; turns.push(d.turn); for (const n of [a, b]) len[n].push(d.turn);
  }
}
const pc = (n, m) => (100 * win[n][m]) / (2 * N), mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
console.log('win % of row against column'.padEnd(30), names.map((n) => n.slice(0, 5).padStart(6)).join(''));
for (const n of names) {
  const other = names.filter((m) => m !== n && (only.includes(n) || only.includes(m)));
  console.log(`${n.padEnd(9)} ${mean(other.map((m) => pc(n, m))).toFixed(1).padStart(5)}%  ${mean(len[n]).toFixed(1).padStart(5)} turns   `, names.map((m) => (m === n || !other.includes(m) ? '·' : Math.round(pc(n, m))).toString().padStart(6)).join(''));
}
turns.sort((x, y) => x - y);
console.log(`${cards.length} monsters, ${all} duels, whoever starts wins ${((100 * first) / all).toFixed(1)}%, middle half of the duels ${turns[all >> 2]}-${turns[(all * 3) >> 2]} turns, won from 2000 or more life behind ${Math.round((100 * back) / all)}%, ends by`, why);
if (Object.keys(fused).length) console.log('fusions per duel:', names.map((n) => `${n} ${((fused[n] ?? 0) / len[n].length).toFixed(2)}`).join(', '));

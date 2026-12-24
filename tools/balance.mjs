// Every deck plays every other with the rival's own thinking on both sides, to see whether the ten styles are fair.
//   node tools/balance.mjs [n=60] [plan]     plan: also count monsters that are only written down in blender/BRIEFS.md yet
import fs from 'node:fs';
import path from 'node:path';
import { Duel, buildDeck, think, STYLES } from '../game/rules.js';

const root = path.resolve(import.meta.dirname, '..'), arg = process.argv.slice(2), N = +(arg.find((x) => x.startsWith('n='))?.slice(2) ?? 60);
let cards = [], skip = fs.existsSync(`${root}/assets/monsters/index.json`) ? JSON.parse(fs.readFileSync(`${root}/assets/monsters/index.json`)) : [];
cards = skip.map(({ slug, deck, level, atk, defense }) => ({ slug, deck, level, atk, defense }));
if (arg.includes('plan')) {
  let deck = '';
  for (const l of fs.readFileSync(`${root}/blender/BRIEFS.md`, 'utf8').split('\n')) {
    if (l.startsWith('## ')) deck = l.slice(3).split(' ')[0];
    const m = l.match(/^- \*\*(\w+)\*\*.*level (\d), (\d+) \/ (\d+)/);
    if (m && !cards.some((c) => c.slug === m[1])) cards.push({ slug: m[1], deck, level: +m[2], atk: +m[3], defense: +m[4] });
  }
}
if (arg.includes('plan')) for (const n of Object.keys(STYLES)) if (cards.filter((c) => c.deck === n).length < 3) { // no monsters planned yet: use typical ones
  cards = cards.filter((c) => c.deck !== n);
  for (const [level, atk, defense] of [[4, 1700, 1300], [3, 1500, 1700], [5, 2100, 2200], [6, 2400, 1800], [7, 2700, 2400], [8, 2950, 2250]]) cards.push({ slug: `${n}${level}`, deck: n, level, atk, defense });
}
const names = Object.keys(STYLES).filter((n) => cards.some((c) => c.deck === n)), of = (n) => cards.filter((c) => c.deck === n);
const win = Object.fromEntries(names.map((n) => [n, {}])), len = {};
let first = 0, all = 0, why = {};
for (const a of names) for (const b of names) {
  if (a === b) continue;
  for (let i = 0; i < N; i++) {
    const d = new Duel(cards, buildDeck(of(a), a), buildDeck(of(b), b), i * 7919 + all + 1, [a, b]);
    let last = d.begin(), steps = 0;
    while (d.winner === null) { const f = think(d); last = f ? f() : d.finish(); if (++steps > 3000) throw new Error(`${a} against ${b} does not end`); }
    const w = d.winner ? b : a, l = d.winner ? a : b; win[w][l] = (win[w][l] ?? 0) + 1;
    first += !d.winner; all++; for (const n of [a, b]) (len[n] ??= []).push(d.turn);
    const y = last.find((e) => e.e === 'win').why; why[y] = (why[y] ?? 0) + 1;
  }
}
const pc = (n, m) => Math.round((100 * (win[n][m] ?? 0)) / (2 * N));
console.log('win % of row against column'.padEnd(30), names.map((n) => n.slice(0, 5).padStart(6)).join(''));
for (const n of names) {
  const tot = names.filter((m) => m !== n).map((m) => pc(n, m)), avg = tot.reduce((x, y) => x + y, 0) / tot.length;
  console.log(`${n.padEnd(9)} ${String(Math.round(avg)).padStart(3)}%  ${(len[n].reduce((x, y) => x + y) / len[n].length).toFixed(1).padStart(5)} turns   `, names.map((m) => (m === n ? '·' : pc(n, m)).toString().padStart(6)).join(''));
}
console.log(`${cards.length} monsters, ${all} duels, whoever starts wins ${Math.round((100 * first) / all)}%, ends by`, why);

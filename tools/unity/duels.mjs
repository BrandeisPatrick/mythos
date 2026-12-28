// The duels every engine must play alike: each deck against others, both sides led by the computer, from fixed seeds.
//   node tools/unity/duels.mjs <out.txt> [n=1]     Node's own answer. n duels for each of the 253 pairs of decks. tools/unity.mjs writes the same as rules/duels.txt
//   dotnet run -c Release --project tools/unity/jint -- duels . <out.txt> [n]     the same in plain C#; then cmp the two files: they must be equal, byte for byte
// One line a duel: { a, b, seed, turns, won, life, steps, marks }. marks: after every step a number of the whole state and of what the page is told, so that the first difference is found at once.
import { Duel, buildDeck, think, reply, knit, STYLES } from '../../game/rules.js';
const mark = (t) => { let h = 2166136261; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
// Everything a duel remembers, not only what lies on the table.
const whole = (d) => JSON.stringify(d, (k, v) => (k === 'cards' || typeof v === 'function' ? undefined : v));
export function play(json, n = 1, line = () => {}, now = () => 0) { // json: the list of monsters as text; now: a clock, only for the slowest step
  const cards = JSON.parse(json).map(knit), names = Object.keys(STYLES).filter((x) => cards.filter((c) => c.deck === x).length > 4), decks = Object.fromEntries(names.map((x) => [x, buildDeck(cards.filter((c) => c.deck === x), x)])); let duels = 0, steps = 0, slowest = 0;
  names.forEach((a, i) => names.slice(i + 1).forEach((b, j) => { for (let k = 0; k < n; k++) {
    const seed = 1e6 + i * 1009 + j * 31 + k * 7919, first = (i + j + k) % 2, two = first ? [b, a] : [a, b], d = new Duel(cards, decks[two[0]], decks[two[1]], seed, two), marks = []; d.minds = [reply, reply];
    let ev = d.begin(); marks.push(mark(whole(d) + JSON.stringify(ev))); while (d.winner === null) { const t = now(), f = think(d); ev = f ? f() : d.finish(); slowest = Math.max(slowest, now() - t); marks.push(mark(whole(d) + JSON.stringify(ev))); if (marks.length > 3000) throw new Error('does not end'); }
    line(JSON.stringify({ a: two[0], b: two[1], seed, turns: d.turn, won: d.winner, life: d.side.map((s) => s.life), steps: marks.length, marks: marks.join(' ') })); duels++; steps += marks.length;
  } })); return `${names.length} decks, ${duels} duels, ${steps} steps, the slowest ${slowest.toFixed(0)} ms`;
}
if (globalThis.process?.versions?.node && process.argv[1]?.endsWith('duels.mjs')) { const fs = await import('node:' + 'fs'), out = []; console.log(play(fs.readFileSync(new URL('../../assets/monsters/index.json', import.meta.url), 'utf8'), Number(process.argv[3] ?? 1), (l) => out.push(l), () => performance.now())); fs.writeFileSync(process.argv[2], out.join('\n') + '\n'); }

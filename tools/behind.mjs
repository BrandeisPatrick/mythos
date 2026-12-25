// Does the computer still play when it is behind?   node tools/behind.mjs [n=6] [seed=1] [only=Undead,Starship] [old=folder]
// Behind: 2000 life or more less than the rival when the turn begins. passive: turns in which it then only set cards, turned monsters or did nothing; could: those of them in which an attack was allowed. hand: cards kept at their end. back: duels won after having been behind. fuse: duels with a fusion, form or sandwich.
// old: a folder with another copy of the game (its game/rules.js); then each deck thinks the new way against the old way, and the win rate says which is better.
import os from 'node:os'; import path from 'node:path'; import { pathToFileURL } from 'node:url'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { soon } from '../game/cast.js'; import * as NEW from '../game/rules.js';
const arg = isMainThread ? process.argv.slice(2) : workerData, opt = (k, v) => arg.find((x) => x.startsWith(`${k}=`))?.slice(k.length + 1) ?? v, N = +opt('n', 6), S = +opt('seed', 1), { Duel, buildDeck, STYLES } = NEW;
const OLD = opt('old') ? await import(pathToFileURL(path.resolve(opt('old'), 'game/rules.js'))) : NEW, names = Object.keys(STYLES).filter((n) => n !== 'Arcade' && soon.filter((c) => c.deck === n).length > 4), decks = Object.fromEntries(names.map((n) => [n, buildDeck(soon.filter((c) => c.deck === n), n)])), only = opt('only', names.join()).split(',');
function measure(n) {
  const r = { n, duels: 0, won: 0, turns: 0, passive: 0, could: 0, hand: 0, low: 0, back: 0, fuse: 0 };
  for (const m of names) if (m !== n) for (let k = 0; k < 2 * N; k++) {
    const p = k & 1, two = p ? [m, n] : [n, m], d = new Duel(soon, decks[two[0]], decks[two[1]], S * 1e6 + k * 7919 + n.charCodeAt(1) * 131 + m.charCodeAt(0) * 17, two), mind = [0, 1].map((x) => (x === p ? NEW : OLD)); d.minds = mind.map((x) => x.reply);
    let low = false, fuse = false, ev = d.begin(), at = null;
    const look = () => { if (d.winner === null && d.player === p && !at) { const by = d.foe.life - d.me.life; at = { behind: by >= 2000, did: false, can: false }; low ||= by >= 2000; } };
    look(); while (d.winner === null) {
      const who = d.player, f = mind[who].think(d); if (who === p && at) at.can ||= [0, 1, 2, 3, 4].some((z) => d.canAttack(z)); const hand = d.me.hand.length; ev = f ? f() : d.finish();
      if (ev.some((e) => e.p === p && (e.form || e.e === 'fuse' || (e.e === 'summon' && d.cards[e.slug]?.extra)))) fuse = true;
      if (who === p && at) { if (ev.some((e) => e.p === p && (e.e === 'battle' || e.e === 'attack' || e.e === 'spell' || e.e === 'play' || e.e === 'power' || (e.e === 'summon' && !e.hidden)))) at.did = true;
        if (d.player !== p || d.winner !== null) { if (at.behind) { r.turns++; r.hand += Math.min(hand, 6); if (!at.did) { r.passive++; r.could += at.can; } } at = null; } }
      look();
    }
    r.duels++; r.won += d.winner === p; if (low) { r.low++; r.back += d.winner === p; } r.fuse += fuse;
  }
  return r;
}
if (!isMainThread) { parentPort.on('message', (n) => (n ? parentPort.postMessage(measure(n)) : process.exit())); parentPort.postMessage(null); } else {
  const todo = [...only], got = []; await Promise.all(Array.from({ length: Math.min(os.availableParallelism(), todo.length) }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: arg }); w.on('error', no); w.on('message', (r) => { if (r) got.push(r); const n = todo.shift(); w.postMessage(n ?? null); if (!n) ok(); }); })));
  const sum = { n: 'All' }; for (const r of got) for (const [k, v] of Object.entries(r)) if (k !== 'n') sum[k] = (sum[k] ?? 0) + v; const pc = (a, b) => `${((100 * a) / (b || 1)).toFixed(0)}%`.padStart(4);
  for (const r of [...got.sort((a, b) => b.passive / b.turns - a.passive / a.turns), sum]) console.log(r.n.padEnd(10), `won ${((100 * r.won) / r.duels).toFixed(1)}%  passive ${pc(r.passive, r.turns)}  could ${pc(r.could, r.turns)}  hand ${(r.hand / (r.turns || 1)).toFixed(1)}  back ${pc(r.back, r.low)}  fuse ${pc(r.fuse, r.duels)}`); process.exit();
}

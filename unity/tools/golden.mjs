// Plays duels in the browser game's rules and writes down a short sum after every step. The C# tests play the same duels and must reach the same sums (unity/notes/PORTING.md).
//   node unity/tools/golden.mjs                               writes Rules.Tests/Golden/ai.json and moves.json
//   node unity/tools/golden.mjs --check                       writes nothing; exit code 1 if the browser game now gives other sums
//   node unity/tools/golden.mjs show ai <a> <b> <step>        the full text behind one sum: step 0 is the start, step n what the n-th move left behind
//   node unity/tools/golden.mjs show moves <index> <step>     the same for duel <index> of moves.json, counted from 0
// jobs=2: so many threads, 3 at most. The files do not depend on it.
import fs from 'node:fs'; import os from 'node:os'; import { fileURLToPath } from 'node:url'; import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import { all, sent } from '../../game/cast.js';
import { Duel, RULES, SPELLS, STYLES, buildDeck, random, reply, think } from '../../game/rules.js';
import { EFFECTS } from '../../game/effects.js';

const DIR = fileURLToPath(new URL('../Mythos/Assets/Mythos/Rules.Tests/Golden/', import.meta.url));

// ---- the canonical text of PORTING.md
const text = (v, skip) => (v === null || v === undefined ? 'null' : Array.isArray(v) ? `[${v.map((x) => text(x, skip)).join()}]` : typeof v === 'object' ? `{${Object.keys(v).sort().filter((k) => !skip(v[k], k)).map((k) => `"${k}":${text(v[k], skip)}`).join()}}` : JSON.stringify(v));
const none = (v) => v === undefined || v === null || v === false, CARD = ['extra', 'id', 'kind', 'slug', 'up'], face = (c) => (c !== null && typeof c === 'object' ? Object.fromEntries(CARD.map((k) => [k, c[k]])) : c);
const bare = (v, k) => k === 'type' || none(v) || v === 0 || v === '' || (Array.isArray(v) && !v.length);
export const eventsText = (l) => text(l.map((e) => ('card' in e ? { ...e, card: face(e.card) } : e)), none);
export const stateText = ({ ask, ids, phase, player, rolls, side, studied, turn, winner }) => `{${[
  ask ? `"ask":${text(ask, none)}` : '', ids ? `"ids":${ids}` : '', `"phase":${JSON.stringify(phase)}`, `"player":${player}`, rolls ? `"rolls":${rolls}` : '', `"side":${text(side, bare)}`, studied ? '"studied":true' : '', turn ? `"turn":${turn}` : '', winner === null ? '' : `"winner":${winner}`].filter(Boolean).join()}}`;
export function fnv(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193); return (h >>> 0).toString(16).padStart(8, '0'); }
const full = (ev, d) => `${eventsText(ev)}|${stateText(d)}`, sum = (ev, d) => fnv(full(ev, d));

// ---- the duels
const NAMES = Object.keys(STYLES).filter((n) => all.some((c) => c.deck === n)), PILES = Object.fromEntries(NAMES.map((n) => [n, buildDeck(all.filter((c) => c.deck === n), n)]));
const table = (a, b, seed, minds, choice) => { const d = new Duel(all, PILES[a], PILES[b], seed, [a, b]); d.minds = minds; if (choice) d.choice = true; return d; };
const AI = NAMES.flatMap((a, i) => NAMES.flatMap((b, j) => (a === b ? [] : [{ a, b, seed: 1000 + 100 * i + j }])));
const MOVES = Array.from({ length: 20 }, (_, k) => NAMES.map((a, i) => ({ a, b: NAMES[(i + k) % NAMES.length], seed: 5000 + 100 * k + i, choice: (i + k + (k > 9)) % 2 === 1, temper: k % 10 }))).flat(); // k 0: a deck against itself
const LONG = 120;

function computers({ a, b, seed }, tell) {
  const d = table(a, b, seed, [reply, reply]), steps = []; let ev = d.begin(); steps.push(sum(ev, d)); tell?.(ev, d, 0);
  while (d.winner === null) { const f = think(d); ev = f ? f() : d.finish(); steps.push(sum(ev, d)); tell?.(ev, d, steps.length - 1); }
  return { a, b, seed, steps, winner: d.winner, turns: d.turn, rolls: d.rolls };
}

// One move after the other, chosen by the generator below. try_ gives the events, or the words with which the rules refuse; then nothing may have changed.
function try_(d, m) {
  const had = stateText(d) + d.check(); try { return d.do(m); } catch (e) {
    if (stateText(d) + d.check() !== had) throw new Error(`A refused move has changed the duel: ${JSON.stringify(m)}, ${e.message}`);
    return e.constructor === Error ? { x: e.message } : { broken: `${e.message} at ${JSON.stringify(m)}` }; // broken: not refused in words, the rules stumbled over it
  }
}
function persons({ a, b, seed, choice, temper }, tell) {
  const d = table(a, b, seed, ['ask', 'ask'], choice), g = generator(d, random(seed * 31 + 7), temper), moves = [], steps = []; let ev = d.begin(), after = 0; steps.push(sum(ev, d)); tell?.(ev, d, 0);
  while (moves.length < LONG && after < 1) {
    const ask = d.ask, m = g(), r = try_(d, m); if (r.broken) { tell?.(r, d, null, m, ask); continue; } if (d.winner !== null && r.x) after++;
    moves.push(m); steps.push(r.x ? r : sum(r, d)); tell?.(r, d, moves.length, m, ask); if (d.winner !== null && !r.x && seed % 3) break; // after every third duel one more move is refused
  }
  return { a, b, seed, choice, moves, steps, winner: d.winner, turns: d.turn, rolls: d.rolls };
}

// ---- the generator: now what the computer would do, now anything that is allowed, now something wrong
const CALM = [0.85, 0.75, 0.6, 0.5, 0.35, 0.8, 0.7, 0.55, 0.4, 0.2]; // how often it does as the computer would, by the temper of the duel
const tidy = (m) => Object.fromEntries(Object.entries(m).filter(([, v]) => !none(v) && !(Array.isArray(v) && !v.length))); // in C# absent, null and an empty list are the same in a move
function generator(d, rnd, temper) {
  const Z = [0, 1, 2, 3, 4], one = (l) => l[Math.floor(rnd() * l.length)], chance = (p) => rnd() < p, some = (l, n) => { const x = [...l], out = []; while (out.length < n && x.length) out.push(...x.splice(Math.floor(rnd() * x.length), 1)); return out; };
  // Who pays: as the duel would choose, or with some of them traded for others.
  const payers = (x) => {
    if (chance(0.4)) return {}; let of = x.of; const others = [...Z.map((z) => ({ z })), ...d.me.hand.map((c) => ({ id: c.id })), ...d.side.flatMap((s) => s.grave).map((c) => ({ id: c.id }))].filter((y) => !of.some((o) => o.z === y.z && o.id === y.id));
    for (const y of some(others, 8)) if (chance(0.6)) of = d.trade(x.card, of, y) ?? of; return { tributes: of.filter((y) => y.z !== undefined).map((y) => y.z), ids: of.filter((y) => y.z === undefined).map((y) => y.id) };
  };
  const at = (x) => { const l = d.marks(x); return l ? (chance(0.15) ? [{}] : l.map((y) => ({ at: y }))) : [{}]; };
  // Every kind of move that is allowed now: a function that makes one of them.
  const KIND = {
    summon: () => { const c = one(d.me.hand.filter((x) => d.canSummon(x))); if (!c) return null; const sets = [[], ...Z.map((z) => [z]), ...Z.flatMap((x) => Z.filter((y) => y !== x).map((y) => [x, y]))].filter((l) => l.every((z) => d.me.field[z]) && d.pays(c, l)), tributes = one(sets); if (!tributes) return null; return { a: 'summon', id: c.id, hidden: !d.openly(c) || chance(0.4), tributes, to: chance(0.5) ? one(Z.filter((z) => tributes.includes(z) || d.vacant(d.player, z))) : undefined }; },
    play: () => {
      const c = one([...d.me.hand, ...d.me.back.filter((b) => b && !b.up)].filter((x) => x.type === 'spell' && d.canPlay(x))); if (!c) return null; const m = { a: 'play', id: c.id }, l = d.aims(c); if (l) return { ...m, z: one(l), ...one(at(c)) };
      if (d.brings(c.kind)) { const x = one(d.calls().filter((y) => y.ok)), form = d.info(x.card).role === 'form'; return { ...m, as: x.card.id, z: form && chance(0.6) ? one(Z.filter((z) => d.canMake(x.card, c.kind, z))) : undefined, ...(form ? {} : payers(x)) }; } return { ...m, ...one(at(c)) };
    },
    set: () => { const c = one(d.me.hand.filter((x) => d.canSet(x))); return c && { a: 'set', id: c.id }; },
    power: () => { const z = one(Z.filter((q) => d.canStart(q))); if (z === undefined) return null; const m = d.me.field[z], f = EFFECTS[m.slug]; return { a: 'power', z, ...one(at(m)), ...(f.cost === 'give' ? { tributes: [one(d.gives(z))] } : {}), ...(f.cost === 'card' && chance(0.6) ? { id: one(d.me.hand).id } : {}) }; },
    attack: () => { const z = one(Z.filter((q) => d.canAttack(q))); return z === undefined ? null : { a: 'attack', z, t: d.direct(z) ? undefined : one(Z.filter((q) => d.foe.field[q])) }; },
    turn: () => { const z = one(Z.filter((q) => d.canTurn(q))); return z === undefined ? null : { a: 'turn', z }; },
    wind: () => { const x = one([...Z.map((z) => ({ z })), ...d.me.hand.map((c) => ({ id: c.id }))].filter((y) => d.winds(y) !== null)); return x && { a: 'wind', ...x }; },
    dock: () => { const c = one(d.me.hand.filter((x) => d.canDock(x))); return c && { a: 'dock', id: c.id, z: one(d.docks()) }; },
    split: () => { const z = one(Z.filter((q) => d.canSplit(q))); return z === undefined ? null : { a: 'split', z }; },
    call: () => { const x = one(d.hails()); return x && { a: 'call', as: x.card.id, ...payers(x) }; },
    finish: () => ({ a: 'finish', ids: chance(0.7) ? some(d.me.hand, Math.max(0, d.me.hand.length - RULES.most)).map((c) => c.id) : undefined }),
  };
  const ORDER = ['split', 'dock', 'wind', 'call', 'power', 'play', 'summon', 'attack', 'set', 'turn', 'finish'], free = () => { for (const k of ORDER) if (chance(k === 'finish' ? 1 : k === 'turn' || k === 'set' ? 0.25 : k === 'split' ? 0.3 : 0.5)) { const m = KIND[k](); if (m) return m; } return { a: 'finish' }; };
  // An answer: as the computer would, or any card that fits, or none.
  const answer = () => {
    const q = d.ask, s = d.side[q.p]; if (q.ids) return { a: 'answer', id: one(q.ids) }; const r = rnd(), z = r < 0.4 ? reply(d, q) : r < 0.8 ? one(q.may) : null;
    return { a: 'answer', z, id: z !== null && s.back[z].kind === 'deny' && chance(0.6) ? one(s.hand).id : undefined };
  };
  // Something that is most likely refused: a move with one thing in it that is wrong, or one that is wrong altogether.
  const cards = () => [...d.side.flatMap((s) => [...s.hand, ...s.deck.slice(0, 3), ...s.extra, ...s.grave, ...s.back.filter(Boolean)]).map((c) => c.id), 0, 999], zone = () => one([-1, 0, 1, 2, 3, 4, 5]);
  const PART = { summon: ['id', 'tributes', 'tributes', 'to', 'to', 'hidden'], play: ['z', 'at', 'as', 'tributes', 'ids'], attack: ['t', 't', 't', 'z'], power: ['at', 'tributes', 'tributes', 'id'], dock: ['z', 'id'], call: ['tributes', 'ids', 'as'], finish: ['ids'], answer: ['id', 'z', 'id'], wind: ['z', 'id'], split: ['z'], turn: ['z'], set: ['id'] }; // what a move may have wrong in it
  const NEW = { id: () => one(cards()), as: () => one(cards()), ids: () => some(cards(), one([1, 2, 3])), tributes: () => some([0, 1, 2, 3, 4], one([1, 1, 2, 3])), at: () => Math.floor(rnd() * 11) - 1, to: zone, t: zone, z: zone };
  const wrong = () => {
    if (d.me.barred && !d.ask && chance(0.5)) { const m = KIND.summon(); if (m) return { ...m, hidden: false }; } // who is barred can only set
    if (chance(0.6)) { const l = Object.keys(KIND).filter((k) => k !== 'finish' && KIND[k]()), m = d.ask ? answer() : KIND[l.length && chance(0.9) ? one(l) : 'finish'](), part = one(d.ask?.ids ? ['id'] : PART[m.a]); m[part] = part === 'hidden' ? !m.hidden : chance(0.35) ? undefined : NEW[part](); return m; }
    const kind = one(Object.keys(KIND)), m = { ...(d.ask && chance(0.7) ? answer() : KIND[kind]() ?? { a: kind, id: one([...d.me.hand, ...d.me.back.filter(Boolean)])?.id, z: zone() }) }, r = rnd();
    if (r < 0.1) return { ...m, p: one([0, 1]) }; if (r < 0.14) return { a: one(['dance', 'finish']), ids: some(cards(), 2) };
    if (r < 0.2) return { a: 'answer', z: zone() }; if (r < 0.4) return { ...m, z: zone() }; if (r < 0.55) return { ...m, id: one(cards()) }; if (r < 0.62) return { ...m, at: one([-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]) };
    if (r < 0.74) return { ...m, tributes: some([-1, 0, 1, 2, 3, 4, 5, 5], one([0, 1, 1, 2, 3])) }; if (r < 0.8) return { ...m, to: zone() }; if (r < 0.86) return { ...m, t: zone() }; if (r < 0.92) return { ...m, ids: some(cards(), one([1, 2, 3])) }; if (r < 0.96) return { ...m, as: one(cards()) };
    return { a: kind, id: one(cards()), z: zone(), as: one(cards()), t: zone() };
  };
  const near = () => { const m = sent(d, think(d)); if (m.a === 'finish') return KIND.finish(); if (m.a === 'summon' && chance(0.3)) m.to = one(Z.filter((z) => m.tributes.includes(z) || d.vacant(d.player, z))); return m; };
  return () => { const m = tidy(d.winner !== null ? free() : chance(0.13) ? wrong() : d.ask ? answer() : chance(CALM[temper]) ? near() : free()); if (chance(0.1)) m.p ??= d.ask ? d.ask.p : d.player; return m; };
}

// ---- what has occurred: counted for the report
function counter() {
  const n = {}, add = (k) => { n[k] = (n[k] ?? 0) + 1; }, own = (x, k) => { for (const [q, v] of Object.entries(x)) if (!bare(v, q)) add(`field ${k}.${q}`); };
  const tell = (r, d, step, m, ask) => {
    if (r.broken) { add(`broken ${r.broken.split(' at {')[0]}`); return; }
    if (m) add(`${r.x ? 'refused' : 'move'} ${m.a}`); if (r.x) { add(`words ${r.x.replace(/\d+/, 'n')}`); return; }
    if (ask) { const c = m.z === undefined ? null : r.find((e) => e.e === 'snare'); add(`answer ${ask.when}: ${ask.ids ? 'chosen' : c ? c.kind : 'nothing'}`); }
    if (m) { for (const k of ['p', 'at', 'as', 'to', 'tributes', 'ids', 'hidden']) if (m[k] !== undefined) add(`with ${m.a}.${k}`); if (m.a === 'answer' && m.id !== undefined && !ask.ids) add('with answer.id (deny)'); }
    for (const e of r) { add(`event ${e.e}`); for (const [k, v] of Object.entries(e)) if (k !== 'e' && !none(v)) add(`field ev.${e.e}.${k}`); if (e.e === 'effect') add(`effect ${e.slug}${e.main ? ' (power)' : ''}`); if (e.e === 'spell' && e.kind === 'sign') add(`sign ${d.side[e.p].style}`); if (e.why) add(`why ${e.e} ${e.why}`); }
    for (const s of d.side) { own(s, 'side'); for (const c of s.field) if (c) own(c, 'on the table'); for (const x of s.sky ?? []) { own(x, 'sky'); own(x.m, 'in the sky'); } }
  };
  return { n, tell };
}
function report(moves, ai) {
  const of = (n, k) => Object.entries(n).filter(([x]) => x.startsWith(`${k} `)).map(([x, v]) => [x.slice(k.length + 1), v]).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)), row = (name, l) => console.log(`${name}: ${l.map(([k, v]) => `${k} ${v}`).join(', ') || 'none'}`);
  for (const [k, name] of [['move', 'moves done'], ['refused', 'moves refused'], ['with', 'with'], ['answer', 'answers'], ['event', 'events'], ['why', 'why'], ['effect', 'effects'], ['sign', 'signatures'], ['words', 'refused with'], ['broken', 'broken (left out)']]) row(name, of(moves, k));
  // What never occurred at all: by the names of the events and the words of refusal in the rules themselves, and by the monsters that are in the game.
  const source = ['rules', 'effects'].map((f) => fs.readFileSync(new URL(`../../game/${f}.js`, import.meta.url), 'utf8')).join('\n'), names = [...new Set([...source.matchAll(/\be: '([a-z]+)'/g)].map((x) => x[1]))], words = [...new Set(source.split('\n').filter((l) => l.includes('need(')).flatMap((l) => [...l.matchAll(/'([A-Z][^']+\.)'/g)].map((x) => x[1])))];
  row('never: events', names.filter((k) => !moves[`event ${k}`]).map((k) => [k, ai[`event ${k}`] ?? 0])); row('never: refused with', words.filter((k) => !moves[`words ${k}`]).map((k) => [k, 0]));
  console.log(`effects that give no event of their own: ${all.filter((c) => EFFECTS[c.slug] && !moves[`effect ${c.slug}`] && !moves[`effect ${c.slug} (power)`]).map((c) => `${c.slug} (${EFFECTS[c.slug].when} ${EFFECTS[c.slug].deed})`).join(', ') || 'none'}`);
  console.log(`only in ai.json: ${Object.keys(ai).filter((k) => /^(event|field|effect|sign|why) /.test(k) && !moves[k]).sort().join(', ') || 'nothing'}`);
}

// ---- the work, split over a few threads
const JOBS = { ai: [AI, computers], moves: [MOVES, persons] }, TODO = Object.entries(JOBS).flatMap(([file, [l]]) => l.map((_, i) => [file, i]));
const task = ([file, i]) => { const { n, tell } = counter(), [l, f] = JOBS[file]; return { file, i, line: JSON.stringify(f(l[i], tell)), n }; };
export async function playAll(threads) {
  const out = { ai: [], moves: [] }, n = { ai: {}, moves: {} }, keep = (r) => { out[r.file][r.i] = r.line; for (const [k, v] of Object.entries(r.n)) n[r.file][k] = (n[r.file][k] ?? 0) + v; };
  const todo = []; for (let i = 0; i < TODO.length; i += 16) todo.push(TODO.slice(i, i + 16));
  await Promise.all(Array.from({ length: threads }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url)), next = () => { const l = todo.shift(); w.postMessage(l ?? null); if (!l) ok(); }; w.on('error', no); w.on('message', (l) => { l.forEach(keep); next(); }); next(); })));
  return { files: Object.fromEntries(Object.entries(out).map(([k, l]) => [k, `[\n${l.join(',\n')}\n]\n`])), n };
}
const read = (file) => (fs.existsSync(`${DIR}${file}.json`) ? fs.readFileSync(`${DIR}${file}.json`, 'utf8') : '');

// The first place where the kept file and the browser game part.
function apart(file, had, now) {
  if (!had) return `${file}.json is missing.`; const a = JSON.parse(had), b = JSON.parse(now), k = b.findIndex((x, i) => JSON.stringify(x) !== JSON.stringify(a[i])); if (k < 0) return `${file}.json has other duels or another form.`;
  const x = a[k], y = b[k], i = y.steps.findIndex((s, j) => JSON.stringify(s) !== JSON.stringify(x?.steps[j]) || (j && JSON.stringify(y.moves?.[j - 1]) !== JSON.stringify(x?.moves?.[j - 1])));
  return `${file}.json, duel ${k} (${y.a} against ${y.b}), step ${i}: kept ${JSON.stringify(x?.steps[i])}, now ${JSON.stringify(y.steps[i])}. See: node unity/tools/golden.mjs show ${file} ${file === 'ai' ? `${y.a} ${y.b}` : k} ${i}`;
}
// The full text behind one sum. The moves are those of the kept file.
function show([file, ...rest]) {
  const say = (r, d, i, m) => { if (i !== step) return false; if (m) console.error(`move ${JSON.stringify(m)}`); console.error(r.x ? `refused: ${r.x}` : `sum ${sum(r, d)}`); console.log(r.x ? `|${stateText(d)}` : full(r, d)); return true; }, step = +rest.at(-1);
  if (file === 'ai') { const x = AI.find((y) => y.a === rest[0] && y.b === rest[1]); if (!x) throw new Error(`No such duel. Decks: ${NAMES.join(', ')}`); let found = false; computers(x, (r, d, i) => { found ||= say(r, d, i); }); if (!found) throw new Error('The duel is shorter.'); return; }
  const x = JSON.parse(read('moves') || '[]')[+rest[0]]; if (file !== 'moves' || !x) throw new Error('show ai <a> <b> <step> or show moves <index> <step>'); if (!(step < x.steps.length)) throw new Error(`This duel has ${x.moves.length} moves.`);
  const d = table(x.a, x.b, x.seed, ['ask', 'ask'], x.choice); let r = d.begin(); for (let i = 0; i < step; i++) { r = try_(d, x.moves[i]); } say(r, d, step, x.moves[step - 1]);
}

if (!isMainThread) parentPort.on('message', (l) => (l ? parentPort.postMessage(l.map(task)) : process.exit()));
else if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const arg = process.argv.slice(2); if (arg[0] === 'show') { try { show(arg.slice(1)); } catch (e) { console.error(e.message); process.exitCode = 1; } } else {
    const t = performance.now(), jobs = Math.max(1, Math.min(3, os.availableParallelism(), +(arg.find((x) => x.startsWith('jobs='))?.slice(5) ?? 3))), { files, n } = await playAll(jobs), took = () => `${((performance.now() - t) / 1000).toFixed(1)} s`;
    if (arg.includes('--check')) {
      const bad = Object.keys(files).filter((k) => read(k) !== files[k]); for (const k of bad) console.error(apart(k, read(k), files[k])); if (bad.length) { console.error('The browser game no longer plays as it was written down. If that is meant: node unity/tools/golden.mjs'); process.exit(1); }
      console.log(`ai.json and moves.json are in step with the browser game (${AI.length} and ${MOVES.length} duels, ${took()}).`);
    } else {
      fs.mkdirSync(DIR, { recursive: true }); for (const [k, v] of Object.entries(files)) fs.writeFileSync(`${DIR}${k}.json`, v); report(n.moves, n.ai);
      for (const [k, v] of Object.entries(files)) { const l = JSON.parse(v); console.log(`${k}.json: ${l.length} duels, ${l.reduce((a, x) => a + x.steps.length, 0)} sums, ${l.filter((x) => x.winner !== null).length} played to the end, ${(v.length / 1024).toFixed(0)} KB`); } console.log(took());
    }
  }
}

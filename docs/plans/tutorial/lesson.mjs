// node build/lesson/final/lesson.mjs [folder of the game, default ../count]     exit code 1 if anything is not as planned
// Plays the final lesson (game_lesson.js beside it) with the real Duel class of the game, and the try-out of every deck.
//  A the straight way, touch by touch     B wrong turns     C every way through three own turns     D people who press anything, and the worst player
//  E the page is loaded again after every single move     F the numbers of the cards change     G words, touches, time     H the same list in real duels     I "win this turn" for all 23 decks
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'; import * as L from './game_lesson.js';
const here = import.meta.dirname, root = path.resolve(process.argv[2] ?? path.join(here, '../../../../count')), at = (r, f) => path.join(r, f), load = (f) => import(pathToFileURL(at(root, f)));
const R = await load('game/rules.js'), { EFFECTS } = await load('game/effects.js'), { Duel, RULES, SPELLS, STYLES, CALL } = R, index = (r) => JSON.parse(fs.readFileSync(at(r, 'assets/monsters/index.json'), 'utf8'));
const cards = index(root), today = index(path.resolve(here, '../../..')), { LESSON } = L, { standin, decided, rows } = await import('./standin.mjs'), next = decided(cards), Z = [0, 1, 2, 3, 4], say = console.log;
let right = 0, wrong = 0; const ok = (x, w) => { if (x) right++; else { wrong++; say('   !! NOT AS PLANNED:', w); } }, head = (t) => say(`\n${'='.repeat(12)} ${t}`);

// ---- the lesson as table.js would run it: my act, then his whole turn or his question. Everything goes through duel.do(), which refuses what is not allowed.
const start = (c = cards) => L.deal(R, c);
function his(d, out = []) { let n = 0; while (d.winner === null && d.player === 1 && !d.ask) { if (++n > 9) throw new Error('he does not come to an end'); const a = L.rival(d); if (!a) L.lay(d); const ev = d.do(a ?? { a: 'finish' }); out.push({ e: 'his', a }, ...ev); } if (d.winner === null && d.player === 0 && !d.ask) L.mark(d); return out; }
export function act(d, a) { const ev = d.do(a); if (d.winner === 1) { const line = L.again(d); return [...ev, { e: 'again', line }]; } return [...ev, ...his(d)]; }
const own = (d) => d.turn / 2, F = (d, p = 0) => d.side[p].field, zone = (d, s, p = 0) => F(d, p).findIndex((m) => m?.slug === s), hand = (d, x) => d.side[0].hand.find((c) => (c.slug ?? c.kind) === x)?.id, dish = (d) => zone(d, LESSON.dish) >= 0;
const he = L.cast(R, cards);
const nm = (x) => (cards.find((c) => c.slug === x)?.name ?? { make: STYLES.Kitchen.make.name, sign: STYLES.Kitchen.sign.name }[x] ?? SPELLS[x]?.name ?? x).split(',')[0], l_ = (a) => a.join(', ') || '-';
const row = (d, p) => l_(F(d, p).filter(Boolean).map((m) => `${nm(m.slug)} ${m.hidden ? 'face-down' : m.pos === 'atk' ? d.atk(p, m) : `shield ${d.def(p, m)}`}`)), view = (d) => `rival ${d.side[1].life}: ${row(d, 1)} (${d.side[1].hand.length} in hand)   |   I ${d.side[0].life}: ${row(d, 0)}${d.side[0].back.some(Boolean) ? `; set: ${l_(d.side[0].back.filter(Boolean).map((c) => nm(c.kind)))}` : ''}; hand: ${l_(d.side[0].hand.map((c) => nm(c.slug ?? c.kind)))}`;
const told = (d, ev) => l_(ev.map((e) => (e.e === 'his' ? (e.a ? null : 'he ends his turn') : e.e === 'summon' ? `${e.p ? 'he brings' : 'there stands'} ${nm(e.slug)}` : e.e === 'battle' ? (e.direct ? `${nm(e.slug)} strikes the life itself, ${e.atk}` : `${nm(e.slug)} ${e.atk} strikes ${nm(e.foe)} ${e.against}`) : e.e === 'life' ? `${e.p ? 'his' : 'my'} life ${d.side[e.p].life - (e.by ?? 0)} > ${d.side[e.p].life}` : e.e === 'destroy' ? (e.why === 'fuse' ? null : `${nm(e.slug)} falls`) : e.e === 'draw' ? (e.p ? null : `I draw ${nm(e.card.slug ?? e.card.kind)}`) : e.e === 'ask' ? 'he waits: Use or Pass' : e.e === 'win' ? (e.p ? 'LOST' : 'WON') : e.e === 'again' ? `the turn begins again: "${e.line}"` : null)).filter(Boolean));

// ---- the light, and a player who does nothing but follow it
const moveOf = (d, k) => { if (!k) return { a: 'finish' }; if (k.z !== undefined) { const t = d.direct(k.z) ? null : Z.filter((q) => F(d, 1)[q] && !F(d, 1)[q].hidden).sort((a, b) => d.power(1, F(d, 1)[a]) - d.power(1, F(d, 1)[b]))[0]; return { a: 'attack', z: k.z, t }; } const c = d.me.hand.find((x) => x.id === k.h); return c.slug ? { a: 'summon', id: c.id, hidden: false } : d.brings(c.kind) ? { a: 'play', id: c.id, as: d.makes(c.kind)[0].id } : k.id === 'answer' ? { a: 'set', id: c.id } : { a: 'play', id: c.id }; };
const ALL = new Set(L.KNOW.map((k) => (k.own ? `${k.id} Kitchen` : k.id))), follow = (d) => (d.ask ? { a: 'answer', z: d.ask.may[0] } : moveOf(d, L.lit(d, ALL)));

head(`A  the straight way (rules and cards of ${path.basename(root)})`);
const TAPS = { summon: 2, set: 2, answer: 1, finish: 1, play: 2 }; let taps = 0, seconds = 0, firstBlow = 0, waits = 0; const read = [];
const clip = (s, k) => cards.find((c) => c.slug === s).clips[k].seconds;
function straight(c, tell) {
  const d = start(c), S = d.side, known = new Set(), n = (x) => d.cards[x].atk, D = LESSON.dish, [A] = LESSON.hand, { first, then } = d.lesson.he, full = S[0].life; let i = 0; taps = seconds = waits = 0; read.length = 0;
  const step = (what, a, light, want, shown) => {
    const lit = L.lit(d, known), t = a.a === 'attack' ? (a.t === null ? 2 : 3) : TAPS[a.a]; ok((lit?.id ?? null) === light, `${what}: the light is on ${lit?.id}, planned ${light}`);
    if (lit && light !== null) { const m = moveOf(d, lit); ok(m.a === a.a && (a.id === undefined || m.id === a.id) && (a.z === undefined || m.z === a.z), `${what}: the light shows this very move`); }
    ok(a.a === 'finish' || a.a === 'answer' || L.acts(d).some((x) => JSON.stringify(x) === JSON.stringify(a)), `${what}: allowed`);
    const ev = act(d, a), show = L.learn(ev, known, d); taps += t; waits += (lit?.wait ?? (a.a === 'finish' ? 3000 : 0)) / 1000; const long = t * 2 + ev.reduce((s, e) => s + (e.e === 'battle' ? clip(e.slug, 'attack') + 1.2 : e.e === 'summon' && !e.hidden ? clip(e.slug, 'summon') : e.e === 'draw' ? 0.8 : e.e === 'his' && !e.a ? 1 : 0), 0) + (a.a === 'answer' || a.a === 'set' ? 3 : 0); if (ev.some((e) => e.e === 'battle' && e.p === 0) && !firstBlow && tell) firstBlow = seconds + 3 + t * 2; seconds += long;
    if (show?.say) read.push(show.say); ok(JSON.stringify(show?.say ?? show?.sum ?? null) === JSON.stringify(shown ?? null), `${what}: shown ${JSON.stringify(show)}, planned ${JSON.stringify(shown)}`);
    if (tell) { say(` ${String(++i).padStart(2)}. ${what}   [${t} touch${t > 1 ? 'es' : ''}; light: ${lit ? `${lit.id}, after ${lit.wait / 1000} s` : a.a === 'answer' ? 'none, the game asks' : 'none, End turn turns white by itself'}]`); say(`     ${told(d, ev)}${show ? `   ->  ${show.say ? `"${show.say}" (${show.at})` : `${show.sum[0]} − ${show.sum[1]} becomes −${show.sum[2]} and flies to the life`}` : ''}`); if (d.winner === null) say(`     ${view(d)}`); } want(ev);
  };
  if (tell) say(`     ${view(d)}`);
  ok(S[0].life === S[1].life && !F(d).some(Boolean) && !F(d, 1).some(Boolean) && !d.makes('make').length, 'both begin alike, the table is empty, Cook is dark');
  ok(Math.max(...d.cards[D].needs.map(n)) <= n(then) && n(A) < n(first) && n(D) > n(then), 'none of mine beats the one who is left in the end, only the dish does');
  step(`${nm(A)}: Summon`, { a: 'summon', id: hand(d, A), hidden: false }, 'summon', () => ok(!d.me.hand.some((x) => d.canSummon(x)), 'the other monsters go dark: one a turn'));
  step(`${nm(A)}: Attack`, { a: 'attack', z: zone(d, A), t: null }, 'strike', () => ok(S[1].life === full - n(A), 'the first blow'), L.WORDS.goal);
  step('End turn', { a: 'finish' }, null, (ev) => ok(zone(d, A) < 0 && zone(d, first, 1) >= 0 && S[0].life === full - (n(first) - n(A)) && hand(d, LESSON.trap), `${nm(first)} eats the cheese, the mirror is drawn`), [n(first), n(A), n(first) - n(A)]);
  step(`${nm(LESSON.trap)}: Set face-down`, { a: 'set', id: hand(d, LESSON.trap) }, 'answer', () => ok(S[0].back.some(Boolean), 'it lies there'));
  step(`${nm(A)}: Summon`, { a: 'summon', id: hand(d, A), hidden: false }, 'summon', () => ok(!L.lit(d, known), 'nothing is left: End turn turns white'));
  step('End turn', { a: 'finish' }, null, () => ok(d.ask?.when === 'attack' && d.chain.z === zone(d, first, 1) && zone(d, then, 1) >= 0, 'he brings one more, the first one attacks, the game asks'));
  step('Use', { a: 'answer', z: d.ask?.may[0] }, null, () => ok(zone(d, first, 1) < 0 && zone(d, then, 1) >= 0 && zone(d, A) >= 0 && S[0].life === full - (n(first) - n(A)) && hand(d, 'patty') && d.makes('make').length === 1, 'the attacker is gone, nothing is lost, the patty is drawn and Cook lights up'));
  const from = d.calls().find((x) => x.ok).of; ok(from.some((x) => x.z !== undefined) && from.some((x) => x.id !== undefined), 'one from the table, the others from the hand');
  step(`Cook: ${nm(D)}`, { a: 'play', id: hand(d, 'make'), as: S[0].extra[0].id }, 'call', () => ok(dish(d) && d.canAttack(zone(d, D)) && d.atk(0, F(d)[zone(d, D)]) === n(D), 'the dish stands and may strike at once'));
  step(`${nm(D)}: Attack ${nm(then)}`, { a: 'attack', z: zone(d, D), t: zone(d, then, 1) }, 'strike', () => ok(d.winner === 0 && S[1].life === 0, 'won, exactly 0'));
  if (tell) say(`     his life: ${full} > ${full - n(A)} > 0   mine: ${full} > ${full - (n(first) - n(A))}   own turns: 3   touches: ${taps}`); return d;
}
straight(cards, true); const T = { taps, seconds, waits, read: [...read] };

head('B  wrong turns; from there on the player follows the light');
const run = (choose, c = cards, limit = 400) => { const d = start(c); let n = 0, backs = 0, low = d.side[0].life, had = false; while (d.winner === null && n++ < limit) { const ev = act(d, choose(d) ?? follow(d)); backs += ev.filter((e) => e.e === 'again').length; low = Math.min(low, d.side[0].life); had ||= dish(d); } return { d, turns: own(d) - (d.player === 1 ? 0.5 : 0), backs, low, had, n }; };
const once = () => { const f = new Set(); return (k, when, a) => { if (when && !f.has(k)) { f.add(k); return a(); } }; }, T_ = (d, n) => own(d) === n && !d.ask && d.player === 0;
const WRONG = {
  'turn 1: the bun first': () => { const o = once(); return (d) => o(1, T_(d, 1), () => ({ a: 'summon', id: hand(d, 'bun'), hidden: false })); },
  'turn 1: the cheddar face-down': () => { const o = once(); return (d) => o(1, T_(d, 1), () => ({ a: 'summon', id: hand(d, 'cheddar'), hidden: true })); },
  'turn 1: summons, but does not strike': () => { const o = once(); return (d) => o(1, T_(d, 1), () => ({ a: 'summon', id: hand(d, 'cheddar'), hidden: false })) ?? o(2, T_(d, 1), () => ({ a: 'finish' })); },
  'turn 1: ends it at once': () => (d) => (T_(d, 1) ? { a: 'finish' } : undefined),
  'turn 2: ends it at once': () => (d) => (T_(d, 2) ? { a: 'finish' } : undefined),
  'turn 2: sends the new cheddar against the dinosaur': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'summon', id: hand(d, 'cheddar'), hidden: false })) ?? o(2, T_(d, 2), () => ({ a: 'attack', z: zone(d, 'cheddar'), t: zone(d, d.lesson.he.first, 1) })); },
  'turn 2: sets the mirror and leaves the table empty': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'set', id: hand(d, 'mirror') })) ?? o(2, T_(d, 2), () => ({ a: 'finish' })); },
  'turn 2: keeps the mirror in the hand': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'summon', id: hand(d, 'cheddar'), hidden: false })) ?? o(2, T_(d, 2), () => ({ a: 'finish' })); },
  'turn 2: the bun stands open before the mirror': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'summon', id: hand(d, 'bun'), hidden: false })); },
  'turn 2: the bun face-down before the mirror': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'summon', id: hand(d, 'bun'), hidden: true })); },
  'turn 2: the bun face-down and no mirror': () => { const o = once(); return (d) => o(1, T_(d, 2), () => ({ a: 'summon', id: hand(d, 'bun'), hidden: true })) ?? o(2, T_(d, 2), () => ({ a: 'finish' })); },
  'his turn: Pass instead of Use': () => (d) => (d.ask ? { a: 'answer', z: null } : undefined),
  'turn 3: the patty first, then Cook': () => { const o = once(); return (d) => o(1, T_(d, 3), () => ({ a: 'summon', id: hand(d, 'patty'), hidden: false })); },
  'turn 3: sends the patty against the dinosaur': () => { const o = once(); return (d) => o(1, T_(d, 3), () => ({ a: 'summon', id: hand(d, 'patty'), hidden: false })) ?? o(2, T_(d, 3), () => ({ a: 'attack', z: zone(d, 'patty'), t: zone(d, d.lesson.he.then, 1) })); },
  'turn 3: a blow first, then Cook (who comes after a blow waits)': () => { const o = once(); return (d) => o(1, T_(d, 3), () => ({ a: 'attack', z: zone(d, 'cheddar'), t: zone(d, d.lesson.he.then, 1) })); },
  'turn 3: cooks, but does not strike': () => { const o = once(); return (d) => o(1, T_(d, 3), () => follow(d)) ?? o(2, T_(d, 3), () => ({ a: 'finish' })); },
  'turn 3: does not cook': () => (d) => (T_(d, 3) ? { a: 'finish' } : undefined),
  'always End turn, always Pass': () => (d) => (d.ask ? { a: 'answer', z: null } : { a: 'finish' }),
};
{ const seen = wrong; for (const [k, f] of Object.entries(WRONG)) ok(run(f(), next).d.winner === 0, `decided numbers, ${k}`); say(`   (the same with the numbers that are decided for later: ${wrong === seen ? 'all won' : 'BROKEN'})`); }
for (const [k, f] of Object.entries(WRONG)) { const r = run(f()); ok(r.d.winner === 0, k); say(`   ${k.padEnd(64)} won in own turn ${Math.ceil(r.turns)}${r.d.side[1].life ? ', his cards run out' : r.had ? ', with the burger' : ''}; my life ${r.d.side[0].life}${r.backs ? `; ${r.backs}x "${L.WORDS.again}"` : ''}`); }

head('C  every way through the first three own turns');
const key = (d) => JSON.stringify([d.turn, d.phase, d.ask, d.side.map((s) => [s.life, s.summoned, s.deck.map((c) => c.slug ?? c.kind).sort(), s.hand.map((c) => c.slug ?? c.kind).sort(), s.back.filter(Boolean).map((c) => c.kind).sort(), s.field.filter(Boolean).map((m) => [m.slug, m.pos, m.hidden, m.attacked, m.turned, m.late === d.turn].join()).sort(), s.extra.length])]);
for (const [c_, name] of [[cards, 'now'], [next, 'with the numbers decided for later']]) {
  const seen = new Set(), todo = [L.twin(start(c_))], c = { states: 0, won: 0, early: 0, bare: 0, back: 0, harm: 0 }, ends = [], later = {}; seen.add(key(todo[0]));
  const allowed = (d) => (d.ask ? L.acts(d) : [...L.acts(d), { a: 'finish' }]);
  while (todo.length) { const d = todo.pop(); c.states++; if (own(d) > 3 && !d.ask) { ends.push(d); continue; }
    if (!d.ask) { const k = L.lit(d, new Set()); if (k) { const x = L.twin(d), was = x.side[0].life; x.do(moveOf(x, k)); if (x.side[0].life < was || x.winner === 1) c.harm++; } }
    for (const a of allowed(d)) { const x = L.twin(d), ev = act(x, a); if (ev.some((e) => e.e === 'again')) { c.back++; continue; } if (x.winner === 1) { wrong++; continue; } if (x.winner === 0) { c.won++; if (own(x) < 3) c.early++; if (!dish(x)) c.bare++; continue; } const q = key(x); if (!seen.has(q)) { seen.add(q); todo.push(x); } } }
  for (const d of ends) { let n = 0; const from_ = view(d); while (d.winner === null && n++ < 99) act(d, follow(d)); const k = d.winner === 0 ? Math.ceil(own(d)) : 'never'; if (process.env.DBG && k > 6 && !(globalThis.dbg > 3)) { globalThis.dbg = (globalThis.dbg ?? 0) + 1; say('   late from:', from_, '\n   to:', view(d)); } later[k] = (later[k] ?? 0) + 1; }
  say(`   ${name}: ${c.states} positions; won ${c.won}x, before turn 3: ${c.early}, without the burger: ${c.bare}; a turn came back ${c.back}x; the light cost life ${c.harm}x`); say(`   not won after three turns: ${ends.length} positions; from there, following the light, won in own turn ${JSON.stringify(later)}`);
  ok(!c.harm && !later.never, 'every way ends well'); if (c_ === cards) ok(!c.early && !c.bare, 'nobody wins without having seen the burger');
}

head('D  people who press anything, and the worst player');
{
  let s = 7; const rnd = () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff), N = 5000, t = {}; let lost = 0, open = 0, backs = 0, had = 0;
  for (let i = 0; i < N; i++) { const r = run((d) => { const l = [...L.acts(d), ...(d.ask ? [] : [{ a: 'finish' }])]; return l[Math.floor(rnd() * l.length)]; }); lost += r.d.winner === 1; open += r.d.winner === null; backs += r.backs > 0; had += r.had; const k = Math.ceil(r.turns); t[k] = (t[k] ?? 0) + 1; }
  say(`   ${N} people at random: lost ${lost}, unfinished ${open}, saw the burger ${(had / N * 100).toFixed(0)} %, a turn came back for ${(backs / N * 100).toFixed(1)} %; won in own turn ${JSON.stringify(t)}`); ok(!lost && !open, 'nobody loses');
  const w = run((d) => { if (d.ask) return { a: 'answer', z: null }; const l = L.acts(d).map((a) => { const x = L.twin(d), was = x.side[0].life - x.side[1].life; x.do(a); return { a, v: x.winner === 1 ? 1e6 : was - x.side[0].life + x.side[1].life }; }).sort((a, b) => b.v - a.v)[0]; return !l || l.v <= 0 || rnd() < 0.2 ? { a: 'finish' } : l.a; }); say(`   the worst player: won in own turn ${Math.ceil(w.turns)}, lowest life ${w.low}, a turn came back ${w.backs}x`); ok(w.d.winner === 0, 'the worst player');
}

head('E  the page is loaded again after every single move');
{ let d = start(), n = 0; const again_ = (x) => { const o = JSON.parse(JSON.stringify(Object.fromEntries(L.KEEP.map((k) => [k, x[k]])))), y = new Duel(cards, [], [], 9, LESSON.names); for (const k of L.KEEP) y[k] = o[k] ?? y[k]; y.minds = ['ask', () => null]; return y; };
  for (const pass of [false, true]) { d = start(); while (d.winner === null && n < 99) { d = again_(d); const a = d.ask && pass ? { a: 'answer', z: null } : follow(d); act(d, a); n++; } ok(d.winner === 0 && dish(d), 'loaded again and again'); } say(`   ${n} moves, loaded again before each: won both times, once with Use, once with Pass`); }

head('F  the numbers of the cards change');
{ const w_ = wrong, d_ = straight(next, false).lesson; say(`   the numbers decided for later (cheddar 1700, patty 1900, burger 3200, the dinosaurs weaker): ${wrong === w_ ? `the same lesson, both begin with ${d_.full}, he brings ${nm(d_.he.first)} and ${nm(d_.he.then)}` : 'BROKEN'}`); }
{ const seen = wrong; straight(today, false); say(`   the numbers played today (cheddar ${today.find((c) => c.slug === 'cheddar').atk}, burger ${today.find((c) => c.slug === LESSON.dish).atk}): ${wrong === seen ? 'the same lesson, both begin with ' + start(today).side[0].life : 'BROKEN'}`);
  let s = 3; const rnd = () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff), N = 300; for (const by of [1, 2, 3]) { let broken = 0, small = 0; for (let i = 0; i < N; i++) { const c = cards.map((x) => ({ ...x, atk: x.atk + 100 * Math.round((rnd() * 2 - 1) * by), defense: x.defense + 100 * Math.round((rnd() * 2 - 1) * by) })), d = run(() => undefined, c); const m = (x) => c.find((y) => y.slug === x).atk; if (!(d.d.winner === 0 && d.had && own(d.d) === 3)) broken++; else if (m('patty') >= m(he.then)) small++; } say(`   every number moved at random by up to ${by}00: the straight way breaks in ${(broken / N * 100).toFixed(0)} % of ${N} tries (then this test says so); the patty alone could beat the last dinosaur in ${(small / N * 100).toFixed(0)} %`); } }

head('G  words, touches, time');
{ const all = Object.values(L.WORDS); for (const w of all) ok(w.split(' ').length <= 8, `too long: ${w}`); say(`   written by the lesson on the straight way: ${T.read.map((x) => `"${x}"`).join(', ')}. All there is: ${all.map((x) => `"${x}"`).join(', ')}`); ok(T.read.length === 1, 'one sentence on the straight way');
  say(`   ${T.taps} touches. Reckoned with 2 s a touch, 3 s to look first and 3 s to read a card, and the clips as long as they are: first blow after ${firstBlow.toFixed(0)} s, all in ${(T.seconds + 3).toFixed(0)} s; whoever waits for every single light: first blow after ${(firstBlow + 6.6).toFixed(0)} s, all in ${(T.seconds + 3 + T.waits).toFixed(0)} s. Not measured on people.`); ok(firstBlow + 6.6 < 30 && T.seconds + 3 + T.waits < 180, 'fast enough');
  const had = [...new Set([...LESSON.hand, ...LESSON.deck, LESSON.dish, he.first, he.then, he.rest])].filter((x) => cards.some((c) => c.slug === x)), lab = path.resolve(here, '../../..'), mb = had.reduce((n, x) => { const f = `assets/monsters/${x}/${cards.find((c) => c.slug === x).web}`; for (const r of [root, lab]) if (fs.existsSync(at(r, f))) return n + fs.statSync(at(r, f)).size / 1e6; return n; }, 0); say(`   to load: ${had.length} monsters, ${mb.toFixed(1)} MB, and the two grounds`); }

head('H  the same list in real duels (the light is asked in every position; nothing is played by it)');
{ let asked = 0, bad = 0, harm = 0, touched = 0; const names = Object.keys(STYLES).filter((n) => cards.filter((c) => c.deck === n).length > 4), deck = (n) => R.buildDeck(cards.filter((c) => c.deck === n), n), count = {};
  for (let i = 0; i < 120; i++) { const two = [names[i % names.length], names[(i * 7 + 3) % names.length]], d = new Duel(cards, deck(two[0]), deck(two[1]), 100 + i, two); d.begin(); let n = 0; const known = new Set();
    while (d.winner === null && n++ < 400) { if (d.player === 0 && !d.ask) { const before = d.check(), k = L.lit(d, known, 0, L.WAIT.duel); if (d.check() !== before) touched++; if (k) { asked++; count[k.id] = (count[k.id] ?? 0) + 1; if (k.x === undefined) { const x = L.twin(d); x.minds = [() => null, () => null]; const m = moveOf(x, k), was = x.side[0].life; if (m.a === 'play' && x.brings(x.me.hand.find((c) => c.id === m.id)?.kind)) { /* the great one itself may have its price in life */ } else try { x.do(m); if (x.side[0].life < was && x.player === 0) harm++; } catch (e) { bad++; say('     ', two.join(' - '), k.id, JSON.stringify(m), e.message); } } } } const next = R.think(d); const ev = next ? next() : d.finish(); if (d.player === 0) L.learn(ev ?? [], new Set(), d); } }
  say(`   120 duels, a light in ${asked} positions ${JSON.stringify(count)}; not allowed ${bad}x, cost life ${harm}x, the duel itself was touched ${touched}x`); ok(!bad && !touched && !harm, 'the light in real duels'); }

head('I  "win this turn" for every deck, made by one function (stage) from what the rules know');
const soon = standin(R, EFFECTS); // only fusion is in the rules so far
{ const decks = [...new Set(next.map((c) => c.deck))]; let n = 0; const t0 = Date.now();
  for (const deck of decks) { const real = !rows[deck]; if (!real) soon.on(deck); let s; try { s = L.stage(R, EFFECTS, next, deck, real ? undefined : soon.ace(deck)); } finally { if (!real) soon.off(deck); } ok(!!s, `${deck}: a stage`); if (!s) continue; n++;
    const word = real ? STYLES[R.LIKE[deck] ?? deck].make.name : soon.word(deck), pic = (l) => l.map((x) => (x === 'make' ? `[${word}]` : x === 'mend' ? 'one card' : nm(x.slug ?? x) + (x.m?.leaf || x.leaf ? ' (in bloom)' : x.parts ? ` (with ${nm(x.parts[0])})` : ''))).join(' + ') || '-', wall = next.find((x) => x.slug === s.wall);
    const moves = s.line.map((a) => ({ summon: 'summon', play: word, call: word, attack: 'attack', finish: 'End turn', set: 'set', power: 'power', turn: 'turn' })[a.a]).join(', ');
    say(`   ${deck.padEnd(9)} ${(real ? 'fusion' : soon.way(deck)).padEnd(6)} ${real ? 'real rules' : 'stand-in  '}  table: ${pic(s.mine.field)}${s.mine.since ? '; the clock at seven' : ''}${s.mine.grave.length ? `; graveyard: ${pic(s.mine.grave)}` : ''}${s.his.grave.length ? `; his graveyard: ${pic(s.his.grave)}` : ''}; hand: ${pic(s.mine.hand)}  ->  ${nm(s.ace)} against ${nm(s.wall)} ${wall.atk}, his life ${s.his.life}   [${moves}; ${s.seen} positions, won ${s.won}x, never without the great one, never lost]`); ok(s.won && !s.other && !s.lost && s.line.length <= 4, `${deck}: ${s.line.length} moves`); }
  say(`   ${n} of ${decks.length} decks, ${Date.now() - t0} ms for all`); ok(n === decks.length, 'every deck'); }

say(`\n${right} checks right, ${wrong} wrong`); process.exitCode = wrong ? 1 : 0;

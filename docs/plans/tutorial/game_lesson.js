// DRAFT of game/lesson.js. The first lesson is a real duel whose cards were laid beforehand; the rest of the file is one list of things to know and one maker of little stages.
// No rule is changed, no button is locked, no life points and no ATK are written down: they follow from the cards, so a balance change moves the lesson along.

// ---- the first lesson: my kitchen against a dinosaur that came for a burger. first, then: what he brings, in this order. draw: what lies on top of my deck.
export const LESSON = {
  names: ['Kitchen', 'Dino'], dish: 'cheeseburger', // who comes for it: the two strongest small ones of that deck, the weaker one first; the weakest are the rest of his deck. See cast().
  hand: ['cheddar', 'cheddar', 'bun', 'make'], trap: 'mirror', deck: ['mirror', 'patty', 'sign', 'make', 'bun', 'cheddar', 'patty', 'cheddar', 'patty'],
  wait: 6, // wait: so many cards lie in his deck; it runs out before mine does
  floor: 500, // he never strikes a blow that would leave me less
};
const Z = [0, 1, 2, 3, 4], what = (c) => c.slug ?? c.kind;
// Plain data in, a Duel out, as restore() in game/table.js brings a saved one back.
export const cast = (R, cards, L = LESSON) => { const l = cards.filter((c) => c.deck === L.names[1] && !c.extra && !R.RULES.tributes(c.level)).sort((a, b) => a.atk - b.atk || a.defense - b.defense); return { rest: l[0].slug, first: l.at(-2).slug, then: l.at(-1).slug }; };
export function table({ Duel }, cards, o) { // turn: 2 is my first one
  // o: { names, mine: { hand, field, back, extra, deck, grave, life }, his: the same }; a monster is its slug, or { slug, and whatever else is true of it }
  const d = new Duel(cards, [], [], 1, o.names); d.turn = o.turn ?? 2; d.player = 0; d.phase = 'main'; d.choice = false; d.minds = ['ask', () => null];
  const card = (x) => ({ ...(d.cards[x] ? { type: 'monster', slug: x } : { type: 'spell', kind: x }), id: ++d.ids });
  const stand = (x) => ({ id: ++d.ids, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, dash: 0, ...(x.slug ? x : { slug: x }) });
  [o.mine, o.his].forEach((s, p) => { const f = d.side[p]; for (const k of ['hand', 'deck', 'grave']) f[k] = (s[k] ?? []).map(card); f.extra = (s.extra ?? []).map((x) => ({ ...card(x), extra: true })); (s.field ?? []).forEach((x, i) => { f.field[[2, 1, 3, 0, 4][i]] = stand(x); }); f.life = s.life; Object.assign(f, s.since ?? {}); });
  return d;
}
export function deal(R, cards, L = LESSON) {
  const he = cast(R, cards, L), atk = (x) => cards.find((c) => c.slug === x).atk, life = atk(L.hand[0]) + atk(L.dish) - atk(he.then); // the blow of the first turn and the blow of the last one: both begin with exactly that
  const d = table(R, cards, { names: L.names, mine: { hand: L.hand, deck: L.deck, extra: [L.dish], life }, his: { hand: [he.first, he.then], deck: Array(L.wait).fill(he.rest), life } });
  d.lesson = { he, full: life, kept: null }; mark(d); return d; // d.lesson goes into KEEP of table.js, so a reload takes nothing away. full: below a quarter of it a life counts as low
}
// What I draw next. Called before his turn ends; the rules then draw it as always. The trap first, then what the dish still lacks, then whoever helps to finish.
export function lay(d, L = LESSON) {
  const p = d.side[0], fresh = (x) => p.deck.push({ ...(d.cards[x] ? { type: 'monster', slug: x } : { type: 'spell', kind: x }), id: ++d.ids }), has = [...p.hand, ...p.field.filter(Boolean)].map(what), stands = p.field.some((m) => m?.slug === L.dish), need = stands ? [] : ['make', ...d.cards[L.dish].needs].filter((x) => !has.includes(x)), at = (x) => p.deck.findIndex((c) => what(c) === x);
  for (const x of need) if (at(x) < 0) fresh(x); while (p.deck.length < 5) fresh(L.hand[0]); // what he still needs is never gone, and my deck never runs out: his does
  const want = [L.trap, ...(need.length > 1 && !has.includes('sign') ? ['sign'] : []), ...need, 'patty', 'cheddar'], i = want.map(at).find((x) => x >= 0); if (i > 0) p.deck.unshift(...p.deck.splice(i, 1));
}
// The rival: at most two stand, one blow a turn, always by the one who has stood longest, and only a blow he can win or cannot see through. null: he ends his turn.
export function rival(d, L = LESSON) {
  const s = d.me, f = d.foe.field, own = Z.filter((z) => s.field[z]), { he } = d.lesson, next = [he.first, he.then, he.rest].map((x) => s.hand.find((c) => c.slug === x)).find(Boolean);
  if (next && own.length < 2 && d.canSummon(next) && !d.cost(next)) return { a: 'summon', id: next.id };
  if (d.phase === 'battle') return null;
  const z = own.filter((q) => d.canAttack(q)).sort((a, b) => s.field[a].turned - s.field[b].turned || s.field[a].id - s.field[b].id)[0]; if (z === undefined) return null; const A = d.atk(d.player, s.field[z]), left = (n) => d.foe.life - n >= L.floor;
  if (!f.some(Boolean)) return left(A) ? { a: 'attack', z, t: null } : null;
  const open = Z.filter((t) => f[t] && !f[t].hidden && d.power(1 - d.player, f[t]) < A && (f[t].pos === 'def' || left(A - d.atk(1 - d.player, f[t])))).sort((a, b) => d.power(1 - d.player, f[b]) - d.power(1 - d.player, f[a])), shut = Z.filter((t) => f[t]?.hidden && s.life > d.def(1 - d.player, f[t]) - A);
  const t = open[0] ?? shut[0]; return t === undefined ? null : { a: 'attack', z, t };
}
// Nobody loses. The beginning of my turn is kept; if a blow of my own takes my last life, it lies there again, and one line says so.
export const KEEP = ['ask', 'chain', 'side', 'turn', 'player', 'phase', 'winner', 'ids', 'studied', 'rolls', 'lesson']; // as in table.js, and the lesson
export const copy = (d) => JSON.stringify(Object.fromEntries(KEEP.map((k) => [k, k === 'lesson' ? { ...d.lesson, kept: null } : d[k]])));
export const mark = (d) => { d.lesson.kept = copy(d); };
export const again = (d) => { const { kept } = d.lesson; Object.assign(d, JSON.parse(kept)); d.lesson.kept = kept; return WORDS.again; };

// ---- every word that is not on a card or a button. Nothing else is ever written for the sake of teaching.
export const WORDS = { goal: 'At 0 you win.', again: 'Once more from here.' };

// ---- things to know. One list for the lesson and for the first real duels; nothing in it knows where it is.
// own: known for this one deck only, so every deck shows its own way once.
// now(d): the one thing to light, or null: { h: a card of the hand } { z: a monster of mine } { x: a great one that waits beside the deck }. did(events): I have just done it, so it is never lit again. after(events): what is shown once, when it has happened for the first time.
const blows = (d) => Z.filter((z) => d.canAttack(z)).flatMap((z) => (d.direct(z) ? [{ z, by: d.atk(d.player, d.me.field[z]) }] : Z.filter((t) => d.foe.field[t] && !d.foe.field[t].hidden).map((t) => { const m = d.foe.field[t], A = d.atk(d.player, d.me.field[z]); return { z, by: A > d.power(1 - d.player, m) ? (m.pos === 'atk' ? A - d.atk(1 - d.player, m) : 1) : 0 }; }))).filter((b) => b.by > 0).sort((a, b) => b.by - a.by); // only blows that cost nothing
const mine = (e, me) => e.p === me;
export const KNOW = [
  { id: 'call', own: true, now: (d) => { const l = d.calls().filter((x) => x.ok), c = l.length && d.me.hand.find((x) => d.brings(x.kind) && d.canPlay(x)); return d.phase !== 'main' || !l.length ? null : c ? { h: c.id } : { x: l[0].card.id }; }, did: (ev, me) => ev.some((e) => e.e === 'summon' && mine(e, me) && (e.fuse || e.form || e.called)) },
  { id: 'spell', now: (d) => { const c = d.me.hand.find((x) => (['way', 'field', 'draw', 'mend'].includes(x.kind) || (x.kind === 'sign' && FETCH.has(d.me.style))) && d.canPlay(x) && !d.aims(x) && !d.marks(x)); return c ? { h: c.id } : null; }, did: (ev, me) => ev.some((e) => e.e === 'spell' && mine(e, me)) }, // only spells that can do no harm; whoever has cooked has played one
  { id: 'answer', now: (d) => { const c = d.me.hand.find((x) => TRAPS.has(x.kind) && d.canSet(x)); return c ? { h: c.id } : null; }, did: (ev, me) => ev.some((e) => e.e === 'set' && mine(e, me)) },
  { id: 'summon', now: (d) => { const [c] = d.phase === 'main' ? d.me.hand.filter((x) => x.type === 'monster' && !d.cost(x) && d.canSummon(x) && d.openly(x)).sort((a, b) => d.info(b).atk - d.info(a).atk) : []; return c ? { h: c.id } : null; }, did: (ev, me) => ev.some((e) => e.e === 'summon' && mine(e, me) && !e.fuse && !e.form && !e.called) },
  { id: 'strike', now: (d) => { const [b] = blows(d); return b ? { z: b.z } : null; }, did: (ev, me) => ev.some((e) => e.e === 'battle' && mine(e, me)) },
  { id: 'goal', now: () => null, did: (ev, me) => ev.some((e) => e.e === 'life' && e.p !== me && e.blow), after: () => ({ at: 'his life', say: WORDS.goal }) }, // the rival loses life in a fight for the first time
  { id: 'sum', now: () => null, did: (ev) => ev.some((e) => e.e === 'battle' && !e.direct && e.pos === 'atk' && e.result !== 'tie'), after: (ev) => { const b = ev.find((e) => e.e === 'battle' && !e.direct), [x, y] = [b.atk, b.against].sort((p, q) => q - p); return { at: 'the blow', sum: [x, y, x - y] }; } }, // the number that flies to the life is first seen as what it is made of
  { id: 'shield', now: () => null, did: (ev, me) => ev.some((e) => e.e === 'battle' && mine(e, me) && e.pos === 'def' && e.result === 'win'), after: () => ({ at: 'the blow', shield: 0 }) }, // the sign of the shield and a 0 where the number would have been: hardly ever in the lesson, it waits for the first real duel
];
const TRAPS = new Set(['mirror', 'pit', 'deny']), FETCH = new Set(['Kitchen', 'Topology', 'Dragon']); // traps can only be set; the signature of these decks brings what the great one still lacks
// ms without a touch until the light stands. first: the very first thing. new_: not done yet. old: done before, but nothing happens any more. duel: the first three real duels. later: all others, only for the way of a deck that is new to me.
export const WAIT = { lesson: { first: 600, new_: 6000, old: 12000 }, duel: { first: 10000, new_: 10000, old: Infinity }, later: { first: 10000, new_: 10000, old: Infinity, own: true } };
const name = (k, d, me) => (k.own ? `${k.id} ${d.side[me].style}` : k.id);
export function lit(d, known, me = 0, wait = WAIT.lesson) { // known: a Set of names, kept in the browser
  if (d.player !== me || d.ask || d.winner !== null) return null;
  const l = KNOW.filter((k) => k.own || !wait.own).map((k) => ({ name: name(k, d, me), id: k.id, on: k.now(d) })).filter((k) => k.on), k = l.find((x) => !known.has(x.name)) ?? l[0]; if (!k) return null; // null: nothing is left, and End turn turns white by itself
  return { id: k.id, name: k.name, ...k.on, wait: known.has(k.name) ? wait.old : known.size ? wait.new_ : wait.first };
}
export function learn(events, known, d, me = 0) { let show = null; for (const k of KNOW) if (!known.has(name(k, d, me)) && k.did(events, me)) { known.add(name(k, d, me)); show ??= k.after?.(events) ?? null; } return show; } // at most one thing is shown at a time

// ---- the try-out of a deck: "win this turn". Made from what the rules know already: what the great one is made of. No deck has a row of its own here.
// For the named ones (fusion) d.recipe(ace).missing on an empty table is that list. Where any two will do, the way itself names one complete example: CALL[way].whole(d, ace), a list of slugs or { slug, at: 'hand' | 'grave' (mine) | 'prey' (his), m: what is true of him already }, and since: what earlier turns have brought (the clock stands at seven). The deck page draws its picture from the same list.
export function stage(R, EFFECTS, cards, deck, ace) {
  const by = (s) => cards.find((c) => c.slug === s), own = cards.filter((c) => c.deck === deck), call = R.CALL[R.STYLES[R.LIKE[deck] ?? deck].call], card = call.card !== false, free = (x) => !R.RULES.tributes(by(x.slug).level), great = ace ? [ace] : R.buildDeck(own, deck).filter((x) => x.extra).map((x) => x.slug); // who waits beside the deck
  for (const c of own.filter((x) => great.includes(x.slug)).sort((x, y) => y.atk - x.atk)) { // the greatest first; the next one if no stage can be made with him
    const bare = table(R, cards, { names: [deck, 'Dino'], turn: 4, mine: { extra: [c.slug], life: 8000 }, his: { life: 8000 } }), [great_] = bare.me.extra, parts = (call.whole?.(bare, great_) ?? bare.recipe(great_).missing).map((x) => (x.slug ? x : { slug: x })).sort((x, y) => free(y) - free(x)), lie = (at) => parts.filter((x) => x.at === at);
    const here = lie(undefined), n = !call.whole ? Math.ceil(here.length / 2) : card || lie('hand').length ? here.length : here.length - 1; // the named ones come from table and hand, so both are used. If no card calls him and nobody is in the hand, the last one is still to be summoned
    const most = Math.max(0, ...[...here.slice(0, n), ...[...here, ...lie('hand')].filter(free)].map((x) => by(x.slug).atk)), fee = EFFECTS[c.slug]?.cost === 'card' && EFFECTS[c.slug].when !== 'main' ? ['mend'] : [];
    const walls = cards.filter((w) => w.deck !== deck && !w.extra && w.role !== 'token' && quiet(EFFECTS[w.slug]) && w.atk > most && w.atk <= c.atk - 200).sort((x, y) => Math.abs(c.atk - x.atk - 500) - Math.abs(c.atk - y.atk - 500) || (x.slug < y.slug ? -1 : 1)); // stronger than every part that could strike by itself, weaker than the great one
    for (const w of walls) {
      const s = { names: [deck, w.deck], turn: 4, slow: !!call.slow, ace: c.slug, wall: w.slug, mine: { hand: [...(card ? ['make'] : []), ...here.slice(n).map((x) => x.slug), ...lie('hand').map((x) => x.slug), ...fee], field: here.slice(0, n).map((x) => (x.m ? { slug: x.slug, ...x.m } : x.slug)), grave: lie('grave').map((x) => x.slug), extra: [c.slug], since: call.since, deck: Array(9).fill('mend'), life: 8000 }, his: { field: [w.slug], grave: lie('prey').map((x) => x.slug), deck: Array(9).fill(w.slug), life: 1e6 } };
      const blow = ways(table(R, cards, s), c.slug, s.slow).blow; if (!blow) continue; s.his.life = blow; // his life is exactly what the first blow of the great one takes
      const r = ways(table(R, cards, s), c.slug, s.slow); if (r.won && !r.other && !r.lost) return { ...s, ...r };
    }
  }
  return null;
}
const quiet = (e) => !e || ['come', 'flip', 'main', 'win'].includes(e.when); // nobody whose own effect gets in the way
// Every way to play this one turn, tried on copies. won: ways that win; other: wins without the great one; lost. The same search checks every stage in the test.
export function acts(d) {
  if (d.ask) return [null, ...d.ask.may].map((z) => ({ a: 'answer', z })); const l = [], seen = new Set();
  for (const c of d.me.hand) { const k = what(c); if (seen.has(k)) continue; seen.add(k);
    if (c.type === 'monster') { if (d.canSummon(c) && !d.cost(c)) l.push({ a: 'summon', id: c.id, hidden: false }, { a: 'summon', id: c.id, hidden: true }); continue; }
    if (d.canSet(c)) l.push({ a: 'set', id: c.id }); if (!d.canPlay(c) || TRAPS.has(c.kind)) continue;
    if (d.aims(c)) for (const z of d.aims(c)) l.push({ a: 'play', id: c.id, z }); else if (d.brings(c.kind)) for (const x of d.makes(c.kind)) l.push({ a: 'play', id: c.id, as: x.id }); else l.push({ a: 'play', id: c.id }); }
  if (R_calls(d)) for (const x of d.calls()) if (x.ok) l.push({ a: 'call', id: x.card.id });
  for (const z of Z) { if (d.canTurn(z)) l.push({ a: 'turn', z }); if (d.canStart(z)) l.push({ a: 'power', z }); if (d.canAttack(z)) for (const t of d.direct(z) ? [null] : Z.filter((q) => d.foe.field[q])) l.push({ a: 'attack', z, t }); }
  return l;
}
const R_calls = (d) => typeof d.call === 'function'; // the ways without a card: { a: 'call', id }, as soon as the rules know it
export const twin = (d) => Object.assign(Object.create(Object.getPrototypeOf(d)), d, JSON.parse(JSON.stringify({ side: d.side, chain: d.chain, ask: d.ask, ...(d.lesson ? { lesson: d.lesson } : {}) })), { minds: d.minds, rnd: () => 0.5 });
const key = (d) => JSON.stringify([d.turn, d.phase, d.winner, d.ask, d.side.map((s) => [s.life, s.summoned, s.hand.map(what).sort(), s.extra.map((c) => c.slug), s.grave.map(what).sort(), s.field.map((m) => m && [m.slug, m.pos, m.hidden, m.attacked, m.turned, m.late]), s.back.map((b) => b?.kind), s.count, s.sky?.length])]);
export function ways(d0, ace, slow = false) { // a call that takes a turn (call.slow) gets one: he does nothing in between
  const seen = new Set([key(d0)]), todo = [[twin(d0), []]], out = { won: 0, other: 0, lost: 0, seen: 0, blow: 0, line: null };
  while (todo.length) { const [d, line] = todo.shift(); out.seen++; for (const a of [...acts(d), ...(slow && d.turn === d0.turn && !d.ask ? [{ a: 'finish' }] : [])]) { const x = twin(d); let ev; try { ev = x.do(a); if (a.a === 'finish') x.do(a); } catch { continue; }
    if (!out.blow && ev.some((e) => e.e === 'battle' && e.p === 0 && e.slug === ace)) out.blow = d.foe.life - x.side[1].life; if (d0.side[1].life > 1e5) { if (out.blow) return out; }
    if (x.winner === 0) { out.won++; out.line ??= [...line, a]; if (!ev.some((e) => e.e === 'battle' && e.slug === ace)) out.other++; } else if (x.winner === 1) out.lost++; else { const k = key(x); if (!seen.has(k)) { seen.add(k); todo.push([x, [...line, a]]); } } } }
  return out;
}

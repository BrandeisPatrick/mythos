// What the pages round the duel say about a deck. Only its one short line is written here (SAY, from docs/STORIES.md); who becomes whom, which spells it holds and how its idea looks as a row of cards is read from the rules
// and from the monsters, so that no page can tell another story than the duel. game/decks.test.js holds all of it against docs/STORIES.md.
import * as rules from './rules.js';
const { NEEDS, LOOPS, RULES, STYLES, buildDeck, spellOf } = rules;

export const SAY = {
  Dragon: 'Rider and dragon become one.', Kitchen: 'Gather, cook, serve.', Clockwork: 'At twelve the bell strikes.', Dino: 'First a won fight, then the meal.', Sports: 'Each turn, draft the one you need.', Myth: 'Two columns carry the rising sun.',
  Trooper: 'Hold out until the third landing.', Racer: 'Two in the slipstream become one.', Garden: 'Planted in spring, a giant by autumn.', Undead: 'Three pupils, and she walks in.', Pixel: 'Match three, and the boss appears.', Fish: 'The big one swallows the small.',
  Bird: 'Two fly up, the condor comes down.', Norse: 'Two beasts wake the dragon ship.', Egypt: 'Break the seal, and it opens its wings.', Starship: 'One scout first, then the whole fleet.', Tech: 'The pieces want to be whole again.', Shadow: 'One shows itself, and all of them come.',
  Magician: 'The ink spills, and it wakes up.', Topology: 'Every loop makes it stronger.', Candy: 'Every guest brings a tier.', Hero: 'One hero, five forms.', Puppet: 'Let them fight each other.',
};
export const WALK = Object.keys(SAY); // from red over gold, green and blue to violet: the order of the wall and of the arrows
export const ROAD = ['Kitchen', 'Sports', 'Dino', 'Racer', 'Norse', 'Garden', 'Bird', 'Fish', 'Candy', 'Clockwork', 'Magician', 'Egypt', 'Shadow', 'Pixel', 'Puppet', 'Trooper', 'Undead', 'Hero', 'Tech', 'Starship', 'Myth', 'Topology', 'Dragon']; // the road of rivals, from below to the top

// Where the monster stands in the wide painting (assets/scenes/), as parts of its width and height. mid: its middle; cut: the middle of the part that a tile shows; up: which part of the height a wide screen shows, 0 the top;
// face: the middle of the head and how much of the height goes into a small square; tone: the colour of the room, for the dark on which words stand; still: letters or dials, so it is never mirrored. Look again when a painting is changed (node tools/ui.mjs only=rivals,choice).
const v = (mid, up, face, tone, more) => ({ mid, up, face, tone, cut: mid, ...more });
export const VIEW = {
  Dragon: v(0.585, 0, [0.67, 0.24, 0.48], '#5b3216'), Kitchen: v(0.6, 0.2, [0.6, 0.47, 0.85], '#604a38'), Clockwork: v(0.6, 0.15, [0.585, 0.48, 0.85], '#7b5837', { still: true }), Dino: v(0.63, 0.05, [0.78, 0.24, 0.5], '#67482c', { cut: 0.68 }), Sports: v(0.62, 0.25, [0.6, 0.24, 0.44], '#4b4340'),
  Myth: v(0.6, 0.15, [0.6, 0.36, 0.62], '#71675a'), Trooper: v(0.58, 0.15, [0.45, 0.42, 0.66], '#5f6248', { cut: 0.52, still: true }), Racer: v(0.6, 0.15, [0.46, 0.56, 0.62], '#1f4c6f', { cut: 0.55 }), Garden: v(0.62, 0.15, [0.73, 0.24, 0.45], '#5f6e4c'), Undead: v(0.6, 0.15, [0.605, 0.26, 0.42], '#2f5a5c'),
  Pixel: v(0.6, 0.2, [0.69, 0.27, 0.5], '#2f2350'), Fish: v(0.66, 0.15, [0.84, 0.36, 0.55], '#445b69'), Bird: v(0.6, 0.05, [0.76, 0.36, 0.5], '#4a5468'), Norse: v(0.6, 0.15, [0.63, 0.46, 0.8], '#565a6c'), Egypt: v(0.6, 0.25, [0.58, 0.5, 0.8], '#3e4b6a'), Starship: v(0.6, 0.2, [0.61, 0.42, 0.7], '#44426d'),
  Tech: v(0.6, 0.02, [0.68, 0.44, 0.5], '#3f1f3c'), Shadow: v(0.6, 0.2, [0.74, 0.42, 0.5], '#2f2e6a'), Magician: v(0.6, 0.2, [0.6, 0.42, 0.7], '#473750'), Topology: v(0.6, 0.15, [0.61, 0.2, 0.42], '#4a5b88'), Candy: v(0.61, 0.03, [0.69, 0.34, 0.48], '#65435a'), Hero: v(0.625, 0.15, [0.615, 0.19, 0.36], '#503c63'), Puppet: v(0.64, 0.15, [0.565, 0.34, 0.5], '#58303f'),
};

const cost = (c) => RULES.tributes(c.level), at = (c) => c.slug, made = (c) => !!NEEDS[c.slug] || LOOPS[c.slug] > 2 || c.role === 'form', less = (big, l) => { const out = [...big]; for (const x of l) { const i = out.indexOf(x); if (i < 0) return null; out.splice(i, 1); } return out; };
const HEIR = { Dino: 'pipraptor', Clockwork: 'cuculore', Sports: 'kickstar' }; // of the small ones the last before a great one: whom he looks like. Where nobody is named it is the strongest
const LAST = ['heliantheon', 'verdantis', 'arcanthe'], last = (c) => !!c.extra || LAST.includes(c.slug); // who stands on the wide painting, in decks with two great ones
// The six of a deck, from the smallest to the greatest.
export const six = (deck, cards) => cards.filter((c) => c.deck === deck).sort((a, b) => (LOOPS[a.slug] ?? 0) - (LOOPS[b.slug] ?? 0) || cost(a) - cost(b) || (b.role === 'token') - (a.role === 'token') || last(a) - last(b) || (HEIR[deck] === a.slug) - (HEIR[deck] === b.slug) || a.atk - b.atk || a.defense - b.defense);
export const ace = (deck, cards) => six(deck, cards).at(-1);

// Decks that live for one ace (STYLES.X.ace): the rules are asked on an empty table what its call still lacks, and once more with each monster there. { need: the row, with: { slug: the row with this one in it } }; null for all others.
// '†' before a slug: it lies in the own graveyard; 'fallen': a monster out of the rival's.
export const plain = (t) => t.replace('†', '');
const known = new WeakMap();
function called(deck, cards) {
  if (!STYLES[deck].ace || !rules.CALL) return null; if (!known.has(cards)) known.set(cards, {}); const memo = known.get(cards); if (memo[deck]) return memo[deck];
  const kind = rules.LIKE?.[deck] ?? deck, own = cards.filter((c) => c.deck === deck), pile = buildDeck(own, kind), folk = own.filter((c) => !rules.isAce(c)), lies = (c, id) => ({ ...c, id, type: 'monster' });
  const lacks = ({ field, grave = [], foe = [] } = {}) => {
    const d = new rules.Duel(cards, pile, pile, 1, [kind, kind]); for (const s of d.side) { s.hand = []; s.grave = []; } d.side[0].grave = grave.map((c, i) => lies(c, 800 + i)); d.side[1].grave = foe.map((c, i) => lies(c, 900 + i));
    if (field) d.side[0].field[0] = { id: 700, slug: field.slug, pos: 'atk', hidden: false, attacked: false, turned: true, plus: 0, guard: 0, leaf: 1, ...(field.role === 'token' ? { token: true } : {}) }; return d.calls(0)[0].missing;
  };
  const need = lacks(), prey = need.length - lacks({ foe: folk }).length, yard = lacks({ grave: folk }).length < need.length, tell = (l) => l.map((s, i) => (i >= l.length - prey ? 'fallen' : yard ? `†${s}` : s)) /* who eats comes first, the prey last */, by = Object.fromEntries(own.map((c) => [c.slug, c])), out = { need: tell(need), with: {} };
  for (const c of folk) {
    const l = lacks(yard ? { grave: [c] } : { field: c }), i = STYLES[deck].n === 12 ? need.findIndex((s) => by[s].level === c.level) : -1; // the clock counts to twelve over several turns: there a gear of the same level takes the place
    if (l.length < need.length) out.with[c.slug] = [`${yard ? '†' : ''}${c.slug}`, ...tell(l)]; else if (i >= 0) out.with[c.slug] = need.map((s, k) => (k === i ? c.slug : s));
  }
  return (memo[deck] = out);
}

// Who becomes whom: [{ from: [slug], to: [slug] }]. All of `from` together lead to each of `to`; many: how many of them it takes, where that is not simply one of each.
export function joins(deck, cards) {
  const l = six(deck, cards), form = l.filter((c) => c.role === 'form'), out = [], one = called(deck, cards); if (one) return [{ from: l.map(at).filter((s) => one.with[s]), to: [STYLES[deck].ace], many: one.need.length }]; // whoever can take part, and the ace
  if (form.length) return [{ from: l.filter((c) => c.role !== 'form').map(at), to: form.map(at) }]; // one hero, his forms
  if (LOOPS[l[0].slug]) { // two that lie side by side tie into one: their loops add up
    for (const c of l.filter(made)) { const n = LOOPS[c.slug], two = l.flatMap((a) => l.map((b) => [a, b])).filter(([a, b]) => a !== b && LOOPS[a.slug] < LOOPS[b.slug] && LOOPS[a.slug] + LOOPS[b.slug] === n).sort((x, y) => LOOPS[x[1].slug] - LOOPS[y[1].slug])[0]; if (two) out.push({ from: two.map(at), to: [c.slug] }); }
    return out;
  }
  for (const c of l) if (NEEDS[c.slug]?.every((x) => l.some((y) => y.slug === x))) { // made of certain ones; the smaller dish that lies in the greater goes in whole
    const need = NEEDS[c.slug], part = l.filter((x) => x !== c && NEEDS[x.slug] && less(need, NEEDS[x.slug])).sort((a, b) => NEEDS[b.slug].length - NEEDS[a.slug].length)[0]; out.push({ from: [...new Set(part ? [part.slug, ...less(need, NEEDS[part.slug])] : need)], to: [c.slug] });
  }
  if (out.length) return out;
  const small = l.filter((c) => !cost(c) && c.role !== 'token'), pupils = l.filter((c) => c.role === 'token'), great = l.filter(cost).map(at); if (pupils.length > 1) return [{ from: pupils.map(at), to: great, many: STYLES[deck].n }]; // a school: when enough pupils stand, the headmistress walks in
  return [{ from: small.map(at), to: great, many: 2 }]; // small ones are given up for a great one
}

// The idea of a deck as a row of cards: slugs, '+' (together), '>' (become), 'make' (the deck's own card that does it, STYLES.X.make).
export function rule(deck, cards) {
  const l = six(deck, cards), by = Object.fromEntries(l.map((c) => [c.slug, c])), all = joins(deck, cards), S = STYLES[deck], call = S.make ? ['+', 'make'] : [], plus = (x) => x.flatMap((s, i) => (i ? ['+', s] : [s])), one = called(deck, cards); if (one) return [...plus(one.need), ...call, '>', S.ace];
  const j = all.filter((x) => x.from.every((s) => !made(by[s]))).at(-1); if (made(by[j.to[0]])) return [...plus(j.from), ...call, '>', j.to.at(-1)];
  const last = j.to.findLast((s) => cost(by[s]) > 1 && by[s].role !== 'fusion'); // the greatest that really asks for two
  if (['Growing up', 'Growth'].includes(S.way)) return [j.from.at(-1), '>', j.to[0], '>', last]; // these grow from one size to the next
  const n = S.way === 'Parts' ? S.n : j.many; return [...plus(j.from.length >= n ? j.from.slice(-n) : Array.from({ length: n }, (_, i) => j.from[i % j.from.length])), ...call, '>', last];
}

// What one card has to do with others, as such a row: how a great one comes, or where a small one leads. null: nothing worth a row.
export function kin(deck, slug, cards) {
  const one = called(deck, cards); if (one) return slug === STYLES[deck].ace ? rule(deck, cards) : one.with[slug] ? [...one.with[slug].flatMap((s, i) => (i ? ['+', s] : [s])), ...(STYLES[deck].make ? ['+', 'make'] : []), '>', STYLES[deck].ace] : null;
  const all = joins(deck, cards), by = all.find((j) => j.to.includes(slug)) ?? all.find((j) => j.from.includes(slug)); if (!by) return null;
  const to = by.to.includes(slug) ? slug : by.from.length + by.to.length > 5 || by.to.length > 1 ? by.to.at(slug === by.from.at(-1) ? 0 : -1) : by.to[0], c = cards.find((x) => x.slug === to), n = by.many ? (cost(c) > 1 || by.many > 2 ? by.many : 1) : 0;
  const rest = by.from.filter((s) => s !== slug), from = !n ? by.from : to === slug ? Array.from({ length: n }, (_, i) => by.from.at(-n + i) ?? by.from[i % by.from.length]) : [slug, ...Array.from({ length: n - 1 }, (_, i) => rest.at(-1 - (i % rest.length)) ?? slug)];
  return [...from.flatMap((s, i) => (i ? ['+', s] : [s])), ...(STYLES[deck].make ? ['+', 'make'] : []), '>', to];
}

// Its kinds of spell, its own first, with how many there are of each.
const OWN = ['way', 'make', 'sign', 'field'];
export function pack(deck, cards) {
  const n = new Map(), style = rules.LIKE?.[deck] ?? deck; for (const c of buildDeck(cards.filter((c) => c.deck === deck), style)) if (c.type === 'spell') n.set(c.kind, (n.get(c.kind) ?? 0) + 1);
  return [...n].sort(([a, x], [b, y]) => (OWN.includes(a) ? OWN.indexOf(a) : 9) - (OWN.includes(b) ? OWN.indexOf(b) : 9) || y - x).map(([kind, many]) => ({ ...spellOf(kind, deck), kind, many, own: OWN.includes(kind) }));
}

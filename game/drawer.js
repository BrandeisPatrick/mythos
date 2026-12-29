// What it costs to call somebody, one card after the other, for the drawer (?drawer=1, table.js) and its tests. Nothing here changes a duel, and nothing here decides what is allowed:
// every price that is offered has been put to Duel.recipe first.
import { CALL, STYLES, NEEDS, LOOPS } from './rules.js';

// One who pays: { z } a zone of yours, { id } a card of your hand or of a graveyard.
export const nameOf = (y) => (y.z !== undefined ? `z${y.z}` : `i${y.id}`);
const has = (l, y) => l.some((q) => nameOf(q) === nameOf(y)), whole = (l, k) => l.length === k.length && k.every((y) => has(l, y)), within = (l, k) => k.every((y) => has(l, y));
const yardOf = (d, p) => ({ Egypt: p, Dino: 1 - p })[d.side[p].style]; // whose fallen pay

// Everybody who could pay for this one, and what each is worth: the dots he fills.
//   prices: every whole price, a list of lists; total: how many dots; worth(y): how many of them he fills; yard: whose graveyard is asked
// Two equal cards of the hand are one choice: the first of them goes first, or whichever the player has touched (first: their ids).
export function bill(d, card, tool = null, p = d.player, first = []) {
  const s = d.side[p], c = d.info(card), way = CALL[STYLES[s.style].call], fusion = STYLES[s.style].call === 'fusion', yard = yardOf(d, p), hand = s.hand.filter((x) => x !== tool), prices = [];
  const table = s.field.flatMap((m, z) => (m ? [{ z, slug: m.slug, in: (m.of ?? [m]).map((x) => x.slug) }] : [])), held = hand.filter((x) => x.slug).map((x) => ({ id: x.id, slug: x.slug, in: [x.slug] }));
  const fallen = yard === undefined ? [] : d.side[yard].grave.filter((x) => x.slug).map((x) => ({ id: x.id, slug: x.slug, in: [x.slug] }));
  const early = (l) => l.sort((a, b) => (first.indexOf(b.id) >= 0) - (first.indexOf(a.id) >= 0)); early(held); early(fallen);
  const plain = ({ z, id }) => (z === undefined ? { id } : { z }), right = (l, z) => d.recipe(card, z, p, l.map(plain)).ok, slugOf = new Map([...table, ...held, ...fallen].map((x) => [nameOf(x), x]));
  if (c.role === 'form') { // the hero who changes, and what else goes with it
    const give = d.asks(card) ? hand : null;
    for (const x of table) if (d.recipe(card, x.z, p).ok && d.recipe(card, x.z, p).of[0]?.z === x.z) if (give) for (const g of give) prices.push([{ z: x.z }, { id: g.id }]); else prices.push([{ z: x.z }]);
    return { prices, total: give ? 2 : 1, worth: () => 1, yard };
  }
  const l = [...table, ...held, ...fallen], twin = (i) => l[i].id !== undefined && l.findIndex((x) => x.id !== undefined && x.slug === l[i].slug && fallen.includes(x) === fallen.includes(l[i])); // the first card like this one
  const loops = fusion && LOOPS[c.slug], need = fusion && !loops ? NEEDS[c.slug] ?? c.needs : null, most = loops || (need ? need.length : 3);
  const walk = (from, got, left, skipped) => { // left: the names or loops that are still missing
    if (got.length && (loops ? left === 0 : need ? !left.length : right(got))) { if (right(got)) prices.push(got.map(plain)); return; }
    if (got.length >= most) return;
    for (let i = from; i < l.length; i++) {
      const x = l[i], t = twin(i), like = x.id === undefined ? null : `${t}`; if (like !== null && skipped.has(like)) continue; let rest = null;
      if (loops) { rest = left - LOOPS[x.slug]; if (!(rest >= 0) || LOOPS[x.slug] >= loops) continue; }
      if (need) { rest = [...left]; if (x.in.length >= need.length || !x.in.every((slug) => { const k = rest.indexOf(slug); return k >= 0 && rest.splice(k, 1); })) continue; }
      walk(i + 1, [...got, x], rest, skipped); if (like !== null) skipped = new Set([...skipped, like]);
    }
  };
  if (way) walk(0, [], loops || need || null, new Set());
  const total = loops || (need ? need.length : Math.max(1, prices[0]?.length ?? d.recipe(card, undefined, p, undefined).of.length + d.recipe(card, undefined, p, undefined).missing.length));
  return { prices, total, worth: (y) => { const x = slugOf.get(nameOf(y)); return !x ? 1 : loops ? LOOPS[x.slug] : need ? x.in.length : 1; }, yard };
}

// Where the choice stands. chosen: whom the player has touched. paid: they and everybody for whom there is no other; may: who could still be added; swap: who could only take the place of somebody; full: it is enough; sure: who pays in any case.
export function stand({ prices, total, worth }, chosen = []) {
  const open = prices.filter((l) => within(l, chosen)), common = (k) => (k.length ? k[0].filter((y) => k.every((l) => has(l, y))) : []), paid = common(open), sure = common(prices);
  const others = (k) => k.flat().filter((y, i, l) => !has(paid, y) && l.findIndex((q) => nameOf(q) === nameOf(y)) === i), full = prices.some((l) => whole(l, paid)), may = full ? [] : others(open);
  return { paid, may, swap: others(prices).filter((y) => !has(may, y)), sure, full, count: Math.min(total, paid.reduce((n, y) => n + worth(y), 0)), total };
}
// Somebody was touched: he pays, or no longer. If there is no place for him, as few as possible make room, first whoever was touched longest ago.
export function touch(b, chosen, y) {
  const now = stand(b, chosen);
  if (has(chosen, y)) return chosen.filter((q) => nameOf(q) !== nameOf(y));
  if (has(now.paid, y)) return has(now.sure, y) ? chosen : chosen.slice(0, -1); // nobody else could stand in for him, or he only follows from the one before
  if (!has(now.may, y) && !has(now.swap, y)) return chosen;
  const fits = (k) => b.prices.some((l) => within(l, k)), least = (k, n, from = 0) => { if (!n) return fits([...k, y]) ? k : null; for (let i = from; i <= k.length - n; i++) { const l = least(k.filter((_, j) => j !== i), n - 1, i); if (l) return l; } return null; }; // as few as possible make room
  for (let n = 0; n <= chosen.length; n++) { const l = least(chosen, n); if (l) return [...l, y]; } return chosen;
}

// Why it cannot be called, in three words at most. The long answer is that of why.js.
const some = (n, one, many) => `${n} ${n > 1 ? many : one} missing`, WORD = { Fish: ['shark', 'sharks'], Candy: ['cake', 'cakes'], Tech: ['machine', 'machines'], Pixel: ['monster', 'monsters'], Arcade: ['monster', 'monsters'], Puppet: ['puppet', 'puppets'], Trooper: ['soldier', 'soldiers'], Undead: ['pupil', 'pupils'], Bird: ['bird', 'birds'], Racer: ['racer', 'racers'], Sports: ['player', 'players'], Starship: ['ship', 'ships'], Shadow: ['spirit', 'spirits'], Magician: ['ink', 'ink'], Norse: ['beast', 'beasts'], Myth: ['statue', 'statues'] };
export function hindrance(d, x, tool, p = d.player) {
  const s = d.side[p], c = d.info(x.card), { make } = STYLES[s.style], first = (slug) => d.cards[slug].name.split(',')[0], n = x.missing.length;
  if (x.why === 'turn') return 'Wait one turn'; if (x.why === 'one') return 'Stands there already'; if (x.why === 'barred') return 'Face-down only now';
  if (make && !tool) return `No ${make.name}`;
  if (n) {
    if (c.role === 'form') return 'No hero there'; if (LOOPS[c.slug] && s.style === 'Topology') { const k = x.missing.reduce((o, slug) => o + LOOPS[slug], 0); return some(k, 'loop', 'loops'); }
    if (NEEDS[c.slug]) return n > 1 ? `${n} cards missing` : `${first(x.missing[0])} missing`;
    if (s.style === 'Clockwork') return s.pulled ? 'Once a turn' : 'Not twelve yet'; if (s.style === 'Garden') return 'Nothing blooms yet'; if (s.style === 'Egypt') return `${n} more fallen`;
    if (s.style === 'Dino') return s.field.some((m) => m && !m.token) ? 'No prey yet' : 'No dinosaur there';
    return some(n, ...(WORD[s.style] ?? ['card', 'cards']));
  }
  if (x.why) return 'No free place'; if (s.life <= d.fee(x.card)) return 'Too little life'; if (d.asks(x.card) && s.hand.length < 2) return 'One card short'; return '';
}

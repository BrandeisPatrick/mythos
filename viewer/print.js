// What is printed on a card, and where. The blank card is a Blender model (blender/press.py), its measures stand in measure.js.
// The page (look.js) and the table (game/cards.js) print from here, so that a card is the same one in both.
import { W, H, BOW, GRID, CELL, INK, PLATE, PLACE } from './measure.js';
import { EFFECTS, effectText } from '../game/effects.js';
export { W, H, INK, PLATE };

const BEAST = ['plain', 'effect', 'boss', 'fused'], RICH = ['boss', 'fused', 'sign', 'way']; // RICH: foil in the window, gold on the frame
export const rich = (kind) => RICH.includes(kind), beast = (kind) => BEAST.includes(kind), file = (kind, small) => `assets/cards/${kind}${small ? '_s' : ''}.webp`;
export const place = (kind, small) => PLACE[kind][small ? 1 : 0];

// Every card has its number, as in a printed set: the first letters of the deck and its place there, by level.
const numbers = new Map(), SPELL = ['equip', 'smite', 'mend', 'burn', 'draw', 'revive', 'hush', 'gale', 'mirror', 'pit', 'deny', 'dusk', 'bolt'], LINE = { field: 'Ground', equip: 'Equip', sign: 'Signature', way: 'Power', trap: 'Trap', spell: 'Spell', make: 'Change' };
export function number(cards) { const n = {}; for (const c of [...cards].sort((a, b) => a.level - b.level || (a.slug < b.slug ? -1 : 1))) { n[c.deck] = (n[c.deck] ?? 0) + 1; numbers.set(c.slug, `${c.deck.slice(0, 3).toUpperCase()} ${String(n[c.deck]).padStart(3, '0')}`); } }

// x: a monster as in index.json, or a spell { kind, name, deck, trap, text }.
export function facts(x) {
  if (x.slug) {
    const able = !!EFFECTS[x.slug], kind = x.extra ? 'fused' : x.level >= 7 ? 'boss' : able ? 'effect' : 'plain';
    return { kind, name: x.name.split(',')[0], sign: x.attribute, line: x.type, sort: x.extra ? { form: 'Form', recipe: 'Recipe' }[x.role] ?? 'Fusion' : able ? 'Effect' : '', deck: x.deck, no: numbers.get(x.slug) ?? '', crest: x.deck, stamp: x.extra ? 'fused' : x.level >= 7 ? 'boss' : x.level >= 5 ? 'medium' : 'small', gilt: x.level >= 5, text: able ? effectText(x.slug, x.role) : x.lore?.match(/^.*?[.!?](?= |$)/)?.[0] ?? '', tale: !able };
  }
  const kind = x.trap ? 'trap' : ['field', 'equip', 'sign', 'way'].includes(x.kind) ? x.kind : 'spell', own = ['field', 'sign', 'way', 'make'].includes(x.kind);
  return { kind, name: x.name, sign: kind, line: LINE[x.kind === 'make' ? 'make' : kind], deck: own ? x.deck : '', crest: x.deck, no: own ? `${x.deck.slice(0, 3).toUpperCase()} ${{ field: '021', sign: '022', way: '023', make: '024' }[x.kind]}` : `SPL ${String(SPELL.indexOf(x.kind) + 1).padStart(3, '0')}`, stamp: kind === 'way' || kind === 'sign' ? 'boss' : kind === 'field' ? 'medium' : 'small', gilt: false, text: x.text ?? '' };
}

// The stones of the level follow the bow of the window: four plain ones, then golden ones in pairs. Every group of gold costs a tribute. side: a great monster's head needs the middle, so they are smaller and slide to the left (-1) or the right (1), as tools/pack.py found in its picture. -> [x, y, radius, gold]
export function stones(level, kind, small, side = 0) {
  const b = place(kind, small), r = b.level[0] * (side ? 0.8 : 1), off = b.level[1], [x0, , x1, y1] = b.win, w = (x1 - x0) / 2, R = (w * w + BOW * BOW) / (2 * BOW), far = R + off, step = (r * 2.08) / far, at = []; let t = 0;
  for (let i = 0; i < level; i++) { if (i === 4 || i === 6) t += step * 0.42; at.push(t); t += step; }
  const slide = side * Math.max(0, Math.asin((w - r * 1.2) / far) - at.at(-1) / 2); return at.map((a, i) => { const q = a - at.at(-1) / 2 + slide; return [(x0 + x1) / 2 + far * Math.sin(q), y1 - R + far * Math.cos(q), r, i > 3]; });
}
export const cell = (name) => { const i = CELL.indexOf(name); return [i % GRID[0], Math.floor(i / GRID[0])]; };

// Where a great monster steps out of its window: over the frame to the edge of the print, but under the bar with the name.
export const stage = (kind, small) => { const b = place(kind, small); return [b.win[0] - 0.12, b.win[1], b.win[2] + 0.12, b.head[1] + 0.02]; };
// Where the picture of a monster lies in there: standing on the floor, a wide one a little closer, but whole: only the tips of wings and tails may leave the window. -> [left, bottom, right, top]
export function figure(near, iw, ih, kind, small) {
  const box = rich(kind) ? stage(kind, small) : place(kind, small).win, [l, b, r, t] = box, [want, at] = near ?? [1, 0.5], far = Math.min(1.18, want), z = rich(kind) ? 1 + (far - 1) * 0.6 : far, s = Math.min((r - l) / iw, (t - b - 0.06) / ih) * z, w = iw * s, h = ih * s, over = Math.max(0, (w - (r - l)) / 2);
  const x = (l + r) / 2 + (w > r - l ? Math.min(over, Math.max(-over, (0.5 - at) * w)) : 0), low = h > t - b ? t - h - 0.02 : b - 0.02; return [x - w / 2, low, x + w / 2, low + h];
}

// The lower part of a small card. A spell: its word, a rule, and the sentence in small print; a monster: its word, or, when it simply fights, its tale.
export const rule = (kind) => (kind === 'trap' ? -3.02 : -2.9), textBox = (kind) => { const [l, b, r, t] = place(kind, false).text; return [l, b, r, t - (kind === 'trap' ? 0.2 : 0)]; };
export function lower(kind) { const RULE = rule(kind); const [l, b, r, t] = place(kind, true).text; return beast(kind) ? { word: [l + 0.2, b, r - 0.2, t], fine: [l + 0.24, b + 0.03, r - 0.24, t - 0.03] } : { word: [l + 0.2, RULE + 0.02, r - 0.2, t - (kind === 'trap' ? 0.28 : 0.08)], fine: [l + 0.26, b + 0.1, r - 0.26, RULE - 0.05] }; }
// A sentence as it is printed: the moment it speaks of and its numbers stand out. -> [{ t, b }]
const STRONG = /((?:[+−-]?\d[\d,.]*\d|\d)(?: (?:ATK and DEF|ATK|DEF|life|runes?|cards?))?|ATK and DEF|ATK|DEF)/;
export function runs(text) { const m = text.match(/^((?:When|Once|While|If|Instead|At|After|Set it)[^.:]{0,70}[:.])\s+(.+)$/s), l = m ? [{ t: `${m[1]} `, b: true, head: true }] : []; for (const [i, t] of (m ? m[2] : text).split(STRONG).entries()) if (t) l.push({ t, b: i % 2 === 1 }); return l; }

// How large the name and the sentence may be, in units of the card.
export const nameSize = (name, kind, small) => { const b = place(kind, small).name, wide = b[2] - b[0], two = small && name.length > 13; return two ? Math.min(0.46, (wide * 1.75) / Math.max(...split(name).map((q) => q.length))) : Math.min(small ? 0.66 : 0.52, (wide * 1.66) / name.length); };
export const split = (name) => { if (name.length <= 13) return [name]; const w = name.split(' '); let best = [name], d = 99; for (let i = 1; i < w.length; i++) { const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(...l.map((q) => q.length)); if (m < d) { d = m; best = l; } } return best; };
export const textSize = (text, kind) => { const b = textBox(kind); return fit(text, b[2] - b[0] - 0.5, b[3] - b[1] - 0.32, beast(kind) ? 0.33 : 0.37); };
export const fineSize = (text, kind) => { const b = lower(kind).fine; return fit(text, b[2] - b[0], beast(kind) ? 0.68 : b[3] - b[1], beast(kind) ? 0.29 : 0.28); }; // under a monster two lines at most
const fit = (text, w, h, f) => { while (f > 0.16 && Math.ceil((text.length * 0.43 * f * 1.07) / w) * 1.1 * f > h) f -= 0.005; return f; };

// The same places as a style sheet: percent of the card for every part, twice, for reading and for the hand.
const PART = { head: '.head', name: '.name', sign: '.elt', win: '.win', band: '.band', text: ':is(.fx,.say,.water)', nums: '.nums', foot: '.foot', crest: '.crest' }, pc = (x) => `${+(x * 100).toFixed(2)}%`;
const box = ([l, b, r, t]) => `left:${pc((l + W / 2) / W)};top:${pc((H / 2 - t) / H)};width:${pc((r - l) / W)};height:${pc((t - b) / H)}`, wide = ([l, b, r, t], d) => [l - d, b - d, r + d, t + d], round = ([x, y, r]) => box([x - r, y - r, x + r, y + r]);
function rules(small) {
  const by = new Map(), add = (css, sel) => { if (!by.has(css)) by.set(css, []); by.get(css).push(sel); };
  for (const k of Object.keys(PLACE)) {
    const b = place(k, small); add(`background-image:url(${new URL(file(k, small), document.baseURI)})`, `.card.${k} .frame`);
    for (const [n, sel] of Object.entries(PART)) if (b[n]) add(n === 'sign' || n === 'crest' ? round(b[n]) : box(n === 'win' || n === 'band' ? wide(b[n], n === 'win' ? 0.06 : 0.03) : b[n]), `.card.${k} ${sel}`);
    if (!small && k === 'trap') add(box(textBox(k)), `.card.${k} .say`);
    if (beast(k) && rich(k)) add(box(stage(k, small)), `.card.${k} .step`);
    if (small) { const o = lower(k); add(box(o.word), `.card.${k} .brief`); add(box(o.fine), `.card.${k} .fine`); if (!beast(k)) add(box([-1.9, rule(k) - 0.05, 1.9, rule(k) + 0.05]), `.card.${k} .rule`); }
  }
  for (let n = 1; n < 10; n++) stones(n, 'effect', small).forEach((s, i) => add(round(s), `.card.lv${n} .st${i}`));
  for (const side of [-1, 1]) for (let n = 5; n < 10; n++) stones(n, 'boss', small, side).forEach((s, i) => add(round(s), `.card.lv${n}.side${side} .st${i}`));
  return [...by].map(([css, l]) => `${l.join()}{${css}}`).join('\n');
}
export function dress() { // once for the page
  if (document.getElementById('print')) return; const e = document.createElement('style'); e.id = 'print';
  e.textContent = `@layer print{${rules(false)}
.card .gem{background-image:url(${new URL('assets/cards/signs.webp', document.baseURI)});background-size:${GRID[0] * 100}% ${GRID[1] * 100}%}
${CELL.map((n) => { const [x, y] = cell(n); return `.gem.${n}{background-position:${pc(x / (GRID[0] - 1))} ${pc(y / (GRID[1] - 1))}}`; }).join('\n')}
@container card (max-width:170px){${rules(true)}}}`;
  document.head.append(e);
}

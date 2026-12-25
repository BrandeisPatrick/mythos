// What is printed on a card, for the page (look.js, cards.css) and for the 3D table (game/cards.js) alike.
// There are two kinds of card and nothing to decode: the picture fills it. A monster has a golden frame, on a red label its attack, on a blue one its defence,
// and a coin with the number of monsters it costs; a spell has a green frame. What a card does stands beside it in a plain sentence when it is touched.
import { pt } from '../game/points.js';
export const W = 5.9, H = 8.6; // the blank card: a slab from blender/press.py
export const RIM = { monster: '#e3b659', spell: '#43b59c' }; // the frame: one flat colour for each of the two kinds
export const EDGE = 2.7, ROUND = 3.6; // how wide the frame is and how round the picture, in hundredths of the card's width
export const BADGE = { atk: '#d9443c', def: '#3a6fd0' }, LINE = '#ffffff'; // the two labels on the lower edge: red the attack, blue the defence
export const cost = (c) => (c.extra ? 0 : c.level >= 7 ? 2 : c.level >= 5 ? 1 : 0); // so many of your monsters are given up for it
// c: a monster as in index.json, or a spell { kind, name, deck }
export const facts = (c) => (c.slug ? { kind: 'monster', name: c.name.split(',')[0], cost: cost(c), atk: pt(c.atk), def: pt(c.defense) } : { kind: 'spell', name: c.name, cost: 0 });
// A long name stands in two lines. size: hundredths of the card's width, so that the longest one fits
export function title(name) {
  let rows = [name]; const w = name.split(' ');
  if (name.length > 15) for (let i = 1, d = 99; i < w.length; i++) { const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(...l.map((q) => q.length)); if (m < d) { d = m; rows = l; } }
  return { rows, size: Math.min(rows.length > 1 ? 10.6 : 12.4, 158 / Math.max(...rows.map((r) => r.length))) };
}

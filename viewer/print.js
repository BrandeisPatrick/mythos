// What is printed on a card, for the page (look.js, cards.css) and for the 3D table (game/cards.js) alike.
// There are two kinds of card and nothing to decode: the picture fills it. A monster has a golden frame, on a red label its attack, on a blue one its defence,
// and a coin with the number of monsters it costs; a spell has a green frame. What a card does stands beside it in a plain sentence when it is touched.
import { pt } from '../game/points.js';
import { LOOPS, STYLES } from '../game/rules.js';
export const W = 5.9, H = 8.6; // the blank card: a slab from blender/press.py
export const RIM = { monster: '#e3b659', spell: '#43b59c' }; // the frame: one flat colour for each of the two kinds
// The third edge: the card that calls the great ones of a deck and those who wait for it look alike, so that the first hand already shows what kind of deck this is. One line for each way of calling (STYLES.X.call in game/rules.js): its colour, its sign (viewer/icons.css) and its word, which stands once, small, on the card that calls.
// line and fill: the sign itself on a field of 24, for the canvas and for tools/icons.mjs. Two that run together into one, upwards.
export const CALLING = {
  fusion: { rim: '#8a5cf0', word: 'Fusion', sign: 'fuse', line: 'M5.4 18.6C5.4 13.200 12 14 12 6M18.6 18.6C18.6 13.200 12 14 12 6M7.900 7.500L12 3.400l4.100 4.100', fill: 'M2.200 18.6a3.200 3.200 0 1 0 6.400 0 3.200 3.200 0 1 0-6.400 0zM15.4 18.6a3.200 3.200 0 1 0 6.400 0 3.200 3.200 0 1 0-6.400 0z' },
};
export const callOf = (c) => CALLING[c.slug ? (c.extra || LOOPS[c.slug] > 3) && STYLES[c.deck]?.call : c.kind === 'make' && STYLES[c.deck]?.call]; // of a monster as in index.json or of a spell { kind, name, deck }
export const EDGE = 2.7, ROUND = 3.6; // how wide the frame is and how round the picture, in hundredths of the card's width
export const BADGE = { atk: '#d9443c', def: '#3a6fd0' }, LINE = '#ffffff'; // the two labels on the lower edge: red the attack, blue the defence
export const cost = (c) => (c.extra ? 0 : c.level >= 7 ? 2 : c.level >= 5 ? 1 : 0); // so many of your monsters are given up for it
// c: a monster as in index.json, or a spell { kind, name, deck }
export const facts = (c) => (c.slug ? { kind: 'monster', name: c.name.split(',')[0], cost: callOf(c) ? 0 : cost(c), atk: pt(c.atk), def: pt(c.defense), call: callOf(c) } : { kind: 'spell', name: c.name, cost: 0, call: callOf(c) });
// A long name stands in two lines. size: hundredths of the card's width, so that the longest one fits
export function title(name) {
  let rows = [name]; const w = name.split(' ');
  if (name.length > 15) for (let i = 1, d = 99; i < w.length; i++) { const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(...l.map((q) => q.length)); if (m < d) { d = m; rows = l; } }
  return { rows, size: Math.min(rows.length > 1 ? 10.6 : 12.4, 158 / Math.max(...rows.map((r) => r.length))) };
}

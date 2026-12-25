// What is printed on a card, for the page (look.js, cards.css) and for the 3D table (game/cards.js) alike.
// There are two kinds of card and nothing to decode: the picture fills it. A monster has a golden frame, on a red star its attack, on a blue shield its defence,
// and a coin with the number of monsters it costs; a spell has a green frame. What a card does stands beside it in a plain sentence when it is touched.
import { pt } from '../game/points.js';
export const W = 5.9, H = 8.6; // the blank card: a slab from blender/press.py
export const RIM = { monster: ['#f3dfae', '#b98a3e', '#6f4a1c', '#e6c67e', '#8a6028', '#f0d596', '#7a5220'], spell: ['#c9fff1', '#36a68e', '#0f4f47', '#8be8d3', '#1c6a5e', '#aef5e5', '#0f5048'] }, AT = [0, 0.14, 0.3, 0.46, 0.62, 0.8, 1]; // the metal of the frame, from corner to corner
export const EDGE = 2.7, ROUND = 3.6; // how wide the frame is and how round the picture, in hundredths of the card's width
const star = Array.from({ length: 16 }, (_, i) => { const r = i % 2 ? 39 : 48, a = (i * Math.PI) / 8; return `${(50 + r * Math.sin(a)).toFixed(1)} ${(50 - r * Math.cos(a)).toFixed(1)}`; }).join('L');
export const BADGE = { atk: [`M${star}Z`, '#ff6b4a', '#a51b14'], def: ['M50 4C63 11 77 13 93 11V50C93 73 73 88 50 97 27 88 7 73 7 50V11C23 13 37 11 50 4Z', '#5b9bff', '#1b3f9e'] }, GOLD = '#f3dfae';
export const cost = (c) => (c.extra ? 0 : c.level >= 7 ? 2 : c.level >= 5 ? 1 : 0); // so many of your monsters are given up for it
// c: a monster as in index.json, or a spell { kind, name, deck }
export const facts = (c) => (c.slug ? { kind: 'monster', name: c.name.split(',')[0], cost: cost(c), atk: pt(c.atk), def: pt(c.defense) } : { kind: 'spell', name: c.name, cost: 0 });
// A long name stands in two lines. size: hundredths of the card's width, so that the longest one fits
export function title(name) {
  let rows = [name]; const w = name.split(' ');
  if (name.length > 15) for (let i = 1, d = 99; i < w.length; i++) { const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(...l.map((q) => q.length)); if (m < d) { d = m; rows = l; } }
  return { rows, size: Math.min(rows.length > 1 ? 10.6 : 12.4, 158 / Math.max(...rows.map((r) => r.length))) };
}

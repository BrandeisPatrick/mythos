import { monsterSigns, spellSigns } from './signs.js';
// Shared by the game and the arena page: card frames and the card picture itself.
export const ELEMENT = { // the two background colours behind the art
  FIRE: ['#ffb35c', '#7a1a1c'], DARK: ['#c9a4f5', '#2c1a4f'], LIGHT: ['#fff6d0', '#c98f2a'],
  EARTH: ['#e9cf9a', '#5c3a1e'], WATER: ['#a8e8ef', '#123f6b'], WIND: ['#d8f5a8', '#1b5a45'], THUNDER: ['#fff3a0', '#2f3a94'],
};
export const DECK = { // the archetype's one main colour (as in blender/BRIEFS.md), text on it, its home ground
  Dragon: ['#c8302c', '#fff', 'Caldera Nest'], Magician: ['#7a45c8', '#fff', 'Tower of Hours'], Fish: ['#1f63c4', '#fff', 'Drowned Reef'],
  Tech: ['#15171c', '#fff', 'Orbital Dock'], Sports: ['#f47b20', '#1b0f14', 'Floodlit Stadium'], Myth: ['#e0a92e', '#1b0f14', 'Temple Steps'],
  Undead: ['#3f9ea6', '#1b0f14', 'Lantern Graveyard'], Garden: ['#5aa62e', '#1b0f14', 'Glass Garden'], Dino: ['#8d4f2a', '#fff', 'Fossil Canyon'], Shadow: ['#2f2d66', '#fff', 'Moonlit Rooftops'],
  Candy: ['#ff9fc8', '#1b0f14', 'Sugar Palace'], Clockwork: ['#c8744e', '#1b0f14', 'Steam Terminus'], Arcade: ['#35d0f2', '#1b0f14', 'Last Level'],
  Racer: ['#c6e61e', '#1b0f14', 'Midnight Circuit'], Band: ['#e6207e', '#fff', 'Main Stage'], Western: ['#e6cfa0', '#1b0f14', 'Last Mile'],
};
export const FACE = { cindermaw: [78, 12], gridrhino: [14, 12], solhart: [50, 48], uppercroc: [80, 0], ignis07: [50, 30] }; // which part of the picture to show, in % across and down, when it is cropped
export const HEAD = { tricoryx: [42, 27, 3], bibliarch: [42, 30, 2.6], thalgrim: [52, 22, 2.6], tyrannode: [36, 16, 2.6], uppercroc: [65, 23, 2.4], anubrax: [50, 28, 3], charonyx: [48, 19, 3], sylvagrand: [46, 32, 2.2], spinarok: [33, 45, 2.4], onibara: [73, 29, 2.6] }; // where a boss's head is in its picture (% across, % down) and how much to enlarge it, for the name plate
export const GROUNDS = ['arena', 'dragon', 'magician', 'fish', 'myth', 'undead', 'garden', 'dino', 'shadow', 'tech', 'sports', 'clockwork', 'candy', 'arcade']; // battlegrounds that are finished (blender/ground.py); a deck without one fights in the arena
export const BASE = 'assets/monsters/', SPELLART = 'assets/spells/';
export const scene = (deck, ace) => { const n = deck.toLowerCase(); return `assets/cards/bg_${GROUNDS.includes(n) ? n : 'arena'}${ace ? '_ace' : ''}.webp`; }; // the place behind a monster on its card (tools/scenes.mjs)
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
export const short = (c) => c.name.split(',')[0];

export const emblemOf = (deck) => `assets/ui/emblem_${deck.toLowerCase()}.webp`, artOf = (kind, deck) => `${SPELLART}${['field', 'sign', 'way'].includes(kind) ? `${kind}_${deck.toLowerCase()}` : kind}.webp`;
const POWERS = ['Dragon', 'Magician', 'Tech', 'Sports', 'Myth', 'Undead', 'Garden', 'Dino', 'Shadow', 'Candy', 'Arcade', 'Fish', 'Clockwork'];
export const drawn = (kind, deck) => kind !== 'way' || POWERS.includes(deck); // has a picture of its own; a deck's power without one shows the emblem before the home ground
export const emblem = (deck) => `url(${new URL(`assets/ui/emblem_${deck.toLowerCase()}.webp`, document.baseURI)})`; // rendered by blender/ui.py
const style = (e, f, ft, g1, g2, deck) => { e.style.cssText = `--f:${f};--ft:${ft};--g1:${g1};--g2:${g2}`; e.style.setProperty('--e', emblem(deck)); };
const title = (e, name) => { const b = el('b', '', name); e.style.setProperty('--fit', Math.min(0.1, 1.76 / name.length).toFixed(3)); return b; }; // long names stay on the card
const picture = (src) => { const i = el('i'); if (src) { const im = new Image(); im.alt = ''; im.draggable = false; im.onerror = () => { im.remove(); i.className = 'bare'; }; im.src = src; i.append(im); } return i; };

export function monsterCard(c, atk = c.atk, def = c.defense) {
  const e = el('div', 'card'), n = el('span', 'nums'), lv = el('small', 'lv');
  style(e, ...(DECK[c.deck] ?? DECK.Myth).slice(0, 2), ...(ELEMENT[c.attribute] ?? ELEMENT.LIGHT), c.deck);
  e.dataset.slug = c.slug; lv.style.setProperty('--n', c.level); lv.setAttribute('role', 'img'); lv.setAttribute('aria-label', `Level ${c.level}`);
  if (c.extra) e.classList.add('fused'); // out of two: gold all round, wherever it is shown
  if (c.level >= 7) e.classList.add('ace'); else if (c.level >= 5) e.classList.add('foil');
  e.style.setProperty('--bg', `url(${new URL(scene(c.deck, c.level >= 7), document.baseURI)})`);
  n.append(el('em', atk > c.atk ? 'up' : '', atk), el('em', def > c.defense ? 'up' : '', def));
  if (c.near) { e.style.setProperty('--z', c.near[0]); e.style.setProperty('--mx', `${((0.5 - c.near[1]) * c.near[0] * 100).toFixed(1)}%`); } // a wide figure comes closer
  e.append(picture(c.card && `${BASE}${c.slug}/${c.card}`), el('u', 'rim'), title(e, short(c)), el('u', 'gem'), lv, el('small', 'num', c.level), n);
  const own = monsterSigns(c.slug); if (own) { const small = monsterSigns(c.slug, true); own.classList.add('full'); small.classList.add('brief'); e.classList.add('able'); e.append(own, small); }
  return e;
}
export function spellCard(s, name = s.name, deck = 'Dragon') { // the home ground looks different for every deck
  const e = el('div', s.trap ? 'card spell trap' : !drawn(s.kind, deck) ? 'card spell own way' : s.kind === 'way' ? 'card spell own power' : s.kind === 'sign' ? 'card spell own' : 'card spell'); // own: the deck's signature card
  style(e, ...(s.trap ? ['#8a2560', '#fff', '#f3b8d8', '#5a1a40'] : ['#17645f', '#fff', '#b5ede2', '#0f4f4e']), deck);
  if (s.kind === 'way') e.style.setProperty('--f', DECK[deck][0]); // a deck's power, which stays on the table, wears the deck's colour
  if (!drawn(s.kind, deck)) { e.style.setProperty('--bg', `url(${new URL(scene(deck, true), document.baseURI)})`); } // the deck's emblem before its home ground
  e.append(picture(!drawn(s.kind, deck) ? emblemOf(deck) : artOf(s.kind, deck)), el('u', 'rim'), title(e, name));
  const full = spellSigns(s, deck), brief = spellSigns(s, deck, true); full.classList.add('full'); brief.classList.add('brief'); e.append(full, brief);
  return e;
}
// A card that turns with the finger or the mouse, on a spring; its layers and the foil move with it (--px, --py, --tilt).
export function tilting(box) {
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  let x = 0, y = 0, u = 0, v = 0, a = 0, b = 0, on = false, t0 = 0;
  const step = (t) => {
    const e = box.querySelector('.card'), dt = Math.min((t - t0) / 1000, 0.04) || 0.016; t0 = t;
    u += ((a - x) * 150 - u * 13) * dt; v += ((b - y) * 150 - v * 13) * dt; x += u * dt; y += v * dt;
    if (e) { const s = e.style; s.setProperty('--px', x.toFixed(3)); s.setProperty('--py', y.toFixed(3)); s.setProperty('--tilt', Math.min(1, Math.hypot(x, y)).toFixed(3)); s.transform = `perspective(calc(var(--w)*4)) rotateY(${(x * 17).toFixed(2)}deg) rotateX(${(-y * 17).toFixed(2)}deg)`; }
    if (Math.abs(a - x) + Math.abs(b - y) + Math.abs(u) + Math.abs(v) > 0.004) requestAnimationFrame(step); else on = false;
  };
  const go = () => { if (!on) { on = true; t0 = performance.now(); requestAnimationFrame(step); } };
  const move = (e) => { const r = box.getBoundingClientRect(); a = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1)); b = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1)); go(); }, rest = () => { a = b = 0; go(); };
  box.addEventListener('pointermove', move); box.addEventListener('pointerdown', move); for (const n of ['pointerleave', 'pointerup', 'pointercancel']) box.addEventListener(n, rest);
  return { nudge() { x = 0.75; y = -0.35; u = v = 0; a = b = 0; go(); } }; // it swings into place when it is opened
}
export const cardBack = () => el('div', 'card back');

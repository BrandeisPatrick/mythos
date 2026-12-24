// Shared by the game and the arena page: card frames and the card picture itself.
export const ELEMENT = { // the two background colours behind the art
  FIRE: ['#ffb35c', '#7a1a1c'], DARK: ['#c9a4f5', '#2c1a4f'], LIGHT: ['#fff6d0', '#c98f2a'],
  EARTH: ['#e9cf9a', '#5c3a1e'], WATER: ['#a8e8ef', '#123f6b'], WIND: ['#d8f5a8', '#1b5a45'], THUNDER: ['#fff3a0', '#2f3a94'],
};
export const DECK = { // the archetype's one main colour (as in blender/BRIEFS.md), text on it, its home ground
  Dragon: ['#c8302c', '#fff', 'Caldera Nest'], Magician: ['#7a45c8', '#fff', 'Tower of Hours'], Fish: ['#1f63c4', '#fff', 'Drowned Reef'],
  Tech: ['#15171c', '#fff', 'Orbital Dock'], Sports: ['#f47b20', '#1b0f14', 'Floodlit Stadium'], Myth: ['#e0a92e', '#1b0f14', 'Temple Steps'],
  Undead: ['#5fae98', '#1b0f14', 'Lantern Graveyard'], Garden: ['#4fa83d', '#1b0f14', 'Glass Garden'], Dino: ['#8d4f2a', '#fff', 'Fossil Canyon'], Shadow: ['#2f2d66', '#fff', 'Moonlit Rooftops'],
  Candy: ['#ff9fc8', '#1b0f14', 'Sugar Palace'], Clockwork: ['#c8744e', '#1b0f14', 'Steam Terminus'], Arcade: ['#35d0f2', '#1b0f14', 'Last Level'],
  Racer: ['#c6e61e', '#1b0f14', 'Midnight Circuit'], Band: ['#e6207e', '#fff', 'Main Stage'], Western: ['#e6cfa0', '#1b0f14', 'Last Mile'],
};
export const FACE = { cindermaw: [78, 12], gridrhino: [14, 12], solhart: [50, 48], uppercroc: [80, 0], ignis07: [50, 30] }; // which part of the picture to show, in % across and down, when it is cropped
export const HEAD = { tricoryx: [42, 27, 3], bibliarch: [42, 30, 2.6], thalgrim: [52, 22, 2.6], tyrannode: [36, 16, 2.6], uppercroc: [65, 23, 2.4], anubrax: [50, 28, 3], charonyx: [48, 19, 3], sylvagrand: [46, 32, 2.2], spinarok: [33, 45, 2.4], onibara: [73, 29, 2.6] }; // where a boss's head is in its picture (% across, % down) and how much to enlarge it, for the name plate
export const GROUNDS = ['arena', 'dragon', 'magician', 'fish', 'myth', 'undead', 'garden', 'dino', 'shadow', 'tech', 'sports', 'clockwork', 'candy', 'arcade']; // battlegrounds that are finished (blender/ground.py); a deck without one fights in the arena
export const BASE = 'assets/monsters/', SPELLART = 'assets/spells/';
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
export const short = (c) => c.name.split(',')[0];

export const emblem = (deck) => `url(${new URL(`assets/ui/emblem_${deck.toLowerCase()}.webp`, document.baseURI)})`; // rendered by blender/ui.py
const style = (e, f, ft, g1, g2, deck) => { e.style.cssText = `--f:${f};--ft:${ft};--g1:${g1};--g2:${g2}`; e.style.setProperty('--e', emblem(deck)); };
const title = (e, name) => { const b = el('b', '', name); e.style.setProperty('--fit', Math.min(0.142, 1.86 / name.length).toFixed(3)); if (name.length > 17) b.style.letterSpacing = '-.02em'; return b; }; // long names stay on the card
const picture = (src) => { const i = el('i'); if (src) { const im = new Image(); im.alt = ''; im.draggable = false; im.onerror = () => { im.remove(); i.className = 'bare'; }; im.src = src; i.append(im); } return i; };

export function monsterCard(c, atk = c.atk, def = c.defense) {
  const e = el('div', 'card'), n = el('span', 'nums'), lv = el('small', 'lv');
  style(e, ...(DECK[c.deck] ?? DECK.Myth).slice(0, 2), ...(ELEMENT[c.attribute] ?? ELEMENT.LIGHT), c.deck);
  lv.style.setProperty('--n', c.level); lv.setAttribute('role', 'img'); lv.setAttribute('aria-label', `Level ${c.level}`);
  if (c.level >= 7) e.classList.add('ace');
  n.append(el('em', atk > c.atk ? 'up' : '', atk), el('em', def > c.defense ? 'up' : '', def));
  e.append(picture(c.card && `${BASE}${c.slug}/${c.card}`), el('u', 'rim'), title(e, short(c)), el('u', 'gem'), lv, el('small', 'num', c.level), el('span', 'kind', c.type ?? c.deck), el('p', 'lore', c.lore ?? ''), el('u', 'mark'), n);
  return e;
}
export function spellCard(s, name = s.name, deck = 'Dragon') { // the home ground looks different for every deck
  const e = el('div', s.trap ? 'card spell trap' : s.kind === 'sign' ? 'card spell own' : 'card spell'); // own: the deck's signature card
  style(e, ...(s.trap ? ['#8a2560', '#fff', '#f3b8d8', '#5a1a40'] : ['#17645f', '#fff', '#b5ede2', '#0f4f4e']), deck);
  e.append(picture(`${SPELLART}${s.kind === 'field' || s.kind === 'sign' ? `${s.kind}_${deck.toLowerCase()}` : s.kind}.webp`), el('u', 'rim'), title(e, name), el('p', 'lore', s.text ?? ''), el('span', 'nums', s.trap ? 'Trap' : 'Spell'));
  return e;
}
export const cardBack = () => el('div', 'card back');

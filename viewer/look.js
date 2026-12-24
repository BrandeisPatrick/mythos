// Shared by the game and the arena page: card frames and the card picture itself.
export const ELEMENT = { // the two background colours behind the art
  FIRE: ['#ffb35c', '#7a1a1c'], DARK: ['#c9a4f5', '#2c1a4f'], LIGHT: ['#fff6d0', '#c98f2a'],
  EARTH: ['#e9cf9a', '#5c3a1e'], WATER: ['#a8e8ef', '#123f6b'], WIND: ['#d8f5a8', '#1b5a45'],
};
export const DECK = { // the archetype's one main colour (as in blender/BRIEFS.md), text on it, its home ground
  Dragon: ['#c8302c', '#fff', 'Caldera Nest'], Magician: ['#7a45c8', '#fff', 'Tower of Hours'], Fish: ['#1f63c4', '#fff', 'Drowned Reef'],
  Tech: ['#15171c', '#fff', 'Orbital Dock'], Sports: ['#f47b20', '#1b0f14', 'Floodlit Stadium'], Myth: ['#e0a92e', '#1b0f14', 'Temple Steps'],
  Undead: ['#5fae98', '#1b0f14', 'Lantern Graveyard'], Garden: ['#4fa83d', '#1b0f14', 'Glass Garden'], Dino: ['#8d4f2a', '#fff', 'Fossil Canyon'], Shadow: ['#2f2d66', '#fff', 'Moonlit Rooftops'],
  Candy: ['#ff9fc8', '#1b0f14', 'Sugar Palace'], Clockwork: ['#c8744e', '#1b0f14', 'Steam Terminus'], Arcade: ['#35d0f2', '#1b0f14', 'Last Level'],
  Racer: ['#c6e61e', '#1b0f14', 'Midnight Circuit'], Band: ['#e6207e', '#fff', 'Main Stage'], Western: ['#e6cfa0', '#1b0f14', 'Last Mile'],
};
export const FACE = { cindermaw: [78, 12], gridrhino: [14, 12], solhart: [50, 48], uppercroc: [80, 0], ignis07: [50, 30] }; // which part of the picture to show, in % across and down, when it is cropped
export const GROUNDS = ['arena', 'dragon', 'magician', 'fish', 'myth', 'undead', 'garden', 'dino', 'shadow']; // battlegrounds that are finished (blender/ground.py); a deck without one fights in the arena
export const BASE = 'assets/monsters/', SPELLART = 'assets/spells/';
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
export const short = (c) => c.name.split(',')[0];

export function monsterCard(c, atk = c.atk, def = c.defense) {
  const e = el('div', 'card'), [f, ft] = DECK[c.deck] ?? DECK.Myth, [g1, g2] = ELEMENT[c.attribute];
  e.style.cssText = `--f:${f};--ft:${ft};--g1:${g1};--g2:${g2}`;
  const art = el('i'), n = el('span', 'nums');
  if (c.card) { const im = new Image(); im.alt = ''; im.src = `${BASE}${c.slug}/${c.card}`; art.append(im); }
  const ace = c.level >= 7, lv = el('small', 'lv', '★'.repeat(c.level)); lv.setAttribute('aria-label', `Level ${c.level}`);
  if (ace) e.classList.add('ace');
  n.append(el('em', atk > c.atk ? 'up' : '', atk), el('em', def > c.defense ? 'up' : '', def));
  e.append(el('b', '', short(c)), lv, art, n);
  return e;
}
export function spellCard(s, name = s.name, deck = 'Dragon') { // the home ground looks different for every deck
  const e = el('div', 'card spell');
  e.style.cssText = s.trap ? '--f:#a33a73;--ft:#fff;--g1:#f3b8d8;--g2:#5a1a40' : '--f:#1f7f78;--ft:#fff;--g1:#b5ede2;--g2:#0f4f4e';
  const art = el('i'), im = new Image(); im.alt = ''; im.src = `${SPELLART}${s.kind === 'field' ? `field_${deck.toLowerCase()}` : s.kind}.webp`; art.append(im);
  const b = el('b', '', name); if (name.length > 13) b.style.fontSize = `calc(var(--w)*${(1.68 / name.length).toFixed(3)})`; // long names stay on the card
  e.append(b, art, el('span', 'nums', s.trap ? 'Trap' : 'Spell'));
  return e;
}
export const cardBack = () => { const e = el('div', 'card back'); e.innerHTML = '<svg viewBox="0 0 59 86" aria-hidden="true"><path d="M29.5 13l6.5 18.5L52 43 36 54.5 29.5 73 23 54.5 7 43l16-11.5z"/><circle cx="29.5" cy="43" r="7.5"/></svg>'; return e; };

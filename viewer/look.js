// Shared by the game and the arena page: card frames and the card picture itself.
export const ELEMENT = { // the two background colours behind the art
  FIRE: ['#ffb35c', '#7a1a1c'], DARK: ['#c9a4f5', '#2c1a4f'], LIGHT: ['#fff6d0', '#c98f2a'],
  EARTH: ['#e9cf9a', '#5c3a1e'], WATER: ['#a8e8ef', '#123f6b'], WIND: ['#d8f5a8', '#1b5a45'],
};
export const DECK = { // frame colour, text on it, the deck's home ground
  Dragon: ['#b8392e', '#fff', 'Caldera Nest'], Magician: ['#6d4bb0', '#fff', 'Tower of Hours'], Fish: ['#2378a8', '#fff', 'Drowned Reef'],
  Tech: ['#31434b', '#fff', 'Orbital Dock'], Sports: ['#e07b1f', '#1b0f14', 'Floodlit Stadium'], Myth: ['#c9a04a', '#1b0f14', 'Temple Steps'],
};
export const FACE = { cindermaw: 78, gridrhino: 14 }; // where the head is, in % across, for tall crops of wide pictures
export const BASE = 'assets/monsters/';
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
export const short = (c) => c.name.split(',')[0];

const SIGN = { // spell pictures, drawn as simple solid shapes
  field: 'M8 78h84L70 38 56 58 40 26z', equip: 'M46 6l8 0 3 58 14 4-3 7-14-2v17h-8V73l-14 2-3-7 14-4z',
  smite: 'M50 6l9 30 33-8-26 22 26 22-33-8-9 30-9-30-33 8 26-22L8 28l33 8z', mend: 'M50 8C70 36 80 48 80 63a30 30 0 0 1-60 0C20 48 30 36 50 8z',
  burn: 'M52 6c6 20 28 28 28 54a30 30 0 0 1-60 0c0-14 9-20 13-32 6 5 8 11 8 17 8-9 13-22 11-39z', mirror: 'M50 6l38 22v44L50 94 12 72V28zM50 20L25 34v32l25 14 25-14V34z',
};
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
export function spellCard(s, name = s.name) {
  const e = el('div', 'card spell');
  e.style.cssText = s.trap ? '--f:#a33a73;--ft:#fff;--g1:#f3b8d8;--g2:#5a1a40' : '--f:#1f7f78;--ft:#fff;--g1:#b5ede2;--g2:#0f4f4e';
  const art = el('i'); art.innerHTML = `<svg viewBox="0 0 100 100" aria-hidden="true"><path fill-rule="evenodd" d="${SIGN[s.kind]}"/></svg>`;
  e.append(el('b', '', name), art, el('span', 'nums', s.trap ? 'Trap' : 'Spell'));
  return e;
}
export const cardBack = () => { const e = el('div', 'card back'); e.innerHTML = '<svg viewBox="0 0 59 86" aria-hidden="true"><path d="M29.5 13l6.5 18.5L52 43 36 54.5 29.5 73 23 54.5 7 43l16-11.5z"/><circle cx="29.5" cy="43" r="7.5"/></svg>'; return e; };

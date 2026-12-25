import { pt } from '../game/points.js';
import { monsterSigns, spellSigns } from './signs.js';
import { INK, PLATE, dress, facts, figure, fineSize, nameSize, place, rich, runs, split, stage, stones, textSize } from './print.js';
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
  Pixel: ['#35d0f2', '#1b0f14', 'Last Level'], Racer: ['#c6e61e', '#1b0f14', 'Midnight Circuit'], Topology: ['#b7a4f7', '#1b0f14', 'The Endless Loop'], Trooper: ['#616829', '#fff', 'Landing Zone Nine'], // from here on: blender/decks/_WORLD.md
  Starship: ['#dfe6ee', '#1b0f14', 'Nebula Roads'], Bird: ['#a9dcf7', '#1b0f14', 'The Cloud Eyrie'], Puppy: ['#f3d3a0', '#1b0f14', 'Backyard Kingdom'], Egypt: ['#2a3cae', '#fff', 'House of Two Suns'], Norse: ['#556a79', '#fff', 'The Last Hall'], Puppet: ['#7d1f45', '#fff', 'The Midnight Theatre'],
  Hero: ['#d21a71', '#fff', 'The Neon Rooftops'], Kitchen: ['#ff6a4d', '#1b0f14', 'The Corner Kitchen'],
  Band: ['#e6207e', '#fff', 'Main Stage'], Western: ['#e6cfa0', '#1b0f14', 'Last Mile'],
};
const SHARED = { Pixel: 'arcade' }; // a deck whose place and crest are those of another one; its cards have pictures of their own
export const fileOf = (deck) => SHARED[deck] ?? deck.toLowerCase(); // the deck's name in the names of files
export const FACE = { kohakura: [4, 60], megalorn: [4, 8], dawnkeel: [4, 80], bastigon: [50, 40], draxelor: [50, 10], cindermaw: [78, 12], gridrhino: [14, 12], solhart: [50, 48], uppercroc: [80, 0], ignis07: [50, 30] }; // which part of the picture to show, in % across and down, when it is cropped
export const HEAD = { regnath: [27, 26, 1.8], spinarok: [22, 20, 2.4], maestrigon: [50, 36, 1.9], obsequia: [46, 25, 2.8], aurorin: [69, 14, 3], clubossus: [50, 52, 1.25], drakhavn: [14, 31, 2.8], aldermast: [35, 46, 2.4], campanorex: [47, 63, 2.3], torquebull: [50, 40, 1.15], bastigon: [48, 34, 1.35], khepharon: [50, 46, 1.15], megalorn: [46, 36, 1.7], dawnkeel: [52, 40, 1.2], torteron: [18, 24, 2.6], nodurath: [15, 54, 2.2], kondorath: [34, 38, 2.4], kohakura: [20, 60, 2.4], draxelor: [20, 20, 2.6], tricoryx: [53, 17, 2.4], sylvagrand: [24, 24, 2.2], onibara: [73, 29, 2.6], polarion: [0, 54, 2.6], stylodrax: [34, 14, 2.4], stadiodon: [35, 35, 2.2], grandslam: [16, 14, 2.5], threnumbra: [48, 24, 1.7], confectra: [50, 22, 2.0] }; // where a boss's head is in its picture (% across, % down) and how much to enlarge it, for the name plate
export const GROUNDS = ['arena', 'dragon', 'magician', 'fish', 'myth', 'undead', 'garden', 'dino', 'shadow', 'tech', 'sports', 'clockwork', 'candy', 'arcade', 'topology', 'starship', 'bird', 'trooper', 'racer', 'puppy', 'egypt', 'norse', 'puppet', 'kitchen', 'hero']; // battlegrounds that are finished (blender/ground.py); a deck without one fights in the arena
export const BASE = 'assets/monsters/', SPELLART = 'assets/spells/';
export const scene = (deck, ace) => { const n = fileOf(deck); return `assets/cards/bg_${GROUNDS.includes(n) ? n : 'arena'}${ace ? '_ace' : ''}.webp`; }; // the place behind a monster on its card (tools/scenes.mjs)
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
const TITLE = { Myth: 'Greek', Fish: 'Shark', Candy: 'Cake', Garden: 'Plant', Shadow: 'Yokai' }; // what a deck is called since it follows one idea; its key stays, for saved duels and files
export const titleOf = (deck) => TITLE[deck] ?? deck;
export const short = (c) => c.name.split(',')[0];

export const emblemOf = (deck) => `assets/ui/emblem_${fileOf(deck)}.webp`, artOf = (kind, deck) => `${SPELLART}${['field', 'sign', 'way', 'make'].includes(kind) ? `${kind}_${deck.toLowerCase()}` : kind}.webp`;
const POWERS = ['Dragon', 'Magician', 'Tech', 'Sports', 'Myth', 'Undead', 'Garden', 'Dino', 'Shadow', 'Candy', 'Arcade', 'Fish', 'Clockwork', 'Pixel', 'Topology', 'Starship', 'Bird', 'Egypt', 'Norse', 'Puppy', 'Puppet', 'Trooper', 'Hero', 'Kitchen'];
const MADE = ['Hero', 'Kitchen']; // decks whose card for what waits beside the deck (kind 'make') has its picture: assets/spells/make_<deck>.webp
const BARE = []; // their field and signature cards are still being painted
export const drawn = (kind, deck) => (kind === 'way' ? POWERS.includes(deck) : kind === 'make' ? MADE.includes(deck) : !['field', 'sign'].includes(kind) || !BARE.includes(deck)); // has a picture of its own; a deck's power without one shows the emblem before the home ground
export const emblem = (deck) => `url(${new URL(emblemOf(deck), document.baseURI)})`; // rendered by blender/ui.py
const picture = (src, cls = '') => { const im = new Image(); im.alt = ''; im.className = cls; im.draggable = false; im.decoding = 'async'; im.onerror = () => { im.remove(); }; im.src = src; return im; };

// halo: light behind a dark figure (tools/pack.py).
// A long word is set smaller, so that it stays on its line.
const oneLine = (row) => { const n = row.textContent.length + row.querySelectorAll('.s').length * 1.7 + (row.children.length - 1) * 0.4; if (n > 9.6) row.style.setProperty('--one', (9.6 / n).toFixed(3)); };
// The printed card (print.js says what stands where, cards.css how it is inked): picture, frame, name, element, stones, line of the deck, text, values.
function card(x, art) {
  dress(); const q = facts(x), e = el('div', `card ${q.kind}`), [f, ft] = DECK[q.deck] ?? [PLATE[q.kind], '#fff'], [g1, g2] = ELEMENT[x.attribute] ?? ['#fff', '#0000'], win = el('i', 'win'), name = el('b', 'name'), band = el('span', 'band'), seal = el('u', `gem elt ${q.sign}`);
  e.style.cssText = `--f:${f};--ft:${ft};--g1:${g1};--g2:${g2};--ink:${INK[q.kind]};--plate:${PLATE[q.kind]};--fit:${nameSize(q.name, q.kind).toFixed(3)};--fits:${nameSize(q.name, q.kind, true).toFixed(3)};--say:${textSize(q.text, q.kind).toFixed(3)};--fine:${fineSize(q.text, q.kind).toFixed(3)}`;
  split(q.name).forEach((w, i, l) => name.append(el('span', '', w + (i < l.length - 1 ? ' ' : '')))); if (q.gilt) e.classList.add('gilt'); band.append(el('span', '', q.line)); const of = x.slug ? q.sort : q.deck && titleOf(q.deck); if (of && (q.line + of).length < 20) band.append(el('span', 'of', of));
  if (rich(q.kind)) win.append(el('u', 'foil')); if (art.bg) win.style.backgroundImage = `${x.halo ? `radial-gradient(56% 60% at 50% 46%,rgb(255 255 255/${x.halo}),rgb(255 255 255/${(x.halo * 0.45).toFixed(2)}) 55%,#fff0),` : ''}url(${new URL(art.bg, document.baseURI)})`; const im = art.src && picture(art.src, x.slug ? 'hero' : art.bg ? 'emb' : 'art'), over = x.slug && rich(q.kind);
  if (im && x.slug) { const seat = () => { const [l, b, r, t] = figure(art.near, im.naturalWidth, im.naturalHeight, q.kind), [L, B, R, T] = over ? stage(q.kind) : place(q.kind).win.map((v, i) => v + (i < 2 ? -0.06 : 0.06)), w = R - L, h = T - B, p = (v) => `${(v * 100).toFixed(2)}%`; Object.assign(im.style, { left: p((l - L) / w), top: p((T - t) / h), width: p((r - l) / w), height: p((t - b) / h) }); }; if (im.complete && im.naturalWidth) seat(); else im.onload = seat; }
  const step = el('i', 'step'); if (over && im) step.append(im); if (im && !over) win.append(im); e.append(win, band, el('u', 'frame'), ...(im && over ? [step] : []), name, seal); // the great ones step out of their window
  if (rich(q.kind)) { const g = el('u', 'metal'); g.style.setProperty('--gm', `url(${new URL(`assets/cards/${q.kind}_m.webp`, document.baseURI)})`); e.append(g); }
  if (x.slug) { e.classList.add(`lv${x.level}`); if (x.side && rich(q.kind)) e.classList.add(`side${x.side}`); const lv = el('u', 'lv'); lv.setAttribute('role', 'img'); lv.setAttribute('aria-label', `Level ${x.level}`); e.append(lv, ...stones(x.level, q.kind).map((s, i) => el('u', `gem st${i} ${s[3] ? 'gold' : 'stone'}`))); }
  const foot = el('span', 'foot'); foot.append(el('span', '', q.no), el('u', `gem ${q.stamp}`), el('u', 'holo'));
  const print = (cls) => { const o = el('span', `${cls}${q.tale ? ' tale' : ''}`), p = el('span'); for (const r of runs(q.text)) p.append(r.b ? el('b', r.head ? 'head' : '', r.t) : r.t); o.append(p); return o; };
  const crest = q.crest && `url(${new URL(emblemOf(q.crest), document.baseURI)})`; if (crest) { const w = el('u', 'water'), c = el('u', 'crest'); w.style.backgroundImage = c.style.backgroundImage = crest; e.append(w, c); }
  e.append(print('say'), foot); if (q.text && (q.tale || !x.slug)) { const f = print('fine'); f.setAttribute('aria-hidden', 'true'); e.append(f); if (!x.slug) e.append(el('u', 'rule')); } return e;
}
export function monsterCard(c, atk = c.atk, def = c.defense) {
  const e = card(c, { src: c.card && `${BASE}${c.slug}/${c.card}`, bg: scene(c.deck, c.level >= 7), near: c.near }), n = el('span', 'nums'); e.dataset.slug = c.slug;
  n.append(el('em', atk > c.atk ? 'up' : '', pt(atk)), el('em', def > c.defense ? 'up' : '', pt(def))); e.append(n);
  const own = monsterSigns(c.slug); if (own) { const small = monsterSigns(c.slug, true); own.classList.add('full'); small.classList.add('brief'); oneLine(small); e.append(own, small); }
  return e;
}
export function spellCard(s, name = s.name, deck = 'Dragon') { // the home ground looks different for every deck
  const own = drawn(s.kind, deck), e = card({ ...s, name, deck }, own ? { src: artOf(s.kind, deck) } : { src: emblemOf(deck), bg: scene(deck, true) }); // without a picture of its own: the deck's emblem before its home ground
  const full = spellSigns(s, deck), brief = spellSigns(s, deck, true); full.classList.add('full'); brief.classList.add('brief'); oneLine(brief); e.append(full, brief);
  return e;
}
// A card that turns with the finger or the mouse, on a spring; its layers and the foil move with it (--px, --py, --tilt).
// alive: how much it goes on turning by itself in the light when nobody touches it; a small one only for a moment.
export function tilting(box, alive = 0) {
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  let x = 0, y = 0, u = 0, v = 0, a = 0, b = 0, on = false, t0 = 0, held = false, since = 0, shown = null;
  const step = (t) => {
    const e = box.offsetWidth ? box.querySelector('.card') : null, dt = Math.min((t - t0) / 1000, 0.04) || 0.016; t0 = t; if (!e) { on = false; return; }
    if (e !== shown) { shown = e; since = t; } const s = (t - since) / 1000, calm = held ? 0 : alive >= 1 ? 0.42 : alive * Math.max(0, 1 - s / 5); if (!held) { a = Math.sin(s * 0.9 + 0.6) * calm; b = Math.sin(s * 0.62) * calm * 0.6; }
    u += ((a - x) * 150 - u * 13) * dt; v += ((b - y) * 150 - v * 13) * dt; x += u * dt; y += v * dt;
    const c = e.style; c.setProperty('--px', x.toFixed(3)); c.setProperty('--py', y.toFixed(3)); c.setProperty('--tilt', Math.min(1, Math.hypot(x, y)).toFixed(3)); c.transform = `perspective(calc(var(--w)*4)) rotateY(${(x * 17).toFixed(2)}deg) rotateX(${(-y * 17).toFixed(2)}deg)`;
    if (calm > 0 || Math.abs(a - x) + Math.abs(b - y) + Math.abs(u) + Math.abs(v) > 0.004) requestAnimationFrame(step); else on = false;
  };
  const go = () => { if (!on) { on = true; t0 = performance.now(); requestAnimationFrame(step); } };
  const move = (e) => { held = true; const r = box.getBoundingClientRect(); a = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1)); b = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1)); go(); }, rest = () => { held = false; a = b = 0; go(); };
  box.addEventListener('pointermove', move); box.addEventListener('pointerdown', move); for (const n of ['pointerleave', 'pointerup', 'pointercancel']) box.addEventListener(n, rest);
  if (alive) new MutationObserver(() => { if (box.firstChild && box.firstChild !== shown) go(); }).observe(box, { childList: true });
  return { nudge() { held = false; x = 0.75; y = -0.35; u = v = 0; a = b = 0; go(); } }; // it swings into place when it is opened
}
export const cardBack = () => el('div', 'card back');

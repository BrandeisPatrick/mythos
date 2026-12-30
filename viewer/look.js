import { pt } from '../game/points.js';
import { facts, title } from './print.js';
import { STYLES } from '../game/rules.js';
import { OVER } from './over.js';
import { folio } from '../game/folio.js';
import { cutouts, closer, zoomWindow, innerWindow } from '../game/cutouts.js';
import { grade, grades, frameURL } from '../game/frames.js';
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

const UNPAINTED = []; // decks whose calling card has no picture of its own yet: it wears that of the old power card
export const emblemOf = (deck) => `assets/ui/emblem_${fileOf(deck)}.webp`, artOf = (kind, deck) => `${SPELLART}${kind === 'make' && UNPAINTED.includes(deck) ? `way_${deck.toLowerCase()}` : ['field', 'sign', 'way', 'make'].includes(kind) ? `${kind}_${deck.toLowerCase()}` : kind}.webp`;
const POWERS = ['Dragon', 'Magician', 'Tech', 'Sports', 'Myth', 'Undead', 'Garden', 'Dino', 'Shadow', 'Candy', 'Arcade', 'Fish', 'Clockwork', 'Pixel', 'Topology', 'Starship', 'Bird', 'Egypt', 'Norse', 'Puppy', 'Puppet', 'Trooper', 'Hero', 'Kitchen'];
const BARE = []; // their field and signature cards are still being painted
export const drawn = (kind, deck) => (kind === 'way' ? POWERS.includes(deck) : kind === 'make' ? !!STYLES[deck]?.make : !['field', 'sign'].includes(kind) || !BARE.includes(deck)); // has a picture of its own; a deck's power without one shows the emblem before the home ground
export const emblem = (deck) => `url(${new URL(emblemOf(deck), document.baseURI)})`; // rendered by blender/ui.py
const picture = (src, cls = '') => { const im = new Image(); im.alt = ''; im.className = cls; im.draggable = false; im.decoding = 'async'; im.onerror = () => { im.remove(); }; im.src = src; return im; };

// The painting of a monster (blender/paint.py). Until it has one its figure stands before the place its deck comes from.
// Keep canonical art paths for saved editions. The current print and its rim travel together.
export const paintingOf = (c) => folio[c.slug] ? `assets/folio/${c.slug}.webp` : c.pic && `${BASE}${c.slug}/${c.pic}`;
export function spellPainting(kind,deck) {
  const src=artOf(kind,deck);
  const key=src.split('/').at(-1).split('.')[0];
  return folio[key] ? 'assets/folio/'+key+'.webp' : src;
}
const HIGH = { torulon: 0, catenyx: 0, trefyrn: 0, kohakura: 45, umbrisse: 60, amanitor: 40, clepsamir: 0, cuculore: 0, campanorex: 0, quartowl: 0, markadder: 0, snaptome: 0, solenake: 0, heliantheon: 0, papyrath: 30, bun: 15, cheddar: 15, patty: 15, burger: 15, cheeseburger: 25, ankylord: 70, springald: 0, tickit: 40 }; // whose head is not in the upper part of the painting: how far down to look, in %
// Whoever it is, small and round or square: the upper part of the painting; without one the head of the cut-out figure (big: how many times as wide as the frame). Food is known by its whole shape.
export function portrait(c, big = 1.7) {
  const i = new Image(), own = paintingOf(c), [x, y, k] = HEAD[c.slug] ?? [50, big > 2 ? 22 : 24, big]; i.alt = ''; i.src = own ?? `${BASE}${c.slug}/${c.card}`;
  if (own) i.style.cssText = `position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:none;object-position:50% ${folio[c.slug] ? 46 : HIGH[c.slug] ?? (c.deck === 'Kitchen' ? 55 : 14)}%`; else if (c.deck === 'Kitchen' && big < 2) i.className = 'whole'; else i.style.cssText = `width:${k * 100}%;transform:translate(-${x}%,-${y}%)`;
  return i;
}
// What goes over the frame of a card (tools/over.py): its file, and where it lies. The page asks for it only where the card is large enough (cards.css).
const nameOf = (x) => x.slug ?? artOf(x.kind, x.deck).match(/(\w+)\.webp$/)[1];
export const overOf = (x) => { const n = nameOf(x), at = OVER[n];
  if(folio[n])return {src:`assets/folio/${n}-rim.webp`,at:folio[n]};
  return at && { src: x.slug ? `${BASE}${n}/${n}_over.webp` : `${SPELLART}${n}_over.webp`, at }; };
function extendPainting(card,pic,face,src) {
  const key=nameOf(face), over=overOf(face), cut=!over && cutouts[key];
  if(!cut && !over)return;
  const zoom=!folio[key] && closer.has(key);
  if(cut || zoom) {
    const [left,top,width,height]=cut?cut.art:innerWindow;
    pic.firstElementChild.style.cssText='left:calc(var(--u)*'+(left-2.7)+');top:calc(var(--u)*'+(top-2.7)+');width:calc(var(--u)*'+width+');height:calc(var(--u)*'+height+')';
  }
  const layer=el('i','over'),[x,y,w,h]=cut?cut.art:zoom?zoomWindow(over.at):over.at;
  layer.style.cssText='--x:'+x+';--y:'+y+';--a:'+w+';--b:'+h;
  layer.style.setProperty('--o','url("'+new URL(cut?src:over.src,document.baseURI)+'")');
  if(cut){
    layer.style.backgroundSize='cover';
    layer.style.backgroundPosition='center';
    layer.style.clipPath='polygon('+cut.points.map(([u,v])=>u/146*100+'% '+v/216*100+'%').join(',')+')';
  }
  const top=cut?cut.overlay[1]:y;
  if(top<0)card.style.setProperty('--up',-top/100);
  card.append(layer);
}
function card(x, src, before, back) {
  const q = facts(x), e = el('div', `card ${q.kind}`), pic = el('i', 'pic'), name = el('b', 'name'), t = title(q.name); e.style.cssText = `--f:${(DECK[x.deck] ?? ['#8a8fa8'])[0]};--name:${t.size.toFixed(2)}`;
  const rank=grade(x), rim=el('i','trim');
  e.dataset.rarity=grades[rank].name;
  rim.style.backgroundImage='url("'+frameURL(q.kind,rank)+'")';
  rim.setAttribute('aria-hidden','true');
  if (back) pic.style.backgroundImage = 'url("'+new URL(back,document.baseURI)+'")';
  if (src) pic.append(picture(src,before?'figure':''));
  t.rows.forEach((r,i)=>name.append(el('span','',r+(i<t.rows.length-1?' ':''))));
  e.append(pic,rim);
  if(!before) extendPainting(e,pic,x,src);
  e.append(name);
  if (q.call) { e.classList.add('calls'); e.style.setProperty('--rim', q.call.rim); const k = el('span', 'call'); k.style.setProperty('--m', `var(--i-${q.call.sign})`); e.append(k); if (!x.slug) e.append(el('small', '', q.call.word)); else k.setAttribute('aria-label', q.call.word); } // the family sign; the word once, on the card that calls
  if (q.level) { const k = el('span', 'dots'); k.style.setProperty('--n', q.level); k.setAttribute('role', 'img'); k.setAttribute('aria-label', `Level ${q.level}`); e.append(k); }
  if (q.cost) { const k = el('span', 'cost', q.cost); k.setAttribute('role', 'img'); k.setAttribute('aria-label', `Costs ${q.cost} of your monsters`); e.append(k); } return e;
}
export function monsterCard(c, atk = c.atk, def = c.defense) {
  const own = paintingOf(c), e = own ? card(c, own) : card(c, c.card && `${BASE}${c.slug}/${c.card}`, true, scene(c.deck, c.level >= 7)); e.dataset.slug = c.slug;
  for (const [k, word, now, was] of [['atk', 'Attack', atk, c.atk], ['def', 'Defence', def, c.defense]]) { const n = el('em', `${k}${now > was ? ' up' : now < was ? ' low' : ''}`, pt(now)); n.setAttribute('aria-label', `${word} ${pt(now)}`); e.append(n); } return e;
}
export function spellCard(s, name = s.name, deck = 'Dragon') { // the home ground looks different for every deck
  const x = { kind: s.kind, name, deck }; const printed = drawn(s.kind, deck) ? card(x, spellPainting(s.kind, deck)) : card(x, emblemOf(deck), true, scene(deck, true));
  printed.dataset.effect = s.text || '';
  return printed; // without a picture of its own: the deck's emblem before its home ground
}
// A card that turns with the finger or the mouse, on a spring; its picture and the light on it move with it (--px, --py, --tilt).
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

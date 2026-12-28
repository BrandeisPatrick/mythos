// The stage of every page outside the duel: one painting from edge to edge behind it, and going somewhere is moving that painting. Also the small things all these pages are made of: a face, a row of cards, a colour.
import * as rules from './rules.js';
import * as print from '../viewer/print.js';
import { DECK, el, monsterCard, spellCard, cardBack } from '../viewer/look.js';
import { VIEW, plain } from './decks.js';

const $ = (id) => document.getElementById(id), root = document.documentElement;
export const NEW = root.dataset.look === '3' ? await import('./look3.js') : null; // the look of the game paints its own ground; null: the one before it (?look=0)
const still = matchMedia('(prefers-reduced-motion:reduce)'); export const calm = () => still.matches;
export const rem = () => parseFloat(getComputedStyle(root).fontSize), tall = () => innerHeight > innerWidth;
export const scene = (d) => (NEW ? NEW.ace(d) : `assets/scenes/${d.toLowerCase()}.webp`), tile = (d) => (NEW ? NEW.place(d) : `assets/scenes/tile_${d.toLowerCase()}.webp`);
const had = new Map(); export const load = (src) => { if (!had.has(src)) { const i = new Image(); i.src = src; had.set(src, i.decode().then(() => i, () => { had.delete(src); })); } return had.get(src); }; // fetched and unpacked once; what failed may be asked for again
export const SOFT = 'cubic-bezier(.45,.05,.25,1)', OUT = 'cubic-bezier(.2,.75,.2,1)';

// ---- the colour of a deck. White stands on every one of them: a light one goes darker, step by step, until it can be read
const lum = (c) => { const [r, g, b] = c.map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
export function deep(d, least = 3.7) { let c = [1, 3, 5].map((i) => parseInt(DECK[d][0].slice(i, i + 2), 16)); while (1.05 / (lum(c) + 0.05) < least) c = c.map((x) => x * 0.95); return `#${c.map((x) => Math.round(x).toString(16).padStart(2, '0')).join('')}`; }
export function colour(d) { root.style.setProperty('--go', deep(d)); root.style.setProperty('--tone', VIEW[d].tone); if (NEW) { NEW.wear(root, d); NEW.wear(document.body, d); } }

// ---- the painting. Two of them lie there, so that the next one can push the last one away
const box = () => { const w = innerWidth, h = innerHeight, ph = tall() ? Math.max(h * 0.56, (w * 9) / 16) : Math.max(h, (w * 9) / 16); return { w, h, ph, pw: (ph * 16) / 9 }; };
// Where the painting lies on a page: its left upper corner, and how large it is. Never larger than the screen needs it.
export function place(page, d) {
  const { w, h, pw, ph } = box(), { up, cut } = VIEW[d], mid = page === 'deck' ? cut : VIEW[d].mid;
  if (tall()) { const s = page === 'deck' ? Math.max(0.6, w / pw) : page === 'rivals' ? Math.max(0.72, w / pw) : 1, x = w / 2 - mid * pw * s; return { s, x: Math.min(0, Math.max(w - pw * s, x)), y: page === 'vs' ? h - ph : 0 }; }
  if (page === 'deck' && w < h * 1.55) return { s: 1, y: 0, x: Math.min(0, Math.max(w - pw, w * 0.5 - cut * pw)) }; // a tablet: the painting stands above, the cards lie below
  const s = page === 'deck' ? Math.max(0.84, h / ph) : page === 'vs' ? Math.max(0.92, h / ph) : page === 'rivals' ? Math.max(0.9, h / ph) : 1, y = (h - ph * s) * (page === 'deck' || page === 'vs' ? Math.min(0.3, up + 0.1) : up);
  if (s === 1 && !['deck', 'vs', 'rivals'].includes(page)) return { s, y, x: (w - pw) / 2 };
  return { s, y, x: Math.min(0, w * ({ deck: 0.186, vs: 0.25, rivals: 0.24 }[page]) - mid * pw * s) };
}
function painting() { // beyond its right and left edge it goes on as in a mirror and fades
  const e = el('div', 'pnt'), l = el('div', 'ext l'), r = el('div', 'ext r'), im = [new Image(), new Image(), new Image()]; l.append(im[1]); r.append(im[2]); e.append(im[0], l, r); e.style.visibility = 'hidden'; for (const i of im) { i.alt = ''; i.draggable = false; }
  return { e, set(d) { if (this.deck === d) return; this.deck = d; e.dataset.deck = d; e.style.setProperty('--small', `url(${new URL(tile(d), document.baseURI)})`); for (const i of im) i.src = scene(d); }, // the small one stands in until the large one is here
    put(c, ms = 0, ease = SOFT) { const { pw, ph } = box(); e.style.width = `${pw}px`; e.style.height = `${ph}px`; e.style.transition = ms && !calm() ? `transform ${ms}ms ${ease}` : 'none'; e.style.transform = `translate3d(${c.x}px,${c.y}px,0) scale(${c.s})`; this.c = c; } };
}
const P = [painting(), painting()]; let shown = '', gone = 0; if (!NEW) $('mine').append(P[0].e, P[1].e);
// dir: 1 the next painting comes from the right, -1 from the left, 0 it is simply there
export function paint(d, page, { ms = 420, dir = 0 } = {}) {
  if (NEW) return NEW.paint(d, page, { ms, dir });
  shown = page; const c = place(page, d), { pw } = box(); clearTimeout(gone); if (P[0].deck === d) { P[1].e.style.visibility = 'hidden'; P[0].e.style.visibility = ''; return P[0].put(c, ms); }
  P.reverse(); const [n, o] = P; n.set(d); n.e.style.visibility = ''; n.e.style.zIndex = 2; o.e.style.zIndex = 1;
  if (dir && o.deck && !calm()) { const ease = 'cubic-bezier(.3,.6,.15,1)'; n.put({ ...c, x: (o.c?.x ?? 0) + dir * pw }); n.e.getBoundingClientRect(); n.put(c, ms, ease); o.put({ ...o.c, x: c.x - dir * pw }, ms, ease); gone = setTimeout(() => { o.e.style.visibility = 'hidden'; }, ms + 40); } else { n.put(c); o.e.style.visibility = 'hidden'; }
}
export const painted = () => (NEW ? NEW.painted() : P[0].deck), again = () => { if (NEW) return NEW.again(); if (P[0].deck) P[0].put(place(shown, P[0].deck)); };
export const whole = (page, d) => { const c = place(page, d), { pw, ph } = box(); return { x: c.x, y: c.y, w: pw * c.s, h: ph * c.s }; };

// ---- small things
const ruler = document.createElement('canvas').getContext('2d'); export const long = (word) => { ruler.font = '800 100px "Alegreya SC"'; return (ruler.measureText(word).width / 100 + 0.03).toFixed(3); }; // how wide a name is, in its own letter size: it is as large as its column allows
export const sign = (n, cls = 'glyph') => { const s = el('i', cls); s.style.setProperty('--i', `var(--i-${n})`); return s; };
export const rectOf = (e) => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };
// The head of a deck's great one in a small square, cut out of its painting.
export function mug(d, cls = '') {
  if (NEW) return NEW.mug(d, cls);
  const i = el('i', `mug ${cls}`), im = new Image(), [x, y, k] = VIEW[d].face, h = 1 / k, w = (h * 16) / 9; i.style.setProperty('--c', DECK[d][0]); im.src = tile(d); im.alt = ''; im.draggable = false;
  im.style.cssText = `width:${w * 100}%;height:${h * 100}%;left:${Math.max(1 - w, Math.min(0, 0.5 - x * w)) * 100}%;top:${Math.max(1 - h, Math.min(0, 0.5 - y * h)) * 100}%`; i.append(im); return i;
}
// The idea by which a deck calls its ace (rules.js: STYLES.X.call), as far as it has one: its sign, its colour, and the word the deck has for it.
const SIGNS = { fusion: 'fuse', ritual: 'rite', stack: 'stack', tune: 'tune' };
export function idea(d) { const S = rules.STYLES[d], c = S?.call, x = print.CALLING?.[c]; return c ? { sign: x?.sign ?? SIGNS[c] ?? 'fuse', rim: x?.rim ?? '#8a5cf0', name: x?.word ?? c, word: S.make?.name ?? (S.ace ? S.name : S.sign.name) } : null; }
export const ideaSign = (d, cls = 'idea') => { const x = idea(d); if (!x) return null; const s = sign(x.sign, cls); s.style.setProperty('--rim', x.rim); s.setAttribute('role', 'img'); s.setAttribute('aria-label', x.name); return s; };
const lying = () => { const c = cardBack(); c.classList.add('lies'); return c; }; // a card out of the rival's graveyard, whichever it is
// A row of cards that tells how the deck works (decks.js: rule, kin). Each card a little larger than the last. turn: they lie face down until somebody turns them (.up); who: slug -> monster
export function row(d, tokens, who, { turn = false } = {}) {
  const e = el('div', 'tell'), n = tokens.filter((t) => t.length > 1).length; let k = 0; e.style.setProperty('--n', n); e.setAttribute('aria-hidden', 'true');
  for (const t of tokens) {
    if (t === '+' || t === '>') { e.append(sign(t === '+' ? 'plus' : 'to')); continue; }
    const c = t === 'make' ? spellCard(rules.spellOf('make', d), undefined, d) : t === 'fallen' ? lying() : monsterCard(who[plain(t)]), b = el('span', 'turner'); b.style.setProperty('--g', (0.86 + (0.3 * k++) / Math.max(1, n - 1)).toFixed(3)); if (turn) b.append(c, cardBack()); else { b.append(c); b.classList.add('up'); } if (t === 'fallen' || t !== plain(t)) c.append(sign('grave', 'fell')); e.append(b);
  }
  return e;
}
// A tile of the wall grows into the painting of a page: the same picture, moved and uncovered, so that nothing has to be laid out anew on the way. at: the part of it that the tile shows
export async function grow(d, from, at, page, ms = 380) {
  if (NEW) return NEW.grow(d, from, at, page, ms);
  if (calm()) return paint(d, page, { ms: 0 }); const to = whole(page, d), k = Math.max(from.w / to.w, from.h / to.h), x = from.x - (to.w * k - from.w) * at[0], y = from.y - (to.h * k - from.h) * at[1], f = new Image(); f.alt = ''; f.className = 'grows'; f.style.background = `url(${tile(d)}) 0 0/100% 100%`; f.src = scene(d); f.style.width = `${to.w}px`; f.style.height = `${to.h}px`;
  const top = (from.y - y) / k, left = (from.x - x) / k; $('stage').append(f); $('stage').classList.add('grown');
  const a = f.animate([{ transform: `translate3d(${x}px,${y}px,0) scale(${k})`, clipPath: `inset(${top}px ${to.w - left - from.w / k}px ${to.h - top - from.h / k}px ${left}px round ${10 / k}px)` }, { transform: `translate3d(${to.x}px,${to.y}px,0) scale(1)`, clipPath: 'inset(0px 0px 0px 0px round 0px)' }], { duration: ms, easing: 'cubic-bezier(.35,.1,.15,1)', fill: 'both' });
  await a.finished.catch(() => {}); if (shown === page || !P[0].deck) paint(d, page, { ms: 0 }); $('stage').classList.remove('grown'); f.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, fill: 'both' }).finished.catch(() => {}).then(() => f.remove());
}

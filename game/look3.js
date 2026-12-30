import { emblem as crestSvg, identity } from './identity.js';
// The look of the game: one sign, one colour. ?look=0 in the address shows the one before it. Behind every page outside the duel stands the ace of the deck in full colour before its own home ground, which is printed in the deck's one colour (tools/places.mjs).
// It is loaded by stage.js, which hands its painting over to it. How the pages look is game/look3.css; the plain look needs neither of the two.
import { DECK, BASE, overOf, paintingOf, short } from '../viewer/look.js';
import { ace as aceOf } from './decks.js';
import { pt } from './points.js';

const $ = (id) => document.getElementById(id), root = document.documentElement, still = matchMedia('(prefers-reduced-motion:reduce)'), tall = () => innerHeight > innerWidth, { size, sign, paint: how, places = {} } = await (await fetch('assets/look3/look.json')).json();
const only = window.GROUND === 'print' || /[?&#]ground=print\b/.test(location.search + location.hash) ? 'print' : 'place'; // ground=print: the ground in nothing but the deck's colour
const fresh = d => only === 'place' && d === 'Dragon' && window.HOME !== 'ace';
export const place = d => `assets/look3/${only === 'place' && size[`lit_${d.toLowerCase()}`] && window.HOME !== 'ace' ? 'lit' : only}_${d.toLowerCase()}.webp`;
export const ace = d => fresh(d) ? 'assets/lobby/ashkarion.webp' : `assets/look3/ace_${d.toLowerCase()}.webp`;
export const small = d => fresh(d) ? 'assets/lobby/small_dragon.webp' : `assets/look3/small_${d.toLowerCase()}.webp`;
const svg = (deck, bare) => `url("data:image/svg+xml,${encodeURIComponent(crestSvg(deck, sign, bare))}")`;
const lum = (c) => { const [r, g, b] = c.map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const KEY = { Bird: '#2c79a7', Undead: '#2f7d5c', Dino: '#6b4528', Starship: '#7c7066', Tech: '#2d4a5c' }; // decks whose colour, once it is dark enough for white letters, looked like that of a neighbour: Norse, Pixel, Clockwork, Norse, Yokai
export const plain = (d) => { if (KEY[d]) return KEY[d]; let c = [1, 3, 5].map((i) => parseInt(DECK[d][0].slice(i, i + 2), 16)); while (1.05 / (lum(c) + 0.05) < 4.6) c = c.map((x) => x * 0.95); while (1.05 / (lum(c) + 0.05) > 9) c = c.map((x, i) => x + ([78, 98, 140][i] - x) * 0.12); /* a nearly black deck: steel, or its key would look like all the others */ return `#${c.map((x) => Math.round(x).toString(16).padStart(2, '0')).join('')}`; }; // white can be read on it
const worn = new Map(); export function wear(e, d) { if (!worn.has(d)) worn.set(d, [svg(d, false), svg(d, true), plain(d)]); const [crest, mark, hue] = worn.get(d); e.style.setProperty('--crest', crest); e.style.setProperty('--mark', mark); e.style.setProperty('--hue', hue); const id = identity(d); e.dataset.summon = id.summon; e.style.setProperty('--deck-color', id.color); e.classList.add('worn'); return e; }

// ---- where the ace stands: the middle of the room it has, how wide and how high that is, in parts of the screen. No word ever lies on it.
const ROOM = {
  wide: { home: [0.66, 0.49, 0.54, 0.95], load: [0.66, 0.49, 0.54, 0.95], won: [0.71, 0.49, 0.56, 0.96], lost: [0.71, 0.49, 0.56, 0.96], rivals: [0.2, 0.33, 0.36, 0.62], vs: [0.25, 0.385, 0.47, 0.74], foe: [0.75, 0.385, 0.47, 0.74], deck: [0.9, 0.5, 0.12, 0.3], card: [0.2, 0.5, 0.2, 0.4] },
  tall: { home: [0.5, 0.33, 0.94, 0.44], load: [0.5, 0.33, 0.94, 0.44], won: [0.5, 0.32, 0.94, 0.48], lost: [0.5, 0.32, 0.94, 0.48], rivals: [0.79, 0.1, 0.36, 0.15], vs: [0.5, 0.69, 0.8, 0.3], foe: [0.5, 0.21, 0.8, 0.3], deck: [0.85, 0.5, 0.2, 0.2], card: [0.5, 0.3, 0.3, 0.3] },
};
const RIGHT = new Set(['Fish', 'Kitchen', 'Norse', 'Candy', 'Topology', 'Garden']), WINS = new Set(['Fish', 'Dino', 'Magician', 'Topology', 'Candy', 'Pixel', 'Starship']), DIALS = new Set(['Clockwork', 'Trooper']), STANDS = new Set(), NEAR = new Set(['Dragon']); // who looks to the right in his picture; whose letters or dials are never mirrored; whose picture ends below
// ---- the card is a window: the ground lies in it, the monster stands in it and goes over its edge; his shadow falls on the frame. Name and numbers lie over everything. stand=plain: the pages without it, to compare
export const CARD = !(window.HOME === 'ace' || /[?&#]stand=plain\b/.test(location.search + location.hash)); if (CARD) root.dataset.home = 'card'; if (CARD && !(window.HOME === 'card' || /[?&#]stand=card\b/.test(location.search + location.hash))) root.dataset.free = ''; /* on home the painted monster stands free in his place; stand=card: in his card */
const tag = (n, c, t) => { const e = document.createElement(n); e.className = c; if (t !== undefined) e.textContent = t; return e; }; let known = [], struck = null; export const know = (l) => { known = l; }, blow = (c) => { struck = c && overOf(c) ? c : null; }; // blow: who struck the last blow of the duel stands on the card of the result, as soon as he is painted (viewer/over.js); else the ace
export function windowCard(d, { c = aceOf(d, known), left = false, win = false, vs = false, plain_ = false, free = false, tagName = 'div' } = {}) { // left: it stands at the left and looks to the right; plain_: only a neighbour
  if (!c) return tag('div', ''); // the list of cards is not here yet: no card, but never a page that stands still
  if(free && fresh(d) && c.slug==='ashkarion'){
    const hero=tag(tagName,'c3 c3o'), top=tag('img','c3m');
    top.src=ace(d);top.alt='';top.draggable=false;
    top.style.cssText='left:-21%;top:0;width:142%;height:100%;object-fit:contain;translate:0;scale:1';
    wear(hero,d);hero.append(top);return hero;
  }
  if (free && size[`free_${c.slug}`]) return painting(d, c, left, tagName, true); if (overOf(c) && !free) return painting(d, c, left, tagName); // without a card only a whole figure can stand: what goes over the frame is a mere piece
  const e = tag(tagName, 'c3'), g = tag('i', 'c3g'), n = d.toLowerCase(), own = c.slug === aceOf(d, known)?.slug, file = own ? (win && size[`win_${n}`] ? `win_${n}` : vs && size[`vs_${n}`] ? `vs_${n}` : `ace_${n}`) : size[`out_${c.slug}`] ? `out_${c.slug}` : '', src = plain_ ? small(d) : file ? `assets/look3/${file}.webp` : `${BASE}${c.slug}/${c.card}`, faces = own ? (file.startsWith('win') ? WINS : RIGHT).has(d) : false, turn = !DIALS.has(d) && own && faces !== left ? -1 : 1; wear(e, d); if (own && NEAR.has(d)) e.classList.add('c3n'); e.style.setProperty('--turn', turn);
  g.style.backgroundImage = `url(${new URL(`assets/look3/${only}_${n}.webp`, document.baseURI)})`; /* in the card it is brighter than round it */ const img = (k) => { const i = new Image(); i.className = k; i.src = src; i.alt = ''; i.draggable = false; return i; }, edge = tag('i', 'c3i'), foot = tag('span', 'c3p'); if (!plain_) edge.append(img('')); foot.append(tag('i', 'foot atk', pt(c.atk)), tag('i', 'foot def', pt(c.defense))); e.append(g, edge, img('c3m'), tag('i', 'c3f'), tag('b', '', short(c)), foot); return e;
}
// a painted card: the picture of the game lies in the frame and what goes over the frame lies over it (viewer/over.js, in hundredths of a card whose window is 94.6 wide and begins at 2.7). free: on home, without a card, the whole figure lifted out of its painting (free_<slug>.webp, 1290 x 1792, the painting begins at 133, 128).
// how (look.json, written by tools/painted.py): right: he looks to the right; for the free one near and at: how much nearer, and round which point of the painting (0 the left, 0 the top)
function painting(d, c, left, tagName, free = false) {
  const e = tag(tagName, 'c3 c3o'), g = tag('span', 'c3g'), foot = tag('span', 'c3p'), img = (k, src) => { const i = new Image(); i.className = k; i.src = src; i.alt = ''; i.draggable = false; return i; }, turned = left && !how[c.slug]?.right, over = overOf(c); wear(e, d); e.style.setProperty('--turn', turned ? -1 : 1); let top;
  if (free) { const { near = 1, home: large = 1, lift = 0, at: [x, y] = [0.5, 0.5] } = how[c.slug] ?? {}; e.style.setProperty('--z', near); e.style.setProperty('--s', large); if (lift) e.style.setProperty('--higher', `${lift}%`); e.style.setProperty('--x1', `${(133 + x * 1024) / 12.9}%`); e.style.setProperty('--y1', `${(128 + y * 1536) / 17.92}%`); top = img('c3m', `assets/look3/free_${c.slug}.webp`); }
  else { const [x, y, w, h] = over.at; top = img('c3m c3w', over.src); for (const [k, v] of [['--ox', (turned ? 100 - x - w : x) - 2.7], ['--oy', y - 2.7], ['--ow', w], ['--oh', h]]) top.style.setProperty(k, (v / 94.6).toFixed(4)); }
  g.append(img('', paintingOf(c))); foot.append(tag('i', 'foot atk', pt(c.atk)), tag('i', 'foot def', pt(c.defense))); e.append(g, top, tag('i', 'c3f'), tag('b', '', short(c)), foot); return e;
}
let cards_ = null;
export function home(l, dir) { // l: the deck before, this one, the one after
  if (!cards_) { cards_ = tag('div', ''); cards_.id = 'fan3'; $('p-home').prepend(cards_); }
  cards_.replaceChildren(tag('i', 'c3l'), windowCard(l[1].deck, { free: 'free' in root.dataset })); wear(cards_, l[1].deck); // one card; its light lies on the floor before it
  if (dir && !still.matches) cards_.lastChild.animate([{ translate: `${dir * 40}% 0`, opacity: 0.2 }, { translate: '0 0', opacity: 1 }], { duration: 340, easing: 'cubic-bezier(.2,.75,.2,1)' });
}
const WINDOW = new Set(['load', 'home', 'vs', 'foe', 'won', 'lost']);
// where the one card of a page stands: its middle and its height, in parts of the screen
// load: exactly where the card of home will stand (--x, --y and --h in look3.css), so that it is there first and never moves
const STAND = { wide: { load: [0.68, 0.5, 0.88], vs: [0.27, 0.385, 0.66], foe: [0.74, 0.385, 0.66], won: [0.705, 0.53, 0.88], lost: [0.705, 0.53, 0.88] }, tall: { load: [0.5, 0.34, 0.46], vs: [0.5, 0.645, 0.27], foe: [0.4, 0.25, 0.3], won: [0.5, 0.31, 0.44], lost: [0.5, 0.31, 0.44] } };
const NARROW = { load: [0.715, 0.56, 0.74], won: [0.705, 0.56, 0.8], lost: [0.705, 0.56, 0.8] }, narrow = () => !tall() && innerWidth / innerHeight <= 1.9, waits = () => !$('load').hidden; // the small outer screen: lower, so that nobody reaches under the round key
const HIDES = new Set(['deck', 'card', 'decks']);
function stand(page, d) {
  const w = innerWidth, h = innerHeight, up = tall(), [cx, cy, W, H] = (up ? ROOM.tall : ROOM.wide)[page] ?? ROOM.wide.home, name = (page === 'won' || page === 'lost') && size[`win_${d.toLowerCase()}`] ? `win_${d.toLowerCase()}` : d.toLowerCase(), slug = page === 'rivals' && aceOf(d, known)?.slug, own = slug && size[`free_${slug}`] /* the painted figure, lifted out of its painting */, [a, b] = fresh(d) ? [1254,1254] : own ? [1290, 1792] : size[name], left = page === 'vs' && !up, flip = !DIALS.has(d) && (name === d.toLowerCase() ? RIGHT : WINS).has(d) !== left, full = !up && !['rivals'].includes(page), turned = own && !how[slug]?.right, bar = ['vs', 'foe'].includes(page) ? 9.4 * parseFloat(getComputedStyle(root).fontSize) : 0, k = Math.min(W * w / a, H * h / b);
  let y = cy * h - b * k / 2; const x = cx * w - a * k / 2; if (full && STANDS.has(d)) y = h - bar - b * k;
  return { x, y, k, flip: own ? turned : flip, wide: a, high: b, src: fresh(d) ? ace(d) : own ? `assets/look3/free_${slug}.webp` : name === d.toLowerCase() ? ace(d) : `assets/look3/${name}.webp`, o: HIDES.has(page) || (CARD && WINDOW.has(page)) ? 0 : 1 };
}
const ground = (page, own) => { // own: a painted place, its light already lies at 0.7 of the width, where the card stands
  const w = innerWidth, h = innerHeight, up = tall(), half = ['vs', 'foe'].includes(page), cx = (up ? ROOM.tall : ROOM.wide)[page]?.[0] ?? 0.5, dx = own && !half ? (up ? -0.2 * 1200 * Math.max(w / 1200, h / 675) : own.x * w) : up ? 0 : half ? (cx - 0.5) * w : Math.max(-0.16, Math.min(0.16, cx - 0.5)) * w, k = Math.max((w + (half || (own && up) ? 0 : 2 * Math.abs(dx))) / 1200, h / 675), /* the light of the picture lies behind the ace */ dy = up && page === 'foe' ? -0.24 * h : 0; return `translate3d(${((w - 1200 * k) / 2 + dx).toFixed(1)}px,${((h - 675 * k) * 0.72 + dy).toFixed(1)}px,0) scale(${k.toFixed(4)})`; };
const DRIFT = { Dragon: '#ffb468', Kitchen: '#ffb468', Racer: '#ffc27a', Fish: '#c6fff4', Norse: '#d6f0ff', Starship: '#cfe4ff' };
function pane(box) {
  const e = document.createElement('div'), g = new Image(), a = new Image(); e.className = 'l3'; g.className = 'l3g'; a.className = 'l3a'; for (const i of [g, a]) { i.alt = ''; i.draggable = false; } const v = document.createElement('div'); v.className = 'l3v'; v.innerHTML = '<i></i><i></i>'; e.append(g, v, a); e.style.visibility = 'hidden'; box.append(e); // v: the one slow movement of home, embers or bubbles rising (look3.css)
  return { e, a, g, set(d) { if (this.deck === d) return; this.deck = e.dataset.deck = d; e.classList.toggle('lit3', !!size[`lit_${d.toLowerCase()}`]); g.src = place(d); this.src = ''; e.style.setProperty('--v', DRIFT[d] ?? '#fff0d2'); g.style.background = plain(d); },
    put(page, ms = 0) { const s = stand(page, this.deck); if (this.src !== s.src) { this.src = a.src = s.src; a.style.width = `${s.wide}px`; a.style.height = `${s.high}px`; ms = 0; } const t = ms && !still.matches ? `transform ${ms}ms cubic-bezier(.35,.1,.15,1),opacity ${Math.min(ms, 300)}ms` : 'none'; g.style.transition = a.style.transition = t; g.style.transform = ground(page, this.deck.toLowerCase() in places && { x: places[this.deck.toLowerCase()] }); a.style.transform = `translate3d(${(s.x + (s.flip ? s.wide * s.k : 0)).toFixed(1)}px,${s.y.toFixed(1)}px,0) scale(${s.flip ? -s.k : s.k},${s.k})`; a.style.opacity = s.o;
      const at = page === 'home' && waits() ? 'load' : page, q = CARD && ((narrow() && NARROW[at]) || (tall() ? STAND.tall : STAND.wide)[at]), end = page === 'won' || page === 'lost', key = q ? `${this.deck} ${at} ${(end && struck?.slug) || ''}` : ''; if (this.key !== key) { this.key = key; this.k?.remove(); this.k = null; if (q) { this.k = windowCard(this.deck, { ...(end && struck && { c: struck }), left: page === 'vs' && !tall(), vs: page === 'vs' || page === 'foe', win: end, free: at === 'load' && 'free' in root.dataset }); e.append(this.k); } } if (q) { this.k.style.left = `${q[0] * 100}%`; this.k.style.top = `${q[1] * 100}%`; this.k.style.setProperty('--h', `${tall() ? q[2] * innerHeight : Math.min(q[2] * innerHeight, innerWidth * (at === 'load' ? 1 : 0.45))}px`); } } };
}
const P = [pane($('mine')), pane($('mine'))], F = pane($('half')); let shown = '';
// dir: 1 the next one comes from the right, -1 from the left; 0: it is there, softly
export function paint(d, page, { ms = 420, dir = 0 } = {}) {
  if (page === 'load' && shown) page = shown; /* home was there first */ const before = shown; shown = page; if (P[0].deck === d) { P[1].e.style.visibility = 'hidden'; P[0].e.style.visibility = ''; return P[0].put(page, before ? ms : 0); }
  P.reverse(); const [n, o] = P; for (const x of P) x.e.getAnimations().forEach((q) => q.cancel()); n.set(d); n.put(page); n.e.style.visibility = ''; n.e.style.zIndex = 2; o.e.style.zIndex = 1; if (!o.deck || !ms || still.matches) { o.e.style.visibility = 'hidden'; return; }
  const ease = 'cubic-bezier(.3,.6,.15,1)', hide = () => { if (P[1] === o) o.e.style.visibility = 'hidden'; }; if (!dir) { n.e.animate([{ opacity: 0 }, { opacity: 1 }], { duration: Math.min(ms, 320) }).finished.then(hide, () => {}); return; }
  n.e.animate([{ transform: `translateX(${dir * 100}%)` }, { transform: 'none' }], { duration: ms, easing: ease }).finished.then(hide, () => {}); o.e.animate([{ transform: 'none' }, { transform: `translateX(${-dir * 100}%)` }], { duration: ms, easing: ease, fill: 'forwards' });
}
export const painted = () => P[0].deck, again = () => { if (P[0].deck) P[0].put(shown); if (F.deck) F.put('foe'); };
export function foe(d) { F.set(d); F.put('foe'); F.e.style.visibility = ''; }
export const grow = async (d, from, at, page, ms = 380) => paint(d, page, { ms });
// the face of a deck, small: from its painting as soon as it has one (tools/painted.py writes the file)
export function mug(d, cls = '') { const i = document.createElement('i'), im = new Image(); i.className = `mug ${cls}`; i.style.setProperty('--c', plain(d)); im.src = small(d); /* the whole small figure on the flat colour of his deck */ im.alt = ''; im.draggable = false; i.append(im); return i; }

// ---- cards that travel: the painting of a side becomes its card on the table, and the winner's comes back out of it
const under = new Set(), track = (a) => { under.add(a); a.finished.catch(() => {}).then(() => under.delete(a)); return a; }; addEventListener('resize', () => { for (const a of [...under]) a.finish(); }); // the phone is turned or folded: whatever is on its way is there at once
const four = (h, a, b, c = a, e = b) => `polygon(${a}px 0px,${b}px 0px,${e}px ${h}px,${c}px ${h}px)`, bar_ = () => (document.body.classList.contains('rising3') ? 0 : 9.4 * parseFloat(getComputedStyle(root).fontSize)); // the dark bar of the match-up does not travel
const frames = (r, x0, w0, mid = 0.5) => { const h = innerHeight - bar_(), k = r.height / h, cw = Math.min(w0, r.width / k), cx = Math.min(x0 + w0 - cw / 2, x0 + w0 * mid); return { transform: `translate(${r.left + r.width / 2 - cx * k}px,${r.top}px) scale(${k})`, clipPath: four(h, cx - cw / 2, cx + cw / 2) }; };
const whole = (x0, w0) => { const w = innerWidth, s = w0 < w ? w * 0.03 : 0; return { transform: 'none', clipPath: four(innerHeight - bar_(), x0 ? x0 + s : 0, x0 ? w : w0 + s, x0 ? x0 - s : 0, x0 ? w : w0 - s) }; }; // the cut between the two halves leans
const had = { seed: null, ids: new Set() }; let last_ = 0;
// deck -> hand: a real back leaves the pile, turns over on the way and lies down where the card then is
export function deal(l, cards, seed, wait_) { // wait_: the two decks still face each other
  document.body.classList.toggle('undealt', wait_); if (wait_) { had.seed = null; return; }
  const first = had.seed !== seed; if (first) { had.seed = seed; had.ids.clear(); } const news = l.filter((b, i) => !had.ids.has(cards[i].id)); had.ids = new Set(cards.map((c) => c.id)); if (still.matches || !news.length) return; const start = performance.now();
  news.forEach((b, i) => requestAnimationFrame(() => {
    const from = document.querySelector('#mat .heap[data-p="0"]').getBoundingClientRect(), card = b.querySelector('.card'), to = card.getBoundingClientRect(); if (!from.width || !to.width) return; last_ = Math.max(start, last_ + 110); const w = card.offsetWidth, h = card.offsetHeight, k = to.width / w, f = document.createElement('div'), front = card.cloneNode(true), back = document.createElement('i'), wait = last_ - start;
    f.className = 'fly3'; f.style.width = `${w}px`; f.style.height = `${h}px`; front.style.cssText = 'rotate:0deg;translate:0 0;transform:none'; f.append(front, back); document.body.append(f); const at = (x, y, s, r, z) => `translate(${x - w / 2}px,${y - h / 2}px) perspective(900px) rotateZ(${z}deg) rotateY(${r}deg) scale(${s})`, a = [from.left + from.width / 2, from.top + from.height * 0.4], z = [to.left + to.width / 2, to.top + to.height / 2], m = [(a[0] + z[0]) / 2, Math.min(a[1], z[1]) - innerHeight * 0.09];
    b.style.opacity = f.style.opacity = 0; track(f.animate([{ transform: at(...a, from.height / h * 0.8, 180, 8), opacity: 1 }, { transform: at(...m, k * 1.12, 80, 4), offset: 0.5 }, { transform: at(...z, k, 0, 0), opacity: 1 }], { duration: 460, delay: wait, easing: 'cubic-bezier(.35,.1,.3,1)', fill: 'forwards' })).finished.catch(() => {}).then(() => { b.style.opacity = ''; f.remove(); });
  }));
}
const spot = (p) => { for (const k of ['extra', 'deck']) { const e = document.querySelector(`#mat [data-p="${p}"][data-k="${k}"]:not([hidden])`), r = e?.getBoundingClientRect(); if (r?.width) return r; } return null; };
const to = (e, r) => { const q = e.getBoundingClientRect(), k = r.height / q.height * 1.06; return `translate(${r.left + r.width / 2 - q.left - q.width / 2}px,${r.top + r.height / 2 - q.top - q.height / 2}px) scale(${k * 1.02},${k})`; }; // from where the card stands to a place on the table
export async function lie() { // match-up -> table: both cards fly to where they wait there, the pictures behind them go
  if (still.matches) return; const w = innerWidth, l = CARD ? [[P[0], 0], [F, 1]].flatMap(([x, p]) => { const r = spot(p); if (!r || !x.k) return []; const base = getComputedStyle(x.k).transform, a = x.k.animate([{ transform: base }, { transform: `${to(x.k, r)} ${base}`, opacity: 1, offset: 0.86 }, { transform: `${to(x.k, r)} ${base}`, opacity: 0 }], { duration: 680, easing: 'cubic-bezier(.5,.05,.2,1)', fill: 'both' }); x.g.style.transition = 'none'; const b = x.g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, fill: 'both' }); return [track(a), track(b)]; })
    : tall() ? [] : [[$('mine'), 0, 0], [$('half'), 1, w / 2]].map(([e, p, x]) => { const r = spot(p); return r && track(e.animate([whole(x, w / 2), { ...frames(r, x, w / 2), opacity: 1, offset: 0.86 }, { ...frames(r, x, w / 2), opacity: 0 }], { duration: 620, easing: 'cubic-bezier(.5,.05,.2,1)', fill: 'both' })); }).filter(Boolean);
  document.body.classList.add('lying3'); await Promise.all(l.map((a) => a.finished.catch(() => {}))); return () => { document.body.classList.remove('lying3'); l.forEach((a) => a.cancel()); };
}
export function rise(r) { if (still.matches || !r?.width) return; if (CARD) { const e = P[0].k; if (!e) return; const base = getComputedStyle(e).transform; document.body.classList.add('rising3'); track(P[0].g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, fill: 'backwards' })); track(e.animate([{ transform: `${to(e, r)} ${base}`, opacity: 0 }, { transform: `${to(e, r)} ${base}`, opacity: 1, offset: 0.12 }, { transform: base }], { duration: 760, easing: 'cubic-bezier(.4,.05,.15,1)' })).finished.catch(() => {}).then(() => document.body.classList.remove('rising3')); return; } document.body.classList.add('rising3'); track($('mine').animate([{ ...frames(r, 0, innerWidth, 0.7), opacity: 0 }, { ...frames(r, 0, innerWidth, 0.7), opacity: 1, offset: 0.12 }, whole(0, innerWidth)], { duration: 700, easing: 'cubic-bezier(.4,.05,.15,1)' })).finished.catch(() => {}).then(() => document.body.classList.remove('rising3')); } // table -> result

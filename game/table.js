// The table: shows the duel on the 3D battleground, takes the player's moves, plays the rival's or passes a friend's on.
// ME is this player's side in the rules (a guest in a shared duel is side 1); on the screen and in the scene side 0 is always yours.
import { pt } from './points.js';
import { stock } from './read.js';
import { Duel, CALL, knit, isAce, outdated, buildDeck, think, reply, renew, spellOf, STYLES, SPELLS, RULES, NEEDS, LOOPS } from './rules.js';
import { DECK, BASE, FACE, HEAD, GROUNDS, el, short, emblem, emblemOf, artOf, drawn, fileOf, titleOf, monsterCard, paintingOf, portrait, spellCard, cardBack, tilting } from '../viewer/look.js';
import { CALLING } from '../viewer/print.js';
import { EFFECTS, effectText } from './effects.js';
import { createWorld, role } from './world.js';
import { createLog } from './log.js';
import { sound } from './sound.js';
import { qrImage } from './qr.js';

const $ = (id) => document.getElementById(id);
const pause = (ms) => new Promise((ok) => setTimeout(ok, (ms * pace) / set.speed));
let ME = 0, pace = 1, cards = [], decks = {}, fused = {}, d = null, names = [], pick = null, busy = false, fast = false, seen = new Set(), arena = '', link = null, inbox = [], game = 0, pal = false, gone = ''; // pal: this duel is against a friend; gone: why the friend is no longer there, while the last moves are still being shown
const s = (p) => (p === ME ? 0 : 1), world = createWorld($('view'));

// ------------------------------------------------------------ how much of the show you want
// Settings, kept on this device. A row: name, icon, choices as [value, word or icon, what a screen reader says].
const ROWS = {
  foe: ['Rival', 'skull', [['easy', 'Easy', 'Knows few cards'], ['auto', 'Auto', 'Learns with every rival you beat'], ['full', 'Hard', 'Knows every card']]],
  cam: ['Camera', 'film', [['smart', 'Auto', 'Close for key moments'], ['film', 'Close', 'Always close'], ['board', 'Board', 'Board only']]],
  speed: ['Speed', 'speed', [[1, '1×'], [1.5, '1.5×'], [2, '2×']]],
  fx: ['Sound', 'sound', [[0, 'Off'], [0.45, 'Soft'], [0.8, 'Full']]],
  music: ['Music', 'music', [[0, 'Off'], [0.5, 'Soft'], [0.8, 'Full']]],
  gfx: ['Graphics', 'gfx', [['auto', 'Auto', 'Fits your device by itself'], ['low', 'Low', 'Smooth and cool'], ['mid', 'Mid', 'Medium'], ['high', 'High']]],
};
const set = { foe: 'auto', cam: 'smart', speed: 1, gfx: 'auto', fx: 0.8, music: 0.5 };
for (const [k, [, , l]] of Object.entries(ROWS)) { let v; try { v = localStorage[`mythos-${k}`]; } catch {} const f = l.find((x) => String(x[0]) === v); if (f) set[k] = f[0]; }
const applied = () => { world.speed = set.speed; world.quality(set.gfx); sound.level = { fx: set.fx, music: set.music }; }; applied();
for (const k of ['pointerdown', 'pointerup', 'keydown']) addEventListener(k, () => sound.wake(), { capture: true, passive: true }); // browsers start sound only inside a touch
addEventListener('click', (e) => { const b = e.target.closest?.('button'); if (b && !b.disabled) sound.play(b.closest('#hand') || (b.dataset.z && b.closest('#f0')) ? 'pick' : 'tap', { gain: b.dataset.z ? 0.6 : 1 }); }, true);
function rows() {
  $('rows').replaceChildren(...Object.entries(ROWS).map(([k, [name, i, l]]) => {
    const r = el('div', 'row'), box = el('div', 'seg'), t = el('span', 'ic'); t.style.setProperty('--m', `var(--i-${i})`); box.setAttribute('role', 'group'); box.setAttribute('aria-label', name);
    box.append(...l.map(([v, face, say]) => { const b = el('button', '', face.startsWith('--') ? undefined : face); if (face.startsWith('--')) { const q = el('span', 'ic'); q.style.setProperty('--m', `var(${face})`); b.append(q); } if (say) { b.title = say; b.setAttribute('aria-label', say); } b.setAttribute('aria-pressed', set[k] === v); b.onclick = () => { set[k] = v; try { localStorage[`mythos-${k}`] = v; } catch {} applied(); rows(); }; return b; }));
    r.append(t, el('b', '', name), box); return r;
  }));
  const full = document.documentElement.requestFullscreen; if (!full) return;
  const r = el('div', 'row'), t = el('span', 'ic'), b = el('button', 'switch'); t.style.setProperty('--m', 'var(--i-full)'); b.setAttribute('role', 'switch'); b.setAttribute('aria-label', 'Full screen'); b.setAttribute('aria-checked', !!document.fullscreenElement);
  b.onclick = async () => { try { await (document.fullscreenElement ? document.exitFullscreen() : full.call(document.documentElement)); } catch {} rows(); }; r.append(t, el('b', '', 'Full screen'), b); $('rows').append(r);
}
// What went wrong inside, kept for the copied log.
const faults = []; for (const k of ['error', 'unhandledrejection']) addEventListener(k, (e) => { const x = e.reason ?? e.error ?? e.message; faults.push(String(x?.stack ?? x).slice(0, 400)); faults.splice(0, faults.length - 10); });
const opened = (id) => { $(id).hidden = false; $(id).querySelector('.shut').focus({ preventScroll: true }); };
for (const b of document.querySelectorAll('.gear')) b.onclick = () => { rows(); const home = document.body.classList.contains('choosing'); $('quit').hidden = $('book').hidden = home; $('setsay').textContent = home ? 'Settings' : 'Menu'; opened('setup'); };
for (const id of ['setup', 'help', 'tour', 'choice']) { $(id).onclick = (e) => { if (e.target === $(id) || e.target.closest('.shut')) $(id).hidden = true; }; addEventListener('keydown', (e) => { if (e.key === 'Escape') $(id).hidden = true; }); }
$('how').onclick = () => { $('setup').hidden = true; tiles(); opened('help'); };
// The camera comes down for what matters: bosses, a monster's first blow, and blows that end a monster or the duel.
function worth(e, rest) {
  if (set.cam !== 'smart') return set.cam === 'film';
  const key = `${e.slug}${e.p}`, first = !seen.has(key); seen.add(key);
  return first || d.cards[e.slug].level >= 7 || (e.foe && d.cards[e.foe].level >= 7) || rest.some((x) => x.e === 'win' || (x.e === 'destroy' && x.why === 'battle')); // nobody falls far away
}

// ------------------------------------------------------------ drawing
const spell = (kind, p) => spellOf(kind, names[p]), spellName = (kind, p) => (kind === 'field' ? DECK[names[p]][2] : spell(kind, p).name);
const spellFace = (kind, p) => spellCard(spell(kind, p), spellName(kind, p), names[p]);
// Decks with few monsters whose great ones, forms or recipes, wait beside the deck: they show themselves with the greatest of these.
const made = (n) => fused[n]?.filter((c) => c.role === 'form') ?? [], boss_ = (n) => fused[n]?.find(isAce) ?? made(n).at(-1) ?? (decks[n]?.at(-1).level < 5 ? fused[n]?.at(-1) : null) ?? decks[n]?.at(-1);
// What a deck gathers is shown by the thing its power has put on the table, never by the interface: the hour by the clock, who is there for the tank by the lamps of the landing ground (props.js). Here in words, for whoever listens. What is still to be shown does not count yet.
const crew = (p) => (d.stood(p) ? 0 : [0, 1, 2, 3, 4].filter((z) => stands(p, z)).length); // who stands there and could climb in
const TALLY = { Clockwork: (n) => `${n} o’clock, the bell strikes at twelve`, Trooper: (n) => `${n} of 3 on board` }, counted = [0, 0];
const hour = (p) => { const deck = names[p], say = TALLY[deck], own = deck === 'Trooper'; if (!say || (!own && !d.is(p, deck))) return ''; const of = own ? 3 : STYLES[deck].n; if (own) counted[p] = Math.min(3, crew(p)); else if (!ahead.some((x) => x.e === 'count' && x.p === p)) counted[p] = d.side[p].count; if (!fast) world.count(s(p), counted[p], of, counted[p] >= (own ? 3 : 9)); return say(counted[p]); };
const now_ = (p) => { const n = hour(p); return n ? ` ${n}.` : ''; };
const face = (c, p) => (c.type === 'spell' ? spellFace(c.kind, p) : monsterCard(d.cards[c.slug]));
const mine = () => d.player === ME && !busy && d.winner === null;

// ---- the quiet table: what is not needed now is almost gone, and comes back by itself when it changes, at the start of a turn and at a touch of the edge
const body_ = document.body.classList, last_ = [null, null], hush = {}; let press = false, hover = false;
const bide = (k, ms, f) => { clearTimeout(hush[k]); const go = () => (body_.contains('fight') ? (hush[k] = setTimeout(go, 300)) : f()); hush[k] = setTimeout(go, ms); }; // not while a fight hides it
const wake = (ms = 3500) => { body_.add('near'); bide('near', ms, () => body_.remove('near')); }; // the edges: faces, menu, log, the piles in numbers
const swell = (p) => { const e = $('life' + s(p)).parentNode; e.classList.add('big'); bide('life' + s(p), 1900, () => e.classList.remove('big')); };
// The hand: closed it is a small fan; under a finger, for a card that is read and when one of its cards is asked for it opens.
const asks_ = () => ['pay', 'away'].includes(pick?.mode) || !!chance?.pay, shown_ = () => (pick?.card && !pick.mode && !drag?.on ? pick.id : !pick && look?.card ? look.card.id : null);
function unfold() {
  const h = $('hand'), id = shown_(), some = id !== null && held.has(id); for (const [k, b] of held) b.classList.toggle('seen', k === id); h.classList.toggle('some', some);
  const open = !drag?.on && (some || press || hover || asks_() || !!h.querySelector(':focus-visible')); if (!open) h.style.removeProperty('--dx'); h.classList.toggle('open', open); body_.toggle('crowd', open && innerWidth < 1000); }
// It opens round the finger: the card that was touched stays under it.
function widen(x) { const h = $('hand'); if (h.classList.contains('open')) return; const r = h.getBoundingClientRect(), k = +getComputedStyle(h).getPropertyValue('--k') || 0.5, c = r.left + r.width / 2, half = [...h.children].reduce((n, b) => n + b.offsetWidth + (parseFloat(getComputedStyle(b).marginLeft) || 0), 0) / 2, room = Math.max(0, innerWidth / 2 - half - 8); h.style.setProperty('--dx', `${Math.max(-room, Math.min(room, (x - c) * (1 - 1 / k))).toFixed(0)}px`); }
function life(p, now = d.side[p].life, still = fast) { if (last_[s(p)] !== now) { if (last_[s(p)] !== null) swell(p); last_[s(p)] = now; } $('life' + s(p)).parentNode.classList.toggle('low', now <= 2000); $('life' + s(p)).textContent = pt(now); $('life' + s(p)).parentNode.style.setProperty('--k', Math.max(0, Math.min(1, now / RULES.life)).toFixed(3)); world.toll(s(p), now, RULES.life, still); }
const dye = (e, deck) => { e.style.setProperty('--f', DECK[deck][0]); e.style.setProperty('--ft', DECK[deck][1]); }; // a deck's colour, and the letters on it
// Name plate, picture of the deck's boss, how many cards are left in the deck (the number stands on it) and in the rival's hand.
function sign(p) {
  const q = d.side[p], f = $('face' + s(p)), boss = boss_(names[p]), deck = names[p];
  if (f.dataset.deck !== deck) { f.dataset.deck = deck; dye(f.parentNode, deck); f.replaceChildren(); if (boss?.card) f.append(portrait(boss, 2.2)); }
  const h = document.querySelector(`.heap[data-p="${s(p)}"]`), n = q.deck.length; h.firstChild.textContent = n || ''; h.classList.toggle('few', n < 5); h.setAttribute('role', 'img'); h.setAttribute('aria-label', `${n} cards left in ${p === ME ? 'your' : 'the rival’s'} deck`);
  if (p !== ME) { let f = $('fan1'); if (!f) { f = el('i'); f.id = 'fan1'; $('top').append(f); } f.style.setProperty('--n', q.hand.length); f.setAttribute('role', 'img'); f.setAttribute('aria-label', `${q.hand.length} cards in the rival’s hand`); }
}
// The rules are done with a move before its first picture. ahead: its events that are still to be shown; until then a zone looks as it was.
let ahead = [], was = [[], []];
function stands(p, z) {
  const e = ahead.find((x) => x.p === p && x.z === z && ['destroy', 'rise', 'summon', 'soar', 'alight'].includes(x.e));
  return was[p][z] = !e ? d.side[p].field[z] : e.e === 'destroy' || e.e === 'soar' || e.form ? was[p][z] ?? null : null;
}
// The gear a racer is seen in: what is still to be shown does not count yet.
const driven = (p, m, z) => (!m || m.hidden || !d.is(p, 'Racer') ? 0 : ahead.find((x) => x.e === 'gear' && x.p === p && x.z === z)?.was ?? d.gear(m));
// What has gathered under one body: the parts of a machine, the tiers of a cake, the sharks in a belly, cubes. It is seen at the monster itself (tokens.js, and the parts that hang on a machine); here in words, for whoever listens.
const HEAP = { Tech: ['', 'machines'], Candy: ['Candy', 'tiers'], Fish: ['Fish', 'swallowed'], Pixel: ['Pixel', 'cubes'], Arcade: ['Pixel', 'cubes'], Puppet: ['Puppet', 'strings'], Trooper: ['Trooper', 'shots'], Undead: ['Undead', 'pupils'], Bird: ['Bird', 'birds'] }; // the token of a deck, and its word
const grownTo = (p, m) => { const n = m.parts?.length ?? 0, h = HEAP[names[p]]; return m.column ? 'a column' : m.leaf && !m.hidden ? 'in bloom' : m.hidden || !n || !h ? '' : `${n + (names[p] === 'Tech' && !isAce(d.cards[m.slug]) ? 1 : 0)} ${h[1]}`; };
const gain = (p, m, z) => (names[p] === 'Garden' ? ['Garden', m.leaf ? 1 : 0] : m.hidden ? undefined : HEAP[names[p]]?.[0] ? [HEAP[names[p]][0], isAce(d.cards[m.slug]) ? m.parts?.length ?? 0 : 0] : d.is(p, 'Racer') ? ['Racer', driven(p, m, z)] : undefined);
// Whoever the insects have wrapped stands in its zone and blocks it.
const wrapped = (p, z) => { const slug = d.side[p].tomb?.[z]; return slug && !ahead.some((x) => x.p === p && x.z === z && ['wrap', 'destroy'].includes(x.e)) ? { id: `tomb ${p} ${z} ${slug}`, slug, pos: 'def', hidden: false, mummy: true } : null; };
// Who is aimed at, as far as it has been shown: until its shot has been seen.
const aimed_ = (p) => [...[...(d.side[p].aims ?? []), ...(d.side[p].mark !== undefined && d.is(p, 'Starship') && d.ranks(p).length ? [{ id: d.side[p].mark, by: d.side[p].field[d.ranks(p)[0]].id }] : [])].filter((a) => !ahead.some((x) => x.e === 'aim' && x.id === a.id)), ...ahead.filter((x) => x.e === 'shot' && x.p === p).map((x) => ({ id: x.id, by: x.by }))];
// Who is up in the air, and over which zone: only a shadow is seen of him.
const flying = (p) => [...(d.side[p].sky ?? []).flatMap((x) => (x.from ? x.m.parts.map((c, i) => ({ id: c.id, z: x.from[i] })) : [{ id: x.m.id, z: x.z }])).filter((x) => !ahead.some((e) => e.e === 'soar' && e.id === x.id)), ...ahead.filter((e) => e.e === 'alight' && e.p === p).map((e) => ({ id: e.id, z: e.z }))];
const fallen = (p) => { const g = d.side[p].grave, n = ahead.reduce((q, x) => q + ((x.to ?? x.p) !== p ? 0 : x.e === 'snare' || (x.e === 'drop' && !x.kept) || (x.e === 'destroy' && x.why !== 'return' && !x.kept) || x.card === true ? (x.under && x.why !== 'battle' ? 2 : 1) : x.e === 'gale' ? x.n : 0), 0); return n ? g.slice(0, -n) : g; }; // whoever still has to fall does not lie in the graveyard yet
// So many runes of the winter are lit: one for each 1000 life that is seen to be lost, four at most.
const runes_ = (p) => { const x = ahead.find((e) => e.e === 'life' && e.p === p), now = x ? x.now - x.by : d.side[p].life; return Math.max(0, Math.min(4, Math.floor((RULES.life - now) / 1000))); };
const seenSide = (p) => ({ ...d.side[p], sky: flying(p), aims: aimed_(p), knots: d.side[p].field.flatMap((_, z) => { const m = stands(p, z), x = stands(1 - p, 4 - z); return m && x && !x.hidden && d.has(m, 'face') ? [z] : []; }), runes: names[p] === 'Norse' ? runes_(p) : undefined, lone: !!STYLES[names[p]].ace, asleep: !!STYLES[names[p]].ace && d.turn < 3 + p, ready: p === ME && (free_() ? hail_() && CALLING[STYLES[names[ME]].call].rim : mine() && !!tool() && d.makes().length > 0), ground: ahead.some((x) => x.e === 'land' && x.kind === 'field' && x.p === p) ? null : ahead.some((x) => x.ground && x.p === p) ? { type: 'spell', kind: 'field' } : d.side[p].ground, grave: fallen(p), field: d.side[p].field.map((_, z) => { const m = stands(p, z); return m ? { ...m, borne: d.has(m, 'columns'), drive: driven(p, m, z), gain: gain(p, m, z) } : wrapped(p, z); }), back: d.side[p].back.map((c, z) => c ?? (ahead.some((x) => x.p === p && (x.e === 'snare' ? x.z : x.e === 'spell' ? x.from : -1) === z) ? { type: 'spell' } : null)) });
function draw() {
  for (const p of [0, 1]) if (!ahead.some((x) => x.e === 'life' && x.p === p)) life(p, undefined, true); // without a blow the marks are simply there
  $('who1').textContent = titleOf(names[1 - ME]); $('who0').textContent = titleOf(names[ME]); $('top').setAttribute('aria-label', pal ? 'Friend' : 'Rival'); $('low').setAttribute('aria-label', 'You');
  sign(0); sign(1);
  row(0); row(1); hand(); fan();
  for (const b of document.querySelectorAll('.yard')) { const p = +b.dataset.p ? 1 - ME : ME, n = fallen(p).length; b.classList.toggle('full', n > 0); b.firstChild.textContent = n || ''; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} graveyard, ${n} cards`); }
  for (const b of document.querySelectorAll('.beside')) { const p = +b.dataset.p ? 1 - ME : ME, c = b.dataset.k === 'extra' ? d.side[p].extra[0] : d.side[p].ground; b.hidden = !c; if (!c) continue; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} ${c.slug ? `${d.side[p].extra.length} great ones that wait to be called` : `ground, ${spellName(c.kind, p)}`}`); b.classList.toggle('aim', p !== ME && b.dataset.k === 'ground' && goals().back.includes(5)); }
  if (!fast) hour(0), hour(1), world.sync({ side: [seenSide(ME), seenSide(1 - ME)], colors: [DECK[names[ME]][0], DECK[names[1 - ME]][0]], crests: [emblemOf(names[ME]), emblemOf(names[1 - ME])], decks: [names[ME], names[1 - ME]], cards: d.cards, face: (kind, p) => { const q = p ? 1 - ME : ME; return { ...spell(kind, q), kind, name: spellName(kind, q), deck: names[q] }; } });
  $('end').disabled = !mine(); document.body.classList.toggle('yours', d.player === ME); document.body.classList.toggle('done', mine() && !moves());
  tell(); settle(); repile(); refetch(); beckon();
}
// Is there anything left to do this turn? If not, the button for the end of it lights up.
const moves = () => d.hails().length > 0 || d.me.hand.some((c) => playable(c) || d.canDock(c)) || [0, 1, 2, 3, 4].some((z) => d.canPull(z)) || d.me.field.some((m, z) => m?.pos === 'def' && d.canBattle() && d.canTurn(z) && (d.direct(z) || (m.hidden ? 0 : d.atk(ME, m)) > Math.min(...d.foe.field.map((f) => (!f ? 1e9 : f.hidden ? 1e9 : f.pos === 'atk' ? d.atk(1 - ME, f) : d.def(1 - ME, f)))))) || d.me.field.some((m, z) => d.canStart(z)) || d.me.field.some((m, z) => m && d.canAttack(z) && (d.direct(z) || d.foe.field.some((f) => f)));
const row = (p) => { $('f' + s(p)).replaceChildren(...[0, 1, 2, 3, 4].map((z) => zone(p, z))); $('b' + s(p)).replaceChildren(...backs(p)); if (p !== ME) target(); };
// Buttons and numbers lie exactly over the zones of the 3D table, wherever the camera is.
function settle() {
  if (!d || document.body.classList.contains('choosing')) return;
  for (const p of [0, 1]) for (const b of $('b' + p).children) if (b.dataset.back) { const [x, y, w, h] = world.rect(p, +b.dataset.back, true); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; }
  const fight = world.mode !== 'board'; world.open(!fight && !!$('f0').querySelector('.land')); for (const p of [0, 1]) [...$('f' + p).children].forEach((b, z) => world.mark(p, z, circle(b)));
  document.body.classList.toggle('fight', fight); document.body.classList.toggle('between', world.waiting);
  for (const b of document.querySelectorAll('.yard,.beside,.heap')) { const [x, y, w, h] = world.rect(+b.dataset.p, b.dataset.k ?? 'grave'); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; }
  if (fight) return; const dark = world.veil; $('mat').style.opacity = dark > 0.02 ? (1 - dark).toFixed(2) : '';
  for (const p of [0, 1]) [...$('f' + p).children].forEach((b, z) => { b.classList.toggle('faint', world.faint(p, z)); const [x, y, w, h] = world.rect(p, z); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; if (p && b.dataset.z) { const top = world.head(0, 4 - z)?.[1] ?? 1e4; b.style.setProperty('--up', `${Math.max(0, Math.min(26, y + h + 12 - top)).toFixed(0)}px`); } }); // the rival's numbers make way for the head of whoever stands before them
  seat_(); place();
}
// Life lies on the table before its owner: yours at the near left corner, the rival's at the far right one.
let safe_ = null; const notch = () => (safe_ ??= [parseFloat(getComputedStyle($('menu')).left) - 10 || 0, parseFloat(getComputedStyle($('side')).right) - 12 || 0]); // what the notch takes on either side
function seat_() { const wide = innerWidth > innerHeight, [l, r] = notch(); for (const [id, x, z] of [['low', -9.06, 8.55], wide ? ['top', 14.7, -6] : ['top', 9.9, -10.6]]) { const [a, b] = world.floor(x, z), e = $(id), w = e.offsetWidth, h = e.offsetHeight; e.style.transform = `translate(${Math.round(Math.max(w / 2 + 8 + l, Math.min(innerWidth - r - w / 2 - 8, a)))}px,${Math.round(Math.max(h / 2 + 4, Math.min(innerHeight - h / 2 - 4, b)))}px)`; } }
world.onframe = settle; world.under = () => !!document.querySelector('#pile:not([hidden]),#room:not([hidden]),#setup:not([hidden]),#help:not([hidden]),#sure:not([hidden]),#tour:not([hidden]),#choice:not([hidden])'); // a page lies over the table
// The circle on the ground under a zone says what a finger can do there.
const circle = (b) => { const c = b.classList, on = b.getAttribute('aria-pressed') === 'true'; return c.contains('use') ? (b.dataset.pay || 'on') : c.contains('over') || c.contains('call') ? 'over' : b.dataset.land ? 'place' : on ? (c.contains('aim') ? 'give' : 'on') : c.contains('aim') ? 'aim' : ''; };
function zone(p, z) {
  const m = stands(p, z);
  if (!m) return p === ME ? landing(z) : el('div');
  const b = el('button'), c = d.cards[m.slug], known = p === ME || !m.hidden, yet = m.hidden ? 0 : ahead.reduce((n, x) => n + (x.e === 'boost' && x.p === p && (x.z === undefined || x.z === z) ? x.by : x.e === 'gear' && x.p === p && x.z === z ? (x.n - x.was) * d.n(p) : 0), 0), gear = driven(p, m, z), grown = known && grownTo(p, m); // what is still to be shown does not count yet
  b.dataset.z = z;
  if (known) { const n = el('span', `nums ${m.pos}`), a = Math.max(0, (d.player === p && m.pos === 'atk' && !m.hidden ? d.strike(p, m) : d.atk(p, m)) - yet), f = d.def(p, m); /* on its own turn: what it strikes with */ n.append(el('em', a > c.atk ? 'up' : a < c.atk ? 'down' : '', pt(a)), el('em', f > c.defense ? 'up' : f < c.defense ? 'down' : '', pt(f))); b.append(n); if (m.hidden) b.classList.add('veiled'); }
  b.setAttribute('aria-label', `${p === ME ? 'Your' : 'Rival'} ${known ? `${c.name}, ATK ${pt(d.atk(p, m))}, DEF ${pt(d.def(p, m))}` : 'face-down monster'}, ${m.pos === 'atk' ? 'attack' : 'defence'} position${gear ? `, gear ${gear} of 3` : ''}${grown ? `, ${grown}` : ''}`);
  if (chance && touched(p, z)) b.classList.add('aim'); // who strikes, and whom
  if ((d.side[p].hushed || (m.pos === 'atk' && d.faced(p, z))) && known) { b.classList.add('bound'); b.setAttribute('aria-label', `${b.getAttribute('aria-label')}, cannot attack this turn`); }
  if (mine()) {
    if (p === ME) {
      if (pick?.mode === 'tribute') { b.classList.add('aim'); b.setAttribute('aria-pressed', pick.give.includes(z)); }
      else if (pick?.mode === 'call') b.setAttribute('aria-pressed', false);
      else if (pick?.mode) { b.setAttribute('aria-pressed', !pick.card && pick.z === z); if (pick.mode === 'give' ? d.gives(pick.z).includes(z) : goals().own.includes(z)) b.classList.add('aim'); }
      else { b.setAttribute('aria-pressed', pick?.z === z); if (d.canAttack(z) || d.canStart(z)) b.classList.add('can'); }
      if (drag?.on && pick?.card && !pick.mode && d.canDock(pick.card) && d.docks().includes(z)) b.classList.add('aim');
      if (m.attacked || m.stuck || d.faced(ME, z) || m.late === d.turn || d.me.hushed || !d.canBattle()) b.classList.add('rest');
    } else if (pick?.mode ? goals().foe.includes(z) : pick?.z !== undefined && d.canAttack(pick.z)) b.classList.add('aim');
  }
  b.onclick = () => (p === ME ? tapMine(z) : tapRival(z));
  return b;
}
// What the chosen card or power may be aimed at: zones of your own monsters, of the rival's, of the cards behind them (5: the ground).
const NONE = { own: [], foe: [], back: [] };
function goals() {
  if (pick?.mode === 'dock' && mine()) return { ...NONE, own: d.docks() }; if (pick?.mode === 'pull' && mine()) return { ...NONE, foe: [0, 1, 2, 3, 4].filter((z) => d.canPull(z)) }; if (pick?.mode !== 'aim' || !mine()) return NONE; const x = pick.card ?? d.me.field[pick.z], a = pick.card && d.aims(x); if (a) return { ...NONE, own: a };
  const l = d.marks(x) ?? []; return d.rear(x) ? { ...NONE, back: l } : { ...NONE, foe: l.filter((z) => z < 5), own: l.filter((z) => z > 4).map((z) => z - 5) };
}
// What is going on while you are asked: who strikes, arrives or is meant by a spell.
function touched(p, z) {
  const c = d.chain, q = p === d.player; if (!c || c.when === 'set') return false; if (c.when !== 'spell') return q ? c.z === z : c.when === 'attack' && c.t === z;
  return !d.rear(c.card) && ((q && c.z === z) || c.at === (q ? z + 5 : z));
}
// A free zone takes the chosen monster.
function landing(z) {
  const c = pick?.card;
  if (!mine() || pick?.mode || c?.type !== 'monster' || !d.canSummon(c) || d.cost(c) || !d.openly(c) || !d.vacant(ME, z)) return el('div');
  const b = el('button', 'land'); b.dataset.land = z; b.setAttribute('aria-label', `Summon to zone ${z + 1}`); b.onclick = () => summon(c, false, z);
  return b;
}
// Which one? The rivals that can be chosen light up once.
const call = () => { for (const b of $('f1').children) if (b.classList.contains('aim')) { b.classList.remove('call'); void b.offsetWidth; b.classList.add('call'); } };
// With nobody in the way, the rival's own plate is the target.
const open_ = () => mine() && pick?.z !== undefined && !pick.mode && d.canAttack(pick.z) && d.direct(pick.z), tall = matchMedia('(orientation:portrait)');
const below = () => tall.matches && goals().back.includes(5); // upright there is no room for the ground's card: the plate stands for it
const target = () => $('top').classList.toggle('aim', open_() || below());
$('top').onclick = (e) => { if (!d) return; if (open_()) attack(pick.z, null); else if (below()) aimed(5); else see({ p: 1 - ME, deck: true }); };
// The cards in the hand keep their elements, so that a finger that holds one never loses it.
const held = new Map();
function hand() {
  const l = [...d.side[ME].hand.filter((c) => !ahead.some((x) => (x.e === 'draw' && x.card?.id === c.id) || (x.tide && x.id === c.id)))], h = $('hand'); for (const id of held.keys()) if (!l.some((c) => c.id === id)) held.delete(id);
  const now = l.map(handCard); h.style.setProperty('--n', Math.max(l.length, 4)); now.forEach((b, i) => b.style.setProperty('--t', i - (l.length - 1) / 2));
  if (now.length !== h.children.length || now.some((b, i) => b !== h.children[i])) h.replaceChildren(...now);
  h.style.setProperty('--of', l.length); unfold();
}
// ---- calling the great ones with the deck's own card (Cook, Tie, Bond, Quick Change: STYLES.X.call, Duel.recipe). One look for every way of calling: real cards side by side, under each small pictures of what it takes; what is not there is dim.
// It opens from the card in the hand, with whoever can be called now, and one touch calls; if nobody can, all are shown with what they lack. And it opens from the pile beside the deck, with everybody: a touch shows one of them more closely.
// pick { mode: 'call', card, to, z }: to, the one that is meant; z, the hero who is to change. Without a card of the hand, in the rival's turn or for the rival's pile it is look { p, calls: true, to }.
const tool = () => (pick?.card?.kind === 'make' ? pick.card : d.side[ME].hand.find((c) => d.brings(c.kind))), calling = () => (pick?.mode === 'call' ? { p: ME, ...pick } : look?.calls ? look : null);
const round_ = (c, cls = '') => { const i = el('i', cls); i.append(portrait(c)); return i; };
const what = (x) => (x.z !== undefined ? d.side[ME].field[x.z]?.slug : [d.side[ME].hand, ...d.side.map((q) => q.grave)].flat().find((c) => c.id === x.id)?.slug); // a zone, a card of the hand or of a graveyard
const waits = (p, z) => { const l = (p === ME ? d.calls(p).map((x) => (z === undefined || d.info(x.card).role !== 'form' ? x : d.recipe(x.card, z, p))) : d.side[p].extra.map((card) => ({ card, of: [], missing: NEEDS[card.slug] ?? (isAce(d.cards[card.slug]) ? d.offer(p, []).missing : []), ok: false })).slice(0, STYLES[names[p]].ace ? 1 : undefined)); if (p === ME && calling()?.give) l[0] = d.recipe(l[0].card, undefined, ME, calling().give); return l.sort((a, b) => d.info(a.card).atk - d.info(b.card).atk); }; // what lies in the rival's hand stays unknown: only what it is made of
const serve = (x) => { if (free_()) return hail(x); const c = tool(), z = pick?.z; if (!c || !x.ok || !mine()) return; look = pick = null; $('calls').replaceChildren(); act({ a: 'play', id: c.id, as: x.card.id, ...(z === undefined ? {} : { z }) }); };
const sum = (slug) => (LOOPS[slug] && d.cards[slug].deck === 'Topology' ? LOOPS[slug] : 0); // the knots are counted
function parts(x, p, first) { // first: the card that calls is shown as well
  const e = el('span', 'parts'), put = (c, on) => { const i = round_(d.cards[c], on ? 'on' : ''); i.title = short(d.cards[c]); if (sum(c)) i.append(el('b', '', sum(c))); e.append(i); };
  if (first && !bare(p)) { const i = el('i', p === ME && !tool() ? 'tool' : 'tool on'), q = new Image(); q.alt = ''; q.src = artOf('make', names[p]); i.title = spellName('make', p); i.style.boxShadow = `0 0 0 2px ${CALLING[STYLES[names[p]].call].rim}`; i.append(q); e.append(i); }
  if (x.why && !x.missing.length) return el('span', 'why', WHY[x.why]); for (const y of x.of) { put(what(y), true); if (y.z !== undefined && STYLES[names[p]].ace) for (const c of d.side[p].field[y.z]?.parts ?? []) put(c.slug, true); } for (const slug of x.missing) put(slug, p !== ME);
  if (p === ME && d.fee(x.card)) { const n = el('b', 'fee', `−${pt(d.fee(x.card))}`); n.style.setProperty('--m', 'var(--i-heart)'); e.append(n); } if (p === ME && d.asks(x.card)) { const n = el('b', 'fee', '−1'); n.style.setProperty('--m', 'var(--i-hand)'); e.append(n); } return e;
}
let near_ = null; // the one under the finger: what it would take lights up before it is called
function lights() { // on the table a white circle under each, in the hand they stand up; an ace that needs no card shows who pays as soon as the price is there, in the colour of its idea
  const o = calling(), rest = !o && !pick && hail_(), rim = free_() ? CALLING[STYLES[names[ME]].call].rim : '', l = rest ? rest.of : !o || o.p !== ME ? [] : near_ ? near_.of : fanned.filter((x) => x.ok || x.card.id === o.to).flatMap((x) => x.of);
  for (const b of $('f0').children) if (b.dataset.z) b.dataset.pay = rim, b.classList.toggle('use', l.some((x) => x.z === +b.dataset.z)); for (const [id, b] of held) b.style.setProperty('--pay', rim || '#fff'), b.classList.toggle('kin', l.some((x) => x.id === id));
}
let fanned = [];
function fan() {
  const o = calling(), box = $('calls'); near_ = null; document.body.classList.toggle('calls', !!o); if (!o) { fanned = []; box.replaceChildren(); return lights(); }
  const all = waits(o.p, o.z), can = all.filter((x) => x.ok), own_ = !!o.card; fanned = own_ && can.length ? can : all; const bare_ = free_(o.p); if (own_ && fanned.length === 1 && can.length) pick.to = o.to = fanned[0].card.id; const alone = fanned.length === 1 || !own_;
  box.style.setProperty('--n', fanned.length); box.setAttribute('aria-label', o.p === ME ? 'Waiting beside your deck' : 'Waiting beside the rival’s deck');
  box.replaceChildren(...fanned.map((x) => {
    const b = el('button', 'called'), c = d.cards[x.card.slug]; b.dataset.as = x.card.id; b.dataset.slug = c.slug; b.append(monsterCard({ ...c, extra: true }), parts(x, o.p, !own_)); if (sum(c.slug)) b.append(el('b', 'sum', sum(c.slug))); b.classList.toggle('ok', x.ok && (own_ || bare_ || !!tool())); b.setAttribute('aria-pressed', o.to === x.card.id);
    b.setAttribute('aria-label', `${short(c)}${o.p !== ME ? '' : x.ok ? ', everything is there' : `, still needs ${x.missing.map((n) => short(d.cards[n])).join(' and ') || 'a free zone'}`}`);
    for (const k of ['pointerdown', 'pointerenter', 'focus']) b.addEventListener(k, () => { near_ = x; lights(); }); for (const k of ['pointerleave', 'pointercancel', 'blur']) b.addEventListener(k, () => { near_ = null; lights(); });
    b.onclick = () => { if ((!alone || (bare_ && mine())) && x.ok) return serve(x); const at = pick?.mode === 'call' ? pick : look; if (at.to === x.card.id) { if (own_ && x.ok) return serve(x); return enlarge(b.querySelector('.card')); } at.to = x.card.id; draw(); }; return b;
  })); lights();
}
// ---- an ace that can be called by a touch: it needs no card (CALL.stack, CALL.sum), or its card is in the hand (CALL.ritual). As soon as its price is there it glows beside the deck, and so do those who pay. A tap on it shows it large, a tap on that one calls it; a tap on another of yours meanwhile lets that one pay instead.
const WHY = { turn: 'From your second turn on', one: 'It stands there already', barred: 'Not this turn', room: 'Needs a free zone' };
const bare = (p) => !!CALL[STYLES[names[p]].call]?.free, free_ = (p = ME) => bare(p) || (!!STYLES[names[p]].ace && p === ME && !!tool()), hail_ = () => (free_() && mine() ? d.calls().find((x) => x.ok) : undefined);
const hail = (x) => { if (!x.ok || !mine()) return; const card = bare(ME) ? null : tool(); look = pick = null; $('calls').replaceChildren(); world.relic?.(s(ME)); act({ ...(card ? { a: 'play', id: card.id } : { a: 'call' }), as: x.card.id, tributes: x.of.flatMap((y) => y.z ?? []), ids: x.of.flatMap((y) => y.id ?? []) }); };
function trade(y) { // y: { z } or { id }. True: the tap was meant for the price
  const o = calling(), x = free_() && o?.p === ME && mine() && waits(ME)[0]; if (!x?.ok) return false; if (x.of.some((q) => q.z === y.z && q.id === y.id)) return true;
  const g = d.trade(x.card, x.of, y); if (g) { (pick?.mode === 'call' ? pick : look).give = g; draw(); } return !!g;
}
const extra = (c) => !!(c.extra ?? d.cards[c.slug]?.extra), needs = (c) => d.cost(c, ME);
const settable = (c) => mine() && d.canSet(c);
const playable = (c) => mine() && (c.type === 'spell' ? d.canPlay(c) : d.canSummon(c) || d.canDock(c));
function handCard(c) {
  let b = held.get(c.id); const ok = playable(c), cost = c.type === 'monster' ? needs(c) : 0;
  if (!b) {
    b = el('button'); held.set(c.id, b); b.append(face(c, ME)); for (const i of b.querySelectorAll('img')) i.decoding = 'sync'; b.dataset.id = c.id;
    b.setAttribute('aria-label', c.type === 'spell' ? spellName(c.kind, ME) : `${d.cards[c.slug].name}${cost ? `, needs ${cost} of your monsters` : ''}`);
    b.onclick = () => { if (gives(c) || trade({ id: c.id })) return; if (!mine()) return see({ p: ME, card: c }); look = null; pick = pick?.id === c.id ? null : { id: c.id, card: c }; draw(); };
  }
  const giving = ['pay', 'away'].includes(pick?.mode) || !!chance?.pay, give = giving; // a card of the hand is given for something, or put away
  b.classList.toggle('no', pick?.mode === 'call' ? c !== tool() : giving ? !give : mine() && !ok && !d.brings(c.kind)); b.classList.toggle('give', give); b.setAttribute('aria-pressed', pick?.id === c.id || (pick?.mode === 'away' && pick.ids.includes(c.id)));
  return b;
}
const CALLS = new Set(['Magician']); // decks whose small ones come from nowhere
const PULL = { Starship: ['Mark', 'aim'] }; // what is done once a turn to a rival monster: the button and its sign
// How many monsters have to be given up; lit: already chosen (or there at all).
const verb = () => { const { verb, name } = STYLES[names[ME]].make ?? STYLES[names[ME]]; return verb ?? name; }; // the button is named like the card
const flames = (n, lit = 0, what = 'Tribute') => el('span', 'flames', `${what} ${Math.min(n, lit)}/${n}`);

const priceOf = (slug) => { const f = EFFECTS[slug]; return f?.cost === 'life' && ['heart', `−${pt(f.pay)}`]; }; // life that is paid, on the button that pays it
// Whatever is selected: its card, round buttons right beside it, and the sentence for screen readers and the small "i".
function tell() {
  const acts = [], add = (name, sign, f, main = !acts.length, price) => { const b = el('button', main ? 'act pane main' : 'act pane'); b.dataset.act = name; b.title = name; b.setAttribute('aria-label', name); b.style.setProperty('--m', `var(--i-${sign})`); if (sign !== 'x') b.append(el('span', '', name)); b.onclick = f; if (price) { const e = el('i', 'price', `${price[1]}`); e.style.setProperty('--m', `var(--i-${price[0]})`); b.append(e); b.setAttribute('aria-label', `${name}, costs ${price[1]} ${price[0] === 'heart' ? 'life' : 'of your monsters'}`); } acts.push(b); }, back = () => { add('Back', 'x', () => { pick = null; draw(); }); acts.at(-1).className = 'act small'; };
  const pulls = () => { if (look.p === ME && mine() && [0, 1, 2, 3, 4].some((z) => d.canPull(z))) add(...PULL[names[ME]], () => { look = null; pick = { mode: 'pull' }; draw(); }); }; // the mark of the ships
  let text = '', big = null, head = '', hint = '';
  if (chance) {
    const c = d.side[ME].back[chance.i], x = spell(c.kind, ME); if (!look) { big = face(c, ME); text = x.text; }
    hint = look ? 'A question is still open.' : `${{ summon: 'A monster arrives.', attack: 'The rival attacks.', spell: 'The rival plays a spell.', set: 'The rival sets a card.', fall: 'Your hero is destroyed.' }[chance.when] ?? 'The rival opens a card.'} ${chance.pay ? 'Choose the card you give for it.' : 'Open this card?'}`;
    if (look) { add('Back', 'x', () => { look = null; draw(); }); acts.at(-1).className = 'act small'; } // another card is open: first back to the question
    else if (chance.pay) { acts.push(flames(1, 0, 'Give')); add('Back', 'x', () => { chance.pay = false; draw(); }); acts.at(-1).className = 'act small'; }
    else { add('Use', 'spark', () => { if (c.kind === 'deny' && d.side[ME].hand.length > 1) { chance.pay = true; draw(); } else chance.ok(chance.i); }); add('Pass', 'next', () => chance.ok(null), false); }
  }
  if (pick?.mode === 'pull') { text = rule(ME); hint = 'Choose the monster all ships aim at.'; back(); }
  else if (pick?.mode === 'away') { hint = `Six cards stay in your hand. Choose ${pick.over - pick.ids.length} to put away.`; acts.push(flames(pick.over, pick.ids.length, 'Put away')); back(); }
  else if (calling()) { // the fan says who can be called; here only the one that is meant, what it does, and the button
    const o = calling(), x = fanned.find((y) => y.card.id === o.to); if (x && EFFECTS[x.card.slug]) { head = short(d.cards[x.card.slug]); text = own(x.card.slug); }
    if (x?.ok && o.p === ME && mine() && (free_() || tool())) add(verb(), CALLING[STYLES[names[ME]].call].sign, () => serve(x), true, priceOf(x.card.slug)); add('Back', 'x', () => { pick = look = null; draw(); }); acts.at(-1).className = 'act small';
  }
  else if (pick?.card) {
    const c = pick.card;
    big = face(c, ME);
    if (c.type === 'spell') {
      const x = spell(c.kind, ME); text = x.text;
      if (pick.mode === 'aim') { hint = d.aims(c) ? 'Choose one of your monsters.' : 'Choose what it hits.'; back(); }
      else if (d.brings(c.kind)) { if (mine()) add(verb(), CALLING[STYLES[names[ME]].call].sign, () => playSpell(c), playable(c)); }
      else { if (playable(c) && !x.trap) add('Play', 'spark', () => playSpell(c), true, c.kind === 'smite' && ['heart', `−${x.n}`]); if (settable(c)) add('Set', 'veil', () => act({ a: 'set', id: c.id })); }
    } else {
      const cost = needs(c);
      text = own(c.slug);
      if (pick.mode === 'dock') { hint = names[ME] === 'Candy' ? 'Choose the one it goes onto.' : 'Choose the machine it snaps onto.'; back(); }
      else if (pick.mode === 'tribute') { hint = `Choose ${cost - pick.give.length} of your monsters to give up.`; acts.push(flames(cost, pick.give.length)); back(); }
      else if (mine() && d.canSummon(c)) { const n = cost && ['flame', cost]; if (d.openly(c)) add('Summon', 'rise', () => summon(c, false), true, n); add('Set', 'veil', () => summon(c, true), !acts.length, n); }
      else if (mine() && !d.me.summoned && cost) { hint = `Needs ${cost} of your monsters as tribute.`; const e = flames(cost, d.me.field.filter(Boolean).length); e.classList.add('short'); acts.push(e); }
      if (!pick.mode && mine() && d.canDock(c)) add(names[ME] === 'Candy' ? 'Stack' : 'Snap', CALLING.stack.sign, () => { const l = d.docks(); if (l.length === 1) return act({ a: 'dock', id: c.id, z: l[0] }); pick.mode = 'dock'; draw(); }, !acts.length);
    }
  } else if (pick?.z !== undefined) {
    const z = pick.z, m = d.side[ME].field[z];
    if (m) {
      [big, text] = body(ME, m);
      if (mine() && pick.mode) { hint = { pay: 'Choose the card you give for it.', give: 'Choose the monster you give up for it.', aim: 'Choose what it hits.' }[pick.mode]; if (pick.mode !== 'aim') acts.push(flames(1, 0, 'Give')); back(); }
      else if (mine()) {
        const prey = d.canAttack(z) ? d.foe.field.map((f, i) => (f ? i : -1)).filter((i) => i >= 0) : []; // one in the way: straight at it; several: they light up, and one is chosen
        if (d.canAttack(z) && d.direct(z)) add('Attack', 'atk', () => attack(z, null)); else if (prey.length) add('Attack', 'atk', () => (prey.length === 1 ? attack(z, prey[0]) : call()));
        if (d.canSplit(z)) add(names[ME] === 'Topology' ? 'Untie' : 'Take apart', 'deck', () => act({ a: 'split', z }), false);
        if (d.canTurn(z)) { const guard = m.pos === 'atk'; add(guard ? 'Defend' : 'To attack', guard ? 'def' : 'atk', () => act({ a: 'turn', z }), false); }
        if (d.canStart(z)) add('Power', 'spark', () => power(z), !acts.length, priceOf(m.slug)); if (d.me.hushed) hint = 'Your monsters cannot attack this turn.';
      }
    }
  } else if (look && !look.calls) {
    if (look.card) { const c = look.card; big = face(c, look.p); if (c.type === 'spell') { const x = spell(c.kind, look.p); text = x.text; if (c.kind === 'way' && c.up) { text += now_(look.p); pulls(); } } else text = own(c.slug); }
    else if (look.deck) { const { ace } = STYLES[names[look.p]]; big = ace ? monsterCard(d.cards[ace]) : spellFace('way', look.p); text = rule(look.p); if (ace); else if (!d.on(look.p)) hint = 'Works once this card is on the table.'; else { text += now_(look.p); pulls(); } }
    else if (d.side[look.p].field[look.z]) { [big, text] = body(look.p, d.side[look.p].field[look.z]); if (mine() && look.p !== ME && d.canPull(look.z)) { const t = look.z; add(...PULL[names[ME]], () => act({ a: 'pull', t })); } }
    else look = null;
  }
  const on = !!((pick && pick.mode !== 'away') || look || chance); // upright the card would lie over what is aimed at
  $('big').replaceChildren(...(big ? [big] : [])); $('title').textContent = head || (big?.querySelector('b')?.textContent ?? ''); $('lore').textContent = text; $('lore').classList.toggle('tale', !!big?.dataset.slug && !EFFECTS[big.dataset.slug]); $('hint').textContent = hint;
  // Everything about what was touched stands right at it: its small picture (a touch makes it large), what it does, the moves. Your own monster shows only its moves, unless it has a power of its own.
  const at = $('pile').hidden && $('log').hidden && (calling() ? $('calls') : anchor()), strip = [], card_ = $('big').firstChild, ofHand = at?.closest?.('#hand'), wordy = (big || calling()) && text && !(pick?.z !== undefined && !EFFECTS[big.dataset.slug]) && !(pick?.mode && pick.mode !== 'call' && !chance), named = head || big?.querySelector('b')?.textContent;
  if (at && card_ && !ofHand && !(pick?.mode && !chance)) { const b = el('button', 'mini'), c = card_.cloneNode(true); b.append(c); b.setAttribute('aria-label', 'Read the card'); b.onclick = () => enlarge(card_); strip.push(b); }
  if (at && wordy) { const say = calling() || !big?.dataset.slug || EFFECTS[big.dataset.slug] || chance, b = el('button', 'word', say ? text : ''); if (named) b.prepend(el('b', '', named)); b.onclick = () => { const q = calling() ? $('calls').querySelector('[aria-pressed=true] .card') : card_; q ? enlarge(q) : see(null); }; strip.push(b); } else if (at && !big && text && look?.deck) strip.push(el('p', 'word', text));
  $('acts').classList.toggle('talks', strip.some((x) => x.className === 'word')); $('acts').replaceChildren(...strip, ...acts); body_.toggle('strip', !!at);
  $('say').dataset.of = look && look.p !== ME && !chance ? (pal ? 'Friend\u2019s card' : 'Rival\u2019s card') : ''; $('info').classList.toggle('theirs', !!$('say').dataset.of); for (const [id, p] of [['low', ME], ['top', 1 - ME]]) { const on = !!look?.deck && look.p === p; $(id).classList.toggle('told', on); for (const b of document.querySelectorAll(`:is(.yard,.heap)[data-p="${s(p)}"]`)) b.classList.toggle('told', on); } /* how many cards he has: told when he is asked */ $('info').classList.toggle('open', on && !body_.contains('strip') && !calling() && !(pick?.mode === 'aim' && tall.matches)); document.body.classList.toggle('picked', !!pick?.card); document.body.classList.toggle('chosen', pick?.z !== undefined); unfold(); room4();
}
// On a phone on its side the card gives way to a long sentence, so that your own life stays in sight.
const flat = matchMedia('(max-height:560px) and (orientation:landscape)');
function room4() {
  const i = $('info'), past = () => $('say').getBoundingClientRect().bottom + 6 - $('low').getBoundingClientRect().top; i.classList.remove('tight'); i.style.removeProperty('--less');
  if (!flat.matches || !$('lore').textContent || !$('big').firstChild || past() <= 0) return;
  const card = $('big').firstChild, w = card.offsetWidth, k = w / card.offsetHeight; let less = past() * k; if (w - less <= 130) { i.classList.add('tight'); less = past() * k; } i.style.setProperty('--less', `${Math.ceil(less)}px`); // below 130 px a card no longer shows its name: the sentence says it
}
// What a deck's own rule does, and a monster on the field with the values it has just now.
const rule = (p) => STYLES[names[p]].text;
const own = (slug) => (EFFECTS[slug] ? effectText(slug, d.cards[slug].role) : d.cards[slug].lore.match(/^.*?[.!?](?= |$)/)[0]); // what this monster does; for a plain one how its story begins
const body = (p, m) => (p === ME || !m.hidden ? [monsterCard(d.cards[m.slug], d.atk(p, m), d.def(p, m)), own(m.slug)] : [cardBack(), '']);

// ------------------------------------------------------------ looking: any card, at any time, also while the other one plays
// { p, z } a monster, { p, card } a card from the hand, a set card of yours or one from a graveyard, { p, deck: true } a deck's rule.
let look = null;
function see(x) {
  const same = look && ['p', 'z', 'card', 'deck'].every((k) => look[k] === x?.[k]); look = same ? null : x;
  if (pick) { pick = null; draw(); } else tell();
}
// ---- the log: every move of the duel, newest at the bottom
const log = createLog({ get d() { return d; }, get names() { return names; }, get me() { return ME; }, spellName, foe: () => (pal ? 'Friend' : 'Rival'), see: (x) => { if (!$('over').hidden) $('log').append($('info')); see(x); } }); // after the end the table is veiled: the card shows itself in the log's own layer
function lines(stay) { const l = $('lines'), at = l.scrollTop, end = l.scrollHeight - l.clientHeight - at < 40; l.replaceChildren(...log.lines()); l.scrollTop = stay && !end ? at : 1e6; } // whoever reads further up is left in peace
$('book').onclick = $('story').onclick = $('jot').onclick = () => { if (!d) return; $('pile').hidden = $('setup').hidden = true; $('log').hidden = false; lines(); $('log').querySelector('.shut').focus({ preventScroll: true }); };
const unlog = () => { if ($('log').hidden) return false; $('log').hidden = true; if (look) see(null); $('side').before($('info')); return true; };
$('log').onclick = (e) => { if (e.target === $('log') || e.target.closest('.shut')) unlog(); };
async function copy(t) { // the old way still works where a page may not use the clipboard
  try { await navigator.clipboard.writeText(t); return true; } catch {}
  const e = el('textarea'); e.value = t; e.setAttribute('readonly', ''); e.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.append(e); e.select(); let ok = false; try { ok = document.execCommand('copy'); } catch {} e.remove(); return ok;
}
$('copylog').onclick = async () => { // for reports: the duel in words, how it can be replayed, and what went wrong inside
  const t = `Mythos, ${names[ME]} (you) against ${names[1 - ME]}, seed ${d.seed ?? '?'}, ${innerWidth}×${innerHeight}\n\n${log.text()}${faults.length ? `\n\nErrors:\n${faults.join('\n')}` : ''}\n`;
  const how = await copy(t) ? 'done' : 'no'; $('copylog').classList.add(how); setTimeout(() => $('copylog').classList.remove(how), 1400);
};
// A graveyard lies open to both, at any time.
let piled = null; // whose lies open, and how many cards were in both
const meals = (p) => { const o = calling(), x = o ? (o.p === ME && free_() ? waits(ME)[0] : null) : pick ? null : hail_(); return x?.ok ? x.of.filter((y) => y.z === undefined && d.side[p].grave.some((c) => c.id === y.id)) : []; }; // who is offered out of this graveyard: it glows, and there another one can be chosen
function pile(p, quiet) {
  const l = d.side[p].grave; $('log').hidden = true; piled = [p, ...d.side.map((q) => q.grave.length)];
  $('whose').replaceChildren(...[ME, 1 - ME].map((q) => { const b = el('button', ''), f = $('face' + s(q)).cloneNode(true); f.removeAttribute('id'); dye(b, names[q]); b.append(f, el('b', '', q === ME ? 'You' : pal ? 'Friend' : 'Rival'), el('span', 'n', d.side[q].grave.length)); b.setAttribute('aria-pressed', q === p); b.onclick = () => { if (look) see(null); pile(q); }; return b; }));
  $('cards').classList.toggle('none', !l.length);
  const pays_ = meals(p).map((x) => x.id); $('cards').replaceChildren(...[...l].reverse().map((c) => { const b = el('button'); b.append(face(c, p)); b.setAttribute('aria-label', c.type === 'spell' ? spellName(c.kind, p) : d.cards[c.slug].name); if (pays_.includes(c.id)) { b.setAttribute('aria-pressed', true); b.firstChild.style.boxShadow = `0 0 0 4px ${CALLING[STYLES[names[ME]].call].rim}`; } b.onclick = () => { if (trade({ id: c.id })) { $('pile').hidden = true; return draw(); } see({ p, card: c }); }; return b; }));
  $('pile').style.setProperty('--f', DECK[names[p]][0]); $('pile').hidden = false; if (!quiet) $('shut').focus({ preventScroll: true });
}
const repile = () => { if ($('pile').hidden || choosing() || d.side.every((q, i) => q.grave.length === piled[i + 1])) return; const at = $('cards').scrollTop; pile(piled[0], true); $('cards').scrollTop = at; };
const shut = () => { if (choosing()) return; $('pile').hidden = true; if (look) see(null); };
$('shut').onclick = shut; $('pile').onclick = (e) => { if (e.target === $('pile') || e.target === $('cards')) shut(); };
// It lights up under the mouse, and while the card in your hand would call somebody back from it.
const beckon = () => { for (const b of document.querySelectorAll('.yard')) world.yard(+b.dataset.p, b.matches(':focus-visible') || (matchMedia('(hover:hover)').matches && b.matches(':hover')) || (b.dataset.p === '0' && pick?.card?.kind === 'revive') || meals(+b.dataset.p ? 1 - ME : ME).length > 0); };
for (const b of document.querySelectorAll('.yard')) { b.onclick = () => { if (d) pile(+b.dataset.p ? 1 - ME : ME); }; for (const e of ['pointerenter', 'pointerleave', 'focus', 'blur']) b.addEventListener(e, beckon); }
for (const b of document.querySelectorAll('.beside')) b.onclick = () => { // the great ones that wait to be called, and the spell of the ground: open to both
  if (!d) return; const p = +b.dataset.p ? 1 - ME : ME, all = b.dataset.k === 'extra'; if (all ? !d.side[p].extra.length : !d.side[p].ground) return; if (b.classList.contains('aim')) return aimed(5); if (!all) return see({ p, card: d.side[p].ground });
  const open = calling()?.p === p && !calling().card; pick = null; look = open ? null : { p, calls: true, to: d.side[p].extra.length === 1 || STYLES[names[p]].ace ? d.side[p].extra[0].id : null }; draw();
};
$('low').onclick = (e) => { if (d) see({ p: ME, deck: true }); };
function backs(p) { // set cards: yours can be looked at, the rival's only when they lie open
  const hits = p === ME ? [] : goals().back;
  return d.side[p].back.map((c, z) => { if (!c || (p !== ME && !c.up && !hits.includes(z))) return el('div'); const b = el('button', 'set'); b.dataset.back = z; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} card, ${p !== ME && !c.up ? 'set' : spellName(c.kind, p)}${c.up && c.kind === 'way' && hour(p) ? `, ${hour(p)}` : ''}`);
    if (hits.includes(z)) { b.classList.add('aim'); b.onclick = () => aimed(z); return b; }
    if (p === ME && chance?.may.includes(z)) { b.classList.add('aim'); b.setAttribute('aria-pressed', chance.i === z); b.onclick = () => { chance.i = z; chance.pay = false; look = null; draw(); }; return b; }
    const use = p === ME && mine() && !c.up && !spell(c.kind, p).trap; if (use) b.setAttribute('aria-pressed', pick?.id === c.id); // played from the table like from the hand
    b.onclick = () => { if (!use) return see({ p, card: c }); look = null; pick = pick?.id === c.id ? null : { id: c.id, card: c, back: z }; draw(); }; return b; });
}

// ------------------------------------------------------------ the player's moves
function tapMine(z) {
  if (!mine()) return see({ p: ME, z }); if (trade({ z })) return;
  look = null;
  if (pick?.mode === 'tribute') {
    const g = pick.give, i = g.indexOf(z), c = pick.card; if (i >= 0) g.splice(i, 1); else g.push(z);
    const pay = d.pays(c, g) ? g : d.pays(c, [z]) ? [z] : null; if (pay) return act({ a: 'summon', id: c.id, hidden: pick.hidden, tributes: pay, to: pick.to ?? pay[0] }); // some count as two
    return draw();
  }
  if (pick?.mode === 'call') { if (d.calls().some((x) => d.info(x.card).role === 'form' && d.recipe(x.card, z).ok)) pick.z = z; else pick = null; return draw(); } // which of two heroes
  if (pick?.mode === 'give') { if (!d.gives(pick.z).includes(z)) return; pick.paid.tributes = [z]; return power(pick.z, true); }
  if (pick?.mode === 'dock') return goals().own.includes(z) ? act({ a: 'dock', id: pick.id, z }) : undefined;
  if (pick?.mode) { if (!goals().own.includes(z)) return; return pick.card && d.aims(pick.card) ? act({ a: 'play', id: pick.card.id, z }) : aimed(z + 5); }
  pick = pick?.z === z ? null : { z }; draw();
}
// Something was chosen for the card or the power, numbered as in Duel.marks.
const aimed = (at) => (pick.mode === 'pull' ? act({ a: 'pull', t: at }) : pick.card ? act({ a: 'play', id: pick.card.id, at }) : act({ a: 'power', z: pick.z, ...pick.paid, at }));
// A monster's own power: first what is given for it, then what it hits.
function power(z, paid) {
  const m = d.me.field[z], { cost } = EFFECTS[m.slug], l = d.marks(m); if (!paid) pick = { z, paid: {} };
  if (!paid && (cost === 'card' || cost === 'give')) { pick.mode = cost === 'card' ? 'pay' : 'give'; return draw(); }
  if (l?.length > 1) { pick.mode = 'aim'; return draw(); }
  act({ a: 'power', z, ...pick.paid, ...(l ? { at: l[0] } : {}) });
}
// A card of the hand was tapped while one has to be given or put away.
function gives(c) {
  if (chance?.pay) { chance.ok(chance.i, c.id); return true; }
  if (!mine() || !['pay', 'away'].includes(pick?.mode)) return false;
  if (pick.mode === 'pay') { pick.paid.id = c.id; power(pick.z, true); return true; }
  const i = pick.ids.indexOf(c.id); if (i >= 0) pick.ids.splice(i, 1); else pick.ids.push(c.id);
  if (pick.ids.length === pick.over) act({ a: 'finish', ids: pick.ids }); else draw(); return true;
}
function endTurn() { // more than six cards do not stay in the hand
  const over = d.me.hand.length - RULES.most; if (!mine() || over <= 0) return act({ a: 'finish' });
  look = null; pick = { mode: 'away', ids: [], over }; draw();
}
function tapRival(z) {
  if (mine() && pick?.mode) { if (goals().foe.includes(z)) aimed(z); return; }
  if (mine() && pick?.z !== undefined && d.canAttack(pick.z)) return attack(pick.z, z);
  see({ p: 1 - ME, z });
}
function summon(c, hidden, to) {
  hidden ||= !d.openly(c); // dragged onto the table while only setting is allowed
  if (needs(c)) { const l = [0, 1, 2, 3, 4].filter((z) => d.me.field[z]); if (l.length === needs(c) || l.length === 1) if (d.pays(c, l)) return act({ a: 'summon', id: c.id, hidden, tributes: l, to: to ?? l[0] }); } // nothing to choose
  if (needs(c)) { pick = { id: c.id, card: c, mode: 'tribute', give: [], hidden }; return draw(); }
  act({ a: 'summon', id: c.id, hidden, tributes: [], to });
}
function playSpell(c) {
  if (d.brings(c.kind)) { look = null; pick = { id: c.id, card: c, mode: 'call', to: null }; return draw(); }
  const l = d.marks(c); if (d.aims(c) || l?.length > 1) { pick = { id: c.id, card: c, mode: 'aim' }; return draw(); }
  act({ a: 'play', id: c.id, ...(l ? { at: l[0] } : {}) });
}
const attack = (z, t) => act({ a: 'attack', z, t });

// Whoever was touched while the last move was still being shown is the one you want to go on with: he is chosen as soon as you are free to act.
function meant() {
  if (!mine() || look?.p !== ME) return; const { z, card } = look;
  if (card ? d.me.hand.includes(card) : z !== undefined && Object.keys(look).length === 2 && d.me.field[z]) { look = null; pick = card ? { id: card.id, card } : { z }; }
}
async function act(move) {
  if (busy || d.winner !== null || d.player !== ME) return;
  if (gone) return lost(gone);
  busy = true;
  const g = game; let ev;
  try { ev = d.do(move); } catch (e) { busy = false; $('lore').textContent = e.message; return; }
  link?.send(move, d.check());
  pick = null; still();
  const shown = show(ev); save(); await shown; if (g !== game) return; // saved at once: a reload takes no move back
  if (!(await replies(g))) return;
  busy = false; back(); const end = soon, next = later; ready_(false); if (next && mine() && d.me.field[next.z]?.id === next.id && d.canAttack(next.z) && (next.t === null ? d.direct(next.z) : d.foe.field[next.t])) { draw(); return attack(next.z, next.t); } if (end && mine()) { draw(); return endTurn(); } meant(); draw(); if (drag?.wait && !drag.on) { drag.b = $('f0').children[drag.z]; lift(); }
  if (d.player !== ME) rival();
}
// While something is shown, nothing looks as if it could be tapped.
function still() {
  look = null; tell();
  for (const b of document.querySelectorAll('#mat button,#top')) { b.classList.remove('aim', 'can', 'over'); b.removeAttribute('aria-pressed'); if (b.dataset.land) b.replaceWith(el('div')); }
  for (const b of held.values()) b.setAttribute('aria-pressed', false); $('end').disabled = true; place();
}
// A card that was set may answer a blow or an arrival. Its owner decides and the duel waits. False: the duel was left meanwhile.
let chance = null; // { when, z, t, may, i: the card looked at, ok(zone or null) }
const decide = () => new Promise((ok) => { ready_(false); chance = { ...d.ask, i: d.ask.may[0], pay: false, ok: (z, id) => { chance = null; $('banner').replaceChildren(); ok([z, id]); } }; if (chance.kind) { const f = spellFace(chance.kind, 1 - ME), c = { p: 1 - ME, card: { type: 'spell', kind: chance.kind } }; f.onclick = () => see(c); $('banner').replaceChildren(f); } else if (chance.when === 'fall' && felled) { const f = face(felled, 1 - ME), c = { p: 1 - ME, card: felled }; f.onclick = () => see(c); $('banner').replaceChildren(f); } draw(); }); // the card in question, or whoever felled your hero, stays in sight
let felled = null;
// Several could come from the deck or the graveyard: one touch shows, the next chooses. This question cannot be put away.
const choosing = () => $('pile').classList.contains('elect');
const elect = (ids, say) => new Promise((ok) => { ready_(false);
  const q = d.side[ME], l = ids.map((id) => [...q.deck, ...q.grave].find((c) => c.id === id)).filter((c, i, a) => c && a.findIndex((x) => x.slug === c.slug) === i);
  if (look) see(null); $('log').hidden = true; $('whose').replaceChildren(el('b', '', say)); $('cards').classList.remove('none'); $('pile').style.setProperty('--f', DECK[names[ME]][0]);
  $('cards').replaceChildren(...l.map((c) => { const b = el('button'); b.append(face(c, ME)); b.setAttribute('aria-label', d.cards[c.slug].name); b.append(el('i', 'go', say === 'Draft one' ? 'Draft' : 'Call'));
    b.onclick = () => { // the first touch shows what this one does, the second takes it
      if (b.getAttribute('aria-pressed') !== 'true') { for (const x of $('cards').children) x.setAttribute('aria-pressed', x === b); $('does').textContent = EFFECTS[c.slug] ? own(c.slug) : 'No effect.'; return; }
      $('pile').classList.remove('elect'); $('pile').hidden = true; ok([null, c.id]); };
    return b; })); $('does').textContent = '';
  $('pile').classList.add('elect'); $('pile').hidden = false; $('cards').tabIndex = -1; $('cards').focus({ preventScroll: true });
});
async function replies(g) {
  while (d.ask && d.winner === null) {
    let ev;
    if (d.ask.p === ME) {
      const [z, id] = d.ask.ids ? (fast ? [null, d.ask.ids[0]] : await elect(d.ask.ids, d.ask.when === 'draft' ? 'Draft one' : 'Who comes?')) : fast ? [reply(d, d.ask)] : await decide(); if (g !== game) return false; if (gone) return lost(gone), false;
      const move = { a: 'answer', z, ...(id === undefined ? {} : { id }) }; ev = d.do({ ...move, p: ME }); link?.send(move, d.check());
    } else { document.body.classList.add('asks'); ev = await theirs(g); document.body.classList.remove('asks'); if (!ev) return false; }
    still(); const shown = show(ev); save(); await shown; if (g !== game) return false;
  }
  return true;
}
async function theirs(g) { // the friend's next move, as soon as it is here
  while (!inbox.length) { if (gone) return lost(gone), null; await new Promise((ok) => setTimeout(ok, 60)); if (g !== game) return null; }
  const [move, hash] = inbox.shift();
  try { const ev = d.do({ ...move, p: 1 - ME }); if (hash !== d.check()) throw new Error('differs'); return ev; } catch { return lost('The two duels no longer match.'), null; }
}
async function rival() {
  const g = game;
  busy = true; draw(); if (d.ask && !(await replies(g))) return; // after a reload a question may still be open, on either side
  while (d.player !== ME && d.winner === null) {
    if (!(await replies(g))) return;
    if (d.player === ME || d.winner !== null) break;
    let ev;
    if (pal) { ev = await theirs(g); if (!ev) return; } else { await pause(380); for (let i = 0; look && !fast && i < 200; i++) await new Promise((ok) => setTimeout(ok, 60)); if (g !== game) return; /* the computer waits while you read a card, up to 12 s */ const next = think(d, set.foe === 'full' ? undefined : set.foe === 'easy' ? 6 : 11 + beaten().length); ev = next ? next() : d.finish(); /* each rival of the tour knows one more trick than the last */ }
    const shown = show(ev); save(); await shown; if (g !== game) return;
  }
  if (d.ask && !(await replies(g))) return; // your own turn may begin with a question: the draft
  if (gone && d.winner === null) return lost(gone);
  busy = false; draw();
}

// ------------------------------------------------------------ showing what happened
const spot = (p, z) => $('f' + s(p)).children[z];
const place_ = (deck) => { const n = fileOf(deck); return GROUNDS.includes(n) ? n : 'arena'; }; let lies = ['', null]; // the ground asked for last, and when it lies there
const ground = (deck) => { arena = deck; const n = place_(deck); if (fast) return; if (lies[0] !== n) lies = [n, world.setGround(n)]; return lies[1]; };
const there = (deck) => Promise.all([Promise.race([ground(deck), pause(5000)]), pause(600)]); // nobody strikes while the arena is still dark
const LEFT = Symbol('left'); // thrown when the duel is left or begun anew in the middle of a scene: nothing of the old one is drawn any more
async function show(events) { try { await play(events); } catch (x) { if (x !== LEFT) throw x; } }
// News of the duel. The first time a rival shows a card it is held up large; after that, and for your own, a slim line is enough.
const told = (key, p) => { const k = `${key}#${p}`, was = seen.has(k); seen.add(k); return was; };
const slim = (p, name, signs) => { const e = el('span', p === ME ? 'news us' : 'news'), i = el('i'); dye(e, names[p]); i.style.backgroundImage = emblem(names[p]); e.append(i, el('b', '', name)); if (signs) e.append(signs); return e; };
const pays = (x) => x.why === 'fuse' || x.e === 'offer' || (x.part && x.e === 'drop'); // who becomes somebody else, or is offered for him
async function play(events) {
  const g = game, on = async (x) => { const y = await x; if (g !== game) throw LEFT; return y; }, wait = (ms) => on(pause(ms)), banner = (e, ms) => on(card(e, ms)); let by = '', cause = '', cast = ''; // by: the spell or effect at work; cast: only if it is a spell (those have a body of their own on the field); cause: the card that was shown last
  log.note(events); if (!$('log').hidden) lines(true);
  for (let i = 0; i < events.length; i++) {
    const e = events[i], rest = ahead = events.slice(i + 1);
    if (world.mode === 'close' && !fast && !e.fuse && !['battle', 'life', 'destroy', 'effect', 'win'].includes(e.e)) world.home(); // it was still waiting for another blow
    if (e.kind && ['spell', 'snare', 'style'].includes(e.e)) cause = e.kind; else if (e.e === 'effect') cause = e.slug; else if (e.e === 'turn' || e.e === 'battle') cause = '';
    if (e.e === 'spell' || e.e === 'snare') by = cast = e.kind; else if (e.e === 'effect') { by = EFFECTS[e.slug].deed; cast = ''; } else if (e.e === 'battle' || e.e === 'turn' || e.e === 'style') by = cast = '';
    const act = fast ? null : e.e === 'destroy' && !['battle', 'tribute', 'return'].includes(e.why) ? { smite: 'star', kill: 'star', mirror: 'mirror', pit: 'maw', avenge: 'maw' }[by] ?? (e.why === 'ambush' ? 'mirror' : null) : e.e === 'life' && e.by < 0 && by === 'burn' ? 'cinders' : e.e === 'life' && e.by > 0 && ['mend', 'heal'].includes(by) ? 'bloom' : e.e === 'gale' ? (e.n === 1 ? 'needle' : 'storm') : e.e === 'hush' || e.e === 'tire' || (e.e === 'position' && e.hidden) ? 'hush' : e.e === 'boost' && set.cam !== 'board' ? (e.by < 0 ? 'sap' : 'arm') : e.e === 'draw' && cast === 'draw' && world.body?.('draw') ? 'vault' : e.e === 'rise' && cast === 'revive' && world.body?.('revive') ? 'gate' : null;
    if (act) { sound.play({ star: 'fire', cinders: 'fire', mirror: 'light', maw: 'dark', bloom: 'light', storm: 'wind', needle: 'bolt', hush: 'dark', arm: 'light', sap: 'dark', vault: 'light', gate: 'light' }[act], { gain: act === 'arm' ? 0.5 : 0.8 }); await on(world.cast(act, s(e.p), ['star', 'mirror', 'maw'].includes(act) || ['tire', 'position', 'boost', 'rise'].includes(e.e) ? e.z : act === 'needle' ? e.at[0] : undefined, cast)); if (act === 'vault') cast = ''; if (act === 'star') sound.play('hit_heavy'); }
    heard(e, rest);
    if (e.e === 'turn') { draw(); if (fast) await banner(turnSign(e.p), 800); else { card(turnSign(e.p), 750); await wait(280); } } // goes by at the edge while the first card is already drawn
    if (e.form) { // the hero himself rises as light and comes down in his other form
      const key = `${e.slug}${e.p}!`; if (!fast) { if (e.p !== ME) await banner(monsterCard(d.cards[e.slug]), told(e.slug, e.p) ? 450 : 850); plate(0, null); plate(1, null); $('harm').textContent = ''; sound.play('fuse', { gain: 0.7 }); const f = e.form; await on(world.fuse(s(e.p), [e.z], e.z, () => { delete e.form; ahead = [e, ...rest]; was[e.p][e.z] = null; draw(); ahead = rest; e.form = f; }, set.cam === 'film' || (set.cam === 'smart' && !seen.has(key)))); }
    }
    if (pays(e)) { // from the table they rise themselves, from the hand they come as cards, and all meet where the new one will stand
      const two = events.filter(pays), to = events.find((x) => x.fuse); if (two[0] !== e || fast) { draw(); continue; } if (e.stay) { draw(); await wait(350); } // who stays turns to its new place first
      if (to.p !== ME) await banner(monsterCard(d.cards[to.slug]), 1300); plate(0, null); plate(1, null); $('harm').textContent = ''; sound.play('fuse'); await on(world.fuse(s(to.p), two.map((x) => x.z ?? (x.e === 'offer' ? { ...d.cards[x.slug], yard: s(x.p) } : d.cards[x.card.slug])), to.z, (came) => { if (came) { events = events.filter((x, k) => k <= i || !pays(x)); /* all of that has been seen */ if (!d.side[to.p].field[to.z]) was[to.p][to.z] = { id: `${to.slug} ${d.turn}`, slug: to.slug, pos: 'atk', hidden: false }; } ahead = ahead.filter((x) => (x.part && !came) || (!pays(x) && !(came && x === to))); draw(); }, set.cam !== 'board', d.cards[to.slug])); continue;
    }
    if (e.air && !fast) { // the birds that were up in the air come down as one
      if (e.p !== ME) await banner(monsterCard(d.cards[e.slug]), 900); plate(0, null); plate(1, null); $('harm').textContent = ''; enters(e.p, d.cards[e.slug]); await on(world.fuse(s(e.p), [], e.z, () => { ahead = rest; draw(); }, set.cam !== 'board', d.cards[e.slug])); if (world.mode === 'close') world.home(); continue;
    }
    if (e.why === 'split' && !fast) { // its parts come out of it, each to its own zone
      const l = rest.filter((x) => x.e === 'rise' && x.from === 'split' && x.p === e.p); if (l.length && await on(world.part(s(e.p), e.z, l, () => { for (const x of l) if (!d.side[x.p].field[x.z]) was[x.p][x.z] = { id: `${x.slug} ${d.turn}`, slug: x.slug, pos: 'atk', hidden: false }; ahead = rest.filter((x) => !l.includes(x)); draw(); for (const x of l) heard(x, []); }))) { events = events.filter((x) => !l.includes(x)); continue; }
    }
    if (e.e === 'rise' && e.from === 'form' && !fast) { const old = events.slice(0, i).findLast((x) => x.e === 'destroy' && x.p === e.p && x.under); if (old) { const w = el('span', 'mask'); w.style.setProperty('--f', DECK[names[e.p]][0]); w.setAttribute('role', 'img'); w.setAttribute('aria-label', `${short(d.cards[old.slug])} is broken, ${short(d.cards[e.slug])} stands behind it`); w.append(round_(d.cards[old.slug], 'broken'), round_(d.cards[e.slug], 'on')); $('banner').replaceChildren(w); setTimeout(() => w.remove(), 1700); } } // the mask is broken, not who wore it
    if (e.e === 'summon' || e.e === 'rise') {
      if (!d.side[e.p].field[e.z]) was[e.p][e.z] = { id: `${e.slug} ${d.turn}`, slug: e.slug, pos: e.hidden ? 'def' : 'atk', hidden: !!e.hidden }; // a trap takes it in the same move: it still arrives first
      draw();
      if (e.hidden) await wait(420);
      else if (e.from === 'split' && rest[0]?.from === 'split') await wait(160); // layer by layer
      else if (e.from === 'belly' && rest[0]?.from === 'belly') await wait(200); // the swallowed ones swim out together
      else if (e.token && rest[0]?.token && rest[0].e === 'summon') await wait(200); // several servants rise together
      else { const key = e.slug + e.p + '!', first = !seen.has(key); seen.add(key); await on(arrive(e, set.cam === 'film' || (set.cam === 'smart' && first && d.cards[e.slug].level >= (e.form ? 7 : 5)) || (!!e.fuse && set.cam !== 'board'))); if (world.mode === 'close') world.home(); }
    }
    if (e.e === 'position' || e.e === 'set') { draw(); await wait(300); }
    if (e.e === 'spell' || e.e === 'snare') {
      if (e.e === 'snare' || e.from !== undefined) draw(); else if (e.p === ME) hand(); // the card is out of the hand now
      const large = e.e === 'snare' || (e.p !== ME && !told(e.kind, e.p)); // a trap is always worth a look
      await banner(large ? spellFace(e.kind, e.p) : slim(e.p, spellName(e.kind, e.p)), large ? 1200 : e.p === ME ? 300 : 550);
    }
    if (e.e === 'land') { // nobody has stopped it
      draw(); if (e.kind === 'field') { sound.music(names[e.p]); await on(there(names[e.p])); } else await wait(450);
    }
    if (e.e === 'stopped') { draw(); const f = el('div', 'cut'); f.append(spellFace(e.kind, e.p)); await banner(f, 1000); }
    if (e.e === 'style') { world.relic?.(e.p); const again = told('style', e.p); if (again) { card(slim(e.p, STYLES[names[e.p]].name), 600); await wait(200); } else await banner(e.kind ? spellFace(e.kind, e.p) : styleSign(e.p), 800); }
    if (e.e === 'effect') { draw(); if (!fast) world.power(s(e.p), e.z); const large = e.p !== ME && !told(e.slug, e.p); await banner(large ? monsterCard(d.cards[e.slug]) : slim(e.p, d.cards[e.slug].name), large ? 1200 : e.p === ME ? 300 : 500); }
    if (e.e === 'tire') { draw(); for (const b of $('f' + s(e.p)).children) if (+b.dataset.z === e.z) b.classList.add('shrink'); await wait(420); }
    if (e.e === 'drop') { draw(); if (e.own || fast) await wait(220); else await banner(face(e.card, e.p), 600); } // what somebody puts away itself just goes to the graveyard: held up it looked as if it were played
    if (e.e === 'draw' && e.help && !fast) { card(slim(e.p, 'No monster', el('span', '', '+1 card')), 900); await wait(300); } // whoever begins a turn on an empty table
    if (e.e === 'coin') await banner(el('span', 'style', e.heads ? 'Heads' : 'Tails'), 700);
    if (e.e === 'boost') { draw(); for (const b of $('f' + s(e.p)).children) if (b.dataset.z && (e.z === undefined || +b.dataset.z === e.z)) b.classList.add(e.by < 0 ? 'shrink' : 'grow'); await wait(420); }
    if (e.e === 'feud') { if (!fast) world.power(s(e.p), e.z); voice(e.p, 'swing'); await wait(260); voice(e.p, 'hit_heavy'); for (const b of $('f' + s(e.p)).children) if (+b.dataset.z === e.target) b.classList.add('shrink'); await wait(380); } // one of its own strikes it
    if (e.e === 'count') { const more = e.now > counted[e.p]; counted[e.p] = e.now; hour(e.p); if (!fast && !e.out && more && !(rest[0]?.e === 'style' && rest[0].p === e.p)) world.relic(e.p); await wait(e.out ? 60 : fast ? 300 : events.slice(i + 1).find((x) => ['bell', 'count'].includes(x.e))?.e === 'bell' ? 700 : 450); } // its thing on the table says it; before the great moment one sees that all of it is lit
    if (e.e === 'bell') { sound.play('seal_1', { gain: 1, rate: 0.55 }); if (fast) await wait(500); else await on(world.cast('bell', s(1 - e.p))); } // the great moment of the clock
    if (e.e === 'wrap') { draw(); await wait(fast ? 200 : 700); }
    if (e.e === 'hush' && e.p === ME) ban = events.slice(0, i).findLast((x) => x.e === 'spell' && x.p !== ME && x.kind); if (ban && e.e === 'hush' && e.p === ME) ban = { type: 'spell', kind: ban.kind };
    if (e.e === 'gale' || e.e === 'hush') { draw(); await wait(300); }
    if (e.ground) { const q = names[d.side[1 - e.p].ground ? 1 - e.p : ME]; if (arena !== q) { sound.music(q); await on(there(q)); } } // the duel moves to the ground that is left
    if (e.e === 'battle') { await on(battle(e, rest)); for (const x of rest) if (x.e === 'destroy' && x.why === 'battle') was[x.p][x.z] = null; } // they fell with the blow
    if (e.tide && !fast && !e.swum) { const l = events.filter((x) => x.tide); for (const x of l) x.swum = true; await on(Promise.all(l.map((x, i) => world.dive(s(x.p), x.z, d.cards[x.slug], i * 0.22)))); }
    if (e.e === 'dock' || e.e === 'shed') { draw(); spot(e.p, e.z)?.classList.add(e.e === 'dock' ? 'grow' : 'shrink'); await wait(e.e === 'dock' && !fast ? 1050 : 380); }
    if (e.e === 'soar') { if (!fast) await on(world.soar(s(e.p), e.z)); draw(); await wait(80); }
    if (e.e === 'alight') { draw(); await wait(fast ? 200 : 950); }
    if (e.e === 'aim') { draw(); await wait(450); }
    if (e.e === 'shot') { if (!fast) await on(world.shoot(s(e.p), e.z, s(1 - e.p), e.t)); }
    if (e.e === 'gear') { draw(); spot(e.p, e.z)?.classList.add(e.n > e.was ? 'grow' : 'shrink'); await wait(rest[0]?.e === 'gear' ? 60 : 300); }
    if (e.e === 'destroy') { draw(); await wait(e.tide ? 40 : { battle: 120, tribute: 250 }[e.why] ?? (rest[0]?.e === 'rise' ? 250 : rest[0]?.e === 'destroy' ? 160 : 600)); } // several in a row fall together
    if (e.e === 'life') {
      const why = !e.told && e.src && (e.src.slug ?? e.src.kind); if (why && why !== cause && !fast) { cause = why; const { p, slug, kind } = e.src; if (told(`life ${why}`, p)) { card(slim(p, slug ? d.cards[slug].name : spellName(kind, p)), 900); await wait(200); } else await banner(slug ? monsterCard(d.cards[slug]) : spellFace(kind, p), 850); } // which card costs or brings it
      if (!e.told) { bump(e); await wait(380); } // told: with the blow itself
    }
    if (e.e === 'win') {
      draw();
      const f = d.side[e.p].field, z = f.reduce((b, m, i) => (m && !m.hidden && (b < 0 || d.cards[m.slug].atk > d.cards[f[b].slug].atk) ? i : b), -1);
      plate(0, null); plate(1, null); $('harm').textContent = ''; if (fast || z < 0 || !(await on(world.triumph(s(e.p), z)))) await wait(700); over(e.p, e.why);
    }
  }
  draw();
}
// What is heard. Your side sounds a little from the left, the rival's from the right.
let past = false, dealt = 0; // past: the scene was skipped, what it still had to say is not heard; dealt: when the next card may sound
const voice = (p, name, o = {}) => { if (!past) sound.play(name, { pan: p === ME ? -0.12 : 0.12, ...o }); };
const BOSS = new Set(['arcade', 'candy', 'clockwork', 'dino', 'dragon', 'fish', 'garden', 'magician', 'myth', 'shadow', 'sports', 'tech', 'undead']); // decks whose boss has a voice of its own
const OWN = { Tech: 'bolt', Arcade: 'bolt', Pixel: 'bolt', Undead: 'soul', Garden: 'wind' }, SOUND = { FIRE: 'fire', WATER: 'water', WIND: 'wind', EARTH: 'earth', LIGHT: 'light', DARK: 'dark', THUNDER: 'bolt' }, element = (p, c) => OWN[names[p]] ?? SOUND[c.attribute];
const dealing = (p) => { const now = performance.now(); dealt = Math.max(now, dealt + 180); voice(p, 'draw', { delay: (dealt - now) / 1000 }); }; // two cards, two sounds
// Who has come: small ones higher, great ones deeper, and a breath of its element.
const enters = (p, c) => { voice(p, `summon_${role(c)}`, { rate: 1.09 - 0.022 * Math.min(8, c.level) }); const e = element(p, c); if (role(c) === 'ace') voice(p, BOSS.has(fileOf(c.deck)) ? `boss_${fileOf(c.deck)}` : 'boss_tech', { delay: 0.3 }); else if (e) voice(p, e, { gain: 0.5, delay: 0.1 }); };
const tense = () => sound.tension(!!d && d.winner === null && d.side.some((x) => x.life > 0 && x.life < 2000)); // a heartbeat under the music when it gets close
// Whatever happened: when it is your turn to act, the table is there. A fight that is still looked at goes home by itself.
const back = () => { if (!fast && world.mode === 'close' && !world.waiting && d.winner === null) world.home(); };
const skip = async () => { if (!busy) back(); past = true; sound.hush(); try { await world.skip(); } finally { past = false; } };
function heard(e, rest) {
  const deck = names[e.p];
  if (e.e === 'turn') voice(e.p, e.p === ME ? 'turn_you' : 'turn_foe');
  if (e.e === 'draw' && !e.buried) dealing(e.p);
  if (e.e === 'summon' || e.e === 'rise') voice(e.p, e.hidden ? 'set' : e.from === 'grave' ? 'soul' : 'lay', { delay: e.from === 'grave' || fast ? 0 : 0.38 / set.speed }); // when the card has landed
  if (e.e === 'position') voice(e.p, 'turn');
  if (e.e === 'set') voice(e.p, 'set');
  if (e.e === 'spell') voice(e.p, { equip: 'equip', field: 'field', sign: 'power', way: 'power' }[e.kind] ?? 'spell');
  if (e.e === 'snare') voice(e.p, 'trap');
  if (e.e === 'stopped') voice(e.p, 'pierce');
  if (e.e === 'ask' && e.p === ME) sound.play('set', { rate: 1.3 });
  if (e.e === 'style') voice(e.p, 'power');
  if (e.e === 'effect') voice(e.p, 'power', { gain: 0.8, rate: 1.12 });
  if (e.e === 'boost') voice(e.p, e.by < 0 ? 'dark' : 'equip', { gain: 0.6 });
  if (e.e === 'dock') voice(e.p, 'equip', { gain: 0.8, delay: fast ? 0 : 0.85 / set.speed }); if (e.e === 'shed') voice(e.p, 'swing', { gain: 0.6 }); if (e.e === 'soar' || e.e === 'alight') voice(e.p, 'wind', { gain: 0.6, rate: e.e === 'soar' ? 1.1 : 0.9 }); if (e.e === 'aim') voice(e.p, 'pick', { gain: 0.7, rate: 0.8 }); if (e.e === 'shot') voice(e.p, 'bolt', { gain: 0.8 }); if (e.e === 'wrap') voice(e.p, 'soul', { gain: 0.7 }); if (e.e === 'gear' && e.n > e.was) voice(e.p, 'fire', { gain: 0.45, rate: 1 + 0.25 * e.n }); if (e.tide) voice(e.p, 'water', { gain: 0.6 });
  if (e.e === 'gale') voice(e.p, 'wind');
  if (e.e === 'hush' || e.e === 'tire' || e.e === 'drop') voice(e.p, 'dark', { gain: 0.8 });
  if (e.e === 'coin') voice(e.p, 'pick');
  if (e.e === 'count' && !e.out) voice(e.p, 'tap', { gain: 0.8, rate: 0.9 + 0.03 * (e.now ?? 0) });
  if (e.e === 'destroy' && !['return', 'fuse', ...(fast ? [] : ['battle'])].includes(e.why)) voice(e.p, 'fall', { gain: e.why === 'tribute' ? 0.6 : 1 });
  if (e.e === 'life' && !e.heard) voice(e.p, e.by < 0 ? 'life' : 'heal'); // heard: with the blow
  if (e.e === 'life') tense();
  if (e.e === 'win') { sound.tension(false); sound.music(null); sound.play(e.p === ME ? 'win' : 'lose', { delay: 0.4 }); }
}
// A hit on a player: the plate jolts, and on your own side the edge of the picture lights up, both by how much it was.
function struck(p, n) {
  const k = Math.min(1, n / 2800), e = $('plate' + s(p)) ?? $('life' + s(p)).closest('.plate'), o = p === ME && $('ouch'); for (const x of [e, o]) if (x) { x.style.setProperty('--k', k.toFixed(2)); x.classList.remove('struck'); void x.offsetWidth; x.classList.add('struck'); }
}
// Whose turn it is: the face of that deck sweeps in from its own side. What a deck's rule does: its emblem and the signs.
function turnSign(p) { const e = el('div', p === ME ? 'who us' : 'who'), f = $('face' + s(p)).cloneNode(true); f.removeAttribute('id'); dye(e, names[p]); e.append(f, el('span', 'off', p === ME ? 'Your turn' : pal ? 'Your friend’s turn' : 'The rival’s turn')); return e; }
function styleSign(p) { const e = el('span', 'style'), i = el('i'); i.style.backgroundImage = emblem(names[p]); e.append(i, el('b', '', STYLES[names[p]].name)); return e; }
async function card(node, ms) { $('banner').replaceChildren(node); await pause(ms); if (node.parentNode === $('banner')) $('banner').replaceChildren(); }
const plate = (p, c, n) => { const v = $('vs' + s(p)); v.replaceChildren(); if (!c) return; const lv = el('span', 'lv'); lv.style.setProperty('--n', c.level); v.classList.toggle('gold', !!c.extra); v.append(short(c), n === undefined ? lv : el('strong', '', pt(n))); };
// Life changes at the plate of its owner.
function bump(e) {
  life(e.p, e.now); if (e.by < 0) struck(e.p, -e.by); const l = $('life' + s(e.p)); l.classList.remove('hit', 'up'); void l.offsetWidth; l.classList.add(e.by < 0 ? 'hit' : 'up');
  const f = el('span', e.by < 0 ? 'pop hurt' : 'pop', `${e.by < 0 ? '−' : '+'}${pt(Math.abs(e.by))}`); l.closest('.plate').append(f); setTimeout(() => f.remove(), 1300);
}
// Life lost in a fight runs down beside the name of whoever loses it, in the moment of the blow.
function tally(e) {
  e.told = true; if (world.mode === 'board') return bump(e);
  const v = $('vs' + s(e.p)), box = el('span', 'loss'), n = el('b', '', pt(e.now - e.by)), from = performance.now(); box.append(n, el('i', '', `−${pt(-e.by)}`)); v.append(box); life(e.p, e.now); struck(e.p, -e.by);
  const run = () => { const t = Math.min(1, (performance.now() - from) / 650 * set.speed); n.textContent = Math.round((e.now - e.by * (1 - t) ** 2) / 100); if (t < 1 && box.isConnected) requestAnimationFrame(run); }; run();
}
// The number stands where the blow landed, the larger the more it was, and rises.
function blowSign([x, y], n, c) {
  if (world.mode === 'board') return; const h = $('harm'), b = el('b', '', `−${n}`), edge = innerWidth < innerHeight ? 0.36 : 0.2; h.style.cssText = `--x:${Math.max(innerWidth * edge, Math.min(innerWidth * (1 - edge), x)).toFixed()}px;--y:${Math.max(innerHeight * 0.26, Math.min(innerHeight * 0.72, y)).toFixed()}px;--k:${n < 1000 ? 1 : n < 2000 ? 1.3 : 1.65};--c:${c}`; h.replaceChildren(b); setTimeout(() => b.remove(), 1000 / set.speed);
}
async function arrive(e, close) {
  if (fast) return;
  const c = d.cards[e.slug]; if (close) { plate(e.p, c); plate(1 - e.p, null); $('harm').textContent = ''; }
  await world.present(s(e.p), e.z, close, () => enters(e.p, c)); if (!close) await pause(150);
}
async function battle(e, rest) {
  const a = d.cards[e.slug], t = e.foe && d.cards[e.foe];
  if (fast) { await card(el('span', '', e.direct ? `${pt(e.atk)}` : `${pt(e.atk)} : ${pt(e.against)}`), 900); return; }
  const close = worth(e, rest), fall = rest.filter((x) => x.e === 'destroy' && x.why === 'battle').map((x) => (x.p === e.p ? 'a' : 'b')), loss = rest.find((x) => x.blow);
  const hidden = t && world.field[s(1 - e.p)][e.target]?.hidden; if (hidden) { voice(1 - e.p, 'turn'); await reveal(e); }
  const mine_ = e.p === ME ? e.foe : e.slug; if (mine_) felled = { type: 'monster', slug: mine_ };
  plate(e.p, a, e.atk); plate(1 - e.p, t, e.against); $('harm').textContent = ''; if (t && e.pos === 'def' && loss && loss.p !== e.p) $('vs' + s(e.p)).append(el('span', 'way', 'Pierce'));
  const end = fall.includes('b'), harm = loss ? -loss.by : 0, weight = Math.min(1, harm / 2800), big = end || a.level >= 7 || (!t && harm >= 1000), own = element(e.p, a), force = { gain: Math.max(end ? 0.75 : 0, 0.6 + 0.4 * weight), rate: 1.12 - 0.2 * weight }; // the harder, the louder and deeper
  const onAct = (hit) => { voice(e.p, 'swing', { delay: Math.max(0, hit - 0.15) / set.speed, rate: 0.95 + Math.random() * 0.1 }); if (own) voice(e.p, own, { delay: Math.max(0, hit - 0.1) / set.speed, gain: a.range === 'melee' ? 0.6 : 1 }); };
  const final = loss && loss.now <= 0; const blow = () => { voice(1 - e.p, big ? 'hit_heavy' : 'hit_light', force); if (t && !end) voice(1 - e.p, 'guard'); else if (t && e.pos === 'def' && loss) voice(1 - e.p, 'pierce'); };
  await world.fight([s(e.p), e.z], t ? [s(1 - e.p), e.target] : null, { fall, close, final, onAct, harm, crest: t ? undefined : emblemOf(names[1 - e.p]), onFall: (x) => voice(x === 'a' ? e.p : 1 - e.p, 'fall'), linger: e.p !== ME && !rest.some((x) => x.e === 'win'), onHit: (at) => { blow(); if (final) { sound.tension(false); sound.music(null); } if (loss) { if (at) blowSign(at, harm, DECK[names[1 - loss.p]][0]); loss.heard = true; voice(loss.p, 'life', { gain: 0.6 + 0.4 * weight, delay: 0.06 }); tally(loss); } } });
}
// A face-down monster turns over before the blow lands.
async function reveal(e) {
  const p = s(1 - e.p), z = e.target, side = [0, 1].map((q) => ({ field: world.field[q].map((x) => x && { id: x.id, slug: x.info.slug, pos: x.pos, hidden: q === p && x.z === z ? false : x.hidden }), back: (ME ? [d.side[1], d.side[0]] : d.side)[q].back }));
  side[p].field[z].slug = e.foe; world.sync({ side, cards: d.cards }); await world.present(p, z, false, () => enters(1 - e.p, d.cards[e.foe]));
}
$('skip').onclick = skip;

// ------------------------------------------------------------ start and end
function over(winner, why) {
  $('pile').hidden = true; $('over').hidden = false; $('over').className = winner === ME ? 'won' : 'lost'; $('over').querySelector('h2').textContent = winner === ME ? 'Victory' : 'Defeat';
  const won = winner === ME, foe = pal ? 'your friend' : 'the rival';
  $('why').textContent = { life: won ? '': 'You have no life left.', deck: won ? `${foe[0].toUpperCase()}${foe.slice(1)} had no card left to draw.` : 'You had no card left to draw.' }[why] ?? '';
  const foe_ = names[1 - ME], fresh = won && !pal && score();
  if (fresh && beaten().length === Object.keys(decks).length) $('over').querySelector('h2').textContent = 'Champion'; // the last one of all
  $('crest').replaceChildren(...(won ? [medal(foe_, 'span')] : [])); $('over').style.setProperty('--c', DECK[names[winner]][0]); $('over').style.setProperty('--ct', DECK[names[winner]][1]); if (won && pal) $('crest').firstChild.classList.add('gold'); // what was won, large, before the row of all
  { const g = game; setTimeout(() => { if (g === game && !$('over').hidden) sound.music('home'); }, 5600); } // no dead silence after the theme
  $('again').textContent = won && !pal ? 'Next rival' : 'Rematch'; $('again').dataset.next = won && !pal ? nextRival(names[ME]) : '';
  if (won && !pal) { const all = Object.keys(decks), n = all.filter((x) => record[x] > 0).length, bar = el('i', 'tally'); bar.style.setProperty('--n', n / all.length); bar.style.setProperty('--was', (n - (fresh ? 1 : 0)) / all.length); $('row').replaceChildren(bar, el('b', '', `${n} / ${all.length}`)); $('row').setAttribute('role', 'img'); $('row').setAttribute('aria-label', `${n} of ${all.length} decks beaten`); } else $('row').replaceChildren();
  offer(); $('again').focus();
}
// Friends: the next duel begins as soon as both have asked for it. Its seed follows from the last one, so both devices know it.
let wish = [false, false]; // mine, the friend's
function offer() {
  const b = $('again'); if (pal && gone) $('why').textContent = gone; b.disabled = pal && !!link && wish[0]; b.classList.toggle('lit', pal && wish[1] && !wish[0]); if (pal) b.textContent = !link ? 'New link' : wish[0] ? 'Waiting' : 'Rematch';
  if (pal && link && d.winner !== null && wish[0] && wish[1]) { const seed = (Math.imul(d.seed, 48271) + 11) >>> 1; link.fresh(seed); begin(names[ME], names[1 - ME], seed, ME); }
}

const whole = (n) => buildDeck([...decks[n], ...fused[n]], n);
const minds = () => { d.choice = true; d.minds = pal ? ['ask', 'ask'] : ME ? [reply, 'ask'] : ['ask', reply]; }; // who is asked, and who decides by itself
function begin(mine, theirs, seed, me = 0, greet = false, moves = null) { // moves: what was played before the page was loaded again
  ink.clear(); game++; ready_(false); used(); prize = null; chance = null; ahead = []; was = [[], []]; ME = me; names = me ? [theirs, mine] : [mine, theirs]; pick = null; seen = new Set(); busy = false; inbox = []; gone = ''; pal = !!link; if (pal) asked = ''; wish = [false, false]; $('again').disabled = false; $('again').classList.remove('lit');
  seed ??= Math.floor(Math.random() * 2 ** 31); d = new Duel(cards, whole(names[0]), whole(names[1]), seed, names); d.seed = seed; minds();
  log.start(); const first = d.begin(); log.note([{ e: 'turn', p: d.player }, ...(Array.isArray(first) ? first.filter((e) => e.e !== 'turn') : [])]); arena = names[ME]; let end = null; // you play on the home ground of your own deck
  if (moves && !net.replay(d, moves, (ev) => { log.note(ev); end = ev.find((e) => e.e === 'win') ?? end; })) return lost('The two duels no longer match.');
  open(greet); if (end) { for (const p of [0, 1]) wish[p === ME ? 0 : 1] = moves[p].some(([m]) => m.a === 'again'); over(end.p, end.why); }
}
// Everything both decks can bring onto the table, in the order of its need: a duel does not begin before all of it is on this device.
const soil = (n) => [{ url: `assets/grounds/${n}/ground.glb`, size: 1.2e6 }, { url: `assets/grounds/${n}/ground.json`, plain: true, size: 500 }, { url: `assets/grounds/${n}/sky.webp`, pic: true }];
function goods() {
  const all = d.side.flatMap((q) => [...q.hand, ...q.deck, ...q.extra]), own = all.filter((c) => c.type === 'monster').map((c) => c.slug), l = [], G = [...new Set(names.map(place_))]; for (const p of [0, 1]) if (CALLS.has(names[p])) own.push(...d.servants(p).map((c) => c.slug));
  const beasts = [...new Set([...coming(), ...own])].map((x) => d.cards[x]).filter((c) => c?.web), spells = [0, 1].flatMap((p) => [...d.side[p].hand, ...d.side[p].deck].filter((c) => c.type !== 'monster').map((c) => [c.kind, names[p]]));
  for (const c of beasts) l.push({ url: `${BASE}${c.slug}/${c.web}`, mark: c.mark, size: c.bytes ?? 1e6 });
  for (const n of G) l.push(...soil(n));
  for (const c of beasts) l.push({ url: paintingOf(c) || `${BASE}${c.slug}/${c.card}`, pic: true, size: 3e4 }); // one picture for the card, the portrait and the log
  for (const [kind, deck] of spells) l.push({ url: drawn(kind, deck) ? artOf(kind, deck) : emblemOf(deck), pic: true });
  for (const n of new Set(names)) l.push({ url: `assets/props/relic_${fileOf(n)}.glb`, plain: true, size: 15e4 }, { url: `assets/graves/${fileOf(n)}.glb`, plain: true, size: 2e5 });
  return l;
}
// While somebody looks at the start page the two decks that will meet are brought already: then the duel begins at once.
let larder = 0;
function lay_in() {
  clearTimeout(larder); if (navigator.connection?.saveData) return; const a = chosen, b = (asked ? caller?.deck : rivalry) ?? a, still = () => document.body.classList.contains('choosing') && a === chosen && b === ((asked ? caller?.deck : rivalry) ?? a);
  larder = setTimeout(() => { if (still()) stock([...soil(place_(a)), ...[a, b].filter((n) => decks[n]).flatMap((n) => [...decks[n], ...fused[n]]).map((c) => ({ url: `${BASE}${c.slug}/${c.web}`, mark: c.mark, size: c.bytes ?? 1e6 }))], still); }, 2500);
}
// Before the first card: both decks, each as a painting, a tip, and a line that fills while everything is brought. It goes on by itself when all is here, never before.
let tipped = Math.floor(Math.random() * 99);
function meet(go) {
  const side = (p) => {
    const n = names[p], f = el('figure'), t = el('div'), im = new Image(); im.alt = ''; im.onload = () => im.classList.add('on'); im.src = `assets/scenes/${n.toLowerCase()}.webp`; f.append(im);
    t.append(el('small', '', p === ME ? 'You' : pal ? 'Friend' : 'Rival'), el('b', '', titleOf(n))); return [f, t];
  };
  for (const [c, p] of [['.you', ME], ['.foe', 1 - ME]]) { const e = $('meet').querySelector(c); dye(e, names[p]); e.replaceChildren(...side(p)); }
  $('meet').style.setProperty('--p', 0); $('wait').hidden = true; $('meet').hidden = false; const g = game, from = performance.now(), here = () => g === game && !$('meet').hidden, need = coming().slice(0, 3), st = stock(fast ? [] : goods(), here); let laid = false, asked_ = 0, done = 0;
  const lay = () => { asked_ = performance.now(); Promise.resolve(lies[1]).then(() => { if (world.bare && st.done && !fast) { lies = ['', null]; ground(arena); } laid = fast || !world.bare; }); }; lay();
  const on = () => { if ($('meet').hidden) return; $('meet').hidden = true; if (g === game) go(); };
  const step = () => {
    if (!here()) return; const now = performance.now(), t_ = now - from, stood = need.filter((x) => world.stands(x)).length, part = st.part * 0.9 + 0.1 * (laid + stood) / (1 + need.length); $('meet').style.setProperty('--p', Math.min(part, t_ / 1400).toFixed(3)); $('stock').setAttribute('aria-valuenow', Math.round(part * 100));
    if (st.done && !done) { done = now; if (stood < need.length) { sought = ''; world.preload(coming().map((x) => d.cards[x])); sought = '-'; } } // what had failed on the way is taken from what is here now
    if (st.done && !laid && now - asked_ > 1500) lay(); $('wait').hidden = st.done || now - st.moved < 8000; $('tip').hidden = !$('wait').hidden;
    if (t_ > 2200 && st.done && ((laid && stood >= need.length) || now - done > 15000)) on(); else setTimeout(step, 80); // all is here and yet one of them cannot be unpacked: it does not keep the duel from beginning
  };
  $('tip').textContent = ''; window.scenes?.then((all) => { if (all && here()) $('tip').textContent = all.tips[tipped++ % all.tips.length]; }); const tips = setInterval(() => { if (!here()) return clearInterval(tips); window.scenes?.then((all) => { if (all && here()) $('tip').textContent = all.tips[tipped++ % all.tips.length]; }); }, 6000);
  $('meet').classList.toggle('same', names[0] === names[1]); sound.play('vs'); $('ready').onclick = () => { if (st.done && laid) on(); }; $('nowait').onclick = () => { $('meet').hidden = true; $('go').onclick(); }; step();
}
// How to play: small pictures made of real cards, a sentence each.
function tiles() {
  const l = decks[document.body.classList.contains('choosing') ? chosen : names[ME]] ?? Object.values(decks)[0], at = (a, b) => l.find((c) => c.level >= a && c.level <= b) ?? l[0], small = at(1, 4), mid = at(5, 6), big = l.at(-1), other = Object.values(decks).find((x) => x !== l)[0], started = [...l, ...Object.values(decks).flat()].find((x) => EFFECTS[x.slug]?.when === 'main') ?? mid;
  const c = (x, o = {}) => { const e = monsterCard({ ...x, ...o }); return e; }, pic = (x, cls = '') => { const i = new Image(); i.alt = ''; i.className = `pic ${cls}`; i.src = `${BASE}${x.slug}/${x.card}`; return i; }, sg = (t, cls = '') => el('span', `sg ${cls}`, t), ic = (n) => { const e = el('span', 'ic'); e.style.setProperty('--m', `var(--i-${n})`); return e; }, side = (e) => { e.classList.add('across'); return e; };
  const T = [
    [[c(small), ic('to'), pic(small)], 'One new monster each turn.'],
    [[pic(small, 'mini'), ic('to'), c(mid), el('span', 'gap'), pic(small, 'mini'), pic(small, 'mini'), ic('to'), c(big)], 'The coin is the price: that many of your monsters.'],
    [[c(small, { atk: 1900 }), ic('atk'), c(other, { atk: 1500 }), sg('−400', 'red')], 'The higher attack wins. The difference is lost as life.'],
    [[c(small, { atk: 1900 }), ic('atk'), side(c(other, { defense: 1500 })), sg('0')], 'Against a defender the shield counts.'],
    [[c(small, { atk: 1900 }), ic('to'), ic('heart'), sg('−1900', 'red')], 'Nobody in the way? Hit the rival.'],
    [[sg('Turn 1'), ic('atk'), ic('x'), el('span', 'gap'), cardBack(), sg('0', 'red')], 'No attack in the first turn. No card left to draw: lost.'],
    [[spellCard(spellOf('burn')), el('span', 'gap'), cardBack(), ic('to'), spellCard(spellOf('mirror'))], 'Play a spell, or set it and open it when the rival acts.'],
    [[c(started), ic('to'), ic('spark')], 'Some have a power: once a turn, for a price.'],
    [[pic(small, 'mini'), sg('0'), ic('to'), ic('hand'), sg('+2')], 'No monster of yours against one of theirs: draw two.'],
    [[spellCard(spellOf('way', l[0].deck), spellOf('way', l[0].deck).name, l[0].deck)], 'Your deck\u2019s own spell works while it lies on the table.'],
  ];
  const way = l[0].deck, great = STYLES[way].call && fused[way]?.find((x) => x.needs || x.role === 'form') || STYLES[way].call && fused[way]?.[0]; if (STYLES[way].ace) T.splice(1, 1, [[pic(small, 'mini'), sg('+'), pic(small, 'mini'), ic(CALLING[STYLES[way].call].sign), c(great)], STYLES[way].text]), T.splice(T.findIndex((x) => x[1].startsWith('Your deck\u2019s own')), 1); else if (great) { const from = great.needs?.map((n) => l.find((x) => x.slug === n)) ?? (great.role === 'form' ? [small] : [small, l.find((x) => x !== small && LOOPS[x.slug] === LOOPS[small.slug]) ?? small]); T.splice(2, 0, [[...from.flatMap((x, i) => [...(i ? [sg('+')] : []), pic(x, 'mini')]), ic(CALLING[STYLES[way].call].sign), c(great)], `${STYLES[way].make.name} calls the great ones who wait beside your deck.`]); }
  $('tiles').replaceChildren(...T.map(([pic, say]) => { const e = el('div', 'tile'), r = el('div'); r.style.setProperty('--t', pic.reduce((n, x) => n + 9 + (x.classList.contains('across') ? 90 : x.classList.contains('card') ? 62 : x.classList.contains('mini') ? 38 : x.classList.contains('pic') ? 78 : x.classList.contains('gap') ? 4 : x.classList.contains('sg') ? 11 * x.textContent.length : 22), -9)); r.append(...pic); e.append(r, el('p', '', say)); return e; }), el('p', 'goal', 'Bring the rival from 8000 to 0. Tap any card to read it.'));
}
// What is fetched, and in which order: the pictures of your hand, the monsters that can come next, the sounds, the music.
// Small ones in both hands and in the next two draws; bigger ones once their tributes stand there; the fused one once two stand there that could become it. Against a friend only what you may know: your hand, and which small ones the decks hold.
function coming() {
  const M = (c) => c.type === 'monster', of = (c) => d.cards[c.slug], low = (c) => M(c) && RULES.tributes(of(c).level) === 0, by = d.player === ME ? [ME, 1 - ME] : [1 - ME, ME], out = [], add = (l) => out.push(...l.map((c) => c.slug)), on = (p) => d.side[p].field.filter(Boolean);
  if (pal) { add(d.side[ME].hand.filter(low)); for (const p of [1 - ME, ME]) add([...new Set([...d.side[p].hand, ...d.side[p].deck].filter(low).map((c) => c.slug))].sort().map((slug) => ({ slug }))); }
  else { for (const p of by) add(d.side[p].hand.filter(low)); for (const p of by) add(d.side[p].deck.slice(0, 2).filter(low)); }
  for (const p of pal ? [ME] : by) {
    const n = on(p).length; add(d.side[p].hand.filter((c) => M(c) && !low(c) && n >= (names[p] === 'Dragon' ? 1 : RULES.tributes(of(c).level))));
    if (d.side[p].hand.some((c) => d.brings(c.kind))) add(d.calls(p).filter((x) => x.ok).map((x) => x.card)); // it can be called
    if (STYLES[names[p]].ace && d.side[p].extra.length && n) add([d.side[p].extra[0]]); // the ace, as soon as somebody stands there who could pay
  }
  for (const p of pal ? [ME] : by) if (CALLS.has(names[p])) add(d.servants(p)); // whom it calls from nowhere
  return [...new Set(out)];
}
let sought = '';
// The pictures of the cards you draw next are fetched and unpacked before they come into the hand: no card arrives with a dark window.
const ink = new Map();
function dry() {
  for (const c of d.side[ME].deck.slice(0, 3)) {
    if (ink.has(c.id)) continue; const f = face(c, ME), bg = f.querySelector('.win')?.style.backgroundImage.match(/url\("?([^")]+)"?\)$/)?.[1], l = [...f.querySelectorAll('img')]; if (bg) { const i = new Image(); i.src = bg; l.push(i); }
    ink.set(c.id, l); for (const i of l) i.decode?.().catch(() => {}); if (ink.size > 8) ink.delete(ink.keys().next().value);
  }
}
function refetch() { if (fast || !sought || d.winner !== null) return; dry(); const l = coming(), key = l.join(); if (key !== sought) { sought = key; world.preload(l.map((x) => d.cards[x])); } }
async function fetching() {
  const g = game, here = () => g === game; sought = ''; if (!sound.state.music) sound.music(null); sound.load(['tap', 'pick', 'draw', 'lay', 'turn', 'set', 'vs']);
  await new Promise((ok) => setTimeout(ok, 120)); if (!here()) return; // the pictures of the hand have been asked for by now; the models follow them, with less urgency
  const l = coming(), { first, all } = world.preload(l.map((x) => d.cards[x]), true); sought = l.join() || '-';
  await first; if (here()) sound.load(); await all; if (here() && d.winner === null) sound.music(names[ME]);
}
const back_ = () => { try { localStorage.removeItem(LEFT_); } catch {} };
function open(greet) {
  try { localStorage.removeItem(LEFT_); } catch {}
  if (begun) window.load?.out();
  $('side').before($('info')); held.clear(); look = null; $('pile').classList.remove('elect'); $('pile').hidden = $('log').hidden = true; tense(); document.body.classList.remove('choosing'); dye(document.body, names[ME]); $('table').inert = false; $('over').hidden = $('room').hidden = true;
  guard(); ground(arena); if (!fast) world.reset(); draw(); save(); if (!fast) world.run(); fit();
  if (fast) { sound.load(); sound.music(names[ME]); } else { const own = d.side.flatMap((q) => [...q.hand, ...q.deck, ...q.extra]).filter((c) => c.type === 'monster').map((c) => c.slug); for (const p of [0, 1]) if (CALLS.has(names[p])) own.push(...d.servants(p).map((c) => c.slug)); world.keep(own, names); fetching(); }
  const g = game, start = () => { if (g !== game) return; if (d.turn === 1 && !fast) for (let i = 0; i < 5; i++) sound.play('draw', { delay: 0.12 + i * 0.13, gain: 0.7, rate: 1 + 0.03 * i }); if (d.winner === null && (d.player !== ME || d.ask)) rival(); }, first = () => { if (g !== game) return; if (greet === true || fast) return greet ? meet(start) : start(); const st = stock(goods(), () => g === game); if (!greet) return start(); /* 'late': a duel that goes on. When everything is still on the device nobody sees a pause */ const t = performance.now(), wait_ = () => { if (g !== game) return; if (st.done) start(); else if (performance.now() - t > 900) meet(start); else setTimeout(wait_, 60); }; wait_(); };
  if (phone.matches && !upright) { upright = true; try { localStorage['mythos-upright'] = 1; } catch {} $('tilt').hidden = false; $('wide').hidden = !(screen.orientation?.lock && document.documentElement.requestFullscreen); level = first; } else first(); // the duel waits
}
// Phones: the table is widest sideways, so it is asked once, ever; upright works as well.
const phone = matchMedia('(orientation:portrait) and (pointer:coarse) and (max-width:600px)'); let upright = false, level = null; try { upright = !!localStorage['mythos-upright']; } catch {}
const settled = () => { $('tilt').hidden = true; const f = level; level = null; f?.(); };
phone.addEventListener('change', () => { if (!phone.matches && level) settled(); });
$('upright').onclick = settled;
$('wide').onclick = async () => { try { await document.documentElement.requestFullscreen(); await screen.orientation.lock('landscape'); } catch { $('wide').hidden = true; } };
// A duel against the computer waits on the start page until you come back: nothing is lost, so nobody is asked. A friend is not left without a question.
const doubt = () => { $('setup').hidden = true; $('sure').querySelector('p').textContent = pal ? 'The duel ends for your friend as well.' : 'It waits for you on the start page.'; $('sure').hidden = false; $('stay').focus({ preventScroll: true }); };
$('quit').onclick = () => { if (pal) return doubt(); $('setup').hidden = true; $('go').onclick(); };
$('stay').onclick = () => { $('sure').hidden = true; };
// "Back" on a phone closes what is open, then asks before it leaves a duel. It never throws anyone out of the game in the middle of a turn.
const guard = () => { if (history.state !== 'duel') history.pushState('duel', ''); };
addEventListener('popstate', () => {
  if (invited()) return; if (document.body.classList.contains('choosing') || !d) return; if (!$('over').hidden) return choose(); guard();
  const l = ['sure', 'setup', 'help', 'pile'].map($).filter((e) => !e.hidden); if (l.length) l[0].hidden = true; else if (!unlog()) $('quit').onclick();
});
$('go').onclick = () => { if (!pal) { if (!busy && d?.winner === null) save(); try { localStorage[LEFT_] = 1; } catch {} } choose(); };
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('sure').hidden) $('sure').hidden = true; });
function choose() {
  game++; door++; sought = ''; chance = null; ahead = []; was = [[], []]; $('banner').replaceChildren(); $('harm').textContent = ''; plate(0, null); plate(1, null); level = null; look = null; $('tilt').hidden = $('sure').hidden = $('pile').hidden = $('meet').hidden = $('setup').hidden = $('help').hidden = $('log').hidden = true; document.body.classList.remove('fight'); link?.close(); link = null; document.body.classList.remove('away');
  $('pile').classList.remove('elect'); sound.music('home'); sound.tension(false); document.body.classList.add('choosing'); saved = stored(); rivalry = saved?.names[1] ?? null; if (saved) chosen = saved.names[0]; $('tour').hidden = $('choice').hidden = true; $('table').inert = true; $('over').hidden = $('room').hidden = true;
  const back = $('choice').querySelector('.shut'); $('decks').replaceChildren(...Object.keys(decks).map((name) => {
    const b = el('button', 'pick'); b.dataset.deck = name; face_(name, b); const im = new Image(); im.alt = ''; firstShot.then(() => { im.src = `assets/scenes/tile_${name.toLowerCase()}.webp`; }); b.append(im, el('b', '', titleOf(name))); b.onclick = () => { $('choice').hidden = true; take(name); $('play').focus({ preventScroll: true }); };
    return b;
  }), back);
  if (d) world.reset(); world.stop(); take(decks[chosen] ? chosen : Object.keys(decks)[0], true); knock();
}
// A deck's boss looks out of a small frame; e carries the deck's colours.
function face_(name, e) {
  const boss = boss_(name), i = el('i'), [f, ft] = DECK[name]; e.style.cssText = `--f:${f};--ft:${ft}`; e.style.setProperty('--e', emblem(name));
  if (boss.card) { const im = new Image(), full = `${BASE}${boss.slug}/${boss.card}`; im.alt = ''; im.onerror = () => { im.onerror = null; im.src = full; }; im.src = `assets/ui/face_${name.toLowerCase()}.webp`; im.style.objectPosition = (FACE[boss.slug] ?? [50, 12]).map((x) => `${x}%`).join(' '); i.append(im); }
  return i;
}
// The tour: every deck is a rival, and whoever is beaten once stays gold. The next one waits beside your deck; a tap opens them all.
let record = {}, rivalry = null, prize = null; // prize: whether the win of this duel, once it is written down, was the first against that deck
const medals = () => { let o = {}; try { o = JSON.parse(localStorage['mythos-won'] ?? '{}') || {}; } catch {} for (const n of Object.keys(o)) record[n] = Math.max(record[n] ?? 0, +o[n] || 0); }; medals(); // another tab may have won some meanwhile
function score() { if (prize !== null) return prize; const n = names[1 - ME]; medals(); prize = !(record[n] > 0); record[n] = (record[n] ?? 0) + 1; try { localStorage['mythos-won'] = JSON.stringify(record); } catch {} return prize; }
const beaten = () => Object.keys(decks).filter((n) => record[n] > 0);
function nextRival(mine = chosen) {
  const l = Object.keys(decks), i = l.indexOf(mine), round = [...l.slice(i + 1), ...l.slice(0, i), mine].filter((n) => decks[n]), left = round.filter((n) => !(record[n] > 0));
  return left[0] ?? round[Math.floor(Math.random() * Math.max(1, round.length - 1))];
}
function medal(name, tag = 'button') {
  const b = el(tag, `medal${record[name] > 0 ? ' gold' : ''}`); b.append(face_(name, b), el('b', 'off', `${titleOf(name)}${record[name] > 0 ? ', beaten' : ''}`)); b.dataset.deck = name; b.title = titleOf(name); return b;
}
function versus() {
  if (!decks[rivalry]) rivalry = nextRival(); lay_in(); const b = $('rival'), n = asked ? caller?.deck : rivalry; b.hidden = !decks[n]; if (b.hidden) return; b.replaceChildren(face_(n, b)); b.style.setProperty('--n', asked ? 0 : beaten().length / Object.keys(decks).length);
  b.setAttribute('aria-label', asked ? `Your friend plays ${titleOf(n)}` : `Rival: ${titleOf(n)}. ${beaten().length} of ${Object.keys(decks).length} beaten`); b.title = titleOf(n);
}
function tour() {
  $('ring').replaceChildren(...Object.keys(decks).map((n) => { const b = medal(n); b.setAttribute('aria-pressed', n === rivalry); b.onclick = () => { rivalry = n; saved = null; $('tour').hidden = true; label(); $('play').focus({ preventScroll: true }); }; return b; }));
  opened('tour'); ($('ring').querySelector('[aria-pressed=true]') ?? $('ring').firstChild).focus({ preventScroll: true });
}
// Every deck at a glance, with its name; the arrows, or a finger that wipes over the page, lead from one to the next.
$('all').onclick = () => { opened('choice'); $('decks').querySelector('[aria-pressed=true]')?.scrollIntoView({ block: 'nearest' }); };
const onward = (by) => { const l = Object.keys(decks); take(l[(l.indexOf(chosen) + by + l.length) % l.length]); };
$('prev').onclick = () => onward(-1); $('next').onclick = () => onward(1);
{ let from = null; $('start').addEventListener('pointerdown', (e) => { from = e.target.closest('button') ? null : [e.clientX, e.clientY]; }); $('start').addEventListener('pointerup', (e) => { if (!from) return; const x = e.clientX - from[0], y = e.clientY - from[1]; from = null; if (Math.abs(x) > 48 && Math.abs(x) > 1.6 * Math.abs(y)) onward(x < 0 ? 1 : -1); }); }
$('rival').onclick = () => { if (!asked) tour(); };
// The start page: the chosen deck's painting, its name and its plan.
let chosen = ''; try { chosen = localStorage['mythos-deck'] ?? ''; } catch {} const newcomer = !chosen;
function take(name, first) {
  chosen = name; try { localStorage['mythos-deck'] = name; } catch {}
  const left = stored()?.names[0]; for (const b of $('decks').querySelectorAll('.pick')) { b.setAttribute('aria-pressed', b.dataset.deck === name); const w = b.dataset.deck === left; b.classList.toggle('waits', w); b.setAttribute('aria-label', titleOf(b.dataset.deck) + (w ? ', a duel is waiting' : '')); } // a duel that was left waits at its deck
  dye($('start'), name); dye(document.body, name); fill(name);
  $('ask').textContent = titleOf(name); $('way').textContent = STYLES[name].way; if (!first) { const o = stored(); saved = o?.names[0] === name ? o : null; rivalry = saved?.names[1] ?? null; } label();
  shoot(name); hue(name);
}
// The name as large as the sheet allows: how wide it is, in its own letter size.
const ruler = document.createElement('canvas').getContext('2d'), fill = (word) => { ruler.font = `800 100px "Alegreya SC"`; $('ask').style.setProperty('--long', (ruler.measureText(titleOf(word)).width / 100 + 0.04).toFixed(3)); };
document.fonts?.load('800 100px "Alegreya SC"').then(() => { if (chosen) fill(chosen); }, () => {});
let begun = false; // begun: the page has opened, with whatever it opened
const hue = (name) => { try { localStorage['mythos-hue'] = DECK[name].slice(0, 2).join(' '); localStorage['mythos-deck'] = name; } catch {} }; // the next visit begins in this colour, before any script
// The two buttons of the start page. With an invitation: who invites, whether he is there, and one tap to be in the duel.
function label() {
  $('play').textContent = stale ? 'New link' : !asked && saved ? 'Continue' : 'Duel'; $('friend').textContent = asked ? 'Not now' : 'Play a friend'; document.body.classList.toggle('invited', !!asked);
  const e = $('guest'), say = stale || (caller ? 'Your friend is waiting for you' : caller === null ? 'Your friend is not here yet' : 'A friend invites you'); e.hidden = !asked; e.classList.toggle('here', !!caller && !stale); if (e.textContent !== say) e.textContent = say; versus();
}
// The page of a deck is its painting. The small one of the list stands in until the large one is here; the two next to it are fetched ahead, so that the arrows never wait.
let painted, seen1 = 0; const firstShot = new Promise((ok) => { painted = ok; }), shotOf = (n) => `assets/scenes/${n.toLowerCase()}.webp`;
function shoot(name) {
  const box = $('shot'), f = el('figure'), im = new Image(), here = () => f.dataset.deck === chosen; if (box.lastChild?.dataset.deck === name) return; f.dataset.deck = name; f.style.backgroundImage = `url(assets/scenes/tile_${name.toLowerCase()}.webp)`; im.alt = ''; box.append(f);
  const on = () => { if (f.classList.contains('on')) return; f.classList.add('on'); for (const x of box.children) if (x !== f && [...box.children].indexOf(x) < [...box.children].indexOf(f)) setTimeout(() => x.remove(), 600); };
  const done = () => { seen1 = 1; on(); painted(); if (!here() || navigator.connection?.saveData) return; const l = Object.keys(decks), i = l.indexOf(name); for (const by of [1, -1]) new Image().src = shotOf(l[(i + by + l.length) % l.length]); };
  im.onload = () => { f.append(im); requestAnimationFrame(() => im.classList.add('on')); done(); }; im.onerror = done; im.src = shotOf(name); setTimeout(on, 250);
}
$('play').onclick = () => { if (stale) return invite(); if (asked) return room(chosen); if (saved && restore()) return; begin(chosen, rivalry ?? nextRival(), undefined, 0, true); };
$('friend').onclick = () => { if (!asked) return invite(); asked = ''; used(); knock(); };

// ------------------------------------------------------------ a duel between two people: both run the same rules and pass each other the moves
let net = null, asked = '', caller, stale = '', seen_ = null, door = 0; // caller: who invites, null while he is not there; stale: why the invitation is no longer good; seen_: our look in at his door; asked: the code of an invitation; door: counts the rooms, so that one that was left while it was still opening stays shut
const hooks = () => ({
  onCode: (code) => { if (document.body.classList.contains('choosing')) stage('host', 'Play a friend', code); }, // not when it is only opened again for a friend who is already there
  onStart: ({ me, decks: two, seed }) => { if (!two.every((x) => decks[x])) return lost('Your friend has a deck that is missing here. Reload the page.'); begin(two[me], two[1 - me], seed, me, true); },
  onAction: (move, hash) => { if (move.a !== 'again') return inbox.push([move, hash]); wish[1] = true; if (!$('over').hidden) offer(); },
  onVisit: (n) => { if (at_ !== 'host') return; clearTimeout(gone_); if (n) presence('Your friend is choosing a deck', true); else gone_ = setTimeout(() => presence('Your friend has left'), 1800); }, // whoever sits down leaves the door first
  onState: (x) => { document.body.classList.toggle('away', x === 'waiting'); if (x === 'absent') $('waits').textContent = 'Your friend’s game has to be open on their screen'; },
  onLost: (why = 'The connection was lost.') => { // a duel that is decided stays decided, and moves that have arrived are shown first
    if (d && pal && !document.body.classList.contains('choosing') && (d.winner !== null || inbox.length)) { link = null; gone = why; document.body.classList.remove('away'); if (!$('over').hidden) offer(); } else lost(why);
  },
});
const online = async () => { if (!net) { const n = await import('./net.js'); n.mark(cards.map((c) => [c.slug, c.deck, c.level, c.atk, c.defense, !!c.extra]), EFFECTS, STYLES, SPELLS); net = n; } return net; };
// The sheet for finding each other. at: 'open' (a place in a room is on its way), 'host' (ours is there), 'type' (a code is wanted), 'lost' (it came to nothing: a new link).
const shares = !!navigator.share && matchMedia('(pointer:coarse)').matches; // phones have a good sheet for it; at a computer the link is copied
let at_ = '', gone_ = 0; const presence = (say, here = false) => { $('waits').textContent = say; $('waits').classList.toggle('here', here); };
function stage(at, say, code = '') {
  if (at !== 'host' || $('code').textContent !== code) { $('copy').hidden = false; $('address').hidden = true; $('copy').textContent = shares ? 'Share' : 'Copy link'; }
  at_ = at; clearTimeout(gone_); $('room').hidden = false; $('roomsay').textContent = say; $('code').textContent = code; $('qr').hidden = $('hosting').hidden = at !== 'host'; $('typein').hidden = !['host', 'lost'].includes(at); $('joining').hidden = at !== 'type'; $('anew').hidden = at !== 'lost'; $('waits').hidden = !['open', 'host'].includes(at);
  presence(at === 'host' ? 'Waiting for your friend' : 'One moment'); if (at === 'host') $('qr').replaceChildren(qrImage(net.inviteLink(code)));
}
const OFFLINE = 'Playing online does not work here. Open the public page in your browser.';
async function enter(say, make) {
  const mine = ++door; link?.close(); link = null; used(); stage('open', say);
  try { await online(); if (mine === door) link = make(); } catch { if (mine === door) lost(OFFLINE); }
}
const room = (name, code = asked) => { $('typed').value = code; return enter('Joining', () => { const by = seen_; seen_ = null; return net.join(code, name, hooks(), by); }); }; // the code stays in the field for a second try
// One tap: the room is there, the link is on its way. The code is made here, so that the phone's own sheet can open inside the touch.
async function invite() {
  asked = ''; stale = ''; caller = undefined; const mine = ++door; link?.close(); link = null; used(); if (!net) { stage('open', 'Play a friend'); try { await online(); } catch { return lost(OFFLINE); } if (mine !== door) return; }
  const code = net.newCode(); stage('host', 'Play a friend', code); label(); link = net.host(chosen, hooks(), code); send(false);
}
// The link, by the phone's sheet or the clipboard. asked_: the button was pressed, so it always does something one can see.
async function send(asked_ = true) {
  const b = $('copy'), url = net.inviteLink($('code').textContent), said = b.textContent; if (shares) { try { return await navigator.share({ title: 'Mythos', text: 'Duel me in Mythos!', url }); } catch (e) { if (e.name === 'AbortError' || !asked_) return; } }
  if (await copy(url)) { b.textContent = 'Link copied'; setTimeout(() => { if (b.textContent === 'Link copied') b.textContent = said; }, 2500); } else if (asked_) { b.hidden = true; const a = $('address'); a.hidden = false; a.value = url; a.focus(); a.select(); } // where a page may not copy, a finger can
}
// An invitation was opened: look who is there, while the deck is being chosen. Whoever is new and would play the same deck gets another good one.
async function knock() {
  seen_?.close(); seen_ = null; caller = undefined; stale = ''; label(); const c = asked; if (!c) return; try { await online(); } catch { stale = OFFLINE; return label(); } if (c !== asked || !document.body.classList.contains('choosing') || !$('room').hidden) return;
  seen_ = net.visit(c, { onHost: (x) => { if (c !== asked) return; caller = x; if (x?.full) stale = 'This game already has two players.'; if (newcomer && x && x.deck === chosen) take(['Dragon', 'Dino', 'Fish'].find((n) => decks[n] && n !== x.deck)); label(); }, onLost: (why) => { if (c !== asked) return; seen_ = null; stale = why; label(); } });
}
// After a reload: the same room again, and the duel up to where it was. The friend saw "Waiting for your friend" meanwhile.
async function resume() {
  let r = null; try { r = JSON.parse(sessionStorage['mythos-room']); } catch {} if (!r) return false; const other = invitation() !== r.code && invitation();
  if (r.seed === null && other) { try { sessionStorage.removeItem('mythos-room'); } catch {} return false; } // a newer invitation counts more than a room nobody has come to
  chosen = decks[r.deck] ? r.deck : chosen; choose(); await enter(r.side ? 'Joining' : 'Play a friend', () => net.rejoin(hooks())); const p = link?.past;
  if (p) begin(p.decks[p.me], p.decks[1 - p.me], p.seed, p.me, 'late', p.moves), other && leaveFor(other); else if (!link && at_ === 'open') { $('leave').onclick(); return false; } return true; // what was kept makes no sense
}
function lost(why) {
  game++; door++; chance = null; ahead = []; busy = false; link?.close(); link = null; document.body.classList.remove('away'); asked = ''; $('banner').replaceChildren(); $('meet').hidden = $('sure').hidden = true;
  if (document.body.classList.contains('choosing')) { stage('lost', why); label(); return; }
  $('pile').hidden = true; $('over').hidden = false; $('over').className = 'lost'; $('over').querySelector('h2').textContent = 'Duel ended'; $('why').textContent = why; $('crest').replaceChildren(); $('row').replaceChildren(); $('again').disabled = false; $('again').textContent = 'New link'; $('again').focus();
}
$('copy').onclick = () => send(); $('anew').onclick = invite;
// The result, for anyone: what beat what, and where to play.
$('tell').onclick = async () => {
  const b = $('tell'), url = location.origin + location.pathname, text = $('over').classList.contains('won') ? `My ${titleOf(names[ME])} deck beat ${titleOf(names[1 - ME])} in Mythos. Can yours?` : 'Duel me in Mythos!'; if (shares) { try { return await navigator.share({ title: 'Mythos', text, url }); } catch (e) { if (e.name === 'AbortError') return; } }
  if (await copy(`${text} ${url}`)) { b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Share'; }, 2500); }
};
$('typein').onclick = () => { door++; link?.close(); link = null; stage('type', 'Enter the code'); $('typed').value = ''; $('typed').focus(); };
$('typed').oninput = () => { const e = $('typed'), v = e.value.trim(); if (v.length > 5) e.value = net?.readCode(v).code ?? v.replace(/[^a-z0-9]/gi, '').slice(0, 5); }; // a pasted link shrinks to its code
$('joining').onsubmit = async (e) => { e.preventDefault(); const n = await online().catch(() => null); if (!n) return lost(OFFLINE); const c = n.readCode($('typed').value); if (c.code) room(chosen, c.code); else $('roomsay').textContent = c.why; };
$('leave').onclick = () => { door++; asked = ''; used(); link?.close(); link = null; document.body.classList.remove('away'); $('room').hidden = true; at_ = ''; knock(); };
// An invitation is a code in the address. It stays there until it is used, so that a reload does not lose it, and then goes: the duel after it is another one.
const invitation = () => /^#room-([a-z0-9]{5})$/i.exec(location.hash)?.[1].toUpperCase() ?? '';
const used = () => { if (invitation()) history.replaceState(history.state, '', location.pathname + location.search); };
const leaveFor = (code) => { doubt(); asked = code; }; // a friend is waiting: that is asked first
function invited() { // the link was opened in a page that is already here
  const c = invitation(); if (!c || !Object.keys(decks).length) return false; const home = document.body.classList.contains('choosing');
  if (link && c === link.code) { used(); return true; } // one is in there already
  if (!home && pal && link && $('over').hidden) { used(); guard(); leaveFor(c); return true; }
  asked = c; if (home) { if (!$('room').hidden) { $('leave').onclick(); asked = c; } knock(); } else choose(); return true;
}
addEventListener('hashchange', invited);

let enlarge = null; // set just below: a card as large as the screen allows
tilting($('big'), 0.3);
// The opened card, tapped once more: as large as the screen allows, and it turns with the finger. Beside it what it does, and for a monster its title and its story.
{
  const box = $('large'), close = () => { box.hidden = true; box.replaceChildren(); }, tilt = tilting(box, 1); let at = [0, 0];
  $('big').onpointerdown = box.onpointerdown = (e) => { at = [e.clientX, e.clientY]; };
  const tapped = (e) => Math.hypot(e.clientX - at[0], e.clientY - at[1]) < 12; // turning it is not a tap
  $('big').onclick = (e) => { if ($('big').firstChild && tapped(e)) enlarge($('big').firstChild); };
  enlarge = (c) => { const big = c.cloneNode(true), m = d.cards[c.dataset.slug], say = m ? effectText(m.slug) : $('lore').textContent, t = el('div', 'tale'); big.style.transform = '';
    box.replaceChildren(big); box.hidden = false; if (say && big.offsetWidth < 300) t.append(el('p', '', say)); if (m) /* a card this large tells it itself */ t.append(el('h3', '', m.name.split(', ')[1]), el('p', 'lore', m.lore)); if (t.firstChild) box.append(t); tilt?.nudge();
  };
  box.onclick = (e) => { if (tapped(e)) close(); };
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) { close(); e.stopImmediatePropagation(); } }, true);
}
$('end').onclick = endTurn;
$('again').onclick = () => { if (pal) { if (!link) { choose(); return invite(); } wish[0] = true; link.send({ a: 'again' }); return offer(); } const n = $('again').dataset.next; begin(names[ME], decks[n] ? n : names[1 - ME], undefined, 0, !!n); };
$('other').onclick = choose;

// ------------------------------------------------------------ buttons beside what you chose, and an arrow while you drag an attack
const mid = (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r]; };
const lying = (c) => $('b0').children[d.side[ME].back.findIndex((x) => x && (c ? x === c : x.kind === 'way' && x.up))] ?? null; // a card of yours behind the monsters
const anchor = () => (chance && !look ? $('b0').children[chance.i] : look?.deck ? $('life' + s(look.p)) : look?.card && held.has(look.card.id) ? held.get(look.card.id) : pick?.card ? held.get(pick.id) ?? $('b0').children[pick.back] : pick?.z !== undefined ? $('f0').children[pick.z] : pick?.mode === 'pull' ? lying() : look?.z !== undefined ? $('f' + s(look.p)).children[look.z] : look?.p === ME && look.card ? $('b0').children[d.side[ME].back.indexOf(look.card)] ?? beside_(look) : look?.card ? $('b1').children[d.side[look.p].back.indexOf(look.card)] ?? beside_(look) : null);
const beside_ = (l) => { const k = d.side[l.p].ground === l.card ? 'ground' : d.side[l.p].extra.includes(l.card) ? 'extra' : null; return k && document.querySelector(`.beside[data-p="${s(l.p)}"][data-k=${k}]`); }; // what lies beside the zones
// One plain arrow, bent upwards, from a to b (points on the screen).
function arrow(a, b) {
  const [line, head] = $('arrows').children, far = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - far * 0.16], t = Math.atan2(b[1] - m[1], b[0] - m[0]), w = (o, l) => `${(b[0] + Math.cos(t + o) * l).toFixed(1)} ${(b[1] + Math.sin(t + o) * l).toFixed(1)}`;
  line.setAttribute('d', `M${a.map((x) => x.toFixed(1))}Q${m.map((x) => x.toFixed(1))} ${w(Math.PI, 12)}`); head.setAttribute('d', `M${w(0, 4)}L${w(2.5, 20)}L${w(Math.PI, 11)}L${w(-2.5, 20)}Z`);
}
const upright_ = matchMedia('(max-width:1000px) and (orientation:portrait)'); // there the own plate lies right above the hand, and it stays in sight
function place() {
  const e = $('acts'), a = anchor(), pull = drag?.on && !drag.card;
  const blow = chance?.when === 'attack' && $('f1').children[chance.z]; $('arrows').classList.toggle('on', !!(pull || blow));
  if (blow) arrow(mid(blow).slice(0, 2), mid(chance.t === null ? $('life0') : $('f0').children[chance.t]));
  document.body.classList.toggle('asked', !!chance); // the answer lies under the thumb, where the turn is ended otherwise
  if (pick?.mode === 'away' && mine()) { e.style.transform = `translate(${Math.round(mid($('hand'))[0])}px,${Math.round((upright_.matches ? $('low') : $('hand')).getBoundingClientRect().top - e.offsetHeight - 8)}px)`; return; }
  if (calling()) { // the fan and what belongs to it stand together in the middle: beside each other, upright one below the other
    const box = $('calls'), q = box.getBoundingClientRect(), w = e.offsetWidth, [l, r] = notch(), side = !upright_.matches, left = side ? Math.max(112 + l, (innerWidth - q.width - w - 12) / 2) : (innerWidth - q.width) / 2; box.style.left = `${Math.round(left + q.width / 2)}px`;
    e.style.transform = `translate(${Math.round(side ? Math.min(left + q.width + 12 + w / 2, innerWidth - r - w / 2 - 8) : innerWidth / 2)}px,${Math.round(side ? q.top + 4 : q.bottom + 10)}px)`; return;
  }
  if (!a || document.body.classList.contains('fight')) return;
  const [x, y, r] = mid(a.closest('#hand') ? a.firstChild : a), card_ = !!a.closest('#hand,#b0,#low,#f1,#b1'), W = innerWidth, w = e.offsetWidth / 2 + 8;
  if (a.closest('#hand') && !pick?.mode && !upright_.matches) { const right = x < W / 2, half = r.width / 2 + 8 + e.offsetWidth / 2, low = innerHeight - (parseFloat(getComputedStyle($('hand')).getPropertyValue('--stay')) || 60); e.classList.toggle('right', right); let X = right ? x + half : x - half, Y = low - 8 - e.offsetHeight; const q = $('life0').getBoundingClientRect(); if (X - e.offsetWidth / 2 < q.right + 6 && X + e.offsetWidth / 2 > q.left - 6 && Y < q.bottom + 6 && Y + e.offsetHeight > q.top - 6) Y = q.top - 10 - e.offsetHeight; X = Math.max(e.offsetWidth / 2 + 8, Math.min(W - e.offsetWidth / 2 - 8, X)); e.style.transform = `translate(${Math.round(X)}px,${Math.round(Math.max(8, Y))}px)`; return; } e.classList.remove('right');
  if (e.childElementCount) e.style.transform = `translate(${Math.round(Math.max(w, Math.min(W - w, x)))}px,${Math.round(Math.max(8, chance && !look && chance.may.length < 2 && !upright_.matches ? innerHeight - e.offsetHeight - 30 : card_ ? r.top - 8 - e.offsetHeight : look?.deck ? r.bottom + (tall.matches ? 12 : 28) : Math.min(r.bottom + 14, innerHeight - e.offsetHeight - 8)))}px)`;
  if (pull) arrow([x, y], drag.hit ? mid(drag.hit.id === 'top' ? $('face1') : drag.hit) : drag.at);
}
// Cards and attackers can be dragged: a card onto the table, an attacker onto its target.
let drag = null, dragged = false;
addEventListener('pointerdown', (e) => { // the hand opens under the finger, the edges wake
  tap = null; if (!d || e.button || body_.contains('choosing') || body_.contains('fight')) return; const b = under_(e); if (b) { tap = { b, x: e.clientX, y: e.clientY, finger: e.pointerId }; b.classList.add('under'); widen(e.clientX); press = true; unfold(); }
  if (!b && e.target.closest?.('#table') && !e.target.closest('#side,#hand,#acts') && (e.clientY < 40 || e.clientX < 40 || e.clientX > innerWidth - 40 || e.target.closest('.plate,#menu'))) wake();
}, true);
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { if (press) { press = false; setTimeout(unfold, 40); } });
// Which card is meant is settled when the finger comes down, by the column it is in: afterwards the hand opens and everything moves. The lower edge of the screen belongs to the hand.
let tap = null;
function under_(e) {
  const on = e.target.closest?.('#hand button'), h = $('hand'), l = [...h.children]; if (!l.length || (!on && e.target.closest?.('button,#acts,#side,#calls,.slab,#large'))) return null;
  const at = l.map((b) => b.getBoundingClientRect()), band = h.classList.contains('open') ? innerHeight - 50 - (parseFloat(getComputedStyle(h).paddingBottom) - 9 || 0) : at[0].top - 6; if (e.clientY < band) return on;
  let hit = null, least = 26; at.forEach((r, i) => { const m = (r.left + r.right) / 2, half = Math.max(22, (at[1] ? Math.abs(at[1].left - at[0].left) : r.width) / 2), w = Math.abs(e.clientX - m) - half; if (w < least) { least = w; hit = l[i]; } }); return hit ?? on;
}
function lifted_(e, ok) { const t = tap; if (e.pointerId !== t?.finger) return; tap = null; for (const b of held.values()) b.classList.remove('under'); if (!ok || dragged || Math.hypot(e.clientX - t.x, e.clientY - t.y) > 14 || !t.b.isConnected) return; dragged = true; setTimeout(() => { dragged = false; }, 40); t.b.onclick(); }
if (matchMedia('(hover:hover)').matches) { $('hand').addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse' && !e.buttons) { widen(e.clientX); hover = true; unfold(); } }); $('hand').addEventListener('pointerleave', () => { hover = false; unfold(); }); addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && d && !e.buttons && (e.clientY < 70 || e.clientX < 50)) wake(1500); }); }
$('hand').addEventListener('focusin', () => unfold()); $('hand').addEventListener('focusout', () => setTimeout(unfold));
addEventListener('pointerdown', (e) => {
  if (drag || e.button || !d || (!mine() && !(busy && d.player === ME && d.winner === null && !chance))) return;
  const b = tap?.b ?? e.target.closest?.('#f0 button[data-z]'); if (!b) return;
  drag = { x: e.clientX, y: e.clientY, finger: e.pointerId, b, card: b.dataset.id && d.me.hand.find((c) => c.id === +b.dataset.id), z: +b.dataset.z }; if (drag.card) b.classList.add('under');
});
let ban = null; // the card that forbids your attacks this turn
function lift() {
  const c = drag.card; if (!mine() || (c && !playable(c) && !settable(c))) return false;
  if (!c && !d.canAttack(drag.z)) { const b = drag.b; if (d.me.field[drag.z]?.pos === 'atk') { b.classList.remove('nope'); void b.offsetWidth; b.classList.add('nope'); if (d.me.hushed && ban && !$('banner').firstChild) { const f = face(ban, 1 - ME); $('banner').replaceChildren(f); setTimeout(() => f.remove(), 1500); } } else if (d.canTurn(drag.z) && !d.me.hushed && d.canBattle()) { pick = { z: drag.z }; draw(); $('f0').children[drag.z].classList.add('nope'); } return false; } // it shakes its head, and the card that forbids it is shown
  drag.on = true;
  if (c) { pick = { id: c.id, card: c }; if (c.type === 'monster' ? needs(c) : playable(c) && (d.aims(c) || d.marks(c)?.length > 1)) Object.assign(pick, c.type === 'monster' ? { mode: 'tribute', give: [], hidden: false } : { mode: 'aim' }); $('ghost').replaceChildren(face(c, ME)); $('ghost').hidden = false; draw(); }
  else { const left = !!pick?.mode; pick = { z: drag.z }; if (left) { hand(); for (const b of $('mat').querySelectorAll('#f0 .aim,#b0 .aim,#b1 .aim')) b.classList.remove('aim'); } row(1 - ME); tell(); for (const b of $('f0').children) if (b.dataset.z) b.setAttribute('aria-pressed', b === drag.b); settle(); } // the row the finger is on stays as it is
  drag.b.classList.add('held'); document.body.classList.add('drag'); unfold(); return true;
}
addEventListener('pointermove', (e) => {
  if (e.pointerId !== drag?.finger) return;
  const x = e.clientX - drag.x, y = e.clientY - drag.y; drag.at = [e.clientX, e.clientY];
  if (!drag.on && drag.card) { // level along the open hand: whoever is under the finger is meant; slanting upwards the first one is taken out
    drag.from ??= [drag.x, drag.y]; const X = Math.abs(e.clientX - drag.from[0]), flat_ = X > 16 && drag.from[1] - e.clientY < X * 0.2, b = flat_ && document.elementFromPoint(e.clientX, e.clientY)?.closest('#hand button'), c = b && b !== drag.b && d.me.hand.find((q) => q.id === +b.dataset.id); if (c) { drag.b.classList.remove('under'); Object.assign(drag, { b, card: c, x: e.clientX, y: Math.max(drag.y, e.clientY), slid: true }); } if (drag.slid || Math.abs(x) > 8) drag.b.classList.add('under');
  }
  if (!drag.on) { if (drag.card ? -y < 14 || (-y < Math.abs(x) * 0.7 && e.clientY > drag.b.getBoundingClientRect().top) : Math.hypot(x, y) < 16) return; /* steeply, or once the finger has left the card upwards */ if (!lift()) { if (!drag.card && busy && d.player === ME && !chance && d.me.field[drag.z]?.pos === 'atk') { drag.wait = true; return; } drag = null; return; } }
  const to = document.elementFromPoint(e.clientX, e.clientY)?.closest(drag.card ? '#f0 .land,#mat .aim,#top.aim' : '#f1 .aim,#top.aim') ?? near(e.clientX, e.clientY);
  if (to !== drag.hit) { drag.hit?.classList.remove('over'); to?.classList.add('over'); drag.hit = to; }
  { const g = $('ghost'), q = to?.dataset.land !== undefined && mid(to); g.classList.toggle('laid', !!q); g.style.transform = `translate(${q ? q[0] : e.clientX}px,${q ? q[1] : e.clientY}px)`; } // over a free place it lies down there
  place();
});
// The body counts like the ground it stands on, and a little beside it as well.
function near(x, y) {
  let least = 30, hit = null;
  if (pick) for (const [p, b] of [0, 1].flatMap((p) => [...$('f' + p).children].map((b) => [p, b]))) if (b.classList.contains('aim') && (drag.card || p === 1)) {
    const r = b.getBoundingClientRect(), top = Math.min(r.top, world.head(p, +b.dataset.z)?.[1] ?? r.top), w = Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(top - y, 0, y - r.bottom)); if (w < least) { least = w; hit = b; }
  }
  return hit;
}
function drop(e, ok) {
  if (e.pointerId !== drag?.finger) return;
  if (drag.on && !drag.card && !drag.hit) drag.hit = document.elementFromPoint(e.clientX, e.clientY)?.closest('#f1 .aim,#top.aim') ?? near(e.clientX, e.clientY); // the finger has not moved since the drag was taken up
  const g = drag; drag = null; for (const b of held.values()) b.classList.remove('under'); if (!g.on && g.slid && ok) { dragged = true; setTimeout(() => { dragged = false; }, 40); g.b.onclick(); return; } if (!g.on) { if (g.wait && ok && busy && d.player === ME && d.winner === null) { const b = document.elementFromPoint(e.clientX, e.clientY)?.closest('#f1 [data-z],#top'); if (b || e.clientY < innerHeight * 0.4) later = { z: g.z, id: d.me.field[g.z]?.id, t: b?.dataset.z === undefined ? null : +b.dataset.z }; } return; } // drawn while the last move was still being shown: the blow follows as soon as it may
  dragged = true; setTimeout(() => { dragged = false; }, 40); $('ghost').hidden = true; g.b.classList.remove('held'); document.body.classList.remove('drag'); g.hit?.classList.remove('over');
  const y = e.clientY, c = g.card;
  if (!ok || !mine()) { pick = null; return d && draw(); }
  if (!c) { if (g.hit) return attack(g.z, g.hit.id === 'top' ? null : +g.hit.dataset.z); if (d.direct(g.z) && y < innerHeight * 0.4) return attack(g.z, null); return draw(); }
  if (y > innerHeight - 46) { pick = null; return draw(); } // back to the others
  if (pick?.mode) return g.hit ? g.hit.onclick({ target: g.hit }) : draw();
  if (g.hit && !g.hit.dataset.land && g.hit.dataset.z !== undefined && d.canDock(c) && d.docks().includes(+g.hit.dataset.z)) return act({ a: 'dock', id: c.id, z: +g.hit.dataset.z }); // let go over a machine it snaps on
  if (c.type === 'monster' && !d.canSummon(c)) { pick = null; return draw(); }
  if (c.type === 'spell') return playable(c) ? playSpell(c) : act({ a: 'set', id: c.id });
  summon(c, false, g.hit ? +g.hit.dataset.land : undefined);
}
// A tap counts even when the button under the finger is drawn anew between touching and letting go (an iPhone would drop it),
// and the end of the turn is remembered while your own last move is still being shown. Touched again, it is forgotten.
let under = null, clicked = 0, helped = null, soon = false, later = null; // later: { z, id, t } a blow that waits for the end of what is being shown
const ready_ = (on) => { later = null; soon = on; $('end').classList.toggle('soon', on); };
const way_ = (b) => { if (b.id) return `#${b.id}`; const k = ['z', 'id', 'back', 'slug', 'land', 'act'].find((x) => b.dataset[x] !== undefined), o = b.parentElement?.closest('[id]'); return k && o ? `#${o.id} [data-${k}="${b.dataset[k]}"]` : null; };
addEventListener('pointerdown', (e) => { const b = e.target.closest?.('#table button'); under = { b, q: b && way_(b), x: e.clientX, y: e.clientY }; }, true);
addEventListener('click', (e) => { if (!e.isTrusted) return; const b = e.target.closest?.('button'), q = b && way_(b); if (helped && helped.q === q && Date.now() - helped.t < 400) { e.stopPropagation(); e.preventDefault(); } else if (b) clicked = Date.now(); helped = null; }, true);
addEventListener('pointerup', (e) => {
  const u = under, t = Date.now(); under = null; if (!d || !u || drag?.on || Math.hypot(e.clientX - u.x, e.clientY - u.y) > 12) return;
  if (busy && d.player === ME && d.winner === null && !chance && !fast) { const r = $('end').getBoundingClientRect(); if (e.clientX > r.left && e.clientX < r.right && e.clientY > r.top && e.clientY < r.bottom && getComputedStyle($('end')).visibility === 'visible') return ready_(!soon); if (u.b) ready_(false); }
  if (u.q && !u.b.isConnected) setTimeout(() => { const n = document.querySelector(u.q); if (clicked >= t || !n || n.disabled) return; helped = { q: u.q, t: Date.now() }; n.click(); }, 60);
}, true);
addEventListener('pointerup', (e) => { drop(e, true); lifted_(e, true); }); addEventListener('pointercancel', (e) => { drop(e, false); lifted_(e, false); });
addEventListener('click', (e) => { if (dragged) { e.stopPropagation(); e.preventDefault(); } }, true);
$('mat').onclick = (e) => { if (e.target.closest('button')) return; if (pick && mine()) { pick = null; draw(); } else if (look) see(null); }; // the empty table lets go

addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (document.body.classList.contains('fight')) skip(); else if (unlog()); else if (!$('pile').hidden) shut(); else if (look) see(null); else if (pick && !busy) { pick = null; draw(); } } });
// Keep the table clear of the hand and the plates.
function fit() {
  safe_ = null;
  const top = $('top').offsetTop + $('top').offsetHeight, hand = $('hand').offsetHeight, wide = innerWidth > innerHeight, flat = wide && innerHeight < 560; // offsets, because the hand may be moved out of sight just now
  if (innerWidth > 1000 && !flat) world.resize([20, 190, 74, 190]); else if (wide) { const side = Math.round(Math.min(160, innerWidth * 0.165)); world.resize([4, side, 34, side]); } else world.resize([54, 6, 96, 6]);
  settle(); room4();
}
addEventListener('resize', () => { if (d && !document.body.classList.contains('choosing')) fit(); });

// An unfinished duel against the computer survives a reload. Kept twice: in this tab, so that another one cannot take it away, and for the next visit, where the last one to move counts.
const KEEP = ['ask', 'chain', 'side', 'turn', 'player', 'phase', 'winner', 'ids', 'studied', 'rolls'], SAVE = 'mythos-duel-7', LEFT_ = 'mythos-left', tab = Math.random().toString(36).slice(2), places = [() => sessionStorage, () => localStorage];
const peek = (at) => { try { return JSON.parse(at()[SAVE]); } catch { return null; } };
const forget = () => { for (const at of places) if (peek(at)?.by === tab) try { at().removeItem(SAVE); } catch {} };
function save() {
  if (pal) return; if (d.winner !== null) { if (d.winner === ME) score(); return forget(); } // a win counts from the deciding move on, not from its last picture
  const t = JSON.stringify({ by: tab, names, arena, seed: d.seed, log: log.rows, slugs: Object.keys(d.cards), ...Object.fromEntries(KEEP.map((k) => [k, d[k]])) }); for (const at of places) try { at()[SAVE] = t; } catch {}
}
const fits = (o) => { try { return !o.side.some(outdated) && o.names.every((n) => decks[n]) && o.side.every((p) => p.life > 0 && p.field.length === RULES.zones && p.back.length === RULES.zones) && o.side.every((p) => [...p.deck, ...p.hand, ...p.field, ...p.grave, ...(p.extra ?? [])].every((c) => !c?.slug || cards.some((q) => q.slug === c.slug))); } catch { return false; } };
const gone_home = () => { try { return !!localStorage[LEFT_]; } catch { return false; } }; // the duel was left on purpose: the start page offers it
let saved = null; const stored = () => places.map(peek).find(fits) ?? null; // saved: the duel the start page offers to go on with
function restore() {
  const o = stored(); if (!o) return false;
  try {
    game++; names = o.names; arena = o.arena; ME = 0; pal = busy = false; pick = prize = null; gone = ''; seen = new Set(); used(); d = new Duel(cards, [], [], Date.now(), names); for (const k of KEEP) d[k] = o[k] ?? d[k]; renew(d); d.seed = o.seed; minds(); log.rows = o.log;
    open('late'); return true;
  } catch { return false; }
}

const res = await fetch(BASE + 'index.json'); if (!res.ok) throw new Error('No list of monsters');
cards = (await res.json()).filter((c) => c.web).map(knit); world.known(cards);
for (const n of Object.keys(DECK)) { const l = cards.filter((c) => c.deck === n).sort((a, b) => a.level - b.level); if (l.length > 4 && STYLES[n]) { decks[n] = l.filter((c) => !c.extra && c.role !== 'token' && c.role !== 'form'); fused[n] = l.filter((c) => c.extra); } }
const home = () => document.body.classList.contains('choosing'); window.load?.watch(() => (home() ? 0.5 + 0.5 * seen1 : world.progress));
if (!(await resume())) { asked = invitation(); if (asked) choose(); else if (gone_home() || !restore()) choose(); }
// For automated checks only: whoever plays a friend should not find the other's hand in one line of the console.
if (navigator.webdriver || /[?&]test\b/.test(location.search)) window.game = { get later() { return later; }, log, settle, get d() { return d; }, get busy() { return busy; }, get world() { return world; }, get me() { return ME; }, begin, show, turnSign, styleSign, over, set pace(x) { pace = x; }, set fast(x) { fast = x; if (x) world.stop(); }, take, draw, act, role };
begun = true; online().catch(() => {}); // here already when somebody taps: a phone opens its sharing sheet only within the touch
export const ready = Promise.race([world.ready, firstShot]), missing = () => !home() && world.missing; // when the first whole picture is there: the painting of a deck, or the table of a duel that goes on

// The table: shows the duel on the 3D battleground, takes the player's moves, plays the rival's or passes a friend's on.
// ME is this player's side in the rules (a guest in a shared duel is side 1); on the screen and in the scene side 0 is always yours.
import { pt } from './points.js';
import { stock } from './read.js';
import { Duel, CALL, knit, isAce, outdated, buildDeck, think, reply, gifts, renew, spellOf, STYLES, SPELLS, RULES, NEEDS, LOOPS } from './rules.js';
import { DECK, BASE, GROUNDS, el, short, emblem, emblemOf, artOf, drawn, overOf, fileOf, titleOf, monsterCard, paintingOf, portrait, spellCard, cardBack, tilting } from '../viewer/look.js';
import { CALLING } from '../viewer/print.js';
import { EFFECTS, effectText } from './effects.js';
import { createWorld, role } from './world.js';
import { createLog } from './log.js';
import { why, brief } from './why.js';
import { sound } from './sound.js';
import { qrImage } from './qr.js';
import { createLobby } from './lobby.js';
import { rule as ruleOf } from './decks.js';
import { bill, stand, touch, hindrance, nameOf } from './drawer.js';
import { row as rowOf } from './stage.js';

const $ = (id) => document.getElementById(id);
const pause = (ms) => new Promise((ok) => setTimeout(ok, (ms * pace) / set.speed));
const ROYALE = /[?&](match\b|royale\b(?!=home))/.test(location.search), CROWD = ROYALE && /[?&]room\b/.test(location.search); /* with friends: room.js */ let royale = null; // see "the match of eight"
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
if (navigator.userActivation?.hasBeenActive) sound.wake(); // somebody has touched the loading screen already
addEventListener('click', (e) => { const b = e.target.closest?.('button'); if (b && !b.disabled) sound.play(b.closest('#hand') || (b.dataset.z && b.closest('#f0')) ? 'pick' : 'tap', { gain: b.dataset.z ? 0.6 : 1 }); }, true);
function rows() {
  $('rows').replaceChildren(...Object.entries(ROWS).filter(([k]) => !(ROYALE && k === 'foe') /* there the day says how much a rival knows */).map(([k, [name, i, l]]) => {
    const r = el('div', 'row'), box = el('div', 'seg'), t = el('span', 'ic'); t.style.setProperty('--m', `var(--i-${i})`); box.setAttribute('role', 'group'); box.setAttribute('aria-label', name);
    box.append(...l.map(([v, face, say]) => { const b = el('button', '', face.startsWith('--') ? undefined : face); if (face.startsWith('--')) { const q = el('span', 'ic'); q.style.setProperty('--m', `var(${face})`); b.append(q); } if (say) { b.title = say; b.setAttribute('aria-label', say); } b.setAttribute('aria-pressed', set[k] === v); b.onclick = () => { set[k] = v; try { localStorage[`mythos-${k}`] = v; } catch {} applied(); rows(); }; return b; }));
    r.append(t, el('b', '', name), box); return r;
  }));
  $('full').hidden = !document.documentElement.requestFullscreen; $('full').setAttribute('aria-pressed', !!document.fullscreenElement);
}
$('full').onclick = async () => { try { await (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()); } catch {} rows(); };
// What went wrong inside, kept for the copied log.
const faults = []; for (const k of ['error', 'unhandledrejection']) addEventListener(k, (e) => { const x = e.reason ?? e.error ?? e.message; faults.push(String(x?.stack ?? x).slice(0, 400)); faults.splice(0, faults.length - 10); });
const opened = (id) => { $(id).hidden = false; $(id).querySelector('.shut').focus({ preventScroll: true }); };
for (const b of document.querySelectorAll('.gear')) b.onclick = () => { rows(); const home = document.body.classList.contains('choosing'); if (home) guard(); $('quit').hidden = $('book').hidden = home; $('setsay').textContent = home ? 'Settings' : 'Menu'; opened('setup'); };
for (const id of ['setup', 'help']) $(id).onclick = (e) => { if (e.target === $(id) || e.target.closest('.shut')) $(id).hidden = true; };
$('how').onclick = () => { $('setup').hidden = true; if (lobby.lessons?.open) return lobby.lessons.open(); tiles(); opened('help'); };
// The camera comes down for what matters: bosses, a monster's first blow, and blows that end a monster or the duel.
function worth(e, rest) {
  if (set.cam !== 'smart') return set.cam === 'film';
  const key = `${e.slug}${e.p}`, first = !seen.has(key); seen.add(key);
  return first || d.cards[e.slug].level >= 7 || (e.foe && d.cards[e.foe].level >= 7) || rest.some((x) => x.e === 'win' || (x.e === 'destroy' && x.why === 'battle')); // nobody falls far away
}

// ------------------------------------------------------------ drawing
const spell = (kind, p) => (kind === 'field' && d?.side[p]?.home ? { ...spellOf(kind, names[p]), text: 'You are at home here: this adds nothing more.' } : spellOf(kind, names[p])), spellName = (kind, p) => (kind === 'field' ? DECK[names[p]][2] : spell(kind, p).name);
const spellFace = (kind, p) => spellCard(spell(kind, p), spellName(kind, p), names[p]);
// Decks with few monsters whose great ones, forms or recipes, wait beside the deck: they show themselves with the greatest of these.
const made = (n) => fused[n]?.filter((c) => c.role === 'form') ?? [], boss_ = (n) => fused[n]?.find(isAce) ?? made(n).at(-1) ?? (decks[n]?.at(-1).level < 5 ? fused[n]?.at(-1) : null) ?? decks[n]?.at(-1);
// What a deck gathers is shown by the thing its power has put on the table, never by the interface: the hour by the clock (while a gear is picked, where the hand would stand with it), who is there for the tank by the lamps of the landing ground (props.js). Here in words, for whoever listens. What is still to be shown does not count yet.
const crew = (p) => (d.stood(p) ? 0 : [0, 1, 2, 3, 4].filter((z) => stands(p, z)).length); // who stands there and could climb in
const TALLY = { Clockwork: (n) => `${n} o’clock, he comes at twelve`, Trooper: (n) => `${n} of 3 on board` }, counted = [0, 0];
const hour = (p) => { const deck = names[p], say = TALLY[deck], crew_ = deck === 'Trooper'; if (!say) return ''; const of = crew_ ? 3 : STYLES[deck].n; if (crew_) counted[p] = Math.min(3, crew(p)); else if (!ahead.some((x) => x.e === 'count' && x.p === p)) counted[p] = d.side[p].count; const n = (p === ME && !crew_ && mine() && pick && !pick.mode && d.winds(pick.card ? { id: pick.card.id } : { z: pick.z })) || counted[p]; if (!fast) world.count(s(p), n, of, n >= (crew_ ? 3 : 7)); return say(counted[p]); };
const now_ = (p) => { const n = hour(p); return n ? ` ${n}.` : ''; };
const face = (c, p) => (c.type === 'spell' ? spellFace(c.kind, p) : monsterCard(d.cards[c.slug]));
const mine = () => d.player === ME && !busy && d.winner === null;

// ---- the quiet table: what is not needed now is almost gone, and comes back by itself when it changes, at the start of a turn and at a touch of the edge
const body_ = document.body.classList, hush = {}; let press = false, hover = false;
const bide = (k, ms, f) => { clearTimeout(hush[k]); const go = () => (body_.contains('fight') ? (hush[k] = setTimeout(go, 300)) : f()); hush[k] = setTimeout(go, ms); }; // not while a fight hides it
const wake = (ms = 3500) => { body_.add('near'); bide('near', ms, () => body_.remove('near')); }; // the edges: menu, log, the piles in numbers
// The hand: closed it is a small fan; under a finger, for a card that is read and when one of its cards is asked for it opens.
const asks_ = () => ['pay', 'away'].includes(pick?.mode) || !!chance?.pay, shown_ = () => (pick?.card && !pick.mode && !drag?.on ? pick.id : !pick && look?.card ? look.card.id : null);
function unfold() {
  if (till) return $('hand').classList.remove('open', 'some'); const h = $('hand'), id = shown_(), some = id !== null && held.has(id); for (const [k, b] of held) b.classList.toggle('seen', k === id); h.classList.toggle('some', some);
  const open = !drag?.on && (some || press || hover || asks_() || !!h.querySelector(':focus-visible')); if (!open) h.style.removeProperty('--dx'); else if (asks_() && !upright_.matches) aside(); h.classList.toggle('open', open); body_.toggle('crowd', open && innerWidth < 1000); }
// When a card is asked for, all of them are seen: a full hand moves to the right, clear of your life.
function aside() { const l = [...$('hand').children], w = l.reduce((n, b) => n + b.offsetWidth + (parseFloat(getComputedStyle(b).marginLeft) || 0), 0), q = $('low'), over = q.offsetLeft + q.offsetWidth + 10 - (innerWidth - w) / 2; if (over > 0) $('hand').style.setProperty('--dx', `${Math.round(Math.min(over, (innerWidth - w) / 2 - 8))}px`); }
// It opens round the finger: the card that was touched stays under it.
function widen(x) { const h = $('hand'); if (h.classList.contains('open')) return; const r = h.getBoundingClientRect(), k = +getComputedStyle(h).getPropertyValue('--k') || 0.5, c = r.left + r.width / 2, half = [...h.children].reduce((n, b) => n + b.offsetWidth + (parseFloat(getComputedStyle(b).marginLeft) || 0), 0) / 2, room = Math.max(0, innerWidth / 2 - half - 8); h.style.setProperty('--dx', `${Math.max(-room, Math.min(room, (x - c) * (1 - 1 / k))).toFixed(0)}px`); }
const plate_ = (p) => $(p === ME ? 'low' : 'top');
function life(p, now = d.side[p].life) { $('life' + s(p)).textContent = pt(now); plate_(p).classList.toggle('low', now <= 2000); world.toll(s(p), now, full_(p)); }
const full_ = (p) => royale?.duel?.life[p] ?? RULES.life; // with how much life a side began
// What would be left of it, behind an arrow: only while a blow is weighed. A single number is always the truth.
function will(p, left) {
  const e = plate_(p), on = left !== undefined && left !== d.side[p].life; e.classList.toggle('will', on); if (!on) return; const box = e.querySelector('.then>span'), n = Math.max(0, left), b = el('b', n ? '' : 'gone'); if (!n) b.append(el('i')); b.append(pt(n)); box.replaceChildren(b);
}
const NEW = document.documentElement.dataset.look ? await import('./look3.js') : null; // null: the look before this one (?look=0)
const dye = (e, deck) => { if (NEW) NEW.wear(e, deck); e.style.setProperty('--f', DECK[deck][0]); e.style.setProperty('--ft', DECK[deck][1]); }; // a deck's colour, and the letters on it
// The face of the deck's boss, how many cards are left in the deck (the number stands on it) and in the rival's hand.
function sign(p) {
  const q = d.side[p], f = $('face' + s(p)), boss = boss_(names[p]), deck = names[p];
  if (f.dataset.deck !== deck) { f.dataset.deck = deck; dye(f.parentNode, deck); f.replaceChildren(); if (boss?.card) f.append(portrait(boss, 2.2)); }
  const h = document.querySelector(`.heap[data-p="${s(p)}"]`), n = q.deck.length; h.firstChild.textContent = n || ''; h.classList.toggle('few', n > 0 && n < 5); h.setAttribute('role', 'img'); h.setAttribute('aria-label', `${n} cards left in ${p === ME ? 'your' : 'the rival’s'} deck`);
  if (p !== ME) { let f = $('fan1'); if (!f) { f = el('i'); f.id = 'fan1'; $('top').append(f); } f.style.setProperty('--n', q.hand.length); f.dataset.n = q.hand.length; f.setAttribute('role', 'img'); f.setAttribute('aria-label', `${q.hand.length} cards in the rival’s hand`); }
}
// The rules are done with a move before its first picture. ahead: its events that are still to be shown; until then a zone looks as it was.
let ahead = [], was = [[], []];
function stands(p, z) {
  const e = ahead.find((x) => x.p === p && x.z === z && ['destroy', 'rise', 'summon', 'soar', 'alight'].includes(x.e));
  return was[p][z] = !e ? d.side[p].field[z] : e.e === 'destroy' || e.e === 'soar' || e.form ? was[p][z] ?? null : null;
}
// What has gathered under one body: the parts of a machine, the tiers of a cake, the sharks in a belly, cubes. It is seen at the monster itself (tokens.js, and the parts that hang on a machine); here in words, for whoever listens.
const sums_ = (p) => STYLES[names[p]].call === 'sum'; // only there a level means something, and it lies as dots on the edge of the zone
const HEAP = { Tech: ['', 'machines'], Candy: ['Candy', 'tiers'], Fish: ['Fish', 'swallowed'], Pixel: ['Pixel', 'cubes'], Arcade: ['Pixel', 'cubes'], Puppet: ['Puppet', 'strings'], Trooper: ['Trooper', 'shots'], Undead: ['Undead', 'pupils'], Bird: ['Bird', 'birds'] }; // the token of a deck, and its word
const grownTo = (p, m) => { const n = m.parts?.length ?? 0, h = HEAP[names[p]]; return m.column ? 'a column' : m.leaf && !m.hidden ? 'in bloom' : m.hidden || !n || !h ? '' : `${n + (names[p] === 'Tech' && !isAce(d.cards[m.slug]) ? 1 : 0)} ${h[1]}`; };
const gain = (p, m) => (sums_(p) && (p === ME || !m.hidden) && !isAce(d.cards[m.slug]) ? ['Level', d.cards[m.slug].level] : names[p] === 'Garden' ? ['Garden', m.leaf ? 1 : 0] : m.hidden ? undefined : HEAP[names[p]]?.[0] ? [HEAP[names[p]][0], isAce(d.cards[m.slug]) ? m.parts?.length ?? 0 : 0] : undefined);
// Whoever the insects have wrapped stands in its zone and blocks it.
const wrapped = (p, z) => { const slug = d.side[p].tomb?.[z]; return slug && !ahead.some((x) => x.p === p && x.z === z && ['wrap', 'destroy'].includes(x.e)) ? { id: `tomb ${p} ${z} ${slug}`, slug, pos: 'def', hidden: false, mummy: true } : null; };
// Who is aimed at, as far as it has been shown: until its shot has been seen.
const aimed_ = (p) => [...[...(d.side[p].aims ?? []), ...(d.side[p].mark === undefined ? [] : d.side[p].field.filter((m) => d.has(m, 'mark')).map((m) => ({ id: d.side[p].mark, by: m.id })))].filter((a) => !ahead.some((x) => x.e === 'aim' && x.id === a.id)), ...ahead.filter((x) => x.e === 'shot' && x.p === p).map((x) => ({ id: x.id, by: x.by }))];
// Who is up in the air, and over which zone: only a shadow is seen of him.
const flying = (p) => [...(d.side[p].sky ?? []).flatMap((x) => (x.from ? x.m.parts.map((c, i) => ({ id: c.id, z: x.from[i] })) : [{ id: x.m.id, z: x.z }])).filter((x) => !ahead.some((e) => e.e === 'soar' && e.id === x.id)), ...ahead.filter((e) => e.e === 'alight' && e.p === p).map((e) => ({ id: e.id, z: e.z }))];
const fallen = (p) => { const g = d.side[p].grave, n = ahead.reduce((q, x) => q + ((x.to ?? x.p) !== p ? 0 : x.e === 'snare' || (x.e === 'drop' && !x.kept) || (x.e === 'destroy' && x.why !== 'return' && !x.kept) || x.card === true ? (x.under && x.why !== 'battle' ? 2 : 1) : x.e === 'gale' ? x.n : 0), 0); return n ? g.slice(0, -n) : g; }; // whoever still has to fall does not lie in the graveyard yet
// So many runes of the winter are lit: one for each 1000 life that is seen to be lost, four at most.
const runes_ = (p) => { const x = ahead.find((e) => e.e === 'life' && e.p === p), now = x ? x.now - x.by : d.side[p].life; return Math.max(0, Math.min(4, Math.floor((full_(p) - now) / 1000))); };
const seenSide = (p, waiting) => ({ ...d.side[p], waiting, sky: flying(p), aims: aimed_(p), knots: d.side[p].field.flatMap((_, z) => { const m = stands(p, z), x = stands(1 - p, 4 - z); return m && x && !x.hidden && d.has(m, 'face') ? [z] : []; }), runes: names[p] === 'Norse' ? runes_(p) : undefined, ...(NEW && !waiting && !lone_(p) ? { extra: [...d.side[p].extra].sort((a, b) => d.info(b).atk - d.info(a).atk) } : {}), lone: !!STYLES[names[p]].ace, ready: p === ME && (lone_() ? hail_() && idea_().rim : NEW && waiting ? idea_().rim : !!waiting), ground: ahead.some((x) => x.e === 'land' && x.kind === 'field' && x.p === p) ? null : ahead.some((x) => x.ground && x.p === p) ? { type: 'spell', kind: 'field' } : d.side[p].ground, grave: fallen(p), field: d.side[p].field.map((_, z) => { const m = stands(p, z); return m ? { ...m, borne: d.has(m, 'columns'), drive: names[p] !== 'Racer' || m.hidden ? 0 : isAce(d.cards[m.slug]) ? 3 : 1, gain: gain(p, m) } : wrapped(p, z); }), back: d.side[p].back.map((c, z) => (c && p === ME && chance?.may.includes(z) ? { ...c, up: true, edge: chance.i === z ? 1 : 0.4 } : c) ?? (ahead.some((x) => x.p === p && (x.e === 'snare' ? x.z : x.e === 'spell' ? x.from : -1) === z) ? { type: 'spell' } : null)) });
function draw() {
  for (const p of [0, 1]) if (!sums[p]?.runs && !ahead.some((x) => x.e === 'life' && x.p === p)) life(p); // while it is counted the plate has its own number
  $('who1').textContent = titleOf(names[1 - ME]); $('who0').textContent = titleOf(names[ME]); $('top').setAttribute('aria-label', them()); $('low').setAttribute('aria-label', 'You');
  sign(0); sign(1);
  row(0); row(1); hand(); fan();
  // A glowing pile should show a result that is ready. Never reorder the actual cards or consult the rival's hand.
  const waiting = mine() && !lone_() && tool() ? d.makes().sort((a, b) => d.info(b).atk - d.info(a).atk)[0] : null;
  for (const b of document.querySelectorAll('.yard')) { const p = +b.dataset.p ? 1 - ME : ME, n = fallen(p).length; b.classList.toggle('full', n > 0); b.firstChild.textContent = n || ''; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} graveyard, ${n} cards`); }
  for (const b of document.querySelectorAll('.beside')) { const p = +b.dataset.p ? 1 - ME : ME, c = b.dataset.k === 'extra' ? d.side[p].extra[0] : d.side[p].ground; b.hidden = !c; if (!c) continue; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} ${c.slug ? p === ME && waiting ? short(d.info(waiting)) + ', ready to call' : `${d.side[p].extra.length} great ones that wait to be called` : `ground, ${spellName(c.kind, p)}`}`); b.classList.toggle('aim', p !== ME && b.dataset.k === 'ground' && goals().back.includes(5)); }
  if (!fast) hour(0), hour(1), world.sync({ side: [seenSide(ME, waiting), seenSide(1 - ME)], colors: [DECK[names[ME]][0], DECK[names[1 - ME]][0]], crests: [emblemOf(names[ME]), emblemOf(names[1 - ME])], decks: [names[ME], names[1 - ME]], cards: d.cards, face: (kind, p) => { const q = p ? 1 - ME : ME; return { ...spell(kind, q), kind, name: spellName(kind, q), deck: names[q] }; } });
  if (!opens && !ahead.some((x) => x.e === 'turn')) turn_(d.player); button_();
  if (!fast) world.sink(!!chance || !!till); tell(); settle(); repile(); refetch(); beckon();
}
// Whose turn it is, as far as it has been shown, is said in three quiet ways at once and nowhere else: the light goes over to his half of the table, the button changes its form, and the white ring goes to his face (with .yours; there your hand sinks as well).
let plays = null, opens = false; // opens: the two decks still face each other. The first turn begins with the same light as every other one, so that everybody sees who starts
function turn_(p) { if (plays === p) return; plays = p; body_.toggle('yours', p === ME); if (!fast) world.turn(s(p)); button_(); }
function ended(p) { body_.toggle('ended', p !== undefined); for (const q of [0, 1]) { plate_(q).classList.toggle('out', p === 1 - q); plate_(q).classList.toggle('wins', p === q); } } // nobody: a new duel
// Is there anything left to do this turn? If not, the button for the end of it turns white.
const moves = () => !!hail_() || d.me.hand.some(playable) || d.me.field.some((m, z) => m && d.winds({ z }) !== null) || d.me.field.some((m, z) => m?.pos === 'def' && d.canBattle() && d.canTurn(z) && (d.direct(z) || (m.hidden ? 0 : d.atk(ME, m)) > Math.min(...d.foe.field.map((f) => (!f ? 1e9 : f.hidden ? 1e9 : f.pos === 'atk' ? d.atk(1 - ME, f) : d.def(1 - ME, f)))))) || d.me.field.some((m, z) => d.canStart(z)) || d.me.field.some((m, z) => m && d.canAttack(z) && (d.direct(z) || d.foe.field.some((f) => f)));
const row = (p) => { $('f' + s(p)).replaceChildren(...[0, 1, 2, 3, 4].map((z) => zone(p, z))); $('b' + s(p)).replaceChildren(...backs(p)); if (p !== ME) target(); };
// Buttons and numbers lie exactly over the zones of the 3D table, wherever the camera is.
function settle() {
  if (!d || document.body.classList.contains('choosing')) return;
  for (const p of [0, 1]) for (const b of $('b' + p).children) if (b.dataset.back) { const [x, y, w, h] = world.rect(p, +b.dataset.back, true); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; }
  const fight = world.mode !== 'board'; world.open(!fight && !!$('f0').querySelector('.land')); for (const p of [0, 1]) [...$('f' + p).children].forEach((b, z) => world.mark(p, z, circle(b)));
  document.body.classList.toggle('fight', fight); document.body.classList.toggle('between', world.waiting);
  for (const b of document.querySelectorAll('.yard,.beside,.heap')) { const [x, y, w, h] = world.rect(+b.dataset.p, b.dataset.k ?? 'grave'); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; }
  if (fight) return; const dark = world.veil; $('mat').style.opacity = dark > 0.02 ? (1 - dark).toFixed(2) : '';
  for (const p of [0, 1]) [...$('f' + p).children].forEach((b, z) => { b.classList.toggle('faint', world.faint(p, z)); const [x, y, w, h] = world.rect(p, z); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; b.box = [x, y, w, h]; if (p && b.dataset.z) { const [high, more] = b.high ??= [b.firstChild.offsetHeight, b.querySelector('.fate')?.offsetHeight ?? 0]; b.style.setProperty('--at', `${Math.round(Math.max(3 + more, Math.min(y, world.head(1, z)?.[1] ?? y) - high - 3) - y)}px`); } }); // the rival's number stands over the head of whoever it belongs to
  thin(); place();
}
let safe_ = null; const notch = () => (safe_ ??= [parseFloat(getComputedStyle($('menu')).left) - 10 || 0, parseFloat(getComputedStyle($('side')).right) - 12 || 0]); // what the notch takes on either side
world.onframe = settle; world.under = () => !!document.querySelector('#pile:not([hidden]),#room:not([hidden]),#setup:not([hidden]),#help:not([hidden]),#sure:not([hidden])'); // a page lies over the table
// The circle on the ground under a zone says what a finger can do there.
// Whole white rings: under whoever was touched, under the rival's monster that is the reason why yours cannot attack, and under those who could still strike when the turn is about to end.
function rings() {
  const z = !chance && !pick?.mode ? pick?.z : undefined, by = z !== undefined && mine() && d.me.field[z] ? why(d, z).by : undefined;
  for (const p of [0, 1]) for (const b of $('f' + s(p)).children) if (b.dataset.z) { const q = +b.dataset.z; b.classList.toggle('meant', (look?.p === p && look.z === q) || (p === ME ? !!asking?.includes(q) : by === q)); }
}
const circle = (b) => { const c = b.classList; if (till) return c.contains('paid') ? `paid${DECK[names[ME]][0]}` : c.contains('may') ? 'aim' : c.contains('swap') ? 'other' : ''; const on = b.getAttribute('aria-pressed') === 'true'; return c.contains('pays') ? b.dataset.pay : c.contains('over') ? 'over' : c.contains('gives') ? 'give' : c.contains('use') || c.contains('meant') || on ? 'on' : b.dataset.land ? (drag?.on || +b.dataset.land === d.free(ME) ? 'place' : '') : !c.contains('aim') ? '' : pick?.mode !== 'strike' || pick.to === undefined ? 'aim' : pick.to === +b.dataset.z ? 'over' : 'other'; };
const held_ = (p, z, m) => d.side[p].hushed || (m.pos === 'atk' && d.faced(p, z)); // it cannot attack this turn
// The one number that counts just now: attack, or defence behind a shield. Yours tell in your own turn whether they can still strike (a sword) or are done (grey).
function number(p, z, m, known, yet) {
  const def = m.pos === 'def', c = d.cards[m.slug], v = def ? d.def(p, m) : Math.max(0, (d.player === p && !m.hidden ? d.strike(p, m) : d.atk(p, m)) - yet) /* on its own turn: what it strikes with */, was = def ? c.defense : c.atk, turn = p === ME && d.player === ME && d.winner === null && !d.ask, can = turn && d.canAttack(z);
  return el('span', !known ? 'nums' : `nums${def ? ' def' : can ? ' sword' : p !== ME && held_(p, z, m) ? ' bound' : ''}${v > was ? ' up' : v < was ? ' down' : ''}${turn && !def && !can && !d.canStart(z) ? ' rest' : ''}`, known ? pt(v) : '?');
}
function zone(p, z) {
  const m = stands(p, z);
  if (!m) return p === ME ? landing(z) : el('div');
  const b = el('button'), c = d.cards[m.slug], known = p === ME || !m.hidden, yet = m.hidden ? 0 : ahead.reduce((n, x) => n + (x.e === 'boost' && x.p === p && (x.z === undefined || x.z === z) ? x.by : 0), 0), grown = known && grownTo(p, m); // what is still to be shown does not count yet
  b.dataset.z = z;
  b.append(number(p, z, m, known, yet)); if (p === ME && pick?.give?.includes(z) && mine()) b.firstChild.classList.add('give');
  b.setAttribute('aria-label', `${p === ME ? 'Your' : 'Rival'} ${known ? `${c.name}, ATK ${pt(d.atk(p, m))}, DEF ${pt(d.def(p, m))}` : 'face-down monster'}, ${m.pos === 'atk' ? 'attack' : 'defence'} position${known && sums_(p) ? `, level ${c.level}` : ''}${grown ? `, ${grown}` : ''}`);
  if (chance && touched(p, z)) b.classList.add('aim'); // who strikes, and whom
  if (held_(p, z, m) && known) { b.setAttribute('aria-label', `${b.getAttribute('aria-label')}, cannot attack this turn`); }
  if (mine()) {
    if (p === ME) {
      if (pick?.give) { const g = pick.give.includes(z); b.setAttribute('aria-pressed', g); if (g) b.classList.add('gives'); if (drag?.card || !d.pays(pick.card, pick.give)) b.classList.add('aim'); } // still others can be chosen
      else if (pick?.mode === 'call') b.setAttribute('aria-pressed', false);
      else if (pick?.mode) { b.setAttribute('aria-pressed', !pick.card && pick.z === z); if (pick.mode === 'give' ? d.gives(pick.z).includes(z) : goals().own.includes(z)) b.classList.add('aim'); }
      else { b.setAttribute('aria-pressed', pick?.z === z); if (d.canAttack(z) || d.canStart(z)) b.classList.add('can'); }
      if (drag?.on && pick?.card && !pick.mode && d.canDock(pick.card) && d.docks().includes(z)) b.classList.add('aim');
    } else {
      if (pick?.mode && goals().foe.includes(z)) b.classList.add('aim');
      if (pick?.z !== undefined && d.canAttack(pick.z) && (pick.mode === 'strike' || (!pick.mode && lone(pick.z) === z))) { const f = fate(d.forecast(pick.z, z), z); if (f) b.firstChild.append(f); }
    }
  }
  b.onclick = (e) => { // one of yours that stands before him takes the tap, unless he is aimed at: then it goes through whoever stands before him
    if (p === ME && e?.isTrusted && pick?.mode && goals().foe.length) { const t = near(e.clientX, e.clientY); if (t && t !== b && (thin_.includes(z) || off_(1, t, e.clientX, e.clientY) === 0)) return t.onclick(); }
    const front = p !== ME && e?.isTrusted && !b.classList.contains('aim') && !e.target.closest('.nums') && bodyAt(e.clientX, e.clientY); if (front && front !== b && front.closest('#f0') && e.clientY > (world.head(0, +front.dataset.z)?.[1] ?? 0) + 14) return tapMine(+front.dataset.z); return p === ME ? tapMine(z) : tapRival(z); };
  return b;
}
// What the chosen card or power may be aimed at: zones of your own monsters, of the rival's, of the cards behind them (5: the ground).
const NONE = { own: [], foe: [], back: [] };
function goals() {
  if (pick?.mode === 'strike' && mine()) return { ...NONE, foe: prey() }; if (pick?.mode === 'dock' && mine()) return { ...NONE, own: d.docks() }; if (pick?.mode !== 'aim' || !mine()) return NONE; const x = pick.card ?? d.me.field[pick.z], a = pick.card && d.aims(x); if (a) return { ...NONE, own: a };
  const l = d.marks(x) ?? []; return d.rear(x) ? { ...NONE, back: l } : { ...NONE, foe: l.filter((z) => z < 5), own: l.filter((z) => z > 4).map((z) => z - 5) };
}
// What is going on while you are asked: who strikes, arrives or is meant by a spell.
function touched(p, z) {
  const c = d.chain, q = p === d.player; if (!c || c.when === 'set') return false; if (c.when !== 'spell') return q ? c.z === z : c.when === 'attack' && c.t === z;
  return !d.rear(c.card) && ((q && c.z === z) || c.at === (q ? z + 5 : z));
}
// A free zone takes the chosen monster. A tap on any of them brings it there; a ring lies only on the one it would take by itself, and on all of them while a card is dragged (circle).
function landing(z) {
  const c = pick?.card;
  if (!mine() || pick?.mode || c?.type !== 'monster' || !d.canSummon(c) || d.cost(c) || !d.openly(c) || !d.vacant(ME, z)) return el('div');
  const b = el('button', 'land'); b.dataset.land = z; b.setAttribute('aria-label', `Summon to zone ${z + 1}`); b.onclick = () => summon(c, false, z);
  return b;
}
// ---- a blow is weighed before it is struck (Duel.forecast). lone: the only one it could hit; dear_: it would cost you life or your monster.
const lone = (z) => { const l = prey(); return l.length === 1 && !d.direct(z) ? l[0] : undefined; }, dear_ = (f) => !!f && f !== 'unknown' && (f.me < 0 || f.mine.length > 0);
// What it would bring stands over the number of whoever it hits: a skull if he falls, and who loses how much. Nothing certain, or nothing at all: nothing is said.
function fate(f, t) {
  const e = el('span', 'fate'); if (!f || f === 'unknown') return null; if (f.theirs.includes(t)) e.append(el('i')); if (f.foe < 0) e.append(el('span', '', `−${pt(-f.foe)}`)); if (f.me < 0) e.append(el('span', '', `you −${pt(-f.me)}`)); return e.childNodes.length ? e : null;
}
// And the plates say what would be left, as long as one target is meant: the finger, the mouse or a drag is on it, it is the only one, nobody is in the way, or the rival strikes and waits for your answer.
let finger_ = null;
function weigh() {
  if (!d) return; let f = null, q = d.player; const z = pick?.z;
  if (chance?.when === 'attack') f = d.forecast(chance.z, chance.t, true);
  else if (mine() && z !== undefined && (!pick.mode || pick.mode === 'strike') && d.canAttack(z)) { const b = drag?.on ? drag.hit : finger_?.isConnected ? finger_ : null, t = b ? (b.id ? null : +b.dataset.z) : pick.to !== undefined ? pick.to : d.direct(z) && (!pick.mode || !prey().length) ? null : pick.mode ? undefined : lone(z); if (t !== undefined) f = d.forecast(z, t); }
  if (f === 'unknown') f = null; will(q, f ? d.side[q].life + f.me : undefined); will(1 - q, f ? d.side[1 - q].life + f.foe : undefined);
  for (const p of [0, 1]) for (const b of $('f' + s(p)).children) if (b.dataset.z) b.firstChild.classList.toggle('falls', !!f && (p === q ? f.mine : chance ? f.theirs : []).includes(+b.dataset.z)); // over the target it stands already
}
function over_(b) { if (b === finger_) return; finger_?.classList.remove('over'); finger_ = b; b?.classList.add('over'); weigh(); }
// The button: with nobody in the way, or only one and no harm in it, it strikes; otherwise a ring lies under everybody who can be hit, and a touch chooses.
function strike_(z) { const t = d.direct(z) && !prey().length ? null : lone(z); if (t !== undefined && !dear_(d.forecast(z, t))) return attack(z, t); look = null; pick = { z, mode: 'strike', to: t }; draw(); }
// A touch on a target. If it costs you something, the first one shows it and the second one strikes.
function hit_(t) { const { z } = pick; if (pick.to !== t && dear_(d.forecast(z, t))) { pick = { z, mode: 'strike', to: t }; return draw(); } attack(z, t); }
// Yours who stand before somebody you aim at grow thin, and let him be seen and touched.
let thin_ = [];
function thin() {
  const l = pick?.mode && mine() ? goals().foe : [], box = (p, b) => { const [x, y, w, h] = b.box, top = Math.min(y, world.head(p, +b.dataset.z)?.[1] ?? y); return [x, top, x + w, y + h]; }, his = l.map((z) => $('f1').children[z]).filter((b) => b.box).map((b) => box(1, b));
  thin_ = !his.length ? [] : [...$('f0').children].filter((b) => b.dataset.z && b.box && +b.dataset.z !== pick.z).filter((b) => { const m = box(0, b); return his.some((q) => Math.max(0, Math.min(q[2], m[2]) - Math.max(q[0], m[0])) * Math.max(0, Math.min(q[3], m[3]) - Math.max(q[1], m[1])) > 0.12 * (q[2] - q[0]) * (q[3] - q[1])); }).map((b) => +b.dataset.z);
  world.thin(thin_); for (const b of $('f0').children) b.classList.toggle('thin', !!b.dataset.z && thin_.includes(+b.dataset.z));
}
// With nobody in the way, the rival's own plate is the target.
const open_ = () => mine() && pick?.z !== undefined && (!pick.mode || pick.mode === 'strike') && d.canAttack(pick.z) && d.direct(pick.z), tall = matchMedia('(orientation:portrait)');
const below = () => tall.matches && goals().back.includes(5); // upright there is no room for the ground's card: the plate stands for it
const target = () => $('top').classList.toggle('aim', open_() || below());
$('top').onclick = (e) => { if (!d) return; if (open_()) hit_(null); else if (below()) aimed(5); else see({ p: 1 - ME, deck: true }); };
// The cards in the hand keep their elements, so that a finger that holds one never loses it.
const held = new Map();
function hand() {
  const l = [...d.side[ME].hand.filter((c) => !ahead.some((x) => (x.e === 'draw' && x.card?.id === c.id) || (x.tide && x.id === c.id)))], h = $('hand'); for (const id of held.keys()) if (!l.some((c) => c.id === id)) held.delete(id);
  const now = l.map(handCard); h.style.setProperty('--n', Math.max(l.length, 4)); now.forEach((b, i) => b.style.setProperty('--t', i - (l.length - 1) / 2));
  if (now.length !== h.children.length || now.some((b, i) => b !== h.children[i])) h.replaceChildren(...now);
  h.style.setProperty('--of', l.length); unfold(); if (NEW && !fast) NEW.deal(now, l, d.seed, opens);
}
// ---- calling the great ones with the deck's own card (Cook, Tie, Bond, Quick Change: STYLES.X.call, Duel.recipe). One look for every way of calling: real cards side by side, under each small pictures of what it takes; what is not there is dim.
// From a spell, show the ready results (all if none are ready). From the pile, show everybody.
// The card is for reading. Only the named button with its price can spend a move.
// Both views keep to (the card being read), source (the hero to change) and given (the swapped offerings).
const DRAWER = { 1: 'propose', pick: 'pick' }[/[?&]drawer=(0|1|pick)\b/.exec(location.search)?.[1] ?? (NEW ? 1 : 0)] ?? ''; // the new way to choose and to pay, see desk(). propose: the cheapest are proposed, and a touch changes them; pick: nobody pays before he is touched
const tool = () => (pick?.card?.kind === 'make' ? pick.card : d.side[ME].hand.find((c) => d.brings(c.kind))), calling = () => (pick?.mode === 'call' ? pick : look?.calls ? look : null);
const choosingCall = (p) => p === ME && mine() && !chance && !d.ask;
const round_ = (c, cls = '') => { const i = el('i', cls); i.append(portrait(c)); return i; };
const what = (x) => (x.z !== undefined ? d.side[ME].field[x.z]?.slug : [d.side[ME].hand, ...d.side.map((q) => q.grave)].flat().find((c) => c.id === x.id)?.slug); // a zone, a card of the hand or of a graveyard
// Decks that live for one ace (STYLES.X.ace) need no fan: he alone waits. bare: no card is needed for him (CALL.stack, CALL.sum); otherwise the card that calls him has to be in the hand (CALL.ritual).
// The ace glows when ready. During the preview only, highlight the proposed payment and let another card take its place.
const lone_ = (p = ME) => !!STYLES[names[p]].ace, bare = (p) => !!CALL[STYLES[names[p]].call]?.free, idea_ = (p = ME) => { const x = CALLING[STYLES[names[p]].call]; return NEW && x ? { ...x, rim: NEW.plain(names[p]) } : x; };
const hold_ = () => { const o = calling(); return !DRAWER && o && lone_() && choosingCall(o.p) ? o : null; };
const waits = (p, z) => (p !== ME ? d.side[p].extra.slice(0, lone_(p) ? 1 : undefined).map((card) => ({ card, of: [], missing: NEEDS[card.slug] ?? (isAce(d.cards[card.slug]) ? d.offer(p, []).missing : []), ok: false })) // what lies in the rival's hand stays unknown: only what it is made of
  : lone_() ? d.side[ME].extra.slice(0, 1).map((card) => d.recipe(card, undefined, ME, hold_()?.given)) : d.calls(p).map((x) => (z === undefined || d.info(x.card).role !== 'form' ? x : d.recipe(x.card, z, p)))).sort((a, b) => d.info(a.card).atk - d.info(b.card).atk);
const comes = (x) => !!x?.ok && (bare(ME) || !!tool()), hail_ = () => (mine() && lone_() ? waits(ME).find(comes) : undefined); // the ace, if he can be called now
function trade(y) { // y: { z } or { id }. True: the tap was meant for the price
  const h = hold_(), x = h && waits(ME)[0]; if (!x?.ok) return false; if (x.of.some((q) => q.z === y.z && q.id === y.id)) return true;
  const g = d.trade(x.card, x.of, y);
  // A matching gear in hand cannot free a zone. Keep the legal field choice open when that tap is refused.
  if (!g) return x.of.length === 1 && y.id !== undefined && d.recipe(x.card, undefined, ME, [y]).why === 'room';
  h.given = g; draw(); return true;
}
// Compare the physical cards to the ones that were shown, including the hand card that Change would take.
// The spell is already out of the hand when Duel.pay picks it. Let Duel.worst see that hand, without touching the duel.
function discardFor(x) {
  const spell = tool(); if (!spell || !d.asks(x.card)) return;
  const view = Object.create(d), hand = d.side[ME].hand.filter((c) => c.id !== spell.id);
  view.side = d.side.slice(); view.side[ME] = { ...d.side[ME], hand };
  return hand[view.worst(ME)];
}
const shownCost = (x) => JSON.stringify([x.card.id, tool()?.id, discardFor(x)?.id, x.of.map(({ z, id }) => {
  const m = d.side[ME].field[z]; return [z, id ?? m?.id, m?.slug, m?.parts?.map((c) => c.id)];
})]);
function serve(o, x, shown) {
  if (calling() !== o || !choosingCall(o.p) || drag?.on || $('table').inert || document.body.matches('.fight,.choosing') || document.querySelector(':is(#large,#over,[role=dialog]):not([hidden])')) return;
  const now = waits(ME, o.source).find((y) => y.card.id === x.card.id), card = bare(ME) ? null : tool();
  if (!comes(now) || (card && !d.me.hand.includes(card)) || shownCost(now) !== shown) return draw();
  const move = { ...(card ? { a: 'play', id: card.id } : { a: 'call' }), as: now.card.id };
  if (lone_()) {
    move.tributes = now.of.flatMap((y) => y.z ?? []); move.ids = now.of.flatMap((y) => y.id ?? []);
    world.relic?.(s(ME));
  } else if (o.source !== undefined) move.z = o.source;
  look = pick = null; fan(); act(move);
}
// Count the loops of a knot or the levels that have to add up. Ordinary recipes carry no numbers.
const countForCall = (slug, p) => names[p] === 'Topology' ? LOOPS[slug] : sums_(p) ? d.cards[slug].level : 0;
function parts(x, p) {
  const e = el('span', 'parts'), put = (slug, on, from = '') => {
    const i = round_(d.cards[slug], on ? 'on' : ''); i.title = short(d.cards[slug]) + from;
    const n = countForCall(slug, p);
    if (n) { i.append(el('b', '', n)); i.title += names[p] === 'Topology' ? ', loops ' + n : ', level ' + n; }
    e.append(i); return i;
  };
  const spellPart = (kind, on) => {
    const i = el('i', on ? 'on' : ''), q = new Image(); q.alt = ''; q.src = artOf(kind, names[p]);
    i.title = spellName(kind, p); i.append(q); e.append(i); return i;
  };
  if (!bare(p)) spellPart('make', p !== ME || !!tool()).classList.add('tool');
  for (const y of x.of) {
    const from = y.z !== undefined ? `, zone ${y.z + 1}` : d.side[p].hand.some((c) => c.id === y.id) ? ', hand' : d.side[p].grave.some((c) => c.id === y.id) ? ', your graveyard' : ', rival’s graveyard';
    const piece = put(what(y), true, from);
    if (p === ME && NEEDS[x.card.slug] && y.z !== undefined) {
      piece.classList.add('onTable');
      if (d.side[p].field[y.z]?.hidden) piece.title += ', face-down';
    }
    if (y.z !== undefined && lone_(p)) for (const c of d.side[p].field[y.z]?.parts ?? []) put(c.slug, true, ', attached');
  }
  for (const slug of x.missing) put(slug, p !== ME, p === ME ? ', missing' : '');
  if (p === ME && d.fee(x.card)) {
    const n = sign_(el('b', 'fee', `−${pt(d.fee(x.card))}`), 'heart'); n.title = `${pt(d.fee(x.card))} life`; e.append(n);
  }
  if (p === ME && d.asks(x.card)) {
    const c = discardFor(x), n = sign_(el('b', 'fee', '−1'), 'hand'); n.title = 'one more card from your hand';
    if (c) { const i = c.slug ? put(c.slug, true) : spellPart(c.kind, true); n.append(i); n.title = `discard ${i.title} from your hand`; }
    e.append(n);
  }
  e.style.setProperty('--pieces', Math.max(1, e.childElementCount)); return e;
}
// An owner can see where a missing card is, never which card comes next.
function findPiece(slug) {
  const s = d.side[ME], contains = (l) => l.some((c) => c?.slug === slug);
  if (contains(s.deck)) {
    const sign = s.hand.find((c) => c.kind === 'sign');
    if (sign && d.canPlay(sign) && (s.style === 'Dragon' ? d.dragon(ME)?.slug === slug : s.style === 'Kitchen' && d.lacks().includes(slug))) return 'Use ' + spellName('sign', ME);
    return 'Draw from your deck';
  }
  if (contains(s.grave)) return 'In your graveyard';
  const dish = s.field.find((m) => contains(m?.of ?? []));
  return dish ? 'In ' + short(d.cards[dish.slug]) : 'None left in your deck';
}
// Name exact pairs and recipes only. Other decks accept alternatives, such as any two small sharks.
function recipeNote(x) {
  if (!NEEDS[x.card.slug]) return null;
  const c = d.info(x.card), missing = x.missing.length > 0;
  if (!missing && (!x.ok || c.deck !== 'Kitchen')) return null;
  const items = missing ? x.missing : x.of.map(what), counts = new Map();
  for (const slug of items) counts.set(slug, (counts.get(slug) ?? 0) + 1);
  const note = el('div', 'word recipe');
  note.append(el('b', '', missing ? 'Need' : EFFECTS[c.slug] ? 'Uses' : short(c)));
  for (const [slug, n] of counts) {
    const card = d.cards[slug], name = (n > 1 ? n + ' × ' : '') + short(card);
    if (!missing) { note.append(el('span', '', name)); continue; }
    const b = el('button', 'piece'), where = findPiece(slug), label = el('span', '', name);
    b.dataset.slug = slug;
    if (counts.size === 1) label.append(el('small', '', where));
    b.setAttribute('aria-label', 'Read ' + name + '. ' + where);
    b.append(round_(card), label);
    b.onclick = () => {
      enlarge(monsterCard(card));
      $('large').querySelector('.tale').prepend(el('p', 'source', where));
    };
    note.append(b);
  }
  return note;
}
let near_ = null; // the one under the finger: what it would take lights up before it is called
// Before a recipe is chosen, light only the cards every ready recipe would spend.
function commonCost() {
  const ready = fanned.filter(comes);
  return ready.length ? ready[0].of.filter((y) => ready.every((x) => x.of.some((q) => q.id === y.id && q.z === y.z))) : [];
}
// A chosen payment lights the actual bodies and cards. A hero changes in place, with a whole white ring.
function lights() {
  const o = calling(), active = o && choosingCall(o.p), hero = active && fanned.length && d.info(fanned[0].card).role === 'form';
  const x = active && (near_ ?? fanned.find((y) => y.card.id === o.to)), l = x?.of ?? (hero ? fanned[0].of : active ? commonCost() : []);
  const discard = x && discardFor(x), rim = idea_()?.rim ?? '#fff';
  for (const b of $('f0').children) if (b.dataset.z) { const on = l.some((y) => y.z === +b.dataset.z); b.dataset.pay = rim; b.classList.toggle('pays', on && !hero); b.classList.toggle('use', on && !!hero); }
  for (const [id, b] of held) { const on = l.some((y) => y.id === id) || discard?.id === id; b.style.setProperty('--pay', rim); b.classList.toggle('kin', on); b.classList.toggle('gone', on); }
}
let fanned = [];
function fan() {
  if (DRAWER) return desk();
  const o = calling(), box = $('calls'); near_ = null;
  if (o && !d.side[o.p].extra.length) { if (o === pick) pick = taken(o.card); else look = null; return fan(); }
  document.body.classList.toggle('calls', !!o); if (!o) { fanned = []; box.replaceChildren(); return lights(); }
  const all = waits(o.p, o.source), active = choosingCall(o.p), ready = active ? all.filter(comes) : [];
  fanned = o.card && ready.length ? ready : all;
  if (!fanned.some((x) => x.card.id === o.to)) {
    const closest = active && !ready.length && fanned.slice().sort((a, b) => a.missing.length - b.missing.length)[0];
    o.to = fanned.length === 1 ? fanned[0].card.id : ready.length === 1 ? ready[0].card.id : closest?.card?.id ?? null;
  }
  box.style.setProperty('--pay', idea_(o.p).rim); box.style.setProperty('--n', fanned.length);
  box.setAttribute('aria-label', o.p === ME ? 'Waiting beside your deck' : 'Waiting beside the rival’s deck');
  box.replaceChildren(...fanned.map((x) => {
    const c = d.info(x.card), ok = ready.includes(x), no = active && !ok && why(d, x).Call;
    const pair = el('div', 'callOption'), face = el('button', 'callFace'), b = el(active ? 'button' : 'span', 'called'), cost = parts(x, o.p);
    const select = () => {
      if (!pair.isConnected || calling() !== o) return;
      o.to = x.card.id; for (const q of box.querySelectorAll('.callFace')) q.setAttribute('aria-pressed', q === face);
      lights(); tell(); place();
    };
    const total = countForCall(c.slug, o.p);
    face.append(monsterCard({ ...c, extra: true })); if (total) face.append(el('b', 'sum', total));
    face.setAttribute('aria-label', `Read ${short(c)}`); face.setAttribute('aria-pressed', o.to === x.card.id);
    face.onclick = () => { if (o.to === x.card.id) enlarge(face.querySelector('.card')); else select(); };
    b.dataset.as = x.card.id; b.dataset.slug = c.slug;
    if (active) {
      const name = verb(), price = [...cost.children].map((i) => i.title).join(', '), form = c.role === 'form';
      const main = ok && ready.length === 1 && !d.fee(x.card) && !d.asks(x.card) && !x.of.some((y) => y.z !== undefined && d.atk(ME, d.me.field[y.z]) >= c.atk);
      pair.classList.toggle('blocked', !ok); b.classList.toggle('pays', !form); b.classList.toggle('main', main); b.classList.toggle('ok', ok);
      b.dataset[ok ? 'act' : 'off'] = name; b.append(el('b', 'callVerb', name));
      if (!form) {
        const field = ok && NEEDS[c.slug] ? x.of.filter((y) => y.z !== undefined) : [];
        const down = field.filter((y) => d.side[o.p].field[y.z]?.hidden).length;
        b.append(el('span', 'word_', down ? `uses ${down} face-down` : field.length ? `uses ${field.length} on table` : 'costs'));
      }
      b.setAttribute('aria-label', `${name} ${short(c)}, ${form ? 'using' : 'costs'} ${price}${no ? `. ${no}` : ''}`);
      if (ok) { const shown = shownCost(x); b.onclick = () => { if (b.isConnected) serve(o, x, shown); }; }
      else { b.setAttribute('aria-label', 'Check ' + b.getAttribute('aria-label')); b.onclick = select; }
      for (const k of ['pointerdown', 'pointerenter', 'focusin']) pair.addEventListener(k, () => { near_ = x; lights(); });
      for (const k of ['pointerleave', 'pointercancel', 'focusout']) pair.addEventListener(k, () => { near_ = null; lights(); });
    }
    b.append(cost); pair.append(face, b); return pair;
  })); lights();
}
// ---- the drawer (?drawer=1): the same question, asked from below. At the foot the possible results side by side, above them your hand laid out flat, above that your own row; whoever can pay is touched right where he is.
// It decides nothing: what can be paid comes from drawer.js, which asks the rules. o.whom: the result; o.got: who was touched; o.first: which of several equal cards.
let till = null; // { o, x, b, w } while something can be paid
const buying = () => (DRAWER && mine() && pick?.card && pick.give && !pick.mode && !drag?.on && !chance ? pick : null), till_ = () => calling() ?? buying(); // a big one of the hand costs some of yours: the same question
// Every group of yours that pays for him (Duel.pays).
function gold(c) { const l = [0, 1, 2, 3, 4].filter((z) => d.me.field[z]), prices = []; for (let i = 1; i < 1 << l.length; i++) { const g = l.filter((_, j) => i >> j & 1); if (d.pays(c, g)) prices.push(g.map((z) => ({ z }))); } return { prices, total: needs(c), worth: (y) => d.weight(d.me.field[y.z]) }; }
function pays_(y) { // true: the tap was meant for the price
  if (!till || till_() !== till.o) return false; const { o, x, b } = till, slug = what(y), twin = [...till.w.may, ...till.w.swap, ...till.w.paid].some((q) => nameOf(q) === nameOf(y) || (y.id !== undefined && q.id !== undefined && what(q) === slug));
  if (!twin) return true; o.first = [y.id, ...(o.first ?? []).filter((id) => id !== y.id)].filter((id) => id !== undefined); o.got = touch(o.give ? till.b : bill(d, x.card, tool(), ME, o.first), o.got ?? [], y); delete o.sure; sound.play('pick'); draw(); return true;
}
function paid_(o, x) { // the key: exactly these pay
  if (till?.o !== o || !till.w.full || !choosingCall(o.p) || busy || document.querySelector(':is(#large,#over,[role=dialog]):not([hidden])')) return;
  const { paid } = till.w, card = bare(ME) ? null : tool(), form = d.info(x.card).role === 'form', z = paid.flatMap((y) => y.z ?? []), move = { ...(card ? { a: 'play', id: card.id } : { a: 'call' }), as: x.card.id, tributes: form ? [] : z, ids: paid.flatMap((y) => y.id ?? []), ...(form ? { z: z[0] } : {}) };
  if (lone_()) world.relic?.(s(ME)); look = pick = null; fan(); act(move);
}
// What it costs, a square for each: with the face of whoever pays, empty or in the shade while it is missing.
function squares(x, b, w, small) {
  const f = d.info(x.card), buy = !!till_()?.give; if (small && !d.fee(x.card) && (LOOPS[f.slug] || f.role === 'form')) return el('span', 'say', LOOPS[f.slug] ? `${LOOPS[f.slug]} loops` : d.asks(x.card) ? 'a hero, a card' : 'a hero');
  const e = el('span', `need${small ? ' tiny' : ''}`), put = (slug, on) => { const i = el('i', on ? 'on' : slug ? '' : 'none'); if (typeof slug === 'object' && slug) { const q = new Image(); q.alt = ''; q.className = 'spell'; q.src = artOf(slug.kind, names[ME]); i.append(q); } else if (slug) i.append(portrait(d.cards[slug])); e.append(i); }, sure = buy ? null : NEEDS[x.card.slug] ?? f.needs;
  if (!small && !buy && !bare(ME) && tool()) put(tool(), true); // the card that calls is spent as well
  if (sure && !LOOPS[x.card.slug]) { const have = (w?.paid ?? []).flatMap((y) => { const m = y.z === undefined ? null : d.side[ME].field[y.z]; return (m?.of ?? [{ slug: what(y) }]).map((c) => c.slug); }); for (const slug of sure) { const i = have.indexOf(slug); if (i >= 0) have.splice(i, 1); put(slug, small || i >= 0); } }
  else if (LOOPS[x.card.slug] && !buy) e.append(el('b', 'loops', w ? `${w.count} of ${b.total} loops` : `${LOOPS[x.card.slug]} loops`));
  else { for (const y of w?.paid ?? []) put(what(y) ?? d.side[ME].hand.find((c) => c.id === y.id) ?? null, true); for (let i = w?.count ?? 0; i < (b?.total ?? x.missing.length); i++) put(null); }
  const fee = !buy && d.fee(x.card); if (fee) { const n = sign_(el('b', 'fee', `−${pt(fee)}`), 'heart'); n.title = `${pt(fee)} life`; e.append(n); } return e;
}
const chest = DRAWER ? el('section') : null; if (chest) { chest.id = 'drawer'; chest.hidden = true; chest.setAttribute('role', 'group'); $('hand').before(chest); }
function desk() {
  const o = till_(), buy = !!o?.give; if (o && !buy && !d.side[o.p].extra.length) { if (o === pick) pick = taken(o.card); else look = null; return desk(); }
  const was = till; till = null; for (const k of ['calls', 'drawn']) body_.toggle(k, !!o); chest.hidden = !o; if (!o) { fanned = []; chest.replaceChildren(); }
  if (o) {
    const active = buy || choosingCall(o.p), card = buy || bare(ME) ? null : tool(), l = fanned = buy ? [{ card: o.card, of: o.give.map((z) => ({ z })), missing: [], ok: true }] : waits(o.p), of = new Map(l.map((x) => [x, buy ? gold(o.card) : active ? bill(d, x.card, card, ME, o.whom === x.card.id ? o.first : []) : null])), can = (x) => active && (buy || comes(x)) && of.get(x).prices.length > 0;
    if (!l.some((x) => x.card.id === o.whom)) { o.whom = (l.findLast(can) ?? [...l].sort((a, b) => a.missing.length - b.missing.length)[0]).card.id; o.got = []; o.first = []; }
    const x = l.find((q) => q.card.id === o.whom); if (DRAWER === 'propose' && active && !o.got.length && o.asked !== o.whom && can(x)) { o.asked = o.whom; o.first = x.of.flatMap((y) => y.id ?? []); if (!buy) of.set(x, bill(d, x.card, card, ME, o.first)); o.got = x.of.map(({ z, id }) => (z === undefined ? { id } : { z })); }
    const b = of.get(x), w = active ? stand(b, o.got) : null, c = d.info(x.card), on = can(x); if (active) till = { o, x, b, w: on ? w : { paid: [], may: [], swap: [], sure: [], full: false, count: 0 } }; if (buy) o.give = w.paid.map((y) => y.z); // what summon() reads
    if (active && !buy) o.hand = [...of.values()].some((q) => q.prices.some((k) => k.some((y) => y.id !== undefined && q.yard === undefined))); // nobody in the hand can pay, whatever is called: then it makes room
    const no = active && !on ? why(d, x).Call ?? '' : '', ask = el('div', 'askIt'), res = el('div', 'res'), keys = el('div', 'keys'), last = x.missing.length === 1 && NEEDS[x.card.slug] && active && !x.why && (bare(ME) || card) ? findPiece(x.missing[0]) : '';
    const poor = buy && w.full && poor_(o.card, o.give); ask.append(el('b', '', short(c)), el('span', 'line', !active ? (o.p === ME ? 'Waits beside your deck' : `Waits beside the ${pal ? 'friend' : 'rival'}\u2019s deck`) : !on ? last || no : w.full ? `${c.role === 'form' && !buy ? 'This one changes' : names[ME] === 'Myth' ? (w.swap.length ? 'Turn to columns' : 'These turn to columns') : w.swap.length ? 'You give up these' : 'You give up'}${w.swap.length ? '. Touch to swap' : ''}` : c.role === 'form' ? (d.asks(x.card) ? 'Pick a hero and a card' : 'Pick who changes') : { Egypt: 'Pick from your graveyard', Dino: 'Pick a dinosaur and its prey' }[names[ME]] ?? 'Pick what it costs'));
    if (active) { const q = squares(x, b, on ? w : null); q.setAttribute('role', 'img'); q.setAttribute('aria-label', on ? `${w.count} of ${w.total}` : hindrance(d, x, card)); ask.append(q); }
    for (const q of l) {
      const e = el('button', 'result'), ok = can(q), f = d.info(q.card), here = q === x; e.dataset.as = q.card.id; e.dataset.slug = f.slug; e.classList.toggle('no', active && !ok); e.setAttribute('aria-pressed', here);
      const say = active && !ok ? hindrance(d, q, card) : ''; e.append(monsterCard(buy ? f : { ...f, extra: true }), say ? el('span', 'say', say) : (l.length > 1 && !(NEW && here && active)) || !active ? squares(q, of.get(q), active ? { paid: [], count: 0 } : null, true) : el('span', 'say', '')); e.setAttribute('aria-label', `${short(f)}, ATK ${pt(f.atk)}, DEF ${pt(f.defense)}${say ? `, not possible: ${say}` : ''}`);
      e.onclick = () => { if (calling() !== o) return; if (here) return enlarge(e.querySelector('.card')); o.whom = q.card.id; o.got = []; o.first = []; sound.play('tap'); draw(); }; res.append(e);
    }
    if (l.length > 1 && EFFECTS[c.slug]) ask.append(el('p', 'tells', own(c.slug)));
    const fall = on && b.yard !== undefined ? d.side[b.yard].grave.filter((g) => g.slug && [...w.paid, ...w.may, ...w.swap].some((y) => y.id !== undefined && (y.id === g.id || what(y) === g.slug))) : [];
    if (fall.length) { const r = el('div', 'fallen'); r.setAttribute('aria-label', b.yard === ME ? 'Your graveyard' : 'The rival\u2019s graveyard'); for (const g of fall) { const e = el('button', w.paid.some((y) => y.id === g.id) ? 'paid' : w.may.some((y) => what(y) === g.slug) ? 'may' : w.full ? 'swap' : ''); e.dataset.fallen = g.id; e.append(monsterCard(d.cards[g.slug])); e.setAttribute('aria-label', short(d.cards[g.slug])); e.setAttribute('aria-pressed', e.className === 'paid'); e.onclick = () => pays_({ id: g.id }); r.append(e); } res.append(r); }
    else if (l.length === 1 && EFFECTS[c.slug]) res.append(el('p', 'tells', own(c.slug)));
    const back = el('button', 'dkey', 'Back'); back.dataset.act = 'Back'; back.onclick = () => { pick = look = null; draw(); }; keys.append(back);
    if (buy) for (const [name, no, hidden] of [['Set', false, true], ['Summon', !d.openly(o.card), false]]) { const ok = w.full && !no, sure = o.sure === name, go = el('button', `dkey go${ok && !hidden && (!poor || sure) || (ok && sure) ? ' full' : ''}${ok ? ' can' : ''}`, `${name}${sure ? '?' : ''}`); go.dataset[ok ? 'act' : 'off'] = name; go.setAttribute('aria-label', `${name} ${short(c)}${hidden ? ' face-down' : ''}`); if (ok) go.onclick = () => summon(o.card, hidden); else go.setAttribute('aria-disabled', true); keys.append(go); }
    else if (active) { const go = el('button', `dkey go${on && w.full ? ' full' : ''}`, verb()); go.dataset[on && w.full ? 'act' : 'off'] = 'call'; if (!(on && w.full)) go.setAttribute('aria-disabled', true); go.setAttribute('aria-label', `${verb()} ${short(c)}`); go.onclick = () => paid_(o, x); keys.append(go); }
    const at = res && chest.querySelector('.res')?.scrollLeft; chest.replaceChildren(ask, res, keys); if (at) res.scrollLeft = at; chest.setAttribute('aria-label', o.p === ME ? verb() : 'Waiting beside the rival\u2019s deck'); chest.style.setProperty('--n', l.length);
  }
  const t = till; if (!o || !o.give) for (const b of $('f0').children) b.classList.remove('swap'); const in_ = (l, y) => !!l?.some((q) => nameOf(q) === nameOf(y)), twin = (y, l = t.w.may) => l.some((q) => q.id !== undefined && what(q) === what(y)); // an equal card of the hand can be chosen just as well
  body_.toggle('desk', !!t); for (const b of $('f0').children) if (b.dataset.z) { const y = { z: +b.dataset.z }, paid = in_(t?.w.paid, y); b.classList.toggle('paid', paid); b.classList.toggle('may', !paid && in_(t?.w.may, y)); b.classList.toggle('swap', !paid && !!t?.w.full && in_(t.w.swap, y)); /* enough: faintly, who could stand in for one of them */ if (t) { b.classList.remove('aim', 'can', 'gives'); b.firstChild.classList.remove('give'); b.setAttribute('aria-pressed', paid); const n = !buy && countForCall(what(y), ME); if (n) b.firstChild.replaceWith(el('span', 'nums', names[ME] === 'Topology' ? `${n} ${n > 1 ? 'loops' : 'loop'}` : `Level ${n}`)); } }
  for (const [id, b] of held) { const paid = in_(t?.w.paid, { id }), may = !paid && !!t && (in_(t.w.may, { id }) || (!!d.side[ME].hand.find((c) => c.id === id)?.slug && twin({ id }))); b.classList.toggle('paid', paid); b.classList.toggle('may', may); const swap = !paid && !!t?.w.full && (in_(t.w.swap, { id }) || (!!d.side[ME].hand.find((c) => c.id === id)?.slug && twin({ id }, t.w.swap))); b.classList.toggle('swap', !!swap); b.classList.toggle('out', !!t && !paid && !may && !swap); b.classList.toggle('tool', !!t && (buy || !bare(ME)) && (buy ? o.id : tool()?.id) === id); const slug = t && d.side[ME].hand.find((c) => c.id === id)?.slug, n = slug && countForCall(slug, ME); if (n) b.dataset.n = n; else delete b.dataset.n; if (t) b.setAttribute('aria-pressed', paid); }
  body_.toggle('bare_', !!t && !t.o.hand);
  if (t || was) room_(); if (!!t !== !!was) unfold();
}
// The camera leans to your own row, so that neither the drawer nor the hand lies over it.
function room_() {
  const h = $('hand'); if (!till) { h.style.removeProperty('--foot'); return world.desk(null); }
  const n = [...h.children].filter((b) => !b.classList.contains('tool')).length; h.style.setProperty('--of', n); h.style.setProperty('--foot', `${chest.offsetHeight}px`); const high = n && till.o.hand ? h.querySelector('button:not(.tool)').offsetHeight + 20 : 0;
  const { x, b, o } = till, l = o.give ? [b] : fanned.filter((q) => choosingCall(o.p)).map((q) => (q === x ? b : bill(d, q.card, bare(ME) ? null : tool()))), zones = [...new Set(l.flatMap((q) => q.prices.flat()).flatMap((y) => y.z ?? []))]; // everybody who could pay for one of them
  world.desk([zones.length > 3 ? 36 : 12, 10, chest.offsetHeight + high + 16, 10], zones);
}
// ---- the price of a great one. It is proposed as soon as the card is touched: the cheapest of yours that pay for it (rules.js). pick.give: their zones; to: where it was let go; sure: the button that asks once more.
const needs = (c) => d.cost(c, ME), taken = (c) => ({ id: c.id, card: c, ...(c.type === 'monster' && mine() && needs(c) && d.canSummon(c) ? { give: gifts(d, c) ?? [] } : {}) });
const tappedCard = (c) => d.brings(c.kind) && d.me.extra.length ? { p: ME, id: c.id, card: c, mode: 'call', to: null } : taken(c);
const focusCall = (e) => { if (e?.isTrusted && !e.detail && calling()) $(DRAWER ? 'drawer' : 'calls').querySelector('.callFace')?.focus({ preventScroll: true }); };
// Another one of yours takes the place of the dearest of them; one that is given already is taken out.
function swap(c, give, z) {
  if (give.includes(z)) return give.filter((x) => x !== z); const worth = (x) => d.atk(ME, d.me.field[x]);
  return [[z], [z, ...give], ...[...give].sort((a, b) => worth(b) - worth(a)).map((x) => [z, ...give.filter((y) => y !== x)])].find((l) => d.pays(c, l)) ?? [z, ...give.filter((x) => d.weight(d.me.field[x]) < 2)];
}
const poor_ = (c, give) => give.some((z) => d.atk(ME, d.me.field[z]) >= d.atk(ME, would(c, 'atk'))); // one of them is as strong as what comes: no button invites to that
let sure_ = 0; const unsure = () => { clearTimeout(sure_); if (!pick?.sure) return; delete pick.sure; if (till) return draw(); tell(); place(); }; // placed at once: at rest only every fourth picture places it, and until then the words lay over the buttons
const settable = (c) => mine() && d.canSet(c);
const playable = (c) => mine() && (c.type === 'spell' ? d.canPlay(c) : d.canSummon(c) || d.canDock(c) || d.winds({ id: c.id }) !== null);
function handCard(c) {
  let b = held.get(c.id); const ok = playable(c), cost = c.type === 'monster' ? needs(c) : 0;
  if (!b) {
    b = el('button'); held.set(c.id, b); b.append(face(c, ME)); for (const i of b.querySelectorAll('img')) i.decoding = 'sync'; b.dataset.id = c.id;
    b.setAttribute('aria-label', c.type === 'spell' ? spellName(c.kind, ME) : `${d.cards[c.slug].name}${cost ? `, costs ${cost} of your monsters` : ''}`);
    b.onclick = (e) => { if (pays_({ id: c.id }) || gives(c) || trade({ id: c.id })) return; if (!mine()) return see({ p: ME, card: c }); look = null; pick = pick?.id === c.id ? null : tappedCard(c); draw(); focusCall(e); };
  }
  const giving = ['pay', 'away'].includes(pick?.mode) || !!chance?.pay, give = giving; // a card of the hand is given for something, or put away
  if (!busy || d.player !== ME) { b.classList.toggle('no', pick?.mode === 'call' ? c !== tool() : giving ? !give : mine() && !ok && !d.brings(c.kind)); b.classList.toggle('can', ok && (!d.brings(c.kind) || d.makes('make').length > 0)); } b.classList.toggle('give', give); /* while your own move is shown they stay as they were */ b.setAttribute('aria-pressed', pick?.id === c.id || (pick?.mode === 'away' && pick.ids.includes(c.id)));
  return b;
}
const CALLS = new Set(['Magician', 'Dragon']); // decks whose small ones come from nowhere
// How many monsters have to be given up; lit: already chosen (or there at all).
const verb = () => { const { verb, name } = STYLES[names[ME]].make ?? STYLES[names[ME]]; return verb ?? name; }; // the button is named like the card

// ---- the moves of whatever was touched. One grammar: white is the normal next step, at most one of them and never a bad trade; clear glass is possible as well; dim is not possible now, and beside it stands why (why.js). A small cross at the end of every row lets go.
const sign_ = (e, sign) => { e.style.setProperty('--m', `var(--i-${sign})`); return e; };
// name: by this the button is known to way_(); say: the word on it; foot: what it counts with, [atk, def or heart, number]; no: it cannot be done; text: it is wide and says beside its sign what it does, or why it does not.
function move(name, sign, f, { say = name, main, foot, no, text } = {}) {
  const b = sign_(el('button', `act${no ? ' no' : main ? ' pane main' : ' pane'}${text ? ' wide' : ''}`), sign); b.dataset[no ? 'off' : 'act'] = name; b.append(el('span', '', say.replace(' ', '\n'))); if (say.includes(' ')) b.classList.add('two'); // two words, two lines
  if (foot && !no) { const e = sign_(el('i', `foot ${foot[0]}`, foot[1]), foot[0]); b.append(e); } if (text) b.append(typeof text === 'string' ? flow(el('span', 'does'), text) : text);
  b.setAttribute('aria-label', `${say}${no ? `, not possible: ${inWords(no)}` : foot ? { atk: `, ATK ${foot[1]}`, def: `, DEF ${foot[1]}`, heart: `, costs ${String(foot[1]).slice(1)} life`, hand: ', costs a card from your hand', skull: `, the one with ${foot[1]} falls` }[foot[0]] : ''}`); if (no) b.setAttribute('aria-disabled', true);
  b.onclick = no ? () => { const e = $('acts').querySelector('.why,.cost'); e?.classList.add('lit'); setTimeout(() => e?.classList.remove('lit'), 200); } : f; return b;
}
const flow = (e, t) => { e.append(...t.split(/(\S+-\S+)/).map((x, i) => (i % 2 ? el('span', '', x) : x))); return e; }; // face-up stays on one line
const inWords = (no) => (typeof no === 'string' ? no : `${costs(no.cost)}${no.rider ? ` or its rider, ${short(d.cards[no.rider])}` : ''}`), costs = (n) => `costs ${n} of your monsters`;
const two = (t) => { if (t.length < 18) return t; const l = t.split(' '), at = l.map((_, i) => [l.slice(0, i + 1).join(' '), l.slice(i + 1).join(' ')]).sort((a, b) => Math.max(a[0].length, a[1].length) - Math.max(b[0].length, b[1].length)); return at[0].join('\n'); }; // two lines of about the same length: the pane is as wide as its words
const reason = (no, f = (t) => t) => { const e = el('span', 'why'); e.append(sign_(el('i'), 'lock'), el('span', '', f(typeof no === 'string' ? no : inWords(no).replace(/^c/, 'C')))); return e; };
// What it costs: a place for every monster, with the face of whoever is there for it. rider: he alone would do as well.
function price(n, have = [], say = costs(n), rider, rim) { // rim: the colour of the idea that takes them; without it the gold of the great ones
  const e = el('p', 'word cost'); if (rim) e.style.setProperty('--pay', rim); const slot = (slug) => { const i = el('i', slug ? 'slot full' : 'slot'); if (slug) i.append(portrait(d.cards[slug])); return i; };
  e.append(...Array.from({ length: n }, (_, i) => slot(have[i])), el('span', '', two(say))); if (rider) { e.append(slot(rider), el('span', '', 'or its\nrider')); e.classList.add('rider'); } return e;
}
const would = (c, pos) => ({ id: c.id, slug: c.slug, pos, hidden: pos === 'def', plus: 0, guard: 0 }); // a card of the hand as it would stand there
const turned = (m) => { const l = log.rows, i = l.findLastIndex((r) => r.t === 'turn'); return l.slice(i + 1).some((r) => r.t === 'position' && r.p === ME && r.a?.slug === m.slug); }; // it has changed its position in this turn
const prey = () => [0, 1, 2, 3, 4].filter((t) => d.foe.field[t]), free = (f) => f && f !== 'unknown' && !f.mine.length && f.me >= 0; // a blow that costs nothing
const fair = (z) => d.direct(z) || prey().some((t) => { const f = d.forecast(z, t); return f === 'unknown' || free(f); });

let row_ = ''; // whose moves stand there: only a new row rises
function tell() {
  const acts = []; let why_ = null; // why_: the one reason that is told, that of the most important button
  const add = (name, sign, f, o = {}) => { if (o.no && !o.mute) why_ ??= o.no; acts.push(move(name, sign, f, o)); }, back = (f = () => { pick = look = null; draw(); }) => { const b = sign_(el('button', 'act small pane'), 'x'); b.dataset.act = b.title = 'Back'; b.setAttribute('aria-label', 'Back'); b.onclick = f; acts.push(b); }, say = (t) => acts.push(el('p', 'word note', t));
  const because = () => { if (why_) { const e = typeof why_ === 'string' ? el('p', 'word lock') : price(why_.cost, d.me.field.filter(Boolean).map((m) => m.slug), undefined, why_.rider); if (typeof why_ === 'string') e.append(reason(why_, two)); acts.push(e); hint ||= inWords(why_); } };
  let text = '', big = null, head = '', hint = '', told = true; // told: the sentence stands in a pane of its own
  const read = () => { // whatever is only looked at
    if (look.card) { const c = look.card; big = face(c, look.p); if (c.type === 'spell') { const x = spell(c.kind, look.p); text = x.text; if (c.kind === 'way' && c.up) { text += now_(look.p); } } else text = own(c.slug); }
    else if (look.deck) { const { ace } = STYLES[names[look.p]]; big = ace ? monsterCard(d.cards[ace]) : spellFace('way', look.p); big.classList.toggle('sleeps', !d.on(look.p)); head = look.p === ME ? 'Your life. At 0 you lose.' : `${pal ? 'Your friend’s' : 'The rival’s'} life. At 0 you win.`; text = rule(look.p); if (ace); else if (!d.on(look.p)) hint = 'Works once this card is on the table.'; else { text += now_(look.p); } }
    else if (d.side[look.p].field[look.z]) { [big, text] = body(look.p, d.side[look.p].field[look.z]); }
    else look = null;
  };
  if (chance) {
    const c = d.side[ME].back[chance.i], x = brief(d, c.kind); if (look && !look.calls) read(); if (!look) { big = face(c, ME); if (!chance.pay) text = x.does; } // the card has turned up where it lies: here only its name, what it would do now, and at the foot of both answers what they bring
    hint = look ? 'A question is still open.' : `${{ summon: 'A monster arrives.', attack: 'The rival attacks.', spell: 'The rival plays a spell.', set: 'The rival sets a card.', fall: 'Your hero is destroyed.' }[chance.when] ?? 'The rival opens a card.'} ${chance.pay ? 'Choose the card it costs.' : 'Open this card?'}`;
    if (look) back(() => { look = null; draw(); }); // another card is open: first back to the question
    else if (chance.pay) { acts.push(price(1, [], 'costs a card from your hand')); back(() => { chance.pay = false; draw(); }); }
    else { add('Pass', 'next', () => chance.ok(null), { foot: x.pass }); add('Use', 'spark', () => { if (c.kind === 'deny' && d.side[ME].hand.length > 1) { chance.pay = true; draw(); } else chance.ok(chance.i); }, { foot: x.use }); } // both have a price: none of them is white
  }
  else if (pick?.mode === 'away') { const n = pick.over - pick.ids.length; hint = `Six cards stay in your hand. Choose ${n} to put away.`; say(`Put away ${n} ${n > 1 ? 'cards' : 'card'}`); back(); }
  else if (pick?.mode === 'strike' && mine()) { hint = `Choose whom ${short(d.cards[d.me.field[pick.z].slug])} attacks.${pick.to === undefined ? '' : ' It costs you something: touch once more.'}`; back(); }
  else if (till || (DRAWER && calling())); // everything stands in the drawer
  else if (calling()) {
    const o = calling(), x = fanned.find((y) => y.card.id === o.to);
    if (x && choosingCall(o.p)) {
      const recipe = recipeNote(x);
      why_ = why(d, x).Call;
      // Keep the turn or spell lock alongside the missing ingredients. Do not repeat a list of names.
      if (!recipe || x.why || !tool()) because();
      if (recipe) acts.push(recipe);
    }
    if (x && !why_ && EFFECTS[x.card.slug]) { head = short(d.info(x.card)); text = own(x.card.slug); }
    if (o.p === ME && !bare(ME) && tool() && !(x?.missing.length && NEEDS[x.card.slug])) {
      const b = el('button', 'mini'), card = spellFace('make', ME); b.append(card);
      b.setAttribute('aria-label', `Read ${spellName('make', ME)}`); b.onclick = () => enlarge(card, spell('make', ME).text); acts.push(b);
    }
    back();
  }
  else if (pick?.card) {
    const c = pick.card, no = mine() && !pick.mode ? why(d, c) : {}; big = face(c, ME);
    if (c.type === 'spell') {
      const x = spell(c.kind, ME); text = x.text;
      if (pick.mode === 'aim') hint = d.aims(c) ? 'Choose one of your monsters.' : 'Choose what it hits.';
      else if (d.brings(c.kind)) { if (no.Play) { add(verb(), idea_().sign, null, { no: no.Play }); because(); } } // no waiting card, or the spell is still being dragged
      else { if (!x.trap) add('Play', 'spark', () => playSpell(c), { main: true, foot: c.kind === 'smite' && ['heart', `−${pt(x.n)}`], no: no.Play }); if (d.me.hand.includes(c) && d.answers(c)) add('Set', 'lie', () => act({ a: 'set', id: c.id }), { say: 'Set face-down', main: x.trap || !!no.Play, no: no.Set }); because(); }
    } else {
      const g = pick.give, paid = !g || d.pays(c, g), poor = !!g && poor_(c, g), sure = pick.sure, much = g ? { no: 'Choose what it costs', mute: true } : {}; text = own(c.slug); told = !!EFFECTS[c.slug];
      if (pick.mode === 'dock') hint = names[ME] === 'Candy' ? 'Choose the one it goes onto.' : 'Choose the machine it snaps onto.';
      else {
        add('Summon', 'rise', () => summon(c, false), { say: sure === 'Summon' ? 'Summon?' : 'Summon', main: sure ? sure === 'Summon' : !poor, foot: ['atk', pt(d.atk(ME, would(c, 'atk')))], ...(no.Summon ? { no: no.Summon } : paid ? {} : much) });
        add('Set', 'lie', () => summon(c, true), { say: sure === 'Set' ? 'Set face-down?' : 'Set face-down', main: sure ? sure === 'Set' : !!no.Summon && !poor, foot: ['def', pt(d.def(ME, would(c, 'def')))], ...(no.Set ? { no: no.Set } : paid ? {} : much) });
        if (d.canDock(c) || no.Dock) add(names[ME] === 'Candy' ? 'Stack' : 'Snap', CALLING.stack.sign, () => { const l = d.docks(); if (l.length === 1) return act({ a: 'dock', id: c.id, z: l[0] }); pick = { id: c.id, card: c, mode: 'dock' }; draw(); }, { main: !!no.Set, no: no.Dock });
        if (no.Wind || d.winds({ id: c.id }) !== null) add('Wind', CALLING.sum.sign, () => act({ a: 'wind', id: c.id }), { main: !!no.Set, no: no.Wind });
        if (g) { const n = needs(c), left = n - g.reduce((k, z) => k + d.weight(d.me.field[z]), 0); acts.push(price(paid ? g.length : n, g.map((z) => d.me.field[z].slug), !paid ? `costs ${n}: choose ${left} more` : g.length > 1 ? `costs these ${g.length}` : 'costs this one')); hint = paid ? `It costs ${g.map((z) => short(d.cards[d.me.field[z].slug])).join(' and ')}. Touch another of your monsters to give that one instead.${sure ? ' Are you sure?' : ''}` : `It costs ${n} of your monsters. Choose ${left} more.`; }
        else if (!no.Summon && !d.cost(c) && d.is(ME, 'Dragon') && RULES.tributes(d.info(c).level)) acts.push(price(1, [d.me.field.find((m) => m && !m.hidden && d.bonded(m.slug, c.slug)).slug], 'costs nothing: its rider is there', undefined, '#fff')); // the number on the card is not asked for
        because();
      }
    }
    if (mine()) back();
  } else if (pick?.z !== undefined) {
    const z = pick.z, m = d.side[ME].field[z];
    if (m) {
      [big, text] = body(ME, m); told = !!EFFECTS[m.slug]; const f = EFFECTS[m.slug];
      if (mine() && pick.mode) { hint = { pay: 'Choose the card it costs.', give: 'Choose the monster it costs.', aim: 'Choose what it hits.' }[pick.mode]; if (pick.mode !== 'aim') acts.push(price(1, [], pick.mode === 'pay' ? 'costs a card from your hand' : f.pay ? `costs ${['', 'a pupil', 'an ink creature'][f.pay]}` : undefined)); back(); }
      else if (mine()) {
        const no = why(d, z, turned(m)), power_ = f?.when === 'main', first = no.Attack ?? no.Power;
        if (m.pos === 'atk') add('Attack', 'atk', () => strike_(z), { main: !no.Attack && fair(z), foot: ['atk', pt(d.strike(ME, m))], no: no.Attack });
        if (d.canSplit(z)) add(names[ME] === 'Topology' ? 'Untie' : 'Take apart', 'deck', () => act({ a: 'split', z }));
        why_ ??= no.Power; if (no.Wind || d.winds({ z }) !== null) add('Wind', CALLING.sum.sign, () => act({ a: 'wind', z }), { no: no.Wind }); // their reasons are told before that of the defence
        { const guard = m.pos === 'atk'; add(guard ? 'Defend' : 'To attack', guard ? 'def' : 'atk', () => act({ a: 'turn', z }), { foot: guard ? ['def', pt(d.def(ME, m))] : ['atk', pt(d.atk(ME, m))], no: no.Turn === 'Has just arrived' ? (guard ? 'Defend next turn' : 'Change stance next turn') : no.Turn }); }
        if (power_) add('Power', 'spark', () => power(z), { no: no.Power, text: no.Power ? reason(first) : text }); if (no.Power) hint = inWords(first); else because(); if (power_ || why_) told = false; back();
      }
    }
  } else if (look && !look.calls) {
    read();
  }
  const on = !!((pick && pick.mode !== 'away') || look || chance); // upright the card would lie over what is aimed at
  $('big').replaceChildren(...(big ? [big] : [])); $('title').textContent = head || (big?.querySelector('b')?.textContent ?? ''); $('lore').textContent = text; $('lore').classList.toggle('tale', !!big?.dataset.slug && !EFFECTS[big.dataset.slug]); $('hint').textContent = hint;
  // Everything about what was touched stands right at it: what it does, and the moves. What is only looked at shows its small picture as well (a touch makes it large).
  const at = $('pile').hidden && $('log').hidden && (calling() ? $('calls') : anchor()), strip = [], card_ = $('big').firstChild, ofHand = !!at?.closest?.('#hand'), named = head || big?.querySelector('b')?.textContent;
  if (at && card_ && !ofHand && pick?.z === undefined && !pick?.mode && (!chance || look)) { const b = el('button', 'mini'), c = card_.cloneNode(true); b.append(c); b.setAttribute('aria-label', 'Read the card'); b.onclick = () => enlarge(card_); strip.push(b); }
  if (at && (big || calling()) && text && told && !(pick?.mode && pick.mode !== 'call' && !chance)) { const b = flow(el('button', 'word lore'), text); if (named) b.prepend(el('b', '', named)); b.onclick = () => { const q = calling() ? $('calls').querySelector('[aria-pressed=true] .card') : card_; q ? enlarge(q) : see(null); }; strip.push(b); } else if (at && !big && text && look?.deck) strip.push(el('p', 'word lore', text));
  if (ofHand && pick?.card?.slug && !pick.mode && !told && !chance) {
    // A rider with no effect still needs a name so the player can match the recipe.
    const name = el('button', 'word lore nameOnly', short(d.info(pick.card)));
    name.onclick = () => enlarge(card_);
    strip.push(name);
  }
  const key = at ? JSON.stringify([pick && [pick.id, pick.z, pick.mode], look && [look.p, look.z, look.card?.id, !!look.deck], chance?.i]) : ''; $('acts').classList.toggle('stays', key === row_); row_ = key;
  $('acts').classList.toggle('talks', strip.some((x) => x.classList.contains('word'))); $('acts').classList.toggle('hands', ofHand && !pick?.mode); $('acts').replaceChildren(...strip, ...acts); body_.toggle('strip', !!at); rings(); weigh();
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
  const hadCalls = !!look?.calls, same = look && ['p', 'z', 'card', 'deck'].every((k) => look[k] === x?.[k]); look = same ? null : x;
  if (pick || hadCalls) { pick = null; draw(); } else { tell(); place(); }
}
// ---- the log: every move of the duel, newest at the bottom
const log = createLog({ get d() { return d; }, get names() { return names; }, get me() { return ME; }, spellName, foe: () => them(), see: (x) => { if (!$('over').hidden) $('log').append($('info')); see(x); } }); // after the end the table is veiled: the card shows itself in the log's own layer
function lines(stay) { const l = $('lines'), at = l.scrollTop, end = l.scrollHeight - l.clientHeight - at < 40; l.replaceChildren(...log.lines()); l.scrollTop = stay && !end ? at : 1e6; } // whoever reads further up is left in peace
$('book').onclick = $('story_').onclick = $('jot').onclick = () => { if (!d) return; $('pile').hidden = $('setup').hidden = true; $('log').hidden = false; lines(); $('log').querySelector('.shut').focus({ preventScroll: true }); };
const unlog = () => { if ($('log').hidden) return false; $('log').hidden = true; if (look) see(null); $('calls').before($('info')); return true; };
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
const meals = (p) => { const x = hold_() ? waits(ME)[0] : null; return x?.ok ? x.of.filter((y) => y.z === undefined && d.side[p].grave.some((c) => c.id === y.id)) : []; }; // who is offered out of this graveyard: it glows, and there another one can be chosen
function pile(p, quiet) {
  const l = d.side[p].grave; $('log').hidden = true; piled = [p, ...d.side.map((q) => q.grave.length)];
  $('whose').replaceChildren(...[ME, 1 - ME].map((q) => { const b = el('button', ''), f = $('face' + s(q)).cloneNode(true); f.removeAttribute('id'); dye(b, names[q]); b.append(f, el('b', '', q === ME ? 'You' : them()), el('span', 'n', d.side[q].grave.length)); b.setAttribute('aria-pressed', q === p); b.onclick = () => { if (look && !look.calls) see(null); pile(q); }; return b; }));
  $('cards').classList.toggle('none', !l.length);
  const pays_ = meals(p).map((x) => x.id); $('cards').replaceChildren(...[...l].reverse().map((c) => { const b = el('button'); b.append(face(c, p)); b.setAttribute('aria-label', c.type === 'spell' ? spellName(c.kind, p) : d.cards[c.slug].name); if (pays_.includes(c.id)) { b.setAttribute('aria-pressed', true); b.firstChild.style.boxShadow = `0 0 0 4px ${idea_().rim}`; } b.onclick = () => { if (trade({ id: c.id })) { $('pile').hidden = true; return draw(); } see({ p, card: c }); }; return b; }));
  $('pile').style.setProperty('--f', DECK[names[p]][0]); $('pile').hidden = false; if (!quiet) $('shut').focus({ preventScroll: true });
}
const repile = () => { if ($('pile').hidden || choosing() || d.side.every((q, i) => q.grave.length === piled[i + 1])) return; const at = $('cards').scrollTop; pile(piled[0], true); $('cards').scrollTop = at; };
const shut = () => { if (choosing()) return; $('pile').hidden = true; if (look && !look.calls) see(null); };
$('shut').onclick = shut; $('pile').onclick = (e) => { if (e.target === $('pile') || e.target === $('cards')) shut(); };
// It lights up under the mouse, and while the card in your hand would call somebody back from it.
const beckon = () => { for (const b of document.querySelectorAll('.yard')) world.yard(+b.dataset.p, b.matches(':focus-visible') || (matchMedia('(hover:hover)').matches && b.matches(':hover')) || (b.dataset.p === '0' && pick?.card?.kind === 'revive') || meals(+b.dataset.p ? 1 - ME : ME).length > 0); };
for (const b of document.querySelectorAll('.yard')) { b.onclick = () => { if (d) pile(+b.dataset.p ? 1 - ME : ME); }; for (const e of ['pointerenter', 'pointerleave', 'focus', 'blur']) b.addEventListener(e, beckon); }
for (const b of document.querySelectorAll('.beside')) b.onclick = (e) => { // the great ones that wait to be called, and the spell of the ground: open to both
  if (!d) return; const p = +b.dataset.p ? 1 - ME : ME, all = b.dataset.k === 'extra'; if (all ? !d.side[p].extra.length : !d.side[p].ground) return; if (b.classList.contains('aim')) return aimed(5); if (!all) return see({ p, card: d.side[p].ground });
  const open = look?.calls && look.p === p; pick = null; look = open ? null : { p, calls: true, to: null }; draw(); focusCall(e);
};
$('low').onclick = (e) => { if (d) see({ p: ME, deck: true }); };
function backs(p) { // set cards: yours can be looked at, the rival's only when they lie open
  const hits = p === ME ? [] : goals().back;
  return d.side[p].back.map((c, z) => { if (!c || (p !== ME && !c.up && !hits.includes(z))) return el('div'); const b = el('button', 'set'); b.dataset.back = z; b.setAttribute('aria-label', `${p === ME ? 'Your' : 'The rival’s'} card, ${p !== ME && !c.up ? 'set' : spellName(c.kind, p)}${c.up && c.kind === 'way' && hour(p) ? `, ${hour(p)}` : ''}`);
    if (hits.includes(z)) { b.classList.add('aim'); b.onclick = () => aimed(z); return b; }
    if (p === ME && chance?.may.includes(z)) { b.classList.add('aim'); b.setAttribute('aria-pressed', chance.i === z); b.onclick = () => { if (chance.i === z && !look && !chance.pay) return enlarge($('big').firstChild); chance.i = z; chance.pay = false; look = null; draw(); }; return b; } // several can answer: a tap moves the question to this one; the one that is asked about is shown large
    const use = p === ME && mine() && !c.up && !spell(c.kind, p).trap; if (use) b.setAttribute('aria-pressed', pick?.id === c.id); // played from the table like from the hand
    b.onclick = () => { if (!use) return see({ p, card: c }); look = null; pick = pick?.id === c.id ? null : { id: c.id, card: c, back: z }; draw(); }; return b; });
}

// ------------------------------------------------------------ the player's moves
function tapMine(z) {
  if (pays_({ z })) return; if (!mine()) return see({ p: ME, z }); if (trade({ z })) return;
  const o = calling();
  if (o?.p === ME && tool() && fanned.some((x) => d.info(x.card).role === 'form' && d.recipe(x.card, z).of[0]?.z === z)) { o.source = z; return draw(); }
  if (NEW && o?.p === ME) { const l = fanned.filter((x) => x.of.some((y) => y.z === z)); if (l.length) { o.to = l[(l.findIndex((x) => x.card.id === o.to) + 1) % l.length].card.id; return draw(); } } // who pays is chosen on the table itself
  if (o) { pick = { z }; look = null; return draw(); }
  look = null;
  if (pick?.give) { pick.give = swap(pick.card, pick.give, z); delete pick.sure; return draw(); } // another one is given instead
  if (pick?.mode === 'give') { if (!d.gives(pick.z).includes(z)) return; pick.paid.tributes = [z]; return power(pick.z, true); }
  if (pick?.mode === 'dock') return goals().own.includes(z) ? act({ a: 'dock', id: pick.id, z }) : undefined;
  if (pick?.mode === 'strike') { if (thin_.includes(z)) return; pick = null; }
  if (pick?.mode) { if (!goals().own.includes(z)) return; return pick.card && d.aims(pick.card) ? act({ a: 'play', id: pick.card.id, z }) : aimed(z + 5); }
  pick = pick?.z === z ? null : { z }; draw();
}
// Something was chosen for the card or the power, numbered as in Duel.marks.
const aimed = (at) => (pick.card ? act({ a: 'play', id: pick.card.id, at }) : act({ a: 'power', z: pick.z, ...pick.paid, at }));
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
// The end of the turn. While one of yours could still strike and lose nothing by it, or the ace waits and his price is there, the button asks once; more than six cards do not stay in the hand.
function endTurn() {
  if (!mine()) return; const ace = !asking && !fast && hail_(), l = asking || fast ? [] : [0, 1, 2, 3, 4].filter((z) => d.canAttack(z) && (d.direct(z) || prey().some((t) => { const f = d.forecast(z, t); return free(f) && (f.foe < 0 || f.theirs.length > 0); })));
  if (l.length || ace) { look = pick = null; asking = l; clearTimeout(calm_); calm_ = setTimeout(unask, 3000); return draw(); } unask();
  const over = d.me.hand.length - RULES.most; if (over <= 0) return act({ a: 'finish' });
  look = null; pick = { mode: 'away', ids: [], over }; draw();
}
// ---- the one button, always in the same place. A square: it ends the turn, white when nothing is left to do or when it asks; a flat tab at the edge: the other one plays, or waits for you.
let asking = null, calm_ = 0, locked = 0; // asking: the zones of those who could still strike; locked: until then no tap counts, because the button has just changed under the finger
const unask = () => { clearTimeout(calm_); if (!asking) return; asking = null; if (!d) return; button_(); rings(); settle(); };
let form = {}, steps = []; // form: what the button is just now; steps: from square to tab and back it changes its shape a quarter of a second after the tap and its word in the middle of that
function button_() {
  const b = $('end'), who_ = them(), foe = who_.length > 7 ? `${who_.slice(0, 6)}\u2026` : who_; /* a long name does not fit on the button */ b.disabled = !mine();
  const [as, say] = chance ? ['waits', `${foe} waits`] : (plays ?? d.player) !== ME ? ['rival', `${foe}\u2019s turn`] : asking ? ['ask', 'End turn?'] : [mine() ? (moves() ? 'can' : 'left') : ['can', 'left'].includes(form.as) ? form.as : 'can', 'End turn'], flat = ['waits', 'rival'].includes(as); // while your move is shown it stays as it was
  if (form.as === as && form.say === say) return; const turns = form.as && form.flat !== flat && !fast && !opens; if (form.as && (form.say !== say || form.flat !== flat)) locked = performance.now() + (turns ? 550 : 400) * Math.min(1, pace);
  form = { as, say, flat }; b.title = say; b.setAttribute('aria-label', say); steps.forEach(clearTimeout); steps = [];
  const look_ = () => { b.dataset.as = as; b.classList.toggle('pane', as === 'can'); }, word = () => { b.firstChild.textContent = say; }, T = (ms) => (ms * pace) / set.speed; if (!turns) { look_(); return word(); }
  steps = [setTimeout(look_, T(250)), setTimeout(word, T(400))]; b.firstChild.animate([{ opacity: 1 }, { opacity: 0, offset: 0.5 }, { opacity: 1 }], { duration: T(260), delay: T(270) });
}
$('end').onclick = () => { if (d && performance.now() >= locked) endTurn(); };
let awake = 0; // for a moment the end page takes no tap for a new duel: it may have been meant for the end of the turn
$('again').onclick = () => { if (!fast && performance.now() < awake) return; if (pal) { if (!link) { choose(); return invite(); } wish[0] = true; link.send({ a: 'again' }); return offer(); } const n = $('again').dataset.next; begin(names[ME], decks[n] ? n : names[1 - ME], undefined, 0, !!n); };
addEventListener('pointerdown', (e) => { if (asking && !e.target.closest?.('#end')) unask(); if (pick?.sure && !e.target.closest?.(`:is(#acts,#drawer) [data-act=${pick.sure}]`)) unsure(); }, true); // a tap anywhere else: not yet
function tapRival(z) {
  if (mine() && pick?.mode && pick.mode !== 'call') { if (goals().foe.includes(z)) pick.mode === 'strike' ? hit_(z) : aimed(z); return; } // without the button before it, a touch only tells about him
  // Reading the one forecast target should leave the chosen attacker in place.
  // Attack still needs the named move or a deliberate drag.
  const m = d.side[1 - ME].field[z];
  if (mine() && pick?.z !== undefined && !pick.mode && m && !m.hidden && d.canAttack(pick.z) && lone(pick.z) === z) {
    return enlarge(...body(1 - ME, m));
  }
  see({ p: 1 - ME, z });
}
function summon(c, hidden, to = pick?.to) {
  hidden ||= !d.openly(c); // dragged onto the table while only setting is allowed
  if (!needs(c)) return act({ a: 'summon', id: c.id, hidden, tributes: [], to });
  const give = pick?.give ?? [], name = hidden ? 'Set' : 'Summon'; if (!d.pays(c, give)) return draw();
  if (pick.sure !== name && poor_(c, to === undefined ? give : give.filter((z) => z !== to))) { pick.sure = name; pick.to = to; clearTimeout(sure_); sure_ = setTimeout(unsure, 3000); return draw(); } // whoever it was let go over is meant
  clearTimeout(sure_); act({ a: 'summon', id: c.id, hidden, tributes: give, to: to ?? give[0] });
}
function playSpell(c) {
  if (d.brings(c.kind)) { look = null; pick = tappedCard(c); return draw(); }
  const l = d.marks(c); if (d.aims(c) || l?.length > 1) { pick = { id: c.id, card: c, mode: 'aim' }; return draw(); }
  act({ a: 'play', id: c.id, ...(l ? { at: l[0] } : {}) });
}
const attack = (z, t) => act({ a: 'attack', z, t });

// Whoever was touched while the last move was still being shown is the one you want to go on with: he is chosen as soon as you are free to act.
function meant() {
  if (!mine() || look?.p !== ME) return; const { z, card } = look;
  if (card ? d.me.hand.includes(card) : z !== undefined && Object.keys(look).length === 2 && d.me.field[z]) { look = null; pick = card ? tappedCard(card) : { z }; }
}
async function act(move) {
  if (busy || d.winner !== null || d.player !== ME) return;
  if (gone) return lost(gone);
  unask(); busy = true;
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
  look = null; if (body_.contains('calls')) fan(); tell();
  for (const b of document.querySelectorAll('#mat button,#top')) { b.classList.remove('aim', 'can', 'over'); b.removeAttribute('aria-pressed'); if (b.dataset.land) b.replaceWith(el('div')); }
  for (const b of held.values()) b.setAttribute('aria-pressed', false); button_(); place();
}
// A card that was set may answer a blow or an arrival. Its owner decides and the duel waits. False: the duel was left meanwhile.
let chance = null; // { when, z, t, may, i: the card looked at, ok(zone or null) }
const decide = () => new Promise((ok) => { ready_(false); chance = { ...d.ask, i: d.ask.may[0], pay: false, ok: (z, id) => { chance = null; $('banner').replaceChildren(); world.sink(false); if (z === null) draw(); ok([z, id]); } }; if (chance.kind) { const f = spellFace(chance.kind, 1 - ME), c = { p: 1 - ME, card: { type: 'spell', kind: chance.kind } }; f.onclick = () => see(c); $('banner').replaceChildren(f); } else if (chance.when === 'fall' && felled) { const f = face(felled, 1 - ME), c = { p: 1 - ME, card: felled }; f.onclick = () => see(c); $('banner').replaceChildren(f); } draw(); }); // the card in question, or whoever felled your hero, stays in sight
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
  while (!inbox.length) { if (link?.next) { const ev = link.next(d); if (ev) return ev; } /* a match with friends: the book has the moves, or the computer took his seat */ if (gone) return lost(gone), null; await new Promise((ok) => setTimeout(ok, 60)); if (g !== game) return null; }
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
    if (pal) { ev = await theirs(g); if (!ev) return; } else { await pause(380); for (let i = 0; look && !fast && i < 200; i++) await new Promise((ok) => setTimeout(ok, 60)); if (g !== game) return; /* the computer waits while you read a card, up to 12 s */ const next = think(d, royale?.duel?.tricks ?? (set.foe === 'full' ? undefined : set.foe === 'easy' ? 6 : 11 + beaten().length)); ev = next ? next() : d.finish(); /* each rival of the tour knows one more trick than the last */ }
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
// Does this card of the rival cost you a monster, or turn one of yours face-down? Then it comes large every time, the first time a second longer, and a tap goes on.
const costly = (e, rest) => {
  if (e.p === ME) return false; const end = rest.findIndex((x) => ['spell', 'snare', 'effect', 'style', 'turn', 'battle', 'stopped'].includes(x.e));
  return rest.slice(0, end < 0 ? rest.length : end).some((x) => x.p === ME && ((x.e === 'destroy' && !['battle', 'tribute', 'fuse', 'split', 'form'].includes(x.why)) || (x.e === 'position' && x.hidden)));
};
async function hold(node, ms) { // a card that a tap sends away: a whole tap, not a finger that was down already
  const b = $('banner'), tapped = new Promise((ok) => { b.onpointerdown = () => { b.onpointerup = ok; }; }); b.replaceChildren(node); b.classList.add('holds');
  try { await Promise.race([pause(ms), tapped]); } finally { b.onpointerdown = b.onpointerup = null; b.classList.remove('holds'); if (node.parentNode === b) b.replaceChildren(); }
}
async function play(events) {
  const g = game, on = async (x) => { const y = await x; if (g !== game) throw LEFT; return y; }, wait = (ms) => on(pause(ms)), banner = (e, ms) => on(card(e, ms)), held_ = (e, ms, met) => on(hold(e, met ? ms : ms + 1000)), met_ = (key, p) => seen.has(`${key}#${p}`); /* met_: this player has shown it in this duel before */; let by = '', cause = '', cast = ''; // by: the spell or effect at work; cast: only if it is a spell (those have a body of their own on the field); cause: the card that was shown last
  log.note(events); if (!$('log').hidden) lines(true); if (events.length) { told_(0); told_(1); }
  for (let i = 0; i < events.length; i++) {
    const e = events[i], rest = ahead = events.slice(i + 1);
    if (world.mode === 'close' && !fast && !e.fuse && !['battle', 'life', 'destroy', 'effect', 'win'].includes(e.e)) world.home(); // it was still waiting for another blow
    if (e.kind && ['spell', 'snare', 'style'].includes(e.e)) cause = e.kind; else if (e.e === 'effect') cause = e.slug; else if (e.e === 'turn' || e.e === 'battle') cause = '';
    if (e.e === 'spell' || e.e === 'snare') by = cast = e.kind; else if (e.e === 'effect') { by = EFFECTS[e.slug].deed; cast = ''; } else if (e.e === 'battle' || e.e === 'turn' || e.e === 'style') by = cast = '';
    const act = fast ? null : e.e === 'destroy' && !['battle', 'tribute', 'return'].includes(e.why) ? { smite: 'star', kill: 'star', mirror: 'mirror', pit: 'maw', avenge: 'maw' }[by] ?? (e.why === 'ambush' ? 'mirror' : null) : e.e === 'life' && e.by < 0 && by === 'burn' ? 'cinders' : e.e === 'life' && e.by > 0 && ['mend', 'heal'].includes(by) ? 'bloom' : e.e === 'gale' ? (e.n === 1 ? 'needle' : 'storm') : e.e === 'hush' || e.e === 'tire' || (e.e === 'position' && e.hidden) ? 'hush' : e.e === 'boost' && set.cam !== 'board' ? (e.by < 0 ? 'sap' : 'arm') : e.e === 'draw' && cast === 'draw' && world.body?.('draw') ? 'vault' : e.e === 'rise' && cast === 'revive' && world.body?.('revive') ? 'gate' : null;
    if (act) { sound.play({ star: 'fire', cinders: 'fire', mirror: 'light', maw: 'dark', bloom: 'light', storm: 'wind', needle: 'bolt', hush: 'dark', arm: 'light', sap: 'dark', vault: 'light', gate: 'light' }[act], { gain: act === 'arm' ? 0.5 : 0.8 }); await on(world.cast(act, s(e.p), ['star', 'mirror', 'maw'].includes(act) || ['tire', 'position', 'boost', 'rise'].includes(e.e) ? e.z : act === 'needle' ? e.at[0] : undefined, cast)); if (act === 'vault') cast = ''; if (act === 'star') sound.play('hit_heavy'); }
    heard(e, rest);
    if (e.e === 'turn') { draw(); await wait(550); } // the change itself: turn_
    if (e.form) { // the hero himself rises as light and comes down in his other form
      const key = `${e.slug}${e.p}!`; if (!fast) { if (e.p !== ME) await banner(monsterCard(d.cards[e.slug]), told(e.slug, e.p) ? 450 : 850); plate(0, null); plate(1, null); sound.play('fuse', { gain: 0.7 }); const f = e.form; await on(world.fuse(s(e.p), [e.z], e.z, () => { delete e.form; ahead = [e, ...rest]; was[e.p][e.z] = null; draw(); ahead = rest; e.form = f; }, set.cam === 'film' || (set.cam === 'smart' && !seen.has(key)))); }
    }
    if (e.wind) { if (fast) draw(); else await on(world.feed(s(e.p), e.z ?? d.cards[e.card.slug], () => { ahead = rest; draw(); })); continue; } // a gear flies into the clock
    if (pays(e)) { // from the table they rise themselves, from the hand they come as cards, and all meet where the new one will stand
      const two = events.filter(pays), to = events.find((x) => x.fuse); if (two[0] !== e || fast) { draw(); continue; } if (e.stay) { draw(); await wait(350); } // who stays turns to its new place first
      if (to.p !== ME) await banner(monsterCard(d.cards[to.slug]), 1300); plate(0, null); plate(1, null); sound.play('fuse'); await on(world.fuse(s(to.p), two.map((x) => x.z ?? (x.e === 'offer' ? { ...d.cards[x.slug], yard: s(x.p) } : d.cards[x.card.slug])), to.z, (came) => { if (came) { events = events.filter((x, k) => k <= i || !pays(x)); /* all of that has been seen */ if (!d.side[to.p].field[to.z]) was[to.p][to.z] = { id: `${to.slug} ${d.turn}`, slug: to.slug, pos: 'atk', hidden: false }; } ahead = ahead.filter((x) => (x.part && !came) || (!pays(x) && !(came && x === to))); draw(); }, set.cam !== 'board', d.cards[to.slug])); continue;
    }
    if (e.air && !fast) { // the birds that were up in the air come down as one
      if (e.p !== ME) await banner(monsterCard(d.cards[e.slug]), 900); plate(0, null); plate(1, null); enters(e.p, d.cards[e.slug]); await on(world.fuse(s(e.p), [], e.z, () => { ahead = rest; draw(); }, set.cam !== 'board', d.cards[e.slug])); if (world.mode === 'close') { plate(e.p, d.cards[e.slug]); await on(world.present(s(e.p), e.z)); plate(e.p, null); } if (world.mode === 'close') world.home(); continue;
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
      const dear = !fast && costly(e, rest), met = e.e === 'snare' ? told(`trap ${e.kind}`, e.p) : met_(e.kind, e.p), large = e.e === 'snare' || (e.p !== ME && !told(e.kind, e.p)) || dear; // a trap is always worth a look
      await (dear ? held_ : banner)(large ? spellFace(e.kind, e.p) : slim(e.p, spellName(e.kind, e.p)), large ? 1200 : e.p === ME ? 300 : 550, met);
    }
    if (e.e === 'land') { // nobody has stopped it
      draw(); if (e.kind === 'field') { sound.music(names[e.p]); await on(there(names[e.p])); } else await wait(450);
    }
    if (e.e === 'stopped') { draw(); const f = el('div', 'cut'); f.append(spellFace(e.kind, e.p)); await banner(f, 1000); }
    if (e.e === 'style') { world.relic?.(e.p); const again = told('style', e.p); if (!fast && costly(e, rest)) await held_(e.kind ? spellFace(e.kind, e.p) : styleSign(e.p), 1200, again); else if (again) { card(slim(e.p, STYLES[names[e.p]].name), 600); await wait(200); } else await banner(e.kind ? spellFace(e.kind, e.p) : styleSign(e.p), 800); }
    if (e.e === 'effect') { draw(); if (!fast) world.power(s(e.p), e.z); const dear = !fast && costly(e, rest), met = met_(e.slug, e.p), large = (e.p !== ME && !told(e.slug, e.p)) || dear; if (!(NEW && rest[0]?.e === 'bell')) await (dear ? held_ : banner)(large ? monsterCard(d.cards[e.slug]) : slim(e.p, d.cards[e.slug].name), large ? 1200 : e.p === ME ? 300 : 500, met); }
    if (e.e === 'tire') { draw(); for (const b of $('f' + s(e.p)).children) if (+b.dataset.z === e.z) b.classList.add('shrink'); await wait(420); }
    if (e.e === 'drop') { draw(); if (e.own || fast) await wait(220); else await banner(face(e.card, e.p), 600); } // what somebody puts away itself just goes to the graveyard: held up it looked as if it were played
    if (e.e === 'draw' && e.help && !fast) { card(slim(e.p, 'No monster', el('span', '', '+1 card')), 900); await wait(300); } // whoever begins a turn on an empty table
    if (e.e === 'coin') await banner(el('span', 'style', e.heads ? 'Heads' : 'Tails'), 700);
    if (e.e === 'boost') { draw(); for (const b of $('f' + s(e.p)).children) if (b.dataset.z && (e.z === undefined || +b.dataset.z === e.z)) b.classList.add(e.by < 0 ? 'shrink' : 'grow'); await wait(420); }
    if (e.e === 'feud') { if (!fast) world.power(s(e.p), e.z); voice(e.p, 'swing'); await wait(260); voice(e.p, 'hit_heavy'); for (const b of $('f' + s(e.p)).children) if (+b.dataset.z === e.target) b.classList.add('shrink'); await wait(380); } // one of its own strikes it
    if (e.e === 'count') { const more = e.now > counted[e.p]; counted[e.p] = e.now; hour(e.p); if (!fast && !e.out && more && !(rest[0]?.e === 'style' && rest[0].p === e.p)) world.relic(e.p); await wait(e.out ? 60 : fast ? 300 : events.slice(i + 1).find((x) => ['bell', 'count'].includes(x.e))?.e === 'bell' ? (NEW ? 350 : 700) : 450); } // its thing on the table says it; before the great moment one sees that all of it is lit
    if (e.e === 'bell') { sound.play('seal_1', { gain: 1, rate: 0.55 }); if (fast) await wait(500); else { const rung = world.cast('bell', s(1 - e.p)); if (NEW) await wait(550); else await on(rung); } } // it rings on while they fall // the great moment of the clock
    if (e.e === 'wrap') { draw(); await wait(fast ? 200 : 700); }
    if (e.e === 'hush' && e.p === ME) ban = events.slice(0, i).findLast((x) => x.e === 'spell' && x.p !== ME && x.kind); if (ban && e.e === 'hush' && e.p === ME) ban = { type: 'spell', kind: ban.kind };
    if (e.e === 'gale' || e.e === 'hush') { draw(); await wait(300); }
    if (e.ground) { const q = names[d.side[1 - e.p].ground ? 1 - e.p : ME], land = !d.side[1 - e.p].ground && royale?.duel?.arena; if (land) { if (arena !== land) await on(there(land)); } else if (arena !== q) { sound.music(q); await on(there(q)); } } // the duel moves to the ground that is left
    if (e.e === 'battle') { await on(battle(e, rest)); for (const x of rest) if (x.e === 'destroy' && x.why === 'battle') was[x.p][x.z] = null; } // they fell with the blow
    if (e.tide && !fast && !e.swum) { const l = events.filter((x) => x.tide); for (const x of l) x.swum = true; await on(Promise.all(l.map((x, i) => world.dive(s(x.p), x.z, d.cards[x.slug], i * 0.22)))); }
    if (e.e === 'dock' || e.e === 'shed') { draw(); spot(e.p, e.z)?.classList.add(e.e === 'dock' ? 'grow' : 'shrink'); await wait(e.e === 'dock' && !fast ? 1050 : 380); }
    if (e.e === 'soar') { if (!fast) await on(world.soar(s(e.p), e.z)); draw(); await wait(80); }
    if (e.e === 'alight') { draw(); await wait(fast ? 200 : 950); }
    if (e.e === 'aim') { draw(); await wait(450); }
    if (e.e === 'shot') { if (!fast) await on(world.shoot(s(e.p), e.z, s(1 - e.p), e.t)); }
    if (e.e === 'destroy' && e.why === 'tribute' && !fast) { glide(e, rest); draw(); await wait(rest[0]?.e === 'destroy' && rest[0].why === 'tribute' ? 120 : 420); }
    else if (e.e === 'destroy') { draw(); await wait(e.tide ? 40 : { battle: 120, tribute: 250 }[e.why] ?? (rest[0]?.e === 'rise' ? 250 : rest[0]?.e === 'destroy' ? 160 : 600)); } // several in a row fall together
    if (e.e === 'life') {
      const why = !e.told && e.src && (e.src.slug ?? e.src.kind); if (why && why !== cause && !fast) { cause = why; const { p, slug, kind } = e.src; if (told(`life ${why}`, p)) { card(slim(p, slug ? d.cards[slug].name : spellName(kind, p)), 900); await wait(200); } else await banner(slug ? monsterCard(d.cards[slug]) : spellFace(kind, p), 850); } // which card costs or brings it
      if (!e.told) { sum_(e); await wait(rest[0]?.e === 'win' ? 1000 : 500); } // told: with the blow itself
    }
    if (e.e === 'win') { // the plates say it first: whoever is beaten turns grey, the white ring lies round the winner, and there is no turn to end any more
      draw(); ended(e.p); if (!fast) await wait(600);
      const f = d.side[e.p].field, z = f.reduce((b, m, i) => (m && !m.hidden && (b < 0 || d.cards[m.slug].atk > d.cards[f[b].slug].atk) ? i : b), -1);
      plate(0, null); plate(1, null); if (fast || z < 0 || !(await on(world.triumph(s(e.p), z)))) await wait(700); over(e.p, e.why);
    }
  }
  draw();
}
// Whoever is given up: his face goes from where he stood to the graveyard, or into the new one who keeps him.
function glide(e, rest) {
  const from = spot(e.p, e.z), new_ = e.kept && rest.find((x) => x.e === 'summon' && x.p === e.p), to = new_ ? spot(e.p, new_.z) : document.querySelector(`.yard[data-p="${s(e.p)}"]`); if (!from || !to || document.hidden || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const [[x, y], [X, Y]] = [from, to].map(mid), f = round_(d.cards[e.slug], 'soul'); $('table').append(f); const at = (a, b) => `translate(${a - 15}px,${b - 15}px)`; f.animate([{ transform: at(x, y) }, { transform: `${at((x + X) / 2, Math.min(y, Y) - 24)} scale(1.12)`, offset: 0.5 }, { transform: at(X, Y) }], { duration: 420 / set.speed, easing: 'cubic-bezier(.4,.1,.4,1)', fill: 'both' }).finished.then(() => f.remove(), () => f.remove());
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
  if (e.e === 'dock') voice(e.p, 'equip', { gain: 0.8, delay: fast ? 0 : 0.85 / set.speed }); if (e.e === 'shed') voice(e.p, 'swing', { gain: 0.6 }); if (e.e === 'soar' || e.e === 'alight') voice(e.p, 'wind', { gain: 0.6, rate: e.e === 'soar' ? 1.1 : 0.9 }); if (e.e === 'aim') voice(e.p, 'pick', { gain: 0.7, rate: 0.8 }); if (e.e === 'shot') voice(e.p, 'bolt', { gain: 0.8 }); if (e.e === 'wrap') voice(e.p, 'soul', { gain: 0.7 }); if (e.tide) voice(e.p, 'water', { gain: 0.6 });
  if (e.e === 'gale') voice(e.p, 'wind');
  if (e.e === 'hush' || e.e === 'tire' || e.e === 'drop') voice(e.p, 'dark', { gain: 0.8 });
  if (e.e === 'coin') voice(e.p, 'pick');
  if (e.e === 'count' && !e.out) voice(e.p, 'tap', { gain: 0.8, rate: 0.9 + 0.03 * (e.now ?? 0) });
  if (e.e === 'destroy' && !['return', 'fuse', ...(fast ? [] : ['battle'])].includes(e.why)) voice(e.p, 'fall', { gain: e.why === 'tribute' ? 0.6 : 1 });
  if (e.e === 'life' && !e.heard) voice(e.p, e.by < 0 ? 'life' : 'heal'); // heard: with the blow
  if (e.e === 'life') tense();
  if (e.e === 'win') { sound.tension(false); sound.music(null); sound.play(e.p === ME ? 'win' : 'lose', { delay: 0.4 }); }
}
// What a deck's rule does: its emblem and its name.
function styleSign(p) { const e = el('span', 'style'), i = el('i'); i.style.backgroundImage = emblem(names[p]); e.append(i, el('b', '', STYLES[names[p]].name)); return e; }
async function card(node, ms) { $('banner').replaceChildren(node); await pause(ms); if (node.parentNode === $('banner')) $('banner').replaceChildren(); }
const plate = (p, c, n) => { const v = $('vs' + s(p)); v.replaceChildren(); if (!c) return; const lv = el('span', 'lv'); lv.style.setProperty('--n', c.level); v.classList.toggle('gold', !!c.extra); v.append(short(c), n !== undefined ? el('strong', '', pt(n)) : NEW ? worth_(c) : lv); };
const worth_ = (c) => { const e = el('span', 'worth'); e.append(...[['atk', c.atk], ['def', c.defense]].map(([k, x]) => sign_(el('i', `foot ${k}`, pt(x)), k))); return e; };
// Life that is lost or won is one number on every camera. at: where the blow landed; there it stands for a moment, glides to the plate of whoever it concerns, and while it rests beside it the plate counts. Without a blow it begins at the plate. Afterwards it stays there, small, until the next move.
const sums = [null, null], soft = matchMedia('(prefers-reduced-motion:reduce)');
function told_(p) { const x = sums[p]; if (!x) return; if (x.runs) { x.gone = true; return; } x.b.remove(); sums[p] = null; } // a new move begins: what is still counted goes when it is done
function sum_(e, at) {
  const p = e.p, box = plate_(p), from = e.now ? e.now - e.by : Math.min(-e.by, +$('life' + s(p)).textContent || -e.by), all = Math.abs(e.now - from); e.told = true; /* the last blow is mostly harder than the life that was left: the plate counts from what stood there */ if (sums[p]) { sums[p].runs = false; sums[p].b.remove(); }
  const b = el('b', e.by < 0 ? 'tally' : 'tally won', `${e.by < 0 ? '−' : '+'}${pt(Math.abs(e.by))}`), x = sums[p] = { b, runs: true }; box.append(b); will(p); world.toll(s(p), e.now, full_(p));
  if (fast) { x.runs = false; return life(p, e.now); }
  life(p, from); box.classList.add('counts'); const k = innerWidth > 1000 && innerHeight > 560 ? 1.37 : 1, r = b.getBoundingClientRect(), big = (38 * k) / parseFloat(getComputedStyle(b).fontSize), way = !!at && !soft.matches, T = (ms) => ms / set.speed;
  if (way) { const w = r.width * big / 2 + 10, X = Math.max(w, Math.min(innerWidth - w, at[0])), Y = Math.max(innerHeight * 0.2, Math.min(innerHeight * 0.74, at[1])), there = `translate(${(X - r.x - r.width / 2).toFixed(1)}px,${(Y - r.y - r.height / 2).toFixed(1)}px) scale(${big.toFixed(2)})`; b.animate([{ transform: there, opacity: 0, offset: 0 }, { transform: there, opacity: 1, offset: 0.14 }, { transform: there, opacity: 1, offset: 0.53, easing: 'cubic-bezier(.45,0,.2,1)' }, { transform: 'none', opacity: 1, offset: 1 }], { duration: T(850), fill: 'backwards' }); }
  const start = performance.now() + T(way ? 850 : 200); // from here on the plate counts, in hundreds
  const run = () => { if (sums[p] !== x || !x.runs) return; const t = Math.max(0, Math.min(1, (performance.now() - start) / T(700))), n = t < 1 ? from + Math.sign(e.by) * Math.floor(all * t / 100) * 100 : e.now; if (n !== x.n) { x.n = n; $('life' + s(p)).textContent = pt(n); box.classList.toggle('low', n <= 2000); }
    if (t < 1) requestAnimationFrame(run); else setTimeout(() => { if (sums[p] !== x) return; x.runs = false; box.classList.remove('counts'); if (x.gone) told_(p); }, T(450)); }; run();
}
const uncount = () => { for (const p of [0, 1]) { if (sums[p]) sums[p].runs = false; told_(p); $(p ? 'top' : 'low').classList.remove('counts'); } }; // the duel is left or begun anew: no number of the old one runs on
async function arrive(e, close) {
  if (fast) return;
  const c = d.cards[e.slug]; let here = true; const late = NEW && close && c.level >= 7, name = () => here && plate(e.p, c); if (close) { plate(e.p, late ? null : c); plate(1 - e.p, null); } // the new look: his name comes when he can be seen, not over the empty card
  await world.present(s(e.p), e.z, close, () => { enters(e.p, c); if (late) { if (world.told(s(e.p), e.z)) name(); else pause(600).then(name); } }); here = false; if (!close) await pause(150);
}
async function battle(e, rest) {
  const g = game, a = d.cards[e.slug], t = e.foe && d.cards[e.foe];
  if (fast) { await card(el('span', '', e.direct ? `${pt(e.atk)}` : `${pt(e.atk)} : ${pt(e.against)}`), 900); return; }
  const close = worth(e, rest), fall = rest.filter((x) => x.e === 'destroy' && x.why === 'battle').map((x) => (x.p === e.p ? 'a' : 'b')), loss = rest.find((x) => x.blow);
  const hidden = t && world.field[s(1 - e.p)][e.target]?.hidden; if (hidden) { voice(1 - e.p, 'turn'); await reveal(e); }
  const mine_ = e.p === ME ? e.foe : e.slug; if (mine_) felled = { type: 'monster', slug: mine_ };
  plate(e.p, a, e.atk); plate(1 - e.p, t, e.against); if (t && e.pos === 'def' && loss && loss.p !== e.p) $('vs' + s(e.p)).append(el('span', 'way', 'Pierce'));
  const end = fall.includes('b'), harm = loss ? -loss.by : 0, weight = Math.min(1, harm / 2800), big = end || a.level >= 7 || (!t && harm >= 1000), own = element(e.p, a), force = { gain: Math.max(end ? 0.75 : 0, 0.6 + 0.4 * weight), rate: 1.12 - 0.2 * weight }; // the harder, the louder and deeper
  const onAct = (hit) => { voice(e.p, 'swing', { delay: Math.max(0, hit - 0.15) / set.speed, rate: 0.95 + Math.random() * 0.1 }); if (own) voice(e.p, own, { delay: Math.max(0, hit - 0.1) / set.speed, gain: a.range === 'melee' ? 0.6 : 1 }); };
  const final = loss && loss.now <= 0; const blow = () => { voice(1 - e.p, big ? 'hit_heavy' : 'hit_light', force); if (t && !end) voice(1 - e.p, 'guard'); else if (t && e.pos === 'def' && loss) voice(1 - e.p, 'pierce'); };
  await world.fight([s(e.p), e.z], t ? [s(1 - e.p), e.target] : null, { fall, close, final, onAct, harm, crest: t ? undefined : emblemOf(names[1 - e.p]), onFall: (x) => voice(x === 'a' ? e.p : 1 - e.p, 'fall'), linger: e.p !== ME && !rest.some((x) => x.e === 'win'), onHit: (at) => { if (g !== game) return; blow(); if (final) { sound.tension(false); sound.music(null); } if (loss) { loss.heard = true; voice(loss.p, 'life', { gain: 0.6 + 0.4 * weight, delay: 0.06 }); plate(loss.p, null); sum_(loss, at); } } });
}
// A face-down monster turns over before the blow lands.
async function reveal(e) {
  const p = s(1 - e.p), z = e.target, side = [0, 1].map((q) => ({ field: world.field[q].map((x) => x && { id: x.id, slug: x.info.slug, pos: x.pos, hidden: q === p && x.z === z ? false : x.hidden }), back: (ME ? [d.side[1], d.side[0]] : d.side)[q].back }));
  side[p].field[z].slug = e.foe; world.sync({ side, cards: d.cards }); await world.present(p, z, false, () => enters(1 - e.p, d.cards[e.foe]));
}
$('skip').onclick = skip;

// ------------------------------------------------------------ start and end
function over(winner, why) {
  if (royale?.duel) { $('pile').hidden = $('meet').hidden = true; lobby.off(); /* the duel ended while its entrance was still there */ { const g = game; if (!fast) setTimeout(() => { if (g === game) world.stop(); }, 900); } return royale.duel.over(winner === ME, why); }
  const won = winner === ME, foe = names[1 - ME], fresh = won && !pal && score(), to = won && !pal ? lobby.road.next(names[ME]) : ''; $('pile').hidden = true;
  const best = d.side[winner].field.reduce((b, m, i, l) => (m && !m.hidden && (b < 0 || d.cards[m.slug].atk > d.cards[l[b].slug].atk) ? i : b), -1), at = best < 0 ? null : $('f' + s(winner)).children[best]?.getBoundingClientRect();
  lobby.result({ won, mine: names[ME], foe, pal, at, fresh, next: to, hero: hero_(winner), why: why === 'deck' ? (won ? `${pal ? 'Your friend' : 'The rival'} had no card left to draw.` : 'You had no card left to draw.') : won ? '' : fell_() });
  { const g = game, still = () => g === game && !$('over').hidden; setTimeout(() => { if (still()) sound.music('home'); }, 5600); if (!fast) setTimeout(() => { if (still()) world.stop(); }, 900); } // no dead silence after the theme; and nobody sees the table any more
  awake = performance.now() + 800 * Math.min(1, pace); $('again').dataset.next = to; lobby.lead($('again'), to ? 'Next rival' : 'Rematch', to || foe); offer(); $('again').focus({ preventScroll: true });
}
// The monster of the duel: whoever struck the last blow for this side, else the greatest it had on the table, else (none) that of its deck.
const hero_ = (p) => log.rows.findLast((r) => r.t === 'battle' && r.p === p && r.out.some((o) => o.k === 'life' && o.p !== p && o.n < 0))?.a?.slug ?? d.side[p].field.filter(Boolean).map((m) => d.cards[m.slug]).sort((a, b) => b.level - a.level)[0]?.slug;
// Why it was lost, in one line: what took the last of the life.
function fell_() {
  const r = log.rows.findLast((x) => x.t !== 'win' && x.out.some((o) => o.k === 'life' && o.p === ME && o.n < 0)); if (!r) return 'You have no life left.';
  const n = pt(-r.out.findLast((o) => o.k === 'life' && o.p === ME).n), who = r.a?.slug ? short(d.cards[r.a.slug]) : r.a?.kind ? spellName(r.a.kind, r.p) : ''; return !who ? `The last blow took ${n}.` : r.t === 'battle' && r.p !== ME ? `${who} ${r.direct ? 'got through' : 'broke through'} with ${n}.` : `${who} cost you ${n}.`;
}
// Friends: the next duel begins as soon as both have asked for it. Its seed follows from the last one, so both devices know it.
let wish = [false, false]; // mine, the friend's
function offer() {
  const b = $('again'); if (pal && gone) { $('why').textContent = gone; $('why').hidden = false; } b.disabled = pal && !!link && wish[0]; b.classList.toggle('lit', pal && wish[1] && !wish[0]); if (pal) lobby.lead(b, !link ? 'New link' : wish[0] ? 'Waiting' : 'Rematch', link ? names[1 - ME] : '');
  if (pal && link && d.winner !== null && wish[0] && wish[1]) { const seed = (Math.imul(d.seed, 48271) + 11) >>> 1; link.fresh(seed); begin(names[ME], names[1 - ME], seed, ME); }
}

const whole = (n) => buildDeck([...decks[n], ...fused[n]], n);
const them = () => (pal ? link?.name || 'Friend' : 'Rival'); // a friend in a match of eight has a name
const minds = () => { d.choice = true; d.minds = pal ? ['ask', 'ask'] : ME ? [reply, 'ask'] : ['ask', reply]; }; // who is asked, and who decides by itself
function begin(mine, theirs, seed, me = 0, greet = false, moves = null) { // moves: what was played before the page was loaded again
  uncount(); ink.clear(); game++; ready_(false); used(); prize = null; chance = null; ahead = []; was = [[], []]; ME = me; names = me ? [theirs, mine] : [mine, theirs]; pick = null; seen = new Set(); busy = false; inbox = []; gone = ''; pal = !!link && link.pal !== false; if (pal) asked = ''; wish = [false, false]; asking = null; $('again').disabled = false; $('again').classList.remove('lit');
  seed ??= Math.floor(Math.random() * 2 ** 31); d = new Duel(cards, whole(names[0]), whole(names[1]), seed, names); d.seed = seed; minds(); royale?.duel?.tune?.(d);
  log.start(); const first = d.begin(); log.note([{ e: 'turn', p: d.player }, ...(Array.isArray(first) ? first.filter((e) => e.e !== 'turn') : [])]); arena = royale?.duel?.arena ?? names[ME]; let end = null; // you play on the home ground of your own deck
  if (link?.replay ? !link.replay(d, (ev) => { log.note(ev); end = ev.find((e) => e.e === 'win') ?? end; }) : moves && !net.replay(d, moves, (ev) => { log.note(ev); end = ev.find((e) => e.e === 'win') ?? end; })) return lost('The two duels no longer match.');
  open(greet); if (end) { if (moves) for (const p of [0, 1]) wish[p === ME ? 0 : 1] = moves[p].some(([m]) => m.a === 'again'); over(end.p, end.why); }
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
  for (const x of [...beasts, ...spells.map(([kind, deck]) => ({ kind, deck }))]) { const o = overOf(x); if (o) l.push({ url: o.src, pic: true, size: 3e4 }); } // what goes over the frame
  for (const n of new Set(names)) l.push({ url: `assets/props/relic_${fileOf(n)}.glb`, plain: true, size: 15e4 }, { url: `assets/graves/${fileOf(n)}.glb`, plain: true, size: 2e5 });
  return l;
}
// While somebody looks at the start page the two decks that will meet are brought already: then the duel begins at once.
let larder = 0;
function lay_in() {
  clearTimeout(larder); if (navigator.connection?.saveData || !decks[lobby.deck]) return; const a = lobby.deck, b = (asked ? caller?.deck : lobby.rival) ?? a, still = () => document.body.classList.contains('choosing') && a === lobby.deck && b === ((asked ? caller?.deck : lobby.rival) ?? a);
  larder = setTimeout(() => { if (still()) lay_by([a, b], still, soil(place_(a))); }, 2500);
}
const lay_by = (l, still, more = []) => stock([...more, ...[...new Set(l)].filter((n) => decks[n]).flatMap((n) => [...decks[n], ...fused[n]]).map((c) => ({ url: `${BASE}${c.slug}/${c.web}`, mark: c.mark, size: c.bytes ?? 1e6 }))], still);
// The same while somebody looks at the lands of the match: his own deck first, the rival he stays with after it.
function lay_for(l, still, ms) { clearTimeout(larder); if (!fast && !navigator.connection?.saveData) larder = setTimeout(() => { if (still()) lay_by(l, still); }, ms); }
// Before the first card: both decks face each other, and their cards light up while everything is brought. It goes on by itself when all is here, never before.
function meet(go) {
  const view = lobby.vs({ mine: names[ME], foe: names[1 - ME], pal: pal && (link?.name || true), first: d.player === ME, begins: d.turn === 1 }), g = game, from = performance.now(), here = () => g === game && !$('meet').hidden, asks = view.waits && opens /* a duel that goes on is not begun once more */; let early = false;
  const need = coming().slice(0, 3), st = stock(fast ? [] : goods(), here); $('wait').hidden = true; let laid = false, asked_ = 0, done = 0;
  const lay = () => { asked_ = performance.now(); Promise.resolve(lies[1]).then(() => { if (world.bare && st.done && !fast) { lies = ['', null]; ground(arena); } laid = fast || !world.bare; }); }; lay();
  const on = async () => { if (!here()) return; await view.open(); if (g === game) go(); };
  const step = () => {
    if (!here()) return; const now = performance.now(), t_ = now - from, stood = need.filter((x) => world.stands(x)).length, part = st.part * 0.9 + 0.1 * (laid + stood) / (1 + need.length); view.part(Math.min(part, t_ / 1500)); $('stock').setAttribute('aria-valuenow', Math.round(part * 100)); if (t_ > 1350) view.tell();
    if (st.done && !done) { done = now; if (stood < need.length) { sought = ''; world.preload(coming().map((x) => d.cards[x])); sought = '-'; } } // what had failed on the way is taken from what is here now
    if (st.done && !laid && now - asked_ > 1500) lay(); $('wait').hidden = st.done || now - st.moved < 8000;
    if (t_ > (asks ? 700 : 2600) && st.done && ((laid && stood >= need.length) || now - done > 15000)) { if (!asks || early) return on(); view.part(1); view.tell(); view.ready(); $('ready').onclick = on; } else setTimeout(step, 80); // all is here and yet one of them cannot be unpacked: it does not keep the duel from beginning
  };
  sound.play('vs'); $('ready').onclick = () => { if (st.done && laid) on(); else if (asks) { early = true; view.early(); } }; if (view.waits) $('ready').hidden = !asks; $('nowait').onclick = () => { $('meet').hidden = true; $('go').onclick(); }; step();
}
// How to play: small pictures made of real cards, a sentence each.
function tiles() {
  const l = decks[document.body.classList.contains('choosing') ? lobby.deck : names[ME]] ?? Object.values(decks)[0], at = (a, b) => l.find((c) => c.level >= a && c.level <= b) ?? l[0], small = at(1, 4), mid = at(5, 6), big = l.at(-1), other = Object.values(decks).find((x) => x !== l)[0], started = [...l, ...Object.values(decks).flat()].find((x) => EFFECTS[x.slug]?.when === 'main') ?? mid;
  const c = (x, o = {}) => { const e = monsterCard({ ...x, ...o }); return e; }, pic = (x, cls = '') => { const i = new Image(); i.alt = ''; i.className = `pic ${cls}`; i.src = `${BASE}${x.slug}/${x.card}`; return i; }, sg = (t, cls = '') => el('span', `sg ${cls}`, t), ic = (n) => { const e = el('span', 'ic'); e.style.setProperty('--m', `var(--i-${n})`); return e; }, side = (e) => { e.classList.add('across'); return e; }, sign = (n, cls) => el('span', `nums ${cls}`, n), plays_ = (x, on) => { const e = pic(x, `who_${on ? ' on' : ''}`); return e; };
  const T = [
    [[c(small), ic('to'), pic(small)], 'One new monster each turn.'],
    [[pic(small, 'mini'), ic('to'), c(mid), el('span', 'gap'), pic(small, 'mini'), pic(small, 'mini'), ic('to'), c(big)], 'A gold number: it costs that many of your monsters.'],
    [[c(small, { atk: 1900 }), ic('atk'), c(other, { atk: 1500 }), sg('−400', 'red')], 'The higher attack wins. The difference is lost as life.'],
    [[c(small, { atk: 1900 }), ic('atk'), side(c(other, { defense: 1500 })), sg('0')], 'Against a defender the shield counts.'],
    [[c(small, { atk: 1900 }), ic('to'), ic('heart'), sg('−1900', 'red')], 'Nobody in the way? Hit the rival.'],
    [[sign('1900', 'sword'), el('span', 'gap'), sign('1900', 'rest'), el('span', 'gap'), sign('1500', 'def')], 'Can still attack. Done for this turn. Defends.'],
    [[plays_(small, true), plays_(other)], 'The white ring: whose turn it is.'],
    [[sg('Turn 1'), ic('atk'), ic('x'), el('span', 'gap'), cardBack(), sg('0', 'red')], 'No attack in the first turn. No card left to draw: lost.'],
    [[spellCard(spellOf('burn')), el('span', 'gap'), cardBack(), ic('to'), spellCard(spellOf('mirror'))], 'Play a spell, or set it and open it when the rival acts.'],
    [[c(started), ic('to'), ic('spark')], 'Some have a power: once a turn, for a price.'],
    [[pic(small, 'mini'), sg('0'), ic('to'), ic('hand'), sg('+2')], 'No monster of yours against one of theirs: draw two.'],
    [[spellCard(spellOf('way', l[0].deck), spellOf('way', l[0].deck).name, l[0].deck)], 'Your deck\u2019s own spell works while it lies on the table.'],
  ];
  const way = l[0].deck, great = STYLES[way].call && fused[way]?.find((x) => x.needs || x.role === 'form') || STYLES[way].call && fused[way]?.[0]; if (STYLES[way].ace) T.splice(1, 1, [[rowOf(way, ruleOf(way, cards), Object.fromEntries(cards.map((x) => [x.slug, x])))], STYLES[way].text]), T.splice(T.findIndex((x) => x[1].startsWith('Your deck\u2019s own')), 1); else if (great) { const from = great.needs?.map((n) => l.find((x) => x.slug === n)) ?? (great.role === 'form' ? [small] : [small, l.find((x) => x !== small && LOOPS[x.slug] === LOOPS[small.slug]) ?? small]); T.splice(2, 0, [[...from.flatMap((x, i) => [...(i ? [sg('+')] : []), pic(x, 'mini')]), ic(CALLING[STYLES[way].call].sign), c(great)], `${STYLES[way].make.name} calls the great ones who wait beside your deck.`]); }
  $('tiles').replaceChildren(...T.map(([pic, say]) => { const e = el('div', 'tile'), r = el('div'); r.style.setProperty('--t', pic.reduce((n, x) => n + 9 + (x.classList.contains('tell') ? 72 * +x.style.getPropertyValue('--n') : x.classList.contains('across') ? 90 : x.classList.contains('card') ? 62 : x.classList.contains('mini') ? 38 : x.classList.contains('pic') ? 78 : x.classList.contains('gap') ? 4 : x.classList.contains('sg') ? 11 * x.textContent.length : x.classList.contains('nums') ? 66 : x.classList.contains('who_') ? 58 : 22), -9)); r.append(...pic); e.append(r, el('p', '', say)); return e; }), el('p', 'goal', 'Bring the rival from 8000 to 0. Tap any card to read it.'));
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
  $('calls').before($('info')); held.clear(); look = null; $('pile').classList.remove('elect'); $('pile').hidden = $('log').hidden = true; tense(); lobby.off(); document.body.classList.remove('choosing'); dye(document.body, names[ME]); $('table').inert = false; $('over').hidden = $('room').hidden = $('meet').hidden = true;
  form = {}; plays = null; ended(); opens = greet === true && !fast; body_.remove('yours'); if (opens) world.turn(-1);
  guard(); ground(arena); if (!fast) world.reset(); draw(); save(); if (!fast) world.run(); fit();
  if (fast) { sound.load(); sound.music(names[ME]); } else { const own = d.side.flatMap((q) => [...q.hand, ...q.deck, ...q.extra]).filter((c) => c.type === 'monster').map((c) => c.slug); for (const p of [0, 1]) if (CALLS.has(names[p])) own.push(...d.servants(p).map((c) => c.slug)); world.keep(own, names); fetching(); }
  const g = game, start = () => { if (g !== game) return; if (opens) { opens = false; turn_(d.player); } if (NEW && !fast) hand(); if (d.turn === 1 && !fast) for (let i = 0; i < 5; i++) sound.play('draw', { delay: 0.12 + i * 0.13, gain: 0.7, rate: 1 + 0.03 * i }); if (d.winner === null && (d.player !== ME || d.ask)) rival(); }, first = () => { if (g !== game) return; if (greet === true || fast) return greet ? meet(start) : start(); const st = stock(goods(), () => g === game); if (!greet) return start(); /* 'late': a duel that goes on. When everything is still on the device nobody sees a pause */ const t = performance.now(), wait_ = () => { if (g !== game || (royale && d.winner !== null)) return; if (st.done) start(); else if (performance.now() - t > 900) meet(start); else setTimeout(wait_, 60); }; wait_(); };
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
// On the pages: the sheet on top first, then page by page back to home. Whether there was anything to close.
const upward = () => { const l = ['sure', 'help', 'setup', 'room'].find((id) => !$(id).hidden); if (l === 'room') $('leave').onclick(); else if (l) $(l).hidden = true; return !!l || lobby.back(); };
addEventListener('popstate', () => {
  if (invited()) return; if (document.body.classList.contains('choosing') || !d) { if (upward() && (!lobby.at('home') || ['help', 'setup', 'room'].some((id) => !$(id).hidden))) guard(); return; } if (!$('over').hidden && $('log').hidden) return choose(); guard();
  const l = ['sure', 'setup', 'help', 'pile'].map($).filter((e) => !e.hidden); if (l.length) l[0].hidden = true; else if (!unlog()) $('quit').onclick();
});
addEventListener('keydown', (e) => { if (e.key !== 'Escape') return; if (document.body.classList.contains('choosing')) upward(); else for (const id of ['setup', 'help']) $(id).hidden = true; });
$('go').onclick = () => { if (!pal) { if (!busy && d?.winner === null) save(); try { localStorage[LEFT_] = 1; } catch {} } choose(); };
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('sure').hidden) $('sure').hidden = true; });
function choose(name = d ? names[ME] : kept) {
  uncount(); game++; door++; sought = ''; chance = null; ahead = []; was = [[], []]; $('banner').replaceChildren(); plate(0, null); plate(1, null); level = null; look = null; $('tilt').hidden = $('sure').hidden = $('pile').hidden = $('meet').hidden = $('setup').hidden = $('help').hidden = $('log').hidden = true; document.body.classList.remove('fight'); link?.close(); link = null; document.body.classList.remove('away');
  $('pile').classList.remove('elect'); sound.music('home'); sound.tension(false); document.body.classList.add('choosing'); $('table').inert = true; $('over').hidden = $('room').hidden = true;
  if (royale) { if (d) world.reset(); world.stop(); return royale.home(); }
  lobby.home(decks[name] ? name : Object.keys(decks)[0]); dye(document.body, lobby.deck); if (d) world.reset(); world.stop(); knock();
}
// Every page outside the duel (lobby.js). The deck and the rival chosen there, and who has been beaten, are kept there.
// ---- the match of eight (?royale, match.js). It has pages and saves of its own; here it only begins a duel, hears how it ended and gets the player back when he leaves. duel: { arena, tune(d), won(bool), over(bool, why) } while one of its duels runs.
let kept = ''; try { kept = localStorage['mythos-deck'] ?? ''; } catch {} const newcomer = !kept; let begun = false, prize = null; // begun: the page has opened, with whatever it opened; prize: whether the win of this duel, once it is written down, was the first against that deck
if (!ROYALE) { const b = el('button', 'key glass rise', 'Match of eight'); b.id = 'eight'; $('p-home').prepend(b); b.onclick = () => { sound.play('tap'); const q = location.search.slice(1).split('&').filter(Boolean); location.href = `${location.pathname}?${[...q, 'match=1'].join('&')}`; }; } // the key on the start page
const score = () => ROYALE ? false : (prize ??= lobby.road.win(names[1 - ME]));
const beaten = () => lobby.decks.filter((n) => lobby.road.won(n)); // the rival knows a little more with every one of them
const lobby = createLobby({
  get decks() { return decks; }, stored: () => stored(), guard, guest: () => (asked ? { stale, caller } : null), fetch: lay_in, fight: (rival) => begin(lobby.deck, rival, undefined, 0, true),
  play() { if (stale) return invite(); if (asked) return room(lobby.deck); if (lobby.saved && restore()) return; begin(lobby.deck, lobby.rival, undefined, 0, true); },
});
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
const online = async () => { if (!net) { const n = await import('./net.js'); n.mark(cards.map((c) => [c.slug, c.deck, c.level, c.atk, c.defense, !!c.extra]), EFFECTS, STYLES, SPELLS, ...(DRAWER ? ['drawer'] : [])); net = n; /* a chosen price means nothing to a page from before the drawer: the two do not meet */ } return net; };
// The sheet for finding each other. at: 'open' (a place in a room is on its way), 'host' (ours is there), 'type' (a code is wanted), 'lost' (it came to nothing: a new link).
const shares = !!navigator.share && matchMedia('(pointer:coarse)').matches; // phones have a good sheet for it; at a computer the link is copied
let at_ = '', gone_ = 0; const presence = (say, here = false) => { $('waits').textContent = say; $('waits').classList.toggle('here', here); };
function stage(at, say, code = '') {
  if (at !== 'host' || $('code').textContent !== code) { $('copy').hidden = false; $('address').hidden = true; $('copy').textContent = shares ? 'Share' : 'Copy link'; }
  at_ = at; clearTimeout(gone_); if (document.body.classList.contains('choosing')) guard(); $('room').hidden = false; $('roomsay').textContent = say; $('code').replaceChildren(...[...code].map((c) => el('b', '', c))); $('code').hidden = !code; $('qr').hidden = $('hosting').hidden = at !== 'host'; $('typein').hidden = !['host', 'lost'].includes(at); $('joining').hidden = at !== 'type'; $('anew').hidden = at !== 'lost'; $('waits').hidden = !['open', 'host'].includes(at);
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
  const code = net.newCode(); stage('host', 'Play a friend', code); lobby.label(); link = net.host(lobby.deck, hooks(), code); send(false);
}
// The link, by the phone's sheet or the clipboard. asked_: the button was pressed, so it always does something one can see.
async function send(asked_ = true) {
  const b = $('copy'), url = net.inviteLink($('code').textContent), said = b.textContent; if (shares) { try { return await navigator.share({ title: 'Mythos', text: 'Duel me in Mythos!', url }); } catch (e) { if (e.name === 'AbortError' || !asked_) return; } }
  if (await copy(url)) { b.textContent = 'Link copied'; setTimeout(() => { if (b.textContent === 'Link copied') b.textContent = said; }, 2500); } else if (asked_) { b.hidden = true; const a = $('address'); a.hidden = false; a.value = url; a.focus(); a.select(); } // where a page may not copy, a finger can
}
// An invitation was opened: look who is there, while the deck is being chosen. Whoever is new and would play the same deck gets another good one.
async function knock() {
  seen_?.close(); seen_ = null; caller = undefined; stale = ''; lobby.label(); const c = asked; if (!c) return; try { await online(); } catch { stale = OFFLINE; return lobby.label(); } if (c !== asked || !document.body.classList.contains('choosing') || !$('room').hidden) return;
  seen_ = net.visit(c, { onHost: (x) => { if (c !== asked) return; caller = x; if (x?.full) stale = 'This game already has two players.'; if (newcomer && x && x.deck === lobby.deck) lobby.take(['Dragon', 'Dino', 'Fish'].find((n) => decks[n] && n !== x.deck)); lobby.label(); }, onLost: (why) => { if (c !== asked) return; seen_ = null; stale = why; lobby.label(); } });
}
// After a reload: the same room again, and the duel up to where it was. The friend saw "Waiting for your friend" meanwhile.
async function resume() {
  let r = null; try { r = JSON.parse(sessionStorage['mythos-room']); } catch {} if (!r) return false; const other = invitation() !== r.code && invitation();
  if (r.seed === null && other) { try { sessionStorage.removeItem('mythos-room'); } catch {} return false; } // a newer invitation counts more than a room nobody has come to
  choose(r.deck); await enter(r.side ? 'Joining' : 'Play a friend', () => net.rejoin(hooks())); const p = link?.past;
  if (p) begin(p.decks[p.me], p.decks[1 - p.me], p.seed, p.me, 'late', p.moves), other && leaveFor(other); else if (!link && at_ === 'open') { $('leave').onclick(); return false; } return true; // what was kept makes no sense
}
function lost(why) {
  game++; door++; chance = null; ahead = []; busy = false; link?.close(); link = null; document.body.classList.remove('away'); asked = ''; $('banner').replaceChildren(); $('meet').hidden = $('sure').hidden = true;
  if (document.body.classList.contains('choosing')) { stage('lost', why); lobby.label(); return; }
  $('pile').hidden = true; lobby.result({ lost: 'Duel ended', mine: names[ME], foe: names[1 - ME], pal, why }); $('again').disabled = false; lobby.lead($('again'), 'New link', ''); $('again').focus({ preventScroll: true });
}
$('copy').onclick = () => send(); $('anew').onclick = invite;
// The result, for anyone: what beat what, and where to play.
$('tell').onclick = async () => {
  const b = $('tell'), url = location.origin + location.pathname, text = $('over').classList.contains('won') ? `My ${titleOf(names[ME])} deck beat ${titleOf(names[1 - ME])} in Mythos. Can yours?` : 'Duel me in Mythos!'; if (shares) { try { return await navigator.share({ title: 'Mythos', text, url }); } catch (e) { if (e.name === 'AbortError') return; } }
  if (await copy(`${text} ${url}`)) { b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Share'; }, 2500); }
};
$('typein').onclick = () => { door++; link?.close(); link = null; stage('type', 'Enter the code'); $('typed').value = ''; $('typed').focus(); };
$('typed').oninput = () => { const e = $('typed'), v = e.value.trim(); if (v.length > 5) e.value = net?.readCode(v).code ?? v.replace(/[^a-z0-9]/gi, '').slice(0, 5); }; // a pasted link shrinks to its code
$('joining').onsubmit = async (e) => { e.preventDefault(); const n = await online().catch(() => null); if (!n) return lost(OFFLINE); const c = n.readCode($('typed').value); if (c.code) room(lobby.deck, c.code); else $('roomsay').textContent = c.why; };
$('leave').onclick = () => { door++; asked = ''; used(); link?.close(); link = null; document.body.classList.remove('away'); $('room').hidden = true; at_ = ''; knock(); };
// An invitation is a code in the address. It stays there until it is used, so that a reload does not lose it, and then goes: the duel after it is another one.
const invitation = () => /^#room-([a-z0-9]{5})$/i.exec(location.hash)?.[1].toUpperCase() ?? '';
const used = () => { if (invitation()) history.replaceState(history.state, '', location.pathname + location.search); };
const leaveFor = (code) => { doubt(); asked = code; }; // a friend is waiting: that is asked first
function invited() { // the link was opened in a page that is already here
  const c = invitation(); if (!c || !Object.keys(decks).length) return false; const home = document.body.classList.contains('choosing');
  if (link && c === link.code) { used(); return true; } // one is in there already
  if (!home && pal && link && $('over').hidden) { used(); guard(); leaveFor(c); return true; }
  asked = c; if (home) { if (!$('room').hidden) { $('leave').onclick(); asked = c; } if (!lobby.at('home')) lobby.go('home'); knock(); } else choose(); return true;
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
  enlarge = (c, text) => { const big = c.cloneNode(true), m = d.cards[c.dataset.slug], say = m ? effectText(m.slug) : text ?? $('lore').textContent, t = el('div', 'tale'); big.style.transform = '';
    box.replaceChildren(big); box.hidden = false; if (say && big.offsetWidth < 300) t.append(el('p', '', say)); if (m) /* a card this large tells it itself */ t.append(el('h3', '', m.name.split(', ')[1]), el('p', 'lore', m.lore)); if (t.firstChild) box.append(t); tilt?.nudge();
  };
  box.onclick = (e) => { if (tapped(e)) close(); };
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) { close(); e.stopImmediatePropagation(); } }, true);
}
$('other').onclick = () => choose();

// ------------------------------------------------------------ buttons beside what you chose, and an arrow while you drag an attack
const mid = (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r]; };
const lying = (c) => $('b0').children[d.side[ME].back.findIndex((x) => x && (c ? x === c : x.kind === 'way' && x.up))] ?? null; // a card of yours behind the monsters
const anchor = () => (chance && !look ? $('b0').children[chance.i] : look?.deck ? plate_(look.p) : look?.card && held.has(look.card.id) ? held.get(look.card.id) : pick?.card ? held.get(pick.id) ?? $('b0').children[pick.back] : pick?.z !== undefined ? $('f0').children[pick.z] : look?.z !== undefined ? $('f' + s(look.p)).children[look.z] : look?.p === ME && look.card ? $('b0').children[d.side[ME].back.indexOf(look.card)] ?? beside_(look) : look?.card ? $('b1').children[d.side[look.p].back.indexOf(look.card)] ?? beside_(look) : null);
const beside_ = (l) => { const k = d.side[l.p].ground === l.card ? 'ground' : d.side[l.p].extra.includes(l.card) ? 'extra' : null; return k && document.querySelector(`.beside[data-p="${s(l.p)}"][data-k=${k}]`); }; // what lies beside the zones
// One plain arrow, bent upwards, from a to b (points on the screen).
const bend = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (Math.hypot(b[0] - a[0], b[1] - a[1]) || 1) * 0.16];
function arrow(a, b, m = bend(a, b)) {
  const [line, head] = $('arrows').children, t = Math.atan2(b[1] - m[1], b[0] - m[0]), w = (o, l) => `${(b[0] + Math.cos(t + o) * l).toFixed(1)} ${(b[1] + Math.sin(t + o) * l).toFixed(1)}`;
  line.setAttribute('d', `M${a.map((x) => x.toFixed(1))}Q${m.map((x) => x.toFixed(1))} ${w(Math.PI, 12)}`); head.setAttribute('d', `M${w(0, 4)}L${w(2.5, 20)}L${w(Math.PI, 11)}L${w(-2.5, 20)}Z`);
}
const upright_ = matchMedia('(max-width:1000px) and (orientation:portrait)'); // there the own plate lies right above the hand, and it stays in sight
// A card of the hand: the moves on the side where there is more room, its sentence on the other one, short of your own life if it fits; the cross is outermost. Upright the moves stand between your life and the button, or left of the button right above your life, so that the free places stay free; the sentence above them.
function besides(e, button) {
  // Use the card's resting place, even in the first frame as the hand unfolds.
  // A tap where Set first appears must still hit Set when the finger comes up.
  const hand = $('hand'), style = getComputedStyle(hand), card = button.firstChild;
  const middle = hand.offsetLeft + button.offsetLeft + button.offsetWidth / 2 + (parseFloat(style.getPropertyValue('--dx')) || 0);
  const width = card.offsetWidth * (parseFloat(style.getPropertyValue('--read-scale')) || 1);
  const r = { left: middle - width / 2, right: middle + width / 2, width };
  const [l, n] = notch(), W = innerWidth, w = e.offsetWidth, h = e.offsetHeight, up = upright_.matches, right = (r.left + r.right) / 2 < W / 2 + 8, say = e.querySelector('.lore'), q = $('low').getBoundingClientRect(), short_ = r.left - q.right - 16, room = !right ? W - n - r.right - 16 : short_ >= 150 ? short_ : r.left - 16 - l, over = up || room < 150; e.classList.toggle('left', !right && !up); e.classList.toggle('over', over);
  if (say) { say.style.setProperty('--gap', `${Math.round(w + (over ? 0 : r.width + 16))}px`); say.style.setProperty('--room', `${Math.round(over ? W - 24 : room)}px`); }
  const s = $('side').getBoundingClientRect(), fits = s.left - q.right - 12 >= w, deep = up && !fits && w <= s.left - 20, X = up ? (fits ? (q.right + s.left) / 2 : deep ? Math.max(8 + w / 2, Math.min(s.left - 12 - w / 2, (r.left + r.right) / 2)) : W / 2) : Math.max(w / 2 + 8 + l, Math.min(W - w / 2 - 8 - n, right ? r.right + 8 + w / 2 : r.left - 8 - w / 2)), stay = parseFloat(style.getPropertyValue('--stay')) || 60; let Y = up ? (fits ? (s.top + s.bottom - h) / 2 : deep ? q.top - h - 6 : s.top - h - 10) : innerHeight - stay - h;
  const hits = (a, b, h) => a < q.right + 6 && b > q.left - 6 && Y + e.offsetHeight > q.top - 6 && Y + e.offsetHeight - h < q.bottom + 6, sw = say?.offsetWidth ?? 0, sx = right ? X - w / 2 - r.width - 16 - sw : X + w / 2 + r.width + 16; let lift = 0;
  if (!up && hits(X - w / 2, X + w / 2, h)) Y = q.top - 10 - h; else if (!up && say && !over && hits(sx, sx + sw, say.offsetHeight)) lift = Y + h - q.top + 4; // your life stays in sight: the sentence alone goes up if it alone is in the way, the moves stay below the numbers on the table
  if (up && say) { // Keep the name still as the camera makes room for the landing places.
    const view = [W, innerHeight, Y].join();
    if (say.anchor?.view !== view) say.anchor = { view, top: Math.min(innerHeight * 0.59, $('f0').children[2]?.box?.[1] ?? Y) };
    lift = Math.max(6, Y + 14 - say.anchor.top);
  }
  say?.style.setProperty('--lift', `${Math.round(lift)}px`); say?.style.setProperty('--mid', `${up ? Math.round(Math.max(8 + sw / 2, Math.min(W - 8 - sw / 2, X)) - X) : 0}px`); // over the middle of the row, as far as the edge of the screen allows
  e.style.transform = `translate(${Math.round(X)}px,${Math.round(Math.max(8, Y))}px)`;
}
// The question whether a set card answers. The card has turned up where it lies and stays in sight, and so do your life, the other cards that could answer, whoever strikes and whom, and every number. The two answers stand in its line, right beside it if there is room, and the name with what it does close above it or beside the answers: wherever least is hidden.
// Upright all of it stands in one line between your life and the hand.
const over_2 = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)), box_ = (x, y, w, h) => ({ left: x, top: y, right: x + w, bottom: y + h }), best_ = (l) => l.reduce((o, c) => (c[0] < o[0] ? c : o));
function answer_(e, b) {
  const rect = (x) => x.getBoundingClientRect(), slim_ = (r, k = 0.1) => box_(r.left + r.width * k, r.top, r.width * (1 - 2 * k), r.height), r = slim_(rect(b)), [l, n] = notch(), W = innerWidth, say = e.querySelector('.lore'), q = rect($('low')), w = e.offsetWidth, h = e.offsetHeight, k = say?.offsetWidth ?? 0, m = say?.offsetHeight ?? 0;
  const put = (x, y, u, v) => { e.style.transform = `translate(${Math.round(x + w / 2)}px,${Math.round(y)}px)`; if (say) { say.style.left = `${Math.round(u - x)}px`; say.style.top = `${Math.round(v - y)}px`; } };
  if (chance.pay) return put(Math.max(q.right + 8, (W - w) / 2), upright_.matches ? q.bottom + 8 : rect($('hand')).top - h - 8, 0, 0); // a card of the hand is chosen: right above it
  if (upright_.matches) { const x = (W - w - k - 6) / 2, y = q.bottom + 10; return put(x + k + 6, y, x, y + (h - m) / 2); }
  const key = [chance.i, W, innerHeight, w, h, k, m, ...[r.left, r.top, r.right].map((x) => Math.round(x / 3))].join(); if (chance.at?.key === key) return put(...chance.at.l.map((x, i) => x + (i % 2 ? r.top : r.left))); // found once, it stays where it is, whoever breathes or stirs
  const life = box_(q.left, q.top, lifeEnd() - q.left, q.height), firm = [life, rect($('side')), rect($('top')), ...chance.may.map((z) => slim_(rect($('b0').children[z])))], soft = [];
  for (const p of [0, 1]) for (const c of $('f' + p).children) if (c.dataset.z) { const g = rect(c), top = Math.min(g.top, world.head(p, +c.dataset.z)?.[1] ?? g.top), i = g.width * 0.2; soft.push([box_(g.left + i, top, g.width - 2 * i, g.bottom - top), touched(ME, +c.dataset.z) && !p ? 3 : 1], [rect(c.firstChild), 6]); }
  for (const c of [...$('b0').children, ...document.querySelectorAll('.beside[data-p="0"],.heap[data-p="0"],.yard[data-p="0"]')]) if (c.childElementCount || c.matches('button')) soft.push([rect(c), 0.4]);
  const cost = (g, more = []) => (g.left < 8 + l || g.right > W - 8 - n || g.top < 8 ? 1e7 : 0) + [...firm, ...more].reduce((o, x) => o + 200 * over_2(g, x), 0) + soft.reduce((o, [x, u]) => o + u * over_2(g, x), 0), y = Math.min((r.top + r.bottom - h) / 2, innerHeight - 8 - h), mid_ = (r.left + r.right) / 2;
  const X = best_(Array.from({ length: Math.ceil((W - w) / 4) }, (_, i) => { const x = i * 4; return [cost(box_(x, y, w, h), [{ ...r, left: r.left - 6, right: r.right + 6 }]) + 14 * (x > mid_ ? x - r.right : r.left - x - w + 60), x]; }))[1], row = box_(X - 6, y - 6, w + 12, h + 12);
  const [u, v] = best_([[Math.min(r.top, y) - 6 - m, 0], [y + (h - m) / 2, 40]].flatMap(([v, more]) => Array.from({ length: Math.ceil((W - k) / 4) }, (_, i) => [cost(box_(i * 4, v, k, m), [row, { ...r, left: r.left - 6, right: r.right + 6 }]) + 8 * (more + Math.max(0, r.left - i * 4, i * 4 + k - Math.max(r.right, row.right))), [i * 4, v]])))[1]; chance.at = { key, l: [X - r.left, y - r.top, u - r.left, v - r.top] }; put(X, y, u, v);
}
// The way of a blow you are asked about: from the feet of whoever strikes to right above your life, or to right before the one he strikes; it ends before every number and goes past the cards that could answer.
function course(b, t) {
  const a = mid(b), from = [a[0], Math.max(a[1], a[2].bottom - 14)];
  if (t === null) {
    const q = $('low').getBoundingClientRect(), y = q.top - 10, ace = document.querySelector('.beside[data-k=extra][data-p="0"]')?.getBoundingClientRect(), keep = [...chance.may.map((z) => [$('b0').children[z].getBoundingClientRect(), 3, 3]), ...(ace ? [[ace, 1, 10]] : [])]; // what it had better not cross; the last number: at the foot, where the values of the ace stand
    const key = [...from, q.right, y, ...keep.flatMap(([c]) => [c.left, c.top, c.right])].map(Math.round).join(); if (chance.way?.key === key) return chance.way.l;
    const over = (c, u, v) => { if (v <= c.top || v >= c.bottom) return 0; const lean = 0.4 * c.width * (1 - (c.left + c.right) / innerWidth), l = Math.max(0, lean), r = Math.max(0, -lean), f = (v - c.top) / c.height; return u > c.left + l * (1 - f) + r * f && u < c.right - l * f - r * (1 - f) ? 1 + (f > 0.7) : 0; }; // a card lies at a slant in its box, the more so the further out: between two cards there is more room than between their boxes
    const cost = (x, m) => { let o = (q.right - x) / 100; for (let i = 0; i <= 40; i++) { const k = i / 40, [u, v] = [0, 1].map((n) => (1 - k) ** 2 * from[n] + 2 * k * (1 - k) * m[n] + k * k * [x, y][n]); for (const [c, all, foot] of keep) o += [0, all, foot][over(c, u, v)]; } return o; };
    const [, x, m] = best_(Array.from({ length: Math.ceil((q.width - q.height - 28) / 4) }, (_, i) => q.right - 28 - i * 4).flatMap((x) => [bend(from, [x, y]), [x + 6, from[1] + (y - from[1]) * 0.1]].map((m, i) => [cost(x, m) + i, x, m]))); return (chance.way = { key, l: [from, [x, y], m] }).l; // the second way falls from above, between two cards
  }
  const c = mid($('f0').children[t]), top = (world.head(0, t)?.[1] ?? c[2].top) - 8; if (top > from[1] && Math.hypot(top - from[1], c[0] - from[0]) > 60) return [from, [c[0], top]];
  const x = from[0] - c[0], y = from[1] - c[1], far = Math.hypot(x / (c[2].width * 0.56), y / (c[2].height * 0.56)) || 1, edge = [c[0] + x / far, c[1] + y / far]; return [from, Math.hypot(edge[0] - from[0], edge[1] - from[1]) > 48 ? edge : [c[0], c[1]]]; // no room above him: at the edge of his ring, and if he is so great that this lies at the feet of the other one, at his breast
}
// A number that would only peep out from under a row of moves or a pane is not shown at all: half a number is a wrong one.
function shy() {
  const l = [...$('acts').children, ...$('calls').children].map((b) => b.getBoundingClientRect()), some = !drag?.on && l.some((r) => r.width);
  for (const b of [...$('f0').children, ...$('f1').children]) if (b.dataset.z) { const r = some && b.firstChild.getBoundingClientRect(); b.firstChild.classList.toggle('shy', some && l.some((q) => Math.max(0, Math.min(q.right, r.right) - Math.max(q.left, r.left)) * Math.max(0, Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top)) > 0.12 * r.width * r.height)); }
}
// Where your life ends to the right, also while it is just opening to say what would be left.
const lifeEnd = () => { const q = $('low'), then = q.querySelector('.then'); return q.getBoundingClientRect().left + q.offsetWidth - then.offsetWidth + (q.classList.contains('will') ? then.firstElementChild.scrollWidth : 0); };
function place() { put_(); shy(); }
function put_() {
  if (till || (DRAWER && calling())) return;
  const e = $('acts'), a = anchor(), pull = drag?.on && !drag.card, below = upright_.matches && !!a?.closest('#f0,#b0'), moves = below && !(chance && !look) && e.querySelector('.act:not(.small)'); e.classList.toggle('below', !!moves); // upright: the moves stand between your life and the button, the words below them
  const blow = chance?.when === 'attack' && $('f1').children[chance.z]; $('arrows').classList.toggle('on', !!(pull || blow));
  if (blow) arrow(...course(blow, chance.t)); body_.toggle('asked', !!chance); e.classList.toggle('answers', !!chance && !look);
  if (pick?.mode === 'away' && mine()) { e.style.transform = `translate(${Math.round(mid($('hand'))[0])}px,${Math.round((upright_.matches ? $('low') : $('hand')).getBoundingClientRect().top - e.offsetHeight - 8)}px)`; return; }
  if (calling()) { // the fan and what belongs to it stand together in the middle: beside each other and clear of the End button, upright one below the other
    const box = $('calls'), q = box.getBoundingClientRect(), w = e.offsetWidth, [l, r] = notch(), side = !upright_.matches, left = side ? Math.max(62 + l, Math.min((innerWidth - q.width - w - 12) / 2, $('side').getBoundingClientRect().left - 20 - w - q.width)) : (innerWidth - q.width) / 2; box.style.left = `${Math.round(left + q.width / 2)}px`;
    e.style.transform = `translate(${Math.round(side ? Math.min(left + q.width + 12 + w / 2, innerWidth - r - w / 2 - 8) : innerWidth / 2)}px,${Math.round(side ? q.top + 4 : q.bottom + 10)}px)`; return;
  }
  if (!a || document.body.classList.contains('fight')) return;
  if (chance && !look) return answer_(e, a);
  const [x, y, r] = mid(a.closest('#hand') ? a.firstChild : a), card_ = !!a.closest('#hand,#b0,#b1'), W = innerWidth, w = e.offsetWidth / 2 + 8;
  if (a.closest('#hand') && !pick?.mode) return besides(e, a);
  if (look?.deck && !pick?.mode && e.childElementCount) { const up = a.id === 'low'; e.style.transform = `translate(${Math.round(Math.max(w, Math.min(W - w, up ? r.left - 8 + w : r.right + 8 - w)))}px,${Math.round(up ? r.top - 10 - e.offsetHeight : r.bottom + 36)}px)`; return; } // over your life, under the rival's cards
  if (a.closest('#f1') && e.childElementCount) { // a monster of the rival stays in sight: beside its body, upright over his life
    const h = e.offsetHeight, top = Math.min(r.top, world.head(1, +a.dataset.z)?.[1] ?? r.top), left = r.left - 12 - 2 * w > 0, X = upright_.matches ? Math.max(w, Math.min(W - w, x)) : left ? r.left - 12 - w : r.right + 12 + w, high = Math.min(top, $('top').getBoundingClientRect().top) - h - 8, Y = upright_.matches ? (high > 8 ? high : r.bottom + 30) : Math.min(top, r.bottom - h);
    e.style.transform = `translate(${Math.round(X)}px,${Math.round(Math.max(8, Y))}px)`; return;
  }
  if (pick?.mode === 'strike' && !look) { e.style.transform = `translate(${Math.round(x)}px,${Math.round(Math.min(r.bottom + 20, innerHeight - e.offsetHeight - 8))}px)`; if (pull) arrow([x, y], drag.hit ? mid(drag.hit.id === 'top' ? $('face1') : drag.hit) : drag.at); return; } // the way out, right under whoever strikes
  if (below) {
    const s = $('side').getBoundingClientRect(), from = lifeEnd(), gap = s.left - from - 16, l = [...e.children], first = l.filter((b) => b.matches('.act:not(.wide,.small)')), line = first.reduce((n, b) => n + b.offsetWidth + 6, -6), fits = line <= gap, h = moves?.offsetHeight ?? 0, words = l.length > first.length + 1, Y = fits ? (s.top + s.bottom - h) / 2 : words ? s.top - h - 8 : s.bottom + 8;
    e.classList.toggle('cross', words || (fits && line + 50 > gap)); e.style.setProperty('--off', `${Math.round((fits ? (from + s.left) / 2 : W / 2) - W / 2)}px`); e.style.setProperty('--skip', `${Math.max(0, Math.round(s.bottom - Y - h - 4))}px`); // too many for the gap between your life and the button: they stand below both, or, if there are words as well, above them; words and the cross always stand below.
    e.style.transform = `translate(${Math.round(W / 2)}px,${Math.round(moves ? Y : s.bottom + 8)}px)`;
  } else if (e.childElementCount) {
    const top = Math.max(8, card_ ? r.top - 8 - e.offsetHeight : Math.min(r.bottom + (innerWidth > 1000 && innerHeight > 560 ? 28 : 18), innerHeight - e.offsetHeight - 8)), free = !upright_.matches && top + e.offsetHeight > $('low').getBoundingClientRect().top ? lifeEnd() + w : w; // your life is never covered, least of all while it says what would be left
    e.style.transform = `translate(${Math.round(Math.max(Math.min(free, W - w), Math.min(W - w, x)))}px,${Math.round(top)}px)`;
  }
  if (pull) arrow([x, y], drag.hit ? mid(drag.hit.id === 'top' ? $('face1') : drag.hit) : drag.at);
}
// While somebody is paid for, a finger that rests on a card or a monster reads it. The touch that ends it means nothing else.
let rests_ = 0, read_ = false;
addEventListener('pointerdown', (e) => {
  clearTimeout(rests_); read_ = false; const b = till && e.target.closest?.('#hand button,#f0 [data-z],#drawer .fallen button,#drawer .result'); if (!b) return; const from = [e.clientX, e.clientY], stop = (q) => { if (q.type !== 'pointermove' || Math.hypot(q.clientX - from[0], q.clientY - from[1]) > 12) { clearTimeout(rests_); for (const k of ['pointermove', 'pointerup', 'pointercancel']) removeEventListener(k, stop, true); } };
  for (const k of ['pointermove', 'pointerup', 'pointercancel']) addEventListener(k, stop, true);
  rests_ = setTimeout(() => { if (!till || !b.isConnected) return; read_ = true; const z = b.dataset.z, c = b.dataset.id && d.me.hand.find((q) => q.id === +b.dataset.id); if (c?.type === 'spell') enlarge(face(c, ME), spell(c.kind, ME).text); else enlarge(z === undefined ? b.querySelector('.card') : body(ME, d.me.field[z])[0]); }, 420);
}, true);
addEventListener('click', (e) => { if (read_ && e.isTrusted) { read_ = false; e.stopImmediatePropagation(); e.preventDefault(); } }, true);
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
  const on = e.target.closest?.('#hand button'), h = $('hand'), l = [...h.children]; if (till || e.target.closest?.('#drawer')) return null; if (!l.length || (!on && e.target.closest?.('button,#acts,#side,#calls,.slab,#large'))) return null;
  const at = l.map((b) => b.getBoundingClientRect()), band = h.classList.contains('open') ? innerHeight - 50 - (parseFloat(getComputedStyle(h).paddingBottom) - 9 || 0) : at[0].top - 6; if (e.clientY < band) return on;
  let hit = null, least = 26; at.forEach((r, i) => { const m = (r.left + r.right) / 2, half = Math.max(22, (at[1] ? Math.abs(at[1].left - at[0].left) : r.width) / 2), w = Math.abs(e.clientX - m) - half; if (w < least) { least = w; hit = l[i]; } }); return hit ?? on;
}
function lifted_(e, ok) { const t = tap; if (e.pointerId !== t?.finger) return; tap = null; for (const b of held.values()) b.classList.remove('under'); if (!ok || dragged || Math.hypot(e.clientX - t.x, e.clientY - t.y) > 14 || !t.b.isConnected) return; dragged = true; setTimeout(() => { dragged = false; }, 40); t.b.onclick(); }
if (matchMedia('(hover:hover)').matches) { $('hand').addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse' && !e.buttons) { widen(e.clientX); hover = true; unfold(); } }); $('hand').addEventListener('pointerleave', () => { hover = false; unfold(); }); addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && d && !e.buttons && (e.clientY < 70 || e.clientX < 50)) wake(1500); }); }
$('hand').addEventListener('focusin', () => unfold()); $('hand').addEventListener('focusout', () => setTimeout(unfold));
// The row behind your monsters: a card that can be set is set there, wherever in the row it is let go; it lies down in the first free place.
function bed(c, x, y) {
  if (c?.type !== 'spell' || !d.answers(c)) return null; const l = [0, 1, 2, 3, 4].map((z) => world.rect(ME, z, true)), z = d.me.back.findIndex((b) => !b);
  return x >= Math.min(...l.map((r) => r[0])) && x <= Math.max(...l.map((r) => r[0] + r[2])) && y >= Math.min(...l.map((r) => r[1])) && y <= Math.max(...l.map((r) => r[1] + r[3])) ? { at: z < 0 ? null : [l[z][0] + l[z][2] / 2, l[z][1] + l[z][3] / 2] } : null;
}
addEventListener('pointerdown', (e) => {
  if (till || drag || e.button || !d || (!mine() && !(busy && d.player === ME && d.winner === null && !chance))) return;
  const b = tap?.b ?? e.target.closest?.('#f0 button[data-z]') ?? (e.target === $('mat') ? those((b, p) => p === 0).map(([p, b]) => [off_(p, b, e.clientX, e.clientY), b]).filter(([w]) => w <= 20).sort((a, b) => a[0] - b[0])[0]?.[1] : null); if (!b) return;
  drag = { x: e.clientX, y: e.clientY, finger: e.pointerId, b, card: b.dataset.id && d.me.hand.find((c) => c.id === +b.dataset.id), z: +b.dataset.z }; if (drag.card) b.classList.add('under');
});
let ban = null; // the card that forbids your attacks this turn
function lift() {
  const c = drag.card; if (!mine() || (c && !playable(c) && !settable(c))) return false;
  if (!c && !d.canAttack(drag.z)) { const b = drag.b; if (d.me.field[drag.z]?.pos === 'atk') { look = null; pick = { z: drag.z }; draw(); /* its buttons say why not */ b.classList.remove('nope'); void b.offsetWidth; b.classList.add('nope'); if (d.me.hushed && ban && !$('banner').firstChild) { const f = face(ban, 1 - ME); $('banner').replaceChildren(f); setTimeout(() => f.remove(), 1500); } } else if (d.canTurn(drag.z) && !d.me.hushed && d.canBattle()) { look = null; pick = { z: drag.z }; draw(); $('f0').children[drag.z].classList.add('nope'); } return false; } // it shakes its head, and the card that forbids it is shown
  if (calling()) { pick = look = null; fan(); hand(); }
  drag.on = true;
  if (c) { pick = taken(c); if (c.type === 'spell' && playable(c) && (d.aims(c) || d.marks(c)?.length > 1)) pick.mode = 'aim'; $('ghost').replaceChildren(face(c, ME)); $('ghost').hidden = false; draw(); }
  else { const left = !!pick?.mode; pick = { z: drag.z, mode: 'strike' }; if (left) { hand(); for (const b of $('mat').querySelectorAll('#f0 .aim,#b0 .aim,#b1 .aim')) b.classList.remove('aim'); } row(1 - ME); tell(); for (const b of $('f0').children) if (b.dataset.z) b.setAttribute('aria-pressed', b === drag.b); settle(); } // the row the finger is on stays as it is
  drag.b.classList.add('held'); document.body.classList.add('drag'); unfold(); return true;
}
addEventListener('pointermove', (e) => {
  if (e.pointerId !== drag?.finger) return;
  const x = e.clientX - drag.x, y = e.clientY - drag.y; drag.at = [e.clientX, e.clientY];
  if (!drag.on && drag.card) { // level along the open hand: whoever is under the finger is meant; slanting upwards the first one is taken out
    drag.from ??= [drag.x, drag.y]; const X = Math.abs(e.clientX - drag.from[0]), flat_ = X > 16 && drag.from[1] - e.clientY < X * 0.2, b = flat_ && document.elementFromPoint(e.clientX, e.clientY)?.closest('#hand button'), c = b && b !== drag.b && d.me.hand.find((q) => q.id === +b.dataset.id); if (c) { drag.b.classList.remove('under'); Object.assign(drag, { b, card: c, x: e.clientX, y: Math.max(drag.y, e.clientY), slid: true }); } if (drag.slid || Math.abs(x) > 8) drag.b.classList.add('under');
  }
  if (!drag.on) { if (drag.card ? -y < 14 || (-y < Math.abs(x) * 0.7 && e.clientY > drag.b.getBoundingClientRect().top) : Math.hypot(x, y) < 16) return; /* steeply, or once the finger has left the card upwards */ if (!lift()) { if (!drag.card && busy && d.player === ME && !chance && d.me.field[drag.z]?.pos === 'atk') { drag.wait = true; return; } drag = null; return; } }
  const lies = bed(drag.card, e.clientX, e.clientY), over = document.elementFromPoint(e.clientX, e.clientY)?.closest(drag.card ? '#f0 .land,#mat .aim,#top.aim' : '#f1 .aim,#top.aim'), to = lies ? over?.closest('#b0 .aim') ?? null : over ?? near(e.clientX, e.clientY);
  if (to !== drag.hit) { drag.hit?.classList.remove('over'); to?.classList.add('over'); drag.hit = to; if (!drag.card) weigh(); }
  { const g = $('ghost'), q = to?.dataset.land !== undefined ? mid(to) : !to && lies?.at; g.classList.toggle('laid', !!q); g.style.transform = `translate(${q ? q[0] : e.clientX}px,${q ? q[1] : e.clientY}px)`; } // over a free place it lies down there
  place();
});
// A finger or the mouse that rests on a target, without a drag.
for (const k of ['pointerdown', 'pointermove']) addEventListener(k, (e) => { if (!d || drag?.on || (!finger_ && pick?.mode !== 'strike')) return; over_(pick?.mode === 'strike' && mine() ? e.target.closest?.('#f1 .aim,#top.aim') ?? (e.target.closest?.('#mat') ? near(e.clientX, e.clientY) : null) : null); });
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, (e) => { if (e.pointerType !== 'mouse') over_(null); });
// The body counts like the ground it stands on, from head to foot, and for whoever is aimed at a little beside it as well.
const off_ = (p, b, x, y) => { const r = b.getBoundingClientRect(), top = Math.min(r.top, world.head(p, +b.dataset.z)?.[1] ?? r.top); return Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(top - y, 0, y - r.bottom)); };
const those = (f) => [0, 1].flatMap((p) => [...$('f' + p).children].filter((b) => b.dataset.z && f(b, p)).map((b) => [p, b]));
function near(x, y) {
  let least = 30, hit = null;
  if (pick) for (const [p, b] of those((b, p) => b.classList.contains('aim') && (p === 1 || !drag || drag.card))) { const w = off_(p, b, x, y); if (w < least) { least = w; hit = b; } }
  return hit;
}
const bodyAt = (x, y, wide = 0) => near(x, y) ?? those(() => true).map(([p, b]) => [off_(p, b, x, y), b]).filter(([w]) => w <= wide).sort((a, b) => a[0] - b[0])[0]?.[1] ?? null; // yours first: they stand in front. wide: so many pixels beside a body still mean it
function drop(e, ok) {
  if (e.pointerId !== drag?.finger) return;
  if (drag.on && !drag.card && !drag.hit) drag.hit = document.elementFromPoint(e.clientX, e.clientY)?.closest('#f1 .aim,#top.aim') ?? near(e.clientX, e.clientY); // the finger has not moved since the drag was taken up
  const g = drag; drag = null; for (const b of held.values()) b.classList.remove('under'); if (!g.on && g.slid && ok) { dragged = true; setTimeout(() => { dragged = false; }, 40); g.b.onclick(); return; } if (!g.on) { if (g.wait && ok && busy && d.player === ME && d.winner === null) { const b = document.elementFromPoint(e.clientX, e.clientY)?.closest('#f1 [data-z],#top'); if (b || e.clientY < innerHeight * 0.4) later = { z: g.z, id: d.me.field[g.z]?.id, t: b?.dataset.z === undefined ? null : +b.dataset.z }; } return; } // drawn while the last move was still being shown: the blow follows as soon as it may
  dragged = true; setTimeout(() => { dragged = false; }, 40); $('ghost').hidden = true; g.b.classList.remove('held'); document.body.classList.remove('drag'); g.hit?.classList.remove('over');
  const y = e.clientY, c = g.card;
  if (!ok || !mine()) { pick = null; return d && draw(); }
  if (!c) { if (g.hit) return attack(g.z, g.hit.id === 'top' ? null : +g.hit.dataset.z); if (d.direct(g.z) && y < innerHeight * 0.4) return attack(g.z, null); pick = { z: g.z }; return draw(); }
  if (y > innerHeight - 46) { pick = null; return draw(); } // back to the others
  if (!g.hit && bed(c, e.clientX, y)) { if (settable(c)) return act({ a: 'set', id: c.id }); pick = tappedCard(c); return draw(); } // behind your monsters a card is set, even if it could be played now
  if (pick?.mode) return g.hit ? g.hit.onclick({ target: g.hit }) : draw();
  if (pick?.give) { const z = g.hit?.dataset.z; if (z !== undefined && !pick.give.includes(+z)) pick.give = swap(c, pick.give, +z); return summon(c, false, z === undefined ? undefined : +z); } // let go over one of yours: that one is given, and it stands in its place
  if (g.hit && !g.hit.dataset.land && g.hit.dataset.z !== undefined && d.canDock(c) && d.docks().includes(+g.hit.dataset.z)) return act({ a: 'dock', id: c.id, z: +g.hit.dataset.z }); // let go over a machine it snaps on
  if (c.type === 'monster' && !d.canSummon(c)) { pick = null; return draw(); }
  if (c.type === 'spell') return playable(c) ? playSpell(c) : act({ a: 'set', id: c.id });
  summon(c, false, g.hit ? +g.hit.dataset.land : undefined);
}
// A tap counts even when the button under the finger is drawn anew between touching and letting go (an iPhone would drop it),
// and the end of the turn is remembered while your own last move is still being shown. Touched again, it is forgotten.
let under = null, clicked = 0, helped = null, soon = false, later = null; // later: { z, id, t } a blow that waits for the end of what is being shown
const ready_ = (on) => { later = null; soon = on; $('end').classList.toggle('soon', on); };
const way_ = (b) => { if (b.closest('#calls')) return null; if (b.id) return `#${b.id}`; const k = ['z', 'id', 'back', 'slug', 'land', 'act'].find((x) => b.dataset[x] !== undefined), o = b.parentElement?.closest('[id]'); return k && o ? `#${o.id} [data-${k}="${b.dataset[k]}"]` : null; };
addEventListener('pointerdown', (e) => { const b = e.target.closest?.('#table button'); under = { b, q: b && way_(b), x: e.clientX, y: e.clientY }; }, true);
addEventListener('click', (e) => { if (!e.isTrusted) return; const b = e.target.closest?.('button'), q = b && way_(b); if (helped && helped.q === q && Date.now() - helped.t < 400) { e.stopPropagation(); e.preventDefault(); } else if (b) clicked = Date.now(); helped = null; }, true);
addEventListener('pointerup', (e) => {
  const u = under, t = Date.now(), t_ = performance.now(); under = null; if (!d || !u || drag?.on || Math.hypot(e.clientX - u.x, e.clientY - u.y) > 12) return;
  if (busy && d.player === ME && d.winner === null && !chance && !fast) { const r = $('end').getBoundingClientRect(), k = 12; if (e.clientX > r.left - k && e.clientX < r.right + k && e.clientY > r.top - k && e.clientY < r.bottom + k && getComputedStyle($('end')).visibility === 'visible') return t_ >= locked && ready_(!soon); if (u.b) ready_(false); }
  if (u.q && !u.b.isConnected) setTimeout(() => { const n = document.querySelector(u.q); if (clicked >= t || !n || n.disabled) return; helped = { q: u.q, t: Date.now() }; n.click(); }, 60);
}, true);
addEventListener('pointerup', (e) => { drop(e, true); lifted_(e, true); }); addEventListener('pointercancel', (e) => { drop(e, false); lifted_(e, false); });
addEventListener('click', (e) => { if (dragged) { e.stopPropagation(); e.preventDefault(); } }, true);
$('mat').addEventListener('click', (e) => { // upright the piles lie in the middle of the table, behind the heads of your great ones: a head that covers a pile is meant itself, the wings beside it leave the pile free
  if (!upright_.matches || !e.isTrusted || !e.target.closest('.beside,.heap,.yard') || e.target.closest('.aim')) return; const b = bodyAt(e.clientX, e.clientY);
  if (b?.closest('#f0') && Math.abs(e.clientX - mid(b)[0]) < 14) { e.stopPropagation(); tapMine(+b.dataset.z); }
}, true);
$('mat').onclick = (e) => { if (e.target.closest('button')) return; const b = bodyAt(e.clientX, e.clientY, 14); if (till && !b?.closest('#f0')) { const q = bodyAt(e.clientX, e.clientY, 36); if (q?.closest('#f0')) return q.onclick({ target: q }); if (b) return; } /* a finger that just misses somebody who could pay means him; the empty table lets go as always */ if (b) return b.onclick({ target: b }); if (pick && mine()) { pick = null; draw(); } else if (look) see(null); }; // the empty table lets go

addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (document.body.classList.contains('fight')) skip(); else if (unlog()); else if (!$('pile').hidden) shut(); else if (look) see(null); else if (pick && !busy) { pick = null; draw(); } } });
// Sideways your three piles stand where your life and the button are: the table gives way by just as much as they would be covered, and not at all where nothing is.
function clear_(side) {
  let foot = 34; const at = (k) => { const [x, y, w, h] = world.rect(ME, k); return [x, y, x + w, y + h]; }, over = (a, b) => Math.min(a[2], b[2]) > Math.max(a[0], b[0]) - 3 && Math.min(a[3], b[3]) > Math.max(a[1], b[1]) - 3;
  const low = $('low').getBoundingClientRect(), life_ = [low.left, low.top, Math.max(low.right, low.left + 164), low.bottom], notch = parseFloat(getComputedStyle($('low')).left) > 40 ? 48 : 0, wide_ = parseFloat(getComputedStyle($('end')).getPropertyValue('--key')) || 68; // the life may still get a digit more, and the button is narrower while the other one plays
  const key = () => { const r = $('side').getBoundingClientRect(), y = (r.top + r.bottom) / 2; return [r.right - wide_, y - wide_ / 2, r.right, y + wide_ / 2]; }, corner = (on) => $('side').classList.toggle('corner', on), under = () => ['deck', 'grave'].reduce((n, k) => { const a = at(k), b = key(); return over(a, b) ? Math.max(n, a[2] - b[0] + 3) : n; }, 0);
  corner(false); world.resize([4, side, foot, side]); if (under() > innerWidth * 0.05) { corner(true); if (under()) corner(false); } // on a narrow one the button goes down into the corner, if there is room under the deck
  for (let i = 0; i < 12; i++) {
    const e = at('extra'), up = over(e, life_) ? e[3] - life_[1] + 3 : 0, by = Math.max(0, notch - e[0], at('deck')[2] - innerWidth + notch, under()); if (up < 0.5 && by < 0.5) return;
    foot += up; side += by; world.give([4, side, foot, side]);
  }
}
// Keep the table clear of the hand and the plates.
function fit() {
  safe_ = null;
  const wide = innerWidth > innerHeight, flat = wide && innerHeight < 560;
  if (innerWidth > 1000 && !flat) world.resize([20, 190, 74, 190]); else if (wide) clear_(Math.round(Math.min(160, innerWidth * 0.165))); else world.resize([54, 6, 96, 6], innerHeight - Math.min($('side').getBoundingClientRect().top, $('low').getBoundingClientRect().top));
  if (till) room_(); settle(); room4();
}
addEventListener('resize', () => { if (d && !document.body.classList.contains('choosing')) fit(); });

// An unfinished duel against the computer survives a reload. Kept twice: in this tab, so that another one cannot take it away, and for the next visit, where the last one to move counts.
const KEEP = ['ask', 'chain', 'side', 'turn', 'player', 'phase', 'winner', 'ids', 'studied', 'rolls'], SAVE = CROWD ? 'mythos-crowd-duel-1' : ROYALE ? 'mythos-royale-duel-1' : 'mythos-duel-7', LEFT_ = CROWD ? 'mythos-crowd-left' : ROYALE ? 'mythos-royale-left' : 'mythos-left', tab = Math.random().toString(36).slice(2), places = [() => sessionStorage, () => localStorage];
const peek = (at) => { try { return JSON.parse(at()[SAVE].replaceAll('"monopard"', '"behemotor"')); } catch { return null; } }; // a duel from before the new rows: Monopard has left Racer, Behemotor stands there with the same numbers
const forget = () => { for (const at of places) if (peek(at)?.by === tab) try { at().removeItem(SAVE); } catch {} };
function save() {
  if (link?.next) return d.winner !== null && royale.duel?.won(d.winner === ME); if (pal) return; if (d.winner !== null) { if (d.winner === ME) score(); royale?.duel?.won(d.winner === ME); return forget(); } // a win counts from the deciding move on, not from its last picture
  const t = JSON.stringify({ by: tab, names, arena, seed: d.seed, log: log.rows, slugs: Object.keys(d.cards), ...Object.fromEntries(KEEP.map((k) => [k, d[k]])) }); for (const at of places) try { at()[SAVE] = t; } catch {}
}
const fits = (o) => { try { return !o.side.some(outdated) && o.names.every((n) => decks[n]) && o.side.every((p) => p.life > 0 && p.field.length === RULES.zones && p.back.length === RULES.zones) && o.side.every((p) => [...p.deck, ...p.hand, ...p.field, ...p.grave, ...(p.extra ?? [])].every((c) => !c?.slug || cards.some((q) => q.slug === c.slug))); } catch { return false; } };
const gone_home = () => { try { return !!localStorage[LEFT_]; } catch { return false; } }; // the duel was left on purpose: the start page offers it
const stored = () => places.map(peek).find(fits) ?? null; // the duel the start page offers to go on with
function restore() {
  const o = stored(); if (!o) return false;
  try {
    game++; names = o.names; arena = o.arena; ME = 0; pal = busy = false; pick = prize = null; gone = ''; seen = new Set(); used(); d = new Duel(cards, [], [], Date.now(), names); for (const k of KEEP) d[k] = o[k] ?? d[k]; renew(d); d.seed = o.seed; minds(); royale?.duel?.tune?.(d, true); log.rows = o.log;
    open('late'); return true;
  } catch { return false; }
}

const res = await fetch(BASE + 'index.json'); if (!res.ok) throw new Error('No list of monsters');
cards = (await res.json()).filter((c) => c.web).map(knit); world.known(cards); lobby.know(cards);
for (const n of Object.keys(DECK)) { const l = cards.filter((c) => c.deck === n).sort((a, b) => a.level - b.level); if (l.length > 4 && STYLES[n]) { decks[n] = l.filter((c) => !c.extra && c.role !== 'token' && c.role !== 'form'); fused[n] = l.filter((c) => c.extra); } }
const home = () => document.body.classList.contains('choosing'); window.load?.watch(() => (home() ? lobby.part : world.progress));
if (ROYALE) { royale = (await import('./match.js')).createMatch({ $, el, decks: Object.keys(decks), cards, world, sound, begin, restore, lay: lay_for, crowd: CROWD, online: () => online(), stock: whole, wire: (l) => { link = l; }, stop: () => { /* the clock or a friend may end a duel in the middle of its entrance, or with a sheet open */ game++; link = null; level = null; $('meet').hidden = $('tilt').hidden = $('pile').hidden = $('log').hidden = $('setup').hidden = $('sure').hidden = true; $('banner').replaceChildren(); lobby.off(); if (d) world.reset(); world.stop(); }, get d() { return d; }, get me() { return ME; }, get busy() { return busy; }, leave: () => choose(), hide: () => { document.body.classList.remove('choosing'); }, get fast() { return fast; }, seed: +/[?&]seed=(\d+)/.exec(location.search)?.[1] || null /* a test wants the same match again */ }); await royale.start(); }
else if (!(await resume())) { asked = invitation(); if (asked) choose(); else if (gone_home() || !restore()) choose(); }
// For automated checks only: whoever plays a friend should not find the other's hand in one line of the console.
if (navigator.webdriver || /[?&](phone)?test\b/.test(location.search)) window.game = { get royale() { return royale; }, get later() { return later; }, log, settle, get d() { return d; }, get busy() { return busy; }, get world() { return world; }, get me() { return ME; }, begin, show, styleSign, over, lobby, set pace(x) { pace = x; }, set fast(x) { fast = x; if (x) world.stop(); }, take: (n) => lobby.take(n), draw, act, role };
begun = true; online().catch(() => {}); // here already when somebody taps: a phone opens its sharing sheet only within the touch
export const ready = royale ? royale.ready : Promise.race([world.ready, lobby.seen]), missing = () => !royale && !home() && world.missing; // when the first whole picture is there: the painting of a deck, or the table of a duel that goes on

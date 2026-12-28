// The way in: the pile of cards beside the name of the game, then the painting of the deck with which home opens, its name, its one line, and its idea as real cards that turn face up while everything arrives. The line under them opens into the key Duel.
// It needs nothing of the duel, so it is there long before the table is. The page itself says how much has come: window.load in index.html.
import { titleOf } from '../viewer/look.js';
import { SAY, WALK, rule } from './decks.js';
import { knit } from './rules.js';
import { NEW, calm, colour, ideaSign, load as fetched, long, paint, rem, row, scene, tile } from './stage.js';

const $ = (id) => document.getElementById(id), box = $('load'), wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), now = () => performance.now();
let deck = ''; for (const at of [() => sessionStorage, () => localStorage]) try { deck ||= JSON.parse(at()['mythos-duel-7'] ?? 'null')?.names[0]; } catch {} try { deck ||= localStorage['mythos-deck']; } catch {} if (!WALK.includes(deck)) deck = 'Dragon'; // as home chooses it: a duel that waits comes first (SAVE in table.js)
let quick = false; try { quick = !!sessionStorage['mythos-in']; sessionStorage['mythos-in'] = 1; } catch {} // the same tab again, for example after a reload: no ceremony
const LOGO = quick ? 350 : 1050, BRING = quick ? 500 : 1500; let shown = 0, goal = null, turned, start = 0, cards = []; const all = new Promise((ok) => { turned = ok; });
addEventListener('pointerdown', () => { if (goal) goal.hurry = true; }, { capture: true, passive: true }); // a touch does not wait for the show, only for what is needed

const who = fetch('assets/monsters/index.json').then((r) => r.json()).then((raw) => { const l = raw.map(knit); return [l, Object.fromEntries(l.map((c) => [c.slug, c]))]; });
(async () => {
  const [l, by] = await who; NEW?.know(l); colour(deck); await Promise.race([Promise.all([fetched(tile(deck)), fetched(scene(deck)), document.fonts.load('800 40px "Alegreya SC"').catch(() => {})]), wait(Math.max(0, 1500 - now()))]); await wait(Math.max(0, LOGO - now())); if (box.hidden || table()) return; // no painting over a table that is already there
  document.body.dataset.s ??= 'load'; paint(deck, 'load', { ms: 0 }); const b = $('bring'), tell = row(deck, rule(deck, l), by, { turn: true }); b.querySelector('.nm').textContent = titleOf(deck); b.querySelector('.nm').style.setProperty('--long', long(titleOf(deck))); b.querySelector('.ln').replaceChildren(...[ideaSign(deck)].filter(Boolean), SAY[deck]); $('shows').replaceChildren(tell); cards = [...tell.querySelectorAll('.turner')];
  b.hidden = false; $('boot').classList.add('out'); start = now(); requestAnimationFrame(step);
})().catch(() => {});
// The line is what has really come, but never faster than the eye; the cards turn with it, the great one last.
function step() {
  if (box.hidden) return; if (goal && table()) return turned(); const t = (now() - start) / BRING, p = goal ? 1 : window.load.part * 0.94; shown = Math.max(shown, goal?.hurry ? 1 : Math.min(p, t)); $('bar').style.setProperty('--p', shown.toFixed(3)); box.setAttribute('aria-valuenow', Math.round(shown * 100));
  cards.forEach((c, i) => { if (shown >= (i + 1) / (cards.length + 0.15)) c.classList.add('up'); }); if (goal && shown >= 1) { for (const c of cards) c.classList.add('up'); setTimeout(turned, goal.hurry || calm() ? 60 : 640); return; } requestAnimationFrame(step);
}
const table = () => !document.body.classList.contains('choosing'); // a duel that goes on or has begun meanwhile: the show is over at once
window.load.full = async () => { goal = { hurry: false }; while (!start && !box.hidden && !table()) await wait(30); if (!table()) return all; }; // everything is here: resolves when the last card lies open
window.load.leave = async () => {
  if (table() && document.body.dataset.s === 'load') delete document.body.dataset.s;
  const home = document.body.dataset.s === 'home', col = $('ask'), mine = $('bring').querySelector('.nm'), end = () => { box.hidden = true; $('bring').hidden = true; NEW?.again(); }; $('boot').remove(); box.classList.add('leaving'); if (!home || calm() || !col.textContent || col.textContent !== mine.textContent) { box.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, fill: 'both' }).finished.then(end, end); return; }
  const by = col.getBoundingClientRect().bottom - mine.getBoundingClientRect().bottom, key = $('play'), k = key.offsetHeight, o = { duration: 420, easing: 'cubic-bezier(.35,.1,.15,1)', fill: 'both' }; $('start').classList.add('opens');
  $('shows').animate([{ opacity: 1 }, { opacity: 0 }], { duration: 150, fill: 'both' }); mine.style.visibility = $('bring').querySelector('.ln').style.visibility = $('bar').style.visibility = 'hidden'; for (const e of [col, $('way')]) e.animate([{ transform: `translateY(${-by}px)` }, { transform: 'none' }], o); // home's own name goes on from where this one stood
  key.animate([{ clipPath: `inset(${k / 2 - rem() * 0.2}px 0 round 2px)` }, { clipPath: `inset(-24px -24px round ${rem() * 1.4}px)` }], { duration: 400, easing: 'cubic-bezier(.3,.7,.15,1)' }); await wait(430); end(); $('start').classList.remove('opens');
};

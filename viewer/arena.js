// The gallery: any two monsters on the ring, with Attack and Defend.
import { createStage } from './stage.js';
import { DECK, BASE, el, short, monsterCard } from './look.js';

const $ = (id) => document.getElementById(id), want = {}, stage = createStage($('view'));
let cards = [], picking = 'you', deck = '', turn = 0;

function draw() {
  for (const w of ['you', 'foe']) {
    const c = want[w], p = $(w), [bg, fg] = DECK[c.deck];
    p.firstChild.textContent = short(c); p.lastChild.textContent = `ATK ${c.atk} / DEF ${c.defense}`;
    p.style.cssText = `--c:${bg};--t:${fg}`; p.setAttribute('aria-pressed', picking === w);
    p.setAttribute('aria-label', `${w === 'you' ? 'Left' : 'Right'} monster: ${c.name}. Choose a card to change it.`);
  }
  $('tabs').replaceChildren(...Object.keys(DECK).filter((n) => cards.some((c) => c.deck === n)).map((n) => {
    const b = el('button', '', n); b.style.cssText = `--c:${DECK[n][0]};--t:${DECK[n][1]}`; b.setAttribute('aria-pressed', n === deck); b.onclick = () => { deck = n; draw(); }; return b;
  }));
  $('hand').replaceChildren(...cards.filter((c) => c.deck === deck).map((c) => {
    const b = el('button'); b.append(monsterCard(c)); b.setAttribute('aria-label', c.name); b.setAttribute('aria-pressed', want[picking] === c);
    b.onclick = () => { if (!stage.busy) { want[picking] = c; draw(); place(); } }; return b;
  }));
}
async function place() {
  const me = ++turn; buttons(false);
  try { await Promise.all([stage.load(want.you), stage.load(want.foe)]); if (me !== turn) return; await stage.place(want.you, want.foe); $('msg').textContent = ''; buttons(true); }
  catch (e) { console.error(e.message); if (me === turn) $('msg').textContent = 'That monster could not be loaded. Choose another card.'; }
}
const buttons = (on) => { $('atk').disabled = $('def').disabled = !on; };
async function go(o) { if (stage.busy) return; buttons(false); await stage.fight(o); buttons(true); }
$('atk').onclick = () => go({ who: 'you' });
$('def').onclick = () => go({ who: 'foe', guard: true });
for (const w of ['you', 'foe']) $(w).onclick = () => { picking = w; deck = want[w].deck; draw(); };

cards = await (await fetch(BASE + 'index.json')).json();
cards.sort((a, b) => a.level - b.level);
const q = new URLSearchParams(location.search), by = (s) => cards.find((c) => c.slug === s);
want.you = by(q.get('you')) ?? cards.at(-1); want.foe = by(q.get('foe')) ?? cards.filter((c) => c.deck !== want.you.deck).at(-1) ?? cards[0];
deck = want.you.deck; draw(); await place(); stage.run();
window.arena = { stage, want }; // for automated checks

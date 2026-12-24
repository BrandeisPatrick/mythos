// The table: shows the duel, takes the player's moves, plays the rival's, and moves in on the arena for battles.
import { Duel, buildDeck, think, SPELLS, STYLES } from './rules.js';
import { DECK, ELEMENT, BASE, FACE, el, short, monsterCard, spellCard, cardBack } from '../viewer/look.js';
import { createStage, role } from '../viewer/topdown.js';

const $ = (id) => document.getElementById(id), ME = 0;
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms * pace));
let pace = 1, cards = [], decks = {}, d = null, names = [], pick = null, busy = false, stage = null, fast = false, seen = new Set();

// ------------------------------------------------------------ drawing the table
const spellName = (kind, p) => (kind === 'field' ? DECK[names[p]][2] : SPELLS[kind].name);
const spellFace = (kind, p) => spellCard(SPELLS[kind], spellName(kind, p), names[p]);
const face = (c, p) => (c.type === 'spell' ? spellFace(c.kind, p) : monsterCard(d.cards[c.slug]));
const mine = () => d.player === ME && !busy && d.winner === null;

function draw() {
  $('life0').textContent = d.side[0].life; $('life1').textContent = d.side[1].life;
  $('backs').replaceChildren(...d.side[1].hand.map(cardBack));
  $('backs').setAttribute('aria-label', `${d.side[1].hand.length} cards in the rival's hand`);
  for (const p of [0, 1]) {
    $('f' + p).replaceChildren(...order(p).map((z) => zone(p, z)));
    $('b' + p).replaceChildren(...order(p).map((z) => { const s = el('div'); if (d.side[p].back[z]) s.append(cardBack()); return s; }));
    $('mat').style.setProperty(p ? '--away' : '--home', d.side[p].ground ? `color-mix(in oklab, ${DECK[names[p]][0]} 48%, #1b0f14)` : '');
  }
  $('line').replaceChildren(...[1, 0].map((p) => el('span', '', d.side[p].ground ? `${DECK[names[p]][2]} +500` : '')));
  $('hand').replaceChildren(...d.side[ME].hand.map(handCard));
  $('end').disabled = !mine();
  tell();
}
const order = (p) => (p ? [4, 3, 2, 1, 0] : [0, 1, 2, 3, 4]); // the rival's side is seen from across the table
function zone(p, z) {
  const m = d.side[p].field[z];
  if (!m) return el('div');
  const b = el('button'), c = d.cards[m.slug];
  b.dataset.z = z;
  b.append(m.hidden ? cardBack() : monsterCard(c, d.atk(p, m), d.def(p, m)));
  if (!m.hidden && c.battle) { const f = new Image(); f.alt = ''; f.className = `figure ${role(c)}`; f.src = `${BASE}${c.slug}/battle/${p === ME ? 'you' : 'foe'}.webp`; b.append(f); b.classList.add('stands'); }
  if (m.pos === 'def') b.classList.add('def');
  b.setAttribute('aria-label', `${p ? 'Rival' : 'Your'} ${m.hidden && p ? 'face-down monster' : `${c.name}, ATK ${d.atk(p, m)}, DEF ${d.def(p, m)}`}, ${m.pos === 'atk' ? 'attack' : 'defence'} position`);
  if (mine()) {
    if (p === ME) {
      if (pick?.mode === 'tribute') { b.classList.add('aim'); b.setAttribute('aria-pressed', pick.give.includes(z)); }
      else if (pick?.mode === 'equip') { if (!m.hidden) b.classList.add('aim'); }
      else { b.setAttribute('aria-pressed', pick?.z === z); if (d.canAttack(z)) b.classList.add('can'); }
      if (m.attacked || m.stuck) b.classList.add('rest');
    } else if (pick?.z !== undefined && d.canAttack(pick.z)) b.classList.add('aim');
  }
  b.onclick = () => (p === ME ? tapMine(z) : tapRival(z));
  return b;
}
function handCard(c) {
  const b = el('button'), ok = mine() && (c.type === 'spell' ? d.canPlay(c) : d.canSummon(c));
  b.append(face(c, ME)); b.dataset.id = c.id;
  if (mine() && !ok) b.classList.add('no');
  b.setAttribute('aria-pressed', pick?.id === c.id);
  b.setAttribute('aria-label', c.type === 'spell' ? spellName(c.kind, ME) : d.cards[c.slug].name);
  b.onclick = () => { if (busy) return; pick = pick?.id === c.id ? null : { id: c.id, card: c }; draw(); };
  return b;
}
// The words and buttons for whatever is selected.
function tell() {
  const acts = [], add = (t, f) => { const b = el('button', '', t); b.onclick = f; acts.push(b); };
  let text = '', big = null;
  if (pick?.card) {
    const c = pick.card;
    big = face(c, ME);
    if (c.type === 'spell') {
      text = SPELLS[c.kind].text;
      if (mine() && d.canPlay(c)) { if (pick.mode === 'equip') text = 'Choose a monster to arm.'; else add(SPELLS[c.kind].trap ? 'Set' : 'Play', () => playSpell(c)); }
    } else {
      const cost = d.cost(c, ME);
      text = d.cards[c.slug].lore ?? '';
      if (pick.mode === 'tribute') text = `Choose ${cost - pick.give.length} of your monsters to give up.`;
      else if (mine() && d.canSummon(c)) { add('Summon', () => summon(c, false)); add('Set', () => summon(c, true)); }
      else if (mine() && d.phase === 'main' && !d.me.summoned && cost) text = `Needs ${cost} of your monsters as tribute.`;
    }
  } else if (pick?.z !== undefined || pick?.rival !== undefined) {
    const p = pick.rival !== undefined ? 1 : ME, z = pick.rival ?? pick.z, m = d.side[p].field[z];
    if (m) {
      const c = d.cards[m.slug], known = p === ME || !m.hidden;
      big = known ? monsterCard(c, d.atk(p, m), d.def(p, m)) : cardBack(); text = known ? c.lore ?? '' : '';
      if (p === ME && mine()) {
        if (d.canAttack(z)) { if (d.foe.field.some(Boolean)) text = 'Choose a target.'; else add('Attack', () => attack(z, null)); }
        if (d.canTurn(z)) add(m.pos === 'atk' ? 'Defend' : 'To attack', () => act(() => d.turnTo(z)));
      }
    }
  }
  if (!pick) text = `${STYLES[names[ME]].name}: ${STYLES[names[ME]].text}`;
  $('big').replaceChildren(big ?? cardBack()); $('lore').textContent = text; $('acts').replaceChildren(...acts);
}

// ------------------------------------------------------------ the player's moves
function tapMine(z) {
  if (busy) return;
  if (pick?.mode === 'tribute') {
    const g = pick.give, i = g.indexOf(z);
    if (i >= 0) g.splice(i, 1); else g.push(z);
    const c = pick.card;
    if (g.length === d.cost(c)) { const hidden = pick.hidden; return act(() => d.summon(c.id, { hidden, tributes: g })); }
    return draw();
  }
  if (pick?.mode === 'equip') { if (d.me.field[z].hidden) return; const { id } = pick.card; return act(() => d.play(id, z)); }
  pick = pick?.z === z ? null : { z }; draw();
}
function tapRival(z) {
  if (busy) return;
  if (mine() && pick?.z !== undefined && d.canAttack(pick.z)) return attack(pick.z, z);
  pick = pick?.rival === z ? null : { rival: z }; draw();
}
function summon(c, hidden) {
  if (d.cost(c)) { pick = { id: c.id, card: c, mode: 'tribute', give: [], hidden }; return draw(); }
  act(() => d.summon(c.id, { hidden }));
}
function playSpell(c) {
  if (c.kind === 'equip') { pick = { id: c.id, card: c, mode: 'equip' }; return draw(); }
  act(() => d.play(c.id));
}
const attack = (z, t) => act(() => d.attack(z, t));

async function act(move) {
  if (busy || d.winner !== null) return;
  busy = true;
  let ev;
  try { ev = move(); } catch (e) { busy = false; $('lore').textContent = e.message; return; }
  pick = null;
  await show(ev);
  busy = false; draw(); save();
  if (d.player !== ME) rival();
}
async function rival() {
  busy = true; draw();
  while (d.player !== ME && d.winner === null) {
    await wait(550);
    const next = think(d);
    await show(next ? next() : d.finish());
  }
  busy = false; draw(); save();
}

// ------------------------------------------------------------ showing what happened
const spot = (p, z) => $('f' + p).children[order(p).indexOf(z)];
async function show(events) {
  for (let i = 0; i < events.length; i++) {
    const e = events[i];
    if (e.e === 'turn') { draw(); await banner(el('span', '', e.p === ME ? 'Your turn' : 'Rival’s turn'), 700); }
    if (e.e === 'summon') {
      draw(); spot(e.p, e.z).classList.add('in');
      if (!e.hidden) stageLoad(e.slug, e.p);
      await wait(420);
      if (!e.hidden && d.cards[e.slug].level >= 7 && !seen.has(e.slug + e.p)) { seen.add(e.slug + e.p); await entrance(e); }
    }
    if (e.e === 'position') { draw(); await wait(300); }
    if (e.e === 'set') { draw(); await wait(300); }
    if (e.e === 'spell') await banner(spellFace(e.kind, e.p), 950);
    if (e.e === 'snare') await banner(spellFace(e.kind, e.p), 1100);
    if (e.e === 'style') await banner(el('span', 'style', STYLES[names[e.p]].name), 650);
    if (e.e === 'coin') await banner(el('span', 'style', e.heads ? 'Heads: +1200' : 'Tails'), 700);
    if (e.e === 'boost') { draw(); for (const s of $('f' + e.p).children) if (s.dataset.z) s.classList.add('grow'); await wait(420); }
    if (e.e === 'rise') { draw(); spot(e.p, e.z).classList.add('in'); stageLoad(e.slug, e.p); await wait(420); }
    if (e.e === 'gale' || e.e === 'hush') { draw(); await wait(300); }
    if (e.e === 'battle') await battle(e, events.slice(i + 1));
    if (e.e === 'destroy') { spot(e.p, e.z)?.classList.add('gone'); await wait(e.why === 'battle' ? 250 : 420); }
    if (e.e === 'life') {
      const l = $('life' + e.p); l.textContent = e.now; l.classList.remove('hit', 'up'); void l.offsetWidth; l.classList.add(e.by < 0 ? 'hit' : 'up');
      await wait(380);
    }
    if (e.e === 'win') { draw(); await wait(500); over(e.p); }
  }
  draw();
}
async function banner(node, ms) { $('banner').replaceChildren(node); await wait(ms); $('banner').replaceChildren(); }

function stageLoad(slug, p, moves) {
  if (!d.cards[slug].battle) return Promise.resolve(null);
  stage ??= createStage($('view'));
  return stage.load(d.cards[slug], p === ME ? 'you' : 'foe', moves).catch(() => null); // no pictures: the duel still works on the table
}
// Bring the pictures in, or give up after a while so that a slow connection never stops the duel.
async function ready(...pairs) {
  if (fast) return false;
  const all = Promise.all(pairs.map((x) => stageLoad(...x)));
  const got = await Promise.race([all, new Promise((ok) => setTimeout(() => ok(null), 9000))]);
  return !!got && got.every(Boolean);
}
const plate = (p, c, n) => { const v = $('vs' + p); v.replaceChildren(); if (c) v.append(short(c), el('strong', '', n)); };
async function battle(e, rest) {
  const a = d.cards[e.slug], t = e.foe && d.cards[e.foe], left = e.p === ME;
  const el0 = spot(e.p, e.z); el0?.classList.add('in');
  if (!(await ready([e.slug, e.p], ...(e.foe ? [[e.foe, 1 - e.p, e.pos === 'def' ? ['idle', 'defend'] : ['idle']]] : [])))) return clash(e);
  await stage.place(left ? a : t ?? null, left ? t ?? null : a, left ? 'you' : 'foe', e.pos === 'def');
  plate(e.p, a, e.atk); plate(1 - e.p, t, e.against);
  $('harm').textContent = '';
  document.body.classList.add('fight'); stage.run();
  await wait(450);
  const fall = rest.filter((x) => x.e === 'destroy' && x.why === 'battle').map((x) => (x.p === ME ? 'you' : 'foe'));
  const loss = rest.find((x) => x.e === 'life');
  await stage.fight({ who: left ? 'you' : 'foe', guard: e.pos === 'def', fall, onHit: () => { if (loss) $('harm').textContent = loss.by; } });
  document.body.classList.remove('fight'); await wait(180); stage.stop();
}
async function clash(e) { // the same battle without pictures
  const t = e.target !== undefined ? spot(1 - e.p, e.target) : null;
  t?.classList.add('aim'); await banner(el('span', '', e.direct ? `${e.atk}` : `${e.atk} : ${e.against}`), 900);
}
async function entrance(e) {
  if (!(await ready([e.slug, e.p]))) return;
  const c = d.cards[e.slug], left = e.p === ME;
  await stage.place(left ? c : null, left ? null : c, left ? 'you' : 'foe');
  plate(e.p, c, d.atk(e.p, e)); plate(1 - e.p, null);
  $('harm').textContent = ''; document.body.classList.add('fight'); stage.run();
  await wait(350);
  await stage.fight({ who: left ? 'you' : 'foe' });
  document.body.classList.remove('fight'); await wait(180); stage.stop();
}
$('skip').onclick = () => stage?.skip();

// ------------------------------------------------------------ start and end
function over(winner) {
  $('over').hidden = false; $('over').querySelector('h2').textContent = winner === ME ? 'You win' : 'You lose';
  try { localStorage.removeItem('mythos-duel-2'); } catch {}
  $('again').focus();
}
function begin(mine, theirs, seed) {
  names = [mine, theirs]; pick = null; seen = new Set(); busy = false;
  d = new Duel(cards, buildDeck(decks[mine], mine), buildDeck(decks[theirs], theirs), seed, names);
  d.begin(); open();
}
function open() {
  document.body.classList.remove('choosing'); $('table').inert = false; $('over').hidden = true;
  draw(); save();
  if (d.player !== ME) rival();
}
function choose() {
  document.body.classList.add('choosing'); $('table').inert = true; $('over').hidden = true;
  const n = Object.keys(decks).length; $('decks').style.setProperty('--n', [5, 4, 3].find((k) => n % k === 0) ?? 5); // full rows
  $('decks').replaceChildren(...Object.entries(decks).map(([name, list]) => {
    const b = el('button'), boss = list.at(-1), i = el('i'), [f, ft] = DECK[name], [g1, g2] = ELEMENT[boss.attribute];
    b.style.cssText = `--f:${f};--ft:${ft};--g1:${g1};--g2:${g2}`;
    if (boss.card) { const im = new Image(); im.alt = ''; im.src = `${BASE}${boss.slug}/${boss.card}`; im.style.objectPosition = `${FACE[boss.slug] ?? 50}% 50%`; i.append(im); }
    b.append(i, el('b', '', name), el('em', '', STYLES[name].way), el('p', '', STYLES[name].text));
    b.onclick = () => { const others = Object.keys(decks).filter((n) => n !== name); begin(name, others[Math.floor(Math.random() * others.length)] ?? name); };
    return b;
  }));
}
$('end').onclick = () => act(() => d.finish());
$('again').onclick = () => begin(...names);
$('other').onclick = choose;
addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (document.body.classList.contains('fight')) stage?.skip(); else if (pick && !busy) { pick = null; draw(); } } });

// An unfinished duel survives a reload.
const KEEP = ['side', 'turn', 'player', 'phase', 'winner', 'ids', 'called', 'studied'];
function save() { if (d.winner !== null) return; try { localStorage['mythos-duel-2'] = JSON.stringify({ names, slugs: Object.keys(d.cards), ...Object.fromEntries(KEEP.map((k) => [k, d[k]])) }); } catch {} }
function restore() {
  try {
    const s = JSON.parse(localStorage['mythos-duel-2']);
    if (!s.names.every((n) => decks[n]) || !s.side.every((p) => [...p.deck, ...p.hand, ...p.field, ...p.grave].every((c) => !c?.slug || cards.some((q) => q.slug === c.slug)))) return false;
    names = s.names; d = new Duel(cards, [], [], Date.now(), names); for (const k of KEEP) d[k] = s[k];
    open(); return true;
  } catch { return false; }
}

const res = await fetch(BASE + 'index.json');
cards = await res.json();
for (const n of Object.keys(DECK)) { const l = cards.filter((c) => c.deck === n).sort((a, b) => a.level - b.level); if (l.length > 2 && STYLES[n]) decks[n] = l; }
if (!restore()) choose();
// For automated checks.
window.game = { get d() { return d; }, get busy() { return busy; }, get stage() { return stage; }, begin, set pace(x) { pace = x; }, set fast(x) { fast = x; }, draw, act };

// The table: shows the duel on the 3D battleground, takes the player's moves, plays the rival's or passes a friend's on.
// ME is this player's side in the rules (a guest in a shared duel is side 1); on the screen and in the scene side 0 is always yours.
import { Duel, buildDeck, think, spellOf, STYLES, RULES } from './rules.js';
import { DECK, ELEMENT, BASE, FACE, HEAD, GROUNDS, el, short, emblem, monsterCard, spellCard, cardBack } from '../viewer/look.js';
import { createWorld, role } from './world.js';

const $ = (id) => document.getElementById(id);
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms * pace));
let ME = 0, pace = 1, cards = [], decks = {}, d = null, names = [], pick = null, busy = false, fast = false, seen = new Set(), arena = '', link = null, inbox = [], game = 0;
const s = (p) => (p === ME ? 0 : 1), world = createWorld($('view'));

// ------------------------------------------------------------ how much of the show you want
const CAMS = { smart: 'Camera: key moments', film: 'Camera: always close', board: 'Camera: board only' };
let cam = 'smart'; try { cam = CAMS[localStorage['mythos-cam']] ? localStorage['mythos-cam'] : 'smart'; } catch {}
const camera = () => { $('cam').dataset.cam = cam; $('cam').replaceChildren(el('span', '', CAMS[cam])); };
$('cam').onclick = () => { const k = Object.keys(CAMS); cam = k[(k.indexOf(cam) + 1) % 3]; try { localStorage['mythos-cam'] = cam; } catch {} camera(); const l = $('cam').firstChild; l.className = 'told'; setTimeout(() => { l.className = ''; }, 1800); }; camera();
// The camera comes down for what matters: bosses, a monster's first blow, and blows that end a monster or the duel.
function worth(e, rest) {
  if (cam !== 'smart') return cam === 'film';
  const key = `${e.slug}${e.p}`, first = !seen.has(key); seen.add(key);
  return first || d.cards[e.slug].level >= 7 || (e.foe && d.cards[e.foe].level >= 7) || rest.some((x) => x.e === 'win');
}

// ------------------------------------------------------------ drawing
const spell = (kind, p) => spellOf(kind, names[p]), spellName = (kind, p) => (kind === 'field' ? DECK[names[p]][2] : spell(kind, p).name);
const spellFace = (kind, p) => spellCard(spell(kind, p), spellName(kind, p), names[p]);
const COUNT = { Magician: 'runes', Myth: 'seals' }; // decks that gather something, shown beside the name plate
const face = (c, p) => (c.type === 'spell' ? spellFace(c.kind, p) : monsterCard(d.cards[c.slug]));
const mine = () => d.player === ME && !busy && d.winner === null;

function life(p, now = d.side[p].life) { $('life' + s(p)).textContent = now; $('bar' + s(p)).style.setProperty('--v', Math.min(1, now / RULES.life)); }
// Name plate, picture of the deck's boss, and how many cards lie where.
function sign(p) {
  const q = d.side[p], f = $('face' + s(p)), boss = decks[names[p]]?.at(-1), deck = names[p];
  if (f.dataset.deck !== deck) { f.dataset.deck = deck; f.parentNode.style.setProperty('--f', DECK[deck][0]); f.replaceChildren(); if (boss?.card) { const im = new Image(); im.alt = ''; im.src = `${BASE}${boss.slug}/${boss.card}`; const [x, y, k] = HEAD[boss.slug] ?? [50, 22, 2.2]; im.style.cssText = `width:${k * 100}%;transform:translate(-${x}%,-${y}%)`; f.append(im); } }
  $(p === ME ? 'count0' : 'backs').replaceChildren(...[p !== ME && ['hand', q.hand.length, 'cards in hand'], ['deck', q.deck.length, 'cards left in the deck'], ['grave', q.grave.length, 'cards in the graveyard'], COUNT[deck] && ['runes', deck === 'Myth' ? `${q.count}/${STYLES.Myth.n}` : q.count, COUNT[deck]]].filter(Boolean).map(([k, n, say]) => { const e = el('span', k, n); if (k === 'runes') e.style.setProperty('--e', emblem(deck)); e.setAttribute('role', 'img'); e.setAttribute('aria-label', `${n} ${say}`); return e; }));
}
function draw() {
  life(0); life(1);
  $('who1').textContent = names[1 - ME]; $('who0').textContent = names[ME]; $('top').setAttribute('aria-label', link ? 'Friend' : 'Rival'); $('low').setAttribute('aria-label', 'You');
  sign(0); sign(1); $('turn').textContent = `Turn ${d.turn}`; for (const li of document.querySelectorAll('#phase li')) li.classList.toggle('now', li.dataset.phase === (d.winner === null ? d.phase : 'end'));
  for (const p of [0, 1]) {
    $('f' + s(p)).replaceChildren(...[0, 1, 2, 3, 4].map((z) => zone(p, z)));
    $('b' + s(p)).replaceChildren();
  }
  if (!fast) world.sync({ side: ME ? [d.side[1], d.side[0]] : d.side, cards: d.cards });
  $('hand').style.setProperty('--n', Math.max(d.side[ME].hand.length, 4)); $('hand').replaceChildren(...d.side[ME].hand.map(handCard));
  $('end').disabled = !mine(); document.body.classList.toggle('yours', d.player === ME);
  tell(); settle();
}
// Buttons and numbers lie exactly over the zones of the 3D table, wherever the camera is.
function settle() {
  if (!d || document.body.classList.contains('choosing')) return;
  const fight = world.mode !== 'board'; document.body.classList.toggle('fight', fight);
  if (fight) return;
  for (const p of [0, 1]) [...$('f' + p).children].forEach((b, z) => { const [x, y, w, h] = world.rect(p, z); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; b.style.width = `${w.toFixed(1)}px`; b.style.height = `${h.toFixed(1)}px`; });
}
world.onframe = settle;
function zone(p, z) {
  const m = d.side[p].field[z];
  if (!m) return el('div');
  const b = el('button'), c = d.cards[m.slug], known = p === ME || !m.hidden;
  b.dataset.z = z;
  if (known) { const n = el('span', `nums ${m.pos}`), a = d.atk(p, m), f = d.def(p, m); n.append(el('em', a > c.atk ? 'up' : a < c.atk ? 'down' : '', a), el('em', f > c.defense ? 'up' : f < c.defense ? 'down' : '', f)); b.append(n); if (m.hidden) b.classList.add('veiled'); }
  b.setAttribute('aria-label', `${p === ME ? 'Your' : 'Rival'} ${known ? `${c.name}, ATK ${d.atk(p, m)}, DEF ${d.def(p, m)}` : 'face-down monster'}, ${m.pos === 'atk' ? 'attack' : 'defence'} position`);
  if (mine()) {
    if (p === ME) {
      if (pick?.mode === 'tribute') { b.classList.add('aim'); b.setAttribute('aria-pressed', pick.give.includes(z)); }
      else if (pick?.mode === 'aim') { if (d.aims(pick.card).includes(z)) b.classList.add('aim'); }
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
  let text = '', big = null, head = '';
  if (pick?.card) {
    const c = pick.card;
    big = face(c, ME);
    if (c.type === 'spell') {
      text = spell(c.kind, ME).text;
      if (mine() && d.canPlay(c)) { if (pick.mode === 'aim') text = 'Choose one of your monsters.'; else add(spell(c.kind, ME).trap ? 'Set' : 'Play', () => playSpell(c)); }
    } else {
      const cost = d.cost(c, ME);
      text = d.cards[c.slug].lore ?? '';
      if (pick.mode === 'tribute') text = `Choose ${cost - pick.give.length} of your monsters to give up.`;
      else if (mine() && d.canSummon(c)) { add('Summon', () => summon(c, false)); add('Set', () => summon(c, true)); }
      else if (mine() && d.phase === 'main' && (!d.me.summoned || d.me.more) && cost) text = `Needs ${cost} of your monsters as tribute.`;
    }
  } else if (pick?.z !== undefined || pick?.rival !== undefined) {
    const p = pick.rival !== undefined ? 1 - ME : ME, z = pick.rival ?? pick.z, m = d.side[p].field[z];
    if (m) {
      const c = d.cards[m.slug], known = p === ME || !m.hidden;
      big = known ? monsterCard(c, d.atk(p, m), d.def(p, m)) : cardBack(); text = known ? c.lore ?? '' : '';
      if (p === ME && mine()) {
        if (d.canAttack(z)) { if (d.foe.field.some(Boolean)) text = 'Choose a target.'; if (d.direct(z)) add('Attack', () => attack(z, null)); }
        if (d.canTurn(z)) add(m.pos === 'atk' ? 'Defend' : 'To attack', () => act({ a: 'turn', z }));
      }
    }
  }
  if (big) head = big.querySelector('b')?.textContent ?? 'Face-down';
  else if (link && d.player !== ME) text = 'Your friend is thinking.';
  else { head = STYLES[names[ME]].name; text = STYLES[names[ME]].text; }
  $('big').replaceChildren(...(big ? [big] : [])); $('title').textContent = head; $('lore').textContent = text; $('acts').replaceChildren(...acts.map((b, i) => { b.className = i ? 'btn dark' : 'btn'; return b; })); $('info').classList.toggle('open', !!pick);
}

// ------------------------------------------------------------ the player's moves
function tapMine(z) {
  if (busy) return;
  if (pick?.mode === 'tribute') {
    const g = pick.give, i = g.indexOf(z);
    if (i >= 0) g.splice(i, 1); else g.push(z);
    const c = pick.card;
    if (g.length === d.cost(c)) return act({ a: 'summon', id: c.id, hidden: pick.hidden, tributes: g });
    return draw();
  }
  if (pick?.mode === 'aim') { if (!d.aims(pick.card).includes(z)) return; return act({ a: 'play', id: pick.card.id, z }); }
  pick = pick?.z === z ? null : { z }; draw();
}
function tapRival(z) {
  if (busy) return;
  if (mine() && pick?.z !== undefined && d.canAttack(pick.z)) return attack(pick.z, z);
  pick = pick?.rival === z ? null : { rival: z }; draw();
}
function summon(c, hidden) {
  if (d.cost(c)) { pick = { id: c.id, card: c, mode: 'tribute', give: [], hidden }; return draw(); }
  act({ a: 'summon', id: c.id, hidden, tributes: [] });
}
function playSpell(c) {
  if (d.aims(c)) { pick = { id: c.id, card: c, mode: 'aim' }; return draw(); }
  act({ a: 'play', id: c.id });
}
const attack = (z, t) => act({ a: 'attack', z, t });

async function act(move) {
  if (busy || d.winner !== null || d.player !== ME) return;
  busy = true;
  const g = game; let ev;
  try { ev = d.do(move); } catch (e) { busy = false; $('lore').textContent = e.message; return; }
  link?.send(move, d.check());
  pick = null; still();
  await show(ev); if (g !== game) return;
  busy = false; draw(); save();
  if (d.player !== ME) rival();
}
// While something is shown, nothing looks as if it could be tapped.
function still() { $('info').classList.remove('open'); $('acts').replaceChildren(); for (const b of document.querySelectorAll('#mat button')) { b.classList.remove('aim', 'can'); b.removeAttribute('aria-pressed'); } $('end').disabled = true; }
async function rival() {
  const g = game;
  busy = true; draw();
  while (d.player !== ME && d.winner === null) {
    let ev;
    if (link) {
      while (!inbox.length) { await new Promise((ok) => setTimeout(ok, 60)); if (g !== game) return; }
      const [move, hash] = inbox.shift();
      try { ev = d.do({ ...move, p: 1 - ME }); if (hash !== d.check()) throw new Error('differs'); } catch { return lost('The two duels no longer match.'); }
    } else { await wait(550); if (g !== game) return; const next = think(d); ev = next ? next() : d.finish(); }
    await show(ev); if (g !== game) return;
  }
  busy = false; draw(); save();
}

// ------------------------------------------------------------ showing what happened
const spot = (p, z) => $('f' + s(p)).children[z];
const ground = (deck) => { arena = deck; const n = deck.toLowerCase(); if (!fast) return world.setGround(GROUNDS.includes(n) ? n : 'arena'); };
async function show(events) {
  const g = game;
  for (let i = 0; i < events.length; i++) {
    if (g !== game) return;
    const e = events[i], rest = events.slice(i + 1);
    if (e.e === 'turn') { draw(); await banner(el('span', '', e.p === ME ? 'Your turn' : link ? 'Friend’s turn' : 'Rival’s turn'), 700); }
    if (e.e === 'summon' || e.e === 'rise') {
      draw();
      if (e.hidden) await wait(420);
      else { const key = e.slug + e.p + '!', first = !seen.has(key); seen.add(key); await arrive(e, cam === 'film' || (cam === 'smart' && first && d.cards[e.slug].level >= 5)); }
    }
    if (e.e === 'position' || e.e === 'set') { draw(); await wait(300); }
    if (e.e === 'spell' || e.e === 'snare') {
      await banner(spellFace(e.kind, e.p), e.e === 'spell' ? 950 : 1100);
      if (e.kind === 'field') { ground(names[e.p]); await wait(900); }
    }
    if (e.e === 'style') await banner(el('span', 'style', STYLES[names[e.p]].name), 650);
    if (e.e === 'coin') await banner(el('span', 'style', e.heads ? 'Heads' : 'Tails'), 700);
    if (e.e === 'boost') { draw(); for (const b of $('f' + s(e.p)).children) if (b.dataset.z && (e.z === undefined || +b.dataset.z === e.z)) b.classList.add(e.by < 0 ? 'shrink' : 'grow'); await wait(420); }
    if (e.e === 'count') { sign(e.p); $(e.p === ME ? 'count0' : 'backs').querySelector('.runes')?.classList.add('grow'); await wait(300); }
    if (e.e === 'gale' || e.e === 'hush') { draw(); await wait(300); }
    if (e.e === 'battle') await battle(e, rest);
    if (e.e === 'destroy') { draw(); await wait(e.why === 'battle' ? 120 : 600); }
    if (e.e === 'life') {
      life(e.p, e.now); const l = $('life' + s(e.p)); l.classList.remove('hit', 'up'); void l.offsetWidth; l.classList.add(e.by < 0 ? 'hit' : 'up');
      await wait(380);
    }
    if (e.e === 'win') { draw(); await wait(700); over(e.p, e.why); }
  }
  draw();
}
async function banner(node, ms) { $('banner').replaceChildren(node); await wait(ms); $('banner').replaceChildren(); }
const plate = (p, c, n) => { const v = $('vs' + s(p)); v.replaceChildren(); if (!c) return; const lv = el('span', 'lv'); lv.style.setProperty('--n', c.level); v.append(short(c), n === undefined ? lv : el('strong', '', n)); };
async function arrive(e, close) {
  if (fast) return;
  const c = d.cards[e.slug]; if (close) { plate(e.p, c); plate(1 - e.p, null); $('harm').textContent = ''; }
  await world.present(s(e.p), e.z, close); if (!close) await wait(150);
}
async function battle(e, rest) {
  const a = d.cards[e.slug], t = e.foe && d.cards[e.foe];
  if (fast) { await banner(el('span', '', e.direct ? `${e.atk}` : `${e.atk} : ${e.against}`), 900); return; }
  const close = worth(e, rest), fall = rest.filter((x) => x.e === 'destroy' && x.why === 'battle').map((x) => (x.p === e.p ? 'a' : 'b')), loss = rest.find((x) => x.e === 'life');
  const hidden = t && world.field[s(1 - e.p)][e.target]?.hidden; if (hidden) await reveal(e);
  plate(e.p, a, e.atk); plate(1 - e.p, t, e.against); $('harm').textContent = '';
  await world.fight([s(e.p), e.z], t ? [s(1 - e.p), e.target] : null, { fall, close, onHit: () => { if (loss) { $('harm').textContent = loss.by; setTimeout(() => { $('harm').textContent = ''; }, 1100); } } });
}
// A face-down monster turns over before the blow lands.
async function reveal(e) {
  const p = s(1 - e.p), z = e.target, side = [0, 1].map((q) => ({ field: world.field[q].map((x) => x && { id: x.id, slug: x.info.slug, pos: x.pos, hidden: q === p && x.z === z ? false : x.hidden }), back: (ME ? [d.side[1], d.side[0]] : d.side)[q].back }));
  side[p].field[z].slug = e.foe; world.sync({ side, cards: d.cards }); await world.present(p, z, false);
}
$('skip').onclick = () => world.skip();

// ------------------------------------------------------------ start and end
function over(winner, why) {
  $('over').hidden = false; $('over').className = winner === ME ? 'won' : 'lost'; $('over').querySelector('h2').textContent = winner === ME ? 'Victory' : 'Defeat';
  $('why').textContent = { deck: 'No cards were left to draw.', seals: 'All eight seals are lit.' }[why] ?? ''; $('again').hidden = !!link;
  try { localStorage.removeItem('mythos-duel-4'); } catch {}
  (link ? $('other') : $('again')).focus();
}
function begin(mine, theirs, seed, me = 0) {
  game++; ME = me; names = me ? [theirs, mine] : [mine, theirs]; pick = null; seen = new Set(); busy = false; inbox = [];
  d = new Duel(cards, buildDeck(decks[names[0]], names[0]), buildDeck(decks[names[1]], names[1]), seed ?? Math.floor(Math.random() * 2 ** 31), names);
  d.begin(); arena = names[1]; open();
}
function open() {
  document.body.classList.remove('choosing'); document.body.style.setProperty('--f', DECK[names[ME]][0]); $('table').inert = false; $('over').hidden = $('room').hidden = true;
  ground(arena); if (!fast) world.home(true); draw(); save(); if (!fast) world.run(); fit();
  if (!fast) { const own = [...d.side[ME].hand, ...d.side[ME].deck, ...d.side[1 - ME].hand, ...d.side[1 - ME].deck].filter((c) => c.type === 'monster').map((c) => c.slug); world.preload([...new Set(own)].map((x) => d.cards[x])); }
  const g = game, first = () => { if (g === game && d.player !== ME) rival(); };
  if (phone.matches && !upright) { $('tilt').hidden = false; $('wide').hidden = !(screen.orientation?.lock && document.documentElement.requestFullscreen); level = first; } else first(); // the duel waits
}
// Phones: the table is widest sideways, so ask once a visit; upright works as well.
const phone = matchMedia('(orientation:portrait) and (pointer:coarse) and (max-width:600px)'); let upright = false, level = null;
const settled = () => { $('tilt').hidden = true; const f = level; level = null; f?.(); };
phone.addEventListener('change', () => { if (!phone.matches && level) settled(); });
$('upright').onclick = () => { upright = true; settled(); };
$('wide').onclick = async () => { try { await document.documentElement.requestFullscreen(); await screen.orientation.lock('landscape'); } catch { $('wide').hidden = true; } };
$('quit').onclick = () => { $('sure').querySelector('p').textContent = link ? 'The duel ends for your friend as well.' : 'You go back to the decks.'; $('sure').hidden = false; $('stay').focus({ preventScroll: true }); };
$('stay').onclick = () => { $('sure').hidden = true; };
$('go').onclick = () => { try { localStorage.removeItem('mythos-duel-4'); } catch {} choose(); };
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('sure').hidden) $('sure').hidden = true; });
let friend = false;
function choose() {
  game++; level = null; $('tilt').hidden = $('sure').hidden = true; document.body.classList.remove('fight'); link?.close(); link = null; document.body.classList.remove('away');
  document.body.classList.add('choosing'); $('table').inert = true; $('over').hidden = $('room').hidden = true;
  $('decks').replaceChildren(...Object.entries(decks).map(([name, list]) => {
    const b = el('button'), boss = list.at(-1), i = el('i'), [f, ft] = DECK[name];
    b.style.cssText = `--f:${f};--ft:${ft}`; b.style.setProperty('--e', emblem(name)); b.dataset.deck = name;
    if (boss.card) { const im = new Image(); im.alt = ''; im.src = `${BASE}${boss.slug}/${boss.card}`; im.style.objectPosition = (FACE[boss.slug] ?? [50, 12]).map((x) => `${x}%`).join(' '); i.append(im); }
    b.append(i, el('b', '', name)); b.onclick = () => take(name);
    return b;
  }));
  take(decks[chosen] ? chosen : Object.keys(decks)[0], true); if (!fast) world.run();
}
// The start page: the chosen deck's boss stands live on its home ground, its plan beside it.
let chosen = ''; try { chosen = localStorage['mythos-deck'] ?? ''; } catch {}
function take(name, first) {
  chosen = name; try { localStorage['mythos-deck'] = name; } catch {}
  const l = $('decks'); for (const b of l.children) b.setAttribute('aria-pressed', b.dataset.deck === name);
  $('start').style.setProperty('--f', DECK[name][0]); document.body.style.setProperty('--f', DECK[name][0]);
  $('ask').textContent = name; $('way').textContent = STYLES[name].way; $('plan').textContent = STYLES[name].win; label();
  const b = l.querySelector('[aria-pressed=true]'); l.scrollTo({ left: b.offsetLeft - (l.clientWidth - b.offsetWidth) / 2, behavior: first ? 'auto' : 'smooth' });
  ground(name); pose();
}
const label = () => { $('play').textContent = !friend ? 'Duel' : asked ? `Join ${asked}` : 'Invite'; $('solo').setAttribute('aria-pressed', !friend); $('friend').setAttribute('aria-pressed', friend); };
// The monster stands in the room that the words and the decks leave free.
function pose() {
  if (fast || !chosen) return;
  const at = (id) => $(id).getBoundingClientRect(), hero = at('hero'), row = at('decks'), W = innerWidth, H = innerHeight;
  world.show(decks[chosen].at(-1), W > H ? [H * 0.06, W * 0.03, Math.min(H * 0.5, Math.max(H * 0.05, H - row.top + 8)), Math.min(W * 0.5, hero.right + 12)] : [Math.min(H * 0.2, at('logo').bottom + 6), W * 0.05, Math.min(H * 0.62, H - Math.min(hero.top, row.top) + 10), W * 0.05]);
}
$('play').onclick = () => { if (friend) return meet(chosen); const others = Object.keys(decks).filter((x) => x !== chosen); begin(chosen, others[Math.floor(Math.random() * others.length)] ?? chosen); };
for (const [id, on] of [['solo', false], ['friend', true]]) $(id).onclick = () => { friend = on; label(); };

// ------------------------------------------------------------ a duel between two people: both run the same rules and pass each other the moves
let net = null, asked = '';
const hooks = (name) => ({
  onCode: (code) => { $('code').textContent = code; $('hosting').hidden = false; $('roomsay').textContent = 'Give your friend this code'; },
  onStart: ({ me, decks: two, seed }) => { if (!two.every((x) => decks[x])) return lost('Your friend has a deck that is missing here. Reload the page.'); begin(two[me], two[1 - me], seed, me); },
  onAction: (move, hash) => inbox.push([move, hash]),
  onState: (x) => { document.body.classList.toggle('away', x === 'waiting'); },
  onLost: (why) => lost(why ?? 'The connection was lost.'),
});
async function meet(name, code = asked) {
  $('room').hidden = false; $('code').textContent = ''; $('hosting').hidden = true; $('joining').hidden = !!code; $('roomsay').textContent = code ? `Joining ${code}` : 'Opening a room';
  try { net ??= await import('./net.js'); link?.close(); link = await (code ? net.join(code, name, hooks(name)) : net.host(name, hooks(name))); } catch { lost('Playing online does not work here. Open the public page in your browser.'); }
  $('joining').onsubmit = (e) => { e.preventDefault(); const c = $('typed').value.trim().toUpperCase(); if (c.length === 5) meet(name, c); };
}
function lost(why) {
  game++; busy = false; link?.close(); link = null; document.body.classList.remove('away'); asked = ''; $('banner').replaceChildren();
  if (document.body.classList.contains('choosing')) { $('room').hidden = false; $('roomsay').textContent = why; $('code').textContent = ''; $('hosting').hidden = true; $('joining').hidden = false; return; }
  $('over').hidden = false; $('over').className = 'lost'; $('over').querySelector('h2').textContent = 'Duel ended'; $('why').textContent = why; $('again').hidden = true; $('other').focus();
}
$('copy').onclick = async () => { const b = $('copy'); try { await navigator.clipboard.writeText(net.inviteLink($('code').textContent)); b.textContent = 'Copied'; } catch { b.textContent = net.inviteLink($('code').textContent); } setTimeout(() => { b.textContent = 'Copy invitation'; }, 2500); };
$('leave').onclick = () => { asked = ''; link?.close(); link = null; document.body.classList.remove('away'); $('room').hidden = true; label(); };

$('end').onclick = () => act({ a: 'finish' });
$('again').onclick = () => begin(names[ME], names[1 - ME]);
$('other').onclick = choose;
addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (document.body.classList.contains('fight')) world.skip(); else if (pick && !busy) { pick = null; draw(); } } });
// Keep the table clear of the hand and the plates.
function fit() {
  const top = $('top').offsetTop + $('top').offsetHeight, hand = $('hand').offsetHeight, wide = innerWidth > innerHeight, flat = wide && innerHeight < 560; // offsets, because the hand may be moved out of sight just now
  if (innerWidth > 1000 && !flat) world.resize([24, 170, hand - 6, 260]); else if (wide) world.resize([8, 186, hand - 4, 186]); else world.resize([top + 6, 6, hand + $('low').offsetHeight - 4, 6]);
  settle();
}
addEventListener('resize', () => { if (document.body.classList.contains('choosing')) { world.resize(); pose(); } else if (d) fit(); });

// An unfinished duel against the computer survives a reload.
const KEEP = ['side', 'turn', 'player', 'phase', 'winner', 'ids', 'called', 'studied', 'rolls'];
function save() { if (d.winner !== null || link) return; try { localStorage['mythos-duel-4'] = JSON.stringify({ names, arena, slugs: Object.keys(d.cards), ...Object.fromEntries(KEEP.map((k) => [k, d[k]])) }); } catch {} }
function restore() {
  try {
    const o = JSON.parse(localStorage['mythos-duel-4']);
    if (!o.names.every((n) => decks[n]) || !o.side.every((p) => [...p.deck, ...p.hand, ...p.field, ...p.grave].every((c) => !c?.slug || cards.some((q) => q.slug === c.slug)))) return false;
    names = o.names; arena = o.arena; d = new Duel(cards, [], [], Date.now(), names); for (const k of KEEP) d[k] = o[k];
    open(); return true;
  } catch { return false; }
}

const res = await fetch(BASE + 'index.json');
cards = (await res.json()).filter((c) => c.web);
for (const n of Object.keys(DECK)) { const l = cards.filter((c) => c.deck === n).sort((a, b) => a.level - b.level); if (l.length > 4 && STYLES[n]) decks[n] = l; }
asked = location.hash.match(/^#room-([A-Za-z0-9]{5})$/)?.[1].toUpperCase() ?? '';
if (asked) { friend = true; choose(); } else if (!restore()) choose();
// For automated checks.
window.game = { get d() { return d; }, get busy() { return busy; }, get world() { return world; }, get me() { return ME; }, begin, set pace(x) { pace = x; }, set fast(x) { fast = x; if (x) world.stop(); }, take, draw, act, role };

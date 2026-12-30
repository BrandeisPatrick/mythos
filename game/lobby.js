// Every page outside the duel: home, the decks, one deck, one card, the rivals, the match-up and the end. The painting behind them is stage.js, how they look lobby.css.
// table.js owns the duel and asks for these pages; what they need of it comes in as `host`:
//   stored()   the duel that waits for this player, or null                guest()   somebody has invited us: { stale, caller }, else null
//   play()     the key Duel               fight(deck)   a duel against that deck                    fetch()    both decks are known: their monsters may be brought already
//   decks      the decks that are whole   guard()       the phone's "Back" stays in the game while something is open
// Lessons can be plugged in later without a change here: lobby.lessons = { first(), of(deck), open() }
//   first()    null, or { start(), skip() } while the very first lesson is still to come: then Duel leads into it and Skip stands beside it
//   of(deck)   null, or what starts the try-out of that deck: then Try stands beside Duel on its page and after a defeat
//   open()     the door behind How to play in the settings
import { DECK, el, short, titleOf, spellPainting as artOf, monsterCard, paintingOf, spellCard } from '../viewer/look.js';
import { effectText } from './effects.js';
import { story, identity } from './identity.js';
import { SAY, VIEW, WALK, joins, kin, pack, plain, rule, six } from './decks.js';
import { NEW, OUT, again, calm, colour, deep, grow, idea, ideaSign, load, long, mug, paint, painted, rectOf, rem, row, scene, sign, tall, tile } from './stage.js';
import { createRoad } from './road.js';
import { glass } from './glass.js';

const $ = (id) => document.getElementById(id), B = document.body, wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), pick = (l) => l[Math.floor(Math.random() * l.length)];
const keep = { get: (k, v) => { try { return JSON.parse(localStorage[`mythos-${k}`]) ?? v; } catch { return v; } }, set: (k, v) => { try { localStorage[`mythos-${k}`] = JSON.stringify(v); } catch {} } };

export function createLobby(host) {
  let page = '', deck = '', rival = null, own = false, saved = null, cards = [], who = {}, lessons = null, trip = 0; // own: this rival was chosen by hand; saved: the duel that home offers to go on with; trip: counts the ways, so that a slow one does not finish after a newer one
  const hearts = new Set(keep.get('hearts', [])); let sort = keep.get('sort', 'hue');
  const road = createRoad((d) => (d === rival ? null : look(d))), at = (p) => page === p, here = () => B.classList.contains('choosing');

  // ---------------------------------------------------------------- from one page to another
  const enter = {}, UP = { decks: 'home', rivals: 'home', card: 'deck', deck: () => from };
  let from = 'home';
  function go(to, o = {}) {
    const was = page; if (was === 'card' && to !== was) leaveCard(); trip++; page = B.dataset.s = to; B.classList.remove('doors', 'starts', 'waits', 'wide'); for (const x of document.querySelectorAll('.page')) x.classList.toggle('on', x.id === `p-${to}`); if (to !== 'home') host.guard(); enter[to]?.(was, o);
    if (was && !o.quiet) (document.querySelector('.page.on [data-first]') ?? document.querySelector('.page.on button'))?.focus({ preventScroll: true });
  }
  const back = () => { const up = UP[page]; if (!up) return false; go(typeof up === 'function' ? up() : up, { back: true }); return true; }; // whether there was anything to close
  for (const b of document.querySelectorAll('[data-back]')) b.onclick = back;

  // A key with the face of whom it leads to: the word, a small VS and the face
  function lead(b, word, d) { b.replaceChildren(el('span', '', word)); b.classList.toggle('faced', !!d); b.classList.toggle('long', word.length > 6); if (d) b.append(mug(d, NEW ? 'wide' : '')); b.setAttribute('aria-label', d ? `${word}: ${titleOf(d)}` : word); }
  const lesson = () => (host.guest() || saved ? null : lessons?.first?.() ?? null), tryout = (b, d) => { const f = lessons?.of?.(d); b.hidden = !f; b.onclick = f ? () => f() : null; };

  // ---------------------------------------------------------------- home
  const name = (e, d) => { if (NEW) NEW.wear(e, d); e.textContent = titleOf(d); e.style.setProperty('--long', long(titleOf(d))); }, line = (e, d) => e.replaceChildren(...[ideaSign(d), el('span', '', SAY[d])].filter(Boolean));
  document.fonts?.load('800 100px "Alegreya SC"').then(() => { for (const e of document.querySelectorAll('.nm')) if (e.textContent) e.style.setProperty('--long', long(e.textContent)); }, () => {});
  let first, got = 0, want = 0; const seen = new Promise((ok) => { first = ok; }); // the first painting is there
  function need(d) { const l = [scene(d), tile(d), tile(rival), ...rule(d, cards).map(plain).filter((t) => who[t]).map((t) => paintingOf(who[t])).filter(Boolean).filter(Boolean) /* a new monster has none yet */]; want = l.length; for (const x of l) load(x).then(() => { got++; }); } // what home opens with; the loading screen counts it
  const step = (n, d = deck) => { const l = order(); return l[(l.indexOf(d) + n + l.length) % l.length]; };
  function take(d, o = {}) { // this deck is the one from now on
    const dir = o.dir ?? 0; deck = d; try { localStorage['mythos-deck'] = d; localStorage['mythos-hue'] = `${deep(d)} ${VIEW[d].tone}`; } catch {} /* the next visit begins in this colour, before any script */
    const s = host.stored(); saved = s?.names[0] === d ? s : null; if (saved) rival = saved.names[1]; else if (!own || rival === d || !WALK.includes(rival)) { rival = road.next(d); own = false; }
    colour(d); name($('ask'), d); line($('way'), d); label(); if (o.quiet) return; if (!at('home')) return go('home', { dir });
    paint(d, 'home', { ms: 460, dir }); fan3(dir); if (dir && !calm()) for (const [i, e] of [$('ask'), $('way')].entries()) e.animate([{ opacity: 0, translate: `${dir * 2.4}rem 0` }, { opacity: 1, translate: '0 0' }], { duration: 360, delay: 60 + i * 40, easing: OUT, fill: 'backwards' }); near();
  }
  const fan3 = (dir = 0) => { if (NEW?.CARD) NEW.home([-1, 0, 1].map((n) => { const d = step(n); return { deck: d, title: titleOf(d) }; }), dir, (n) => take(step(n), { dir: n })); };
  const near = () => { if (!navigator.connection?.saveData) for (const by of [1, -1]) load(scene(step(by))); }; // the two next to it are fetched ahead, so that the arrows never wait
  // The keys that begin a duel. With an invitation: who invites, whether he is there, and one tap to be in the duel.
  function label() {
    if (!deck) return; const g = host.guest(), l = lesson(), d = g ? g.caller?.deck : saved ? saved.names[1] : rival, word = g?.stale ? 'New link' : !g && saved ? 'Continue' : 'Duel'; for (const b of [$('play'), $('with')]) lead(b, word, WALK.includes(d) && !g?.stale ? d : null); $('pass').hidden = !l;
    B.classList.toggle('invited', !!g); $('friend').textContent = g ? 'Not now' : 'Friend'; $('friend').style.setProperty('--i', `var(--i-${g ? 'x' : 'pals'})`); $('rival').hidden = !!g;
    const e = $('guest'), say = g ? g.stale || (g.caller ? 'Your friend is waiting for you' : g.caller === null ? 'Your friend is not here yet' : 'A friend invites you') : ''; e.hidden = !g; e.classList.toggle('here', !!g?.caller && !g.stale); if (e.textContent !== say) e.textContent = say; host.fetch();
  }
  enter.home = (was, o) => {
    colour(deck); name($('ask'), deck); line($('way'), deck); label(); fan3(); paint(deck, 'home', { ms: was === 'card' ? 0 : 480, dir: o.dir ?? (was === 'rivals' && painted() !== deck ? -1 : 0) });
    load(scene(deck)).then(() => { first(); near(); });
  };
  $('prev').onclick = () => take(step(-1), { dir: -1 }); $('next').onclick = () => take(step(1), { dir: 1 }); $('all').onclick = () => go('decks'); $('look').onclick = () => { from = 'home'; go('deck'); }; $('rival').onclick = () => go('rivals');
  $('play').onclick = $('with').onclick = () => { const l = lesson(); if (l) return l.start(); host.play(); }; $('pass').onclick = () => { lesson()?.skip(); label(); $('play').focus({ preventScroll: true }); };
  { // a finger that wipes over the painting leads to the next deck, one that taps it opens the page of this one
    let a = null; const p = $('p-home'); p.addEventListener('pointerdown', (e) => { a = e.target.closest('button') ? null : [e.clientX, e.clientY]; });
    p.addEventListener('pointerup', (e) => { if (!a) return; const x = e.clientX - a[0], y = e.clientY - a[1]; a = null; if (Math.abs(x) > 44 && Math.abs(x) > 1.4 * Math.abs(y)) take(step(x < 0 ? 1 : -1), { dir: x < 0 ? 1 : -1 }); else if (Math.hypot(x, y) < 10 && (tall() ? e.clientY < innerHeight * 0.5 : e.clientX > innerWidth * 0.42)) $('look').onclick(); }); p.addEventListener('pointercancel', () => { a = null; });
  }
  addEventListener('keydown', (e) => { const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!by || !here() || B.classList.contains('loading') || ['setup', 'room', 'help'].some((x) => !$(x).hidden)) return; if (at('home')) take(step(by), { dir: by }); else if (at('card')) flip(by); });

  // ---------------------------------------------------------------- all decks
  const order = () => (sort === 'heart' ? [...WALK.filter((d) => hearts.has(d)), ...WALK.filter((d) => !hearts.has(d))] : WALK).filter((d) => host.decks[d]);
  const shows = (d) => { const k = 1.12, m = VIEW[d].cut; return [Math.max(0, Math.min(1, (m * k - 0.5) / (k - 1))), 0.4]; }; // which part of the picture a tile shows, so that the monster stands in its middle
  enter.decks = () => {
    colour(deck); for (const b of document.querySelectorAll('[data-sort]')) b.setAttribute('aria-pressed', b.dataset.sort === sort); const left = host.stored()?.names[0];
    const l = order().map((d) => {
      const b = el('button', 'deck'), im = new Image(), k = deep(d); b.dataset.deck = d; b.style.setProperty('--c', k); im.alt = ''; im.draggable = false; im.src = NEW ? NEW.small(d) : tile(d); if (NEW) NEW.wear(b, d); im.style.objectPosition = shows(d).map((x) => `${x * 100}%`).join(' '); const t = el('b', '', titleOf(d)), s = ideaSign(d); if (s) t.append(s); b.append(im, t);
      b.classList.toggle('loved', hearts.has(d)); b.classList.toggle('waits', d === left); b.setAttribute('aria-pressed', d === deck); b.setAttribute('aria-label', titleOf(d) + (d === left ? ', a duel is waiting' : '')); if (d === deck) b.dataset.first = ''; b.onclick = () => { take(d, { quiet: true }); from = 'decks'; go('deck', { tile: b }); }; return b;
    }), any = el('button', 'deck any'); any.append(sign('dice', 'glyph big'), el('b', '', 'Any deck')); any.onclick = () => $('decks').querySelector(`[data-deck="${pick(order().filter((d) => d !== deck))}"]`).click();
    $('decks').replaceChildren(...l, any); $('decks').querySelector('[data-first]')?.scrollIntoView({ block: 'nearest' });
  };
  for (const b of document.querySelectorAll('[data-sort]')) b.onclick = () => {
    if (sort === b.dataset.sort) return; sort = b.dataset.sort; keep.set('sort', sort); for (const x of document.querySelectorAll('[data-sort]')) x.setAttribute('aria-pressed', x === b);
    const w = $('decks'), of = (d) => w.querySelector(`[data-deck="${d}"]`), l = order(), old = l.map((d) => rectOf(of(d))); w.prepend(...l.map(of)); if (!calm()) l.forEach((d, i) => { const n = rectOf(of(d)); of(d).animate([{ translate: `${old[i].x - n.x}px ${old[i].y - n.y}px` }, { translate: '0 0' }], { duration: 420, easing: 'cubic-bezier(.3,.7,.15,1)' }); });
  };

  // ---------------------------------------------------------------- one deck: its six to eight (the more there are, the smaller), who becomes whom, and its spells
  const SIZE = [6.7, 7, 7.4, 7.8, 8.3, 9], size = (i, n) => (n <= 6 ? SIZE[i] : 45 / n - 0.75 + 1.5 * i / (n - 1)); let all = [], spot = [], now = 0, big = null; // all: its cards in one row, the six and then the spells; spot: where each lies on the page; big: where the large one was
  const open = (b, i) => { b.setAttribute('aria-label', all[i].slug ? short(who[all[i].slug]) : all[i].name); b.onclick = () => go('card', { at: i, of: spot[i] }); return b; }, copies = (n) => (n > 2 ? 'three' : n > 1 ? 'two' : '');
  function deal() { // the cards of this deck come onto its page
    const l = six(deck, cards), spells = pack(deck, cards).map((x) => ({ ...x, name: x.kind === 'field' ? DECK[deck][2] : x.name })), mine = spells.filter((x) => x.own), rest = spells.filter((x) => !x.own); all = [...l.map((c) => ({ slug: c.slug })), ...mine, ...rest]; const n = l.length;
    spot = all.map((x, i) => { const c = x.slug ? monsterCard(who[x.slug]) : spellCard(x, x.name, deck); if (i < n) c.style.setProperty('--w', `calc(var(--z)*${size(i, n)})`); return c; });
    $('six').replaceChildren(...l.map((c, i) => { const b = el('button'); b.append(spot[i]); return open(b, i); })); $('six').style.setProperty('--n', l.length); $('six').classList.toggle('many', l.length > 6);
    $('spells').replaceChildren(...mine.map((x, i) => { const b = el('button', copies(x.many)); b.append(spot[n + i]); return open(b, n + i); })); $('spells').append(fan(rest, n + mine.length)); $('spells').style.setProperty('--own', mine.length); if (NEW) $('spells').style.setProperty('--all', spells.length);
  }
  // The spells that other decks have as well: one fan. The card under the finger comes up; letting go opens it.
  function fan(l, at0) {
    const f = el('div', 'fan'); f.style.setProperty('--n', l.length); f.setAttribute('role', 'group'); f.setAttribute('aria-label', 'More spells'); l.forEach((x, i) => { const b = el('button', copies(x.many)); b.append(spot[at0 + i]); f.append(open(b, at0 + i)); }); let up = null, held = false; const of = (e) => [...f.children].findLast((b) => rectOf(b).x <= e.clientX) ?? f.firstChild, lift = (b) => { if (up === b) return; up?.classList.remove('up'); up = b; b?.classList.add('up'); };
    f.addEventListener('pointerdown', (e) => { held = true; lift(of(e)); }); f.addEventListener('pointermove', (e) => { if (held || e.pointerType === 'mouse') lift(of(e)); }); f.addEventListener('pointerleave', (e) => { if (!held || e.pointerType === 'mouse') { held = false; lift(null); } }); f.addEventListener('pointercancel', () => { held = false; lift(null); });
    f.addEventListener('click', (e) => { held = false; const b = e.clientX && up; lift(null); if (b && b !== e.target.closest('button')) { e.stopPropagation(); e.preventDefault(); b.onclick(); } }, true); return f;
  }
  // Thin lines from those who are given to the one who comes of them. They light up one after the other; where they reach the ace stands the sign of the deck's idea with its own word for it.
  function ties() {
    const box = $('ties').getBoundingClientRect(), u = rem(), x = Object.fromEntries([...$('six').children].map((b, i) => [all[i].slug, b.offsetLeft + b.offsetWidth / 2])), l = joins(deck, cards), show = l.length > 3 ? [l[0], l.at(-1)] : l, floor = [], out = [], half = u * 0.55; let end = null;
    // A smaller dish can help, but no dish has to be cooked first.
    if (deck === 'Kitchen') for (const j of show) j.from = [...new Set(who[j.to[0]].needs)];
    show.forEach((j, k) => {
      const X = [...j.from, ...j.to].map((s) => x[s]), a = Math.min(...X), b = Math.max(...X); let n = floor.findIndex((f) => f.every(([c, e]) => e < a - u || c > b + u)); if (n < 0) n = floor.push([]) - 1; floor[n].push([a, b]); const y = u * (1.6 + n * 1.05), out_ = (s) => (show.some((q) => q !== j && q.to.includes(s)) ? half : 0), in_ = (s) => (show.some((q) => q !== j && q.from.includes(s)) ? -half : 0), r = u * 0.5; let d = '';
      for (const s of j.from) { const p = x[s] + out_(s), to = p < x[j.to[0]] ? 1 : -1; d += `M${p} 1V${y - r}Q${p} ${y} ${p + r * to} ${y}`; } const ends = j.to.map((s) => x[s] + in_(s)), last = Math.max(...ends), lo = Math.min(...j.from.map((s) => x[s] + out_(s))) + r; d += `M${lo} ${y}H${last - r}`; for (const p of ends) d += `M${p - r} ${y}Q${p} ${y} ${p} ${y - r}V3M${p - u * 0.36} ${u * 0.5}L${p} 2L${p + u * 0.36} ${u * 0.5}`;
      out.push(`<path d="${d}" style="--d:${0.5 + k * 0.28}s"/>`); if (j.to.includes(all.findLast((c) => c.slug).slug)) end = [last, y];
    });
    const s = $('ties').firstElementChild; s.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`); s.innerHTML = out.join(''); const w = idea(deck), c = $('call'); c.hidden = !w; if (w && end) { c.replaceChildren(sign(w.sign), el('b', '', identity(deck).summon)); c.style.setProperty('--rim', w.rim); c.style.top = `${end[1]}px`; }
  }
  enter.deck = async (was, o) => {
    const mine = trip, d = deck; if (was === 'home' || was === 'decks') from = was; colour(d); name($('deckname'), d); $('story').textContent = SAY[d]; $('heart').setAttribute('aria-pressed', hearts.has(d)); label(); tryout($('try'), d); window.scenes?.then((x) => { if (mine === trip && x?.decks?.[d]) $('story').textContent = x.decks[d][1]; });
    const lies = $('six').dataset.deck === d; if (!lies) { deal(); $('six').dataset.deck = d; } ties();
    if (was === 'card') { paint(d, 'deck', { ms: 0 }); const c = spot[now], r = rectOf(c); if (big && !calm() && r.w) c.animate([{ transform: `translate(${big.x - r.x}px,${big.y - r.y}px) scale(${big.w / r.w})`, transformOrigin: '0 0' }, { transform: 'none', transformOrigin: '0 0' }], { duration: 230, easing: 'cubic-bezier(.3,.7,.2,1)' }); return; }
    const p = $('p-deck'); if (!calm()) p.classList.add('empty'); const cardsIn = Promise.race([Promise.all(all.map((x) => (x.slug ? paintingOf(who[x.slug]) : artOf(x.kind, d))).filter(Boolean).map(load)), wait(900)]); // no card comes to the page without its picture
    await Promise.all([o.tile ? grow(d, rectOf(o.tile), shows(d), 'deck') : (paint(d, 'deck', { ms: 480 }), wait(calm() ? 0 : 300)), cardsIn]); if (mine !== trip) return; p.classList.remove('empty'); if (calm()) return;
    const L = [...$('six').children], x0 = rectOf(L[0]).x; L.forEach((b, i) => b.animate([{ opacity: 0, transform: `translate(${x0 - rectOf(b).x}px,1.4rem) rotate(-4deg)` }, { opacity: 1, transform: 'none' }], { duration: 300, delay: i * 34, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }));
    [...$('spells').children].forEach((b, i) => b.animate([{ opacity: 0, transform: 'translateY(1.6rem)' }, { opacity: 1, transform: 'none' }], { duration: 300, delay: 120 + i * 40, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }));
  };
  if (NEW) { { const b = $('look'); b.className = 'glass'; b.textContent = 'Cards'; document.querySelector('#p-home .ways').prepend(b); document.querySelector('#p-home .named').append(document.querySelector('.walk')); } // one thing at a time: first the six, its spells behind the second word
    const e = el('div'), l = ['Monsters', 'Spells'].map((t, i) => { const b = el('button', '', t); b.onclick = () => kinds(i); return b; }); e.id = 'kinds'; e.setAttribute('role', 'group'); e.setAttribute('aria-label', 'Which cards'); e.append(...l); $('p-deck').append(e);
    const kinds = (n) => { $('p-deck').classList.toggle('magic', !!n); l.forEach((b, i) => b.setAttribute('aria-pressed', i === n)); }, was_ = enter.deck; kinds(0); enter.deck = (was, o) => { if (was !== 'card') kinds(0); return was_(was, o); };
  }
  $('heart').onclick = () => { const on = !hearts.has(deck); hearts[on ? 'add' : 'delete'](deck); keep.set('hearts', [...hearts]); $('heart').setAttribute('aria-pressed', on); if (!calm()) $('heart').animate([{ scale: 0.86 }, { scale: 1.08 }, { scale: 1 }], { duration: 300, easing: 'ease-out' }); };

  // ---------------------------------------------------------------- one card: large, its neighbours look in at both edges
  const had = new Map(); let swiped = 0;
  const near_ = () => rem() * 23.2, mids = () => { const w = innerWidth, u = rem(); return tall() ? { x: w / 2, l: -u * 3.4, r: w + u * 3.4 } : { x: Math.max(u * 22.6, parseFloat(getComputedStyle($('p-card')).paddingLeft) + u * 19.6) + (NEW?.CARD ? u * 2.4 : 0), l: NEW ? -u * 4.6 : 0, r: NEW ? w + u * 4.6 : w }; };
  function lay(dx = 0, ms = 0) {
    const m = mids(), k = Math.max(-1, Math.min(1, dx / (near_() * 0.9))); for (const [i, e] of had) if (Math.abs(i - now) > 2) { e.remove(); had.delete(i); }
    for (let i = now - 2; i <= now + 2; i++) {
      if (!all[i]) continue; let e = had.get(i); if (!e) { e = el('button', 'big'); e.append(!all[i].slug ? spellCard(all[i], all[i].name, deck) : NEW?.CARD ? NEW.windowCard(deck, { c: who[all[i].slug] }) : monsterCard(who[all[i].slug])); e.setAttribute('aria-label', all[i].slug ? short(who[all[i].slug]) : all[i].name); e.onclick = () => { if (Math.abs(swiped) < 10 && i !== now) flip(i - now); }; had.set(i, e); $('flow').append(e); }
      const o = i - now + k, a = Math.min(1, Math.abs(o)), far = Math.max(0, Math.abs(o) - 1), side = o < 0 ? m.l : m.r, x = m.x + (side - m.x) * a + Math.sign(o) * far * near_(), s = 1 - 0.28 * a; e.style.transition = ms && !calm() ? `transform ${ms}ms ${OUT},filter ${ms}ms` : 'none'; e.style.transform = `translate(-50%,0) translateX(${x}px) scale(${s})`; e.style.filter = a > 0.02 ? `brightness(${1 - 0.52 * a})` : 'none'; e.style.zIndex = 5 - Math.round(Math.abs(o)); e.tabIndex = i === now ? 0 : -1; e.classList.toggle('aside', i !== now);
    }
  }
  function words() { // what it does; under it whom it belongs to; its story only when the book is touched
    const x = all[now], c = x.slug && who[x.slug], p = $('p-card'), does = c ? effectText(c.slug, c.role) : x.text, route = c ? kin(deck, x.slug, cards) : null; $('cardname').textContent = c ? c.name.split(', ')[1] ?? '' : ''; $('does_').textContent = does || 'No special effect.';
    if (c) $('does_').prepend(el('b', 'ratings', `ATK ${c.atk} · DEF ${c.defense} · LV ${c.level}`));
    const dish = deck === 'Kitchen' && route && who[route.at(-1)], upgrade = dish && route.slice(0, -1).some((s) => who[s]?.needs);
    const parts = upgrade ? [...new Set(dish.needs)] : null, k = parts ? [...parts.flatMap((s) => [s, '+']), 'make'] : route;
    $('kin').replaceChildren(...(k ? [row(deck, k, who)] : !c && x.many > 1 ? [(() => { const e = el('div', 'tell copies'); e.setAttribute('role', 'img'); e.setAttribute('aria-label', `${x.many} of them in the deck`); for (let i = 0; i < x.many; i++) { const t = el('span', 'turner up'); t.append(spellCard(x, x.name, deck)); e.append(t); } return e; })()] : []));
    if (k) for (const [i, e] of [...$('kin').firstChild.querySelectorAll('.turner')].entries()) if (plain(k.filter((t) => t.length > 1)[i]) === x.slug) e.classList.add('me'); // which of them it is itself
    if (parts) { // Keep the whole recipe in view. Put repeated counts on the pictures too.
      for (const tile of $('kin').querySelectorAll('.turner')) {
        const slug = tile.querySelector('.card').dataset.slug;
        const n = dish.needs.filter((s) => s === slug).length;
        if (n > 1) tile.append(el('b', 'amount', `${n}×`));
      }
      const cost = parts.map((s) => { const n = dish.needs.filter((x) => x === s).length; return ((n > 1 ? `${n}× ` : '') + short(who[s])).replaceAll(' ', '\u00a0'); });
      $('kin').append(el('p', 'saga', `${short(dish)} takes ${cost.join(', ')} and 1\u00a0Cook.`));
    }
    $('lore_').textContent = c ? story[deck] : ''; $('book_').hidden = !c?.lore; $('book_').setAttribute('aria-pressed', false); p.classList.remove('tale'); $('ground').style.backgroundImage = c ? '' : `url(${new URL(artOf(x.kind, deck), document.baseURI)})`; p.classList.toggle('spell', !c);
  }
  function flip(by) { const to = now + by; if (!all[to]) return lay(0, 260); now = to; lay(0, 300); words(); if (!calm()) $('told').animate([{ opacity: 0, translate: `${by > 0 ? 1.6 : -1.6}rem 0` }, { opacity: 1, translate: '0 0' }], { duration: 280, easing: OUT }); }
  enter.card = (was, o) => { colour(deck); now = o.at ?? now; had.clear(); $('flow').replaceChildren(); lay(); words(); const e = had.get(now), r = o.of && rectOf(o.of); if (!r?.w || calm()) return; const q = rectOf(e.firstChild); e.firstChild.animate([{ transform: `translate(${r.x - q.x}px,${r.y - q.y}px) scale(${r.w / q.w})`, transformOrigin: '0 0' }, { transform: 'none', transformOrigin: '0 0' }], { duration: 270, easing: 'cubic-bezier(.25,.8,.2,1)' }); };
  $('book_').onclick = () => $('book_').setAttribute('aria-pressed', $('p-card').classList.toggle('tale'));
  { let a = null; const p = $('p-card'); p.addEventListener('pointerdown', (e) => { swiped = 0; a = e.target.closest('.key') ? null : [e.clientX, e.clientY]; }); p.addEventListener('pointermove', (e) => { if (!a) return; swiped = e.clientX - a[0]; if (Math.abs(swiped) > 6) lay(swiped); }); const end = (e) => { if (!a) return; const x = e.clientX - a[0]; a = null; if (Math.abs(x) > rem() * 4) flip(x < 0 ? 1 : -1); else if (Math.abs(x) > 6) lay(0, 200); }; p.addEventListener('pointerup', end); p.addEventListener('pointercancel', end); }
  const leaveCard = () => { const e = had.get(now)?.firstChild; big = e ? rectOf(e) : null; };

  // ---------------------------------------------------------------- the rivals
  function look(d, dir) { // one of them, before the duel
    const side = dir ?? (road.order(d, rival, deck) > 0 ? 1 : -1); rival = d; own = true; tell(d); road.mark(d); paint(d, 'rivals', { ms: 460, dir: side }); document.documentElement.style.setProperty('--tone', VIEW[d].tone);
  }
  const tell = (d) => { name($('rivalname'), d); line($('rivalsay'), d); lead($('fight'), 'Duel', d); };
  enter.rivals = (was) => { if (saved) rival = road.next(deck); colour(deck); tell(rival); requestAnimationFrame(() => road.draw(deck, rival)); paint(rival, 'rivals', { ms: 480, dir: was === 'home' && painted() !== rival ? 1 : 0 }); document.documentElement.style.setProperty('--tone', VIEW[rival].tone); };
  $('fight').onclick = () => { own = true; saved = null; host.fight(rival); };

  // ---------------------------------------------------------------- the match-up: two paintings along one slanted cut, both monsters look at each other
  function vs({ mine, foe, pal, first: starts, begins }) {
    trip++; page = B.dataset.s = 'vs'; colour(mine); const m = $('meet'), v = $('half').querySelector('img'), t = VIEW[foe]; m.className = ''; m.classList.toggle('same', mine === foe); B.classList.remove('doors'); paint(mine, 'vs', { ms: 460 });
    const w = innerWidth, h = innerHeight, ph = tall() ? Math.max(h * 0.56, (w * 9) / 16) : Math.max(h, (w * 9) / 16) * Math.max(0.92, h / Math.max(h, (w * 9) / 16)), pw = (ph * 16) / 9, mid = t.still ? t.mid : 1 - t.mid; if (NEW) NEW.foe(foe); else v.src = scene(foe); v.style.background = `url(${new URL(tile(foe), document.baseURI)}) center/100% 100%`; v.style.cssText += `;width:${pw}px;height:${ph}px;left:${Math.min(w * (tall() ? 0 : 0.46), Math.max(w - pw, w * (tall() ? 0.5 : 0.76) - mid * pw))}px;top:${tall() ? 0 : (h - ph) * Math.min(0.3, t.up + 0.1)}px;transform:${t.still ? 'none' : 'scaleX(-1)'}`; $('half').style.setProperty('--tone', t.tone);
    const rows = [['.you', mine, 'You'], ['.foe', foe, pal ? (typeof pal === 'string' ? pal : 'Friend') : 'Rival']].map(([c, d, word]) => { const e = m.querySelector(c), r = row(d, rule(d, cards), who); e.replaceChildren(el('small', '', word), el('h2', 'nm', titleOf(d)), r); if (NEW) NEW.wear(e.children[1], d); e.children[1].style.setProperty('--long', long(titleOf(d))); return [...r.querySelectorAll('.turner')]; }); for (const l of rows) for (const e of l) e.classList.add('dim');
    $('versus').classList.remove('told'); $('versus').querySelector('i').replaceWith(mug(starts ? mine : foe)); $('starts').textContent = ''; m.hidden = false;
    if (!calm()) { $('half').animate([{ transform: 'translateX(60%)' }, { transform: 'none' }], { duration: 450, easing: 'cubic-bezier(.3,.7,.1,1)' }); $('versus').animate([{ scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1 }], { duration: 320, delay: 380, easing: 'cubic-bezier(.2,1.1,.4,1)', fill: 'backwards' }); }
    if (NEW) { const b = $('ready'); b.textContent = 'Loading'; b.classList.remove('on', 'wish'); b.style.setProperty('--p', 0); b.hidden = !!pal; }
    let lit = 0, told = false; const n = Math.max(...rows.map((l) => l.length)), tell_ = () => { if (told) return; told = true; if (NEW) { const e = m.querySelector(starts ? '.you small' : '.foe small'); e.textContent += starts ? (begins ? ' start' : ', your turn') : begins ? ' starts' : ', their turn'; } $('versus').classList.add('told'); $('starts').textContent = begins ? (starts ? 'You start' : `${pal ? (typeof pal === 'string' ? pal : 'Friend') : 'Rival'} starts`) : starts ? 'Your turn' : `${pal ? 'Friend' : 'Rival'}\u2019s turn`; m.classList.add(starts ? 'mine' : 'his'); B.classList.add(starts ? 'starts' : 'waits'); };
    return { waits: !!NEW && !pal, ready() { $('ready').textContent = 'Begin'; $('ready').classList.add('on'); }, early() { $('ready').classList.add('wish'); } /* touched before all was here: it begins by itself then */, part(p) { if (NEW) $('ready').style.setProperty('--p', p); const k = Math.min(n, Math.floor(p * n + 0.02)); for (; lit < k; lit++) for (const l of rows) l[lit]?.classList.remove('dim'); if (p >= 1) for (const l of rows) for (const e of l) e.classList.remove('dim'); }, tell: tell_,
      async open() { tell_(); m.hidden = true; if (NEW) { const over = await NEW.lie(); off(); over?.(); return; } B.classList.add('doors'); await wait(calm() ? 10 : 470); off(); } }; // like doors, onto the table that stands ready behind them
  }
  const off = () => { page = ''; delete B.dataset.s; B.classList.remove('doors', 'starts', 'waits'); for (const x of document.querySelectorAll('.page')) x.classList.remove('on'); };

  // ---------------------------------------------------------------- the end: the monster that decided it, one word, one line, and what comes next
  function result({ won, mine, foe, pal, why, hero, next: to, fresh, lost, at: from_ }) {
    trip++; page = B.dataset.s = won ? 'won' : 'lost'; const winner = won ? mine : foe, top = six(winner, cards).at(-1), c = who[hero] ?? top, src = paintingOf(c), wide = NEW || lost || c === top || !src, o = $('over'); B.classList.toggle('wide', wide); if (NEW) NEW.blow(c); if (wide) paint(winner, page, { ms: 0 }); if (NEW) NEW.rise(from_); colour(mine); document.documentElement.style.setProperty('--tone', VIEW[winner].tone); o.className = won ? 'won' : 'lost'; o.querySelector('h2').textContent = lost ?? (won ? (!pal && road.whole(mine) && fresh ? 'Champion' : 'Victory') : 'Defeat'); $('why').textContent = why; $('why').hidden = !why;
    const p = $('hero_'); p.replaceChildren(); if (src && !wide) { const f = el('div', 'far'), i = new Image(); f.style.backgroundImage = `url(${new URL(src, document.baseURI)})`; i.alt = ''; i.src = src; p.append(f, i); } $('row').replaceChildren(...(won && !pal && to ? [road.piece(mine, foe, fresh, to)] : [])); tryout($('retry_'), mine); if (won) $('retry_').hidden = true; o.hidden = false;
  }

  glass(); let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = setTimeout(() => { if (!page || !WALK.includes(deck)) return; again(); if (at('deck')) ties(); if (at('card')) lay(); if (at('rivals')) road.draw(deck, rival); }, 60); });
  return {
    know(l) { cards = l; if (NEW) NEW.know(l); who = Object.fromEntries(l.map((c) => [c.slug, c])); }, seen, road, go: (to, o) => go(to, o), back, take, label, lead, vs, off, result, at,
    home(d) { own = false; rival = null; const s = host.stored(); take(s && host.decks[s.names[0]] ? s.names[0] : d, { quiet: true }); if (!want) need(deck); if (page !== 'home') go('home', { quiet: true }); else enter.home('', {}); }, // from anywhere, also from the duel
    get part() { return want ? got / want : 0; }, get decks() { return WALK.filter((d) => host.decks[d]); }, get deck() { return deck; }, get rival() { return rival; }, set rival(d) { rival = d; own = true; label(); }, get saved() { return saved; }, get page() { return page; }, get lessons() { return lessons; }, set lessons(x) { lessons = x; label(); },
  };
}

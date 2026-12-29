// The match of eight, only with ?royale: its pages and its saves. Who may do what stands in royale.js, the world in realm.js, a duel is played by table.js. One land and one choice at a time.
// Everything is one state: { S, page, last, deck }. It is kept after every step under mythos-royale-1, and the running duel by table.js under mythos-royale-duel-1.
import { DECK, el, titleOf } from '../viewer/look.js';
import { SAY } from './decks.js';
import { NEW } from './stage.js';
import * as R from './royale.js';
import { createRealm } from './realm.js';

const KEY = /[?&]room\b/.test(location.search) ? 'mythos-crowd-1' : 'mythos-royale-1', calm = matchMedia('(prefers-reduced-motion:reduce)').matches, DOOR = /[?&]match\b/.test(location.search) && !/[?&](room|alone)\b/.test(location.search), wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const lum = (c) => { const [r, g, b] = c.map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const plain = (d) => { if (NEW) return NEW.plain(d); let c = [1, 3, 5].map((i) => parseInt(DECK[d][0].slice(i, i + 2), 16)); while (1.05 / (lum(c) + 0.05) < 4.6) c = c.map((x) => x * 0.95); while (1.05 / (lum(c) + 0.05) > 9) c = c.map((x, i) => x + ([78, 98, 140][i] - x) * 0.12); return `rgb(${c.map(Math.round)})`; }; // a deck's colour, dark enough for white letters

const ground = (d) => { const p = el('img', 'paint'); p.alt = ''; p.src = NEW ? NEW.place(d) : `assets/scenes/${d.toLowerCase()}.webp`; return p; }; // the place of a deck, from the look that is on
const GAIN = (n, who = 'you') => `+${n} ATK and DEF for ${who}`, TOLD = 'mythos-royale-told';

export function createMatch(game) {
  const box = el('section'), canvas = el('canvas'), foot = el('div', 'foot'), mine = el('div', 'mine'), out = el('button', 'out'), over = el('div', 'above'), css = el('link'); box.id = 'royale'; box.hidden = true; box.setAttribute('aria-label', 'The match'); out.setAttribute('aria-label', 'Leave the match'); css.rel = 'stylesheet'; css.href = 'game/match.css'; box.append(canvas, over, mine, foot, out); document.head.append(css); document.body.append(box);
  let Q = null, signs = {}, realm = null, /* Q: with friends, else null */ M = null, at = '', who = null, turn = 0, isReady; const ready = new Promise((ok) => { isReady = ok; });
  const keep = () => { try { localStorage[KEY] = JSON.stringify(M); } catch {} }, kept = () => { try { const m = JSON.parse(localStorage[KEY]); return m && (!m.S || R.fits(m.S)) ? m : null; } catch { return null; } };
  const S = () => M.S, me = () => S().who[0], fresh = () => ++turn; // fresh: whatever still waited for the page before does nothing any more
  const land = (id) => R.lands(S()).find((l) => l.id === id), name = (n) => (n ? Q?.name(n) || titleOf(S().who[n].deck) : 'You');
  // ---- the few things the pages are made of
  const sign = (d, cls = '') => { const e = el('i', `sign ${cls}`); e.style.setProperty('--hue', plain(d)); e.innerHTML = `<svg viewBox="-130 -130 260 260"><path fill="#fff" fill-rule="evenodd" d="${signs[d.toLowerCase()] ?? ''}"/></svg>`; return e; };
  const flames = (n, cls = '') => { const e = el('span', `flames ${cls}`); e.setAttribute('role', 'img'); e.setAttribute('aria-label', `${n} ${n === 1 ? 'spark' : 'sparks'}`); if (n > 5) e.append(el('i'), el('b', '', n)); else for (let i = 0; i < n; i++) e.append(el('i')); return e; };
  const key = (say, f, cls = 'full', act = say) => { const b = el('button', `rkey ${cls}`, say); b.dataset.act = act; b.onclick = () => { game.sound.play('tap'); f(); }; return b; };
  const prev = (f) => { const b = el('button', 'rkey step prev'); b.setAttribute('aria-label', 'Back'); b.onclick = () => { game.sound.play('tap'); f(); }; return b; }, put = (...l) => { foot.replaceChildren(...l); if (l.length && l.at(-1).getBoundingClientRect().right > foot.getBoundingClientRect().right - 9) for (const e of foot.querySelectorAll('.say')) e.textContent = e.textContent.replace(' ATK and DEF', ''); /* too narrow: the short form */ }, hue = (d) => box.style.setProperty('--hue', plain(d)), col = (...l) => { const e = el('div', 'pair'); e.append(...l); return e; }, page = (n) => { game.sound.music('home'); box.dataset.page = n; delete box.dataset.dark; over.replaceChildren(); mine.replaceChildren(); };
  const sides = (f) => { for (const [k, say] of [[-1, 'Land to the left'], [1, 'Land to the right']]) { const b = el('button', `rkey step edge ${k < 0 ? 'prev' : 'next'}`); b.setAttribute('aria-label', say); b.onclick = () => { const ring = Object.keys(R.LANDS).filter((x) => land(x).dry), i = ring.indexOf(at); f(ring[(i + k + ring.length) % ring.length]); }; over.append(b); } };
  const mark = () => { if (M.S) { mine.replaceChildren(sign(me().deck), flames(me().sparks), me().out === null ? lives(0) : el('small', 'lives', 'Out')); } };
  const last_ = () => (Q?.room && !R.over(S())?.done ? 'Your place' : 'The end'); // out, while friends are still in it
  const lives = (n) => el('small', 'lives', `${R.life(S(), n)} life`); // what the sparks are worth in a duel
  // ---- the world. It lives only while it is seen: a phone bears one world at a time
  const people = (s = S()) => s.who.map((w, i) => ({ id: i, deck: w.deck, hue: plain(w.deck), land: w.land, sparks: w.sparks, me: !i, out: w.out !== null })), state = (s = S()) => ({ lands: Object.fromEntries(R.lands(s).filter((l) => l.id !== R.CROWN).map((l) => [l.id, !l.dry ? 'sunk' : l.soon ? 'soon' : 'dry'])), duelists: people(s) });
  let last = 0; const loop = (now) => { if (!realm) return; const dt = Math.min(0.05, (now - last) / 1000); last = now; if (!document.hidden) { realm.frame(dt); Q?.tags(realm); } requestAnimationFrame(loop); };
  async function world_(s, where) { // shows the world as it is in s, seen at a land
    if (!realm) { const fresh_ = el('canvas'); view().replaceWith(fresh_); /* a canvas whose world was thrown away never draws again */ const r = await createRealm({ canvas: fresh_, calm, tier: document.documentElement.dataset.tier, margins: rim(), signs }); if (realm) { r.dispose(); } else { realm = r; margins(); last = performance.now(); requestAnimationFrame(loop); } wire(fresh_); }
    realm.show({ ...s, at: where });
  }
  const drop = () => { realm?.dispose(); realm = null; }, view = () => box.querySelector('canvas'), margins = () => realm?.margins(rim()), rim = () => [0, 0, innerHeight > innerWidth ? 138 : 80, 0];
  addEventListener('resize', () => { realm?.resize(); margins(); });
  let down = null; function wire(c) { c.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; }); c.addEventListener('pointerup', (e) => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 12) return; const r = c.getBoundingClientRect(), hit = realm?.pick(e.clientX - r.left, e.clientY - r.top); if (hit) tapped(hit); }); }
  const tapped = ({ land: l, duelist: n }) => { if (box.dataset.page === 'land') return l !== R.CROWN && pickLand(l); if (box.dataset.page !== 'roam' || S().phase !== 'day' || !land(l)?.dry || l === R.CROWN) return; if (n) who = n; else if (l !== at) who = null; go(l); };

  // ---- 1. the deck, then the land
  const walk = game.decks; let drawn = '';
  function deck(d = M.deck) {
    fresh(); drop(); page('deck'); M = { deck: d, page: 'deck' }; keep(); hue(d); const i = walk.indexOf(d), to = (k) => () => { game.sound.play('tap'); deck(walk[(i + k + walk.length) % walk.length]); }, a = el('button', 'rkey step prev'), b = el('button', 'rkey step next'); a.setAttribute('aria-label', 'Deck before'); b.setAttribute('aria-label', 'Next deck'); a.onclick = to(-1); b.onclick = to(1);
    const p = el('div', 'hall'); p.append(ground(d)); if (NEW?.CARD) { p.append(NEW.windowCard(d, { free: true })); p.querySelector('.c3p')?.remove(); } /* his first monster stands in his place, as on the start page, without his numbers */ if (drawn && !calm) p.animate([{ opacity: 0 }, { opacity: 1 }], 220); drawn = d; over.append(p); if (Q) over.append(Q.nick()); const h = two(titleOf(d), SAY[d]); put(sign(d, 'big'), h, a, b, key('Choose', () => start(R.homeOf(d))));
  }
  async function start(id) {
    const t = fresh(); page('land'); M = { deck: M.deck, page: 'land', draft: M.draft ?? game.seed ?? Math.floor(Math.random() * 2 ** 30) + 1 }; keep(); at = id; put(); M.S = R.create({ deck: M.deck, land: id, seed: M.draft }); const s = state(); await world_({ lands: Object.fromEntries(Object.keys(s.lands).map((l) => [l, 'dry'])), duelists: s.duelists.slice(0, 1) }, id); if (t === turn) { sides((l) => pickLand(l)); let told = false; try { told = !!localStorage[TOLD]; } catch {} if (!told) over.append(el('p', 'goal', 'Eight duelists. The last one with sparks wins.')); pickLand(id, true); }
  }
  function pickLand(id, now) {
    if (!now && id !== at) { realm.glide(id); game.sound.play('pick'); } at = id; lay(0, 800); const l = land(id), row = el('div', 'homes'); for (const d of l.home) row.append(sign(d, d === M.deck ? 'mine_' : ''));
    put(key('Deck', () => deck(), 'plain'), two(l.name, l.mine ? GAIN(R.HOME_BONUS) : ''), col(el('span', 'say', 'Home of'), row), key('Start here', () => { try { localStorage[TOLD] = 1; } catch {} if (Q) return Q.open(M.deck, id); M = { deck: M.deck, S: R.create({ deck: M.deck, land: id, seed: M.draft }), page: 'roam' }; keep(); roam(); }));
  }
  let wants = 0; const lay = (n, ms) => { const mine_ = ++wants; game.lay(n ? [M.deck, S().who[n].deck] : [M.deck], () => mine_ === wants && !box.hidden && ['land', 'roam', 'stake'].includes(box.dataset.page), ms); }; // what the duel will need is brought while he looks at the lands
  const two = (h, say, cls = '') => { const e = el('div', 'pair'); e.append(el('h2', '', h)); if (say) e.append(el('span', `say ${cls}`, say)); return e; };
  // ---- 2. the realm: where am I, who is here, one key
  async function roam(where) {
    const t = fresh(); page('roam'); M.page = 'roam'; keep(); hue(me().deck); at = where ?? S().duel?.land ?? S().ask?.land ?? me().land; who = null; put(); mark(); await world_(state(), at); if (t !== turn) return; if (S().phase === 'day') { sides((l) => { who = null; go(l); }); const say = S().day === 1 ? 'If your land sinks at night, you drift on' : S().day === R.RULE.all ? 'From today the loser is out' : ''; if (say) over.append(el('p', 'goal day_', say)); } here();
  }
  async function go(id) { const t = turn; if (id !== at) { at = id; game.sound.play('pick'); here(); await realm.glide(id); if (t !== turn || box.dataset.page !== 'roam' || at !== id) return; /* a quick finger is already at the stake */ } here(); }
  const edge = (c) => (c.mine ? GAIN(c.mine) : c.theirs ? GAIN(c.theirs, 'them') : '');
  function here() {
    if (Q?.here()) return; if (S().phase === 'day' && !over.querySelector('.edge')) sides((l) => { who = null; go(l); }); // the question that took them away is gone
    const s = S(), l = land(at); if (s.phase === 'duel') { const { a, b } = s.duel, foe = a ? a : b, last = s.duel.land === R.CROWN, begun = !!M.begun; lay(foe, 800); return put(two(last ? 'The last duel' : l.name, begun ? 'Your duel goes on' : ''), sign(s.who[foe].deck, 'big'), rival(foe), key(begun ? 'Continue' : 'Duel', resume)); }
    if (s.phase === 'ask') { const { who: n, stake } = s.ask, b = el('div', 'keys'); lay(n, 800); if (!Q?.room || s.may.refuse) b.append(key('No', () => { if (Q?.room) return Q.op({ a: 'answer', yes: false }); R.answer(s, false); keep(); sides((l) => { who = null; go(l); }); here(); }, 'plain')); b.append(key('Duel', () => { if (Q?.room) return Q.op({ a: 'answer', yes: true }); R.answer(s, true); keep(); fight(); })); const e = el('div', 'pair'); e.append(el('b', '', `${name(n)} wants a duel`), R.all(s) ? el('span', 'say warn', 'Loser is out') : flames(stake)); return put(sign(s.who[n].deck, 'big'), e, b); }
    const all = R.choices(s), list = all.filter((c) => c.land === at); if (!list.some((c) => c.who === who)) who = list[0]?.who ?? null; const c = list.find((x) => x.who === who); lay(c?.who, 1500); const row = el('div', 'homes'); if (list.length > 1) for (const { who: n } of list) { const b = el('button', 'chip'); b.append(sign(s.who[n].deck)); if (Q?.name(n)) { b.append(el('small', '', name(n))); b.classList.add('friend'); } b.setAttribute('aria-label', name(n)); b.setAttribute('aria-pressed', n === who); b.onclick = () => { who = n; game.sound.play('pick'); here(); }; row.append(b); }
    const full = !c && s.who.some((w, i) => i && w.out === null && w.land === at), left = two(l.name, l.soon ? 'Sinks tonight' : c ? edge(c) : full ? '' : 'Nobody is here', l.soon ? 'warn' : ''); if (l.soon && c && edge(c)) left.append(el('span', 'say', edge(c))); if (full) left.append(el('span', 'say', 'Busy with somebody else'));
    const sit = (say) => key(say, () => { if (Q?.room) { Q.op({ a: 'go', land: at }); return Q.op({ a: 'rest' }); } R.go(s, at); if (R.rest(s)) { keep(); dusk(); } }, 'plain', 'Wait'), may = R.mayRest(s);
    if (!all.length) return put(two(l.name, 'Everybody is busy'), ...(may ? [key('Sit out', () => { Q.op({ a: 'rest' }); }, 'full', 'Sit out')] : [])); /* only among friends */ if (!c) return put(left, keys(...(may ? [sit(R.all(s) ? 'Sit out' : 'Wait, lose 1')] : []), key('Next rival', () => go(nearest(all)))));
    put(left, ...(list.length > 1 ? [row] : [sign(s.who[who].deck, 'big')]), rival(who), keys(...(may && R.all(s) ? [sit('Sit out')] : []), key('Duel', () => stake(c), 'full', 'Duel')));
  }
  const keys = (...l) => { const e = el('div', 'keys'); e.append(...l); return e; }, nearest = (l) => { const ring = Object.keys(R.LANDS), i = ring.indexOf(at); return [1, 6, 2, 5, 3, 4].map((k) => ring[(i + k) % 7]).find((x) => l.some((c) => c.land === x)); };
  const rival = (n) => { const e = el('div', 'pair'), all = S().phase === 'day' && R.all(S()), b = el('b', '', name(n)), f = el('div', 'row_'); f.append(flames(S().who[n].sparks), lives(n)); if (all) { const r = el('div', 'row_'); r.append(b, f); e.append(r, el('span', 'say warn', 'Loser is out')); } else e.append(b, f); return e; };
  // ---- 3. the stake: flames, nothing else. Where there is nothing to choose it is not asked
  function stake({ who: n, stakes: [low, high] }) {
    const put_ = (k) => { if (Q?.room) { box.dataset.page = 'roam'; return Q.op({ a: 'challenge', who: n, stake: k }); } if (!R.challenge(S(), n, k)) return here(); keep(); fight(); }; if (low === high) return put_(low);
    const row = el('div', 'stakes'), back = prev(() => { box.dataset.page = 'roam'; here(); }); box.dataset.page = 'stake';
    for (let k = low; k <= high; k++) { const b = el('button', 'rkey stake'); b.dataset.stake = k; b.append(flames(k)); b.setAttribute('aria-label', `Stake ${k}`); b.onclick = () => { game.sound.play('pick'); put_(k); }; row.append(b); } put(back, sign(S().who[n].deck, 'big'), (() => { const e = el('div', 'pair bet_'); e.append(el('b', '', 'How many sparks do you bet?'), el('span', 'say', 'Each is worth 1000 life')); return e; })(), row);
  }
  // ---- 4. the duel, played by table.js. It is settled with the deciding move, before its last picture, so that a reload neither loses nor doubles it
  const joint = (x = R.side(S())) => { return { arena: x.ground ?? 'arena', life: x.life, tricks: x.tricks, tune: (d, again) => { if (!again) d.side.forEach((q, i) => { q.home = x.home[i]; q.life = x.life[i]; }); }, won, over: async (w) => { won(w); await wait(game.fast ? 0 : 500); result(); } }; };
  const won = (w) => { if (Q?.room) return Q.won(w); const s = S(); if (s.phase !== 'duel') return; const { a, b, stake } = s.duel, foe = a || b, before = [s.who[0].sparks, s.who[foe].sparks]; const e = R.settle(s, w).find((x) => x.is === 'duel'); M.last = { foe, stake: e?.stake ?? stake, won: w, before }; M.begun = false; M.page = 'result'; keep(); };
  const enter = () => { fresh(); drop(); box.hidden = true; game.hide(); M.page = 'duel'; M.begun = true; keep(); api.duel = joint(); };
  function fight() { if (Q?.room) return Q.fight(); const x = R.side(S()); enter(); game.begin(...x.decks, x.seed, 0, true); }
  function resume() { if (Q?.room) return Q.fight(); const had = M.begun; enter(); if (!had || !game.restore()) { const x = R.side(S()); game.begin(...x.decks, x.seed, 0, true); } }
  // ---- 5. the sparks go over to the winner
  async function result() {
    const t = fresh(); api.duel = null; box.hidden = false; page('result'); const { foe, stake, won: w, before } = M.last, p = S().who[foe], after = [before[0] + (w ? stake : -stake), before[1] + (w ? -stake : stake)]; hue(me().deck); put(); await world_(state(), me().land); if (t !== turn) return;
    const side = (d, n, say) => { const e = el('div', 'side'); e.append(sign(d, 'huge'), el('b', '', say), flames(n)); return e; }, a = side(me().deck, before[0], 'You'), b = side(p.deck, before[1], name(foe)), duo = el('div', 'duo'), say = el('h2', w ? 'won' : '', w ? 'Won' : 'Lost'); duo.append(a, say, b); over.replaceChildren(duo);
    const [from, to] = w ? [b, a] : [a, b];
    await wait(game.fast || calm ? 0 : 450); if (t !== turn) return; if (!calm && !game.fast) { const q = to.lastChild.getBoundingClientRect(); await Promise.all(Array.from({ length: stake }, async (_, i) => { const f = [...from.lastChild.querySelectorAll('i')].at(-1 - i) ?? from.lastChild.firstChild; if (!f) return; const r = f.getBoundingClientRect(), g = flames(1, 'flies'); g.style.cssText = `left:${r.left}px;top:${r.top}px`; box.append(g); f.style.visibility = 'hidden'; game.sound.play('soul', { delay: i * 0.16 }); const x = q.left + q.width / 2 - r.left, y = q.top - r.top; await g.animate([{ transform: 'none' }, { transform: `translate(${x / 2}px,${y / 2 - 60}px) scale(1.5)`, offset: 0.5 }, { transform: `translate(${x}px,${y}px)` }], { duration: 900, delay: i * 160, easing: 'cubic-bezier(.45,.05,.35,1)', fill: 'both' }).finished; g.remove(); })); }
    if (t !== turn) return; const left_ = (n) => (n ? flames(n) : el('span', 'say warn', 'Out')); a.lastChild.replaceWith(left_(after[0])); b.lastChild.replaceWith(left_(after[1])); if (Q?.room) { Q.fresh(Q.night()); if (M.last.cut) say.append(el('span', 'say', M.last.cut === 'left' ? 'Your friend has left' : 'The computer finished it')); const over_ = R.over(Q.now); return put(el('span', 'gap'), key(over_ ? 'The end' : Q.night() ? 'Night falls' : 'Go on', () => (Q.night() ? dusk() : over_ ? end() : roam()))); } const done = R.over(S()); put(el('span', 'gap'), key(done ? last_() : 'Night falls', () => (done ? end() : dusk())));
  }
  // ---- 6. the night: the others really play, a little in every picture; who beat whom comes line by line, then the sea rises
  let hurry = null; box.addEventListener('pointerup', (e) => { if (box.dataset.page === 'night' && !e.target.closest('button')) hurry?.(); }); // a tap: go on
  async function dusk() {
    if (Q?.room) Q.dusk();
    const t = fresh(), s = S(), old = state(), day = s.day; page('night'); box.dataset.dark = 1; M.page = 'night'; keep(); put(); mark(); let quick = game.fast, on; const tapped_ = new Promise((ok) => { on = ok; }), upTo = (f) => (quick ? null : Promise.race([f(), tapped_])); hurry = () => { quick = true; on(); }; const news = el('div', 'nights'); over.append(news); if (!Q?.room) put(el('span', 'gap'), key('Skip', () => { put(); hurry(); }, 'plain')); for (const e of tonight(day)) line(news, e);
    const seen = me().land, soon = [...s.soon]; await world_(old, seen); if (t !== turn) return; if (!quick) for (const x of soon) realm.warn(x); /* evening comes with the night only: by day the sun is high */ await upTo(() => realm.glide('all', 1300)); if (t !== turn) return; const gone = [];
    while (t === turn) {
      const l = Q?.room ? Q.work(s) : R.work(s, game.fast ? 200 : 6); if (l === null) break; if (!l.length) { await new Promise((ok) => (game.fast ? setTimeout(ok) : requestAnimationFrame(ok))); continue; } keep();
      for (const e of l) {
        if (e.is === 'duel' && e.a && e.b) { line(news, e); game.sound.play('lay'); await upTo(() => wait(500)); } else if (e.is === 'tide') { mark(); line(news, e); await upTo(() => wait(500)); }
        if (t !== turn) return;
      }
      if (l.some((e) => e.is === 'move' || e.is === 'final')) { const go_ = () => realm.stand(people()); if (quick) go_(); else await upTo(go_); if (t !== turn) return; } const wet = l.filter((e) => e.is === 'sink').map((e) => e.land); // first they leave the land, then it goes
      if (wet.length) { gone.push(...wet); await upTo(() => wait(400)); if (t !== turn) return; if (!calm) news.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 400, fill: 'forwards' }); else news.remove(); /* nothing lies over the land that goes */ game.sound.play('fall'); await upTo(() => Promise.all(wet.map((x) => realm.sink(x, 2200)))); if (t !== turn) return; if (quick) realm.show({ ...state(), at: 'all' }); }
      if (s.phase === 'night' && s.who[0].out !== null) break;
    }
    if (t !== turn) return; put(); M.drift = me().out === null && me().land !== seen && me().land !== R.CROWN ? me().land : ''; Q?.fresh(); dawn(gone);
  }
  const tonight = (day) => S().log.filter((e) => e.day === day && e.is === 'duel' && e.a && e.b);
  function line(box_, e) { const p = el('p'); if (e.is === 'tide') p.append(sign(me().deck), el('span', '', 'The sea took a spark')); else { const l = e.won === e.a ? e.b : e.a; p.append(sign(S().who[e.won].deck), el('span', '', `${name(e.won)} beat ${name(l)}`), sign(S().who[l].deck, S().who[l].out !== null ? 'gone' : '')); } if (!calm) p.animate([{ opacity: 0 }, { opacity: 1 }], 250); box_.append(p); if (box_.childElementCount > 3) box_.firstChild.remove(); }
  function dawn(gone = []) {
    M.gone = gone.length ? gone : M.gone ?? []; M.page = 'dawn'; delete box.dataset.dark; keep(); mark(); const n = M.gone.map((l) => land(l).name), done = R.over(S()), final = S().phase === 'duel'; hue(me().deck);
    put(two(me().out !== null ? 'You are out' : !n.length ? 'A quiet night' : `${n.join(' and ')} sank`, M.drift ? `You drifted to ${land(M.drift).name}` : ''), key(done ? last_() : final ? 'The last duel' : 'Next day', () => { M.gone = null; M.drift = ''; if (done) end(); else roam(); }));
  }
  // ---- 7. the end. If you are out, the others play on until somebody has won
  async function end() {
    const t = fresh(); drop(); page('end'); M.page = 'end'; keep(); hue(me().deck); put(); if (Q?.room && !R.over(S())?.done) return Q.out(); const s = S(); while (t === turn && !R.over(s)?.done) { if (R.work(s, game.fast ? 200 : 10) === null) break; await new Promise((ok) => setTimeout(ok)); } if (t !== turn) return; keep(); const l = s.who.map((_, i) => i).sort((a, b) => s.who[a].place - s.who[b].place), place = me().place;
    const p = ground(s.who[l[0]].deck), list = el('ol'); for (const n of l) { const e = el('li', n ? '' : 'me'); e.append(el('b', '', s.who[n].place), sign(s.who[n].deck), el('span', '', name(n))); list.append(e); } over.replaceChildren(p, list);
    put(two(place === 1 ? 'Last one standing' : `Place ${place}`), key('Again', () => { Q?.leave(); M = { deck: me().deck }; deck(); }));
  }
  out.onclick = () => { game.sound.play('tap'); if (Q?.ask()) return; const q = location.search.slice(1).split('&').filter((x) => x && !/^(royale|match|room|alone)\b/.test(x)).join('&'); location.href = `${location.pathname}${q && `?${q}`}`; }; // to the start page, where a key leads back; the match waits
  const friends = async () => (await import('./crowd.js')).createCrowd({ game, titleOf, friend: (n) => Q.name(n), ground, flames, box, over, key, put, page, sign, two, name, fresh, drop, enter, keep, roam, here, dusk, end, result, hue, get M() { return M; }, set M(m) { M = m; }, deck: (other) => { M = { deck: M.deck }; deck(); if (other !== undefined && Q.talk) { const p = el('p', 'goal', Q.talk); over.append(p); } } }); // several people, only with ?royale&room
  // ---- the first page of ?match=1: alone or with friends. The realm lies behind it
  async function door() {
    const t = fresh(), had = kept(); page('door'); M = { deck: 'Dragon', page: 'door' }; hue('Dragon'); put(); const ids = Object.keys(R.LANDS); await world_({ lands: Object.fromEntries(ids.map((l) => [l, 'dry'])), duelists: [] }, 'all'); if (t !== turn) return;
    const to = (q) => { location.href = `${location.pathname}?${[...location.search.slice(1).split('&').filter((x) => x && !/^(royale|match)\b/.test(x)), 'match=1', q].join('&')}`; }; /* whatever else stands in the address stays */ put(two('Match of eight', 'The last one with sparks wins'), keys(key('With friends', () => to('room'), 'plain'), key(had?.S && !R.over(had.S) ? 'Go on alone' : 'Alone', () => to('alone'))));
  }
  const PAGES = { deck: () => deck(), land: () => start(R.homeOf(M.deck)), roam: () => roam(), duel: () => resume(), result, night: () => dusk(), dawn: async () => { const t = fresh(); page('night'); put(); await world_(state(), me().land); if (t === turn) dawn(); }, end };
  const api = {
    ready, duel: null, get M() { return M; }, get realm() { return realm; }, get at() { return at; }, get crowd() { return Q; }, go,
    home() { api.duel = null; box.hidden = false; roam(); }, // the duel was left
    async start() {
      if (game.crowd) { Q = await friends(); await Q.know(); } R.know(game.cards); signs = await fetch('assets/royale/signs.json').then((r) => r.json()).catch(() => ({})); let own = ''; try { own = localStorage['mythos-deck'] ?? ''; } catch {} M = kept() ?? { page: 'deck' }; if (!walk.includes(M.deck)) M.deck = walk.includes(own) ? own : 'Dragon'; box.hidden = false; document.body.classList.add('royal');
      let left = false; try { left = !!localStorage['mythos-royale-left']; } catch {} const p = !M.S || M.page === 'land' ? (M.page === 'land' ? 'land' : 'deck') : S().phase === 'duel' && M.page === 'duel' ? (left ? 'roam' : 'duel') : PAGES[M.page] ? M.page : 'roam'; if (Q && (M.S?.people || M.page === 'room')) { M = { deck: M.deck, page: 'deck' }; } /* room: he was still waiting at the door */ if (DOOR) { door(); return isReady(); } if (Q?.again()) return isReady(); PAGES[M.page === 'deck' ? 'deck' : p](); isReady();
    },
  };
  return api;
}

// The match of eight with friends, only with ?royale&room: what match.js shows is here fed from the room (room.js) instead of from its own rules. The pages stay the same ones; new are the room, the waiting and the clock.
// M.S is always the match as this person sees it, himself as number 0 (as() in royale.js). v: what was told last. Whatever a person does goes to whoever keeps the order, and the page follows when his answer is here.
import { el } from '../viewer/look.js';
import * as C from './crew.js';
import * as R from './royale.js';
import * as net from './room.js';

export function createCrowd(h) {
  const { game, box, key, put, page, sign, two, over } = h, name = (n) => h.name(n), clock = el('div', 'clock'), apart = el('div', 'apart'); clock.hidden = apart.hidden = true; document.body.append(clock, apart);
  let room = null, v = null, t = null, asked = 0, half = null, used = 0, was = 0, queue = null, seen = 0, list = null, names = [], mine = 0, awake = null, talk = ''; // t: the duel on the table { D, me, r }; half: since when the clock runs; used: what this person has thought since then; seen: the last night that was shown
  const now = () => performance.now(), to = (i) => R.turned(i, v.seat), view = () => R.as(v.S, v.seat), S = () => h.M.S, night = () => v?.night && v.night.day > seen, op = (o) => { asked = now(); room.op(o); follow(); return true; };
  const hooks = {
    code: () => lobby(), lobby: (l, me, n) => { list = l; names = n; mine = me; lobby(); }, state: (s) => away(s === 'away' ? 'No line to whoever made the link' : ''), alone: (gone) => away(room?.maker ? 'The meeting point cannot be reached' : gone ? 'Whoever made the link has left' : 'Whoever made the link is gone', true),
    over: (why, id) => { room = null; sleep(); list = null; talk = why; apart.hidden = true; h.deck(true); }, now: (x, how) => { const first = !v, was_ = v && S()?.asks ? { S: S(), page: box.dataset.page, lost: lost_ } : null; v = x; lost_ = [...(v.lost ?? [])]; if (how && !first) { if (box.dataset.waits && !box.hidden) show(S()); return; } if (was_) told(was_); asked = 0; half = v.half === null ? null : now() - v.half; if (first) begin(); else follow(); },
  };
  // One short line on what happened to a question, or to whoever is dueled. It stands for a few seconds.
  let lost_ = [], word_ = null; const word = el('div', 'apart word_'); let tried = null; // tried: whom this person has just asked
  function hint(say) { clearTimeout(word_); word.textContent = say; (box.hidden ? document.body : box).append(word); word_ = setTimeout(() => word.remove(), 5000); }
  function told({ S: old, lost }) {
    const s = view(); if (s.day !== old.day || !s.asks || R.over(s)) return; const busy = (i) => s.duels.some((d) => d.a === i || d.b === i) || s.asks.some((q) => q.who === i || q.to === i) || s.done.includes(i), of = (l, k) => l.asks?.find((q) => q[k] === 0), duel = s.duels.some((d) => d.a === 0 || d.b === 0) || s.done.includes(0), t_ = tried; tried = null; if (t_ !== null && !duel && !of(s, 'who') && busy(t_)) return hint(`${name(t_)} is busy now`);
    const a = of(old, 'who'), b = of(old, 'to'); if (a && !of(s, 'who') && !duel) return hint(busy(a.to) ? `${name(a.to)} is busy now` : `${name(a.to)} said no`); if (b && !of(s, 'to') && !duel && !asked) return hint(`${name(b.who)} no longer waits`);
    const D = t?.D, p = D && box.hidden ? D.who[1 - t.me] : null; if (p === null || p === undefined) return; const n = names[p]; if (D.bot?.[1 - t.me] != null) { if (gone_ !== `${D.id} bot`) { gone_ = `${D.id} bot`; hint(`The computer plays for ${n}`); } } else if (v.lost.includes(p) && !lost.includes(p)) hint(`No line to ${n}`); else if (!v.lost.includes(p) && lost.includes(p)) hint(`${n} is back`);
  }
  let gone_ = '';
  // The names of the friends on the map, each right under his flag: small letters, nothing else. Two that would lie on each other stand one under the other.
  const tags_ = el('div', 'tags'), tag = new Map(); box.append(tags_); let looked = 0;
  function tags(realm) {
    const s = S(), on = v && ['roam', 'night', 'stake'].includes(box.dataset.page) && s?.who, look = now() - looked > 250, laid = []; if (look) looked = now(); tags_.hidden = !on; if (!on) return; const foot = box.querySelector('.foot').getBoundingClientRect().top;
    for (let i = 1; i < s.who.length; i++) {
      const say = s.who[i].out === null ? h.friend(i) : '', q = say && realm.under(i, look); let e = tag.get(i); if (!q) { if (e) e.hidden = true; continue; } if (!e) { e = el('span'); tag.set(i, e); tags_.append(e); } if (e.textContent !== say) { e.textContent = say; e.w = 0; } if (look) e.hides = q.hides;
      e.hidden = false; e.w ||= e.offsetWidth; const x = Math.max(4 + e.w / 2, Math.min(innerWidth - 4 - e.w / 2, q.x)); let y = q.y; for (const l of laid) if (Math.abs(l.x - x) < (l.w + e.w) / 2 + 3 && Math.abs(l.y - y) < 15) y = l.y + 15;
      if (!q.ahead || e.hides || q.x < 0 || q.x > innerWidth || y + 16 > foot || y < 0) { e.hidden = true; continue; } laid.push({ x, y, w: e.w }); e.style.transform = `translate(${Math.round(x - e.w / 2)}px,${Math.round(y)}px)`;
    }
  }
  // The line is gone. Whoever is in the middle of his own duel plays on; when nobody keeps the order any more, he can go on alone.
  function away(say, end) { apart.hidden = !say; if (!say) return; apart.replaceChildren(el('span', '', say)); if (end && (v ? R.over(view()) === null : room?.maker)) apart.append(key('Play on alone', solo)); }
  function solo() { const n_ = v ? Array.from({ length: 8 }, (_, i) => names[to(i)] ?? '') : names, s = room?.alone(); if (!s) return; solo_ = n_; sleep(); if (t) game.stop(); room = v = t = null; half = null; apart.hidden = clock.hidden = true; box.hidden = false; h.M = { deck: s.who[0].deck, S: s, page: 'roam', alone: 1 }; h.keep(); h.roam(); }
  // The names. Each one is typed by its owner, stays on his device and goes only to the others in the room.
  const KEEP = 'Keep this page open, or your friends play on alone', NICK = 'mythos-name', own = () => { try { return net.cleanName(localStorage[NICK]); } catch { return ''; } }, called = (seat, deck) => names[seat] || h.titleOf(deck);
  function nick() { const e = el('input', 'nick'); e.type = 'text'; e.placeholder = 'Your name'; e.setAttribute('aria-label', 'Your name'); e.maxLength = 12; e.autocomplete = 'off'; e.spellcheck = false; e.enterKeyHint = 'done'; e.value = own(); e.oninput = () => { const t = net.cleanName(e.value); if (t !== e.value.trim()) e.value = t; try { localStorage[NICK] = t; } catch {} }; e.onkeydown = (x) => { if (x.key === 'Enter') e.blur(); }; const l = el('label', 'nick_'); l.append(el('span', '', 'Your name'), e); return l; }
  // Whoever leaves in the middle is asked first, and told what it means for the others.
  const leaves = el('div', 'leaves'); leaves.hidden = true; document.body.append(leaves);
  function ask(then = () => { location.href = location.pathname; }) {
    if (!room || (!v && !room.maker) || (v && v.S.phase === 'over')) return false; const l = v ? S().people.filter((i) => i && S().who[i].out === null).length : (list?.length ?? 1) - 1; if (room.maker && !l && !v) return false;
    const say = room.maker ? (v ? 'Your friends then play on alone, against computers.' : 'The room closes for everybody.') : R.over(view()) ? '' : 'The computer then plays for you.'; if (!say) return false; const box_ = el('div'); box_.append(el('h2', '', 'Leave the match?'), el('p', '', say), keys(key('Stay', () => { leaves.hidden = true; }), key('Leave', () => { leaves.hidden = true; leave(); then(); }, 'plain'))); leaves.replaceChildren(box_); leaves.hidden = false; return true;
  }
  // The device of whoever made the link keeps the order, so its screen has to stay on.
  async function wake() { if (!room?.maker || !navigator.wakeLock || awake || document.hidden) return; try { const l = awake = await navigator.wakeLock.request('screen'); l.onrelease = () => { if (awake === l) awake = null; }; } catch { awake = null; } } const sleep = () => { awake?.release?.().catch?.(() => {}); awake = null; };
  document.addEventListener('visibilitychange', wake);
  const paint = h.ground; // the place of a deck, from the look that is on
  // ---- the room, before it begins
  function lobby() {
    if (v || !room) return; h.fresh(); h.drop(); page('room'); h.M.page = 'room'; h.hue(h.M.deck); wake(); const l = list ?? [h.M.deck], n = l.length, row = el('ol'); if (!list) names = [own()];
    for (let i = 0; i < 8; i++) { const e = el('li', i === mine ? 'me' : l[i] ? '' : 'none'); e.append(l[i] ? sign(l[i]) : el('i', 'seat'), el('span', '', l[i] ? called(i, l[i]) : 'Computer')); row.append(e); } over.replaceChildren(paint(h.M.deck), row);
    if (!room.maker) return put(two('The room', `${called(0, l[0])} starts the match`)); over.append(el('p', 'goal', KEEP));
    const link = net.matchLink(room.code), copy = key(navigator.share && matchMedia('(pointer:coarse)').matches ? 'Send link' : 'Copy link', async () => { if (copy.textContent === 'Send link') try { return await navigator.share({ title: 'Mythos', text: 'A match of eight in Mythos', url: link }); } catch (e) { if (e.name === 'AbortError') return; } try { await navigator.clipboard.writeText(link); copy.textContent = 'Copied'; } catch { copy.textContent = room.code; } }, n < 2 ? 'full' : 'plain', 'Copy link');
    put(two(`Room ${room.code}`, n < 2 ? 'Send the link to your friends' : `You and ${n - 1} ${n > 2 ? 'friends' : 'friend'}`), n < 2 ? copy : keys(copy, key('Start', () => room.start())));
  }
  function leave() { if (/^#match-/i.test(location.hash)) history.replaceState(history.state, '', location.pathname + location.search); /* that invitation is used up: whoever plays again opens a room of his own */ room?.close(); room = v = null; solo_ = null; clock.hidden = apart.hidden = true; sleep(); }
  let solo_ = null; const keys = (...l) => { const e = el('div', 'keys'); e.append(...l); return e; };
  function begin() { seen = v.night?.day ?? 0; names = v.names ?? []; wake(); apart.hidden = true; h.M.S = view(); h.M.deck = h.M.S.who[0].deck; h.keep(); if (R.over(h.M.S)) return h.end(); if (h.M.S.phase !== 'duel') h.M.begun = false; else return fight('late'); h.roam(); }
  // Something is new. What is being shown is shown to its end; then the page asks here again.
  function follow() {
    if (!v) return; const p = box.hidden ? 'table' : box.dataset.page; if (p === 'table') { if (t && v.duel?.id !== t.D.id && game.d?.winner === null) cut(); return; }
    if (['result', 'night'].includes(p)) return; if (night() && p !== 'end') return h.dusk(); h.M.S = view(); h.keep(); if (p === 'end') return h.end(); if (h.M.S.phase === 'duel') return fight(); if (p === 'stake' && R.choices(h.M.S).length) return; if (box.dataset.page === 'stake') box.dataset.page = 'roam'; h.here();
  }
  // In the realm: true if there is nothing to choose just now.
  function here() {
    over.querySelector('.friends')?.remove(); delete box.dataset.waits; if (!room || !v) return false; const s = S(), wait_ = asked && now() - asked < 8000; if (s.phase === 'day' && !wait_) return false; if (['duel', 'ask'].includes(s.phase) && !wait_) return false;
    const l = s.people.filter((i) => i && s.who[i].out === null && !s.done.includes(i)), q = s.asks.find((x) => x.who === 0), first = l[0] === undefined ? '' : name(l[0]); show(s); box.dataset.waits = 1;
    put(s.away ? two('Waiting', 'The computer plays for you until the morning') : two(wait_ ? 'One moment' : 'Waiting', wait_ ? '' : q ? `${name(q.to)} says yes or no` : l.length ? `for ${l.length > 1 ? `${l.length} friends` : first}, then night falls` : '')); return true;
  }
  // Who of the friends still duels, and against whom; whoever has finished is dim.
  function show(s) { const l = s.people.filter((i) => i && s.who[i].out === null); for (const x of over.querySelectorAll('.friends,.day_')) x.remove(); if (!l.length) return; const e = el('div', 'friends nights'); for (const i of l) { const p = el('p', s.done.includes(i) ? 'done' : ''), d = s.duels.find((x) => x.a === i || x.b === i), foe = d ? (d.a === i ? d.b : d.a) : null; if (foe !== null && l.includes(foe) && foe < i) continue; /* two friends against each other: one row */ p.append(sign(s.who[i].deck), el('span', '', name(i)), ...(foe === null ? [el('small', '', s.done.includes(i) ? 'done' : 'chooses')] : [el('small', '', (([x, y]) => `${x} : ${y}`)(((l) => (d.a === i ? l : [l[1], l[0]]))(v.how?.[d.seed] ?? [8000, 8000]))), sign(s.who[foe].deck), ...(h.friend(foe) ? [el('span', '', name(foe))] : [])])); e.append(p); } over.append(e); }
  // ---- this person is out, the others go on: the places that are taken, and who is still in it
  const count = (n) => { const e = h.flames(6); e.querySelector('b').textContent = n; e.setAttribute('aria-label', `${n} sparks`); return e; }; // in a list always one flame and its number
  function out() {
    const s = S(), l = s.who.map((_, i) => i).sort((a, b) => (s.who[a].place ?? 0) - (s.who[b].place ?? 0) || s.who[b].sparks - s.who[a].sparks), row = el('ol'); for (const n of l) { const w = s.who[n], e = el('li', n ? '' : 'me'); e.append(el('b', '', w.place ?? ''), sign(w.deck), el('span', '', name(n)), ...(w.out === null ? [count(w.sparks)] : [])); row.append(e); } over.replaceChildren(paint(s.who[0].deck), row);
    if (room.maker) over.append(el('p', 'goal', KEEP)); put(two(`Place ${s.who[0].place}`, `${s.who.filter((w) => w.out === null).length} are still in it`), key('Leave', () => { if (!ask(() => h.deck())) { leave(); h.deck(); } }, 'plain'));
  }
  // ---- a duel. The table has the moves of the friend from the book, and tells its own
  function fight(greet = true) {
    const D = v.duel, s = view(); if (!D) return h.here(); h.M.S = s; const me = D.who.indexOf(v.seat), p = 1 - me; used = 0; t = { D, me, r: null }; h.enter(); game.wire({
      pal: D.who[p] !== null, name: D.who[p] === null ? '' : names[D.who[p]], close() {}, fresh() {}, replay: (d, each) => { t.r = { d, at: [0, 0] }; return C.follow(D, t.r, each); },
      send: (m, c) => { const i = D.moves[me].length; D.moves[me].push([m, c]); t.r.at[me]++; room.op({ a: 'mv', duel: D.id, i, m, h: c }); },
      next: (d) => { const l = D.moves[p][t.r.at[p]]; if (l) { let ev; try { ev = d.do({ ...l[0], p }); } catch { return null; } t.r.at[p]++; return ev; } return D.bot?.[p] != null ? C.stand_in(d, p, D.x.tricks) : null; },
    }); const [a, b] = D.x.decks; game.begin(me ? b : a, me ? a : b, D.x.seed, me, greet);
  }
  // Won or lost, by the deciding move or by the book.
  function won(w, cut_ = null) { const D = t?.D; if (!D) return; h.M.begun = false; const s = S(), { a, b, stake, all } = s.duel, foe = a || b, before = [s.who[0].sparks, s.who[foe].sparks]; h.M.last = { foe, stake: all ? before[w ? 1 : 0] : stake, won: w, before, cut: cut_ }; t = null; clock.hidden = true; game.wire(null); }
  function cut() { const l = v.last?.id === t.D.id ? v.last : null; if (l && l.by === null && (t.ends ??= C.ends(t.D))) return; /* it was decided by the moves: the book is only ahead of the picture, the last blow is still to be seen. Unless a move is missing here: then the table would wait for ever */ if (!l) { t = null; h.M.begun = false; clock.hidden = true; game.wire(null); game.stop(); box.hidden = false; box.dataset.page = 'roam'; return h.roam().then(follow); } const w = l.w === t.me; won(w, l.by); game.stop(); h.result(); }
  // ---- the night is played by the one who keeps the order; here it is shown
  const dusk = () => { seen = v.night.day; h.M.S = Object.assign(R.as(v.night.before, v.seat), { phase: 'night' }); queue = v.night.e.map((l) => l.map((e) => R.seen(e, v.seat))); };
  function work(s) { if (!queue) return null; const l = queue.shift(); if (!l) { queue = null; return null; } for (const e of l) R.apply(s, e); return l; }
  const fresh = (hold) => { if (hold) return; queue = null; if (v) { h.M.S = view(); h.keep(); } };
  setInterval(() => { // the clock: it runs while this person thinks
    const at = now(), dt = at - was; was = at; if (!room || !v || half === null || !box.hidden && !['roam', 'stake'].includes(box.dataset.page)) { clock.hidden = true; return; }
    let left; if (t && game.d && box.hidden) { const d = game.d, p = d.ask ? d.ask.p : d.player; if (p !== t.me || d.winner !== null) { clock.hidden = true; return; } if (!game.busy && d.winner === null) used += Math.min(dt, 1000); left = C.T.clock - used; if (left <= 0 && !t.late) { t.late = true; room.op({ a: 'late', duel: t.D.id }); } } else if (!S() || S().phase === 'wait' || box.dataset.waits) { clock.hidden = true; return; } else left = C.T.clock - (at - half);
    left = Math.max(0, Math.ceil(left / 1000)); clock.hidden = false; clock.replaceChildren(el('small', '', 'Computer plays in'), el('b', '', `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`)); clock.classList.toggle('low', left < 31);
  }, 250);
  return {
    get room() { return room; }, get v() { return v; }, op: (o) => { if (o.a === 'challenge') tried = o.who; return op(o.who === undefined ? o : { ...o, who: to(o.who) }); }, here, fight, won, dusk, work, fresh, night, follow, get now() { return view(); }, get talk() { return talk; }, get used() { return used; }, set used(x) { used = x; },
    open(deck, land) { talk = ''; list = null; mine = 0; v = null; const c = net.matchFromHash(); room = c ? net.enter(c, { deck, land, name: own() }, hooks) : net.make({ deck, land, name: own(), seed: game.seed }, hooks); h.M.page = 'room'; h.keep(); lobby(); if (c) put(two('One moment', 'Looking for the room')); },
    ask, tags, again() { const c = net.matchFromHash(), k = net.kept(); if (c && k && k.code !== c) { net.forget(); return false; } /* a new invitation */ room = net.again(hooks); if (room) { page('room'); put(two('One moment', 'Looking for the room')); } return !!room; }, leave, out, nick, name: (n) => (v && room ? names[to(n)] : solo_?.[n]) || '', know: async () => { C.know(game.cards, game.stock); await game.online(); }, // online: the version of net.js counts the cards, too, and a kept room is only good for the same one
  };
}

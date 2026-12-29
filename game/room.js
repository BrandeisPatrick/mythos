// A room for two to eight people who play one match of eight: everybody is joined to whoever made the link, and he keeps the order (crew.js). The way there is the one of a duel with a friend (net.js).
//   const room = make({ deck, land }, on)          opens a room: room.code      const room = enter(code, { deck, land }, on)     const room = again(on)   the same room after a reload, or null
//   on.lobby(decks, me)  who is there before it starts     on.now(v)   how things stand, v as in told() of crew.js      on.state('here' | 'away')   the line to whoever keeps the order
//   on.over(why)         it came to nothing                on.alone(S)   the maker is gone for good: S is the last morning, for one person
//   room.start()   the maker begins      room.op({ a: ... })   what this person does      room.close()   leaves
// A line may break at any moment. Everything a person does has a number and is sent until the maker has it, and after every new line he tells everything again: so nothing is lost and nothing happens twice.
import { VERSION, cleanAction, cleanCode, newCode, wayFor } from './net.js';
import * as C from './crew.js';
import * as X from './royale.js';

const query = new URLSearchParams(globalThis.location?.search ?? ''), pace = query.get('net') === 'local' || query.get('meet') ? Number(query.get('pace')) || 1 : 1, SLOT = 'mythos-room-8', PART = 800;
const W = Object.fromEntries(Object.entries({ beat: 3000, dead: 11000, again: 2000, hello: 10000, seek: 150000, alone: 60000, sit: 20000 }).map(([k, v]) => [k, v / pace])); if (query.get('net') === 'local' || query.get('meet')) for (const k of Object.keys(C.T)) C.T[k] /= Number(query.get('clock')) || pace; // clock: only the clocks of the match run faster, for tests
export const SAY = { full: 'This match is full.', begun: 'This match has already begun.', version: 'The others have a different version of the game. Reload the page on all devices.', deck: 'Somebody else has this deck. Choose another one.', broker: 'The meeting point for online games cannot be reached.', unknown: 'This invitation is over.', gone: 'The connection was lost.', left: 'Whoever made the link has left.' };
const DECKS = new Set(Object.values(X.LANDS).flatMap((l) => l.home)), whole = (v, max) => Number.isInteger(v) && v >= 0 && v <= max, isKey = (v) => typeof v === 'string' && /^[0-9a-f]{32}$/.test(v), newKey = () => [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, '0')).join(''), sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const names_ = (l) => (Array.isArray(l) ? l.slice(0, 8).map(cleanName) : []), place = (code) => `m8-${code}`; // so that a link to a duel never leads into a match

// A name is typed by the player and goes only to the others in the room: at most twelve letters, digits, spaces and - ' . and nothing that changes the line around it.
export const cleanName = (s) => { const t = typeof s === 'string' ? s.slice(0, 80).normalize('NFC').replace(/[^\p{L}\p{M}\p{N} '.-]/gu, '').replace(/(\p{M}{2})\p{M}+/gu, '$1').replace(/ +/g, ' ').trimStart() : ''; return [...t].slice(0, 12).join('').trimEnd(); };
// What came from outside, with only the fields it may have, or null.
export function cleanOp(o) {
  if (!o || typeof o !== 'object') return null; const { a } = o;
  if (a === 'challenge') return whole(o.who, 7) && whole(o.stake, 24) ? { a, who: o.who, stake: o.stake } : null; if (a === 'answer') return typeof o.yes === 'boolean' ? { a, yes: o.yes } : null; if (a === 'rest') return { a }; if (a === 'go') return typeof o.land === 'string' && Object.hasOwn(X.LANDS, o.land) ? { a, land: o.land } : null; if (a === 'late') return whole(o.duel, 2 ** 32) ? { a, duel: o.duel } : null;
  if (a === 'mv') { const m = cleanAction(o.m); return m && !['resign', 'again'].includes(m.a) && whole(o.duel, 2 ** 32) && whole(o.i, 5000) && typeof o.h === 'string' && /^[\w-]{0,40}$/.test(o.h) ? { a, duel: o.duel, i: o.i, m, h: o.h } : null; } return null;
}
const move_ = (x) => Array.isArray(x) && x.length === 2 && cleanAction(x[0]) && typeof x[1] === 'string', moves_ = (m) => Array.isArray(m) && m.length === 2 && m.every((l) => Array.isArray(l) && l.every(move_)), duel_ = (D) => D === null || (whole(D?.id, 2 ** 32) && D.x?.decks?.every((d) => DECKS.has(d)) && D.who?.length === 2 && moves_(D.moves));
const told_ = (m) => m.k === 'mv' ? whole(m.duel, 2 ** 32) && whole(m.p, 1) && whole(m.i, 5000) && move_([m.m, m.h]) : m.k === 'how' ? whole(m.duel, 2 ** 32) && Array.isArray(m.how) && m.how.length === 2 && m.how.every((x) => whole(x, 1e6)) : m.k === 'bot' ? whole(m.duel, 2 ** 32) && Array.isArray(m.bot) : whole(m.rev, 1e9) && whole(m.seat, 7) && Array.isArray(m.S?.people) && m.S.who?.length === 8 && m.S.who.every((w) => DECKS.has(w.deck) && whole(w.sparks, 24)) && duel_(m.duel) && (m.last?.moves === undefined || (whole(m.last.id, 2 ** 32) && moves_(m.last.moves) && (m.last.bot === null || Array.isArray(m.last.bot))));

// One line: messages of any length in parts of a size every way can carry, and a beat that finds out when nobody is there any more.
function pipe(l, hear, shut) {
  let heard = Date.now(), parts = [], off = false; const down = () => { if (off) return; off = true; clearInterval(beat); l.onmessage = l.onclose = null; l.close(); shut(); }, post = (o) => { try { l.send(JSON.stringify(o)); } catch { down(); } };
  const beat = setInterval(() => { if (Date.now() - heard > W.dead) return down(); post({ k: 'hb' }); }, W.beat);
  l.onclose = down; l.onmessage = (t) => {
    if (typeof t !== 'string' || t.length > 6 * PART) return; let m; try { m = JSON.parse(t); } catch { return; } if (!m || typeof m !== 'object') return; heard = Date.now(); if (m.k === 'hb') return;
    if (m.k === 'part') { if (!whole(m.i, 400) || !whole(m.of, 400) || typeof m.t !== 'string') return; if (m.i === 0) parts = []; if (m.i !== parts.length) return; parts.push(m.t); if (parts.length < m.of) return; try { m = JSON.parse(parts.join('')); } catch { return; } finally { parts = []; } if (!m || typeof m !== 'object') return; }
    if (typeof m.k === 'string') hear(m);
  };
  return { send(o) { if (off) return; const t = JSON.stringify(o); if (t.length <= PART) return post(o); const n = Math.ceil(t.length / PART); for (let i = 0; i < n; i++) post({ k: 'part', i, of: n, t: t.slice(i * PART, (i + 1) * PART) }); }, close: (word) => { if (!off && word) post(word); setTimeout(down, word ? 200 : 0); }, get off() { return off; } };
}
const store = (o) => { try { sessionStorage.setItem(SLOT, JSON.stringify(o)); } catch {} }; export const forget = () => { try { sessionStorage.removeItem(SLOT); } catch {} };
export const kept = () => { try { const o = JSON.parse(sessionStorage.getItem(SLOT)); return o && o.v === VERSION && cleanCode(o.code) && isKey(o.key) && DECKS.has(o.deck) ? o : null; } catch { return null; } };

// ------------------------------------------------------------ whoever makes the room keeps the order
export function make({ deck, land = null, name = '', code = newCode(), seed = null }, on = {}, past = null) {
  const me = past ?? { v: VERSION, maker: true, code, key: newKey(), deck, land, seed, seats: [], K: null }, way = wayFor(me.key), G = { v: null }, lines = new Map(), day = new Map(); let over = false, open = false; // lines: key -> line; day: which night each of them was told
  if (!me.seats.length) me.seats.push({ key: me.key, deck, land, name: cleanName(name) }); const keep_ = () => { if (!over) store(me); }, now = () => Date.now(), seat = (key) => me.seats.findIndex((s) => s.key === key);
  const lobby = () => { keep_(); const l = me.seats.map((s) => s.deck), names = me.seats.map((s) => s.name); for (const [k, p] of lines) if (seat(k) > 0) p.send({ k: 'lobby', decks: l, names, me: seat(k) }); on.lobby?.(l, 0, names); };
  function flush() { // tells everybody what is new; one word on how things stand is enough
    const { K } = me; if (!K) return; const l = K.out.splice(0); keep_(); const all = l.some(([to, m]) => to === 'all' && m.k === 'now'); let mine = false, news = false; // news: more than the life in a duel of somebody else
    me.seats.forEach((s, n) => { const p = n ? lines.get(s.key) : null, tell = () => { const id = `${K.at} ${K.night?.day}`, w = day.get(n) !== id || K.S.phase === 'over'; day.set(n, id); /* the final has no day of its own */ return JSON.parse(JSON.stringify(C.told(K, n, now(), w))); }; if (n && !p) return; const rest = l.filter(([to, m]) => (to === n || to === 'all') && m.k !== 'now'), stand = all || l.some(([to, m]) => to === n && m.k === 'now'); const out = [...rest.map(([, m]) => m), ...(stand ? [tell()] : [])]; for (const m of out) if (n) p.send(m); else { C.hear(G, JSON.parse(JSON.stringify(m))); mine = true; news ||= m.k !== 'how'; } }); if (mine) on.now?.(G.v, !news);
  }
  const door = (l) => {
    let key = null; const late = setTimeout(() => { if (!key) p.close(); }, W.hello), no = (why) => p.close({ k: 'no', why });
    const p = pipe(l, (m) => {
      if (m.k === 'hi' && !key) {
        if (m.v !== VERSION) return no('version'); if (!isKey(m.key) || !DECKS.has(m.deck) || !(m.land === null || (typeof m.land === 'string' && Object.hasOwn(X.LANDS, m.land)))) return no('unknown'); let n = seat(m.key);
        if (n < 0) { if (me.K) return no('begun'); if (me.seats.length > 7) return no('full'); if (me.seats.some((s) => s.deck === m.deck)) return no('deck'); me.seats.push({ key: m.key, deck: m.deck, land: m.land, name: cleanName(m.name) }); n = me.seats.length - 1; } if (!n) return no('unknown');
        clearTimeout(late); key = m.key; const old = lines.get(key); lines.set(key, p); old?.close(); me.seats[n].left = null; p.send({ k: 'go', seat: n, got: me.K?.seats[n].got ?? 0 }); if (me.K) { day.delete(n); C.line(me.K, n, true, now()); flush(); } else lobby(); return;
      }
      const n = key ? seat(key) : -1; if (n < 1 || lines.get(key) !== p) return; if (m.k === 'bye') { if (me.K) { C.bye(me.K, n, now()); flush(); } else { me.seats.splice(n, 1); lobby(); } p.close(); return; }
      if (m.k === 'sync' && me.K) { day.delete(n); me.K.out.push([n, { k: 'now' }]); return flush(); }
      if (m.k === 'op' && me.K && whole(m.no, 1e6)) { const o = cleanOp(m.o); C.put(me.K, n, m.no, o ?? { a: 'none' }, now()); flush(); p.send({ k: 'got', no: me.K.seats[n].got }); }
    }, () => { clearTimeout(late); if (!key || lines.get(key) !== p) return; lines.delete(key); const n = seat(key); if (n < 1) return; if (me.K) { C.line(me.K, n, false, now()); flush(); } else { me.seats[n].left = now(); } });
  };
  (async () => {
    for (let i = 1; !over; i++) {
      try { await way.listen(place(me.code), door); break; } catch (e) { // the same room again after a reload: the meeting point may still hold the place of the old page
        if (over) return; if (e.why === 'taken' && !past && i < 5) { me.code = newCode(); continue; } if (me.K) { if (i === 30) on.alone?.(); } else if (i > (past ? 60 : 3)) { over = true; forget(); clearInterval(clock); return on.over?.(SAY.broker, 'broker'); } await sleep(W.again);
      }
    }
    if (over) return; open = true; keep_(); on.code?.(me.code); if (me.K) { me.seats.forEach((s, n) => { if (!n) C.line(me.K, 0, true, now()); else if (!lines.has(s.key)) C.line(me.K, n, false, now()); }); flush(); } else { me.seats.forEach((s, n) => { if (n && !lines.has(s.key)) s.left ??= now(); }); lobby(); }
  })();
  const clock = setInterval(() => { if (over || !open) return; if (me.K) { const { rev } = me.K; C.tick(me.K, now()); if (me.K.rev !== rev || me.K.out.length) flush(); } else { const l = me.seats.length; me.seats = me.seats.filter((s, n) => !n || !s.left || now() - s.left < W.sit); if (me.seats.length !== l) lobby(); } }, 1000 / Math.min(pace, 10));
  const room = { maker: true, get code() { return me.code; }, get seat() { return 0; }, G, get lines() { return lines; }, get K() { return me.K; }, start() { if (me.K || me.seats.length < 2) return false; me.K = C.keep({ code: me.code, seats: me.seats, seed: me.seed ?? Math.floor(Math.random() * 2 ** 30) + 1 }); me.seats.forEach((s, n) => { if (n && !lines.has(s.key)) C.line(me.K, n, false, now()); }); flush(); return true; },
    alone() { if (!me.K?.dawn) return null; const S = C.alone(me.K.dawn, 0); room.close(); return S; },
    op(o) { const { K } = me; if (!K || over) return false; C.put(K, 0, K.seats[0].got + 1, JSON.parse(JSON.stringify(o)), now()); flush(); return true; }, close() { if (over) return; over = true; forget(); clearInterval(clock); for (const p of lines.values()) p.close({ k: 'bye' }); setTimeout(() => way.close(), 400); } };
  return room;
}

// ------------------------------------------------------------ everybody else
export function enter(code, { deck, land = null, name = '' }, on = {}, past = null) {
  const me = past ?? { v: VERSION, maker: false, code: cleanCode(code), key: newKey(), deck, land, name: cleanName(name), no: 0, pend: [], dawn: null, seat: null }, way = wayFor(newKey()), G = { v: null }; let line = null, over = false, lost = Date.now(), met = !!past, offered = false; const keep_ = () => { if (!over) store(me); };
  const end = (why) => { if (over) return; over = true; forget(); line?.close(); clearInterval(watch); setTimeout(() => way.close(), 400); on.over?.(SAY[why] ?? SAY.gone, why); }, drop = (no) => { me.pend = me.pend.filter(([n]) => n > no); keep_(); };
  const watch = setInterval(() => { if (!over && !line && !me.dawn && Date.now() - lost > W.seek) return end('unknown'); if (over || line || !me.dawn || offered || Date.now() - lost < W.alone) return; offered = true; on.alone?.(); }, 1000 / Math.min(pace, 10)); // he may still come back; until then one can wait, or go on alone
  async function call() {
    const until = Date.now() + W.seek; while (!over && !line) {
      try {
        const l = await way.connect(place(me.code)); if (over) return l.close(); await new Promise((ok, no) => {
          let mine = false; const late = setTimeout(() => p.close(), W.hello), p = pipe(l, (m) => {
            if (m.k === 'no') { mine = true; clearTimeout(late); end(m.why); return ok(); } if (m.k === 'go' && !mine) { if (!whole(m.seat, 7) || !whole(m.got, 1e6)) return p.close(); mine = met = true; clearTimeout(late); line = p; offered = false; me.seat = m.seat; drop(m.got); for (const [no, o] of me.pend) p.send({ k: 'op', no, o }); on.state?.('here'); return ok(); }
            if (!mine) return; if (m.k === 'lobby') { if (Array.isArray(m.decks) && m.decks.every((d) => DECKS.has(d))) { me.seat = m.me; on.lobby?.(m.decks, m.me, names_(m.names)); } return; } if (m.k === 'got') return whole(m.no, 1e6) && drop(m.no); if (m.k === 'bye') { line = null; p.close(); if (!me.dawn) return end('left'); offered = true; lost = 0; on.state?.('away'); return on.alone?.(true); }
            if (over || !['now', 'mv', 'bot', 'how'].includes(m.k) || !told_(m)) return; /* over: what still comes in on a line that closes */ if (C.hear(G, m)) p.send({ k: 'sync' }); if (m.k === 'now') { drop(m.got); m.names = names_(m.names); if (G.v.dawn) me.dawn = G.v.dawn; const D = G.v.duel, l = D?.moves[D.who.indexOf(me.seat)]; for (const [, o] of me.pend) if (o.a === 'mv' && o.duel === D?.id && o.i === l.length) l.push([o.m, o.h]); /* moves the book has not heard of yet */ } keep_(); on.now?.(G.v, m.k === 'how');
          }, () => { clearTimeout(late); if (!mine) return no(new Error('path')); if (line !== p) return; line = null; lost = Date.now(); if (over) return; on.state?.('away'); call(); }); p.send({ k: 'hi', v: VERSION, key: me.key, deck: me.deck, land: me.land, name: me.name });
        });
      } catch (e) { if (!met && Date.now() > until) return end('unknown'); if (e.why === 'broker' && !met) return end('broker'); await sleep(W.again); }
    }
  }
  const room = { maker: false, code: me.code, get seat() { return me.seat; }, G, op(o) { if (over) return false; me.pend.push([++me.no, JSON.parse(JSON.stringify(o))]); keep_(); line?.send({ k: 'op', no: me.no, o }); return true; }, get pending() { return me.pend.length; }, cut: () => line?.close(), // cut: for tests
    alone() { if (!me.dawn) return null; const S = C.alone(me.dawn, me.seat); room.close(); return S; }, close() { if (over) return; over = true; forget(); clearInterval(watch); const p = line; line = null; p?.close({ k: 'bye' }); setTimeout(() => way.close(), 400); } };
  if (!me.code) queueMicrotask(() => end('unknown')); else call(); return room;
}
export function again(on) { const o = kept(); return o ? (o.maker ? make({}, on, o) : enter(o.code, o, on, o)) : null; }
export const matchLink = (code) => `${location.origin}${location.pathname}?match=1&room${query.get('meet') ? `&meet=${query.get('meet')}` : ''}#match-${code}`;
export const matchFromHash = () => { const m = /^#match-([a-z0-9]{5})$/i.exec(globalThis.location?.hash ?? ''); return m && cleanCode(m[1]); };

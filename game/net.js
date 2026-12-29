// Two players, two devices, no server of our own: the browsers find each other by a room code and then talk directly.
// The meeting point is PeerJS and its free public broker, loaded only when someone plays online. Nothing personal is sent:
// only the deck's name, random numbers and the moves. The other side is a stranger, so everything that arrives is checked.
//   const room = host('Dragon', { onCode, onStart, onAction, onLost, onState, onVisit }, code); a code of one's own (newCode) can be shared before the room is open
//   const seen = visit('K7QXM', { onHost, onLost }); whoever has opened an invitation and still chooses a deck: both sides see that the other is there
//   const room = join('K7QXM', 'Undead', { onStart, onAction, onLost, onState }, seen);
//   room.send({ a: 'attack', z: 2, t: 0 }, hash); room.fresh(seed) for a rematch; room.close(); room.code
//   const room = rejoin({ ... });  after a reload of this tab: the same room, and in room.past the duel up to now, or null
// onVisit: how many look in at the door. onHost: the host's { deck, full }, or null while he is not there.
// onState: 'waiting' for the friend, 'absent' (still nobody there), 'connected', 'lost'.
// With ?net=local two tabs of one browser talk without the internet, for tests.
import { STYLES } from './rules.js';

export let VERSION = 37; // raise it whenever old and new pages could no longer play together
// Cards, effects and decks belong to it by themselves: two pages with different ones would soon see two different duels.
export function mark(...data) { let h = 7; for (const c of JSON.stringify(data)) h = (Math.imul(h, 31) + c.charCodeAt(0)) | 0; VERSION = `${parseInt(VERSION, 10)}-${(h >>> 0).toString(36)}`; return VERSION; }
export const ACTIONS = new Set(['summon', 'play', 'attack', 'turn', 'set', 'power', 'dock', 'wind', 'split', 'call', 'answer', 'finish', 'resign', 'again']); // those of Duel.do, giving up, and the wish for a rematch
const LETTERS = 'ACDEFGHJKMNPQRTUWXY34679', PREFIX = 'mythos-duel-'; // nothing that looks like something else
const PEERJS = ['https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js', 'sha384-x0YgkOr/3UOZP2CRDxGW9e0Q+2Qjyr3uJrm4xU32Y7ZCNAo7Cc7bjhrZMi/dwczu'];
const query = new URLSearchParams(globalThis.location?.search ?? ''), local = query.get('net') === 'local', pace = local ? Number(query.get('pace')) || 1 : 1;
// give: how long a silent friend is waited for (a phone in a pocket, a call). grace: at least this long after a reload or a sleep of our own. seek: how long a guest looks for a room whose owner is still in the messenger.
const T = Object.fromEntries(Object.entries({ beat: 3000, dead: 11000, again: 2500, give: 300000, grace: 30000, seek: 150000, hint: 5000, reach: 15000, hello: 10000 }).map(([k, v]) => [k, v / pace])); // milliseconds
const SAY = {
  unknown: 'This invitation is over.',
  code: 'A code has five letters and digits.',
  full: 'This game already has two players.',
  version: 'The other player has a different version of the game. Reload the page on both devices.',
  broker: 'The meeting point for online games cannot be reached. Check your internet connection and try again.',
  path: 'The two devices could not find each other. Is the game open on both screens?',
  gone: 'The connection to the other player was lost.',
  left: 'The other player left the game.',
  odd: 'The other device sent something this game does not understand.',
};
const fail = (why) => Object.assign(new Error(SAY[why]), { why }), sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));

// ------------------------------------------------------------ small helpers
const draw = (n, max) => { const out = [], top = 256 - (256 % max); while (out.length < n) for (const b of crypto.getRandomValues(new Uint8Array(16))) if (b < top && out.length < n) out.push(b % max); return out; }; // every value equally likely
export const newCode = () => draw(5, LETTERS.length).map((i) => LETTERS[i]).join('');
const newKey = () => [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, '0')).join('');
export const cleanCode = (s) => { const c = String(s ?? '').toUpperCase().replace(/[^A-Z0-9]/g, ''); return c.length === 5 && [...c].every((x) => LETTERS.includes(x)) ? c : null; };
// What someone typed or pasted: a whole link, a message with a code in it, or the code. O and 0 are in no code, so they were a Q. Gives { code } or { why }, a sentence.
export function readCode(text) {
  const t = String(text ?? '').toUpperCase(), link = cleanCode(/#ROOM-([A-Z0-9]{5})\b/.exec(t)?.[1]) ?? t.split(/[^A-Z0-9]+/).filter(cleanCode).at(-1); if (link) return { code: link };
  const c = t.replace(/[^A-Z0-9]/g, '').replace(/[O0]/g, 'Q'), odd = [...c].find((x) => !LETTERS.includes(x));
  return c.length !== 5 ? { why: SAY.code } : odd ? { why: `No code has “${odd}” in it.` } : { code: c };
}
export const inviteLink = (code) => `${location.origin}${location.pathname}${local ? '?net=local' : ''}#room-${code}`;
export const roomFromHash = () => { const m = /^#room-([a-z0-9]{5})$/i.exec(location.hash); return m && cleanCode(m[1]); };
// SHA-256 of a plain text, written out because crypto.subtle answers later and only on https.
export function sha256(text) {
  const b = [...new TextEncoder().encode(text)], bits = b.length * 8, rot = (x, n) => (x >>> n) | (x << (32 - n)), part = (x) => ((x % 1) * 2 ** 32) | 0, primes = [];
  for (let n = 2; primes.length < 64; n++) if (primes.every((p) => n % p)) primes.push(n);
  const K = primes.map((p) => part(p ** (1 / 3))), H = primes.slice(0, 8).map((p) => part(p ** 0.5));
  b.push(128); while (b.length % 64 !== 56) b.push(0); b.push(0, 0, 0, 0); for (const s of [24, 16, 8, 0]) b.push((bits >>> s) & 255);
  for (let o = 0; o < b.length; o += 64) {
    const w = Array.from({ length: 16 }, (_, i) => (b[o + i * 4] << 24) | (b[o + i * 4 + 1] << 16) | (b[o + i * 4 + 2] << 8) | b[o + i * 4 + 3]), v = [...H];
    for (let i = 0; i < 64; i++) {
      if (i > 15) { const x = w[i - 15], y = w[i - 2]; w[i] = (w[i - 16] + (rot(x, 7) ^ rot(x, 18) ^ (x >>> 3)) + w[i - 7] + (rot(y, 17) ^ rot(y, 19) ^ (y >>> 10))) | 0; }
      const [A, B, C, , E, F, G, h] = v, one = (h + (rot(E, 6) ^ rot(E, 11) ^ rot(E, 25)) + ((E & F) ^ (~E & G)) + K[i] + w[i]) | 0, two = ((rot(A, 2) ^ rot(A, 13) ^ rot(A, 22)) + ((A & B) ^ (A & C) ^ (B & C))) | 0;
      v.pop(); v.unshift((one + two) | 0); v[4] = (v[4] + one) | 0;
    }
    v.forEach((x, i) => { H[i] = (H[i] + x) | 0; });
  }
  return H.map((x) => (x >>> 0).toString(16).padStart(8, '0')).join('');
}
// The seed comes from both. The guest sends the seal of its number with the greeting, the host answers with its own number, then the guest shows what was sealed:
// neither can choose a number that fits the other's.
const sealed = (dice) => sha256(`mythos ${dice}`);
export const seedOf = (host, guest) => parseInt(sha256(host + guest).slice(0, 8), 16) >>> 1;

const whole = (v, max) => Number.isInteger(v) && v >= 0 && v <= max;
const isDeck = (v) => typeof v === 'string' && Object.hasOwn(STYLES, v);
const isKey = (v) => typeof v === 'string' && /^[0-9a-f]{32}$/.test(v), isSeal = (v) => typeof v === 'string' && /^[0-9a-f]{64}$/.test(v);
const isHash = (v) => Number.isSafeInteger(v) || (typeof v === 'string' && /^[\w-]{0,40}$/.test(v));
// A move with only the fields a move may have, or null.
export function cleanAction(x) {
  if (!x || typeof x !== 'object' || !ACTIONS.has(x.a)) return null;
  const o = { a: x.a };
  if (x.id !== undefined) { if (!whole(x.id, 9999)) return null; o.id = x.id; }
  for (const k of ['z', 't']) if (x[k] !== undefined) { if (x[k] !== null && !whole(x[k], 4)) return null; o[k] = x[k]; }
  if (x.as !== undefined) { if (!whole(x.as, 9999)) return null; o.as = x.as; }
  if (x.at !== undefined) { if (!whole(x.at, 9)) return null; o.at = x.at; }
  if (x.ids !== undefined) { if (!Array.isArray(x.ids) || x.ids.length > 40 || !x.ids.every((i) => whole(i, 9999)) || new Set(x.ids).size !== x.ids.length) return null; o.ids = [...x.ids]; }
  if (x.hidden !== undefined) { if (typeof x.hidden !== 'boolean') return null; o.hidden = x.hidden; }
  if (x.to !== undefined) { if (!whole(x.to, 4)) return null; o.to = x.to; }
  if (x.tributes !== undefined) {
    if (!Array.isArray(x.tributes) || x.tributes.length > 5 || !x.tributes.every((z) => whole(z, 4)) || new Set(x.tributes).size !== x.tributes.length) return null;
    o.tributes = [...x.tributes];
  }
  return o;
}
const read = (text) => { if (typeof text !== 'string' || text.length > 1000) return null; try { const m = JSON.parse(text); return m && typeof m === 'object' && typeof m.k === 'string' ? m : null; } catch { return null; } };

// ------------------------------------------------------------ what a page needs to come back after a reload
// It belongs to this tab and ends with it: hence sessionStorage. Everything in it was written by this page.
const SLOT = 'mythos-room';
const store = (me) => { try { sessionStorage.setItem(SLOT, JSON.stringify(me)); } catch { /* then a reload ends the duel, as it always did */ } };
const forget = (me) => { try { if (JSON.parse(sessionStorage.getItem(SLOT))?.key === me.key) sessionStorage.removeItem(SLOT); } catch { /* nothing was kept */ } };
export function kept() {
  try {
    const o = JSON.parse(sessionStorage.getItem(SLOT)), code = o.code === null || cleanCode(o.code) === o.code;
    return whole(o.side, 1) && isDeck(o.deck) && code && (o.code || !o.side) && isKey(o.key) && isKey(o.dice) && whole(o.sent, 1e6) && whole(o.got, 1e6) && Array.isArray(o.out) && o.moves.length === 2 && (o.seed === null || (whole(o.seed, 0xffffffff) && o.decks.every(isDeck))) ? o : null;
  } catch { return null; }
}
// Plays a new duel up to where it was. lists: the moves of either side as [move, hash], each in its order; whose turn it is follows from the duel.
// each(events) is told what happened. False: something does not fit.
export function replay(d, lists, each = () => {}) {
  const l = lists.map((x) => x.filter(([m]) => m.a !== 'again')), at = [0, 0];
  while (d.winner === null) {
    const p = d.ask ? d.ask.p : d.player, next = l[p][at[p]++]; if (!next) { at[p]--; break; }
    try { each(d.do({ ...next[0], p })); } catch { return false; }
    if (d.check() !== next[1]) return false;
  }
  return l.every((x, p) => x.length === at[p]);
}

// ------------------------------------------------------------ the conversation, the same over both transports
// A link is { send(text), close(), onmessage, onclose }. The guest calls and says "hi"; the host answers "go" or "no".
// Moves are numbered and kept until the other side has confirmed them, so that a broken line loses and doubles nothing.
// me is all there is to know about this side, and what is stored; whoever has the key is the same player as before.
function talk(side, deck, on, way, key, past) {
  const me = { v: VERSION, side, deck, key, dice: newKey(), guest: null, other: null, decks: null, seed: null, sent: 0, got: 0, out: [], moves: [[], []], heard: 0, ...past }, room = { code: me.code, past: null, send, fresh, close };
  let link = null, over = '', heard = me.heard || Date.now(), limit = 0, ticked = Date.now(), miss = 'unknown', parting = 0, state = ''; // over: why it ended; limit: when the search for the other one ends; parting: until when he is still told that it is over
  const started = () => me.seed !== null, done = () => over && Date.now() >= parting, keep = () => { if (over) return; me.heard = heard; store(me); };
  const say = (s) => { if (!over && s !== state) { state = s; on.onState?.(s); } };
  const post = (l, m) => { try { l?.send(JSON.stringify(m)); } catch { /* a dead line: the heartbeat notices */ } };
  const beat = setInterval(() => {
    const now = Date.now(); if (limit && now - ticked > T.dead) limit = Math.max(limit, now + T.grace); ticked = now; // this page itself was asleep: the other one gets a moment to be found
    if (!link) { if (limit && now > limit) end(started() ? 'gone' : miss); return; }
    if (now - heard > T.dead) { const l = link; dropped(l); l.close(); return; }
    post(link, { k: 'hb', n: me.got });
    if (me.out.length && now - me.out[0].at > 2 * T.beat) resend();
  }, T.beat);
  const hide = () => { if (link) keep(); }; // a page in the background may not come back: note when the other one was last heard
  globalThis.addEventListener?.('pagehide', hide); globalThis.document?.addEventListener('visibilitychange', hide);
  if (side || started()) limit = Math.max(started() ? heard + T.give : 0, Date.now() + (started() ? T.grace : T.seek));
  if (started()) room.past = { me: side, decks: me.decks, seed: me.seed, moves: me.moves.map((l) => [...l]) };

  function stop(why) { forget(me); over = why; clearInterval(beat); globalThis.removeEventListener?.('pagehide', hide); globalThis.document?.removeEventListener('visibilitychange', hide); }
  function end(why) { // for a reason of the other side's, or of the line's
    if (over) return;
    say('lost'); const l = link; link = null; stop(why); if (l && why !== 'left') post(l, { k: 'bye' });
    shut(l); on.onLost?.(SAY[why] ?? SAY.gone, why);
  }
  function close() { // left by this side's own wish
    if (over) return;
    const l = link; post(l, { k: 'bye' }); link = null; stop('left'); shut(l);
  }
  // Whoever is away just now hears that it is over when he comes back: the host goes on answering calls, a guest who left goes on calling.
  function shut(l) {
    if (l) setTimeout(() => { l.close(); way.close(); }, 200);
    else if (!started() || (side && over !== 'left')) way.close();
    else { parting = Date.now() + T.give; if (side) call(); else setTimeout(() => way.close(), T.give); }
  }
  function send(action, hash = 0) {
    const a = cleanAction(action);
    if (!a || !isHash(hash)) throw new Error('Not a move that can be sent');
    if (over || !started()) throw new Error('No open game');
    const n = ++me.sent; me.out.push({ n, at: Date.now(), m: { k: 'do', n, a, h: hash } }); me.moves[side].push([a, hash]); keep(); post(link, me.out.at(-1).m);
  }
  function fresh(seed) { me.seed = seed; me.moves = [[], []]; keep(); } // a rematch: what came before is no longer needed to come back
  const resend = () => { for (const x of me.out) { x.at = Date.now(); post(link, x.m); } };
  const heardUpTo = (n) => { if (whole(n, me.sent)) me.out = me.out.filter((x) => x.n > n); };

  function take(l) { // this line is now the one
    const old = link; link = l; heard = Date.now(); limit = 0;
    l.onmessage = (text) => { if (l === link) hear(text); };
    l.onclose = () => dropped(l);
    if (old && old !== l) old.close();
  }
  function dropped(l) {
    if (l !== link || over) return;
    link = null; keep(); say('waiting');
    if (started()) { limit = Math.max(heard + T.give, Date.now() + T.grace); if (side) call(); }
  }
  function hear(text) {
    const m = read(text);
    if (!m || over) return;
    heard = Date.now();
    if (m.k === 'hb' || m.k === 'ok') heardUpTo(m.n);
    else if (m.k === 'bye') end('left');
    else if (m.k === 'dice') { if (side || started()) return; if (!isKey(m.n) || sealed(m.n) !== me.guest.seal) return end('odd'); start([deck, me.guest.deck], seedOf(me.dice, m.n)); }
    else if (m.k === 'do' && started()) {
      const a = cleanAction(m.a);
      if (!a || !whole(m.n, 1e6) || !isHash(m.h)) return;
      if (m.n !== me.got + 1) return post(link, { k: 'ok', n: me.got }); // seen already, or one is missing and will come again
      me.got++; me.moves[1 - side].push([a, m.h]); keep(); post(link, { k: 'ok', n: me.got }); on.onAction?.(a, m.h); // kept before it is confirmed: the other side forgets it then
    }
  }
  const start = (decks, seed) => { me.decks = decks; me.seed = seed; keep(); say('connected'); on.onStart?.({ me: side, decks, seed }); };

  // ---- host: opens the room and answers whoever calls
  let waiting = 0;
  const guests = new Set(), door = (l, on_) => { if (on_ ? guests.has(l) : !guests.delete(l)) return; if (on_) guests.add(l); if (!started()) on.onVisit?.(guests.size); }; // they look in, but have not sat down yet
  function answer(l) {
    if (waiting > 7) return l.close();
    waiting++;
    let late = setTimeout(() => turn(), T.hello), out = false; const turn = (why) => { clearTimeout(late); if (!out) waiting--; out = true; door(l, false); l.onmessage = l.onclose = null; if (why) { post(l, { k: 'no', why }); setTimeout(() => l.close(), 400); } else if (l !== link) l.close(); };
    l.onclose = () => turn();
    l.onmessage = (text) => {
      const m = read(text), g = me.guest;
      if (m?.k === 'peek') { // seen again every few seconds, as long as he is there
        clearTimeout(late); late = setTimeout(() => turn(), T.dead); if (m.v !== me.v) return turn('version'); if (over || (guests.size > 7 && !guests.has(l))) return turn(over || 'full'); if (!out) { out = true; waiting--; }
        door(l, true); return post(l, { k: 'here', deck, full: !!g });
      }
      if (m?.k !== 'hi') return;
      if (m.v !== me.v) return turn('version');
      if (!isKey(m.key) || !isSeal(m.seal) || !isDeck(m.deck) || !whole(m.got, 1e6)) return;
      if (g ? g.key !== m.key : over) return turn('full');
      if (over) return turn(over);
      clearTimeout(late); if (!out) waiting--; out = true; guests.delete(l);
      me.guest ??= { key: m.key, deck: m.deck, seal: m.seal }; // the seat is taken from here on: with a second try the guest could look for a better seed
      take(l); heardUpTo(m.got); keep(); post(l, { k: 'go', v: me.v, decks: [deck, me.guest.deck], dice: me.dice, got: me.got });
      if (started()) { say('connected'); resend(); }
    };
  }
  async function open() {
    const until = Date.now() + T.seek;
    for (let i = 1; !done(); i++) {
      const code = me.code ?? newCode();
      try { await way.listen(code, answer); } catch (e) {
        if (done()) return; if (!me.code && e.why === 'taken' && i < 5) continue; if (!me.code || (!started() && Date.now() > until)) return end('broker');
        await sleep(T.again); continue; // the same room again after a reload: the broker may still hold the old page's place
      }
      if (!over) { room.code = me.code = code; keep(); on.onCode?.(code); }
      return;
    }
  }

  // ---- guest: calls the room, and calls again when the line breaks, or as long as the host's page is not there
  let calling = false;
  async function call() {
    if (calling) return; calling = true;
    const hint = started() ? 0 : setTimeout(() => { if (!link && !started()) say('absent'); }, T.hint);
    for (let i = 1; !link && !done(); i++) {
      try { await greet(await way.connect(me.code)); }
      catch (e) {
        if (!over) { miss = e.why ?? 'broker'; if (['full', 'version', 'odd', 'left', 'gone'].includes(miss) || (miss === 'broker' && !started() && i > 1)) { end(miss); break; } if (!started() && miss !== 'broker') say('absent'); }
        else if (['full', 'version', 'left', 'gone'].includes(e.why)) break;
        await sleep(T.again);
      }
    }
    calling = false; clearTimeout(hint); if (over) way.close();
  }
  const greet = (l) => new Promise((ok, no) => {
    const stop = (why) => { clearTimeout(late); l.onmessage = l.onclose = null; l.close(); no(fail(why)); }, late = setTimeout(() => stop('path'), T.hello);
    l.onclose = () => stop('path');
    l.onmessage = (text) => {
      const m = read(text);
      if (m?.k === 'no') return stop(['version', 'left', 'gone', 'odd'].includes(m.why) ? m.why : 'full');
      if (m?.k !== 'go') return;
      if (m.v !== me.v) return stop('version');
      if (!Array.isArray(m.decks) || m.decks.length !== 2 || !m.decks.every(isDeck) || m.decks[1] !== deck || !isKey(m.dice) || !whole(m.got, 1e6) || (me.other && m.dice !== me.other)) return stop('odd');
      clearTimeout(late);
      if (over) { post(l, { k: 'bye' }); setTimeout(() => l.close(), 200); parting = 0; return ok(); } // left meanwhile
      take(l); me.other = m.dice; heardUpTo(m.got); post(l, { k: 'dice', n: me.dice });
      if (started()) { say('connected'); resend(); } else start([...m.decks], seedOf(m.dice, me.dice));
      ok();
    };
    post(l, { k: 'hi', v: me.v, deck, key: me.key, seal: sealed(me.dice), got: me.got });
  });
  return { room, me, open, call, end, say };
}

function begin(side, deck, on, code, past = null, way = null) {
  if (!isDeck(deck)) throw new Error(`No such deck: ${deck}`);
  const key = past?.key ?? newKey(), s = talk(side, deck, on, way ?? (local ? channel() : peers(side ? newKey() : key)), key, past ?? { code: cleanCode(code) }); // the host's key also opens his place at the broker again
  queueMicrotask(() => { s.say('waiting'); if (!side) s.open(); else if (s.me.code) s.call(); else s.end('code'); }); // the caller has the handle before anything happens
  return s.room;
}
export const host = (deck, on = {}, code) => begin(0, deck, on, code);
export const join = (code, deck, on = {}, seen = null) => begin(1, deck, on, code, null, seen?.code === cleanCode(code) ? seen.hand() : (seen?.close(), null));
// Looks in at a room without sitting down: who invites, and whether he is still there. It goes on looking until it is closed, or for as long as an invitation is good.
export function visit(text, on = {}) {
  const code = cleanCode(text), way = local ? channel() : peers(newKey()), until = Date.now() + T.seek; let link = null, off = !code, heard = 0, there; // there: what was said last
  const say = (x) => { const k = JSON.stringify(x); if (off || k === there) return; there = k; on.onHost?.(x); }, end = (why) => { if (off) return; off = true; clearInterval(beat); link?.close(); setTimeout(() => way.close(), 200); on.onLost?.(SAY[why] ?? SAY.gone, why); };
  const peek = () => { try { link?.send(JSON.stringify({ k: 'peek', v: VERSION })); } catch { /* the line is dead: the next look finds out */ } };
  const beat = setInterval(() => { if (!link) return; if (Date.now() - heard > T.dead) { const l = link; link = null; l.close(); say(null); return look(); } peek(); }, T.beat);
  async function look() {
    for (let i = 0; !off && !link; i++) {
      try {
        const l = await way.connect(code); if (off) return l.close(); link = l; heard = Date.now();
        l.onmessage = (t) => { const m = read(t); if (!m || l !== link) return; heard = Date.now(); if (m.k === 'no') return end(['version', 'left', 'gone'].includes(m.why) ? m.why : 'full'); if (m.k === 'here' && isDeck(m.deck)) say({ deck: m.deck, full: m.full === true }); };
        l.onclose = () => { if (l !== link) return; link = null; say(null); look(); }; peek(); return;
      } catch { if (!off && i) say(null); if (Date.now() > until) return end('unknown'); await sleep(T.again); }
    }
  }
  if (off) queueMicrotask(() => on.onLost?.(SAY.code, 'code')); else look();
  const stop = () => { off = true; clearInterval(beat); if (link) { link.onclose = link.onmessage = null; } };
  return { code, close() { if (off) return; const l = link; stop(); l?.close(); setTimeout(() => way.close(), 200); }, hand() { const l = link; stop(); setTimeout(() => l?.close(), 3000); return way; } }; // hand: whoever sits down keeps the place at the broker, and the line is made anew
}
export function rejoin(on = {}) {
  const past = kept(); if (!past) return null;
  const room = begin(past.side, past.deck, on, past.code, past); if (past.v === VERSION) return room;
  room.close(); queueMicrotask(() => on.onLost?.(SAY.version, 'version')); return null; // the game changed meanwhile: the friend hears that it is over
}

// ------------------------------------------------------------ over the internet: PeerJS
let lib = null;
const library = () => (lib ??= new Promise((ok, no) => {
  if (globalThis.Peer) return ok(globalThis.Peer);
  const s = document.createElement('script');
  [s.src, s.integrity] = PEERJS; s.crossOrigin = 'anonymous';
  s.onload = () => ok(globalThis.Peer); s.onerror = () => { lib = null; s.remove(); no(fail('broker')); };
  document.head.append(s);
}));
function wrap(c) {
  const l = { onmessage: null, onclose: null, send: (t) => { if (c.open) c.send(t); }, close: () => c.close() };
  c.on('data', (t) => l.onmessage?.(t)); c.on('close', () => l.onclose?.()); c.on('error', () => c.close());
  return l;
}
// A meeting point of our own, only for a page that itself comes from this device: ?meet=127.0.0.1:9000. For tests.
const MEET = (() => { const m = /^(127\.0\.0\.1|localhost):(\d{2,5})$/.exec(query.get('meet') ?? ''); return m && ['127.0.0.1', 'localhost'].includes(globalThis.location?.hostname) ? { host: m[1], port: +m[2], path: '/', secure: false, config: { iceServers: [] } } : {}; })();
export const wayFor = (token) => (local ? channel() : peers(token)); // the two ways to each other, for a room of more than two (room.js)
function peers(token) {
  let peer = null, shut = false, asking = null;
  // Our own place at the broker. It is needed only to meet: a game goes on without it, but we return to it in case the line breaks.
  async function place(id) {
    if (peer && !peer.destroyed && peer.open) return peer;
    const Peer = await library();
    if (shut) throw fail('gone');
    peer?.destroy();
    const p = peer = new Peer(id, { debug: 0, token, ...MEET });
    await new Promise((ok, no) => {
      const late = setTimeout(() => { p.destroy(); no(fail('broker')); }, T.reach);
      p.on('open', () => { clearTimeout(late); ok(); });
      p.on('error', (e) => {
        if (e.type === 'peer-unavailable') return asking?.(fail('unknown'));
        clearTimeout(late); no(Object.assign(fail('broker'), e.type === 'unavailable-id' ? { why: 'taken' } : {}));
      });
      p.on('disconnected', () => { if (!shut) setTimeout(() => { if (!shut && !p.destroyed && p.disconnected) p.reconnect(); }, T.again); });
    });
    return p;
  }
  return {
    async listen(code, onLink) {
      const p = await place(PREFIX + code);
      p.on('connection', (c) => { if (c.type !== 'data' || c.serialization !== 'raw') return c.close(); const l = wrap(c); if (c.open) onLink(l); else c.on('open', () => onLink(l)); });
    },
    async connect(code) {
      const p = await place(`${PREFIX}guest-${newKey()}`), c = p.connect(PREFIX + code, { reliable: true, serialization: 'raw' });
      const l = wrap(c);
      return new Promise((ok, no) => {
        const stop = (e) => { clearTimeout(late); asking = null; c.close(); no(e); }, late = setTimeout(() => stop(fail('path')), T.reach);
        asking = stop; c.on('error', () => stop(fail('path')));
        c.on('open', () => { clearTimeout(late); asking = null; ok(l); });
      });
    },
    close() { shut = true; setTimeout(() => peer?.destroy(), 500); }, // time for the last word
  };
}

// ------------------------------------------------------------ two tabs of one browser, for tests
function channel() {
  const me = newKey(), links = new Map();
  let ch = null, onLink = null, off = 0, asking = null;
  const post = (to, type, data) => ch?.postMessage({ from: me, to, type, data });
  const line = (id) => { const l = { onmessage: null, onclose: null, send: (t) => { if (links.get(id) === l) post(id, 'data', t); }, close: () => { if (links.get(id) === l) { links.delete(id); post(id, 'close'); } } }; links.set(id, l); return l; };
  const tune = (code) => {
    ch ??= Object.assign(new BroadcastChannel(PREFIX + code), { onmessage: ({ data: m }) => {
      if (Date.now() < off || (m.to !== me && !(m.to === 'host' && onLink))) return;
      const l = links.get(m.from);
      if (m.type === 'open') { const n = line(m.from); post(m.from, 'open-ok'); onLink(n); }
      if (m.type === 'open-ok') asking?.(m.from);
      if (m.type === 'data') l?.onmessage?.(m.data);
      if (m.type === 'close' && l) { links.delete(m.from); l.onclose?.(); }
    } });
  };
  // For the tests: silence breaks the line for a while without telling anyone, raw sends any text as if it were ours.
  globalThis.netTest = { silence(ms) { off = Date.now() + ms; for (const [id, l] of [...links]) { links.delete(id); l.onclose?.(); } }, deaf(ms) { off = Date.now() + ms; }, raw(text) { for (const id of links.keys()) post(id, 'data', text); } };
  return {
    async listen(code, f) { tune(code); onLink = f; },
    async connect(code) {
      tune(code);
      if (Date.now() < off) throw fail('path');
      return new Promise((ok, no) => { const late = setTimeout(() => { asking = null; no(fail('unknown')); }, 1500 / pace); asking = (id) => { clearTimeout(late); asking = null; ok(line(id)); }; post('host', 'open'); });
    },
    close() { const c = ch; ch = null; setTimeout(() => c?.close(), 300); },
  };
}

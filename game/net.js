// Two players, two devices, no server of our own: the browsers find each other by a room code and then talk directly.
// The meeting point is PeerJS and its free public broker, loaded only when someone plays online. Nothing personal is sent:
// only the deck's name, a random seed and the moves. The other side is a stranger, so everything that arrives is checked.
//   const room = host('Dragon', { onCode, onStart, onAction, onLost, onState });
//   const room = join('K7QXM', 'Undead', { onStart, onAction, onLost, onState });
//   room.send({ a: 'attack', z: 2, t: 0 }, hash); room.close(); room.code
// With ?net=local two tabs of one browser talk without the internet, for tests.
import { STYLES } from './rules.js';

export let VERSION = 12; // raise it whenever old and new pages could no longer play together
// Cards, effects and decks belong to it by themselves: two pages with different ones would soon see two different duels.
export function mark(...data) { let h = 7; for (const c of JSON.stringify(data)) h = (Math.imul(h, 31) + c.charCodeAt(0)) | 0; VERSION = `${parseInt(VERSION, 10)}-${(h >>> 0).toString(36)}`; return VERSION; }
export const ACTIONS = new Set(['summon', 'play', 'attack', 'turn', 'set', 'fuse', 'power', 'answer', 'finish', 'resign', 'again']); // those of Duel.do, giving up, and the wish for a rematch
const LETTERS = 'ACDEFGHJKMNPQRTUWXY34679', PREFIX = 'mythos-duel-'; // nothing that looks like something else
const PEERJS = ['https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js', 'sha384-x0YgkOr/3UOZP2CRDxGW9e0Q+2Qjyr3uJrm4xU32Y7ZCNAo7Cc7bjhrZMi/dwczu'];
const query = new URLSearchParams(globalThis.location?.search ?? ''), local = query.get('net') === 'local', pace = local ? Number(query.get('pace')) || 1 : 1;
const T = Object.fromEntries(Object.entries({ beat: 3000, dead: 11000, again: 2500, give: 60000, reach: 15000, hello: 10000 }).map(([k, v]) => [k, v / pace])); // milliseconds
const SAY = {
  unknown: 'No open game has this code. Check the code, or ask for a new one.',
  code: 'A room code has five letters and digits.',
  full: 'This game already has two players.',
  version: 'The other player has a different version of the game. Reload the page on both devices.',
  broker: 'The meeting point for online games cannot be reached. Check your internet connection and try again.',
  path: 'The two devices could not reach each other. Try another network, for example without a VPN.',
  gone: 'The connection to the other player was lost.',
  left: 'The other player left the game.',
  odd: 'The other device sent something this game does not understand.',
};
const fail = (why) => Object.assign(new Error(SAY[why]), { why });

// ------------------------------------------------------------ small helpers
const draw = (n, max) => { const out = [], top = 256 - (256 % max); while (out.length < n) for (const b of crypto.getRandomValues(new Uint8Array(16))) if (b < top && out.length < n) out.push(b % max); return out; }; // every value equally likely
const newCode = () => draw(5, LETTERS.length).map((i) => LETTERS[i]).join('');
const newKey = () => [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, '0')).join('');
export const cleanCode = (s) => { const c = String(s ?? '').toUpperCase().replace(/[^A-Z0-9]/g, ''); return c.length === 5 && [...c].every((x) => LETTERS.includes(x)) ? c : null; };
export const inviteLink = (code) => `${location.origin}${location.pathname}${local ? '?net=local' : ''}#room-${code}`;
export const roomFromHash = () => { const m = /^#room-([a-z0-9]{5})$/i.exec(location.hash); return m && cleanCode(m[1]); };

const whole = (v, max) => Number.isInteger(v) && v >= 0 && v <= max;
const isDeck = (v) => typeof v === 'string' && Object.hasOwn(STYLES, v);
const isHash = (v) => Number.isSafeInteger(v) || (typeof v === 'string' && /^[\w-]{0,40}$/.test(v));
// A move with only the fields a move may have, or null.
export function cleanAction(x) {
  if (!x || typeof x !== 'object' || !ACTIONS.has(x.a)) return null;
  const o = { a: x.a };
  if (x.id !== undefined) { if (!whole(x.id, 9999)) return null; o.id = x.id; }
  for (const k of ['z', 't']) if (x[k] !== undefined) { if (x[k] !== null && !whole(x[k], 4)) return null; o[k] = x[k]; }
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

// ------------------------------------------------------------ the conversation, the same over both transports
// A link is { send(text), close(), onmessage, onclose }. The guest calls and says "hi"; the host answers "go" or "no".
// Moves are numbered and kept until the other side has confirmed them, so that a broken line loses and doubles nothing.
function talk(side, deck, on, way) {
  const key = side ? newKey() : null, room = { code: null, send, close };
  let link = null, guest = null, seed = null, started = false, over = false, sent = 0, got = 0, out = [], heard = 0, giving = 0, state = '';
  const say = (s) => { if (!over && s !== state) { state = s; on.onState?.(s); } };
  const post = (l, m) => { try { l?.send(JSON.stringify(m)); } catch { /* a dead line: the heartbeat notices */ } };
  const beat = setInterval(() => {
    if (!link) return;
    const now = Date.now();
    if (now - heard > T.dead) { const l = link; dropped(l); l.close(); return; }
    post(link, { k: 'hb', n: got });
    if (out.length && now - out[0].at > 2 * T.beat) resend();
  }, T.beat);
  const bye = (e) => { if (!e.persisted) close(); };
  globalThis.addEventListener?.('pagehide', bye);

  function end(reason) {
    if (over) return;
    if (reason) say('lost');
    over = true; clearInterval(beat); clearTimeout(giving); globalThis.removeEventListener?.('pagehide', bye);
    link?.close(); link = null; way.close();
    if (reason) on.onLost?.(SAY[reason] ?? SAY.gone, reason);
  }
  function close() { if (over) return; post(link, { k: 'bye' }); const l = link; link = null; end(); if (l) setTimeout(() => l.close(), 200); }
  function send(action, hash = 0) {
    const a = cleanAction(action);
    if (!a || !isHash(hash)) throw new Error('Not a move that can be sent');
    if (over || !started) throw new Error('No open game');
    out.push({ n: ++sent, at: Date.now(), m: { k: 'do', n: sent, a, h: hash } }); post(link, out.at(-1).m);
  }
  const resend = () => { for (const x of out) { x.at = Date.now(); post(link, x.m); } };
  const heardUpTo = (n) => { if (whole(n, sent)) out = out.filter((x) => x.n > n); };

  function take(l) { // this line is now the one
    const old = link; link = l; heard = Date.now(); clearTimeout(giving); giving = 0;
    l.onmessage = (text) => { if (l === link) hear(text); };
    l.onclose = () => dropped(l);
    if (old && old !== l) old.close();
  }
  function dropped(l) {
    if (l !== link || over) return;
    link = null; say('waiting');
    if (started) { giving = setTimeout(() => end('gone'), T.give); if (side) call(); }
  }
  function hear(text) {
    const m = read(text);
    if (!m || over) return;
    heard = Date.now();
    if (m.k === 'hb' || m.k === 'ok') heardUpTo(m.n);
    else if (m.k === 'bye') end('left');
    else if (m.k === 'do') {
      const a = cleanAction(m.a);
      if (!a || !whole(m.n, 1e6) || !isHash(m.h)) return;
      if (m.n === got + 1) { got++; post(link, { k: 'ok', n: got }); on.onAction?.(a, m.h); } else post(link, { k: 'ok', n: got }); // seen already, or one is missing and will come again
    }
  }
  const start = (decks) => { started = true; say('connected'); on.onStart?.({ me: side, decks, seed, first: seed % 2 }); };

  // ---- host: opens the room and answers whoever calls
  let waiting = 0;
  function answer(l) {
    if (over || waiting > 7) return l.close();
    waiting++;
    const late = setTimeout(() => done(), T.hello), done = (why) => { clearTimeout(late); waiting--; l.onmessage = l.onclose = null; if (why) { post(l, { k: 'no', why }); setTimeout(() => l.close(), 400); } else if (l !== link) l.close(); };
    l.onclose = () => done();
    l.onmessage = (text) => {
      const m = read(text);
      if (m?.k !== 'hi') return;
      if (m.v !== VERSION) return done('version');
      if (typeof m.key !== 'string' || !/^[0-9a-f]{32}$/.test(m.key) || !isDeck(m.deck) || !whole(m.got, 1e6)) return;
      if (guest && guest.key !== m.key) return done('full');
      clearTimeout(late); waiting--;
      guest ??= { key: m.key, deck: m.deck };
      take(l); heardUpTo(m.got); post(l, { k: 'go', v: VERSION, decks: [deck, guest.deck], seed, got });
      if (started) { say('connected'); resend(); } else start([deck, guest.deck]);
    };
  }
  async function open() {
    seed = crypto.getRandomValues(new Uint32Array(1))[0] >>> 1; say('waiting');
    for (let i = 0; i < 5 && !over; i++) {
      const code = newCode();
      try { await way.listen(code, answer); } catch (e) { if (e.why === 'taken') continue; return end(e.why ?? 'broker'); }
      if (over) return;
      room.code = code; on.onCode?.(code); return;
    }
    end('broker');
  }

  // ---- guest: calls the room, and calls again when the line breaks
  let calling = false;
  async function call() {
    if (calling) return; calling = true;
    for (let i = 1; !over && !link; i++) {
      try { await greet(await way.connect(room.code)); }
      catch (e) {
        if (over) break;
        if (['full', 'version', 'odd'].includes(e.why) || (!started && (e.why !== 'path' || i > 1))) { end(e.why ?? 'broker'); break; }
        await new Promise((ok) => setTimeout(ok, T.again));
      }
    }
    calling = false;
  }
  const greet = (l) => new Promise((ok, no) => {
    const stop = (why) => { clearTimeout(late); l.onmessage = l.onclose = null; l.close(); no(fail(why)); }, late = setTimeout(() => stop('path'), T.hello);
    l.onclose = () => stop('path');
    l.onmessage = (text) => {
      const m = read(text);
      if (m?.k === 'no') return stop(m.why === 'version' ? 'version' : 'full');
      if (m?.k !== 'go') return;
      if (m.v !== VERSION) return stop('version');
      if (!Array.isArray(m.decks) || m.decks.length !== 2 || !m.decks.every(isDeck) || m.decks[1] !== deck || !whole(m.seed, 0x7fffffff) || !whole(m.got, 1e6) || (started && m.seed !== seed)) return stop('odd');
      clearTimeout(late);
      if (over) { l.close(); return ok(); }
      take(l); seed = m.seed; heardUpTo(m.got);
      if (started) { say('connected'); resend(); } else start([...m.decks]);
      ok();
    };
    post(l, { k: 'hi', v: VERSION, deck, key, got });
  });
  return { room, open, call, end, say };
}

function begin(side, deck, on, code) {
  if (!isDeck(deck)) throw new Error(`No such deck: ${deck}`);
  const s = talk(side, deck, on, local ? channel() : peers());
  if (side) { s.room.code = cleanCode(code); s.say('waiting'); }
  queueMicrotask(() => (side ? (s.room.code ? s.call() : s.end('code')) : s.open())); // the caller has the handle before anything happens
  return s.room;
}
export const host = (deck, on = {}) => begin(0, deck, on);
export const join = (code, deck, on = {}) => begin(1, deck, on, code);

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
function peers() {
  const token = newKey();
  let peer = null, shut = false, asking = null;
  // Our own place at the broker. It is needed only to meet: a game goes on without it, but we return to it in case the line breaks.
  async function place(id) {
    if (peer && !peer.destroyed && peer.open) return peer;
    const Peer = await library();
    if (shut) throw fail('gone');
    peer?.destroy();
    const p = peer = new Peer(id, { debug: 0, token });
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

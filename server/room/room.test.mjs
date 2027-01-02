// node --test server/room/room.test.mjs       The hall by itself with a clock of its own, then through real sockets on this machine, then the worker with the few things of Cloudflare it uses.
import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import { Hall, LETTERS, LIMITS, isCode } from './hall.js';
import { frame, reader, serve } from './local.mjs';

const K = (c) => c.repeat(32);
function table(limits) {
  let time = 1e6; const hall = new Hall({ now: () => time, limits });
  const call = (address = '10.0.0.1') => { const me = { got: [], open: true }; const l = hall.enter({ send: (t) => me.got.push(t), close: () => { me.open = false; } }, address); return Object.assign(me, { raw: l.hear, say: (x) => l.hear(JSON.stringify(x)), cut: l.gone, last: () => { const t = me.got.at(-1); return t?.[0] === '{' ? JSON.parse(t) : t; } }); };
  const host = (key = K('a'), code) => { const h = call(); h.say({ k: 'host', key, code }); return h; }, join = (code, key = K('b'), address) => { const g = call(address); g.say({ k: 'join', key, code }); return g; };
  return { hall, call, host, join, wait: (ms) => { for (let t = 0; t < ms; t += 1000) { time += Math.min(1000, ms - t); hall.sweep(); } }, pass: (ms) => { time += ms; } };
}
const met = (t) => { const h = t.host(), code = h.last().code, g = t.join(code); return [h, g, code]; };

test('a room has a code of five clear letters, two seats and no third', () => {
  const t = table(), [h, g, code] = met(t); assert.ok(isCode(code)); assert.deepEqual(h.got.map((x) => JSON.parse(x)), [{ k: 'in', code, seat: 0, here: false }, { k: 'here' }]); assert.deepEqual(g.last(), { k: 'in', code, seat: 1, here: true });
  const third = t.join(code, K('c')); assert.deepEqual(third.last(), { k: 'no', why: 'full' }); assert.equal(third.open, false); assert.equal(h.got.length, 2, 'the two hear nothing of it');
  h.raw('>hello {"k":"gone"}'); assert.equal(g.last(), '>hello {"k":"gone"}'); g.raw('>you too'); assert.equal(h.last(), '>you too'); h.raw('?'); assert.equal(h.last(), '!');
  const seen = new Set(Array.from({ length: 500 }, () => t.hall.code())); assert.ok(seen.size > 495); assert.ok([...seen].every(isCode)); assert.equal(new Set([...seen].join('')).size, LETTERS.length);
});
test('a wrong code, and too many of them', () => {
  const t = table(), h = t.host(), code = h.last().code;
  for (const bad of ['AAAAA', 'O0O0O', '', 'acdef', undefined, 5]) if (bad !== code) assert.deepEqual(t.join(bad).last(), { k: 'no', why: 'unknown' });
  for (let i = 6; i < LIMITS.wrong; i++) t.join('CCCCC'); assert.deepEqual(t.join(code).last(), { k: 'no', why: 'slow' }, 'the right one too, from this address'); assert.equal(t.join(code, K('b'), '10.0.0.2').last().k, 'in', 'not from another');
  t.wait(LIMITS.forget + 1000); const u = t.host(K('d')).last().code; assert.equal(t.join(u).last().k, 'in', 'after a while it is forgotten');
});
test('whoever comes back gets their seat, and nobody else does', () => {
  const t = table(), [h, g, code] = met(t); g.cut(); assert.deepEqual(h.last(), { k: 'gone' }); assert.deepEqual(t.join(code, K('c')).last(), { k: 'no', why: 'full' });
  const g2 = t.join(code); assert.deepEqual(g2.last(), { k: 'in', code, seat: 1, here: true }); assert.deepEqual(h.last(), { k: 'here' });
  const h2 = t.host(K('a'), code); assert.equal(h.open, false, 'a second line of the same player replaces the first'); assert.deepEqual(h2.last(), { k: 'in', code, seat: 0, here: true }); assert.deepEqual(g2.last(), { k: 'here' }); h2.raw('>x'); assert.equal(g2.last(), '>x');
  assert.deepEqual(t.host(K('c'), code).last(), { k: 'no', why: 'taken' });
  const fresh = table(); assert.deepEqual(fresh.host(K('a'), code).last(), { k: 'in', code, seat: 0, here: false }, 'a hall that has forgotten everything makes the room anew');
});
test('leaving is told at once, and to whoever is away when they come back', () => {
  let t = table(), [h, g, code] = met(t); h.say({ k: 'leave', why: 'left' }); assert.deepEqual(g.last(), { k: 'left', why: 'left' }); assert.equal(h.open, false); assert.equal(t.hall.rooms.size, 0);
  [h, g, code] = met(t); g.cut(); h.say({ k: 'leave', why: 'gone' }); assert.deepEqual(t.join(code).last(), { k: 'no', why: 'gone' }, 'the guest was away too long'); assert.deepEqual(t.join(code, K('c')).last(), { k: 'no', why: 'unknown' });
  [h, g, code] = met(t); h.cut(); g.say({ k: 'leave', why: 'gone' }); assert.deepEqual(t.join(code, K('c')).last(), { k: 'no', why: 'full' }, 'nobody takes the seat before the host knows'); const back = t.host(K('a'), code); assert.deepEqual(back.got.map((x) => JSON.parse(x)), [{ k: 'in', code, seat: 0, here: false }, { k: 'left', why: 'gone' }]); assert.equal(t.join(code, K('c')).last().k, 'in');
  [h, g, code] = met(t); g.say({ k: 'leave', why: '<b>' }); assert.deepEqual(h.last(), { k: 'left', why: 'left' }); assert.equal(t.join(code, K('d')).last().k, 'in', 'the host may wait for somebody else'); h.say({ k: 'out' }); assert.deepEqual(h.last(), { k: 'here' }); assert.equal(t.join(code, K('e')).last().k, 'in');
});
test('silence: a dead line after twelve seconds, a room after ten minutes', () => {
  const t = table(), [h, g] = met(t); for (let i = 0; i < 5; i++) { t.wait(4000); h.raw('?'); } assert.equal(g.open, false); assert.deepEqual(JSON.parse(h.got.find((x) => x.includes('gone'))), { k: 'gone' });
  const [a, b, code] = met(t); for (let i = 0; i < 149; i++) { t.wait(4000); a.raw('?'); b.raw('?'); } assert.ok(a.open && b.open); a.raw('>a move'); for (let i = 0; i < 149; i++) { t.wait(4000); a.raw('?'); b.raw('?'); } assert.ok(a.open, 'ten minutes after the last move, not after the first'); for (let i = 0; i < 2; i++) { t.wait(4000); a.raw('?'); b.raw('?'); }
  assert.deepEqual([a.last(), b.last()], [{ k: 'no', why: 'quiet' }, { k: 'no', why: 'quiet' }]); assert.equal(a.open || b.open, false); assert.deepEqual(t.join(code).last(), { k: 'no', why: 'unknown' });
  const [c, d, left] = met(t); c.cut(); d.cut(); t.wait(140000); assert.ok(t.hall.rooms.has(left)); t.wait(12000); assert.ok(!t.hall.rooms.has(left), 'both have been away too long');
  const alone = t.host(K('a')), own = alone.last().code; alone.cut(); t.wait(400000); assert.equal(t.join(own).last().here, false, 'a host who sends the code from another app keeps the room'); assert.deepEqual(t.host(K('a'), own).last(), { k: 'in', code: own, seat: 0, here: true });
  const idle = t.call(); t.wait(11000); assert.equal(idle.open, false, 'a line that says nothing'); t.wait(700000); assert.equal(t.hall.sweep(), false, 'nothing is left over'); assert.equal(t.hall.wrong.size, 0);
});
test('whoever talks nonsense, too much or too long is shown out; the other one only sees them go', () => {
  for (const bad of ['{', '[]', 'null', '7', '{"k":"what"}', 'x'.repeat(2001), { a: 1 }, '{"k":"host","key":"' + K('a') + '"}']) { const t = table(), [h, g] = met(t); g.raw(bad); assert.equal(g.open, false, String(bad).slice(0, 20)); assert.deepEqual(g.last(), { k: 'no', why: 'odd' }); assert.deepEqual(h.last(), { k: 'gone' }); assert.ok(h.open); }
  const t = table(), [h, g] = met(t); for (let i = 0; i < LIMITS.burst; i++) g.raw('>x'); assert.equal(g.open, false); assert.ok(h.open); for (const key of ['', 'a', K('G'), 5, undefined]) { const x = t.call(); x.say({ k: 'host', key }); assert.deepEqual(x.last(), { k: 'no', why: 'odd' }); }
});
test('limits for rooms and for lines from one address', () => {
  const t = table({ rooms: 3 }); for (let i = 0; i < 3; i++) assert.equal(t.host(K(String(i))).last().k, 'in'); assert.deepEqual(t.host(K('9')).last(), { k: 'no', why: 'busy' });
  const u = table(); const many = Array.from({ length: 17 }, () => u.call('2001:db8:1:2::1')); assert.equal(many.filter((x) => x.open).length, 16); assert.equal(u.call('2001:db8:1:2:ffff::9').open, false, 'one household'); assert.equal(u.call('2001:db8:1:3::1').open, true);
});

// ---- real sockets
const dial = (port) => new Promise((ok, no) => { const s = new WebSocket(`ws://127.0.0.1:${port}/room`), me = { got: [], s, send: (x) => s.send(typeof x === 'string' ? x : JSON.stringify(x)), shut: false }; s.onmessage = (e) => me.got.push(e.data); s.onclose = () => { me.shut = true; }; s.onopen = () => ok(me); s.onerror = () => no(new Error('no line')); });
const until = async (f, what) => { for (let i = 0; !f(); i++) { assert.ok(i < 300, `never happened: ${what}`); await new Promise((ok) => setTimeout(ok, 10)); } };
test('through real sockets: a room, texts both ways, a cut line that returns, a third player', async () => {
  const s = await serve({ port: 0, test: true });
  try {
    const h = await dial(s.port); h.send({ k: 'host', key: K('a') }); await until(() => h.got.length, 'a room'); const { code } = JSON.parse(h.got[0]);
    const g = await dial(s.port); g.send({ k: 'join', key: K('b'), code }); await until(() => g.got.length && h.got.length === 2, 'both are there');
    const long = '>' + 'ä€𝄞'.repeat(300); h.send(long); await until(() => g.got.length === 2, 'a text'); assert.equal(g.got[1], long); for (let i = 0; i < 40; i++) g.send('>' + i); await until(() => h.got.length === 42, 'forty'); assert.deepEqual(h.got.slice(2), Array.from({ length: 40 }, (_, i) => '>' + i));
    const x = await dial(s.port); x.send({ k: 'join', key: K('c'), code }); await until(() => x.shut, 'the third goes'); assert.match(x.got[0], /full/);
    await fetch(`http://127.0.0.1:${s.port}/test/cut?code=${code}&seat=1&for=0.3`); await until(() => g.shut, 'the cut'); await until(() => h.got.at(-1).includes('gone'), 'the host sees it');
    const early = await dial(s.port); early.send({ k: 'join', key: K('b'), code }); await until(() => early.shut, 'still broken'); await new Promise((ok) => setTimeout(ok, 350)); const back = await dial(s.port); back.send({ k: 'join', key: K('b'), code }); await until(() => back.got.length && h.got.at(-1).includes('here'), 'back again');
    back.s.close(); await until(() => h.got.at(-1).includes('gone'), 'a proper goodbye counts as a broken line');
  } finally { await s.close(); }
});
test('a text in pieces, a ping between them, and frames against the rules', async () => {
  const masked = (kind, text, last = true) => { const b = Buffer.from(text), m = Buffer.from([1, 2, 3, 4]); return Buffer.concat([Buffer.from([(last ? 0x80 : 0) | kind, 0x80 | b.length]), m, b.map((x, i) => x ^ m[i & 3])]); };
  const run = (...frames) => { const got = []; const read = reader({ text: (t) => got.push(t), ping: () => got.push('ping'), end: () => got.push('end') }); for (const byte of Buffer.concat(frames)) read(Buffer.from([byte])); return got; };
  assert.deepEqual(run(masked(1, 'he', false), masked(9, ''), masked(0, 'llo')), ['ping', 'hello']); assert.deepEqual(run(masked(8, '')), ['end']); assert.deepEqual(run(masked(2, 'x')), ['end']); assert.deepEqual(run(masked(0, 'x')), ['end']); assert.deepEqual(run(frame(1, Buffer.from('not masked'))), ['end']); assert.deepEqual(run(Buffer.from([0x81, 0xff])), ['end']); assert.deepEqual(run(Buffer.from([0x81, 0xfe, 0xff, 0xff])), ['end']);
  const s = await serve({ port: 0 }); try { const c = net.connect(s.port, '127.0.0.1'); let t = ''; c.on('data', (b) => { t += b; }); c.write('GET /room HTTP/1.1\r\nHost: x\r\n\r\n'); await until(() => t, 'an answer'); assert.match(t, /^HTTP\/1\.1 404/); c.destroy(); } finally { await s.close(); }
});

// ---- the worker, with stand-ins for what Cloudflare brings
test('the worker leads everybody into one hall', async () => {
  const { default: worker, RoomHall } = await import('./worker.js'); const keep = [globalThis.WebSocketPair, globalThis.Response];
  class End { on = {}; other; open = true; accept() {} addEventListener(k, f) { this.on[k] = f; } send(t) { if (!this.open) throw new Error('closed'); this.other.on.message?.({ data: t }); } close() { if (!this.open) return; this.open = this.other.open = false; this.on.close?.({}); this.other.on.close?.({}); } }
  globalThis.WebSocketPair = class { constructor() { this[0] = new End(); this[1] = new End(); this[0].other = this[1]; this[1].other = this[0]; } }; globalThis.Response = class { constructor(body, o) { Object.assign(this, { body }, o); } };
  try {
    const halls = new Map(), env = { HALL: { idFromName: (n) => n, get: (n) => halls.get(n) ?? halls.set(n, new RoomHall()).get(n) } }, ask = (path, headers) => worker.fetch({ url: 'https://x' + path, headers: new Headers(headers) }, env);
    assert.equal(ask('/', {}).status, 404); assert.equal(ask('/room', {}).status, 426);
    const dial = () => { const r = ask('/room', { Upgrade: 'websocket', 'CF-Connecting-IP': '1.2.3.4' }); assert.equal(r.status, 101); const got = []; r.webSocket.addEventListener('message', (e) => got.push(e.data)); return { got, s: r.webSocket }; };
    const h = dial(), g = dial(); h.s.send(JSON.stringify({ k: 'host', key: K('a') })); const { code } = JSON.parse(h.got[0]); g.s.send(JSON.stringify({ k: 'join', key: K('b'), code })); g.s.send('>hello'); assert.equal(h.got.at(-1), '>hello'); g.s.close(); assert.match(h.got.at(-1), /gone/); h.s.send('{"k":"leave"}'); assert.equal(h.s.open, false); assert.equal(halls.size, 1);
    const [hall] = halls.values(); assert.equal(hall.hall.sweep(), true, 'the guest who was away may still ask'); clearInterval(hall.beat);
  } finally { [globalThis.WebSocketPair, globalThis.Response] = keep; }
});

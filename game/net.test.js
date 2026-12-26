// Online play without a browser: each page is a worker with its own storage, the line between them the one for two tabs (?net=local).
// Closing a worker is what a phone does to a page: no word of farewell.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { Worker } from 'node:worker_threads';
import { Duel, buildDeck, reply, STYLES } from './rules.js';
import { cleanAction, cleanCode, readCode, replay, seedOf, sha256 } from './net.js';

const PAGE = `const { parentPort: up, workerData: { stored, pace } } = require('node:worker_threads'), slot = new Map(Object.entries(stored));
Object.defineProperty(globalThis, 'sessionStorage', { value: { getItem: (k) => slot.get(k) ?? null, setItem: (k, v) => { slot.set(k, v); up.postMessage(['stored', Object.fromEntries(slot)]); }, removeItem: (k) => { slot.delete(k); up.postMessage(['stored', Object.fromEntries(slot)]); } } });
globalThis.location = { search: '?net=local&pace=' + pace }; let net, room;
const on = Object.fromEntries(['onCode', 'onStart', 'onAction', 'onLost', 'onState'].map((k) => [k, (...x) => up.postMessage([k, ...x])]));
up.on('message', async ([what, ...x]) => { net ??= await import(${JSON.stringify(new URL('./net.js', import.meta.url).href)});
  if (what === 'host' || what === 'join') room = net[what](...x, on); else if (what === 'rejoin') { room = net.rejoin(on); up.postMessage(['past', room?.past ?? null]); } else room[what](...x); });`;
const pages = []; test.after(() => { for (const p of pages) p.close(); });
function page(stored = {}, pace = 20) {
  const w = new Worker(PAGE, { eval: true, workerData: { stored, pace } }), log = { onCode: [], onStart: [], onAction: [], onLost: [], onState: [], past: [] }, me = { log, stored, close: () => w.terminate(), tell: (...x) => w.postMessage(x) };
  w.on('message', ([k, ...x]) => { if (k === 'stored') me.stored = x[0]; else log[k].push(x); }); pages.push(me); return me;
}
const until = async (f, what, ms = 15000) => { for (const t = Date.now(); !f();) { assert.ok(Date.now() - t < ms, `never happened: ${what}`); await new Promise((ok) => setTimeout(ok, 10)); } };
const again = async (p, pace) => { await p.close(); const q = page(p.stored, pace); q.tell('rejoin'); await until(() => q.log.past.length, 'the page comes back'); return q; };
async function meet(pace) {
  const A = page({}, pace), B = page({}, pace); A.tell('host', 'Dragon'); await until(() => A.log.onCode.length, 'a room'); B.tell('join', A.log.onCode[0][0], 'Undead');
  await until(() => A.log.onStart.length && B.log.onStart.length, 'the start'); return [A, B, A.log.onCode[0][0]];
}
const say = (p, from, n) => { for (let i = from; i < from + n; i++) p.tell('send', { a: 'attack', z: i % 5 }, i); }, heard = (p) => p.log.onAction.map(([, h]) => h), count = (n) => Array.from({ length: n }, (_, i) => i);

test('sha256 is the real one', () => { for (let n = 0; n < 140; n++) assert.equal(sha256('m'.repeat(n)), createHash('sha256').update('m'.repeat(n)).digest('hex')); });
test('the seed needs both numbers', () => {
  const s = seedOf('a'.repeat(32), 'b'.repeat(32)); assert.ok(Number.isInteger(s) && s >= 0 && s < 2 ** 31);
  assert.notEqual(s, seedOf('a'.repeat(31) + 'c', 'b'.repeat(32))); assert.notEqual(s, seedOf('a'.repeat(32), 'b'.repeat(31) + 'c'));
});
test('a code is found in what was typed or pasted', () => {
  for (const t of ['acdef', ' AC-DEF ', 'https://brandeispatrick.github.io/mythos/#room-ACDEF', 'http://x/index.html?net=local#room-acdef', 'Come and play: ACDEF', 'ACDEF.']) assert.deepEqual(readCode(t), { code: 'ACDEF' }, t);
  assert.deepEqual(readCode('0oc4d'), { code: 'QQC4D' }); assert.match(readCode('ACDE1').why, /“1”/); assert.match(readCode('abc').why, /five/); assert.match(readCode('').why, /five/); assert.match(readCode('ACDEFG').why, /five/);
  assert.equal(cleanCode('O0O0O'), null); assert.equal(cleanAction({ a: 'attack', z: 9 }), null); assert.deepEqual(cleanAction({ a: 'attack', z: 1, t: null, x: 5 }), { a: 'attack', z: 1, t: null });
});
test('a duel played again from its moves is the same duel', () => {
  const cards = JSON.parse(fs.readFileSync(new URL('../assets/monsters/index.json', import.meta.url))), names = ['Magician', 'Western'], deck = (n) => buildDeck(cards.filter((c) => c.deck === (n === 'Western' ? 'Sports' : n)), n) /* its rule tosses coins; its own monsters are not finished yet */, make = (seed) => { const d = new Duel(cards, deck(names[0]), deck(names[1]), seed, names); d.minds = ['ask', 'ask']; d.begin(); return d; };
  let asked = 0; assert.ok(names.every((n) => STYLES[n]));
  for (let seed = 1; seed < 9; seed++) {
    const d = make(seed), lists = [[], []]; let x = seed; const R = (n) => { x = (Math.imul(x, 48271) >>> 0) % 2147483647; return x % n; };
    for (let i = 0; i < 300 && d.winner === null; i++) {
      const p = d.ask ? d.ask.p : d.player, z = d.me.field.findIndex((m, q) => m && d.canAttack(q)), tries = d.ask ? [{ a: 'answer', z: R(2) ? d.ask.may[0] : reply(d, d.ask) }] : [...d.me.hand.map((c) => (c.type === 'monster' ? { a: 'summon', id: c.id } : { a: R(2) ? 'play' : 'set', id: c.id })), ...(z < 0 ? [] : [{ a: 'attack', z, t: d.direct(z) ? null : d.foe.field.findIndex(Boolean) }]), { a: 'finish' }];
      asked += !!d.ask; for (const m of tries.slice(R(tries.length)).concat(tries.at(-1))) { try { d.do({ ...m, p }); } catch { continue; } lists[p].push([m, d.check()]); break; }
    }
    const e = make(seed), told = []; assert.equal(replay(e, [[...lists[0], [{ a: 'again' }, 0]], lists[1]], (ev) => told.push(ev)), true); assert.equal(e.check(), d.check()); assert.equal(e.winner, d.winner); assert.equal(told.length, lists[0].length + lists[1].length);
    const bad = lists.map((l) => l.map((m) => [...m])); bad[0][0][1] = 'other'; assert.equal(replay(make(seed), bad), false);
  }
  assert.ok(asked > 5, 'set cards were asked for as well');
});
test('both begin with the same seed, which neither chose', async () => {
  const [A, B] = await meet(), a = A.log.onStart[0][0], b = B.log.onStart[0][0];
  assert.deepEqual([a.me, b.me, a.seed, a.decks], [0, 1, b.seed, b.decks]); const [h, g] = [A, B].map((p) => JSON.parse(p.stored['mythos-room'])); assert.equal(a.seed, seedOf(h.dice, g.dice)); assert.equal(g.other, h.dice);
});
test('the guest’s page closes and comes back: nothing lost, nothing doubled', async () => {
  const [A, B] = await meet(); say(A, 0, 10); say(B, 0, 10); await until(() => heard(A).length === 10 && heard(B).length === 10, 'ten moves each way');
  await B.close(); say(A, 10, 5); await until(() => A.log.onState.at(-1)[0] === 'waiting', 'the friend is missed'); assert.equal(A.log.onLost.length, 0);
  const C = await again(B), p = C.log.past[0][0]; assert.equal(p.me, 1); assert.equal(p.seed, A.log.onStart[0][0].seed); assert.deepEqual(p.moves.map((l) => l.map((x) => x[1])), [count(10), count(10)]);
  await until(() => heard(C).length === 5 && A.log.onState.at(-1)[0] === 'connected', 'he is back'); say(C, 10, 5); await until(() => heard(A).length === 15, 'the next moves'); assert.deepEqual(heard(A), count(15)); assert.deepEqual(heard(C), [10, 11, 12, 13, 14]); assert.equal(C.log.onStart.length, 0);
});
test('the host’s page closes and comes back with the same room, also before anyone has joined', async () => {
  const X = page(); X.tell('host', 'Fish'); await until(() => X.log.onCode.length, 'a room'); const Y = await again(X); assert.equal(Y.log.past[0][0], null); await until(() => Y.log.onCode.length, 'the same room'); assert.equal(Y.log.onCode[0][0], X.log.onCode[0][0]);
  const [A, B, code] = await meet(); say(A, 0, 6); await until(() => heard(B).length === 6, 'six moves'); await A.close(); say(B, 0, 4);
  const C = await again(A); await until(() => heard(C).length === 4, 'what was said meanwhile'); assert.equal(C.log.onCode[0][0], code); say(C, 6, 3); await until(() => heard(B).length === 9, 'and on it goes'); assert.deepEqual(heard(B), count(9)); assert.equal(B.log.onLost.length, 0);
});
test('leaving is said at once, and to a friend who is away when he comes back', async () => {
  const [A, B] = await meet(); B.tell('close'); await until(() => A.log.onLost.length, 'the farewell'); assert.equal(A.log.onLost[0][1], 'left'); assert.equal(A.stored['mythos-room'], undefined); assert.equal(B.stored['mythos-room'], undefined);
  for (const side of [0, 1]) { // the one leaves while the other's page is closed
    const two = (await meet()).slice(0, 2), [stays, goes] = side ? two : two.reverse(); await goes.close(); await until(() => stays.log.onState.at(-1)[0] === 'waiting', 'he is missed'); stays.tell('close');
    const back = await again(goes); await until(() => back.log.onLost.length, 'he hears of it'); assert.equal(back.log.onLost[0][1], 'left');
  }
});
test('a friend who never comes back is given up, and whoever returns too late hears it soon', async () => {
  const [A, B] = await meet(150); await B.close(); const t = Date.now(); await until(() => A.log.onLost.length, 'given up'); assert.equal(A.log.onLost[0][1], 'gone'); assert.ok(Date.now() - t > 1500, 'not too early'); await A.close();
  const C = await again(B, 150), t2 = Date.now(); await until(() => C.log.onLost.length, 'he hears it'); assert.equal(C.log.onLost[0][1], 'gone'); assert.ok(Date.now() - t2 < 1500);
});
test('a guest goes on trying while the host’s page is away, and says so', async () => {
  const A = page(); A.tell('host', 'Dragon'); await until(() => A.log.onCode.length, 'a room'); await A.close(); const B = page(); B.tell('join', A.log.onCode[0][0], 'Tech'); await until(() => B.log.onState.at(-1)?.[0] === 'absent', 'nobody there'); assert.equal(B.log.onLost.length, 0);
  await again(A); await until(() => B.log.onStart.length, 'the start after all');
});
test('nonsense in the storage is no duel', async () => {
  for (const x of ['', '{', '{}', 'null', '{"side":1,"deck":"Dragon","code":null}', '{"side":0,"deck":"<img>","code":"ACDEF"}']) { const p = page({ 'mythos-room': x }); p.tell('rejoin'); await until(() => p.log.past.length, 'an answer'); assert.equal(p.log.past[0][0], null); await p.close(); }
});

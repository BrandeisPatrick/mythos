// Fusion: two open monsters whose levels together reach that of the fused one become it.
import test from 'node:test'; import assert from 'node:assert/strict';
import { Duel, buildDeck, think, reply, STYLES } from './rules.js'; import { cleanAction, ACTIONS } from './net.js';

const cards = [{ slug: 'three', level: 3, atk: 1400, defense: 1200 }, { slug: 'four', level: 4, atk: 1700, defense: 1200 }, { slug: 'five', level: 5, atk: 2100, defense: 1600 }, { slug: 'boss', level: 8, atk: 2800, defense: 2400 }, { slug: 'both', level: 8, atk: 3000, defense: 2500, extra: true }];
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o });
function duel(styles = []) { const d = new Duel(cards, buildDeck(cards, styles[0]), buildDeck(cards, styles[1]), 7, styles); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; return d; }
const kinds = (ev) => ev.map((e) => e.e);

test('the fused monster waits beside the deck, never in it', () => { const d = duel(); for (const s of d.side) { assert.deepEqual(s.extra.map((c) => c.slug), ['both']); assert.ok(![...s.deck, ...s.hand].some((c) => c.slug === 'both')); } });
test('two whose levels reach it become it, beside the normal summon', () => {
  const d = duel(), [f] = d.me.extra; d.me.field[1] = mon('four'); assert.equal(d.canFuse(f), false); d.me.field[3] = mon('three'); assert.equal(d.canFuse(f), false, '3 + 4 is too little'); d.me.field[4] = mon('five');
  assert.deepEqual(d.partners(f), [1, 3, 4]); assert.deepEqual(d.partners(f, [1]), [4]); assert.deepEqual(d.partners(f, [4]), [1, 3]); d.me.summoned = true;
  for (const g of [[1], [1, 3], [1, 1], [1, 2], [1, 3, 4]]) assert.throws(() => d.do({ a: 'fuse', id: f.id, tributes: g })); assert.equal(d.me.field.filter(Boolean).length, 3);
  const ev = d.do({ a: 'fuse', id: f.id, tributes: [4, 3], to: 3 }); assert.deepEqual(kinds(ev), ['destroy', 'destroy', 'summon']); assert.deepEqual(ev.map((e) => e.why ?? e.fuse), ['fuse', 'fuse', true]); assert.equal(d.me.field[3].slug, 'both'); assert.equal(d.me.field[4], null); assert.equal(d.me.grave.length, 2); assert.equal(d.me.extra.length, 0); assert.ok(d.canAttack(3));
});
test('hidden and fused ones are no material; a trap may still swallow it', () => {
  const d = duel(), [f] = d.me.extra; d.me.field[0] = mon('five', { hidden: true, pos: 'def' }); d.me.field[1] = mon('four'); d.me.field[2] = mon('both'); assert.equal(d.canFuse(f), false);
  d.me.field[0] = mon('five'); d.foe.back[0] = spell('pit'); d.minds = ['ask', 'ask']; assert.deepEqual(kinds(d.do({ a: 'fuse', id: f.id, tributes: [0, 1] })), ['destroy', 'destroy', 'summon', 'ask']); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'destroy']); assert.equal(d.me.grave.at(-1).slug, 'both');
});
test('sent back, it returns to its own place and can be fused again', () => {
  const d = duel(['Fish', 'Fish']), c = spell('sign'); d.foe.field[2] = mon('both'); d.foe.extra = []; d.me.hand = [c]; d.do({ a: 'play', id: c.id }); assert.equal(d.foe.field[2], null); assert.equal(d.foe.hand.length, 0); assert.equal(d.foe.extra[0].slug, 'both');
});
test('the computer fuses when nothing else gets through; two devices agree', () => {
  const names = Object.keys(STYLES); let fused = 0, sum = 0;
  for (let seed = 1; seed <= 52; seed++) {
    const two = [names[seed % 13], names[(seed * 5 + 2) % 13]], open = () => { const d = new Duel(cards, buildDeck(cards, two[0]), buildDeck(cards, two[1]), seed, two); d.begin(); return d; }, a = open(), b = open(), n = a.ids; a.minds = b.minds = [reply, reply];
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); let m = null; const real = {};
      for (const k of ['summon', 'play', 'attack', 'turnTo', 'set', 'fuse', 'start', 'dock']) { real[k] = a[k]; a[k] = (...x) => { m = k === 'dock' ? { a: k, id: x[0], z: x[1] } : k === 'start' ? { a: 'power', z: x[0], ...(x[1]?.at === undefined ? {} : { at: x[1].at }), ...(x[1]?.give === undefined ? {} : { tributes: [x[1].give] }) } : k === 'summon' ? { a: k, id: x[0], hidden: !!x[1]?.hidden, tributes: x[1]?.tributes ?? [] } : k === 'play' ? { a: k, id: x[0], ...(x[1] === undefined ? {} : { z: x[1] }), ...(x[2] === undefined ? {} : { at: x[2] }) } : k === 'attack' ? { a: k, z: x[0], t: x[1] ?? null } : k === 'set' ? { a: k, id: x[0] } : k === 'fuse' ? { a: k, id: x[0], tributes: x[1] } : { a: 'turn', z: x[0] }; }; }
      think(a)?.(); for (const k of Object.keys(real)) delete a[k]; m ??= { a: 'finish' }; assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(m), m); fused += m.a === 'fuse';
      a.do(m); b.do(cleanAction(m)); assert.equal(a.check(), b.check());
      const all = a.side.flatMap((s) => [...s.deck, ...s.hand, ...s.field, ...s.field.flatMap((q) => q?.parts ?? []), ...(s.sky ?? []).map((q) => q.m), ...s.back, ...s.grave, ...s.extra, s.ground]).filter((c) => c && !c.token).map((c) => c.id); assert.equal(new Set(all).size, all.length); assert.equal(all.length, n);
    } sum += 1;
  }
  assert.ok(fused > sum / 3, `${fused} fusions in ${sum} duels`);
});
test('made of one that has attacked it counts as having attacked, for the powers at the end of the turn', () => {
  for (const hit of [true, false]) {
    const d = duel(['Clockwork', 'Fish']), [f] = d.me.extra; d.minds = [reply, reply]; d.me.back[0] = { ...spell('way'), up: true }; d.me.field[0] = mon('five'); d.me.field[1] = mon('four'); if (hit) d.attack(1, null);
    d.fuse(f.id, [0, 1]); assert.equal(d.me.field[0].slug, 'both'); d.finish(); assert.equal(d.foe.field[0].notch ?? 0, hit ? 0 : 1);
  }
});

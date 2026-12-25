// Cards set before may answer in the rival's turn: who is asked, what each card does then, and what a set spell is good for.
import test from 'node:test'; import assert from 'node:assert/strict';
import { Duel, buildDeck, think, reply, RULES, SPELLS, STYLES } from './rules.js'; import { cleanAction, ACTIONS } from './net.js';

const cards = [{ slug: 'low', level: 4, atk: 1500, defense: 1200 }, { slug: 'mid', level: 6, atk: 2000, defense: 1600 }, { slug: 'big', level: 8, atk: 2800, defense: 2400 }];
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o });
function duel(styles = []) { const d = new Duel(cards, buildDeck(cards), buildDeck(cards), 7, styles); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; d.minds = ['ask', 'ask']; return d; }
const kinds = (ev) => ev.map((e) => e.e);

test('a card that can answer is set, is played from there, and needs no second place', () => {
  const d = duel(), c = spell('hush'); d.me.hand = [c]; d.me.back = [null, spell('pit'), spell('pit'), spell('pit'), spell('pit')];
  assert.deepEqual(d.do({ a: 'set', id: c.id }), [{ e: 'set', p: 0, z: 0 }]); assert.equal(d.me.back[0], c); assert.equal(d.me.hand.length, 0);
  const ev = d.do({ a: 'play', id: c.id }); assert.equal(ev[0].from, 0); assert.equal(d.foe.hushed, true); assert.equal(d.me.back[0], null); assert.equal(d.me.grave.at(-1), c);
  const w = duel(['Fish', 'Fish']), y = spell('way'); w.me.back = [y, spell('pit'), spell('pit'), spell('pit'), spell('pit')]; assert.ok(w.canPlay(y)); w.do({ a: 'play', id: y.id }); assert.ok(w.on(0)); // the deck's own power opens where it lies
  const t = duel(), m = spell('mirror'); t.me.back[0] = m; assert.equal(t.canPlay(m), false); assert.throws(() => t.do({ a: 'play', id: m.id }));
  const f = duel(), x = spell('pit'); f.me.hand = [x]; f.me.back = f.me.back.map(() => spell('pit')); assert.equal(f.canSet(x), false); assert.throws(() => f.do({ a: 'set', id: x.id }));
  assert.equal(f.canSet({ type: 'monster', slug: 'low', id: 1 }), false);
});
test('the duel waits for the one who is asked', () => {
  const d = duel(); d.me.field[2] = mon('mid'); d.foe.field[2] = mon('low'); d.foe.back[1] = spell('mirror');
  const ev = d.do({ a: 'attack', z: 2, t: 2 }); assert.deepEqual(ev, [{ e: 'ask', p: 1, when: 'attack', z: 2, t: 2, may: [1] }]); assert.ok(d.foe.field[2]);
  for (const m of [{ a: 'finish' }, { a: 'attack', z: 2, t: 2 }, { a: 'answer', z: 1, p: 0 }, { a: 'answer', z: 3, p: 1 }]) { const was = d.check(); assert.throws(() => d.do(m)); assert.equal(d.check(), was, 'a refused move changes nothing'); }
  const on = d.do({ a: 'answer', z: null, p: 1 }); assert.deepEqual(kinds(on), ['battle', 'destroy', 'life']); assert.equal(d.ask, null); assert.equal(d.foe.back[1].kind, 'mirror', 'whoever passes keeps the card');
  assert.throws(() => d.do({ a: 'answer', z: null, p: 1 }));
});
test('what each card answers', () => {
  const at = (k, foe = mon('low')) => { const d = duel(); d.me.field[2] = mon('mid'); d.foe.field[2] = foe; d.foe.back[0] = spell(k); return d; };
  let d = at('mirror'); d.do({ a: 'attack', z: 2, t: 2 }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'destroy']); assert.equal(d.me.field[2], null); assert.ok(d.foe.field[2]);
  d = at('hush'); d.me.field[1] = mon('big'); d.do({ a: 'attack', z: 2, t: 2 }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'hush']); assert.equal(d.canAttack(1), false, 'the battle is over for this turn'); assert.ok(d.me.field[2] && d.foe.field[2]); d.do({ a: 'finish' }); d.do({ a: 'finish' }); assert.equal(d.canAttack(1), true, 'and only for this one');
  d = at('equip'); d.do({ a: 'attack', z: 2, t: 2 }); const ev = d.do({ a: 'answer', z: 0 }); assert.deepEqual(kinds(ev), ['snare', 'boost', 'battle', 'destroy', 'life']); assert.equal(d.me.field[2], null, '2000 runs into 1500 + 700'); assert.equal(d.me.life, RULES.life - 200);
  for (const o of [{ pos: 'def' }, { pos: 'def', hidden: true }]) { d = at('equip', mon('low', o)); assert.notEqual(d.do({ a: 'attack', z: 2, t: 2 })[0].e, 'ask', 'a blade only helps who stands in attack'); }
  d = at('pit'); d.me.field[2] = null; const c = { type: 'monster', slug: 'low', id: ++ids }; d.me.hand = [c]; const s = d.do({ a: 'summon', id: c.id }); assert.deepEqual(kinds(s), ['summon', 'ask']); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'destroy']); assert.equal(d.me.grave.at(-1).slug, 'low');
  for (const k of ['mend', 'burn', 'gale', 'field']) { d = at(k); assert.notEqual(d.do({ a: 'attack', z: 2, t: 2 })[0].e, 'ask', `${k} is only a bluff`); }
});
test('without anyone to ask, the first trap goes off by itself; the computer decides at once', () => {
  let d = duel(); d.minds = [null, null]; d.me.field[2] = mon('mid'); d.foe.back = [spell('hush'), spell('mirror'), null, null, null]; assert.deepEqual(kinds(d.attack(2)), ['snare', 'destroy']); assert.equal(d.foe.back[0].kind, 'hush');
  d = duel(); d.minds = ['ask', reply]; d.me.field[2] = mon('mid'); d.foe.field[1] = mon('low'); d.foe.back[0] = spell('equip'); assert.equal(d.do({ a: 'attack', z: 2, t: 1 })[0].kind, 'equip', 'the blade turns this one');
  d = duel(); d.minds = ['ask', reply]; d.me.field[2] = mon('low'); d.foe.back[0] = spell('hush'); d.foe.field[1] = mon('low', { pos: 'def', hidden: true }); assert.equal(d.do({ a: 'attack', z: 2, t: 1 })[0].e === 'ask', false);
});
test('whole duels: both sides answer, nothing is lost or doubled, and two devices agree', () => {
  const names = Object.keys(STYLES), used = new Set();
  for (let seed = 1; seed <= 60; seed++) {
    const two = [names[seed % names.length], names[(seed * 7 + 3) % names.length]], open = () => { const d = new Duel(cards, buildDeck(cards, two[0]), buildDeck(cards, two[1]), seed, two); d.minds = ['ask', 'ask']; d.begin(); return d; }, a = open(), b = open(), n = a.ids;
    for (let i = 0; a.winner === null; i++) {
      assert.ok(i < 3000); let m;
      if (a.ask) m = { a: 'answer', z: reply(a, a.ask), p: a.ask.p };
      else { const real = {}; for (const k of ['summon', 'play', 'attack', 'turnTo', 'set', 'start', 'pull', 'dock']) { real[k] = a[k]; a[k] = (...x) => { m = k === 'dock' ? { a: k, id: x[0], z: x[1] } : k === 'start' ? { a: 'power', z: x[0], ...(x[1]?.at === undefined ? {} : { at: x[1].at }), ...(x[1]?.give === undefined ? {} : { tributes: [x[1].give] }) } : k === 'summon' ? { a: k, id: x[0], hidden: !!x[1]?.hidden, tributes: x[1]?.tributes ?? [] } : k === 'play' ? { a: k, id: x[0], ...(x[1] === undefined ? {} : { z: x[1] }), ...(x[2] === undefined ? {} : { at: x[2] }) } : k === 'attack' ? { a: k, z: x[0], t: x[1] ?? null } : k === 'set' ? { a: k, id: x[0] } : k === 'pull' ? { a: k, t: x[0] } : { a: 'turn', z: x[0] }; }; } const f = think(a); f?.(); for (const k of Object.keys(real)) delete a[k]; m = { ...(m ?? { a: 'finish' }), p: a.player }; }
      const { p, ...sent } = m; assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(sent), sent); if (m.a === 'answer' && m.z !== null) used.add(a.side[p].back[m.z].kind); if (m.a === 'set') used.add('set');
      a.do(m); b.do({ ...cleanAction(sent), p }); assert.equal(a.check(), b.check());
      const all = a.side.flatMap((s) => [...s.deck, ...s.hand, ...s.field, ...s.field.flatMap((q) => q?.parts ?? []), ...(s.sky ?? []).map((q) => q.m), ...s.back, ...s.grave, s.ground]).concat(a.chain?.card).filter((c) => c && !c.token).map((c) => c.id); assert.equal(new Set(all).size, all.length); assert.equal(all.length, n);
    }
  }
  for (const k of ['set', 'mirror', 'pit', 'hush', 'equip', 'deny', 'dusk', 'bolt']) assert.ok(used.has(k), `${k} was used`);
});

test('with a single other card in the hand its owner is still asked about Severed Word, and with none he is not', () => {
  for (const n of [0, 1]) {
    const d = duel(['Fish', 'Undead']); d.minds = ['ask', reply]; d.me.hand = Array.from({ length: n }, () => spell('mend')); d.me.field[0] = mon('big'); d.foe.field[0] = mon('big'); d.me.back[1] = spell('deny'); d.foe.back[0] = spell('dusk'); d.do({ a: 'attack', z: 0, t: 0 });
    if (!n) { assert.equal(d.ask, null); assert.equal(d.me.field[0].hidden, true); continue; }
    assert.deepEqual([d.ask.p, d.ask.when, d.ask.kind, d.ask.may], [0, 'open', 'dusk', [1]]); d.do({ a: 'answer', z: 1, id: d.me.hand[0].id }); assert.equal(d.me.hand.length, 0); assert.equal(d.foe.field[0], null, 'the curtain is stopped, the blow lands');
  }
});
test('the computer does not hide: behind, a new monster stands open and strikes what it can beat, and who acts when it comes is not set', () => {
  const small = { slug: 'tiny', level: 3, atk: 1000, defense: 800 }, d = duel(['Fish', 'Fish']); d.cards = { ...d.cards, tiny: small, umbrisse: { slug: 'umbrisse', level: 4, atk: 1100, defense: 1100 } }; d.minds = [reply, reply]; d.me.life = 3000; d.foe.life = 7000;
  d.me.hand = [{ type: 'monster', slug: 'low', id: ++ids }]; d.foe.field[0] = mon('mid', { pos: 'atk' }); d.foe.field[1] = mon('tiny'); for (let i = 0; i < 6 && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); }
  assert.equal(d.side[1].field[1], null, 'the small one is beaten, the strong one beside it does not frighten');
  const u = duel(['Undead', 'Fish']); u.cards = d.cards; u.minds = [reply, reply]; u.me.hand = [{ type: 'monster', slug: 'umbrisse', id: ++ids }]; u.foe.hand = [spell('mend')]; u.foe.field[0] = mon('big'); think(u)(); assert.equal(u.me.field.find(Boolean).hidden, false);
});

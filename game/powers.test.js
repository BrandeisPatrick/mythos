// What came with the powers: monsters that are started, targets that are chosen, three more answers and their chains, help for whoever has lost the table, six cards at the end.
import { all as playing, old, guests, soon } from './cast.js';
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { Duel, buildDeck, think, reply, RULES, SPELLS, STYLES, ANSWERS } from './rules.js'; import { EFFECTS } from './effects.js'; import { cleanAction, ACTIONS } from './net.js';

const all = playing, low = { slug: 'low', level: 4, atk: 1500, defense: 1200 }, big = { slug: 'big', level: 8, atk: 2800, defense: 2400 }, cards = [low, big, ...all, ...old, ...guests];
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o }), up = (kind) => ({ ...spell(kind), up: true });
function duel(styles = [], minds = ['ask', 'ask']) { const d = new Duel(cards, buildDeck([low, big]), buildDeck([low, big]), 7, styles); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; d.minds = minds; return d; }
const kinds = (ev) => ev.map((e) => e.e), refused = (d, m) => { const was = d.check(); assert.throws(() => d.do(m)); assert.equal(d.check(), was, 'a refused move changes nothing'); };
const decks = Object.keys(STYLES).filter((n) => all.filter((c) => c.deck === n).length > 4);

test('every finished monster lies in its deck, and every deck holds two cards or more that can answer', () => {
  assert.ok(decks.length >= 13);
  for (const n of decks) {
    const l = buildDeck(all.filter((c) => c.deck === n), n); for (const c of all.filter((x) => x.deck === n && x.role !== 'token')) assert.ok(l.some((x) => x.slug === c.slug), c.slug);
    assert.ok(l.filter((c) => ANSWERS.includes(c.kind)).length >= 2, `${n} can answer`); assert.ok(l.filter((c) => ['deny', 'dusk', 'bolt', 'mirror', 'pit', 'hush'].includes(c.kind)).length >= 2, `${n} without the blade`);
  }
});
test('one effect, one owner: what is the heart of a deck is found in that deck alone', () => {
  const at = (ok) => [...new Set(soon.filter((c) => EFFECTS[c.slug] && decks.includes(c.deck) && ok(EFFECTS[c.slug])).map((c) => c.deck))].sort();
  assert.deepEqual(at((f) => f.cost === 'life'), ['Norse']); assert.deepEqual(at((f) => f.cost === 'give'), ['Undead']); assert.deepEqual(at((f) => f.cost === 'rune'), ['Magician']); assert.deepEqual(at((f) => f.deed === 'hide'), ['Shadow']); assert.deepEqual(at((f) => f.deed === 'pierce'), [], 'only Dino, by its power');
  assert.deepEqual(at((f) => f.deed === 'double'), ['Tech']); assert.deepEqual(at((f) => f.deed === 'hard'), ['Myth']); assert.deepEqual(at((f) => f.deed === 'burn'), ['Egypt', 'Starship']); assert.deepEqual(at((f) => f.deed === 'draw'), ['Hero', 'Kitchen', 'Magician', 'Sports']); assert.deepEqual(at((f) => f.cost === 'seal' || f.deed === 'seal'), ['Myth']); assert.deepEqual(at((f) => f.deed === 'call'), ['Starship', 'Trooper']); assert.deepEqual(at((f) => f.deed === 'soar'), ['Bird']); assert.deepEqual(at((f) => f.deed === 'lock'), ['Starship']); assert.deepEqual(at((f) => f.deed === 'face'), ['Topology']); assert.deepEqual(at((f) => f.cost === 'part'), ['Tech']); assert.deepEqual(at((f) => f.cost === 'seed' || f.deed === 'plant'), ['Garden']);
});
test('runes are the fuel: a card, the last spell once a turn, a monster', () => {
  const d = duel(['Magician', 'Fish']), m = spell('mend'), b = spell('burn'); d.me.back[0] = up('way'); d.me.count = 6; d.me.field[0] = mon('vellumyr'); d.me.field[1] = mon('vellumyr'); d.me.field[2] = mon('quartowl'); d.me.grave = [m, b, hand('low')]; assert.equal(d.atk(0, d.me.field[0]) - d.info(d.me.field[0]).atk, 6 * STYLES.Magician.n);
  d.do({ a: 'power', z: 0 }); assert.deepEqual(d.me.hand, [b]); assert.equal(d.me.count, 4); refused(d, { a: 'power', z: 1 }); d.do({ a: 'power', z: 2 }); assert.equal(d.me.hand.length, 2); assert.equal(d.me.count, 3); d.finish(); d.finish(); d.me.count = 3; assert.ok(d.canStart(1)); d.me.grave = [hand('low')]; assert.equal(d.canStart(1), false);
});
test('Undead: only a servant pays for its powers', () => {
  const d = duel(['Undead', 'Fish']); d.me.field[0] = mon('obsequia'); d.me.field[1] = mon('low'); d.foe.field[0] = mon('low'); assert.equal(d.canStart(0), false); d.me.field[2] = mon('low', { token: true }); assert.deepEqual(d.gives(0), [2]); refused(d, { a: 'power', z: 0, at: 0, tributes: [1] }); d.do({ a: 'power', z: 0, at: 0, tributes: [2] }); assert.equal(d.foe.field[0], null); assert.ok(d.me.field[1]);
});
test('whoever begins a turn without a monster against some draws one card more, but not in the first turn', () => {
  const d = duel(), draws = () => d.do({ a: 'finish' }).filter((e) => e.e === 'draw').length; d.foe.hand = []; assert.equal(draws(), 1, 'both fields are empty'); d.me.field[0] = mon('low'); assert.equal(draws(), 2); assert.equal(d.me.hand.length, 2);
  d.me.field[0] = mon('low'); assert.equal(draws(), 1, 'both have one'); d.foe.field.fill(null); d.foe.deck.length = 2; const ev = d.do({ a: 'finish' }); assert.equal(ev.filter((e) => e.e === 'draw').length, 1, 'never the last card'); assert.equal(d.winner, null);
  const e = new Duel(cards, buildDeck([low, big]), buildDeck([low, big]), 7); e.begin(); const c = e.me.hand.find((x) => x.slug === 'low'); e.summon(c.id); assert.equal(e.finish().filter((x) => x.e === 'draw').length, 1, 'the second player starts like the first');
});
test('six cards stay in the hand at the end of the turn', () => {
  const d = duel(), l = ['burn', 'mend', 'gale', 'hush', 'draw', 'smite', 'field', 'equip'].map(spell); d.me.hand = [...l];
  refused(d, { a: 'finish', ids: [l[0].id, l[1].id, l[2].id] }); refused(d, { a: 'finish', ids: [1] }); const ev = d.do({ a: 'finish', ids: [l[7].id, l[4].id] });
  assert.deepEqual(kinds(ev).slice(0, 2), ['drop', 'drop']); assert.deepEqual(d.foe.hand.map((c) => c.id), l.filter((c, i) => i !== 7 && i !== 4).map((c) => c.id)); assert.equal(d.foe.grave.length, 2);
  const e = duel(); e.me.ground = spell('field'); e.me.hand = ['burn', 'draw', 'field', 'smite', 'equip', 'sign', 'burn'].map(spell); e.finish(); assert.equal(e.foe.hand.length, RULES.most); assert.equal(e.foe.grave[0].kind, 'field', 'left alone, the least useful goes'); refused(e, { a: 'finish', ids: [e.me.hand[0].id] });
});
test('some small ones count as two when they are given up', () => {
  const d = duel(), b = hand('big'); d.me.hand = [b]; d.me.field[1] = mon('zephrax'); assert.ok(d.canSummon(b)); d.me.field[2] = mon('low'); refused(d, { a: 'summon', id: b.id, tributes: [2] }); refused(d, { a: 'summon', id: b.id, tributes: [1, 2] });
  d.do({ a: 'summon', id: b.id, tributes: [1] }); assert.equal(d.me.field.filter(Boolean).length, 2); assert.equal(d.me.grave.length, 1);
  const e = duel(), c = hand('big'); e.me.hand = [c]; e.me.field[1] = mon('low'); assert.equal(e.canSummon(c), false);
});
test('the ground and what lies behind can be taken away', () => {
  const d = duel(), g = spell('gale'); d.me.hand = [g]; assert.equal(d.canPlay(g), false); d.foe.ground = spell('field'); d.foe.field[0] = mon('low'); assert.equal(d.atk(1, d.foe.field[0]), 1500 + SPELLS.field.n); assert.ok(d.canPlay(g)); d.foe.back[1] = spell('pit');
  const ev = d.do({ a: 'play', id: g.id }); assert.deepEqual(ev.at(-1), { e: 'gale', p: 1, n: 2, at: [1, 5], ground: true }); assert.equal(d.foe.ground, null); assert.equal(d.atk(1, d.foe.field[0]), 1500); assert.equal(d.foe.grave.length, 2);
  const f = duel(), b = spell('bolt'); f.me.hand = [b]; f.foe.ground = spell('field'); f.foe.back[3] = up('way'); refused(f, { a: 'play', id: b.id, at: 2 }); f.do({ a: 'play', id: b.id, at: 5 }); assert.equal(f.foe.ground, null); assert.ok(f.foe.back[3]);
});
test('who is hit is chosen; left open, it is the strongest that lies open', () => {
  const d = duel([], [null, null]), [a, b] = [spell('smite'), spell('smite')]; d.me.hand = [a, b]; d.foe.field[0] = mon('low'); d.foe.field[1] = mon('big', { hidden: true, pos: 'def' }); d.foe.field[2] = mon('low', { plus: 100 });
  d.play(a.id); assert.equal(d.foe.field[2], null); refused(d, { a: 'play', id: b.id, at: 4 }); d.do({ a: 'play', id: b.id, at: 1 }); assert.equal(d.foe.field[1], null); assert.ok(d.foe.field[0]);
  const f = duel(['Fish', 'Fish']), c = spell('sign'); f.me.hand = [c]; f.foe.field[0] = mon('low'); f.foe.field[4] = mon('big'); f.do({ a: 'play', id: c.id, at: 0 }); assert.equal(f.foe.field[0], null); assert.equal(f.foe.hand.length, 1); assert.ok(f.foe.field[4]);
  const e = duel(), m = hand('sorbelle'); e.me.hand = [m]; e.foe.field[0] = mon('big', { hidden: true, pos: 'def' }); e.foe.field[1] = mon('low'); e.do({ a: 'summon', id: m.id }); assert.equal(e.foe.field[1].stuck, 1, 'nobody picks out a hidden one'); assert.equal(e.foe.field[0].stuck, undefined);
});
test('Severed Word stops a spell for a card from the hand, and another one stops that', () => {
  const set = () => { const d = duel(), c = spell('burn'); d.me.hand = [c, spell('mend')]; d.foe.back[2] = spell('deny'); d.foe.hand = [hand('low'), hand('big')]; return [d, c]; };
  let [d, c] = set(); assert.deepEqual(kinds(d.do({ a: 'play', id: c.id })), ['spell', 'ask']); assert.equal(d.ask.kind, 'burn'); refused(d, { a: 'answer', z: 2, id: 1 });
  const paid = d.foe.hand[1], ev = d.do({ a: 'answer', z: 2, id: paid.id }); assert.deepEqual(kinds(ev), ['snare', 'drop', 'stopped']); assert.equal(d.foe.life, RULES.life); assert.deepEqual(d.foe.hand.map((x) => x.slug), ['low']); assert.equal(d.me.grave.at(-1), c); assert.equal(d.chain, null);
  [d, c] = set(); d.do({ a: 'play', id: c.id }); d.do({ a: 'answer', z: null }); assert.equal(d.foe.life, RULES.life - SPELLS.burn.n);
  [d, c] = set(); d.me.back[0] = spell('deny'); d.do({ a: 'play', id: c.id }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 2 })), ['snare', 'drop', 'ask']); assert.equal(d.ask.p, 0); assert.equal(d.ask.when, 'open'); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'drop', 'stopped', 'life']); assert.equal(d.foe.life, RULES.life - SPELLS.burn.n);
  [d, c] = set(); d.foe.hand = []; assert.ok(!kinds(d.do({ a: 'play', id: c.id })).includes('ask'), 'without a card to give it stays closed');
  const m = duel(['Magician', 'Fish']); m.me.back[0] = up('way'); const s = spell('burn'); m.me.hand = [s]; m.foe.back[2] = spell('deny'); m.foe.hand = [hand('low')]; m.do({ a: 'play', id: s.id }); m.do({ a: 'answer', z: 2 }); assert.equal(m.me.count, 0, 'a stopped spell leaves no rune');
});
test('a chain in the battle: mirror, word against it, word against that', () => {
  const set = () => { const d = duel(); d.me.field[2] = mon('big'); d.foe.back[0] = spell('mirror'); d.me.back[0] = spell('deny'); d.me.hand = [hand('low')]; return d; };
  let d = set(); d.do({ a: 'attack', z: 2 }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0, p: 1 })), ['snare', 'ask']); const ev = d.do({ a: 'answer', z: 0, p: 0 }); assert.deepEqual(kinds(ev), ['snare', 'drop', 'stopped', 'battle', 'life']); assert.ok(d.me.field[2]); assert.equal(d.foe.life, RULES.life - 2800);
  d = set(); d.foe.back[1] = spell('deny'); d.foe.hand = [hand('low')]; d.do({ a: 'attack', z: 2 }); d.do({ a: 'answer', z: 0 }); d.do({ a: 'answer', z: 0 }); assert.equal(d.ask.p, 1); assert.deepEqual(kinds(d.do({ a: 'answer', z: 1 })), ['snare', 'drop', 'stopped', 'destroy']); assert.equal(d.me.field[2], null); assert.equal(d.foe.life, RULES.life);
  d = set(); d.do({ a: 'attack', z: 2 }); d.do({ a: 'answer', z: 0 }); d.do({ a: 'answer', z: null }); assert.equal(d.me.field[2], null);
});
test('Curtain of Dusk: an attacker stops, a newcomer keeps silent, and in your own turn it opens the way', () => {
  let d = duel(); d.me.field[2] = mon('big'); d.foe.back[0] = spell('dusk'); d.do({ a: 'attack', z: 2 }); const ev = d.do({ a: 'answer', z: 0 }); assert.deepEqual(kinds(ev), ['snare', 'position']); assert.ok(ev[1].hidden); assert.equal(d.foe.life, RULES.life); const m = d.me.field[2]; assert.ok(m.hidden && m.pos === 'def'); assert.equal(d.canTurn(2), false); d.do({ a: 'finish' }); d.do({ a: 'finish' }); assert.ok(d.canTurn(2), 'in the next turn it may rise again');
  d = duel(); const w = hand('wraithel'); d.me.hand = [w]; d.foe.hand = [hand('low')]; d.foe.back[0] = spell('dusk'); d.do({ a: 'summon', id: w.id }); d.do({ a: 'answer', z: 0 }); assert.equal(d.foe.hand.length, 1, 'no card is lost'); assert.ok(d.me.field.find(Boolean).hidden);
  d = duel(); const c = spell('dusk'); d.me.hand = [c]; d.me.field[0] = mon('low'); d.foe.field[3] = mon('big'); refused(d, { a: 'play', id: c.id, at: 1 }); d.do({ a: 'play', id: c.id, at: 5 }); assert.ok(d.me.field[0].hidden, 'also one of your own');
});
test('Storm Needle takes the card that is laid down in the rival’s turn', () => {
  let d = duel(['Fish', 'Fish']), c = spell('way'); d.me.hand = [c]; d.foe.back[0] = spell('bolt'); d.do({ a: 'play', id: c.id }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'stopped']); assert.equal(d.on(0), false); assert.equal(d.me.grave.at(-1), c);
  d = duel(); c = spell('pit'); d.me.hand = [c]; d.foe.back[0] = spell('bolt'); assert.deepEqual(kinds(d.do({ a: 'set', id: c.id })), ['set', 'ask']); d.do({ a: 'answer', z: 0 }); assert.equal(d.me.back[0], null); assert.equal(d.me.grave.at(-1).kind, 'pit');
  d = duel(); c = spell('burn'); d.me.hand = [c]; d.foe.back[0] = spell('bolt'); assert.ok(!kinds(d.do({ a: 'play', id: c.id })).includes('ask'), 'what does not stay cannot be hit');
});
test('Storm Needle finds nothing where the card it was meant for has just been opened', () => {
  const d = duel(), c = spell('bolt'); d.me.hand = [c, hand('low')]; d.me.back[0] = spell('deny'); d.foe.back[1] = spell('deny'); d.foe.hand = [hand('low')]; d.do({ a: 'play', id: c.id, at: 1 }); d.do({ a: 'answer', z: 1 }); assert.deepEqual(kinds(d.do({ a: 'answer', z: 0 })), ['snare', 'drop', 'stopped']); assert.equal(d.me.grave.at(-1).kind, 'bolt');
});
test('powers are started once a turn, for a price, and hit what was chosen', () => {
  const at = (slug, o) => { const d = duel(o?.styles); d.me.field[0] = mon(slug); d.foe.field[1] = mon('low'); d.foe.field[2] = mon('big'); return d; };
  let d = at('cindermaw'); refused(d, { a: 'power', z: 0, at: 2 }); let ev = d.do({ a: 'power', z: 0, at: 1 }); assert.deepEqual(ev[0], { e: 'effect', p: 0, z: 0, slug: 'cindermaw', main: true }); assert.equal(d.foe.field[1], null); assert.equal(d.canAttack(0), false, 'instead of attacking'); refused(d, { a: 'power', z: 0 });
  d.do({ a: 'finish' }); d.do({ a: 'finish' }); assert.ok(d.canAttack(0)); d.me.field[0].attacked = true; assert.equal(d.canStart(0), false, 'whoever has attacked cannot do something else instead');
  d = at('anubrax'); d.do({ a: 'power', z: 0, at: 1 }); assert.equal(d.me.life, RULES.life - 1000); assert.ok(d.canAttack(0)); d = at('anubrax'); d.me.life = 1000; assert.equal(d.canStart(0), false);
  d = at('thalgrim'); assert.equal(d.canStart(0), false, 'nobody to give up'); d.me.field[3] = mon('low'); refused(d, { a: 'power', z: 0, at: 2 }); refused(d, { a: 'power', z: 0, at: 2, tributes: [0] }); d.do({ a: 'power', z: 0, at: 2, tributes: [3] }); assert.equal(d.foe.field[2], null); assert.equal(d.foe.hand.at(-1).slug, 'big'); assert.equal(d.me.field[3], null);
  d = at('soufflara'); assert.equal(d.canStart(0), false); d.me.hand = [spell('mend'), spell('burn')]; const c = d.me.hand[0]; d.do({ a: 'power', z: 0, id: c.id }); assert.equal(d.foe.life, RULES.life - EFFECTS.soufflara.n); assert.equal(d.me.grave.at(-1), c);
  d = at('kaleida'); d.me.count = 1; assert.equal(d.canStart(0), false); d.me.count = 3; d.do({ a: 'power', z: 0, at: 1 }); assert.equal(d.me.count, 1); assert.equal(d.foe.field[1], null);
  d = at('uppercroc'); d.foe.field[2] = null; d.do({ a: 'power', z: 0 }); d.do({ a: 'attack', z: 0, t: 1 }); assert.ok(d.canAttack(0)); d.do({ a: 'attack', z: 0 }); assert.equal(d.canAttack(0), false);
  d = at('kagerune'); d.do({ a: 'power', z: 0 }); assert.ok(d.me.field[0].hidden); d = at('cindermaw'); d.me.field[0].hidden = true; assert.equal(d.canStart(0), false); d = at('cindermaw'); d.turn = 1; assert.equal(d.canStart(0), false, 'no battle, nothing to do instead of it');
  d = at('vesper'); d.me.hand = [spell('mend')]; d.me.field[4] = mon('low'); refused(d, { a: 'power', z: 0, at: 5 }); d.do({ a: 'power', z: 0, at: 9 }); assert.ok(d.me.field[4].hidden);
  for (const [slug, f] of Object.entries(EFFECTS)) if (f.when === 'main' && all.some((x) => x.slug === slug)) { const e = at(slug, { styles: [f.cost === 'seal' ? 'Myth' : f.cost === 'seed' ? 'Garden' : f.deed === 'gift' ? 'Arcade' : 'Magician', 'Fish'] }); e.me.back[0] = up('way'); if (f.cost === 'seal') e.me.back[1] = up('sign'); if (f.cost === 'seed') e.me.back[1] = { type: 'monster', slug: 'low', id: ++ids, up: true, seed: 1 }; e.me.field[3] = mon('low', { token: true }); e.me.count = 9; if (f.cost === 'part') e.me.field[0].parts = [{ slug: 'low', id: 1 }]; e.me.hand = [spell('mend')]; e.foe.hand = [spell('mend')]; e.foe.back[0] = spell('mend'); e.me.grave = [spell('burn'), hand('low')]; assert.ok(e.canStart(0), slug); ev = e.do({ a: 'power', z: 0, tributes: f.cost === 'give' ? [3] : [] }); assert.ok(f.deed === 'twice' ? e.me.field[0].twice : ev.length > (f.cost === 'rest' ? 1 : f.cost === 'life' ? 2 : 1), slug); }
});
test('a move with a target passes between two devices, others are thrown out', () => {
  for (const m of [{ a: 'power', z: 1, at: 9, id: 4, tributes: [2] }, { a: 'play', id: 3, at: 5 }, { a: 'finish', ids: [3, 4] }, { a: 'answer', z: 1, id: 12 }]) { assert.ok(ACTIONS.has(m.a)); assert.deepEqual(cleanAction(m), m); }
  for (const m of [{ a: 'power', z: 1, at: 10 }, { a: 'play', id: 3, at: '5' }, { a: 'finish', ids: [3, 3] }, { a: 'finish', ids: 3 }]) assert.equal(cleanAction(m), null);
});
test('the computer sees a win made of burning, a summon or a power, and leaves the unknown alone', () => {
  const play = (d) => { for (let i = 0; i < 12 && d.winner === null && d.player === 0; i++) { const f = think(d); f ? f() : d.finish(); } return d.winner; };
  let d;
  d = duel(['Clockwork', 'Fish'], [reply, reply]); d.me.hand = [hand('fusilex')]; d.foe.field[0] = mon('big'); d.foe.life = 300; assert.equal(play(d), 0, 'who burns as he comes is not set');
  d = duel(['Arcade', 'Fish'], [reply, reply]); d.me.field[0] = mon('vectorion'); d.foe.field[0] = mon('big', { plus: 900 }); d.foe.life = 700; assert.equal(play(d), 0);
  d = duel(['Dino', 'Fish'], [reply, reply]); d.me.field[0] = mon('low'); d.me.hand = [hand('low')]; d.foe.life = 3000; assert.equal(play(d), 0, 'a summon and two blows');
  const a = duel(['Dino', 'Fish'], [reply, reply]), b = duel(['Dino', 'Fish'], [reply, reply]); for (const [e, slug] of [[a, 'low'], [b, 'big']]) { e.me.field[0] = mon('low', { id: 1 }); e.foe.field[0] = mon(slug, { id: 2, hidden: true, pos: 'def' }); e.foe.back[0] = { ...spell(slug === 'low' ? 'mirror' : 'burn'), id: 3 }; e.foe.life = 100; } assert.equal(String(think(a)), String(think(b)), 'it does not peep');
});
test('it keeps those open that do something when they come, and gives up one that counts as two', () => {
  const d = duel(['Fish', 'Fish'], [reply, reply]), m = hand('maelstra'); d.me.hand = [m]; d.me.field[0] = mon('cyanelle'); d.me.field[1] = mon('razorfin'); d.foe.field[0] = mon('big', { plus: 500 }); const ev = think(d)(); assert.equal(ev.find((e) => e.e === 'summon')?.hidden, false); assert.equal(d.foe.field[0], null); assert.ok(d.me.field[1], 'one was enough');
});
test('against the Seals it uses what it has: a needle, a gale, a blow at the wall', () => {
  const at = (c) => { const d = duel(['Fish', 'Myth'], [reply, reply]); d.foe.back[2] = up('sign'); d.foe.back[0] = up('way'); d.foe.back[4] = spell('pit'); d.foe.field[1] = mon('low', { pos: 'def' }); d.foe.field[3] = mon('low'); d.me.hand = c ? [c] : []; return d; };
  let d = at(spell('bolt')); think(d)(); assert.equal(d.seals(1), false); d = at(spell('gale')); think(d)(); assert.equal(d.seals(1), false);
  d = at(null); d.me.field[0] = mon('big', { atk: 0, turned: true }); d.minds = [null, null]; d.foe.back[4] = null; const ev = think(d)(); assert.equal(ev.find((e) => e.e === 'battle')?.z, 0); assert.equal(d.foe.field[1], null, 'the defender that keeps them alight, not the other one'); assert.ok(d.foe.field[3]);
});
test('nobody waits to lose: a full hand is played, and against burning Seals everything is tried', () => {
  const run = (d, k) => { for (let i = 0; i < 30 && d.winner === null && d.player === 0; i++) { const f = think(d, k); f ? f() : d.finish(); } return d.side[0]; };
  for (const k of [6, 12, undefined]) { const d = duel(['Fish', 'Fish'], [reply, reply]); d.me.hand = ['revive', 'gale', 'hush', 'deny', 'bolt', 'pit', 'mend', 'mend'].map(spell); d.me.grave = [hand('low')]; d.foe.back[0] = spell('mirror'); d.foe.field[0] = mon('big'); assert.ok(run(d, k).hand.length <= RULES.most - 2, `${k} tricks`); assert.ok(!d.side[0].grave.some((c) => c.own)); }
  const d = duel(['Fish', 'Myth'], [reply, reply]); d.foe.back[2] = up('sign'); d.foe.count = 3; d.foe.field[1] = mon('low', { pos: 'def', guard: 900 }); d.me.field = [mon('low'), mon('low'), mon('low'), mon('low'), mon('low')]; d.me.hand = [hand('big')]; run(d); assert.equal(d.foe.player, undefined); assert.equal(d.side[1].field[1], null, 'the great one comes and breaks the wall');
});
test('it does not always send the weakest first, and never knows what lies face-down', () => {
  const first = new Set(); for (let i = 0; i < 12; i++) { const d = duel(['Fish', 'Fish'], [reply, reply]); d.turn = 3 + 2 * i; d.phase = 'battle'; d.me.field[0] = mon('low'); d.me.field[1] = mon('big'); d.foe.back[0] = spell('mirror'); d.minds = ['ask', 'ask']; const ev = think(d)?.(); first.add(d.me.field[0]?.attacked ? 0 : 1); assert.ok(ev); } assert.equal(first.size, 2);
  const at = (slug) => { const d = duel(['Fish', 'Fish'], [reply, reply]); d.me.life = 1500; d.me.field[0] = mon('low', { id: 1 }); d.foe.field[0] = mon(slug, { id: 2, hidden: true, pos: 'def' }); d.phase = 'battle'; think(d)?.(); return d.phase + d.side[0].field.map((m) => m?.attacked) + d.side[0].life; }; assert.match(at('low'), /true/, 'behind, it dares'); assert.match(at('big'), /true|^battle/);
});
test('whatever takes life says which card it was; the blow itself does not', () => {
  const d = duel(['Fish', 'Fish']), c = spell('burn'); d.me.hand = [c]; assert.deepEqual(d.do({ a: 'play', id: c.id }).at(-1).src, { p: 0, kind: 'burn' }); const s = spell('smite'); d.me.hand = [s]; d.foe.field[0] = mon('low'); assert.deepEqual(d.do({ a: 'play', id: s.id, at: 0 }).find((e) => e.e === 'life').src, { p: 0, kind: 'smite' });
  d.me.field[0] = mon('karnoth'); const ev = d.do({ a: 'attack', z: 0 }).filter((e) => e.e === 'life'); assert.equal(ev[0].src, undefined); assert.ok(ev[0].blow); assert.deepEqual(ev[1].src, { p: 0, slug: 'karnoth' });
});
test('who comes is chosen by whoever owns him, if the screen can ask; otherwise the best comes', () => {
  const at = (choice) => { const d = duel(['Fish', 'Trooper']); d.choice = choice; d.foe.field[0] = mon('salvard'); d.foe.deck = [hand('skirrow'), hand('arcwright'), hand('arcwright'), hand('ordnar'), hand('bastigon')]; d.me.field[0] = mon('big'); return [d, d.do({ a: 'attack', z: 0, t: 0 })]; };
  let [d, ev] = at(false); assert.equal(ev.at(-1).slug, 'ordnar'); assert.equal(d.ask, null);
  [d, ev] = at(true); assert.equal(ev.at(-1).e, 'ask'); assert.equal(d.ask.when, 'pick'); assert.equal(d.ask.p, 1); assert.deepEqual(d.ask.ids.map((i) => d.foe.deck.find((c) => c.id === i).slug), ['ordnar', 'arcwright', 'skirrow']); refused(d, { a: 'answer', z: null }); refused(d, { a: 'answer', z: null, id: 1 }); refused(d, { a: 'finish' });
  const m = cleanAction({ a: 'answer', z: null, id: d.ask.ids[2] }); assert.deepEqual(kinds(d.do(m)), ['rise']); assert.equal(d.foe.field.find(Boolean).slug, 'skirrow'); assert.equal(d.ask, null); d.do({ a: 'finish' });
});
test('the cheap bounce reaches only 2000 ATK; Starship rests rather than chase small prey; only the strongest tries what is hidden', () => {
  let d = duel(['Topology', 'Fish']), m = hand('sellaphyr'); d.me.hand = [m]; d.foe.field[0] = mon('big'); d.do({ a: 'summon', id: m.id }); assert.ok(d.foe.field[0]); d = duel(['Topology', 'Fish']); m = hand('sellaphyr'); d.me.hand = [m]; d.foe.field[0] = mon('low'); d.do({ a: 'summon', id: m.id }); assert.equal(d.foe.field[0], null);
  d = duel(['Starship', 'Fish'], [reply, reply]); d.me.back[0] = up('way'); d.me.field[0] = mon('big'); d.foe.field[0] = mon('low', { plus: -900, pos: 'def' }); d.phase = 'battle'; assert.equal(think(d), null);
  d = duel(['Fish', 'Fish'], [reply, reply]); d.me.field[0] = mon('low', { plus: 300 }); d.me.field[1] = mon('big'); d.foe.field[0] = mon('low', { hidden: true, pos: 'def', guard: 900 }); d.phase = 'battle'; think(d)(); assert.ok(d.me.field[1].attacked); assert.ok(!d.me.field[0].attacked);
});

test('the computer looks at the effect of a small one too, and nobody waits in its hand forever', () => {
  const small = (slug) => [slug, { slug, level: 4, atk: 1500, defense: 1200 }], came = (l) => { const d = duel(['Fish', 'Fish'], [reply, reply]); d.cards = { ...d.cards, ...Object.fromEntries(['joystrix', 'low'].map(small)), better: { slug: 'better', level: 4, atk: 1700, defense: 1200 } }; d.me.hand = l.map(hand); think(d)(); return d.me.field.find(Boolean).slug; };
  assert.equal(EFFECTS.joystrix.deed, 'draw'); assert.equal(came(['better', 'joystrix']), 'joystrix', 'a card is worth more than 200 ATK'); assert.equal(came(['low', 'better']), 'better'); assert.equal(came(['low', 'low', 'better']), 'low', 'who has waited longest');
});
test('no extra card for an empty table while its owner leads on life or the deck runs short', () => {
  const draws = (o = {}) => { const d = duel(); d.me.field[0] = mon('low'); Object.assign(d.foe, { life: o.life ?? 5000 }); d.me.life = 5000; d.foe.deck.length = o.left ?? 20; return d.do({ a: 'finish' }).filter((e) => e.e === 'draw').length; };
  assert.equal(draws(), 2, 'level on life'); assert.equal(draws({ life: 3000 }), 2); assert.equal(draws({ life: 5100 }), 1, 'the leader needs no help'); assert.equal(draws({ left: RULES.spare + 1 }), 2); assert.equal(draws({ left: RULES.spare }), 1, 'after the usual card fewer than ten are left');
});
test('what is made of a monster that has attacked this turn winds up no more, nor does it fire', () => {
  const end = (tired, hit) => { const d = duel(['Clockwork', 'Fish'], [reply, reply]), c = hand('big'); d.me.back[0] = { ...spell('way'), up: true }; assert.ok(d.on(0)); d.foe.life = 8000; d.me.hand = [c]; d.me.field[0] = mon('low'); d.me.field[1] = mon('low'); if (hit) d.attack(0, null); d.summon(c.id, { tributes: [0, 1] }); const z = d.me.field.findIndex((m) => m?.slug === 'big'); assert.equal(!!d.me.field[z].tired, tired); assert.equal(d.canAttack(z), !hit); d.finish(); assert.equal(d.foe.field[z].notch ?? 0, tired ? 0 : 1); d.finish(); assert.ok(!d.me.field[z].tired, 'a new turn'); };
  end(true, true); end(false, false);
});
test('new moments: from the bench, given up for a giant, withstanding, and who drops in', () => {
  const s = duel(['Sports', 'Fish'], [reply, reply]); s.me.back[0] = up('way'); s.me.field[0] = mon('volanta', { attacked: true }); s.me.field[1] = mon('volanta', { attacked: true }); s.me.deck = [hand('helikar'), hand('low'), hand('fairquill')]; s.finish(); assert.deepEqual(s.foe.hand.map((c) => c.slug), ['low']); assert.equal(s.foe.field[1].plus, STYLES.Sports.n + EFFECTS.fairquill.n);
  const g = duel(['Dragon', 'Fish'], [reply, reply]), c = hand('cindermaw'), e = hand('shenlao'); g.me.back[0] = up('way'); g.me.hand = [c]; g.me.field[0] = mon('scorvane'); g.me.field[1] = mon('low'); g.do({ a: 'summon', id: c.id, tributes: [0, 1] }); assert.equal(g.me.field.find(Boolean).plus, EFFECTS.scorvane.n); g.me.summoned = false; g.me.hand = [e]; g.me.field = [mon('scorvane'), null, null, null, null]; g.do({ a: 'summon', id: e.id, tributes: [0] }); assert.equal(g.me.field.find(Boolean).plus, 0, 'only a giant');
  const w = duel(['Fish', 'Myth'], [reply, reply]); w.foe.back[1] = up('sign'); w.me.field[0] = mon('low'); w.foe.field[0] = mon('tholodon', { pos: 'def' }); w.foe.count = STYLES.Myth.sign.n - 1; w.do({ a: 'attack', z: 0, t: 0 }); assert.equal(w.winner, 1, 'the last seal'); const o = duel(['Fish', 'Myth'], [reply, reply]); o.me.field[0] = mon('low'); o.foe.field[0] = mon('tholodon', { pos: 'def' }); o.do({ a: 'attack', z: 0, t: 0 }); assert.equal(o.foe.count, 0, 'without the Seals on the table nothing lights up');
  const t = duel(['Fish', 'Trooper'], [reply, reply]); t.foe.back[0] = up('way'); t.foe.field[0] = mon('vexillor'); t.foe.field[1] = mon('low'); t.me.field[0] = mon('big'); t.foe.deck = [hand('ordnar'), hand('low')]; t.do({ a: 'attack', z: 0, t: 1 }); assert.equal(t.foe.field.find((m) => m?.slug === 'ordnar').plus, EFFECTS.vexillor.n);
});
test('strings, springs and lives: two are turned and weakened, another is wound, the great clock strikes twice, a life goes on', () => {
  const p = duel(['Puppet', 'Fish']); p.me.back[0] = up('way'); p.foe.field[0] = mon('low'); p.foe.field[1] = mon('big'); p.foe.field[2] = mon('low'); p.do({ a: 'pull', t: 0 }); refused(p, { a: 'pull', t: 1 }); p.me.field[0] = mon('kernelith'); p.me.field[1] = mon('gantodile'); refused(p, { a: 'pull', t: 0 }); p.do({ a: 'pull', t: 1 }); assert.equal(p.foe.field[1].plus, -EFFECTS.gantodile.n); assert.equal(p.foe.field[1].pos, 'def'); refused(p, { a: 'pull', t: 2 }); p.finish(); p.finish(); assert.ok(p.canPull(0));
  const c = duel(['Clockwork', 'Fish'], [reply, reply]); c.me.back[0] = up('way'); c.me.field[0] = mon('campanorex', { notch: 3 }); c.me.field[1] = mon('pendulux'); c.foe.life = 99999; c.do({ a: 'attack', z: 0 }); assert.ok(c.canAttack(0)); c.do({ a: 'attack', z: 0 }); assert.equal(c.canAttack(0), false); c.finish(); assert.equal(c.foe.field[0].notch, undefined); c.finish(); assert.equal(c.me.field[0].notch, 1, 'wound by the other');
  const x = duel(['Pixel', 'Fish'], [reply, reply]); x.me.back[0] = up('way'); x.me.field[0] = mon('draxelor'); x.me.field[1] = mon('gelbit'); x.do({ a: 'power', z: 0, at: 6 }); assert.equal(x.me.field[1].lives, 2); x.me.field[2] = mon('voxalier'); x.foe.field[0] = mon('low'); x.do({ a: 'attack', z: 2, t: 0 }); assert.equal(x.me.field[2].lives, 2);
  x.me.field = [mon('pinxel', { lives: 0 }), mon('gelbit'), null, null, null]; x.foe.field[0] = mon('big'); x.do({ a: 'attack', z: 0, t: 0 }); assert.equal(x.me.field[0], null); assert.equal(x.me.field[1].lives, 2);
});
test('Garden: who falls lies behind as a seed, sleeps two turns and grows back; cards that clear the row reach it', () => {
  const plant = (slug) => { const d = duel(['Fish', 'Garden'], [reply, reply]); d.foe.back[0] = up('way'); d.foe.field[0] = mon(slug); d.me.field[0] = mon('big'); d.do({ a: 'attack', z: 0, t: 0 }); return d; }, d = plant('girasolde'), at = (x) => x.side[1].back.find((b) => b?.seed !== undefined);
  assert.equal(at(d).seed, STYLES.Garden.n); assert.equal(at(d).slug, 'girasolde'); assert.ok(!d.foe.grave.some((c) => c.slug === 'girasolde')); d.finish(); assert.equal(at(d).seed, 1); d.finish(); const ev = d.finish(), m = d.me.field.find(Boolean); assert.equal(at(d), undefined); assert.equal(m.slug, 'girasolde'); assert.equal(m.plus, EFFECTS.girasolde.n); assert.ok(d.canAttack(d.me.field.indexOf(m))); assert.ok(ev.some((e) => e.e === 'rise' && e.from === 'seed'));
  const g = plant('amanitor'), c = spell('gale'); g.me.hand = [c]; g.do({ a: 'play', id: c.id }); assert.equal(at(g), undefined); assert.deepEqual(g.foe.grave.filter((x) => x.slug === 'amanitor').map((x) => x.seed), [undefined]); const full = duel(['Fish', 'Garden'], [reply, reply]); full.foe.back = [up('way'), ...['pit', 'pit', 'pit', 'pit'].map(spell)]; full.foe.field[0] = mon('low'); full.me.field[0] = mon('big'); full.minds = ['ask', () => null]; full.do({ a: 'attack', z: 0, t: 0 }); assert.equal(full.foe.grave.length, 1, 'without a place it simply falls');
  const s = plant('amanitor'), h = spell('sign'); s.finish(); s.me.hand = [h]; s.do({ a: 'play', id: h.id }); assert.ok(s.me.field.some((x) => x?.slug === 'amanitor')); assert.equal(at(s), undefined); const b = duel(['Garden', 'Fish'], [reply, reply]), k = hand('bambusar'); b.me.back[0] = up('way'); b.me.field[0] = mon('low'); b.me.hand = [k]; b.do({ a: 'summon', id: k.id, tributes: [0] }); assert.equal(b.me.back.filter((x) => x?.seed).length, 1);
});
test('Tech: once a turn a small machine snaps onto another; what hangs on it falls with it, and can be thrown off', () => {
  const at = (...l) => { const d = duel(['Tech', 'Fish'], [reply, reply]); d.me.back[0] = up('way'); d.me.hand = l.map(hand); d.me.field[1] = mon('repulsar'); return d; }, d = at('lodegar', 'palmagon', 'polarion'), [a, b, c] = d.me.hand, base = d.atk(0, d.me.field[1]), { atk, defense } = d.info(a);
  refused(d, { a: 'dock', id: c.id, z: 1 }); refused(d, { a: 'dock', id: a.id, z: 0 }); refused(d, { a: 'dock', id: a.id }); assert.deepEqual(cleanAction({ a: 'dock', id: a.id, z: 1 }), { a: 'dock', id: a.id, z: 1 });
  d.do({ a: 'dock', id: a.id, z: 1 }); const m = d.me.field[1]; assert.ok(Math.abs(d.atk(0, m) - base - atk / 2 - EFFECTS.lodegar.n) <= 50); assert.ok(Math.abs(m.guard - defense / 2) <= 50); refused(d, { a: 'dock', id: b.id, z: 1 }); assert.equal(d.me.summoned, false, 'beside the summon');
  d.finish(); d.finish(); d.foe.field[2] = mon('low', { pos: 'def' }); d.do({ a: 'dock', id: b.id, z: 1 }); assert.equal(d.foe.field[2].pos, 'atk', 'pulled out'); d.do({ a: 'power', z: 1, at: 2 }); assert.equal(d.foe.field[2], null); assert.deepEqual(m.parts.map((x) => x.id), [a.id]); assert.equal(d.me.grave.at(-1).id, b.id);
  const n = d.me.grave.length; d.destroy(0, 1, 'spell'); assert.deepEqual(d.me.grave.slice(n).map((x) => x.slug), ['lodegar', 'repulsar']); const e = at('lodegar'), k = e.me.hand[0]; e.do({ a: 'dock', id: k.id, z: 1 }); e.bounce(0, 1); assert.deepEqual(e.me.hand.map((x) => x.slug), ['repulsar']); assert.equal(e.me.grave.at(-1).id, k.id); e.me.back[0] = null; assert.equal(e.docks().length, 0);
});
test('Bird: after the blow it takes off, nothing reaches it, and it comes back at the start of its next turn', () => {
  const d = duel(['Bird', 'Fish'], [reply, reply]); d.me.field[1] = mon('kondorath', { plus: 700 }); d.me.field[2] = mon('low'); d.foe.back[3] = spell('mirror'); d.foe.minds = null; d.minds = [reply, () => null]; const id = d.me.field[1].id; d.do({ a: 'attack', z: 1 }); const life = d.foe.life;
  assert.ok(d.canStart(1), 'also after an attack'); const ev = d.do({ a: 'power', z: 1 }); assert.ok(ev.some((e) => e.e === 'soar')); assert.equal(d.me.field[1], null); assert.deepEqual(JSON.parse(JSON.stringify(d.me.sky)).map((x) => x.m.id), [id]); assert.equal(d.foe.life, life);
  d.finish(); d.me.field[0] = mon('big'); assert.equal(d.direct(0), false, 'the other still stands in the way'); const back = d.finish(); assert.equal(back.findIndex((e) => e.e === 'alight') < back.findIndex((e) => e.e === 'draw'), true); const m = d.me.field[1]; assert.equal(m.id, id); assert.equal(m.plus, 700, 'its strength stays'); assert.ok(d.canAttack(1)); assert.equal(d.foe.back[3], null, 'a card behind the rival went with it'); assert.deepEqual(d.me.sky, []);
  d.do({ a: 'power', z: 1 }); d.me.field = [mon('low'), mon('low'), mon('low'), mon('low'), mon('low')]; d.finish(); d.finish(); assert.equal(d.me.sky.length, 1, 'no place: it stays up'); d.me.field[4] = null; d.finish(); d.finish(); assert.equal(d.me.field[4].id, id, 'any free place will do');
});
test('Starship: whom it aims at is destroyed when its next turn begins, if he still stands open, even without the ship', () => {
  const at = () => { const d = duel(['Starship', 'Fish'], [reply, reply]); d.me.field[1] = mon('tridorne'); d.me.field[2] = mon('corvantis'); d.foe.field[3] = mon('big'); d.foe.field[0] = mon('low', { hidden: true, pos: 'def' }); refused(d, { a: 'power', z: 1, at: 0 }); d.do({ a: 'power', z: 1, at: 3 }); return d; };
  let d = at(); assert.equal(d.canAttack(1), false, 'instead of attacking'); assert.equal(d.canStart(2), false, 'nobody else is left to aim at'); assert.ok(d.foe.field[3]); d.finish(); assert.ok(d.me.field[3], 'a whole turn to do something about it'); d.foe.field[1] = null; let ev = d.finish(); assert.equal(d.foe.field[3], null); assert.equal(ev.find((e) => e.e === 'shot').z, null); assert.deepEqual(d.me.aims, []);
  d = at(); d.finish(); const c = hand('low'); d.me.field[3] = null; d.me.field[4] = mon('big'); ev = d.finish(); assert.ok(d.foe.field[4], 'another one in his place is not meant'); assert.ok(!ev.some((e) => e.e === 'shot')); d = at(); d.finish(); d.me.field[3].hidden = true; d.finish(); assert.ok(d.foe.field[3], 'nor one that has gone into hiding'); assert.ok(c);
});
test('Topology: whoever stands across from a knot cannot attack, as long as it lies open; the computer ties up the strongest', () => {
  const d = duel(['Fish', 'Topology'], [reply, reply]); d.me.field[1] = mon('big'); d.me.field[2] = mon('low'); d.foe.field[3] = mon('strophane', { plus: 500 }); assert.equal(d.canAttack(1), false); assert.ok(d.canAttack(2)); refused(d, { a: 'attack', z: 1, t: 3 }); d.foe.field[3].hidden = true; assert.ok(d.canAttack(1)); d.foe.field[3].hidden = false; d.foe.field[0] = d.foe.field[3]; d.foe.field[3] = null; assert.ok(d.canAttack(1));
  const t = duel(['Topology', 'Fish'], [reply, reply]); t.me.hand = [hand('strophane')]; t.foe.field[0] = mon('big'); t.foe.field[3] = mon('low', { plus: -400 }); for (let i = 0; i < 5 && !t.me.field.some(Boolean); i++) think(t)?.(); assert.equal(t.me.field[4]?.slug, 'strophane');
});
test('Dragon: a rider and his own dragon become one, and whatever brings it down, he lands on his feet', () => {
  const d = duel(['Dragon', 'Fish'], [reply, reply]), f = { id: 7001, type: 'monster', slug: 'kaishenar', extra: true }; d.me.extra = [f]; d.me.field[0] = mon('rimelda'); d.me.field[1] = mon('shenlao'); assert.equal(d.canFuse(f), false, 'not his own'); d.me.field[3] = mon('kaivorn', { hidden: true }); assert.equal(d.canFuse(f), false); d.me.field[3].hidden = false; d.me.field[4] = mon('kaivorn', { attacked: true }); assert.deepEqual(d.couple(f), [3, 1]);
  refused(d, { a: 'fuse', id: f.id, tributes: [0, 1] }); refused(d, { a: 'fuse', id: f.id, tributes: [3, 4] }); const rider = d.me.field[3].id; d.do({ a: 'fuse', id: f.id, tributes: [3, 1], to: 3 }); assert.equal(d.me.field[3].slug, 'kaishenar'); assert.equal(d.me.field[1], null); assert.ok(d.canAttack(3)); assert.equal(d.me.grave.length, 2);
  d.finish(); const c = spell('smite'); d.me.hand = [c]; const ev = d.do({ a: 'play', id: c.id, at: 3 }); assert.deepEqual(kinds(ev).slice(-3), ['destroy', 'effect', 'rise']); assert.deepEqual([d.foe.field[3].slug, d.foe.field[3].id, d.foe.field[3].pos], ['kaivorn', rider, 'def']); assert.deepEqual(d.foe.grave.map((x) => x.slug).sort(), ['kaishenar', 'shenlao']);
  const b = duel(['Dragon', 'Fish'], [reply, reply]); b.me.field[1] = mon('glacendra', { plus: -2000 }); b.me.grave = [hand('rimelda'), hand('frostvane')]; b.foe.field[2] = mon('big'); b.do({ a: 'attack', z: 1, t: 2 }); assert.equal(b.me.field[1].slug, 'rimelda'); assert.ok(!b.canAttack(1)); // in battle too
  const t = duel(['Dragon', 'Fish'], [reply, reply]); t.me.extra = [f]; t.me.field[0] = mon('kaivorn'); t.me.field[1] = mon('shenlao'); t.foe.field[2] = mon('low', { plus: 1050 }); think(t)?.(); assert.ok(t.me.field.some((m) => m?.slug === 'kaishenar'), 'the computer joins them when only the one gets through');
});
test('Sports: each turn three different players are on offer; one is taken, the others go under the deck', () => {
  const at = (mind) => { const d = duel(['Fish', 'Sports'], [reply, mind]); d.choice = true; d.foe.deck = [spell('mend'), hand('kickstar'), hand('kickstar'), hand('overtime'), hand('hardknock'), hand('quickstep')]; return [d, d.finish()]; };
  let [d, ev] = at('ask'); assert.deepEqual([ev.at(-1).e, d.ask.when, d.ask.p], ['ask', 'draft', 1]); assert.equal(d.me.hand.length, 0, 'instead of the card that is drawn'); const n = d.me.deck.length, [a, b, c] = d.ask.ids; assert.deepEqual(d.ask.ids.map((i) => d.me.deck.find((x) => x.id === i).slug), ['kickstar', 'overtime', 'hardknock']);
  refused(d, { a: 'finish' }); refused(d, { a: 'answer', z: null }); refused(d, { a: 'answer', z: null, id: d.me.deck[0].id }); ev = d.do({ a: 'answer', z: null, id: b, p: 1 }); assert.deepEqual(kinds(ev), ['draw']); assert.deepEqual(d.me.hand.map((x) => x.slug), ['overtime']); assert.equal(d.me.deck.length, n - 1); assert.deepEqual(d.me.deck.slice(-2).map((x) => x.id), [a, c]); assert.equal(d.ask, null); d.do({ a: 'finish' });
  [d, ev] = at(reply); assert.equal(ev.at(-1).draft, true); assert.equal(d.ask, null); assert.equal(d.me.hand[0].slug, 'hardknock', 'the computer takes one it can bring at once');
});

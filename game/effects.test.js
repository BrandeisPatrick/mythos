import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { Duel, buildDeck, think, RULES } from './rules.js';
import { all as playing, old, guests } from './cast.js';
import { EFFECTS, DO, effectText, effectSign } from './effects.js';

const all = [...playing, ...guests, ...old], by = Object.fromEntries(all.map((c) => [c.slug, c]));
const plain = [{ slug: 'small', level: 4, atk: 1800, defense: 1300 }, { slug: 'weak', level: 4, atk: 1000, defense: 900 }, { slug: 'boss', level: 8, atk: 2900, defense: 2300 }], cards = [...plain, ...all];
let n = 5000;
const mon = (slug, o = {}) => ({ id: ++n, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, ...o }), hand = (slug) => ({ id: ++n, type: 'monster', slug }), card = (kind, o = {}) => ({ id: ++n, type: 'spell', kind, ...o });
function duel() { const d = new Duel(cards, buildDeck(plain), buildDeck(plain), 3); d.begin(); d.turn = 3; d.me.hand = []; d.foe.hand = []; return d; }
const kinds = (l) => l.map((e) => e.e);

test('every effect belongs to a monster that exists, has a deed, a sentence and a sign', () => {
  const planned = new Set([...fs.readFileSync(new URL('../blender/BRIEFS.md', import.meta.url), 'utf8').matchAll(/^- \*\*(\w+)\*\*/gm)].map((m) => m[1])); // written down, on the way
  for (const [slug, f] of Object.entries(EFFECTS)) {
    assert.ok(by[slug] || planned.has(slug), slug); assert.ok(['come', 'flip', 'win', 'hurt', 'fall', 'gone', 'back', 'bench', 'dock', 'sprout', 'stack', 'given', 'leave', 'hold', 'turn', 'stand', 'main'].includes(f.when), slug); assert.equal(f.when === 'main' || by[slug]?.role === 'form', ['card', 'life', 'give', 'rest', 'rune', 'seal', 'seed', 'part', 'free'].includes(f.cost) || by[slug]?.role === 'form', slug); // a form may have its price
    assert.ok(f.when === 'stand' ? ['aura', 'dread', 'hard', 'pierce', 'double', 'lord', 'toll', 'gear', 'slip', 'embalm', 'muster', 'snip', 'strings', 'chime', 'face'].includes(f.deed) : DO[f.deed], slug); assert.match(effectText(slug), /^[A-Z].*[a-zK]\.$/); assert.ok(effectSign(slug).line, slug);
    assert.doesNotMatch(effectText(slug) + effectSign(slug).line, /undefined|NaN/);
  }
  assert.equal(effectText('small'), ''); assert.equal(effectSign('small'), null);
});
test('summoned face-up it acts, set it stays silent', () => {
  const d = duel(), a = hand('wraithel'); d.foe.hand = [hand('small'), hand('weak')]; d.me.hand = [a];
  const e = d.summon(a.id); assert.deepEqual(kinds(e), ['summon', 'effect', 'drop']); assert.equal(d.foe.hand.length, 1); assert.equal(d.foe.grave.length, 1);
  const f = duel(), b = hand('wraithel'); f.foe.hand = [hand('small')]; f.me.hand = [b]; assert.deepEqual(kinds(f.summon(b.id, { hidden: true })), ['summon']); assert.equal(f.foe.hand.length, 1);
});
test('an effect without anything to do is not announced', () => {
  const d = duel(), a = hand('wraithel'); d.me.hand = [a]; assert.deepEqual(kinds(d.summon(a.id)), ['summon']);
});
test('a trap that destroys the newcomer comes before its effect', () => {
  const d = duel(), a = hand('razorfin'), w = hand('wraithel'); d.foe.hand = [hand('small')]; d.me.hand = [w]; d.foe.back[0] = card('pit', { turn: 1 });
  const e = d.summon(w.id); assert.ok(kinds(e).includes('snare')); assert.ok(!kinds(e).includes('effect')); assert.equal(d.foe.hand.length, 1); assert.ok(a);
});
test('turned over by an attack: the flytrap takes the strongest within reach', () => {
  const d = duel(); d.me.field[0] = mon('small'); d.me.field[1] = mon('weak'); d.foe.field[2] = mon('snaptrix', { pos: 'def', hidden: true });
  const e = d.attack(0, 2); assert.ok(kinds(e).includes('effect')); assert.equal(d.me.field[0], null); assert.ok(d.me.field[1]); assert.ok(d.foe.field[2]);
});
test('a tough one survives one lost battle each turn, not two; the life is lost all the same', () => {
  const d = duel(); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = mon('amphorax', { plus: 0 });
  const life = d.foe.life; d.attack(0, 0); assert.ok(d.foe.field[0]); assert.equal(d.foe.life, life - (2900 - d.atk(1, d.foe.field[0])));
  d.attack(1, 0); assert.equal(d.foe.field[0], null);
});
test('piercing goes through a defender', () => {
  const d = duel(); d.me.field[0] = mon('mammorth'); d.foe.field[0] = mon('weak', { pos: 'def' }); const life = d.foe.life, A = d.atk(0, d.me.field[0]);
  d.attack(0, 0); assert.equal(d.foe.life, life - (A - 900));
});
test('what servants bring: they are called, made stronger, and mourned', () => {
  const dust = { slug: 'bonelet', deck: 'Undead', role: 'token', level: 1, atk: 400, defense: 500 }, yard = () => { const d = duel(); d.cards.bonelet = dust; d.side[0].style = d.side[1].style = 'Undead'; return d; }, imp = (o) => mon('bonelet', { token: true, pos: 'def', ...o });
  let d = yard(), a = hand('mortiva'); d.me.hand = [a]; d.me.field[0] = mon('weak'); assert.deepEqual(kinds(d.summon(a.id, { tributes: [0] })), ['destroy', 'summon', 'effect', 'summon', 'summon']); assert.equal(d.me.field.filter((m) => m?.token).length, 2);
  d = yard(); a = hand('mortiva'); d.me.hand = [a]; d.me.field = [0, 1, 2, 3, 4].map(() => mon('weak')); d.summon(a.id, { tributes: [0] }); assert.ok(d.me.field.every((m) => !m.token), 'there is no room');
  d = yard(); d.me.field[0] = mon('cairnhound'); d.me.field[1] = imp(); d.me.field[2] = mon('weak'); assert.deepEqual([1, 2, 0].map((z) => d.atk(0, d.me.field[z])), [400 + EFFECTS.cairnhound.n, 1000, by.cairnhound.atk]); d.me.field[0].hidden = true; assert.equal(d.atk(0, d.me.field[1]), 400);
  d = yard(); d.me.field[0] = mon('boss'); d.me.field[1] = mon('boss'); d.foe.field[0] = imp(); d.foe.field[1] = mon('weak', { pos: 'def' }); d.foe.field[2] = mon('knellis'); d.attack(0, 0); assert.equal(d.me.life, RULES.life - EFFECTS.knellis.n); d.attack(1, 1); assert.equal(d.me.life, RULES.life - EFFECTS.knellis.n, 'only for a servant');
  const f = yard(); f.me.field[0] = imp(); f.me.field[1] = mon('knellis'); f.me.hand = [a = hand('mortiva')]; f.summon(a.id, { tributes: [0] }); assert.equal(f.foe.life, RULES.life, 'not for one that is given up');
  assert.equal(effectText('mortiva'), 'When you summon it: 2 servants rise on your side.'); assert.equal(effectSign('necrolance').line, '"+1 servant"');
});
test('the computer can weigh every power that is started, whichever deed it has', () => {
  const was = { ...EFFECTS.drakhavn }; let used = 0;
  for (const deed of Object.keys(DO)) for (const cost of ['life', 'rest', 'card', 'give']) {
    Object.assign(EFFECTS.drakhavn, { when: 'main', deed, n: deed === 'token' || deed === 'draw' ? 1 : 1500, cost, pay: cost === 'life' ? 500 : 0 }); const d = duel(); d.side[0].style = 'Undead'; d.minds = [() => null, () => null];
    d.me.hand = [hand('boss')]; d.me.grave = [hand('weak')]; d.foe.hand = [hand('small')]; d.me.field[0] = mon('drakhavn'); d.me.field[1] = mon('weak'); d.foe.field[0] = mon('small'); d.foe.field[1] = mon('weak', { hidden: true, pos: 'def' }); d.foe.back[0] = card('pit');
    for (let i = 0; i < 12 && d.player === 0 && d.winner === null; i++) { const f = think(d), ev = f ? f() : d.finish(); used += ev.some?.((e) => e.main) ?? 0; }
  }
  Object.assign(EFFECTS.drakhavn, was); assert.ok(used > 10, `${used} times`);
});
test('aura and dread reach the others only while the monster lies open', () => {
  const d = duel(), a = mon('small'), m = mon('maridelle'), t = mon('tyrannode', { hidden: true, pos: 'def' }); d.me.field[0] = a; d.me.field[1] = m; d.foe.field[0] = t;
  assert.equal(d.atk(0, a), 2000); assert.equal(d.atk(0, m), by.maridelle.atk); t.hidden = false; assert.equal(d.atk(0, a), 1800); assert.equal(d.atk(0, m), by.maridelle.atk - 200);
});
test('who falls may take the winner along or call for help from the deck', () => {
  const d = duel(); d.me.field[0] = mon('boss'); d.foe.field[0] = mon('kaleida'); EFFECTS.kaleida.was = EFFECTS.kaleida.deed;
  const k = { ...EFFECTS.kaleida }; Object.assign(EFFECTS.kaleida, { when: 'fall', deed: 'avenge', n: 0 }); d.attack(0, 0); Object.assign(EFFECTS.kaleida, k); assert.equal(d.me.field[0], null); assert.equal(d.foe.field[0], null);
  const f = duel(); f.me.field[0] = mon('boss'); f.foe.field[0] = mon('salvard'); f.foe.deck.push(hand('weak')); const e = f.attack(0, 0); assert.ok(kinds(e).includes('rise')); assert.equal(f.foe.field.filter(Boolean).length, 1);
});
test('the first damage of an attack is enough to win: nothing happens after the end', () => {
  const d = duel(); d.me.field[0] = mon('glitchara'); d.foe.hand = [hand('small')]; d.foe.life = 100; const e = d.attack(0, null); assert.equal(d.winner, 0); assert.equal(e.at(-1).e, 'win'); assert.equal(d.foe.hand.length, 1);
});
test('no effect ever empties a deck', () => { const d = duel(); d.me.deck.length = 1; assert.deepEqual(DO.draw(d, 0, 2), []); assert.equal(d.me.deck.length, 1); });
test('no card appears or gets lost in 60 duels with every deck', () => {
  const decks = [...new Set(all.map((c) => c.deck))].filter((x) => all.filter((c) => c.deck === x).length > 4 && !['Racer', 'Band', 'Western'].includes(x));
  for (let i = 0; i < 60; i++) {
    const [A, B] = [decks[i % decks.length], decks[(i * 5 + 3) % decks.length]], d = new Duel(all, buildDeck(all.filter((c) => c.deck === A), A), buildDeck(all.filter((c) => c.deck === B), B), i + 1, [A, B]);
    const count = () => d.side.reduce((q, x) => q + x.deck.length + x.hand.length + x.grave.length + x.field.filter(Boolean).length + x.back.filter(Boolean).length, 0), was = count(); d.begin();
    for (let k = 0; d.winner === null && d.turn < 120 && k < 3000; k++) { if (!think(d)) d.finish(); assert.ok(d.side.every((x) => new Set([...x.deck, ...x.hand, ...x.grave, ...x.field.filter(Boolean), ...x.back.filter(Boolean)].map((c) => c.id)).size === x.deck.length + x.hand.length + x.grave.length + x.field.filter(Boolean).length + x.back.filter(Boolean).length)); }
    assert.equal(count(), was, `${A} ${B}`); assert.ok(RULES.life);
  }
});

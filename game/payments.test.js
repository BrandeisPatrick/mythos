// Play both seats from a real deal. Every move goes through the same checks as a friend's move.
import test from 'node:test';
import assert from 'node:assert/strict';
import { all, whole } from './cast.js';
import { Duel, LOOPS, RULES, buildDeck, knit } from './rules.js';
import { cleanAction, replay } from './net.js';

const cards = all.filter((c) => c.web).map(knit);
function deck(name) {
  const l = cards.filter((c) => c.deck === name).sort((a, b) => a.level - b.level);
  return buildDeck([...l.filter((c) => !c.extra && c.role !== 'token' && c.role !== 'form'), ...l.filter((c) => c.extra)], name);
}
function deal(p, name, other, seeds) {
  const names = p ? [other, name] : [name, other], [a, b] = names.map(deck), moves = [[], []];
  const open = () => {
    const d = new Duel(cards, a, b, seeds[p], names);
    d.minds = ['ask', 'ask']; d.choice = true; d.begin(); return d;
  };
  const d = open();
  function move(action) {
    const m = cleanAction(action), who = d.ask?.p ?? d.player;
    assert.deepEqual(m, action);
    d.do({ ...m, p: who });
    moves[who].push([m, d.check()]);
  }
  function refuse(action) {
    const was = d.check();
    assert.deepEqual(cleanAction(action), action);
    assert.throws(() => d.do({ ...action, p }));
    assert.equal(d.check(), was);
  }
  function verify() {
    const twin = open();
    assert.ok(replay(twin, moves));
    assert.equal(twin.check(), d.check());
    assert.ok(whole(d, a.length + b.length));
  }
  const pass = () => {
    const over = d.me.hand.length - RULES.most;
    move(over > 0 ? { a: 'finish', ids: d.me.hand.slice(-over).map((c) => c.id) } : { a: 'finish' });
  };
  const spell = (kind) => d.me.hand.find((c) => c.kind === kind)?.id;
  const monster = (slug) => d.me.hand.find((c) => c.slug && (!slug || c.slug === slug))?.id;
  return { d, move, pass, spell, monster, refuse, verify };
}

for (const p of [0, 1]) {
  test(`Tech seat ${p}: a machine turned face-down by Dusk keeps its part but cannot take the last one`, () => {
    const { d, move, pass, spell, monster, refuse, verify } = deal(p, 'Tech', 'Fish', [61, 31]);
    if (p) pass();
    move({ a: 'summon', id: monster(), to: 0 }); move({ a: 'dock', id: monster(), z: 0 }); pass();
    move({ a: 'play', id: spell('dusk'), at: 0 }); pass();
    move({ a: 'summon', id: monster(), to: 1 }); move({ a: 'dock', id: monster(), z: 1 }); pass(); pass();
    const [x] = d.hails(), [hidden, open] = d.me.field, id = x.of[1].id;
    assert.ok(hidden.hidden && hidden.parts.length === 1 && !d.snaps(0));
    assert.ok(!open.hidden && open.parts.length === 1 && d.snaps(1));
    assert.deepEqual(x.of, [{ z: 1 }, { id }]);
    assert.equal(d.trade(x.card, x.of, { z: 0 }), null);
    const call = { a: 'call', as: x.card.id, tributes: [1], ids: [id] };
    refuse({ ...call, tributes: [0] });
    refuse({ ...call, tributes: [1, 0] });
    const other = d.me.hand.find((c) => c.slug && c.id !== id);
    refuse({ ...call, ids: [other.id, id] });
    assert.deepEqual(d.trade(x.card, x.of, { id: other.id }), [{ z: 1 }, { id: other.id }]);
    move({ ...call, ids: [other.id] });
    assert.equal(d.me.field[1].slug, 'polarion');
    assert.deepEqual(d.me.field[1].parts.map((c) => c.id).sort(), [open.id, open.parts[0].id, other.id].sort());
    assert.ok(d.me.hand.some((c) => c.id === id));
    assert.equal(d.me.field[0], hidden);
    verify();
  });

  test(`Shark seat ${p}: exactly two real zones pay, even when an extra choice points nowhere`, () => {
    const { d, move, pass, monster, refuse, verify } = deal(p, 'Fish', 'Tech', [1, 1]);
    if (p) pass();
    move({ a: 'summon', id: monster(), to: 0 }); pass(); pass();
    move({ a: 'summon', id: monster(), to: 1 });
    const [x] = d.hails(), call = { a: 'call', as: x.card.id, tributes: [0, 1], ids: [] };
    refuse({ ...call, tributes: [0] });
    refuse({ ...call, tributes: [0, 1, 3] });
    refuse({ ...call, ids: [9999] });
    move(call);
    assert.equal(d.me.field.find((m) => m?.slug === 'megalorn').parts.length, 2);
    verify();
  });

  test(`Topology seat ${p}: on a full table use 2 + 1 + 1 instead of 2 + 2 from the hand`, () => {
    const { d, move, pass, spell, monster, verify } = deal(p, 'Topology', 'Fish', [11, 28]);
    if (p) pass();
    move({ a: 'play', id: spell('sign') }); move({ a: 'summon', id: monster('torulon') });
    pass(); pass(); move({ a: 'play', id: spell('sign') });
    assert.ok(d.me.field.every((m) => m?.slug === 'torulon'));
    assert.equal(d.me.hand.filter((c) => c.slug === 'catenyx').length, 2);
    const x = d.calls().find((y) => y.card.slug === 'tetranyx');
    assert.ok(x.ok);
    assert.equal(x.of.filter((y) => y.z !== undefined).length, 2);
    move({ a: 'play', id: spell('make'), as: x.card.id });
    const knot = d.me.field.find((m) => m?.id === x.card.id);
    assert.deepEqual(knot.of.map((c) => LOOPS[c.slug]).sort(), [1, 1, 2]);
    verify();
  });

  for (const [name, seeds, other, first, second, target] of [
    ['Kitchen', [2, 6], 'cheddar', 'bun', 'patty', 'burger'],
    ['Dragon', [122, 6], 'dravenna', 'rimelda', 'frostvane', 'glacendra'],
  ]) test(`${name} seat ${p}: in battle use the field copy when the hand alone cannot make room`, () => {
    const { d, move, pass, spell, monster, verify } = deal(p, name, 'Fish', seeds);
    if (p) pass();
    for (let z = 0; z < RULES.zones; z++) {
      if (d.me.field[z]) continue; // a helper has come to that zone
      move({ a: 'summon', id: monster(other) ?? monster(first), to: z });
      if (d.free(p) !== undefined) { pass(); pass(); }
    }
    move({ a: 'attack', z: d.me.field.findIndex((m) => m.slug === other), t: null });
    assert.equal(d.free(p), undefined);
    const held = monster(first), x = d.calls().find((y) => y.card.slug === target);
    assert.ok(held && monster(second) && x.ok);
    const z = x.of.find((y) => y.z !== undefined).z;
    assert.equal(d.me.field[z].slug, first);
    assert.equal(d.me.field[z].attacked, false);
    move({ a: 'play', id: spell('make'), as: x.card.id });
    assert.equal(d.me.field[z].id, x.card.id);
    assert.equal(monster(first), held);
    verify();
  });

  test(`Hero seat ${p}: the last card can keep Quick Change alive and Aurorin still comes`, () => {
    const { d, move, pass, spell, monster, verify } = deal(p, 'Hero', 'Trooper', [21, 18]);
    if (p) { move({ a: 'set', id: spell('deny') }); pass(); }
    move({ a: 'summon', id: monster(), to: 0 }); move({ a: 'play', id: spell('way') });
    if (d.ask) move({ a: 'answer', z: null });
    move({ a: 'set', id: spell('deny') });
    for (const c of d.me.hand.slice()) if (c.kind !== 'make') move({ a: 'set', id: c.id });
    pass();
    if (!p) { move({ a: 'set', id: spell('deny') }); if (d.ask) move({ a: 'answer', z: null }); }
    pass();
    const x = d.calls().find((y) => y.card.slug === 'aurorin');
    assert.ok(x.ok && d.asks(x.card) && d.me.hand.length === 2);
    move({ a: 'play', id: spell('make'), as: x.card.id });
    move({ a: 'answer', z: 0, id: d.foe.hand[0].id });
    const last = d.me.hand[0].id;
    move({ a: 'answer', z: 1, id: last });
    assert.equal(d.me.field[0].slug, 'aurorin');
    assert.equal(d.me.hand.length, 0);
    assert.equal(d.me.grave.filter((c) => c.id === last).length, 1);
    verify();
  });
}

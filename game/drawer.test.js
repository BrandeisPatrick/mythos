// The prices the drawer offers: each of them is taken by the rules exactly as it was chosen.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { Duel, buildDeck, knit, STYLES, NEEDS, LOOPS, CALL } from './rules.js'; import { bill, stand, touch, hindrance, nameOf } from './drawer.js'; import { why } from './why.js';
const index = JSON.parse(fs.readFileSync(new URL('../assets/monsters/index.json', import.meta.url))), cards = index.filter((c) => c.web).map(knit), whole = (n) => buildDeck(cards.filter((c) => c.deck === n), n);
const DECKS = [...new Set(cards.map((c) => c.deck))].filter((n) => STYLES[n]?.call && whole(n)?.some((c) => c.extra)), rnd = (seed) => { let s = seed; return () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff); };
// A table by chance: anything of the deck on the field, in the hand and in both graveyards.
function table(deck, seed, me = seed % 2) {
  const r = rnd(seed * 7919 + deck.length), foe = deck === 'Fish' ? 'Dragon' : 'Fish', names = me ? [foe, deck] : [deck, foe], d = new Duel(cards, whole(names[0]), whole(names[1]), seed, names); d.begin(); d.turn = 5 + me; d.player = me; const s = d.side[me], o = d.side[1 - me]; let id = 9000;
  const kin = cards.filter((c) => c.deck === deck && !c.extra && c.role !== 'form' && c.level < 7), low = kin.filter((c) => c.role !== 'token'), any = (l) => l[Math.floor(r() * l.length)], m = (c) => ({ id: id++, slug: c.slug, pos: 'atk', hidden: r() < 0.2, attacked: false, turned: false, plus: 0, guard: 0, ...(c.role === 'token' ? { token: true, hidden: false } : {}), ...(deck === 'Garden' ? { leaf: 1 } : {}) });
  s.field = s.field.map(() => (r() < 0.75 ? m(any(kin)) : null)); s.hand = Array.from({ length: 1 + Math.floor(r() * 6) }, () => ({ type: 'monster', slug: any(low).slug, id: id++ })); for (const q of [s, o]) q.grave = Array.from({ length: Math.floor(r() * 4) }, () => ({ type: 'monster', slug: any(low).slug, id: id++ }));
  if (STYLES[deck].make) s.hand.push({ type: 'spell', kind: 'make', id: id++ }); if (deck === 'Clockwork') s.count = 7 + Math.floor(r() * 3); if (deck === 'Tech') for (const x of s.field) if (x && r() < 0.6) { x.hidden = false; x.parts = [{ slug: any(low).slug, id: id++ }]; } if (deck === 'Hero') s.field = s.field.map((x) => (x ? { ...x, slug: kin.find((c) => c.deck === 'Hero').slug } : null));
  return { d, me, tool: s.hand.find((c) => c.kind === 'make') ?? null };
}
const called = (d, me, x, tool, l) => { const m = { ...(tool ? { a: 'play', id: tool.id } : { a: 'call' }), as: x.card.id, tributes: l.flatMap((y) => y.z ?? []), ids: l.flatMap((y) => y.id ?? []) }; if (d.info(x.card).role === 'form') { m.z = l[0].z; m.tributes = []; } return m; };
for (const deck of DECKS) test(`${deck}: every price that is offered is taken, and nothing else goes`, () => {
  let n = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const { d, me, tool } = table(deck, seed); for (const x of d.calls(me)) {
      const b = bill(d, x.card, tool, me); assert.equal(b.prices.length > 0, x.ok, `${seed} ${x.card.slug}: a price is offered whenever the rules know one (${b.prices.length}, ${x.why ?? x.missing})`);
      if (!x.ok) { const say = hindrance(d, x, tool, me); assert.ok(say && say.split(' ').length <= 3 + (say.match(/[A-Z]\w+ [A-Z]/) ? 1 : 0), `${x.card.slug}: says why, shortly: "${say}"`); assert.ok(why(d, x).Call); continue; }
      const l = b.prices[(seed * 7) % b.prices.length], u = structuredClone(d.side), e = new Duel(cards, whole(d.side[0].style === 'Arcade' ? 'Pixel' : d.side[0].style), whole(d.side[1].style === 'Arcade' ? 'Pixel' : d.side[1].style), seed, [0, 1].map((p) => (p === me ? deck : deck === 'Fish' ? 'Dragon' : 'Fish'))); Object.assign(e, { side: u, turn: d.turn, player: me, phase: d.phase, ids: d.ids });
      const gone = l.map((y) => (y.z !== undefined ? u[me].field[y.z].id : y.id)), hand = u[me].hand.map((c) => c.id), rest = u[me].field.filter((m, z) => m && !l.some((y) => y.z === z)).map((m) => m.id), ev = e.do(called(e, me, x, tool, l)); if (e.ask) continue; n++;
      assert.ok(ev.some((v) => ['summon', 'fuse', 'air', 'offer', 'drop', 'destroy', 'soar'].includes(v.e))); const now = e.side[me], here = new Set([...now.field, ...now.hand].filter(Boolean).map((c) => c.id));
      if (d.info(x.card).role !== 'form' && deck !== 'Myth') for (const id of gone) assert.ok(!here.has(id), `${seed} ${x.card.slug}: whoever was chosen has paid`);
      for (const id of rest) assert.ok(here.has(id) || e.winner !== null || ['Trooper', 'Undead', 'Bird', 'Shadow', 'Sports', 'Racer', 'Starship', 'Puppet', 'Pixel'].includes(deck), `${seed} ${x.card.slug}: nobody else of the table goes`);
      for (const id of hand) if (id !== tool?.id && !gone.includes(id)) assert.ok(here.has(id), `${seed} ${x.card.slug}: no other card of the hand goes`);
    }
  }
  assert.ok(n > 3, `${deck}: ${n} calls were made`);
});
test('touching: it fills up, gives way and never ends in a corner', () => {
  for (const deck of DECKS) for (let seed = 1; seed <= 25; seed++) { const { d, me, tool } = table(deck, seed), r = rnd(seed); for (const x of d.calls(me).filter((q) => q.ok)) {
    const b = bill(d, x.card, tool, me); let u = [], w = stand(b, u);
    for (let i = 0; i < 12 && !w.full; i++) { assert.ok(w.may.length, 'as long as it is not enough somebody can be chosen'); const n = w.count; u = touch(b, u, w.may[Math.floor(r() * w.may.length)]); w = stand(b, u); assert.ok(w.count > n, 'a ring never leads backwards'); } assert.ok(w.full && w.count === w.total, `${deck} ${seed} ${x.card.slug}: ${w.count} of ${w.total}`);
    for (const y of w.swap) { const v = stand(b, touch(b, u, y)); assert.ok(v.paid.some((q) => nameOf(q) === nameOf(y)), 'another one who is touched takes a place'); }
    for (const y of u) assert.ok(!touch(b, u, y).some((q) => nameOf(q) === nameOf(y)), 'and a second touch takes him out');
  } }
});
test('no price takes long to find', () => { const t = performance.now(); let most = 0; for (const deck of DECKS) for (let seed = 1; seed <= 20; seed++) { const { d, me, tool } = table(deck, seed); for (let i = 0; i < 4; i++) d.side[me].hand.push({ type: 'monster', slug: d.side[me].hand[0].slug ?? 'bun', id: 9900 + i }); const a = performance.now(); for (const x of d.calls(me)) bill(d, x.card, tool, me); most = Math.max(most, performance.now() - a); } console.log(`# slowest ${most.toFixed(1)} ms, all ${(performance.now() - t).toFixed(0)}`); assert.ok(most < 250); });
test('another one takes the place of his like, the rest stays', () => {
  const y = (id) => ({ id }), b = { prices: [[1, 3, 5], [2, 3, 5], [1, 4, 5], [2, 4, 5]].map((l) => l.map(y)), total: 3, worth: () => 1 };
  assert.deepEqual(touch(b, [1, 3, 5].map(y), y(4)).map((x) => x.id), [1, 5, 4]); assert.deepEqual(touch(b, [1, 3, 5].map(y), y(2)).map((x) => x.id), [3, 5, 2]);
});

// Decks that live for one ace (STYLES.X.ace), called by a stack, a sum or a ritual. What all of them have in common is tested with one row for each deck; what is special about a deck stands below.
import test from 'node:test'; import assert from 'node:assert/strict'; import { all, soon, sent, whole as kept } from './cast.js';
import { Duel, CALL, RULES, STYLES, buildDeck, isAce, outdated, renew, think, reply } from './rules.js'; import { CALLING, facts } from '../viewer/print.js'; import { cleanAction, replay } from './net.js'; import { EFFECTS, effectText } from './effects.js';

// fuel: so many of them, if somebody on the table has gathered parts already. mon: how they stand there.
// on: who stands on the table and pays, zone by zone; hand: who pays from the hand; more: another one who could pay as well; keep: they become its fuel; side: what else must be there; yard: who pays out of the graveyard of side `whose`.
const PAY = {
  Fish: { on: ['serrath', 'malleor'], more: 'rhincora', keep: true },
  Candy: { on: ['cupalier', 'macarella'], more: 'slicerath', keep: true },
  Tech: { on: ['coilopter'], mon: { parts: [{ slug: 'lodegar', id: 890 }] }, hand: ['medusync'], keep: true, fuel: 3 },
  Arcade: { on: ['gelbit', 'tesserax'], hand: ['pinxel'], more: 'voxalier', keep: true },
  // The rituals. stay: who pays stays on the table; sorts: the deck itself has a word on who pays first.
  Myth: { on: ['amphorax', 'trileon'], more: 'strixaspis', stay: true, sorts: true },
  Norse: { on: ['vargrim', 'hrafnor'], more: 'verdorm' },
  Magician: { on: ['blottle', 'blottle'], more: 'blottle', mon: { token: true } },
  Egypt: { on: [], yard: ['selkarth', 'akridos'], whose: 0, stay: true },
  Dino: { on: ['pipraptor'], yard: ['patty'], whose: 1, more: 'domelet' },
  Garden: { on: ['girasolde'], more: 'amanitor', mon: { leaf: 1 } },
  Puppet: { on: ['gantodile', 'springald'], more: 'kernelith', keep: true },
  Trooper: { on: ['skirrow', 'salvard', 'arcwright'], more: 'meteorn', keep: true },
  Undead: { on: ['taperling', 'hushby', 'taperling'], more: 'hushby', keep: true },
  // flies: the call takes a turn, see below.
  Bird: { on: ['tytonelle', 'balaenor'], more: 'pavorion', keep: true, flies: true },
  // The sums. lead: the first is a certain one; quick: it strikes in the same battle.
  Racer: { on: ['kartouche', 'quartermane'], more: 'endurion', lead: true, quick: true },
  Sports: { on: ['holdfast', 'quickstep'], hand: ['kickstar'], more: 'hardknock', lead: true },
  Starship: { on: ['corvantis', 'bombarque'], hand: ['hangarde'], more: 'velocyne', lead: true },
  Shadow: { on: ['chochinra', 'kurohane', 'origamune'], more: 'shizuren', lead: true },
  Clockwork: { on: ['tintamar'], more: 'tintamar', side: (d) => { d.me.count = 7; } },
};
const DECKS = Object.keys(STYLES).filter((n) => STYLES[n].ace && n !== 'Pixel' ), name = (n) => (n === 'Arcade' ? 'Pixel' : n), deck = (n) => buildDeck(soon.filter((c) => c.deck === name(n)), n);
let ids = 900; const spell = (kind) => ({ type: 'spell', kind, id: ++ids }), hand = (slug) => ({ type: 'monster', slug, id: ++ids }), mon = (slug, o = {}) => ({ id: ++ids, slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...o });
const open = (a, b = 'Dragon', seed = 7, minds = ['ask', 'ask']) => { const d = new Duel(soon, deck(a), deck(b), seed, [a, b]); d.begin(); d.turn = 3; d.minds = minds; return d; };
// The table with the whole price on it. less: so many of those who pay are missing.
function set(way, { less = 0, more = false } = {}) {
  const q = PAY[way], d = open(way), all_ = [...q.on.map((slug, z) => ({ slug, z })), ...(q.hand ?? []).map((slug) => ({ slug })), ...(q.yard ?? []).map((slug) => ({ slug, yard: q.whose }))].slice(0, less ? -less : undefined); d.ask = null; d.me.hand = []; d.foe.hand = []; d.me.field = Array(5).fill(null); d.foe.field = Array(5).fill(null);
  for (const x of all_) if (x.yard !== undefined) d.side[x.yard].grave.push(hand(x.slug)); else if (x.z === undefined) d.me.hand.push(hand(x.slug)); else d.me.field[x.z] = mon(x.slug, q.mon); if (more) d.me.field[4] = mon(q.more, q.mon); q.side?.(d); if (CALL[STYLES[way].call].free) d.card = null; else d.me.hand.push(d.card = spell('make')); return d;
}
const go = (d, given = {}) => d.do(d.card ? { a: 'play', id: d.card.id, as: d.me.extra[0].id, ...given } : { a: 'call', as: d.me.extra[0].id, ...given }), stands = (d, p = 0) => d.side[p].field.findIndex((m) => m && isAce(d.info(m)));
const refused = (d, f) => { const was = d.check(); assert.throws(f); assert.equal(d.check(), was, 'a refused move changes nothing'); };

test('every deck that lives for an ace: 32 cards, two aces beside them, no power card, one sentence, one colour', () => {
  assert.deepEqual(DECKS.filter((n) => !PAY[n]), [], 'every one of them has its row here');
  for (const n of DECKS) {
    const l = deck(n), main = l.filter((c) => !c.extra), s = STYLES[n], c = soon.find((x) => x.slug === s.ace); assert.equal(main.length, 32, n); assert.deepEqual(l.filter((x) => x.extra).map((x) => x.slug), [s.ace, s.ace]); assert.ok(!main.some((x) => x.kind === 'way' || x.slug === s.ace), n); assert.equal(main.filter((x) => x.kind === 'make').length, s.make ? 3 : 0); assert.equal(!!s.make, !CALL[s.call].free, n);
    assert.ok(s.text.split(' ').length <= 26, `${n}: ${s.text}`); assert.ok(effectText(s.ace).length > 10, n); assert.equal(facts(c).call, CALLING[s.call]); assert.equal(facts(c).cost, 0); for (const x of all.filter((y) => y.slug === s.ace)) assert.deepEqual([x.level, x.atk, x.defense], [c.level, c.atk, c.defense], 'packed as written');
    for (const slug of new Set(main.map((x) => x.slug).filter(Boolean))) { const d = open(n); assert.equal(d.cost({ slug }, 0), 0); assert.equal(facts(soon.find((x) => x.slug === slug)).cost, 0, 'no coin'); }
    for (let i = 0; i < 20; i++) for (const p of [0, 1]) { const d = new Duel(soon, deck(p ? 'Dragon' : n), deck(p ? n : 'Dragon'), i, p ? ['Dragon', n] : [n, 'Dragon']), h = d.side[p].hand; assert.equal(h.length, RULES.hand + p * RULES.second); assert.ok(h.some((x) => x.slug) && (!s.make || h.some((x) => x.kind === 'make')), `${n}: the first hand`); }
  }
});
for (const way of DECKS) {
  const q = PAY[way], all_ = [...q.on, ...(q.hand ?? []), ...(q.yard ?? [])];
  test(`${way}: a piece of the price is missing`, () => { const d = set(way, { less: 1 }), [x] = d.calls(); assert.equal(x.ok, false); assert.equal(x.missing.length, 1); assert.ok(d.cards[x.missing[0]]); assert.equal(d.hails().length, 0); refused(d, () => go(d)); });
  if (!q.flies) test(`${way}: the price is there, it is paid, and the ace stands where the first one stood`, () => {
    const d = set(way), [x] = d.calls(), was = d.me.field.map((m) => m?.id), first = x.of.find((y) => y.z !== undefined)?.z; assert.ok(x.ok); assert.equal(x.of.length, all_.length); assert.equal(d.me.summoned, false);
    const ev = go(d), z = stands(d); assert.ok(z >= 0); if (first !== undefined && !q.stay) assert.equal(z, first); const m = d.me.field[z]; assert.deepEqual([m.pos, m.hidden], ['atk', false]); assert.ok(ev.find((e) => e.e === 'summon' && e.slug === STYLES[way].ace).fuse); assert.equal(d.me.summoned, false, 'it is not the summon of the turn'); assert.equal(d.me.extra.length, 1);
    if (!q.stay) assert.ok(was.every((id) => !id || !d.me.field.some((y) => y?.id === id)), 'who paid is gone'); assert.equal(m.parts?.length ?? 0, q.keep ? q.fuel ?? all_.length : 0); if (q.keep) assert.ok(!d.me.grave.some((c) => c.slug), 'fuel lies in no graveyard'); assert.ok(d.canAttack(z), 'called before the battle it attacks at once'); assert.equal(d.calls()[0].why, 'one', 'never two of them');
  });
  test(`${way}: not in the first turn, and not while its owner may only set`, () => { const d = set(way); d.turn = 2; assert.equal(d.calls()[0].why, 'turn'); refused(d, () => go(d)); d.turn = 3; d.me.barred = true; assert.equal(d.calls()[0].why, 'barred'); refused(d, () => go(d)); });
  if (!q.flies) test(`${way}: called after the first attack it waits for the next turn`, () => { const d = set(way); d.phase = 'battle'; go(d); const z = stands(d); assert.equal(d.canAttack(z), !!q.quick); d.finish(); d.minds = [reply, reply]; d.foe.field = d.foe.field.map(() => null); if (d.ask) d.ask = null; });
  if (!q.flies) test(`${way}: the ace falls: into the graveyard, and the second one waits; sent back it goes beside the deck again`, () => {
    let d = set(way); go(d); let z = stands(d), n = d.me.field[z].parts?.length ?? 0; const back = d.me.extra.length; d.destroy(0, z, 'effect'); d.after(); assert.ok(d.me.grave.some((c) => c.slug && isAce(d.info(c)))); assert.equal(d.me.extra.length, back); assert.equal([...d.me.grave, ...d.me.field.filter(Boolean)].filter((c) => c.slug && !isAce(d.info(c))).length >= n, true, 'no fuel is lost');
    d = set(way); go(d); z = stands(d); d.bounce(0, z); d.after(); assert.equal(d.me.extra.length, 2); assert.ok(!d.me.hand.some((c) => c.slug && isAce(d.info(c)))); assert.ok(!d.me.extra.some((c) => c.parts));
  });
  test(`${way}: another one may pay, whoever has attacked goes first, and nobody else is taken`, () => {
    if (!q.more) return; const d = set(way, { more: true }), [x] = d.calls(); d.me.field[4].attacked = true; if (!q.lead && !q.sorts) assert.ok(d.calls()[0].of.some((y) => y.z === 4)); d.me.field[4].attacked = false; const g = d.trade(x.card, x.of, { z: 4 }) ?? x.of; assert.equal(g.length, all_.length); assert.ok(g.some((y) => y.z === 4), 'the fifth one can pay');
    refused(d, () => go(d, { tributes: [all_.length > 1 ? 4 : 3] })); const given = { tributes: g.flatMap((y) => y.z ?? []), ids: g.flatMap((y) => y.id ?? []) }; assert.ok(cleanAction({ a: d.card ? 'play' : 'call', ...(d.card ? { id: 1 } : {}), as: 3, ...given })); go(d, given); assert.ok(q.stay ? d.me.field[4].column : !d.me.field[4] || isAce(d.info(d.me.field[4])));
  });
  if (!q.flies) test(`${way}: it can fall into a trap as it comes${STYLES[way].make ? ', and the card can be stopped' : ''}`, () => { const d = set(way); d.foe.back[0] = spell('pit'); go(d); assert.equal(d.ask?.when, 'summon'); d.do({ a: 'answer', z: 0 }); assert.equal(stands(d), -1); if (!STYLES[way].make) return; const e = set(way), was = e.me.field.filter(Boolean).length; e.foe.back[0] = spell('deny'); e.foe.hand = [hand('bun')]; go(e); e.do({ a: 'answer', z: 0 }); assert.equal(stands(e), -1); assert.equal(e.me.extra.length, 2); assert.equal(e.me.field.filter(Boolean).length, was, 'nothing is paid'); });
  test(`${way}: saved and gone on, the same duel; one from before is not taken up again`, () => {
    const d = set(way), keep = ['ask', 'chain', 'side', 'turn', 'player', 'phase', 'winner', 'ids', 'studied', 'rolls'], o = JSON.parse(JSON.stringify(Object.fromEntries(keep.map((k) => [k, d[k]])))), e = new Duel(soon, [], [], 1, [way, 'Dragon']); Object.assign(e, o); e.minds = d.minds; e.card = d.card; assert.equal(e.check(), d.check()); go(d); go(e); assert.equal(e.check(), d.check());
    assert.equal(outdated(d.me), false); assert.equal(outdated({ ...d.me, deck: [...d.me.deck, spell('way')] }), true);
  });
  test(`${way}: the computer brings its ace from both seats, and two devices see the same`, () => {
    for (const p of [0, 1]) { let seen = 0; for (let s = 1; s <= 16; s++) {
      const two = p ? ['Myth', way] : [way, 'Myth'], make = () => { const d = new Duel(soon, deck(two[0]), deck(two[1]), s, two); d.minds = ['ask', 'ask']; d.choice = true; d.begin(); return d; }, d = make(), moves = [[], []]; let came = false;
      for (let i = 0; d.winner === null && i < 900; i++) { const who = d.ask ? d.ask.p : d.player, m = d.ask ? (d.ask.ids ? { a: 'answer', id: d.ask.ids[0] } : { a: 'answer', z: reply(d, d.ask) }) : sent(d, think(d)), a = cleanAction(m); assert.ok(a, JSON.stringify(m)); d.do({ ...a, p: who }); moves[who].push([a, d.check()]); came ||= stands(d, p) >= 0; }
      assert.ok(d.winner !== null); assert.ok(kept(d, 32 + 2 + deck('Myth').length), 'no card is lost or doubled'); assert.ok(replay(make(), moves)); seen += came;
    } assert.ok(seen >= 8, `${seen} of 16 duels from seat ${p}`); }
  });
}
test('Fish: once a turn the giant spits a shark out, to hunt from the next turn on; when it leaves, the others swim free', () => {
  const d = set('Fish'); d.me.field[1].plus = 0; go(d); const z = stands(d), ev = d.do({ a: 'power', z }); assert.deepEqual(ev.map((e) => e.e), ['effect', 'rise']); const out = d.me.field.find((m) => m && !isAce(d.info(m))); assert.equal(out.slug, 'serrath', 'the stronger one'); assert.equal(out.pos, 'atk'); assert.equal(d.canAttack(d.me.field.indexOf(out)), false); assert.ok(d.canAttack(z)); assert.equal(d.canStart(z), false, 'once a turn'); assert.equal(d.me.field[z].parts.length, 1);
  d.destroy(0, z, 'battle'); const l = d.after(); assert.deepEqual(l.map((e) => [e.e, e.from]), [['rise', 'belly']]); assert.equal(d.me.field[l[0].z].pos, 'def'); const e = set('Fish'); go(e); e.me.field = e.me.field.map((m) => m ?? mon('rhincora')); assert.equal(e.canStart(stands(e)), false, 'no place for it');
  const f = set('Fish'); go(f); f.destroy(0, stands(f), 'effect'); f.after(); const c = spell('revive'); f.me.field = Array(5).fill(null); f.me.hand = [c]; f.do({ a: 'play', id: c.id }); assert.equal(f.me.field[stands(f)].parts, undefined, 'called back from the graveyard it has nothing in its belly');
});
test('Drowning Current: only a face-up one with 2000 ATK or less', () => { const d = set('Fish'), c = spell('sign'); d.me.hand = [c]; d.foe.field[0] = mon('patty'); d.foe.field[1] = mon('ashkarion'); d.foe.field[2] = mon('bun', { hidden: true, pos: 'def' }); assert.deepEqual(d.marks(c), [0]); refused(d, () => d.do({ a: 'play', id: c.id, at: 1 })); d.do({ a: 'play', id: c.id, at: 0 }); assert.equal(d.foe.hand.at(-1).slug, 'patty'); });
test('Candy: each tier makes the ace stronger, one a turn from the hand and five at most; a lost battle takes only the top one', () => {
  const d = set('Candy'), { n } = STYLES.Candy, l = [1, 2, 3, 4].map(() => hand('krullor')); d.me.hand = [...l]; assert.deepEqual(d.docks(), [], 'only the ace has tiers'); go(d); const z = stands(d), m = d.me.field[z], next = () => { d.finish(); d.finish(); }; assert.deepEqual([d.atk(0, m), d.def(0, m)], [2500, 2500]);
  d.do({ a: 'dock', id: l[0].id, z }); assert.equal(d.atk(0, m), 2500 + n); refused(d, () => d.do({ a: 'dock', id: l[1].id, z })); for (const c of [l[1], l[2]]) { next(); d.do({ a: 'dock', id: c.id, z }); } assert.equal(m.parts.length, 5); next(); assert.equal(d.canDock(l[3]), false, 'five at most');
  d.finish(); d.minds = [() => null, () => null]; d.me.field[0] = mon('clubossus', { plus: 5000 }); d.me.field[1] = mon('clubossus', { plus: 5000 }); d.foe.life = 99999; d.attack(0, z); assert.equal(m.parts.length, 4); assert.equal(d.atk(1, m), 1900 + 4 * n); assert.equal(d.foe.grave.at(-1).id, l[2].id); m.parts = []; d.attack(1, z); assert.equal(d.foe.field[z], null, 'without tiers it falls');
});
test('Tech: once a turn a machine snaps on, without more ATK; the third makes the dragon, and he throws them off again', () => {
  const d = set('Tech'), z = 0, l = ['solenake', 'medusync', 'lodegar'].map(hand); d.me.field = [mon('coilopter'), null, null, null, null]; d.me.hand = [...l]; assert.equal(d.calls()[0].missing.length, 2); d.do({ a: 'dock', id: l[0].id, z }); assert.equal(d.atk(0, d.me.field[z]), 1700); assert.equal(d.calls()[0].missing.length, 1, 'one a turn'); refused(d, () => d.do({ a: 'dock', id: l[1].id, z }));
  const c = spell('sign'), dead = hand('fluxara'); d.me.hand.push(c); d.me.grave = [dead]; const e = d.do({ a: 'play', id: c.id, z }); assert.ok(e.some((x) => x.fuse)); assert.equal(d.me.field[z].slug, 'polarion', 'the salvaged one is the third'); assert.ok(d.me.field[z].parts.some((x) => x.id === dead.id)); assert.ok(d.canAttack(z));
  d.foe.field[1] = mon('clubossus'); d.do({ a: 'power', z, at: 1 }); assert.equal(d.foe.field[1], null); assert.equal(d.me.field[z].parts.length, 2); assert.ok(d.canAttack(z)); d.me.field[1] = mon('coilopter', { parts: [{ slug: 'lodegar', id: 891 }] }); d.me.pulled = false; assert.deepEqual(d.docks(), [], 'no third one while the dragon stands');
  const f = set('Tech'); f.destroy(0, 0, 'battle'); assert.equal(f.me.grave.filter((x) => x.slug).length, 2, 'if it falls, all of it is lost'); const g = set('Tech'); g.do({ a: 'dock', id: g.me.hand[0].id, z: 0 }); assert.equal(stands(g), 0, 'the third one from the hand calls it as well');
});
test('Pixel: at least two of the three stand on the table; once a turn a cube buys a second attack', () => {
  const d = set('Arcade'); d.me.field[1] = null; d.me.hand.push(hand('rotorix')); assert.equal(d.calls()[0].ok, false, 'only one may come from the hand'); d.me.field[1] = mon('tesserax'); d.me.field[2] = mon('voxalier'); assert.equal(d.calls()[0].of.filter((x) => x.id).length, 1); const z = (go(d), stands(d)), m = d.me.field[z]; assert.equal(m.parts.length, 3);
  d.foe.life = 20000; d.do({ a: 'power', z }); assert.equal(m.parts.length, 2); assert.equal(d.me.grave.filter((c) => c.slug).length, 1); d.attack(z); assert.ok(d.canAttack(z)); d.attack(z); assert.equal(d.canAttack(z), false); assert.equal(d.canStart(z), false, 'once a turn');
  const c = spell('sign'), e = set('Arcade'); e.me.hand = [c]; e.phase = 'battle'; const ev = e.do({ a: 'play', id: c.id }); assert.equal(ev.at(-1).slug, 'voxalier'); assert.ok(e.canAttack(ev.at(-1).z), 'the coin brings one who may attack');
});
// ---- the rituals
test('Myth: two statues, open or set, the best walls first, turn open to defence and stand as columns between which he rises; he needs a place of his own', () => {
  const d = set('Myth', { more: true }); d.me.field[1].hidden = true; d.me.field[1].pos = 'def'; const [x] = d.calls(); assert.deepEqual(x.of, [{ z: 0 }, { z: 1 }], 'the best walls'); const ev = go(d), z = stands(d); assert.deepEqual(ev.map((e) => e.e), ['spell', 'offer', 'offer', 'summon']); assert.deepEqual(d.columns(0), [0, 1]);
  for (const q of [0, 1]) { const m = d.me.field[q]; assert.deepEqual([m.pos, m.hidden, d.canAttack(q), d.canTurn(q)], ['def', false, false, false]); } d.finish(); d.finish(); assert.equal(d.canTurn(0), false, 'as long as he stands'); assert.ok(d.canAttack(z));
  const e = set('Myth'); e.me.field = e.me.field.map((m, i) => m ?? mon('strixaspis', { hidden: i > 3 })); assert.equal(e.calls()[0].why, 'room'); refused(e, () => go(e)); e.me.field[4] = null; go(e); assert.equal(stands(e), 4);
});
test('Myth: while a column stands he cannot fall in battle, but life is lost, and cards still reach him; when he is gone they are statues again as their owner\u2019s turn begins', () => {
  const d = set('Myth'); go(d); const z = stands(d), hit = () => { d.me.field[0] = mon('clubossus', { plus: 2000 }); return d.attack(0, z); }; d.minds = [() => null, () => null]; d.finish(); const was = d.foe.life, ev = hit(); assert.ok(d.foe.field[z]); assert.ok(d.foe.life < was); assert.ok(ev.some((e) => e.e === 'effect' && e.slug === 'heliantheon'));
  d.destroy(0, 0, 'effect'); hit(); assert.ok(d.foe.field[z], 'one is enough'); d.foe.life = 8000; d.destroy(0, 1, 'effect'); hit(); assert.equal(d.foe.field[z], null, 'without columns he falls like anybody else');
  const e = set('Myth'); go(e); e.destroy(0, stands(e), 'effect'); assert.equal(e.canTurn(0), false); assert.equal(e.calls()[0].missing.length, 2, 'columns do not pay again'); e.finish(); e.finish(); assert.deepEqual(e.columns(0), []); assert.ok(e.canTurn(0)); assert.ok(e.calls()[0].missing.length === 0);
});
test('First Light: two fallen statues, the best walls first, stand again in defence', () => { const d = set('Myth'), c = spell('sign'); d.me.hand = [c]; d.me.field = Array(5).fill(null); assert.equal(d.canPlay(c), false); d.me.grave = ['strixaspis', 'heliantheon', 'stylodrax', 'amphorax'].map(hand); d.do({ a: 'play', id: c.id }); assert.deepEqual(d.me.field.filter(Boolean).map((m) => [m.slug, m.pos]).sort(), [['amphorax', 'def'], ['stylodrax', 'def']]); });
test('Garden: a plant blooms when its owner\u2019s next turn begins, open or set, and only such a one pays; the tree grows with every turn', () => {
  const d = set('Garden'); d.me.field = [mon('snaptrix', { hidden: true, pos: 'def' }), null, null, null, null]; assert.equal(d.calls()[0].missing.length, 1, 'just planted'); refused(d, () => go(d)); d.minds = [() => null, () => null]; d.finish(); assert.equal(d.side[0].field[0].leaf, undefined, 'not in the rival\u2019s turn'); d.finish(); assert.equal(d.me.field[0].leaf, 1); assert.equal(d.atk(0, d.me.field[0]), 1600, 'blooming makes nobody stronger'); go(d);
  const m = d.me.field[0], n = EFFECTS.sylvagrand.n, was = d.atk(0, m); assert.equal(m.slug, 'sylvagrand'); for (const k of [1, 2]) { d.finish(); assert.equal(d.atk(0, m), was + (k - 1) * n); d.finish(); assert.equal(d.atk(0, m), was + k * n); } assert.equal(m.leaf, undefined);
});
test('Crimson Harvest: the strongest fallen plant grows back in defence, already in bloom', () => { const d = set('Garden'), c = spell('sign'); d.me.field = Array(5).fill(null); d.me.hand = [c, d.card]; assert.equal(d.canPlay(c), false); d.me.grave = ['girasolde', 'sylvagrand', 'nepelikar'].map(hand); d.do({ a: 'play', id: c.id }); const z = d.me.field.findIndex(Boolean); assert.deepEqual([d.me.field[z].slug, d.me.field[z].pos], ['nepelikar', 'def']); go(d); assert.equal(stands(d), z); });
test('Puppet: once a turn a string is cut, and a rival monster strikes its own side; he attacks as well', () => {
  const d = set('Puppet'); go(d); const z = stands(d); d.foe.field[0] = mon('clubossus'); d.foe.field[1] = mon('patty'); d.foe.field[2] = mon('bun', { hidden: true, pos: 'def' }); assert.deepEqual(d.marks(d.me.field[z]), [0, 1]); refused(d, () => d.do({ a: 'power', z, at: 2 }));
  const ev = d.do({ a: 'power', z, at: 0 }); assert.deepEqual(ev.map((e) => e.e).slice(0, 3), ['effect', 'shed', 'feud']); assert.equal(d.foe.field[1], null); assert.ok(d.foe.field[0]); assert.ok(d.canAttack(z)); assert.equal(d.canStart(z), false); assert.equal(d.me.grave.filter((c) => c.slug).length, 1, 'the puppet falls from its string');
  d.finish(); d.finish(); d.foe.field = [mon('clubossus'), null, null, null, null]; const life = d.foe.life; d.do({ a: 'power', z, at: 0 }); assert.equal(d.foe.life, life - d.info({ slug: 'clubossus' }).atk, 'alone it strikes its own player'); d.finish(); d.finish(); assert.equal(d.canStart(z), false, 'no string is left');
});
test('Norse: two beasts wake the ship, with 4000 life or less one is enough; its owner pays life for each blow of its power', () => {
  const d = set('Norse', { less: 1 }), { n } = STYLES.Norse; assert.equal(d.calls()[0].missing.length, 1); d.me.life = n + 100; assert.equal(d.calls()[0].ok, false); d.me.life = n; assert.deepEqual(d.calls()[0].of, [{ z: 0 }]); go(d); const z = stands(d); assert.equal(z, 0);
  d.foe.field[1] = mon('patty'); assert.equal(d.atk(0, d.me.field[z]), 2900, 'lost life makes nobody stronger'); d.do({ a: 'power', z, at: 1 }); assert.equal(d.foe.field[1], null); assert.equal(d.me.life, n - EFFECTS.drakhavn.pay); assert.equal(d.canStart(z), false); const e = set('Norse'); e.me.life = n; assert.equal(e.calls()[0].of.length, 1, 'never more than it costs'); refused(e, () => go(e, { tributes: [0, 1] }));
});
test('Trooper: as long as one stands another one lands each turn, the strongest first, but not beside the tank; the tank fires them off one by one', () => {
  const d = open('Trooper'), next = () => { d.finish(); return d.finish(); }; d.minds = [() => null, () => null]; d.me.field = Array(5).fill(null); d.foe.deck = d.foe.deck.map((c) => ({ ...c, type: 'spell', kind: 'mend', slug: undefined })); d.foe.hand = []; assert.ok(!next().some((e) => e.e === 'rise'), 'nobody lands on an empty table');
  d.me.field[0] = mon('salvard', { hidden: true, pos: 'def' }); const e = next().find((x) => x.e === 'rise'); assert.deepEqual([e.slug, e.from, d.me.field[e.z].pos], ['meteorn', 'deck', 'def']); next(); assert.equal(d.me.field.filter(Boolean).length, 3); assert.ok(d.calls()[0].ok); d.do({ a: 'call', as: d.me.extra[0].id }); assert.ok(!next().some((x) => x.e === 'rise'), 'the tank is there');
  const z = stands(d); d.foe.field[1] = mon('clubossus'); d.foe.field[2] = mon('bun', { hidden: true, pos: 'def' }); assert.deepEqual(d.marks(d.me.field[z]), [1]); d.do({ a: 'power', z, at: 1 }); assert.equal(d.foe.field[1], null, 'however strong it is'); assert.ok(d.canAttack(z)); assert.equal(d.me.field[z].parts.length, 2);
});
test('Magician: every spell spills an ink creature as long as there is a place, only Write and the traps do not; ink alone pays, and the great book lives on it', () => {
  const d = set('Magician', { less: 1 }), l = ['mend', 'sign', 'mirror'].map(spell), ink = () => d.me.field.filter((m) => m?.token).length; d.me.field[4] = mon('snaptome'); d.me.hand.push(...l); assert.equal(d.calls()[0].missing[0], 'blottle', 'a comrade is no ink'); d.do({ a: 'play', id: l[2].id }); assert.equal(ink(), 1); d.do({ a: 'play', id: l[0].id }); assert.equal(ink(), 2); d.do({ a: 'play', id: l[1].id }); assert.equal(ink(), 4, 'two at once'); assert.equal(d.canPlay(spell('sign')), false, 'no room');
  const had = d.me.hand.length; go(d); const z = stands(d); assert.equal(ink(), 2); assert.equal(d.cards.blottle.role, 'token', 'the mark must not get lost again'); assert.ok(!d.me.grave.some((c) => c.slug), 'ink is no card'); assert.equal(d.me.hand.length, had - 1); d.do({ a: 'power', z, tributes: [d.gives(z)[0]] }); assert.equal(ink(), 1); assert.equal(d.me.hand.length, had); assert.equal(d.canStart(z), false); refused(d, () => d.do({ a: 'power', z, tributes: [4] }));
  const e = set('Magician'); e.me.field = Array(5).fill(null); const c = spell('sign'); e.me.hand = [c]; e.do({ a: 'play', id: c.id }); assert.equal(e.me.field.filter((m) => m?.token).length, 2, 'two at once');
});
test('Undead: a teacher who is summoned brings a pupil, from the hand before the deck; only pupils pay, and she sends one home for a rival monster', () => {
  const d = set('Undead', { less: 1 }), t = hand('foliander'), k = hand('hushby'); d.me.hand = [t, k]; d.me.field[4] = mon('catafalco'); assert.equal(d.calls()[0].ok, false, 'a teacher does not pay'); const ev = d.do({ a: 'summon', id: t.id }); assert.deepEqual(ev.map((e) => e.e), ['summon', 'effect', 'rise']); assert.equal(ev.at(-1).from, 'hand'); assert.equal(d.me.hand.length, 0); assert.equal(d.me.field.filter((m) => m?.id === k.id)[0].pos, 'def');
  go(d); const z = stands(d); assert.equal(d.me.field.filter((m) => m && d.info(m).level === 4).length, 2, 'the teachers stay'); d.foe.field[0] = mon('patty'); d.foe.field[1] = mon('clubossus'); assert.deepEqual(d.marks(d.me.field[z]), [0]); d.do({ a: 'power', z, at: 0 }); assert.equal(d.foe.field[0], null); assert.equal(d.me.field[z].parts.length, 2);
  const e = set('Undead', { less: 3 }), c = hand('umbrisse'); e.me.hand = [c]; assert.equal(e.do({ a: 'summon', id: c.id }).at(-1).from, 'deck'); const f = set('Undead', { less: 3 }), h = hand('umbrisse'); f.me.hand = [h]; f.do({ a: 'summon', id: h.id, hidden: true }); assert.equal(f.me.field.filter(Boolean).length, 1, 'not one that is set');
});
test('Raise the Yard: two pupils, from the graveyard before the deck', () => { const d = set('Undead', { less: 3 }), c = spell('sign'), dead = hand('hushby'); d.me.hand = [c]; d.me.grave = [hand('catafalco'), dead]; const ev = d.do({ a: 'play', id: c.id }); assert.deepEqual(ev.slice(1).map((e) => e.from), ['grave', 'deck']); assert.ok(d.me.field.some((m) => m?.id === dead.id)); assert.deepEqual(d.me.field.filter(Boolean).map((m) => m.pos), ['def', 'def']); });
test('Bird: two fly up together, nobody reaches them and nobody guards; as the next turn begins the condor comes down and may attack', () => {
  const d = set('Bird'), quiet = () => { d.minds = [() => null, () => null]; d.foe.deck = d.foe.deck.map((c) => ({ type: 'spell', kind: 'mend', id: c.id })); }; quiet(); d.phase = 'battle'; const ev = go(d); assert.deepEqual(ev.map((e) => e.e), ['style', 'soar', 'soar']); assert.ok(d.me.field.every((m) => !m)); assert.equal(d.calls()[0].why, 'one', 'one flight at a time');
  d.finish(); d.foe.field[0] = null; d.me.field[1] = mon('bun'); assert.ok(d.direct(1), 'the way is free'); const back = d.finish(), e = back.find((x) => x.air); assert.deepEqual([e.e, e.z, e.slug], ['summon', 0, 'kondorath']); assert.ok(d.canAttack(0)); assert.equal(d.ask, null, 'nobody can answer that'); d.foe.field = Array(5).fill(null);
  d.attack(0); assert.ok(d.canStart(0), 'also after its attack'); const up = d.do({ a: 'power', z: 0 }); assert.deepEqual(up.map((x) => x.e), ['effect', 'shed', 'soar']); assert.equal(d.me.field[0], null); assert.equal(stands(d), -1); d.finish(); d.finish(); assert.equal(stands(d), 0); assert.equal(d.me.field[0].parts.length, 1); assert.ok(d.canAttack(0));
  const f = set('Bird'); f.minds = [() => null, () => null]; go(f); f.me.field = [0, 1, 2, 3, 4].map(() => mon('pavorion')); f.finish(); f.finish(); assert.equal(stands(f), -1, 'no place: it waits in the air'); f.me.field[3] = null; f.finish(); f.finish(); assert.equal(stands(f), 3);
});
test('Egypt: two of the own fallen, the weakest first or whoever is chosen, go under the deck; only the pharaoh wraps what he beats, three at most', () => {
  const d = set('Egypt'), third = hand('papyrath'), ace = hand('khepharon'), deck_ = d.me.deck.length; d.me.grave.push(third, ace, spell('mend')); const [x] = d.calls(), ids_ = x.of.map((y) => y.id), g = d.trade(x.card, x.of, { id: third.id }); assert.ok(!ids_.includes(third.id)); assert.ok(g.some((y) => y.id === third.id)); assert.equal(d.trade(x.card, x.of, { id: ace.id }), null, 'an ace never pays');
  const ev = go(d, { ids: g.map((y) => y.id) }); assert.deepEqual(ev.map((e) => e.e), ['spell', 'offer', 'offer', 'summon']); assert.equal(d.me.deck.length, deck_ + 2); assert.ok(d.me.deck.some((c) => c.id === third.id)); assert.equal(d.me.grave.filter((c) => c.slug).length, 2); const full = set('Egypt'); full.me.field = Array.from({ length: 5 }, () => mon('selkarth')); assert.equal(full.calls()[0].why, 'room');
  d.minds = [() => null, () => null]; d.foe.life = 99999; const z = stands(d), hit = (t, slug = 'bun', o) => { d.me.field[z].attacked = false; d.foe.field[t] = mon(slug, o); return d.attack(z, t); }; const l = hit(1); assert.ok(l.some((e) => e.e === 'wrap' && e.p === 1 && e.z === 1)); assert.equal(d.foe.tomb[1], 'bun'); assert.equal(d.foe.grave.at(-1).slug, 'bun', 'the card itself stays with its owner'); assert.equal(d.vacant(1, 1), false);
  assert.ok(!hit(0, 'bun', { token: true }).some((e) => e.e === 'wrap'), 'a servant is dust'); d.me.field[4] = mon('mantepher'); d.foe.field[0] = mon('bun'); assert.ok(!d.attack(4, 0).some((e) => e.e === 'wrap'), 'only the pharaoh'); hit(2); hit(3); assert.ok(!hit(4).some((e) => e.e === 'wrap')); assert.equal(d.foe.tomb.filter(Boolean).length, 3);
  const e = set('Egypt'); go(e); e.minds = [() => null, () => null]; e.finish(); e.me.field[2] = mon('patty'); e.attack(2, stands(e, 0)); assert.equal(e.me.tomb[2], 'patty', 'in defence of his own too');
});
test('Dino: a dinosaur of the table eats a fallen rival monster, no ace and no fused one, and stands there as the great one; the prey lies under its owner\u2019s deck', () => {
  const d = set('Dino'), prey = d.foe.grave[0], other = hand('bun'), big = [hand('megalorn'), hand('ashkarion'), spell('mend')]; d.foe.grave = [...big]; assert.equal(d.calls()[0].missing.length, 1, 'nothing to eat'); assert.equal(d.cards[d.calls()[0].missing[0]].deck, 'Dragon', 'what is missing is a rival'); d.foe.grave.push(prey, other); const [x] = d.calls(); assert.deepEqual(x.of, [{ z: 0 }, { id: other.id }], 'the weakest first'); const n = d.foe.deck.length;
  const ev = go(d, { tributes: [0], ids: [prey.id] }); assert.deepEqual(ev.map((e) => e.e), ['spell', 'offer', 'destroy', 'summon']); assert.equal(d.foe.deck.length, n + 1); assert.equal(d.foe.deck.at(-1).id, prey.id); assert.equal(stands(d), 0); assert.ok(d.me.grave.some((c) => c.slug === 'pipraptor'));
  d.minds = [() => null, () => null]; const m = d.me.field[0], was = d.atk(0, m); d.foe.field[1] = mon('bun'); d.attack(0, 1); assert.equal(d.atk(0, m), was + EFFECTS.regnath.n);
});
test('Racer: a three leads, a four follows, no other sum will do; the ace comes to the place of the leader and strikes in the same battle', () => {
  const d = set('Racer'); d.me.field = [mon('behemotor'), mon('endurion'), mon('driftara'), null, null]; d.foe.life = 99999; assert.ok(d.calls()[0].ok); d.attack(0); d.attack(2); const [x] = d.calls(); assert.deepEqual(x.of, [{ z: 2 }, { z: 0 }], 'whoever has attacked goes first'); go(d); assert.equal(stands(d), 2); assert.ok(d.canAttack(2));
  d.foe.field[0] = mon('bun', { pos: 'def' }); const life = d.foe.life; d.attack(2, 0); assert.equal(life - d.foe.life, 2900 - d.info({ slug: 'bun' }).defense, 'what is more than the shield is lost as life'); assert.equal(d.me.grave.filter((c) => c.slug).length, 2);
  for (const l of [['driftara', 'kartouche'], ['behemotor', 'endurion', 'quartermane'], ['driftara']]) { const e = set('Racer'); e.me.field = [0, 1, 2, 3, 4].map((z) => (l[z] ? mon(l[z]) : null)); assert.equal(e.calls()[0].missing.length, 1, l.join()); }
});
test('Sports: the goalkeeper on the table and two players, one of them perhaps from the hand; as the captain comes another player runs on beside him', () => {
  const d = set('Sports'); d.me.field[0] = null; d.me.hand.push(hand('holdfast')); assert.deepEqual(d.calls()[0].missing, ['holdfast'], 'he has to stand there'); d.me.field[0] = mon('holdfast'); d.me.field[1] = null; d.me.hand.push(hand('hardknock')); assert.equal(d.calls()[0].ok, false, 'only one from the hand'); d.me.field[1] = mon('skyhook');
  d.minds = [reply, reply]; const n = d.me.deck.length, ev = go(d), z = stands(d); assert.equal(z, 0); assert.ok(ev.some((e) => e.e === 'effect' && e.slug === 'overtime')); assert.equal(d.me.deck.length, n - 1); assert.equal(d.me.field.filter(Boolean).length, 2);
  for (let s = 0; s < 12; s++) for (const p of [0, 1]) { const e = new Duel(soon, deck(p ? 'Dragon' : 'Sports'), deck(p ? 'Sports' : 'Dragon'), s, p ? ['Dragon', 'Sports'] : ['Sports', 'Dragon']); assert.ok(e.side[p].hand.some((c) => c.slug === 'holdfast'), 'in every first hand'); }
});
test('Substitution: the goalkeeper if he is missing, else the strongest other player, ready to attack', () => {
  const d = set('Sports'), c = spell('sign'), e = spell('sign'); d.me.hand = [c, e]; d.me.field = [mon('kickstar', { attacked: true }), mon('hardknock', { attacked: true }), null, null, null]; d.me.deck = ['quickstep', 'holdfast', 'skyhook', 'kickstar'].map(hand); d.do({ a: 'play', id: c.id, z: 0 }); assert.equal(d.me.field[0].slug, 'holdfast'); d.do({ a: 'play', id: e.id, z: 1 }); assert.equal(d.me.field[1].slug, 'skyhook'); assert.ok(d.canAttack(1));
  assert.deepEqual(d.me.deck.slice(-2).map((x) => x.slug), ['kickstar', 'hardknock']); d.me.field[2] = mon('overtime'); assert.deepEqual(d.aims({ kind: 'sign' }), [0, 1], 'the captain stays');
});
test('Starship: only the scout has to stand there, the two ships may both come from the hand', () => {
  const d = set('Starship'); d.me.field = [null, null, mon('vigilette', { hidden: true, pos: 'def' }), null, null]; d.me.hand = [hand('hangarde'), hand('bombarque'), hand('corvantis')]; const [x] = d.calls(); assert.ok(x.ok); assert.equal(x.of.filter((y) => y.id).length, 2); go(d); assert.equal(stands(d), 2); assert.equal(d.me.hand.length, 1);
  const e = set('Starship'); e.me.field = [mon('hangarde'), mon('bombarque'), null, null, null]; e.me.hand = [hand('corvantis')]; assert.equal(e.calls()[0].ok, false, 'a scout in the hand calls nobody');
});
test('Dawnkeel: once a turn her mark lies on an open rival monster; it is weaker for every monster on her side, as long as she stands', () => {
  const d = set('Starship'), n = EFFECTS.dawnkeel.n; go(d); const z = stands(d), big = mon('clubossus'), low = mon('patty', { pos: 'def' }), as = (m) => [d.atk(1, m), d.def(1, m)], was = [as(big), as(low)], mark = (at) => d.do({ a: 'power', z, at }); d.me.field = d.me.field.map((m, i) => (i === z ? m : null)); d.me.field[4] = mon('velocyne'); d.foe.field = [big, low, mon('bun', { hidden: true, pos: 'def' }), null, null];
  assert.deepEqual(d.marks(d.me.field[z]), [0, 1]); refused(d, () => mark(2)); const ev = mark(0); assert.deepEqual(ev.map((e) => e.e), ['effect', 'aim']); assert.deepEqual([as(big), as(low)], [was[0].map((x) => x - 2 * n), was[1]]); refused(d, () => mark(1)); assert.ok(d.canAttack(z), 'beside the attack'); d.me.field[4] = null; assert.equal(as(big)[0], was[0][0] - n, 'every monster lost is a gun less');
  d.finish(); assert.equal(d.atk(0 + 1, big), was[0][0] - n, 'also in the rival\u2019s turn'); d.finish(); assert.deepEqual(d.marks(d.me.field[z]), [1]); mark(1); assert.deepEqual(as(big), was[0], 'there is one mark'); d.me.field[z].hidden = true; assert.deepEqual(as(low), was[1]); d.me.field[z].hidden = false; assert.notDeepEqual(as(low), was[1]); d.destroy(0, z, 'effect'); assert.equal(d.me.mark, undefined, 'it goes out with her');
  const e = set('Starship'); go(e); const q = stands(e); e.minds = [reply, reply]; e.foe.field = [mon('patty', { plus: 1000 }), null, null, null, null]; for (let i = 0; i < 20 && e.player === 0 && e.winner === null; i++) { const f = think(e); f ? f() : e.finish(); } assert.equal(e.side[1].field[0], null, 'the computer marks the one that stands in the way, and beats it'); assert.ok(e.side[0].field[q]);
});
test('Shadow: only behind the lantern; whoever lies face-down turns over first, from left to right, each with its trick', () => {
  const d = set('Shadow'), down = { hidden: true, pos: 'def' }; d.me.field = [mon('kurohane'), mon('origamune'), mon('shizuren'), null, null]; assert.deepEqual(d.calls()[0].missing, ['chochinra']); d.me.field = [mon('sarakappa', down), null, mon('chochinra', down), null, mon('shizuren', down)]; d.foe.hand = [spell('mend')]; d.foe.field[1] = mon('clubossus');
  const n = d.me.deck.length, ev = go(d); assert.deepEqual(ev.filter((e) => e.forced).map((e) => e.z), [0, 2, 4]); assert.deepEqual(ev.filter((e) => e.e === 'effect').map((e) => e.slug), ['sarakappa', 'chochinra', 'shizuren']); assert.equal(stands(d), 2, 'where the lantern stood'); assert.equal(d.foe.hand.length, 0); assert.equal(d.me.deck.length, n - 1); assert.equal(d.foe.field[1].stuck > 0, true); assert.equal(d.me.grave.filter((c) => c.slug).length, 3);
  const e = set('Shadow'); e.me.field = [mon('shizuren', down), mon('sarakappa', down), null, null, null]; const k = e.me.deck.length; e.turnTo(0); assert.equal(e.me.field[1].hidden, true, 'alone only its own trick'); assert.equal(e.me.deck.length, k - 1);
  const two = set('Shadow'); two.me.field = [mon('chochinra'), mon('chochinra'), mon('kurohane'), null, null]; assert.ok(two.calls()[0].ok, 'a second lantern may follow');
});
test('Moonless Arrival: the lantern first if none is on the table, face-down, and it may turn over at once', () => {
  const d = set('Shadow'), c = spell('sign'), e = spell('sign'); d.me.field = Array(5).fill(null); d.me.hand = [c, e]; d.me.deck = ['shizuren', 'chochinra', 'chochinra', 'kurohane'].map(hand); d.do({ a: 'play', id: c.id }); const z = d.me.field.findIndex(Boolean); assert.deepEqual([d.me.field[z].slug, d.me.field[z].hidden, d.canTurn(z)], ['chochinra', true, true]); d.do({ a: 'play', id: e.id }); assert.deepEqual(d.me.field.filter(Boolean).map((m) => m.slug).sort(), ['chochinra', 'shizuren']);
});
test('Clockwork: once a turn a gear from the hand or the table moves the clock by its level; past twelve it runs on, and at exactly twelve he comes', () => {
  const d = set('Clockwork'), l = ['tickit', 'cuculore', 'tintamar'].map(hand); d.me.field = [mon('clepsamir'), null, null, null, null]; d.me.hand = [...l]; d.me.count = 0; assert.equal(d.calls()[0].missing.length, 3); assert.deepEqual([...l.map((c) => d.winds({ id: c.id })), d.winds({ z: 0 }), d.winds({ z: 1 })], [3, 4, 5, 4, null]);
  const ev = d.do({ a: 'wind', id: l[0].id }); assert.deepEqual(ev.map((e) => e.e), ['drop', 'count']); assert.equal(d.me.count, 3); assert.equal(d.me.grave.at(-1).slug, 'tickit'); assert.equal(d.me.summoned, false); refused(d, () => d.do({ a: 'wind', id: l[1].id })); refused(d, () => d.do({ a: 'wind', z: 0 })); const next = () => { d.finish(); d.finish(); d.ask = null; };
  next(); d.do({ a: 'wind', z: 0 }); assert.equal(d.me.count, 7); assert.equal(d.me.field[0], null); next(); d.me.field = Array(5).fill(null); d.foe.field = [mon('clubossus'), mon('bun', { hidden: true, pos: 'def' }), null, null, null]; const [x] = d.calls(); assert.deepEqual(x.of, [{ id: l[2].id }]); assert.ok(cleanAction({ a: 'wind', id: 3 })); assert.ok(cleanAction({ a: 'wind', z: 0 }));
  const end = d.do({ a: 'wind', id: l[2].id }); assert.ok(stands(d) >= 0); assert.equal(d.me.count, 0); assert.ok(end.some((e) => e.e === 'bell')); assert.equal(d.foe.field[0], null); assert.ok(d.foe.field[1], 'what lies face-down hears nothing'); next(); d.me.hand = [hand('tickit')]; assert.equal(d.winds({ id: d.me.hand[0].id }), null, 'not while he stands');
  const e = set('Clockwork'), four = hand('cuculore'); e.me.count = 10; e.me.hand = [four]; assert.equal(e.calls()[0].missing.length, 3); e.do({ a: 'wind', id: four.id }); assert.equal(e.me.count, 2, 'ten and four is two'); const f = set('Clockwork'), five = hand('tintamar'); f.me.field = f.me.field.map(() => mon('tickit')); f.me.hand = [five]; assert.equal(f.winds({ id: five.id }), null, 'no place for him'); f.me.barred = true; assert.equal(f.winds({ z: 0 }), null);
});

// A hand gear costs less than a fresh field gear, but cannot make a place for the ace.
function atSeven(p = 0, attacked = false) {
  const d = p ? open('Fish', 'Clockwork') : open('Clockwork', 'Fish');
  d.player = p; d.turn = 5 + p; d.ask = null; d.phase = attacked ? 'battle' : 'main';
  d.me.count = 7; d.me.pulled = false; d.me.hand = [hand('tintamar'), hand('tickit')];
  d.me.field = [mon('tintamar', { attacked }), mon('tickit'), mon('cuculore'), mon('clepsamir'), mon('tickit')];
  return d;
}

test('Clockwork chooses a gear that frees a zone at twelve, on either seat, before and after an attack', () => {
  for (const p of [0, 1]) for (const attacked of [false, true]) {
    const d = atSeven(p, attacked), paid = d.me.field[0].id, spare = d.me.hand[0], [x] = d.calls();
    assert.equal(d.free(p), undefined); assert.equal(x.ok, true); assert.deepEqual(x.of, [{ z: 0 }]); assert.deepEqual(d.hails(), [x]);
    assert.equal(d.winds({ z: 0 }), 12); assert.equal(d.winds({ id: spare.id }), null);
    const blocked = d.recipe(x.card, undefined, p, [{ id: spare.id }]);
    assert.equal(blocked.why, 'room'); assert.equal(blocked.ok, false); assert.deepEqual(blocked.of, [{ id: spare.id }]);
    assert.equal(d.trade(x.card, x.of, { id: spare.id }), null);
    refused(d, () => d.do({ a: 'call', p, as: x.card.id, ids: [spare.id] }));
    const action = { a: 'call', as: x.card.id, tributes: [0], ids: [] };
    assert.deepEqual(cleanAction(action), action);
    const ev = d.do({ ...action, p }); assert.deepEqual(ev.filter((e) => e.e === 'count').map((e) => e.now), [12, 0]);
    assert.equal(stands(d, p), 0); assert.equal(d.me.field[0].id, x.card.id); assert.equal(d.me.grave.at(-1).id, paid);
    assert.equal(d.me.hand[0].id, spare.id); assert.equal(d.me.pulled, true);
  }
});

test('Clockwork counts a tomb as occupied, allows another matching gear and keeps the real room lock', () => {
  const d = atSeven(), id = d.me.hand[0].id; d.me.field[4] = null; d.me.tomb[4] = 'tickit';
  assert.equal(d.free(0), undefined); const [x] = d.hails(); assert.deepEqual(x.of, [{ z: 0 }]);
  d.me.field[3] = mon('tintamar'); assert.deepEqual(d.trade(x.card, x.of, { z: 3 }), [{ z: 3 }]);
  d.me.field[0] = mon('tickit'); d.me.field[3] = mon('clepsamir');
  assert.deepEqual(d.hails(), []); assert.equal(d.calls()[0].why, 'room'); assert.deepEqual(d.calls()[0].of, [{ id }]);
  refused(d, () => d.do({ a: 'call', as: x.card.id }));
});

test('Clockwork still prefers a spent gear, then a hand gear when there is room', () => {
  for (const attacked of [false, true]) {
    const d = atSeven(0, attacked), id = d.me.hand[0].id; d.me.field[4] = null;
    const [x] = d.hails(), field = { z: 0 }, fromHand = { id };
    assert.deepEqual(x.of, [attacked ? field : fromHand]);
    assert.deepEqual(d.trade(x.card, x.of, attacked ? fromHand : field), [attacked ? fromHand : field]);
    assert.equal(d.trade(x.card, x.of, { id: d.me.hand[1].id }), null);
    d.do({ a: 'call', as: x.card.id }); assert.equal(stands(d), attacked ? 0 : 4);
    assert.equal(d.me.hand.some((c) => c.id === id), attacked);
  }
});

test('a duel of today that was put away comes back as it was, for every deck', () => {
  for (const style of new Set(Object.values(all).map((c) => c.deck))) {
    const foe = style === 'Fish' ? 'Dragon' : 'Fish', of = (n) => buildDeck(Object.values(all).filter((c) => c.deck === n), n), d = new Duel(Object.values(all), of(style), of(foe), 3, [style, foe]), was = JSON.stringify(d.side);
    renew(d); assert.equal(JSON.stringify(d.side), was, style);
  }
});
test('a blow is told beforehand also where an ace has its own way of falling', () => { // see Duel.forecast
  const at = (way, foe) => { const d = set(way); go(d); d.minds = [() => null, () => null]; const z = stands(d); d.foe.field = [null, null, null, null, null]; d.foe.field[1] = mon(foe[0], foe[1]); return [d, z, d.strike(0, d.me.field[z])]; }, big = (n) => ['clubossus', { plus: n }];
  { const [d, z, A] = at('Myth', big(4000)), f = d.forecast(z, 1); assert.deepEqual([f.mine, f.theirs, f.foe], [[], [], 0], 'columns carry him: he stays'); assert.equal(f.me, A - d.atk(1, d.foe.field[1])); d.destroy(0, d.columns(0)[0], 'effect'); d.destroy(0, d.columns(0)[0], 'effect'); assert.deepEqual(d.forecast(z, 1).mine, [z], 'without them he falls'); }
  { const [d, z] = at('Candy', big(6000)); assert.deepEqual(d.forecast(z, 1).mine, [], 'the top tier takes the blow'); d.me.field[z].parts = []; assert.deepEqual(d.forecast(z, 1).mine, [z]); }
  { const [d, z] = at('Fish', big(4000)); assert.deepEqual(d.forecast(z, 1).mine, [z], 'its sharks swim free, it is gone all the same'); }
  { const [d, z] = at('Arcade', ['pipraptor']), one = d.forecast(z, 1); d.do({ a: 'power', z }); assert.deepEqual(d.forecast(z, 1), one, 'who may strike twice is told one blow'); d.do({ a: 'attack', z, t: 1 }); assert.ok(d.canAttack(z)); assert.deepEqual(d.forecast(z, null), { mine: [], theirs: [], me: 0, foe: -d.strike(0, d.me.field[z]) }, 'and then the next'); }
});

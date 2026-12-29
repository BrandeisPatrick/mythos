import test from 'node:test';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { CALL, Duel, buildDeck, isAce, think, reply, STYLES } from './rules.js';
import { soon } from './cast.js'; import { why } from './why.js';

const names = Object.keys(STYLES).filter((n) => soon.filter((c) => c.deck === n).length >= 6), decks = Object.fromEntries(names.map((n) => [n, buildDeck(soon.filter((c) => c.deck === n), n)]));
test('whatever cannot be done says why, and whatever can be done says nothing', () => {
  const seen = new Map(), fits = (no, can, what) => { assert.equal(no === undefined, can, `${what}: ${JSON.stringify(no)}`); if (no) { const say = typeof no === 'string' ? no : `cost ${no.cost}${no.rider ? ' or rider' : ''}`; seen.set(say, (seen.get(say) ?? 0) + 1); } };
  for (let s = 1; s <= 184; s++) {
    const two = [names[s % names.length], names[(s * 7 + 3) % names.length]], d = new Duel(soon, decks[two[0]], decks[two[1]], s, two); d.minds = [reply, reply]; d.begin();
    for (let i = 0; d.winner === null && i < 2000; i++) {
      for (const c of [...d.me.hand, ...d.me.back.filter((b) => b && !b.up && !b.slug)]) {
        const no = why(d, c); if (c.type === 'monster') { if (d.me.style === 'Clockwork') fits(no.Wind, d.winds({ id: c.id }) !== null, `${c.slug} Wind`); if (d.me.style === 'Tech') fits(no.Dock, d.canDock(c), `${c.slug} Dock`); else if (d.me.style === 'Candy' && d.me.field.some((m) => d.has(m, 'tiers'))) fits(no.Dock, d.canDock(c), `${c.slug} Dock`); else assert.equal(no.Dock, undefined); fits(no.Summon, d.canSummon(c) && d.openly(c), `${two} ${c.slug} Summon`); fits(no.Set, d.canSummon(c), `${c.slug} Set`); continue; }
        const trap = ['mirror', 'pit', 'deny'].includes(c.kind); if (!trap) fits(no.Play, d.canPlay(c), `${two} ${c.kind} Play`); if (d.me.hand.includes(c) && d.answers(c)) fits(no.Set, d.canSet(c), `${c.kind} Set`);
      }
      for (const [z, m] of d.me.field.entries()) if (m) { const no = why(d, z); if (m.pos === 'atk') fits(no.Attack, d.canAttack(z), `${two} ${m.slug} Attack`); fits(no.Turn, d.canTurn(z), `${m.slug} Turn`); if (d.fx(m)?.when === 'main') fits(no.Power, d.canStart(z), `${two} ${m.slug} Power`); if (d.me.style === 'Clockwork' && !m.token && !isAce(d.info(m))) fits(no.Wind, d.winds({ z }) !== null, `${m.slug} Wind`); if (no.by !== undefined) assert.ok(d.foe.field[no.by], 'somebody stands there'); }
      for (const x of d.calls()) { const way = CALL[STYLES[d.me.style].call]; fits(why(d, x).Call, x.ok && (!!way.free || d.me.hand.some((c) => c.kind === 'make')), `${two} ${x.card.slug} Call`); }
      const f = think(d); f ? f() : d.finish();
    }
  }
  assert.ok(seen.size > 30, [...seen.keys()].join(', ')); for (const x of ['You already summoned this turn', 'cost 2', 'cost 2 or rider', 'No open zone', 'Only face-down this turn', 'Has attacked this turn', 'Effect already used', 'No attack in the first turn', 'Cannot attack this turn', 'Has just arrived', 'No target to destroy', 'Available from your second turn', 'Already on the field', 'Already used this turn', 'One small shark is missing', 'Wind the clock to twelve', 'No Sunrise in your hand', 'Carries the sun', 'Holdfast is missing', 'You need a face-up machine']) assert.ok(seen.has(x), `never said: ${x}`);
  assert.ok(!seen.has('No valid target'), 'every card has its own reason'); for (const x of seen.keys()) assert.ok(x.length <= 34, `${x}: too long to be read at a glance`);
  if (process.env.SHOW) console.log([...seen].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${n} ${k}`).join('\n'));
});
test('what the fan says is missing is always a card of this game', () => { // on the list the game loads, which has fewer monsters than the rules know
  const list = JSON.parse(fs.readFileSync(new URL('../assets/monsters/index.json', import.meta.url))); let n = 0;
  for (const deck of ['Topology', 'Kitchen', 'Dragon', 'Hero']) for (const one of [null, ...list.filter((c) => c.deck === deck && !c.extra)]) {
    const d = new Duel(list, buildDeck(list.filter((c) => c.deck === deck), deck), buildDeck(list.filter((c) => c.deck === 'Fish'), 'Fish'), 1, [deck, 'Fish']); d.me.hand = []; if (one) d.me.field[0] = { id: 9001, slug: one.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 };
    for (const x of d.calls(0)) for (const slug of x.missing) { n++; assert.ok(d.cards[slug], `${deck}: ${slug} is missing, but nobody knows him`); }
  }
  assert.ok(n > 20);
});

// The pages of the decks tell the story of docs/STORIES.md, and what they show is what the rules do.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { WALK, ROAD, SAY, VIEW, six, ace, joins, rule, kin, pack, plain } from './decks.js';
import { RULES, STYLES, NEEDS, LOOPS, buildDeck, knit, LIKE } from './rules.js';
import { DECK, titleOf, short } from '../viewer/look.js';

const cards = JSON.parse(fs.readFileSync(new URL('../assets/monsters/index.json', import.meta.url))).map(knit), who = Object.fromEntries(cards.map((c) => [c.slug, c])), decks = [...new Set(cards.map((c) => c.deck))];
const story = Object.fromEntries(fs.readFileSync(new URL('../docs/STORIES.md', import.meta.url), 'utf8').split('\n## ').slice(1).map((x) => { const units = /\*\*Units:\*\* (.+)/.exec(x)[1], play = /\*\*Play:\*\* (.+)/.exec(x)[1]; return [x.split('\n')[0].trim(), { play, steps: units.split(' > ').map((y) => y.split(' · ')) }]; }));
const name = (slug) => short(who[slug]), same = (a, b, say) => assert.deepEqual([...a].sort(), [...b].sort(), say);

test('every deck has its place on the wall and on the road, its line and its frame', () => {
  same(WALK, decks); same(ROAD, decks); same(Object.keys(VIEW), decks); for (const d of WALK) { assert.ok(SAY[d].length > 8 && SAY[d].length <= 40, d); assert.ok(story[titleOf(d)], `${d} has a story`); assert.ok(DECK[d]); }
});
test('six to eight monsters, the greatest last', () => { for (const d of WALK) { const l = six(d, cards), drawn = l.filter((c) => c.role !== 'token'); const n = drawn.length < 6 ? l.length : drawn.length; assert.ok(n >= 6 && n <= 8, `${d}: ${n}`); /* servants beside a full six are helpers */ assert.ok(RULES.tributes(ace(d, cards).level) === 2, d); assert.ok(l.every((c, i) => !i || LOOPS[c.slug] || RULES.tributes(l[i - 1].level) <= RULES.tributes(c.level)), d); } });
test('who becomes whom is what the story says', () => {
  for (const d of WALK) {
    const { steps, play } = story[titleOf(d)], all = joins(d, cards), told = steps.flat(), first = steps[0], later = steps.slice(1).flat(); assert.ok(all.length, d);
    for (const j of all) for (const s of j.to) assert.ok(later.includes(name(s)), `${d}: ${name(s)} comes of others in the story`);
    if (all.some((j) => j.to.some((s) => NEEDS[s] || LOOPS[s]))) { for (const j of all) { const [to] = j.to; if (NEEDS[to]) assert.ok(j.from.every((s) => NEEDS[to].includes(s) || NEEDS[s]?.every((x) => NEEDS[to].includes(x))), d); else assert.equal(j.from.reduce((n, s) => n + LOOPS[s], 0), LOOPS[to], d); for (const s of j.from) assert.ok(told.includes(name(s)), `${d}: ${name(s)}`); } continue; }
    if (STYLES[d].ace) { // what the rules lack on an empty table, against the sentence about the play: so many, or one and so many others
      const n = all[0].many, num = ['no', 'one', 'two', 'three', 'four']; assert.deepEqual(all[0].to, [STYLES[d].ace], d); assert.ok(all[0].from.every((s) => told.slice(0, -1).includes(name(s)) || who[s].role === 'token' /* ink stands in the sentence about the play, not among the six */), d); assert.equal(name(STYLES[d].ace), told.at(-1), d); if (n > 1 && STYLES[d].n !== 12) assert.match(play, new RegExp(`\\b(${num[n]}|${num[n - 1]})\\b`, 'i'), `${d}: ${n}`); continue;
    }
    if (who[all[0].from[0]].role === 'token') assert.match(play, new RegExp(['', 'one', 'two', 'three', 'four'][all[0].many]), d); else same(all[0].from.map(name), first, d); // a school: its pupils stand in the sentence about the play
    assert.deepEqual(all[0].to.map(name), who[all[0].to[0]].role === 'form' ? all[0].to.map(name) : later, `${d}: the order of the great ones`); same(all[0].to.map(name), later, d);
  }
});
test('the row of a deck can be played as it stands there', () => {
  for (const d of WALK) {
    const row = rule(d, cards), S = STYLES[d]; assert.ok(row.length >= 3 && row.length <= 9, d); assert.equal(row.at(-2), '>', d); const slugs = row.map(plain).filter((x) => who[x]); assert.ok(slugs.every((s) => who[s].deck === d), d); assert.equal(row.includes('make'), !!S.make, d);
    if (S.ace) { const n = row.filter((x) => x.length > 1 && x !== 'make').length - 1; assert.equal(n, joins(d, cards)[0].many, d); if (S.call === 'sum' && S.n === 12) assert.equal(slugs.slice(0, -1).reduce((q, s) => q + who[s].level, 0), 12, d); continue; }
    const to = row.at(-1), from = row.slice(0, row.indexOf('>')).filter((x) => who[x]); if (NEEDS[to]) same(from, NEEDS[to], d); else if (LOOPS[to]) assert.equal(from.reduce((n, s) => n + LOOPS[s], 0), LOOPS[to], d); else if (who[to].role !== 'form' && row.filter((x) => x === '>').length === 1) assert.equal(from.length, S.way === 'Parts' || S.way === 'School' ? S.n : RULES.tributes(who[to].level), d);
  }
});
test('a card names whom it belongs to', () => { for (const d of WALK) for (const c of six(d, cards)) { const r = kin(d, c.slug, cards); if (r) { assert.ok(r.map(plain).includes(c.slug), `${d} ${c.slug}`); assert.ok(r.every((x) => x.length === 1 || x === 'make' || x === 'fallen' || who[plain(x)].deck === d), c.slug); } } });
test('the spells on the page are those in the deck', () => { for (const d of WALK) { const l = pack(d, cards), built = buildDeck(cards.filter((c) => c.deck === d), LIKE[d] ?? d).filter((c) => c.type === 'spell'); assert.equal(l.reduce((n, x) => n + x.many, 0), built.length, d); assert.equal(l[0].kind, built.some((c) => c.kind === 'way') ? 'way' : STYLES[d].make ? 'make' : 'sign', d); assert.ok(l.slice(0, built.some((c) => c.kind === 'way') ? 3 : 2).every((x) => x.own), d); } });

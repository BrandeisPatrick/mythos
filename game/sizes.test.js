// Size tells the truth: inside a deck the monsters keep the order of size that people expect. Measured by how much of the picture each of them fills.
import test from 'node:test';
import assert from 'node:assert/strict';
import { all } from './cast.js';
import { factor, scaleOf } from './sizes.js';
import { STYLES } from './rules.js';

const C = Object.fromEntries(all.map((c) => [c.slug, c])), area = (slug) => C[slug].look.area * scaleOf(C[slug]) ** 2, tall = (slug) => C[slug].look.tall * scaleOf(C[slug]);
const ORDER = [ // from small to great; so far the decks of those who have their true size
  'rimelda frostvane ashkarion', 'dravenna cindermaw ashkarion', 'glacendra ashkarion', 'malleor carcharion rhincora megalorn', 'lodegar polarion', 'aurippos heliantheon', 'crostaceus torteron',
  'torulon catenyx trefyrn tetranyx pentavyrn nodurath', 'bombarque dawnkeel', 'alcyrix tytonelle pavorion kondorath', 'alcyrix rondivane kondorath',
  'balaenor kondorath', 'khepsol selkarth khepharon', 'gelbit draxelor', 'voxalier draxelor', 'snaptrix sylvagrand', 'medusync polarion', 'skaldvegg drakhavn',
];
test('inside a deck everybody is as big, beside the others, as people expect', () => {
  for (const l of ORDER) l.split(' ').forEach((x, i, o) => { assert.ok(C[x], x); if (i) assert.ok(area(o[i - 1]) < area(x), `${o[i - 1]} is smaller than ${x}`); });
});
test('the great one of a deck is the giant of its kind', () => {
  for (const c of all.filter((x) => STYLES[x.deck]?.ace === x.slug)) for (const x of all.filter((y) => y.deck === c.deck && y !== c)) assert.ok(area(c.slug) > area(x.slug) || tall(c.slug) > tall(x.slug) * 1.5, `${c.slug} over ${x.slug}`);
});
test('nobody shrinks out of sight', () => {
  for (const c of all) { const k = factor(c.slug); assert.ok(k >= 0.5 && k <= 1.5, `${c.slug} ${k}`); assert.ok(area(c.slug) > 0.4, c.slug); }
});

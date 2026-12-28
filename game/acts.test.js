// The tables of acts.js are changed by many hands. After a merge a row or a name can stand there twice, and the later one silently wins.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as ACTS from './acts.js';

const read = (f) => fs.readFileSync(new URL(f, import.meta.url), 'utf8'), known = new Set(JSON.parse(read('../assets/monsters/index.json')).map((c) => c.slug));
const code = read('./acts.js').replace(/\/\/.*$/gm, ''), twice = (l) => [...new Set(l.filter((x, i) => l.indexOf(x) !== i))];
const tables = [...code.matchAll(/(?:export )?const (\w+) = [^;]*?\{([^{}]*)\}/g)].map(([, name, body]) => [name, [...body.matchAll(/(?:^|[,{\n])\s*(\w+):/g)].map((m) => m[1])]).filter(([, keys]) => keys.length); // name: value, without tables in tables
const lists = [...code.matchAll(/const (\w+) = new Set\(\[([^\]]*)\]\)/g)].map(([, name, body]) => [name, [...body.matchAll(/'(\w+)'/g)].map((m) => m[1])]);
const force = code.match(/const FORCE = \{([^}]*)\}/)[1], struck = [...force.matchAll(/'([^']*)'/g)].flatMap((m) => m[1].split(' '));

test('no monster and no row stands twice in one table', () => {
  assert.ok(tables.some(([n]) => n === 'LEAVES') && tables.some(([n]) => n === 'FORCE') && lists.length > 1 && struck.length > 20, 'the tables were not found: has acts.js changed its shape?');
  for (const [name, keys] of [...tables, ...lists, ['FORCE', struck]]) assert.deepEqual(twice(keys), [], `${name}: twice`);
});
test('every name in them is a monster of the game', () => {
  for (const [name, keys] of [...tables.filter(([n]) => /^[A-Z]+$/.test(n) && n !== 'FORCE'), ...lists, ['FORCE', struck]]) assert.deepEqual(keys.filter((x) => !known.has(x)), [], `${name}: unknown`);
  for (const [, row, names] of force.matchAll(/(\w+): '([^']*)'/g)) for (const slug of names.split(' ')) assert.equal(ACTS.force({ slug }), row, `${slug} does not fall as its row in FORCE says`);
});
test('whoever strikes high comes down to a small enemy, and only to a small one', () => {
  for (const slug of known) { assert.equal(ACTS.stoop({ slug }, 1, 2.4), 0, slug); const d = ACTS.stoop({ slug }, 1, 1.4); assert.ok(d >= 0 && d <= 1.2, slug); }
  assert.ok(ACTS.stoop({ slug: 'skyhook' }, 1, 1.4) > 0.5);
});
test('against a thin small enemy some stand nearer and to the side, against all others nobody does', () => {
  for (const slug of known) { assert.deepEqual(ACTS.slim({ slug }, 2.4), [0, 0], slug); const [near, side] = ACTS.slim({ slug }, 1.4); assert.ok(near >= 0 && near < 0.9 && side >= 0 && side < 0.7, slug); }
});

// The pictures of the look: all of them are there, and docs/history/browser/site.mjs.txt takes them onto the website and into the list of the Home Screen.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { DECK } from '../viewer/look.js';
import { WALK } from './decks.js';

const root = new URL('../', import.meta.url), there = (f) => fs.existsSync(new URL(f, root)), { size, sign } = JSON.parse(fs.readFileSync(new URL('assets/look3/look.json', root))), decks = WALK;
test('every deck has its sign and its pictures', () => {
  assert.equal(decks.length, 23);
  for (const d of decks) { const n = d.toLowerCase(); assert.ok(DECK[d] && sign[n], `${d}: no sign`); for (const k of ['ace', 'small', 'face', 'lit', 'place']) assert.ok(there(`assets/look3/${k}_${n}.webp`), `${d}: ${k} is missing`); }
});
test('look.json names no picture that is missing', () => { for (const k of Object.keys(size)) assert.ok(there(`assets/look3/${/_/.test(k) ? k : `ace_${k}`}.webp`), k); });
test('the website gets all of it', () => {
  const code = fs.readFileSync(new URL('docs/history/browser/site.mjs.txt', root), 'utf8'), line = code.split('\n').find((l) => l.includes('look3') && l.includes('put(f)')), takes = new Function('f', `return ${/if \((.*)\) put\(f\);$/.exec(line)[1]};`), files = fs.readdirSync(new URL('assets/look3/', root)).map((f) => `assets/look3/${f}`);
  for (const f of files) assert.equal(!!takes(f), !/\/print_/.test(f), f); for (const f of ['game/look3.js', 'game/look3.css', 'game/drawer.js', 'game/drawer.css']) assert.ok(takes(f), f);
});

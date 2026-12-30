// Check the review list without importing or writing game assets.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {all} from '../game/cast.js';
import {WALK} from '../game/decks.js';
import {frameKind, grade, grades} from '../game/frames.js';
import {SPELLS, STYLES, spellOf} from '../game/rules.js';
import {titleOf} from '../viewer/look.js';

const list = fs.readFileSync('docs/qa/illustrations.tsv', 'utf8').trimEnd().split('\n').slice(1);
const roster = new Map(all.map(c => [c.slug, c]));
const local = ['field', 'sign', 'make', 'way'];
for (const deck of WALK) {
  for (const kind of local) {
    if (kind === 'make' && !STYLES[deck].make) continue;
    if (kind === 'way' && STYLES[deck].ace) continue;
    roster.set(kind + '_' + deck.toLowerCase(), {...spellOf(kind, deck), deck});
  }
}
for (const kind of Object.keys(SPELLS)) {
  if (!local.includes(kind)) roster.set(kind, {...SPELLS[kind], deck:'Shared'});
}

const sharp = process.argv.includes('--proofs') ? (await import('sharp')).default : null;
if (sharp) sharp.concurrency(1);

// The print includes transparent padding of 15% of the card width on each side.
async function checkProof(id, expected) {
  const {data,info} = await sharp('build/Atelier/prints/' + id + '.png')
    .extractChannel('alpha').raw().toBuffer({resolveWithObject:true});
  const {width, height} = info;
  const unit = width / 130, top = (height - 145.76 * unit) / 2;
  let pixels = 0;
  for (let i = 0; i < data.length; i++) {
    if (data[i] < 175) continue;
    const x = i % width, y = Math.floor(i / width);
    const dx = 15 * unit - Math.min(x, width - x - 1);
    const dy = top - Math.min(y, height - y - 1);
    pixels = Math.max(pixels, dx, dy);
  }
  if (frameKind(id.split('-')[0]) === 'spell') {
    assert.ok(pixels <= 1, id + ' has art beyond the spell window');
    const opaque = (x,y) => data[Math.round(top + y*unit)*width + Math.round((15+x)*unit)] >= 175;
    assert.ok(opaque(50,49) && opaque(4,49) && opaque(50,118), id + ' missing spell window or base');
    assert.ok(!opaque(4,8) && !opaque(4,118) && !opaque(96,118), id + ' rectangular spell edge');
  } else assert.equal((pixels / unit).toFixed(2), expected, id + ' overhang changed');
}

for (const row of list) {
  const [deck, title, slug, label, kind, rarity, pose, take, reach] = row.split('\t');
  const card = roster.get(slug);
  assert.ok(card, 'Unexpected or repeated illustration ' + slug);
  roster.delete(slug);
  assert.equal(deck, card.deck, slug);
  assert.equal(title, deck === 'Shared' ? 'Shared spells' : titleOf(deck), slug);
  assert.equal(label, card.slug ? card.name.split(',')[0] : card.name, slug);
  assert.equal(kind, card.slug ? (card.role === 'token' ? 'token' : 'monster') : 'spell', slug);
  assert.equal(rarity, grades[grade(card)].name, slug);
  assert.match(pose, /^\d+$/);
  assert.match(take, /^[A-Z]+$/);
  assert.ok(+reach >= 1 && +reach <= 15, slug);
  if (sharp) await checkProof([slug, pose, take].join('-'), reach);
}
assert.deepEqual([...roster.keys()], [], 'Missing review entries');
console.log(list.length, 'illustrations across', WALK.length, 'decks and shared spells' + (sharp ? ', including all proof edges.' : '.'));

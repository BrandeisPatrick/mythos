import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { WALK } from './decks.js';
import { emblem, identity, story } from './identity.js';
import { all } from './cast.js';
import { buildDeck } from './rules.js';
import { artOf } from '../viewer/look.js';

const {sign}=JSON.parse(fs.readFileSync(new URL('../assets/look3/look.json',import.meta.url)));
test('23 distinct deck colors, emblems and one-sentence stories',()=>{
  const distinct = f => new Set(WALK.map(f)).size;
  assert.equal(WALK.length,23);
  assert.equal(distinct(d=>identity(d).color),23);
  assert.equal(distinct(d=>sign[d.toLowerCase()]),23);
  assert.equal(distinct(d=>story[d]),23);
  for(const d of WALK) {
    assert.match(story[d],/^[^.!?]+[.!?]$/);
    assert.ok(emblem(d,sign).includes(identity(d).color));
    assert.ok(emblem(d,sign).includes(sign[d.toLowerCase()]));
  }
});
test('F, S, X and R summon methods have distinct, consistent shapes',()=>{
  const expected = { fusion:['F Summon','circle'],sum:['S Summon','diamond'],stack:['X Summon','hexagon'],ritual:['R Summon','shield'] };
  assert.equal(new Set(WALK.map(d=>identity(d).method)).size,4);
  for(const deck of WALK){
    const {method,summon,shape}=identity(deck);
    assert.deepEqual([summon,shape],expected[method],deck);
    for(const c of buildDeck(all.filter(m=>m.deck===deck),deck))
      if(c.kind) assert.ok(fs.existsSync(new URL('../'+artOf(c.kind,deck),import.meta.url)), deck+' '+c.kind);
  }
});

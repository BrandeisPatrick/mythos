import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import { WALK } from './decks.js';
import { emblem, identity, story } from './identity.js';
import { all } from './cast.js';
import { buildDeck } from './rules.js';
import { artOf, DECK } from '../viewer/look.js';

const {sign}=JSON.parse(fs.readFileSync(new URL('../assets/look3/look.json',import.meta.url)));
test('23 distinct deck colors and one-sentence stories',()=>{
  const distinct = f => new Set(WALK.map(f)).size;
  assert.equal(WALK.length,23);
  assert.equal(distinct(d=>identity(d).color),23);
  assert.equal(distinct(d=>story[d]),23);
  for(const d of WALK) {
    assert.match(story[d],/^[^.!?]+[.!?]$/);
    assert.equal(identity(d).color,DECK[d][0]);
  }
});
test('every 25 px badge shows its deck color and a distinct silhouette',async()=>{
  const masks = new Map();
  for (const deck of WALK) {
    const {ink,color} = identity(deck);
    const badge = await sharp(Buffer.from(emblem(deck,sign))).resize(25).raw().toBuffer();
    const pixels = rgb => {
      const rgba = Buffer.from(rgb.slice(1)+'ff','hex');
      let count = 0;
      for (let i=0; i<badge.length; i+=4) if (badge.subarray(i,i+4).equals(rgba)) count++;
      return count;
    };
    assert.ok(pixels(color)>=50,deck+' background');
    assert.ok(pixels(ink)>=20,deck+' symbol');

    // Compare the symbols without color or summon shape to tell them apart.
    const alpha = await sharp(Buffer.from(emblem(deck,sign,true))).resize(25).extractChannel('alpha').raw().toBuffer();
    const mask = alpha.map(a=>a>=128 ? 1 : 0);
    const area = mask.reduce((n,p)=>n+p,0);
    assert.ok(area>=70 && area<=300,deck+' symbol area '+area);
    for (const [name,other] of masks) {
      const difference = mask.reduce((n,p,i)=>n+(p!==other[i]),0);
      assert.ok(difference>=35,deck+' resembles '+name);
    }
    masks.set(deck,mask);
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

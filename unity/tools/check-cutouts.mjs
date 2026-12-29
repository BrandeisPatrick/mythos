// Use exported alpha, not the bounds of the sprite. A soft shadow should not count as art.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {WALK} from '../../game/decks.js';
import {all} from '../../game/cast.js';
import {buildDeck} from '../../game/rules.js';
import {artOf} from '../../viewer/look.js';

const root='unity/Mythos/Assets/Mythos/';
const {over}=JSON.parse(fs.readFileSync(root+'Resources/mythos-data.json'));
const faces=new Set();
for(const deck of WALK){
  for(const c of buildDeck(all.filter(m=>m.deck===deck),deck))
    faces.add(c.slug||artOf(c.kind,deck).split('/').at(-1).split('.')[0]);
}
sharp.concurrency(1);
let smallest=Infinity;
for(const key of faces){
  const [left,top,width,height]=over[key];
  const texture=root+'Generated/Resources/over/'+key+'.bytes';
  const {data,info}=await sharp(texture).extractChannel('alpha').raw().toBuffer({resolveWithObject:true});
  let span=0;
  for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++){
    if(data[y*info.width+x]<175)continue;
    const u=left+(x+.5)*width/info.width,v=top+(y+.5)*height/info.height;
    span=Math.max(span,-u,-v,u-100,v-145.76);
  }
  assert.ok(span>0 && span<=15.2,key+' has '+span.toFixed(2)+' units over the rim');
  smallest=Math.min(smallest,span);
}
console.log(faces.size+' visible card cutouts. Minimum extension '+smallest.toFixed(2)+'% of the card width.');

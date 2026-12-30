// Use exported alpha, not the bounds of the sprite. A soft shadow should not count as art.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {WALK} from '../../game/decks.js';
import {all} from '../../game/cast.js';
import {buildDeck} from '../../game/rules.js';
import {frameKind, grades} from '../../game/frames.js';
import {artOf} from '../../viewer/look.js';
import {spellFace,spellScenes} from '../../tools/spell-art.mjs';
import {printPair} from './print-art.mjs';
import {shoreIcons} from './shore-icons.mjs';

const root='unity/Mythos/Assets/Mythos/';
const {over}=JSON.parse(fs.readFileSync(root+'Resources/mythos-data.json'));
const faces=new Set();
for(const deck of WALK){
  for(const c of buildDeck(all.filter(m=>m.deck===deck),deck))
    faces.add(c.slug||artOf(c.kind,deck).split('/').at(-1).split('.')[0]);
}
sharp.concurrency(1);
sharp.cache(false);
assert.ok(fs.readFileSync(root+'Generated/Resources/ShoreIcons.bytes').equals(await shoreIcons()),
  'The Story icons changed. Regenerate the interface art.');
// Catch an old export even when the new SVG source is correct.
for(const suffix of ['-mask',...grades.keys()]){
  const name='spell'+suffix;
  const pixels=await sharp(root+'Generated/Resources/frames/'+name+'.bytes')
    .resize(100,146).extractChannel('alpha').raw().toBuffer();
  const solid=(x,y)=>pixels[y*100+x]>180;
  assert.ok(!solid(4,8) && !solid(4,118) && !solid(96,118),name+' rectangular spell edge');
  assert.ok(solid(3,49) && solid(50,96) && solid(96,49) && solid(50,118),name+' incomplete ring or base');
  assert.equal(solid(50,49),suffix==='-mask',name+' art window');
}
let smallest=Infinity;
let spells=0;
for(const key of faces){
  // All registered layers remain available, including the ones hidden for round spells.
  if(frameKind(key)==='spell')spells++;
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
console.log(faces.size+' registered cutouts, '+(faces.size-spells)+' visible, '+spells+' round spell windows. Minimum extension '+smallest.toFixed(2)+'% of the card width.');

// The additional Topology field is in the gallery but absent from the starters.
// Compare each complete print to catch stale crops, including equal-sized swaps.
const round=Object.keys(over).filter(key=>frameKind(key)==='spell');
assert.deepEqual(round.sort(),[...spellScenes.keys()].sort(),'Round spell registrations');
for(const key of round){
  const {hand,detail}=await printPair(await spellFace(key));
  const file='spells/'+key+'.bytes';
  const message=' for '+key+'. Run node unity/tools/print-art.mjs --round-spells';
  assert.ok(hand.equals(fs.readFileSync(root+'Generated/Resources/'+file)),'Stale hand print'+message);
  assert.ok(detail.equals(fs.readFileSync(root+'../StreamingAssets/Mythos/detail/'+file)),'Stale detail print'+message);
}
console.log(round.length+' fitted spell paintings match both exported sizes.');

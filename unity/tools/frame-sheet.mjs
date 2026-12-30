// Hold each painting constant across all four finishes and use the same masks as the player.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';
import {frameSVG, grades} from '../../game/frames.js';
import {cardWindow} from '../../tools/card-window.mjs';

const root='unity/Mythos/Assets/Mythos/';
const {over:edges}=JSON.parse(fs.readFileSync(root+'Resources/mythos-data.json'));
sharp.concurrency(1);
const width=200, height=292, trim=Math.round(2.7*width/100), images=[];
const inside={width:width-2*trim,height:height-2*trim};
const panel={monster:'dravenna',spell:'make_dragon',trap:'mirror'};
for(const [i,meta] of grades.entries()){
  const x=35+247*i;
  const label='<svg width="230" height="65" xmlns="http://www.w3.org/2000/svg"><g font-family="sans-serif" text-anchor="middle"><text x="115" y="29" font-weight="700" font-size="21" fill="#fff">'+meta.name+'</text><text x="115" y="53" font-size="17" fill="#c7d7e9">'+meta.finish+'</text></g></svg>';
  images.push({input:Buffer.from(label),left:x-15,top:8});
}
for(const [row,kind] of Object.keys(panel).entries()){
  const y=124+360*row;
  const label='<svg width="600" height="30" xmlns="http://www.w3.org/2000/svg"><text x="300" y="22" font-family="sans-serif" font-weight="600" text-anchor="middle" font-size="16" letter-spacing="2" fill="#c7d7e9">'+kind.toUpperCase()+'</text></svg>';
  images.push({input:Buffer.from(label),left:205,top:y-50});
  const name=panel[kind];
  const file=root+'Generated/Resources/'+(kind==='monster'?'cards':'spells')+'/'+name+'.bytes';
  const over=root+'Generated/Resources/over/'+name+'.bytes';
  const face=sharp(file);
  if(kind==='spell'){
    const {width,height}=await face.metadata();
    if(width!==height)throw Error('Reprint the round spell windows before making the finish sheet.');
  }else face.resize({...inside,fit:'fill'});
  const art=await cardWindow(face,kind,width,height);
  const [l,t,w,h]=edges[name].map(v=>Math.round(v*2));
  const layer=kind==='spell'?null:await sharp(over).resize(w,h,{fit:'fill'}).png().toBuffer();
  for(const i of grades.keys()){
    const x=35+247*i;
    const rim=await sharp(Buffer.from(frameSVG(kind,i))).resize(width,height).png().toBuffer();
    images.push({...art,left:x+art.left,top:y+art.top},{input:rim,left:x,top:y});
    if(layer)images.push({input:layer,left:x+l,top:y+t});
  }
}
const output=process.argv[2] ?? 'docs/pictures/card-finishes.webp';
fs.mkdirSync(path.dirname(output),{recursive:true});
await sharp({create:{width:1010,height:1160,channels:3,background:'#121d2e'}})
  .composite(images).webp({quality:95}).toFile(output);

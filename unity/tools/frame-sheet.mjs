// Hold the artwork constant to compare the four finishes and both rim profiles.
import fs from 'node:fs';
import sharp from 'sharp';
import { frameSVG, grades } from '../../game/frames.js';
const root='unity/Mythos/Assets/Mythos/';
const {over:edges}=JSON.parse(fs.readFileSync(root+'Resources/mythos-data.json'));
sharp.concurrency(1);
const width=200, images=[];
for(const [i,meta] of grades.entries()){
  const x=35+247*i;
  const label='<svg width="230" height="65" xmlns="http://www.w3.org/2000/svg"><g font-family="sans-serif" text-anchor="middle"><text x="115" y="29" font-weight="700" font-size="21" fill="#fff">'+meta.name+'</text><text x="115" y="53" font-size="17" fill="#c7d7e9">'+meta.finish+'</text></g></svg>';
  images.push({input:Buffer.from(label),left:x-15,top:8});
  for(const kind of ['monster','spell']){
    const y=kind==='monster'?113:444;
    const name=kind==='monster'?'dravenna':'make_dragon';
    const file=root+'Generated/Resources/'+(kind==='monster'?'cards':'spells')+'/'+name+'.bytes';
    const over=root+'Generated/Resources/over/'+name+'.bytes';
    const height=292;
    const radius=kind==='monster'?4:22;
    const clip='<svg width="188" height="280" xmlns="http://www.w3.org/2000/svg"><rect width="188" height="280" rx="'+radius+'" fill="white"/></svg>';
    const art=await sharp(file).resize(188,280).ensureAlpha().composite([{input:Buffer.from(clip),blend:'dest-in'}]).png().toBuffer();
    const rim=await sharp(Buffer.from(frameSVG(kind,i))).resize(width,height).png().toBuffer();
    const [l,t,w,h]=edges[name].map(v=>Math.round(v*2));
    const layer=await sharp(over).resize(w,h,{fit:'fill'}).png().toBuffer();
    images.push({input:art,left:x+6,top:y+6},{input:rim,left:x,top:y},{input:layer,left:x+l,top:y+t});
  }
}
fs.mkdirSync('docs/pictures',{recursive:true});
await sharp({create:{width:1010,height:774,channels:3,background:'#121d2e'}}).composite(images).webp({quality:95}).toFile('docs/pictures/card-finishes.webp');

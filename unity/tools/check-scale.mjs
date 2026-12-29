// Run after a -mythosScale capture. Label the rows without fitting individual units.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import { scaleOf, STATURE, SPINE } from '../../game/sizes.js';

sharp.concurrency(2);
const dir=process.argv[2] || 'build/scale';
const data=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
const units=fs.readFileSync(path.join(dir,'units.tsv'),'utf8').trim().split(/\r?\n/).slice(1).map(line=>{
  const [deck,slug,k,x,head]=line.split('\t');
  const card=data.monsters.find(m=>m.slug===slug);
  assert.equal(card?.deck,deck,slug);
  assert.ok(Math.abs(scaleOf(card)-Number(k))<.00001,slug+' in Unity differs from the browser');
  return {deck,slug,k:+k,x:+x,head:+head,name:card.name.split(',')[0]};
});
assert.equal(units.length,154);
assert.equal(new Set(units.map(x=>x.slug)).size,154);
assert.equal(new Set(units.map(x=>x.deck)).size,23);
const special=['Hero','Sports','Kitchen','Topology','Magician','Dragon'];
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;');
const result=['deck\tslug\tunityScale\treference\tlengthOnTable\tidleHeadY'];
for(const u of units){
  const length=STATURE[u.slug]||SPINE[u.slug];
  const key=STATURE[u.slug]?'stature':SPINE[u.slug]?'spine':'';
  result.push([u.deck,u.slug,u.k,key,length?(length*u.k).toFixed(3):'',u.head?u.head.toFixed(3):''].map(v=>v===''?'-':v).join('\t'));
}
for(const deck of ['Hero','Sports']){
  const heads=units.filter(x=>x.deck===deck).map(x=>x.head);
  const ratio=Math.max(...heads)/Math.min(...heads);
  // Crouching and reaching change head positions in a resting pose.
  assert.ok(ratio<(deck==='Hero'?1.13:1.26),deck+' head heights changed');
}
const width=2048, height=448;
for(const angle of [11,44]){
  const panels=[];
  for(const key of data.walk){
    const src=path.join(dir,key+'-'+angle+'.png');
    const row=units.filter(x=>x.deck===key);
    const pixels=await sharp(src).removeAlpha().raw().toBuffer();
    assert.equal(pixels.length,width*height*3);
    for(const u of row){
      const mid=width/2+Math.round(64*u.x);
      let seen=0;
      for(let y=0;y<height;y+=2){
        for(let x=mid-80;x<=mid+80;x+=2){
          const p=(width*y+x)*3;
          if(Math.abs(pixels[p]-27)+Math.abs(pixels[p+1]-35)+Math.abs(pixels[p+2]-48)>54) seen++;
        }
      }
      assert.ok(seen>35,u.slug+' missing in view '+angle);
    }
    const i=special.indexOf(key);
    if(i<0)continue;
    const top=i*height;
    const labels=row.map(x=>'<text x="'+(width/2+x.x*64)+'" y="408" text-anchor="middle">'+escape(x.name)+'</text>');
    const svg='<svg width="2048" height="448" xmlns="http://www.w3.org/2000/svg"><path d="M0 1H2048" stroke="#4c617b"/><text x="30" y="55" font-family="sans-serif" font-size="32" font-weight="bold" fill="#ffcf86">'+key+'</text><g font-family="sans-serif" font-size="24" fill="#f8f5ef">'+labels.join('')+'</g></svg>';
    panels.push({input:src,left:0,top},{input:Buffer.from(svg),left:0,top});
  }
  const raw=await sharp({create:{width,height:height*special.length,channels:3,background:'#192330'}}).composite(panels).png().toBuffer();
  const file='units-'+(angle===11?'front':'table')+'.webp';
  await sharp(raw).resize(1584).webp({quality:92}).toFile(path.join(dir,file));
  if(process.argv.includes('--publish'))fs.copyFileSync(path.join(dir,file),path.join('docs/pictures',file));
}
fs.writeFileSync(path.join(dir,'measured.tsv'),result.join('\n')+'\n');
if(process.argv.includes('--publish'))fs.copyFileSync(path.join(dir,'measured.tsv'),'docs/unit-scale.tsv');
console.log('Scale and visibility verified for all 154 units in 46 views.');

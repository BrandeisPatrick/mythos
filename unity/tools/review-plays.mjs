// Inspect real Unity camera frames. The development player writes eight entrance and eight combat frames per pair.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import sharp from 'sharp';

const root=process.argv[2]??'build/cast-board';
const partial=process.argv.includes('--partial');
const roster=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json')).monsters;
const index=new Map(roster.map(m=>[m.slug,m]));
const [header,...lines]=fs.readFileSync(path.join(root,'duels.tsv'),'utf8').trim().split('\n');
const keys=header.split('\t');
const rows=lines.filter(Boolean).map(line=>{
  const values=line.split('\t');
  return Object.fromEntries(keys.map((key,i)=>[key,values[i]]));
});
const groups=Map.groupBy(rows,r=>r.deck);
if(!partial){
  for(const key of ['slug','defender'])assert.deepEqual(rows.map(r=>r[key]).sort(),[...index.keys()].sort(),key+' coverage');
  assert.equal(groups.size,23);
  const log=fs.readFileSync(path.join(root,'scan.log'),'utf8');
  assert.match(log,/MOTION CHECK 154 pairs, 0 failures, 0 load errors/);
  assert.doesNotMatch(log,/Exception:|Shader error|Missing art|Could not load|Debug:LogError/);
}
sharp.concurrency(1);
sharp.cache(false);
const tile=384, height=216, columns=8, width=columns*tile;
const perView=182, perRow=144, margin=34, pageWidth=columns*perView;
const flags=[];
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const names=[];
const measurements=[];
for(const [deck,entries] of groups){
  if(partial&&entries.length!==roster.filter(m=>m.deck===deck).length)continue;
  const layers=[];
  for(const [i,r] of entries.entries()){
    const {slug,defender}=r;
    assert.equal(index.get(slug).deck,deck);
    assert.equal(r.ok,'True','Motion failed for '+slug);
    const bodyTime=+r.arrival_s - +r.seat_s;
    const actor=index.get(slug);
    const entrance=Math.max(1.53,Math.min(2.46,actor.clips.summon.seconds*.77));
    assert.ok(+r.flight_s>=.4&&+r.flight_s<=.58,slug+' flight '+r.flight_s);
    assert.ok(+r.seat_s-r.flight_s>=.15 && +r.seat_s-r.flight_s<.39,slug+' print '+r.seat_s);
    assert.ok(Math.abs(bodyTime-entrance)<.171,slug+' entrance '+bodyTime);
    assert.ok(+r.contact_s>=.75 && +r.contact_s<1.65 && +r.attack_s-r.contact_s>.64,slug+' strike '+r.contact_s);
    assert.ok(actor.range==='ranged'?+r.rush_s===0:+r.rush_s>0&&+r.rush_s<.59,slug+' drive '+r.rush_s);
    assert.ok(+r.push>.10 && +r.push<1.5,slug+' reaction '+r.push);
    assert.ok(+r.attack_s>=1.8 && +r.attack_s<4.5,slug+' recovery '+r.attack_s);
    const name=path.join(root,slug+'.jpg');
    const {data,info}=await sharp(name).removeAlpha().raw().toBuffer({resolveWithObject:true});
    assert.equal(info.width,width);assert.equal(info.height,height*2);
    // These margin differences flag a crest or a wing touching the edge. Inspect flagged frames by eye.
    // Only test entry here. The player also checks the board corners through contact and recovery.
    // MotionReview captures the flying print twice, the seated print once,
    // then five views of the model. A card can enter from outside the frame.
    let change=0,moving=0,flightEdge=0,modelEdge=0;
    for(let col=1;col<8;col++){
      let visible=0,border=0;
      for(let y=0;y<height;y++)for(let x=66;x<tile-66;x++){
        const a=3*(y*width+col*tile+x),b=a-3*tile;
        const d=Math.abs(data[a]-data[b])+Math.abs(data[a+1]-data[b+1])+Math.abs(data[a+2]-data[b+2]);
        if(d<73)continue;
        visible++;
        if(y<2||y>=height-2)border++;
      }
      if(visible>16)moving++;
      change=Math.max(change,visible);
      if(col<3)flightEdge=Math.max(flightEdge,border);
      else modelEdge=Math.max(modelEdge,border);
    }
    const edge=Math.max(flightEdge,modelEdge);
    const motion={change,edge,moving,flightEdge,modelEdge};
    if(change<52||edge>10||moving<2)flags.push({slug,...motion});
    measurements.push({...r,...motion});
    const y=i*(2*perRow+margin);
    const caption=deck+'  /  '+slug+'   →   '+defender+'      '+(r.seat==='0'?'Near':'Far')+'      Entry '+r.arrival_s+' s      Hit '+r.contact_s+' s      End '+r.attack_s+' s      '+(r.fall==='True'?'Fall':'Hold');
    const label='<svg width="'+pageWidth+'" height="34" xmlns="http://www.w3.org/2000/svg"><text x="10" y="23" font-family="sans-serif" font-size="17" fill="white">'+esc(caption)+'</text></svg>';
    layers.push({input:Buffer.from(label),left:0,top:y});
    const cell=Buffer.alloc(columns*264*height*2*3);
    for(let j=0;j<2*height;j++)for(let k=0;k<columns;k++){
      const pos=(j*width+k*tile+60)*3;
      data.copy(cell,3*264*(j*columns+k),pos,pos+264*3);
    }
    const scaled=await sharp(cell,{raw:{width:264*columns,height:2*height,channels:3}})
      .resize(pageWidth,perRow*2,{fit:'fill'}).jpeg({quality:95}).toBuffer();
    layers.push({input:scaled,left:0,top:y+margin});
  }
  const target='proof-'+deck+'.jpg';
  await sharp({create:{width:pageWidth,height:entries.length*(perRow*2+margin),channels:3,background:'#102132'}})
    .composite(layers).jpeg({quality:93}).toFile(path.join(root,target));
  names.push('<h2>'+deck+'</h2><img loading="lazy" alt="'+deck+' entrance and combat sheets" src="'+target+'">');
}
fs.writeFileSync(path.join(root,'review.json'),JSON.stringify({measurements,flags},null,2)+'\n');
const inspect=flags.filter(f=>f.modelEdge>10||f.change<52||f.moving<2);
const flight=flags.filter(f=>!inspect.includes(f));
const links=items=>items.map(({slug})=>'<a href="'+encodeURIComponent(slug)+'.jpg">'+esc(slug)+'</a>').join(', ');
const findings=(inspect.length?'<h2>Check the figure or camera</h2><p>'+links(inspect)+'</p>':'')+
  (flight.length?'<details><summary>Edges during card travel only ('+flight.length+')</summary><p>'+links(flight)+'</p></details>':'');
fs.writeFileSync(path.join(root,'index.html'),'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mythos · Duel movement</title><style>body{background:#0f1925;color:#faf3df;font:16px system-ui;margin:2em auto;max-width:1480px;padding-inline:12px}img{width:100%}a{color:#91dcff}p{line-height:1.6}</style><h1>Mythos · Duel movement</h1><p>'+measurements.length+' pairs. Arrival above, attack and response below. Simulated at 24 frames per second. Open the original frame sheets for the full camera.</p>'+findings+names.join('\n'));
const span=key=>{const a=measurements.map(r=>+r[key]).sort((a,b)=>a-b);return [a[0],a[Math.floor(a.length/2)],a.at(-1)]};
console.log('Arrival, hit, recovery (min / median / max in seconds)',span('arrival_s'),span('contact_s'),span('attack_s'));
console.log('Inspect model margins or low movement',inspect.map(x=>x.slug).join(', ')||'none');
console.log(flight.length,'more with changes at the edge during card travel only. See index.html.');
console.log(measurements.length,'pairs in',names.length,'decks,',measurements.length*16,'frames');

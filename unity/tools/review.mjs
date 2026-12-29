// Compare player captures with the authored roster. A small change or edge contact deserves a closer look.
import fs from 'node:fs';
import sharp from 'sharp';
import path from 'node:path';
import assert from 'node:assert/strict';

const dir=process.argv[2] || 'build/poses';
const frames=8, size=128;
const rows=fs.readFileSync(path.join(dir,'clips.tsv'),'utf8').trim().split('\n').slice(1);
const models=JSON.parse(fs.readFileSync('build/unity/data/models.json'));
const bySlug=Map.groupBy(rows.map(s=>s.split('\t')), row=>row[1]);
const result=[];
const props=process.argv.includes('--props');
const monsters=props ? Object.keys(models).filter(k=>k.startsWith('props/')).map(k=>({slug:k.split('/')[1],deck:'Spells',name:k.split('/')[1]})) : JSON.parse(fs.readFileSync('assets/monsters/index.json'));
for(const {slug} of monsters){
  const source=models[`${props?'props':'monsters'}/${slug}/${slug}.gltf`].clips;
  const clips=bySlug.get(slug);
  assert.ok(clips,slug);
  assert.deepEqual(clips.map(t=>t[2]).sort(),Object.keys(source).sort(),slug);
  const pixels=await sharp(path.join(dir,slug+'.jpg')).removeAlpha().raw().toBuffer();
  for(const [row,[deck,,name,time,finite]] of clips.entries()){
    assert.equal(finite,'True',slug+' '+name);
    assert.ok(Math.abs(source[name]-Number(time))<.02,slug+' '+name);
    let changed=0,extent=[],edge=0;
    for(let i=0;i<frames;i++){
      let area=0;
      for(let y=0;y<size;y++)for(let x=0;x<size;x++){
        const k=3*((row*size+y)*frames*size+i*size+x);
        const delta=(a,b,c)=>Math.abs(pixels[k]-a)+Math.abs(pixels[k+1]-b)+Math.abs(pixels[k+2]-c);
        if(i>0 && delta(pixels[k-3*size],pixels[k+1-3*size],pixels[k+2-3*size])>48)changed++;
        if(delta(27,35,48)>46){
          area++;
          if(x===0||y===0||x===127||y===127)edge++;
        }
      }
      extent.push(area);
    }
    result.push({deck,slug,name,time:+time,changed,edge,extent});
  }
}
const all=result.length;
fs.writeFileSync(path.join(dir,'review.json'),JSON.stringify(result,null,1));
fs.writeFileSync(path.join(dir,'index.html'),`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mythos · Animation QA</title>
<style>body{margin:0 auto;background:#0d1220;color:white;max-width:1120px;font:16px system-ui;padding:1em}header{position:sticky;top:0;background:#0d1220;z-index:1;padding:.6em 0}select,input{font:inherit;padding:.45em;background:#283043;color:white;border:0}h1{font:600 2em Georgia;margin:.3em 0}section{display:grid;grid-template-columns:90px 1fr}article{margin:1em 0 2.5em}section img{width:100%;display:block}aside{display:grid;align-items:center;color:#b3c4d5}small{display:block;color:#89d6fe}p{color:#bac5dc}</style>
<header><h1>Mythos · Motion review</h1><p>${monsters.length} ${props?'spell objects':'monsters'} · ${all} clips · ${all*8} samples rendered in Unity</p><input type="search" placeholder="Deck, monster or clip" oninput="for(const item of document.querySelectorAll('article')) item.hidden=!item.textContent.toLowerCase().includes(this.value.toLowerCase())"></header>
${monsters.map(c=>`<article><h2>${c.deck} / ${c.name}</h2><section><aside>${bySlug.get(c.slug).map(r=>`<span>${r[2]}<small>${(+r[3]).toFixed(2)} s</small></span>`).join('')}</aside><img loading="lazy" src="${c.slug}.jpg" alt="${c.slug} poses"></section></article>`).join('')}</html>`);
for(const [name,test] of Object.entries({frozen:r=>r.changed===0,subtle:r=>r.changed<40,empty:r=>Math.max(...r.extent)<25,edge:r=>r.edge>70})){
  const set=result.filter(test); console.log(name,set.length,set.slice(0,20).map(r=>r.slug+'/'+r.name).join(' '));
}
console.log('Checked',all,'clips on',monsters.length,'monsters');

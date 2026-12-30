import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import sharp from 'sharp';
import {frameKind} from './frames.js';
import {cardWindow} from '../tools/card-window.mjs';
import {spellFace,spellScenes} from '../tools/spell-art.mjs';
import {printPair} from '../unity/tools/print-art.mjs';

sharp.concurrency(1);
sharp.cache(false);
const windows=JSON.parse(readFileSync('blender/illustrations/spell-windows.json'));

test('only the 70 approved round spell takes get a square print',async()=>{
  const rows=readFileSync('docs/qa/illustrations.tsv','utf8').trimEnd().split(/\r?\n/).slice(1)
    .map(row=>row.split('\t')).filter(row=>row[4]==='spell');
  const approved=rows.filter(row=>frameKind(row[2])==='spell').map(row=>[row[2],row[6],row[7]].join('-'));
  assert.equal(approved.length,70);
  assert.deepEqual(Object.keys(windows).sort(),approved.sort());
  assert.deepEqual(rows.filter(row=>frameKind(row[2])==='trap').map(row=>row[2]).sort(),['deny','mirror','pit']);
  assert.ok(spellScenes.has('field_topology'));
  for(const scene of approved){
    const {width,height}=await sharp('blender/illustrations/paintings/'+scene+'.webp').metadata();
    const [x,y,r,margin=72]=windows[scene];
    assert.ok(windows[scene].every(Number.isInteger),scene);
    assert.ok(r>=320 && r<width && margin>=0 && margin<width/4,scene);
    const centre=Math.round(r*47/43)/3;
    assert.ok(Math.min(x,width-x)-margin>centre && Math.min(y,height-y)>centre,scene+' bleed enters the middle third');
  }
});

test('faces, contacts and tips stay clear of the inner ring and its top marker',()=>{
  // Landmarks on the original plates, independent of their rectangular cuts.
  const marks={
    make_dragon:[[384,120],[820,1312]], sign_dragon:[[668,82],[220,1232]],
    sign_sports:[[292,432],[820,220],[524,376],[980,1276]],
    field_pixel:[[708,368],[556,184]], field_bird:[[644,368],[200,204],[944,516]],
    field_magician:[[464,272],[476,984]], field_puppet:[[352,580],[700,1020]],
    make_hero:[[968,156],[664,596],[68,1116]], sign_candy:[[882,288],[188,900],[596,1016]],
    field_topology:[[868,340],[480,1020]], make_kitchen:[[412,112],[744,1264]],
    draw:[[976,80],[312,1192],[532,1308]], dusk:[[166,944],[512,1080]],
    equip:[[356,64],[512,1260]], hush:[[308,156],[368,848],[388,1276]],
    revive:[[328,424],[96,736],[900,88],[628,1148]]
  };
  for(const [id,points] of Object.entries(marks)){
    const [cx,cy,radius]=windows[spellScenes.get(id)];
    for(const [x,y] of points){
      const u=43*(x-cx)/radius,v=43*(y-cy)/radius;
      assert.ok(Math.hypot(u,v)<42 && v+40+Math.abs(u)*7/6>1,id+' at '+x+','+y);
    }
  }
});

test('gallery and Unity sample the same square after viewing the old portrait',async()=>{
  const source=readFileSync('unity/Mythos/Assets/Mythos/Runtime/Art.cs','utf8');
  const [sx,sy,tx,ty]=source.match(/SpellWindow\s*=\s*new\(([^)]+)\)/)[1].split(',').map(term=>{
    const [a,b]=term.split('f/').map(Number);
    return a/b;
  });
  const ramp=Buffer.alloc(256*256*3);
  for(let i=0;i<256*256;i++){ramp[3*i]=i%256;ramp[3*i+1]=i>>8;}
  for(const w of [60,200,600]){
    const h=Math.round(w*1.46);
    const old=sharp({create:{width:288,height:427,channels:3,background:'white'}});
    await cardWindow(old,'spell',w,h);
    const face=await cardWindow(sharp(ramp,{raw:{width:256,height:256,channels:3}}),'spell',w,h);
    const pixels=await sharp({create:{width:w,height:h,channels:4,background:'#0000'}})
      .composite([face]).raw().toBuffer();
    for(const [a,b] of [[50,49],[15,49],[85,49],[50,14],[50,84]]){
      const x=Math.round(w*a/100),y=Math.round(h*b/146),i=4*(w*y+x);
      const u=(x+.5)/w*sx+tx,v=1-((1-(y+.5)/h)*sy+ty);
      assert.ok(Math.abs(pixels[i]-255*u)<4 && Math.abs(pixels[i+1]-255*v)<4,w+'px at '+a+','+b);
      assert.equal(pixels[i+3],255);
    }
    assert.equal(pixels[4*(Math.round(h*.8)*w+w/2)+3],0,'no painting beneath the diamond');
  }
});

test('hand and detail keep the same registration when the close-up arrives',async()=>{
  const {hand,detail}=await printPair(await spellFace('sign_sports'));
  const sample=async(bytes,size)=>{
    const {width,height}=await sharp(bytes).metadata();
    assert.deepEqual([width,height],[size,size]);
    return sharp(bytes).resize(60).raw().toBuffer();
  };
  const small=await sample(hand,288),large=await sample(detail,640);
  const error=small.reduce((sum,value,i)=>sum+Math.abs(value-large[i]),0)/small.length;
  assert.ok(error<3,'Mean colour difference '+error);
});

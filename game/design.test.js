import assert from 'node:assert/strict';
import test from 'node:test';
import { all } from './cast.js';
import { EFFECTS, effectText } from './effects.js';
import { conditions, ready, skills } from './skills.js';
import { frameKind, frameMaskSVG, frameSVG, grade, grades, rails } from './frames.js';
import { SPELLS, STYLES, buildDeck } from './rules.js';
import { WALK } from './decks.js';
import { closer, cutouts, zoomWindow } from './cutouts.js';
import { artOf, drawn, overOf, paintingOf, spellPainting } from '../viewer/look.js';
import { folio } from './folio.js';
import { existsSync, readFileSync } from 'node:fs';
import { OVER } from '../viewer/over.js';

test('every playable painting retains its registered cutout within the hand clearance', () => {
  const faces=new Set();
  for(const deck of WALK){
    for(const c of buildDeck(all.filter(card=>card.deck===deck),deck)){
      if(!c.slug)assert.ok(drawn(c.kind,deck),deck+' '+c.kind);
      faces.add(c.slug||artOf(c.kind,deck).split('/').at(-1).split('.')[0]);
    }
  }
  assert.equal(faces.size,223);
  for(const id of faces){
    const cut=cutouts[id];
    assert.ok(!!cut!==!!OVER[id],id);
    if(cut){
      const [left,top,width,height]=cut.art;
      assert.ok(left<=2.7 && top<=2.7 && left+width>=97.3 && top+height>=143.06,id);
      assert.ok(cut.points.every(([x,y])=>x>=0&&x<=146&&y>=0&&y<=216),id);
    }
    const [x,y,w,h]=folio[id] ?? (cut?cut.overlay:closer.has(id)?zoomWindow(OVER[id]):OVER[id]);
    const beyond=Math.max(-x,-y,x+w-100,y+h-145.76);
    assert.ok(beyond>0 && beyond<=15.2,id+' '+beyond);
  }
});

test('the browser uses each new painting with its own aligned edge', () => {
  for(const [id,at] of Object.entries(folio)){
    const unit=all.find(c=>c.slug===id);
    const [kind,key]=id.split('_');
    const deck=WALK.find(d=>d.toLowerCase()===key)??'Dragon';
    const src=unit?paintingOf(unit):spellPainting(kind,deck);
    assert.equal(src,'assets/folio/'+id+'.webp');
    const edge=overOf(unit??{kind,deck});
    assert.deepEqual(edge,{src:'assets/folio/'+id+'-rim.webp',at});
    for(const file of [src,edge.src])assert.ok(existsSync(file),file);
    assert.equal(at.length,4);
    assert.ok(at.every(Number.isFinite) && at[2]>0 && at[3]>0,id);
  }
});

test('every playable monster has a readable effect and every new skill is distinct', () => {
  const live = new Set(all.map(c=>c.slug));
  for (const card of all) {
    assert.ok(EFFECTS[card.slug], card.slug);
    const text = effectText(card.slug, card.role);
    assert.ok(text.length>0 && text.length<=160, card.slug);
    assert.doesNotMatch(text,/undefined|null|NaN/);
  }
  const names=new Set(), rules=new Set();
  for (const [slug,[name,line,key]] of Object.entries(skills)) {
    assert.ok(live.has(slug),slug);
    assert.ok(!names.has(name),name);
    assert.ok(!rules.has(line+' '+key),slug);
    names.add(name);
    rules.add(line+' '+key);
    const f=EFFECTS[slug], text=effectText(slug);
    assert.ok(text.startsWith(name+' · '),slug);
    if(key) assert.ok(text.includes(conditions[key]),slug);
    if(f.when==='main') assert.ok(f.cost && !key,slug);
  }
});

test('conditions use the public table, own hand size and graveyard at the instant of the trigger', () => {
  const m={level:4}, hidden={level:4,pos:'def',hidden:true};
  const own={field:[m,hidden],hand:[{},{}],back:[{up:true}],grave:[],life:4000};
  const rival={field:[{}],back:[],life:4000};
  const d={side:[own,rival],info:c=>c};
  const check = (...keys) => assert.deepEqual(Object.keys(conditions).filter(k=>ready(d,0,m,k)).sort(),keys.sort());
  check('alone','lowHand','critical');
  own.field.push({level:4,pos:'def'});
  own.hand.push({});
  own.back.push({up:false});
  own.grave.push({kind:'field'},{slug:'a'},{slug:'b'});
  rival.life=4100;
  rival.field.push(hidden);
  rival.back.push({});
  check('another','pair','guard','three','covered','grave','spell','company','back','behind','critical');
  own.count=6;
  own.life=4200;
  own.field=[];
  check('wound','alone','vacant','covered','grave','spell','company','back','ahead');
  assert.throws(()=>ready(d,0,m,'unknown'));
});

test('three silhouettes share four quiet finishes, with no card text or animation on the frame', () => {
  assert.deepEqual(grades.map(g=>g.finish),['Matte','Brushed','Woven','Foil']);
  assert.deepEqual(Object.keys(rails),['monster','spell','trap']);
  assert.equal(new Set(Object.values(rails)).size,3);
  const frames=new Set();
  for (const kind of Object.keys(rails)) for(const i of grades.keys()){
    const svg=frameSVG(kind,i);
    assert.doesNotMatch(svg,/<(?:text|animate|image|script)/);
    assert.equal(svg.includes('stroke="url(#grain)"'),i>0);
    assert.ok(svg.includes('stroke="'+rails[kind]+'"'));
    assert.equal(svg.includes('#fff1ae'),i===3);
    const profile=frameMaskSVG(kind).match(/<path d="([^"]+)"/)[1];
    assert.ok(svg.includes('d="'+profile+'"'));
    frames.add(svg);
  }
  assert.equal(frames.size,12);
  for(const id of Object.keys(folio)){
    const effect=SPELLS[id.split('_')[0]];
    const kind=all.some(c=>c.slug===id)?'monster':effect.trap?'trap':'spell';
    assert.equal(frameKind(id),kind,id);
  }
  for(const deck of WALK){
    const members=all.filter(c=>c.deck===deck);
    const style=STYLES[deck];
    for(const c of members) {
      assert.equal(grade(c)===3,c.slug===style.ace || !!style.great?.includes(c.slug),c.slug);
      if(c.role==='token') assert.equal(grade(c),0);
    }
    for (const c of buildDeck(members,deck).filter(c=>c.kind))
      assert.ok(grades[grade(c)],deck+' '+c.kind);
  }
});

test('a 60 px card keeps a distinct silhouette above the fan and along the foot', async()=>{
  const sharp=(await import('sharp')).default;
  sharp.concurrency(1);
  const features={
    // Top corners, shoulder and crown. Only this half is visible while resting.
    top:{probes:[[2,4],[14,1],[30,2]],monster:'011',spell:'001',trap:'110'},
    // Exposed side cut, lower corner and centre after selection.
    foot:{probes:[[3,63],[1,85],[30,85]],monster:'101',spell:'001',trap:'010'}
  };
  for(const kind of Object.keys(rails)){
    const sample=await sharp(Buffer.from(frameMaskSVG(kind))).resize(60,88,{fit:'fill'})
      .extractChannel('alpha').raw().toBuffer();
    for(const [region,row] of Object.entries(features)){
      const actual=row.probes.map(([x,y])=>Number(sample[y*60+x]>=128)).join('');
      assert.equal(actual,row[kind],kind+' '+region);
    }
  }
});

test('all spell finishes keep the painting centred inside a complete ring above a hollow diamond',async()=>{
  const sharp=(await import('sharp')).default;
  const {cardWindow}=await import('../tools/card-window.mjs');
  sharp.concurrency(1);
  // A coordinate ramp identifies which point of the tall painting appears in the round window.
  const width=200,height=292,source=Buffer.alloc(width*height*3);
  for(let i=0;i<width*height;i++){
    source[i*3]=i%width;
    source[i*3+1]=Math.min(255,Math.floor(i/width));
  }
  const face=await cardWindow(sharp(source,{raw:{width,height,channels:3}}),'spell',width,height);
  for(const rank of grades.keys()){
    const frame=await sharp(Buffer.from(frameSVG('spell',rank))).resize(width,height).png().toBuffer();
    const pixels=await sharp({create:{width,height,channels:4,background:'#0000'}})
      .composite([face,{input:frame}]).raw().toBuffer();
    const point=(x,y)=>Array.from(pixels.subarray(4*(y*width+x),4*(y*width+x+1)));
    const [u,v]=point(100,98);
    assert.ok(Math.abs(u-100)<=1 && Math.abs(v-144)<=1,'painting centre');
    for(const [x,y] of [[6,98],[100,192],[194,98]]){
      const [r,g,b,a]=point(x,y);
      assert.ok(a===255 && g>r+60 && b>150,'complete teal ring');
    }
    assert.equal(point(5,5)[3],0,'clear above shoulder');
    assert.equal(point(18,237)[3],0,'clear beside base');
    assert.deepEqual(point(89,237),[87,216,194,255],'diamond edge');
    assert.deepEqual(point(100,237),[18,39,49,255],'base inside diamond');
  }
});

test('Story icons have distinct marks, full gutters and the same order as the player',async()=>{
  const {shoreIcons,shoreSVG}=await import('../unity/tools/shore-icons.mjs');
  const {default:sharp}=await import('sharp');
  const hud=readFileSync('unity/Mythos/Assets/Mythos/Runtime/ShoreHud.cs','utf8');
  const expected=/enum ShoreIcon\s*\{([^}]+)\}/.exec(hud)[1].trim().split(/,\s*/);
  const names=Array.from(shoreSVG().matchAll(/<g id="(\w+)"/g),m=>m[1]);
  assert.deepEqual(names,expected);
  assert.equal(readFileSync('docs/pictures/shore-icons.svg','utf8'),shoreSVG());
  const {data,info}=await sharp(await shoreIcons()).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([names.length,info.width,info.height],[24,768,512]);
  const prints=new Set();
  for(const [i,name] of names.entries()){
    const x=i%6*128,y=Math.floor(i/6)*128;
    const pixel=Buffer.alloc(128*128*4);
    let visible=0;
    for(let row=0;row<128;row++){
      const start=((row+y)*info.width+x)*4;
      data.copy(pixel,row*512,start,start+512);
      for(let col=0;col<128;col++){
        const a=data[start+col*4+3];
        if(!a)continue;
        assert.ok(row>=10 && row<118 && col>=10 && col<118,name+' touches the gutter');
        if(a>=128)visible++;
      }
    }
    assert.ok(visible>1000,name+' is missing');
    prints.add(pixel.toString('base64'));
  }
  assert.equal(prints.size,names.length);
});

test('Dragon text names its own companions and the rider recovery',()=>{
  assert.match(effectText('dravenna'),/egg or hatchling/);
  for(const slug of ['glacendra','ashkarion'])assert.match(effectText(slug),/rider from your graveyard/);
  assert.match(effectText('rimelda'),/random card/);
  assert.match(effectText('drakhavn'),/1000 LP/);
});

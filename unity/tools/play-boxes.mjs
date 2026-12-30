// node unity/tools/play-boxes.mjs [phone|tablet|wide|desktop] [directory] [URL]
// MYTHOS_BOXES_ALL=1 also taps the edge and centre of every case in the fan.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';

const [mode='phone',dir='build/boxes-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','tablet','wide','desktop','webkit'].includes(mode));
const {walk,decks}=JSON.parse(fs.readFileSync(new URL('../Mythos/Assets/Mythos/Resources/mythos-data.json',import.meta.url)));
assert.equal(new Set(walk).size,23);
const gate=()=>{if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE)};
gate();
sharp.concurrency(1);
sharp.cache(false);
const thumb=image=>image.resize(16,24,{fit:'fill'}).removeAlpha().raw().toBuffer();
const prints={};
for(const deck of walk)prints[deck]=await thumb(sharp('assets/lobby/boxes/'+deck.toLowerCase()+'.webp'));
fs.mkdirSync(dir,{recursive:true});
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const count=w>=1340?3:4,step=Math.min((w-216)/(2*count+1),count===3?166:137);
const visits=[],errors=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
p.on('console',m=>{
  if(/Exception|Shader error|Missing art|could not load|context lost|abort\(/i.test(m.text()))errors.push(m.text().slice(0,220));
});

function share(frame,[x,y,dx,dy],test){
  const l=Math.round(x*u),r=Math.round((x+dx)*u),t=Math.round(y*u),b=Math.round((y+dy)*u);
  let n=0;
  for(let j=t;j<b;j++)for(let i=l;i<r;i++){
    const k=3*(j*width+i);
    if(test(frame[k],frame[k+1],frame[k+2]))n++;
  }
  return n/((r-l)*(b-t));
}
const gold=(r,g,b)=>r>128&&r-b>35&&g-b>12;
const paper=(r,g,b)=>Math.min(r,g,b)>150;
function tone(frame,deck,rect){
  const [r,g,b]=Buffer.from(decks[deck].color.slice(1),'hex');
  return share(frame,rect,(a,c,d)=>Math.abs(a-r)+Math.abs(c-g)+Math.abs(d-b)<39);
}
function crest(frame,deck,x,y,size){
  assert.ok(tone(frame,deck,[x-size/2,y-size/2,size,size])>.08,'Missing '+deck+' crest at '+[x,y]);
}

// Compare the printed front and spine against all 23 originals. Exclude the
// transparent corners and the overlaid check. The same print appears at three sizes.
async function match(frame,deck,[x,y,dx,dy]){
  const span=Math.min(dx,dy*365/509),tall=span*509/365;
  const image=sharp(frame,{raw:{width,height,channels:3}});
  const sample=await thumb(image.extract({left:Math.round((x-span/2)*u),top:Math.round((y-tall/2)*u),
    width:Math.round(span*u),height:Math.round(tall*u)}));
  const scores=Object.entries(prints).map(([name,ref])=>{
    let n=0;
    for(let j=4;j<18;j++)for(let i=3*(j*16+2);i<3*(j*16+14);i++)n+=Math.abs(ref[i]-sample[i]);
    return [name,+(n/(14*12*3)).toFixed(2)];
  }).sort((a,b)=>a[1]-b[1]);
  const [[nearest,error]]=scores;
  assert.ok(nearest===deck&&error<18,'Expected '+deck+', closest prints '+scores.slice(0,2));
  return {deck,error};
}

function box(offset){
  const size=offset?Math.min(107,step*.785):Math.min(124,step*.94);
  return [w/2+offset*step,h-76-(offset ? .58*Math.abs(offset) : 13)-size*.729,size*1.088,size*1.546];
}
const home=(mine,rival)=>frame=>{
  crest(frame,mine,w*.037+41,65.5,75);
  return match(frame,rival,[w*.037+50.5,h-81.5,93,122]);
};
const fan=(deck,using='Dragon')=>async frame=>{
  crest(frame,deck,w*.04+38,h*.32-16,75);
  crest(frame,using,w-265,44,53);
  const distance=walk.indexOf(using)-walk.indexOf(deck);
  const offset=distance-Math.round(distance/walk.length)*walk.length;
  // The lower half of the lettering is clear of the preview underline.
  const inUse=x=>share(frame,[x-32,h-59,64,9],gold)>.025;
  if(offset)assert.ok(!inUse(w/2),'Preview marked In use for '+deck);
  if(Math.abs(offset)<=count){
    const [x]=box(offset);
    assert.ok(inUse(x),'Missing In use below '+using);
    if(offset)await match(frame,using,box(offset));
  }
  return match(frame,deck,box(0));
};
const tx=w/2-19.5,ty=h/2-228;
const reader=deck=>frame=>{
  crest(frame,deck,tx+35,ty+44,72);
  for(const [label,y,dy,test] of [['story',95,78,paper],['ace',197,46,paper],['stats',245,32,gold],['cost',287,94,paper]])
    assert.ok(share(frame,[tx,ty+y,463,dy],test)>.009,'Missing '+deck+' '+label);
  return match(frame,deck,[w/2-278,h/2,397,520]);
};
const editor=valid=>frame=>{
  crest(frame,'Clockwork',180,42,54);
  const fill=tone(frame,'Clockwork',[w-209,19,149,42]);
  assert.ok(valid?fill>.4:fill<.05,'Unexpected Use deck state');
  return {fill};
};

// Send one input, then wait for its visible result. Never retry a missed tap.
let last;
async function visit(name,point,check){
  const entry={name};
  visits.push(entry);
  if(point){
    const [x,y]=entry.tap=point.map(n=>Math.round(n*u));
    if(touch)await p.touchscreen.tap(x,y);
    else {await p.mouse.click(x,y,{delay:90});await p.mouse.move(width/2,4)}
  }
  await p.waitForTimeout(430);
  const until=Date.now()+(address?35000:12000);
  while(true){
    const png=await p.screenshot({scale:'css'});
    assert.deepEqual(errors,[]);
    last=await sharp(png).removeAlpha().raw().toBuffer();
    try{entry.result=await check(last);fs.writeFileSync(dir+'/'+name+'.png',png);break}
    catch(e){
      if(!(e instanceof assert.AssertionError)||Date.now()>until)throw e;
      await p.waitForTimeout(180);
    }
  }
  console.log('ok',mode,name,entry.result);
}
async function tapBox(name,offset,deck,using='Dragon'){
  const rect=box(offset),[x,y,span]=rect;
  await match(last,deck,rect);
  // Land on the visible spine or left edge, inside this slot and clear of the row arrows.
  const edge=Math.sign(offset)*.37*span;
  assert.ok(Math.abs(edge)<step/2-3&&x+edge>105&&x+edge<w-105);
  await visit(name,[x+edge,y],offset?fan(deck,using):reader(deck));
}
const outside=[32,h*.48],choose=[w-178,h*.46-19];
const minusX=w-Math.min(478,Math.max(383,w*.326))+58;
const counterY=h-192-Math.max(0,(h-680)*.24);
try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  await visit('home',null,home('Dragon','Kitchen'));
  await visit('my-decks',[177,h*.5-37],fan('Dragon'));
  await tapBox('read-dragon',0,'Dragon');
  await visit('next-kitchen',[tx+414,ty+422],reader('Kitchen'));
  await visit('prev-dragon',[tx+49,ty+422],reader('Dragon'));
  await visit('next-again',[tx+414,ty+422],reader('Kitchen'));
  await visit('dismiss',outside,fan('Kitchen'));
  await tapBox('back-to-dragon',-1,'Dragon');
  if(process.env.MYTHOS_BOXES_ALL==='1'){
    for(const deck of [...walk.slice(1),walk[0]]){
      gate();
      await tapBox(deck+'-edge',1,deck);
      await tapBox(deck+'-centre',0,deck);
      await visit(deck+'-dismiss',outside,fan(deck));
    }
  }
  await tapBox('preview-clockwork',2,'Clockwork');
  await tapBox('read-clockwork',0,'Clockwork');
  await visit('back-to-preview',[tx+232,ty+422],fan('Clockwork'));
  await visit('edit-preview',[w-175,h*.46+57],editor(true));
  await visit('remove-copy',[minusX,counterY],editor(false));
  await visit('restore-copy',[w-58,counterY],editor(true));
  await visit('still-using-dragon',[75,41],fan('Clockwork'));
  await visit('equip-clockwork',choose,home('Clockwork','Kitchen'));
  await visit('equipped',[169,58],fan('Clockwork','Clockwork'));
  await visit('done',choose,home('Clockwork','Kitchen'));
  await visit('rival',[w*.037+50.5,h-81.5],fan('Kitchen','Kitchen'));
  await tapBox('preview-rival',-1,'Dragon','Kitchen');
  await visit('view-rival',[w*.04+82,h*.32+161],reader('Dragon'));
  await visit('close-rival',[w/2+437,h/2-204],fan('Dragon','Kitchen'));
  await visit('choose-rival',choose,home('Clockwork','Dragon'));
}catch(e){
  errors.push(e.stack);
  await p.screenshot({path:dir+'/failure.png',scale:'css',timeout:3000}).catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/review.json',JSON.stringify({mode,width,height,touch,visits,errors},null,2)+'\n');
  await close();
}

// Simulate showing and hiding 75 px of browser controls without leaving landscape.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {distance,player} from './web-player.mjs';
import {digitChange,duelControls,menuVisible} from './duel-controls.mjs';

const [mode='webkit',out='build/resize-'+mode,address]=process.argv.slice(2);
assert.ok(mode==='phone' || mode==='webkit','Choose a touch browser');
fs.mkdirSync(out,{recursive:true});
sharp.concurrency(1);
const {p,url,close,width}=await player(mode,address);
const assets=[],issues=[],sizes=[];
let height,unit,h,w,controls,fusion;
const wait=ms=>p.waitForTimeout(ms);
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{
  const path=new URL(r.url()).pathname;
  if(r.status()>=400)issues.push([path,r.status()]);
  if(path.includes('/monsters/'))assets.push(path);
});
p.on('console',m=>{
  if(/Exception|Shader error|Missing art|could not load|context lost|abort\(/i.test(m.text()))issues.push(m.text().slice(0,140));
});
async function resize(y,delay=960){
  height=y;
  unit=Math.min(width/1170,height/680);
  w=width/unit;h=height/unit;
  controls=duelControls(width,height);
  fusion=controls.fusion();
  await p.setViewportSize({width,height});
  if(delay)await wait(delay);
}
async function tap(point,delay=590){
  await p.touchscreen.tap(point[0]*unit,point[1]*unit);
  await wait(delay);
}
async function shot(name){
  const image=await p.screenshot({path:out+'/'+name+'.png',scale:'css'});
  const box=await p.evaluate(()=>{
    const el=document.getElementById('player');
    return [innerWidth,innerHeight,el.clientWidth,el.clientHeight,el.width,el.height];
  });
  sizes.push({name,box});
  assert.deepEqual(box.slice(0,4),[width,height,width,height],name);
  assert.ok(Math.abs(box[4]/box[5]-width/height)<.01,name+' buffer shape');
  return image;
}
const patch=(img,x,y,dx,dy)=>sharp(img).extract({
  left:Math.round(x*unit),top:Math.round(y*unit),width:Math.round(dx*unit),height:Math.round(dy*unit),
}).removeAlpha();
const menu=img=>patch(img,18,21,101,43).grayscale().raw().toBuffer();
const score=img=>patch(img,w-139,42,110,43).raw().toBuffer();
const loaded=()=>assets.filter(path=>path.endsWith('/monsters/glacendra.bytes')).length;

try{
  await resize(315,0);
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  await wait(2200);
  await shot('lobby');
  await tap([176,h*.5+120],830);
  await tap([w*.5-1.5*Math.min(372,(w-48)/4),305],3100);
  await tap(controls.empty);
  const idle=await menu(await shot('rest'));
  assert.ok(menuVisible(idle,idle));
  await tap(controls.slot(4).point);
  assert.ok(!menuVisible(idle,await menu(await shot('select'))),'Inspector did not open');
  await tap(fusion.activate);
  const options=await shot('results');
  assert.equal(loaded(),0);
  await tap(fusion.target);
  assert.ok(await distance(options,await shot('materials'))>5,'Material picker did not open');
  await tap(fusion.materials[0]);
  await shot('partial');
  await resize(390);
  await shot('partial-tall');
  await tap(fusion.materials[1]);
  await shot('review-tall');
  await resize(315);
  const ready=await shot('review-short');
  // Selecting a result warms its model. Only confirmation pays for it.
  assert.equal(loaded(),1);
  assert.ok(!menuVisible(idle,await menu(ready)),'Resize closed payment');
  await tap(fusion.confirm,8000);
  const field=await shot('summoned');
  assert.equal(loaded(),1);
  assert.ok(await distance(ready,field)>7 && menuVisible(idle,await menu(field)),'Summon did not resolve');
  await tap(controls.figure('F'));
  await shot('attack');
  await resize(390);
  await shot('attack-tall');
  await tap(controls.attack('F'),4650);
  await resize(315);
  const after=await shot('after');
  assert.ok(menuVisible(idle,await menu(after)),'Controls did not return');
  assert.ok(digitChange(await score(field),await score(after))>3,'Rival life did not change');
  assert.deepEqual(issues,[]);
}finally{
  fs.writeFileSync(out+'/report.json',JSON.stringify({mode,assets,sizes,issues},null,2)+'\n');
  await close();
}
console.log(mode,'payment and attack survived four landscape height changes');

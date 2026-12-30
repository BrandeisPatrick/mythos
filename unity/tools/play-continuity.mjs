// Check the opening surface, a hidden set, a deliberately slow model request and a tap during recovery.
// Runs against the actual Web player in a disposable browser profile. No gameplay state is injected.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
const [mode='phone',dir='build/continuity',address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,close,width,height,touch}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u,drawer=Math.min(468,Math.max(396,w*.328));
const issues=[],requests=[],results={mode,width,height,requests,issues};
const wait=ms=>p.waitForTimeout(ms);
async function tap(x,y,delay=480){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else await p.mouse.click(x*u,y*u,{delay:98});
  if(delay)await wait(delay);
}
async function shot(label){
  return p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
}
async function sample(img,cx,cy,ww,hh){
  const left=Math.round((cx-ww/2)*u),top=Math.round((cy-hh/2)*u);
  return sharp(img).extract({left,top,width:Math.round(ww*u),height:Math.round(hh*u)})
    .resize(96,64,{fit:'fill'}).removeAlpha().raw().toBuffer();
}
const zone=img=>sample(img,w*.5,h*.548,112,85);
const menu=img=>sample(img,72,41,98,46);
const inspector=img=>sample(img,172,182,286,192);
const diff=(a,b)=>Math.round(100*a.reduce((sum,n,i)=>sum+Math.abs(n-b[i]),0)/a.length)/100;
let delay=0;
let arenaPending=false;
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname)});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|InvalidOperation|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});
async function open(){
  await tap(176,h/2+120);
  await tap(w/2-1.5*Math.min(372,(w-48)/4),300,delay?2160:530);
  let cover;
  if(!delay){
    assert.ok(arenaPending,'Expected an outstanding arena request');
    cover=await shot('waiting-for-arena');
    await wait(1870);
  }
  await tap(drawer-17,43);
  const start=await shot('opening-'+delay);
  if(cover){
    const hand=img=>sample(img,w*.5,h-76,411,109);
    results.dealDelta=diff(await hand(cover),await hand(start));
    assert.ok(results.dealDelta>20,'Hand dealt before the arena arrived');
  }
  const span=w-543,size=Math.min(108,Math.max(64,span/(8*1.105+.22)));
  await tap(w/2-1.5*Math.min(size*1.115,(span-size*1.23)/7),h-77);
  return start;
}
try{
  await p.route('**/grounds/dragon.bytes',async r=>{
    if(!delay){
      arenaPending=true;
      await wait(950);
      arenaPending=false;
    }
    await r.continue().catch(e=>issues.push(e.message));
  });
  await p.route('**/monsters/rimelda.bytes',async r=>{
    requests.push({delay});
    await wait(delay);
    await r.continue().catch(e=>issues.push(e.message));
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2700);
  const home=await shot('home');
  const before=await open();
  const action=14+drawer*.5;
  await tap(action,375,355);
  await shot('turning-down');
  await wait(1250);
  const set=await shot('set');
  assert.equal(requests.length,0,'Loading the set defender exposed the hidden creature');
  results.hiddenDelta=diff(await zone(set),await zone(before));
  assert.ok(results.hiddenDelta>14,'Card back absent in the chosen zone');
  assert.ok(diff(await menu(set),await menu(before))<8,'Set did not restore controls');
  await tap(71,41);
  await tap(w/2,h/2+42,1260);
  assert.ok(diff(await inspector(home),await inspector(await shot('returned')))<6,'Could not leave the set lesson');

  delay=2050;
  const second=await open();
  await tap(action,307,1140);
  const waiting=await shot('loading');
  assert.equal(requests.length,1,'A confirmed public play should warm one model');
  results.printDelta=diff(await zone(waiting),await zone(second));
  assert.ok(results.printDelta>12,'A blank zone was left while the rig loaded');
  await wait(1460);
  await shot('emerging');
  // Ask for an inspection during the entrance. A second tap must not automatically play a card.
  await tap(w/2,h-80,100);
  await tap(w/2,h-80,2530);
  const held=await shot('queued');
  results.inspectorDelta=diff(await inspector(held),await inspector(second));
  assert.ok(results.inspectorDelta>14,'The tap during recovery was discarded');
  await tap(drawer-17,43,420);
  const final=await shot('settled');
  results.printRemoved=diff(await zone(waiting),await zone(final));
  assert.ok(results.printRemoved>12,'Landing print still visible on a loaded rig');
  assert.ok(diff(await menu(final),await menu(before))<8,'Controls did not resume once the model arrived');
  assert.equal(requests.length,1,'Duplicate monster request');
  assert.deepEqual(issues,[]);
  console.log(mode,'set, delayed load, handoff, repeat inspection and controls verified',results);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(results,null,2)+'\n');
  await close();
}

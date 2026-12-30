// node unity/tools/play-late.mjs phone build/late-hand [URL]
// Keep the real Dragon practice model pending past the four-second fallback.
// Rimelda attacks the stronger Flame Patty and loses. She must stay a print
// through the wind-up and never reappear in the zone after her defeat.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls} from './duel-controls.mjs';

const [mode='phone',dir='build/late-hand',address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const unit=Math.min(width/1170,height/680),w=width/unit,h=height/unit;
const actions=duelControls(width,height);
const depth=Math.min(h,w*7.28/12.28);
const wait=ms=>p.waitForTimeout(ms);
const shot=label=>p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
async function tap(x,y,delay=480){
  if(touch)await p.touchscreen.tap(x*unit,y*unit);
  else await p.mouse.click(x*unit,y*unit,{delay:98});
  if(delay>0)await wait(delay);
}
const crop=(img,x,y,a,b)=>sharp(img).extract({
  left:Math.round((x-a/2)*unit),top:Math.round((y-b/2)*unit),
  width:Math.round(a*unit),height:Math.round(b*unit),
}).removeAlpha().raw().toBuffer();
const menu=img=>crop(img,72,41,98,46);
const life=img=>crop(img,194,h-59,93,33);
const zone=img=>crop(img,w/2,actions.near.y,depth*.20,depth*.176);
const diff=(a,b)=>a.reduce((n,v,i)=>n+Math.abs(v-b[i]),0)/a.length;
// Follow the blue-slate print up the central lane. The red 3D archer
// leaves only a few blue pixels over the warm Dragon board.
async function print(img){
  const rgb=await crop(img,w/2,(actions.near.y+actions.far.y)/2,.54*depth,.44*depth);
  const stride=3*Math.round(.54*depth*unit);
  let blue=0,totalY=0;
  for(let i=0;i<rgb.length;i+=3){
    if(rgb[i+2]>rgb[i]+20&&rgb[i+2]>rgb[i+1]+9&&rgb[i+2]>=69){
      blue++;
      totalY+=Math.floor(i/stride);
    }
  }
  return {blue,y:blue?Math.round(totalY/blue):null};
}
const issues=[],report={mode,width,height,issues,starts:[],samples:[]};
const release=Promise.withResolvers();
const path='/monsters/rimelda.bytes';
const match=r=>new URL(r.url()).pathname.endsWith(path);
p.on('pageerror',e=>issues.push(e.message));
p.on('request',r=>{if(match(r))report.starts.push(Date.now())});
p.on('response',r=>{
  if(match(r))report.responseAt=Date.now();
  if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname);
});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|InvalidOperation|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});
try{
  await p.route(url=>url.pathname.endsWith(path),async route=>{
    await release.promise;
    await route.continue().catch(e=>issues.push(e.message));
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2700);
  await tap(176,h/2+120);
  await tap(w/2-1.5*Math.min(372,(w-48)/4),300,2700);
  await tap(...actions.fusion().cancel);
  const empty=await shot('opening'),idle=await menu(empty);
  await tap(...actions.rimelda);
  assert.equal(report.starts.length,0,'Selection alone requested the model');
  await tap(...actions.summon,1580);
  assert.equal(report.starts.length,1,'Expected one model request after Summon');
  const start=report.starts[0];
  report.seated=await print(await shot('seated'));
  assert.ok(report.seated.blue>.003*(depth*unit)**2,'No public print while waiting for the model');
  await wait(Math.max(0,start+5100-Date.now()));
  while(Date.now()-start<11000){
    const screen=await p.screenshot({scale:'css'});
    if(diff(idle,await menu(screen))<8){report.readyMs=Date.now()-start;break}
    await wait(85);
  }
  assert.ok(report.readyMs,'The waiting player never regained control');
  const fallback=await shot('fallback');
  report.fallback=await print(fallback);
  assert.ok(report.fallback.blue>report.seated.blue*.65,'The public print vanished at the deadline');
  await tap(...actions.figure('F'),340);
  const forecast=await shot('forecast');
  const attack=img=>crop(img,...actions.attack('F'),78,35);
  assert.ok(diff(await attack(fallback),await attack(forecast))>14,'The waiting print could not attack');
  // Hold the forecast just long enough to make an uncached seven-second
  // response reproducible near the start of the exchange.
  await wait(Math.max(0,start+6800-Date.now()));
  await tap(...actions.attack('F'),0);
  const strike=Date.now();
  report.attackMs=strike-start;
  // Let the request complete during wind-up, when a newly arrived idle
  // model must not substitute itself for the committed attacker.
  await wait(Math.max(130,start+7100-Date.now()));
  report.heldMs=Date.now()-start;
  release.resolve();
  for(const at of [530,790,990,1180,1370,1510,1870,2450,3400,4500]){
    await wait(Math.max(0,strike+at-Date.now()));
    const img=await shot('attack-'+at);
    report.samples.push({ms:Date.now()-strike,...await print(img)});
  }
  assert.ok(report.heldMs>=7000,'The slow request missed its hold');
  const responseMs=report.responseAt-strike;
  assert.ok(responseMs>0&&responseMs<1300,'The response did not arrive during the attack wind-up');
  const windup=report.samples.filter(s=>s.ms>=responseMs+200&&s.ms<=1580);
  assert.ok(windup.length>=2,'Insufficient samples after the model arrived');
  assert.ok(windup.every(s=>s.blue>report.fallback.blue*.33),
    'The model replaced the committed print during the attack');
  assert.ok(windup.some(s=>s.y<report.fallback.y-.06*depth*unit),
    'The fallback print stayed in its zone instead of attacking');
  const final=await shot('settled');
  assert.ok(diff(idle,await menu(final))<8,'Combat did not restore the controls');
  assert.ok(diff(await life(final),await life(empty))>3,'The losing attack never resolved');
  assert.ok(diff(await zone(final),await zone(empty))<8,'The late model returned to the defeated zone');
  assert.equal(report.starts.length,1,'Duplicate late-model request');
  assert.deepEqual(issues,[]);
  console.log(mode,'late attack verified',report);
}catch(error){
  issues.push(error.message);
  await shot('failure').catch(()=>{});
  throw error;
}finally{
  release.resolve();
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

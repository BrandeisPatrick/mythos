// Compare the same concealed defender with both attack speeds. Use ordinary
// player inputs. The mixer receives the Unity events before browser decoding.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {player} from './web-player.mjs';
import {duelControls} from './duel-controls.mjs';

const [mode='phone',dir='build/tempo-'+mode,address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
const {p,url,width,height,touch,close}=await player(mode,address);
const ui=duelControls(width,height),u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const wait=ms=>p.waitForTimeout(ms);
const report={mode,errors:[]};
p.on('pageerror',e=>report.errors.push(e.message));
p.on('console',m=>{
  if(/Exception|Shader error|Missing art|context lost|abort\(/i.test(m.text()))report.errors.push(m.text().slice(0,200));
});
async function tap(x,y,delay=480){
  if(touch)await p.touchscreen.tap(u*x,u*y);
  else {await p.mouse.click(u*x,u*y,{delay:92});await p.mouse.move(width-3,3)}
  await wait(delay);
}
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
async function action(point,ms){
  await p.evaluate(()=>{window.cues=[]});
  await tap(...point,ms);
  return p.evaluate(()=>window.cues.map(c=>({name:c.name,ms:Math.round(c.t-window.released)})));
}
try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  await p.evaluate(()=>{
    window.cues=[];
    addEventListener('pointerup',()=>{window.released=performance.now()},true);
    const bus=window.mythosEffects,original=bus.play;
    bus.play=function(name,...args){
      window.cues.push({name,t:performance.now()});
      return original.call(this,name,...args);
    };
  });
  await wait(2550);
  await tap(176,h/2+120);
  await tap(w/2+1.5*Math.min(372,(w-48)/4),300,2850);
  for(const speed of ['standard','quick']){
    const step=report[speed]={};
    step.summon=await action(ui.primary,6800);
    await tap(...ui.figure('R'));
    await shot(speed+'-selection');
    step.attack=await action(ui.attack('R'),5100);
    await shot(speed+'-finish');
    assert.deepEqual(step.attack.map(x=>x.name),['turn','latch','loose','ice_shot','scatter']);
    assert.ok(step.attack[0].ms>=0 && step.attack[0].ms<350,'The flip cue should start before the reverse is visible');
    if(speed==='standard'){
      await tap(71,41);
      await shot('menu');
      await tap(w/2,h/2-227);
      await shot('your-attacks');
      await tap(w/2,h/2+130,3040);
    }
  }
  const {standard:a,quick:b}=report;
  assert.equal(a.summon.length,b.summon.length);
  assert.ok(a.summon.length>2);
  assert.deepEqual(a.summon.map(x=>x.name),b.summon.map(x=>x.name));
  assert.ok(Math.abs(a.summon.at(-1).ms-b.summon.at(-1).ms)<380,'Attack speed changed the summon');
  const ratio=b.attack[3].ms/a.attack[3].ms;
  assert.ok(ratio>.54 && ratio<.80,'Incorrect speed at contact');
  assert.deepEqual(report.errors,[]);
  console.log('Attack contact',a.attack[3].ms,b.attack[3].ms,'ms. Last summon cue',
    a.summon.at(-1).ms,b.summon.at(-1).ms,'ms');
}catch(error){
  await shot('failure').catch(()=>{});
  throw error;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

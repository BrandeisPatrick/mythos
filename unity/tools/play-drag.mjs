// node unity/tools/play-drag.mjs [phone|wide] [directory] [URL]
// Exercise the real practice table. A drop offers a move. Only a tap commits it.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible,watchDefender} from './duel-controls.mjs';

const [mode='phone',dir='build/drag-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const controls=duelControls(width,height),defender=await watchDefender(p);
// Choose the lane left of centre, also Drakhavn's starting lane in Norse practice.
const source=controls.figure('R'),attack=controls.attack('R'),target=[w/2,h*.29];
const lane=[source[0],h*.585],stats=[source[0],h*.638],life=[194,h-59];
const summon=[lane[0]-.82*d,h*.51-.67*d],set=[lane[0]+1.185*d,summon[1]];
const issues=[],delta={},report={mode,width,height,touch,delta,issues,rimeldaRequests:0};
let committed=false;
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('request',r=>{
  const path=new URL(r.url()).pathname;
  if(path.endsWith('/monsters/rimelda.bytes'))report.rimeldaRequests++;
  if(!committed && /cheddar/i.test(r.url()))issues.push('Early defender request '+path);
});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()) ||
    !committed && /cheddar/i.test(m.text()))issues.push(m.text().slice(0,220));
});

const wait=ms=>p.waitForTimeout(ms);
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
const menu=async()=>sharp(await p.screenshot({scale:'css',clip:{x:24*u,y:22*u,width:96*u,height:42*u}}))
  .removeAlpha().raw().toBuffer();
async function change(key,a,b,[x,y],sx=64,sy=36){
  const sample=img=>sharp(img).extract({left:Math.round((x-sx/2)*u),top:Math.round((y-sy/2)*u),
    width:Math.round(sx*u),height:Math.round(sy*u)}).removeAlpha().raw().toBuffer();
  const first=await sample(a),second=await sample(b);
  return delta[key]=Math.round(100*first.reduce((n,v,i)=>n+Math.abs(v-second[i]),0)/first.length)/100;
}
async function tap(x,y,delay=430){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else await p.mouse.click(x*u,y*u,{delay:100});
  if(delay)await wait(delay);
}
async function drag(from,to,name,release){
  const session=touch && await p.context().newCDPSession(p);
  const finger=(type,x,y)=>session.send('Input.dispatchTouchEvent',{
    type,touchPoints:type==='touchEnd'?[]:[{x:x*u,y:y*u,id:1}]
  });
  async function move([x,y],[a,b]){
    if(touch)for(let n=1;n<=7;n++){
      await finger('touchMove',x+(a-x)*n/7,y+(b-y)*n/7);
      await wait(32);
    }
    else await p.mouse.move(a*u,b*u,{steps:12});
    await wait(130);
  }
  if(touch)await finger('touchStart',...from);
  else {await p.mouse.move(from[0]*u,from[1]*u);await p.mouse.down()}
  await wait(110);
  await move(from,to);
  const hover=name && await shot(name);
  if(release)await move(to,release);
  if(touch){await finger('touchEnd');await session.detach()}
  else await p.mouse.up();
  await wait(430);
  return hover;
}
async function settle(idle,name){
  const start=Date.now();
  while(Date.now()-start<14000){
    if(menuVisible(idle,await menu())){await wait(350);return shot(name)}
    await wait(205);
  }
  assert.fail(name+' did not return control');
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2700);
  const practice=async index=>{
    await tap(176,h/2+120);
    await tap(w/2+(index-1.5)*Math.min(372,(w-48)/4),300,2550);
  };
  await practice(0);
  await tap(...controls.fusion().cancel);
  const opening=await shot('opening'),idle=await menu();
  await tap(...controls.rimelda);
  const tapped=await shot('tapped');
  for(const key of ['summon','set'])
    assert.ok(await change('tap-'+key,opening,tapped,controls[key])>10,'Tap missed '+key);
  await tap(...controls.rimelda);

  // Pass over a legal slot before letting go on the wrong side.
  const hover=await drag(controls.rimelda,lane,'hover',target);
  assert.ok(await change('lifted',opening,hover,lane,60,84)>14,'The card did not follow the drag');
  assert.ok(await change('free-zone',opening,hover,[w/2,lane[1]],150,94)>1,'Free zone was unmarked');
  const cancelled=await shot('cancelled');
  assert.ok(await change('fan-restored',opening,cancelled,controls.rimelda,70,68)<6,'Lost the hand card');
  assert.ok(await change('lane-restored',opening,cancelled,lane,128,105)<6,'Invalid drop kept a card');
  assert.ok(menuVisible(idle,await menu()),'Invalid drop left an action open');
  await drag(controls.rimelda,lane);
  const choice=await shot('dropped');
  assert.ok(await change('drop-summon',opening,choice,summon)>10,'Missing Summon above the drop');
  assert.ok(await change('drop-set',opening,choice,set)>10,'Missing Set above the drop');
  assert.equal(report.rimeldaRequests,0,'A tap or drop played Rimelda before confirmation');
  await tap(...summon,1650);
  const placed=await settle(idle,'summoned');
  assert.equal(report.rimeldaRequests,1,'Expected a single confirmed summon');
  assert.ok(await change('chosen-stats',opening,placed,stats,130,28)>15,'The chosen lane is empty');
  assert.ok(await change('centre-stats',opening,placed,[w/2,stats[1]],130,28)<8,'Used the default lane');

  // Moving back onto the attacker must cancel the drag without triggering a tap.
  const aim=await drag(source,target,'aim',lane);
  assert.ok(await change('target',placed,aim,[w/2,h*.246],130,84)>3,'Defender was unmarked');
  assert.ok(menuVisible(idle,await menu()),'Cancelled attack left an action open');
  await drag(source,target);
  const preview=await shot('forecast');
  assert.ok(await change('attack',placed,preview,attack)>14,'No attack confirmation');
  assert.ok(await change('life-preview',placed,preview,life,93,33)<4,'Preview spent life');
  // The release only aimed. Tapping the highlighted defender a second time
  // should confirm, just like the separate Attack key tested below.
  await tap(...target,1850);
  const result=await settle(idle,'defeat');
  assert.ok(await change('life-loss',placed,result,life,93,33)>3,'Stronger defender dealt no damage');
  assert.ok(await change('vacated',opening,result,stats,130,28)<8,'Rimelda did not leave her lane');

  await tap(71,41);
  await tap(w/2,h/2+42,1350);
  await practice(3);
  await tap(...controls.primary,2850);
  const hidden=await settle(idle,'norse');
  const aiming=await drag(source,target,'hidden-aim');
  assert.ok(await change('back-aim',hidden,aiming,target,64,26)<6,'Drag uncovered the defender');
  const forecast=await shot('hidden-forecast');
  assert.ok(await change('hidden-attack',hidden,forecast,attack)>14,'No attack on a hidden defender');
  assert.ok(await change('back',hidden,forecast,target,64,26)<6,'Preview uncovered the defender');
  defender.concealed(0);
  await tap(...attack,0);
  committed=true;
  await wait(2300);
  const cleared=await settle(idle,'revealed-and-defeated');
  report.defenderRequestedMs=await defender.revealed(0);
  assert.ok(await change('defeat',hidden,cleared,target,85,40)>12,'Hidden defender survived the attack');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'drag, cancel, lane, attack and concealed defender',report);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

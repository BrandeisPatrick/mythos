// Repeat a player's route through All 23 decks, a five-part dish, the log
// and a split from the continuous spell after attacking. Use the visible controls.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player,distance} from './web-player.mjs';
import {duelControls} from './duel-controls.mjs';

const args=process.argv.slice(2),covered=args.includes('--covered');
const [mode='phone',dir='build/kitchen-'+mode,address]=args.filter(a=>!a.startsWith('--'));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const layout=duelControls(width,height),cook=layout.fusion('Kitchen');
const errors=[],models=[],report={width,height,touch,covered,errors,models};
const release=Promise.withResolvers();
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    errors.push(m.text().slice(0,220));
});
p.on('response',r=>{
  if(r.status()>=400)errors.push(r.status()+' '+r.url());
  const part=new URL(r.url()).pathname.split('/monsters/')[1];
  if(part)models.push(part);
});
const wait=ms=>p.waitForTimeout(ms);
async function tap(x,y,ms=450) {
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:80});await p.mouse.move(width-2,1)}
  await wait(ms);
}
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
function part(image,x,y,a,b) {
  return sharp(image).extract({left:Math.round(x*u),top:Math.round(y*u),
    width:Math.round(a*u),height:Math.round(b*u)}).png().toBuffer();
}
async function rivalGauge(image){
  const stripe=await part(image,w-181,83,143,13);
  const {data,info}=await sharp(stripe).removeAlpha().raw().toBuffer({resolveWithObject:true});
  let longest=0;
  for(let y=0;y<info.height;y++){
    let n=0;
    for(let x=0;x<info.width;x++){
      const k=3*(y*info.width+x),r=data[k],g=data[k+1],b=data[k+2];
      if(r>185 && r-g>55 && g<185 && r-b>55)n++;
    }
    longest=Math.max(longest,n);
  }
  return longest;
}
try {
  if(covered)await p.route(url=>url.pathname.endsWith('/monsters/cheddar.bytes'),async route=>{
    report.delayed=true;
    await release.promise;
    await route.continue().catch(e=>errors.push(e.message));
  });
  await p.addInitScript(()=>{
    const times=window.gameFrames=[];
    let changed=false;
    addEventListener('pointerup',event=>{
      if(event.target.id==='player')window.lastInput=performance.now();
    },true);
    const gl=WebGL2RenderingContext.prototype;
    for(const name of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){
      const original=gl[name];
      if(original)gl[name]=function(...args){changed=true;return original.apply(this,args)};
    }
    function tick(t){if(changed)times.push(t);changed=false;requestAnimationFrame(tick)}
    requestAnimationFrame(tick);
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(4600);
  await tap(176,h/2+120,1750);
  await tap(w-142,48,1720);
  report.fan=await p.evaluate(()=>{
    const ts=window.gameFrames,t=window.lastInput;
    const i=ts.findIndex(n=>n>t);
    const a=ts.slice(i-1).filter(n=>n<t+1450);
    const dt=a.slice(1).map((v,k)=>v-a[k]).sort((x,y)=>x-y);
    return {firstDrawMs:a[1]-t,frames:dt.length,p95ms:dt[Math.floor(.95*dt.length)],worstMs:dt.at(-1)};
  });
  console.log('First visit to All 23',report.fan);
  assert.ok(report.fan.frames>12 && report.fan.firstDrawMs<400,'Deck picker was unresponsive');
  const fan=await shot('fan');
  const side=w>=1340?3:4,pitch=Math.min((w-216)/(side*2+1),side===3?166:137);
  await tap(w/2+pitch,h-145,1020);
  assert.ok(await distance(fan,await shot('kitchen'))>4,'Kitchen was not selected');
  await tap(w-166,h*.46-19,2440);
  await shot('cook');
  if(covered){
    await tap(w*.74,h*.29);
    const bun=layout.slot(6,6);
    await tap(...bun.point);
    await tap(bun.raisedX+1.21*d,bun.row,1640);
    await shot('set-bun');
    assert.ok(!models.includes('bun.bytes'),'Revealed the set ingredient');
    const recipe=layout.slot(2,5);
    await tap(...recipe.point);
    await tap(recipe.raisedX-.62*d,recipe.row);
  }else await tap(...cook.activate);
  const menu=await shot('results');
  await tap(w/2+Math.min(432,(w-40)/3),h-149);
  const ready=await shot('ready');
  assert.ok(await distance(menu,ready)>3,'Could not choose Clubossus');
  await tap(...cook.confirm,7350);
  const dish=await shot('dish');
  assert.ok(models.includes('clubossus.bytes') && await distance(dish,ready)>8,'Missing Clubossus');
  await tap(188,42);
  const record=await shot('log');
  assert.ok(await distance(dish,record)>9,'Could not open the log');
  await tap(27,156);
  assert.ok(await distance(dish,await shot('dismissed'))<9,'Log did not close');
  const spell=layout.slot(1,1);
  await tap(...spell.point);
  await shot('way');
  await tap(spell.raisedX-.62*d,spell.row,2650);
  const active=await shot('active');
  // A field ingredient in Zone 2 makes the dish appear one lane left.
  const {step,y}=layout.near;
  await tap(w/2-(covered?step:0),y-.12*step);
  await tap(w/2,layout.far.y);
  const aim=await shot('target');
  const life=image=>part(image,w-145,40,104,40);
  const full=await rivalGauge(active);
  assert.ok(full>110*u && Math.abs(await rivalGauge(aim)-full)<=2 &&
    await distance(await life(aim),await life(active))<4,'First tap spent the attack');
  await tap(w/2,layout.far.y,3950);
  const battle=await shot('battle');
  // Clubossus deals 1,600 to an opponent at 8,000. Measure the remaining bar
  // as well as the digits, since two digits occupy very little of the panel.
  report.lifeFraction=await rivalGauge(battle)/full;
  assert.ok(Math.abs(report.lifeFraction-.8)<.04 &&
    await distance(await life(aim),await life(battle))>7,'Second tap did not deal 1,600');
  await tap(...layout.rear);
  const opened=await shot('spell-action');
  assert.ok(await distance(battle,opened)>6,'No split option on the active spell');
  const startSplit=Date.now();
  await tap(...layout.primary,1980);
  await shot('separating');
  await wait(720);
  await shot('returning');
  await wait(1540);
  const waiting=await shot(covered?'waiting-for-cheddar':'split');
  report.splitMs=Date.now()-startSplit;
  const slot=(image,i)=>part(image,w/2+step*(i-.38),y-.26*step,step*.76,h*.15);
  let split=waiting;
  if(covered){
    assert.ok(report.delayed&&!models.includes('cheddar.bytes'),'Missed delayed returns');
    release.resolve();
    await wait(1760);
    split=await shot('split');
    assert.ok(models.includes('cheddar.bytes'),'Missing Cheddar');
    report.transfers=[];
    for(let i=-2;i<=2;i++)
      report.transfers.push(await distance(await slot(waiting,i),await slot(split,i)));
    assert.equal(report.transfers.filter(n=>n>9).length,2,'Expected two prints to become models');
  }
  report.lanes=[];
  for(let i=-2;i<=2;i++){
    const before=await slot(battle,i);
    assert.ok(await distance(before,await slot(waiting,i))>6,'Missing an ingredient during transfer');
    report.lanes.push(await distance(before,await slot(split,i)));
  }
  assert.ok(report.lanes.every(n=>n>6),'Missing one or more ingredients on the field');
  await tap(189,42);
  const recent=await shot('recent');
  const edge=Math.min(996,Math.max(848,w*.71))/2-107;
  await tap(w/2+edge,h-55);
  const older=await shot('older');
  assert.ok(await distance(recent,older)>1,'Missing previous page of history');
  await tap(w/2-edge,h-55);
  assert.ok(await distance(recent,await shot('newer'))<4,'Pager lost its place');
  assert.deepEqual(errors,[]);
  report.pass=true;
  console.log('ok',mode,'Kitchen paid five, reviewed the log, attacked and split from the spell',report.lanes.map(Math.round));
} finally {
  release.resolve();
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2));
  await close();
}

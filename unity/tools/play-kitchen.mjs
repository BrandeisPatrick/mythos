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
const release=Promise.withResolvers(),relic=Promise.withResolvers();
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    errors.push(m.text().slice(0,220));
});
p.on('response',r=>{
  if(r.status()>=400)errors.push(r.status()+' '+r.url());
  const path=new URL(r.url()).pathname;
  if(path.endsWith('/props/relic_kitchen.bytes'))report.relicLoads=(report.relicLoads||0)+1;
  const part=path.split('/monsters/')[1];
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
// Check the occupied slot, the exposed tail of a printed spell and the
// former off-board relic position separately. Both players use rear slot 1.
async function spellAt(a,b,seat){
  const sign=seat===0?-1:1;
  async function change(x,z,dx,dy,sx,sy){
    const [cx,cy]=layout.project(sign*x,.08,sign*z);
    const scale=layout.project(1,.08,sign*z)[0]-w/2;
    const crop=image=>part(image,cx+dx*scale,cy+dy*scale,sx*scale,sy*scale);
    return +(await distance(await crop(a),await crop(b))).toFixed(2);
  }
  return {
    body:await change(6,6.7,-1,-1.26,2,1.6),
    tail:await change(6,6.7,-.46,.64,.92,.22),
    side:await change(9,2.25,-.79,-1.15,1.58,1.43)
  };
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
  // Let Clubossus clear the rival spell before its model arrives. The
  // player's later cast uses that same download in a different slot.
  if(covered)await p.route(url=>url.pathname.endsWith('/props/relic_kitchen.bytes'),async route=>{
    report.relicHeld=true;
    await relic.promise;
    await route.continue().catch(e=>errors.push(e.message));
  });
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
  const opening=await shot('cook');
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
  if(!covered){
    // The raised Cheddar label used to share its upper edge with the Flame Patty hit area.
    const [mid]=layout.ingredient(3,6);
    const {size}=layout.slot(3,6);
    const top=h-size*1.458-8-33;
    const corner=im=>part(im,mid-size*.50,top,size*.75,84);
    const zone=im=>part(im,w/2+layout.near.step*.30-17,layout.near.y-layout.near.step*.423-17,34,34);
    const prompt=im=>part(im,Math.min(w*.302,426)+32,20,w-Math.min(w*.302,426)-338,96);
    await tap(mid+size*.20,top+5);
    const partial=await shot('third-card-removed');
    const change=async(crop,a,b)=>distance(await crop(a),await crop(b));
    report.handLabel={hand:await change(corner,ready,partial),field:await change(zone,ready,partial),
      prompt:await change(prompt,ready,partial)};
    assert.ok(report.handLabel.hand>8 && report.handLabel.field<3 && report.handLabel.prompt>3,
      'Pressing hand label 3 must deselect only the third hand card '+JSON.stringify(report.handLabel));
    await tap(...layout.ingredient(3,6));
    const restored=await shot('third-card-restored');
    assert.ok(await change(corner,ready,restored)<1 && await change(prompt,ready,restored)<1,
      'Replacing the same material should restore the exact cost');
  }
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
  if(covered){
    assert.ok(report.relicHeld && !report.relicLoads,'Expected the Kitchen prop request to be pending');
    const waiting=await shot('waiting-for-relic');
    report.prints=[await spellAt(dish,opening,1),await spellAt(dish,waiting,0)];
    assert.ok(report.prints.every(x=>x.body>7 && x.tail>10 && x.side<5),
      'Missing or displaced spell print during download '+JSON.stringify(report.prints));
    const delivered=p.waitForResponse(r=>new URL(r.url()).pathname.endsWith('/props/relic_kitchen.bytes'));
    relic.resolve();
    await delivered;
    await wait(1550);
  }
  const active=await shot('active');
  report.relics={own:await spellAt(dish,active,0),cleared:await spellAt(dish,active,1)};
  if(!covered)report.relics.rival=await spellAt(dish,opening,1);
  assert.equal(report.relicLoads,1,'Both players should share the same Kitchen model');
  for(const spot of [report.relics.own,report.relics.rival].filter(Boolean))
    assert.ok(spot.body>7 && spot.tail<8 && spot.side<5,'Spell must replace its print in place '+JSON.stringify(spot));
  assert.ok(report.relics.cleared.body<5,'A late model restored the destroyed rival spell');
  // A field ingredient in Zone 2 makes the dish appear one lane left.
  const {step,y}=layout.near;
  await tap(w/2-(covered?step:0),y-.12*step);
  await tap(w/2,layout.far.y);
  const aim=await shot('target');
  const life=image=>part(image,w-145,40,104,40);
  const full=await rivalGauge(active);
  assert.ok(full>110*u && Math.abs(await rivalGauge(aim)-full)<=2 &&
    await distance(await life(aim),await life(active))<4,'First tap spent the attack');
  const strike=Date.now();
  await tap(w/2,layout.far.y,440);
  const windup=await shot('windup');
  const caption=image=>part(image,w/2-180,54,360,40);
  report.comparison=await distance(await caption(active),await caption(windup));
  assert.ok(report.comparison>15 && await distance(await life(windup),await life(active))<5,
    'Compare attack values before damage lands');
  await wait(Math.max(0,strike+3950-Date.now()));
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
  await tap(...layout.primary,0);
  const sinceSplit=async ms=>wait(Math.max(0,startSplit+ms-Date.now()));
  report.transfer=[];
  // Clubossus opens over the first ingredient. A bare wooden zone has a
  // luminance spread of 6–8 here, a visible print or figure exceeds 20.
  for(const ms of [1680,1830,1980,2130,2280,2430,2580,2700]){
    await sinceSplit(ms);
    const frame=await shot(ms===1980?'separating':ms===2700?'returning':'split-'+ms);
    const lead=w/2-(covered?step:0);
    const region=await part(frame,lead-.31*step,y-.43*step,.62*step,.53*step);
    const px=await sharp(region).greyscale().raw().toBuffer();
    const mean=px.reduce((a,b)=>a+b,0)/px.length;
    const spread=Math.sqrt(px.reduce((s,n)=>s+(n-mean)**2,0)/px.length);
    report.transfer.push({ms:Date.now()-startSplit,spread:+spread.toFixed(2)});
    if(ms===1980)report.splitTitle=await distance(await caption(frame),await caption(battle));
  }
  assert.ok(report.splitTitle>14,'No live split caption');
  assert.ok(report.transfer.every(x=>x.spread>12),'The dish vanished before the ingredients emerged');
  await sinceSplit(4290);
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
  relic.resolve();
  release.resolve();
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2));
  await close();
}

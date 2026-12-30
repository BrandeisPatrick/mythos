// Check the opening surface, a hidden set, a deliberately slow model request and a tap during recovery.
// Runs against the actual Web player in a disposable browser profile. No gameplay state is injected.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls} from './duel-controls.mjs';
const [mode='phone',dir='build/continuity',address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,close,width,height,touch}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const controls=duelControls(width,height);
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
const zone=img=>sample(img,...controls.figure('F'),112,85);
const menu=img=>sample(img,72,41,98,46);
const inspector=img=>sample(img,172,182,286,192);
const portrait=img=>sample(img,80,104,68,90);
const fan=img=>sample(img,w*.5,h-43,411,78);
const pile=img=>sample(img,...controls.deck,66,90);
const diff=(a,b)=>Math.round(100*a.reduce((sum,n,i)=>sum+Math.abs(n-b[i]),0)/a.length)/100;
function navy(pixels){
  let count=0;
  for(let i=0;i<pixels.length;i+=3)
    if(pixels[i+2]>pixels[i]+23&&pixels[i+2]>pixels[i+1]+18&&pixels[i+2]>54)count++;
  return 3*count/pixels.length;
}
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
  await tap(...controls.fusion().cancel);
  const start=await shot('opening-'+delay);
  if(cover){
    results.dealDelta=diff(await fan(cover),await fan(start));
    assert.ok(results.dealDelta>20,'Hand dealt before the arena arrived');
  }
  await tap(...controls.rimelda);
  return start;
}
async function checkRearRow(before,details){
  await tap(71,41);
  await tap(w/2,h/2+134,2370); // Restart practice with its original eight cards.
  await tap(...controls.fusion().cancel);
  await tap(...controls.cindermaw);
  const monster=await portrait(await shot('blocked-monster'));
  // The first card is visible below the open drawer, even inside its horizontal span.
  // Changing the selection must take just one tap, in both directions.
  await tap(...controls.wyrmblood);
  // A playable spell, like a monster, first offers its local actions.
  await tap(...controls.details);
  const spell=await portrait(await shot('spell-details'));
  assert.ok(diff(monster,spell)>14,'Expected distinct spell and monster portraits');
  await tap(...controls.cindermaw);
  assert.ok(diff(monster,await portrait(await shot('read-next')))<7,'Open details blocked the next card');
  await tap(...controls.wyrmblood);
  await tap(...controls.details);
  assert.ok(diff(spell,await portrait(await shot('read-first')))<7,'Open details blocked the leftmost card');
  await tap(...controls.primary,1500);
  const idle=await menu(before);
  let ready=false;
  for(let i=0;i<40;i++){
    if(diff(idle,await menu(await p.screenshot({scale:'css'})))<8){ready=true;break}
    await wait(180);
  }
  assert.ok(ready,'Playing Wyrmblood did not return control');
  const inPlay=await shot('back-row');
  const toggle=img=>sample(img,...controls.field,117,47);
  assert.ok(diff(await toggle(inPlay),await toggle(before))>12,'No Field control over an occupied back row');
  // The hand has closed to seven. The middle card is the second Rimelda.
  await tap(...controls.slot(4,7).point);
  await tap(...controls.details);
  const middle=await shot('middle-card');
  assert.ok(diff(await portrait(middle),await portrait(details))<7,'Middle tap missed the visible hand card');
  await tap(...controls.close);

  // The lowered fan exposes the rear row. Try the edge of the closest
  // hand card and then the board itself without hiding the fan.
  const leftmost=controls.slot(1,7);
  const x=leftmost.point[0],inset=leftmost.size*.22;
  await tap(Math.max(x-inset,Math.min(x+inset,controls.rear[0])),leftmost.top+18);
  const front=await shot('in-front-of-spell');
  assert.ok(diff(await portrait(front),monster)<7,'Back-row spell intercepted the hand tap');
  await tap(...controls.close);
  await tap(...controls.rear);
  assert.ok(diff(await portrait(await shot('above-hand')),spell)<7,'Visible Wyrmblood ignored a tap above the hand');
  await tap(...controls.close);
  await tap(...controls.field);
  const exposed=await shot('exposed');
  assert.ok(diff(await fan(inPlay),await fan(exposed))>16,'Field did not lower the hand');
  await tap(...controls.rear);
  const selected=await shot('rear-details');
  assert.ok(diff(await portrait(selected),spell)<7,'Exposed back-row spell could not be inspected');
  await tap(...controls.close);
  const restored=await shot('restored-hand');
  assert.ok(diff(await fan(inPlay),await fan(restored))<7,'Hand did not return after inspecting the rear slot');
  assert.ok(diff(await menu(restored),idle)<8,'Control did not return after inspecting the rear slot');
}
try{
  await p.route(url=>url.pathname.endsWith('/grounds/dragon.bytes'),async r=>{
    if(!delay){
      arenaPending=true;
      await wait(950);
      arenaPending=false;
    }
    await r.continue().catch(e=>issues.push(e.message));
  });
  await p.route(url=>url.pathname.endsWith('/monsters/rimelda.bytes'),async r=>{
    requests.push({delay});
    await wait(delay);
    await r.continue().catch(e=>issues.push(e.message));
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2700);
  const home=await shot('home');
  const before=await open();
  const hand=await shot('actions');
  for(const key of ['summon','set']){
    const point=controls[key];
    const patch=img=>sample(img,...point,64,36);
    assert.ok(diff(await patch(hand),await patch(before))>10,key+' control was absent');
  }
  await tap(...controls.details);
  const details=await shot('hand-details');
  assert.ok(diff(await inspector(hand),await inspector(details))>14,'Cannot inspect the selected card');
  await tap(...controls.close);
  assert.ok(diff(await menu(before),await menu(await shot('dismissed')))<8,'Details did not close');
  await tap(...controls.rimelda);
  await tap(...controls.set,355);
  await shot('turning-down');
  await wait(1560);
  const set=await shot('set');
  assert.equal(requests.length,0,'Loading the set defender exposed the hidden creature');
  results.hiddenDelta=diff(await zone(set),await zone(before));
  assert.ok(results.hiddenDelta>14,'Card back absent in the chosen zone');
  results.navyBack=navy(await sample(set,w/2,controls.near.y,112,42));
  results.deckDelta=diff(await pile(before),await pile(set));
  assert.ok(results.navyBack>.35,'A face replaced the navy back of the set monster');
  assert.ok(navy(await pile(set))>.25 && results.deckDelta<8,'Setting a card exposed or changed the draw pile');
  assert.ok(diff(await menu(set),await menu(before))<8,'Set did not restore controls');
  await tap(71,41);
  await tap(w/2,h/2+42,1260);
  assert.ok(diff(await inspector(home),await inspector(await shot('returned')))<6,'Could not leave the set lesson');

  delay=2050;
  const second=await open();
  await tap(...controls.summon,1490);
  const waiting=await shot('loading');
  assert.equal(requests.length,1,'A confirmed public play should warm one model');
  results.printDelta=diff(await zone(waiting),await zone(second));
  assert.ok(results.printDelta>12,'A blank zone was left while the rig loaded');
  await wait(1110);
  const emerging=await shot('emerging');
  // Ask for an inspection during the entrance. A second tap must not automatically play a card.
  await tap(...controls.slot(4,7).point,100);
  const pending=await shot('reading-while-resolving');
  const read=img=>sample(img,w-195,h-238,307,205);
  const label=img=>sample(img,w-212,h-119,264,34);
  results.reviewDelta=diff(await read(pending),await read(emerging));
  results.promiseDelta=diff(await label(pending),await label(emerging));
  assert.ok(results.reviewDelta>13 && results.promiseDelta>14,
    'The queued choice needs its printed effect and a clear indication of when actions will appear');
  await tap(...controls.slot(4,7).point,3020);
  const held=await shot('queued');
  results.inspectorDelta=diff(await inspector(held),await inspector(second));
  assert.ok(results.inspectorDelta>14,'The tap during recovery was discarded');
  assert.ok(diff(await read(held),await read(pending))>13,'The preview hid the live selection');
  await tap(...controls.close,420);
  const final=await shot('settled');
  results.printRemoved=diff(await zone(waiting),await zone(final));
  assert.ok(results.printRemoved>12,'Landing print still visible on a loaded rig');
  assert.ok(diff(await menu(final),await menu(before))<8,'Controls did not resume once the model arrived');
  assert.equal(requests.length,1,'Duplicate monster request');
  await checkRearRow(before,details);
  assert.equal(requests.length,1,'Inspecting a hand or a spell requested a monster');
  assert.deepEqual(issues,[]);
  console.log(mode,'set, delayed load, handoff, repeat inspection and rear slots verified',results);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(results,null,2)+'\n');
  await close();
}

// node unity/tools/play-swipe.mjs [phone|tablet|wide|desktop] [directory] [URL]
// Hold both Dragon downloads. A single swipe must still load Kitchen's
// stage and ace, and a late Dragon response must never take their place.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';

const [mode='phone',dir='build/swipe-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','tablet','wide','desktop'].includes(mode));
const {walk,decks}=JSON.parse(fs.readFileSync(new URL('../Mythos/Assets/Mythos/Resources/mythos-data.json',import.meta.url)));
assert.deepEqual(walk.slice(0,2),['Dragon','Kitchen']);
const files=deck=>['grounds/'+decks[deck].ground+'.bytes','monsters/'+decks[deck].ace+'.bytes'];
const first=files('Dragon'),next=files('Kitchen');
const key=r=>new URL(r.url()).pathname.split('/StreamingAssets/Mythos/')[1];
if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
sharp.cache(false);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const count=w>=1340?3:4,step=Math.min((w-216)/(2*count+1),count===3?166:137);
const start=Date.now(),time=()=>Date.now()-start,wait=ms=>p.waitForTimeout(ms);
const events=[],issues=[],pending=new Set(),complete=new Set();
const report={mode,width,height,touch,events,issues};
const log=(action,file)=>events.push({ms:time(),action,file});
let switching=false,closed=false;
const oldGate=Promise.withResolvers(),newGate=Promise.withResolvers();

p.on('pageerror',e=>issues.push(e.message));
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,180));
});
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('requestfailed',r=>{
  if(closed)return;
  const file=key(r),reason=r.failure()?.errorText??'';
  if(switching && first.includes(file) && /abort|cancel/i.test(reason))log('cancelled',file);
  else issues.push(reason+' '+r.url());
});
p.on('requestfinished',r=>{
  const file=key(r);
  if(next.includes(file)||first.includes(file)){
    log('received',file);
    complete.add(file);
  }
});
async function until(ok,why,ms=4000){
  const deadline=time()+ms;
  while(!ok()){
    assert.deepEqual(issues,[]);
    if(time()>deadline)assert.fail(why+' '+JSON.stringify(events));
    await wait(50);
  }
}
async function swipe(){
  const y=(h-145)*u;
  const x=i=>(w*.5-step*i/8)*u;
  const cdp=touch && await p.context().newCDPSession(p);
  const finger=(type,i)=>cdp.send('Input.dispatchTouchEvent',{
    type,touchPoints:type==='touchEnd'?[]:[{x:x(i),y,id:1}]
  });
  if(touch)await finger('touchStart',0);
  else {await p.mouse.move(x(0),y);await p.mouse.down()}
  await wait(90);
  for(let i=1;i<=8;i++){
    if(touch)await finger('touchMove',i);
    else await p.mouse.move(x(i),y);
    await wait(25);
  }
  report.releaseMs=time();
  if(touch){await finger('touchEnd');await cdp.detach()}
  else {await p.mouse.up();await p.mouse.move(width/2,4)}
}
async function shot(name){
  const png=await p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
  return sharp(png).removeAlpha().raw().toBuffer();
}
function fraction(image,x,y,dx,dy,match){
  const a=Math.round(x*u),b=Math.round((x+dx)*u),c=Math.round(y*u),d=Math.round((y+dy)*u);
  let n=0;
  for(let j=c;j<d;j++)for(let i=a;i<b;i++){
    const k=3*(j*width+i);
    if(match(image[k],image[k+1],image[k+2],k))n++;
  }
  return n/((b-a)*(d-c));
}
function checkDeck(image,deck){
  function crest(name,x,y,size){
    const [r,g,b]=Buffer.from(decks[name].color.slice(1),'hex');
    const share=fraction(image,x-size/2,y-size/2,size,size,
      (a,c,d)=>Math.abs(a-r)+Math.abs(c-g)+Math.abs(d-b)<39);
    assert.ok(share>.08,'Missing '+name+' crest at '+[x,y]);
  }
  crest(deck,w*.04+38,h*.32-16,75);
  crest('Dragon',w-265,44,53);
}
function stage(image,waiting){
  // The arena has a wood worktop on either side of the ace. The two
  // green lettuce layers distinguish the assembled burger from the sky.
  const floor=fraction(image,w*.323,h*.415,w*.081,h*.126,
    (r,g,b,k)=>Math.abs(r-waiting[k])+Math.abs(g-waiting[k+1])+Math.abs(b-waiting[k+2])>36);
  const lettuce=fraction(image,w*.5-h*.19,h*.19,h*.38,h*.39,
    (r,g,b)=>g>86 && g>r+9 && g>b+32);
  return {floor,lettuce};
}
const assembled=({floor,lettuce})=>floor>.35 && lettuce>.05;
try{
  await p.route('**/StreamingAssets/Mythos/**',async route=>{
    const file=key(route.request());
    if(first.includes(file)||next.includes(file)){
      pending.add(file);
      log('held',file);
      await (first.includes(file)?oldGate:newGate).promise;
    }
    await route.continue();
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  await wait(700);
  if(touch)await p.touchscreen.tap(177*u,(h*.5-37)*u);
  else await p.mouse.click(177*u,(h*.5-37)*u,{delay:90});
  await until(()=>first.every(f=>pending.has(f)),'Missing initial Dragon requests');
  await wait(350);
  checkDeck(await shot('dragon-held'),'Dragon');
  assert.ok(!next.some(f=>pending.has(f)),'Kitchen was already requested before the swipe');
  switching=true;
  await swipe();
  await until(()=>next.every(f=>pending.has(f)),'Kitchen blocked behind stale Dragon downloads');
  report.bothRequestedMs=time()-report.releaseMs;
  await wait(380);
  const waiting=await shot('kitchen-held');
  checkDeck(waiting,'Kitchen');
  log('release Kitchen');
  newGate.resolve();
  await until(()=>next.every(f=>complete.has(f)),'Kitchen downloads did not complete',address?16000:6500);
  // A successful response does not guarantee the imported scene was displayed.
  const end=time()+5500;
  do{
    await wait(295);
    const frame=await shot('kitchen-ready');
    checkDeck(frame,'Kitchen');
    report.ready=stage(frame,waiting);
    if(assembled(report.ready))break;
  }while(time()<end);
  assert.ok(assembled(report.ready),'Kitchen scenery or ace missing');
  assert.ok(!first.some(f=>complete.has(f)),'Dragon was released before Kitchen appeared');
  report.visibleByMs=time()-report.releaseMs;
  log('release Dragon');
  oldGate.resolve();
  await wait(1250);
  const settled=await shot('kitchen-after-dragon');
  checkDeck(settled,'Kitchen');
  report.settled=stage(settled,waiting);
  assert.ok(assembled(report.settled),'Late assets replaced Kitchen');
  assert.deepEqual(issues,[]);
  report.pass=true;
  console.log('ok',mode,'swipe started both Kitchen requests within',report.bothRequestedMs,'ms and retained Kitchen');
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  closed=true;
  oldGate.resolve();
  newGate.resolve();
  await close();
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
}

// Bird practice keeps Star of Ruin from a single hidden target to a choice of two.
// node unity/tools/play-aim.mjs [phone|wide|tablet|desktop] [directory] [URL]
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {WALK} from '../../game/decks.js';
import {player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/aim-'+mode,address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const c=duelControls(width,height),{far,near}=c;
const issues=[],results={},models=[];
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('request',r=>{
  const file=new URL(r.url()).pathname.split('/monsters/')[1];
  if(file)models.push(file);
});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))issues.push(m.text().slice(0,206));
});
const wait=ms=>p.waitForTimeout(ms);
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
async function tap(x,y,delay=430){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else{await p.mouse.click(x*u,y*u,{delay:85});await p.mouse.move(width-3,3)}
  await wait(delay);
}
async function drag(count,x,y){
  const [a,b]=c.slot(3,count).point;
  if(touch){
    const session=await p.context().newCDPSession(p);
    const send=(type,t)=>session.send('Input.dispatchTouchEvent',{type,
      touchPoints:type==='touchEnd'?[]:[{id:1,x:(a+(x-a)*t)*u,y:(b+(y-b)*t)*u}]});
    try{
      await send('touchStart',0);
      await wait(110);
      for(let i=1;i<=9;i++){await send('touchMove',i/9);await wait(34)}
      await send('touchEnd');
    }finally{await session.detach()}
  }else{
    await p.mouse.move(a*u,b*u);
    await p.mouse.down();
    await wait(115);
    await p.mouse.move(x*u,y*u,{steps:15});
    await wait(140);
    await p.mouse.up();
    await p.mouse.move(width-2,3);
  }
  await wait(440);
}
const crop=(img,x,y,width,height)=>sharp(img).extract({
  left:Math.round(x*u),top:Math.round(y*u),width:Math.round(width*u),height:Math.round(height*u)
}).removeAlpha();
const region=(...args)=>crop(...args).raw().toBuffer();
const menu=img=>region(img,18,21,101,43);
const log=img=>region(img,151,20,85,45);
const turn=img=>region(img,w-156,h*.34+18,144,39);
const hand=img=>region(img,w/2-259,h-60,518,58);
const score=img=>region(img,145,h-80,100,42);
const hint=img=>region(img,15,11,345,d-4);
const ring=(img,n)=>region(img,w/2+(n-.48)*far.step,far.y-.54*far.step,.96*far.step,.80*far.step);
const change=(a,b)=>+(a.reduce((sum,v,i)=>sum+Math.abs(v-b[i]),0)/a.length).toFixed(2);
async function gauge(img){
  const {data,info}=await crop(img,104,h-39,143,13).raw().toBuffer({resolveWithObject:true});
  let longest=0;
  for(let y=0;y<info.height;y++){
    let lit=0;
    for(let x=0;x<info.width;x++){
      const i=3*(x+y*info.width);
      if(data[i+1]>175 && data[i+2]>200 && data[i+2]-data[i]>35)lit++;
    }
    longest=Math.max(longest,lit);
  }
  return longest;
}
async function ready(start,label){
  // Menu and Log are available during rival moves, too. Wait for End turn
  // and its chevron, then check the new hand has settled on the next paint.
  const reference=await menu(start),logButton=await log(start),end=await turn(start),before=await hand(start);
  const since=Date.now();
  let previous,frame;
  while(Date.now()-since<46000){
    frame=await p.screenshot({scale:'css'});
    if(menuVisible(end,await turn(frame)) && menuVisible(reference,await menu(frame)) && change(logButton,await log(frame))<6){
      const current=await hand(frame);
      if(previous && change(previous,current)<2 && change(before,current)>10){
        fs.writeFileSync(dir+'/'+label+'.png',frame);
        return frame;
      }
      previous=current;
    }else{
      previous=null;
    }
    await wait(460);
  }
  fs.writeFileSync(dir+'/'+label+'.png',frame);
  assert.fail(label+' did not return control');
}
async function unchanged(start,label){
  const frame=await shot(label);
  const delta=change(await hand(start),await hand(frame));
  results[label]=delta;
  assert.ok(menuVisible(await menu(start),await menu(frame)) && menuVisible(await turn(start),await turn(frame)) && delta<5,
    label+' left a choice or spent the card');
  assert.ok(change(await score(start),await score(frame))<4,label+' spent LP');
}
try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2500);
  await tap(177,h/2+120);
  await tap(w-140,44,950);
  const count=w>=1340?3:4,pitch=Math.min((w-216)/(count*2+1),count===3?166:137);
  for(let left=WALK.length-WALK.indexOf('Bird');left>0;left-=count)
    await tap(w/2-Math.min(count,left)*pitch,h-137,510);
  await wait(640);
  await tap(w-181,h*.46-19,2730);
  await tap(...c.empty);
  const start=await shot('opening'),loaded=models.length;
  await drag(5,w/2,near.y);
  await unchanged(start,'wrong-side');
  await drag(5,w/2-far.step,far.y);
  await unchanged(start,'empty-lane');
  await drag(5,w/2,far.y);
  const secret=await shot('hidden');
  results.hidden=change(await ring(start,0),await ring(secret,0));
  assert.ok(results.hidden>3 && change(await score(start),await score(secret))<4,'Missing hidden target or early payment');
  assert.equal(models.length,loaded,'Preview requested a concealed model');
  await tap(...c.empty);
  await unchanged(start,'cancel');

  // Turn 5 has Aged Cheddar in the centre and a face-down monster on its right.
  await tap(w-87,h*.34+37,2400);
  const choice=await ready(start,'two-targets'),spell=c.slot(3,6);
  const life=await score(choice),before=await gauge(choice);
  await tap(...spell.point);
  await tap(w/2,far.y);
  const center=await shot('tap-center');
  await tap(w/2+far.step,far.y);
  const right=await shot('tap-right');
  results.retarget=change(await hint(center),await hint(right));
  assert.ok(results.retarget>3,'The two targets have the same review');
  for(const review of [center,right]){
    assert.ok(!menuVisible(await menu(choice),await menu(review)),'The spell did not open');
    assert.ok(change(life,await score(review))<4,'Selecting a target spent LP before Activate');
  }
  await tap(...c.empty);
  await unchanged(choice,'retarget-cancel');
  const check=async(label,reference,n)=>{
    const image=await shot(label);
    const review=change(await hint(reference),await hint(image));
    const marked=change(await ring(reference,n),await ring(image,n));
    results[label]={review,marked};
    assert.ok(review<4 && marked<6,label+' lost the dropped target');
    assert.ok(change(life,await score(image))<4,label+' spent LP before Activate');
  };
  await drag(6,w/2+far.step,far.y);
  await check('drop-right',right,1);
  await tap(w/2,far.plate);
  await check('switch-center',center,0);
  await tap(...c.empty);
  await unchanged(choice,'drop-cancel');
  // Begin with the neighbouring card selected, as in the observed duel.
  await tap(...c.slot(2,6).point);
  await drag(6,w/2,far.y-.24*far.step);
  await check('drop-center',center,0);
  await tap(spell.raisedX-.62*d,spell.row,2450);
  const resolved=await ready(choice,'resolved');
  const after=await gauge(resolved);
  const plate=img=>region(img,w/2-.43*far.step,far.plate-16,far.step*.86,32);
  results.payment={before,after,full:await gauge(start)};
  assert.ok(before>110*u && Math.abs((before-after)/results.payment.full-.125)<.035,'Expected one 1000 LP cost');
  assert.ok(change(await plate(choice),await plate(resolved))>12,'Cheddar survived the confirmed play');
  assert.ok(change(await ring(choice,1),await ring(resolved,1))<6,'The hidden neighbour changed');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'Star of Ruin preview, cancellation, retargeting and one confirmed 1000 LP payment');
}catch(error){
  issues.push(error.message);
  await shot('failure').catch(()=>{});
  throw error;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify({mode,results,models,issues},null,2)+'\n');
  await close();
}

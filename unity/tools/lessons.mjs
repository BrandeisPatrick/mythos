// Drive the public deck picker and each summon lesson on the rendered Unity canvas.
// The browser receives ordinary taps/clicks. No duel state, hidden card or seed is read.
import fs from 'node:fs';
import sharp from 'sharp';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {distance,player} from './web-player.mjs';
import {WALK} from '../../game/decks.js';
import {identity} from '../../game/identity.js';

const [mode='phone',dir='build/lessons',only='']=process.argv.slice(2);
const list=only?only.split(','):WALK;
const {p,url,width,height,touch,close}=await player(mode);
const unit=Math.min(width/1170,height/680);
const w=width/unit,h=height/unit;
const pause=n=>p.waitForTimeout(n);
const click=async(x,y,ms=505)=>{
  if(touch)await p.touchscreen.tap(x*unit,y*unit);
  else {await p.mouse.click(x*unit,y*unit,{delay:110});await p.mouse.move(w*.5*unit,h*.09*unit);}
  await pause(ms);
};
const errors=[];
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(/Exception|InvalidOperation|abort\(|Shader error|Missing art/i.test(m.text()))errors.push(m.text().slice(0,180));});
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const shot=async name=>p.screenshot({path:dir+'/'+name+'.png'});
const menuImage=()=>p.screenshot({scale:'css',clip:{x:24*unit,y:22*unit,width:96*unit,height:42*unit}});
async function waitForMenu(reference,deck){
  // A second fall or a triggered skill can keep the board busy after the figure lands.
  const start=Date.now();
  while(Date.now()-start<16000){
    if(await distance(reference,await menuImage())<7)return;
    await pause(200);
  }
  await shot(deck+'-unresolved');
  assert.fail(deck+' did not return control after resolving the play');
}
try{
  await p.goto(url,{timeout:120000});
  await p.locator('#splash').waitFor({state:'hidden',timeout:150000});
  await pause(4000);
  const home=await shot('home');
  // Use the menu as actually rendered at this viewport. Leave the example without playing a card.
  await click(177,h*.5+120);
  await click(w/2-1.5*Math.min(372,(w-48)/4),300,2300);
  await click(Math.min(468,Math.max(396,w*.328))-17,43);
  const menu=await menuImage();
  await click(67,42);
  await click(w/2,h/2+45,1460);
  assert.ok(await distance(home,await p.screenshot())<12,'Could not open the practice menu');
  for(const deck of list){
    if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
    const index=WALK.indexOf(deck);
    assert.ok(index>=0,deck);
    await click(177,h*.5+120,440);
    if(deck==='Dragon')await shot('practice');
    await click(w-140,44,658);
    const count=w>=1340?3:4,step=Math.min((w-216)/(count*2+1),count===3?166:137);
    let delta=index>11?index-WALK.length:index;
    while(delta!==0){
      const by=Math.sign(delta)*Math.min(Math.abs(delta),count);
      await click(w/2+by*step,h-137,421);
      delta-=by;
    }
    await pause(688);
    await shot(deck+'-picker');
    await click(w-181,h*.46-19,1600);
    const hand=await shot(deck+'-hand');
    assert.ok(await distance(home,hand)>20,deck+' never opened');
    const fusion=identity(deck).method==='fusion';
    await click(185,310,fusion?640:deck==='Sports'?7850:4400);
    if(fusion){
      const extra=await shot(deck+'-extra');
      await click(w*.265,h-222,431);
      const materials=await shot(deck+'-materials');
      assert.ok(await distance(extra,materials)>3,deck+' did not choose a result');
      const left=(w-Math.min(w,1470))/2;
      await click(w-left-223,h-372);
      assert.ok(await distance(extra,await shot(deck+'-back'))<7,deck+' did not go back');
      await click(w*.265,h-222);
      const mid=w/2+174;
      const first=async()=>click(mid-(deck==='Hero'?0:164),h-233,362);
      await first();
      const one=await shot(deck+'-first');
      await first();
      assert.ok(await distance(materials,await shot(deck+'-undo'))<6,deck+' could not unselect');
      await first();
      if(deck!=='Hero')await click(mid,h-238,422);
      const ready=await shot(deck+'-ready');
      assert.ok(await distance(ready,materials)>1,deck+' no material feedback');
      assert.ok(await distance(one,materials)>.3,deck+' no selection feedback');
      await click(w-left-173,h-56,4800);
    }
    if(deck==='Sports'){
      await shot(deck+'-draft');
      await click(w/2+Math.min(1480,w)*.5-201,h-55,1500);
    }

    if(deck==='Bird'){
      await waitForMenu(menu,deck);
      await shot(deck+'-flight');
      const landed=p.waitForResponse(r=>r.url().endsWith('/monsters/kondorath.bytes')&&r.ok(),{timeout:50000});
      await click(w-100,h*.33+36);
      await landed;
      await pause(3000);
    }
    await waitForMenu(menu,deck);
    const board=await shot(deck+'-board');
    assert.ok(await distance(board,hand)>8,deck+' did not leave the inspector');
    if(deck==='Dino'){
      // The raised head lies beyond the rectangle of the card on the ground.
      await click(w/2+h*.177,h*.38);
      const head=await shot('Dino-head');
      assert.ok(await distance(board,head)>9,'Tap on the head did not select Regnath');
      await click(Math.min(510,w*.426)-60,50);
    }
    await click(67,42);
    await click(w/2,h/2+45,1460);
    const gap=await distance(home,await p.screenshot());
    if(gap>12)await shot(deck+'-unexpected');
    assert.ok(gap<12,deck+' did not return to the original deck ('+gap.toFixed(2)+')');
    assert.equal(errors.length,0,errors.join(' '));
    console.log(deck,identity(deck).summon,'opened and returned');
  }
}finally{await close();}

// Drive the public deck picker and each summon lesson on the rendered Unity canvas.
// The browser receives ordinary taps/clicks. No duel state, hidden card or seed is read.
import fs from 'node:fs';
import sharp from 'sharp';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {distance,player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';
import {WALK} from '../../game/decks.js';
import {identity} from '../../game/identity.js';

const [mode='phone',dir='build/lessons',only='']=process.argv.slice(2);
const list=only?only.split(','):WALK;
const {p,url,width,height,touch,close}=await player(mode);
const unit=Math.min(width/1170,height/680);
const w=width/unit,h=height/unit;
const controls=duelControls(width,height);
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
const region=(image,x,y,dx,dy)=>sharp(image).resize(width,height,{fit:'fill'}).extract({
  left:Math.round(x*unit),top:Math.round(y*unit),
  width:Math.round(dx*unit),height:Math.round(dy*unit),
}).png().toBuffer();
const inspector=image=>region(image,16,12,356,126);
const field=image=>region(image,w/2-h*.28,h*.36,h*.56,h*.35);
const menuImage=async()=>sharp(await p.screenshot({scale:'css',clip:{x:24*unit,y:22*unit,width:96*unit,height:42*unit}}))
  .removeAlpha().raw().toBuffer();
async function waitForMenu(reference,deck){
  // A second fall or a triggered skill can keep the board busy after the figure lands.
  const start=Date.now();
  while(Date.now()-start<16000){
    if(menuVisible(reference,await menuImage()))return;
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
  await click(...controls.fusion().cancel);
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
    const fusion=identity(deck).method==='fusion'?controls.fusion(deck):null;
    await click(...(fusion?fusion.activate:controls.primary),fusion?640:deck==='Sports'?7850:4400);
    if(fusion){
      const extra=await shot(deck+'-extra');
      if(fusion.more){
        await click(...fusion.more);
        assert.ok(await distance(extra,await shot(deck+'-more'))>3,deck+' did not show the next results');
        await click(...fusion.more);
        assert.ok(await distance(extra,await shot(deck+'-page-one'))<7,deck+' did not return to the first results');
      }
      await click(...fusion.target,431);
      const materials=await shot(deck+'-materials');
      assert.ok(await distance(extra,materials)>3,deck+' did not choose a result');
      await click(...fusion.back);
      assert.ok(await distance(extra,await shot(deck+'-back'))<7,deck+' did not go back');
      await click(...fusion.target);
      const first=()=>click(...fusion.materials[0],362);
      await first();
      const one=await shot(deck+'-first');
      await first();
      assert.ok(await distance(materials,await shot(deck+'-undo'))<6,deck+' could not unselect');
      // Hero's first form has one possible host. It opens preselected.
      if(deck!=='Hero')for(const point of fusion.materials)await click(...point,422);
      const ready=await shot(deck+'-ready');
      if(deck==='Hero')assert.ok(await distance(ready,one)>.3,deck+' host did not return after correction');
      else assert.ok(await distance(ready,materials)>1,deck+' no material feedback');
      assert.ok(await distance(one,materials)>.3,deck+' no selection feedback');
      await click(...fusion.confirm,4800);
    }
    if(deck==='Sports'){
      await shot(deck+'-draft');
      await click(w/2+Math.min(1480,w)*.5-201,h-55,1500);
    }

    if(deck==='Bird'){
      await waitForMenu(menu,deck);
      await shot(deck+'-flight');
      const landed=p.waitForResponse(r=>new URL(r.url()).pathname.endsWith('/monsters/kondorath.bytes')&&r.ok(),{timeout:50000});
      await click(w-100,h*.33+36);
      await landed;
      await pause(3000);
    }
    await waitForMenu(menu,deck);
    const board=await shot(deck+'-board');
    // A small change in a loop count can keep almost the whole table identical.
    // Require the menu to return, the inspector to clear and the field to change.
    assert.ok(await distance(await inspector(board),await inspector(hand))>15,
      deck+' did not leave the inspector');
    assert.ok(await distance(await field(board),await field(hand))>5,
      deck+' did not change the playing field');
    if(deck==='Dino'){
      // The raised head lies beyond the rectangle of the card on the ground.
      // Check the two controls separately. A translucent drawer barely changes
      // a whole-screen average, and a moving tail can also affect that average.
      const [ax,ay]=controls.attack('F');
      const button=image=>region(image,ax-52,ay-28,104,56);
      const drawer=image=>region(image,22,104,331,209);
      const {step,y}=controls.near;
      await click(w/2+.78*step,y-.90*step);
      const actions=await shot('Dino-actions');
      assert.ok(!menuVisible(menu,await menuImage()) &&
        await distance(await button(board),await button(actions))>20,
        'Tap on the head did not open Regnath’s attack');
      await click(...controls.details);
      const head=await shot('Dino-head');
      assert.ok(await distance(await drawer(actions),await drawer(head))>18,
        'Regnath’s details did not open');
      await click(...controls.close);
      const dismissed=await shot('Dino-dismissed');
      assert.ok(menuVisible(menu,await menuImage()) &&
        await distance(await drawer(board),await drawer(dismissed))<7,
        'Could not leave Regnath’s details');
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

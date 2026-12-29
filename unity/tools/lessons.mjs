// Drive the public deck picker and each summon lesson on the rendered Unity canvas.
// The browser receives ordinary taps/clicks. No duel state, hidden card or seed is read.
import fs from 'node:fs';
import sharp from 'sharp';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {player} from './web-player.mjs';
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
  else await p.mouse.click(x*unit,y*unit,{delay:110});
  await pause(ms);
};
const errors=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(/Exception|InvalidOperation|abort\(|Shader error|Missing art/i.test(m.text()))errors.push(m.text().slice(0,180));});
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const shot=async name=>p.screenshot({path:dir+'/'+name+'.png'});
async function distance(a,b){
  const sample=x=>sharp(x).resize(100,48,{fit:'fill'}).removeAlpha().raw().toBuffer();
  const x=await sample(a),y=await sample(b);
  let n=0;
  for(let i=0;i<x.length;i++)n+=Math.abs(x[i]-y[i]);
  return n/x.length;
}
try{
  await p.goto(url,{timeout:120000});
  await p.locator('#splash').waitFor({state:'hidden',timeout:150000});
  await pause(4000);
  const home=await shot('home');
  for(const deck of list){
    if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
    const i=WALK.indexOf(deck),step=i%12,row=Math.floor(step/4);
    assert.ok(i>=0,deck);
    await click(w*.045+565,50);
    await click(w-110,48);
    if(i>=12)await click(w-110,h-46);
    if(i===0||i===12)await shot(i===0?'page1':'page2');
    const cols=i>=20?3:4;
    const dx=Math.min(1436,w-48)/4,dy=Math.min(186,(h-187)/3);
    await click(w/2+(step%4-(cols-1)/2)*dx,h/2+9+(row-1)*dy,1650);
    const hand=await shot(deck+'-hand');
    assert.ok(await distance(home,hand)>20,deck+' never opened');
    await click(197,384,identity(deck).method==='fusion'?550:3790);
    if(identity(deck).method==='fusion'){
      await shot(deck+'-extra');
      await click(w/2+426,h/2-246);
    }
    if(deck==='Sports'){
      await shot(deck+'-draft');
      await click(w/2+114,h-54,1420);
    }
    if(deck==='Bird'){
      await shot(deck+'-flight');
      await click(w-100,h*.33+36,9500);
    }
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

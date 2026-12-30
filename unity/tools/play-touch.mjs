// Tap real canvas locations, including the margins of controls and open space.
// Compare a static part of the menu and the original resting fan after each dismissal.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {distance,player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/touch-review-'+mode,address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const unit=Math.min(width/1170,height/680),w=width/unit,h=height/unit;
const c=duelControls(width,height),f=c.fusion();
const issues=[],requests=[],notes=[],moves=[];
const record={mode,width,height,touch,notes,moves,issues};
p.on('pageerror',e=>issues.push(e.message));
p.on('console',m=>{if(/Exception|Shader error|Missing art|could not load|context lost|abort\(/i.test(m.text()))issues.push(m.text().slice(0,220))});
p.on('response',r=>{
  if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname);
  if(r.url().includes('/monsters/'))requests.push(new URL(r.url()).pathname);
});
const wait=ms=>p.waitForTimeout(ms);
async function tap(x,y,delay=420){
  moves.push([Math.round(x),Math.round(y)]);
  if(touch)await p.touchscreen.tap(x*unit,y*unit);
  else {await p.mouse.click(x*unit,y*unit,{delay:85});await p.mouse.move(width-3,3)}
  if(delay)await wait(delay);
}
const shot=label=>p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
async function sample(image,x,y,width,height){
  return sharp(image).extract({left:Math.round(x*unit),top:Math.round(y*unit),
    width:Math.round(width*unit),height:Math.round(height*unit)}).removeAlpha().grayscale().raw().toBuffer();
}
const menu=image=>sample(image,18,21,101,43);
const cards=image=>sample(image,w/2-259,h-56,519,55);
const delta=(a,b)=>+((a.reduce((n,v,i)=>n+Math.abs(v-b[i]),0))/a.length).toFixed(2);
async function check(name,pass,value){
  notes.push({name,pass,value});
  console.log(name,value);
  assert.ok(pass,name+' ('+value+')');
}
try{
  await p.goto(url,{timeout:90000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:135000});
  await wait(1800);
  const home=await shot('lobby');
  await tap(172,h*.5+38,2400);
  const intro=await shot('intro');
  await check('Opened Story',await distance(home,intro)>14,'intro');
  await tap(.06*w+Math.min(594,.48*w)-32,h*.5-182,1100);
  const again=await shot('back');
  const returned=await distance(home,again);
  await check('Leaving the introduction keeps the same unsaved lobby',returned<5,returned);
  await tap(176,h*.5+120,640);
  await tap(w*.5-1.5*Math.min(372,(w-48)/4),305,2500);
  const active=await shot('active');
  await tap(...c.empty);
  const start=await shot('start');
  const idle=await menu(start),initial=await cards(start);
  await check('Open space closes the card actions',menuVisible(idle,idle)&&!menuVisible(idle,await menu(active)),'menu');
  const requestsBefore=requests.length;
  async function restored(name){
    const out=await shot(name);
    const diff=delta(initial,await cards(out));
    await check(name,menuVisible(idle,await menu(out)) && diff<6,diff);
    return out;
  }
  await tap(w-80,h*.34-35,850);
  await restored('phase-heading-keeps-turn');
  // Open Menu at its bottom edge, and close beside the dialog.
  for(const [key,where] of [['menu',[48,74]],['log',[231,41]],['pile',c.deck],['extra',[51,h*.622+25]]]){
    await tap(...where);
    const opened=await shot(key);
    const change=await distance(start,opened);
    await check(key+' opens',change>2.4,+change.toFixed(1));
    if(key==='log'){
      // Tapping beside the text but inside the dark panel keeps the log open.
      await tap(w*.75,h*.46);
      const diff=await distance(opened,await shot('log-body'));
      await check('Inside log stays open',diff<3,+diff.toFixed(1));
    }
    // The log fills most of the screen. The left margin is clear of every
    // panel, the turn flag and the pile shortcuts in landscape.
    await tap(...(key==='extra'?c.empty:[w*.08,h*.46]));
    await restored('dismiss-'+key);
  }
  // Pile columns are named destinations. Selecting Extra Deck twice must
  // leave the same row open, and Hand must return to the original eight.
  const column=(Math.min(w*.51,657)-22)/4;
  await tap(51,h*.622+25);
  const reserve=await cards(await shot('reserve'));
  await check('Extra Deck differs from hand',delta(initial,reserve)>9,delta(initial,reserve));
  await tap(...c.deck);
  const pile=await shot('pile-from-extra');
  await check('Pile opens above Extra Deck',!menuVisible(idle,await menu(pile)),'panel');
  await tap(w/2+column/2,h/2+36);
  const kept=delta(reserve,await cards(await shot('reserve-again')));
  await check('Extra Deck stays open from pile',kept<6,kept);
  await tap(...c.deck);
  await tap(w/2-column/2,h/2+36);
  await restored('hand-from-pile');
  await tap(...c.cindermaw);
  const drawer=await shot('inspector');
  await check('Read card',!menuVisible(idle,await menu(drawer)),'panel');
  await tap(...c.empty);
  await restored('dismiss-inspector');
  for(let i=1;i<=8;i++){
    await tap(...c.slot(i).point,305);
    const read=await shot('slot-'+i);
    await check('Selected hand slot '+i,!menuVisible(idle,await menu(read)),'tap');
    await tap(...c.empty,280);
    await restored('back-'+i);
  }
  await check('Inspections never summon',requests.length===requestsBefore,requests.length-requestsBefore);
  await tap(...c.slot(4).point);
  await tap(...f.activate);
  const result=await shot('extra-results');
  await tap(...f.target);
  const paying=await shot('pay');
  await check('Picker reached materials',await distance(result,paying)>5,'payment');
  await tap(...f.materials[0]);
  const partial=await shot('selected');
  await tap(...f.confirm);
  const refused=await shot('incomplete');
  const diff=await distance(refused,partial);
  await check('Incomplete confirmation spends nothing',diff<3,+diff.toFixed(1));
  // The same rider appears twice. Switching copies must keep the other material.
  await tap(...f.materials[1]);
  const ready=await shot('ready');
  const badge=async (image,n)=>{
    const size=c.slot(n).size;
    const px=c.ingredient(n)[0]-size/2+21;
    const py=h-size*1.458+13;
    const mark=await sample(image,px-13,py-13,26,26);
    return mark.reduce((sum,x)=>sum+x,0)/mark.length;
  };
  const marks=async image=>Promise.all([3,5,8].map(n=>badge(image,n)));
  const first=await marks(ready);
  await tap(...c.ingredient(5));
  const other=await shot('other-rider');
  const second=await marks(other);
  const confirm=image=>sample(image,w-252,h-95,205,65);
  const cost=image=>sample(image,w*.37,65,w*.32,51);
  await check('Swap copies by tapping the other rider',first[0]>first[1]+30 && second[1]>second[0]+30 &&
    Math.abs(first[2]-second[2])<5 && delta(await confirm(ready),await confirm(other))<4,
    [first,second].map(row=>row.map(Math.round)));
  const updated=delta(await cost(ready),await cost(other));
  await check('Payment shows the revised hand positions',updated>1,updated);
  await tap(...c.ingredient(5));
  const undo=await shot('undo-rider');
  const lock=delta(await confirm(undo),await confirm(partial));
  await check('Undoing a swap locks Summon',lock<4 && delta(await confirm(undo),await confirm(ready))>15,lock);
  await tap(w*.19,h*.47,600);
  const dismissed=await restored('dismiss-payment');
  // The result is prefetched on selection. Confirm that no other figure was
  // fetched and that every hand slot, field lane and LP counter is still intact.
  const fetched=requests.slice(requestsBefore).map(path=>path.split('/').pop());
  await check('Only the proposed ace was prefetched',fetched.length===1 && fetched[0]==='glacendra.bytes',fetched);
  const regions=[[10,h-100,224,92],[w-245,4,234,94]];
  for(let n=1;n<=8;n++){
    const [x,y]=c.slot(n).point;
    regions.push([x-26,y-18,52,36]);
  }
  for(let i=-2;i<=2;i++)regions.push([w/2+(i-.30)*c.near.step,c.near.y-50,c.near.step*.60,88]);
  const differences=[];
  for(const rect of regions)differences.push(delta(await sample(start,...rect),await sample(dismissed,...rect)));
  await check('Material changes spend nothing',Math.max(...differences)<5,differences);
  assert.deepEqual(issues,[]);
} finally {
  fs.writeFileSync(dir+'/review.json',JSON.stringify(record,null,2));
  await close();
}
console.log('Touch flow verified',mode,notes.length,'checks');

// Read every visible sleeve using real touch and mouse input. A scan cannot spend a card.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/read-fan-'+mode]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
sharp.cache(false);
const {p,url,width,height,touch,close}=await player(mode,process.argv[4]);
const contact=touch?await p.context().newCDPSession(p):null;
const errors=[],models=[],checks=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(/Exception|Shader error|Missing art|could not load|context lost|abort\(/i.test(m.text()))errors.push(m.text().slice(0,180))});
p.on('response',r=>{
  if(r.status()>=400)errors.push(r.status()+' '+new URL(r.url()).pathname);
  if(r.url().includes('/monsters/'))models.push(new URL(r.url()).pathname);
});
const wait=ms=>p.waitForTimeout(ms);
let u,w,h,c;
function layout(width,height){
  u=Math.min(width/1170,height/680);w=width/u;h=height/u;
  c=duelControls(width,height);
}
layout(width,height);
async function tap(x,y,delay=345){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else{await p.mouse.click(x*u,y*u,{delay:75});await p.mouse.move(width-3,3)}
  await wait(delay);
}
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
const rect=(image,x,y,width,height)=>sharp(image).removeAlpha().extract({
  left:Math.round(u*x),top:Math.round(u*y),width:Math.round(u*width),height:Math.round(u*height)
}).raw().toBuffer();
const delta=(a,b)=>{
  assert.equal(a.length,b.length);
  let sum=0;
  for(let i=0;i<a.length;i++)sum+=Math.abs(a[i]-b[i]);
  return +(sum/a.length).toFixed(2);
};
const face=img=>rect(img,w-410,h-345,382,83);
const menu=img=>rect(img,18,21,101,43);
const fan=img=>rect(img,w/2-260,h-64,520,63);
const turn=img=>rect(img,w-191,h*.34-78,178,105);
function check(key,pass,value){
  checks.push({key,pass,value});
  assert.ok(pass,key+' ('+value+')');
}
const contactAt=(type,x,y)=>contact.send('Input.dispatchTouchEvent',{
  type,touchPoints:type==='touchEnd'||type==='touchCancel'?[]:[{x:x*u,y:y*u,id:1}]
});
let pen;
async function begin(point,ms=450){
  pen=point;
  if(touch)await contactAt('touchStart',...pen);
  else{await p.mouse.move(pen[0]*u,pen[1]*u);await p.mouse.down()}
  await wait(ms);
}
async function move([x,y]){
  const [a,b]=pen;
  for(let i=1;i<=6;i++){
    const tx=a+(x-a)*i/6,ty=b+(y-b)*i/6;
    if(touch)await contactAt('touchMove',tx,ty);
    else await p.mouse.move(tx*u,ty*u);
    await wait(24);
  }
  pen=[x,y];
  await wait(140);
}
async function lift(cancel=false){
  if(touch)await contactAt(cancel?'touchCancel':'touchEnd');
  else{
    if(cancel)await p.keyboard.press('Escape');
    await p.mouse.up();
    await p.mouse.move(width-3,3);
  }
  await wait(350);
}
async function practice(index){
  await tap(176,h/2+120,540);
  await tap(w/2+(index-1.5)*Math.min(372,(w-48)/4),300,2550);
}
async function scan(label){
  const opening=await shot(label+'-rest');
  const baseline=await face(opening),idle=await menu(opening),cards=await fan(opening),ready=await turn(opening);
  const refs=new Map();
  const point=n=>c.slot(n).point;
  async function clear(tag){
    const out=await shot(label+'-'+tag);
    const change=delta(cards,await fan(out)),e=delta(ready,await turn(out)),d=delta(baseline,await face(out));
    check(label+' '+tag,change<5 && e<6 && d<5 && menuVisible(idle,await menu(out)),[change,e,d]);
  }
  for(const n of [1,2,3,4,7,8]){
    await begin(point(n));
    const preview=await shot(label+'-hold-'+n);
    const print=await face(preview);
    const difference=delta(baseline,print);
    check('Hold opens '+n,difference>15 && menuVisible(idle,await menu(preview)),difference);
    refs.set(n,print);
    await lift();
  }
  await clear('release');
  if(mode==='phone'&&label==='normal'){
    // Touch near the tilted seam. The visible print on either side must accept a press.
    for(const x of [356,357,358,359,360]){
      await begin([x/u,360/u],460);
      const image=await shot('seam-'+x);
      const sample=await face(image);
      const left=delta(refs.get(3),sample),right=delta(refs.get(4),sample);
      check('Tilted edge '+x,Math.min(left,right)<5 && menuVisible(idle,await menu(image)),[left,right]);
      await lift();
    }
    await clear('seam-release');
    // A slight upward wobble before the next sleeve is still a sideways sweep.
    await begin(point(3),70);
    await move([point(3)[0]+12/u,point(3)[1]-6/u]);
    await move(point(4));
    const print=await face(await shot('thumb-wobble'));
    check('Thumb wobble',delta(refs.get(4),print)<5,delta(refs.get(4),print));
    await lift();
    await clear('wobble-release');
  }
  // The opening has duplicate Rimeldas in 3 and 5 and Cindermaws in 2 and 6.
  const identity=[0,1,2,3,4,3,2,7,8];
  for(const step of [1,-1]){
    const start=step===1?1:8;
    await begin(point(start),65);
    for(let n=start+step;n>=1&&n<=8;n+=step){
      await move(point(n));
      const out=await shot(label+'-'+(step>0?'right':'left')+'-'+n);
      const print=await face(out);
      const scores=Array.from(refs,([id,image])=>[id,delta(print,image)]).sort((a,b)=>a[1]-b[1]);
      check('Slide to '+n,scores[0][0]===identity[n] && scores[0][1]<5 && scores[1][1]>scores[0][1]+3,scores.slice(0,2));
    }
    // Ending over an unrelated control must not press it or leave a selected card.
    if(step===1)await move([w-87,h*.34+47]);
    await lift(step<0);
    await clear(step===1?'over-turn':'cancel');
  }
  if(!touch){
    // A later, separate press of Escape must still open and close the menu.
    await p.keyboard.press('Escape',{delay:65});
    await wait(385);
    const paused=await shot(label+'-pause');
    const change=delta(cards,await fan(paused));
    check('Escape opens pause after reading',change>18,change);
    await p.keyboard.press('Escape',{delay:65});
    await wait(440);
    await clear('continued');
  }
  // While Summon and Set are open, a read of another card leaves the choice alone.
  await tap(...point(3));
  const picked=await shot(label+'-choose');
  const pair=img=>rect(img,c.summon[0]-55,c.summon[1]-30,197,60);
  check('Summon offered',!menuVisible(idle,await menu(picked)) && delta(await pair(picked),await pair(opening))>20,'pair');
  await begin(point(7));
  const scanning=await shot(label+'-choose-hold');
  const held=await face(scanning);
  const quiet=delta(await pair(opening),await pair(scanning));
  check('The first choice hides while inspecting a second card',quiet<5,quiet);
  check('Read beside a choice',delta(refs.get(7),held)<5,delta(refs.get(7),held));
  await move(point(6));
  const slipped=await face(await shot(label+'-choose-sweep'));
  check('Sweep beside a choice',delta(refs.get(2),slipped)<5,delta(refs.get(2),slipped));
  await lift();
  const back=await shot(label+'-choice-still-open');
  const residual=delta(await pair(picked),await pair(back));
  check('Original summon still offered',residual<5 && !menuVisible(idle,await menu(back)),residual);
  await tap(w*.78,h*.15);
  await clear('choice-cancelled');
  // A hold followed by a deliberate upward drag still owns its original card.
  await begin(point(3));
  await move([w/2,c.near.y]);
  await lift();
  const dropped=await shot(label+'-aim');
  check('Hold to aim',!menuVisible(idle,await menu(dropped)),'drop');
  await tap(w*.78,h*.15);
  await clear('drop-cancelled');
}
try{
  await p.goto(url,{timeout:90000});
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:135000});
  await wait(2100);
  await practice(0);
  await tap(...c.fusion().cancel);
  const loaded=models.length;
  await scan('normal');
  if(mode==='phone'){
    await p.setViewportSize({width,height:315});
    layout(width,315);
    await wait(850);
    await scan('short');
    await p.setViewportSize({width,height});
    layout(width,height);
    await wait(820);
  }
  check('Reading never loads a monster',models.length===loaded,models.length-loaded);
  await tap(71,41);
  await tap(w/2,h/2+42,1400);
  await practice(2);
  await tap(w*.77,h*.13);
  const start=await shot('shark-rest'),idle=await menu(start);
  const {step,y,plate}=c.near,around=[w/2-step,w/2];
  // Switch fighters at the height of the translucent controls, then at their values.
  const strikeY=Math.max(c.attack('F')[1],y-.51*step);
  const halfKey=Math.min(74,Math.max(48,65*u))/u/2;
  check('Tap lies inside the action row',strikeY<c.attack('F')[1]+halfKey,strikeY);
  const labels=[];
  for(const [index,n]of [0,1,0,1,0].entries()){
    const x=around[n];
    await tap(x,index===0?y-step*.19:index>2?plate:strikeY,480);
    const img=await shot('shark-'+index);
    const head=await rect(img,14,11,279,60);
    if(index<2)labels.push(head);
    check('Switch '+index,!menuVisible(idle,await menu(img)) && delta(labels[n],head)<5 &&
      delta(await turn(start),await turn(img))<5,delta(labels[n],head));
  }
  check('Each shark has its own name',delta(labels[0],labels[1])>4,delta(labels[0],labels[1]));
  await tap(around[0],y-.14*step);
  const closed=await shot('switch-closed');
  check('Table restored',menuVisible(idle,await menu(closed)),'close');
  assert.deepEqual(errors,[]);
  console.log(mode,checks.length,'hand and fighter checks passed');
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify({mode,checks,errors},null,2)+'\n');
  if(contact)await contact.detach().catch(()=>{});
  await close();
}

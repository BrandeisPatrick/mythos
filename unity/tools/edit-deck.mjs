// Touch, mouse and keyboard deck editing through the rendered Unity canvas.
// Use a private browser profile. No read or write access to game state is needed.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';

const [mode='phone',dir='build/editor',address]=process.argv.slice(2);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const issues=[];
p.on('pageerror',e=>issues.push(e.message));
p.on('console',e=>{const m=e.text();if(/Exception|Error:|Missing art|could not load|failed to|abort\(/i.test(m))issues.push(m.slice(0,160))});
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
const wait=ms=>p.waitForTimeout(ms);
const snap=async(file,delay=240)=>{
 await wait(delay);
 const img=await p.screenshot({path:dir+'/'+file+'.png',scale:'css'});
 console.log(file,issues.length?issues.at(-1):'');
 assert.deepEqual(issues,[]);
 return img;
};
const tap=async(x,y,delay=290)=>{
 if(touch)await p.touchscreen.tap(x*u,y*u);
 else{await p.mouse.click(x*u,y*u,{delay:107});await p.mouse.move(w*.52*u,12*u)}
 await wait(delay);
};
const slide=async(from,to,y)=>{
 if(touch&&mode!=='webkit'){
  const session=await p.context().newCDPSession(p);
  const point=(type,x)=>session.send('Input.dispatchTouchEvent',{
   type,touchPoints:type==='touchEnd'?[]:[{x:x*u,y:y*u,id:1}]
  });
  await point('touchStart',from);
  for(let i=1;i<=8;i++){await wait(51);await point('touchMove',from+(to-from)*i/8)}
  await wait(92);await point('touchEnd',to);
  await session.detach();
 }else{
  await p.mouse.move(from*u,y*u);await p.mouse.down();await wait(110);
  await p.mouse.move(to*u,y*u,{steps:12});await wait(91);await p.mouse.up();
 }
 await wait(1350);
};
async function change(a,b,zone=[0,0,w,h]){
 const [l,t,r,bt]=zone.map(n=>Math.round(n*u));
 const sample=file=>sharp(file).extract({left:l,top:t,width:r-l,height:bt-t}).resize(120,64,{fit:'fill'}).removeAlpha().raw().toBuffer();
 const before=await sample(a),after=await sample(b);
 let sum=0;
 for(let i=0;i<before.length;i++)sum+=Math.abs(before[i]-after[i]);
 return sum/before.length;
}
const ready=async()=>{await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:120000});await wait(2110)};
const picker=()=>tap(169,58,1440),editor=()=>tap(w-175,h*.46+57,615);
const side=Math.min(478,Math.max(383,w*.326)),divide=w-side,span=divide-50,nav=Math.min(span*.585,500),left=divide+23;
const add=()=>tap(w-58,h-192),subtract=()=>tap(left+35,h-192),filter=n=>tap(25+(n+.5)*nav/5,125);
const card=n=>tap(25+(n%6+.5)*span/6,232+Math.floor(n/6)*Math.min(270,(h-251)*.5));
const library=[25,168,divide-25,h-88];
const hand=[w*.25,h-126,w*.75,h-6];

try{
 await p.goto(url,{timeout:120000});await ready();
 const start=await snap('home');
 await picker();
 const dragon=await snap('picker');
 const step=Math.min((w-216)/(w>=1340?7:9),w>=1340?166:137);
 await slide(w/2,w/2-step*1.08,h-135);
 const changed=await snap('swipe');
 assert.ok(await change(dragon,changed,[w*.28,87,w*.70,h-276])>10,'Swiping should change the selected ace');
 if(!touch){await p.keyboard.press('ArrowLeft');await wait(1450)}
 else await tap(w*.5-step,h-135,1460);
 const restored=await snap('restored');
 assert.ok(await change(dragon,restored,[28,h-222,w-28,h-4])<5,'The previous fan position should be restored');
 await editor();const list=await snap('list');
 // Preview the second list and undo in one move before editing individual counts.
 await tap(401,h-41);
 const chooser=await snap('builds');
 assert.ok(await change(list,chooser)>10,'The build selector should open');
 await tap(w/2,h/2+198);
 const suggestion=await snap('suggested');
 assert.ok(await change(chooser,suggestion)>10,'The deck should reopen with the suggestion');
 const report=[divide+10,h-143,w-14,h-10];
 assert.ok(await change(list,suggestion,report)>.68,'The alternate list must have its own totals');
 await tap(w-469,40);
 const reset=await snap('undo-build');
 assert.ok(await change(list,reset,library)<2,'Undo should restore every starter count');
 assert.ok(await change(list,reset,report)<2,'Undo should restore starter totals');
 await subtract();const short=await snap('incomplete');
 await tap(w-148,43);const blocked=await snap('blocked');
 assert.ok(await change(short,blocked)<4,'The incomplete list should stay in the editor');
 await card(7);await add();
 const edited=await snap('balanced');
 const undoArea=[divide+11,h-253,w-15,h-22];
 await tap(w-469,40);const undone=await snap('undo');
 await tap(w-404,40);const redone=await snap('redo');
 assert.ok(await change(undone,redone,undoArea)>1,'Undo and redo should change the visible card count');
 assert.ok(await change(redone,edited,undoArea)<3,'Redo should restore the edited list');
 // Reopening selects the first card, so compare it with the same selection before saving.
 await card(0);const changedList=await snap('edited-list');
 await filter(4);const extra=await snap('extra');
 assert.ok(await change(extra,list,library)>9,'Extra cards should be in their own group');
 await filter(0);
 if(!touch){
  await tap(nav+123,123);await p.keyboard.type('bond',{delay:90});
  const search=await snap('search');
  assert.ok(await change(list,search,library)>9,'Search should narrow the set of cards');
  await tap(divide-46,122);await snap('cleared');
  await tap(left+119,120);await p.keyboard.type('Firebreak',{delay:80});
  await snap('named');
 }
 await tap(69,41);const guard=await snap('guard');
 assert.ok(await change(guard,edited)>9,'Leaving a draft should ask before discarding it');
 await tap(w/2-128,h/2+56);await snap('kept');
 await tap(w-153,43,1190);await snap('equipped');
 await picker();await editor();const reopened=await snap('reopened');
 assert.ok(await change(changedList,reopened,library)<2,'Equipping must save the library counts');
 const copies=[divide+side*.38,h-221,w-side*.38,h-189];
 assert.ok(await change(list,reopened,copies)>1,'Reopened deck must differ from the starter count');
 assert.ok(await change(changedList,reopened,copies)<1,'The changed count must match exactly on reopening');
 await tap(w-319,47);await snap('reset');await tap(76,41);await snap('discard-prompt');
 await tap(w/2+120,h/2+54);await snap('discard');
 await tap(67,44,920);
 assert.ok(await change(start,await snap('back'))<6,'Discarding should return to the original lobby');
 await tap(182,h*.5-133,33);await snap('intro',201);
 const play=await snap('duel',2100);
 await p.reload();await ready();
 await snap('reload');await picker();await editor();
 const saved=await snap('saved');
 assert.ok(await change(saved,reopened,library)<2,'Library counts must survive a reload and discarded reset');
 await tap(68,41);await tap(74,42,868);await tap(179,h*.5-146);
 const after=await snap('resumed',2510);
 assert.ok(await change(after,play,hand)<6,'Starting hand must match the resumed snapshot');
 console.log(mode,'swipe, preview a build, edit, validation, undo, save, discard and resume passed');
}finally{await close()}

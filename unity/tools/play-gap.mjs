// Switch between Glacendra and Rimelda across an empty lane on either side.
// node unity/tools/play-gap.mjs [phone|wide|tablet|desktop] [directory] [URL]
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,digitChange,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/gap-'+mode,address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u,mid=w/2;
const d=Math.min(74,Math.max(48,65*u))/u;
const controls=duelControls(width,height),fusion=controls.fusion(),{near,far}=controls;
const {step,y,plate}=near;
const contact=touch?await p.context().newCDPSession(p):null;
const issues=[],checks=[];
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))issues.push(m.text().slice(0,206));
});
const wait=ms=>p.waitForTimeout(ms);
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
async function tap(x,y,delay=380){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else{await p.mouse.click(x*u,y*u,{delay:80});await p.mouse.move(width-3,3)}
  await wait(delay);
}
async function place(x){
  // Bond spent cards 3, 4 and 8. The spare rider is now third of five.
  const [a,b]=controls.slot(3,5).point;
  const finger=(type,x,y)=>contact.send('Input.dispatchTouchEvent',{
    type,touchPoints:type==='touchEnd'?[]:[{x:x*u,y:y*u,id:1}]
  });
  if(touch)await finger('touchStart',a,b);
  else{await p.mouse.move(a*u,b*u);await p.mouse.down()}
  await wait(120);
  for(let i=1;i<=8;i++){
    const tx=a+(x-a)*i/8,ty=b+(y-b)*i/8;
    if(touch)await finger('touchMove',tx,ty);
    else await p.mouse.move(tx*u,ty*u);
    await wait(32);
  }
  if(touch)await finger('touchEnd');
  else await p.mouse.up();
  await wait(390);
  const row=Math.max(far.plate+21.5+d/2,y-step*.46*1.458/2-.655*d);
  await tap(x-.82*d,row,1510);
}
const crop=(image,x,y,width,height)=>sharp(image).extract({
  left:Math.round(x*u),top:Math.round(y*u),width:Math.round(width*u),height:Math.round(height*u)
}).removeAlpha();
const menu=image=>crop(image,18,21,101,43).grayscale().raw().toBuffer();
const life=image=>crop(image,w-139,42,110,43).raw().toBuffer();
async function settle(idle,label){
  const start=Date.now();
  while(Date.now()-start<14000){
    const image=await p.screenshot({scale:'css'});
    if(menuVisible(idle,await menu(image))){await wait(280);return shot(label)}
    await wait(320);
  }
  assert.fail(label+' did not return control');
}
// A gold name strip below the stats identifies the selected fighter even
// when the two attack buttons would have shown the same forecast.
async function gold(image,x,stats){
  const rgb=await crop(image,x-.41*step,stats+20,.82*step,22).raw().toBuffer();
  let n=0;
  for(let i=0;i<rgb.length;i+=3)if(rgb[i]>210 && rgb[i+1]>172 && rgb[i+1]-rgb[i+2]>39)n++;
  return +(3*n/rgb.length).toFixed(3);
}
try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2100);
  await tap(176,h/2+120,650);
  await tap(mid-1.5*Math.min(372,(w-48)/4),300,2700);
  for(const side of [1,-1]){
    const edge=mid+side*2*step,name=side===1?'right':'left';
    if(side===-1){
      await tap(71,41);
      await tap(mid,h/2+134,2650);
    }
    await tap(...fusion.cancel);
    const idle=await menu(await shot(name+'-opening'));
    assert.ok(menuVisible(idle,idle),'Expected an open table');
    for(const point of [controls.slot(4).point,fusion.activate,fusion.target,...fusion.materials])await tap(...point);
    await tap(...fusion.confirm,2750);
    await settle(idle,name+'-fused');
    await place(edge);
    const ready=await settle(idle,name+'-allies'),before=await life(ready);
    // Glacendra's plate moves toward the open shoulder when both neighbours are empty.
    const centerStats=[mid+.413*step,plate+.139*step];
    const row=controls.attack('F')[1],body=Math.min(y-.39*step,row+.35*d);
    const inside=mid+side*Math.max(1.60*step,1.14*step+.88*d);
    assert.ok(body>y-.56*step && Math.abs(body-row)<d/2,'Tap must be inside the fighter and the action row');
    for(const [tag,point,rider] of [
      ['ace',controls.figure('F'),false],['body',[edge,body],true],
      ['ace-stats',centerStats,false],['inner-edge',[inside,body],true],
      ['return',controls.figure('F'),false],['stats',[edge,plate],true],
      ['aim',centerStats,false]
    ]){
      await tap(...point);
      const frame=await shot(name+'-'+tag);
      const marks=[await gold(frame,...centerStats),await gold(frame,edge,plate)];
      const damage=digitChange(before,await life(frame));
      checks.push({name,tag,point,marks,damage});
      assert.ok(marks[+rider]>.41 && marks[+!rider]<.25,name+' '+tag+' selected the wrong fighter');
      assert.ok(damage<2,name+' '+tag+' spent the attack');
    }
    await tap(mid+step/2,row,2200);
    const hit=await settle(idle,name+'-attack');
    assert.ok(digitChange(before,await life(hit))>3,name+' Attack did not damage the rival');
  }
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'switched across both empty lanes and spent only the confirmed attacks');
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify({mode,width,height,checks,issues},null,2)+'\n');
  if(contact)await contact.detach().catch(()=>{});
  await close();
}

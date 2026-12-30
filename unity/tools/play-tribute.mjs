// node unity/tools/play-tribute.mjs [phone|tablet|wide|desktop] [directory] [URL]
// Practice's second Dragon fusion leaves an ordinary tribute summon in hand.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/tribute-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','tablet','wide','desktop'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const c=duelControls(width,height),f=c.fusion(),frost=c.slot(5,5);
const summon=[frost.raisedX-.825*d,frost.row],set=[frost.raisedX+1.21*d,frost.row];
const empty=[w*.19,h*.47],confirm=[w-95,h-63],back=[w-228,h-63];
const depth=Math.min(h,w*7.28/12.28),plate=[w/2,h/2+.1146*depth+17.5];
const issues=[],delta={},moves=[],report={mode,width,height,touch,delta,moves,issues,frostvane:0};
p.on('pageerror',e=>issues.push(e.message));
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))issues.push(m.text().slice(0,220));
});
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname)});
p.on('request',r=>{
  if(new URL(r.url()).pathname.endsWith('/monsters/frostvane.bytes'))report.frostvane++;
});

const wait=ms=>p.waitForTimeout(ms);
async function tap([x,y],delay=415){
  moves.push([Math.round(x*u),Math.round(y*u)]);
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:95});await p.mouse.move(width-3,3)}
  await wait(delay);
}
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
async function change(name,a,b,[x,y],sx=128,sy=48){
  const crop=img=>sharp(img).extract({left:Math.round((x-sx/2)*u),top:Math.round((y-sy/2)*u),
    width:Math.round(sx*u),height:Math.round(sy*u)}).removeAlpha().raw().toBuffer();
  const left=await crop(a),right=await crop(b);
  return delta[name]=+(left.reduce((sum,v,i)=>sum+Math.abs(v-right[i]),0)/left.length).toFixed(2);
}
const menu=async()=>sharp(await p.screenshot({scale:'css',clip:{x:24*u,y:22*u,width:96*u,height:42*u}}))
  .removeAlpha().raw().toBuffer();
async function settle(idle,label){
  const start=Date.now();
  while(Date.now()-start<15000){
    if(menuVisible(idle,await menu())){await wait(400);return shot(label)}
    await wait(250);
  }
  assert.fail(label+' did not return control');
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2800);
  await tap([176,h/2+120]);
  await tap([w/2-1.5*Math.min(372,(w-48)/4),300],2600);
  await tap(f.cancel);
  const opening=await shot('opening'),idle=await menu();
  await tap(c.slot(4).point);
  await tap(f.activate);
  await tap([w-f.target[0],f.target[1]]);
  // Dravenna can pair with either copy of Cindermaw. Choose the one in slot 2.
  await tap(c.slot(7).material);
  await tap(c.slot(2).material);
  await shot('bond');
  await tap(f.confirm,4000);
  const ace=await settle(idle,'ashkarion');
  assert.ok(await change('ace-arrived',opening,ace,plate,125,28)>15,'No Ashkarion');

  await tap(frost.point);
  const actions=await shot('actions');
  await tap(set);
  const setting=await shot('set');
  await tap(c.figure('F'));
  const chosen=await shot('set-tribute');
  assert.ok(await change('set-enabled',setting,chosen,confirm)>18,'No feedback on the chosen monster');
  await tap(empty);
  assert.ok(await change('blank-backs-out',actions,await shot('returned'),set,76,38)<6,'Blank tap did not restore Set');
  await tap(empty);
  const cancel=await shot('cancel');
  assert.ok(menuVisible(idle,await menu()),'Cancellation left an action open');
  assert.ok(await change('hand-restored',ace,cancel,[w/2,h-46],514,65)<5,'The cancelled card left the hand');
  assert.ok(await change('ace-restored',ace,cancel,plate,125,28)<5,'The cancelled tribute left the table');

  await tap(frost.point);
  await tap(summon);
  const picking=await shot('summon');
  await tap(confirm);
  assert.ok(await change('locked',picking,await shot('locked'),confirm)<6,'Empty confirmation spent the card');
  await tap(plate);
  const selected=await shot('plate');
  assert.ok(await change('plate-enabled',picking,selected,confirm)>18,'The stat plate did not select the tribute');
  await tap(c.figure('F'));
  assert.ok(await change('unselected',picking,await shot('undo'),confirm)<6,'Tapping the body did not undo a plate selection');
  await tap(back);

  // The full inspector must also use the picker. Its first action cannot spend the ace.
  await tap(c.details);
  await shot('details');
  await tap(c.primary);
  const again=await shot('inspect-tribute');
  assert.ok(await change('inspector',picking,again,[w*.45,72],w*.6,108)<5,'Inspector bypassed the tribute picker');
  await tap(c.figure('F'));
  assert.ok(await change('reselected',picking,await shot('ready'),confirm)>18,'No choice after returning');
  assert.equal(report.frostvane,0,'Frostvane appeared before confirmation');
  await tap(confirm,2200);
  const result=await settle(idle,'frostvane');
  assert.equal(report.frostvane,1,'Expected one Frostvane summon');
  assert.ok(await change('replacement',ace,result,plate,125,28)>5,'The tribute did not change the plate');
  assert.ok(await change('spent',ace,result,[w/2,h-46],514,65)>10,'The card stayed in hand');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'tribute by figure or stats, Set, cancellation, inspector, confirmation',delta);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

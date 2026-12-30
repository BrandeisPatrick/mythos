// node unity/tools/play-clock.mjs [phone|wide] [directory] [URL]
// Play the Clockwork lesson through the visible dial. Compare the actual prints
// in the inspectors, since the deck picker already loads the tower's model.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/clock-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const c=duelControls(width,height),gear=c.slot(7).point;
const dial=c.project(7.47,.48,-5.22),grave=c.project(9.17,.08,-2.95);
const confirm=[c.primary[0],c.primary[1]+112];
const fan=[w/2,h-31,540,54],help=[w/2,95,480,80];
const print=[80,103,78,113],button=[...confirm,307,50];
const issues=[],changes={},hours={},report={mode,width,height,touch,changes,hours,issues};
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname)});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});

const wait=ms=>p.waitForTimeout(ms);
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
async function tap(x,y,delay=510){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:95});await p.mouse.move(width-3,3)}
  await wait(delay);
}
async function drag([x,y],[a,b],label){
  const session=touch && await p.context().newCDPSession(p);
  const finger=(type,t)=>session.send('Input.dispatchTouchEvent',{type,
    touchPoints:type==='touchEnd'?[]:[{x:(x+(a-x)*t)*u,y:(y+(b-y)*t)*u,id:1}]});
  try{
    if(touch)await finger('touchStart',0);
    else {await p.mouse.move(x*u,y*u);await p.mouse.down()}
    await wait(110);
    if(touch)for(let i=1;i<=8;i++){await finger('touchMove',i/8);await wait(32)}
    else await p.mouse.move(a*u,b*u,{steps:14});
    await wait(165);
    await shot(label);
    if(touch)await finger('touchEnd');
    else await p.mouse.up();
  }finally{if(session)await session.detach()}
  await wait(620);
}
const sample=(image,[x,y,sx,sy])=>sharp(image).extract({
  left:Math.round((x-sx/2)*u),top:Math.round((y-sy/2)*u),
  width:Math.round(sx*u),height:Math.round(sy*u)
}).removeAlpha().raw().toBuffer();
const menu=image=>sample(image,[72,43,96,42]);
async function change(key,a,b,area){
  const first=await sample(a,area),second=await sample(b,area);
  return changes[key]=Math.round(100*first.reduce((n,v,i)=>n+Math.abs(v-second[i]),0)/first.length)/100;
}
async function checkHour(key,image,expected){
  // The key and spring move even at rest. Read each yellow lamp in the
  // projected ring, sampling to either side of the key at the top.
  const pixels=await sharp(image).removeAlpha().raw().toBuffer();
  const radius=Math.round(height*.005);
  let lamps='';
  for(let i=0;i<12;i++){
    const angle=(i+(i===0?.65:i===11?.30:.50))*Math.PI/6;
    // The lamp strip in relic_clockwork.py is tilted 19 degrees on the board.
    const tilt=19*Math.PI/180,r=.52*.935*1.54,rise=.355*1.54,along=r*Math.cos(angle);
    const [x,y]=c.project(7.47+r*Math.sin(angle),.48+along*Math.sin(tilt)+rise*Math.cos(tilt),
      -5.22+along*Math.cos(tilt)-rise*Math.sin(tilt)).map(v=>Math.round(v*u));
    let lit=0;
    for(let j=-radius;j<=radius;j++)for(let k=-radius;k<=radius;k++){
      const at=3*((y+j)*width+x+k);
      if(pixels[at]>210 && pixels[at+1]>215 && pixels[at+2]<135)lit++;
    }
    lamps+=lit>(2*radius+1)**2*.30?'1':'0';
  }
  hours[key]=lamps;
  assert.equal(lamps,'1'.repeat(expected).padEnd(12,'0'),key+' expected '+expected+' lit hours');
}
async function settled(idle){
  const start=Date.now();
  while(Date.now()-start<18000){
    if(menuVisible(idle,await menu(await p.screenshot({scale:'css'})))){
      await wait(950); // Twelve lamps fade at 18 per second after the turn returns.
      return shot('summoned');
    }
    await wait(240);
  }
  assert.fail('Clockwork did not return control after Wind');
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2400);
  await tap(177,h/2+120);
  await tap(w-140,44,720);
  const count=w>=1340?3:4,step=Math.min((w-216)/(count*2+1),count===3?166:137);
  await tap(w/2+2*step,h-137,1080);
  await shot('picker');
  await tap(w-181,h*.46-19,2700);
  const opening=await shot('lesson');
  // The proposed gear is a real card. Selecting it must review the same cost as Wind.
  await tap(...c.slot(7).material);
  const cardReview=await shot('lesson-gear');
  await checkHour('lesson-gear',cardReview,12);
  await tap(...c.empty);
  const start=await shot('eight'),idle=await menu(start);
  await checkHour('start',start,8);
  assert.ok(!menuVisible(idle,await menu(opening)),'Practice did not open the tower inspector');
  const rules=await sample(opening,[c.primary[0]*2+187,88,294,19]);
  assert.ok(rules.filter(v=>v>175).length>rules.length*.02,'Missing second line of the clock lesson');

  await tap(w-94,h*.34+35);
  const confirmEnd=await shot('end-with-twelve-ready');
  assert.ok(await change('end-offer',start,confirmEnd,[w-260,h*.5,334,114])>15,'End turn skipped the ready boss warning');
  await tap(w-366,h*.5+40);
  const resumed=await shot('keep-turn');
  assert.ok(menuVisible(idle,await menu(resumed)),'Keep playing did not return to this turn');
  await checkHour('kept',resumed,8);
  await tap(...dial);
  const info=await shot('dial-help');
  const choices=[284,197,428,274];
  assert.ok(await change('dial-help',start,info,choices)>16,'The dial did not offer legal gears');
  await tap(w-97,h*.56);
  const backOnce=await shot('dial-closed');
  assert.ok(await change('outside-clock',start,backOnce,fan)<3,'Closing the list spent a gear');
  await tap(w-94,h*.34+125);
  const keyed=await shot('wind-key');
  assert.ok(await change('same-picker',info,keyed,choices)<3,'Wind and the dial gave different options');
  await tap(247,235);
  const fromList=await shot('pick-gear');
  await checkHour('gear-list',fromList,12);
  assert.ok(await change('pick-confirmation',start,fromList,button)>35,'The first matching gear skipped its preview');
  assert.ok(await change('lesson-cost',cardReview,fromList,button)<4,'Extra Deck and Wind disagree on the price');
  await tap(...c.empty,700);
  const back=await shot('help-closed');
  assert.ok(await change('dismiss',start,back,help)<5,'Open space did not dismiss dial help');

  // Selection shows the future hour on the physical clock. Neither tapping
  // the dial nor cancelling the price may spend the card.
  await tap(...gear);
  const preview=await shot('preview-twelve');
  await checkHour('preview',preview,12);
  const key=[w-94,h*.34+125];
  const bank=[key[0]+13,key[1]-15,107,29];
  const plan=[key[0],key[1]+16,140,26];
  assert.ok(await change('banked-hour',start,preview,bank)<4,'The saved hour disappeared during the forecast');
  assert.ok(await change('forecast',start,preview,plan)>6,'The Wind key did not show its new calculation');
  await tap(...key);
  const keyedGear=await shot('wind-selected');
  assert.ok(await change('selected-action',keyedGear,fromList,button)<4,'Wind did not review the selected gear');
  await tap(...c.empty,650);
  await tap(...gear);
  await tap(...dial);
  const cost=await shot('review-wind');
  assert.ok(await change('wind-button',start,cost,button)>35,'Missing Wind confirmation');
  await checkHour('review',cost,12);
  assert.ok(await change('same-list-cost',cost,fromList,button)<4,'Exact matches disagree about the level or result');
  await tap(...c.empty,700);
  const cancelled=await shot('cancelled');
  assert.ok(menuVisible(idle,await menu(cancelled)),'The Wind confirmation stayed open');
  await checkHour('cancelled',cancelled,8);
  assert.ok(await change('undo-cost',start,cancelled,fan)<4,'Cancelling spent a card');

  await drag(gear,dial,'drag');
  const drop=await shot('dropped');
  assert.ok(await change('same-card',cost,drop,print)<4,'Drop selected a different gear');
  assert.ok(await change('same-cost',cost,drop,button)<4,'Drop did not offer the same price');
  await checkHour('dropped',drop,12);
  await tap(...confirm,1700);
  const board=await settled(idle);
  await checkHour('reset',board,0);
  assert.ok(await change('paid',start,board,fan)>10,'Hand did not change');
  assert.ok(await change('tower',start,board,[...c.figure('S'),115,99])>15,'No figure in the centre');
  for(const i of [0,1])
    assert.ok(await change('enemy-'+i,start,board,[w/2+i*c.far.step,c.far.plate,120,24])>15,'Rival plate stayed up');

  // A locked Wind is still tappable. It tells the player what happened to the clock.
  await tap(...key);
  const locked=await shot('already-summoned');
  assert.ok(await change('lock-explanation',board,locked,[298,152,483,68])>20,'Locked Wind gave no explanation');
  await tap(w-97,h*.56);
  const unchanged=await shot('closed-lock');
  await checkHour('still-reset',unchanged,0);
  assert.ok(await change('same-fan',board,unchanged,fan)<4,'Asking about a lock spent another gear');
  await tap(...grave);
  const spent=await shot('spent-gear');
  assert.ok(await change('gear-in-grave',cost,spent,print)<4,'Wrong gear in the graveyard');
  // The tower now occupies the open space used to dismiss earlier panels.
  await tap(...c.close);
  await tap(...c.figure('S'));
  await tap(...c.details);
  const field=await shot('tower-on-field');
  assert.ok(await change('ace-on-field',opening,field,print)<4,'Summoned figure differs from the offered ace');
  // Wind cleared both opposing lanes. Aim at the crest and then the LP
  // digits. Both should offer a direct strike without spending the attack.
  await tap(...c.close);
  const rival=[w-91,62,95,35],strike=[...c.attack('S'),75,41];
  await drag(c.figure('S'),[w-225,60],'direct-aim');
  const aim=await shot('direct-preview');
  assert.ok(await change('aim-attack',board,aim,strike)>12,'No direct attack preview');
  assert.ok(await change('aim-life',board,aim,rival)<3,'Aiming spent life');
  await tap(w*.70,h*.33);
  const cancel=await shot('direct-cancel');
  assert.ok(menuVisible(idle,await menu(cancel)),'Open space did not cancel a direct attack');
  await drag(c.figure('S'),[w-91,62],'life-aim');
  const numbers=await shot('life-preview');
  assert.ok(await change('same-attack',aim,numbers,strike)<6,'LP digits and crest gave different moves');
  await tap(...c.attack('S'),3900);
  const hit=await shot('direct-hit');
  assert.ok(await change('confirmed-damage',board,hit,rival)>4,'Direct hit did not change rival life');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'Clockwork help, preview, cancel, Wind and summon',changes,hours);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

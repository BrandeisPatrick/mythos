// node unity/tools/play-drag.mjs [phone|wide] [directory] [URL]
// Exercise the real practice table. A drop offers a move. Only a tap commits it.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible,watchDefender} from './duel-controls.mjs';

const [mode='phone',dir='build/drag-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const controls=duelControls(width,height),defender=await watchDefender(p);
// Choose the lane left of centre, also Drakhavn's starting lane in Norse practice.
const {near,far}=controls;
const source=controls.figure('R'),attack=controls.attack('R'),target=[w/2,far.y];
const lane=[source[0],near.y],stats=[source[0],near.plate],life=[194,h-59];
const ring=[w/2,far.y-.21*far.step];
const dropY=Math.max(far.plate+21.5+d/2,near.y-near.step*.46*1.458/2-.655*d);
const summon=[lane[0]-.82*d,dropY],set=[lane[0]+1.185*d,dropY];
const issues=[],delta={},report={mode,width,height,touch,delta,issues,rimeldaRequests:0};
let committed=false;
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('request',r=>{
  const path=new URL(r.url()).pathname;
  if(path.endsWith('/monsters/rimelda.bytes'))report.rimeldaRequests++;
  if(!committed && /cheddar/i.test(r.url()))issues.push('Early defender request '+path);
});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()) ||
    !committed && /cheddar/i.test(m.text()))issues.push(m.text().slice(0,220));
});

const wait=ms=>p.waitForTimeout(ms);
const shot=name=>p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
const menu=async()=>sharp(await p.screenshot({scale:'css',clip:{x:24*u,y:22*u,width:96*u,height:42*u}}))
  .removeAlpha().raw().toBuffer();
async function change(key,a,b,[x,y],sx=64,sy=36){
  const sample=img=>sharp(img).extract({left:Math.round((x-sx/2)*u),top:Math.round((y-sy/2)*u),
    width:Math.round(sx*u),height:Math.round(sy*u)}).removeAlpha().raw().toBuffer();
  const first=await sample(a),second=await sample(b);
  return delta[key]=Math.round(100*first.reduce((n,v,i)=>n+Math.abs(v-second[i]),0)/first.length)/100;
}

// Compare the same print, away from neighbours, before and after the
// normal summon. Opacity affects contrast. Desaturation also reduces colour.
async function printSample(image,slot){
  const [x,y]=slot.point;
  const rgb=await sharp(image).extract({left:Math.round((x-33)*u),top:Math.round((y-28)*u),
    width:Math.round(60*u),height:Math.round(60*u)}).removeAlpha().raw().toBuffer();
  const luma=[],red=[],blue=[];
  for(let i=0;i<rgb.length;i+=3){
    const r=rgb[i],g=rgb[i+1],b=rgb[i+2];
    luma.push(.2126*r+.7152*g+.0722*b);
    red.push(r-g);
    blue.push(b-g);
  }
  function spread(values){
    const mean=values.reduce((a,b)=>a+b,0)/values.length;
    return Math.sqrt(values.reduce((sum,v)=>sum+(v-mean)**2,0)/values.length);
  }
  return {contrast:spread(luma),colour:Math.hypot(spread(red),spread(blue))};
}
async function tap(x,y,delay=430){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else await p.mouse.click(x*u,y*u,{delay:100});
  if(delay)await wait(delay);
}
async function drag(from,to,name,release){
  const session=touch && await p.context().newCDPSession(p);
  const finger=(type,x,y)=>session.send('Input.dispatchTouchEvent',{
    type,touchPoints:type==='touchEnd'?[]:[{x:x*u,y:y*u,id:1}]
  });
  async function move([x,y],[a,b]){
    if(touch)for(let n=1;n<=7;n++){
      await finger('touchMove',x+(a-x)*n/7,y+(b-y)*n/7);
      await wait(32);
    }
    else await p.mouse.move(a*u,b*u,{steps:12});
    await wait(130);
  }
  if(touch)await finger('touchStart',...from);
  else {await p.mouse.move(from[0]*u,from[1]*u);await p.mouse.down()}
  await wait(110);
  await move(from,to);
  const hover=name && await shot(name);
  if(release)await move(to,release);
  if(touch){await finger('touchEnd');await session.detach()}
  else await p.mouse.up();
  await wait(430);
  return hover;
}
async function settle(idle,name){
  const start=Date.now();
  while(Date.now()-start<14000){
    if(menuVisible(idle,await menu())){await wait(350);return shot(name)}
    await wait(205);
  }
  assert.fail(name+' did not return control');
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2700);
  const practice=async index=>{
    await tap(176,h/2+120);
    await tap(w/2+(index-1.5)*Math.min(372,(w-48)/4),300,2550);
  };
  await practice(0);
  await tap(...controls.fusion().cancel);
  const opening=await shot('opening'),idle=await menu();
  await tap(...controls.rimelda);
  const tapped=await shot('tapped');
  for(const key of ['summon','set'])
    assert.ok(await change('tap-'+key,opening,tapped,controls[key])>10,'Tap missed '+key);
  await tap(...controls.rimelda);

  // Pass over a legal slot before letting go on the wrong side.
  const hover=await drag(controls.rimelda,lane,'hover',target);
  assert.ok(await change('lifted',opening,hover,lane,60,84)>14,'The card did not follow the drag');
  assert.ok(await change('free-zone',opening,hover,[w/2,lane[1]],150,94)>1,'Free zone was unmarked');
  const cancelled=await shot('cancelled');
  assert.ok(await change('fan-restored',opening,cancelled,controls.rimelda,70,68)<6,'Lost the hand card');
  assert.ok(await change('lane-restored',opening,cancelled,lane,128,105)<6,'Invalid drop kept a card');
  assert.ok(menuVisible(idle,await menu()),'Invalid drop left an action open');
  await drag(controls.rimelda,lane);
  const choice=await shot('dropped');
  assert.ok(await change('drop-summon',opening,choice,summon)>10,'Missing Summon above the drop');
  assert.ok(await change('drop-set',opening,choice,set)>10,'Missing Set above the drop');
  assert.equal(report.rimeldaRequests,0,'A tap or drop played Rimelda before confirmation');
  await tap(...summon,1650);
  const placed=await settle(idle,'summoned');
  assert.equal(report.rimeldaRequests,1,'Expected a single confirmed summon');
  assert.ok(await change('chosen-stats',opening,placed,stats,130,28)>15,'The chosen lane is empty');
  assert.ok(await change('centre-stats',opening,placed,[w/2,stats[1]],130,28)<8,'Used the default lane');
  const copy=controls.slot(4,7);
  const before=await printSample(opening,controls.slot(5)),after=await printSample(placed,copy);
  const contrast=after.contrast/before.contrast,colour=after.colour/before.colour;
  report.hand={before,after,contrast,colour};
  assert.ok(contrast>.29 && contrast<.76,'Second Rimelda should be translucent and still visible');
  assert.ok(colour>.1 && colour<.49 && colour<contrast*.84,'Second Rimelda should also lose half her saturation');
  await tap(...copy.point);
  const inspected=await shot('inspect-unavailable');
  assert.ok(await change('unavailable-inspector',placed,inspected,[160,194,249,245])>12,'Could not read the unavailable copy');
  await tap(...controls.close);
  assert.ok(await change('restored-grey',placed,await shot('unavailable-closed'),copy.point,54,52)<5,
    'Closing the inspector left the unavailable card highlighted');

  // A defender still stands. Aiming at the crest must not bypass it.
  const blocked=await drag(source,[w-225,58],'blocked');
  assert.ok(await change('guarded',placed,blocked,[w-418,62],184,39)>8,'Missing guard reminder');
  const denied=await shot('guarded');
  assert.ok(menuVisible(idle,await menu()),'An illegal direct attack opened an action');
  assert.ok(await change('guarded-life',placed,denied,[w-91,62],95,35)<4,'An illegal direct attack spent life');

  // Moving back onto the attacker must cancel the drag without triggering a tap.
  const aim=await drag(source,target,'aim',lane);
  assert.ok(await change('target',placed,aim,ring,130,84)>3,'Defender was unmarked');
  assert.ok(menuVisible(idle,await menu()),'Cancelled attack left an action open');
  // Leave the unavailable hand card open. The visible monster beside it
  // must still be able to aim in a single gesture, without spending the hit.
  await tap(...copy.point);
  await shot('before-inspector-drag');
  const switchAim=await drag(source,target,'inspector-drag');
  assert.ok(await change('switch-target',placed,switchAim,ring,130,84)>3,
    'The unavailable hand card prevented the field monster aiming');
  const preview=await shot('forecast');
  assert.ok(await change('attack',placed,preview,controls.attack('R',false))>14,'No attack confirmation');
  assert.ok(await change('panel-closed',placed,preview,[160,194,249,245])<6,
    'The old hand card still covers the field after a drag');
  assert.ok(await change('life-preview',placed,preview,life,93,33)<4,'Preview spent life');
  // The release only aimed. Tapping the highlighted defender a second time
  // should confirm, just like the separate Attack key tested below.
  await tap(...target,1850);
  const result=await settle(idle,'defeat');
  assert.ok(await change('life-loss',placed,result,life,93,33)>3,'Stronger defender dealt no damage');
  assert.ok(await change('vacated',opening,result,stats,130,28)<8,'Rimelda did not leave her lane');

  await tap(71,41);
  await tap(w/2,h/2+42,1350);
  await practice(3);
  await tap(...controls.primary,2850);
  const hidden=await settle(idle,'norse');
  // A menu opened between actions must freeze idle figures and torches, too.
  await tap(74,43,340);
  const atRest=await shot('idle-pause');
  assert.ok(await change('pause-at-rest',hidden,atRest,[w/2,h/2,360,308])>18,'Menu did not open between actions');
  await wait(840);
  const held=await shot('idle-held');
  assert.ok(await change('still-at-rest',atRest,held,[w/2,h/2,902,415])<2,'Figures moved behind the idle menu');
  await tap(w/2,h/2-45,470);
  assert.ok(menuVisible(idle,await menu()),'Idle menu did not close');
  const aiming=await drag(source,target,'hidden-aim');
  assert.ok(await change('back-aim',hidden,aiming,target,64,26)<6,'Drag uncovered the defender');
  const forecast=await shot('hidden-forecast');
  assert.ok(await change('hidden-attack',hidden,forecast,attack)>14,'No attack on a hidden defender');
  assert.ok(await change('back',hidden,forecast,target,64,26)<6,'Preview uncovered the defender');
  defender.concealed(0);
  await tap(...attack,0);
  committed=true;
  await wait(2300);
  const cleared=await settle(idle,'revealed-and-defeated');
  report.defenderRequestedMs=await defender.revealed(0);
  assert.ok(await change('defeat',hidden,cleared,target,85,40)>12,'Hidden defender survived the attack');
  // Restart the lesson during rival playback. Confirming that the lesson
  // starts again catches an old coroutine writing to the replacement table.
  await tap(w-87,h*.34+37,1400);
  const rivalTurn=await shot('rival-turn');
  const speed=[63,120,81,34];
  assert.ok(await change('rival-speed',cleared,rivalTurn,speed)>8,'Missing separate rival speed key');
  await tap(191,42,190);
  const review=await shot('rival-log');
  assert.ok(await change('open-log',rivalTurn,review,[w/2,h/2,590,435])>12,'Rival Log did not open');
  await wait(625);
  const reading=await shot('rival-log-hold');
  assert.ok(await change('hold-log',review,reading,[w/2,h/2,590,435])<2,'Duel log moved under the reader');
  await tap(13,204,160);
  const resumed=await shot('rival-log-resume');
  assert.ok(await change('close-log',review,resumed,[w/2,h/2,590,435])>12,'Rival Log did not close');
  await tap(61,120,170);
  const faster=await shot('faster');
  assert.ok(await change('faster',rivalTurn,faster,speed)>4,'Rival speed did not respond');
  await tap(74,43,230);
  const pause=await shot('pause');
  const panel=[w/2,h/2,360,308];
  assert.ok(await change('pause',faster,pause,panel)>18,'Cannot open Menu during the rival turn');
  await wait(990);
  const still=await shot('paused');
  assert.ok(await change('frozen',pause,still,[w/2,h/2,902,415])<2,'Movement continued during pause');
  await tap(w/2,h/2-45,330);
  const continued=await shot('continued');
  assert.ok(await change('resume',still,continued,panel)>18,'Menu did not close');
  // Keep Menu usable through the rival's full-screen summon. Prove that
  // the click arrived before asking the paused table to restart.
  await tap(74,43,290);
  const reopened=await shot('pause-at-summon');
  assert.ok(await change('reopened',continued,reopened,panel)>18,'Menu vanished as the rival began summoning');
  const confirm=[w/2,h/2-47,304,39];
  assert.ok(await change('continue-button',pause,reopened,confirm)<18,'Continue was missing on the second pause');
  await tap(w/2,h/2+130,3050);
  const restart=await shot('restart');
  assert.ok(await change('restart',cleared,restart,[160,194,249,245])>17,'Practice did not restart');
  await tap(...controls.primary,2850);
  const repeated=await settle(idle,'summoned-again');
  assert.ok(await change('resummoned',hidden,repeated,[source[0],near.y+.269*near.step+17.5],128,24)<5,'A stale turn replaced the new summon');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'drag, cancel, lane, attack and concealed defender',report);
}catch(e){
  issues.push(e.message);
  await shot('failure').catch(()=>{});
  throw e;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

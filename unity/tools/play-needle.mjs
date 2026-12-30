// node unity/tools/play-needle.mjs [phone|wide|tablet|desktop] [directory] [URL]
// Hero practice opens with Storm Needle and three different legal targets.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/needle-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide','tablet','desktop'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const c=duelControls(width,height),spell=c.slot(1,6);
const empty=[w/2+c.near.step,c.near.y-.11*c.near.step];
const targets=[c.project(3,.08,6.7),c.project(6,.08,6.7),c.project(7.78,.09,.17)];
const cards=targets.map(point=>[...point,34,22]);
const rows=targets.map((_,i)=>[c.primary[0],c.primary[1]+72*i,c.primary[0]*2-135,36]);
const menu=[72,43,96,42],fan=[w/2,h-43,455,60];
const issues=[],results={},wait=ms=>p.waitForTimeout(ms);
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});

async function tap(x,y,ms=480){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:90});await p.mouse.move(width-3,3)}
  await wait(ms);
}
async function drag([x,y],source=spell){
  const [a,b]=source.point;
  if(touch){
    const session=await p.context().newCDPSession(p);
    const finger=(type,t)=>session.send('Input.dispatchTouchEvent',{type,
      touchPoints:type==='touchEnd'?[]:[{x:(a+(x-a)*t)*u,y:(b+(y-b)*t)*u,id:1}]});
    try{
      await finger('touchStart',0);
      await wait(100);
      for(let i=1;i<=9;i++){await finger('touchMove',i/9);await wait(35)}
      await finger('touchEnd');
    }finally{await session.detach()}
  }else{
    await p.mouse.move(a*u,b*u);
    await p.mouse.down();
    await wait(100);
    await p.mouse.move(x*u,y*u,{steps:16});
    await wait(130);
    await p.mouse.up();
    await p.mouse.move(width-3,3);
  }
  await wait(550);
}
async function shot(label){
  const image=await p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
  const rgb=await sharp(image).removeAlpha().raw().toBuffer();
  return ([x,y,sx,sy])=>{
    const left=Math.round((x-sx/2)*u),top=Math.round((y-sy/2)*u);
    const columns=Math.round(sx*u),lines=Math.round(sy*u),pixels=Buffer.alloc(columns*lines*3);
    for(let j=0;j<lines;j++){
      const start=3*((top+j)*width+left);
      rgb.copy(pixels,j*columns*3,start,start+columns*3);
    }
    return pixels;
  };
}
function change(a,b){
  return +(a.reduce((sum,v,i)=>sum+Math.abs(v-b[i]),0)/a.length).toFixed(2);
}
function paper(rgb){
  let lit=0;
  for(let i=0;i<rgb.length;i+=3)if(Math.min(rgb[i],rgb[i+1],rgb[i+2])>120)lit++;
  return +(3*lit/rgb.length).toFixed(3);
}
// The Kitchen spell's sandwich turns in place. Measure how much of the
// slot its glowing cheese covers, in percent, through the whole idle cycle.
function cheese(frame){
  const rgb=frame(cards[1]);
  let gold=0;
  for(let i=0;i<rgb.length;i+=3)
    if(rgb[i]>210 && rgb[i+1]>180 && rgb[i+1]-rgb[i+2]>75)gold++;
  return +(300*gold/rgb.length).toFixed(2);
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2500);
  await tap(177,h/2+120);
  await tap(w-140,44,740);
  const count=w>=1340?3:4,step=Math.min((w-216)/(count*2+1),count===3?166:137);
  await tap(w/2-2*step,h-137,1100);
  await tap(w-181,h*.46-19,2700);
  await tap(...c.fusion('Hero').cancel);
  const start=await shot('opening');
  // The first five cards can be played and the last, a trap, can only
  // be set. Neither state should add a bright strip above the hand.
  const lines=[];
  for(let i=1;i<=6;i++){
    const {point,top,size}=c.slot(i,6);
    const above=start([point[0],top-8,size*.48,7]);
    let pixels=0;
    for(let k=0;k<above.length;k+=3)
      if(above[k+1]>145 && above[k+2]>175 && above[k+2]>above[k]+24)pixels++;
    lines.push(+(pixels*3/above.length).toFixed(3));
  }
  results.strips=lines;
  assert.ok(lines.every(v=>v<.24),'A floating availability bar is still visible');
  const trap=start([...c.slot(6,6).point,60,58]);
  let vivid=0;
  for(let i=0;i<trap.length;i+=3)
    if(Math.max(trap[i],trap[i+1],trap[i+2])-Math.min(trap[i],trap[i+1],trap[i+2])>86)vivid++;
  results.trapColour=+(3*vivid/trap.length).toFixed(3);
  assert.ok(results.trapColour>.15,'A legal set-only trap was muted');
  results.cheese=cheese(start);
  assert.ok(results.cheese>20,'The continuous spell did not appear in its slot');
  const differences=frame=>cards.map((card,i)=>i===1 ?
    +Math.abs(results.cheese-cheese(frame)).toFixed(2) : change(start(card),frame(card)));
  async function check(label,expected){
    const frame=await shot(label);
    const highlighted=rows.map(row=>paper(frame(row)));
    const delta=differences(frame);
    results[label]={highlighted,delta};
    for(let i=0;i<3;i++){
      assert.ok(i===expected?highlighted[i]>.5:highlighted[i]<.3,label+' wrong confirmation row '+i);
      assert.ok(delta[i]<5,label+' changed or uncovered target '+i+' before confirmation');
    }
  }
  async function closed(label){
    const frame=await shot(label),delta=differences(frame);
    results[label]={delta};
    assert.ok(menuVisible(start(menu),frame(menu)),label+' left the panel open');
    assert.ok(change(start(fan),frame(fan))<5,label+' spent a card');
    assert.ok(delta.every(n=>n<5),label+' changed a target');
  }
  async function commit(label,index){
    await tap(rows[index][0],rows[index][1],3800);
    const frame=await shot(label),delta=differences(frame);
    results[label]={delta};
    assert.ok(menuVisible(start(menu),frame(menu)),label+' did not return control');
    assert.ok(change(start(fan),frame(fan))>10,label+' did not spend the spell');
    for(let i=0;i<3;i++)assert.ok(i===index?delta[i]>12:delta[i]<5,label+' wrong target '+i);
    if(index===1)assert.ok(cheese(frame)<2,'The destroyed continuous spell is still visible');
  }
  async function restart(label){
    await tap(72,41);
    await tap(w/2,h/2+134,2700);
    await tap(...c.fusion('Hero').cancel);
    await closed(label);
  }

  // Drag Maw of the Deep to the fourth slot. The preview may mark the
  // destination but the face-down card must wait for a separate Set tap.
  const fourth=c.project(3,.08,-6.7),pit=c.slot(6,6);
  const rear=[c.rear,fourth].map(point=>[...point,48,34]);
  const landing=frame=>rear.map(box=>change(start(box),frame(box)));
  const setKey=card=>[card.raisedX-.62*d,card.row];
  const cancelKey=card=>[card.raisedX+.93*d,card.row];
  const ring=[...fourth,112,112];
  await drag(fourth,pit);
  const review=await shot('review-fourth');
  results.preview={slots:landing(review),ring:change(start(ring),review(ring))};
  assert.ok(!menuVisible(start(menu),review(menu)) && results.preview.ring>3,'Rear drop did not mark slot 4');
  assert.ok(results.preview.slots.every(v=>v<5),'Rear drop set the trap before confirmation');
  await tap(...cancelKey(pit));
  await closed('cancel-fourth');
  await drag(fourth,pit);
  await tap(...setKey(pit),2250);
  const placed=await shot('set-fourth');
  results.placed=landing(placed);
  assert.ok(menuVisible(start(menu),placed(menu)) && results.placed[0]<5 && results.placed[1]>15,
    'Set did not preserve back-row slot 4');
  assert.ok(differences(placed).every(v=>v<5),'Setting the trap changed a rival target');
  // Storm Needle can either be set or activated. An occupied drop cannot
  // fall back to the first open slot or activate it against a rival card.
  const needle=c.slot(1,5);
  await drag(fourth,needle);
  const blocked=await shot('occupied');
  const notice=[w/2,h*.442,242,34];
  results.occupied=change(placed(notice),blocked(notice));
  assert.ok(results.occupied>8 && menuVisible(start(menu),blocked(menu)),'No occupied-slot warning');
  assert.ok(change(placed(fan),blocked(fan))<5 && rear.every(box=>change(placed(box),blocked(box))<5),
    'An occupied drop changed the back row or spent a card');
  assert.ok(differences(blocked).every(v=>v<5),'An occupied drop changed a rival target');
  await drag(c.rear,needle);
  await tap(...setKey(needle),2250);
  const reserved=await shot('set-needle');
  assert.ok(landing(reserved).every(v=>v>15) && differences(reserved).every(v=>v<5),
    'Dropping Storm Needle on your back row should only offer Set');

  await restart('reset-row');
  await tap(...spell.point);
  await tap(spell.raisedX-.825*d,spell.row);
  await check('activate',-1);
  for(const i of [2,0,1]){
    await tap(...targets[i]);
    await check('switch-'+i,i);
  }
  await tap(...empty);
  await closed('cancel');
  await drag(empty);
  await closed('empty-drop');
  await drag(targets[0]);
  await check('drop-hidden',0);
  await tap(...empty);
  await closed('drop-cancel');
  await drag(targets[2]);
  await check('drop-field',2);
  await commit('destroy-field',2);

  await restart('restore-field');
  await drag(targets[1]);
  await check('drop-continuous',1);
  await commit('destroy-continuous',1);

  await restart('restart');
  await tap(...spell.point);
  await tap(...targets[1]);
  await check('tap-face-up',1);
  await tap(...targets[0]);
  await check('tap-hidden',0);
  await commit('destroy-hidden',0);
  // Needle left five cards. The last is the same set-only trap seen in
  // the opening hand. Confirm its colour was a promise we could keep.
  const beforeSet=await shot('before-set');
  await tap(...c.slot(5,5).point);
  const selectedTrap=await shot('inspect-trap');
  assert.ok(!menuVisible(start(menu),selectedTrap(menu)),'The set-only trap did not open');
  await tap(...setKey(c.slot(5,5)),2250);
  const set=await shot('trap-set');
  assert.ok(menuVisible(start(menu),set(menu)),'Setting a trap did not return control');
  results.tapDefault=landing(set);
  assert.ok(results.tapDefault[0]>15 && results.tapDefault[1]<5,'Tapping Set must use the first open slot');
  const field=[...c.field,117,47];
  assert.ok(change(beforeSet(field),set(field))>10,'The trap did not open the Field shortcut');
  assert.ok(change(beforeSet(fan),set(fan))>8,'The set-only trap remained in hand');
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'Storm Needle targets, tap Set, chosen rear slot, cancel and occupied slot');
}catch(error){
  issues.push(error.message);
  await shot('failure').catch(()=>{});
  throw error;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify({mode,width,height,touch,issues,results},null,2)+'\n');
  await close();
}

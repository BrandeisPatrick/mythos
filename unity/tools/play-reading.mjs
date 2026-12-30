// node unity/tools/play-reading.mjs [phone|wide] [directory] [URL]
// Shark practice (Fish, seed 18). Compare each turn to an untouched replay.
// Setting Oathbound Blade gives a real Pass decision on the attack on Serrath.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,digitChange,menuVisible} from './duel-controls.mjs';

const [mode='phone',dir='build/reading-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide'].includes(mode));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const c=duelControls(width,height),u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const menu=[24,22,96,42],log=[152,24,78,38],turn=[w-156,h*.34+18,122,39];
const life=[144,h-78,98,40],rivalLife=[w-141,44,98,40];
const panelX=w-374,panelY=h-360;
const title=[panelX+82,panelY+11,224,42],stats=[panelX+82,panelY+52,266,35];
const effect=[panelX+17,panelY+98,328,120],preview=[panelX+16,panelY+12,53,77];
const issues=[],steps=[],results={},report={mode,width,height,touch,steps,results,issues};
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname)});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});

async function tap([x,y]){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:85});await p.mouse.move(width-3,3)}
}
async function hold([x,y]){
  if(!touch){
    await p.mouse.move(x*u,y*u);
    await p.mouse.down();
    return ()=>p.mouse.up();
  }
  const session=await p.context().newCDPSession(p);
  await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x*u,y:y*u,id:1}]});
  return async()=>{
    try{await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})}
    finally{await session.detach()}
  };
}

// Rectangles are in table units, starting at the upper left. Ignore the moving
// arena visible behind the type. Compare only the centre of each printed card.
function crop(raw,[x,y,dx,dy]){
  const left=Math.round(x*u),top=Math.round(y*u),cols=Math.round(dx*u),rows=Math.round(dy*u);
  const out=Buffer.alloc(cols*rows*3);
  for(let j=0;j<rows;j++){
    const k=3*((top+j)*width+left);
    raw.copy(out,j*cols*3,k,k+cols*3);
  }
  return out;
}
function pale(rgb,cut=162){
  let n=0;
  for(let i=0;i<rgb.length;i+=3)if(Math.min(rgb[i],rgb[i+1],rgb[i+2])>cut)n++;
  return 3*n/rgb.length;
}
const diff=(a,b)=>+(a.reduce((sum,v,i)=>sum+Math.abs(v-b[i]),0)/a.length).toFixed(2);
const print=(frame,[x,y,dx,dy])=>{
  const rect=[x+dx*.16,y+dy*.13,dx*.68,dy*.66];
  return sharp(frame(rect),{raw:{width:Math.round(rect[2]*u),height:Math.round(rect[3]*u),channels:3}})
    .resize(9,12,{fit:'fill'}).raw().toBuffer();
};

// Send each gesture once. Poll actual paints for the result, including while
// the rival plays. A missed tap cannot be hidden by trying again next turn.
let last;
async function see(label,test){
  const start=Date.now(),step={label};
  steps.push(step);
  do{
    last=await p.screenshot({scale:'css',timeout:5000});
    assert.deepEqual(issues,[]);
    const raw=await sharp(last).removeAlpha().raw().toBuffer(),frame=rect=>crop(raw,rect);
    step.ms=Date.now()-start;
    if(await test(frame)){
      fs.writeFileSync(dir+'/'+label+'.png',last);
      return frame;
    }
  }while(step.ms<(address?35000:16000));
  assert.fail('Did not see '+label);
}

const idle=f=>pale(f(menu))>.05 && pale(f(menu))<.3 && pale(f(log))>.06 && pale(f(turn))>.05;
const inspector=f=>pale(f([c.close[0]-17,31,34,35]))>.05 && pale(f([145,57,222,40]))>.05;
const action=slot=>[slot.raisedX-.62*d-38,slot.row-17,76,34];
const details=f=>pale(f(title))>.035 && pale(f(stats),104)>.018 && pale(f(effect))>.006;
const hand=(frame,n)=>Array.from({length:n},(_,i)=>{
  const [x,y]=c.slot(i+1,n).point;
  return frame([x-22,y-17,44,34]);
});
let opening;
const mine=f=>[menu,log,turn].every(rect=>menuVisible(opening(rect),f(rect)));
const rival=f=>menuVisible(opening(menu),f(menu)) && menuVisible(opening(log),f(log)) &&
  pale(f([18,96,48,42]))>.035 && !menuVisible(opening(turn),f(turn));

async function deal(label){
  await see(label+'-megalorn',f=>inspector(f) && pale(f([45,294,300,38]),135)>.45);
  await tap(c.close);
  // The final blue field spell arrives after the rest of the fan.
  return see(label+'-ready',f=>{
    const ready=opening?mine(f):idle(f) && !inspector(f);
    if(!ready)return false;
    const last=hand(f,5)[4];
    let blue=0;
    for(let i=0;i<last.length;i+=3)if(last[i+2]-last[i]>44)blue++;
    return blue*3/last.length>.55;
  });
}
async function restart(label,faster){
  await tap([71,43]);
  const pause=await see(label+'-menu',f=>pale(f([w/2-82,h/2-64,164,37]))>.5);
  if(faster){
    const speed=[w/2+52,h/2-157,90,40];
    await tap([w/2,h/2-137]);
    await see(label+'-speed',f=>digitChange(pause(speed),f(speed))>1);
  }
  await tap([w/2,h/2+133]);
  await deal(label);
}

// Use the same player's full inspectors as the reference art. Carcharion
// cannot be summoned again this turn. Vault of Ages still offers Activate.
async function reference(label,index){
  const slot=c.slot(index,5);
  await tap(slot.point);
  if(index===2){
    await see('vault-actions',f=>!mine(f) && pale(f(action(slot)),133)>.5);
    await tap(c.details);
  }
  const full=await see(label,inspector);
  await tap(c.close);
  await see(label+'-closed',mine);
  return print(full,[33,34,95,139]);
}

const samples={};
async function scores(f){
  const art=await print(f,preview);
  return {shark:diff(art,samples.shark),vault:diff(art,samples.vault)};
}
async function closed(f){
  const {shark,vault}=await scores(f);
  return Math.min(shark,vault)>21;
}
async function read(label,card,extra=()=>true){
  await see(label,async f=>{
    if(!rival(f) || !details(f) || !extra(f))return false;
    const score=results[label]=await scores(f);
    return score[card]<21 && score[card]+7<score[card==='vault'?'shark':'vault'];
  });
}

// A single set card occupies the first rear zone. Its response panel is
// clamped to the left LP margin at both sizes. Slot two now sits above Pass.
const pass=[283+162+(839-184)/4-3,h-67];
// Look for both real choices. The dim turn indicator is a status, never a third button.
const responding=f=>pale(f(turn),135)<.4 &&
  pale(f([pass[0]-101,h-96,91,32]))>.021 && pale(f([pass[0]+231,h-96,91,32]))>.021 &&
  pale(f([449,h-225,247,38]))>.02 && pale(f([w/2-231,17,245,34]),110)>.01;
async function play(label,fast,reading){
  const count=fast?4:5;
  if(fast){
    const blade=c.slot(3,5);
    await tap(blade.point);
    await see(label+'-blade',f=>!mine(f) && pale(f(action(blade)),133)>.5);
    await tap([blade.raisedX+1.17*d,blade.row]);
    await see(label+'-set',f=>mine(f) && diff(hand(f,5)[2],hand(opening,5)[2])>12);
  }
  await tap([w-87,h*.34+37]);
  const start=await see(label+'-rival',rival);
  assert.equal(pale(start([79,100,24,39]))>.02,fast,label+' wrong speed on the table');
  let release;
  try{
    if(reading){
      await tap(c.slot(1,count).point);
      await read(label+'-first','shark');
      const vault=c.slot(2,count).point;
      if(fast)release=await hold(vault);
      else await tap(vault);
      await read(label+'-switch','vault');
      if(!fast){
        await tap(c.empty);
        await see(label+'-dismissed',f=>rival(f) && closed(f));
        await tap(vault);
        // Keep reading into the attack. The damage digits must still advance.
        await read(label+'-hit','vault',f=>digitChange(start(life),f(life))>4);
      }
    }
    if(fast){
      const prompt=await see(label+'-response',responding);
      assert.ok(await closed(prompt),'Read panel covered the response');
      assert.ok(digitChange(start(life),prompt(life))<1,'Damage arrived before Pass');
      if(release){
        await release();
        release=null;
        let painted=false;
        const after=await see(label+'-released',f=>{
          const stayed=painted && responding(f);
          painted=responding(f);
          return stayed;
        });
        assert.ok(digitChange(prompt(turn),after(turn))<1,'Release answered the attack');
      }
      await tap(pass);
    }
  }finally{if(release)await release()}
  // Wait for the new card and the availability tint to settle before comparing.
  let previous;
  const returned=await see(label+'-return',f=>{
    if(!mine(f))return false;
    const current=hand(f,count+1);
    const settled=previous && current.every((slot,i)=>diff(previous[i],slot)<1);
    previous=current;
    return settled;
  });
  assert.ok(await closed(returned),'Read panel survived the handoff');
  assert.ok(digitChange(start(life),returned(life))>4,'No battle damage after Serrath fell');
  assert.ok(digitChange(start(rivalLife),returned(rivalLife))<1,'Rival lost life');
  return returned;
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await see('home',f=>pale(f([131,h/2+98,177,35]))>.42 && pale(f([w/2-168,10,336,34]))>.86);
  await tap([176,h/2+120]);
  await see('practice',f=>pale(f([w/2-168,10,336,34]))<.82 && pale(f([160,20,155,45]))<.4);
  await tap([w/2+.5*Math.min(372,(w-48)/4),300]);
  opening=await deal('opening');
  samples.shark=await reference('carcharion',1);
  samples.vault=await reference('vault',2);
  assert.ok(diff(samples.shark,samples.vault)>28,'Reference prints are too similar');
  for(const fast of [false,true]){
    const name=fast?'fast':'standard';
    if(fast)await restart('fast-control',true);
    const baseline=await play(name+'-control',fast,false);
    await restart(name,false);
    const actual=await play(name,fast,true);
    const count=fast?5:6,expected=hand(baseline,count);
    const checks=results[name]={
      hand:hand(actual,count).map((slot,i)=>diff(expected[i],slot)),
      life:digitChange(baseline(life),actual(life)),rival:digitChange(baseline(rivalLife),actual(rivalLife)),
    };
    assert.ok(checks.life<1 && checks.rival<1,name+' reading changed the battle');
    assert.ok(checks.hand.every(value=>value<8),name+' reading changed the hand or draw');
  }
  const vault=c.slot(2,5);
  await tap(vault.point);
  await see('activate-again',f=>pale(f(action(vault)),133)>.5 && !mine(f));
  assert.deepEqual(issues,[]);
  console.log('ok',mode,'read, switch, dismiss, respond and regain control at both speeds',results);
}catch(error){
  issues.push(error.message);
  if(last)fs.writeFileSync(dir+'/failure.png',last);
  throw error;
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}

// Exercise the two legal Oathbound Blade targets in Shark practice.
// node unity/tools/play-targets.mjs [phone|wide|tablet|desktop] [directory] [URL]
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls} from './duel-controls.mjs';

const [mode='phone',dir='build/targets-'+mode,address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {monsters}=JSON.parse(fs.readFileSync(new URL('../Mythos/Assets/Mythos/Resources/mythos-data.json',import.meta.url)));
const rival=new Set(monsters.filter(m=>m.deck==='Kitchen').map(m=>m.slug));
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const d=Math.min(74,Math.max(48,65*u))/u;
const controls=duelControls(width,height),spell=controls.slot(3,5);
const activate=[spell.raisedX-.62*d,spell.row];
const issues=[],requests=[],taps=[],report={mode,width,height,touch,issues,requests,taps};
p.on('pageerror',e=>issues.push(e.message));
p.on('request',r=>{
  const monster=new URL(r.url()).pathname.match(/\/monsters\/([^/]+)\.bytes$/);
  if(monster)requests.push(monster[1]);
});
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+r.url())});
p.on('console',m=>{
  if(/Exception|Shader error|Missing art|could not load|context lost|abort\(|out of bounds/i.test(m.text()))
    issues.push(m.text().slice(0,214));
});

const wait=ms=>p.waitForTimeout(ms);
async function tap(label,x,y,delay=490){
  taps.push([label,Math.round(x*u),Math.round(y*u)]);
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else{await p.mouse.click(x*u,y*u,{delay:84});await p.mouse.move(width-2,4)}
  await wait(delay);
  const shot=await p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
  const rgb=await sharp(shot).removeAlpha().raw().toBuffer();
  return ([cx,cy,span,rise])=>{
    const left=Math.round((cx-span/2)*u),top=Math.round((cy-rise/2)*u);
    const columns=Math.round(span*u),rows=Math.round(rise*u);
    const pixels=Buffer.alloc(columns*rows*3);
    for(let y=0;y<rows;y++){
      const start=((top+y)*width+left)*3;
      rgb.copy(pixels,3*y*columns,start,start+columns*3);
    }
    return pixels;
  };
}

function share(rgb,match){
  let n=0;
  for(let i=0;i<rgb.length;i+=3)if(match(rgb[i],rgb[i+1],rgb[i+2]))n++;
  return +(3*n/rgb.length).toFixed(4);
}
function change(a,b){
  assert.equal(a.length,b.length);
  let n=0;
  for(let i=0;i<a.length;i++)n+=Math.abs(a[i]-b[i]);
  return +(n/a.length).toFixed(2);
}

// Both allies are on the near row. The table fits by width on a tablet.
const depth=Math.min(h,w*7.28/12.28),step=depth*.2277,y=h/2+depth*.0848;
const lanes=[w/2-step,w/2],empty=controls.empty;
// Both recipients stand on the left or centre, so the inspector opens on the right.
const firstRow=[w-controls.primary[0],controls.primary[1]+96];
const rings=lanes.map(x=>[x,y-step*.21,step*.88,step*.54]);
const seals=lanes.map(x=>[x+step*.31,y-step*.27,33,33]);
const rows=[0,1].map(i=>[firstRow[0],firstRow[1]+72*i,2*controls.primary[0]-118,33]);
const attacks=lanes.map(x=>[x-step*.183,y+step*.13+17,step*.31,25]);
const quickValues=attacks.map(([x,cy,a,b])=>{
  const conflict=Math.abs(x-spell.raisedX)<step*.5+1.93*d &&
    spell.row-d*.5-4<cy+18 && spell.row+d*.5+4>cy-17;
  return [x,conflict?y-step*.65-17:cy,a,b];
});
const back=[w/2,h/2-depth*.211,step*.7,step*.27];
const hand=[w/2,h-45,335,72];
const lifted=[w/2,h-92,90,105];
const white=(r,g,b)=>r>190&&g>181&&b>165&&Math.max(r,g,b)-Math.min(r,g,b)<49;
const gold=(r,g,b)=>r>218&&g>173&&b<177&&g-b>38;
const lit=(r,g,b)=>Math.min(r,g,b)>115;
const boost=(r,g,b)=>g-r>16&&g-b>9&&g>66&&g<135;
const blue=(r,g,b)=>b-r>24&&b-g>18&&b>59;

function marked(label,frame,expected,drawer){
  const values=(regions,test)=>regions.map(box=>share(frame(box),test));
  const marker=drawer?values(seals,gold):values(rings,white);
  const highlighted=drawer?values(rows,lit):null;
  report[label]={marker,highlighted};
  if(drawer){
    assert.ok(highlighted[expected]>.55 && highlighted[1-expected]<.28,label+' highlighted the wrong Equip row');
    assert.ok(marker[expected]>.55 && marker[1-expected]<.37,label+' moved the check to the wrong ally');
  }else{
    assert.ok(marker[expected]>.035 && marker[expected]>marker[1-expected]+.02,label+' did not move the target ring');
  }
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(1850);
  await tap('practice',176,h*.5+120,700);
  await tap('school',w*.5+.5*Math.min(372,(w-48)/4),300,2600);
  const initial=await tap('clear',...empty);
  assert.ok(share(initial(back),blue)>.39,'Expected a face-down defender');
  const menu=[77,41,100,45];
  const equip=await tap('equip',...spell.point);
  assert.ok(change(initial(lifted),equip(lifted))>18,'Oathbound Blade did not lift');
  const right=await tap('right',lanes[1],y-.32*step);
  marked('right',right,1,false);
  const left=await tap('left',lanes[0],y-.32*step);
  marked('left',left,0,false);
  report.visibleStats=[equip,right,left].map(frame=>quickValues.map(r=>share(frame(r),gold)));
  assert.ok(report.visibleStats.flat().every(f=>f>.31),'Quick actions hid a target’s ATK');
  const cost=await tap('cost',...controls.details);
  marked('cost',cost,0,true);
  const mark=await tap('mark',lanes[1],y-.32*step);
  marked('mark',mark,1,true);
  const dismissed=await tap('dismiss',...empty);
  assert.ok(change(initial(menu),dismissed(menu))<6,'The open space above Serrath did not dismiss Details');
  assert.ok(change(initial(hand),dismissed(hand))<6,'Cancelling did not restore the resting hand');

  // With no marked monster Activate must offer a choice. Tapping the body
  // highlights a row, and pressing that row commits the spell.
  const again=await tap('again',...spell.point);
  const choose=await tap('choose',...activate);
  assert.ok(rows.every(r=>share(choose(r),lit)<.28),'Activate chose a target without asking');
  const highlight=await tap('highlight',lanes[0],y-.19*step);
  marked('highlight',highlight,0,true);
  for(const frame of [right,left,cost,mark,again,choose,highlight])
    assert.ok(change(equip(lifted),frame(lifted))<6,'The spell left the hand before confirmation');
  for(const frame of [cost,mark,dismissed,choose,highlight])
    assert.ok(attacks.every(r=>change(initial(r),frame(r))<5),'An ally changed ATK before confirmation');
  // Match the four survivors against their own art before the hand closed up.
  function art(frame,index,count){
    const {point,size}=controls.slot(index,count);
    return frame([...point,size*.51,size*.39]);
  }
  const dealt=[1,2,3,4,5].map(i=>art(initial,i,5));
  function checkPayment(name,frame,expected){
    const attackChange=attacks.map(r=>change(initial(r),frame(r)));
    const boosted=attacks.map(r=>share(frame(r),boost));
    const survivors=[1,2,3,4].map(i=>{
      const kept=art(frame,i,4),scores=dealt.map(card=>change(card,kept));
      return 1+scores.indexOf(Math.min(...scores));
    });
    report[name]={attackChange,boosted,survivors};
    assert.ok(attackChange[expected]>7 && boosted[expected]>.04,name+' did not receive the ATK bonus');
    assert.ok(attackChange[1-expected]<5 && boosted[1-expected]<.02,name+' also boosted the other ally');
    assert.deepEqual(survivors,[1,2,4,5],name+' must spend only the third hand card');
  }
  const paid=await tap('paid',...firstRow,3020);
  checkPayment('Malleor',paid,0);

  // A monster aimed directly on the table can also receive the spell in one
  // press of Activate. Replay the same deal and choose the opposite recipient.
  await tap('menu',71,41);
  await tap('restart',w/2,h/2+134,2600);
  const reset=await tap('reset',...empty);
  assert.ok(change(initial(hand),reset(hand))<6,'Restart did not restore the original deal');
  await tap('lift',...spell.point);
  const direct=await tap('direct',lanes[1],y-.32*step);
  marked('direct',direct,1,false);
  const second=await tap('second',...activate,3020);
  checkPayment('Serrath',second,1);
  // A set spell stays face down until it is actually used. Its owner can
  // look at the card and both choices without flipping it for the rival.
  await tap('menu-set',71,41);
  await tap('restart-set',w/2,h/2+134,2600);
  await tap('clear-set',...empty);
  await tap('choose-set',...spell.point);
  const placed=await tap('face-down',spell.raisedX+1.17*d,spell.row,1680);
  const rear=[...controls.rear,step*.55,step*.44];
  const stock=(r,g,b)=>b-g>29&&b-r>33&&r<78&&g<84;
  const read=await tap('inspect-set',...controls.rear);
  const closed=await tap('dismiss-set',...empty);
  report.setBack=[initial,placed,read,closed].map(frame=>share(frame(rear),stock));
  assert.ok(report.setBack[0]<.12 && report.setBack.slice(1).every(n=>n>.37),'Set spell did not stay face down');
  assert.ok(rows.every(r=>change(read(r),placed(r))>15),'Set card had no inspectable options');
  assert.ok(change(closed(menu),placed(menu))<6,'Centre tap did not dismiss the set spell');
  await tap('reopen-set',...controls.rear);
  const used=await tap('cast-set',...firstRow,2980);
  assert.ok(share(used(rear),stock)<.12,'Spent spell still on table');
  checkPayment('fromSet',used,0);
  const frames=[equip,right,left,cost,mark,dismissed,again,choose,highlight,paid,reset,direct,second,placed,read,closed,used];
  report.defenderChange=Math.max(...frames.map(frame=>change(initial(back),frame(back))));
  assert.ok(report.defenderChange<5,'Equip revealed the rival defender');
  assert.ok(requests.includes('malleor')&&requests.includes('serrath'),'Both allies must load');
  assert.ok(!requests.some(slug=>rival.has(slug)),'The concealed rival model was requested');
  assert.deepEqual(issues,[]);
  report.pass=true;
  console.log('ok',mode,'Equipped each ally in a separate deal, switched and cancelled without revealing the defender');
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2));
  await close();
}

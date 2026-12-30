// node unity/tools/play-motion.mjs [phone|wide|desktop|tablet|webkit] [directory] [URL]
// Record practice through real canvas taps. Use smoothness.mjs separately for uncaptured frame pacing.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,digitChange,menuVisible,watchDefender} from './duel-controls.mjs';

const [mode='phone',dir='build/motion-'+mode,address]=process.argv.slice(2);
const lessons=process.env.MYTHOS_PRACTICE??'FSXR';
assert.ok(['phone','wide','desktop','tablet','webkit'].includes(mode)&&/^[FSXR]*$/.test(lessons));
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const unit=Math.min(width/1170,height/680),w=width/unit,h=height/unit;
const controls=duelControls(width,height);
const fusion=controls.fusion();
const defender=await watchDefender(p);
const errors=[],actions=[],models=new Set();
const report={mode,width,height,touch,url,actions,errors,
  timing:'Milliseconds from pointer release through receipt of each screenshot, including capture overhead.'};
const wait=ms=>p.waitForTimeout(ms);
async function tap(x,y,delay=510){
  if(touch)await p.touchscreen.tap(x*unit,y*unit);
  else await p.mouse.click(x*unit,y*unit,{delay:110});
  if(delay)await wait(delay);
}
const shot=()=>p.screenshot({type:'jpeg',quality:86,scale:'css',timeout:5000});
const check=(ok,message)=>{if(!ok)errors.push(message)};
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{
  if(/Exception|Missing art|could not load|InvalidOperation|abort\(|Shader error|context lost/i.test(m.text()))
    errors.push(m.text().slice(0,230));
});
p.on('response',r=>{
  if(r.status()>=400)errors.push(r.status()+' '+r.url());
  const name=new URL(r.url()).pathname.match(/\/monsters\/([^/]+)\.bytes$/);
  if(name&&r.ok())models.add(name[1]);
});

// Sample the actual play area, excluding both drawers, the identity plates and the hand.
async function pixels(jpg){
  const {data,info}=await sharp(jpg).resize(Math.round(w/2),Math.round(h/2),{fit:'fill'})
    .removeAlpha().raw().toBuffer({resolveWithObject:true});
  function box(x,y,sx,sy){
    const stride=info.width*3,n=Math.round(sx/2)*3,m=Math.round(sy/2);
    const start=Math.round(y/2)*stride+Math.round(x/2)*3;
    const out=Buffer.alloc(n*m);
    for(let i=0;i<m;i++)data.copy(out,i*n,start+stride*i,start+stride*i+n);
    return out;
  }
  return {menu:box(24,22,96,42),board:box(w*.345,h*.224,w*.31,h*.466),
    fan:box(w*.39,h-87,w*.28,81),
    rivalStats:box(w*.5-51,controls.far.plate-12,102,24),
    defender:box(w*.45,controls.far.y-.38*controls.far.step,w*.1,.77*controls.far.step),
    rivalHead:box(w*.45,controls.far.y-.80*controls.far.step,w*.1,.55*controls.far.step),
    life:box(w-139,42,110,43)};
}
function delta(a,b){
  let n=0;
  for(let i=0;i<a.length;i++)n+=Math.abs(a[i]-b[i]);
  return Math.round(100*n/a.length)/100;
}
// Aged Cheddar is vivid orange against the grey Norse field. Its appearance must precede removal.
function cheddar(a){
  let warm=0;
  for(let i=0;i<a.length;i+=3)if(a[i]>198&&a[i+1]>85&&a[i+1]<220&&a[i+2]<95)warm++;
  return Math.round(3000*warm/a.length)/10;
}

async function strip(name,frames){
  const columns=4,count=Math.min(20,frames.length),tile=382,row=Math.round(tile*height/width)+25;
  const layers=[];
  for(let i=0;i<count;i++){
    const frame=frames[Math.round(i*(frames.length-1)/(count-1))];
    const left=(i%columns)*tile,top=Math.floor(i/columns)*row;
    const label=frame.byMs===null?'Before':frame.byMs+' ms';
    const svg='<svg xmlns="http://www.w3.org/2000/svg" width="380" height="23">'+
      '<text x="8" y="16" font-family="sans-serif" font-size="14" fill="white">'+name+' · '+label+'</text></svg>';
    layers.push({left,top,input:Buffer.from(svg)},
      {left,top:top+23,input:await sharp(dir+'/'+frame.file).resize(tile-2).png().toBuffer()});
  }
  await sharp({create:{width:columns*tile,height:Math.ceil(count/columns)*row,channels:3,background:'#142034'}})
    .composite(layers).jpeg({quality:91}).toFile(dir+'/'+name+'.jpg');
}

async function opening(){
  const frames=report.opening=[];
  fs.mkdirSync(path.join(dir,'opening'),{recursive:true});
  const elapsed=()=>p.evaluate(()=>Math.ceil(performance.now()-window.motionInput.at));
  let prior=null;
  for(const at of [0,80,145,210,280,350,425,500,590,675,750,835,920,1020,1190,1390]){
    const delay=at-await elapsed();
    if(delay>0)await wait(delay);
    const image=await shot(),byMs=await elapsed(),{fan}=await pixels(image);
    const file='opening/'+String(frames.length).padStart(3,'0')+'.jpg';
    fs.writeFileSync(dir+'/'+file,image);
    frames.push({file,byMs,fanDelta:prior?delta(prior,fan):0});
    prior=fan;
  }
  await strip('opening',frames);
  check(frames.filter(f=>f.fanDelta>2).length>=3,'Opening hand appeared in a single jump');
  const settle=2600-await elapsed();
  if(settle>0)await wait(settle);
}

let menu;
async function record(name,x,y,minimum,expected){
  const frames=[],entry={name,frames};
  actions.push(entry);
  function save(jpg,values){
    const file=name+'/'+String(frames.length).padStart(3,'0')+'.jpg';
    fs.writeFileSync(dir+'/'+file,jpg);
    frames.push({file,...values});
  }
  fs.mkdirSync(dir+'/'+name,{recursive:true});
  const first=await shot(),base=await pixels(first);
  save(first,{byMs:null});
  const last=await p.evaluate(()=>window.motionInput.at);
  await tap(x,y,0);
  const input=await p.evaluate(()=>window.motionInput);
  assert.ok(input.at>last&&input.type===(touch?'touch':'mouse'),name+' missed the canvas');
  const sinceTap=()=>p.evaluate(()=>Math.ceil(performance.now()-window.motionInput.at));
  let prior=base,ready=null;
  for(let next=0;next<12500;){
    const delay=next-await sinceTap();
    if(delay>0)await wait(delay);
    const jpg=await shot(),byMs=await sinceTap(),current=await pixels(jpg);
    const visible=menuVisible(menu,current.menu);
    ready=visible?(ready??byMs):null;
    save(jpg,{byMs,menu:visible,boardDelta:delta(current.board,prior.board),
      targetDelta:delta(current.defender,base.defender),digitChangePct:digitChange(current.life,base.life),
      ...(name==='hand'?{rivalStatDelta:delta(current.rivalStats,base.rivalStats)}:{}),
      ...(name==='R-guard'?{orangePercent:cheddar(current.defender)}:{})});
    prior=current;
    if(byMs>=minimum&&ready!==null&&byMs-ready>=710)break;
    next=Math.max(next+175,byMs+35);
  }
  entry.controlsVisibleByMs=ready;
  entry.movingSamples=frames.filter(f=>f.boardDelta>1).length;
  entry.models=[...models];
  await strip(name,frames);
  check(ready!==null,name+' did not return control');
  check(entry.movingSamples>=3,name+' lacked distinct movement across the board');
  check(delta(prior.board,base.board)>2,name+' left the same board');
  // The opposing patty does not move or change strength on Rimelda's play.
  if(name==='hand')check(frames.every(f=>(f.rivalStatDelta??0)<12),'Uninvolved rival stats blinked during the landing');
  if(expected)check(models.has(expected),name+' missing '+expected);
  if(name==='F-attack'){
    entry.damageVisibleByMs=frames.find(f=>f.digitChangePct>3)?.byMs;
    check(frames.at(-1).digitChangePct>3,'No damage on the rival life plate');
    check(entry.damageVisibleByMs>750 && frames.some(f=>f.byMs>0 && f.byMs<entry.damageVisibleByMs && f.boardDelta>1),
      'Rival life digits changed before the wind-up finished');
  }
  if(name==='R-guard'){
    const reveal=frames.filter(f=>f.orangePercent>4);
    entry.defenderVisibleByMs=reveal[0]?.byMs;
    check(cheddar(base.defender)<2&&reveal.length>=2&&frames.at(-1).orangePercent<2,
      'Hidden defender did not appear and leave in order');
  }
  console.log(name,frames.length,'samples,',entry.movingSamples,'changes, controls by',ready,'ms');
}

try{
  const hiddenDelay=Number(process.env.MYTHOS_HIDDEN_DELAY_MS||0);
  if(hiddenDelay>0){
    report.hiddenDelayMs=hiddenDelay;
    await p.route(url=>url.pathname.endsWith('/monsters/cheddar.bytes'),async route=>{
      await wait(hiddenDelay);
      await route.continue();
    });
  }
  await p.addInitScript(()=>{
    window.motionInput={at:-1};
    addEventListener('pointerup',e=>{
      if(e.target.id==='player')window.motionInput={at:performance.now(),type:e.pointerType};
    },true);
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(3000);
  for(const kind of ['hand',...lessons]){
    if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
    const concealed=defender.count;
    models.clear();
    const index=kind==='hand'?0:'FSXR'.indexOf(kind);
    await tap(176,h/2+120);
    await tap(w/2+(index-1.5)*Math.min(372,(w-48)/4),300,kind==='hand'?0:2600);
    if(kind==='hand')await opening();
    if(kind==='hand'){
      await tap(...fusion.cancel);
      menu=(await pixels(await shot())).menu;
      await tap(...controls.rimelda);
      await record('hand',...controls.summon,3400,'rimelda');
    }else{
      if(kind==='F'){
        await tap(...fusion.activate);
        await tap(...fusion.target);
        for(const point of fusion.materials)await tap(...point);
        await record('F-summon',...fusion.confirm,5100,'glacendra');
      }else await record(kind+'-summon',...controls.primary,4900,{S:'torquebull',X:'megalorn',R:'drakhavn'}[kind]);
      if(kind==='F'||kind==='R'){
        // The old pair of actions appeared over the opposing figure's head.
        // These two practice defenders barely move before contact.
        const field=await pixels(await shot());
        await tap(...controls.figure(kind));
        const selected=await pixels(await shot());
        const change=delta(field.rivalHead,selected.rivalHead);
        actions.at(-1).selectionHeadDelta=change;
        check(change<22,kind+' attack selection obscured the defender');
        if(kind==='F')await record('F-attack',...controls.attack(kind),3400);
        else{
          defender.concealed(concealed);
          check(!models.has('cheddar'),'Concealed defender loaded before the attack');
          await record('R-guard',...controls.attack(kind),4900,'cheddar');
          actions.at(-1).defenderRequestedMs=await defender.revealed(concealed);
        }
      }
    }
    await tap(71,41);
    await tap(w/2,h/2+42,1350);
  }
}catch(e){
  errors.push(e.message);
  await p.screenshot({path:dir+'/failure.png',scale:'css',timeout:4000}).catch(()=>{});
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}
if(errors.length){console.error(errors);process.exitCode=1}
else console.log(mode,actions.length,'motion strips saved in',dir);

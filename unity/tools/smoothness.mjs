// node unity/tools/smoothness.mjs [phone|wide|desktop|tablet|webkit] [directory] [URL]
// A fresh browser profile, visible controls and no screenshots during pacing samples.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import {player} from './web-player.mjs';
import {duelControls,watchDefender} from './duel-controls.mjs';

const [mode='wide',dir='build/smoothness-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','wide','desktop','tablet','webkit'].includes(mode),'Use phone, wide, desktop, tablet or webkit');
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const unit=Math.min(width/1170,height/680),w=width/unit,h=height/unit;
const controls=duelControls(width,height);
const defender=await watchDefender(p);
const errors=[],samples=[],feedback=[],stalls=[],assets=[];
const report={
  mode,width,height,touch,url,started:new Date().toISOString(),
  browser:p.context().browser().version(),
  method:{
    fps:'Browser refreshes with WebGL draws on #player per elapsed second. No physical display timing.',
    submissions:'First WebGL draw of each rendering task, including tasks in the same refresh.',
    nextDrawMs:'Pointer release observed in the page to the next submission. It may show the old state.',
    visibleByMs:'Upper bound from pointer release to receipt of a screenshot showing the change, including capture overhead.',
  },
  samples,feedback,stalls,errors,
};
const wait=ms=>p.waitForTimeout(ms);
const check=(condition,message)=>{if(!condition)errors.push(message)};
p.on('pageerror',e=>errors.push(e.message));
p.on('crash',()=>errors.push('Browser page crashed'));
p.on('console',m=>{
  if(m.type()==='error'||/Exception|Missing art|could not load|abort\(|Failed to|Shader error|InvalidOperation|context lost/i.test(m.text()))
    errors.push(m.text().slice(0,300));
});
p.on('response',r=>{
  if(r.status()>=400)errors.push(r.status()+' '+r.url());
  else if(/\/(Build|Mythos)\//.test(r.url()))assets.push(new URL(r.url()).pathname);
});
p.on('requestfailed',r=>{
  if(r.failure()?.errorText!=='net::ERR_ABORTED')errors.push(r.failure()?.errorText+' '+r.url());
});

function observe(){
  const probe=window.frameProbe={draws:[],refreshes:[],inputs:[]};
  let drawing=false,dirty=false;
  const endTask=()=>{drawing=false};
  const gl=WebGL2RenderingContext.prototype;
  for(const key of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements']){
    const draw=gl[key];
    gl[key]=function(){
      if(!drawing&&this.canvas.id==='player'){
        drawing=dirty=true;
        probe.draws.push(performance.now());
        queueMicrotask(endTask);
      }
      return draw.apply(this,arguments);
    };
  }
  function tick(t){
    if(dirty)probe.refreshes.push(t);
    dirty=false;
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  addEventListener('pointerup',e=>{
    if(e.target.id==='player')probe.inputs.push({at:performance.now(),type:e.pointerType});
  },true);
  addEventListener('webglcontextlost',()=>{probe.lost=true},true);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)probe.hidden=true});
}

const round=n=>Math.round(n*10)/10;
function stats(times){
  const gaps=times.slice(1).map((t,i)=>round(t-times[i])).sort((a,b)=>a-b);
  const percentile=q=>gaps.length?round(gaps[Math.ceil(gaps.length*q)-1]):null;
  const mid=Math.floor(gaps.length/2);
  const medianMs=!gaps.length?null:gaps.length%2?gaps[mid]:round((gaps[mid-1]+gaps[mid])/2);
  return {frames:times.length,medianMs,p95Ms:percentile(.95),p99Ms:percentile(.99),
    worstMs:percentile(1),over50ms:gaps.filter(t=>t>50).length,over100ms:gaps.filter(t=>t>100).length};
}
async function tap(x,y){
  if(touch)await p.touchscreen.tap(x*unit,y*unit);
  else await p.mouse.click(x*unit,y*unit,{delay:105});
}
async function measure(name,kind,commands=[],tail=4200){
  const start=await p.evaluate(()=>performance.now());
  for(const [,x,y,delay=0] of commands){
    await tap(x,y);
    if(delay)await wait(delay);
  }
  await wait(tail);
  const {end,refreshes,draws,inputs,lost,hidden,requests}=await p.evaluate(from=>{
    const s=window.frameProbe;
    return {end:performance.now(),refreshes:s.refreshes.filter(t=>t>=from),draws:s.draws.filter(t=>t>=from),
      requests:performance.getEntriesByType('resource').filter(r=>r.responseEnd>=from&&r.name.includes('/Mythos/'))
        .map(r=>({asset:new URL(r.name).pathname.split('/Mythos/').pop(),byMs:Math.round(r.responseEnd-from)})),
      inputs:s.inputs.filter(e=>e.at>=from),lost:s.lost,hidden:s.hidden};
  },start);
  const span=end-start,fps=round(1000*refreshes.length/span);
  const row={name,kind,startMs:Math.round(start),durationMs:Math.round(span),fps,...stats(refreshes),submissions:stats(draws),requests,gaps:[]};
  samples.push(row);
  row.inputs=inputs.map(({at,type},i)=>{
    const next=draws.find(t=>t>=at);
    return {action:commands[i]?.[0],type,atMs:Math.round(at-start),nextDrawMs:next==null?null:Math.ceil(next-at)};
  });
  const boundaries=[start,...refreshes,end];
  for(let i=1;i<boundaries.length;i++){
    const gapMs=round(boundaries[i]-boundaries[i-1]);
    if(gapMs>40)row.gaps.push({atMs:Math.round(boundaries[i-1]-start),gapMs});
    if(gapMs>100)stalls.push({name,atMs:Math.round(boundaries[i-1]-start),gapMs});
  }
  console.log(name,fps+' fps',row.p95Ms+' ms p95',row.worstMs+' ms worst',row.over100ms+' over 100 ms');
  check(inputs.length===commands.length,name+' missed a pointer release');
  check(row.inputs.every(e=>e.nextDrawMs!==null&&e.type===(touch?'touch':'mouse')),name+' missing input or draw');
  assert.ok(!lost&&!hidden,'WebGL context lost or page hidden');
  assert.ok(row.frames>2,name+' stopped drawing');
  // CI can also run against a software renderer. Only apply the local hardware budget when requested.
  if(kind==='animation' && process.env.MYTHOS_FRAME_BUDGET){
    const budget=Number(process.env.MYTHOS_FRAME_BUDGET);
    check(budget>0 && row.p95Ms<=budget,name+' p95 exceeded '+budget+' ms');
    check(!row.gaps.some(g=>g.gapMs>100),name+' stalled for more than 100 ms including input and the final frame');
  }
}

const snapshot=async name=>{
  const png=await p.screenshot({scale:'css',path:dir+'/'+name+'.png'});
  await wait(200);
  return png;
};
function area(left,top,right,bottom){
  const [x,y,r,b]=[left,top,right,bottom].map(n=>Math.round(n*unit));
  return {x,y,width:r-x,height:b-y};
}
async function pixels(png,clip){
  const image=sharp(png);
  if(clip)image.extract({left:clip.x,top:clip.y,width:clip.width,height:clip.height});
  return image.resize(80,56,{fit:'fill'}).removeAlpha().raw().toBuffer();
}
const difference=(a,b)=>a.reduce((sum,n,i)=>sum+Math.abs(n-b[i]),0)/a.length;
// Check a static patch away from the pointer. Capture overhead belongs only to this separate test.
async function visible(action,x,y,clip,reference,restore=false){
  const count=await p.evaluate(()=>window.frameProbe.inputs.length);
  await tap(x,y);
  let elapsed,delta;
  do{
    const png=await p.screenshot({clip,scale:'css',timeout:5000});
    elapsed=await p.evaluate(index=>performance.now()-window.frameProbe.inputs[index]?.at,count);
    assert.ok(Number.isFinite(elapsed),action+' did not reach the canvas');
    delta=difference(reference,await pixels(png));
    if(restore?delta<4:delta>10){
      feedback.push({action,visibleByMs:Math.ceil(elapsed),meanPixelChange:round(delta)});
      await wait(240);
      return;
    }
  }while(elapsed<2000);
  throw new Error(action+' did not visibly '+(restore?'restore':'change')+' the control');
}

try{
  await p.addInitScript(observe);
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  const splashHiddenByMs=await p.evaluate(()=>Math.ceil(performance.now()));
  report.build=assets.filter(path=>path.includes('/Build/'));
  await measure('lobby warmup','warmup',[],2600);
  // WebKit can hide the splash while the canvas still has its default 300 × 150 dimensions.
  report.startup=await p.evaluate(splashHiddenByMs=>{
    const canvas=document.querySelector('#player'),gl=canvas.getContext('webgl2');
    const debug=gl.getExtension('WEBGL_debug_renderer_info');
    return {splashHiddenByMs,firstDrawMs:Math.ceil(window.frameProbe.draws[0]),
      width:gl.drawingBufferWidth,height:gl.drawingBufferHeight,dpr:devicePixelRatio,
      renderer:debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)};
  },splashHiddenByMs);
  assert.ok(report.startup.width>300 && report.startup.height>150,'Unity never sized the player');
  await measure('lobby','steady');
  const home=await snapshot('lobby');
  await measure('open decks','transition',[['your deck',169,58]],1800);
  const card=area(w/2-49,h-212,w/2+49,h-99);
  const original=await pixels(await snapshot('decks'),card);
  const step=Math.min((w-216)/(w>=1340?7:9),w>=1340?166:137);
  await measure('deck carousel','interaction',[1,1,1,-1,-1].map(d=>[d>0?'next':'previous',w/2+d*step,h-135,520]),800);
  check(difference(original,await pixels(await snapshot('preview'),card))>10,'Card fan did not advance');
  await visible('previous deck settled',61,h-140,card,original,true);
  await measure('open F practice','transition',[
    ['back',71,41,680],['practice',176,h/2+120,540],['F',w/2-1.5*Math.min(372,(w-48)/4),300],
  ],2300);
  const fusion=controls.fusion();
  const first=['first material',...fusion.materials[0],405];
  await measure('choose F materials','interaction',[
    ['activate',...fusion.activate,620],['choose result',...fusion.target,540],first,['undo',...first.slice(1)],
  ],400);
  // Follow the first material in the actual hand. Include its highlight and check.
  const selection=area(first[1]-37,h-128,first[1]+37,h-8);
  const empty=await pixels(await snapshot('materials'),selection);
  await visible('select material',first[1],first[2],selection,empty);
  await visible('undo material',first[1],first[2],selection,empty,true);
  await measure('review F summon','interaction',[first,['second material',...fusion.materials[1]]],520);
  const review=await snapshot('review');
  await measure('F summon','animation',[['confirm',...fusion.confirm]],8050);
  const summoned=await snapshot('summoned');
  check(difference(await pixels(review),await pixels(summoned))>10,'Summon did not leave the material picker');
  check(assets.some(path=>path.endsWith('/monsters/glacendra.bytes')),'Chosen dragon was not loaded');
  await measure('prepare attack','interaction',[['inspect dragon',...controls.figure('F')]],510);
  const forecast=await snapshot('forecast');
  // Only the contextual button and its immediate surroundings should change.
  const [ax,ay]=controls.attack('F'),attack=area(ax-47,ay-20,ax+47,ay+20);
  check(difference(await pixels(forecast,attack),await pixels(summoned,attack))>14,'Attack control did not open');
  await measure('attack and fall','animation',[['attack',ax,ay]],4450);
  const after=await snapshot('after-attack');
  const rivalLife=area(w-139,45,w-39,84);
  check(difference(await pixels(summoned,rivalLife),await pixels(after,rivalLife))>3,'The hit did not change rival LP');
  await measure('leave practice','transition',[['menu',71,41,550],['leave',w/2,h/2+42]],1050);
  await measure('choose hand card','interaction',[
    ['practice',176,h/2+120,570],['Dragon',w/2-1.5*Math.min(372,(w-48)/4),300,2050],
    ['close',...fusion.cancel,480],['Rimelda',...controls.rimelda],
  ],560);
  const start=assets.length;
  await measure('hand to field','animation',[['summon',...controls.summon]],4520);
  check(assets.slice(start).some(path=>path.endsWith('/monsters/rimelda.bytes')),'No normal summon in pacing run');
  await snapshot('played');
  await measure('close hand lesson','transition',[['menu',71,41,550],['leave',w/2,h/2+42]],1050);
  // Measure the other three ceremonies and a concealed defender without recording frames.
  // Their material counts and movement paths differ, so a fusion alone cannot cover them.
  for(const [i,slug] of ['torquebull','megalorn','drakhavn'].entries()){
    const concealed=defender.count;
    const kind='SXR'[i],before=assets.length;
    await measure('open '+kind+' practice','transition',[
      ['practice',176,h/2+120,560],[kind,w/2+(i-.5)*Math.min(372,(w-48)/4),300],
    ],2550);
    await measure(kind+' summon','animation',[['confirm',...controls.primary]],kind==='R'?9380:8350);
    check(assets.slice(before).some(path=>path.endsWith('/monsters/'+slug+'.bytes')),kind+' summon did not load '+slug);
    await snapshot(kind+'-summoned');
    if(kind==='R'){
      await measure('select guarded target','interaction',[['inspect',...controls.figure('R')]],540);
      const hidden=assets.length;
      defender.concealed(concealed);
      check(!assets.slice(before).some(path=>path.endsWith('/monsters/cheddar.bytes')),'Loaded a face-down defender before the attack');
      await measure('reveal and defend','animation',[['attack',...controls.attack('R')]],6450);
      report.defenderRequestedMs=await defender.revealed(concealed);
      check(assets.slice(hidden).some(path=>path.endsWith('/monsters/cheddar.bytes')),'No concealed defender revealed');
      await snapshot('after-guard');
    }
    await measure('leave '+kind+' lesson','transition',[['menu',71,41,540],['leave',w/2,h/2+42]],1300);
  }
  await measure('load island','transition',[['story',176,h/2+41,1900],['enter',.06*w+Math.min(594,.48*w)/2,h/2+180]],1700);
  await measure('island at rest','steady');
  // Frostwatch is over eight seconds away at walking speed. Follow the entire sample on foot.
  await measure('plot route','transition',[
    ['map',w-206,48,1100],['sights',w-350,46,450],['Frostwatch',w/2+Math.min(w/2-109,h*.65),h*.196,400],
    ['follow',w-206,48],
  ],1250);
  const terrain=area(w*.24,h*.23,w*.76,h*.73);
  const departure=await pixels(await snapshot('walk-start'),terrain);
  await measure('island walk','steady',[],5000);
  check(difference(departure,await pixels(await snapshot('walk-end'),terrain))>10,'Island view did not move');
  await measure('save island','transition',[['exit',w-80,47]],1050);
  await measure('open duel','transition',[['duel',189,h/2-132]],3900);
  await measure('duel','steady');
  const duel=await snapshot('duel');
  check(difference(await pixels(home),await pixels(duel))>20,'Duel did not open');
  const panel=area(34,100,336,350),closed=await pixels(duel,panel);
  // The random hand may offer immediate actions. Both routes replace Menu.
  const menu=area(24,22,120,64),unselected=await pixels(duel,menu);
  await visible('inspect hand',w/2,h-43,menu,unselected);
  const selectionShot=await snapshot('hand-selection');
  if(difference(await pixels(selectionShot,panel),closed)<=10)
    await visible('read card details',...controls.details,panel,closed);
  check(difference(await pixels(await snapshot('inspect'),panel),closed)>10,'Card details did not open');
  await visible('close inspector',...controls.close,panel,closed,true);
  check(difference(await pixels(await snapshot('dismissed'),menu),unselected)<4,'Menu did not return');
}catch(error){
  errors.push(error.message);
  await p.screenshot({path:dir+'/failure.png',scale:'css',timeout:4000}).catch(()=>{});
}finally{
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
  await close();
}
if(stalls.length)console.warn('Frame gaps over 100 ms',stalls);
if(errors.length){console.error(errors);process.exitCode=1}
else console.log(mode,'finished',samples.length,'pacing samples',feedback);

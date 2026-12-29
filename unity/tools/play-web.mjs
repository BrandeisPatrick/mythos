// Exercise the real WebAssembly player with touch or mouse, and verify that its models arrive.
import fs from 'node:fs';
import { player } from './web-player.mjs';
import assert from 'node:assert/strict';

const [mode='wide',prefix='build/player',address] = process.argv.slice(2);
const dir=prefix+'-'+mode;
fs.mkdirSync(dir,{recursive:true});
fs.writeFileSync(dir+'/console.log','');
const {p,url,width,height,touch,close}=await player(mode,address);
try {
  if(process.env.MYTHOS_TIMING)await p.addInitScript(()=>{
    // Sample actual drawing frames. Empty browser refreshes do not count.
    const times=window.drawnFrames=[];
    const audio=window.playedEffects=[];
    const play=AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start=function(...args) {
      const result=play.apply(this,args);
      if(this.buffer?.duration>0 && this.buffer.getChannelData(0).some(t=>Math.abs(t)>.001))
        audio.push({length:this.buffer.duration,state:this.context.state});
      return result;
    };
    let seen=false;
    const proto=WebGL2RenderingContext.prototype;
    for(const key of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){
      const original=proto[key];
      if(typeof original!=='function')continue;
      proto[key]=function(...args){seen=true;return original.apply(this,args);};
    }
    function tick(t){
      if(seen)times.push(t);
      seen=false;
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
  const timed=async name=>{
    if(!process.env.MYTHOS_TIMING)return;
    const reading=await p.evaluate(async()=>{
      window.drawnFrames.length=0;
      await new Promise(done=>setTimeout(done,4000));
      const a=window.drawnFrames,dt=a.slice(1).map((x,i)=>x-a[i]).sort((a,b)=>a-b);
      return {draws:a.length,fps:+(1000*dt.length/(a.at(-1)-a[0])).toFixed(1),p95ms:Math.round(dt[Math.floor(dt.length*.95)])};
    });
    console.log(name,reading);
    fs.writeFileSync(dir+'/'+name+'-timings.json',JSON.stringify(reading));
    assert.ok(reading.draws>5,'Player stopped drawing '+name);
  };
  const errors=[],loads=[];
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{
    const line=m.text();if(/Exception|NullReference|Missing art |could not load|not supported|InvalidOperation|abort\(|Failed to|Shader error/i.test(line)) errors.push(line.slice(0,300));
    fs.appendFileSync(dir+'/console.log',line+'\n');
  });
  p.on('response',r=>{if(r.status()>=400) errors.push(r.status()+' '+r.url()); if(r.url().includes('/Mythos/')) loads.push(r.url());});
  const shot=async(name,delay=1000)=>{await p.waitForTimeout(delay); await p.screenshot({path:dir+'/'+name+'.png'});console.log(name,loads.length,errors.slice(0,2))};
  const click=async(x,y)=>{
    if(touch)await p.touchscreen.tap(width*x,height*y);
    else {await p.mouse.move(width*x,height*y);await p.mouse.down();await p.waitForTimeout(160);await p.mouse.up();}
    await p.waitForTimeout(600);
  };
  await p.goto(url,{timeout:120000});
  if(process.env.MYTHOS_ALBUM){
    const fonts=await p.evaluate(async()=>{
      await document.fonts.ready;
      return Array.from(document.fonts).filter(f=>f.status==='loaded').map(f=>f.family);
    });
    assert.ok(fonts.includes('Asap') && fonts.includes('AlegreyaSC'),'Missing loading-screen fonts');
    await shot('launch',0);
  }
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  await shot('home',4200);
  const unit=Math.min(width/1170,height/680), y=1-164*unit/height;
  const X=width/unit, Y=height/unit;
  const at=(x,y)=>click(x/X,y/Y);
  const lessons=process.env.MYTHOS_PRACTICE || '';
  if(process.env.MYTHOS_ALBUM){
    const detail=key=>loads.some(url=>url.includes('/detail/'+key));
    assert.ok(detail('ace_dragon') && detail('lit_dragon'),'Cover art did not load');
    await at(X*.045+56,Y-74);
    await shot('album');
    await at(24+(X-48)/16,192);
    await shot('painting',1250);
    assert.ok(detail('cards/'),'Missing original card art');
    for(let i=0;i<9;i++) await at(X-94,Y-54);
    await shot('painting-spell',1250);
    assert.ok(detail('spells/'),'Missing spell painting');
    await at(71,45);
    await at(71,45);
    await shot('album-back',800);
  }
  if(process.env.MYTHOS_LEARN){
    await at(X*.045+545,50);
    await at(225,55);
    await shot('learn-bond',1700);
    await at(219,384);
    await at(X/2-98,Y/2-43);
    await at(X/2-196,Y/2-43);
    await at(X/2,Y/2-43);
    await shot('learn-materials',450);
    const start=loads.length;
    await at(X/2+359,Y/2+245);
    await shot('learn-attack',3600);
    assert.ok(loads.slice(start).some(u=>u.includes('/glacendra.bytes')),'Lesson did not summon the chosen dragon');
    await click(.5,.55);
    await shot('learn-forecast',400);
    await at(195,385);
    await shot('learn-result',3650);
    await at(X*.045+120,Y-94);
    await shot('learn-home',750);
  }
  const summons=['F','S','X','R'];
  const monsters=[];
  for(const letter of lessons) {
    const id=summons.indexOf(letter);
    assert.ok(id>=0);
    await at(X*.045+520,50);
    await shot(letter+'-choose',300);
    const pitch=Math.min(322,(X-56)/4);
    await at(X/2+(id-1.5)*pitch,300);
    await shot(letter+'-card',2300);
    const drawer=Math.min(440,X*.374);
    if(letter==='F'){
      await at(18+drawer*.5,385);
      await shot('F-extra',400);
      const target=()=>at(X*.5-98,Y*.5-43);
      const first=()=>at(X*.5-196,Y*.5-43);
      await target();
      await shot('F-materials',300);
      await at(X/2-423,Y/2+242);
      await shot('F-back',350);
      await target();
      await first();
      await shot('F-selected',250);
      await first();
      await shot('F-cleared',300);
      await first();
      await at(X*.5,Y*.5-43);
      await shot('F-review',250);
    }
    const start=loads.length;
    if(letter==='F') await at(X/2+359,Y/2+245);
    else await at(18+drawer*.5,385);
    await shot(letter+'-summon',605);
    await shot(letter+'-result',3400);
    monsters.push([letter,loads.slice(start).filter(f=>f.includes('/monsters/'))]);
    if(process.env.MYTHOS_COMBAT?.includes(letter)) {
      await click(letter==='R'?.384:.50,.548);
      await shot(letter+'-attack-menu',250);
      const x=(18+drawer*.5)*unit, h=385*unit;
      const beforeHit=loads.length;
      if(touch) await p.touchscreen.tap(x,h);
      else await p.mouse.click(x,h,{delay:125});
      await shot(letter+'-attack',260);
      if(letter==='R'){
        await shot('R-reveal',430);
        await shot('R-guard',270);
        assert.ok(loads.slice(beforeHit).some(url=>url.includes('/monsters/')),'The hidden defender did not appear');
      }
      await shot(letter+'-contact',170);
      await shot(letter+'-damage',260);
      await shot(letter+'-outcome',letter==='R'?2280:1510);
    }
    await at(71,41);
    await at(X/2,Y/2+42);
    await shot(letter+'-end',500);
  }
  if(lessons)console.log('Streamed after confirmation',monsters);
  const story=process.env.MYTHOS_STORY;
  if(story) {
    const launch=()=>click(.045+288*unit/width,49*unit/height);
    const map=()=>click(1-206*unit/width,48*unit/height);
    await launch();
    await shot('intro',1350);
    await click(.06+Math.min(594*unit/width,.48)*.5,.5+180*unit/height);
    await shot('follow',1750);
    await timed('shore');
    await click(1-338*unit/width,49*unit/height);
    await shot('close');
    await click(1-338*unit/width,49*unit/height);
    await map();
    await shot('island');
    if(process.env.MYTHOS_SIGHTS){
      await at(X-350,46);
      await shot('sights',500);
      if(story==='sights'){
        await at(X/2+Y*.095,Y-39);
        await shot('sights-route',330);
      }
      await at(X-350,46);
    }
    if(story==='night') {
      await shot('sunset',56000);
      await shot('day2',22500);
    }
    await map();
    if(story==='encounter') {
      const start=loads.length;
      const target=[.5-2.75*height/(15.7*width),.689];
      if(touch)await p.touchscreen.tap(target[0]*width,target[1]*height);
      else await p.mouse.click(target[0]*width,target[1]*height,{delay:80});
      for(let n=0;n<8;n++)await shot('step-'+n,54);
      await shot('challenge',1100);
      await at(X/2+220,Y-65);
      await shot('first-duel',3100);
      assert.ok(loads.slice(start).some(u=>u.includes('/grounds/')),'Could not approach the Ember Peak duelist');
      await at(71,41);
      await at(X/2,Y/2+42);
    } else {
      await click(.611,.44);
      await shot('walk',1450);
      await click(1-80*unit/width,47*unit/height);
    }
    await shot('left');
    await p.reload({timeout:120000});
    await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
    await p.waitForTimeout(1600);
    const saved=loads.length;
    await launch();
    await shot('restored',2600);
    if(story==='encounter') {
      assert.ok(loads.slice(saved).some(u=>u.includes('/grounds/')),'Story duel did not resume after reloading');
      await at(71,41);
      await at(X/2,Y/2+42);
    } else await click(1-80*unit/width,47*unit/height);
    await shot('returned');
  }
  const start=loads.length;
  await click(.215,y);
  await shot('field',3900);
  await timed('duel');
  assert.ok(loads.slice(start).some(x=>x.includes('/grounds/')), 'Duel did not load');
  await click(.5,1-65*unit/height);
  await shot('inspect');
  await click((Math.min(440,width/unit*.374)-42)*unit/width,60*unit/height);
  await shot('after');
  if(process.env.MYTHOS_TIMING){
    const audio=await p.evaluate(()=>window.playedEffects);
    const graphics=await p.evaluate(()=>{
      const canvas=document.getElementById('player'),gl=canvas.getContext('webgl2');
      return {width:canvas.width,height:canvas.height,samples:gl?.getParameter(gl.SAMPLES),antialias:gl?.getContextAttributes()?.antialias};
    });
    console.log('WebGL',graphics);
    fs.writeFileSync(dir+'/resources.json',JSON.stringify({graphics,loads},null,2));
    fs.writeFileSync(dir+'/audio.json',JSON.stringify(audio));
    console.log('Audio buffers played',audio.length);
    assert.ok(audio.some(x=>x.state==='running'),'No audible effect started');
  }
  assert.equal(errors.length,0,JSON.stringify(errors.slice(0,4)));
  for(const [letter,models] of monsters)assert.ok(models.length,letter+' summon did not bring a monster to the field');
}finally{await close();}

// Exercise the real WebAssembly player with touch or mouse, and verify that its models arrive.
import fs from 'node:fs';
import sharp from 'sharp';
import { distance, player } from './web-player.mjs';
import { duelControls, watchDefender } from './duel-controls.mjs';
import assert from 'node:assert/strict';

const [mode='wide',prefix='build/player',address] = process.argv.slice(2);
const dir=prefix+'-'+mode;
fs.mkdirSync(dir,{recursive:true});
fs.writeFileSync(dir+'/console.log','');
const {p,url,width,height,touch,close}=await player(mode,address);
try {
  const defender=await watchDefender(p);
  if(process.env.MYTHOS_TIMING)await p.addInitScript(()=>{
    // Sample actual drawing frames. Empty browser refreshes do not count.
    const times=window.drawnFrames=[];
    const audio=window.playedEffects=[];
    const play=AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start=function(...args) {
      const result=play.apply(this,args);
      if(this.buffer?.duration>0 && this.buffer.getChannelData(0).some(t=>Math.abs(t)>.001))
        audio.push({at:performance.now(),length:this.buffer.duration,state:this.context.state});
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
  const revisions=new Set();
  p.on('response',r=>{
    const url=new URL(r.url());
    if(r.status()>=400)errors.push(r.status()+' '+r.url());
    if(!url.pathname.includes('/StreamingAssets/Mythos/'))return;
    loads.push(url.pathname);
    revisions.add(url.searchParams.get('v'));
  });
  const shot=async(name,delay=1000)=>{
    await p.waitForTimeout(delay);
    const frame=await p.screenshot({path:dir+'/'+name+'.png'});
    console.log(name,loads.length,errors.slice(0,2));
    return frame;
  };
  const click=async(x,y)=>{
    if(touch)await p.touchscreen.tap(width*x,height*y);
    else {await p.mouse.move(width*x,height*y);await p.mouse.down();await p.waitForTimeout(160);await p.mouse.up();}
    await p.waitForTimeout(600);
  };
  const addressToPlay=new URL(url);
  if(process.env.MYTHOS_TIMING)addressToPlay.searchParams.set('sound','1');
  await p.goto(addressToPlay.href,{timeout:120000});
  if(process.env.MYTHOS_ALBUM){
    const fonts=await p.evaluate(async()=>{
      await document.fonts.ready;
      return Array.from(document.fonts).filter(f=>f.status==='loaded').map(f=>f.family);
    });
    assert.ok(fonts.includes('Asap') && fonts.includes('AlegreyaSC'),'Missing loading-screen fonts');
    await shot('launch',0);
  }
  await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
  if(process.env.MYTHOS_TIMING)await p.evaluate(()=>{
    // Keep the named Unity requests separate from actual playing buffers.
    // Waiting for a decode can move the second clock past the first one.
    const bus=window.mythosEffects,play=bus.play;
    window.requestedEffects=[];
    bus.play=function(name,...options){
      window.requestedEffects.push({at:performance.now(),name});
      return play.call(this,name,...options);
    };
  });
  await shot('home',4200);
  const unit=Math.min(width/1170,height/680);
  const X=width/unit, Y=height/unit;
  const controls=duelControls(width,height);
  const at=(x,y)=>click(x/X,y/Y);
  const practice=()=>at(176,Y*.5+120);
  const fusion=controls.fusion();
  const target=()=>at(...fusion.target);
  const first=()=>at(...fusion.materials[0]);
  const second=()=>at(...fusion.materials[1]);
  const confirm=()=>at(...fusion.confirm);
  const lessons=process.env.MYTHOS_PRACTICE || '';
  const ace={F:'glacendra',S:'torquebull',X:'megalorn',R:'drakhavn'};
  async function checkSummon(letter,start,before,after){
    // F loads the chosen model while the player picks materials. Check the visible result too.
    const model='/monsters/'+ace[letter]+'.bytes';
    assert.ok(loads.slice(start).some(url=>url.endsWith(model)),letter+' did not load '+model);
    assert.ok(await distance(dir+'/'+before+'.png',dir+'/'+after+'.png')>8,letter+' did not leave the picker');
  }
  if(process.env.MYTHOS_ALBUM){
    const detail=key=>loads.some(url=>url.includes('/detail/'+key));
    assert.ok(detail('lobby/dragon'),'Cover art did not load');
    await at(X-257,43);
    await shot('album');
    assert.ok(detail('lit_dragon'),'Album background did not load');
    await at(26+(X-52)/14,196);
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
    await practice();
    await at(225,55);
    await shot('learn-bond',1700);
    // The guided lesson keeps its instruction panel open.
    await at(...controls.primary);
    const start=loads.length;
    await target();
    await first();
    await second();
    await shot('learn-materials',450);
    await confirm();
    await shot('learn-attack',7800);
    await checkSummon('F',start,'learn-materials','learn-attack');
    await click(.5,.55);
    await shot('learn-forecast',400);
    await at(...controls.primary);
    await shot('learn-result',4850);
    await at(X*.061+Math.min(572,X*.433)*.79,Y*.5+181);
    await shot('learn-home',750);
  }
  const summons=['F','S','X','R'];
  const monsters=[];
  for(const letter of lessons) {
    const concealed=defender.count;
    const id=summons.indexOf(letter);
    assert.ok(id>=0);
    await practice();
    await shot(letter+'-choose',300);
    const pitch=Math.min(372,(X-48)/4);
    await at(X/2+(id-1.5)*pitch,300);
    await shot(letter+'-card',2300);
    const start=loads.length;
    if(letter==='F'){
      await at(...fusion.activate);
      const extra=await shot('F-extra',400);
      await target();
      const materials=await shot('F-materials',300);
      assert.ok(await distance(extra,materials)>3,'The Extra Deck did not open material selection');
      await at(...fusion.back);
      assert.ok(await distance(extra,await shot('F-back',350))<7,'Changing the result did not restore the picker');
      await target();
      await first();
      const selected=await shot('F-selected',250);
      assert.ok(await distance(materials,selected)>.3,'Selecting the hand material gave no feedback');
      // The locked confirmation must not spend the card or close the plan.
      await confirm();
      assert.ok(await distance(selected,await shot('F-incomplete',250))<5,'An incomplete payment closed the picker');
      await first();
      assert.ok(await distance(materials,await shot('F-cleared',300))<6,'Could not undo the hand material');
      await first();
      await second();
      assert.ok(await distance(materials,await shot('F-review',250))>1,'No feedback on the completed payment');
    }
    if(letter==='F') await confirm();
    else await at(...controls.primary);
    await shot(letter+'-summon',letter==='F'||letter==='R'?1890:1490);
    await shot(letter+'-result',letter==='R'?6500:5950);
    await checkSummon(letter,start,letter==='F'?'F-review':letter+'-card',letter+'-result');
    monsters.push([letter,loads.slice(start).filter(f=>f.includes('/monsters/'))]);
    if(process.env.MYTHOS_COMBAT?.includes(letter)) {
      await at(...controls.figure(letter));
      await shot(letter+'-attack-menu',250);
      const [x,y]=controls.attack(letter).map(v=>v*unit);
      const beforeHit=loads.length;
      if(letter==='R')defender.concealed(concealed);
      if(letter==='R')assert.ok(!loads.slice(start).some(url=>url.endsWith('/monsters/cheddar.bytes')),
        'The concealed defender was requested before revealing it');
      if(touch) await p.touchscreen.tap(x,y);
      else await p.mouse.click(x,y,{delay:125});
      // Time capture from the observed pointer release. Screenshots take time
      // too, so chaining fixed delays drifts beyond the contact frame.
      const strikeAt=await p.evaluate(()=>window.lastDuelRelease);
      const impactIndex=letter==='R'?3:2;
      assert.ok(await p.evaluate(t=>Number.isFinite(t) && t<=performance.now() && performance.now()-t<2000,strikeAt),
        'The combat clock must start on pointer release in this page');
      const by=async(name,ms)=>shot(letter+'-'+name,Math.max(0,ms-await p.evaluate(t=>performance.now()-t,strikeAt)));
      await by('attack',260);
      if(letter==='R'){
        await by('reveal',605);
        await by('guard',1570);
        console.log('Defender request (ms after release)',await defender.revealed(concealed));
        assert.ok(loads.slice(beforeHit).some(url=>url.endsWith('/monsters/cheddar.bytes')),'The hidden defender did not appear');
      }
      if(process.env.MYTHOS_TIMING){
        // Both moves have wind-up, launch and impact. The concealed target
        // adds its own flip first, before the attacker starts winding up.
        await p.waitForFunction(({start,index})=>window.playedEffects.filter(x=>x.state==='running' && x.at>=start).length>index,
          {start:strikeAt,index:impactIndex},{timeout:5400});
        await shot(letter+'-contact',0);
      }else await by('contact',letter==='R'?2880:1120);
      await shot(letter+'-damage',325);
      await shot(letter+'-outcome',2360);
      if(process.env.MYTHOS_TIMING){
        const cues=await p.evaluate(start=>window.playedEffects.filter(x=>x.at>=start)
          .map(x=>({...x,elapsedMs:Math.round(x.at-start)})),strikeAt);
        fs.writeFileSync(dir+'/'+letter+'-impact-audio.json',JSON.stringify(cues,null,2));
        const earliest=letter==='R'?2100:780;
        const combat=cues.filter(c=>c.state==='running');
        assert.ok(combat.length>impactIndex && combat[impactIndex].elapsedMs>=earliest,letter+' hit had no audible cue after windup');
        const requested=await p.evaluate(start=>window.requestedEffects.filter(x=>x.at>=start)
          .map(x=>({name:x.name,elapsedMs:Math.round(x.at-start)})),strikeAt);
        fs.writeFileSync(dir+'/'+letter+'-impact-requests.json',JSON.stringify(requested,null,2));
        const expected={F:['wind','swing','break_ice'],R:['latch','loose','ice_shot']}[letter];
        if(expected)assert.deepEqual(requested.slice(impactIndex-2,impactIndex+1).map(c=>c.name),
          expected,letter+' must retain its own preparation, release and impact sounds');
        if(expected){
          const scatter=requested.filter(c=>c.name==='scatter');
          assert.equal(scatter.length,1,letter+' must play one breakup cue');
          const delay=scatter[0].elapsedMs-requested[impactIndex].elapsedMs;
          // Patty and Cheddar both have a 1.867 second authored defeat clip.
          assert.ok(delay>920 && delay<1260,letter+' breakup came '+delay+' ms after contact');
        }
        const windup=combat[impactIndex-1].elapsedMs-combat[impactIndex-2].elapsedMs;
        assert.ok(windup>340 && windup<1500,letter+' wind-up and launch cues were '+windup+' ms apart');
        const separation=combat[impactIndex].elapsedMs-combat[impactIndex-1].elapsedMs;
        assert.ok(separation>60 && separation<450,letter+' launch and contact cues were '+separation+' ms apart');
        console.log(letter+' impact cue times (ms)',cues.map(c=>c.elapsedMs));
      }
    }
    await at(71,41);
    await at(X/2,Y/2+42);
    await shot(letter+'-end',500);
  }
  if(lessons)console.log('Streamed during selection and play',monsters);
  const story=process.env.MYTHOS_STORY;
  if(story) {
    // The slate, turquoise rim and blades must survive a reload. A successful
    // request for a prop alone does not establish where the fight is taking place.
    async function checkStation(start,frame) {
      const requests=loads.slice(start);
      assert.ok(!requests.some(u=>u.includes('/grounds/')),'Story switched to the regular arena');
      assert.ok(requests.some(u=>u.includes('/graves/')),'Missing graveyard in the Story duel');
      const pixels=await sharp(frame).resize(1000,580,{fit:'fill'}).extract({left:460,top:196,width:80,height:95})
        .removeAlpha().raw().toBuffer();
      let cyan=0,ink=0,steel=0;
      for(let i=0;i<pixels.length;i+=3) {
        const r=pixels[i],g=pixels[i+1],b=pixels[i+2];
        if(b>145 && g>134 && g-r>35 && b-r>33)cyan++;
        if(r<55 && g<83 && b<119 && b-r>17)ink++;
        if(r>162 && g>182 && b>186)steel++;
      }
      console.log('Street medallion',{cyan,ink,steel});
      assert.ok(cyan>62 && ink>1000 && steel>50,'Missing marked duel station');
    }
    const launch=()=>at(176,Y*.5+41);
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
    if(story==='encounter') {
      const start=loads.length;
      await at(X/2-Math.min(X/2-109,Y*.65),Y*.56);
      await shot('station-route',620);
      await shot('mid-route',4400);
      const frame=await shot('challenge',10800);
      const portion=async image=>sharp(image).resize(width,height,{fit:'fill'}).extract({
        left:Math.round(width/2-148*unit),top:Math.round(height-100*unit),
        width:Math.round(296*unit),height:Math.round(70*unit)
      }).png().toBuffer();
      await at(X/2+212,Y-65);
      const second=await shot('invited',330);
      assert.ok(await distance(await portion(frame),await portion(second))>2,'Rival did not change at the station');
      await at(X/2+447,Y-65);
      await checkStation(start,await shot('first-duel',4100));
      await at(71,41);
      await at(X/2,Y/2+42);
    } else {
      await map();
      await p.keyboard.down('ArrowRight');
      await p.waitForTimeout(670);
      await p.keyboard.up('ArrowRight');
      await shot('walk',780);
      await click(1-80*unit/width,47*unit/height);
    }
    await shot('left');
    await p.reload({timeout:120000});
    await p.waitForFunction(()=>document.getElementById('splash')?.hidden,null,{timeout:150000});
    await p.waitForTimeout(1600);
    const saved=loads.length;
    await launch();
    const restored=await shot('restored',story==='encounter'?5100:2600);
    if(story==='encounter') {
      await checkStation(saved,restored);
      await at(71,41);
      await at(X/2,Y/2+42);
    } else await click(1-80*unit/width,47*unit/height);
    await shot('returned');
  }
  const start=loads.length;
  await at(189,Y*.5-132);
  await shot('field',3900);
  await timed('duel');
  assert.ok(loads.slice(start).some(x=>x.includes('/grounds/')), 'Duel did not load');
  await at(X/2,Y-43);
  await shot('inspect');
  await at(...controls.empty);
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
  assert.equal(revisions.size,1,'Expected one version for all streamed assets');
  const revision=[...revisions][0];
  assert.ok(revision && /^[a-f\d-]{32,36}$/i.test(revision) && /[1-9a-f]/i.test(revision),'Missing Unity cache revision');
  for(const [letter,models] of monsters)assert.ok(models.length,letter+' summon did not bring a monster to the field');
}finally{await close();}

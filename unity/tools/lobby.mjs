// node unity/tools/lobby.mjs [phone|tablet|wide|desktop] [capture-directory] [live-URL]
// Use the visible canvas and completed asset requests. Keep player preferences in a fresh profile.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import sharp from 'sharp';
import {player} from './web-player.mjs';

const [mode='phone',dir='build/lobby-'+mode,address]=process.argv.slice(2);
assert.ok(['phone','tablet','wide','desktop'].includes(mode),'Use phone, tablet, wide or desktop');
const {walk,decks}=JSON.parse(fs.readFileSync(new URL('../Mythos/Assets/Mythos/Resources/mythos-data.json',import.meta.url)));
assert.equal(new Set(walk).size,23);
assert.deepEqual(walk.slice(0,3),['Dragon','Kitchen','Clockwork']);
const gate=()=>{if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE)};
gate();
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
sharp.cache(false);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const step=Math.min((w-216)/(w>=1340?7:9),w>=1340?166:137);
const errors=[],loaded=new Set(),covers=new Set(),visits=[];
const start=Date.now();
const report={mode,width,height,touch,url,visits,errors};
const wait=ms=>p.waitForTimeout(ms);
const check=(ok,message)=>{if(!ok)errors.push(message)};
p.on('pageerror',e=>errors.push(e.message));
p.on('crash',()=>errors.push('Browser page crashed'));
p.on('console',m=>{
  if(m.type()==='error'||/Exception|Missing art|could not load|abort\(|Failed to|Shader error|context lost/i.test(m.text()))
    errors.push(m.text().slice(0,250));
});
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
p.on('requestfailed',r=>errors.push(r.failure()?.errorText+' '+r.url()));
p.on('requestfinished',r=>{
  const name=new URL(r.url()).pathname.split('/StreamingAssets/Mythos/')[1];
  if(name)loaded.add(name);
  if(name?.startsWith('detail/lobby/'))covers.add(name);
});

async function tap(x,y){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else{
    await p.mouse.click(x*u,y*u,{delay:100});
    await p.mouse.move(width/2,12);
  }
}
async function assets(...names){
  const until=Date.now()+(address?35000:12000);
  for(const name of names){
    while(!loaded.has(name+'.bytes')){
      if(Date.now()>until)throw Error('Missing '+name+' after '+visits.length+' equips');
      await wait(50);
    }
  }
}
async function stage(deck){
  await assets('grounds/'+decks[deck].ground,'monsters/'+decks[deck].ace);
  // The model still needs to be inflated, imported and posed after the transfer.
  await wait(720);
}
async function shot(name,delay=0){
  if(delay)await wait(delay);
  const png=await p.screenshot({scale:'css',path:name?dir+'/'+name+'.png':undefined});
  return sharp(png).removeAlpha().raw().toBuffer();
}
async function home(deck,name=deck+'-lobby'){
  await assets('detail/lobby/'+deck.toLowerCase());
  const frame=await shot(name,420);
  crest(frame,deck,w*.037+41,65.5,75,name);
  return frame;
}
const ready=()=>p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
const choose=()=>tap(w-181,h*.46-19);
const sound=[w-81,10,52,67],rival=[w*.037,h-141,314,119];
const profile=[w*.037,22,278,87],portrait=[w*.48,h*.19,w*.37,h*.62];
function sample([x,y,dx,dy],fn){
  const l=Math.round(x*u),r=Math.round((x+dx)*u),t=Math.round(y*u),b=Math.round((y+dy)*u);
  let sum=0;
  for(let j=t;j<b;j++)for(let i=l;i<r;i++)sum+=fn(3*(j*width+i));
  return sum/((r-l)*(b-t));
}
function change(a,b,zone){
  return sample(zone,i=>(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]))/3);
}
function crest(frame,deck,x,y,size,label){
  const [r,g,b]=Buffer.from(decks[deck].color.slice(1),'hex');
  const share=sample([x-size/2,y-size/2,size,size],i=>
    Math.abs(frame[i]-r)+Math.abs(frame[i+1]-g)+Math.abs(frame[i+2]-b)<39);
  check(share>.08,label+' missing '+deck+' crest ('+share.toFixed(3)+')');
}
// The equipped mark moves with the tilted card. Previewing the next deck must leave it on the old one.
function marker(frame,offset,label){
  const size=offset?Math.min(107,step*.785):Math.min(124,step*.94);
  const angle=offset*1.68*Math.PI/180,dx=size/2-7,dy=size*.729-13;
  const x=w/2+offset*step+dx*Math.cos(angle)-dy*Math.sin(angle);
  const y=h-76-(offset ? .58 : 13)-size*.729+dx*Math.sin(angle)+dy*Math.cos(angle);
  const box=[x-12,y-12,24,24];
  const ink=sample(box,i=>frame[i]<36&&frame[i+1]<41&&frame[i+2]<56);
  const gold=sample(box,i=>frame[i]>75&&frame[i]-frame[i+2]>15&&frame[i+1]-frame[i+2]>5);
  check(ink>.48&&gold>.005,label+' missing equipped check ('+ink.toFixed(2)+', '+gold.toFixed(3)+')');
}
async function savedChoices(before,deck){
  await tap(186,h-82);
  await stage('Kitchen');
  await tap(w-61,h-140);
  await stage('Clockwork');
  const preview=await shot('rival-preview');
  crest(preview,'Clockwork',w*.04+38,h*.32-16,75,'Rival preview');
  marker(preview,-1,'Rival preview');
  await choose();
  const swapped=await home(deck,'rival-changed');
  check(change(before,swapped,rival)>5,'Rival card did not change');
  for(const area of [profile,portrait])check(change(before,swapped,area)<4,'Choosing a rival changed the player');
  await tap(w-55,40);
  const quiet=await shot('muted',720);
  check(change(swapped,quiet,sound)>3,'Mute control did not change');
  loaded.clear();
  await p.reload({timeout:120000});
  await ready();
  await wait(650);
  const restored=await home(deck,'restored');
  for(const [label,area] of Object.entries({profile,portrait,rival,sound}))
    check(change(quiet,restored,area)<4,label+' did not survive reload');
  await tap(w-55,40);
  check(change(swapped,await shot(null,320),sound)<4,'Unmute did not restore the sound icon');
}

try{
  await p.goto(url,{timeout:120000});
  await ready();
  const first=await home(walk[0]);
  let current=first;
  for(let i=0;i<walk.length;i++){
    gate();
    const deck=walk[i],next=walk[(i+1)%walk.length];
    if(i===walk.length-1)await savedChoices(current,deck);
    if(i===0)await tap(177,h*.5-37); // Decks command
    else await tap(169,58); // Current deck shortcut
    if(i===0||i===walk.length-1)await stage(deck);
    const equipped=await shot(deck+'-picker',310);
    marker(equipped,0,deck+' picker');
    crest(equipped,deck,w-265,44,53,deck+' equipped');
    if(i===0)await tap(w-61,h-140);
    else await tap(w/2+step,h-137);
    await stage(next);
    const preview=await shot(i===0||i===walk.length-1?next+'-preview':null);
    marker(preview,-1,next+' preview');
    crest(preview,deck,w-265,44,53,next+' active');
    crest(preview,next,w*.04+38,h*.32-16,75,next+' preview');
    check(change(equipped,preview,[w/2-43,h-214,86,100])>10,next+' fan did not advance');
    await choose();
    const after=await home(next,i===walk.length-1?'wraparound':next+'-lobby');
    const delta=change(current,after,portrait);
    check(delta>7,next+' did not replace the cover');
    visits.push({deck,next,coverChange:+delta.toFixed(2)});
    current=after;
    console.log(deck,'→',next,'equipped',errors.length?'issues '+errors.length:'');
  }
  check(change(first,current,portrait)<4,'Wraparound did not restore the first cover');
  check(change(first,current,profile)<4,'Wraparound did not restore the first deck');
}catch(e){
  errors.push(e.stack);
  await p.screenshot({path:dir+'/failure.png',scale:'css',timeout:3000}).catch(()=>{});
}finally{
  report.seconds=(Date.now()-start)/1000;
  report.covers=[...covers];
  check(covers.size===23,'Loaded '+covers.size+' of 23 covers');
  await close();
  fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n');
}
assert.equal(errors.length,0,errors.join('\n'));
console.log(mode,'all 23 covers, equipped markers, wraparound, opponent, mute and reload passed in',report.seconds,'s');

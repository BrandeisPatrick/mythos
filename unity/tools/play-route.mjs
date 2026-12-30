// node unity/tools/play-route.mjs [phone|tablet|wide] [directory] [URL] [--wheel] [--layers]
// Follow the public map labels from a new Story. --wheel repeats the phone
// player's three taps around the Ferris wheel before approaching the towers.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {distance,player} from './web-player.mjs';

const args=process.argv.slice(2),wheel=args.includes('--wheel'),layers=args.includes('--layers');
const [mode='phone',dir='build/route-'+mode+(wheel?'-wheel':''),address]=args.filter(a=>!a.startsWith('--'));
assert.ok(['phone','tablet','wide'].includes(mode));
assert.ok(!wheel||mode==='phone','--wheel uses the original phone coordinates');
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const mapX=w/2-Math.min(w/2-109,h*.65);
const issues=[],frames=[],report={mode,width,height,touch,wheel,layers,frames,issues};
p.on('pageerror',e=>issues.push(e.message));
p.on('response',r=>{if(r.status()>=400)issues.push(r.status()+' '+new URL(r.url()).pathname)});
p.on('console',m=>{
  if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))
    issues.push(m.text().slice(0,220));
});

const wait=ms=>p.waitForTimeout(ms);
const until=(start,ms)=>wait(Math.max(0,start+ms-Date.now()));
async function tap(x,y){
  if(touch)await p.touchscreen.tap(x*u,y*u);
  else {await p.mouse.click(x*u,y*u,{delay:95});await p.mouse.move(width-3,3)}
  return Date.now();
}
const map=()=>tap(w-206,48);
const phone=(x,y)=>tap(x/u,y/u);

const white=(r,g,b)=>r>185&&g>182&&b>171;
const ice=(r,g,b)=>b>143&&g>127&&g-r>32&&b-r>53;
const gold=(r,g,b)=>r>150&&g>115&&r-g>12&&g-b>32;
const red=(r,g,b)=>r>148&&r-g>68&&r-b>48;

// Measure text and landmarks only in the visible frame, in the same layout
// coordinates as a tap. Keep each image for a separate visual review.
async function shot(name,start=Date.now(),ms=0){
  if(ms)await until(start,ms);
  const at=Date.now();
  const image=await p.screenshot({path:dir+'/'+name+'.png',scale:'css'});
  const pixels=await sharp(image).removeAlpha().raw().toBuffer();
  const entry={name,elapsedMs:at-start};
  frames.push(entry);
  function coverage(key,x,y,dx,dy,color){
    const left=Math.round(x*u),top=Math.round(y*u),right=Math.round((x+dx)*u),bottom=Math.round((y+dy)*u);
    let count=0;
    for(let row=top;row<bottom;row++)for(let col=left;col<right;col++){
      const i=3*(row*width+col);
      if(color(pixels[i],pixels[i+1],pixels[i+2]))count++;
    }
    return entry[key]=+(count/((right-left)*(bottom-top))).toFixed(5);
  }
  return {image,coverage};
}
function progress(frame,siteY,overview=!!siteY){
  const x=overview?w-316:w/2+153,mid=overview?h-62:h-66;
  if(siteY)assert.ok(frame.coverage('selected',mapX-77,siteY-18,154,36,white)>.42,
    'The map did not highlight the chosen destination');
  assert.ok(frame.coverage('name',x,mid-34,151,32,white)>.006,'No route name');
  assert.ok(frame.coverage('eta',x,mid+1,138,32,ice)>.006,'No arrival estimate');
}
function fair({coverage}){
  // The normal region hint fits on one line. The ticket has two gold lines.
  const first=coverage('ticket1',w/2-235,h-75,301,24,gold);
  const second=coverage('ticket2',w/2-235,h-51,301,25,gold);
  const stripes=coverage('stripes',w/2-h*.35,0,h*.7,h*.35,red);
  const paper=coverage('canvas',w/2-h*.35,0,h*.7,h*.35,white);
  const eta=coverage('eta',w/2+153,h-65,138,32,ice);
  return first>.008&&second>.008&&stripes>.023&&paper>.023&&eta<.004;
}
function station({coverage}){
  const heading=coverage('invitation',w/2-201,h-100,242,31,ice);
  const ring=coverage('ring',w/2-h*.16,h*.37,h*.32,h*.31,ice);
  return heading>.009&&ring>.002;
}
async function arrive(name,start,expected,test){
  // Allow extra time on a busy player. Never centre the camera by tapping again.
  for(let i=0;i<9;i++){
    const frame=await shot(name+'-'+i,start,expected+i*650);
    if(test(frame)){
      fs.writeFileSync(dir+'/'+name+'.png',frame.image);
      console.log(name,frames.at(-1));
      return;
    }
  }
  assert.fail('Missing arrival at '+name);
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2200);
  await tap(176,h/2+41);
  await wait(2400);
  await shot('intro');
  await tap(.06*w+Math.min(594,.48*w)/2,h/2+180);
  await wait(1400);
  await shot('start');
  await map();
  await wait(800);
  await shot('map');
  const first=wheel?await phone(157,76):await tap(mapX,h*.196);
  progress(await shot('fair-map',first,850),h*.196);
  if(layers){
    await tap(w-350,48);
    const changed=await shot('fair-sights',first,1560);
    progress(changed,null,true);
    assert.ok(changed.coverage('other-site',mapX-77,h*.196-18,154,36,white)<.32,
      'A different stop with the same index was highlighted');
    await tap(w-350,48);
    progress(await shot('fair-regions',first,2500),h*.196);
  }
  await until(first,4090);
  if(wheel)await phone(722,29);else await map();
  const early=await shot('fair-follow',first,5030);
  progress(early);
  const late=await shot('fair-approach',first,9600);
  progress(late);
  report.travel=+(await distance(early.image,late.image)).toFixed(2);
  assert.ok(report.travel>9,'The follow camera stopped on the way to the tent');
  await arrive('ticket',first,11950,fair);

  if(wheel){
    const north=await phone(366,18);
    await shot('tent',north,980);
    await until(north,3920);
    const east=await phone(492,154);
    await shot('wheel',east,4580);
    await until(east,4810);
    const west=await phone(228,304);
    await shot('terraces',west,4380);
    await until(west,4850);
    const overview=await phone(725,34);
    await until(overview,4110);
  }else{
    await map();
    await wait(800);
  }
  const second=wheel?await phone(174,216):await tap(mapX,h*.56);
  progress(await shot('station-map',second,520),h*.56);
  await until(second,910);
  // Stay on Sights. Arrival has to return to the street automatically.
  if(layers)await tap(w-350,48);
  else if(wheel)await phone(716,30);else await map();
  progress(await shot(layers?'station-sights':'station-follow',second,1880),null,layers);
  for(const ms of [3100,4100,4700,5230,5700,6200,6800,7400])
    await shot('towers-'+ms,second,ms);
  await arrive('station',second,8350,station);
  assert.deepEqual(issues,[]);
  console.log('ok',mode,wheel?'via the wheel':'direct','Fairground and duel station');
}catch(e){
  issues.push(e.message);
  await p.screenshot({path:dir+'/failure.png',scale:'css'}).catch(()=>{});
  throw e;
}finally{
  try{fs.writeFileSync(dir+'/report.json',JSON.stringify(report,null,2)+'\n')}
  finally{await close()}
}

// node unity/tools/play-route.mjs [phone|tablet|wide|webkit] [directory] [URL] [--wheel] [--layers] [--visits] [--tide] [--duel] [--markers]
// Follow the public map labels from a new Story. --wheel steers around the
// Fairground tent with the thumbstick before approaching the towers.
// --visits picks up the ticket, takes it to the baker and reloads the save.
// --tide continues the visit into Day 3 in real time. Allow four minutes.
// --duel abandons a resumed Story duel and verifies the separate quick duel.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import sharp from 'sharp';
import {distance,player} from './web-player.mjs';

const args=process.argv.slice(2),wheel=args.includes('--wheel'),layers=args.includes('--layers');
const markers=args.includes('--markers');
const tide=args.includes('--tide'),visits=tide||args.includes('--visits'),duel=args.includes('--duel');
const [mode='phone',dir='build/route-'+mode+(wheel?'-wheel':''),address]=args.filter(a=>!a.startsWith('--'));
assert.ok(['phone','tablet','wide','webkit'].includes(mode));
assert.ok(!wheel||mode==='phone','--wheel follows the original phone route');
assert.ok(!markers||mode==='phone','--markers replays phone taps at the initial camp');
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const u=Math.min(width/1170,height/680),w=width/u,h=height/u;
const mapX=w/2-Math.min(w/2-109,h*.65);
// WebKit takes touchscreen taps. Playwright's multi-event touch dispatch is
// Chromium-only, so report its mouse steering separately from touch drags.
const fingerDrag=touch && mode!=='webkit';
const issues=[],frames=[],report={mode,width,height,touch,fingerDrag,wheel,layers,visits,tide,duel,frames,issues};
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
const help=()=>tap(w-465,48);
const phone=(x,y)=>tap(x/u,y/u);
const stick=[154,h-218];
const offCentre=[211,h-266];
const visit=[w/2-447,h-66],challenge=[w/2+447,h-66];
const previous=[w/2-212,h-65],nextRival=[w/2+212,h-65];

const white=(r,g,b)=>r>185&&g>182&&b>171;
// The translucent action picks up the darker earth and the color of the street.
const paperKey=(r,g,b)=>r>145&&g>141&&b>132&&Math.abs(r-b)<36;
const ice=(r,g,b)=>b>143&&g>127&&g-r>32&&b-r>53;
const gold=(r,g,b)=>r>150&&g>115&&r-g>12&&g-b>32;
const red=(r,g,b)=>r>148&&r-g>68&&r-b>48;
const light=(r,g,b)=>white(r,g,b)||gold(r,g,b)||ice(r,g,b);
const dark=(r,g,b)=>r<131&&g<131&&b<146;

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
      if(color(pixels[i],pixels[i+1],pixels[i+2],i))count++;
    }
    return entry[key]=+(count/((right-left)*(bottom-top))).toFixed(5);
  }
  return {name,image,pixels,coverage};
}

// Check the drawing and its contrast inside the disc, clear of the gold rim.
function icon(frame,name,x,y,size=36){
  const area=[x-size/2,y-size/2,size,size];
  const ink=frame.coverage(name+'Ink',...area,light);
  const shade=frame.coverage(name+'Shade',...area,dark);
  return ink>.09 && shade>.25;
}

// The visit stays on the left, even when a rival offers a duel on the right.
function visitIcon(frame){
  const [x,y]=visit;
  const side=Math.round(46*u);
  return sharp(frame.image).extract({left:Math.round(x*u-side/2),top:Math.round(y*u-side/2),
    width:side,height:side}).png().toBuffer();
}

// Pale pavement can resemble the cap. Look for the four arrows against the
// darker disc as well, at the position where this gesture began.
function checkStick(frame,shown,[x,y]=stick) {
  const disc=(r,g,b)=>Math.max(r,g,b)<172;
  const cap=frame.coverage('rest',x-15,y-15,30,30,white);
  const surround=frame.coverage('surround',x-39,y-39,78,78,disc);
  let arrows=0;
  for(const [side,dx,dy] of [['east',68,0],['north',0,-68],['west',-68,0],['south',0,68]]){
    const box=[x+dx-12,y+dy-12,24,24];
    if(frame.coverage(side+'Arrow',...box,white)>.08&&frame.coverage(side+'Disc',...box,disc)>.30)arrows++;
  }
  if(shown)assert.ok(cap>.65&&arrows>=3,'Missing centered stick in '+frame.name);
  else assert.ok(arrows<2&&(cap<.65||surround<.35),'Stick still visible in '+frame.name);
}

// Hold long enough for Unity to see the press even when there is no drag.
async function stickPress([x,y],drag,cancel=false) {
  const session=fingerDrag && await p.context().newCDPSession(p);
  const finger=(type,x,y)=>session.send('Input.dispatchTouchEvent',{
    type,touchPoints:x===undefined?[]:[{x:x*u,y:y*u,id:1}]
  });
  try {
    if(fingerDrag)await finger('touchStart',x,y);
    else {await p.mouse.move(x*u,y*u);await p.mouse.down()}
    await wait(110);
    if(drag)await drag((a,b)=>fingerDrag?finger('touchMove',a,b):p.mouse.move(a*u,b*u,{steps:4}));
  } finally {
    if(fingerDrag){
      try {await finger(cancel?'touchCancel':'touchEnd')}
      finally {await session.detach()}
    } else await p.mouse.up();
  }
  return Date.now();
}

// Drag through the rim. Cancellation and release must both recenter the cap.
async function steer(name,dx,dy,ms,cancel=false,origin=stick) {
  const [x,y]=origin;
  const end=await stickPress(origin,async move=>{
    const start=Date.now();
    await move(x+dx*123,y+dy*123);
    const held=await shot(name+'-held',start,Math.min(290,ms*.4));
    assert.ok(held.coverage('held',x+dx*62-15,y+dy*62-15,30,30,gold)>.66,
      'The stick did not follow the '+name+' gesture');
    await until(start,ms);
  },cancel);
  const released=await shot(name,end,330);
  checkStick(released,true,origin);
  return released;
}

async function landscapeChange(name,a,b,aroundFeet=false) {
  // Street pedestrians can cross the screen while the player reads Help.
  const area=aroundFeet?{
    left:Math.round(width/2-height*.14),top:Math.round(height*.44),
    width:Math.round(height*.28),height:Math.round(height*.20)
  }:{
    left:Math.round(width*.25),top:Math.round(height*.21),
    width:Math.round(width*.5),height:Math.round(height*.53)
  };
  const terrain=frame=>sharp(frame.image).extract(area).png().toBuffer();
  return report[name]=+(await distance(await terrain(a),await terrain(b))).toFixed(2);
}

const compass=frame=>sharp(frame.image).extract({
  left:Math.round(width*.5+height*.045-30*u),top:Math.round(height*.544-30*u),
  width:Math.round(60*u),height:Math.round(60*u)
}).png().toBuffer();

// A rival's emblem answers a tap, but cannot take over a route or move the hero.
async function checkMarker(before,name,x,y,overview=false){
  const area={left:Math.round(width/2-284*u),top:Math.round(108*u),
    width:Math.round(568*u),height:Math.round(44*u)};
  const crop=f=>sharp(f.image).extract(area).png().toBuffer();
  const tapTime=await phone(x,y);
  const on=await shot(name,tapTime,440);
  const off=await shot(name+'-gone',tapTime,2990);
  const appeared=await distance(await crop(before),await crop(on));
  const cleared=await distance(await crop(on),await crop(off));
  assert.ok(appeared>10 && cleared>10 && on.coverage('hint',w/2-245,114,490,32,gold)>.009,
    name+' should briefly name the rival');
  if(overview)assert.ok(await distance(await compass(before),await compass(off))<4,'Rival marker moved the compass');
  else {
    checkStick(on,false);
    assert.ok(await landscapeChange('rivalTap',before,off,true)<5,'Rival marker began a walk');
  }
}

async function keyPress(key){
  await p.keyboard.press(key,{delay:95});
  return Date.now();
}

const labelsOpen=frame=>frame.coverage('helpLabel',w-508,66,86,21,white)>.05;
async function checkHelp(before,name,open,dismiss,overview=false){
  const controls=[['abandon',406],['help',w-465],[overview?'sights':'zoom',w-338],
    [overview?'follow':'map',w-206],['exit',w-80]];
  const opened=await open();
  const expanded=await shot(name+'-open',opened,420);
  if(name==='help'){
    const idle=await shot('help-idle',opened,2410);
    assert.ok(labelsOpen(idle),'Help closed as the stick faded');
    checkStick(idle,false);
  }
  const compact=await shot(name+'-closed',await dismiss(),570);
  // Count the new strokes below the glyphs. Merely darkening the sky or
  // changing the Help icon itself is not enough to explain the controls.
  const added=(r,g,b,i)=>light(r,g,b)&&[before.pixels,compact.pixels].every(
    p=>r+g+b>p[i]+p[i+1]+p[i+2]+120);
  for(const [label,x] of controls){
    assert.ok(icon(before,label,x,48)&&icon(compact,label,x,48),'Missing compact '+label+' icon');
    assert.ok(expanded.coverage(label+'Label',x-43,66,86,21,added)>.025,
      name+' did not show and hide the '+label+' label');
  }
  for(const [label,x] of [['day',41],['alive',109],['wins',177],['tide',244]]){
    const digits=label==='tide'?(r,g,b)=>ice(r,g,b)||red(r,g,b)||gold(r,g,b):white;
    assert.ok(icon(before,label,x,48,28)&&before.coverage(label+'Value',x+19,31,25,34,digits)>.018,
      'Missing compact '+label+' counter');
    assert.ok(expanded.coverage(label+'Label',x-12,61,55,22,added)>.025,
      name+' did not explain the '+label+' counter');
  }
  if(overview){
    // On the full map movement is only visible in the small compass.
    report[name]=+(await distance(await compass(before),await compass(compact))).toFixed(2);
    assert.ok(report[name]<4,'Help moved the player compass or left the map');
  }else{
    checkStick(expanded,open===help);
    checkStick(compact,false);
    assert.ok(await landscapeChange(name,before,compact,true)<5,'Help moved the traveler or changed the view');
  }
  return compact;
}

async function keyboardStep(name,key,withLabels=true){
  await p.keyboard.down(key);
  const start=Date.now();
  try{
    checkStick(await shot(name+'-held',start,240),false);
    await until(start,550);
  }finally{await p.keyboard.up(key)}
  const frame=await shot(name,Date.now(),310);
  checkStick(frame,false);
  if(withLabels)assert.ok(labelsOpen(frame),'Steering closed Help');
  return frame;
}

async function checkHandoff(before){
  // D takes over while the mouse is still held west. Releasing D must not
  // resume the old drag, even if the held pointer then changes direction.
  const [x,y]=stick;
  let stopped;
  await stickPress(stick,async move=>{
    const start=Date.now();
    await move(x-123,y);
    const drag=await shot('handoff-drag',start,290);
    assert.ok(drag.coverage('held',x-62-15,y-15,30,30,gold)>.66,'Mouse drag did not return after keyboard input');
    assert.ok(await landscapeChange('dragBeforeKey',before,drag)>9,'Drag before D did not move the traveler');
    await until(start,550);
    const up=await keyboardStep('handoff-key','d',false);
    await move(x,y-123);
    stopped=await shot('handoff-stopped',Date.now(),620);
    checkStick(stopped,false);
    assert.ok(await landscapeChange('pointerAfterKey',up,stopped)<5,'Held pointer resumed walking after D');
  });
  return stopped;
}

async function checkSteering(start) {
  const ground=await shot('ground',await tap(w*.61,h*.43),830);
  assert.ok(await landscapeChange('groundTap',start,ground)<5,'Tapping street scenery moved the traveler');
  checkStick(ground,false);
  const tapped=await shot('stick-tap',await stickPress(offCentre),830);
  checkStick(tapped,false,offCentre);
  assert.ok(await landscapeChange('stickTap',ground,tapped)<5,'A tap in the hidden stick area started a walk');
  const east=await steer('east',1,0,670,true);
  assert.ok(await landscapeChange('manualWalk',tapped,east)>9,'The stick did not move the traveler');
  const stop=await shot('released',Date.now(),695);
  checkStick(stop,false);
  assert.ok(await landscapeChange('afterRelease',east,stop)<5,'Still walking after release');
  const west=await steer('west',-1,0,670,false,offCentre);
  assert.ok(await landscapeChange('manualReturn',stop,west)>9,'Unable to walk after cancellation');
  const idle=await shot('west-idle',Date.now(),490);
  checkStick(idle,false,offCentre);
  assert.ok(await landscapeChange('afterWest',west,idle)<5,'Still walking after lifting the stick');
  if(touch)return idle;

  // Keep the labels open as the keyboard takes over from the mouse.
  const guide=await shot('mouse-guide',await help(),420);
  checkStick(guide,true);
  const key=await keyboardStep('keyboard','d');
  assert.ok(await landscapeChange('keys',guide,key)>9,'WASD did not move the traveler');
  const arrow=await keyboardStep('arrow','ArrowLeft');
  assert.ok(await landscapeChange('arrowKeys',key,arrow)>9,'The arrow keys did not move the traveler');
  const dismissed=await shot('keyboard-dismissed',await keyPress('Escape'),420);
  checkStick(dismissed,false);
  const keyboardHelp=()=>keyPress('h');
  const closed=await checkHelp(dismissed,'help-key',keyboardHelp,keyboardHelp);
  const handoff=await checkHandoff(closed);
  const mouse=await steer('mouse-again',1,0,550);
  assert.ok(await landscapeChange('mouseAfterKeys',handoff,mouse)>9,'A new drag did not take over from keyboard input');
  return steer('mouse-return',-1,0,550);
}

async function openAbandon(name) {
  const prompt=await shot(name,await tap(406,48),420);
  assert.ok(prompt.coverage('keep',w/2-225,h/2+44,195,53,white)>.5,'Missing Keep run confirmation');
}

async function reload() {
  await p.reload({timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2050);
}

async function saveDuel() {
  await tap(71,41);
  await wait(560);
  await tap(w/2,h/2+42);
  await wait(1540);
}

const duelLabel=frame=>sharp(frame.image).extract({
  left:Math.round((w*.037+94)*u),top:Math.round((h/2-193)*u),
  width:Math.round(208*u),height:Math.round(89*u)
}).png().toBuffer();

function progress(frame,siteY,overview=!!siteY){
  if(siteY)assert.ok(frame.coverage('selected',mapX-77,siteY-18,154,36,white)>.42,
    'The map did not highlight the chosen destination');
  const place=overview?[w-316,h-96,151,32]:[w/2-106,h-87,150,40];
  const time=overview?[w-316,h-61,138,32]:[w/2+57,h-87,90,40];
  assert.ok(frame.coverage('routeName',...place,white)>.006,'No route name');
  assert.ok(frame.coverage('eta',...time,ice)>.006,'No arrival estimate');
}
function fair(frame){
  const {coverage}=frame;
  const stripes=coverage('stripes',w/2-h*.35,0,h*.7,h*.35,red);
  const paper=coverage('canvas',w/2-h*.35,0,h*.7,h*.35,white);
  const eta=coverage('eta',w/2+57,h-87,90,40,ice);
  return icon(frame,'ticket',...visit)&&stripes>.023&&paper>.023&&eta<.004;
}
function station(frame){
  const heading=frame.coverage('invitation',w/2-70,h-85,208,40,white);
  const ring=frame.coverage('ring',w/2-h*.16,h*.37,h*.32,h*.31,ice);
  return heading>.009&&ring>.002&&icon(frame,'previous',...previous)&&
    icon(frame,'next',...nextRival)&&icon(frame,'duel',...challenge);
}
const reply=frame=>frame.coverage('reply',w/2-122,h-189,244,59,white)>.012;
async function arrive(name,start,expected,test){
  // Allow extra time on a busy player. Never centre the camera by tapping again.
  for(let i=0;i<9;i++){
    const frame=await shot(name+'-'+i,start,expected+i*650);
    if(test(frame)){
      fs.writeFileSync(dir+'/'+name+'.png',frame.image);
      console.log(name,frames.at(-1));
      return frame;
    }
  }
  assert.fail('Missing arrival at '+name);
}

try{
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:150000});
  await wait(2200);
  let quick;
  if(duel){
    const before=await duelLabel(await shot('quick-home'));
    await tap(189,h/2-132);
    await wait(4100);
    await saveDuel();
    quick=await duelLabel(await shot('quick-saved'));
    report.quickStart=+(await distance(before,quick)).toFixed(2);
    assert.ok(report.quickStart>9,'Missing the quick duel save');
  }
  await tap(176,h/2+41);
  await wait(2400);
  const intro=await shot('intro');
  const entered=await tap(.06*w+Math.min(594,.48*w)/2,h/2+180);
  const start=await shot('start',entered,1400);
  checkStick(start,touch);
  const idle=await shot('idle',entered,2410);
  checkStick(idle,false);
  assert.ok(await landscapeChange('introIdle',start,idle)<5,'Traveler moved before the first input');
  if(markers)await checkMarker(idle,'edge-marker',827,304);
  // Use the open path below the traveler on one trip. The other trips
  // exercise the close icon, H and Escape.
  const walk=await checkHelp(idle,'help',help,wheel?()=>tap(w*.5,h*.64):help);
  const stopped=await checkSteering(walk);
  await openAbandon('abandon-question');
  const kept=await shot('kept-run',await tap(w/2-124,h/2+70),570);
  assert.ok(icon(kept,'map',w-206,48)&&await landscapeChange('keptStreet',stopped,kept,true)<5,
    'Keep run did not return to the same street');
  await map();
  await wait(1100);
  const initial=await shot('map');
  if(markers)await checkMarker(initial,'map-marker',355,158,true);
  const still=await shot('map-scenery',await tap(w*.56,h*.37),1140);
  report.mapTap=+(await distance(await compass(initial),await compass(still))).toFixed(2);
  assert.ok(report.mapTap<4,'Tapping the island moved the player compass');
  await checkHelp(still,'map-help',touch?help:()=>keyPress('h'),touch?help:()=>keyPress('Escape'),true);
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
  checkStick(early,false);
  const passing=await shot('fair-stick-tap',await stickPress(offCentre),810);
  progress(passing);
  checkStick(passing,false,offCentre);
  const late=await shot('fair-approach',first,9600);
  progress(late);
  report.travel=+(await distance(early.image,late.image)).toFixed(2);
  assert.ok(report.travel>9,'The follow camera stopped on the way to the tent');
  const gate=await arrive('ticket',first,11950,fair);
  if(visits){
    const take=await tap(...visit);
    const held=await shot('ticket-taken',take,920);
    assert.ok(icon(held,'bakery',...visit),'No Find baker icon');
    assert.ok(reply(held),'Missing ticket pickup message');
    report.findBaker=+(await distance(await visitIcon(gate),await visitIcon(held))).toFixed(2);
    assert.ok(report.findBaker>20,'Ticket prompt stayed open');
    // The traveler lifts the ticket away from the nearest rival. Exclude red
    // paint already present on the roof behind that hand.
    const newRed=(r,g,b,i)=>red(r,g,b)&&!red(gate.pixels[i],gate.pixels[i+1],gate.pixels[i+2]);
    const left=held.coverage('leftInk',w/2-224,h*.315,135,122,newRed);
    const right=held.coverage('rightInk',w/2+89,h*.315,135,122,newRed);
    assert.ok(Math.max(left,right)>.025,'Ticket did not appear');
    const find=await tap(...visit);
    const shop=await shot('find-baker',find,830);
    assert.ok(shop.coverage('bakery',mapX-81,h*.56-19,162,38,gold)>.42,
      'Find baker did not reveal the gold station marker');
    assert.ok(icon(shop,'walkToBaker',...visit),'The bakery control moved when the map opened');
    report.bakeryOnMap=+(await distance(await visitIcon(held),await visitIcon(shop))).toFixed(2);
    assert.ok(report.bakeryOnMap<report.findBaker*.65,'The bakery changed icons on the map');
    if(wheel){await map(); await wait(840)}
  }

  if(wheel){
    await steer('tent',-1,0,1170);
    await steer('north',0,-1,2460);
    const wheelView=await steer('wheel',1,0,660);
    assert.ok(await landscapeChange('wheelTravel',gate,wheelView)>9,'No walk around the tent');
    await steer('terraces',-1,0,870);
    const overview=await phone(725,34);
    await until(overview,1100);
  }else if(!visits){
    await map();
    await wait(800);
  }
  // Phone presses the same loaf twice. Tablet chooses the named destination.
  const second=wheel?await phone(174,216):visits && mode==='phone'?await tap(...visit):await tap(mapX,h*.56);
  progress(await shot('station-map',second,520),h*.56);
  await until(second,910);
  // Stay on Sights. Arrival has to return to the street automatically.
  if(layers)await tap(w-350,48);
  else if(wheel)await phone(716,30);else await map();
  progress(await shot(layers?'station-sights':'station-follow',second,1880),null,layers);
  for(const ms of [3100,4100,4700,5230,5700,6200,6800,7400])
    await shot('towers-'+ms,second,ms);
  const quay=await arrive('station',second,8350,station);
  if(visits){
    const bakery=await tap(...visit);
    const bag=await shot('bakery',bakery,970);
    assert.ok(icon(quay,'shop',...visit),'Missing ticket exchange');
    const exchange=await visitIcon(quay);
    report.showTicket=+(await distance(await visitIcon(gate),exchange)).toFixed(2);
    assert.ok(report.showTicket<report.findBaker*.65,'The baker did not offer the ticket exchange');
    assert.ok(reply(bag),'The baker ignored the ticket');
    assert.ok(station(bag),'The visit replaced the duel invitation');
    // Pick someone other than the default rival. Compare the printed emblem
    // so this holds across random rosters and passing pedestrians.
    const crest=frame=>sharp(frame.image).extract({left:Math.round((w/2-141)*u),
      top:Math.round((h-93)*u),width:Math.round(57*u),height:Math.round(57*u)}).png().toBuffer();
    const next=await tap(...nextRival);
    const choice=await shot('rival',next,710);
    const changed=await distance(await crest(bag),await crest(choice));
    frames.at(-1).changed=+changed.toFixed(2);
    assert.ok(changed>6,'Could not change the invited rival');
    await tap(w-80,48);
    await wait(1480);
    await reload();
    await tap(176,h/2+41);
    const resumed=await shot('station-restored',Date.now(),3140);
    assert.ok(station(resumed),'Reload lost the station invitation');
    assert.ok(icon(resumed,'lookAgain',...visit),'Missing return visit after reload');
    report.lookAgain=+(await distance(exchange,await visitIcon(resumed))).toFixed(2);
    assert.ok(report.lookAgain>Math.max(20,report.showTicket*1.5),'Reload offered another ticket exchange');
    const diff=await distance(await crest(choice),await crest(resumed));
    frames.at(-1).rival=+diff.toFixed(2);
    assert.ok(diff<changed*.5,'Reload selected a different rival');
    const closed=await checkHelp(resumed,'station-help',help,touch?help:()=>keyPress('Escape'));
    assert.ok(station(closed)&&icon(closed,'lookAgain',...visit),'Help triggered a visit or challenge');
    assert.ok(await distance(await crest(resumed),await crest(closed))<changed*.5,'Help changed the invited rival');
    // The spent ticket and the two visited sites are independent save fields.
    // Check the left part of each label where the pin becomes a check mark.
    await map();
    const restored=await shot('visits-restored',Date.now(),940);
    for(const [name,y] of [['Fairground',.196],['Neon City',.422]]){
      const area={left:Math.round((mapX-74)*u),top:Math.round((h*y-18)*u),
        width:Math.round(61*u),height:Math.round(36*u)};
      const label=frame=>sharp(frame.image).extract(area).png().toBuffer();
      const delta=await distance(await label(initial),await label(restored));
      frames.at(-1)[name]=+delta.toFixed(2);
      assert.ok(delta>3,'Reload lost the visit mark for '+name);
    }
    if(tide){
      // Start at the restored station. Let the real clock play through two nights.
      await wait(wheel?123000:132000);
      await tap(w-350,48);
      await wait(700);
      const signal=[mapX,h*.422];
      const coral=(r,g,b)=>r>193 && g<196 && g>103 && b<160 && r-g>45;
      const island=await shot('day-three');
      assert.ok(island.coverage('danger',signal[0]-92,signal[1]-22,154,49,coral)>.02,
        'Signal Bluffs is missing the outside warning');
      const prompt=async name=>{
        const press=await tap(...signal);
        const warning=await shot(name,press,515);
        assert.ok(warning.coverage('warning',w-403,h-79,169,61,white)>.42,'No route confirmation');
      };
      await prompt('warning');
      await tap(w-322,h-44);
      await wait(650);
      const cancelled=await shot('stay');
      assert.ok(cancelled.coverage('cancel',w-403,h-79,169,61,white)<.20,'The warning did not close');
      if(touch){
        // The bottom landmark's padded area once stole the left edge of
        // Cancel in a near-square landscape window. Exercise the real overlap.
        await prompt('warning-resize');
        await p.setViewportSize({width:1170,height:1050});
        await wait(940);
        const edge=async label=>{
          const image=await p.screenshot({path:dir+'/'+label+'.png',scale:'css'});
          const patch=await sharp(image).extract({left:758,top:985,width:46,height:42})
            .removeAlpha().greyscale().raw().toBuffer();
          return report[label]=+((patch.filter(v=>v>165).length)/patch.length).toFixed(3);
        };
        assert.ok(await edge('warning-narrow')>.38,'Cancel disappeared on resize');
        await p.touchscreen.tap(760,1006);
        await wait(650);
        assert.ok(await edge('cancel-narrow')<.2,'The landmark behind Cancel took the tap');
        await p.setViewportSize({width,height});
        await wait(990);
      }
      await prompt('warning-save');
      const dismissed=await shot('warning-dismissed',await tap(w-80,48),650);
      assert.ok(dismissed.coverage('cancel',w-403,h-79,169,61,white)<.20 &&
        dismissed.coverage('danger',signal[0]-92,signal[1]-22,154,49,coral)>.02 &&
        icon(dismissed,'follow',w-206,48),'Save & exit should only dismiss the route warning');
      await prompt('reopen');
      const go=await tap(w-122,h-44);
      await shot('deliberate',go,1050);
      await map();
      const target=[w/2-191,110,382,51];
      const outside=await shot('bluffs',go,11400);
      assert.ok(outside.coverage('return',...target,gold)>.48,'Missing one-tap route to safety');
      const escape=await tap(w/2,136);
      const back=await shot('returning',escape,410);
      assert.ok(back.coverage('return',...target,gold)<.32,'The return route did not start');
      for(let i=0;i<12;i++){
        const step=await shot('safety-'+i,escape,920+465*i);
        if(step.coverage('safe',...target,ice)>.014)break;
      }
      assert.ok(frames.at(-1).safe>.014,'The player never got back inside the ring');
      console.log('Back inside the ring after',frames.at(-1).elapsedMs,'ms');
    }
  }
  // This player's browser profile is fresh. Delete only the test run and
  // verify that returning to Story after a page reload gives the introduction.
  if(duel){
    if(tide){
      await map();
      await wait(500);
      await tap(w-350,48);
      await wait(500);
      const start=await tap(mapX,h*.56);
      await arrive('station-again',start,4000,station);
    } else if(visits){await map();await wait(960)}
    await tap(...challenge);
    await wait(4100);
    await saveDuel();
    await reload();
    await tap(176,h/2+41);
    await shot('duel-restored',Date.now(),5100);
    await tap(71,41);
    await wait(570);
    const menu=await tap(w/2,h/2+133);
    const prompt=await shot('abandon-duel',menu,450);
    assert.ok(prompt.coverage('keep',w/2-225,h/2+13,195,53,paperKey)>.45,
      'Missing confirmation in the resumed Story duel');
    await tap(w/2+120,h/2+39);
  }else{
    await openAbandon('abandon-confirm');
    await tap(w/2+120,h/2+70);
  }
  await wait(1450);
  await reload();
  if(duel){
    const kept=await duelLabel(await shot('quick-retained'));
    report.quickAfter=+(await distance(quick,kept)).toFixed(2);
    assert.ok(report.quickAfter<3,'Abandon changed the quick duel');
  }
  await tap(176,h/2+41);
  const fresh=await shot('new-run',Date.now(),3150);
  const panel=frame=>sharp(frame.image).extract({
    left:Math.round((.06*w+25)*u),top:Math.round((h/2-137)*u),
    width:Math.round((Math.min(594,w*.48)-50)*u),height:Math.round(345*u)
  }).png().toBuffer();
  report.restarted=+(await distance(await panel(intro),await panel(fresh))).toFixed(2);
  assert.ok(report.restarted<5,'Abandon did not clear the saved Story');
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

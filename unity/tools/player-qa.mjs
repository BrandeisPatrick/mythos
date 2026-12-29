// Play through the rendered canvas with no access to the rules, hand data or random seed.
// node unity/tools/player-qa.mjs wide build/match-1
// Each line is a list of x,y taps on the 800px-wide preview or a delay in milliseconds.
// Type "done" to finish. Full-size screenshots and the choices are saved for review.
import fs from 'node:fs';
import readline from 'node:readline';
import sharp from 'sharp';
import {player} from './web-player.mjs';
const [mode='wide',dir='build/match',address]=process.argv.slice(2);
fs.mkdirSync(dir,{recursive:true});
sharp.concurrency(1);
const {p,url,width,height,touch,close}=await player(mode,address);
const report=dir+'/actions.jsonl', errors=[];
const error=msg=>{errors.push(msg);console.warn(msg.slice(0,200));};
let count=0;
async function frame(input){
  const id=String(count++).padStart(3,'0');
  const buf=await p.screenshot({path:dir+'/'+id+'.png'});
  await sharp(buf).resize(800).png().toFile(dir+'/last.png');
  fs.appendFileSync(report,JSON.stringify({id,at:Date.now(),input})+'\n');
  console.log('frame '+id+' ready');
}
try{
  if(fs.existsSync(report))throw Error('Choose a fresh folder for this match');
  p.on('pageerror',e=>error(e.message));
  p.on('console',m=>{if(/Exception|InvalidOperation|abort\(|Shader error/i.test(m.text()))error(m.text())});
  await p.goto(url,{timeout:120000});
  await p.locator('#splash').waitFor({state:'hidden',timeout:150000});
  await p.waitForTimeout(2800);
  await frame('start');
  for await (const line of readline.createInterface({input:process.stdin})){
    if(line.trim()==='done')break;
    for(const token of line.split('#')[0].trim().split(/\s+/).filter(Boolean)){
      if(token==='reload'){await p.reload();await p.locator('#splash').waitFor({state:'hidden',timeout:150000});continue;}
      if(token==='escape'){await p.keyboard.press('Escape');await p.waitForTimeout(250);continue;}
      if(/^\d+$/.test(token)){await p.waitForTimeout(Math.min(60000,+token));continue;}
      const [x,y]=token.split(',').map(v=>Number(v)*width/800);
      if(!(x>=0 && y>=0 && x<width && y<height)) throw Error('Invalid screen point '+token);
      if(touch)await p.touchscreen.tap(x,y);
      else await p.mouse.click(x,y,{delay:117});
      await p.waitForTimeout(395);
    }
    await frame(line);
  }
  console.log(count+' frames, '+errors.length+' errors');
  if(errors.length)process.exitCode=1;
}finally{process.stdin.pause();await close();}

// Check the deployed browser edition, its Unity link and a touch-started duel.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { browser } from './sheet.mjs';

const root = process.argv[2] ?? 'https://brandeispatrick.github.io/mythos/';
const b=await browser();
const p=await b.newPage({viewport:{width:844,height:390},hasTouch:true,isMobile:true});
const errors=[];
fs.mkdirSync('build',{recursive:true});
p.on('pageerror',e=>errors.push(e.message));
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
try {
  const start=Date.now();
  await p.goto(root+'?tier=weak',{timeout:80000});
  await p.waitForFunction(()=>window.game && document.getElementById('load').hidden,null,{timeout:60000});
  await p.waitForTimeout(900);
  console.log('home',Date.now()-start,'ms');
  const link=p.locator('#unity-play');
  assert.ok(await link.isVisible(),'Missing Unity link');
  assert.equal(await link.evaluate(a=>a.href),new URL('unity/',root).href);
  assert.ok(await link.evaluate(a=>{
    const r=a.getBoundingClientRect();
    return a.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
  }),'Another control covers the Unity link');
  await p.screenshot({path:'build/online-home.png'});
  await p.tap('#play');
  await p.waitForFunction(()=>window.game?.d && document.querySelectorAll('#hand button').length>3 && !game.busy,null,{timeout:90000});
  console.log('duel',Date.now()-start,'ms');
  assert.deepEqual(errors,[]);
} finally {
  await p.screenshot({path:'build/online.png'});
  await b.close();
  console.log('errors',errors.slice(0,5));
}

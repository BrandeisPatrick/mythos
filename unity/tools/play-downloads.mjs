// Exercise the lobby and the real anchor clicks. Avoid transferring both 400 MB archives in every check.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {player} from './web-player.mjs';

const [mode='wide',out='build/downloads-'+mode,address]=process.argv.slice(2);
const {p,url,width,height,touch,close}=await player(mode,address);
fs.mkdirSync(out,{recursive:true});
const button=p.getByRole('button',{name:'Download Mythos for Mac or Windows'});
const dialog=p.getByRole('dialog',{name:'Download Mythos'});
const errors=[],archives=[];
const save=label=>p.screenshot({path:out+'/'+label+'.png',scale:'css'});
const click=locator=>touch?locator.tap({timeout:3500}):locator.click({timeout:3500});
const point=(x,y)=>touch?p.touchscreen.tap(x,y):p.mouse.click(x,y,{delay:85});
const wait=n=>p.waitForTimeout(n);
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(/Exception|Missing art|Shader error|could not load|abort\(|context lost/i.test(m.text()))errors.push(m.text().slice(0,210))});
try{
  const base='https://github.com/BrandeisPatrick/mythos/releases/latest/download/';
  await p.context().route(base+'**',async route=>{
    archives.push(route.request().url());
    await route.fulfill({status:200,contentType:'text/plain',body:'Local download target check'});
  });
  await p.goto(url,{timeout:120000});
  await p.waitForFunction(()=>document.querySelector('#splash')?.hidden,null,{timeout:120000});
  await wait(2600);
  await button.waitFor({state:'visible',timeout:3800});
  await save('lobby');
  const key=await button.boundingBox();
  assert.ok(key.width>=60&&key.height>=42&&key.y>=0 && key.x+key.width<width,'Missing or clipped Download button');
  await click(button);
  await dialog.waitFor({state:'visible',timeout:2200});
  await save('desktop');
  const cards=dialog.locator('.archive');
  assert.equal(await cards.count(),2);
  for(const [i,name] of ['Mac','Windows'].entries()){
    const a=cards.nth(i), box=await a.boundingBox();
    const href=base+'Mythos-'+name+'.zip';
    assert.match(await a.innerText(),new RegExp(name));
    assert.equal(await a.getAttribute('href'),href);
    assert.ok(box.width>140&&box.height>46&&box.x>0&&box.y>0&&box.x+box.width<width&&box.y+box.height<height);
    const popup=p.waitForEvent('popup',{timeout:6500});
    await click(a);
    const page=await popup;
    await page.waitForLoadState('domcontentloaded');
    assert.equal(archives.at(-1),href);
    await page.close();
    await p.bringToFront();
    assert.ok(await dialog.isVisible(),'The player must remain open on a download');
  }
  await click(p.getByRole('button',{name:'Close downloads'}));
  assert.ok(!await dialog.isVisible());
  if(!touch){
    await p.locator('#player').focus();
    await p.keyboard.press('Tab');
    assert.equal(await p.locator(':focus').getAttribute('id'),'desktop-button');
    await p.keyboard.press('Enter');
    await dialog.waitFor({state:'visible',timeout:1800});
    await p.keyboard.press('Tab');
    assert.equal(await p.locator(':focus').getAttribute('href'),base+'Mythos-Mac.zip');
    await p.keyboard.press('Tab');
    assert.equal(await p.locator(':focus').getAttribute('href'),base+'Mythos-Windows.zip');
    await p.keyboard.press('Escape');
    assert.ok(!await dialog.isVisible(),'Escape did not close the download panel');
    assert.equal(await p.locator(':focus').getAttribute('id'),'desktop-button');
    await p.keyboard.press('Space');
    await dialog.waitFor({state:'visible',timeout:1800});
    await p.keyboard.press('Enter');
    assert.ok(!await dialog.isVisible(),'Close button did not work with Enter');
  }
  await click(button);
  await point(9,17);
  await wait(440);
  assert.ok(!await dialog.isVisible(),'Outside tap did not dismiss');
  const u=Math.min(width/1170,height/680);
  await point(159*u,height*.5+120*u);
  await wait(960);
  await save('practice');
  assert.ok(!await button.isVisible() && !await dialog.isVisible(),'Desktop key followed the player into Practice');
  await point(63*u,42*u);await wait(920);
  await save('returned');
  assert.ok(await button.isVisible(),'Download key did not return with the lobby');
  assert.deepEqual(errors,[]);
  console.log('ok',mode,'desktop choice, both ZIPs, dismissal, Practice and return');
}finally{
  fs.writeFileSync(out+'/report.json',JSON.stringify({mode,width,height,touch,archives,errors},null,2)+'\n');
  await close();
}

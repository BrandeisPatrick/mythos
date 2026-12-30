// node tools/test-unity-links.mjs build/chain/site
// Serve the staged Pages tree on a private origin with a fresh mobile profile.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {chromium} from 'playwright';

const site = path.resolve(process.argv[2] ?? 'build/chain/site');
const mount = '/mythos/';
const types = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml',
  '.woff2':'font/woff2','.ttf':'font/ttf','.webp':'image/webp','.png':'image/png','.mp3':'audio/mpeg',
  '.json':'application/json','.webmanifest':'application/manifest+json','.wasm':'application/wasm'};
for (const file of ['index.html','sw.js','unity/index.html','art/index.html','art/cards.json'])
  assert.ok(fs.statSync(path.join(site,file)).size, file);
for (const file of ['index.html','sw.js'])
  assert.deepEqual(fs.readFileSync(path.join(site,file)),fs.readFileSync(new URL('../'+file,import.meta.url)),file);
const pages=fs.readdirSync(site,{recursive:true}).filter(f=>f.endsWith('.html')).map(f=>f.split(path.sep).join('/')).sort();
assert.deepEqual(pages,['art/index.html','index.html','unity/index.html'],'Expected a redirect, one Unity player and the gallery');
const manifest=JSON.parse(fs.readFileSync(path.join(site,'manifest.webmanifest')));
assert.equal(manifest.start_url,'./unity/');
assert.equal(manifest.orientation,'landscape');
for (const name of ['game','viewer','docs','archive','kept.json','arena.html']){
  assert.equal(fs.existsSync(path.join(site,name)),false,'Unexpected legacy content on Pages: '+name);
}

let oldWorker = false;
const priorFiles=['unity/sound.js','unity/assets/sound/fx/tap.mp3','unity/StreamingAssets/Mythos/detail/lobby/dragon.bytes'];
let servePrior=true;
const server = http.createServer((req,res) => {
  const url = new URL(req.url,'http://localhost');
  const name = decodeURIComponent(url.pathname.slice(mount.length)).replace(/(^|\/)$/, '$1index.html');
  let file = path.resolve(site,name);
  if (!url.pathname.startsWith(mount) || !file.startsWith(site+path.sep)) {
    res.writeHead(404);
    return res.end();
  }
  if(name==='prime.html'){
    res.writeHead(200,{'content-type':'text/html'});
    return res.end('<!doctype html><link rel="icon" href="data:,">');
  }
  if(servePrior && !url.search && priorFiles.includes(name)){
    res.writeHead(200,{'content-type':types[path.extname(name)]??'application/octet-stream',
      'cache-control':'public, max-age=3600, immutable'});
    return res.end('old '+name);
  }
  if (oldWorker && name==='sw.js') file = new URL('../docs/history/browser/sw.js.txt',import.meta.url);
  const stat = fs.statSync(file,{throwIfNoEntry:false});
  if (!stat?.isFile()) {
    res.writeHead(404);
    return res.end();
  }
  res.writeHead(200,{'content-type':types[path.extname(name)] ?? 'application/octet-stream',
    'content-length':stat.size,'cache-control':'no-store'});
  fs.createReadStream(file).pipe(res);
});
await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
const root = 'http://127.0.0.1:'+server.address().port+mount;
const fresh = '?deck=Dragon&from=home%20screen&sound=1#first';
const restored = '?home&deck=Shadow#return';
const errors = [];
let browser;
try {
  browser = await chromium.launch({args:['--ignore-gpu-blocklist','--mute-audio','--num-raster-threads=2',
    ...(process.platform==='darwin' ? ['--use-angle=metal','--enable-gpu'] : ['--enable-unsafe-swiftshader','--use-angle=swiftshader'])]});
  const width=844, height=390, unit=Math.min(width/1170,height/680);
  const context = await browser.newContext({viewport:{width,height},hasTouch:true,isMobile:true});
  context.on('page',page => {
    page.on('pageerror',e=>errors.push(e.message));
    page.on('crash',()=>errors.push('Crashed '+page.url()));
  });
  context.on('response',r=>{if (r.status()>=400) errors.push(r.status()+' '+r.url());});
  // Routing disables Chromium's HTTP cache. Exercise it before enabling the gallery redirect.
  const prime=await context.newPage();
  await prime.goto(root+'prime.html');
  const readOld=()=>prime.evaluate(files=>Promise.all(files.map(async file=>(await fetch(file)).text())),priorFiles);
  const prior=priorFiles.map(file=>'old '+file);
  assert.deepEqual(await readOld(),prior);
  servePrior=false;
  assert.deepEqual(await readOld(),prior,'The old files must still be in the browser cache');
  await prime.close();
  const game=await context.newPage();
  const soundPaths=[];
  game.on('response',response=>{
    const url=new URL(response.url());
    if(url.pathname.endsWith('/sound.js') || url.pathname.endsWith('.mp3'))soundPaths.push(url);
  });
  const [cover] = await Promise.all([
    game.waitForResponse(r=>r.url().includes('/Mythos/detail/lobby/dragon.bytes'),{timeout:150000}),
    game.goto(root+fresh,{waitUntil:'commit'}),
  ]);
  assert.ok(cover.ok() && !(await cover.finished()),'Unity did not load the equipped cover');
  assert.ok(new URL(cover.url()).searchParams.get('v'),'The cover needs a build revision');
  assert.equal(game.url(),root+'unity/'+fresh);
  await game.waitForFunction(()=>document.querySelector('#splash')?.hidden && document.querySelector('#player')?.width);
  const [tap] = await Promise.all([
    game.waitForResponse(r=>new URL(r.url()).pathname.endsWith('/fx/tap.mp3')),
    game.touchscreen.tap(Math.round(width*.55),Math.round(height*.57)),
  ]);
  assert.ok(tap.ok() && !(await tap.finished()),'Tap sound did not load');
  const version=soundPaths.find(url=>url.pathname.endsWith('/sound.js'))?.searchParams.get('v');
  assert.match(version??'',/^[0-9a-f]{16}$/);
  assert.ok(soundPaths.every(url=>url.searchParams.get('v')===version),'Mixed audio revisions');
  assert.deepEqual(await tap.body(),fs.readFileSync(path.join(site,priorFiles[1])));
  console.log('ok   Root opened Unity with query and fragment, bypassing cached sound code, cue and Dragon cover');
  // The native and Web players share an absolute Gallery link. Keep this test offline.
  await context.route('https://**/*',route => {
    const request=route.request();
    if (request.isNavigationRequest() && request.url()==='https://brandeispatrick.github.io/mythos/art/')
      return route.fulfill({status:302,headers:{location:root+'art/'}});
    errors.push('Unexpected external request '+request.url());
    return route.abort();
  });

  const [gallery] = await Promise.all([
    context.waitForEvent('page',{timeout:20000}),
    game.touchscreen.tap(width-146*unit,43*unit),
  ]);
  await gallery.locator('#studio').waitFor();
  assert.equal(gallery.url().split('#')[0],root+'art/');
  const paintings = gallery.locator('.art img');
  assert.equal(await paintings.count(),2);
  await paintings.evaluateAll(images=>Promise.all(images.map(img=>img.decode())));
  await gallery.locator('[data-edition="approved"] .art').tap();
  assert.equal(await gallery.locator('#count').textContent(),'1 / 227');
  console.log('ok   Gallery opened by touch, decoded both paintings and accepted a pick');

  // The old worker serves its cached home even after the network switches to the redirect.
  oldWorker = true;
  const html='<!doctype html><link rel="icon" href="data:,"><p id="prior">Old home</p>';
  const mark=createHash('sha256').update(html).digest('hex').slice(0,32);
  await gallery.evaluate(async ({root,html,mark})=>{
    localStorage['mythos-duel-7']='old save';
    const box=await caches.open('mythos-home');
    const put=(name,text)=>box.put(root+'kept/'+name,new Response(text));
    await put('now','prior');
    await put('list/prior',JSON.stringify({version:'prior',files:{'index.html':[mark,html.length]}}));
    await put(mark,html);
    await (await caches.open('other-app')).put(root+'keep',new Response('still here'));
    await navigator.serviceWorker.register(root+'sw.js',{scope:root,updateViaCache:'none'});
    await navigator.serviceWorker.ready;
  },{root,html,mark});
  const previous=await context.newPage();
  const cached=await previous.goto(root+restored);
  assert.ok(cached.fromServiceWorker(),'Old root was not controlled');
  assert.equal(await previous.locator('#prior').textContent(),'Old home');
  for (const tab of [game,gallery]) await tab.evaluate(()=>{window.beforeMigration=true;});

  oldWorker=false;
  await Promise.all([
    previous.waitForURL(root+'unity/'+restored,{timeout:60000,waitUntil:'domcontentloaded'}),
    gallery.evaluate(async root=>{await (await navigator.serviceWorker.getRegistration(root)).update();},root),
  ]);
  await previous.locator('#player').waitFor();
  await previous.waitForFunction(async root=>!(await navigator.serviceWorker.getRegistration(root)) &&
    !navigator.serviceWorker.controller && !(await caches.has('mythos-home')),root);
  assert.equal(await previous.evaluate(()=>localStorage['mythos-duel-7']),'old save');
  assert.equal(await previous.evaluate(async root=>(await caches.match(root+'keep',{cacheName:'other-app'}))?.text(),root),'still here');
  for (const tab of [game,gallery]) assert.ok(await tab.evaluate(()=>window.beforeMigration),'Reloaded '+tab.url());
  assert.equal(await gallery.locator('#count').textContent(),'1 / 227');
  assert.deepEqual(errors,[]);
  console.log('ok   Old root migrated to the same Unity path, preserving both tabs, other caches and local storage');
} finally {
  await browser?.close();
  server.close();
}

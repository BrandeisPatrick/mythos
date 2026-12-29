// The version on the Home Screen, as a phone meets it: first start, start with the servers gone, a duel that goes on, a new version, a website that moved on too early.
//   node tools/site.mjs && node tools/home.mjs [size=844x390] [part=main|swap|half|cut|link|away|lost|before|stop] [out=build/home]      main: without a network; swap: a new version; the others: rare cases, and the visitor who only opens the link. Each runs by itself, two at a time on four cores
// The packed game is served under the same path as on Pages. Offline checks shut the server down.
// What a real iPhone does (the icon, the start picture, the bars, how long it keeps the files) cannot be seen here.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import http from 'node:http'; import { createHash } from 'node:crypto'; import pw from 'playwright';
const o = Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))), [w, h] = (o.size ?? '844x390').split('x').map(Number), root = path.resolve(import.meta.dirname, '..'), SITE = `${root}/build/site`, site = SITE, out = path.resolve(root, o.out ?? 'build/home'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'mythos-home-')); fs.mkdirSync(out, { recursive: true });
let bad = 0; const need = (ok, why) => { console.log(ok ? 'ok  ' : 'FAILED', why); if (!ok) bad++; }, wait = (ms) => new Promise((k) => setTimeout(k, ms)), mark = (b) => createHash('sha256').update(b).digest('hex').slice(0, 32);

// ---- version B: another start page, another rule file, another model and a picture less
const A = JSON.parse(fs.readFileSync(`${site}/kept.json`)), changed = {}, put = (f, b) => { changed[f] = b; }; let served = 'A'; const B = structuredClone(A), LOST = 'assets/ui/victory.webp', MODEL = Object.keys(A.files).filter((f) => f.endsWith('_web.glb')).at(-1);
put('index.html', fs.readFileSync(`${site}/index.html`, 'utf8').replace('</title>', '</title><meta name="version" content="B">')); put('game/rules.js', `${fs.readFileSync(`${site}/game/rules.js`, 'utf8')}\nglobalThis.rulesOf = 'B';\n`); put(MODEL, Buffer.concat([fs.readFileSync(`${site}/${MODEL}`), Buffer.from('B   ')]));
for (const f in changed) B.files[f] = [mark(changed[f]), Buffer.byteLength(changed[f])]; delete B.files[LOST]; B.main = B.main.filter((f) => f !== LOST); B.version = mark(JSON.stringify(B.files)).slice(0, 12); put('kept.json', JSON.stringify(B));

// ---- the servers
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.webmanifest': 'application/manifest+json' }, asked = []; let slow = 0, plain = false, stop = false, bytes = 0, age = 600; // plain: the website as it was before all this. before=<folder>: a real old website for that. stop: the website with tools/home-stop.js
const answer = (q, a) => {
  const site = plain && o.before ? path.resolve(o.before) : SITE;
  const name = decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/^\/mythos\//, '') || 'index.html'; asked.push(name); const f = path.join(site, name), now = served === 'B' && changed[name] !== undefined;
  if (!q.url.startsWith('/mythos/') || (served === 'B' && name === LOST) || (plain && ['kept.json', 'sw.js', 'game/home.js'].includes(name)) || (stop && name === 'kept.json') || (!now && !(f.startsWith(site) && fs.existsSync(f)))) { a.writeHead(404); return a.end(); }
  let b = now ? Buffer.from(changed[name]) : fs.readFileSync(f); if (plain && name === 'index.html') b = Buffer.from(b.toString().replace(/<link rel="manifest"[^>]*>/, ''));
  if (stop && name === 'sw.js') b = fs.readFileSync(`${root}/tools/home-stop.js`); bytes += b.length;
  setTimeout(() => { a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream', 'content-length': b.length, 'cache-control': `max-age=${age}` }); a.end(b); }, name.endsWith('.glb') ? slow : 0);
};
let server, p1 = 0;
async function up() {
  server = http.createServer(answer);
  await new Promise((ok) => server.listen(p1, '127.0.0.1', ok));
  p1 = server.address().port;
}
async function down() {
  server.closeAllConnections();
  await new Promise((ok) => server.close(ok));
}
await up(); const url = `http://localhost:${p1}/mythos/`;

// ---- the phone: closed for good between two starts; what it keeps lies in a folder
let c, p; const errs = [];
const go = async ({ box = 'phone', icon = true, at = icon ? '?home' : '' } = {}) => {
  c = await pw.chromium.launchPersistentContext(`${tmp}/${box}`, { viewport: { width: w, height: h }, deviceScaleFactor: 3, hasTouch: true, isMobile: true, args: [...(process.platform === 'darwin' ? ['--use-angle=metal','--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost'] });
  p = c.pages()[0] ?? await c.newPage(); p.setDefaultTimeout(30000); p.on('pageerror', (e) => errs.push(e.stack.slice(0, 300))); if (o.talk) p.on('console', (m) => console.log('     ', m.text().slice(0, 200))); await p.addInitScript((icon) => { if (icon) Object.defineProperty(navigator, 'standalone', { value: true }); localStorage['mythos-gfx'] ??= 'low'; localStorage['mythos-upright'] ??= 1; }, icon);
  await p.goto(url + at, { waitUntil: 'commit' });
};
const start = async (x) => { const t = Date.now(); await go(x); await open(); return Date.now() - t; };
const open = () => p.waitForFunction(() => window.game && document.getElementById('load').hidden, null, { polling: 100 }), close = () => c.close(), shot = (n) => p.screenshot({ path: `${out}/${w}x${h}_${n}.png` });
const whole = (v = 'Offline ready') => p.waitForFunction((v) => document.getElementById('kept')?.textContent === v, v, { polling: 200, timeout: 120000 }), kept = (x) => p.evaluate(async (x) => (await (await caches.open('mythos-home')).match(new URL(`kept/${x}`, location.origin + location.pathname)))?.text(), x);
const until = async (f, ms = 40000) => { for (const t = Date.now(); Date.now() - t < ms; await wait(200)) if (await f()) return; throw new Error(`waited too long for ${f}`); }, which = () => p.evaluate(() => [document.querySelector('meta[name=version]')?.content ?? 'A', globalThis.rulesOf ?? 'A'].join(''));
const same = (l, some = Object.keys(l.files)) => p.evaluate(async ([files, some]) => { const wrong = []; for (const n of some) { const r = await fetch(n).catch(() => null), m = r?.ok && [...new Uint8Array(await crypto.subtle.digest('SHA-256', await r.arrayBuffer()))].slice(0, 16).map((x) => x.toString(16).padStart(2, '0')).join(''); if (m !== files[n][0]) wrong.push(n); } return wrong; }, [l.files, some]);
const state = () => p.evaluate(() => (game.d ? JSON.stringify({ turn: game.d.turn, player: game.d.player, side: game.d.side }) : '')), mine = () => p.waitForFunction(() => game.d && !game.busy && (game.d.player === game.me || game.d.winner !== null), null, { polling: 200 });

const still = () => p.evaluate(() => game.world.stop()); // the pictures are drawn without a graphics card here and would leave no time for the rest
const duel = async () => {
  await p.tap('#play'); await p.waitForSelector('#meet:not([hidden])'); await p.waitForFunction(() => { const b = document.getElementById('ready'); if (!document.getElementById('meet').hidden && !b.disabled) b.click(); return game.d && !document.body.classList.contains('choosing') && document.getElementById('meet').hidden; }, null, { polling: 500 });
  await p.evaluate(() => { game.pace = 0.1; }); await mine(); await p.evaluate(() => game.act({ a: 'finish' })); await mine(); await wait(1500); await mine();
};
// What a phone does that runs out of space: every store of the page goes at once.
const clear = async () => { if (c.clear) return c.clear(); const s = await c.newCDPSession(p); await s.send('Storage.clearDataForOrigin', { origin: new URL(url).origin, storageTypes: 'local_storage,session_storage,indexeddb,cache_storage,service_workers,file_systems,websql,shader_cache' }); await close(); };
const PART = {
 async main() {
  let ms = await start(); need(await which() === 'AA', `first start, ${ms} ms, ${(bytes / 1e6).toFixed(1)} MB came for it`); await whole(); need(bytes < 200e6, `${(bytes / 1e6).toFixed(0)} MB came until all is here`); need(await kept('next') === A.version, `all ${Object.keys(A.files).length} files are kept, ${(await p.evaluate(async () => (await navigator.storage?.estimate())?.usage ?? 0) / 1e6).toFixed(0)} MB on the device`); await shot('1_first');
  await p.evaluate(() => document.querySelector('#p-home .gear').click()); await p.waitForTimeout(500); await shot('2_settings'); need(await p.evaluate(() => { const r = document.getElementById('kept').getBoundingClientRect(), q = document.querySelector('#setup .slab').getBoundingClientRect(); return r.width > 40 && r.left >= q.left && r.right <= q.right && r.bottom <= q.bottom && [...document.querySelectorAll('#setup .foot button')].every((b) => { const x = b.getBoundingClientRect(); return !x.width || x.left >= r.right || x.right <= r.left || x.top >= r.bottom || x.bottom <= r.top; }); }), 'its line in the settings lies free'); await close();

  await down(); asked.length = 0; ms = await start(); need(await which() === 'AA', `second start with both servers shut, ${ms} ms`); need(!(await same(A)).length, 'every file of the list comes out of the memory, right to the byte'); need(await p.evaluate(() => document.getElementById('kept')?.textContent) === 'Offline ready', 'and the settings say so'); await shot('3_offline');
  await duel(); const was = await state(); await shot('4_duel'); need(JSON.parse(was).turn >= 2, `a duel without a network, turn ${JSON.parse(was).turn}`); await close();
  ms = await start(); await p.waitForFunction(() => game.d); await wait(1000); need(await state() === was, `closed and started again without a network: the same duel, card for card (${ms} ms)`); await p.waitForFunction(() => document.getElementById('meet').hidden && !document.body.classList.contains('choosing')); await wait(1500); await shot('5_goes_on'); need(!asked.length, 'nobody was asked'); await close();

 },
 async swap() { // a new version, and a duel that goes on through it
  await start(); await whole(); await close(); await start(); await p.evaluate(() => { game.begin('Dragon', 'Fish', 3, 0); game.fast = true; }); await mine(); await p.evaluate(() => game.act({ a: 'finish' })); await mine(); const was = await state(); await close();
  served = 'B'; await start(); await still(); need(await which() === 'AA', 'the website has version B: this start still plays A'); await until(async () => await kept('next') === B.version);
 
  need(!(await same(A, [...A.main, MODEL])).length, 'and every file of A, also what B has changed or no longer has'); need(await state() === was, 'the duel is still there'); await close(); await down();
  await start(); await still(); need(await which() === 'BB', 'the next start plays B, even without a network'); await p.waitForFunction(() => game.d); await wait(800); need(await state() === was, 'and goes on with the duel'); need(!(await same(B)).length, 'every file is one of B'); await wait(500); await close();
  await wait(8000); await start(); await wait(1500); const left = await p.evaluate(async () => (await (await caches.open('mythos-home')).keys()).map((k) => k.url.split('/').at(-1))); need(![A.files['index.html'][0], A.files[MODEL][0], A.files[LOST][0], A.version].some((x) => left.includes(x)), 'what only A had is thrown away'); await close(); await up();

 },
 async half() { // the website moves on while only half of A is here
      served = 'A'; slow = 400; await start({ box: 'half' }); await until(() => kept('next')); await close(); await start({ box: 'half' }); slow = 0; need(await p.evaluate(() => !!navigator.serviceWorker.controller), `the keeper hands out this start: ${await kept('now')}`); need(await which() === 'AA' && !(await p.evaluate(async (m) => !!(await (await caches.open('mythos-home')).match(new URL(`kept/${m}`, location.origin + location.pathname))), A.files[MODEL][0])), 'half of A is here'); served = 'B';
      await p.evaluate((m) => { fetch(m).then((r) => r.arrayBuffer()).then(() => { window.mixed = 1; }, () => {}); }, MODEL); await p.waitForFunction(() => document.querySelector('meta[name=version]')?.content === 'B', null, { polling: 200 }); await open(); need(await which() === 'BB', 'a model of A that the website no longer has is refused, and the game starts anew with B by itself'); await whole(); need(!(await same(B)).length, 'all of B, nothing of A'); await close();
 },
 async cut() { // a new version arrives by halves: A stays whole
      served = 'A'; await start({ box: 'cut' }); await whole(); await close(); served = 'B'; const real = changed[MODEL]; delete changed[MODEL]; /* the file is still the old one: a website half way through its change */ await start({ box: 'cut' }); await wait(6000); need(await kept('next') !== B.version, 'a website half way through its change: B is not taken'); await close(); await start({ box: 'cut' }); need(await which() === 'AA' && !(await same(A)).length, 'and A plays on, whole'); await close(); changed[MODEL] = real;
      await start({ box: 'cut' }); await until(async () => await kept('next') === B.version); await close(); await start({ box: 'cut' }); need(await which() === 'BB', 'once it is whole, B comes'); await close();
      plain = true; served = 'A'; await start({ box: 'cut' }); const none = () => p.evaluate(async () => !(await (await caches.open('mythos-home')).keys()).length); await until(async () => !(await kept('now'))); await wait(1000); await close(); await start({ box: 'cut' }); await wait(3000); await close(); /* what the last page of the keeper still put back goes with the next start */ await start({ box: 'cut' }); need(await which() === 'AA' && await none() && (o.engine === 'webkit' || await p.evaluate(async () => !(await navigator.serviceWorker.getRegistration()))), 'a website that takes all this back is followed: nothing is kept any more') /* in Safari's engine the keeper may stay, with nothing to hand out; part=stop takes it away there too */; await close(); plain = false;
 },
 async link() { // who only opens the link
      asked.length = 0; await start({ box: 'link', icon: false }); await wait(3000); const l = await p.evaluate(async () => [(await navigator.serviceWorker.getRegistrations()).length, (await caches.keys()).join(), !!document.getElementById('kept')]); need(!l[0] && !l[1].includes('home') && !l[2], 'who only opens the link gets no keeper, no box, no line in the settings');
      const more = [...new Set(asked)].filter((f) => /home|kept|sw\.js|webmanifest/.test(f)); need(!more.length, `and loads nothing of it${more.length ? `: ${more.join(' ')}` : ''}`); await close();
 },
 async away() { // back after half a minute in another app
  const later = (ms) => p.evaluate(async (ms) => { window.same = 1; const now = Date.now, set = (x) => { Object.defineProperty(document, 'hidden', { value: x, configurable: true }); document.dispatchEvent(new Event('visibilitychange', { bubbles: true })); }; set(true); Date.now = () => now() + ms; set(false); }, ms), begun = async () => { await start({ box: 'away' }); await still(); await until(async () => await kept('next') === B.version); };
  await start({ box: 'away' }); await whole(); await close(); served = 'B'; await begun(); await later(5e3); await wait(3000); need(await p.evaluate(() => window.same) && await which() === 'AA', 'B lies ready, back after 5 seconds: nothing happens');
  await later(4e4); await p.waitForFunction(() => !window.same && document.querySelector('meta[name=version]')?.content === 'B', null, { polling: 200 }); await open(); need(await which() === 'BB', 'back after 40 seconds, at home: B by itself, its rules too'); await close();
  served = 'A'; await start({ box: 'away2' }); await whole(); await close(); served = 'B'; await start({ box: 'away2' }); await p.evaluate(() => { window.same = 1; game.begin('Dragon', 'Fish', 3, 0); game.fast = true; }); await mine(); await until(async () => await kept('next') === B.version); await p.evaluate(() => game.act({ a: 'finish' })); await mine(); const was = await state();
  await later(4e4); await wait(5000); need(await p.evaluate(() => window.same) && await which() === 'AA' && await state() === was, 'in the middle of a duel B arrives, and back after 40 seconds: no new start, the duel stands as it was'); await p.evaluate(() => game.act({ a: 'finish' })); await mine(); const then = await state(); need(then !== was, 'and goes on with A'); await close();
  await start({ box: 'away2' }); await p.waitForFunction(() => game.d); need(await which() === 'BB' && await state() === then, 'closed and started: B, with the same duel'); await close();
 },
 async lost() { // the phone throws everything away
  await start({ box: 'lost' }); await whole(); await close(); await start({ box: 'lost' }); await p.evaluate(() => caches.delete('mythos-home')); await wait(500); const [name] = Object.keys(A.files).filter((f) => f.endsWith('_web.glb')); need(!(await same(A, [name])).length, 'the files vanish while the game is open: it takes them from the website'); await close();
  await start({ box: 'lost' }); await still(); need(await which() === 'AA', 'the keeper is there, its files are gone: the game starts from the website'); await whole(); await close(); await start({ box: 'lost' }); need(await p.evaluate(() => !!navigator.serviceWorker.controller) && !(await same(A)).length, 'and everything is here again'); await clear();
  await start({ box: 'lost' }); need(await which() === 'AA' && await p.evaluate(() => !navigator.serviceWorker.controller), 'keeper, files and saves are gone: it starts like the first time'); await still(); await whole(); await close();
 },
 async before() { // the game as it was before is open while this one arrives
  plain = true; age = 1; await start({ box: 'before' }); need(!(await p.evaluate(() => navigator.serviceWorker.getRegistrations())).length && !asked.includes('sw.js'), 'the old game is open'); await p.evaluate(() => { window.same = 1; game.begin('Dragon', 'Fish', 3, 0); game.fast = true; }); await mine();
  plain = false; await p.evaluate(() => game.act({ a: 'finish' })); await mine(); const was = await state(); need(await p.evaluate(() => window.same && !navigator.serviceWorker.controller), `the new one arrives, the old one plays on, turn ${JSON.parse(was).turn}`); await close(); await wait(1500);
  await start({ box: 'before' }); await p.waitForFunction(() => game.d); need(await state() === was, 'the next start has the same duel'); await still(); await whole(); await close(); await start({ box: 'before' }); await still(); need(await p.evaluate(() => !!navigator.serviceWorker.controller) && !(await same(A)).length, 'and the keeper with all files of the new one'); await close();
 },
 async stop() { // the way back: HOME_STOP=1 bash tools/release.sh
  const gone = () => p.evaluate(async () => !(await (await caches.open('mythos-home')).keys()).length && !(await navigator.serviceWorker.getRegistrations()).length && !navigator.serviceWorker.controller);
  await start({ box: 'stop' }); await whole(); await close(); await start({ box: 'stop' }); await p.evaluate(() => { game.begin('Dragon', 'Fish', 3, 0); game.fast = true; }); await mine(); await p.evaluate(() => game.act({ a: 'finish' })); await mine(); const was = await state(); await close();
  stop = true; await start({ box: 'stop' }).catch(() => {}); await until(() => gone().catch(() => false)); await open(); await p.waitForFunction(() => game.d); need(await state() === was, 'the switch is thrown: at the next start the keeper and its files are gone, the duel is there'); await close();
  asked.length = 0; await start({ box: 'stop' }); await wait(3000); need(await gone() && asked.includes('kept.json') && !asked.includes('sw.js'), 'from then on the plain website, nobody signs on again'); await close();
  stop = false; await start({ box: 'stop' }); await still(); await whole(); need(true, 'switched on again: everything comes back'); await p.evaluate(async ([m]) => { await (await caches.open('mythos-home')).put(new URL(`kept/${m}`, location.origin + location.pathname), new Response('<title>broken</title>', { headers: { 'content-type': 'text/html' } })); }, A.files['index.html']); await close();
  stop = true; await go({ box: 'stop' }); await until(() => gone().catch(() => false)); await open(); need(await which() === 'AA', 'even a kept version that does not start at all is freed by it'); await close(); stop = false;
 },
};
try { await PART[o.part ?? 'main'](); } catch (e) { need(false, e.stack.slice(0, 500)); console.log('     ', await Promise.race([wait(5000), p.evaluate(async () => JSON.stringify({ body: document.body.className, kept: document.getElementById('kept')?.textContent, box: await Promise.all((await (await caches.open('mythos-home')).keys()).map((k) => k.url.split('/kept/')[1]).filter((k) => /^(now|next|soon|list|page)/.test(k)).map(async (k) => [k, k.startsWith('list') ? '' : await (await (await caches.open('mythos-home')).match(new URL(`kept/${k}`, location.origin + location.pathname))).text()])) }))]).catch((x) => x.message)); await shot('failed').catch(() => {}); }
need(!errs.length, `no errors in the page ${errs.join('\n')}`); await c.close().catch(() => {}); await down().catch(() => {}); fs.rmSync(tmp, { recursive: true, force: true }); process.exit(bad ? 1 : 0);

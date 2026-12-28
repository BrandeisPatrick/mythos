// The version on the Home Screen: brings the whole game to the device, bit by bit, so that it starts without a network, and makes a new version ready for the next start.
// index.html loads this only there. What lies where, and who hands it out: sw.js. Without kept.json (a plain checkout) nothing happens at all.
const base = new URL('../', import.meta.url), BOX = 'mythos-home', at = (x) => new URL(`kept/${x}`, base).href, wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const markOf = async (b) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 16).map((x) => x.toString(16).padStart(2, '0')).join('');
const atHome = () => document.body.classList.contains('choosing'), loading = () => document.body.classList.contains('loading');
let box, urgent = false, tries = 0, state = '', part = 0;

// One line in the settings: how much of the game is here.
function say() {
  let e = document.getElementById('kept'); if (!e) { e = document.createElement('p'); e.id = 'kept'; e.setAttribute('role', 'status'); const s = document.createElement('style'); s.textContent = '#kept{position:absolute;top:1.3rem;left:1.8rem;margin:0;font-weight:700;font-size:max(12px,1.3rem);line-height:1;opacity:.8;white-space:nowrap}@media(orientation:portrait){#kept{top:auto;bottom:calc(100% + 1.4rem);left:.6rem}}'; document.head.append(s); document.querySelector('#setup .slab')?.append(e); }
  const t = state === 'full' ? 'No space left' : part >= 1 ? 'Offline ready' : `Offline ${Math.floor(part * 100)} %`; if (e.textContent !== t) e.textContent = t;
}
// How much of the version that is played lies here, before the website is asked: without a network nobody else would say it.
async function here() {
  const now = await (await box.match(at('now')))?.text(), l = now && await (await box.match(at(`list/${now}`)))?.json(); if (!l) return;
  const have = new Set((await box.keys()).map((k) => k.url)), all = Object.values(l.files), size = (a) => a.reduce((n, [, x]) => n + x, 0); part = size(all.filter(([m]) => have.has(at(m)))) / size(all);
}
async function one(name, [mark]) {
  const own = !name.startsWith('https:'), url = own ? new URL(name.split('/').map(encodeURIComponent).join('/') + (navigator.serviceWorker.controller ? '?kept' : ''), base) : name; // ?kept: from the website itself, not what sw.js gives this page
  for (const cache of ['default', 'reload']) { const r = await fetch(url, { cache }); if (!r.ok) throw new Error(`${r.status} for ${name}`); const b = await r.arrayBuffer(); if (await markOf(b) !== mark) continue; await box.put(at(mark), new Response(b, { headers: { 'content-type': r.headers.get('content-type') ?? 'application/octet-stream' } })); return; }
  throw new Error(`another version: ${name}`);
}
// Brings what is missing of these files; stops and says no when the website moves on or the line is cut.
async function bring(l, names) {
  const have = new Set((await box.keys()).map((k) => k.url)), lacks = (n) => !have.has(at(l.files[n][0])), size = (a) => a.reduce((n, x) => n + l.files[x][1], 0), all = Object.keys(l.files), sum = size(all), miss = names.filter(lacks); let gone = size(all.filter(lacks)), bad = null; const see = () => { part = 1 - gone / sum; say(); }; see();
  await Promise.all([0, 1, 2].map(async (i) => { while (miss.length && !bad) {
    if (!urgent && i && !atHome()) { await wait(1500); continue; } // while a duel is on, one at a time
    const n = miss.shift(); try { await one(n, l.files[n]); gone -= l.files[n][1]; see(); } catch (e) { bad = e; }
  } }));
  if (bad) throw bad;
}
async function round() {
  const r = await fetch(new URL('kept.json', base), { cache: 'no-store' }), now = await (await box.match(at('now')))?.text();
  if (r.status === 404) { // the website no longer offers this: back to the plain page, the saved duel stays. Asked twice, for a website that is just being changed also says 404
    if ((navigator.serviceWorker.controller || (await box.keys()).length /* a page that was still open may have put files back */) && !(await (await fetch(base, { cache: 'no-store' })).text()).includes('manifest.webmanifest')) { for (const s of await navigator.serviceWorker.getRegistrations()) if (s.scope === base.href) await s.unregister(); await caches.delete(BOX); } return 'none';
  }
  if (!r.ok) throw new Error(`${r.status}`); const l = await r.json(); if (l.form !== 1) return 'none'; const all = Object.keys(l.files);
  await navigator.serviceWorker.register(new URL('sw.js', base), { scope: base.pathname, updateViaCache: 'none' });
  if (!await box.match(at(`list/${l.version}`))) await box.put(at(`list/${l.version}`), new Response(JSON.stringify(l))); await box.put(at('soon'), new Response(l.version)); // so that nobody sweeps away what is coming
  const next = () => box.put(at('next'), new Response(l.version)), had = now && now !== l.version ? (await (await box.match(at(`list/${now}`)))?.json())?.files : null, have = new Set((await box.keys()).map((k) => k.url));
  // First what every start needs. A new version is ready when it has that and everything the present one had here.
  const need = [...new Set([...l.main, ...(had && !urgent ? all.filter((n) => had[n] && have.has(at(had[n][0]))) : [])])];
  await bring(l, need); if (now !== l.version) await next(); if (urgent) {
    if (now !== l.version) { urgent = false; location.reload(); return 'again'; }
    if (++tries < 6) throw new Error('the new list is not here yet'); urgent = false; tries = 0; // this round began with the old list: asked again in a moment, but not for ever
  }
  await bring(l, all); return 'whole';
}
export async function home() {
  if (!navigator.serviceWorker || !globalThis.caches || !crypto.subtle) return; box = await caches.open(BOX); navigator.storage?.persist?.().catch(() => {});
  if (navigator.serviceWorker.controller) caches.delete('mythos-monsters'); // game/read.js kept monsters there before; they are all here now
  let wake = () => {}, last = 0, hid = 0;
  navigator.serviceWorker.addEventListener('message', (e) => { if (e.data !== 'old' || urgent) return; let t = 0; try { t = +sessionStorage['mythos-moved'] || 0; } catch {} if (Date.now() - t < 6e4) return; try { sessionStorage['mythos-moved'] = Date.now(); } catch {} urgent = true; wake(); });
  addEventListener('online', () => wake());
  // Back after a while, at home and nothing open: a new version that lies ready starts now, as if the game had been closed.
  addEventListener('visibilitychange', async () => { if (document.hidden) { hid = Date.now(); return; } if (Date.now() - last > 6e5) wake(); if (Date.now() - hid > 3e4 && atHome() && !loading() && !document.querySelector('.sheet:not([hidden]),.ask:not([hidden]),#meet:not([hidden]),#over:not([hidden])') && !sessionStorage['mythos-room'] && await box.match(at('next'))) location.reload(); });
  while (loading()) await wait(500); await here().catch(() => {}); say();
  for (let i = 0; ;) {
    let ms = 36e5; try { state = await round(); if (state === 'none') return document.getElementById('kept')?.remove(); if (state === 'again') continue; i = 0; last = Date.now(); say(); }
    catch (e) { state = e.name === 'QuotaExceededError' ? 'full' : 'cut'; console.info('Home Screen:', e.message); if (state === 'full') say(); else ms = Math.min(3e5, 4000 * 2 ** i++); }
    if (urgent) ms = Math.min(ms, 4000);
    await Promise.race([wait(ms), new Promise((ok) => { wake = ok; })]);
  }
}
home();

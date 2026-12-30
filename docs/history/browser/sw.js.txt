// Hands the game out from the memory of the device, for the version on the Home Screen. game/home.js signs it on and fills the memory; whoever only opens the link never meets it.
// A version is a list (kept.json, written by tools/site.mjs): every file with the number of its content. A page gets all its files from one list, from its first to its last,
// and nothing whose content does not carry the number in the list. So two versions can never mix. What lies in the box:
//   kept/<number>       a file          kept/list/<version>   a list
//   kept/now            the version that is played             kept/next   one that is here and waits for the next start
//   kept/page/<id>      which version an open page plays
const BOX = 'mythos-home', at = (x) => new URL(`kept/${x}`, registration.scope).href, lists = new Map();
const box = () => caches.open(BOX), text = async (x) => (await (await box()).match(at(x)))?.text(), write = async (x, t) => (await box()).put(at(x), new Response(t));
const list = async (v) => { if (!v) return null; if (!lists.has(v)) { const t = await text(`list/${v}`); if (!t) return null; lists.set(v, JSON.parse(t)); } return lists.get(v); };
const markOf = async (b) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 16).map((x) => x.toString(16).padStart(2, '0')).join('');

addEventListener('install', () => skipWaiting()); // everything that counts lies in the box: a new keeper can take over at any moment
addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return; const u = new URL(e.request.url), base = new URL(registration.scope), own = u.origin === base.origin;
  if (e.request.mode === 'navigate') { if (own && [base.pathname, `${base.pathname}index.html`].includes(u.pathname)) e.respondWith(page(e)); return; }
  if (own && !u.pathname.startsWith(base.pathname)) return; const name = own ? decodeURIComponent(u.pathname.slice(base.pathname.length)) : u.href.split('?')[0];
  if (name === 'kept.json' || u.search === '?kept') return; // game/home.js looks for a new version
  e.respondWith(file(e, name).catch(() => Response.error()));
});

// The start: a version that has been made ready takes over here and nowhere else.
async function page(e) {
  let now = await text('now').catch(() => null); const next = await text('next').catch(() => null);
  if (next && await list(next)) { now = next; await write('now', next); await (await box()).delete(at('next')); }
  if (!await list(now)) return fetch(e.request);
  if (e.resultingClientId) await write(`page/${e.resultingClientId}`, `${now} ${Date.now()}`).catch(() => {});
  e.waitUntil(sweep().catch(() => {}));
  e.waitUntil(new Promise((ok) => { ask = ok; setTimeout(ok, 5000); /* for a page that asks for nothing more */ }).then(() => registration.update()).catch(() => {}));
  const r = await give(now, 'index.html'); return r?.ok ? new Response(dated(await r.text(), now, (await list(now)).files), { headers: { 'content-type': 'text/html; charset=utf-8' } }) : r ?? fetch(e.request);
}
// Scripts and styles get the version into their address. After a reload Safari's engine takes a script that it still has in its own memory without asking here,
// whatever the answer said about keeping it, and the page of a new version would run the rules of the old one. The list of addresses in index.html (importmap) holds for every import.
const dated = (t, v, files) => t.replace('"imports":{', (m) => m + Object.keys(files).filter((f) => /^(game|viewer)\/.*\.js$/.test(f)).map((f) => `"./${f}":"./${f}?v=${v}",`).join('')).replace(/(<link\b[^>]*\bhref="(?:game|viewer)\/[^"?]+\.(?:js|css))"/g, `$1?v=${v}"`);
// Is there a new keeper? The browser itself looks only now and then, but the way back (tools/home-stop.js) must reach everybody at the next start.
// Asked with the first file of a page: before that no page belongs to this keeper yet, and Chromium holds the question back.
// And nothing here may wait longer than it must: a new keeper takes over only when this one has no work left.
let ask = () => {};
async function file(e, name) {
  if (e.clientId) ask();
  const v = (e.clientId && pages.get(e.clientId)) || (e.clientId && (await text(`page/${e.clientId}`))?.split(' ')[0]) || await text('now'); if (v && e.clientId) pages.set(e.clientId, v);
  return (await give(v, name, e)) ?? fetch(e.request);
}
const pages = new Map();
// -> an answer, or nothing for what is not in the list (then the network has it)
async function give(v, name, e) {
  const l = await list(v), [mark] = l?.files[name] ?? []; if (!mark) return null;
  const b = await box(), hit = await b.match(at(mark)); if (hit) return hit;
  const own = !/^https:/.test(name), url = own ? new URL(name.split('/').map(encodeURIComponent).join('/'), registration.scope).href : name;
  const type = (r) => ({ headers: { 'content-type': r.headers.get('content-type') ?? 'application/octet-stream' } });
  if (name.endsWith('.glb') && e && self.TransformStream) { // a monster passes through while it arrives, so that the loading bar moves; if at its end it is another one than the list says, it breaks off
    const r = await fetch(url, { cache: 'no-cache', signal: e.request.signal }); if (!r.ok || !r.body) { if (r.status === 404) old(); return r; } const parts = [];
    return new Response(r.body.pipeThrough(new TransformStream({
      transform(x, c) { parts.push(x); c.enqueue(x); },
      async flush(c) { const all = await new Blob(parts).arrayBuffer(); if (await markOf(all) !== mark) { old(); c.error(new Error(`another version: ${name}`)); return; } await b.put(at(mark), new Response(all, type(r))).catch(() => {}); },
    })), type(r));
  }
  for (const cache of ['default', 'reload']) { // the second time past whatever the browser itself still keeps
    const r = await fetch(url, { cache }); if (!r.ok) { if (r.status === 404) old(); return r; } const all = await r.arrayBuffer(); if (await markOf(all) !== mark) continue;
    await b.put(at(mark), new Response(all, type(r))).catch(() => {}); return new Response(all, type(r));
  }
  old(); return Response.error();
}
// The website has moved on and no longer has a file of the version that is played: the page fetches the new one at once.
const old = async () => { for (const c of await clients.matchAll({ type: 'window' })) c.postMessage('old'); };

// Whatever no version needs any more goes. An open page keeps its version.
async function sweep() {
  const b = await box(), root = at(''), names = (await b.keys()).map((k) => k.url.slice(root.length)), live = new Set((await clients.matchAll({ type: 'window', includeUncontrolled: true })).map((c) => c.id)), keep = new Set([await text('now'), await text('next'), await text('soon')].filter(Boolean));
  for (const n of names) if (n.startsWith('page/')) { const [v, t] = (await text(n)).split(' '); if (live.has(n.slice(5)) || Date.now() - t < 1e4) keep.add(v); else await b.delete(at(n)); } // a page that is just opening does not count as open yet
  const good = new Set(); for (const v of keep) for (const [m] of Object.values((await list(v))?.files ?? {})) good.add(m);
  if (good.size) for (const n of names) if (n.startsWith('list/') ? !keep.has(n.slice(5)) : /^[0-9a-f]{32}$/.test(n) && !good.has(n)) { lists.delete(n.slice(5)); await b.delete(at(n)); }
}

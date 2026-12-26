// Counts what a duel asks of a phone: draw calls, triangles, passes, dots, memory, programs, and what is loaded before the first tap and the first monster.
// It counts the calls to WebGL itself, so any two versions of the game can be compared. It says nothing about speed: there is no graphics card here.
//   node tools/cost.mjs [w=844 h=390 dpr=3] [tier=weak|middle|strong] [n=0,4,10, nothing: only load] [load=1] [cpu=4] [shot=name] [root=<another checkout>] [ground=arena]
//                       [decks=Garden,Topology] [heavy=1] [fight=1]   heavy: the monsters with the most triangles of both decks, great forms and tokens as well; fight: also the dearest picture of every attack of the first side
// tier: opens the page with ?tier=..., nothing: whatever the game chooses. load: over a throttled line (1.6 Mbit/s, 150 ms), with the processor slowed down cpu times.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import zlib from 'node:zlib';
import { browser, types } from './sheet.mjs';

const o = { w: 844, h: 390, dpr: 3, n: '0,4,10', cpu: 1, ground: 'arena', decks: 'Dragon,Fish', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }, own = path.resolve(import.meta.dirname, '..'), root = path.resolve(o.root ?? own);
// Like GitHub Pages: text goes over the line compressed.
const s = await new Promise((ok) => { const h = http.createServer((q, a) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { a.writeHead(404); return a.end(); } const type = types[path.extname(f)] ?? 'application/octet-stream', text = /text|json|gltf/.test(type), b = fs.readFileSync(f); a.writeHead(200, { 'content-type': type, 'cache-control': 'max-age=600', ...(text ? { 'content-encoding': 'gzip' } : {}) }); a.end(text ? zlib.gzipSync(b) : b); }).listen(0, '127.0.0.1', () => ok({ url: `http://127.0.0.1:${h.address().port}`, close: () => { h.closeAllConnections(); h.close(); } })); });
const b = await browser(), errs = [], mb = (x) => +(x / 1e6).toFixed(1);

// In the page: every call that costs something is counted before it goes through.
function spy() {
  const P = WebGL2RenderingContext.prototype, on = (k, f) => { const was = P[k]; P[k] = function (...a) { f.call(this, a); return was.apply(this, a); }; }, tex = new Map(), rb = new Map(), buf = new Map(), prog = new Map(), src = new Map(), bound = {}, S = { draws: 0, tris: 0, passes: 0, dots: 0, shadowDraws: 0, shadowTris: 0, uploads: 0 };
  let fb = null, rbo = null, unit = 0, view = [0, 0, 0, 0], fresh = true; const dims = new Map();
  const size = (f) => ({ 0x8058: 4, 0x8C43: 4, 0x881A: 8, 0x8814: 16, 0x8229: 1, 0x822B: 2, 0x822D: 2, 0x822F: 4, 0x81A5: 2, 0x81A6: 4, 0x8CAC: 4, 0x88F0: 4, 0x8C3A: 4, 0x8CAD: 8, 0x8059: 4 }[f] ?? 4), chain = (w, h, l) => { let n = 0; for (let i = 0; i < l; i++) n += Math.max(1, w >> i) * Math.max(1, h >> i); return n; };
  const key = (t) => `${unit} ${t >= 0x8515 && t <= 0x851A ? 0x8513 : t}`, cur = (t) => bound[key(t)];
  on('activeTexture', ([u]) => { unit = u; }); on('bindTexture', ([t, x]) => { bound[key(t)] = x; });
  on('texStorage2D', ([t, l, f, w, h]) => { const x = cur(t); if (x) { tex.set(x, chain(w, h, l) * size(f) * (t === 0x8513 ? 6 : 1)); dims.set(x, `${w}x${h}${l > 1 ? ' mips' : ''} ${f.toString(16)}`); } }); on('texStorage3D', ([t, l, f, w, h, d]) => { const x = cur(t); if (x) { tex.set(x, chain(w, h, l) * size(f) * d); dims.set(x, `${w}x${h}x${d}`); } });
  on('texImage2D', (a) => { const x = cur(a[0]); if (!x) return; const [w, h] = a.length > 6 ? [a[3], a[4]] : [a[5].width ?? 0, a[5].height ?? 0]; if (a[1] === 0) tex.set(x, w * h * size(a[2])); S.uploads++; }); on('texSubImage2D', () => { S.uploads++; }); on('texSubImage3D', () => { S.uploads++; }); on('deleteTexture', ([x]) => tex.delete(x));
  on('bindRenderbuffer', ([, x]) => { rbo = x; }); on('renderbufferStorage', ([, f, w, h]) => rb.set(rbo, w * h * size(f))); on('renderbufferStorageMultisample', ([, n, f, w, h]) => { rb.set(rbo, w * h * size(f) * n); }); on('deleteRenderbuffer', ([x]) => rb.delete(x));
  const ab = {}; on('bindBuffer', ([t, x]) => { ab[t] = x; }); on('bufferData', ([t, d]) => buf.set(ab[t], typeof d === 'number' ? d : d?.byteLength ?? 0)); on('deleteBuffer', ([x]) => buf.delete(x));
  on('shaderSource', ([x, t]) => src.set(x, t.length)); on('attachShader', ([p, x]) => prog.set(p, (prog.get(p) ?? 0) + (src.get(x) ?? 0))); on('deleteProgram', ([p]) => prog.delete(p));
  on('bindFramebuffer', ([t, x]) => { if (t === 0x8CA8) return; if (x !== fb) { fb = x; fresh = true; } }); on('viewport', (a) => { view = a; });
  const draw = (mode, n, k = 1) => { const t = mode === 4 ? n / 3 * k : 0, sh = fb && view[2] === view[3] && view[2] >= 512; S.draws++; S.tris += t; if (sh) { S.shadowDraws++; S.shadowTris += t; } if (fresh) { fresh = false; S.passes++; S.dots += view[2] * view[3]; } };
  on('drawElements', ([m, n]) => draw(m, n)); on('drawArrays', ([m, , n]) => draw(m, n)); on('drawElementsInstanced', ([m, n, , , k]) => draw(m, n, k)); on('drawArraysInstanced', ([m, , n, k]) => draw(m, n, k));
  const sum = (m) => [...m.values()].reduce((a, x) => a + x, 0);
  window.spied = { get list() { const m = {}; for (const [x, n] of tex) { const k = dims.get(x) ?? '?'; (m[k] ??= [0, 0])[0]++; m[k][1] += n; } return Object.entries(m).sort((a, b) => b[1][1] - a[1][1]).slice(0, 14).map(([k, [n, b]]) => `${n} of ${k}: ${(b / 1e6).toFixed(1)}`).join(' | '); }, zero() { for (const k in S) S[k] = 0; fresh = true; }, get frame() { return { ...S }; }, get kept() { return { textures: sum(tex), pictures: tex.size, buffers: sum(rb), shapes: sum(buf), programs: prog.size, source: sum(prog) }; } };
}
async function open(load) {
  const c = await b.newContext({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +o.dpr, hasTouch: true, isMobile: +o.w < 1000 }), p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|404/.test(m.text()) && errs.push(m.text().slice(0, 300)));
  await p.addInitScript(spy); const sums = { n: 0, bytes: 0 }; p.sums = sums; p.seen = [];
  // three.js comes from the CDN in the real game; here from node_modules through our own server, so that it is throttled and counted as well.
  await p.route('https://cdn.jsdelivr.net/**', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return r.fulfill({ path: path.join(own, 'node_modules/three', m[1]), contentType: 'text/javascript' }); });
  const cdp = await c.newCDPSession(p); await cdp.send('Network.enable'); const url = new Map(); cdp.on('Network.responseReceived', (e) => url.set(e.requestId, e.response.url)); cdp.on('Network.loadingFinished', (e) => { let n = e.encodedDataLength; const u = url.get(e.requestId) ?? '', m = u.match(/npm\/three@[^/]+\/(.*)$/); if (m) n = zlib.gzipSync(fs.readFileSync(path.join(own, 'node_modules/three', m[1]))).length; sums.n++; sums.bytes += n; p.seen.push([u.replace(/^.*?\/\/[^/]+\//, ''), n]); });
  if (load) { await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }); await cdp.send('Emulation.setCPUThrottlingRate', { rate: +o.cpu }); }
  p.start = Date.now(); await p.goto(`${s.url}/index.html${o.tier ? `?tier=${o.tier}` : ''}`, { timeout: 180000 }); return p;
}
try {
  if (o.load) {
    const p = await open(true); await p.waitForFunction(() => window.game && !document.getElementById('play').disabled, null, { timeout: 180000 }); const tap = { ...p.sums, seconds: (Date.now() - p.start) / 1000 }, say = (x) => `${mb(x.bytes)} MB in ${x.n} files, ${x.seconds.toFixed(1)} s`; console.log(`before the first tap: ${say(tap)}`); if (o.load === 'list') for (const [u, n] of p.seen) console.log('  ', (n / 1000).toFixed(0).padStart(6), 'kB', u); if (o.tap) throw null;
    await p.click('#play'); await p.waitForFunction(() => game.d && document.getElementById('meet').hidden, null, { timeout: 170000 });
    const first = { ...p.sums, seconds: (Date.now() - p.start) / 1000 };
    console.log(`before the first card of a duel: ${say(first)}`);
    await p.context().close();
  }
  if (o.n === '') throw null;
  const p = await open(false); await p.waitForFunction(() => window.game, null, { timeout: 60000 }); if (o.show) { await p.waitForFunction(() => document.getElementById('load').hidden, null, { timeout: 60000 }); }
  for (const n of o.n.split(',').map(Number)) {
    const r = await p.evaluate(async ([n, g, decks, heavy, fight]) => {
      const w = game.world; w.stop(); if (!window.begun) { window.begun = true; game.pace = 0.01; game.begin(...decks, 3); w.stop(); document.getElementById('tilt').hidden = document.getElementById('meet').hidden = true; window.C = Object.fromEntries((await (await fetch('assets/monsters/index.json')).json()).map((c) => [c.slug, c])); }
      await w.setGround(g); const of = (d) => Object.values(C).filter((c) => c.deck === d && c.web && (heavy || !c.extra)).sort((a, b) => (heavy ? b.tris - a.tris : a.level - b.level)), [A, B] = decks.map(of), pick = (l, k) => (heavy ? l : [l[0], l.at(-1), l[1], l[2], l[3]]).slice(0, k), f = [A, B].map((l, p) => { const x = pick(l, p ? n >> 1 : n - (n >> 1)); return [2, 1, 3, 0, 4].reduce((a, z, i) => { a[z] = x[i] ? { id: `${n} ${p} ${i}`, slug: x[i].slug, pos: i === 2 ? 'def' : 'atk', hidden: false } : null; return a; }, Array(5).fill(null)); });
      w.sync({ side: f.map((x, p) => ({ field: x, back: Array(5).fill(null), deck: game.d.side[p].deck, extra: game.d.side[p].extra, grave: [] })), cards: C, decks });
      await Promise.all(w.field.flat().filter(Boolean).map((x) => x.body)); await w.go(3.5, 0.05); w.draw(); const K = 2; spied.zero(); let t = 0; for (let i = 0; i < K; i++) { w.step(1 / 30); const a = performance.now(); w.shadows?.(); w.draw(); t += performance.now() - a; }
      const x = spied.frame; for (const k in x) x[k] = Math.round(x[k] / K); const kept = spied.kept, top = { draws: 0, tris: 0, passes: 0 }, who = {}; if (fight) for (const z of [0, 1, 2, 3, 4]) if (w.field[0][z] && w.field[1][2]) {
        let over = false; w.fight([0, z], [1, 2], { fall: [], close: true, harm: 1200 }).then(() => { over = true; }, () => { over = true; }); for (let i = 0; i < 400 && !over; i++) { w.step(1 / 30); if (i % 3 === 0) { spied.zero(); w.shadows?.(); w.draw(); const y = spied.frame; for (const k in top) if (y[k] > top[k]) { top[k] = Math.round(y[k]); who[k] = w.field[0][z].info.slug; } } await new Promise((ok) => setTimeout(ok, 0)); }
      }
      return { ...x, ...kept, top, who, tier: w.tier ?? '-', list: spied.list };
    }, [n, o.ground, o.decks.split(','), !!+o.heavy, !!+o.fight]);
    console.log(`${String(n).padStart(2)} monsters [${r.tier}]: ${r.draws} draws (${r.shadowDraws} shadow), ${(r.tris / 1000).toFixed(0)}k triangles (${(r.shadowTris / 1000).toFixed(0)}k shadow), ${r.passes} passes, ${mb(r.dots)} M dots | textures ${mb(r.textures)} MB in ${r.pictures}, buffers ${mb(r.buffers)} MB, shapes ${mb(r.shapes)} MB | ${r.programs} programs, ${(r.source / 1000).toFixed(0)}k letters`);
    if (+o.fight) console.log(`   in a fight at most ${r.top.draws} draws (${r.who.draws}), ${(r.top.tris / 1000).toFixed(0)}k triangles (${r.who.tris}), ${r.top.passes} passes`);
    if (o.list) console.log('   ', r.list);
    if (o.shot) { const f = path.join(own, 'build/look', `${o.shot}_${n}.png`); fs.mkdirSync(path.dirname(f), { recursive: true }); await p.screenshot({ path: f }); }
  }
  if (errs.length) { console.log('ERRORS', [...new Set(errs)].join('\n')); process.exitCode = 1; }
} catch (e) { if (e) console.log('FAILED', e.message, errs.join('\n')); if (e) process.exitCode = 1; } finally { await b.close(); s.close(); }

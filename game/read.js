// Brings monsters, grounds and graveyards into the memory of the device: fetched with a count of what has arrived, kept between visits, their pictures
// opened in just the size that is needed, and their parts joined, so that a monster takes as few drawings as possible.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

// ---- fetching. mark: what the content must be (git's own number of the file, written into the list of monsters by tools/site.mjs). Whatever is kept lies under
// that number and is checked against it first, so an old version can never come back; without a number nothing is kept.
const STORE = 'mythos-monsters', MOST = 60; // files, about a megabyte each
const store = () => (globalThis.caches && globalThis.crypto?.subtle && !globalThis.navigator?.serviceWorker?.controller /* on the Home Screen sw.js keeps everything */ ? caches.open(STORE).catch(() => null) : Promise.resolve(null));
async function markOf(b) { const head = new TextEncoder().encode(`blob ${b.byteLength}\0`), all = new Uint8Array(head.length + b.byteLength); all.set(head); all.set(new Uint8Array(b), head.length); return [...new Uint8Array(await crypto.subtle.digest('SHA-1', all))].map((x) => x.toString(16).padStart(2, '0')).join(''); }
// Two that ask for the same file at the same time share one download.
const shelf = new Map(), underway = new Map(); // shelf: what stock() brought and the device could not keep for itself
export async function grab(url, o = {}) {
  const have = shelf.get(url); if (have) { await null; o.part?.(1); return have.slice(0); } // never at once: whoever asks may still be writing down what it gets back
  const other = underway.get(url); if (other) { if (o.part) other.tell.add(o.part); try { const b = await other.p; o.part?.(1); return b.slice(0); } catch (e) { if (o.signal?.aborted) throw e; } } // it was given up by whoever began it: then on its own
  const tell = new Set(o.part ? [o.part] : []), me = { tell, p: bring(url, { ...o, part: (x) => { for (const f of tell) f(x); } }) }; underway.set(url, me); me.p.catch(() => {});
  try { return await me.p; } finally { if (underway.get(url) === me) underway.delete(url); }
}
async function bring(url, { mark = '', size = 0, part, stay = false, ...how }) {
  const box = mark ? await store() : null, key = `${url}?${mark}`;
  if (box) { const hit = await box.match(key).catch(() => null); if (hit) { const b = await hit.arrayBuffer(); part?.(1); return b; } }
  const q = await fetch(url, how); if (!q.ok) throw new Error(`${q.status} for ${url}`); let b;
  if (part && q.body?.getReader) {
    const all = size || (!q.headers.get('content-encoding') && +q.headers.get('content-length')) || 1.6e6, r = q.body.getReader(), l = []; let n = 0; // packed on the way: its length says nothing about ours
    for (;;) { const { done, value } = await r.read(); if (done) break; l.push(value); n += value.length; part(Math.min(0.98, n / all)); }
    const out = new Uint8Array(n); let at = 0; for (const x of l) { out.set(x, at); at += x.length; } b = out.buffer;
  } else b = await q.arrayBuffer();
  const keeps = box && markOf(b).then(async (m) => { if (!m.startsWith(mark)) return false; await box.put(key, new Response(b.slice(0))); const l = await box.keys(); for (const k of l.slice(0, Math.max(0, l.length - MOST))) await box.delete(k); return true; }).catch(() => false); // the oldest go
  if (stay && !(await keeps)) shelf.set(url, b); part?.(1); return b;
}
// Everything a duel may need is brought to the device before it begins, four files at a time; what fails is asked for again until it is there.
// list: [{ url, mark, size, pic }] in the order of their need; live(): whether anybody still waits. -> { part: 0..1, moved: when something last arrived, done }
export function stock(list, live = () => true) {
  const all = [...new Map(list.map((x) => [x.url, x])).values()], sum = all.reduce((n, x) => n + (x.size || 4e4), 0), got = new Map(), best = new Map(), names = new Set(all.map((x) => x.url)); for (const k of shelf.keys()) if (!names.has(k)) shelf.delete(k);
  const o = { part: 0, moved: performance.now(), done: !all.length, tries: 0 }, say = (x, n) => { if (n <= (got.get(x.url) ?? 0)) return; got.set(x.url, n); if (n > (best.get(x.url) ?? 0)) { best.set(x.url, n); o.moved = performance.now(); } /* on a line that is cut the browser hands out the same beginning of a file again and again: that is no progress */ o.part = Math.min(1, [...all].reduce((q, y) => q + (y.size || 4e4) * (got.get(y.url) ?? 0), 0) / sum); };
  const one = async (x) => {
    for (let i = 0; live(); i++) try {
      if (x.pic) { const im = new Image(); im.src = i ? `${x.url}${x.url.includes('?') ? '&' : '?'}again=${i}` : x.url; await im.decode(); }
      else if (x.plain) { const r = await fetch(x.url); if (!r.ok) throw new Error(`${r.status}`); await r.arrayBuffer(); } // the browser keeps it for the one who will ask
      else await grab(x.url, { mark: x.mark, size: x.size, stay: true, part: (n) => say(x, Math.min(0.99, n)) });
      return say(x, 1);
    } catch { o.tries++; got.set(x.url, 0); await new Promise((ok) => { const t = setTimeout(ok, Math.min(6000, 700 * 1.6 ** i)); addEventListener('online', () => { clearTimeout(t); ok(); }, { once: true }); }); }
  };
  const l = [...all]; o.all = Promise.all([0, 1, 2, 3].map(async () => { while (l.length && live()) await one(l.shift()); })).then(() => { if (all.every((x) => got.get(x.url) === 1)) { o.part = 1; o.done = true; } }); return o;
}
// What belongs to a version that is no longer in the list goes. cards: the list of monsters.
export async function tidy(cards, base) { const good = new Set(cards.filter((c) => c.mark).map((c) => new URL(`${base}${c.slug}/${c.web}?${c.mark}`, document.baseURI).href)); if (!good.size) return; const box = await store(); for (const k of (await box?.keys().catch(() => [])) ?? []) if (!good.has(k.url)) box.delete(k); }

// ---- pictures, opened in the size that is needed: decoding, sending and keeping cost no more than that. fit(slope, width) says how wide.
function wide(b) { // of a webp picture, from its first bytes
  const d = new DataView(b.buffer ?? b, b.byteOffset ?? 0, b.byteLength); if (d.byteLength < 30 || d.getUint32(8) !== 0x57454250) return 0; const k = d.getUint32(12);
  return k === 0x56503820 ? d.getUint16(26, true) & 0x3fff : k === 0x5650384c ? (d.getUint32(21, true) & 0x3fff) + 1 : k === 0x56503858 ? (d.getUint32(24, true) & 0xffffff) + 1 : 0;
}
export function reader(fit) {
  return new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).register((parser) => {
    const { json } = parser, from = (t) => { const x = json.textures?.[t?.index]; return x?.extensions?.EXT_texture_webp?.source ?? x?.source; }, slopes = new Set((json.materials ?? []).map((m) => from(m.normalTexture)));
    if (parser.textureLoader.isImageBitmapLoader) { // else an old Safari, which can do it only its own way
      const plain = parser.loadImageSource; parser.loadImageSource = function (i, loader) {
        const def = json.images[i]; if (def.bufferView === undefined) return plain.call(this, i, loader); if (this.sourceCache[i]) return this.sourceCache[i].then((t) => t.clone());
        const p = this.getDependency('bufferView', def.bufferView).then(async (b) => {
          const how = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, blob = new Blob([b], { type: def.mimeType }), w = wide(b), to = Math.round(fit(slopes.has(i), w || 4096)); let image = null;
          if (w > to) image = await createImageBitmap(blob, { ...how, resizeWidth: to, resizeQuality: 'high' }).catch(() => null); // the height follows
          const t = new THREE.Texture(image ?? await createImageBitmap(blob, how)); t.needsUpdate = true; t.userData.mimeType = def.mimeType; return t;
        });
        return (this.sourceCache[i] = p);
      };
    }
    return { name: 'mythos-sizes' };
  });
}

// ---- parts that look alike to the graphics card become one: skin, bone, cloth, hair and stone carry in their points what they are made of (game/surface.js), and
// everything that glows is drawn the same way. lean: only the far body stays, with only the points it needs.
const ALIKE = ['skin', 'bone', 'cloth', 'hair', 'stone'], kind = (o) => o.material.name.split(':')[0];
export const raw = (a) => (a.isInterleavedBufferAttribute ? { array: a.data.array, step: a.data.stride, from: a.offset } : { array: a.array, step: a.itemSize, from: 0 });
export function join(g, lean = false) {
  const groups = new Map(), all = []; g.scene.traverse((o) => { if (o.isMesh) all.push(o); }); g.lean = lean; g.worn = all.some((o) => o.material.name.startsWith('cloth'));
  for (const o of all) {
    const q = o.geometry, k = kind(o), fits = o.isSkinnedMesh && q.index && !Object.keys(q.morphAttributes).length && (k === 'glow' || (ALIKE.includes(k) && q.userData.paint)), a = Object.entries(q.attributes).sort(([x], [y]) => (x < y ? -1 : 1)).map(([n, x]) => `${n} ${x.itemSize} ${x.normalized} ${raw(x).array.constructor.name}`).join();
    const key = fits ? [k === 'glow' ? k : 'body', o.parent.uuid, o.skeleton.uuid, o.bindMatrix.elements, o.material.map?.source.uuid, o.material.normalMap?.source.uuid, a].join('|') : o.uuid; if (!groups.has(key)) groups.set(key, []); groups.get(key).push(o);
  }
  for (const l of groups.values()) if (l.length > 1 || (lean && l[0].geometry.userData.lists)) { l[0].geometry = one(l.map((o) => o.geometry), lean); for (const o of l.slice(1)) o.removeFromParent(); }
  return g;
}
function one(l, lean) {
  const near = [], far = [], picks = []; let n = 0;
  for (const q of l) {
    const ix = q.index.array, r = q.userData.lists ?? [[0, ix.length], [0, ix.length]], list = ([a, k]) => ix.subarray(a, a + k), count = q.attributes.position.count;
    if (lean) { const at = new Int32Array(count).fill(-1), pick = [], src = list(r[1]); for (const i of src) { if (at[i] < 0) { at[i] = pick.length; pick.push(i); } near.push(at[i] + n); } picks.push(pick); n += pick.length; }
    else { for (const i of list(r[0])) near.push(i + n); for (const i of list(r[1])) far.push(i + n); picks.push(null); n += count; }
  }
  const out = new THREE.BufferGeometry(); out.userData = { ...l[0].userData, lists: far.length ? [[0, near.length], [near.length, far.length]] : undefined };
  for (const [name, a] of Object.entries(l[0].attributes)) {
    const size = a.itemSize, to = new (raw(a).array.constructor)(n * size); let at = 0;
    l.forEach((q, i) => { const { array, step, from } = raw(q.attributes[name]), pick = picks[i], many = pick ? pick.length : q.attributes[name].count; for (let v = 0; v < many; v++) { const s = (pick ? pick[v] : v) * step + from; for (let c = 0; c < size; c++) to[at++] = array[s + c]; } });
    out.setAttribute(name, new THREE.BufferAttribute(to, size, a.normalized));
  }
  const Ix = n > 65535 ? Uint32Array : Uint16Array, ix = new Ix(near.length + far.length); ix.set(near); ix.set(far, near.length); out.setIndex(new THREE.BufferAttribute(ix, 1)); if (far.length) out.setDrawRange(0, near.length);
  return out;
}

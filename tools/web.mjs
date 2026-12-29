// Makes the light version of each model that the web pages load: <slug>_web.glb
//   node tools/web.mjs [slug ...]     no names = every monster whose model is newer than its light version
//   node tools/web.mjs far            writes the far body (see far) for every part that has none into the finished files, and changes nothing else in them
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, compactPrimitive, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import { paint } from './paint.mjs';
import { fill } from './fill.mjs';

// ---- a model in motion: where every point lies at chosen moments of its clips. The plain simplifier only knows the rest pose, where a tail
// or a tentacle is a straight tube that needs hardly any triangles; once it bends, they show as hard flat shards.
const mul = (a, b) => { const o = new Float64Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const trs = ([x, y, z], [a, b, c, d], [i, j, k]) => [(1 - 2 * (b * b + c * c)) * i, 2 * (a * b + c * d) * i, 2 * (a * c - b * d) * i, 0, 2 * (a * b - c * d) * j, (1 - 2 * (a * a + c * c)) * j, 2 * (b * c + a * d) * j, 0, 2 * (a * c + b * d) * k, 2 * (b * c - a * d) * k, (1 - 2 * (a * a + b * b)) * k, 0, x, y, z, 1];
function at(sampler, time) {
  const T = sampler.getInput().getArray(), out = sampler.getOutput(); let i = 0; while (i < T.length - 2 && T[i + 1] < time) i++;
  const a = out.getElement(i, []), b = out.getElement(Math.min(i + 1, T.length - 1), []), f = sampler.getInterpolation() === 'STEP' || T.length < 2 ? 0 : Math.min(1, Math.max(0, (time - T[i]) / (T[i + 1] - T[i]))), s = a.length === 4 && a.reduce((n, x, q) => n + x * b[q], 0) < 0 ? -1 : 1;
  const v = a.map((x, q) => x * (1 - f) + b[q] * f * s), n = v.length === 4 ? Math.hypot(...v) : 1; return v.map((x) => x / n);
}
const MOMENTS = { attack: [0.25, 0.45, 0.7], summon: [0.3, 0.6], defend: [0.4], idle: [0, 0.5] };
function poses(doc) { // for each moment: skin -> matrices of its joints
  const out = [];
  for (const clip of doc.getRoot().listAnimations()) for (const part of MOMENTS[clip.getName()] ?? []) {
    const ch = clip.listChannels().filter((c) => c.getTargetNode()), long = Math.max(...ch.map((c) => c.getSampler().getInput().getMax([])[0])), moved = new Map(), world = new Map();
    for (const c of ch) { const n = c.getTargetNode(); if (!moved.has(n)) moved.set(n, {}); moved.get(n)[c.getTargetPath()] = at(c.getSampler(), long * part); }
    const place = (n) => { if (!world.has(n)) { const m = moved.get(n) ?? {}, own = trs(m.translation ?? n.getTranslation(), m.rotation ?? n.getRotation(), m.scale ?? n.getScale()), up = n.getParentNode(); world.set(n, up ? mul(place(up), own) : own); } return world.get(n); };
    out.push(new Map(doc.getRoot().listSkins().map((s) => { const inv = s.getInverseBindMatrices(); return [s, s.listJoints().map((j, i) => mul(place(j), inv.getElement(i, [])))]; })));
  }
  return out;
}
// Thins one part to a share of its triangles, judged at rest and in every pose. colors: how much the painted colours count.
function thinned(p, skin, moments, ratio, error, colors = 0) {
  const pos = p.getAttribute('POSITION'), nor = p.getAttribute('NORMAL'), n = pos.getCount(), P = new Float32Array(n * 3), v = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n; i++) { pos.getElement(i, v); for (let q = 0; q < 3; q++) { P[i * 3 + q] = v[q]; lo[q] = Math.min(lo[q], v[q]); hi[q] = Math.max(hi[q], v[q]); } }
  const tint = colors && p.getAttribute('COLOR_0'), size = Math.max(...hi.map((x, q) => x - lo[q])), sets = [0, 1].filter((s) => skin && p.getAttribute(`JOINTS_${s}`)), use = sets.length ? moments : [], w = use.length * 3 + 3 + (tint ? 4 : 0), A = new Float32Array(n * w), j = [], g = [];
  for (let i = 0; i < n; i++) {
    nor?.getElement(i, v); if (nor) A.set(v, i * w); pos.getElement(i, v);
    if (tint) { tint.getElement(i, j); for (let q = 0; q < 4; q++) A[i * w + w - 4 + q] = j[q] ?? 1; }
    for (const s of sets) {
      p.getAttribute(`JOINTS_${s}`).getElement(i, j); p.getAttribute(`WEIGHTS_${s}`).getElement(i, g);
      use.forEach((pose, k) => { const M = pose.get(skin); for (let q = 0; q < 4; q++) if (g[q] > 0) { const m = M[j[q]]; for (let r = 0; r < 3; r++) A[i * w + 3 + k * 3 + r] += g[q] * (m[r] * v[0] + m[4 + r] * v[1] + m[8 + r] * v[2] + m[12 + r]); } });
    }
  }
  const index = Uint32Array.from(p.getIndices().getArray()), goal = Math.max(3, Math.floor(index.length * ratio / 3) * 3), weight = [0.04, 0.04, 0.04, ...Array(use.length * 3).fill(0.6 / size), ...(tint ? Array(4).fill(colors) : [])];
  const [out] = MeshoptSimplifier.simplifyWithAttributes(index, P, 3, A, w, weight, null, goal, error, []);
  return out.length < index.length ? out : null;
}
function thin(...a) { const out = thinned(...a), [p] = a; if (out) { p.getIndices().setArray(out); compactPrimitive(p); } }

// ---- the far body: a second list of triangles over the very same points, for the view of the whole table and for shadows. It is added behind
// the finished file (accessor number in the part's extras.far), so pictures and shapes stay byte for byte as they are; whoever does not know it sees nothing of it.
const FAR = 24000, VEIL = 5000; // triangles: the body, its veils and lights
async function far(f) {
  const b = fs.readFileSync(f), n = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)); if (J.meshes.every((m) => m.primitives.every((p) => p.extras?.far !== undefined))) return null;
  const doc = await io.readBinary(b), root = doc.getRoot(), moments = poses(doc), skin = new Map(root.listNodes().filter((q) => q.getMesh()).map((q) => [q.getMesh(), q.getSkin()])), more = []; let at = bin.length, sum = 0;
  const real = J.buffers.findIndex((x) => !x.extensions?.EXT_meshopt_compression?.fallback), veil = (p) => p.getMaterial()?.getName().split(':')[0] === 'fx', size = (p) => p.getIndices().getCount() / 3;
  let spare = J.buffers.findIndex((x) => x.extensions?.EXT_meshopt_compression?.fallback); if (spare < 0) throw new Error('not compressed: ' + f);
  const all = root.listMeshes().flatMap((m, i) => m.listPrimitives().map((p, k) => ({ p, s: skin.get(m), def: J.meshes[i].primitives[k] }))), total = (v) => all.filter((x) => veil(x.p) === v).reduce((a, x) => a + size(x.p), 0), body = total(false), light = total(true);
  const worn = all.some((x) => /^cloth/.test(x.p.getMaterial()?.getName()) && size(x.p) > 100); // a cloak lies close over the body: neither of them may move, or one shows through the other
  for (const { p, s, def } of all) {
    if (def.extras?.far !== undefined) { sum += J.accessors[def.extras.far].count / 3; continue; } // it has one: only what came anew with a clip gets its light list
    const ratio = Math.max(veil(p) ? VEIL / light : FAR / body, 120 / size(p)), kind = p.getMaterial()?.getName().split(':')[0], wide = { fx: [0.004], cloth: [] }[kind] ?? (worn ? [0.003] : [0.012, 0.022]); let out = null; // a ring of light has to stay round
    if (ratio < 0.9 && size(p) > 150) for (const e of wide) { out = thinned(p, s, moments, ratio, e, veil(p) ? 0.5 : 0) ?? out; if (out && out.length / 3 < size(p) * ratio * 1.25) break; } // a part that hardly gives way may be a little coarser
    if (!out) { sum += size(p); continue; }
    sum += out.length / 3; const big = p.getAttribute('POSITION').getCount() > 65535, w = big ? 4 : 2, list = order(out), enc = MeshoptEncoder.encodeGltfBuffer(new Uint8Array((big ? list : Uint16Array.from(list)).buffer), list.length, w, 'TRIANGLES');
    J.bufferViews.push({ buffer: spare, byteOffset: J.buffers[spare].byteLength, byteLength: list.length * w, target: 34963, extensions: { EXT_meshopt_compression: { buffer: real, byteOffset: at, byteLength: enc.length, byteStride: w, count: list.length, mode: 'TRIANGLES' } } }); J.buffers[spare].byteLength += Math.ceil(list.length * w / 4) * 4;
    J.accessors.push({ bufferView: J.bufferViews.length - 1, componentType: big ? 5125 : 5123, count: list.length, type: 'SCALAR' }); def.extras = { ...def.extras, far: J.accessors.length - 1 };
    const pad = Buffer.alloc(Math.ceil(enc.length / 4) * 4); pad.set(enc); more.push(pad); at += pad.length;
  }
  if (!more.length) return null;
  J.buffers[real].byteLength = at; let t = Buffer.from(JSON.stringify(J)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + t.length + at, 8); head.writeUInt32LE(t.length, 12); head.write('JSON', 16); mid.writeUInt32LE(at, 0); mid.writeUInt32LE(0x004E4942, 4);
  const out = Buffer.concat([head, t, mid, bin, ...more]); fs.writeFileSync(f, out); return { sum, extra: out.length - b.length };
}
// Neighbours next to each other: smaller to store and quicker to draw. The points keep their numbers.
function order(list) {
  const mine = Uint32Array.from(list), [remap] = MeshoptEncoder.reorderMesh(mine, true, false), back = new Uint32Array(mine.length ? mine.reduce((a, x) => Math.max(a, x), 0) + 1 : 0);
  remap.forEach((to, from) => { if (to < back.length) back[to] = from; }); return mine.map((x) => back[x]);
}

const root = path.resolve(import.meta.dirname, '../assets/monsters');
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const file = (s, end) => path.join(root, s, s + end), age = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
const names = process.argv.slice(2);
if (names[0] === 'far') {
  const list = names[1] ? names.slice(1) : fs.readdirSync(root).filter((s) => fs.existsSync(file(s, '_web.glb')));
  for (const s of list) { const r = await far(file(s, '_web.glb')); if (r) console.log(s, 'far body:', Math.round(r.sum), 'triangles,', (r.extra / 1000).toFixed(0), 'kB more'); }
  process.exit();
}
const todo = names.length ? names : fs.readdirSync(root).filter((s) => !s.startsWith('_') && age(file(s, '.glb')) > age(file(s, '_web.glb')));
// No file may be larger than LIMIT: whatever is, is made again with fewer triangles and slightly harder pressed pictures.
const LIMIT = 2.1e6, STEPS = [[74000, 84], [64000, 80], [54000, 76], [46000, 74]];
for (const s of todo) for (const [most, quality] of STEPS) {
  const level = JSON.parse(fs.readFileSync(file(s, '.json'))).level, wide = level >= 7 ? [1536, 1536] : [1024, 1024]; // below the bosses nobody comes close enough to tell; phones have always shrunk them to this
  const doc = await io.read(file(s, '.glb')), count = () => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  await doc.transform(
    (d) => { for (const p of d.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) for (const k of p.listSemantics()) if (/^COLOR_[1-9]/.test(k)) p.setAttribute(k, null); }, // a second set of colours comes along from Blender, nobody reads it
    dedup(), resample(), weld(),
    // Ten of them share the battleground. Effects keep every triangle (their colours sit in the corners, which the simplifier cannot see);
    // cloth is two thin layers, cloak and lining, that would poke through each other: it stays whole as well. The rest pays for it.
    (d) => {
      const all = d.getRoot().listMeshes().flatMap((m) => m.listPrimitives()), kind = (p) => (p.getMaterial()?.getName() ?? '').split(':')[0], n = (l) => l.reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
      const rest = all.filter((p) => !['cloth', 'fx'].includes(kind(p))), cloth = all.filter((p) => kind(p) === 'cloth'), much = n(cloth); // more than any cloak has: whole suits, which bear a little
      const moments = poses(d), skinOf = new Map(d.getRoot().listNodes().filter((q) => q.getMesh()).flatMap((q) => q.getMesh().listPrimitives().map((p) => [p, q.getSkin()])));
      const cap = most * 0.62; if (much > cap) for (const p of cloth) thin(p, skinOf.get(p), moments, cap / much, 0.0012);
      const ratio = Math.min(1, Math.max(most - n(all) + n(rest), most * 0.51) / n(rest));
      for (const p of rest) thin(p, skinOf.get(p), moments, ratio, 0.004);
    },
    prune({ keepAttributes: true, keepLeaves: true }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^(?!normal).*/, quality, resize: wide }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^normal/, quality: 80, resize: [1024, 1024] }),
    meshopt({ encoder: MeshoptEncoder, level: 'high' }), // high: directions in the compact form, half the size
  );
  const out = await io.writeBinary(doc); if (out.length > LIMIT && most !== STEPS.at(-1)[0]) continue;
  fs.writeFileSync(file(s, '_web.glb'), out); await far(file(s, '_web.glb')); await fill(s, quality); await paint(s); // then the gaps of its picture are filled and its surface is painted
  console.log(s, (age && fs.statSync(file(s, '.glb')).size / 1e6).toFixed(1), 'MB ->', (out.length / 1e6).toFixed(1), 'MB,', Math.round(count()), 'triangles'); break;
}

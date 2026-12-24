// Makes the light version of each model that the web pages load: <slug>_web.glb
//   node tools/web.mjs [slug ...]     no names = every monster whose model is newer than its light version
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, compactPrimitive, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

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
// Thins one part to a share of its triangles, judged at rest and in every pose.
function thin(p, skin, moments, ratio, error) {
  const pos = p.getAttribute('POSITION'), nor = p.getAttribute('NORMAL'), n = pos.getCount(), P = new Float32Array(n * 3), v = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n; i++) { pos.getElement(i, v); for (let q = 0; q < 3; q++) { P[i * 3 + q] = v[q]; lo[q] = Math.min(lo[q], v[q]); hi[q] = Math.max(hi[q], v[q]); } }
  const size = Math.max(...hi.map((x, q) => x - lo[q])), sets = [0, 1].filter((s) => skin && p.getAttribute(`JOINTS_${s}`)), use = sets.length ? moments : [], w = use.length * 3 + 3, A = new Float32Array(n * w), j = [], g = [];
  for (let i = 0; i < n; i++) {
    nor?.getElement(i, v); if (nor) A.set(v, i * w); pos.getElement(i, v);
    for (const s of sets) {
      p.getAttribute(`JOINTS_${s}`).getElement(i, j); p.getAttribute(`WEIGHTS_${s}`).getElement(i, g);
      use.forEach((pose, k) => { const M = pose.get(skin); for (let q = 0; q < 4; q++) if (g[q] > 0) { const m = M[j[q]]; for (let r = 0; r < 3; r++) A[i * w + 3 + k * 3 + r] += g[q] * (m[r] * v[0] + m[4 + r] * v[1] + m[8 + r] * v[2] + m[12 + r]); } });
    }
  }
  const index = Uint32Array.from(p.getIndices().getArray()), goal = Math.max(3, Math.floor(index.length * ratio / 3) * 3), weight = [0.04, 0.04, 0.04, ...Array(use.length * 3).fill(0.6 / size)];
  const [out] = MeshoptSimplifier.simplifyWithAttributes(index, P, 3, A, w, weight, null, goal, error, []);
  if (out.length >= index.length) return;
  p.getIndices().setArray(out); compactPrimitive(p);
}

const root = path.resolve(import.meta.dirname, '../assets/monsters');
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const file = (s, end) => path.join(root, s, s + end), age = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
const names = process.argv.slice(2);
const todo = names.length ? names : fs.readdirSync(root).filter((s) => !s.startsWith('_') && age(file(s, '.glb')) > age(file(s, '_web.glb')));
for (const s of todo) {
  const doc = await io.read(file(s, '.glb')), count = () => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  await doc.transform(
    dedup(), resample(), weld(),
    // Ten of them share the battleground. Effects keep every triangle (their colours sit in the corners, which the simplifier cannot see);
    // cloth is two thin layers, cloak and lining, that would poke through each other: it stays whole as well. The rest pays for it.
    (d) => {
      const all = d.getRoot().listMeshes().flatMap((m) => m.listPrimitives()), kind = (p) => (p.getMaterial()?.getName() ?? '').split(':')[0], n = (l) => l.reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
      const rest = all.filter((p) => !['cloth', 'fx'].includes(kind(p))), cloth = all.filter((p) => kind(p) === 'cloth'), much = n(cloth); // more than any cloak has: whole suits, which bear a little
      const moments = poses(d), skinOf = new Map(d.getRoot().listNodes().filter((q) => q.getMesh()).flatMap((q) => q.getMesh().listPrimitives().map((p) => [p, q.getSkin()])));
      if (much > 46000) for (const p of cloth) thin(p, skinOf.get(p), moments, 46000 / much, 0.0012);
      const ratio = Math.min(1, Math.max(74000 - n(all) + n(rest), 38000) / n(rest));
      for (const p of rest) thin(p, skinOf.get(p), moments, ratio, 0.004);
    },
    prune({ keepAttributes: true, keepLeaves: true }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^(?!normal).*/, quality: 84, resize: [1536, 1536] }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^normal/, quality: 80, resize: [1024, 1024] }),
    meshopt({ encoder: MeshoptEncoder, level: 'medium' }),
  );
  const out = await io.writeBinary(doc);
  fs.writeFileSync(file(s, '_web.glb'), out);
  console.log(s, (age && fs.statSync(file(s, '.glb')).size / 1e6).toFixed(1), 'MB ->', (out.length / 1e6).toFixed(1), 'MB,', Math.round(count()), 'triangles');
}

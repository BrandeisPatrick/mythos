// Gives a finished model a new attack and changes nothing else: the movement comes from a fresh draft out of Blender, while shape, colours, pictures and all other
// clips of <slug>_web.glb stay as they are. The times of the clip go into <slug>.json; tools/measure.mjs and tools/pack.py follow as always.
//   /opt/blender-venv/bin/python blender/monsters/<slug>.py --draft --out=build/line && node tools/graft.mjs <slug ...> [clips=attack] [from=build/line] [to=build/try]
// Bones must be the same as in the finished model; whoever adds a bone or a shape needs tools/web.mjs. to=: writes <slug>.glb and .json there instead, for try= of motion.mjs and fights.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, resample } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';

const root = path.resolve(import.meta.dirname, '..'), DIR = path.join(root, 'assets/monsters'), args = process.argv.slice(2), o = { clips: 'attack', from: 'build/line', ...Object.fromEntries(args.filter((a) => a.includes('=')).map((a) => a.split('='))) };
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const read = (f) => { const b = fs.readFileSync(f), n = b.readUInt32LE(12); return { J: JSON.parse(b.subarray(20, 20 + n)), bin: b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)), size: b.length }; };
const pad = (n) => Math.ceil(n / 4) * 4;

for (const slug of args.filter((a) => !a.includes('='))) {
  const web = path.join(DIR, slug, `${slug}_web.glb`), draft = path.resolve(root, o.from, `${slug}.glb`), clips = o.clips.split(','), doc = await io.read(draft); await doc.transform(dedup(), resample());
  const { J, bin, size } = read(web), node = new Map(J.nodes.map((n, i) => [n.name, i]));
  // The same skeleton? Every bone of the draft must lie where it lies in the finished model.
  const near = (a, b) => a.every((x, i) => Math.abs(x - b[i]) < 2e-3), turn = (a, b) => near(a, b) || near(a, b.map((x) => -x)), bones = new Set(doc.getRoot().listSkins().flatMap((s) => s.listJoints()));
  for (const b of bones) { const n = J.nodes[node.get(b.getName())]; if (!n) throw new Error(`${slug}: the finished model has no bone ${b.getName()}`); if (!near(b.getTranslation(), n.translation ?? [0, 0, 0]) || !turn(b.getRotation(), n.rotation ?? [0, 0, 0, 1])) throw new Error(`${slug}: bone ${b.getName()} lies elsewhere in the finished model`); }
  // All clips are written anew into three common lists (moments, places, turns): the old ones with the numbers they have, those named here from the draft.
  const real = J.buffers.findIndex((x) => !x.extensions?.EXT_meshopt_compression?.fallback), spare = J.buffers.findIndex((x) => x.extensions?.EXT_meshopt_compression?.fallback), before = await io.read(web), chunks = []; let end = 0, room = 0;
  const put = (b) => { const a = end, c = Buffer.alloc(pad(b.length)); c.set(b); chunks.push(c); end += c.length; return a; }, lists = { 1: [], 3: [], 4: [] }, seen = new Map(), accessors = [];
  const add = (acc) => { const a = acc.getArray(), n = acc.getCount(), k = acc.getElementSize(), l = lists[k], at = l.length / k, v = []; for (let i = 0; i < n; i++) { acc.getElement(i, v); const d = k === 4 ? Math.hypot(...v) : 1; for (let j = 0; j < k; j++) l.push(v[j] / d); }
    accessors.push({ k, at, count: n, ...(k === 1 ? { min: [Math.min(...a)], max: [Math.max(...a)] } : {}) }); return accessors.length - 1; };
  const once = (acc) => { const key = `${acc.getElementSize()} ${Array.from(acc.getArray()).join(' ')}`; if (!seen.has(key)) seen.set(key, add(acc)); return seen.get(key); };
  const take = (d, name, strict) => { const a = d.getRoot().listAnimations().find((x) => x.getName() === name); if (!a) throw new Error(`${slug}: no clip ${name}`); const samplers = [], channels = [];
    for (const c of a.listChannels()) { const s = c.getSampler(), n = c.getTargetNode(); if (!n || !node.has(n.getName())) { if (strict) throw new Error(`${slug}: ${name} moves something unknown`); continue; } samplers.push({ input: once(s.getInput()), output: once(s.getOutput()), interpolation: s.getInterpolation() }); channels.push({ sampler: samplers.length - 1, target: { node: node.get(n.getName()), path: c.getTargetPath() } }); } return { name, samplers, channels }; };
  const list = [...new Set([...J.animations.map((a) => a.name), ...clips])].map((n) => (clips.includes(n) ? take(doc, n) : take(before, n, true)));
  // Shapes, colours and pictures: byte for byte.
  const used = new Set(); for (const m of J.meshes) for (const d of m.primitives) { for (const a of Object.values(d.attributes)) used.add(a); used.add(d.indices); if (d.extras?.far !== undefined) used.add(d.extras.far); } for (const s of J.skins ?? []) if (s.inverseBindMatrices !== undefined) used.add(s.inverseBindMatrices);
  const na = new Map(), A = [], nv = new Map(), V = []; J.accessors.forEach((a, i) => { if (used.has(i)) { na.set(i, A.length); A.push(a); } }); const keep = new Set([...A.map((a) => a.bufferView), ...(J.images ?? []).map((i) => i.bufferView)]);
  J.bufferViews.forEach((b, i) => { if (!keep.has(i)) return; nv.set(i, V.length); const e = b.extensions?.EXT_meshopt_compression; if (e) { e.byteOffset = put(bin.subarray(e.byteOffset ?? 0, (e.byteOffset ?? 0) + e.byteLength)); b.byteOffset = room; room += pad(b.byteLength); } else b.byteOffset = put(bin.subarray(b.byteOffset ?? 0, (b.byteOffset ?? 0) + b.byteLength)); V.push(b); });
  for (const a of A) a.bufferView = nv.get(a.bufferView); for (const i of J.images ?? []) i.bufferView = nv.get(i.bufferView);
  for (const m of J.meshes) for (const d of m.primitives) { for (const k of Object.keys(d.attributes)) d.attributes[k] = na.get(d.attributes[k]); d.indices = na.get(d.indices); if (d.extras?.far !== undefined) d.extras.far = na.get(d.extras.far); } for (const s of J.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = na.get(s.inverseBindMatrices);
  const v0 = {}, a0 = A.length; for (const [k, l] of Object.entries(lists)) { if (!l.length) continue; const n = l.length / k, stride = k == 4 ? 8 : 4 * k, data = Float32Array.from(l), filter = { 1: 'NONE', 3: 'EXPONENTIAL', 4: 'QUATERNION' }[k], bytes = k == 1 ? new Uint8Array(data.buffer) : k == 3 ? MeshoptEncoder.encodeFilterExp(data, n, 12, 14) : MeshoptEncoder.encodeFilterQuat(data, n, 8, 16), enc = MeshoptEncoder.encodeGltfBuffer(bytes, n, stride, 'ATTRIBUTES');
    v0[k] = V.length; V.push({ buffer: spare, byteOffset: room, byteLength: n * stride, byteStride: undefined, extensions: { EXT_meshopt_compression: { buffer: real, byteOffset: put(enc), byteLength: enc.length, byteStride: stride, count: n, mode: 'ATTRIBUTES', filter } } }); room += pad(n * stride); }
  for (const { k, at, ...a } of accessors) A.push({ bufferView: v0[k], byteOffset: at * (k === 4 ? 8 : 4 * k), componentType: k === 4 ? 5122 : 5126, ...(k === 4 ? { normalized: true } : {}), type: { 1: 'SCALAR', 3: 'VEC3', 4: 'VEC4' }[k], ...a });
  for (const a of list) for (const s of a.samplers) { s.input += a0; s.output += a0; }
  J.animations = list; J.accessors = A; J.bufferViews = V; J.buffers[real].byteLength = end; J.buffers[spare].byteLength = room;
  let t = Buffer.from(JSON.stringify(J)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + t.length + end, 8); head.writeUInt32LE(t.length, 12); head.write('JSON', 16); mid.writeUInt32LE(end, 0); mid.writeUInt32LE(0x004E4942, 4);
  const out = Buffer.concat([head, t, mid, ...chunks]), text = fs.readFileSync(draft.replace(/glb$/, 'json'), 'utf8'), told = JSON.parse(text), file = path.join(DIR, slug, `${slug}.json`), mine = JSON.parse(fs.readFileSync(file));
  for (const k of new Set([...Object.keys(told), ...Object.keys(mine)])) if (!['clips', 'reach', '_warn'].includes(k) && JSON.stringify(told[k]) !== JSON.stringify(mine[k])) throw new Error(`${slug}: ${k} is ${JSON.stringify(told[k])} in the draft, ${JSON.stringify(mine[k])} in the finished monster`);
  const d = o.to ? path.resolve(root, o.to) : null; if (d) fs.mkdirSync(d, { recursive: true }); fs.writeFileSync(d ? path.join(d, `${slug}.glb`) : web, out); fs.writeFileSync(d ? path.join(d, `${slug}.json`) : file, text);
  console.log(slug, clips.join(','), JSON.stringify(told.clips.attack), `${(size / 1e3).toFixed(0)} -> ${(out.length / 1e3).toFixed(0)} kB`);
}

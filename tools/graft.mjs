// Puts a new attack into a finished monster and leaves everything else of it alone: body, pictures, paint and the other clips stay byte for byte.
//   /opt/blender-venv/bin/python blender/monsters/<slug>.py --draft --out=build/new     the draft is enough: movement and effects do not need the baked pictures
//   node tools/graft.mjs <slug ...> [from=build/new] [clips=attack]                     then tools/measure.mjs <slug> and tools/pack.py <slug>
//   poses=1 updates only the named clips on the existing joints, retaining both meshes and all other takes.
// Taken from the draft: the clips named, the mesh and the bones of the effects (fx_*), and how those stay hidden in the other clips. It stops if the skeleton of the body has changed: then the monster needs a full build.
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import { Matrix4 } from 'three';

const root = path.resolve(import.meta.dirname, '..'), args = process.argv.slice(2), o = { from: 'build/new', clips: 'attack', ...Object.fromEntries(args.filter((a) => a.includes('=')).map((a) => a.split('='))) }, take = new Set(o.clips.split(','));
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const read = (b) => { const n = b.readUInt32LE(12); return { J: JSON.parse(b.subarray(20, 20 + n)), bin: b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)) }; };
const fx = (n) => /^fx/.test(n), effects = (J) => J.nodes.find((n) => n.mesh !== undefined && (/_fx$/.test(n.name) || J.meshes[n.mesh].primitives.every((p) => J.materials[p.material].name.startsWith('fx'))));

function value(s, t) { const T = s.getInput().getArray(), a = [], b = []; let i = 0; while (i < T.length - 2 && T[i + 1] < t) i++; const j = Math.min(i + 1, T.length - 1), f = j === i ? 0 : Math.min(1, Math.max(0, (t - T[i]) / (T[j] - T[i]))); s.getOutput().getElement(i, a); s.getOutput().getElement(j, b); const q = a.length === 4 && a.reduce((n, x, k) => n + x * b[k], 0) < 0 ? -1 : 1, v = a.map((x, k) => x + (b[k] * q - x) * f), l = a.length === 4 ? Math.hypot(...v) : 1; return v.map((x) => x / l); }

// every bone as it lies in its parent when the skin was put on
function bones(doc) { const s = doc.getRoot().listSkins()[0], L = s.listJoints(), I = s.getInverseBindMatrices(), m = (i) => new Matrix4().fromArray(I.getElement(i, [])), out = new Map(); L.forEach((n, i) => { const k = L.findIndex((p) => p.listChildren().includes(n)); if (k >= 0) out.set(n.getName(), m(k).multiply(m(i).invert()).toArray()); }); return out; }

for (const slug of args.filter((a) => !a.includes('='))) {
  const file = path.join(root, 'assets/monsters', slug, `${slug}_web.glb`), was = fs.readFileSync(file), { J, bin } = read(was), nodes = new Map(J.nodes.map((n, i) => [n.name, i])), joints = J.skins[0].joints.map((i) => J.nodes[i].name);
  // the draft: only its effects and its clips, pressed like every web model, with the bones in the order of the finished file
  const doc = await io.read(path.join(root, o.from, `${slug}.glb`)), R = doc.getRoot(), skin = R.listSkins()[0], own = new Map(skin.listJoints().map((n, i) => [n.getName(), [n, i]])), fresh = [...own.keys()].filter((n) => !nodes.has(n));
  for (const n of joints) if (!fx(n) && !own.has(n)) throw new Error(`${slug}: the bone ${n} is gone, build it anew`);
  for (const n of fresh) if (!fx(n)) throw new Error(`${slug}: ${n} is a new bone of the body, build it anew`);
  let off = 0; for (const [name, [n]] of own) { if (fx(name)) continue; const a = J.nodes[nodes.get(name)], t = n.getTranslation(), r = n.getRotation(), q = a.rotation ?? [0, 0, 0, 1]; off = Math.max(off, ...t.map((x, i) => Math.abs(x - (a.translation ?? [0, 0, 0])[i])), 1 - Math.abs(r.reduce((s, x, i) => s + x * q[i], 0))); }
  // The bones stand in the file as in the first picture of the rest. Has that become another one while the skeleton itself is the same (seen from the bind matrices), and are all clips new, then the bones take over the new pose.
  if (off > 2e-3) { const M = await bones(await io.readBinary(was)), N_ = await bones(doc), far = Math.max(...[...N_].filter(([n]) => !fx(n) && M.has(n)).map(([n, a]) => Math.max(...a.map((x, i) => Math.abs(x - M.get(n)[i])))));
    if (far < 3e-3 && J.animations.every((a) => take.has(a.name))) { for (const [name, [n]] of own) if (!fx(name)) { const k = J.nodes[nodes.get(name)]; k.translation = n.getTranslation(); k.rotation = n.getRotation(); } off = 0; } else console.log(`${slug}: bones in the bind pose differ by ${far.toFixed(4)}`); }
  if (off > 2e-3) throw new Error(`${slug}: the skeleton of the script and of the finished model differ by ${off.toFixed(4)}, build it anew`);
  const poses=o.poses==='1';
  if(poses){
    // A slimmed rig can omit dormant effect bones. A changed body was
    // rejected above. No draft geometry or rest pose belongs to this take.
    fresh.length=0;
    for(const n of R.listNodes())if(n.getMesh())n.setMesh(null).setSkin(null);
    for(const a of R.listAnimations()){
      if(!take.has(a.getName())){a.dispose();continue}
      if(!J.animations.some(x=>x.name===a.getName()))throw Error(slug+': no such clip on the original rig');
      for(const c of a.listChannels()){
        const name=c.getTargetNode().getName();
        if(nodes.has(name))continue;
        if(!fx(name))throw Error(slug+': missing '+name);
        a.removeChannel(c);
        c.dispose();
      }
    }
  }
  const order = [...joints, ...fresh], at = new Map(order.map((n, i) => [n, i]));
  for (const n of R.listNodes()) { const m = n.getMesh(); if (m && !/_fx$/.test(n.getName()) && !m.listPrimitives().every((p) => p.getMaterial()?.getName().startsWith('fx'))) { n.setMesh(null); n.setSkin(null); m.dispose(); } }
  const veil = R.listNodes().find((n) => n.getMesh()), s = veil?.getSkin();
  if (s) {
    const list = s.listJoints(), inv = s.getInverseBindMatrices(), M = new Float32Array(order.length * 16), v = []; order.forEach((n, i) => { const k = list.findIndex((x) => x.getName() === n); if (k >= 0) inv.getElement(k, v); M.set(k >= 0 ? v : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], i * 16); });
    for (const p of veil.getMesh().listPrimitives()) { for (const k of p.listSemantics()) if (/^COLOR_[1-9]|^TEXCOORD|^_/.test(k)) p.setAttribute(k, null); const a = p.getAttribute('JOINTS_0'), g = p.getAttribute('WEIGHTS_0'), w = [], out = new Uint16Array(a.getCount() * 4); for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); g.getElement(i, w); v.forEach((x, q) => { out[i * 4 + q] = w[q] > 0 ? at.get(list[x].getName()) : 0; }); } p.setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setBuffer(a.getBuffer()).setArray(order.length < 256 ? Uint8Array.from(out) : out)); }
    for (const x of list) s.removeJoint(x); for (const n of order) s.addJoint(own.get(n)?.[0] ?? doc.createNode(n)); s.setInverseBindMatrices(doc.createAccessor().setType('MAT4').setBuffer(inv.getBuffer()).setArray(M));
  }
  // a clip that the script still makes exactly as it stands in the file is taken from the draft as well: then the old lists are not carried along for its sake
  for (const n of take) if (!J.animations.some((a) => a.name === n)) J.animations.push({ name: n, channels: [], samplers: [] }); // a clip that is new to him
  const past = (await io.readBinary(was)).getRoot(), same = new Set();
  for (const a of past.listAnimations()) { const b = R.listAnimations().find((c) => c.getName() === a.getName()); if (!b || take.has(a.getName())) continue; const key = (h) => `${h.getTargetNode().getName()} ${h.getTargetPath()}`, B = new Map(b.listChannels().map((h) => [key(h), h])); let far = 0;
    for (const h of a.listChannels()) { if (fx(h.getTargetNode().getName())) continue; const g = B.get(key(h)); if (!g) { far = 9; break; } const T = h.getSampler().getInput().getArray(), end = T[T.length - 1]; for (let t = 0; t <= end; t += 0.05) { const x = value(h.getSampler(), t), y = value(g.getSampler(), t), s = x.length === 4 && x.reduce((n, q, i) => n + q * y[i], 0) < 0 ? -1 : 1; for (let i = 0; i < x.length; i++) far = Math.max(far, Math.abs(x[i] - s * y[i])); } }
    if (far < 2e-2) same.add(a.getName()); else console.log(`${slug}: ${a.getName()} of the script differs from the finished one by ${far.toFixed(3)}, the finished one stays`); }
  for (const c of R.listAnimations()) { if (!J.animations.some((a) => a.name === c.getName())) { c.dispose(); continue; } if (take.has(c.getName()) || same.has(c.getName())) continue; for (const h of c.listChannels()) if (!fx(h.getTargetNode()?.getName() ?? '')) { h.getSampler()?.dispose(); h.dispose(); } }
  await doc.transform(dedup(), resample(), weld(), prune({ keepAttributes: true, keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
  const N = read(Buffer.from(await io.writeBinary(doc)));
  // over it goes: every list that is needed, as it is pressed
  const real = J.buffers.findIndex((x) => !x.extensions?.EXT_meshopt_compression?.fallback), spare = J.buffers.findIndex((x) => x.extensions?.EXT_meshopt_compression?.fallback), from = new Map([[J, bin], [N.J, N.bin]]);
  J.accessors.forEach((a) => { a.src = J; }); const moved = new Map(), bring = (i) => { if (!moved.has(i)) { moved.set(i, J.accessors.length); J.accessors.push({ ...N.J.accessors[i], src: N.J }); } return moved.get(i); };
  const theirs = N.J.nodes, up = new Map(theirs.flatMap((n, i) => (n.children ?? []).map((c) => [theirs[c].name, theirs[i].name])));
  if (!poses) for (const n of theirs) { if (!fx(n.name) || n.mesh !== undefined) continue; if (!own.has(n.name)) continue; const { name, translation, rotation, scale } = n, k = nodes.get(name); if (k === undefined) { nodes.set(name, J.nodes.length); J.nodes.push({ name, translation, rotation, scale }); const p = J.nodes[nodes.get(up.get(name))]; (p.children ??= []).push(J.nodes.length - 1); } else Object.assign(J.nodes[k], { translation, rotation, scale }); }
  const mine = effects(J), other = effects(N.J);
  if (other) {
    if (!mine) throw new Error(`${slug}: the finished model has no effects to replace`);
    J.meshes[mine.mesh].primitives = N.J.meshes[other.mesh].primitives.map((p) => { const name = N.J.materials[p.material].name; let k = J.materials.findIndex((m) => m.name === name); if (k < 0) { k = J.materials.length; J.materials.push(N.J.materials[p.material]); } return { ...p, attributes: Object.fromEntries(Object.entries(p.attributes).map(([q, i]) => [q, bring(i)])), indices: bring(p.indices), material: k }; });
    const z = N.J.skins[other.skin], y = J.skins[mine.skin]; if (mine.skin === J.nodes.find((n) => n.mesh !== undefined && n !== mine).skin) throw new Error(`${slug}: body and effects share one skin`);
    y.joints = z.joints.map((i) => nodes.get(theirs[i].name)); y.inverseBindMatrices = bring(z.inverseBindMatrices); for (const q of ['translation', 'rotation', 'scale']) if (other[q]) mine[q] = other[q]; else delete mine[q];
  }
  const extra = []; if (fresh.length) for (const k of J.skins) if (k.joints.length < order.length) { // the body knows the new bones too (the game reads one list for all), though none of its points hangs on them
    const inv = (await io.readBinary(was)).getRoot().listSkins()[J.skins.indexOf(k)].getInverseBindMatrices(), M = new Float32Array(order.length * 16), v = []; for (let i = 0; i < order.length; i++) M.set(i < joints.length ? inv.getElement(i, v) : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], i * 16);
    k.joints = order.map((n) => nodes.get(n)); k.inverseBindMatrices = J.accessors.length; J.accessors.push({ componentType: 5126, count: order.length, type: 'MAT4', raw: Buffer.from(M.buffer) });
  }
  for (const a of J.animations) {
    const b = N.J.animations.find((x) => x.name === a.name); if (!b) { if (take.has(a.name)) throw new Error(`${slug}: no ${a.name} in the draft`); continue; }
    const whole = take.has(a.name) || same.has(a.name), had = whole ? [] : a.channels.filter((c) => !fx(J.nodes[c.target.node].name)).map((c) => ({ ...c, s: a.samplers[c.sampler] }));
    const all = [...had, ...b.channels.map((c) => ({ target: { ...c.target, node: nodes.get(theirs[c.target.node].name) }, s: { ...b.samplers[c.sampler], input: bring(b.samplers[c.sampler].input), output: bring(b.samplers[c.sampler].output) } }))];
    a.samplers = [...new Set(all.map((c) => c.s))]; a.channels = all.map((c) => ({ target: c.target, sampler: a.samplers.indexOf(c.s) }));
  }
  // the file anew: what is still used, byte for byte
  const used = new Set(), walk = (f) => { for (const m of J.meshes) for (const d of m.primitives) { for (const q of Object.keys(d.attributes)) d.attributes[q] = f(d.attributes[q]); d.indices = f(d.indices); if (d.extras?.far !== undefined) d.extras.far = f(d.extras.far); } for (const k of J.skins) k.inverseBindMatrices = f(k.inverseBindMatrices); for (const a of J.animations) for (const q of a.samplers) { q.input = f(q.input); q.output = f(q.output); } };
  walk((i) => { used.add(i); return i; }); const chunks = [], views = [], accessors = [], to = new Map(), seen = new Map(), old = J.bufferViews; let end = 0, room = 0; const put = (b) => { const a = end, pad = Buffer.alloc(Math.ceil(b.length / 4) * 4); pad.set(b); chunks.push(pad); end += pad.length; return a; };
  const view = (src, i) => { const key = `${src === J ? 'a' : 'b'}${i}`; if (seen.has(key)) return seen.get(key); const b = structuredClone((src === J ? old : src.bufferViews)[i]), e = b.extensions?.EXT_meshopt_compression, data = from.get(src); if (e) { e.byteOffset = put(data.subarray(e.byteOffset ?? 0, (e.byteOffset ?? 0) + e.byteLength)); e.buffer = real; b.buffer = spare; b.byteOffset = room; room += Math.ceil(b.byteLength / 4) * 4; } else { b.byteOffset = put(data.subarray(b.byteOffset ?? 0, (b.byteOffset ?? 0) + b.byteLength)); b.buffer = real; } seen.set(key, views.length); views.push(b); return views.length - 1; };
  J.accessors.forEach(({ src, raw, ...a }, i) => { if (!used.has(i)) return; if (raw) { views.push({ buffer: real, byteOffset: put(raw), byteLength: raw.length }); a.bufferView = views.length - 1; } else a.bufferView = view(src, a.bufferView); to.set(i, accessors.length); accessors.push(a); });
  walk((i) => to.get(i)); for (const i of J.images ?? []) i.bufferView = view(J, i.bufferView); J.accessors = accessors; J.bufferViews = views; J.buffers[real].byteLength = end; J.buffers[spare].byteLength = room;
  let t = Buffer.from(JSON.stringify(J)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + t.length + end, 8); head.writeUInt32LE(t.length, 12); head.write('JSON', 16); mid.writeUInt32LE(end, 0); mid.writeUInt32LE(0x004E4942, 4);
  const out = Buffer.concat([head, t, mid, ...chunks]); await io.readBinary(out); fs.writeFileSync(file, out);
  const book = path.join(root, 'assets/monsters', slug, `${slug}.json`), info = JSON.parse(fs.readFileSync(book)), now = JSON.parse(fs.readFileSync(path.join(root, o.from, `${slug}.json`))); for (const c of take) info.clips[c] = now.clips[c]; fs.writeFileSync(book, JSON.stringify(info, null, 2));
  const count = (F) => { const n = effects(F); return n ? F.meshes[n.mesh].primitives.reduce((a, p) => a + F.accessors[p.indices].count / 3, 0) : 0; };
  console.log(slug.padEnd(12), `${(was.length / 1e3).toFixed(0)} -> ${(out.length / 1e3).toFixed(0)} kB, effects ${count(read(was).J)} -> ${count(J)} triangles`, fresh.length ? `new bones: ${fresh.join(' ')}` : '', JSON.stringify(info.clips.attack));
}

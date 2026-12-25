// Packs a prop as Blender wrote it (build/props/<name>/<name>.glb) for the web: assets/props/<name>.glb
//   node blender/props/undead_pack.mjs <name> <size of the picture> [<stretch of time>]
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, weld, prune, resample, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';

const root = path.resolve(import.meta.dirname, '../..'), [name, size, stretch = 1] = process.argv.slice(2), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]); fs.mkdirSync(path.join(root, 'assets/props'), { recursive: true });
const doc = await io.read(path.join(root, 'build/props', name, `${name}.glb`)), pic = (slots, quality, s) => textureCompress({ encoder: sharp, targetFormat: 'webp', slots, quality, resize: [s, s] });
for (const n of doc.getRoot().listMeshes()) for (const p of n.listPrimitives()) for (const s of p.listSemantics()) if (/^_|^COLOR|TEXCOORD_1/.test(s)) p.setAttribute(s, null);
if (name.startsWith('deed_')) for (const a of doc.getRoot().listAnimations()) if (a.getName() !== 'work') { for (const x of [...a.listSamplers(), ...a.listChannels()]) x.dispose(); a.dispose(); }
for (const q of doc.getRoot().listMaterials()) if (q.getName().startsWith('glow')) q.setBaseColorFactor([.1, .1, .1, 1]); // light of its own, not white from the sun
const times = new Set(doc.getRoot().listAnimations().flatMap((a) => a.listSamplers().map((s) => s.getInput()))); for (const t of times) t.setArray(t.getArray().map((v) => v * stretch));
await doc.transform(dedup(), weld(), resample(), prune({ keepAttributes: true, keepLeaves: true }), pic(/^(baseColor|emissive)/, 86, +size), pic(/^normal/, 78, +size / 2), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
const b = await io.writeBinary(doc); fs.writeFileSync(path.join(root, 'assets/props', `${name}.glb`), b);
let tris = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) tris += p.getIndices().getCount() / 3;
console.log(name, Math.round(b.length / 1000), 'kB,', tris, 'triangles,', doc.getRoot().listSkins()[0]?.listJoints().length, 'bones,', doc.getRoot().listTextures().length, 'pictures,', doc.getRoot().listMaterials().length, 'materials;', doc.getRoot().listAnimations().map((a) => `${a.getName()} ${Math.max(...a.listSamplers().map((s) => s.getInput().getMax([])[0])).toFixed(3)} s`).join(', '));

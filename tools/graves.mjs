// Packs a graveyard as Blender wrote it (build/graves/<deck>.glb, see blender/grave.py) for the web: assets/graves/<deck>.glb
//   node tools/graves.mjs <deck ...>
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, weld, prune, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';

const root = path.resolve(import.meta.dirname, '..'), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]); fs.mkdirSync(path.join(root, 'assets/graves'), { recursive: true });
for (const deck of process.argv.slice(2)) {
  const doc = await io.read(path.join(root, 'build/graves', `${deck}.glb`)), pic = (slots, quality, size) => textureCompress({ encoder: sharp, targetFormat: 'webp', slots, quality, resize: [size, size] });
  // The mouth is painted by the game: it needs its shape and its place in the picture, nothing else. The body needs no colours of its own.
  for (const n of doc.getRoot().listNodes()) for (const p of n.getMesh()?.listPrimitives() ?? []) for (const s of p.listSemantics()) if (s === 'COLOR_0' && n.getName() !== 'glass' || /^_|TEXCOORD_1/.test(s) || (n.getName().startsWith('pool') && s === 'NORMAL')) p.setAttribute(s, null);
  await doc.transform(dedup(), weld(), prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }), pic(/^baseColor/, 84, 1024), pic(/^normal/, 80, 512), pic(/^emissive/, 80, 512), pic(/^metallic/, 72, 512), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  const out = path.join(root, 'assets/graves', `${deck}.glb`), b = await io.writeBinary(doc); fs.writeFileSync(out, b);
  const count = new Map(); let tris = 0; for (const n of doc.getRoot().listNodes()) for (const p of n.getMesh()?.listPrimitives() ?? []) { const t = p.getIndices().getCount() / 3; tris += t; count.set(n.getName(), (count.get(n.getName()) ?? 0) + t); }
  console.log(deck, Math.round(b.length / 1000), 'kB,', tris, 'triangles;', doc.getRoot().listTextures().map((t) => `${t.getName()} ${Math.round(t.getImage().length / 1000)}`).join(', '), 'kB');
}

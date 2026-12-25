// Packs a spell's model as Blender wrote it (build/props/<name>.glb, see blender/decks/_SPELLS.md) for the web: assets/props/<name>.glb, with its movements.
//   node tools/props.mjs <relic_deck | deed_spell ...>
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, weld, prune, resample, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';

const root = path.resolve(import.meta.dirname, '..'), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]); fs.mkdirSync(path.join(root, 'assets/props'), { recursive: true });
for (const name of process.argv.slice(2)) {
  const deed = name.startsWith('deed_'), big = deed ? 1024 : 512, doc = await io.read(path.join(root, 'build/props', `${name}.glb`)), pic = (slots, quality, size) => textureCompress({ encoder: sharp, targetFormat: 'webp', slots, quality, resize: [size, size] });
  await doc.transform(dedup(), weld(), resample(), prune({ keepLeaves: true, keepExtras: true }), pic(/^baseColor/, 84, big), pic(/^normal/, 80, 512), pic(/^emissive/, 80, 512), pic(/^metallic/, 72, 512), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  const b = await io.writeBinary(doc); fs.writeFileSync(path.join(root, 'assets/props', `${name}.glb`), b);
  let tris = 0; for (const n of doc.getRoot().listNodes()) for (const p of n.getMesh()?.listPrimitives() ?? []) tris += p.getIndices().getCount() / 3;
  const long = doc.getRoot().listAnimations().map((a) => `${a.getName()} ${Math.max(...a.listSamplers().map((s) => s.getInput().getMax([])[0])).toFixed(2)} s`);
  console.log(name, Math.round(b.length / 1000), 'kB', deed ? '(400)' : '(220),', tris, deed ? 'triangles (9000);' : 'triangles (6000);', long.join(', ') || 'NO MOVEMENTS');
}

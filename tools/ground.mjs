// Packs a battleground for the web: whole numbers instead of fractions, and compressed. blender/ground.py calls it.   node tools/ground.mjs <file.glb> [floor.webp: a new picture for the floor]
import fs from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const [f, floor] = process.argv.slice(2), doc = await io.read(f), a = fs.statSync(f).size;
if (floor) doc.getRoot().listMaterials().find((m) => m.getName() === 'floor').getBaseColorTexture().setImage(fs.readFileSync(floor)).setMimeType('image/webp');
else await doc.transform(dedup(), weld(), prune({ keepAttributes: true, keepExtras: true }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14 }));
await io.write(f, doc); console.log(f.split('/').at(-2), (a / 1e6).toFixed(2), 'MB ->', (fs.statSync(f).size / 1e6).toFixed(2), 'MB');

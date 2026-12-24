// Makes the light version of each model that the web pages load: <slug>_web.glb
//   node tools/web.mjs [slug ...]     no names = every monster whose model is newer than its light version
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, simplifyPrimitive, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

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
    // thin cloth with a lining stays closer to its shape than the rest.
    (d) => {
      const all = d.getRoot().listMeshes().flatMap((m) => m.listPrimitives()), kind = (p) => p.getMaterial()?.getName() ?? '', n = (l) => l.reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
      const body = all.filter((p) => !kind(p).startsWith('fx')), ratio = Math.min(1, Math.max(52000 - n(all) + n(body), 30000) / n(body));
      for (const p of body) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio, error: kind(p).startsWith('cloth') ? 0.0015 : 0.0035 });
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

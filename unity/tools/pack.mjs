// Build small, individually loadable models. Only the two decks in use need to be in memory.
import fs from 'node:fs';
import path from 'node:path';
import { gzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { NodeIO, Logger } from '@gltf-transform/core';
import { prune } from '@gltf-transform/functions';
import sharp from 'sharp';
import { printArt } from './print-art.mjs';
import { paintUI } from './interface-art.mjs';
import { counters } from './counters.mjs';
import { surfaceTiles } from './surface-tiles.mjs';

// One Blender change can be rehearsed with the same packer as a full export.
// Pass the output of tools/unity.mjs only=... followed by those monster slugs.
const [source='build/unity',...subset] = process.argv.slice(2);
const assets = 'unity/Mythos/Assets';
const resources = assets + '/Mythos/Generated/Resources';
const out = assets + '/StreamingAssets/Mythos';
const data = JSON.parse(fs.readFileSync(assets + '/Mythos/Resources/mythos-data.json'));
const io = new NodeIO();
sharp.concurrency(2);
sharp.cache({memory:32});
let bytes = 0;
function write(name, file) {
  fs.mkdirSync(path.dirname(name), { recursive: true });
  fs.writeFileSync(name, file);
  bytes += file.length;
}

async function model(kind, name) {
  const doc = await io.read(source + '/' + kind + '/' + name + '/' + name + '.gltf');
  doc.setLogger(new Logger(Logger.Verbosity.WARN));
  const root = doc.getRoot();
  for (const node of root.listNodes()) if (node.getName().endsWith('__far')) node.dispose();
  for (const mat of root.listMaterials()) {
    mat.setMetallicRoughnessTexture(null).setOcclusionTexture(null);
  }
  await doc.transform(prune({ keepAttributes: true }));
  const normals=new Set(root.listMaterials().map(m=>m.getNormalTexture()));
  for (const t of root.listTextures()) {
    const normal=normals.has(t);
    const size=normal ? 1024 : kind==='grounds' ? 2048 : 1536;
    const pixels = sharp(t.getImage()).resize(size, size, { fit: 'inside', withoutEnlargement: true });
    const alpha = (await pixels.metadata()).hasAlpha && !(await pixels.stats()).isOpaque;
    const image = await (alpha ? pixels.png() : pixels.jpeg({ quality: normal ? 90 : 92, chromaSubsampling:'4:4:4' })).toBuffer();
    t.setImage(image).setMimeType(alpha ? 'image/png' : 'image/jpeg').setURI('');
  }
  const glb = await io.writeBinary(doc);
  if (glb.length > 32 * 1024 * 1024) throw new Error('Oversized model ' + name);
  write(out + '/' + kind + '/' + name + '.bytes', gzipSync(glb, { level: 4 }));
}
if(subset.length) {
  for(const name of subset) {
    if(!data.monsters.some(c=>c.slug===name))throw Error('Unknown monster '+name);
    await model('monsters',name);
  }
  console.log('Updated Unity monsters',subset.join(', '));
} else await fullExport();

async function fullExport(){
  write(resources + '/Counters.bytes', counters());
  write(resources + '/SurfaceTiles.bytes', await surfaceTiles());
  await paintUI();
  for (const kind of ['props','graves']) {
    for (const file of fs.readdirSync(source + '/' + kind).sort()) {
      if (file.startsWith('.')) continue;
      await model(kind,file);
    }
  }
  const decks = data.walk.map(k => data.decks[k]);
  let count = 0;
  for (const c of data.monsters) {
    if (count++ % 8 === 0 && process.env.MYTHOS_GATE) execFileSync(process.env.MYTHOS_GATE);
    await model('monsters', c.slug);
  }
  for (const g of new Set(decks.map(x => x.ground).concat('arena'))) await model('grounds', g);
  for (const file of Object.keys(data.tableGains)) {
    write(resources + '/fx/' + file + '.mp3', fs.readFileSync(source + '/sound/fx/' + file + '.mp3'));
  }
  for (const font of ['asap-500', 'asap-700', 'alegreya-800', 'alegreya-sc-800']) {
    const file = source + '/fonts/' + font + '.ttf';
    if (fs.existsSync(file)) write(resources + '/' + font + '.ttf', fs.readFileSync(file));
  }
  for (const name of ['OFL-alegreya.txt','OFL-asap.txt'])
    write(assets+'/StreamingAssets/Notices/'+name,fs.readFileSync('assets/fonts/'+name));
  await printArt();
  console.log('Unity player content', count, 'monsters,', decks.length, 'decks,', Math.round(bytes/1e6), 'MB');
}

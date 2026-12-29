// Build small, individually loadable models. Only the two decks in use need to be in memory.
import fs from 'node:fs';
import path from 'node:path';
import { gzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { NodeIO, Logger } from '@gltf-transform/core';
import { prune } from '@gltf-transform/functions';
import sharp from 'sharp';
import { emblem } from '../../game/identity.js';
import { grades, frameSVG } from '../../game/frames.js';
import { cutouts, closer, innerWindow } from '../../game/cutouts.js';
import { OVER } from '../../viewer/over.js';
import { counters } from './counters.mjs';
import { controlSheet } from './controls.mjs';

const source = 'build/unity';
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

write(resources + '/Counters.bytes', counters());
write(resources + '/Controls.bytes',await controlSheet());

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
// Bake the same game-space clip as the browser. Only the small part crossing the rim needs alpha.
async function windowSprites(file,key,cut) {
  const [x,y,w,h]=cut.art;
  const scale=5, size={width:146*scale,height:216*scale};
  const sheet=await sharp(file).resize({...size,fit:'cover'}).png().toBuffer();
  const mask=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${size.width}" height="${size.height}" viewBox="0 0 146 216"><polygon fill="white" points="${cut.outline}"/></svg>`);
  const [left,top,width,height]=cut.box.map(n=>n*scale);
  const clip=await sharp(sheet).ensureAlpha().composite([{input:mask,blend:'dest-in'}]).png().toBuffer();
  write(resources+'/over/'+key+'.bytes',await sharp(clip).extract({left,top,width,height}).png().toBuffer());
  return sharp(sheet).extract({left:Math.round((2.7-x)/w*size.width),top:Math.round((2.7-y)/h*size.height),
    width:Math.round(94.6/w*size.width),height:Math.round(140.36/h*size.height)}).png().toBuffer();
}
async function picture(from, to, width) {
  const file=source+'/'+from+'.png', key=path.basename(to);
  let input=file;
  if(cutouts[key] && !OVER[key])input=await windowSprites(file,key,cutouts[key]);
  else if(closer.has(key)){
    const zoom=innerWindow[2]/94.6;
    const {width:w,height:h}=await sharp(file).metadata();
    input=await sharp(file).extract({left:Math.round(w*(1-1/zoom)/2),top:Math.round(h*(1-1/zoom)/2),
      width:Math.round(w/zoom),height:Math.round(h/zoom)}).png().toBuffer();
  }
  const jpg = await sharp(input).resize({ width, withoutEnlargement: true })
    .flatten({ background: '#191929' }).jpeg({ quality: 88 }).toBuffer();
  write(resources + '/' + to + '.bytes', jpg);
  if (to.startsWith('cards/') || to.startsWith('spells/') || to.startsWith('lit_')) {
    const large = await sharp(input)
      .resize({ width:to.startsWith('lit_') ? 1600 : 640, withoutEnlargement:true })
      .flatten({background:'#191929'}).jpeg({quality:94, chromaSubsampling:'4:4:4'}).toBuffer();
    write(out + '/detail/' + to + '.bytes',large);
  }
}
for (const kind of ['props','graves']) {
  for (const file of fs.readdirSync(source + '/' + kind).sort()) {
    if (file.startsWith('.')) continue;
    await model(kind,file);
  }
}
await picture('cards/places/back', 'back', 256);
for (const kind of ['monster','spell']) for (const rank of grades.keys())
  write(resources+'/frames/'+kind+rank+'.bytes',await sharp(Buffer.from(frameSVG(kind,rank))).png().toBuffer());
const { sign } = JSON.parse(fs.readFileSync('assets/look3/look.json'));
const decks = data.walk.map(k => ({ ...data.decks[k], key: k, artKey: k.toLowerCase() }));
for (const slug of Object.keys(OVER)) {
  const monster = 'assets/monsters/' + slug + '/' + slug + '_over.webp';
  const src = fs.existsSync(monster) ? monster : 'assets/spells/' + slug + '_over.webp';
  write(resources + '/over/' + slug + '.bytes', await sharp(src).resize({ width: 352, withoutEnlargement: true }).png().toBuffer());
}
let count = 0;
for (const c of data.monsters) {
  if (count++ % 8 === 0 && process.env.MYTHOS_GATE) execFileSync(process.env.MYTHOS_GATE);
  await model('monsters', c.slug);
  await picture('cards/monsters/' + c.slug + '_picture', 'cards/' + c.slug, 256);
}
for (const g of new Set(decks.map(x => x.ground).concat('arena'))) await model('grounds', g);
for (const deck of decks) {
  const ace = 'ace_' + deck.artKey;
  const free = source + '/look3/free_' + deck.ace + '.png';
  write(resources + '/crest_' + deck.artKey + '.bytes', await sharp(Buffer.from(emblem(deck.key, sign))).resize(160).png().toBuffer());
  const cover = fs.existsSync(free) ? free : source + '/look3/' + ace + '.png';
  write(resources + '/' + ace + '.bytes', await sharp(cover)
    .resize(670, 548, { fit: 'inside', withoutEnlargement: true }).png().toBuffer());
  write(out + '/detail/' + ace + '.bytes', await sharp(cover)
    .resize(1600, 1440, { fit: 'inside', withoutEnlargement: true }).png().toBuffer());
  for (const [key, w] of [['lit', 900], ['face', 160]]) {
    const name = key + '_' + deck.artKey;
    await picture('look3/' + name, name, w);
  }
}
for (const file of fs.readdirSync(source + '/cards/spells')) {
  if (file.includes('_over.')) continue;
  const name = path.basename(file, '.png');
  await picture('cards/spells/' + name, 'spells/' + name, 256);
}
for (const file of ['tap','draw','summon_medium','spell','hit_light','win','lose','turn_you','turn_foe','fuse']) {
  write(resources + '/fx/' + file + '.mp3', fs.readFileSync(source + '/sound/fx/' + file + '.mp3'));
}
for (const font of ['asap-500', 'asap-700', 'alegreya-800', 'alegreya-sc-800']) {
  const file = source + '/fonts/' + font + '.ttf';
  if (fs.existsSync(file)) write(resources + '/' + font + '.ttf', fs.readFileSync(file));
}
for (const name of ['OFL-alegreya.txt','OFL-asap.txt'])
  write(assets+'/StreamingAssets/Notices/'+name,fs.readFileSync('assets/fonts/'+name));
console.log('Unity player content', count, 'monsters,', decks.length, 'decks,', Math.round(bytes/1e6), 'MB');

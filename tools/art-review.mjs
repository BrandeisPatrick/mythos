// Build the comparison gallery from the two sets of game art.
// node tools/art-review.mjs <output-folder>
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';
import {closer, cutouts, innerWindow, zoomWindow} from '../game/cutouts.js';
import {folio} from '../game/folio.js';
import {frameKind, frameSVG, grades} from '../game/frames.js';
import {cardWindow} from './card-window.mjs';
import {spellFace} from './spell-art.mjs';
import {emblem} from '../game/identity.js';
import {OVER} from '../viewer/over.js';

const source = file => path.resolve(import.meta.dirname, '..', file);
const cards = fs.readFileSync(source('docs/qa/illustrations.tsv'), 'utf8').trimEnd().split(/\r?\n/).slice(1).map(row => {
  const [deck, group, id, name, role, rarity, pose, take] = row.split('\t');
  const kind = role === 'token' ? role : frameKind(id);
  return {id, deck, group, name, kind, rarity, version: [id, pose, take].join('-')};
});

// Keep the registered folio layers at their native resolution (tools/print-scene.mjs).
const px = n => Math.round(n * 6);
const width = px(100), height = px(145.76), pad = px(15), trim = px(2.7);
const inside = {width: width - 2 * trim, height: height - 2 * trim};
const canvas = {width: width + 2 * pad, height: height + 2 * pad, channels: 4, background: '#00000000'};
const frames = new Map();

async function layer(image, x, y) {
  const {data, info: {width, height, channels}} = await image.raw().toBuffer({resolveWithObject: true});
  return {input: data, raw: {width, height, channels}, left: pad + x, top: pad + y};
}

async function earlier(id, kind) {
  const file = source(kind === 'monster' ? `assets/monsters/${id}/${id}_pic.webp` : `assets/spells/${id}.webp`);
  const cut = OVER[id] ? null : cutouts[id];
  const zoom = closer.has(id);
  const [x, y, w, h] = cut || zoom ? (cut?.art ?? innerWindow).map(px) : [trim, trim, inside.width, inside.height];
  const plate = sharp(file).resize(w, h, {fit: 'cover'});
  const face = plate.clone().extract({left: trim - x, top: trim - y, ...inside});
  if (kind === 'spell') return {face};

  if (cut) {
    // Cut the tip from the same scaled picture so it lines up on both sides of the rail.
    const [left, top, width, height] = cut.overlay.map(px);
    const mask = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"
      viewBox="${cut.box.join(' ')}" preserveAspectRatio="none"><polygon points="${cut.outline}" fill="white"/></svg>`);
    const tip = plate.extract({left: left - x, top: top - y, width, height})
      .ensureAlpha().composite([{input: mask, blend: 'dest-in'}]);
    return {face, rim: await layer(tip, left, top)};
  }
  const [left, top, rw, rh] = (zoom ? zoomWindow(OVER[id]) : OVER[id]).map(px);
  const tip = sharp(file.replace(/(_pic)?\.webp$/, '_over.webp')).resize(rw, rh, {fit: 'fill'});
  return {face, rim: await layer(tip, left, top)};
}

async function approved(id, kind) {
  if (kind === 'spell') return {face: await spellFace(id)};
  const face = sharp(source(`assets/folio/${id}.webp`));
  const [x, y] = folio[id].map(px);
  const rim = {input: source(`assets/folio/${id}-rim.webp`), left: pad + x, top: pad + y};
  return {face, rim};
}

async function pair({id, kind, rarity}, folder) {
  const type = kind === 'token' ? 'monster' : kind;
  const rank = grades.findIndex(g => g.name === rarity);
  const key = type + rank;
  if (!frames.has(key)) {
    const frame = sharp(Buffer.from(frameSVG(type, rank))).resize(width, height, {fit: 'fill'});
    frames.set(key, await layer(frame, 0, 0));
  }
  for (const [edition, art] of [['earlier', earlier], ['approved', approved]]) {
    const {face, rim} = await art(id, type);
    const window = await cardWindow(face, type, width, height, pad);
    await sharp({create: canvas}).composite([window, frames.get(key), ...(rim ? [rim] : [])])
      .webp({quality: 94, alphaQuality: 100, effort: 4, smartSubsample: true})
      .toFile(path.join(folder, 'cards', `${id}-${edition}.webp`));
  }
}

const folder = process.argv[2];
if (!folder || process.argv.length !== 3) throw Error('Usage: node tools/art-review.mjs <output-folder>');
sharp.concurrency(1);
sharp.cache(false);
for (const dir of ['cards', 'emblems', 'fonts']) fs.mkdirSync(path.join(folder, dir), {recursive: true});
for (const file of ['gallery.css', 'gallery.js']) {
  fs.copyFileSync(source('tools/art-review/' + file), path.join(folder, file));
}
// Pages supplies revision.txt. Standalone previews follow the frame and
// gallery sources. Keep this cache key separate from saved card decisions.
const revision=path.resolve(folder,'../revision.txt');
const version=fs.existsSync(revision)?fs.readFileSync(revision,'utf8').trim():
  createHash('sha256').update(JSON.stringify(cards)).update(fs.readFileSync(import.meta.filename))
    .update(fs.readFileSync(source('game/frames.js')))
    .update(fs.readFileSync(source('tools/card-window.mjs')))
    .update(fs.readFileSync(source('tools/spell-art.mjs')))
    .update(fs.readFileSync(source('blender/illustrations/spell-windows.json')))
    .update(fs.readFileSync(path.join(folder,'gallery.css')))
    .update(fs.readFileSync(path.join(folder,'gallery.js'))).digest('hex').slice(0,16);
if(!/^[a-f0-9]{16,64}$/.test(version))throw Error('Invalid gallery release identifier');
const html=fs.readFileSync(source('tools/art-review/index.html'),'utf8')
  .replace(/(gallery\.css|gallery\.js|emblems\/Dragon\.svg)"/g,'$1?v='+version+'"');
fs.writeFileSync(path.join(folder,'index.html'),html);
for (const file of ['Oxanium-800.ttf', 'asap-500.woff2', 'asap-700.woff2', 'alegreya-800.woff2',
  'OFL-oxanium.txt', 'OFL-asap.txt', 'OFL-alegreya.txt']) {
  fs.copyFileSync(source('assets/fonts/' + file), path.join(folder, 'fonts', file));
}
fs.copyFileSync(source('assets/lobby/Pearl.webp'), path.join(folder, 'Pearl.webp'));
const {sign} = JSON.parse(fs.readFileSync(source('assets/look3/look.json'), 'utf8'));
for (const deck of new Set(cards.map(c => c.deck))) {
  if (deck !== 'Shared') fs.writeFileSync(path.join(folder, 'emblems', deck + '.svg'), emblem(deck, sign));
}
for (const [index, card] of cards.entries()) {
  await pair(card, folder);
  if ((index + 1) % 10 === 0 && process.env.MYTHOS_GATE) execFileSync(process.env.MYTHOS_GATE);
}
fs.writeFileSync(path.join(folder, 'cards.json'), JSON.stringify(cards));
console.log('Built', cards.length, 'pairs in', folder);

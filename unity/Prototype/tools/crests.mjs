// The signs of the eight decks in the colours of their faction: node crests.mjs out_dir [signs.png]     (the same drawings as in the game, game/crests.js)
// Of the two decks of a faction one has a dark plate and one a light one.
import sharp from 'sharp'; import { writeFileSync, mkdirSync } from 'fs';
import { crests } from '../../../game/crests.js'; import { identity } from '../../../game/identity.js';
const LOOK = { // plate, ink, rim
  Dragon: ['#4b2390', '#ffffff', '#e6b64a'], Topology: ['#f6ecd6', '#2a1838', '#e6b64a'], Racer: ['#0e3038', '#ffffff', '#35e0ae'], Starship: ['#e6fbf4', '#0e3038', '#2fd8a8'],
  Bird: ['#1b1722', '#ffffff', '#a070ff'], Trooper: ['#7136d8', '#ffffff', '#cdb4ff'], Garden: ['#3f8fdc', '#ffffff', '#f2d070'], Magician: ['#e4f2ff', '#1d3f7c', '#e0b04a'] };
const [out, sheet] = process.argv.slice(2); mkdirSync(out, { recursive: true });
for (const [deck, [plate, ink, rim]] of Object.entries(LOOK)) {
  const { path, scale } = identity(deck), c = crests[deck], dark = ink !== '#ffffff', mark = `<path fill-rule="evenodd" d="${c.path}"/>`, in_ = (c.detail ?? []).map(([fill, d, mirror]) => { const l = `<path fill="${fill}" d="${d}"/>`; return mirror ? l + `<g transform="scale(-1 1)">${l}</g>` : l; }).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="-130 -130 260 260" stroke-linejoin="round"><path d="${path}" fill="${plate}" stroke="#131a2c" stroke-width="5"/><path d="${path}" transform="scale(.95)" fill="none" stroke="${rim}" stroke-width="6"/><g transform="scale(${scale})" color="${plate}" fill="${ink}">${dark ? '' : `<g stroke="#111a2b" stroke-width="7">${mark}</g>`}${mark}${in_}</g></svg>`;
  writeFileSync(`${out}/crest_${deck.toLowerCase()}.bytes`, await sharp(Buffer.from(svg)).resize(256).png().toBuffer());
}
if (sheet) { // the nine signs of the home menu, cut from their sheet (white.py signs)
  const n = (await sharp(sheet).metadata()).width / 3 | 0;
  for (const [i, k] of ['duel', 'decks', 'story', 'learn', 'load', 'cards', 'sound', 'mute', 'mask'].entries()) await sharp(sheet).extract({ left: i % 3 * n, top: (i / 3 | 0) * n, width: n, height: n }).png().toFile(`${out}/s_${k}.png`);
}
console.log(Object.keys(LOOK).length, 'crests');

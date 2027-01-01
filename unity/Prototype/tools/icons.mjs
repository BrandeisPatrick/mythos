// The signs of the prototype, drawn once and saved as white pictures: node icons.mjs out_dir
import { chromium } from 'playwright'; import { writeFileSync } from 'fs';
const out = process.argv[2], s = (d, w = 7) => `<path d="${d}" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`, f = d => `<path d="${d}" fill="#fff"/>`;
const I = {
  map: s('M14 26 38 16 62 26 86 16V74L62 84 38 74 14 84Z') + s('M38 16V74M62 26V84', 5),
  hero: f('M50 12a17 17 0 1 1-.01 0Z') + f('M18 88c0-24 13-38 32-38s32 14 32 38Z'),
  units: s('M30 20H64a5 5 0 0 1 5 5V75a5 5 0 0 1-5 5H30a5 5 0 0 1-5-5V25a5 5 0 0 1 5-5Z') + s('M78 30 88 33 76 84 46 90', 6) + f('M47 34 55 50 47 66 39 50Z'),
  summon: s('M50 50m-34 0a34 34 0 1 1 68 0a34 34 0 1 1-68 0') + f('M50 22 56 44 78 50 56 56 50 78 44 56 22 50 44 44Z'),
  close: s('M26 26 74 74M74 26 26 74', 9), back: s('M60 20 30 50 60 80', 10), next: s('M40 20 70 50 40 80', 10), play: f('M34 20 80 50 34 80Z'),
  door: s('M26 88V30C26 16 74 16 74 30V88') + s('M14 88H86') + f('M62 56a4 4 0 1 1-.01 0Z'), turn: s('M22 44C30 30 70 30 78 44M78 44 80 28M78 44 62 42', 7) + s('M22 60C30 74 70 74 78 60', 7),
  // the four lands
  D: f('M50 4 54 22 46 22ZM50 96 46 78 54 78ZM4 50 22 46 22 54ZM96 50 78 54 78 46ZM17 17 33 27 27 33ZM83 17 73 33 67 27ZM17 83 27 67 33 73ZM83 83 67 73 73 67Z') + s('M50 50m-25 0a25 25 0 1 1 50 0a25 25 0 1 1-50 0', 6) + f('M50 32 56 50 50 68 44 50Z') + f('M32 50 50 45 68 50 50 55Z'),
  F: s('M68 18A37 37 0 1 1 46 13', 10) + f('M50 26 72 46 72 56 50 37 28 56 28 46ZM50 46 72 66 72 76 50 57 28 76 28 66Z'),
  X: s('M12 62 34 40M34 40a13 13 0 0 1 18 0M66 60 88 38', 0.01) + s('M16 16 40 40M84 84 60 60M84 16 60 40M16 84 40 60', 11) + f('M50 34 55 45 66 50 55 55 50 66 45 55 34 50 45 45Z'),
  R: f('M47 84C22 80 8 58 6 32 22 40 30 48 34 58 30 42 30 28 36 14 44 28 48 52 47 84Z') + f('M53 84C78 80 92 58 94 32 78 40 70 48 66 58 70 42 70 28 64 14 56 28 52 52 53 84Z'),
};
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 128, height: 128 } });
for (const [k, v] of Object.entries(I)) { await p.setContent(`<body style="margin:0;background:transparent"><svg width="128" height="128" viewBox="-4 -4 108 108">${v}</svg>`); writeFileSync(`${out}/i_${k}.png`, await p.screenshot({ omitBackground: true })); }
await b.close(); console.log(Object.keys(I).length, 'signs');

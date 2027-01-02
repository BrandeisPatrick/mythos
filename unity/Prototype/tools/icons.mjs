// The signs of the prototype, drawn once and saved as white pictures: node icons.mjs out_dir [name ...]
import { chromium } from 'playwright'; import { writeFileSync } from 'fs';
const [out, ...only] = process.argv.slice(2), s = (d, w = 7) => `<path d="${d}" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`, f = d => `<path d="${d}" fill="#fff"/>`;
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
  // the white screens: home, duel, friend, decks
  home: s('M14 48 50 18 86 48') + s('M24 44V82H42V60H58V82H76V44'), decks: s('M12 34 50 16 88 34 50 52Z') + s('M12 52 50 70 88 52') + s('M12 69 50 87 88 69'),
  cards: s('M38 24H78a6 6 0 0 1 6 6V80H38Z') + s('M28 30 14 34 28 82') + f('M61 36 68 52 61 68 54 52Z'), sound: s('M12 38H30L50 20V80L30 62H12Z') + s('M64 36a20 20 0 0 1 0 28M76 24a37 37 0 0 1 0 52'), mute: s('M12 38H30L50 20V80L30 62H12Z') + s('M66 40 86 60M86 40 66 60'),
  load: s('M50 12V60M30 42 50 62 70 42') + s('M14 66V84H86V66'), mind: s('M28 28H72V72H28Z') + s('M40 28V14M60 28V14M40 86V72M60 86V72M28 40H14M28 60H14M86 40H72M86 60H72') + f('M50 38 54 46 62 50 54 54 50 62 46 54 38 50 46 46Z'),
  friend: s('M36 46a15 15 0 1 1 .01 0Z') + s('M10 84c0-20 10-28 26-28s26 8 26 28') + s('M64 18a15 15 0 0 1 0 27M72 58c11 2 18 11 18 26'), plus: s('M50 18V82M18 50H82', 10), join: s('M46 14H82V86H46') + s('M12 50H58M42 32 60 50 42 68', 8),
  copy: s('M36 32H82V86H36Z') + s('M64 20V14H18V68H24'), paste: s('M30 20H18V88H82V20H70') + s('M34 12H66V30H34Z') + s('M34 50H66M34 66H56', 6), pin: s('M50 90C30 64 22 52 22 38a28 28 0 1 1 56 0c0 14-8 26-28 52Z') + f('M50 28a10 10 0 1 1-.01 0Z'), check: s('M16 52 40 76 84 26', 11),
  ask: s('M32 36c0-26 38-26 38-3 0 16-20 16-20 32', 10) + f('M50 76a6.500 6.500 0 1 1-.01 0Z'), again: s('M80 34A36 36 0 1 0 86 56', 8) + s('M82 12V36H58', 8), edit: s('M16 84 20 64 66 18 82 34 36 80Z') + s('M56 28 72 44', 6), erase: s('M34 22H88V78H34L10 50Z') + s('M50 40 70 60M70 40 50 60'),
  target: s('M50 50m-36 0a36 36 0 1 1 72 0a36 36 0 1 1-72 0') + s('M50 50m-17 0a17 17 0 1 1 34 0a17 17 0 1 1-34 0') + f('M50 44a6 6 0 1 1-.01 0Z'), story: s('M50 26C38 16 24 15 10 18V78c14-3 28-2 40 8 12-10 26-11 40-8V18c-14-3-28-2-40 8ZM50 26V86'), go: s('M20 20 50 50 20 80M52 20 82 50 52 80', 9),
  brand: `<g transform="translate(-2 -2) scale(3.25)">${f('M16 1l4 6-4 5-4-5zM1 5l9 4 6 7 6-7 9-4-3 9-5 1 3 1-2 4-4 1-4 10-4-10-4-1-2-4 3-1-5-1zM9 12l5 7-1 3 3 4 3-4-1-3 5-7-7 6z')}</g>`,
};
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 128, height: 128 } });
for (const [k, v] of Object.entries(I).filter(([k]) => !only.length || only.includes(k))) { await p.setContent(`<body style="margin:0;background:transparent"><svg width="128" height="128" viewBox="-4 -4 108 108">${v}</svg>`); writeFileSync(`${out}/i_${k}.png`, await p.screenshot({ omitBackground: true })); }
await b.close(); console.log(only.length || Object.keys(I).length, 'signs');

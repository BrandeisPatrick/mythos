// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const WAIT = { // who waits for the rest of a deck that is still being built, with its role and what a recipe needs; they play in the tests and in tools/balance.mjs with their numbers from tools/values.txt
  masquerin: 'Hero small', galerin: 'Hero form', murarin: 'Hero form', lancerin: 'Hero form', alarin: 'Hero form', cinderin: 'Hero form', aurorin: 'Hero form',
  lodegar: 'Tech small', medusync: 'Tech small', coilopter: 'Tech small', palmagon: 'Tech small', solenake: 'Tech small', repulsar: 'Tech medium', fluxara: 'Tech medium', polarion: 'Tech ace',
  quartowl: 'Magician small', vellumyr: 'Magician small', blottle: 'Magician small', markadder: 'Magician small', chaptelain: 'Magician small', snaptome: 'Magician medium', foldenburg: 'Magician medium', folianix: 'Magician ace',
  jabberclaw: 'Sports small', fairquill: 'Sports small', volanta: 'Sports small', laceron: 'Sports small', helikar: 'Sports small', blitzhorn: 'Sports medium', courtoise: 'Sports medium', stadiodon: 'Sports ace',
  aurippos: 'Myth small', tholodon: 'Myth small', strixaspis: 'Myth small', trileon: 'Myth small', amphorax: 'Myth small', asterax: 'Myth medium', cerbaros: 'Myth medium', stylodrax: 'Myth ace',
  holdfast: 'Sports small', sprinter: 'Sports small', kickstar: 'Sports small', batter: 'Sports small', boxer: 'Sports small', quarterback: 'Sports medium', centre: 'Sports medium', captain: 'Sports ace',
  figure_eight: 'Topology fusion', fivefold: 'Topology fusion',
  bun: 'Kitchen small', cheddar: 'Kitchen small', patty: 'Kitchen small', fillet: 'Kitchen small', lettuce: 'Kitchen small', tomato: 'Kitchen small',
  grilled_cheese: 'Kitchen fusion', burger: 'Kitchen fusion', fish_sandwich: 'Kitchen fusion', garden_club: 'Kitchen fusion', cheeseburger: 'Kitchen fusion',
};
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug) && !WAIT[slug]).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => ({ ...c, extra: c.role === 'fusion', old: true }));
const values = Object.fromEntries(read('tools/values.txt').split('\n').map((l) => l.split(' ')).map(([slug, ...n]) => [slug, n.slice(0, 3).map(Number)]));
export const guests = Object.entries(WAIT).filter(([slug]) => !playing.has(slug)).map(([slug, line]) => { const [deck, role, ...needs] = line.split(' '), [level, atk, defense] = values[slug]; return { slug, name: slug, deck, role, level, atk, defense, attribute: 'LIGHT', type: deck, lore: '', ...(['form', 'recipe', 'fusion'].includes(role) ? { extra: true } : {}), ...(needs.length ? { needs } : {}) }; });
// The decks as they will be: where new ones wait, those they replace have left, except a fused one.
const rest = new Set([...read('tools/rest.txt').split(/\s+/), ...'loafric tomatoad emmentail porkullis mantamelt bunkertoise submoray sandwyrm bitorvane sellaphyr ampulvora fairquill jabberclaw helikar volanta laceron courtoise blitzhorn stadiodon grandslam'.split(' ')]); // and those that leave when their deck's new ones are in
export const soon = [...all.filter((c) => !rest.has(c.slug) && (c.extra || !guests.some((g) => g.deck === c.deck && !g.extra))).map((c) => { const [level, atk, defense] = values[c.slug] ?? [c.level, c.atk, c.defense]; return { ...c, level, atk, defense }; }), ...guests]; // with the numbers of tools/values.txt, also before they are packed

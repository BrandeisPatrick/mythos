// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug)).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => ({ ...c, extra: c.role === 'fusion', old: true }));
// Stand-ins for the decks whose monsters are still being built; tools/balance.mjs plays them too. They go once the real ones lie in assets/monsters.
const one = (deck, role, line) => line.trim().split('\n').map((l) => { const [slug, level, atk, defense, ...needs] = l.trim().split(/\s+/); return { slug, name: slug.replace('_', ' '), deck, role, level: +level, atk: +atk, defense: +defense, attribute: 'LIGHT', type: deck, lore: '', ...(role === 'form' || role === 'recipe' ? { extra: true } : {}), ...(needs.length ? { needs } : {}) }; });
export const guests = [
  ...one('Hero', 'small', 'plain_hero 4 1600 1400'),
  ...one('Hero', 'form', `form_swift 5 1700 1200
    form_bastion 5 1500 2800
    form_lance 6 2300 1400
    form_wing 6 1700 1600
    form_ember 6 2100 1700
    form_final 8 3000 2600`),
];

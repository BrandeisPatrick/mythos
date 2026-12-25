// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const WAIT = { // who waits for the rest of a deck that is still being built, with its role and what a recipe needs; they play in the tests and in tools/balance.mjs with their numbers from tools/values.txt
  masquerin: 'Hero small', galerin: 'Hero form', murarin: 'Hero form', lancerin: 'Hero form', alarin: 'Hero form', cinderin: 'Hero form', aurorin: 'Hero form',
  loafric: 'Kitchen normal', tomatoad: 'Kitchen normal', emmentail: 'Kitchen normal', porkullis: 'Kitchen normal', mantamelt: 'Kitchen recipe loafric emmentail', bunkertoise: 'Kitchen recipe loafric porkullis',
  subodile: 'Kitchen recipe loafric tomatoad porkullis', sandwyrm: 'Kitchen recipe loafric emmentail tomatoad', clubossus: 'Kitchen recipe loafric emmentail tomatoad porkullis',
};
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug) && !WAIT[slug]).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => ({ ...c, extra: c.role === 'fusion', old: true }));
const values = Object.fromEntries(read('tools/values.txt').split('\n').map((l) => l.split(' ')).map(([slug, ...n]) => [slug, n.slice(0, 3).map(Number)]));
export const guests = Object.entries(WAIT).filter(([slug]) => !playing.has(slug)).map(([slug, line]) => { const [deck, role, ...needs] = line.split(' '), [level, atk, defense] = values[slug]; return { slug, name: slug, deck, role, level, atk, defense, attribute: 'LIGHT', type: deck, lore: '', ...(role === 'form' || role === 'recipe' ? { extra: true } : {}), ...(needs.length ? { needs } : {}) }; });

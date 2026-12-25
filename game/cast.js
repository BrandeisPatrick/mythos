// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const values = Object.fromEntries(read('tools/values.txt').split('\n').map((l) => l.split(' ')).map(([slug, ...n]) => [slug, n.slice(0, 3).map(Number)]));
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug)).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => { const [level, atk, defense] = values[c.slug] ?? [c.level, c.atk, c.defense]; return { ...c, level, atk, defense, extra: ['fusion', 'form', 'recipe'].includes(c.role), old: true }; });
// The decks as they are, with the numbers of tools/values.txt, also before they are packed.
export const soon = all.map((c) => { const [level, atk, defense] = values[c.slug] ?? [c.level, c.atk, c.defense]; return { ...c, level, atk, defense }; });

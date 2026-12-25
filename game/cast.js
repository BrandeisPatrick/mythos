// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
const playing = new Set(all.map((c) => c.slug)), named = [...read('tools/rest.txt').split(/\s+/), ...read('tools/values.txt').split('\n').filter((l) => !l.startsWith('#')).map((l) => l.split(' ')[0])]; // and those that wait for the rest of their deck
export const old = named.filter((slug) => slug && !playing.has(slug)).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => ({ ...c, extra: c.role === 'fusion', old: true }));

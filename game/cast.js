// For the tests: every monster of the game, and those that have made way for a better one (tools/rest.txt). The rules are tested with both.
import fs from 'node:fs';
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
export const all = JSON.parse(read('assets/monsters/index.json'));
export const old = read('tools/rest.txt').split(/\s+/).filter(Boolean).map((slug) => JSON.parse(read(`assets/monsters/${slug}/${slug}.json`))).map((c) => ({ ...c, extra: c.role === 'fusion', old: true }));

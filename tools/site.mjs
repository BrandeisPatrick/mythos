// Collects the public website in build/site: only what the browser loads, nothing from Blender.
//   node tools/site.mjs     run tools/web.mjs and tools/pack.py first
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'build/site');
let sum = 0, n = 0;
const put = (f) => { const to = path.join(out, f); fs.mkdirSync(path.dirname(to), { recursive: true }); fs.copyFileSync(path.join(root, f), to); sum += fs.statSync(to).size; n++; };
fs.rmSync(out, { recursive: true, force: true });
// Program files come from the last commit, so that nothing half-finished goes in.
const sent = (f) => { const to = path.join(out, f); fs.mkdirSync(path.dirname(to), { recursive: true }); fs.writeFileSync(to, execFileSync('git', ['show', `HEAD:${f}`], { cwd: root, maxBuffer: 1e8 })); n++; };
for (const f of ['index.html', 'game/table.css', 'game/table.js', 'game/world.js', 'game/rules.js', 'game/net.js', 'viewer/look.js', 'viewer/cards.css']) sent(f);
if (fs.existsSync(path.join(root, 'assets/ui'))) for (const f of fs.readdirSync(path.join(root, 'assets/ui'))) if (f.endsWith('.webp')) put(`assets/ui/${f}`);
for (const f of fs.readdirSync(path.join(root, 'assets/spells'))) if (f.endsWith('.webp')) put(`assets/spells/${f}`);
for (const g of fs.readdirSync(path.join(root, 'assets/grounds'))) for (const f of ['ground.json', 'ground.glb', 'sky.webp']) put(`assets/grounds/${g}/${f}`);
const cards = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json'))).filter((c) => c.web && c.card);
for (const c of cards) { put(`assets/monsters/${c.slug}/${c.web}`); put(`assets/monsters/${c.slug}/${c.card}`); for (const k of ['model', 'art', 'tris', 'bones', 'battle', '_warn', 'min', 'max']) delete c[k]; }
fs.writeFileSync(path.join(out, 'assets/monsters/index.json'), `[\n${cards.map((c) => JSON.stringify(c)).join(',\n')}\n]\n`);
fs.writeFileSync(path.join(out, '.nojekyll'), '');
console.log(n, 'files', (sum / 1e6).toFixed(0), 'MB,', cards.length, 'monsters');

// Collects the public website in build/site: only what the browser loads, nothing from Blender.
//   node tools/site.mjs     run tools/web.mjs and tools/pack.py first
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'build/site');
let sum = 0, n = 0;
// Everything comes from the last commit, so that nothing half-finished goes online.
const git = (...a) => execFileSync('git', a, { cwd: root, maxBuffer: 1e9 }), all = git('ls-tree', '-r', '--name-only', 'HEAD', '--', 'index.html', 'game', 'viewer', 'assets').toString().split('\n'), have = new Set(all);
const put = (f) => { if (!have.has(f)) throw new Error('not committed: ' + f); const to = path.join(out, f), data = git('show', `HEAD:${f}`); fs.mkdirSync(path.dirname(to), { recursive: true }); fs.writeFileSync(to, data); sum += data.length; n++; };
fs.rmSync(out, { recursive: true, force: true });
for (const f of all) if (f === 'index.html' || /^game\/[^/]+\.(js|css)$/.test(f) && !f.endsWith('.test.js') || /^assets\/(ui|spells|cards|graves|surface)\/[^/]+\.(webp|glb|jpg)$/.test(f) || /^assets\/fonts\/[^/]+\.(woff2|txt)$/.test(f) || /^assets\/sound\/(fx|music)\/[^/]+\.mp3$/.test(f) || /^assets\/grounds\/[^/]+\/(ground\.json|ground\.glb|sky\.webp)$/.test(f)) put(f);
for (const f of ['viewer/look.js', 'viewer/print.js', 'viewer/measure.js', 'viewer/signs.js', 'viewer/cards.css']) put(f);
const cards = JSON.parse(git('show', 'HEAD:assets/monsters/index.json')).filter((c) => c.web && c.card);
for (const c of cards) { put(`assets/monsters/${c.slug}/${c.web}`); put(`assets/monsters/${c.slug}/${c.card}`); for (const k of ['model', 'art', 'tris', 'bones', 'battle', '_warn', 'min', 'max']) delete c[k]; }
fs.writeFileSync(path.join(out, 'assets/monsters/index.json'), `[\n${cards.map((c) => JSON.stringify(c)).join(',\n')}\n]\n`);
fs.writeFileSync(path.join(out, '.nojekyll'), '');
console.log(n, 'files', (sum / 1e6).toFixed(0), 'MB,', cards.length, 'monsters');

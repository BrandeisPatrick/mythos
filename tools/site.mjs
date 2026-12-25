// Collects the public website in build/site: only what the browser loads, nothing from Blender.
//   node tools/site.mjs     run tools/web.mjs and tools/pack.py first
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'build/site');
let sum = 0, n = 0;
// Everything comes from the last commit, so that nothing half-finished goes online.
const git = (...a) => execFileSync('git', a, { cwd: root, maxBuffer: 1e9 }), list = git('ls-tree', '-r', '-l', 'HEAD', '--', 'index.html', 'game', 'viewer', 'assets').toString().split('\n').filter(Boolean).map((l) => l.match(/^\S+ \S+ (\S+) +(\d+|-)\t(.*)$/)), all = list.map((l) => l[3]), have = new Set(all);
const about = new Map(list.map(([, id, size, f]) => [f, { mark: id.slice(0, 16), bytes: +size }])); // git's number of a file's content: game/read.js keeps a monster between visits only under it
const put = (f) => { if (!have.has(f)) throw new Error('not committed: ' + f); const to = path.join(out, f), data = git('show', `HEAD:${f}`); fs.mkdirSync(path.dirname(to), { recursive: true }); fs.writeFileSync(to, data); sum += data.length; n++; };
fs.rmSync(out, { recursive: true, force: true });
for (const f of all) if (f === 'index.html' || /^game\/[^/]+\.(js|css)$/.test(f) && !f.endsWith('.test.js') || /^assets\/(ui|spells|scenes|cards|graves|props|surface)\/[^/]+\.(webp|glb|jpg)$/.test(f) || /^assets\/fonts\/[^/]+\.(woff2|txt)$/.test(f) || f === 'assets/scenes/index.json' || /^assets\/sound\/(fx|music)\/[^/]+\.mp3$/.test(f) || /^assets\/grounds\/[^/]+\/(ground\.json|ground\.glb|sky\.webp)$/.test(f)) put(f);
for (const f of ['viewer/look.js', 'viewer/print.js', 'viewer/cards.css', 'viewer/icons.css']) put(f);
const cards = JSON.parse(git('show', 'HEAD:assets/monsters/index.json')).filter((c) => c.web && c.card);
for (const c of cards) { put(`assets/monsters/${c.slug}/${c.web}`); put(`assets/monsters/${c.slug}/${c.card}`); if (c.pic) put(`assets/monsters/${c.slug}/${c.pic}`); for (const k of ['model', 'art', 'tris', 'bones', 'battle', '_warn', 'min', 'max']) delete c[k]; Object.assign(c, about.get(`assets/monsters/${c.slug}/${c.web}`)); }
fs.writeFileSync(path.join(out, 'assets/monsters/index.json'), `[\n${cards.map((c) => JSON.stringify(c)).join(',\n')}\n]\n`);
for (const f of all) if (/^assets\/grounds\/[^/]+\/ground\.json$/.test(f)) { const to = path.join(out, f); fs.writeFileSync(to, JSON.stringify({ ...JSON.parse(fs.readFileSync(to, 'utf8')), bytes: about.get(f.replace('.json', '.glb'))?.bytes })); } // so that the loading bar knows how much is still to come
fs.writeFileSync(path.join(out, '.nojekyll'), '');
console.log(n, 'files', (sum / 1e6).toFixed(0), 'MB,', cards.length, 'monsters');

// Collects the public website in build/site: only what the browser loads, nothing from Blender.
//   node tools/site.mjs     requires npm ci and the committed game
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'build/site');
let sum = 0, n = 0;
// Everything comes from the last commit, so that nothing half-finished goes online.
const git = (...a) => execFileSync('git', a, { cwd: root, maxBuffer: 1e9 }), list = git('ls-tree', '-r', '-l', 'HEAD', '--', 'index.html', 'manifest.webmanifest', 'sw.js', 'game', 'viewer', 'assets').toString().split('\n').filter(Boolean).map((l) => l.match(/^\S+ \S+ (\S+) +(\d+|-)\t(.*)$/)), all = list.map((l) => l[3]), have = new Set(all);
const about = new Map(list.map(([, id, size, f]) => [f, { id, mark: id.slice(0, 16), bytes: +size }])); // git's number of a file's content: game/read.js keeps a monster between visits only under it
function put(f) {
  const entry = about.get(f);
  if (!entry) throw new Error('not committed: ' + f);
  const data = fs.readFileSync(path.join(root, f));
  const id = createHash('sha1').update(`blob ${data.length}\0`).update(data).digest('hex');
  if (id !== entry.id) throw new Error('uncommitted change: ' + f);
  const to = path.join(out, f);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.writeFileSync(to, data);
  sum += data.length;
  n++;
}
fs.rmSync(out, { recursive: true, force: true });
for (const f of all) if (['index.html', 'manifest.webmanifest', 'sw.js'].includes(f) || /^assets\/home\/[^/]+\.png$/.test(f) || /^game\/[^/]+\.(js|css)$/.test(f) && !f.endsWith('.test.js') || /^assets\/(ui|spells|scenes|cards|graves|props|surface|look3)\/[^/]+\.(webp|glb|jpg)$/.test(f) && !/\/print_/.test(f) || f === 'assets/look3/look.json' || /^assets\/royale\/[^/]+\.json$/.test(f) || /^assets\/fonts\/[^/]+\.(woff2|txt)$/.test(f) || f === 'assets/scenes/index.json' || /^assets\/sound\/(fx|music)\/[^/]+\.mp3$/.test(f) || /^assets\/grounds\/[^/]+\/(ground\.json|ground\.glb|sky\.webp)$/.test(f)) put(f);
for (const f of ['viewer/look.js', 'viewer/print.js', 'viewer/over.js', 'viewer/cards.css', 'viewer/icons.css']) put(f);
const cards = JSON.parse(git('show', 'HEAD:assets/monsters/index.json')).filter((c) => c.web && c.card);
for (const c of cards) { put(`assets/monsters/${c.slug}/${c.web}`); put(`assets/monsters/${c.slug}/${c.card}`); if (c.pic) put(`assets/monsters/${c.slug}/${c.pic}`); const over = `assets/monsters/${c.slug}/${c.slug}_over.webp`; if (have.has(over)) put(over); for (const k of ['model', 'art', 'tris', 'bones', 'battle', '_warn', 'min', 'max']) delete c[k]; const { mark, bytes } = about.get(`assets/monsters/${c.slug}/${c.web}`); Object.assign(c, { mark, bytes }); }
fs.writeFileSync(path.join(out, 'assets/monsters/index.json'), `[\n${cards.map((c) => JSON.stringify(c)).join(',\n')}\n]\n`);
for (const f of all) if (/^assets\/grounds\/[^/]+\/ground\.json$/.test(f)) { const to = path.join(out, f); fs.writeFileSync(to, JSON.stringify({ ...JSON.parse(fs.readFileSync(to, 'utf8')), bytes: about.get(f.replace('.json', '.glb'))?.bytes })); } // so that the loading bar knows how much is still to come
// Bundle only the three.js modules reached by the game, including their license.
// This lets a first visit work with only the game origin available.
{
  const files = {}, add = (name, b) => { files[name] = [createHash('sha256').update(b).digest('hex').slice(0, 32), b.length]; }, walk = (d) => fs.readdirSync(path.join(out, d), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).flatMap((x) => (x.isDirectory() ? walk(`${d}${x.name}/`) : [`${d}${x.name}`]));
  const late = [/_card\.webp$|_pic\.webp$|_over\.webp$|^assets\/look3\/(win|vs)_|^assets\/royale\//, /^assets\/spells\//, /^assets\/(props|graves)\//, /^assets\/grounds\//, /_web\.glb$/, /^assets\/sound\/music\//, /^assets\/scenes\/.*webp$/ /* only for ?look=0 */], rank = (f) => late.findIndex((r) => r.test(f)) + 1;
  const own = walk('').filter((f) => !/^(sw\.js|manifest\.webmanifest|kept\.json|\.nojekyll|assets\/home\/.*|assets\/ui\/shared\.jpg|assets\/fonts\/.*\.txt)$/.test(f)).sort((a, b) => rank(a) - rank(b));
  const from = JSON.parse(fs.readFileSync(path.join(out, 'index.html'), 'utf8').match(/<script type="importmap">(.*?)<\/script>/)[1]).imports, three = path.join(root, 'node_modules/three/'), web = from.three.replace('build/three.module.js', ''), v = JSON.parse(fs.readFileSync(`${three}package.json`)).version;
  if (!web.endsWith(`three@${v}/`)) throw new Error(`three.js: index.html wants ${web}, node_modules holds ${v}: npm ci`);
  const there = (s) => (s === 'three' ? 'build/three.module.js' : s.replace('three/addons/', 'examples/jsm/')), seen = new Set(), take = (f) => { if (seen.has(f)) return; seen.add(f); for (const [, s] of fs.readFileSync(three + f, 'utf8').matchAll(/\bfrom\s*['"]((?:\.|three)[^'"]*)['"]/g)) take(s.startsWith('.') ? path.posix.join(path.posix.dirname(f), s) : there(s)); };
  for (const f of own.filter((x) => x.endsWith('.js'))) for (const [, s] of fs.readFileSync(path.join(out, f), 'utf8').matchAll(/from '(three[^']*)'/g)) take(there(s));
  const vendor = `vendor/three-${v}/`;
  for (const f of [...seen, 'LICENSE'].sort()) {
    const target = path.join(out, vendor, f);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.copyFileSync(path.join(three, f), target);
    add(vendor + f, fs.readFileSync(target));
  }
  const index = path.join(out, 'index.html');
  fs.writeFileSync(index, fs.readFileSync(index, 'utf8').replaceAll(web, './' + vendor));
  for (const f of own) add(f, fs.readFileSync(path.join(out, f)));
  const main = Object.keys(files).filter((f) => !rank(f)), size = (l) => (l.reduce((k, f) => k + files[f][1], 0) / 1e6).toFixed(1), version = createHash('sha256').update(JSON.stringify(files)).digest('hex').slice(0, 12);
  fs.writeFileSync(path.join(out, 'kept.json'), JSON.stringify({ form: 1, version, main, files })); console.log(`Home Screen: version ${version}, ${Object.keys(files).length} files, ${size(Object.keys(files))} MB, the first ${main.length} with ${size(main)} MB`);
}
if (process.env.HOME_STOP) { fs.copyFileSync(path.join(root, 'tools/home-stop.js'), path.join(out, 'sw.js')); fs.rmSync(path.join(out, 'kept.json')); console.log('Home Screen: switched off for everybody'); } // the way back, docs/HOME.md
fs.writeFileSync(path.join(out, 'revision.txt'), git('rev-parse', 'HEAD'));
console.log(n, 'files', (sum / 1e6).toFixed(0), 'MB,', cards.length, 'monsters');

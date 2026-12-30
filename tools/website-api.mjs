// Record the exact Pages files in CI. Locally compare a sample or pass --all for every file.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {setTimeout as wait} from 'node:timers/promises';
import {parseArgs} from 'node:util';
import {playerSource} from '../unity/tools/player-source.mjs';

const root = 'https://brandeispatrick.github.io/mythos/';
const {values, positionals} = parseArgs({allowPositionals:true, options:{all:{type:'boolean'}, manifest:{type:'boolean'}}});
const site = positionals[0] ?? 'build/site';
const local = file => path.join(site, file);
const revision = fs.readFileSync(local('revision.txt'), 'utf8').trim();
const unitySource = playerSource();
const gallery = file => /^art\/cards\/[^/]+-(earlier|approved)\.webp$/.test(file);
async function digest(file) {
  const hash = createHash('sha256');
  for await (const chunk of fs.createReadStream(file)) hash.update(chunk);
  return hash.digest('hex');
}

const files = {};
for (const file of fs.readdirSync(site, {recursive:true}).map(f => f.split(path.sep).join('/')).sort()) {
  if (file === 'release.json') continue;
  const stat = fs.lstatSync(local(file));
  if (stat.isDirectory()) continue;
  if (!stat.isFile() || !stat.size) throw new Error('Invalid Pages file ' + file);
  files[file] = await digest(local(file));
}
const names = Object.keys(files);
const [loader] = ['.loader.js', '.framework.js.unityweb', '.wasm.unityweb', '.data.unityweb'].map(suffix => {
  const matches = names.filter(f => f.startsWith('unity/Build/') && f.endsWith(suffix));
  if (matches.length !== 1) throw new Error('Expected one Unity ' + suffix + ' file');
  return matches[0];
});
const sample = [
  'revision.txt', 'index.html', 'manifest.webmanifest', 'sw.js', 'card-play.mp4', 'duel.mp4', 'duel-fusion.mp4', 'market-street.mp4',
  'ticket.mp4', 'effects.mp4', 'steering.mp4', 'rival-payments.mp4', 'clockwork.mp4', 'spell-frames-phone.webp', 'spell-frames-before-after-phone.webp', 'art/emblems/Dragon.svg',
  'art/index.html', 'art/gallery.css', 'art/gallery.js', 'art/cards.json',
  'art/cards/dravenna-earlier.webp', 'art/cards/dravenna-approved.webp',
  'unity/index.html', 'unity/manifest.webmanifest', 'unity/sound.js', 'unity/assets/sound/fx/tap.mp3',
  'unity/StreamingAssets/Mythos/monsters/dravenna.bytes', 'unity/StreamingAssets/Mythos/detail/cards/dravenna.bytes',
  loader,
];
for (const file of sample) if (!files[file]) throw new Error('Missing Pages file ' + file);
const cards = JSON.parse(fs.readFileSync(local('art/cards.json')));
if (cards.length !== 227 || names.filter(gallery).length !== 2 * cards.length) throw new Error('Expected 227 gallery pairs');
for (const {id} of cards) for (const edition of ['earlier', 'approved']) {
  if (!files['art/cards/' + id + '-' + edition + '.webp']) throw new Error('Missing ' + edition + ' art for ' + id);
}

if (values.manifest) {
  const player = await digest('build/release/Mythos-Web.zip');
  fs.writeFileSync(local('release.json'), JSON.stringify({revision, unitySource, player, files}) + '\n');
  console.log('Recorded', names.length, 'Pages files for', revision);
  process.exit(0);
}

const player = fs.readFileSync('build/release/SHA256SUMS', 'utf8').match(/^([0-9a-f]{64})  Mythos-Web\.zip$/m)?.[1];
if (!player || fs.readFileSync(local('release.json'), 'utf8') !== JSON.stringify({revision, unitySource, player, files}) + '\n')
  throw new Error('Staged files or release hashes changed. Stage a fresh copy.');

// Sharp can encode the gallery differently on macOS and Linux. Compare dimensions and rendered colour as well as the CI hash.
async function comparePicture(file, bytes) {
  const {default:sharp} = await import('sharp');
  const a = sharp(local(file)), b = sharp(bytes);
  const left = await a.metadata(), right = await b.metadata();
  if (right.format !== 'webp' || left.width !== right.width || left.height !== right.height || left.hasAlpha !== right.hasAlpha)
    throw new Error('Changed picture format or dimensions');
  const pixels = image => image.resize(160).flatten({background:'#888'}).removeAlpha().raw().toBuffer();
  const x = await pixels(a), y = await pixels(b);
  let total = 0;
  for (let i = 0; i < x.length; i++) total += Math.abs(x[i] - y[i]);
  // Allow two levels per 8-bit colour channel on average at card size.
  if (x.length !== y.length || total > 2 * x.length) throw new Error('Changed picture');
}

async function readLive(file, check) {
  const url = new URL(file.split('/').map(encodeURIComponent).join('/'), root);
  url.searchParams.set('v', revision);
  for (let attempt = 1; ; attempt++) {
    try {
      const response = await fetch(url, {redirect:'error', signal:AbortSignal.timeout(60000)});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return await check(Buffer.from(await response.arrayBuffer()));
    } catch (error) {
      if (attempt === 3) throw new Error(url.pathname + ' · ' + error.message);
      await wait(1500 * attempt);
    }
  }
}

const published = await readLive('release.json', bytes => {
  const live = JSON.parse(bytes);
  if (live.revision !== revision || live.unitySource !== unitySource ||
      live.player !== player || Object.keys(live.files).length !== names.length)
    throw new Error('Different release');
  for (const file of names) {
    if (!/^[0-9a-f]{64}$/.test(live.files[file]) || (!gallery(file) && live.files[file] !== files[file]))
      throw new Error('Different file ' + file);
  }
  return live.files;
});

const checks = [...(values.all ? names : sample), '', 'unity/', 'art/'];
let index = 0, reencoded = 0;
async function verify() {
  while (index < checks.length) {
    const link = checks[index++];
    const file = !link || link.endsWith('/') ? link + 'index.html' : link;
    await readLive(link, async bytes => {
      if (createHash('sha256').update(bytes).digest('hex') !== published[file]) throw new Error('Wrong published hash');
      if (published[file] !== files[file]) {
        await comparePicture(file, bytes);
        reencoded++;
      }
    });
  }
}
await Promise.all([verify(), verify()]);
console.log('LIVE =', revision, '·', checks.length, 'URLs plus release.json verified ·', reencoded, 'gallery images compared by colour');

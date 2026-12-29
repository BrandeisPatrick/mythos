// The pictures of the new look (?look=3): the home ground of every deck, empty and wide, printed in the deck's one colour, and its ace cut out in full colour.
//   node tools/places.mjs [Dragon,Fish...] [raw=1]   -> assets/look3/place_<deck>.webp, ace_<deck>.webp, small_<deck>.webp. raw=1: the views again as well (build/places)
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process'; import { serve, browser } from './sheet.mjs';
import { WALK, ace } from '../game/decks.js'; import { knit } from '../game/rules.js'; import { DECK, fileOf } from '../viewer/look.js';
const root = path.resolve(import.meta.dirname, '..'), a = process.argv.slice(2), raw = a.includes('raw=1'), list = a.find((x) => !x.includes('='))?.split(',') ?? WALK, tmp = path.join(root, 'build/places'), cards = JSON.parse(fs.readFileSync(path.join(root, 'assets/monsters/index.json'))).map(knit); fs.mkdirSync(tmp, { recursive: true });
const todo = list.filter((d) => raw || !fs.existsSync(`${tmp}/${fileOf(d)}.png`));
if (todo.length) {
  const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript(() => { localStorage['mythos-gfx'] = 'low'; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.world);
  await p.evaluate(() => { game.world.stop(); const none = () => ({ field: Array(5).fill(null), back: Array(5).fill(null), deck: [], grave: [] }); game.world.home(true); game.world.sync({ side: [none(), none()], cards: {} }); document.body.className = ''; document.querySelectorAll('body>:not(#table),#table>:not(canvas)').forEach((x) => { x.style.display = 'none'; }); });
  for (const d of todo) { await p.evaluate(async (g) => { await game.world.setGround(g); await game.world.go(1, 0.1); const c = game.world.camera; c.fov = 40; c.updateProjectionMatrix(); c.position.set(0, 1.5, 12); c.lookAt(0, 4.4, -14); game.world.draw(); }, fileOf(d)); await p.screenshot({ path: `${tmp}/${fileOf(d)}.png` }); console.log('view', d); }
  await b.close(); s.close();
}
execFileSync('python3', ['-I' /* a file beside it has the name of a module */, path.join(root, 'tools/places.py'), JSON.stringify(list.map((d) => [fileOf(d), d.toLowerCase(), ace(d, cards).slug, DECK[d][0]]))], { cwd: root, stdio: 'inherit' });

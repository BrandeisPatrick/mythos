// The picture behind a monster on its card: its own battleground, seen from the grass, soft in the distance.
//   node tools/scenes.mjs [ground,ground...]   -> assets/cards/bg_<ground>.webp, and bg_<ground>_ace.webp for the strongest monsters
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), list = (process.argv[2] ?? fs.readdirSync(path.join(root, 'assets/grounds')).join()).split(',');
const SIDE = [[-8, 1.6, 7], [10, 5.2, -10]], GATE = [[0, 1.4, 11], [0, 5, -14]], OTHER = [[7, 1.5, 9], [-9, 5, -9]]; // camera, what it looks at
const VIEW = { fish: OTHER, garden: OTHER };
const s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 480, height: 700 } }), tmp = path.join(root, 'build/card'); fs.mkdirSync(tmp, { recursive: true });
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.world); await p.evaluate(() => { game.world.stop(); const none = () => ({ field: Array(5).fill(null), back: Array(5).fill(null), deck: [], grave: [] }); game.world.home(true); game.world.sync({ side: [none(), none()], cards: {} }); document.body.className = ''; document.querySelectorAll('body>:not(#table),#table>:not(canvas)').forEach((x) => { x.style.display = 'none'; }); });
await p.evaluate(() => game.world.setGround('arena')); // the start page may still be loading its own
for (const g of list) {
  await p.evaluate(async (g) => { await game.world.setGround(g); await game.world.go(1, 0.1); }, g);
  for (const [name, [at, to]] of [[g, VIEW[g] ?? SIDE], [`${g}_ace`, GATE]]) {
    await p.evaluate(([at, to]) => { const c = game.world.camera; c.fov = 46; c.updateProjectionMatrix(); c.position.set(...at); c.lookAt(...to); game.world.draw(); }, [at, to]);
    await p.screenshot({ path: path.join(tmp, `bg_${name}.png`) });
    execFileSync('/opt/blender-venv/bin/python', ['-c', `
from PIL import Image, ImageFilter, ImageEnhance
im = Image.open('${tmp}/bg_${name}.png').convert('RGB').resize((400, 583), Image.LANCZOS); im = im.filter(ImageFilter.GaussianBlur(1.6))
im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.12)).enhance(1.12); im.save('${root}/assets/cards/bg_${name}.webp', quality=78, method=6)`]);
  }
  console.log(g);
}
await b.close(); s.close();

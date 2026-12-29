// Sideways: do deck, extra deck and graveyard of the player stand free, not under his life, the button, the hand, the notch or beside the screen? Measured by their projected corners, with and without the safe areas of a phone.
//   node tools/piles.mjs [decks=Dragon,Bird] [sizes=844x390,...] [shots=1]     under a minute
import path from 'node:path'; import fs from 'node:fs'; import { serve, browser } from './sheet.mjs';

const o = { decks: 'Dragon,Bird', shots: '', sizes: '844x390,852x393,932x430,951x585,951x500,951x460,844x320,852x300,734x343,760x300,852x260,760x240,667x375,594x368,594x240', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) }, root = path.resolve(import.meta.dirname, '..');
const s = await serve(), b = await browser(), c = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), p = await c.newPage(), cdp = await c.newCDPSession(p), errs = []; let bad = 0, all = 0; p.on('pageerror', (e) => errs.push(e.stack));
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
await p.addInitScript(() => { localStorage['mythos-cam'] = 'board'; localStorage['mythos-gfx'] = 'low'; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.lobby && !document.body.classList.contains('loading'), null, { timeout: 60000 });
for (const deck of o.decks.split(',')) {
  await p.evaluate((d) => { game.pace = 0.01; game.begin(d, d === 'Fish' ? 'Dragon' : 'Fish', 7); }, deck); await p.waitForFunction(() => game.d && !game.busy && !document.body.dataset.s && document.getElementById('meet').hidden, null, { timeout: 60000 }); await p.waitForTimeout(1500);
  for (const size of o.sizes.split(',')) for (const notch of [59, 0]) {
    const [width, height] = size.split('x').map(Number), foot = notch ? 21 : 0; await cdp.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: 0, left: notch, right: notch, bottom: foot, topMax: 0, leftMax: notch, rightMax: notch, bottomMax: foot } }); await p.setViewportSize({ width, height }); await p.evaluate(() => dispatchEvent(new Event('resize'))); await p.waitForTimeout(400); all++;
    const l = await p.evaluate((n) => {
      const W = innerWidth, H = innerHeight, box = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, seen = (e) => e.checkVisibility({ visibilityProperty: true, opacityProperty: true }), both = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
      const over = [...['low', 'menu', 'top', 'end'].map((k) => [k, document.getElementById(k)]), ...[...document.querySelectorAll('#hand .card')].map((e) => ['hand', e])].filter(([, e]) => seen(e)).map(([k, e]) => [k, box(e)]); if (n) over.push(['notch', [0, 0, 40, H]], ['notch', [W - 40, 0, W, H]]);
      return ['deck', 'extra', 'grave'].flatMap((k) => { const [x, y, w, h] = game.world.rect(0, k), r = [x, y, x + w, y + h], a = w * h, out = 1 - both(r, [0, 0, W, H]) / a; return [...(out > 0.01 ? [`${k} beside the screen ${Math.round(out * 100)}%`] : []), ...over.map(([q, z]) => [q, both(r, z) / a]).filter(([, v]) => v > 0.01).map(([q, v]) => `${k} under ${q} ${Math.round(v * 100)}%`)]; });
    }, notch);
    if (l.length) { bad++; console.log('FAILED', deck, size, notch ? 'notch' : '', l.join(', ')); } if (o.shots) { fs.mkdirSync('build/piles', { recursive: true }); await p.waitForTimeout(700); await p.screenshot({ path: `build/piles/${deck}_${size}${notch ? '_notch' : ''}.jpg`, type: 'jpeg', quality: 88 }); }
  }
}
console.log(bad || errs.length ? 'FAILED' : 'ok  ', `${all - bad} of ${all} pictures show deck, extra deck and graveyard free`, errs[0] ?? ''); await b.close(); process.exit(bad || errs.length ? 1 : 0);

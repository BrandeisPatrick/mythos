// A phone for whoever wants to play the game himself, tap by tap, looking at pictures: one browser that stays open between the commands.
//   node tools/phone.mjs start 844 390 &          opens the game on a phone of that size (points; pictures are twice as sharp). A third number: a second phone beside the first (then: node tools/phone.mjs 2 tap:…)
//   node tools/phone.mjs tap:420,350 wait:600 shot:a      any number of commands, one after the other; the pictures lie in build/phone/
// Commands: tap:x,y | drag:x0,y0,x1,y1 | hold:x,y,ms | btn:Text (taps the button with that text or label) | wait:ms | shot:name | film:name,n,gap (n small pictures, gap ms apart)
//   mine:ms (waits until it is your turn and nothing moves, or the duel is over) | deck:Hero,Fish (a duel with these two, yours first) | score (life, turn, whose turn) | errs | size:w,h | reload | bye
import net from 'node:net'; import fs from 'node:fs'; import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), out = `${root}/build/phone`, args = process.argv.slice(2), sock = (n) => `${out}/phone${n}.sock`;
fs.mkdirSync(out, { recursive: true });
if (args[0] === 'start') {
  const [, w = 844, h = 390, no = ''] = args, s = await serve(), b = await browser(), errs = [];
  const c = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }), p = await c.newPage(); p.setDefaultTimeout(20000);
  p.on('pageerror', (e) => errs.push(e.stack.slice(0, 500))); p.on('console', (m) => m.type() === 'error' && errs.push('console: ' + m.text().slice(0, 300)));
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.goto(`${s.url}/index.html`);
  const cdp = await c.newCDPSession(p), touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  const DO = {
    tap: (x, y) => p.touchscreen.tap(+x, +y), wait: (ms) => p.waitForTimeout(+ms), reload: async () => { await p.reload(); },
    shot: async (n) => { await p.screenshot({ path: `${out}/${n}.png` }); return `build/phone/${n}.png`; },
    hold: async (x, y, ms = 700) => { await touch('touchStart', +x, +y); await p.waitForTimeout(+ms); await touch('touchEnd'); },
    drag: async (...a) => { const [x0, y0, x1, y1] = a.map(Number); await touch('touchStart', x0, y0); for (let i = 1; i <= 10; i++) { await touch('touchMove', x0 + (x1 - x0) * i / 10, y0 + (y1 - y0) * i / 10); await p.waitForTimeout(30); } await touch('touchEnd'); },
    film: async (n, count = 8, gap = 300) => { for (let i = 0; i < +count; i++) { const t = Date.now(); await p.screenshot({ path: `${out}/${n}_${String(i).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 75, scale: 'css' }); await p.waitForTimeout(Math.max(20, +gap - (Date.now() - t))); } return `build/phone/${n}_00.jpg …`; },
    btn: async (...l) => { const n = l.join(','), at = await p.evaluate((n) => { const b = [...document.querySelectorAll('button')].find((b) => b.offsetWidth && (b.getAttribute('aria-label') === n || b.innerText.trim().replace(/\s+/g, ' ') === n)); if (!b) return null; const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }, n); if (!at) return `no button ${n}`; await p.touchscreen.tap(...at); },
    mine: async (ms = 60000) => { const t = Date.now(); while (Date.now() - t < +ms) { if (await p.evaluate(() => { const g = window.game; return !!g?.d && !g.busy && (g.d.player === g.me || g.d.winner !== null || !!document.querySelector('#acts [data-act="Use"]')); })) return `after ${Date.now() - t} ms`; await p.waitForTimeout(250); } return 'still not your turn'; },
    deck: async (mine, foe) => { await p.waitForFunction(() => window.game && document.querySelector('#load')?.hidden !== false, null, { timeout: 60000 }); await p.evaluate(([a, b]) => { game.begin(a, b); }, [mine, foe]); },
    score: () => p.evaluate(() => { const d = game.d; return d ? JSON.stringify({ turn: d.turn, yours: d.player === game.me, life: d.side.map((x) => x.life), cards: d.side.map((x) => x.deck.length), winner: d.winner }) : 'no duel'; }),
    js: (...l) => p.evaluate(l.join(',')).then((r) => (r === undefined ? undefined : JSON.stringify(r))), errs: () => errs.splice(0).join('\n') || 'no errors', size: (w, h) => p.setViewportSize({ width: +w, height: +h }), bye: async () => { setTimeout(async () => { await b.close(); process.exit(0); }, 100); return 'bye'; },
  };
  try { fs.unlinkSync(sock(no)); } catch {}
  let queue = Promise.resolve();
  net.createServer((q) => { let t = ''; q.on('data', (x) => { t += x; if (!t.endsWith('\n')) return; queue = queue.then(async () => { const said = []; for (const [k, ...a] of JSON.parse(t)) try { if (!DO[k]) throw new Error('no such command'); const r = await DO[k](...a); if (typeof r === 'string') said.push(`${k}: ${r}`); } catch (e) { said.push(`${k}:${a} FAILED ${e.message.slice(0, 300)}`); } q.end(`${said.join('\n') || 'done'}\n`); }); }); }).listen(sock(no), () => console.log(`ready: ${w} x ${h}`));
} else {
  const no = /^\d+$/.test(args[0]) ? args.shift() : '', q = net.connect(sock(no)); q.on('error', () => { console.log('No phone is open: node tools/phone.mjs start 844 390 &'); process.exit(1); });
  q.on('data', (x) => process.stdout.write(x)); q.write(JSON.stringify(args.map((x) => { const i = x.indexOf(':'); return i < 0 ? [x] : [x.slice(0, i), ...x.slice(i + 1).split(',')]; })) + '\n');
}

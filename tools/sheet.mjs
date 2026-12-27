// Contact sheets of an exported monster, drawn by the same viewer code the game page uses.
//   node tools/sheet.mjs <slug> turn                     four sides in the ready stance
//   node tools/sheet.mjs <slug> attack [frames=0,12,24]  a clip as a strip of frames
// Options (key=value): yaw pitch zoom at=x,y,z (Blender axes) cell cols n frames yaws frame clip dir out
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..');
export const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
export function serve() {
  return new Promise((ok) => {
    const s = http.createServer((q, a) => {
      const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname));
      if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { a.writeHead(404); return a.end(); }
      a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream', 'content-length': fs.statSync(f).size });
      fs.createReadStream(f).pipe(a);
    }).listen(0, '127.0.0.1', () => ok({ url: `http://127.0.0.1:${s.address().port}`, close: () => s.close() }));
  });
}
// For addInitScript: a word like NaN or undefined on the screen is a fault of the page, even if it is gone a moment later.
export const watch = () => {
  const bad = /NaN|undefined|Infinity|\[object /, told = new Set(), look = (n) => { const t = n.nodeType === 1 ? `${n.textContent} ${n.getAttribute('aria-label') ?? ''}` : n.data ?? '', at = t.search(bad); if (at < 0) return; const s = t.slice(Math.max(0, at - 40), at + 40); if (!told.has(s) && told.size < 5) { told.add(s); setTimeout(() => { throw new Error(`on the screen: ${s}`); }); } };
  addEventListener('DOMContentLoaded', () => new MutationObserver((l) => { for (const m of l) { if (m.type === 'childList') m.addedNodes.forEach(look); else look(m.target); } }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['aria-label'] }));
};
export async function browser() {
  const req = createRequire(import.meta.url);
  let pw;
  try { pw = req('playwright'); } catch { pw = req(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
  // A Linux host can also run ANGLE on Mesa EGL. Either path draws the full game.
  const gpu = process.env.MYTHOS_EGL === '1'
    ? ['--use-gl=angle', '--use-angle=gl-egl', '--ozone-platform=headless']
    : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  return pw.chromium.launch({ args: [...gpu, '--ignore-gpu-blocklist'] });
}

if (process.argv[1] === import.meta.filename) {
  const [slug, mode = 'turn', ...rest] = process.argv.slice(2);
  const opt = Object.fromEntries(rest.map((x) => x.split('=')));
  const q = new URLSearchParams({ slug, mode: mode === 'turn' ? 'turn' : 'clip', ...(mode === 'turn' ? {} : { clip: mode }), ...opt });
  const s = await serve(), b = await browser();
  try {
    const p = await b.newPage({ viewport: { width: 1920, height: 960 } });
    const errs = [];
    p.on('pageerror', (e) => errs.push(e.message));
    p.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
    await p.goto(`${s.url}/viewer/sheet.html?${q}`);
    try { await p.waitForFunction('window.done', null, { timeout: 90000 }); } catch { throw new Error('sheet failed: ' + errs.join('\n')); }
    const d = await p.evaluate('window.done');
    await p.setViewportSize({ width: d.W, height: d.H });
    const out = path.resolve(opt.out ?? path.join(root, 'build', 'sheets', `${slug}_${mode}.png`));
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.screenshot({ path: out });
    console.log(out, `clips: ${d.clips.join(' ')}`, errs.length ? 'ERRORS ' + errs.join('\n') : '');
  } finally { await b.close(); s.close(); }
}

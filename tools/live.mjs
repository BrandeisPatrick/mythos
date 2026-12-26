// Plays a duel at full show (entrances, camera, blows) for a while and takes pictures on the way.
//   node tools/live.mjs [w=640 h=360 secs=45 cam=film|smart|board seed=3 a=Dragon]
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { w: 640, h: 360, secs: 45, cam: 'film', seed: 3, ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [], log = {};
try {
  const p = await b.newPage({ viewport: { width: +o.w, height: +o.h } });
  p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/ERR_FAILED|GPU stall|GL Driver/.test(m.text()) && errs.push(m.text().slice(0, 200)));
  await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript((c) => { localStorage['mythos-cam'] = c; }, o.cam);
  await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game, null, { timeout: 15000 });
  await p.evaluate(([a, seed]) => { const n = [...document.querySelectorAll('#decks button b')].map((x) => x.textContent); game.pace = 0.3; game.begin(a ?? n[0], n.at(-1), +seed); }, [o.a, o.seed]);
  const end = Date.now() + o.secs * 1000; let last = '', n = 0;
  while (Date.now() < end) {
    const r = await p.evaluate(() => {
      const q = (x) => [...document.querySelectorAll(x)], btn = (t) => q('#acts button').find((x) => x.dataset.act === t), own = q('#f0 button'), aim = q('#f1 .aim'), hand = q('#hand button:not(.no)').filter((x) => game.d.makes('make').length || game.d.me.hand.find((c) => c.id === +x.dataset.id)?.kind !== 'make'), vs = q('.vs').map((x) => x.textContent).join(' | ');
      const state = `${document.body.className} ${game.world.mode}${document.getElementById('harm').textContent ? ' harm' : ''}`;
      if (game.d.winner !== null) return ['done', state, vs]; const offer = document.querySelector('#pile.elect:not([hidden]) #cards button'); if (offer) { offer.click(); return ['click', state, vs]; } if (btn('Use')) { btn('Use').click(); return ['click', state, vs]; } if (!document.querySelector('#hand .give') && (game.busy || game.d.player !== game.me)) return ['wait', state, vs];
      const give = q('#hand .give:not([aria-pressed=true])')[0] ?? (!btn('Attack') && btn('Back') ? q('#f1 .aim,#b1 .aim,.beside.aim')[0] : null) ?? own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true');
      (give ?? ['Cook', 'Tie', 'Bond', 'Change', 'Sunrise', 'Bloom', 'Wake', 'Write', 'Unseal', 'Feed'].map(btn).find(Boolean) ?? q('#calls .ok').at(-1) ?? (q('#calls .called').length ? btn('Back') : null) ?? btn('Summon') ?? btn('Dock') ?? btn('Play') ?? btn('Power') ?? btn('Wind') ?? btn('Set') ?? (game.d.phase === 'main' ? hand.at(-1) : null) ?? aim[0] ?? btn('Attack') ?? own.find((x) => x.classList.contains('can')) ?? document.querySelector('#end')).click();
      return ['click', state, vs];
    });
    log[r[0]] = (log[r[0]] ?? 0) + 1; if (r[0] === 'done') break;
    if (r[1] !== last) { last = r[1]; if (/harm|fight/.test(last) && n < 12) await p.screenshot({ path: path.join(root, `build/sheets/live_${String(n++).padStart(2, 0)}.png`) }); }
    await new Promise((ok) => setTimeout(ok, 60));
  }
  const r = await p.evaluate(() => ({ turn: game.d.turn, life: game.d.side.map((x) => x.life), shown: [0, 1].map((i) => document.getElementById('life' + i).textContent), standing: game.world.field.map((f) => f.filter(Boolean).map((x) => `${x.info.slug}${x.m ? '' : '(no body)'}`)) }));
  console.log(JSON.stringify({ ...log, pictures: n, ...r }));
  if (r.turn < 3) throw new Error('hardly anything happened'); if (errs.length) throw new Error('errors'); console.log('ok');
} catch (e) { console.log('FAILED', e.message, [...new Set(errs)].slice(0, 8).join('\n')); process.exitCode = 1; } finally { await b.close(); s.close(); }

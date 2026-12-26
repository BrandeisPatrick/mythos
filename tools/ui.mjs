// Pictures of every screen of the interface, to look at before anything is delivered.
//   node tools/ui.mjs [out=build/ui sizes=844x390,390x844,1024x768,1440x900 only=home,duel deck=Dragon foe=Fish]
import path from 'node:path';
import fs from 'node:fs';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { out: 'build/ui', sizes: '844x390,390x844,1024x768,1440x900', only: '', deck: 'Dragon', foe: 'Fish', skin: '', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [], only = o.only ? o.only.split(',') : null; fs.mkdirSync(path.join(root, o.out), { recursive: true });
for (const size of o.sizes.split(',')) {
  const [w, h] = size.split('x').map(Number), phone = Math.min(w, h) < 600;
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(o.scale ?? 1), hasTouch: phone, isMobile: phone }), p = await c.newPage(); p.setDefaultTimeout(60000);
  p.on('pageerror', (e) => errs.push(`${size} ${e.message}`));
  await c.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
  await p.addInitScript(() => { localStorage['mythos-cam'] ??= 'board'; localStorage['mythos-gfx'] ??= 'low'; });
  const want = (n) => !only || only.includes(n), shot = async (n, ms = 350) => { if (!want(n) && !want(n.replace(/2$/, ''))) return; if (o.glass) await p.evaluate(() => { document.documentElement.dataset.tier = 'strong'; }); await p.waitForTimeout(ms); await p.screenshot({ path: path.join(root, o.out, `${size}_${n}.jpg`), type: 'jpeg', quality: 82 }); console.log(size, n); };
  const load = async (q = '') => { if (/index/.test(p.url())) await p.evaluate(() => { location.hash = ''; }); await p.goto(`${s.url}/index.html${q}`); await p.reload(); await p.waitForFunction(() => window.game && window.load?.over !== false); };
  const show = (id, yes) => p.evaluate(([id, yes]) => { document.getElementById(id).hidden = !yes; }, [id, yes]);
  try {
    if (want('load')) { await c.route('**/*.glb', (r) => setTimeout(() => r.continue().catch(() => {}), 2500)); await p.goto(`${s.url}/index.html`, { waitUntil: 'commit' }); await shot('load', 900); await c.unroute('**/*.glb'); }
    await load(); await p.evaluate(([d]) => game.take(d), [o.deck]);
    if (want('home')) { await p.waitForFunction(() => document.getElementById('load').hidden); await shot('home', 900); }
    if (want('home_tech')) { await p.evaluate(() => game.take('Tech')); await shot('home_tech', 1500); await p.evaluate(([d]) => game.take(d), [o.deck]); }
    if (want('tour')) { await p.evaluate(() => { localStorage['mythos-won'] = '{"Dragon":1,"Fish":2,"Tech":1}'; }); await p.click('#rival'); await shot('tour', 900); await p.click('#p-rivals [data-back]'); }
    if (want('choice')) { await p.click('#all'); await shot('choice', 700); await p.click('#p-decks [data-back]'); }
    if (['deck', 'card', 'spell'].some(want)) { await p.click('#look'); await shot('deck', 2200); if (want('card')) { await p.click('#six button:nth-child(5)'); await shot('card', 700); await p.click('#p-card [data-back]'); await p.waitForTimeout(400); } if (want('spell')) { await p.click('#spells button'); await shot('spell', 700); await p.click('#p-card [data-back]'); await p.waitForTimeout(400); } await p.click('#p-deck [data-back]'); }
    if (want('settings_home')) { await p.click('#start .gear'); await shot('settings_home'); await show('setup', false); }
    if (want('room')) { const q = '?net=local'; await load(q); await p.evaluate(([d]) => game.take(d), [o.deck]); await p.click('#friend'); if (await p.isVisible('#play') && !(await p.isVisible('#room'))) await p.click('#play'); await p.waitForFunction(() => document.getElementById('code').textContent.length === 5); await shot('room', 900);
      const code = await p.textContent('#code'), g = await c.newPage(); g.on('pageerror', (e) => errs.push(`guest ${e.message}`)); await g.goto(`${s.url}/index.html${q}#room-${code}`); await g.waitForFunction(() => window.game); await g.waitForTimeout(2500); if (want('invited')) await g.screenshot({ path: path.join(root, o.out, `${size}_invited.jpg`), type: 'jpeg', quality: 82 }); await g.close(); await p.evaluate(() => sessionStorage.clear()); await load(); }
    await p.evaluate(([a, f]) => game.begin(a, f, 5, 0, true), [o.deck, o.foe]);
    if (phone && w < h) { if (await p.isVisible('#tilt')) { await shot('tilt'); await p.click('#upright'); } }
    if (want('vs')) await shot('vs', 2000);
    await p.evaluate(([a, f]) => { document.getElementById('meet').hidden = true; game.begin(a, f, 5, 0); }, [o.deck, o.foe]); if (await p.isVisible('#upright')) await p.click('#upright');
    await p.evaluate((names) => { // a table in the middle of a duel
      const d = game.d, by = (n) => Object.values(d.cards).filter((c) => c.deck === n && !c.extra).sort((x, y) => x.level - y.level), m = (c, x) => ({ id: 900 + Math.random(), slug: c.slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0, ...x }), [A, B] = names.map(by);
      const fill = (l) => Array.from({ length: Math.max(5, l.length) }, (_, i) => l[i % l.length]), mine = fill(A), foe = fill(B); /* Kitchen has three that can be summoned, the others are cooked */ d.turn = 5; d.player = 0; d.side[0].field = [null, m(mine[1]), m(A.at(-1)), null, null]; d.side[1].field = [null, m(foe[2]), m(B.at(-2)), m(foe[0], { pos: 'def', hidden: true }), null]; d.side[1].life = 5200; d.side[0].life = 6700;
      d.side[0].back[3] = { type: 'spell', kind: 'mirror', id: 803 }; for (const x of d.side) { x.back[4] = { type: 'spell', kind: 'way', id: 704, up: true }; x.grave.push({ type: 'monster', slug: mine[2].slug, id: 801 }, { type: 'spell', kind: 'burn', id: 802 }, { type: 'monster', slug: foe[3].slug, id: 804 }); } d.side[0].hand.splice(0, 9, { type: 'monster', slug: mine[0].slug, id: 700 }, { type: 'monster', slug: mine.at(-2).slug, id: 701 }, { type: 'spell', kind: 'mend', id: 702 }, { type: 'spell', kind: 'smite', id: 703 }, { type: 'monster', slug: mine[3].slug, id: 705 }); game.draw();
    }, [o.deck, o.foe]);
    if (['duel', 'hand', 'pick', 'look'].some(want)) { await p.waitForFunction(() => game.world.field.flat().filter(Boolean).every((x) => x.m || x.hidden)).catch(() => {}); await p.waitForTimeout(3000); }
    if (want('draft') && await p.isVisible('#pile.elect')) { await shot('draft', 600); await p.click('#cards button:nth-child(2)'); await shot('draft2', 500); }
    if (await p.isVisible('#pile.elect')) { for (let i = 0; i < 2; i++) if (await p.isVisible('#pile.elect')) await p.click('#cards button'); await p.waitForTimeout(900); }
    await shot('duel');
    if (want('hand')) { await p.click('#hand [data-id="700"]'); await shot('hand', 700); }
    if (want('large')) { await p.evaluate(() => { const b = document.querySelector('#hand [data-id="701"]'); b.click(); }); await p.waitForTimeout(300); await p.click('#acts .word'); await shot('large', 700); await p.click('#large'); }
    await p.evaluate(() => { const b = document.querySelector('#hand [aria-pressed=true]'); b?.click(); });
    if (want('pick')) { await p.evaluate(() => document.querySelector('#f0 [data-z="2"]').click()); await shot('pick', 600); await p.evaluate(() => document.querySelector('#f0 [data-z="2"]').click()); }
    if (want('grave')) { await p.evaluate(() => document.querySelector('.yard[data-p="0"]').click()); await shot('grave'); await p.click('#shut'); }
    if (want('log')) { await p.evaluate((names) => { const c = Object.values(game.d.cards), [a, f] = names.map((n) => c.find((x) => x.deck === n)); game.log.note([{ e: 'turn', p: 1 }, { e: 'summon', p: 1, z: 1, slug: f.slug }, { e: 'spell', p: 1, kind: 'burn' }, { e: 'life', p: 0, by: -800, now: 7200 }, { e: 'turn', p: 0 }, { e: 'summon', p: 0, z: 1, slug: a.slug }, { e: 'battle', p: 0, z: 1, target: 1, slug: a.slug, foe: f.slug, pos: 'atk', atk: 1800, against: 1500 }, { e: 'destroy', p: 1, z: 1, slug: f.slug, why: 'battle' }, { e: 'life', p: 1, by: -300, now: 7700 }]); }, [o.deck, o.foe]); await p.click('#menu'); await p.click('#book'); await shot('log'); await p.click('#log .shut'); }
    if (want('settings')) { await p.click('#menu'); await shot('settings'); await show('setup', false); }
    if (want('help')) { await p.click('#menu'); await p.click('#how'); await shot('help', 600); await show('help', false); }
    if (want('left')) { await p.click('#menu'); await p.click('#quit'); await shot('left', 900); await p.click('#play'); await p.waitForFunction(() => !document.getElementById('meet').hidden, null, { timeout: 20000 }); await p.waitForFunction(() => game.d && document.getElementById('meet').hidden && !document.body.classList.contains('choosing'), null, { timeout: 60000 }); await p.waitForTimeout(600); } // home, where the duel waits, and back into it
    if (want('turn')) { await p.evaluate(() => document.getElementById('banner').replaceChildren(game.styleSign(0))); await shot('turn'); await p.evaluate(() => document.getElementById('banner').replaceChildren()); }
    if (want('victory')) { await p.evaluate(() => { game.d.winner = 0; game.over(0, 'life'); }); await shot('victory', 1900); }
    if (want('defeat')) { await p.evaluate(() => { game.d.winner = 1; game.over(1, 'life'); }); await shot('defeat', 1900); }
  } catch (e) { console.log('FAILED', size, e.message); process.exitCode = 1; } finally { await c.close(); }
}
if (errs.length) { console.log('errors', [...new Set(errs)].join('\n')); process.exitCode = 1; } await b.close(); s.close();

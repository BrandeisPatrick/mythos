// Looks at every monster in the live game: entrance, attack, and the next monster's defence. Pictures in build/qa, one line of measurements each.
//   node tools/qa.mjs [part=0/4] [only=a,b] [w=1067 h=600] [ground=arena]
// big: how much of the screen's height the monster fills at most (1 = all); low: deepest point under the floor; jump: how far the
// bones hop from the end of the entrance (and of the attack) to the waiting pose; out: part of the body outside the picture.
import fs from 'node:fs';
import path from 'node:path';
import { serve, browser } from './sheet.mjs';

const root = path.resolve(import.meta.dirname, '..'), o = { w: 1067, h: 600, ground: 'arena', part: '0/1', ...Object.fromEntries(process.argv.slice(2).map((x) => x.split('='))) };
const s = await serve(), b = await browser(), errs = [], dir = path.join(root, 'build/qa'); fs.mkdirSync(dir, { recursive: true });
const p = await b.newPage({ viewport: { width: +o.w, height: +o.h } });
p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED/.test(m.text()) && errs.push(m.text().slice(0, 300)));
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
try {
  await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game, null, { timeout: 15000 });
  await p.addStyleTag({ content: 'body>:not(#table),#table>:not(#view){visibility:hidden!important}' });
  const all = await p.evaluate(async (g) => {
    game.world.stop(); game.begin('Dragon', 'Fish', 3); game.world.stop(); game.pace = 0.01; await game.world.setGround(g);
    const list = await (await fetch('assets/monsters/index.json')).json(), w = game.world, none = () => Array(5).fill(null); window.C = Object.fromEntries(list.map((c) => [c.slug, c]));
    // Points of the body (without its effects) in the world and on the screen.
    const probe = (m) => {
      const out = [], v = w.camera.position.clone(); m.root.updateMatrixWorld(true);
      m.root.traverse((x) => { if (!x.isSkinnedMesh || x.userData.ink || x.material.isMeshBasicMaterial) return; const n = x.geometry.attributes.position.count; for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 260))) { x.getVertexPosition(i, v); x.localToWorld(v); const y = v.y, q = v.project(w.camera); out.push([q.x, q.y, y]); } });
      return out;
    };
    window.look = (m) => { const P = probe(m), Y = P.map((q) => q[1]).sort((a, b) => a - b), k = Math.floor(Y.length * 0.01); return { big: (Y.at(-1 - k) - Y[k]) / 2, low: Math.min(...P.map((q) => q[2])), out: P.filter((q) => Math.abs(q[0]) > 1 || Math.abs(q[1]) > 1).length / P.length, bad: P.some((q) => !Number.isFinite(q[0])) }; };
    window.pose = (m, clip, t) => { m.mixer.stopAllAction(); const a = m.clips[clip]; a.reset().setEffectiveWeight(1).play(); a.time = t; a.paused = true; m.mixer.update(0); m.root.updateMatrixWorld(true); const out = []; m.root.traverse((x) => { if (x.isBone) out.push(x.getWorldPosition(w.camera.position.clone())); }); return out; };
    window.put = (f) => w.sync({ side: f.map((x) => ({ field: x, back: none() })), cards: C });
    return list.map((c) => c.slug);
  }, o.ground);
  const [i, n] = o.part.split('/').map(Number), list = o.only ? o.only.split(',') : all.filter((_, q) => q % n === i);
  for (const slug of list) {
    const foe = all[(all.indexOf(slug) + 7) % all.length], shot = (k) => p.screenshot({ path: `${dir}/${slug}_${k}.jpg`, type: 'jpeg', quality: 82 });
    const r = { slug, foe, big: 0, low: 0, out: 0 }, add = (x) => { r.big = Math.max(r.big, x.big); r.low = Math.min(r.low, x.low); r.out = Math.max(r.out, x.out); if (x.bad) r.bad = true; };
    await p.evaluate(async ([a, b]) => {
      const w = game.world, none = () => Array(5).fill(null); put([none(), none()]); await w.go(1.1, 0.1); w.step(0.01);
      const f = [none(), none()]; f[0][2] = { id: Math.random(), slug: a, pos: 'atk', hidden: false }; f[1][1] = { id: Math.random(), slug: b, pos: 'def', hidden: false }; put(f); await Promise.all([w.field[0][2].body, w.field[1][1].body]); w.present(0, 2, true);
    }, [slug, foe]);
    const go = (t, who = 0) => p.evaluate(async ([t, who]) => { await game.world.go(t, 0.05); game.world.draw(); return look(game.world.field[who][who ? 1 : 2].m); }, [t, who]);
    await go(0.75); await shot(1); add(await go(0.6)); await shot(2);
    await p.evaluate(async () => { await game.world.go(3, 0.1); window.hit = 0; game.world.fight([0, 2], [1, 1], { fall: [], close: true, onHit: () => { window.hit = 1; } }); });
    const steps = await p.evaluate(async () => { const w = game.world, h = C[w.field[0][2].info.slug].clips.attack.hit; await w.go(0.35 + h * 0.55, 0.05); w.draw(); return look(w.field[0][2].m); }); add(steps); await shot(3);
    add(await p.evaluate(async () => { const w = game.world; for (let i = 0; i < 160 && !window.hit; i++) await w.go(0.05, 0.05); w.draw(); return look(w.field[0][2].m); })); await shot(4);
    r.foeOut = (await go(0.35, 1)).out; await shot(5);
    Object.assign(r, await p.evaluate(async () => { const w = game.world; await w.go(3.5, 0.1); const m = w.field[0][2].m, len = (c) => m.clips[c].getClip().duration, d = (a, b) => Math.max(...a.map((x, i) => x.distanceTo(b[i]))), rest = pose(m, 'idle', 0), x = { clips: Object.keys(m.clips).join() }; for (const c of ['summon', 'attack', 'defend']) if (m.clips[c]) x[c] = +d(pose(m, c, len(c) - 0.001), rest).toFixed(2); return x; }));
    for (const k of ['big', 'low', 'out', 'foeOut']) r[k] = +r[k].toFixed(2);
    console.log(JSON.stringify(r));
  }
} catch (e) { errs.push(e.message); process.exitCode = 1; } finally { if (errs.length) console.log('ERRORS', [...new Set(errs)].join('\n')); await b.close(); s.close(); }

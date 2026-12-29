// What every monster itself sends out when it attacks: which effects are there around the blow, how far ahead they reach and how high they end.
// In model metres, seen from the monster's feet, forward is z.   node tools/aim.mjs [slug,slug…] [all=1: melee too] [t=-0.25,-0.12,0,0.1: seconds around the blow]
import path from 'node:path'; import { serve, browser } from './sheet.mjs';
const root = path.resolve(import.meta.dirname, '..'), arg = process.argv.slice(2), s = await serve(), b = await browser(), p = await b.newPage({ viewport: { width: 200, height: 200 } });
await p.route('https://**/*', (r) => { const m = r.request().url().match(/npm\/three@[^/]+\/(.*)$/); return m ? r.fulfill({ path: path.join(root, 'node_modules/three', m[1]), contentType: 'text/javascript' }) : r.abort(); });
try {
  await p.addInitScript(() => { localStorage['mythos-gfx'] = 'low'; }); await p.goto(`${s.url}/index.html`); await p.waitForFunction(() => window.game?.world, null, { timeout: 60000 });
  const list = await p.evaluate(async ([only, all]) => { game.world.stop(); const l = await (await fetch('assets/monsters/index.json')).json(); window.C = Object.fromEntries(l.map((c) => [c.slug, c])); return l.filter((c) => (only ? only.includes(c.slug) : all || c.range === 'ranged')).map((c) => c.slug); }, [arg[0] && !arg[0].includes('=') ? arg[0].split(',') : null, arg.includes('all=1')]);
  for (const slug of list) {
    const r = await p.evaluate(async ([slug, T]) => {
      const w = game.world, none = () => Array(5).fill(null), f = none(); f[2] = { id: slug, slug, pos: 'atk', hidden: false }; w.sync({ side: [{ field: f, back: none(), grave: [] }, { field: none(), back: none(), grave: [] }], cards: C }); await w.field[0][2].body;
      const m = w.field[0][2].m, k = m.k, v = m.root.position.clone(), A = m.clips.attack, H = m.card.clips.attack.hit, out = {}; m.root.position.set(0, 0, 0); m.root.rotation.set(0, 0, 0);
      const at = (t) => { m.mixer.stopAllAction(); A.reset().play(); A.paused = false; A.time = t; m.mixer._bindings; for (const i of m.mixer._activeInstances ?? []) i; A.timeScale = 0; m.mixer.update(1e-6); m.root.scale.set(1, 1, 1); m.root.updateMatrixWorld(true); };
      const parts = m.parts.filter((o) => o.isSkinnedMesh), bones = parts[0].skeleton.bones, groups = new Map();
      for (const o of parts) { const si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight, n = o.geometry.attributes.position.count; for (let i = 0; i < n; i++) { let b = 0; for (let j = 1; j < 4; j++) if (sw.getComponent(i, j) > sw.getComponent(i, b)) b = j; const name = o.skeleton.bones[si.getComponent(i, b)].name; if (!/^fx/.test(name)) continue; let g = groups.get(name); if (!g) groups.set(name, g = []); g.push([o, i]); } }
      for (const dt of T) { at(H + dt); for (const s of new Set(parts.map((o) => o.skeleton))) s.update(); for (const [name, g] of groups) { let z0 = 9e9, z1 = -9e9, yl = 9e9, yh = -9e9, ye = 0, ne = 0; const step = Math.max(1, Math.floor(g.length / 220)); const pts = []; for (let i = 0; i < g.length; i += step) { const [o, j] = g[i]; o.getVertexPosition(j, v); o.localToWorld(v); pts.push([v.z / k, v.y / k]); z0 = Math.min(z0, v.z / k); z1 = Math.max(z1, v.z / k); yl = Math.min(yl, v.y / k); yh = Math.max(yh, v.y / k); }
        if (Math.max(z1 - z0, yh - yl) < 0.12) continue; for (const [z, y] of pts) if (z > z1 - Math.max(0.15, (z1 - z0) * 0.12)) { ye += y; ne++; } (out[name] ??= {})[dt] = [z0, z1, yl, yh, ye / ne].map((x) => +x.toFixed(1)); } }
      const bone = (re) => { const l = []; m.root.traverse((o) => { if (o.isBone && re.test(o.name)) { v.setFromMatrixPosition(o.matrixWorld); l.push(`${o.name}(${(v.z / k).toFixed(1)},${(v.y / k).toFixed(1)})`); } }); return l; };
      at(H); return { k: +k.toFixed(2), H, out, at: bone(/^(jaw|mouth|head|hand|nock|fx_muzzle|gun|spire|staff|page|pearl|lid|acid|heart|crown|core|cap|crest|canopy|eye)/) };
    }, [slug, (arg.find((x) => x.startsWith('t='))?.slice(2) ?? '-0.25,-0.12,0,0.1').split(',').map(Number)]);
    console.log(`${slug} k${r.k} hit${r.H} | ${r.at.slice(0, 5).join(' ')}`); for (const [n, d] of Object.entries(r.out)) { const far = Math.max(...Object.values(d).map((x) => x[1])); if (far > 2) console.log('   ', n, Object.entries(d).map(([t, x]) => `${t}: z ${x[0]}..${x[1]} y ${x[2]}..${x[3]} end ${x[4]}`).join(' | ')); }
  }
} catch (e) { console.log('FAILED', e.message); process.exitCode = 1; } finally { await b.close(); s.close(); }

// The Seals of Dawn (blender/seal.py): five sun wheels that rise from their card and float over the middle of the table.
// Each one that burns brings its owner nearer to the end. light: a beam from a defender wakes it; out: it cracks and goes dark; win: they become one sun.
import * as THREE from 'three';
const { lerp, clamp, smoothstep: smooth } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), mild = (t) => t * t * (3 - 2 * t);

export function createSeals(loader, { scene, tween, after, sparks, ring, shine, pillar, glowing, add, drop, calm }) {
  const file = loader.loadAsync('assets/cards/seal.glb'), N = 5, sets = [null, null];
  const turn = (p, i) => (i - (N - 1) / 2) * (p ? -1 : 1), home = (p, i) => { const x = turn(p, i) * 1.55; return V(x, 1.7 + 0.12 * (4 - turn(p, i) ** 2), (p ? -1 : 1) * 0.3); }; // watched: upright in the air, in a slight bow
  const rest = (p, i) => V(turn(p, i) * 1.62 + (sets[1 - p] ? (p ? -0.4 : 0.4) : 0), 0.16, sets[1 - p] ? (p ? -0.24 : 0.24) : 0.02); // else: lying along the middle of the table, where nothing covers them
  let up = 0, clock = 0; const late = [0, 0];
  const metal = { gold: new THREE.MeshStandardMaterial({ color: '#f0b04a', metalness: 1, roughness: 0.3, emissive: '#6a3c08', emissiveIntensity: 0.5 }), dark: new THREE.MeshStandardMaterial({ color: '#1a2150', metalness: 0.2, roughness: 0.35 }) };
  const halo = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'), s = g.createRadialGradient(64, 64, 4, 64, 64, 64); c.width = c.height = 128; s.addColorStop(0, '#fff'); s.addColorStop(0.25, '#ffd98a'); s.addColorStop(1, '#0000'); g.fillStyle = s; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  async function make(p, from) {
    const g = (await file).scene, list = [];
    for (let i = 0; i < N; i++) {
      const o = g.clone(), core = new THREE.MeshBasicMaterial({ color: '#3a2a1c' }), glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: '#ffb84a', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })), h = new THREE.Group();
      o.traverse((x) => { if (x.isMesh) { x.material = metal[x.material.name] ?? core; if (x.material === metal.gold) h.gold = x; } }); glow.scale.setScalar(2.1); h.add(o, glow); h.rotation.order = 'YXZ'; scene.add(h);
      list.push({ h, core, glow, at: home(p, i), from: from ?? home(p, i), fire: 0, spin: 0, size: 1, free: false, i });
    }
    return list;
  }
  const paint = (x) => { x.core.color.set('#3a2a1c').lerp(new THREE.Color('#ffc862').multiplyScalar(2.6), clamp(x.fire, 0, 1)); x.glow.material.opacity = 0.75 * clamp(x.fire, 0, 1.4); };
  const show = async (p, lit, from) => { const s = sets[p] = { lit, list: [] }, l = await make(p, from); if (sets[p] !== s) return l.forEach((x) => scene.remove(x.h)); s.list = l; l.forEach((x) => { x.fire = x.i < lit ? 1 : 0; paint(x); }); return s; };
  const away = (p) => { const s = sets[p]; sets[p] = null; s?.list.forEach((x) => { scene.remove(x.h); x.core.dispose(); x.glow.material.dispose(); }); };
  return {
    // Sets things right. live: the duel is being shown, so rising, lighting and going out come by themselves; only when their card is gone they break here.
    sync(p, on, lit, live) {
      const s = sets[p]; if (s?.busy) return;
      if (!on) { if (s) { if (live) this.shatter(p); else away(p); } return; }
      if (!s) { late[p] ||= clock || 0.01; if (!live || clock - late[p] > 4) show(p, lit); return; } // 4: should their entrance ever be missed, they are simply there
      late[p] = 0;
      if (!live) { s.lit = lit; s.list.forEach((x) => { x.fire = x.i < lit ? 1 : 0; paint(x); }); }
    },
    clear() { away(0); away(1); }, // the duel is left: nothing of them stays, whatever they are doing
    get spots() { return [...Array(N).keys()].flatMap((i) => [home(0, i), home(1, i)]); }, home,
    async rise(p, from) {
      if (sets[p]) away(p); const s = await show(p, 0, from.clone().setY(0.2)); if (!s) return; s.busy = true; pillar(from, new THREE.Color('#ffd98a'), 1.1, 6);
      await Promise.all(s.list.map((x) => { x.free = true; x.size = 0.01; return after(x.i * 0.13, () => tween(calm ? 0.01 : 0.95, (t) => { const e = 1 - (1 - t) ** 3; x.h.position.lerpVectors(x.from, x.at, e); x.h.position.y += Math.sin(Math.PI * t) * 1.1; x.size = smooth(t, 0, 0.5); x.spin = (1 - e) * 14; })).then(() => { x.free = false; ring(x.at.clone(), new THREE.Color('#ffd98a'), 0.9); }); }));
      s.busy = false;
    },
    async light(p, now, from) {
      const s = sets[p], x = s?.list[now - 1]; if (!x) return; s.busy = true; s.lit = now;
      if (from && !calm) { // a beam of light flies from the defender into the wheel
        const ball = add(new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: '#ffe2a0', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }))), a = from.clone().setY(1.4); ball.scale.setScalar(1.5); shine(a, '#ffd070', 10, 0.5);
        await tween(0.55, (t) => { const e = mild(t); ball.position.lerpVectors(a, x.at, e); ball.position.y += Math.sin(Math.PI * t) * 1.9; ball.scale.setScalar(1.1 + Math.sin(t * 40) * 0.2); if (Math.random() < 0.8) sparks(ball.position, 0.1, '#ffd98a', 2, 0.25); }); scene.remove(ball); ball.material.dispose();
      }
      sparks(x.at, 0.3, '#ffcf70', 36, 0.8); shine(x.at, '#ffc050', 30, 0.8); ring(x.at.clone(), new THREE.Color('#ffd070'), 2.4);
      await tween(calm ? 0.01 : 1.05, (t) => { x.spin = Math.PI * 6 * (1 - (1 - t) ** 3); x.size = 1 + 0.75 * Math.sin(Math.PI * Math.min(1, t * 1.5)) * (1 - t); x.fire = smooth(t, 0, 0.18) * (1 + 1.6 * (1 - t) ** 2); paint(x); });
      x.fire = 1; x.spin = 0; paint(x); s.busy = false;
    },
    async out(p, now) { // the last one that burns goes dark
      const s = sets[p], x = s?.list[now]; if (!x) return; s.busy = true; s.lit = now; x.free = true;
      await tween(calm ? 0.01 : 0.45, (t) => { x.h.position.copy(x.at).x += Math.sin(t * 60) * 0.07 * (1 - t); x.fire = 1 + 0.6 * Math.sin(t * 34); paint(x); });
      sparks(x.at, 0.3, '#8a93b8', 30, 0.7); shine(x.at, '#8fa0ff', 14, 0.5);
      await tween(calm ? 0.01 : 0.8, (t) => { x.fire = Math.max(0, 1 - t * 2.2); x.h.position.copy(x.at).y -= Math.sin(Math.PI * t) * 0.55; x.spin = Math.sin(Math.PI * t) * 1.1; paint(x); }); x.free = false; x.spin = 0; s.busy = false;
    },
    async shatter(p) { // their card is gone
      const s = sets[p]; if (!s) return; s.busy = true;
      await Promise.all(s.list.map((x) => after(x.i * 0.07, () => { x.free = true; sparks(x.at, 0.4, x.fire ? '#ffcf70' : '#8a93b8', 16, 0.8); return tween(calm ? 0.01 : 0.7, (t) => { x.fire = Math.max(0, x.fire - 0.08); paint(x); x.h.position.set(x.at.x, x.at.y - 1.6 * t * t, x.at.z); x.spin = t * 5; x.size = 1 - smooth(t, 0.4, 1); }); }))); s.busy = false; if (sets[p] === s) away(p);
    },
    async win(p) { // round and round, faster, into one sun
      const s = sets[p]; if (!s?.list.length) return; s.busy = true; const mid = V(0, 2.6, 0);
      await tween(calm ? 0.01 : 2.3, (t) => { for (const x of s.list) { x.free = true; const a = (x.i / N) * Math.PI * 2 + 16 * t * t, r = lerp(1.9, 0.15, smooth(t, 0.45, 1)), k = smooth(t, 0, 0.3); x.h.position.lerpVectors(x.at, V(Math.cos(a) * r, mid.y + Math.sin(a) * r * 0.9, 0), k); x.spin = t * 9; x.fire = 1 + 1.6 * t; paint(x); } });
      sparks(mid, 0.6, '#ffe2a0', 110, 1.7); shine(mid, '#ffd98a', 40, 1.2); pillar(V(), new THREE.Color('#ffe2a0'), 2.6, 12); for (const r of [3, 5, 8]) ring(V(), new THREE.Color('#ffd070'), r);
      const sun = add(new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: '#fff0c8', transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending }))); sun.position.copy(mid); for (const x of s.list) x.h.visible = false;
      await tween(calm ? 0.01 : 1.1, (t) => { sun.scale.setScalar(2 + 15 * (1 - (1 - t) ** 2)); sun.material.opacity = 0.8 * (1 - smooth(t, 0.2, 1)); }); scene.remove(sun); sun.material.dispose(); s.busy = false; if (sets[p] === s) away(p);
    },
    // hide: during a fight nothing stands in the way. rite: whose seals the camera is watching, or -1. to: the camera, which they always look at.
    step(now, hide, to, dt, rite = -1) { clock = now; up = clamp(up + (hide && sets.some((s, p) => s?.busy || (s && p === rite)) ? dt : -dt) * 2.4, 0, 1); for (const s of sets) for (const x of s?.list ?? []) { const p = sets.indexOf(s), k = mild(up); x.h.visible = !hide || !!s.busy || p === rite; if (x.h.gold) x.h.gold.castShadow = k > 0.5; if (!x.free) { const a = rest(p, x.i); x.h.position.lerpVectors(a, x.at, k).y += Math.sin(clock * 1.4 + x.i * 0.9) * lerp(0.03, 0.07, k); } x.h.rotation.set(lerp(-1.15, -0.2, k), Math.atan2(to.x - x.h.position.x, to.z - x.h.position.z) * 0.6 * k + x.spin + Math.sin(clock * 0.8 + x.i) * 0.12 * k, 0); x.h.scale.setScalar(Math.max(x.size * lerp(0.62, 1, k), 0.01)); if (x.fire >= 1) x.glow.material.opacity = 0.6 + 0.14 * Math.sin(clock * 5 + x.i * 2); } },
  };
}

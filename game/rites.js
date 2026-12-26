// What a ritual leaves on the table for as long as it works. Myth: a band of gold light runs from each column to the one they carry, and a ring of it lies round the foot of the column.
// Both are there only while he is protected: whoever wants to know why he does not fall sees it.
// Norse: four rune stones stand before the relic, one of them lights up for each 1000 life its owner has lost; with the fourth one beast is enough.
import * as THREE from 'three';

const GOLD = '#f0a81e', DARK = '#26313d', COLD = new THREE.Color('#7fe3ff'), GROW = 0.6; // seconds
export function createRites(scene, { calm = false } = {}) {
  const bands = new Map(), ring = new THREE.RingGeometry(1.12, 1.3, 40).rotateX(-Math.PI / 2), dress = () => new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  // Along the ground before those who stand between them, from the foot of the column to his: higher up it cut through its neighbours.
  function rope(a, b, near) { const from = a.clone().add(new THREE.Vector3(0, 0.1, near * 1.2)), to = b.clone().add(new THREE.Vector3(0, 0.1, near * 1.2)), m = from.clone().lerp(to, 0.5); m.z += near * 0.5; return new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(from, m, to), 14, 0.06, 6); }
  const RUNES = 4, slab = new THREE.CylinderGeometry(0.2, 0.25, 0.62, 5).scale(1, 1, 0.55).translate(0, 0.31, 0), mark = new THREE.OctahedronGeometry(0.15).scale(0.62, 1.35, 0.4).translate(0, 0.36, 0.12), stones = [null, null];
  // n: how many are lit, or undefined: this deck has none. at, size: where the relic stands.
  function runes(p, n, at, size) {
    let o = stones[p]; if (o && (n === undefined || o.size !== size || !o.at.equals(at))) { scene.remove(o.g); for (const x of o.lamps) { x.material.dispose(); } o.stone.dispose(); o = stones[p] = null; } if (n === undefined) return;
    if (!o) { const g = new THREE.Group(), stone = new THREE.MeshLambertMaterial({ color: '#5b6b7d' }), lamps = []; for (let i = 0; i < RUNES; i++) { const a = new THREE.Mesh(slab, stone), b = new THREE.Mesh(mark, new THREE.MeshBasicMaterial({ color: DARK })); for (const x of [a, b]) { x.position.set((i - 1.5) * 0.56, 0, Math.abs(i - 1.5) * -0.12); g.add(x); } a.castShadow = true; lamps.push(b); } g.position.copy(at); g.position.z += 0.95 * size; g.scale.setScalar(size); scene.add(g); o = stones[p] = { g, stone, lamps, at: at.clone(), size, n: 0, lit: lamps.map((_, i) => (i < n ? 1 : 0)) }; }
    o.n = n;
  }
  const shine = (o, dt) => { let moves = false; o.lit.forEach((k, i) => { const to = i < o.n ? 1 : 0; o.lit[i] = calm ? to : to > k ? Math.min(1, k + dt * 1.6) : Math.max(0, k - dt * 1.6); if (o.lit[i] !== to) moves = true; o.lamps[i].material.color.set(DARK).lerp(COLD, o.lit[i]); o.lamps[i].scale.setScalar(1 + 0.5 * Math.sin(Math.PI * o.lit[i]) + 0.25 * o.lit[i]); }); return moves; };
  const drop = (o) => { for (const m of [o.band, o.foot]) { scene.remove(m); m.material.dispose(); } o.band.geometry.dispose(); };
  return {
    // field: who stands where as the world has them; sides: the same as the duel has them (column; borne: the one they carry).
    // post(p): where the relic of side p stands, and how large.
    sync(field, sides, post) {
      for (const p of [0, 1]) runes(p, sides[p].runes, ...post(p));
      const want = new Set(); for (const p of [0, 1]) {
        const l = sides[p].field ?? [], him = field[p][l.findIndex((m) => m?.borne)]; if (!him) continue;
        for (const [z, m] of l.entries()) if (m?.column && field[p][z]) { const key = `${him.id} ${m.id}`; want.add(key); if (!bands.has(key)) { const s = field[p][z], o = { s, him, k: 0, band: new THREE.Mesh(rope(s.at, him.at, p ? -1 : 1), dress()), foot: new THREE.Mesh(ring, dress()) }; o.foot.position.copy(s.at).setY(0.04); for (const x of [o.band, o.foot]) { x.renderOrder = 3; x.visible = false; scene.add(x); } bands.set(key, o); } }
      }
      for (const [key, o] of bands) o.over = !want.has(key);
    },
    get lively() { return stones.some((o) => o?.moves) || [...bands.values()].some((o) => o.moves); },
    step(dt, show) {
      for (const o of stones) if (o) o.moves = shine(o, dt);
      for (const [key, o] of bands) { const on = !o.over && show && o.s.ready && o.him.ready, to = on ? 1 : 0, was = o.k; o.k = calm ? to : on ? Math.min(1, o.k + dt / GROW) : Math.max(0, o.k - dt * 4); o.moves = o.k !== was; if (o.over && !o.k) { drop(o); bands.delete(key); continue; } for (const m of [o.band, o.foot]) { m.visible = o.k > 0; m.material.opacity = 0.92 * o.k; } }
    },
    get runes() { return stones.map((o) => o?.n); },
    get state() { return [...bands.values()].filter((o) => !o.over).length; }, // for automated checks
    clear() { for (const p of [0, 1]) runes(p, undefined); for (const o of bands.values()) drop(o); bands.clear(); },
  };
}

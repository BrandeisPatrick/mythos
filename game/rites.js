// What a ritual leaves on the table for as long as it works. Myth: a band of gold light runs from each column to the one they carry, and a ring of it lies round the foot of the column.
// Both are there only while he is protected: whoever wants to know why he does not fall sees it.
import * as THREE from 'three';

const GOLD = '#f0a81e', GROW = 0.6; // seconds
export function createRites(scene, { calm = false } = {}) {
  const bands = new Map(), ring = new THREE.RingGeometry(1.12, 1.3, 40).rotateX(-Math.PI / 2), dress = () => new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  // Along the ground before those who stand between them, from the foot of the column to his: higher up it cut through its neighbours.
  function rope(a, b, near) { const from = a.clone().add(new THREE.Vector3(0, 0.1, near * 1.2)), to = b.clone().add(new THREE.Vector3(0, 0.1, near * 1.2)), m = from.clone().lerp(to, 0.5); m.z += near * 0.5; return new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(from, m, to), 14, 0.06, 6); }
  const drop = (o) => { for (const m of [o.band, o.foot]) { scene.remove(m); m.material.dispose(); } o.band.geometry.dispose(); };
  return {
    // field: who stands where as the world has them; sides: the same as the duel has them (column; borne: the one they carry).
    sync(field, sides) {
      const want = new Set(); for (const p of [0, 1]) {
        const l = sides[p].field ?? [], him = field[p][l.findIndex((m) => m?.borne)]; if (!him) continue;
        for (const [z, m] of l.entries()) if (m?.column && field[p][z]) { const key = `${him.id} ${m.id}`; want.add(key); if (!bands.has(key)) { const s = field[p][z], o = { s, him, k: 0, band: new THREE.Mesh(rope(s.at, him.at, p ? -1 : 1), dress()), foot: new THREE.Mesh(ring, dress()) }; o.foot.position.copy(s.at).setY(0.04); for (const x of [o.band, o.foot]) { x.renderOrder = 3; x.visible = false; scene.add(x); } bands.set(key, o); } }
      }
      for (const [key, o] of bands) o.over = !want.has(key);
    },
    get lively() { return [...bands.values()].some((o) => o.moves); },
    step(dt, show) {
      for (const [key, o] of bands) { const on = !o.over && show && o.s.ready && o.him.ready, to = on ? 1 : 0, was = o.k; o.k = calm ? to : on ? Math.min(1, o.k + dt / GROW) : Math.max(0, o.k - dt * 4); o.moves = o.k !== was; if (o.over && !o.k) { drop(o); bands.delete(key); continue; } for (const m of [o.band, o.foot]) { m.visible = o.k > 0; m.material.opacity = 0.92 * o.k; } }
    },
    get state() { return [...bands.values()].filter((o) => !o.over).length; }, // for automated checks
    clear() { for (const o of bands.values()) drop(o); bands.clear(); },
  };
}

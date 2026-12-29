// What a monster has gathered, as small things that lie at its feet: a cube for each of those the boss of the Pixels is made of, a tier for every cake that went into one,
// for each swallowed shark a fin that circles the big one; and in the decks that add up levels as many dots on the edge of its zone. No numbers and no steps in the interface: whoever wants to know looks at the monster.
// A kind is one instanced mesh, so a full table costs two calls and a few hundred triangles; a kind that nobody plays is never made.
import * as THREE from 'three';

const MOST = 6, ROOM = 10 * MOST; // of one monster; of the whole table
// row: they stand side by side before the monster, step: one on the other, lie: flat on the floor, ring: round it.
const CORNER = [-1.0, 1.12]; // a front corner of its zone, as you see it, on both sides of the table: beside the numbers, before the body
const GROW = 0.42, GO = 0.3; // seconds

const tint = (g, f) => { const p = g.getAttribute('position'), n = g.getAttribute('normal'), c = new THREE.Color(), a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.set(f(p.getX(i), p.getY(i), p.getZ(i), n.getY(i), n.getX(i))).toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const one = (...l) => { const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color']) g.setAttribute(k, new THREE.Float32BufferAttribute(l.flatMap((x) => [...x.getAttribute(k).array]), 3)); for (const x of l) x.dispose(); return g; }; // several shapes as one
export const pieces = {
  // Light in a cube, brighter on top: it needs no lamp.
  Pixel: { row: 0.36, shape: () => tint(new THREE.BoxGeometry(0.27, 0.27, 0.27).translate(0, 0.145, 0), (x, y, z, up, side) => (up > 0.5 ? '#fff0b0' : side < -0.5 ? '#ffc93d' : side > 0.5 ? '#d98a12' : '#ffb21f')), dress: () => new THREE.MeshBasicMaterial({ vertexColors: true }), wide: () => 1 },
  // Sponge, icing that runs over the edge, and a cherry: the next tier hides it, so only the uppermost wears one. Each is a little smaller than the one it stands on.
  Candy: { step: 0.215, shape: () => {
    const cake = new THREE.LatheGeometry([[0.001, 0], [0.27, 0], [0.275, 0.125], [0.305, 0.135], [0.305, 0.185], [0.27, 0.215], [0.001, 0.215]].map((q) => new THREE.Vector2(...q)), 14).toNonIndexed(), cherry = new THREE.IcosahedronGeometry(0.085, 1).translate(0, 0.265, 0); cake.computeVertexNormals();
    return one(tint(cake, (x, y, z, up) => (y < 0.13 ? '#7d4526' : up > 0.9 ? '#ff9dbf' : '#ff7eac')), tint(cherry, (x, y) => (y > 0.29 ? '#ff5a55' : '#d3122c')));
  }, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: 0.05 }), wide: (i) => 1 - 0.12 * i },
  // The level of a monster, in the decks that add levels up: dots of light up the left edge of its zone, clear of its number.
  Level: { edge: 0.36, shape: () => { const dot = new THREE.CylinderGeometry(0.088, 0.1, 0.05, 12).toNonIndexed(); return tint(dot, (x, y, z, up) => (up > 0.5 ? '#d8f1ff' : '#3f93c4')); }, dress: () => new THREE.MeshBasicMaterial({ vertexColors: true }), wide: () => 1 },
  // A fin, and the water it parts.
  Fish: { ring: true, shape: () => {
    const s = new THREE.Shape(); s.moveTo(-0.3, 0); s.quadraticCurveTo(-0.08, 0.46, 0.27, 0.58); s.quadraticCurveTo(0.12, 0.26, 0.23, 0); const fin = new THREE.ExtrudeGeometry(s, { depth: 0.07, bevelEnabled: false, curveSegments: 6 }).translate(0, 0, -0.035), foam = new THREE.RingGeometry(0.66, 1, 18).rotateX(-Math.PI / 2).scale(0.44, 1, 0.2).translate(0, 0.02, 0).toNonIndexed(); // a ring of foam lies round it
    tint(fin, (x, y) => (y > 0.5 ? '#8fb6d6' : '#31597f')); tint(foam, () => '#dff4ff'); return one(fin, foam);
  }, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#2a4a68', emissiveIntensity: 0.35 }), wide: () => 1 },
  // A little puppet that hangs on its string from the hands of the great one.
  Puppet: { row: 0.52, shape: () => {
    const head = new THREE.IcosahedronGeometry(0.12, 1).translate(0, 0.62, 0), gown = new THREE.ConeGeometry(0.19, 0.4, 7).translate(0, 0.34, 0).toNonIndexed(), string = new THREE.BoxGeometry(0.022, 1.5, 0.022).translate(0, 1.46, 0).toNonIndexed(), bar = new THREE.BoxGeometry(0.34, 0.045, 0.06).translate(0, 0.52, 0).toNonIndexed();
    return one(tint(head, () => '#f4ead2'), tint(gown, (x, y) => (y > 0.3 ? '#b3263c' : '#7d1428')), tint(string, () => '#ffe9b8'), tint(bar, () => '#f4ead2'));
  }, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: 0.08 }), wide: () => 1 },
  // A lamp of the landing ground: it burns as long as the shot is not fired.
  Trooper: { row: 0.4, shape: () => {
    const post = new THREE.CylinderGeometry(0.1, 0.15, 0.2, 8).translate(0, 0.1, 0).toNonIndexed(), light = new THREE.IcosahedronGeometry(0.125, 1).translate(0, 0.28, 0);
    return one(tint(post, (x, y, z, up) => (up > 0.5 ? '#9aa05a' : '#4d5230')), tint(light, (x, y) => (y > 0.3 ? '#fff2b8' : '#ffb53c')));
  }, dress: () => new THREE.MeshBasicMaterial({ vertexColors: true }), wide: () => 1 },
  // A small ghost of a pupil: it stands in line with the others.
  Undead: { row: 0.42, shape: () => {
    const head = new THREE.IcosahedronGeometry(0.13, 1).translate(0, 0.5, 0), gown = new THREE.ConeGeometry(0.2, 0.5, 8).translate(0, 0.25, 0).toNonIndexed(), light = new THREE.IcosahedronGeometry(0.05, 0).translate(0.17, 0.3, 0.08);
    return one(tint(head, () => '#e9f7f2'), tint(gown, (x, y) => (y > 0.3 ? '#8fd0cc' : '#3f8f94')), tint(light, () => '#ffe08a'));
  }, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#bff5ee', emissiveIntensity: 0.22 }), wide: () => 1 },
  // A small bird that circles over the great one.
  Bird: { ring: true, high: 3.7, shape: () => {
    const wing = (k) => { const g = new THREE.BufferGeometry(), v = [[-0.02, 0, -0.13], [-0.02, 0, 0.16], [k * 0.3, 0.13, -0.02], [k * 0.3, 0.13, -0.02], [-0.02, 0, 0.16], [k * 0.62, 0.02, 0.15]]; g.setAttribute('position', new THREE.Float32BufferAttribute([...v, ...[...v].reverse()].flat(), 3)); g.computeVertexNormals(); return g; }, body = new THREE.OctahedronGeometry(0.1, 1).scale(0.8, 0.8, 2.6);
    const all = [tint(wing(1), () => '#f3f7ff'), tint(wing(-1), () => '#c9dcf2'), tint(body, (x, y, z) => (z < -0.18 ? '#f0a83c' : '#ffffff'))]; for (const g of all) g.rotateY(Math.PI / 2); return one(...all);
  }, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: 0.18, side: THREE.DoubleSide }), wide: () => 1.25 },
};

// A plant in bloom has an open flower at its feet; of one that is still set it stands on the card.
pieces.Garden = { shape: () => {
  const petals = Array.from({ length: 6 }, (_, i) => new THREE.SphereGeometry(0.17, 7, 5).scale(1, 0.32, 0.62).translate(0.2, 0, 0).rotateZ(0.32).rotateY(i * Math.PI / 3).toNonIndexed()), turn = (g) => g.rotateX(0.5).translate(0, 0.4, 0); for (const g of petals) { turn(g); g.computeVertexNormals(); tint(g, (x, y) => (y > 0.46 ? '#ff7f9f' : '#d92f62')); }
  const eye = turn(new THREE.IcosahedronGeometry(0.1, 1).translate(0, 0.05, 0)), stalk = new THREE.CylinderGeometry(0.035, 0.05, 0.4, 5).translate(0, 0.2, 0).toNonIndexed(), leaf = new THREE.SphereGeometry(0.16, 6, 4).scale(1, 0.25, 0.5).translate(0.16, 0.12, 0).toNonIndexed(); return one(...petals, tint(eye, () => '#ffc93d'), tint(stalk, () => '#4c9a2a'), tint(leaf, () => '#5fae3a'));
}, dress: () => new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: 0.06 }), wide: () => 1.25 };

export function createTokens(scene, { calm = false } = {}) {
  const sets = new Map(), kinds = new Map(), M = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0); let dirty = false, turn = 0;
  const mesh = (kind) => { let m = kinds.get(kind); if (!m) { m = new THREE.InstancedMesh(pieces[kind].shape(), pieces[kind].dress(), ROOM); m.frustumCulled = false; m.count = 0; m.visible = false; m.name = `tokens ${kind}`; scene.add(m); kinds.set(kind, m); } return m; };
  return {
    // The monster of zone z of side p (or null), and what it has gathered: [kind, how many]. s.coming: so many of them are still on their way through the air.
    set(p, z, s, [kind, n] = []) {
      const key = `${p} ${z}`; let x = sets.get(key); if (x && (!s || x.s !== s || (kind && x.kind !== kind))) { sets.delete(key); x.n = 0; if (x.list.length && !calm) sets.set(`${key} ${x.s.id} ${Math.random()}`, x); x = null; dirty = true; }
      if (!s || !pieces[kind] || (!x && !n)) return; if (!x) sets.set(key, x = { s, kind, n: 0, list: [] }); if (x.n !== n) { x.n = Math.min(MOST, n); dirty = true; }
    },
    get lively() { return dirty; },
    step(dt, show) {
      if (!sets.size && !dirty) return; turn += dt; let moves = false; const used = new Map();
      for (const [key, x] of sets) {
        const { s, kind, list } = x, n = Math.max(0, x.n - (s.coming ?? 0)), k = pieces[kind], here = s.ready || s.gone || s.lies, free = here && !s.away; // it is there as soon as its monster is
        if (here) while (list.length < n && (!list.length || list.at(-1).k > 0.55 || calm)) list.push({ k: calm ? 1 : 0 });
        list.forEach((o, i) => { const to = i < n ? 1 : 0; o.out = !to; o.k = calm ? to : to > o.k ? Math.min(1, o.k + dt / GROW) : to < o.k ? Math.max(0, o.k - dt / GO) : o.k; if (o.k !== to) moves = true; });
        while (list.length && list.at(-1).out && list.at(-1).k <= 0) list.pop(); if (list.length < n) moves = true; if (!x.n && !list.length) { sets.delete(key); continue; }
        x.seen = calm ? +(show && free) : Math.min(1, Math.max(0, (x.seen ?? 1) + (show && free ? dt : -dt) * 4)); if (x.seen > 0 && x.seen < 1) moves = true; if (!x.seen) continue;
        const m = mesh(kind); let at = used.get(kind) ?? 0;
        list.forEach((o, i) => {
          if (at >= ROOM) return; const e = 1 - (1 - o.k) ** 3, w = k.wide(i) * x.seen;
          if (k.ring) { const a = (calm ? 0 : turn * 0.55) + i / Math.max(1, list.length) * 2 * Math.PI + s.at.x; P.set(s.at.x + Math.cos(a) * (k.high ? 1.75 : 1.3), (k.high ?? 0.02) - 0.6 * (1 - e), s.at.z + 0.15 + Math.sin(a) * 0.55); Q.setFromAxisAngle(Y, -a + Math.PI / 2); S.setScalar(w); } // it swims with the round edge ahead
          else if (k.edge) { P.set(s.at.x - 1.08, 0.05, s.at.z + 1.42 - i * k.edge); Q.identity(); S.setScalar(Math.max(1e-3, w * e)); }
          else { const way = s.p ? 1 : -1; const head = k.lie || s.at.x > 0.1 ? 1 : -1; /* on the side of its head, towards the middle: the tail lies over the other corner */ P.set(s.at.x + head * (CORNER[0] - (k.row ? 0.55 : 0) + i * (k.row ?? 0)), (i * (k.step ?? 0)) + (k.lie ? 0.02 : (o.out ? 0.35 : 0.9) * (1 - e)), s.at.z + CORNER[1] + (k.row ? 0.28 : 0) + (k.lie ? way * i * k.lie - (s.p ? 2 * k.lie : 0) : 0)); Q.setFromAxisAngle(Y, k.lie && s.p ? Math.PI : 0); const q = o.out ? e : Math.min(1, o.k * 2.5), squash = o.out ? 0 : Math.sin(Math.PI * o.k) * 0.12 * o.k; S.set(w * q * (1 + squash), Math.max(1e-3, q * x.seen * (1 - squash)), w * q * (1 + squash)); }
          m.setMatrixAt(at++, M.compose(P, Q, S));
        }); used.set(kind, at);
      }
      for (const [kind, m] of kinds) { m.count = used.get(kind) ?? 0; m.visible = m.count > 0; m.instanceMatrix.needsUpdate = m.visible; }
      dirty = moves;
    },
    get state() { return [...sets].map(([key, x]) => ({ at: key, kind: x.kind, n: x.n, shown: x.list.filter((o) => !o.out && o.k > 0.5).length })); }, // for automated checks
    clear() { sets.clear(); for (const m of kinds.values()) { m.count = 0; m.visible = false; } dirty = false; },
    dispose() { for (const m of kinds.values()) { scene.remove(m); m.geometry.dispose(); m.material.dispose(); m.dispose(); } kinds.clear(); sets.clear(); },
  };
}

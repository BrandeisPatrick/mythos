// The realm: seven lands on three islands round the Crown, to glide over. All of it is made here in code: no file is loaded but the signs of the decks.
// It is drawn straight to the screen in two clean tones with a line of ink, like the painting it follows. Each land is one body and one line, so that it can go under by itself.
// It never lives beside a battleground: createRealm before the match, dispose() before a duel. With the renderer of the game it gives back every setting it changed.
import * as THREE from 'three';
import { DECK, emblemOf } from '../viewer/look.js';

// In the order of the ring; the last touches the first. at: x to the right, z towards the seat. r: how far the shore is. high: its highest point. decks: at home there (keys of the game).
export const LANDS = [
  { id: 'ember', side: -0.12, name: 'Ember Peak', at: [-23.5, 8], r: 6, high: 9, decks: ['Dragon', 'Dino', 'Topology'] },
  { id: 'grove', side: 0.35, name: 'Wild Grove', at: [-20.5, -14.5], r: 4.9, high: 5.2, decks: ['Garden', 'Shadow', 'Bird'] },
  { id: 'ruins', side: -0.2, name: 'Sun Ruins', at: [-8, -17.5], r: 5.2, high: 8, decks: ['Egypt', 'Myth', 'Clockwork'] },
  { id: 'hollow', side: -0.1, name: 'Night Hollow', at: [9.5, -17.5], r: 4.6, high: 5, decks: ['Undead', 'Puppet', 'Magician'] },
  { id: 'fair', side: -0.2, name: 'Fairground', at: [23, -14], r: 4.9, high: 5.6, decks: ['Candy', 'Kitchen', 'Sports'] },
  { id: 'neon', side: 0.1, name: 'Neon City', at: [23.5, 7.5], r: 4.7, high: 6.6, decks: ['Racer', 'Pixel', 'Tech', 'Hero'] },
  { id: 'gale', side: 0.05, name: 'Galehorn', at: [9, 12.5], r: 5.3, high: 8.4, decks: ['Fish', 'Norse', 'Starship', 'Trooper'] },
];
export const CROWN = { id: 'crown', side: 0, name: 'The Crown', at: [0, -0.5], r: 3.9, high: 10, decks: [] };
const TALL = [[-6.9, 9.5], [-7, -14], [-6.9, -27.5], [6.9, -27.5], [7, -14], [6.9, 9.5], [0, 22], [0, -2.2]]; // where they stand when the phone is held upright: two columns with the Crown between them
const BIG = 1.14; // the lands are built in their own measure and stand larger in the sea
for (const l of [...LANDS, CROWN]) { l.r *= BIG; l.high *= BIG; }
const ALL = [...LANDS, CROWN], SEED = [1.3, 4.1, 2.2, 5.7, 0.6, 3.4, 7.9, 2.9], UP = new THREE.Vector3(0, 1, 0);
const V = (x, y, z) => new THREE.Vector3(x, y, z), { clamp, lerp } = THREE.MathUtils, mild = (t) => t * t * t * (t * (t * 6 - 15) + 10);
const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const shore = (i, a) => ALL[i].r * (1 + 0.085 * Math.sin(a * 3 + SEED[i]) + 0.05 * Math.sin(a * 5 + SEED[i] * 2.1) + 0.03 * Math.sin(a * 9 + SEED[i] * 3.7)); // how far the coast lies in this direction

// ------------------------------------------------------------ building: triangles are laid into one list for each land
// kind: x how much a point shines by itself, y how much it is rough rock (strokes of ink run down it)
class Pile {
  p = []; n = []; c = []; k = []; s = [];
  add(g, paint, { at = [0, 0, 0], turn = [0, 0, 0], size = 1, lamp = 0, rock = 0, soft = false } = {}) {
    if (g.index) { const h = g.toNonIndexed(); g.dispose(); g = h; }
    const m = new THREE.Matrix4().compose(V(...at), new THREE.Quaternion().setFromEuler(new THREE.Euler(...turn, 'YXZ')), Array.isArray(size) ? V(...size) : V(size, size, size)); g.applyMatrix4(m); if (!soft) g.computeVertexNormals();
    const P = g.attributes.position.array, N = g.attributes.normal.array, sum = new Map(), key = (i) => `${Math.round(P[i] * 200)},${Math.round(P[i + 1] * 200)},${Math.round(P[i + 2] * 200)}`, col = new THREE.Color();
    for (let i = 0; i < P.length; i += 3) { const k = key(i), a = sum.get(k) ?? [0, 0, 0]; a[0] += N[i]; a[1] += N[i + 1]; a[2] += N[i + 2]; sum.set(k, a); }
    for (let i = 0; i < P.length; i += 9) {
      const mid = V((P[i] + P[i + 3] + P[i + 6]) / 3, (P[i + 1] + P[i + 4] + P[i + 7]) / 3, (P[i + 2] + P[i + 5] + P[i + 8]) / 3), up = (N[i + 1] + N[i + 4] + N[i + 7]) / 3, w = typeof paint === 'function' ? paint(mid, up) : paint; col.set(w);
      for (let j = i; j < i + 9; j += 3) { const a = sum.get(key(j)), l = Math.hypot(...a) || 1; this.p.push(P[j], P[j + 1], P[j + 2]); this.n.push(N[j], N[j + 1], N[j + 2]); this.s.push(a[0] / l, a[1] / l, a[2] / l); this.c.push(col.r, col.g, col.b); this.k.push(lamp, rock <= 1 && up > 0.75 ? rock * 0.25 : rock); }
    }
    g.dispose(); return this;
  }
  geometry() { const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.Float32BufferAttribute(a, n); g.setAttribute('position', f(this.p, 3)); g.setAttribute('normal', f(this.n, 3)); g.setAttribute('color', f(this.c, 3)); g.setAttribute('kind', f(this.k, 2)); g.setAttribute('soft', f(this.s, 3)); g.computeBoundingSphere(); return g; }
}
const box = (x, y, z) => new THREE.BoxGeometry(x, y, z), rod = (a, b, h, n = 10, open = false) => new THREE.CylinderGeometry(a, b, h, n, 1, open), cone = (r, h, n = 10) => new THREE.ConeGeometry(r, h, n), ball = (r, d = 1) => new THREE.IcosahedronGeometry(r, d);
const tube = (pts, r, n = 14, m = 6, closed = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => V(...p)), closed), n, r, m, closed);
// Rings of points, one above the other, closed on top. ring(t, a) -> [radius, height]
function shell(levels, n, ring, cap = true) {
  const P = [], at = (l, j) => { const a = (j / n) * Math.PI * 2, [r, y] = ring(l, a, j % n); return [Math.sin(a) * r, y, Math.cos(a) * r]; };
  for (let l = 0; l < levels - 1; l++) for (let j = 0; j < n; j++) { const a = at(l, j), b = at(l, j + 1), c = at(l + 1, j), d = at(l + 1, j + 1); P.push(...a, ...b, ...d, ...a, ...d, ...c); }
  if (cap) { let y = 0; for (let j = 0; j < n; j++) y += at(levels - 1, j)[1] / n; for (let j = 0; j < n; j++) P.push(...at(levels - 1, j), ...at(levels - 1, j + 1), 0, y, 0); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g;
}
// The foot of a land: a broken cliff up to a flat top. a = 0 looks to the seat.
const cliff = (i, high, lean = 0.9, n = 36) => { const Y = [-2.6, -0.1, high * 0.42, high * 0.8, high], S = [1.14, 1.03, 0.99, lean + 0.06, lean]; return shell(5, n, (l, a, j) => { const k = j >> 1, out = hash((k >> 1) * 3.3 + i * 17), step = hash(k * 5.1 + i * 9) > 0.55 ? 1 : 0; return [shore(i, a) / BIG * S[l] * (1 + (l < 4 ? (out - 0.5) * 0.15 : (out - 0.6) * 0.09) - (l === 3 ? step * 0.05 : 0)), Y[l] + (l === 2 ? (hash(k * 7 + i) - 0.5) * high * 0.3 : l === 3 ? -step * high * 0.2 : 0)]; }); };
// A mountain with ridges. bite: how deep they are; top: where it is cut off
const peak = (r, h, { n = 22, levels = 8, bite = 0.2, bend = 1.25, top = 1, seed = 1 } = {}) => shell(levels, n, (l, a, j) => { const t = (l / (levels - 1)) * top, w = (1 - t) ** (1 / bend), ridge = Math.abs(Math.sin(a * 2.5 + seed + t * 0.7)) * 0.6 + Math.abs(Math.sin(a * 4.5 + seed * 3)) * 0.4; return [r * w * (1 - bite * ridge * (1 - t * 0.5) + (hash(j + seed * 31 + l * 7) - 0.5) * 0.09) + 0.02, h * t]; });

// ------------------------------------------------------------ the seven lands and the castle. Each fills its pile; what moves by itself comes back beside it.
const MAKE = {
  ember(o, i) {
    const rock = (p, up) => (up > 0.72 && p.y < 1.2 ? '#6d4a3e' : p.y > 7.3 ? '#8a5240' : '#5f3f37');
    o.add(cliff(i, 0.95), rock, { rock: 1 }).add(peak(5.0, 11, { top: 0.76, bite: 0.17, bend: 0.98, seed: 2.2, n: 26 }), rock, { at: [-0.2, 0.7, -0.9], rock: 1 });
    o.add(shell(3, 18, (l, a, j) => [[1.5, 1.08, 0.7][l] * (1 + (hash(j >> 1) - 0.5) * 0.2), [8.9, 9.35, 8.7][l] + (l === 1 ? (hash(j >> 1) - 0.5) * 0.75 : 0)]), (p) => (Math.hypot(p.x + 0.2, p.z + 0.9) > 0.98 ? '#8a4632' : '#ff8a1f'), { at: [-0.2, 0, -0.9], lamp: 0.8 });
    // the stream follows the slope down to the sea, and splits once
    const run = (a0, wob, from, to, w0, w1, up = 0.05) => { const P = [], n = 16, pt = (t, s) => { const j = 1 + (hash(Math.round(t * 16) * 3.1 + s * 5 + a0) - 0.5) * 0.55 * (w1 > 0.3 ? 1 : 0.6); const h = lerp(from, to, t), k = 1 - (h - 0.7) / 11, r = 5.0 * k ** (1 / 0.98) * 0.97 + 0.2, a = a0 + wob * Math.sin(t * 9) * t + s * j * lerp(w0, w1, t) / Math.max(r, 0.8); return h > 1.0 ? [Math.sin(a) * (r + up) - 0.2, h + up, Math.cos(a) * (r + up) - 0.9] : [Math.sin(a) * (r + (1.05 - h) * 0.5) - 0.2, h + up + 0.01, Math.cos(a) * (r + (1.05 - h) * 0.7) - 0.9]; }; for (let k = 0; k < n; k++) { const a = pt(k / n, -1), b = pt(k / n, 1), c = pt((k + 1) / n, -1), d = pt((k + 1) / n, 1); P.push(...a, ...c, ...d, ...a, ...d, ...b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; };
    o.add(run(0.42, 0.10, 9.2, 0.95, 0.42, 1.12, 0.04), '#a32a12', { lamp: 0.7 }).add(run(0.42, 0.10, 9.2, 0.95, 0.27, 0.78, 0.09), '#ff5f18', { lamp: 1 }).add(run(0.42, 0.10, 9.2, 0.95, 0.08, 0.26, 0.13), '#ffc24a', { lamp: 1 });
    o.add(run(0.86, 0.12, 6.4, 1.0, 0.2, 0.5, 0.04), '#a32a12', { lamp: 0.7 }).add(run(0.86, 0.12, 6.2, 1.0, 0.1, 0.3, 0.09), '#ff6a1e', { lamp: 1 });
    for (const [x, z, s] of [[3.6, 3.2, 0.8], [-3.5, 3.6, 0.65], [4.7, 0.8, 0.7]]) o.add(peak(0.9, 1.7, { n: 8, levels: 4, seed: x }), rock, { at: [x, 0.8, z], size: s, rock: 1 });
  },
  grove(o, i) {
    o.add(cliff(i, 1.0), (p, up) => (up > 0.7 ? '#4f9a35' : '#6d5a45'), { rock: 1 });
    const G = ['#3f9d2f', '#59b838', '#2f8433', '#74c742'];
    const lump = (R, k) => { const g = ball(R, R > 1.4 ? 4 : 3), P = g.attributes.position, N = g.attributes.normal, q = V(0, 0, 0); for (let n = 0; n < P.count; n++) { q.fromBufferAttribute(P, n).normalize(); const f = 1 + 0.07 * Math.sin(q.x * 4 + k) * Math.sin(q.y * 4 + k * 2) + 0.05 * Math.sin(q.z * 5 + k * 3); N.setXYZ(n, q.x, q.y, q.z); P.setXYZ(n, q.x * R * f, q.y * R * f, q.z * R * f); } return g; };
    [[-1.9, -1.5, 3.0, 1.75], [0.5, -2.7, 4.7, 2.05], [2.5, -1.3, 3.5, 1.7], [0.4, -0.5, 2.6, 1.25], [-3.3, -0.1, 1.9, 1.0], [3.6, 0.5, 1.9, 0.95]].forEach(([x, z, y, R], k) => { o.add(lump(R, k), G[k % 4], { at: [x, y, z], size: [1, 0.88, 1], soft: true, rock: 3 }).add(rod(R * 0.15, R * 0.24, y, 6), '#7a5636', { at: [x, y / 2 + 0.5, z] }); });
    // the arch: two old roots wound round each other
    for (const s of [0, 1]) o.add(tube(Array.from({ length: 11 }, (_, k) => { const t = k / 10, a = Math.PI * t; return [-3.1 + (1 - Math.cos(a)) * 2.9, 0.7 + Math.sin(a) * 4.7 + Math.sin(t * 13 + s * Math.PI) * 0.17, 2.0 - Math.sin(a) * 0.7 + Math.cos(t * 13 + s * Math.PI) * 0.2]; }), 0.5 - s * 0.1, 26, 7), s ? '#a47a49' : '#87603a', { rock: 0.7 });
  },
  ruins(o, i) {
    const stone = (p, up) => (up > 0.7 ? '#ecd59c' : '#cdb384'), pale = '#efe2bd', gold = '#f3b62e';
    o.add(cliff(i, 2.9, 0.92, 38), stone, { rock: 1 }).add(rod(3.5, 3.7, 0.35, 28), pale, { at: [0, 3.05, -0.4] });
    o.add(tube([[-1.65, 0, 0], [-1.65, 2.1, 0], [-1.45, 3.1, 0], [-0.8, 3.85, 0], [0, 4.1, 0], [0.8, 3.85, 0], [1.45, 3.1, 0], [1.65, 2.1, 0], [1.65, 0, 0]], 0.36, 26, 8), gold, { at: [0, 3.2, -1.0] });
    for (const x of [-1.65, 1.65]) o.add(box(1.05, 0.55, 1.05), pale, { at: [x, 3.45, -1.0] });
    [[-3.3, 0.4, 2.2], [-2.6, 1.7, 1.5], [3.1, 0.7, 2.4], [2.5, 1.9, 1.1], [-3.4, -1.4, 1.8], [3.4, -1.2, 1.4]].forEach(([x, z, h]) => o.add(rod(0.24, 0.28, h, 10), pale, { at: [x, 3.2 + h / 2, z] }).add(box(0.72, 0.2, 0.72), h > 1.45 ? gold : pale, { at: [x, 3.25 + h, z] }));
    o.add(cone(1.15, 1.6, 4), stone, { at: [3.4, 3.7, -2.7], turn: [0, 0.5, 0] }).add(cone(0.36, 0.5, 4), gold, { at: [3.4, 4.28, -2.7], turn: [0, 0.5, 0] });
    o.add(rod(0.62, 0.62, 0.12, 20), '#fff0a8', { at: [0, 5.6, -1.0], turn: [Math.PI / 2, 0, 0], lamp: 0.9 });
  },
  hollow(o, i) {
    const rock = (p, up) => (up > 0.7 ? '#4b3f63' : '#584a74'), dark = '#3d2f52', glow = '#b45cff';
    o.add(cliff(i, 0.75, 0.94), rock, { rock: 1 }).add(shell(5, 24, (l, a, j) => { const f = Math.max(0, Math.cos(a)); return [[4.0, 3.9, 3.5, 2.7, 1.5][l] * (1 - 0.32 * f) * (1 + (hash((j >> 1) * 3 + (l > 2 ? 5 : 0)) - 0.5) * 0.2), [0, 1.5, 2.9, 3.7, 4.2][l] + (l > 1 && l < 4 ? (hash(j >> 1) - 0.5) * 0.7 : 0)]; }), rock, { at: [0, 0.5, -0.7], rock: 1 });
    // the mouth of the cave: a black half round, a rim of stones, violet light on its floor
    const mouth = new THREE.CircleGeometry(1.85, 18, 0, Math.PI); o.add(mouth, '#3a1466', { at: [0, 0.72, 2.3], lamp: 1, size: [1, 1.42, 1] });
    for (let k = 0; k <= 8; k++) { const a = Math.PI * k / 8; o.add(box(0.66, 0.78, 0.8), k % 2 ? '#8f82a8' : '#a79bbd', { at: [Math.cos(a) * 1.98, 0.75 + Math.sin(a) * 2.72, 2.2], turn: [0, 0, a] }); }
    o.add(new THREE.CircleGeometry(1.35, 16).rotateX(-Math.PI / 2), glow, { at: [0, 0.82, 2.6], size: [1.3, 1, 0.75], lamp: 1 }).add(new THREE.CircleGeometry(1.2, 14, 0, Math.PI), '#8a35e0', { at: [0, 0.74, 2.33], size: [1.25, 1.35, 1], lamp: 1 }).add(new THREE.CircleGeometry(0.75, 14, 0, Math.PI), '#e9b0ff', { at: [0, 0.76, 2.36], size: [1.15, 1.4, 1], lamp: 1 });
    for (const [x, z, h, w] of [[1.0, -2.0, 6.0, 1.8], [2.7, -1.0, 4.7, 1.4]]) o.add(peak(w, h, { n: 9, levels: 5, bite: 0.25, seed: x + 4, bend: 1 }), rock, { at: [x, 0.6, z], rock: 1 });
    o.add(tube([[-1.7, 3.6, 0.6], [-2.1, 4.9, 0.9], [-1.5, 6.0, 0.8], [-2.3, 7.0, 0.7]], 0.2, 10, 6), dark); for (const [x, y, z0, k] of [[-1.15, 1.5, 2.75, -0.12], [-0.5, 2.65, 2.8, 0.1], [0.35, 2.45, 2.85, -0.1], [1.05, 1.95, 2.8, 0.12]]) o.add(tube([[x * 1.25, 3.55, z0 - 0.35], [x * 1.12 + k, lerp(3.55, y, 0.35), z0], [x * 1.04 - k, lerp(3.55, y, 0.7), z0 + 0.12], [x, y, z0]], 0.12, 8, 5), dark).add(cone(0.12, 0.4, 5), dark, { at: [x, y - 0.16, z0], turn: [Math.PI, 0, 0] }); /* roots hang before the light */ for (const l of [[[-2.0, 5.1, 0.9], [-3.1, 5.5, 1.0], [-3.7, 6.3, 0.9]], [[-1.55, 6.0, 0.8], [-0.6, 6.4, 0.8], [-0.3, 7.2, 0.7]], [[-2.2, 6.7, 0.7], [-3.0, 7.0, 0.8], [-3.1, 7.6, 0.7]]]) o.add(tube(l, 0.1, 6, 5), dark);
    for (const [x, z, s] of [[-2.7, 2.3, 0.62], [2.6, 2.5, 0.7], [-1.6, 3.35, 0.45], [1.9, 3.4, 0.5], [3.5, 1.2, 0.55], [-3.6, 0.9, 0.5]]) o.add(ball(s, 1), '#b98bea', { at: [x, 0.8, z], size: [2.1, 0.42, 1], soft: true, lamp: 0.55 });
    for (const [x, z, h, t] of [[-3.1, 1.5, 2.3, 0.2], [3.2, 1.7, 1.9, -0.25]]) { o.add(rod(0.07, 0.17, h, 5), dark, { at: [x, 0.8 + h / 2, z], turn: [0, 0, t] }); for (const s of [-1, 1]) o.add(rod(0.03, 0.08, 1.1, 4), dark, { at: [x - t * 1.6 + s * 0.36, 0.7 + h, z], turn: [0, 0, -s * 0.9] }); }
    for (const [x, z] of [[-1.9, 3.0], [2.5, 3.1]]) o.add(box(0.42, 0.7, 0.14), '#a79bbd', { at: [x, 1.1, z], turn: [0, 0.2, 0.08] });
    o.add(rod(0.05, 0.06, 1.1, 5), dark, { at: [1.1, 1.3, 3.5] }).add(ball(0.2, 0), '#ffd36b', { at: [1.1, 1.95, 3.5], lamp: 1 });
  },
  fair(o, i) {
    const red = '#e2322f', white = '#fff6e6', gold = '#f3b62e';
    o.add(cliff(i, 1.5), (p, up) => (up > 0.7 ? '#7cc83f' : '#a08b72'), { rock: 1 });
    const strip = (n) => (p, c = [0, 0]) => (Math.floor((Math.atan2(p.x - c[0], p.z - c[1]) / Math.PI + 1) * n / 2 + 0.01) % 2 ? red : white), T = [1.55, 0.2];
    o.add(rod(1.75, 1.75, 1.35, 16, true), (p) => strip(16)(p, T), { at: [T[0], 2.15, T[1]] }).add(new THREE.ConeGeometry(2.15, 2.1, 16, 1, false), (p) => strip(16)(p, T), { at: [T[0], 3.85, T[1]] }).add(rod(0.05, 0.05, 0.9, 5), gold, { at: [T[0], 5.2, T[1]] }).add(box(0.62, 0.32, 0.05), gold, { at: [T[0] + 0.33, 5.45, T[1]] }).add(new THREE.CircleGeometry(0.55, 12, 0, Math.PI), '#7a1c2c', { at: [T[0], 1.5, T[1] + 1.8], size: [1, 1.7, 1] });
    for (const [x, z, s, a] of [[2.9, 2.5, 0.42, gold], [-0.4, 3.1, 0.4, '#3aa0e0']]) o.add(rod(1.1, 1.1, 0.9, 10), white, { at: [x, 1.9, z], size: s * 1.4 }).add(cone(1.5, 1.2, 10), a, { at: [x, 2.65, z], size: s * 1.4 });
    for (const s of [-1, 1]) o.add(tube([[-1.9 + s * 1.05, 1.5, -0.4], [-1.9, 4.05, -0.4]], 0.09, 1, 5), gold).add(tube([[-1.9 + s * 1.05, 1.5, 0.35], [-1.9, 4.05, 0.35]], 0.09, 1, 5), gold);
    for (let k = 0; k < 9; k++) o.add(ball(0.13, 0), k % 2 ? '#ffe27a' : '#ff8fc0', { at: [-3 + k * 0.62, 2.05 - Math.sin(k / 8 * Math.PI) * 0.18, 2.95 - Math.abs(k - 4) * 0.2], lamp: 1 }).add(rod(0.035, 0.035, 1, 4), '#7a5636', { at: [-3 + k * 0.62, 1.5 - Math.sin(k / 8 * Math.PI) * 0.18, 2.95 - Math.abs(k - 4) * 0.2] });
    const w = new Pile(); w.add(new THREE.TorusGeometry(1.95, 0.11, 6, 26), gold).add(new THREE.TorusGeometry(1.35, 0.06, 5, 22), gold); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; w.add(box(0.07, 1.95, 0.07), gold, { at: [Math.sin(a) * 0.97, Math.cos(a) * 0.97, 0], turn: [0, 0, -a] }).add(ball(0.33, 1), k % 2 ? red : '#3aa0e0', { at: [Math.sin(a) * 1.95, Math.cos(a) * 1.95, 0], soft: true }); } w.add(ball(0.3, 1), red, { soft: true });
    return { pile: w, at: [-1.9, 4.05, 0], turns: 0.16 };
  },
  neon(o, i) {
    const glass = ['#4fd4e6', '#63e0ea', '#3bb9dc'], pink = '#ff6fae';
    o.add(cliff(i, 1.15), (p, up) => (up > 0.7 ? '#5b6484' : '#7f7c8c'), { rock: 1 }).add(rod(3.5, 3.6, 0.25, 26), '#47507a', { at: [0, 1.2, -0.3] });
    [[0.1, -1.2, 5.0, 1.15], [-1.35, -0.5, 3.4, 1.0], [1.5, -0.4, 3.9, 1.05], [0.35, 0.55, 2.4, 0.95], [-1.0, 1.0, 1.7, 0.85], [1.65, 1.15, 1.5, 0.8], [-2.45, 0.3, 1.9, 0.75], [2.6, -1.2, 2.2, 0.8]].forEach(([x, z, h, w], k) => {
      o.add(box(w, h, w), glass[k % 3], { at: [x, 1.3 + h / 2, z], lamp: 0.16 }).add(box(w * 1.12, 0.17, w * 1.12), pink, { at: [x, 1.38 + h, z], lamp: 0.7 });
      for (let y = 0.45; y < h - 0.2; y += 0.52) o.add(box(w * 1.03, 0.13, w * 1.03), k % 2 ? '#e8ffff' : '#fff3b8', { at: [x, 1.3 + y, z], lamp: 0.95 });
    });
    o.add(rod(0.05, 0.05, 1.1, 4), pink, { at: [0.1, 7.0, -1.2], lamp: 1 });
    // the track runs round the towers and leans in the bends
    const ring = Array.from({ length: 14 }, (_, k) => { const a = k / 14 * Math.PI * 2; return [Math.sin(a) * 3.75, 1.75 + Math.max(0, Math.cos(a + 0.6)) * 0.55, Math.cos(a) * 3.35 - 0.1]; });
    o.add(tube(ring, 0.24, 44, 6, true), '#dfe6f4').add(tube(ring.map(([x, y, z]) => [x * 0.985, y + 0.21, z * 0.985]), 0.09, 44, 4, true), '#ff4fa0', { lamp: 1 });
    ring.forEach(([x, y, z], k) => k % 2 && o.add(box(0.16, y - 1, 0.16), '#aeb7cf', { at: [x, (y + 1) / 2, z] }));
  },
  gale(o, i) {
    const h = (y) => (p, up) => (p.y > y + Math.sin(p.x * 3 + p.z * 2) * 0.55 ? '#ffffff' : up > 0.75 && p.y < 1.4 ? '#9aa37c' : '#8d8a94');
    o.add(cliff(i, 1.1), h(99), { rock: 1 }).add(peak(3.0, 6.3, { bite: 0.3, bend: 1.05, seed: 5.1 }), h(4.1), { at: [1.5, 0.8, -1.7], rock: 1 }).add(peak(2.1, 4.7, { bite: 0.3, bend: 1.05, seed: 1.4, n: 16, levels: 7 }), h(3.7), { at: [-2.6, 0.8, -2.0], rock: 1 });
    const L = [-2.6, 2.1]; for (let k = 0; k < 5; k++) o.add(rod(0.52 - k * 0.055, 0.57 - k * 0.055, 0.62, 12), k % 2 ? '#e2322f' : '#fff6e6', { at: [L[0], 1.4 + k * 0.62, L[1]] }); o.add(rod(0.45, 0.45, 0.14, 12), '#33405e', { at: [L[0], 4.2, L[1]] }).add(rod(0.24, 0.24, 0.46, 10), '#ffe27a', { at: [L[0], 4.45, L[1]], lamp: 1 }).add(cone(0.44, 0.56, 12), '#e2322f', { at: [L[0], 4.95, L[1]] });
    for (const [x, z, h] of [[2.9, 1.7, 0.75], [3.6, 0.9, 0.5], [-1.0, 1.0, 0.5]]) o.add(cone(h * 0.8, h * 1.5, 5), '#8d8a94', { at: [x, 1 + h * 0.6, z], turn: [0, x, 0.1], rock: 1 });
  },
  crown(o, i) {
    const stone = (p, up) => (up > 0.7 ? '#ecd59c' : hash(Math.round(p.y * 2.4) * 7 + Math.round(Math.atan2(p.x, p.z) * 5)) > 0.62 ? '#c9ad7a' : '#dcc291'), gold = '#f3b62e', trim = '#e7a51f';
    o.add(rod(3.55, 3.95, 3.3, 26), stone, { at: [0, 0, 0], rock: 2 }).add(rod(3.2, 3.2, 1.0, 26), stone, { at: [0, 2.1, 0], rock: 2 }).add(rod(3.36, 3.36, 0.2, 26), trim, { at: [0, 2.65, 0] });
    o.add(rod(1.4, 1.6, 4.6, 18), stone, { at: [0, 4.9, -0.2], rock: 2 }).add(rod(1.62, 1.62, 0.22, 18), trim, { at: [0, 6.5, -0.2] }).add(rod(1.95, 1.35, 0.85, 20, true), gold, { at: [0, 7.6, -0.2] }).add(rod(2.05, 2.05, 0.2, 20), gold, { at: [0, 8.05, -0.2] }).add(rod(1.72, 1.72, 0.22, 20), '#ff8a1c', { at: [0, 8.09, -0.2], lamp: 1 });
    for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3 + Math.PI / 6, x = Math.sin(a) * 2.45, z = Math.cos(a) * 2.45, h = k === 2 || k === 3 ? 3.2 : 2.5; o.add(rod(0.5, 0.55, h, 10), stone, { at: [x, 2.6 + h / 2, z], rock: 2 }).add(rod(0.6, 0.6, 0.14, 10), trim, { at: [x, 2.62 + h, z] }).add(cone(0.62, 1.55, 10), gold, { at: [x, 3.45 + h, z] }).add(box(0.16, 0.34, 0.03), '#ffd36b', { at: [x * 1.19, 2.3 + h * 0.8, z * 1.19], turn: [0, a, 0], lamp: 1 }); }
    o.add(box(1.7, 1.9, 0.5), stone, { at: [0, 1.0, 3.5] }).add(new THREE.CircleGeometry(0.58, 14, 0, Math.PI), '#4a2a18', { at: [0, 0.8, 3.77], size: [1, 1.6, 1] }).add(new THREE.TorusGeometry(0.62, 0.1, 5, 14, Math.PI), gold, { at: [0, 0.8, 3.77], size: [1, 1.55, 1] }).add(box(1.24, 0.75, 0.04), '#4a2a18', { at: [0, 0.45, 3.77] });
    o.add(rod(2.0, 2.3, 0.7, 18), stone, { at: [0, 0, 4.3], size: [1, 1, 0.75] });
  },
};
function ship() { // it lies before the Crown and rocks a little
  const o = new Pile(), wood = '#9a6536', g = box(2.6, 0.8, 1.05), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const e = Math.abs(P.getX(i)) > 1.2; if (P.getY(i) < 0) P.setXYZ(i, P.getX(i) * 0.72, P.getY(i), P.getZ(i) * 0.5); else if (e) P.setXYZ(i, P.getX(i) * 1.08, P.getY(i) + 0.22, P.getZ(i) * 0.62); }
  o.add(g, wood, { at: [0, 0.35, 0] }).add(box(0.75, 0.42, 0.85), '#b47a44', { at: [1.0, 0.98, 0] }); for (const [x, h, w] of [[-0.75, 1.9, 0.95], [0.3, 2.4, 1.1]]) { o.add(rod(0.045, 0.06, h, 5), '#6a4424', { at: [x, 0.7 + h / 2, 0] }); const s = new THREE.PlaneGeometry(w, h * 0.62, 3, 3), Q = s.attributes.position; for (let i = 0; i < Q.count; i++) Q.setZ(i, 0.26 * Math.cos(Q.getX(i) / w * 3) * Math.cos(Q.getY(i) / h * 3)); const back = s.clone(), I = back.index; for (let i = 0; i < I.count; i += 3) { const a = I.getX(i); I.setX(i, I.getX(i + 1)); I.setX(i + 1, a); } for (const [s_, z] of [[s, 0.1], [back, 0.06]]) o.add(s_, (p) => (Math.abs(p.y - (0.72 + h * 0.55)) < 0.16 ? '#f3b62e' : '#fff8ea'), { at: [x, 0.72 + h * 0.58, z] }); }
  return o;
}

// ------------------------------------------------------------ the drawn look
const N2 = `float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float ss(float a, float b, float x){ float t = clamp((x - a) / (b - a), 0., 1.); return t*t*(3.-2.*t); }`; // also from high to low
const SUN = V(-0.80, 0.50, 0.42).normalize(), AREA = [92, 3, -2]; // where the light comes from; the piece of sea that knows its coasts: width, middle

// Fields of the sea: how far the nearest coast is, and whose it is.
function coasts(at) {
  const S = 320, D = new Uint16Array(S * S * 2), half = THREE.DataUtils.toHalfFloat, t = new THREE.DataTexture(D, S, S, THREE.RGFormat, THREE.HalfFloatType); // half floats: with bytes the line of foam gets steps on some graphics chips
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const X = (x / (S - 1) - 0.5) * AREA[0] + AREA[1], Z = (y / (S - 1) - 0.5) * AREA[0] + AREA[2]; let d = 99, w = 0; ALL.forEach((l, i) => { const a = X - at[i][0], b = Z - at[i][1], e = Math.hypot(a, b) - shore(i, Math.atan2(a, b)); if (e < d) { d = e; w = i; } }); const o = (y * S + x) * 2; D[o] = half(clamp((d + 6) / 18, 0, 1)); D[o + 1] = half(w); }
  t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
// Clouds, painted once: many heads run together into one shape. One line of ink round it, white where the sun is, lavender below, a few open arcs, long thin wisps at the foot.
function clouds() {
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 1024; c.height = 512; let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, disc = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }, wisp = (x, y, w, h) => { g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * 0.3, y - h, x, y - h * 0.8); g.quadraticCurveTo(x + w * 0.4, y - h, x + w, y); g.quadraticCurveTo(x, y + h * 0.7, x - w, y); g.fill(); };
  const heap = (cx, base, w, h, rows, x0, x1) => { g.save(); g.beginPath(); g.rect(x0, base - h - 60, x1 - x0, h + 74); g.clip(); const P = [];
    for (let l = 0; l < rows; l++) { const t = l / Math.max(1, rows - 1), half = w * (1 - t) ** 0.75 * 0.72 + w * 0.1, r = Math.max(w * lerp(0.27, 0.24, t), h / rows * 0.66), n = Math.max(2, Math.round(half * 2 / (r * 0.95))); for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) * 2 - 1 : 0; P.push([cx + u * half + (rnd() - 0.5) * r * 0.7 + w * 0.1 * Math.sin(t * 5), base - r * 0.55 - t * (h - r * 1.7) + (rnd() - 0.4) * r * 0.5, r * (0.86 + rnd() * 0.42) * (1 - Math.abs(u) * 0.2)]); } }
    const W = [[cx - w * 0.5, base, w * 0.62, 11], [cx + w * 0.52, base - 3, w * 0.6, 12], [cx + w * 0.1, base + 5, w * 0.7, 8]];
    g.fillStyle = '#3b4674'; for (const [x, y, r] of P) disc(x, y, r + 2.4); for (const q of W) wisp(q[0], q[1] + 1, q[2] + 5, q[3] + 3.4); g.fillStyle = '#a5aede'; for (const [x, y, r] of P) disc(x, y, r); for (const q of W) wisp(...q);
    g.globalCompositeOperation = 'source-atop'; g.fillStyle = '#d3daf6'; for (const [x, y, r] of P) disc(x - r * 0.16, y - r * 0.2, r * 0.97); g.fillStyle = '#fffdf6'; for (const [x, y, r] of P) if (y < base - h * 0.2) disc(x - r * 0.3, y - r * 0.36, r * 0.9); const l = g.createLinearGradient(0, base - h * 0.5, 0, base); l.addColorStop(0, '#b9c2ec00'); l.addColorStop(1, '#aab4e4a0'); g.fillStyle = l; g.fillRect(x0, base - h, x1 - x0, h + 20);
    g.restore(); };
  heap(290, 494, 250, 440, 4, 0, 584); heap(804, 240, 190, 170, 3, 588, 1024); heap(804, 494, 200, 96, 2, 588, 1024); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; return t;
}

export async function createRealm({ canvas, renderer, tier = 'middle', calm = false, margins: rim, signs = {} } = {}) {
  const weak = tier === 'weak', own = !renderer; renderer ??= new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); canvas = renderer.domElement;
  const was = { tone: renderer.toneMapping, clear: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear, on: renderer.shadowMap.enabled, each: renderer.shadowMap.autoUpdate, type: renderer.shadowMap.type };
  renderer.toneMapping = THREE.NoToneMapping; renderer.autoClear = true; renderer.shadowMap.enabled = !weak; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = !weak;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 2, 0.8, 1600), trash = [], keep = (x) => { trash.push(x); return x; };
  const sun = new THREE.DirectionalLight('#fff', Math.PI); sun.position.copy(SUN).multiplyScalar(60).add(V(2, 0, -2)); sun.target.position.set(2, 0, -2); scene.add(sun, sun.target);
  if (!weak) { sun.castShadow = true; sun.shadow.mapSize.setScalar(tier === 'strong' ? 2048 : 1536); Object.assign(sun.shadow.camera, { left: -37, right: 37, top: 36, bottom: -36, near: 10, far: 120 }); sun.shadow.normalBias = 0.06; sun.shadow.bias = -0.0008; }
  const time = { value: 0 }, night = { value: 0 }, NIGHT = 'vec3(.20, .24, .62)', /* evening comes when a land is warned, night when it sinks, then morning */ reach = { value: 60 }, wide = { value: 0.002 }, SHADE = `vec3 drawn(vec3 c, float lit){ vec3 dusk = c * vec3(.36, .34, .64) + vec3(.004, .005, .026), day = c * vec3(1.20, 1.04, .80); return mix(dusk, day, ss(.13, .19, lit)) + c * vec3(.16, .13, .06) * ss(.80, .84, lit); }`;

  // ---- one land: its body and its line of ink
  function body(pile, box_, extra = {}) {
    const g = keep(pile.geometry()), lit = { value: 1 }, m = keep(new THREE.MeshLambertMaterial({ vertexColors: true })), line = keep(new THREE.MeshBasicMaterial({ color: '#1a1426', side: THREE.BackSide }));
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { uLit: lit, uTime: time, uReach: reach, uNight: night });
      s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec2 kind; varying vec2 vKind; varying vec3 vAt, vN_;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvKind = kind; vAt = (modelMatrix * vec4(transformed, 1.)).xyz; vN_ = mat3(modelMatrix) * objectNormal;');
      s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec2 vKind; varying vec3 vAt, vN_; uniform float uLit, uTime, uReach, uNight; ${N2}\n${SHADE}\nvoid main() {`).replace('#include <color_fragment>', '#include <color_fragment>\nvec3 paint = diffuseColor.rgb; diffuseColor.rgb = vec3(1.);')
        .replace('#include <opaque_fragment>', `float lit = reflectedLight.directDiffuse.r; vec3 nn = normalize(vN_ + 1e-5);
          if (vKind.y > 2.5) { // leaves: small arcs
            vec2 q = vec2(vAt.x + vAt.z * .6, vAt.y * 1.15 + vAt.z * .5) * 2.3; float row = floor(q.y); q.x += row * .5 + h2(vec2(row)) * .3; vec2 f = fract(q) - vec2(.5, .15); float e = fwidth(q.x), a = abs(length(f) - .42); paint = mix(paint, paint * .45, (1. - ss(.02, .05 + e, a)) * step(0., f.y) * step(.45, h2(floor(q))) * ss(.35, .12, e)); }
          else if (vKind.y > 1.5) { // a brick here and there
            vec2 q = vec2(atan(nn.x, nn.z) * 3.2 + vAt.x * .3, vAt.y * 2.6); float row = floor(q.y); q.x += row * .5; vec2 f = fract(q); float e = fwidth(q.y), k = step(.60, h2(floor(q))), l = max(step(f.y, .10 + e * .5), step(f.x, .07 + e * .4)); paint = mix(paint, paint * .55, l * k * step(abs(nn.y), .5) * ss(.6, .2, e)); }
          else if (vKind.y > .02) { // strokes that run down the rock
            vec2 q = vec2(dot(vAt.xz, normalize(vec2(-nn.z, nn.x) + 1e-4)), vAt.y); float steep = step(nn.y, .72); paint *= mix(1., .90 + .15 * step(.5, n2(q * vec2(.28, .14) + 4.)), vKind.y);
            for (int i = 0; i < 1; i++) { float z = .85; float col = floor(q.x * z), k = h2(vec2(col, float(i) + 3.)), y = q.y * (.26) + k * 9., b = floor(y), h = h2(vec2(col, b)), t = y - b, w = (.10 + .10 * h) * t * (1. - t) * 4. * (.4 + t), x = abs(fract(q.x * z) - .5 + (h - .5) * .5 + .12 * sin(t * 5. + h * 20.)), e = fwidth(q.x) * z; paint = mix(paint, paint * vec3(.30, .28, .36), (1. - ss(w, w + e * 1.3 + .02, x)) * step(.02, w) * step(.58, h) * vKind.y * steep * ss(.55, .2, e)); } }
          paint *= 1. - .34 * ss(.42, .28, vAt.y) * step(vAt.y, .42); // wet at the foot
          outgoingLight = mix(drawn(paint, lit), paint * mix(.16, 1.04, uLit), vKind.x); outgoingLight = mix(outgoingLight, vec3(.52, .74, .92), ss(uReach, uReach * 2.6, length(vViewPosition)) * .3); outgoingLight *= mix(vec3(1.), ${NIGHT}, uNight * (1. - vKind.x));\n#include <opaque_fragment>`);
    }; m.customProgramCacheKey = () => 'realm';
    line.onBeforeCompile = (s) => { s.uniforms.uWide = wide; s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec3 soft; uniform float uWide;\nvoid main() {').replace('#include <project_vertex>', 'vec4 away = modelViewMatrix * vec4(transformed, 1.); transformed += soft * uWide * min(-away.z, 60.);\n#include <project_vertex>'); }; line.customProgramCacheKey = () => 'realm ink';
    const o = new THREE.Mesh(g, m), i = new THREE.Mesh(g, line); o.castShadow = o.receiveShadow = !weak; box_.add(o, i); return Object.assign({ o, lit, m }, extra);
  }
  const places = ALL.map((l, i) => {
    const root = new THREE.Group(), pile = new Pile(), more = MAKE[l.id](pile, i); root.position.set(l.at[0], 0, l.at[1]); root.scale.setScalar(BIG); scene.add(root); const p = { ...l, i, root, ...body(pile, root), state: 'dry', low: 0 };
    if (more) { const w = new THREE.Group(); w.position.set(...more.at); root.add(w); const b = body(more.pile, w); b.m.dispose(); b.o.material = p.m; p.wheel = w; p.turns = more.turns; }
    return p;
  }), of = (id) => { if (id === 'storm') id = 'gale'; return places.find((p) => p.id === id); };
  const boat = new THREE.Group(); body(ship(), boat); boat.position.set(-9, 0, 11); boat.rotation.y = 0.35; boat.scale.setScalar(1.15); scene.add(boat);

  // ---- the sea
  const coast = { value: coasts(ALL.map((l) => l.at)) }, foam = { value: places.map(() => new THREE.Vector4(0, 1, 1, 0)) }, cast = { value: places.map((p) => new THREE.Vector4(p.at[0], p.at[1], p.r * 0.62, p.high)) }; // foam: how far in the line of foam lies, how broad, how strong
  const water = keep(new THREE.MeshLambertMaterial({ color: '#fff' })); if (weak) water.defines = { FLAT_SHADE: 1 };
  water.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uTime: time, uReach: reach, uNight: night, tCoast: coast, uFoam: foam, uCast: cast }); s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uTime, uReach, uNight; uniform highp sampler2D tCoast; uniform vec4 uFoam[8], uCast[8]; ${N2}\nvoid main() {`).replace('#include <opaque_fragment>', `
      vec2 p = vAt.xz, u = (p - vec2(${AREA[1].toFixed(1)}, ${AREA[2].toFixed(1)})) / ${AREA[0].toFixed(1)} + .5; float far = length(vViewPosition), inside = step(max(abs(u.x - .5), abs(u.y - .5)), .499), d = inside > .5 ? texture2D(tCoast, u).r * 18. - 6. : 12.; int who = int(texelFetch(tCoast, ivec2(clamp(u, 0., .999) * 320.), 0).g + .5); vec4 F = uFoam[who]; float t = uTime;
      float lit = reflectedLight.directDiffuse.r / .48;
      #ifdef FLAT_SHADE
        for (int i = 0; i < 8; i++) { vec2 q = p - uCast[i].xy, way = normalize(vec2(.80, -.42)); float k = clamp(dot(q, way), 0., uCast[i].w * 1.7); lit = min(lit, step(uCast[i].z * (1. - .6 * k / (uCast[i].w * 1.7 + .01)), length(q - way * k)) + step(uCast[i].w, .1)); }
      #endif
      float w = n2(p * .16 + vec2(t * .02, 0.)) * .6 + n2(p * .42 - vec2(0., t * .03)) * .4; // broad patches, three flat tones
      vec3 deep = vec3(.006, .085, .36), mid = vec3(.008, .26, .46), pale = vec3(.05, .58, .60); float k = d + (w - .5) * 4.;
      vec3 c = mix(deep, mid, max(ss(8.6, 8.0, k), ss(.60, .63, w) * .8 * ss(uReach * 2.2, uReach * .7, far))); c = mix(c, pale, ss(3.6, 3.2, k)); c = mix(c, vec3(.18, .78, .72), ss(1.3, 1.0, k));
      c = mix(c * vec3(.20, .30, .56), c, ss(.3, .5, lit)); // the long shadows of the lands
      // strokes of white and of ink on the waves: they lie across, drift slowly and get fewer far away
      vec2 s = vec2(p.x * .42 + n2(p * .3) * 1.4, p.y * 1.5 + sin(p.x * .7 + t * .22) * .28 - t * .05); float r = n2(s), r2 = n2(s * 1.0 + 31.), thin = .035 + min(fwidth(s.y) * .5, .2), calm_ = ss(.34, .12, fwidth(s.y)) * ss(uReach * 1.9, uReach * .8, far);
      c = mix(c, vec3(.82, .97, 1.), (1. - ss(0., thin, abs(r - .5))) * ss(.52, .62, n2(p * .17 + 9.) * .55 + n2(vec2(p.x * .8 + p.y * .6, p.y * .8 - p.x * .6) * .29 + 3.) * .45) * calm_ * .8); c = mix(c, c * .42, (1. - ss(0., thin, abs(r2 - .5))) * ss(.54, .64, n2(p * .15 + 40.) * .55 + n2(vec2(p.x * .8 - p.y * .6, p.y * .8 + p.x * .6) * .26 + 17.) * .45) * calm_ * .8);
      // foam: one full line at the coast and a broken one before it
      float e = d - F.x + (n2(p * 1.5 + t * .12) - .5) * .5, line = ss(.34 * F.y, .24 * F.y, abs(e - .12)) * (F.y > 2. ? ss(1.7, 1.1, d) : 1.), out_ = (1. - ss(.05, .09 + fwidth(e), abs(e - .85 * F.y - .12 * sin(t * .5)))) * step(.42, n2(p * .9 + 5.)); c = mix(c, vec3(.96, 1., 1.), clamp(line + out_, 0., 1.) * F.z);
      c = mix(c, vec3(.55, .93, .92), F.w * ss(1.2, -1.5, e) * step(.48, n2(p * 1.1 + vec2(t * .3, -t * .2)))); // where a land goes down the water is white and restless
      // the way of the sun over the sea
      vec3 v = normalize(vAt - cameraPosition); float a = atan(v.x, -v.z) + .60; c = mix(c, vec3(1., .80, .34), ss(.13, .0, abs(a)) * ss(.46, .58, mix(n2(vec2(p.x * .3, p.y * 1.3 - t * .1)), .56, ss(.15, .5, fwidth(p.y) * 1.3))) * ss(uReach * 1.1, uReach * 2., far) * .9);
      // far away the sea gets paler in three steps with a wavy edge
      float z = log2(max(far / uReach, .01)) + (n2(vec2(a * 26., log2(far) * 5.)) - .5) * .22, soft_ = fwidth(z) + .004, dry_ = ss(3.2, 3.6, k); /* shallows and foam stay in sight */ c = mix(c, vec3(.010, .20, .46), ss(.50, .50 + soft_, z) * ss(.25, .7, z) * dry_); c = mix(c, vec3(.035, .34, .62), ss(.98, .98 + soft_, z) * dry_); c = mix(c, vec3(.12, .52, .78), ss(1.65, 1.65 + soft_, z));
      float g = abs(a) * mix(9., 13., ss(.5, 3., z)); c = mix(c, vec3(1., .80, .42), step(g + (n2(vec2(a * 10., log2(far) * 34.)) - .5) * 1.5, .62) * ss(.45, .55, z)); outgoingLight = c * mix(vec3(1.), ${NIGHT}, uNight);\n#include <opaque_fragment>`);
  }; water.customProgramCacheKey = () => `realm sea ${weak}`;
  const sea = new THREE.Mesh(keep(new THREE.CircleGeometry(1500, 64).rotateX(-Math.PI / 2)), water); sea.receiveShadow = !weak; scene.add(sea);

  // ---- the sky, and three clouds that stand in it
  const sky = new THREE.Mesh(keep(new THREE.SphereGeometry(330, 24, 14)), keep(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { uNight: night }, vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 p; uniform float uNight; ${N2} void main() { vec3 d = normalize(p); float h = d.y, a = atan(d.x, -d.z), s = ss(.80, .1, abs(a + .455)); vec3 c = mix(vec3(.46, .80, .95), vec3(.012, .10, .56), ss(-.01, .14, h)); c = mix(c, vec3(.004, .03, .30), ss(.13, .5, h));
      c = mix(c, vec3(.62, .30, .62), s * ss(.30, .08, h) * .7); c = mix(c, vec3(1., .72, .30), s * ss(.13, .0, h)); float o = distance(vec2(a, h), vec2(-.455, .052)); c = mix(c, vec3(1., .90, .55), ss(.16, .05, o) * .7); c = mix(c, vec3(1., .985, .88), ss(.053, .050, o));
      float m1 = .058 * (1. - abs(a - .40) * 13.), m2 = .040 * (1. - abs(a - .485) * 15.), m = max(m1, m2), sun_ = m1 > m2 ? step(a, .40 + .012 * sin(h * 400.)) : step(a, .485); c = mix(c, mix(mix(vec3(.40, .52, .80), vec3(.55, .68, .90), sun_), mix(vec3(.72, .80, .97), vec3(.97, .98, 1.), sun_), step(m * .45, h + .004 * sin(a * 260.))), step(h, m) * step(.001, m)); gl_FragColor = vec4(c * mix(vec3(1.), ${NIGHT}, uNight), 1.);\n#include <colorspace_fragment>\n }` }))); sky.renderOrder = -3; const vault = new THREE.Group(); vault.add(sky); scene.add(vault); // goes with the eye, so that the horizon stays where it is
  const heads = keep(clouds()), veil = keep(new THREE.MeshBasicMaterial({ map: heads, transparent: true, depthWrite: false })), cloud = (a, y, w, h, u0, v0, u1, v1) => { const g = keep(new THREE.PlaneGeometry(w, h)), U = g.attributes.uv; for (let i = 0; i < 4; i++) U.setXY(i, lerp(u0, u1, U.getX(i)), lerp(v0, v1, U.getY(i))); const m = new THREE.Mesh(g, veil); m.position.set(Math.sin(a) * 270, y + h / 2, -Math.cos(a) * 270); m.lookAt(0, y + h / 2, 0); m.renderOrder = -2; vault.add(m); return m; };
  const drift = [cloud(0.17, -0.8, 100, 72, 0, 0.02, 0.57, 1), cloud(-0.98, 2, 120, 44, 0.57, 0.53, 1, 0.98), cloud(0.80, 26, 120, 30, 0.57, 0.02, 1, 0.3), cloud(-0.36, 20, 76, 15, 0.57, 0.02, 1, 0.3)];

  // ---- flames: the great fire on the castle, and one small one for every spark
  const MAXF = 60, fg = keep(new THREE.InstancedBufferGeometry()); { const q = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0); fg.index = q.index; fg.setAttribute('position', q.attributes.position); fg.setAttribute('uv', q.attributes.uv); } const fAt = new THREE.InstancedBufferAttribute(new Float32Array(MAXF * 4), 4); fg.setAttribute('at', fAt); fg.instanceCount = 1;
  const fires = new THREE.Mesh(fg, keep(new THREE.ShaderMaterial({ transparent: true, uniforms: { uTime: time }, vertexShader: 'attribute vec4 at; varying vec2 vU; varying float vS, vBig; void main() { vU = uv; vBig = at.w; vS = at.x * 3.1 + at.z; vec4 v = viewMatrix * vec4(at.xyz, 1.); v.xy += position.xy * vec2(at.w * .95, at.w); gl_Position = projectionMatrix * v; }',
    fragmentShader: `varying vec2 vU; varying float vS, vBig; uniform float uTime; ${N2} float torch(vec2 q, float t, float s) { float f = 0.; for (int i = 0; i < 3; i++) { float k = float(i), c = (k - 1.) * .40, h = (i == 1 ? 1. : i == 0 ? .66 : .54) * mix(1., .97 + .03 * sin(t * 1.3 + k * 2.), 1.), y = q.y / (h * s), w = (i == 1 ? .52 : .40) * mix(1., s, .75) * pow(max(0., 1. - y), .85) * (.66 + 1.15 * y), x = q.x - c * mix(.7, 1., s) - (.16 * sin(t + k * 2.1 - y * 2.2) + (k - 1.) * .05) * y; f = max(f, step(abs(x), w) * step(y, 1.)); } return f; }
      void main() { if (vBig > 2.5) { vec2 q = vec2((vU.x - .5) * 2., vU.y); float t = uTime * .8; if (torch(q, t, 1.) < .5) discard; vec3 c = vec3(.86, .16, .02); if (torch(q, t, .86) > .5) c = vec3(1., .42, .02); if (torch(q, t, .62) > .5) c = vec3(1., .74, .16); if (torch(q, t, .36) > .5) c = vec3(1., .95, .62); gl_FragColor = vec4(c, 1.);
      } else { float y = vU.y, x = (vU.x - .5) * 2., t = uTime * 1.6 + vS; x += (n2(vec2(y * 2.6 - t, vS)) - .5) * .85 * y; float w = .92 * pow(max(0., 1. - y), .8) * ss(-.16, .22, y) + (n2(vec2(y * 6. - t * 1.7, x * 2. + vS)) - .5) * .40 * y, d = abs(x) / max(w, .001); if (d > 1. || w < .02) discard; vec3 c = d > .86 ? vec3(.42, .03, .01) : d > .62 ? vec3(.95, .20, .02) : d > .34 + y * .3 ? vec3(1., .50, .03) : vec3(1., .86, .32); gl_FragColor = vec4(c, 1.); }\n#include <colorspace_fragment>\n }` }))); fires.frustumCulled = false; scene.add(fires);

  // ---- the duelists: a flag in the colour of the deck with its sign in white
  const MAXD = 8, sheet = document.createElement('canvas'), ink = sheet.getContext('2d'); sheet.width = 512; sheet.height = 256; const cloth = keep(new THREE.CanvasTexture(sheet)); cloth.colorSpace = THREE.SRGBColorSpace; cloth.anisotropy = 4;
  const flagG = keep(new THREE.InstancedBufferGeometry()); { const q = new THREE.PlaneGeometry(1, 1, 5, 1).translate(0.5, 0, 0); flagG.index = q.index; flagG.setAttribute('position', q.attributes.position); flagG.setAttribute('uv', q.attributes.uv); } const dAt = new THREE.InstancedBufferAttribute(new Float32Array(MAXD * 4), 4), dNo = new THREE.InstancedBufferAttribute(new Float32Array(MAXD), 1); flagG.setAttribute('at', dAt); flagG.setAttribute('no', dNo); flagG.instanceCount = 0;
  const flags = new THREE.Mesh(flagG, keep(new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { uTime: time, map: { value: cloth } }, vertexShader: `attribute vec4 at; attribute float no; varying vec2 vU; varying float vF; uniform float uTime; void main() { float k = position.x, f = sin(k * 5. - uTime * 1.7 + no * 2.) * k; vF = cos(k * 5. - uTime * 1.7 + no * 2.) * k; vU = vec2((mod(no, 4.) + uv.x) / 4., (floor(no / 4.) + uv.y) / 2.); vec4 v = viewMatrix * vec4(at.xyz, 1.); v.xy += vec2(k * 1.05, position.y + f * .06) * at.w; gl_Position = projectionMatrix * v; }`,
    fragmentShader: 'uniform sampler2D map; varying vec2 vU; varying float vF; void main() { vec4 c = texture2D(map, vU); if (c.a < .5) discard; gl_FragColor = vec4(c.rgb * (vF > .45 ? .80 : 1.), 1.);\n#include <colorspace_fragment>\n }' }))); flags.frustumCulled = false;
  const poles = new THREE.InstancedMesh(keep(new THREE.CylinderGeometry(0.06, 0.06, 1, 6).translate(0, 0.5, 0)), keep(new THREE.MeshBasicMaterial({ color: '#2b1c12' })), MAXD); poles.count = 0; poles.frustumCulled = false; scene.add(flags, poles);
  const halo = new THREE.Mesh(keep(new THREE.RingGeometry(0.6, 0.98, 32).rotateX(-Math.PI / 2)), keep(new THREE.MeshBasicMaterial({ color: '#ffffff', depthTest: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }))); halo.visible = false; scene.add(halo); // where I stand
  const emblems = new Map(), signOf = (deck) => { if (!emblems.has(deck)) emblems.set(deck, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = new URL(`../${emblemOf(deck)}`, import.meta.url); })); return emblems.get(deck); };
  function sew(k, d, sign) { const x = (k % 4) * 128, y = 128 - Math.floor(k / 4) * 128, bg = d.hue ?? DECK[d.deck]?.[0] ?? '#8a8fa8'; ink.clearRect(x, y, 128, 128); ink.fillStyle = d.me ? '#fff' : '#17121f'; ink.beginPath(); ink.roundRect(x + 2, y + 2, 124, 124, 12); ink.fill(); ink.fillStyle = bg; ink.beginPath(); ink.roundRect(x + 11, y + 11, 106, 106, 6); ink.fill(); const flat = signs[d.deck.toLowerCase()] ?? signs[d.deck]; if (flat) { ink.save(); ink.translate(x + 64, y + 64); const big = Math.min(0.66, 47 / Math.max(40, ...(flat.replace(/a[^a-z]*/gi, '').match(/-?\d+\.?\d*/g) ?? []).map((n) => Math.abs(+n)))), tint = new THREE.Color(bg); ink.scale(big, big); ink.fillStyle = tint.r * 0.21 + tint.g * 0.72 + tint.b * 0.07 > 0.6 ? '#17121f' : '#fff'; /* on a pale cloth the sign is dark */ ink.fill(new Path2D(flat), 'evenodd'); ink.restore(); } else if (sign) { const S = 96, c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = c.height = S; const w = sign.naturalWidth, e = w * 0.2; g.drawImage(sign, e, e, w - 2 * e, w - 2 * e, 0, 0, S, S); const D = g.getImageData(0, 0, S, S), L = []; for (let i = 0; i < S * S; i++) L.push(D.data[i * 4] * 0.3 + D.data[i * 4 + 1] * 0.6 + D.data[i * 4 + 2] * 0.1); const o = [...L].sort((a, b) => a - b), lo = o[S * S * 0.12 | 0], hi = o[S * S * 0.97 | 0], m = lerp(lo, hi, 0.5), f = Math.max(6, (hi - lo) * 0.12); for (let i = 0; i < S * S; i++) { const r = Math.hypot(i % S - 47.5, (i / S | 0) - 47.5); D.data.fill(255, i * 4, i * 4 + 3); D.data[i * 4 + 3] = r > 47 ? 0 : clamp((L[i] - m) / f + 0.5, 0, 1) * 255; } g.putImageData(D, 0, 0); ink.drawImage(c, x + 13, y + 13, 102, 102); } cloth.needsUpdate = true; }
  // Places to stand: before the land, found by a look from above, so that nobody floats.
  const ray = new THREE.Raycaster(), down = V(0, -1, 0), SPOTS = [[-0.62, 0.78], [0.52, 0.78], [-0.1, 0.78], [-0.8, 0.74], [0.8, 0.74], [-0.55, 0.55], [0.55, 0.55], [1.15, 0.74]]; scene.updateMatrixWorld(true);
  for (const p of places) p.spots = SPOTS.map(([a, k]) => { a += Math.atan(p.side) * 0.75; let q; for (const e of [k, k + 0.06, k + 0.12, k - 0.08]) { const r = p.id === 'crown' ? 4.55 - (e - k + 0.08) * 2.5 : shore(p.i, a) * e, x = Math.sin(a) * r, z = Math.cos(a) * r; ray.set(V(p.at[0] + x, 30, p.at[1] + z), down); const h = ray.intersectObject(p.o, false)[0]?.point.y ?? 0.4; if (!q || (p.id === 'crown' ? h > q.y + 0.5 : h < q.y - 0.5)) q = V(x, h, z); if (p.id !== 'crown' && h < (p.id === 'ruins' ? 4 : 2.2)) break; } return q; });
  let folk = [], moves = []; const man = new THREE.Matrix4(), spot3 = V(0, 0, 0);
  const home = (d, no) => { const p = of(d.land) ?? of('crown'), s = p.spots[no % SPOTS.length]; return { p, x: p.at[0] + s.x, y: s.y, z: p.at[1] + s.z }; };
  function seat(list) { const count = {}; return list.filter((d) => !d.out && d.land).sort((a, b) => !!b.me - !!a.me).slice(0, MAXD).map((d) => { const k = count[d.land] = (count[d.land] ?? -1) + 1; return { ...d, ...home(d, k) }; }); }
  function people() { // writes flags, poles and flames for this picture
    const unit = 2 * Math.tan(camera.fov * Math.PI / 360) / H; /* one pixel, one step away: no flag gets smaller than one can read */ let f = 1; fAt.setXYZW(0, places[7].at[0], 7.75 * BIG, places[7].at[1] - 0.2, 4.3); folk.forEach((d, k) => { const y = d.y + (d.lift ?? 0) - (d.lift ? 0 : d.p.low), s = Math.max(d.me ? 1.65 : 1.05, (d.me ? 34 : 23) * unit * Math.hypot(d.x - eye.p.x, y - eye.p.y, d.z - eye.p.z)) * (d.size ?? 1), g = s / (d.me ? 1.65 : 1.05); dAt.setXYZW(k, d.x, y + s * 1.35, d.z, s); dNo.setX(k, d.no); d.size_ = s; man.makeScale(1, s * 1.85, 1).setPosition(d.x, y, d.z); poles.setMatrixAt(k, man); const many = (d.sparks ?? 0) > 6; if (many) fAt.setXYZW(f++, d.x + s * 0.55, y + s * 1.9, d.z + 0.02, 1.25 * g); else for (let i = 0; i < (d.sparks ?? 0) && f < MAXF; i++) fAt.setXYZW(f++, d.x + 0.16 * g + (i + 0.5) * s * 0.21, y + s * 1.93, d.z + 0.02, 0.52 * g); if (d.me) { halo.visible = !d.lift || d.lift < 0.01; halo.position.set(d.x, y + 0.14, d.z); const f = 2.4 / halo.position.distanceTo(eye.p); halo.position.lerp(eye.p, f); halo.scale.setScalar(g * (1 - f)); /* a little nearer to the eye, so that no stone cuts the ring */ } }); if (!folk.some((d) => d.me)) halo.visible = false;
    fg.instanceCount = f; flagG.instanceCount = poles.count = folk.length; fAt.needsUpdate = dAt.needsUpdate = dNo.needsUpdate = poles.instanceMatrix.needsUpdate = true;
  }
  const desk = new Map(), sewn = [], ready = new Map(); /* which sign is on which cloth */ async function dress(list) { list.forEach((d) => { if (!desk.has(d.id)) desk.set(d.id, desk.size % MAXD); d.no = desk.get(d.id); const k = `${d.deck} ${!!d.me}`; if (sewn[d.no] === k) return; sewn[d.no] = k; const i = ready.get(d.deck); sew(d.no, d, i); if (!i && !(signs[d.deck.toLowerCase()] ?? signs[d.deck])) signOf(d.deck).then((i) => { ready.set(d.deck, i); if (!gone && sewn[d.no] === k) sew(d.no, d, i); }); }); }

  // ---- the clock and the camera: one hand that glides
  let now = 0, gone = false, W = 844, H = 390, view = 'all', edge = [0, 0, 0, 0]; const jobs = new Set(), tween = (len, f, ease = mild) => new Promise((ok) => jobs.add({ t: 0, len: Math.max(len, 1e-3), f, ease, ok })), eye = { p: V(0, 20, 50), at: V(0, 0, 0) };
  // The nearest place on this line of sight from which all points lie inside the picture.
  function fit(points, at, dir, room) { const c = camera.clone(), inside = (D) => { c.position.copy(at).addScaledVector(dir, D); c.lookAt(at); c.updateMatrixWorld(); return points.every((q) => { spot3.copy(q).project(c); const x = (spot3.x - (edge[3] - edge[1]) / W) / (1 - (edge[1] + edge[3]) / W), y = (spot3.y - (edge[2] - edge[0]) / H) / (1 - (edge[0] + edge[2]) / H); return Math.abs(x) < room[0] && y < room[1] && y > -room[2]; }); }; let a = 4, b = 220; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (inside(m)) b = m; else a = m; } return at.clone().addScaledVector(dir, b); }
  const round = (p, k = 1) => [V(p.at[0] - p.r * k, 0, p.at[1]), V(p.at[0] + p.r * k, 0, p.at[1]), V(p.at[0], 0, p.at[1] + p.r * k), V(p.at[0], p.high, p.at[1])];
  function pose(id) {
    const tall = clamp((1.15 - camera.aspect) / 0.6, 0, 1); if (id === 'all' || !of(id)) { const at = stands ? V(0.4, 0, -3) : V(0, 6.5 - 11 * edge[2] / H, -3); return { p: fit(places.flatMap((p) => round(p)), at, V(0, stands ? 0.95 : 0.2, 1).normalize(), [stands ? 0.985 : 0.965, 0.94, 0.97]), at }; }
    const p = of(id), at = V(p.at[0], p.high * 0.42, p.at[1]), others = places.filter((o) => o !== p && o.low < o.high);
    // How many of the lines of sight to the land (middle, foot, both sides, top) cross a neighbour.
    const hidden = (e) => { const d = Math.atan2(e.x - p.at[0], e.z - p.at[1]), R = p.r * 0.85; let n = 0; for (const [u, v, y, w] of [[0, 0, p.high * 0.42, 3], [0, R, 0.6, 2], [R, 0, 0.8, 1], [-R, 0, 0.8, 1], [0, 0, p.high * 0.9, 1]]) { const to = V(p.at[0] + Math.cos(d) * u + Math.sin(d) * v, y, p.at[1] - Math.sin(d) * u + Math.cos(d) * v); for (let i = 0; i < 24; i++) { const q = e.clone().lerp(to, i / 24); if (others.some((o) => { const k = Math.hypot(q.x - o.at[0], q.z - o.at[1]) / o.r, top = o.i === 7 ? 13.5 : o.high; return k < 1 && q.y < (top - o.low) * clamp(1.3 - k, 0.12, 1); })) { n += w; break; } } } return n; };
    let best = null, least = 99; for (let y = lerp(0.2, 0.5, tall); y < 1.7 && least > 0; y += 0.15) for (const a of [0, -0.15, 0.15, -0.3, 0.3, -0.5, 0.5, -0.75, 0.75]) { const e = fit(round(p, 1.0), at, V((stands ? 0 : p.side) + a, y, 1).normalize(), [0.86, 0.72, 0.84]); if (!free(e)) continue; const n = hidden(e) + Math.max(0, y - 1.1) * 2; if (n < least - 0.01) { least = n; best = e; } if (!n) break; }
    return { p: best ?? fit(round(p, 1.0), at, V(p.side, 2, 1).normalize(), [0.86, 0.72, 0.84]), at }; // first a step aside, then steeper, until no neighbour stands in the way
  }
  // The way there is a bow over the water: as flat as it can be without flying through a land or close past one.
  const free = (q, near = 1) => places.every((p) => { const high = (p.i === 7 ? 13.5 : p.high) - p.low; if (high <= 0) return true; const d = Math.hypot(q.x - p.at[0], q.z - p.at[1]); return d > p.r + (p.i === 7 ? 4 : 1.2) * near || q.y > high * clamp(1.25 - d / p.r * 0.45, 0.6, 1) + 1.8; });
  function course(a, b, over, from, to) { const q = V(0, 0, 0), n = 44, K = places[7].at, by = V(0, 0, 0),
    // how often the castle would stand before the lens on the way (not when the castle itself is looked at)
    wall = (o, x, z) => { const own = [from, to].some((v) => Math.hypot(v.x - K[0], v.z - K[1]) < 3.5); let c = 0; for (let i = 1; i < 12; i++) { const t = i / 12, e = Math.sin(Math.PI * t); q.lerpVectors(a, b, t); q.x += e * x; q.y += e ** 0.7 * o; q.z += e * z; by.lerpVectors(from, to, t); c += Math.max(0, (q.y - by.y) / Math.max(1, Math.hypot(q.x - by.x, q.z - by.z)) - 0.55) * 14; for (let j = 0; j < 12 && !own; j++) { const m = j / 12, X = lerp(q.x, by.x, m) - K[0], Z = lerp(q.z, by.z, m) - K[1]; if (Math.hypot(X, Z) < 5 && lerp(q.y, by.y, m) < 13) { c += 2600 / Math.max(60, (q.x - K[0]) ** 2 + (q.z - K[1]) ** 2); break; } } } return c; }, clear = (o, x, z, k) => { for (let i = 1; i < n; i++) { const t = i / n, e = Math.sin(Math.PI * t); q.lerpVectors(a, b, t); q.x += e * x; q.y += e ** 0.7 * o; q.z += e * z; if (!free(q, i < 7 || i > n - 7 ? Math.min(k, 1) : k)) return false; } return true; };
    let best = null, cost = 1e9; for (const [k, tight] of [[1.5, 0], [1, 3], [0.7, 8]]) for (let z = 0; z <= 36; z += 3) for (let x = -18; x <= 18; x += 3) for (const o of [over, over + 3, over + 7, over + 12, over + 18]) { let c = tight + Math.abs(z) * 0.7 + Math.abs(x) + (o - over) * 0.8; if (c < cost && (c += wall(o, x, z)) < cost && clear(o, x, z, k)) { best = [o, x, z]; cost = c; } } if (best) return best; return [over + 18, 0, 0]; }
  // Upright the lands stand in two columns. They change places between two pictures; the sea learns the new coasts.
  let stands = false; function arrange(tall) { if (tall === stands) return; stands = tall; places.forEach((p) => { p.at = tall ? TALL[p.i] : ALL[p.i].at; p.root.position.x = p.at[0]; p.root.position.z = p.at[1]; cast.value[p.i].x = p.at[0]; cast.value[p.i].y = p.at[1]; }); coast.value.dispose(); coast.value = coasts(places.map((p) => p.at)); berth(); folk = seat(folk); scene.updateMatrixWorld(true); if (!weak) renderer.shadowMap.needsUpdate = true; }
  let hand = 0, moving = 0; function glide(id = 'all', ms = 1600) { view = id; const to = pose(id), a = eye.p.clone(), b = eye.at.clone(), my = ++hand, way = a.distanceTo(to.p), over = id === 'all' ? 0 : Math.min(3.4, b.distanceTo(to.at) * 0.13), [lift, aside, bow] = course(a, to.p, over, b, to.at); if (calm || ms <= 0) { eye.p.copy(to.p); eye.at.copy(to.at); return Promise.resolve(true); } if (way < 0.01) return Promise.resolve(true); moving++; return tween(ms / 1000, (k) => { if (my !== hand) return; eye.p.lerpVectors(a, to.p, k); const e = Math.sin(Math.PI * k); eye.p.x += e * aside; eye.p.y += Math.max(0, e) ** 0.7 * lift; eye.p.z += e * bow; eye.at.lerpVectors(b, to.at, k); }).then(() => { moving--; return my === hand; }); }

  // ---- a land goes under. low: how far down it stands; foam and light go with it
  // How low it stands, its foam (where, how broad, how strong, how restless), its light, how far it leans. 'soon': by day, in full sun, the shore is under water already, the sea breaks over it and the land leans.
  const levels = (p, state) => ({ dry: [0, 0, 1, 1, 0, 1, 0], soon: [p.i === 3 ? 0.35 : 0.66, 0.35, 3.2, 1, 0.85, 1, p.i === 3 ? 0.06 : 0.11], warn: [p.i === 3 ? 0.45 : 0.85, 0.35, 3.2, 1, 0.7, 0.4, p.i === 3 ? 0.07 : 0.12], sunk: [p.high + 2.2, -1.5, 0.9, 0.42, 0, 0, 0.2] })[state] ?? levels(p, 'dry');
  // The ship lies at sea; when a land is soon to go it lies before that land with its bow turned away.
  function berth() { const p = places.find((o) => o.state === 'soon'), far = p && pose('all').p; let q = null; if (p) for (const a of [1.2, -1.2, 0.95, -0.95, 0.55, -0.55, 0.1]) { const at = V(p.at[0] + Math.sin(a) * (p.r + 3.6), 1.2, p.at[1] + Math.cos(a) * (p.r + 3.6)), others = places.filter((o) => o !== p && o.state !== 'sunk'), room = Math.min(3, ...others.map((o) => Math.hypot(o.at[0] - at.x, o.at[1] - at.z) - o.r)); let open = 1; for (let i = 1; i < 40 && open; i++) { const e = at.clone().lerp(far, i / 40); if (others.some((o) => Math.hypot(e.x - o.at[0], e.z - o.at[1]) < o.r * 0.85 && e.y < (o.i === 7 ? 13.5 : o.high * 1.3))) open = 0; } const good = room + open * 4; if (!q || good > q.good + 0.1) q = { x: at.x, z: at.z, a, good }; } // where it is seen from the view of all
    if (q) { boat.position.set(q.x, 0, q.z); boat.rotation.y = q.a > 0 ? Math.PI - 0.35 : 0.35; } else { boat.position.set(stands ? 9.5 : -9, 0, stands ? 20 : 11); boat.rotation.y = 0.35; } if (!weak) renderer.shadowMap.needsUpdate = true; }
  function stage(p, state) { const s = levels(p, state); p.low = s[0]; p.tilt = calm ? 0 : s[6]; foam.value[p.i].set(s[1], s[2], s[3], s[4]); p.lit.value = s[5]; settle(p); }
  function settle(p) { p.root.position.y = -p.low; p.root.rotation.set((p.tilt ?? 0) * 0.6, 0, (p.tilt ?? 0) * (p.i % 2 ? 1 : -1)); p.root.visible = p.low < p.high + 2; cast.value[p.i].w = Math.max(0, p.high - p.low); if (!weak) renderer.shadowMap.needsUpdate = true; }
  function pass(p, state, len) { const F = foam.value[p.i], a = [p.low, F.x, F.y, F.z, F.w, p.lit.value, p.tilt ?? 0], b = levels(p, state), deep = state === 'sunk'; p.state = state; p.going = deep; const my = p.turn_ = (p.turn_ ?? 0) + 1;
    return tween(calm ? 0.6 : len, (k, t) => { if (p.turn_ !== my) return; if (deep && t >= 0.96) p.going = false; p.tilt = calm ? 0 : lerp(a[6], b[6], deep ? mild(Math.min(1, t * 1.5)) : k); p.low = lerp(a[0], b[0], deep ? lerp(t * t * (3 - 2 * t), t * t, 0.5) : k); p.lit.value = lerp(a[5], b[5], deep ? Math.min(1, t * 2.6) : k); F.set(lerp(a[1], b[1], k), deep ? lerp(a[2], b[2], k) + Math.sin(Math.PI * t) * 1.5 : lerp(a[2], b[2], k), lerp(a[3], b[3], k), deep ? Math.sin(Math.PI * Math.min(1, t * 1.05)) * 0.9 : lerp(a[4], b[4], k)); settle(p); }); }

  const dusk = () => places.reduce((n, p) => Math.max(n, p.going ? 0.85 : p.state === 'warn' ? 0.4 : 0), 0);
  function resize() { const w = canvas.clientWidth || canvas.width, h = canvas.clientHeight || canvas.height; if (w < 2 || h < 2) return; W = w; H = h; if (own) { renderer.setPixelRatio(Math.min(globalThis.devicePixelRatio || 1, weak ? 1.5 : 2)); renderer.setSize(w, h, false); } camera.aspect = w / h; camera.setViewOffset(w, h, (edge[1] - edge[3]) / 2, (edge[2] - edge[0]) / 2, w, h); wide.value = 0.0021 * clamp(560 / h, 0.7, 1.5); arrange(w / h < 0.95); hand++; const to = pose(view); eye.p.copy(to.p); eye.at.copy(to.at); }
  function frame(dt = 0) {
    if (gone) return; dt = Math.min(dt, 0.1); now += dt; if (!calm) time.value = now; for (const j of [...jobs]) { j.t += dt; const t = Math.min(1, j.t / j.len); j.f(j.ease(t), t); if (t >= 1) { jobs.delete(j); j.ok(); } }
    if (!calm) { for (const p of places) if (p.wheel && p.root.visible) p.wheel.rotation.z = now * p.turns; boat.position.y = Math.sin(now * 0.8) * 0.05; boat.rotation.z = Math.sin(now * 0.63) * 0.025; }
    const dark = dusk(); if (night.value !== dark) { night.value += clamp(dark - night.value, -dt * 0.9, dt * 1.1); } veil.color.setRGB(lerp(1, 0.20, night.value), lerp(1, 0.24, night.value), lerp(1, 0.62, night.value));
    camera.position.copy(eye.p); camera.lookAt(eye.at); reach.value = eye.p.distanceTo(eye.at); vault.position.copy(eye.p); sea.position.set(eye.p.x, 0, eye.p.z); people(); renderer.render(scene, camera);
  }
  const point = (x, y, z) => { camera.updateMatrixWorld(); spot3.set(x, y, z).project(camera); return { x: (spot3.x + 1) / 2 * W, y: (1 - spot3.y) / 2 * H, ahead: spot3.z < 1 }; };
  // What lies under a finger: the cloth of a flag; else the land, or a flag near by that stands on this very land; on open water the nearest flag, then the nearest shore.
  const onFlag = (d) => { const s = d.size_ ?? 1.05; return point(d.x + s * 0.52, d.y + (d.lift ? d.lift : -d.p.low) + s * 1.35, d.z); };
  function pick(x, y) { camera.updateMatrixWorld(); const px = H / (2 * Math.tan(camera.fov * Math.PI / 360)), near = folk.map((d) => { const q = onFlag(d), s = d.size_ ?? 1.05; return { d, e: Math.hypot(q.x - x, q.y - y), half: Math.max(11, s * px / Math.hypot(d.x - eye.p.x, d.y - eye.p.y, d.z - eye.p.z) * 0.56) }; }).sort((a, b) => a.e - b.e), as = (f) => ({ duelist: f.d.id, land: f.d.land });
    const on = near.find((f) => f.e < f.half); if (on) return as(on); ray.setFromCamera({ x: x / W * 2 - 1, y: 1 - y / H * 2 }, camera); const hit = ray.intersectObjects(places.filter((p) => p.root.visible).map((p) => p.o), false)[0], got = hit && places.find((p) => p.o === hit.object).id, by = near.find((f) => f.e < 32 && (!got || f.d.p.id === got)); if (by) return as(by); if (got) return { land: got };
    const { origin: o, direction: v } = ray.ray, k = -o.y / v.y; if (!(k > 0)) return null; let l = null, m = 2.2; for (const p of places) { const e = Math.hypot(o.x + v.x * k - p.at[0], o.z + v.z * k - p.at[1]) - p.r; if (e < m) { m = e; l = p; } } return l && { land: l.id }; }
  // A place in the picture for a land (its foot; where something nearer hides the foot, the next point of it that can be seen) or for a duelist (over the flag).
  // The place right under the cloth of a duelist's flag; hides: something nearer stands before it.
  function under(id, look = false) { const d = folk.find((x) => x.id === id); if (!d) return null; const s = d.size_ ?? 1.05, y = d.y + (d.lift || -d.p.low), q = point(d.x + s * 0.52, y + s * 0.83, d.z); if (!look) return q;
    const c = onFlag(d); ray.setFromCamera({ x: c.x / W * 2 - 1, y: 1 - c.y / H * 2 }, camera); const hit = ray.intersectObjects(places.filter((p) => p.root.visible).map((p) => p.o), false)[0]; q.hides = !!hit && hit.distance < Math.hypot(d.x - eye.p.x, y + s * 1.35 - eye.p.y, d.z - eye.p.z) - 0.6; return q; }
  const seen = new Map(); let seenAt = '';
  function spot(id) { const d = typeof id === 'number' ? folk.find((x) => x.id === id) : /^d\d$/.test(id) && folk.find((x) => `d${x.id}` === id); if (d) { const s = d.size_ ?? 1.05, q = point(d.x + s * 0.52, d.y + (d.lift || -d.p.low) + s * 1.95, d.z); return { x: q.x, y: q.y }; }
    const p = of(id); if (!p) return null; const foot = point(p.at[0], 0, p.at[1] + p.r + 0.6), plain = { x: foot.x, y: foot.y }; if (moving) return plain;
    const now_ = [eye.p.x, eye.p.y, eye.p.z, eye.at.x, eye.at.z, W, H, ...edge, ...places.map((o) => o.low), ...folk.map((f) => f.lift ? 0 : f.x + f.z)].map((n) => n.toFixed(1)).join(); if (now_ !== seenAt) { seen.clear(); seenAt = now_; } if (seen.has(p.id)) return { ...seen.get(p.id) };
    const good = (q) => q.x > 4 && q.x < W - 4 && q.y > 4 && q.y < H - 4 && pick(q.x, q.y)?.land === p.id; let best = good(plain) ? plain : null;
    for (const y of [0.9, 2, 3.2, 4.6, 6]) { if (best || y > p.high) break; for (const a of [0, 0.5, -0.5, 1, -1, 1.5, -1.5]) for (const e of [0.95, 0.5]) { const q = point(p.at[0] + Math.sin(a) * p.r * e, y - p.low, p.at[1] + Math.cos(a) * p.r * e); if (!best && good(q)) best = { x: q.x, y: q.y }; } }
    if (!best && p.root.visible) { const P = p.o.geometry.attributes.position, w = V(0, 0, 0), step = Math.max(1, Math.floor(P.count / 400)), some = []; for (let i = 0; i < P.count; i += step) { w.fromBufferAttribute(P, i).applyMatrix4(p.o.matrixWorld); if (w.y < 0.2) continue; const q = point(w.x, w.y, w.z); if (q.ahead && q.x > 6 && q.x < W - 6 && q.y > 6 && q.y < H - 6) some.push(q); } const gap = Math.max(1, some.length / 40); for (let i = 0; i < some.length && !best; i += gap) { const q = some[Math.floor(i)]; if (good(q)) best = { x: q.x, y: q.y }; } } // only a piece of it is in the picture
    seen.set(p.id, best ?? plain); return { ...(best ?? plain) }; }
  const margins = (m = [0, 0, 0, 0]) => { edge = m; resize(); };
  const api = {
    lands: LANDS, camera, get view() { return view; },
    show(S = {}) { for (const p of places) { const v = p.id === 'crown' ? 'dry' : S.lands?.[p.id] ?? (p.i === 6 ? S.lands?.storm : null) ?? 'dry'; p.turn_ = (p.turn_ ?? 0) + 1; p.state = v; p.going = false; stage(p, v); } night.value = dusk(); berth(); folk = seat(S.duelists ?? []); dress(folk); glide(S.at ?? 'all', 0); },
    stand(list = []) { const next = seat(list); dress(next); let before = null; const far_ = () => before ??= calm || view === 'all' ? Promise.resolve() : glide('all', 1100); /* who moves is seen from the view of all */ const all = next.map((d) => { const o = folk.find((x) => x.id === d.id); if (!o || (o.x === d.x && o.z === d.z)) return null; const a = { x: o.x, y: o.y - o.p.low, z: o.z }, b = { x: d.x, y: d.y, z: d.z }, far = Math.hypot(a.x - b.x, a.z - b.z); Object.assign(d, { x: a.x, z: a.z, y: a.y, lift: 1e-4 }); return far_().then(() => gone ? null : tween(calm ? 0.01 : clamp(0.5 + far * 0.055, 0.6, 1.9), (k, t) => { d.x = lerp(a.x, b.x, k); d.z = lerp(a.z, b.z, k); d.y = lerp(a.y, b.y - d.p.low, k); d.lift = 1e-4 + Math.sin(Math.PI * k) * Math.min(3, far * 0.16); if (t >= 1) { d.y = b.y; d.lift = 0; } })); }); folk = next; return Promise.all(all.filter(Boolean)); },
    glide, warn: (id, ms = 1800) => { const p = of(id); return p && (p.state === 'dry' || p.state === 'soon') ? pass(p, 'warn', ms / 1000) : Promise.resolve(); }, sink: (id, ms = 2600) => { const p = of(id); return p && p.id !== 'crown' && p.state !== 'sunk' ? pass(p, 'sunk', ms / 1000) : Promise.resolve(); },
    pick, spot, under,
    margins, frame, resize,
    dispose() { if (gone) return; gone = true; for (const j of jobs) j.ok(); jobs.clear(); trash.forEach((x) => x.dispose()); coast.value.dispose(); poles.dispose(); sun.shadow.map?.dispose(); sun.dispose?.(); scene.clear(); emblems.clear(); sheet.width = sheet.height = 1; Object.assign(renderer.shadowMap, { enabled: was.on, autoUpdate: was.each, type: was.type, needsUpdate: true }); renderer.toneMapping = was.tone; renderer.autoClear = was.auto; renderer.setClearColor(was.clear, was.alpha); renderer.renderLists.dispose(); if (own) { renderer.dispose(); renderer.forceContextLoss(); } },
    free: (near) => free(eye.p, near), info: () => ({ ...renderer.info.render, ...renderer.info.memory }),
  };
  if (rim) edge = rim; resize(); api.show({}); return api;
}

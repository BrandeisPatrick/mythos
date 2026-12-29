// Paints every light model (<slug>_web.glb) with what its surface needs to know, point by point:
//   red    how open the place is: 1 free, 0 deep between other parts (rays into the round, as far as a quarter of its height)
//   green  how it bends: below half a hollow, above half an edge
//   blue   what the part is made of (upper four bits: LAYERS in game/surface.js), whether it goes without its grain (the next bit) and a number of its own, so that no two plates are the same
//   alpha  the same as red, but for the near neighbourhood only: seams, folds, where a buckle lies on a belt
// Shapes, poses and pictures stay byte for byte as they are; two lists of colours that nobody reads (white, and a copy of the picture) make room for it.
//   node tools/paint.mjs [slug ...]      no names = every monster that is not painted yet; after a change of made.json name those it is about, or say again=1:
//                                         only the material is chosen anew then, the light stays (light=1 casts the rays once more)
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { pathToFileURL } from 'node:url';

const root = path.resolve(import.meta.dirname, '../assets/monsters'), LAYERS = ['weave', 'brocade', 'leather', 'scales', 'hide', 'hammered', 'brushed', 'bone', 'stone', 'lacquer', 'skin', 'hair', 'bark', 'veins', 'crystal', 'fur'];
const mul = (a, b) => { const o = new Float64Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };

// ---- what a part is made of: from its kind, its colour (hue 0..360, saturation and value 0..1), its size (of the whole body) and its deck
const HIDE = { Dragon: 'scales', Fish: 'scales', Dino: 'hide', Garden: 'veins', Candy: 'lacquer', Tech: 'weave', Arcade: 'weave', Racer: 'leather', Clockwork: 'leather', Western: 'leather', Undead: 'hide' }, MADE_THINGS = ['Tech', 'Arcade', 'Racer', 'Band'], NOBLE = ['Magician', 'Myth', 'Undead', 'Shadow'];
function guess(kind, { h, s, v, size }, deck) {
  const gold = h > 25 && h < 58 && s > 0.45 && v > 0.45, brown = h > 8 && h < 45 && s > 0.28 && v < 0.55, pale = v > 0.6 && s < 0.42 && (h < 75 || s < 0.1);
  if (kind === 'metal') return gold && size > 0.12 ? 'hammered' : 'brushed';
  if (kind === 'gem') return 'crystal'; if (kind === 'hair') return 'hair'; if (kind === 'stone') return 'stone';
  if (kind === 'cloth') return deck === 'Dragon' || deck === 'Garden' ? 'veins' : brown ? 'leather' : NOBLE.includes(deck) && size > 0.2 ? 'brocade' : 'weave';
  if (kind === 'bone' && deck === 'Garden') return brown ? 'bark' : gold ? 'lacquer' : 'veins'; // petals and leaves
  if (kind === 'bone') return pale ? 'bone' : gold ? 'lacquer' : brown ? (deck === 'Dino' ? 'bone' : 'leather') : deck === 'Dragon' && size > 0.05 ? 'scales' : MADE_THINGS.includes(deck) ? 'brushed' : 'lacquer';
  return HIDE[deck] ?? 'skin';
}
// Models whose design is painted into the texture (blender/brush.py) bring their own scales, feathers and brocade: every part made with .brush() is plain, it keeps the shine of its material and gets no grain that would fight with the painting.
const QUIET = { skin: 'skin', cloth: 'weave', bone: 'lacquer', metal: 'brushed', stone: 'stone', gem: 'crystal', hair: 'hair', face: 'skin' }, SCRIPTS = path.resolve(import.meta.dirname, '../blender/monsters');
const brushed = (slug) => { const f = path.join(SCRIPTS, `${slug}.py`), t = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ''; return /\.brush\(|\bdecks\b/.test(t); };
// A part can also say it itself in its script: part.tile('lacquer'), part.tile('lacquer', plain=True) or part.tile('plain') (blender/forge.py); that goes before everything else.
// In made.json the same words: "lacquer", "lacquer plain", "plain".
// Where a look at the figure knows better: [kind, test, what it is made of]; the first that fits counts.
const dark = (c) => c.v < 0.3, any = () => true;
const TABLE = JSON.parse(fs.existsSync(path.join(import.meta.dirname, 'made.json')) ? fs.readFileSync(path.join(import.meta.dirname, 'made.json')) : '{}');
const TEST = { any, dark, light: (c) => c.v > 0.6, grey: (c) => c.s < 0.25, white: (c) => c.s < 0.25 && c.v > 0.6, colour: (c) => c.s >= 0.25, big: (c) => c.size > 0.25, small: (c) => c.size < 0.12, red: (c) => c.s > 0.3 && (c.h < 18 || c.h > 335), orange: (c) => c.s > 0.3 && c.h >= 14 && c.h < 40, brown: (c) => c.s > 0.25 && c.h > 5 && c.h < 48 && c.v < 0.6, gold: (c) => c.s > 0.35 && c.h > 25 && c.h < 60 && c.v > 0.45, green: (c) => c.s > 0.2 && c.h > 62 && c.h < 165, blue: (c) => c.s > 0.2 && c.h >= 165 && c.h < 262, violet: (c) => c.s > 0.2 && c.h >= 262 && c.h < 335, pink: (c) => c.s > 0.15 && c.v > 0.55 && (c.h > 300 || c.h < 14) };
function madeOf(slug, kind, c, deck) { for (const [k, test, what] of TABLE[slug] ?? []) if ((k === kind || k === '*') && test.split(' ').every((t) => TEST[t](c))) return what; return guess(kind, c, deck); }

// ---- rays against all triangles
function tree(P, I) {
  const n = I.length / 3, order = Uint32Array.from({ length: n }, (_, i) => i), mid = new Float32Array(n * 3), box = [], kids = [];
  for (let i = 0; i < n; i++) for (let q = 0; q < 3; q++) mid[i * 3 + q] = (P[I[i * 3] * 3 + q] + P[I[i * 3 + 1] * 3 + q] + P[I[i * 3 + 2] * 3 + q]) / 3;
  const make = (a, b) => {
    const me = kids.length / 2, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], cl = [1e9, 1e9, 1e9], ch = [-1e9, -1e9, -1e9]; kids.push(0, 0); box.push(0, 0, 0, 0, 0, 0);
    for (let i = a; i < b; i++) for (let q = 0; q < 3; q++) { const m = mid[order[i] * 3 + q]; if (m < cl[q]) cl[q] = m; if (m > ch[q]) ch[q] = m; for (let k = 0; k < 3; k++) { const x = P[I[order[i] * 3 + k] * 3 + q]; if (x < lo[q]) lo[q] = x; if (x > hi[q]) hi[q] = x; } }
    for (let q = 0; q < 3; q++) { box[me * 6 + q] = lo[q]; box[me * 6 + 3 + q] = hi[q]; }
    if (b - a <= 4) { kids[me * 2] = -a - 1; kids[me * 2 + 1] = b; return me; }
    const e = ch.map((x, q) => x - cl[q]), q = e.indexOf(Math.max(...e)), cut = (cl[q] + ch[q]) / 2; let i = a, j = b - 1;
    while (i <= j) { if (mid[order[i] * 3 + q] < cut) i++; else { const t = order[i]; order[i] = order[j]; order[j--] = t; } } if (i === a || i === b) i = (a + b) >> 1;
    const l = make(a, i), r = make(i, b); kids[me * 2] = l; kids[me * 2 + 1] = r; return me;
  };
  make(0, n); const T = new Float32Array(n * 9); for (let i = 0; i < n; i++) { const t = order[i], a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3; for (let q = 0; q < 3; q++) { T[i * 9 + q] = P[a + q]; T[i * 9 + 3 + q] = P[b + q] - P[a + q]; T[i * 9 + 6 + q] = P[c + q] - P[a + q]; } }
  const B = Float32Array.from(box), K = Int32Array.from(kids), stack = new Int32Array(96);
  return (ox, oy, oz, dx, dy, dz, far) => { // how far to the next surface
    const ix = 1 / (dx || 1e-9), iy = 1 / (dy || 1e-9), iz = 1 / (dz || 1e-9); let top = 1, best = far; stack[0] = 0;
    while (top) {
      const m = stack[--top], k = m * 6; let a = (B[k] - ox) * ix, b = (B[k + 3] - ox) * ix, t0 = Math.min(a, b), t1 = Math.max(a, b); a = (B[k + 1] - oy) * iy; b = (B[k + 4] - oy) * iy; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); a = (B[k + 2] - oz) * iz; b = (B[k + 5] - oz) * iz; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b));
      if (t1 < Math.max(t0, 0) || t0 > best) continue;
      if (K[m * 2] >= 0) { stack[top++] = K[m * 2]; stack[top++] = K[m * 2 + 1]; continue; }
      for (let i = -K[m * 2] - 1; i < K[m * 2 + 1]; i++) {
        const o = i * 9, e1 = T[o + 3], e2 = T[o + 4], e3 = T[o + 5], f1 = T[o + 6], f2 = T[o + 7], f3 = T[o + 8], px = dy * f3 - dz * f2, py = dz * f1 - dx * f3, pz = dx * f2 - dy * f1, det = e1 * px + e2 * py + e3 * pz; if (det > -1e-12 && det < 1e-12) continue;
        const v = 1 / det, tx = ox - T[o], ty = oy - T[o + 1], tz = oz - T[o + 2], u = (tx * px + ty * py + tz * pz) * v; if (u < 0 || u > 1) continue; const qx = ty * e3 - tz * e2, qy = tz * e1 - tx * e3, qz = tx * e2 - ty * e1, w = (dx * qx + dy * qy + dz * qz) * v; if (w < 0 || u + w > 1) continue;
        const t = (f1 * qx + f2 * qy + f3 * qz) * v; if (t > 0 && t < best) best = t;
      }
    }
    return best;
  };
}
const RAYS = 40, WAY = Array.from({ length: RAYS }, (_, i) => { const u = (i + 0.5) / RAYS, a = i * 2.399963, r = Math.sqrt(u); return [r * Math.cos(a), r * Math.sin(a), Math.sqrt(1 - u)]; }); // as light falls on a surface: most from above

export async function paint(slug, light = false) {
  const info = JSON.parse(fs.readFileSync(path.join(root, slug, `${slug}.json`)));
  const f = path.join(root, slug, `${slug}_web.glb`), file = fs.readFileSync(f), n = file.readUInt32LE(12), J = JSON.parse(file.subarray(20, 20 + n)), bin = file.subarray(28 + n, 28 + n + file.readUInt32LE(20 + n));
  const doc = await io.readBinary(file), R = doc.getRoot(), skins = new Map(R.listNodes().filter((q) => q.getMesh()).map((q) => [q.getMesh(), q])), all = R.listMeshes().flatMap((m, i) => m.listPrimitives().map((p, k) => ({ p, node: skins.get(m), def: J.meshes[i].primitives[k], kind: (p.getMaterial()?.getName() ?? '').split(':')[0], name: p.getMaterial()?.getName() ?? '' })));
  const picture = R.listMaterials().map((m) => m.getBaseColorTexture()).find(Boolean), img = picture && await sharp(Buffer.from(picture.getImage())).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  // every part at rest, in one space
  const body = all.filter((x) => x.kind !== 'fx' && x.kind !== 'glow'), v = [], j = [], g = []; let count = 0;
  for (const x of body) {
    const pos = x.p.getAttribute('POSITION'), nor = x.p.getAttribute('NORMAL'), N = pos.getCount(), skin = x.node.getSkin(), inv = skin?.getInverseBindMatrices(), M = skin ? skin.listJoints().map((q, i) => mul(q.getWorldMatrix(), inv.getElement(i, []))) : [x.node.getWorldMatrix()], sets = skin ? [0, 1].filter((s) => x.p.getAttribute(`JOINTS_${s}`)) : [];
    x.P = new Float32Array(N * 3); x.N = new Float32Array(N * 3); x.at = count; count += N;
    for (let i = 0; i < N; i++) {
      const W = new Float64Array(12); if (!skin) for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) W[c * 3 + r] = M[0][c * 4 + r];
      for (const s of sets) { x.p.getAttribute(`JOINTS_${s}`).getElement(i, j); x.p.getAttribute(`WEIGHTS_${s}`).getElement(i, g); for (let q = 0; q < 4; q++) if (g[q] > 0) for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) W[c * 3 + r] += g[q] * M[j[q]][c * 4 + r]; }
      pos.getElement(i, v); for (let r = 0; r < 3; r++) x.P[i * 3 + r] = W[r] * v[0] + W[3 + r] * v[1] + W[6 + r] * v[2] + W[9 + r];
      nor.getElement(i, v); const o = [0, 1, 2].map((r) => W[r] * v[0] + W[3 + r] * v[1] + W[6 + r] * v[2]), l = Math.hypot(...o) || 1; x.N.set(o.map((q) => q / l), i * 3);
    }
  }
  const P = new Float32Array(count * 3), lists = []; for (const x of body) { P.set(x.P, x.at * 3); lists.push(Uint32Array.from(x.p.getIndices().getArray(), (i) => i + x.at)); }
  const I = new Uint32Array(lists.reduce((a, l) => a + l.length, 0)); { let o = 0; for (const l of lists) { I.set(l, o); o += l.length; } }
  const quiet = brushed(slug) || body.some((x) => { const w = x.p.getAttribute('_TILE'); return w && w.getMax([])[0] > 0; }), said = body.some((x) => x.p.getAttribute('_TILE')), keep = !said && body.some((x) => x.def.extras?.paint === 2); // 2: the parts had said what they are; that is only known when the file comes fresh from tools/web.mjs
  if (keep) return console.log(slug.padEnd(12), 'its parts have chosen their tiles: to change them, make it again with tools/web.mjs');
  const ready = !light && body.every((x) => x.def.extras?.paint), ray = ready ? null : tree(P, I), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], P[i]); hi[i % 3] = Math.max(hi[i % 3], P[i]); }
  const tall = hi[1] - lo[1], size = Math.max(...hi.map((x, q) => x - lo[q])), wide = Math.min(tall, size) * 0.3, close = Math.min(tall, size) * 0.035, off = size * 0.0006, stats = {};
  for (const [q, x] of body.entries()) {
    const N = x.P.length / 3, ix = x.p.getIndices().getArray(), weld = new Map(), id = new Uint32Array(N), step = size * 1e-4; let W = 0;
    for (let i = 0; i < N; i++) { const k = `${Math.round(x.P[i * 3] / step)},${Math.round(x.P[i * 3 + 1] / step)},${Math.round(x.P[i * 3 + 2] / step)}`; let w = weld.get(k); if (w === undefined) weld.set(k, w = W++); id[i] = w; }
    const p = new Float64Array(W * 3), m = new Float64Array(W * 3), up = Int32Array.from({ length: W }, (_, i) => i), find = (a) => { while (up[a] !== a) a = up[a] = up[up[a]]; return a; };
    for (let i = 0; i < N; i++) for (let r = 0; r < 3; r++) { p[id[i] * 3 + r] = x.P[i * 3 + r]; m[id[i] * 3 + r] += x.N[i * 3 + r]; }
    for (let i = 0; i < W; i++) { const l = Math.hypot(m[i * 3], m[i * 3 + 1], m[i * 3 + 2]) || 1; for (let r = 0; r < 3; r++) m[i * 3 + r] /= l; }
    // edges: which points belong together, and how the surface bends between them
    const bend = new Float64Array(W), much = new Float64Array(W), area = new Float64Array(W);
    for (let t = 0; t < ix.length; t += 3) {
      const c = [id[ix[t]], id[ix[t + 1]], id[ix[t + 2]]]; up[find(c[0])] = find(c[1]); up[find(c[1])] = find(c[2]); const e = (a, b) => [0, 1, 2].map((r) => p[b * 3 + r] - p[a * 3 + r]), [a, b] = [e(c[0], c[1]), e(c[0], c[2])], s = Math.hypot(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]) / 2; for (const k of c) area[k] += s / 3;
      for (let k = 0; k < 3; k++) { const a = c[k], b = c[(k + 1) % 3]; if (a === b) continue; let d = 0, l = 0; for (let r = 0; r < 3; r++) { const y = p[b * 3 + r] - p[a * 3 + r]; d += (m[b * 3 + r] - m[a * 3 + r]) * y; l += y * y; } if (l < 1e-14) continue; const w = 1, z = d / l; bend[a] += z * w; much[a] += w; bend[b] += z * w; much[b] += w; }
    }
    for (let i = 0; i < W; i++) bend[i] = much[i] ? bend[i] / much[i] : 0;
    // light: rays from every point
    const open = new Float32Array(W), near = new Float32Array(W);
    if (!ready) for (let i = 0; i < W; i++) {
      const nx = m[i * 3], ny = m[i * 3 + 1], nz = m[i * 3 + 2], ax = Math.abs(nx) > 0.9 ? [0, 1, 0] : [1, 0, 0]; let tx = ny * ax[2] - nz * ax[1], ty = nz * ax[0] - nx * ax[2], tz = nx * ax[1] - ny * ax[0]; const l = Math.hypot(tx, ty, tz); tx /= l; ty /= l; tz /= l; const bx = ny * tz - nz * ty, by = nz * tx - nx * tz, bz = nx * ty - ny * tx, turn = (i * 0.7548776662) % 1 * 6.2832, cs = Math.cos(turn), sn = Math.sin(turn); let a = 0, b = 0;
      const ox = p[i * 3] + nx * off, oy = p[i * 3 + 1] + ny * off, oz = p[i * 3 + 2] + nz * off;
      for (const [u0, v0, w] of WAY) { const u = u0 * cs - v0 * sn, v = u0 * sn + v0 * cs, d = ray(ox, oy, oz, tx * u + bx * v + nx * w, ty * u + by * v + ny * w, tz * u + bz * v + nz * w, wide); a += Math.sqrt(d / wide); b += Math.min(1, d / close); }
      open[i] = a / RAYS; near[i] = b / RAYS;
    }
    // smooth a little along the surface: no spots from single rays
    if (!ready) for (const [list, times] of [[open, 2], [near, 1], [bend, 1]]) for (let k = 0; k < times; k++) { const s = Float64Array.from(list, (y) => y * 2), c = new Float64Array(W).fill(2); for (let t = 0; t < ix.length; t++) { const a = id[ix[t]], b = id[ix[t % 3 === 2 ? t - 2 : t + 1]]; s[a] += list[b]; s[b] += list[a]; c[a]++; c[b]++; } for (let i = 0; i < W; i++) list[i] = s[i] / c[i]; }
    // parts: colour, size, material
    const parts = new Map(), uv = x.p.getAttribute('TEXCOORD_0'), wish = x.p.getAttribute('_TILE');
    for (let i = 0; i < N; i++) { const k = find(id[i]); let o = parts.get(k); if (!o) parts.set(k, o = { at: i, n: 0, c: [0, 0, 0], lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] }); const w = area[id[i]] + 1e-12; for (let r = 0; r < 3; r++) { o.lo[r] = Math.min(o.lo[r], x.P[i * 3 + r]); o.hi[r] = Math.max(o.hi[r], x.P[i * 3 + r]); } if (img && uv) { uv.getElement(i, v); const { width: a, height: b } = img.info, e = (Math.min(b - 1, Math.max(0, Math.round(v[1] * b - 0.5))) * a + Math.min(a - 1, Math.max(0, Math.round(v[0] * a - 0.5)))) * 3; for (let r = 0; r < 3; r++) o.c[r] += img.data[e + r] / 255 * w; } o.n += w; }
    for (const [k, o] of parts) {
      const c = o.c.map((y) => y / o.n), a = Math.max(...c), b = Math.min(...c), d = a - b; let h = d < 1e-6 ? 0 : a === c[0] ? ((c[1] - c[2]) / d + 6) % 6 : a === c[1] ? (c[2] - c[0]) / d + 2 : (c[0] - c[1]) / d + 4; const e = o.hi.map((y, r) => y - o.lo[r]);
      const told = wish ? Math.round(wish.getElement(o.at, v)[0] * 64) : 0, own = QUIET[x.kind] ?? 'lacquer', word = told === 31 || quiet && !wish ? 'plain' : told ? LAYERS[told % 32 - 1] + (told > 32 ? ' plain' : '') : quiet ? own : madeOf(slug, x.kind, { h: h * 60, s: a ? d / a : 0, v: a, size: Math.max(...e) / size }, info.deck), plain = word.endsWith('plain'), what = word === 'plain' ? own : word.split(' ')[0]; if (!LAYERS.includes(what)) throw new Error(`${slug}: ${what}?`); const seed = Math.abs(Math.sin(o.lo[0] * 91.7 + o.lo[1] * 47.3 + o.lo[2] * 63.1 + k * 0.37) * 43758.5) % 1;
      o.code = LAYERS.indexOf(what) * 16 + (plain ? 8 : 0) + (Math.max(...e) > size * 0.3 ? 3 : Math.floor(seed * 7)); const name = `${x.kind}:${what}${plain ? ' plain' : ''}`; stats[name] = (stats[name] ?? 0) + o.n;
    }
    x.out = new Uint8Array(N * 4); const old = ready && x.p.getAttribute('COLOR_0'), fine = (y, k) => Math.min(255, Math.round(Math.max(0, Math.min(1, y)) * 255 / k) * k); // few steps: they pack well and nobody sees them
    for (let i = 0; i < N; i++) { const w = id[i]; if (ready) { old.getElement(i, v); for (let q = 0; q < 4; q++) x.out[i * 4 + q] = Math.round(v[q] * 255); x.out[i * 4 + 2] = parts.get(find(w)).code; continue; } x.out[i * 4] = fine(open[w], 5); x.out[i * 4 + 1] = fine(0.5 + 0.5 * Math.tanh(bend[w] * size * 0.011), 5); x.out[i * 4 + 2] = parts.get(find(w)).code; x.out[i * 4 + 3] = fine(near[w], 5); }
  }
  // the file anew: everything that is still used, byte for byte, and the new colours
  const real = J.buffers.findIndex((x) => !x.extensions?.EXT_meshopt_compression?.fallback), spare = J.buffers.findIndex((x) => x.extensions?.EXT_meshopt_compression?.fallback), chunks = []; let end = 0; const put = (b) => { const a = end, pad = Buffer.alloc(Math.ceil(b.length / 4) * 4); pad.set(b); chunks.push(pad); end += pad.length; return a; };
  const mine = new Map(body.map((x) => [x.def, x.out])); for (const m of J.meshes) for (const d of m.primitives) if (d.material !== undefined && J.materials[d.material].name.split(':')[0] !== 'fx') { delete d.attributes._TILE; delete d.attributes.COLOR_0; delete d.attributes.COLOR_1; }
  const used = new Set(); for (const m of J.meshes) for (const d of m.primitives) { for (const a of Object.values(d.attributes)) used.add(a); used.add(d.indices); if (d.extras?.far !== undefined) used.add(d.extras.far); for (const t of d.targets ?? []) for (const a of Object.values(t)) used.add(a); } for (const s of J.skins ?? []) if (s.inverseBindMatrices !== undefined) used.add(s.inverseBindMatrices); for (const a of J.animations ?? []) for (const s of a.samplers) { used.add(s.input); used.add(s.output); }
  const na = new Map(), accessors = []; J.accessors.forEach((a, i) => { if (used.has(i)) { na.set(i, accessors.length); accessors.push(a); } }); const seen = new Set([...accessors.map((a) => a.bufferView), ...(J.images ?? []).map((i) => i.bufferView)]), nv = new Map(), views = []; let room = 0;
  J.bufferViews.forEach((b, i) => { if (!seen.has(i)) return; nv.set(i, views.length); const e = b.extensions?.EXT_meshopt_compression; if (e) { e.byteOffset = put(bin.subarray(e.byteOffset ?? 0, (e.byteOffset ?? 0) + e.byteLength)); b.byteOffset = room; room += Math.ceil(b.byteLength / 4) * 4; } else { b.byteOffset = put(bin.subarray(b.byteOffset ?? 0, (b.byteOffset ?? 0) + b.byteLength)); } views.push(b); });
  for (const a of accessors) a.bufferView = nv.get(a.bufferView); for (const i of J.images ?? []) i.bufferView = nv.get(i.bufferView);
  for (const m of J.meshes) for (const d of m.primitives) { for (const k of Object.keys(d.attributes)) d.attributes[k] = na.get(d.attributes[k]); d.indices = na.get(d.indices); if (d.extras?.far !== undefined) d.extras.far = na.get(d.extras.far); for (const t of d.targets ?? []) for (const k of Object.keys(t)) t[k] = na.get(t[k]); const out = mine.get(d); if (out) {
    const N = out.length / 4, enc = MeshoptEncoder.encodeGltfBuffer(out, N, 4, 'ATTRIBUTES'); views.push({ buffer: spare, byteOffset: room, byteLength: N * 4, byteStride: 4, target: 34962, extensions: { EXT_meshopt_compression: { buffer: real, byteOffset: put(enc), byteLength: enc.length, byteStride: 4, count: N, mode: 'ATTRIBUTES' } } }); room += N * 4;
    accessors.push({ bufferView: views.length - 1, componentType: 5121, normalized: true, count: N, type: 'VEC4' }); d.attributes.COLOR_0 = accessors.length - 1; d.extras = { ...d.extras, paint: said ? 2 : 1 }; } }
  for (const s of J.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = na.get(s.inverseBindMatrices); for (const a of J.animations ?? []) for (const s of a.samplers) { s.input = na.get(s.input); s.output = na.get(s.output); }
  J.accessors = accessors; J.bufferViews = views; J.buffers[real].byteLength = end; J.buffers[spare].byteLength = room;
  let t = Buffer.from(JSON.stringify(J)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + t.length + end, 8); head.writeUInt32LE(t.length, 12); head.write('JSON', 16); mid.writeUInt32LE(end, 0); mid.writeUInt32LE(0x004E4942, 4);
  const out = Buffer.concat([head, t, mid, ...chunks]); fs.writeFileSync(f, out); const total = Object.values(stats).reduce((a, b) => a + b, 0);
  console.log(slug.padEnd(12), `${(file.length / 1e6).toFixed(2)} -> ${(out.length / 1e6).toFixed(2)} MB`, Object.entries(stats).sort((a, b) => b[1] - a[1]).map(([k, x]) => `${k} ${Math.round(100 * x / total)}%`).join(', '));
}

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const names = process.argv.slice(2).filter((a) => !a.includes('=')), light = process.argv.includes('light=1'), again = light || process.argv.includes('again=1') || names.length > 0;
  for (const s of names.length ? names : fs.readdirSync(root).filter((s) => fs.existsSync(path.join(root, s, `${s}_web.glb`)))) {
    if (!again) { const b = fs.openSync(path.join(root, s, `${s}_web.glb`)), h = Buffer.alloc(20); fs.readSync(b, h, 0, 20, 0); const t = Buffer.alloc(h.readUInt32LE(12)); fs.readSync(b, t, 0, t.length, 20); fs.closeSync(b); if (/"paint":[12]/.test(t)) continue; }
    await paint(s, light);
  }
}

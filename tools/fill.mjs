// The gaps between the pieces of a colour picture are black. Seen small, the picture is read coarsely, and the black runs into every piece: figures on the table
// get dark and dirty. This fills the gaps with the colours beside them, in the light model only, from the picture of the full one.
//   node tools/fill.mjs [slug ...]      no names = every monster whose picture still has black gaps
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';

const root = path.resolve(import.meta.dirname, '../assets/monsters'), S = 2048;
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
export async function fill(slug, quality = 84) {
  const f = path.join(root, slug, `${slug}_web.glb`), file = fs.readFileSync(f), n = file.readUInt32LE(12), J = JSON.parse(file.subarray(20, 20 + n)), bin = file.subarray(28 + n, 28 + n + file.readUInt32LE(20 + n)), full = await io.read(path.join(root, slug, `${slug}.glb`));
  const mats = full.getRoot().listMaterials().filter((m) => m.getBaseColorTexture()), tex = new Set(mats.map((m) => m.getBaseColorTexture())); if (tex.size !== 1 || J.asset.extras?.filled) return null;
  const { data } = await sharp(Buffer.from([...tex][0].getImage())).removeAlpha().resize(S, S).raw().toBuffer({ resolveWithObject: true }), mask = new Uint8Array(S * S), v = [];
  for (const m of full.getRoot().listMeshes()) for (const p of m.listPrimitives()) { if (!p.getMaterial()?.getBaseColorTexture()) continue; const uv = p.getAttribute('TEXCOORD_0'), I = p.getIndices().getArray(), U = new Float32Array(uv.getCount() * 2); for (let i = 0; i < uv.getCount(); i++) { uv.getElement(i, v); U[i * 2] = v[0] * S - 0.5; U[i * 2 + 1] = v[1] * S - 0.5; }
    for (let t = 0; t < I.length; t += 3) { const [ax, ay, bx, by, cx, cy] = [0, 1, 2].flatMap((k) => [U[I[t + k] * 2], U[I[t + k] * 2 + 1]]), D = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); if (!D) continue;
      for (let y = Math.max(0, Math.floor(Math.min(ay, by, cy))); y <= Math.min(S - 1, Math.ceil(Math.max(ay, by, cy))); y++) for (let x = Math.max(0, Math.floor(Math.min(ax, bx, cx))); x <= Math.min(S - 1, Math.ceil(Math.max(ax, bx, cx))); x++) { const a = ((bx - x) * (cy - y) - (by - y) * (cx - x)) / D, b = ((cx - x) * (ay - y) - (cy - y) * (ax - x)) / D; if (a > -0.02 && b > -0.02 && a + b < 1.02) mask[y * S + x] = 1; } } }
  // coarser and coarser pictures of what is painted, then back: every gap takes the colour of the finest one that knows something there
  const levels = [{ s: S, c: Float32Array.from(data, (x, i) => x * mask[(i / 3) | 0]), w: Float32Array.from(mask) }]; while (levels.at(-1).s > 1) { const { s, c, w } = levels.at(-1), h = s / 2, C = new Float32Array(h * h * 3), W = new Float32Array(h * h); for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const i = y * s + x, o = (y >> 1) * h + (x >> 1); W[o] += w[i]; for (let q = 0; q < 3; q++) C[o * 3 + q] += c[i * 3 + q]; } for (let i = 0; i < W.length; i++) if (W[i] > 1) { for (let q = 0; q < 3; q++) C[i * 3 + q] /= W[i]; W[i] = 1; } levels.push({ s: h, c: C, w: W }); }
  for (let l = levels.length - 2; l >= 0; l--) { const { s, c, w } = levels[l], up = levels[l + 1]; for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const i = y * s + x; if (w[i] >= 1) continue; const o = (y >> 1) * up.s + (x >> 1); for (let q = 0; q < 3; q++) c[i * 3 + q] = c[i * 3 + q] + up.c[o * 3 + q] * (1 - w[i]); w[i] = 1; } }
  const im = J.images[J.textures[J.materials.find((m) => m.pbrMetallicRoughness?.baseColorTexture).pbrMetallicRoughness.baseColorTexture.index].extensions?.EXT_texture_webp?.source ?? J.textures[J.materials.find((m) => m.pbrMetallicRoughness?.baseColorTexture).pbrMetallicRoughness.baseColorTexture.index].source], wide = (await sharp(bin.subarray(J.bufferViews[im.bufferView].byteOffset ?? 0, (J.bufferViews[im.bufferView].byteOffset ?? 0) + J.bufferViews[im.bufferView].byteLength)).metadata()).width; // as large as the old one
  const pic = await sharp(Buffer.from(Uint8Array.from(levels[0].c, (x) => Math.round(x))), { raw: { width: S, height: S, channels: 3 } }).resize(wide, wide, { kernel: 'mitchell' }).webp({ quality }).toBuffer();
  // the file again, with this picture in the place of the old one
  const chunks = []; let end = 0;
  const real = im.bufferView, bv = J.bufferViews, list = bv.map((b, i) => { const e = b.extensions?.EXT_meshopt_compression ?? b; return { i, e, at: e.byteOffset ?? 0, n: e.byteLength }; }).sort((a, b) => a.at - b.at), main = (bv[real].buffer ?? 0);
  for (const b of list) { if (!bv[b.i].extensions?.EXT_meshopt_compression && bv[b.i].buffer !== main) continue; const data = b.i === real ? pic : bin.subarray(b.at, b.at + b.n), pad = Buffer.alloc(Math.ceil(data.length / 4) * 4); pad.set(data); b.e.byteOffset = end; b.e.byteLength = data.length; chunks.push(pad); end += pad.length; }
  J.buffers[main].byteLength = end; J.asset.extras = { ...J.asset.extras, filled: 1 };
  let t = Buffer.from(JSON.stringify(J)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + t.length + end, 8); head.writeUInt32LE(t.length, 12); head.write('JSON', 16); mid.writeUInt32LE(end, 0); mid.writeUInt32LE(0x004E4942, 4);
  const out = Buffer.concat([head, t, mid, ...chunks]); fs.writeFileSync(f, out); console.log(slug.padEnd(12), 'picture filled:', `${(file.length / 1e6).toFixed(2)} -> ${(out.length / 1e6).toFixed(2)} MB`); return out.length - file.length;
}
if (process.argv[1] === import.meta.filename) for (const s of process.argv[2] ? process.argv.slice(2) : fs.readdirSync(root).filter((s) => fs.existsSync(path.join(root, s, `${s}_web.glb`)))) await fill(s);

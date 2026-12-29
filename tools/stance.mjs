// A monster that stands differently from now on (the stance in its script has changed, not its body): takes how the bones rest over from the draft, so that graft.mjs can follow with all its clips.
//   node tools/stance.mjs <slug ...> [from=build/new]
// The body itself must be the same: it compares where every bone was bound to the skin, and stops if one of them has moved.
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';

const root = path.resolve(import.meta.dirname, '..'), args = process.argv.slice(2), from = args.find((a) => a.startsWith('from='))?.slice(5) ?? 'build/new';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
// Where the bones were bound to each other: the skin of a pressed model has a measure of its own, so each bone is seen from the one it hangs on.
const inv = (m) => { const [a, b, c, , d, e, f, , g, h, i, , x, y, z] = m, D = a * (e * i - f * h) - d * (b * i - c * h) + g * (b * f - c * e), r = [(e * i - f * h) / D, (c * h - b * i) / D, (b * f - c * e) / D, 0, (f * g - d * i) / D, (a * i - c * g) / D, (c * d - a * f) / D, 0, (d * h - e * g) / D, (b * g - a * h) / D, (a * e - b * d) / D, 0]; return [...r, -(r[0] * x + r[4] * y + r[8] * z), -(r[1] * x + r[5] * y + r[9] * z), -(r[2] * x + r[6] * y + r[10] * z), 1]; };
const mul = (p, q) => { const o = []; for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o.push(p[r] * q[c * 4] + p[4 + r] * q[c * 4 + 1] + p[8 + r] * q[c * 4 + 2] + p[12 + r] * q[c * 4 + 3]); return o; };
const bound = (doc) => { const s = doc.getRoot().listSkins()[0], I = s.getInverseBindMatrices(), M = new Map(s.listJoints().map((n, i) => [n.getName(), I.getElement(i, [])])), out = new Map(); for (const n of s.listJoints()) { const p = n.getParentNode()?.getName(); if (M.has(p)) out.set(n.getName(), mul(M.get(p), inv(M.get(n.getName())))); } return out; };

for (const slug of args.filter((a) => !a.includes('='))) {
  const file = path.join(root, 'assets/monsters', slug, `${slug}_web.glb`), was = fs.readFileSync(file), n = was.readUInt32LE(12), J = JSON.parse(was.subarray(20, 20 + n)), draft = await io.read(path.join(root, from, `${slug}.glb`)), a = bound(await io.readBinary(new Uint8Array(was))), b = bound(draft), body = (x) => !/^fx/.test(x);
  let far = 0; for (const [name, m] of a) if (body(name)) { if (!b.has(name)) throw new Error(`${slug}: the bone ${name} is gone, build it anew`); far = Math.max(far, ...m.map((x, i) => Math.abs(x - b.get(name)[i]))); }
  if (far > 2e-3) throw new Error(`${slug}: the body has changed by ${far.toFixed(4)}, build it anew`);
  let most = 0; const own = new Map(draft.getRoot().listSkins()[0].listJoints().map((x) => [x.getName(), x]));
  for (const x of J.nodes) { const y = body(x.name) && a.has(x.name) && own.get(x.name); if (!y) continue; const r = y.getRotation(), q = x.rotation ?? [0, 0, 0, 1]; most = Math.max(most, 2 * Math.acos(Math.min(1, Math.abs(r.reduce((s, v, i) => s + v * q[i], 0)))) * 57.3); x.rotation = r; x.translation = y.getTranslation(); }
  let text = Buffer.from(JSON.stringify(J)); text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 32)]); const rest = was.subarray(20 + n), head = Buffer.alloc(20); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + text.length + rest.length, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
  fs.writeFileSync(file, Buffer.concat([head, text, rest])); console.log(`${slug.padEnd(12)} bound alike to ${(far * 1000).toFixed(2)} mm, turned by at most ${most.toFixed(1)} degrees`);
}

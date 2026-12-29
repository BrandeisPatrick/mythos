// A link as a square of dots (QR code), so that a phone can take it from another screen with its camera. Bytes only, level M, versions 1 to 6: up to 106 letters.
//   qr('https://...')  rows of true (dark) and false, without the quiet edge;  qrImage(text)  an SVG element with it
const DATA = [[16, 10, 1], [28, 16, 1], [44, 26, 1], [32, 18, 2], [43, 24, 2], [27, 16, 4]]; // for each version: data and correction in a block, number of blocks
const EXP = [], LOG = []; for (let i = 0, x = 1; i < 255; i++) { EXP[i] = x; LOG[x] = i; x = x & 128 ? (x << 1) ^ 285 : x << 1; }
const times = (a, b) => (a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0);
function correction(data, n) { // Reed and Solomon: what is left after dividing by the product of (x - 2^i)
  let g = [1]; for (let i = 0; i < n; i++) g = [...g, 0].map((c, k) => c ^ times(g[k - 1] ?? 0, EXP[i]));
  const r = [...data, ...Array(n).fill(0)]; for (let i = 0; i < data.length; i++) { const q = r[i]; if (q) g.forEach((c, k) => { r[i + k] ^= times(c, q); }); } return r.slice(data.length);
}
const MASK = [(y, x) => (y + x) % 2, (y) => y % 2, (y, x) => x % 3, (y, x) => (y + x) % 3, (y, x) => ((y >> 1) + Math.floor(x / 3)) % 2, (y, x) => ((y * x) % 2) + ((y * x) % 3), (y, x) => (((y * x) % 2) + ((y * x) % 3)) % 2, (y, x) => (((y + x) % 2) + ((y * x) % 3)) % 2];

export function qr(text) {
  const bytes = [...new TextEncoder().encode(text)], v = DATA.findIndex(([d, , b]) => d * b >= bytes.length + 2) + 1; if (!v) throw new Error('Too long for this code');
  const [size, more, blocks] = DATA[v - 1], room = size * blocks, n = 17 + 4 * v;
  const bits = [4, bytes.length, ...bytes].flatMap((x, i) => [...x.toString(2).padStart(i ? 8 : 4, '0')].map(Number)); for (let i = 0; i < 4 && bits.length < room * 8; i++) bits.push(0); while (bits.length % 8) bits.push(0);
  const data = []; for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2)); for (let i = 0; data.length < room; i++) data.push(i % 2 ? 17 : 236);
  const parts = Array.from({ length: blocks }, (_, i) => data.slice(i * size, (i + 1) * size)), ends = parts.map((p) => correction(p, more)), stream = [];
  for (const [l, k] of [[parts, size], [ends, more]]) for (let i = 0; i < k; i++) for (const p of l) stream.push(p[i]);

  // What always stands there: three eyes, one small one, the ruler, room for the note about level and mask.
  const at = Array.from({ length: n }, () => Array(n).fill(null)), put = (y, x, on) => { if (y >= 0 && x >= 0 && y < n && x < n) at[y][x] = !!on; };
  for (const [cy, cx] of [[3, 3], [3, n - 4], [n - 4, 3]]) for (let y = -4; y < 5; y++) for (let x = -4; x < 5; x++) { const r = Math.max(Math.abs(y), Math.abs(x)); put(cy + y, cx + x, r !== 2 && r !== 4); }
  if (v > 1) for (let y = -2; y < 3; y++) for (let x = -2; x < 3; x++) put(n - 7 + y, n - 7 + x, Math.max(Math.abs(y), Math.abs(x)) !== 1);
  for (let i = 8; i < n - 8; i++) { put(6, i, i % 2 === 0); put(i, 6, i % 2 === 0); }
  const note = (g, mask) => { let r = mask; for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >> 9) * 0x537); const f = ((mask << 10) | r) ^ 0x5412, bit = (i) => !!((f >> i) & 1);
    for (let i = 0; i < 6; i++) g[i][8] = bit(i); g[7][8] = bit(6); g[8][8] = bit(7); g[8][7] = bit(8); for (let i = 9; i < 15; i++) g[8][14 - i] = bit(i);
    for (let i = 0; i < 8; i++) g[8][n - 1 - i] = bit(i); for (let i = 8; i < 15; i++) g[n - 15 + i][8] = bit(i); g[n - 8][8] = true; return g; };
  const fixed = note(at.map((r) => [...r]), 0).map((r) => r.map((x) => x !== null)), way = [];
  for (let right = n - 1, up = true; right > 0; right -= 2, up = !up) { if (right === 6) right--; for (let i = 0; i < n; i++) for (const x of [right, right - 1]) { const y = up ? n - 1 - i : i; if (!fixed[y][x]) way.push([y, x]); } }

  // Of the eight masks the one with the fewest long lines and blocks.
  const ugly = (g) => { let p = 0; for (const l of [g, g[0].map((_, x) => g.map((r) => r[x]))]) for (const r of l) { let run = 1; for (let i = 1; i <= n; i++) if (i < n && r[i] === r[i - 1]) run++; else { if (run > 4) p += run - 2; run = 1; } p += 40 * [...r.map(Number).join('').matchAll(/(?=10111010000|00001011101)/g)].length; }
    let dark = 0; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { dark += g[y][x]; if (y && x && g[y][x] === g[y - 1][x] && g[y][x] === g[y][x - 1] && g[y][x] === g[y - 1][x - 1]) p += 3; } return p + 10 * Math.floor(Math.abs((dark / n / n) * 20 - 10)); };
  return MASK.map((m, k) => { const g = note(at.map((r) => [...r]), k); way.forEach(([y, x], i) => { g[y][x] = !!((stream[i >> 3] >> (7 - (i & 7))) & 1) !== (m(y, x) === 0); }); return [ugly(g), g]; }).sort((a, b) => a[0] - b[0])[0][1];
}
export function qrImage(text) {
  const g = qr(text), n = g.length + 8, s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  s.setAttribute('viewBox', `0 0 ${n} ${n}`); s.setAttribute('shape-rendering', 'crispEdges'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', 'QR code of the link');
  p.setAttribute('d', g.flatMap((r, y) => r.map((on, x) => (on ? `M${x + 4} ${y + 4}h1v1h-1z` : ''))).join('')); s.append(p); return s;
}

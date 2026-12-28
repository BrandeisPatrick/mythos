// The pictures of the Home Screen version, in assets/home: the icon (the gold star of our card back, drawn anew so that it is sharp at every size)
// and the start pictures (the first picture of index.html: ground, pile of cards, name), which iOS shows only when one fits the screen dot for dot.
//   node tools/home-art.mjs        writes the files and prints the lines for index.html
import fs from 'node:fs'; import path from 'node:path'; import sharp from 'sharp'; import { icon } from './home-icon.mjs';
const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'assets/home'); fs.mkdirSync(out, { recursive: true });

// ---- the icon
for (const [name, size, part] of [['icon-180', 180, 0.92], ['icon-192', 192, 0.92], ['icon-512', 512, 0.92], ['mask-512', 512, 0.76]]) await sharp(Buffer.from(icon(part)), { density: 72 }).resize(size, size).flatten({ background: '#17226b' }).png({ compressionLevel: 9, palette: size > 200, colours: 256 }).toFile(path.join(out, `${name}.png`));

// ---- the start pictures. [short side, long side, dots to a point]: the folding phone closed and open first, then the other iPhones
const SCREENS = [[466, 678, 3], [669, 951, 3], [440, 956, 3], [420, 912, 3], [402, 874, 3], [430, 932, 3], [393, 852, 3], [428, 926, 3], [390, 844, 3], [375, 812, 3], [414, 896, 2]], lines = [];
const back = path.join(root, 'assets/cards/back.webp'), alpha = await sharp(path.join(root, 'assets/ui/logo.webp')).ensureAlpha().extractChannel(3).raw().toBuffer({ resolveWithObject: true });
const word = await sharp({ create: { width: alpha.info.width, height: alpha.info.height, channels: 3, background: '#fff' } }).joinChannel(alpha.data, { raw: { width: alpha.info.width, height: alpha.info.height, channels: 1 } }).png().toBuffer();
async function start(w, h, k) { // the same sums as #boot in index.html
  const tall = h > w, small = Math.min(w, h), pw = Math.max(62, Math.min(0.19 * small, 104)), ph = (pw * 86) / 59, ww = Math.min((tall ? 0.66 : 0.4) * w, 330), wh = (ww * 101) / 360, gap = Math.max(18, Math.min(0.04 * w, 44));
  const cx = tall ? w / 2 : (w - pw - gap - ww) / 2 + pw / 2, cy = tall ? (h - ph - gap - wh) / 2 + ph / 2 : h / 2, wx = tall ? (w - ww) / 2 : cx + pw / 2 + gap, wy = tall ? cy + ph / 2 + gap : (h - wh) / 2, D = Math.PI / 180, W = Math.round(w * k), H = Math.round(h * k);
  const card = await sharp(back).resize(Math.round(pw * k), Math.round(ph * k), { fit: 'fill' }).png().toBuffer(), l = [];
  const one = await sharp(card).rotate(-7, { background: '#0000' }).png().toBuffer({ resolveWithObject: true });
  for (let i = 0; i < 5; i++) { const x = i * 2.2, y = i * -2.6, X = x * Math.cos(-7 * D) - y * Math.sin(-7 * D), Y = x * Math.sin(-7 * D) + y * Math.cos(-7 * D); l.push({ input: one.data, left: Math.round((cx + X) * k - one.info.width / 2), top: Math.round((cy + Y) * k - one.info.height / 2) }); }
  l.push({ input: await sharp(word).resize(Math.round(ww * k), Math.round(wh * k), { fit: 'fill' }).png().toBuffer(), left: Math.round(wx * k), top: Math.round(wy * k) });
  const ground = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(${W / 2} ${H * 0.46}) scale(${W * 0.7} ${H * 0.9})"><stop offset="0" stop-color="#252c44"/><stop offset="1" stop-color="#060815"/></radialGradient></defs><rect width="100%" height="100%" fill="url(#g)"/></svg>`;
  const name = `start-${W}x${H}.png`; await sharp(Buffer.from(ground)).composite(l).flatten({ background: '#060815' }).png({ compressionLevel: 9, palette: true, colours: 128, dither: 0.6 }).toFile(path.join(out, name)); return name;
}
lines.push(...await Promise.all(SCREENS.flatMap(([a, b, k]) => [[b, a, 'landscape'], [a, b, 'portrait']].map(async ([w, h, way]) => `<link rel="apple-touch-startup-image" media="(device-width:${a}px) and (device-height:${b}px) and (-webkit-device-pixel-ratio:${k}) and (orientation:${way})" href="assets/home/${await start(w, h, k)}">`))));
console.log(lines.join('\n'));

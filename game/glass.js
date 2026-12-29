// Glass that bends what lies behind it, for the pages round the duel, where no table is drawn: the same rim as game/lens.js, as a picture of shifts that the browser lays over the background.
// Chrome, Edge and Android can do that. Safari and Firefox cannot: there lobby.css draws the pane with its lit rim and a little blur, and nothing else changes.
const bends = 'chrome' in window || /Chrom(e|ium)\//.test(navigator.userAgent), SVG = 'http://www.w3.org/2000/svg', made = new Set(), SPAN = 64;
let box;
function map(w, h, r) { // red: how far to the side, green: how far up or down
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), p = g.createImageData(w, h), thick = Math.min(18, Math.min(w, h) / 2.4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const qx = x + 0.5 - w / 2, qy = y + 0.5 - h / 2, ax = Math.abs(qx) - w / 2 + r, ay = Math.abs(qy) - h / 2 + r, out = Math.hypot(Math.max(ax, 0), Math.max(ay, 0)), deep = r - out - Math.min(Math.max(ax, ay), 0);
    const t = Math.max(0, Math.min(1, 1 - deep / thick)), k = (1 - Math.sqrt(1 - t * t * 0.98)) * thick * 1.7; let nx = 0, ny = 0; if (ax > 0 && ay > 0) { nx = ax / out; ny = ay / out; } else if (ax > ay) nx = 1; else ny = 1;
    const i = (y * w + x) * 4; p.data[i] = 127.5 - (Math.sign(qx) * nx * k * 255) / SPAN; p.data[i + 1] = 127.5 - (Math.sign(qy) * ny * k * 255) / SPAN; p.data[i + 2] = 128; p.data[i + 3] = 255;
  }
  g.putImageData(p, 0, 0); return c.toDataURL();
}
function shape(e) {
  const w = Math.round(e.offsetWidth), h = Math.round(e.offsetHeight); if (!w || !h) return; const r = Math.min(parseFloat(getComputedStyle(e).borderTopLeftRadius) || 1, w / 2, h / 2), id = `lens-${w}-${h}-${Math.round(r)}`;
  if (!made.has(id)) {
    made.add(id); if (!box) { box = document.createElementNS(SVG, 'svg'); box.setAttribute('width', 0); box.setAttribute('height', 0); box.style.cssText = 'position:absolute;pointer-events:none'; document.body.append(box); }
    const f = document.createElementNS(SVG, 'filter'); for (const [k, v] of Object.entries({ id, x: 0, y: 0, width: w, height: h, filterUnits: 'userSpaceOnUse', primitiveUnits: 'userSpaceOnUse', 'color-interpolation-filters': 'sRGB' })) f.setAttribute(k, v);
    f.innerHTML = `<feImage href="${map(w, h, r)}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none" result="m"/><feGaussianBlur in="SourceGraphic" stdDeviation="${e.dataset.soft ?? 1.2}" result="s"/><feDisplacementMap in="s" in2="m" scale="${SPAN}" xChannelSelector="R" yChannelSelector="G"/>`; box.append(f);
  }
  e.style.backdropFilter = `url(#${id}) var(--after)`;
}
// Only strong devices bend: the others get a little blur, weak ones a plain tinted pane (lobby.css).
export function glass(root = document) {
  if (!bends) return; const see = new ResizeObserver((l) => { if (document.documentElement.dataset.tier === 'strong') for (const x of l) shape(x.target); });
  for (const e of root.querySelectorAll('.glass')) see.observe(e);
}

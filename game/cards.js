// Cards on the table: thrown, turned over, stacked. They are kept cheap, so that the monsters get the power of the device:
// a thin slab (blender/card.py) with one picture. The metal frame is a photograph of the Blender model, light included.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { DECK, ELEMENT, BASE, short, scene, artOf, emblemOf, drawn } from '../viewer/look.js';
import { pieces } from '../viewer/signs.js';

const DIR = 'assets/cards/', W = 437, H = 636, U = W / 5.9, X = (x) => W / 2 + x * U, Y = (y) => H / 2 - y * U; // the units of blender/card.py
const SIGN = { atk: 'M20.5 3.5l-1 5.2-9 9-4.2-4.2 9-9zM4 13l7 7M7 17l-3.5 3.5', def: 'M12 3l7.5 2.6v5.7c0 4.7-3.2 7.9-7.5 9.7-4.3-1.8-7.5-5-7.5-9.7V5.6z', spell: 'M12 3l2.1 6.900L21 12l-6.900 2.100L12 21l-2.100-6.900L3 12l6.900-2.100z', heart: 'M12 20.500C5 15.500 3 12.200 3 8.900 3 6.200 5.100 4 7.700 4c1.700 0 3.300.9 4.300 2.400C13 4.900 14.600 4 16.300 4 18.900 4 21 6.200 21 8.900c0 3.300-2 6.600-9 11.600z', trap: 'M5 5h14v14H5zM12 7.500l3 4.500-3 4.500-3-4.500z' };
const mixed = (a, b, k) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;
const letters = Promise.all(['700 42px Eczar', '700 42px Asap'].map((f) => document.fonts?.load?.(f).catch(() => {}))); // the cards are painted again once they are there
export const THICK = 0.05;
const GLOW = 0.3; // the picture stays readable in the shade

export function createCards(loader, { small = false } = {}) {
  const images = new Map(), faces = new Map(), k = small ? 0.6 : 1;
  const image = (src) => { if (!images.has(src)) images.set(src, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; })); return images.get(src); };
  // Two materials: the front, and the back with the edge. Until the slab has arrived a plain box stands in for it.
  const slab = new THREE.BoxGeometry(1.866, THICK, 2.72); slab.clearGroups(); slab.addGroup(12, 6, 0); slab.addGroup(0, 12, 1); slab.addGroup(18, 18, 1);
  loader.loadAsync(DIR + 'card.glb').then((g) => {
    const part = {}; g.scene.traverse((o) => { if (o.isMesh) part[o.material.name] = o.geometry; });
    slab.copy(mergeGeometries([part.front, part.back], true));
  }).catch(() => {});
  const plain = (map) => new THREE.MeshLambertMaterial({ map, color: '#c4c9d6', emissive: '#fff', emissiveMap: map, emissiveIntensity: GLOW });
  const sheet = () => { const c = document.createElement('canvas'), t = new THREE.CanvasTexture(c), g = c.getContext('2d'); c.width = Math.round(W * k); c.height = Math.round(H * k); g.scale(k, k); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return [g, t]; };
  const [gb, tb] = sheet(), back = plain(tb); gb.fillStyle = '#1b2570'; gb.fillRect(0, 0, W, H); image(DIR + 'back.webp').then((i) => { if (i) { gb.drawImage(i, 0, 0, W, H); tb.needsUpdate = true; } });

  // The front of a monster or a spell. x: { slug, name, level, atk, defense, deck, attribute, card } or { kind, name, deck, trap }
  function front(x) {
    const key = x.slug ?? `${x.kind} ${x.deck}`; if (faces.has(key)) return faces.get(key);
    const [g, t] = sheet(), m = plain(t), ace = x.level >= 7, body = x.slug || !drawn(x.kind, x.deck); faces.set(key, m); m.userData.deck = x.deck; // body: something that stands before a place
    const own = x.extra ? '#d89a22' : body || x.kind === 'way' ? (DECK[x.deck] ?? ['#666'])[0] : x.trap ? '#9c2f6e' : '#1f8a80', [g1, g2] = x.slug ? ELEMENT[x.attribute] ?? ELEMENT.LIGHT : x.trap ? ['#f3b8d8', '#7a2458'] : ['#b5ede2', '#0f5f5c'];
    const draw = (far, near, over) => {
      const [l, u, w, h] = ace ? [X(-2.72), Y(4.07), 5.44 * U, 8.14 * U] : [X(-2.44), Y(3.78), 4.88 * U, 6.52 * U], b = g.createLinearGradient(0, 0, W, H); b.addColorStop(0, mixed(own, '#fff', 0.38)); b.addColorStop(0.45, own); b.addColorStop(1, mixed(own, '#000', 0.22)); g.fillStyle = b; g.fillRect(0, 0, W, H);
      g.save(); g.beginPath(); g.roundRect(l, u, w, h, 14); g.clip(); g.fillStyle = g2; g.fillRect(l, u, w, h);
      if (far) { const q = Math.max(w / far.width, h / far.height); g.drawImage(far, W / 2 - (far.width * q) / 2, u + (h - far.height * q) / 2, far.width * q, far.height * q); }
      if (body) { const o = g.createRadialGradient(W / 2, u + h * 0.42, 10, W / 2, u + h * 0.42, h * 0.5); o.addColorStop(0, `${g1}b0`); o.addColorStop(1, `${g1}00`); g.fillStyle = o; g.fillRect(l, u, w, h); }
      if (near) { const [z, at] = x.near ?? [1, 0.5], q = Math.min(w / near.width, h / near.height) * (x.slug ? (ace ? 1.06 : 1.12) * z : 0.8); g.drawImage(near, W / 2 - near.width * q * at, u + (h - near.height * q) / 2 - (ace ? h * 0.05 : h * 0.02), near.width * q, near.height * q); }
      const f = g.createLinearGradient(0, Y(-1.0), 0, Y(ace ? -4.1 : -2.74)); f.addColorStop(0, '#0b102400'); f.addColorStop(1, '#0b1024d9'); g.fillStyle = f; g.fillRect(l, Y(-1.0), w, H); g.restore();
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.font = '700 42px Eczar, Georgia, serif'; g.fillText(short(x), W / 2, Y(ace ? -2.55 : -2.3), w * 0.9);
      const [cx, cy, r] = [X(-2.0), Y(3.23), 0.6 * U], d = g.createRadialGradient(cx - r * 0.3, cy - r * 0.35, 2, cx, cy, r); d.addColorStop(0, '#fff'); d.addColorStop(0.4, g1); d.addColorStop(1, g2); g.fillStyle = d; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill();
      if (over) g.drawImage(over, 0, 0, W, H);
      const sign = (n, sx, sy, size, color) => { g.save(); g.translate(sx - size / 2, sy - size / 2); g.scale(size / 24, size / 24); g.strokeStyle = color; g.lineWidth = 2.2; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(SIGN[n])); g.restore(); };
      if (x.slug) {
        g.font = '700 56px Asap, sans-serif'; g.lineWidth = 6; g.strokeStyle = '#1b203680'; g.strokeText(x.level, cx, cy); g.fillStyle = '#fff'; g.fillText(x.level, cx, cy);
        g.fillStyle = '#1b2036'; g.font = '700 56px Asap, sans-serif'; g.fillText(x.atk, X(-0.95), Y(-3.5)); g.fillText(x.defense, X(1.47), Y(-3.5)); sign('atk', X(-2.02), Y(-3.5), 34, '#1b2036'); sign('def', X(0.42), Y(-3.5), 32, '#1b2036');
      } else { sign(x.trap ? 'trap' : 'spell', cx, cy, 50, '#1b2036'); 
        const bits = pieces(x, x.deck).map((q) => ({ ...q, ink: q.them ? '#b3261e' : '#1b2036' })), room = 4.3 * U; let size = 64; // the effect in a word or a number, as on the card in the hand
        const wide = () => { g.font = `700 ${size}px Asap, sans-serif`; return bits.reduce((n, q) => n + (q.sign ? size * 0.95 : 0) + g.measureText(q.text).width + size * 0.3, -size * 0.3); }; while (wide() > room && size > 24) size -= 2;
        let at = W / 2 - wide() / 2; g.textAlign = 'left'; for (const q of bits) { if (q.sign) { sign(q.sign, at + size * 0.4, Y(-3.5), size * 0.78, q.ink); at += size * 0.95; } g.fillStyle = q.ink; g.fillText(q.text, at, Y(-3.5)); at += g.measureText(q.text).width + size * 0.3; } g.textAlign = 'center';
      }
      t.needsUpdate = true;
    };
    draw(); Promise.all([image(body ? scene(x.deck, ace) : artOf(x.kind, x.deck)), x.slug ? x.card && image(`${BASE}${x.slug}/${x.card}`) : body && image(emblemOf(x.deck)), image(`${DIR}${ace ? 'ace' : 'front'}.webp`), letters]).then(([far, near, over]) => draw(far, near, over));
    return m;
  }

  // One card. face: what is on its front, or nothing for a card whose front nobody may know. Own materials, so that it can fade by itself.
  function make(face) {
    const o = new THREE.Group(), m = [(face ? front(face) : back).clone(), back.clone()], body = new THREE.Mesh(slab, m); body.receiveShadow = true; o.add(body); o.body = body;
    o.shine = (x) => { for (const q of m) q.emissiveIntensity = GLOW + x; };
    o.clear = (x) => { body.visible = x > 0.01; for (const q of m) { q.transparent = x < 1; q.opacity = x; q.depthWrite = x > 0.5; } };
    o.dispose = () => m.forEach((q) => q.dispose());
    return o;
  }
  // A stack of n cards, each one there, none quite straight. down: backs up.
  function stack(n, down) {
    const o = new THREE.InstancedMesh(slab, back, n), q = new THREE.Object3D(), step = THICK * 0.62; o.castShadow = o.receiveShadow = true;
    for (let i = 0; i < n; i++) { const r = Math.sin(i * 127.1 + n) * 43758.5, a = r - Math.floor(r), b = (a * 7.3) % 1; q.position.set((a - 0.5) * 0.05, (i + 0.5) * step, (b - 0.5) * 0.05); q.rotation.set(0, (b - 0.5) * 0.035, down ? Math.PI : 0); q.scale.set(1, 0.62, 1); q.updateMatrix(); o.setMatrixAt(i, q.matrix); }
    o.high = n * step; return o;
  }
  // A new duel: the painted faces of other decks go, with the pictures they were made of.
  function keep(decks) { for (const [key, m] of faces) if (!decks.includes(m.userData.deck)) { m.map.dispose(); m.dispose(); faces.delete(key); } images.clear(); }
  return { make, stack, keep };
}

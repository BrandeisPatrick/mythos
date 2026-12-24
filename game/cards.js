// Cards as real things on the table: thrown, turned over, stacked. The slab and its metalwork come from blender/card.py;
// what differs from card to card (picture, name, values) is painted on the front here.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { DECK, ELEMENT, BASE, SPELLART, short, scene } from '../viewer/look.js';

const DIR = 'assets/cards/', W = 437, H = 636, U = W / 5.9, X = (x) => W / 2 + x * U, Y = (y) => H / 2 - y * U; // the units of blender/card.py
const SIGN = { atk: 'M20.5 3.5l-1 5.2-9 9-4.2-4.2 9-9zM4 13l7 7M7 17l-3.5 3.5', def: 'M12 3l7.5 2.6v5.7c0 4.7-3.2 7.9-7.5 9.7-4.3-1.8-7.5-5-7.5-9.7V5.6z', spell: 'M12 3l2.1 6.900L21 12l-6.900 2.100L12 21l-2.100-6.900L3 12l6.900-2.100z', trap: 'M5 5h14v14H5zM12 7.500l3 4.500-3 4.500-3-4.500z' };
const mixed = (a, b, k) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;
export const THICK = 0.05;
const GLOW = 0.22; // the picture stays readable in the shade

export function createCards(loader) {
  const pictures = new THREE.TextureLoader(), images = new Map(), faces = new Map();
  const load = (file, color) => { const t = pictures.load(DIR + file); t.flipY = false; t.anisotropy = 8; if (color) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const image = (src) => { if (!images.has(src)) images.set(src, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; })); return images.get(src); };
  // Until the slab has arrived a plain box stands in for it.
  const slab = new THREE.BoxGeometry(1.866, THICK, 2.72); slab.clearGroups(); slab.addGroup(12, 6, 0); slab.addGroup(18, 6, 1); slab.addGroup(0, 12, 2); slab.addGroup(24, 12, 2);
  loader.loadAsync(DIR + 'card.glb').then((g) => {
    const part = {}; g.scene.traverse((o) => { if (o.isMesh) part[o.material.name] = o.geometry; });
    slab.copy(mergeGeometries([part.front, part.back, part.edge].map((x) => (x.index ? x : x.toIndexed?.() ?? x)), true));
  }).catch(() => {});
  const relief = (n) => { const m = load(`${n}_m.webp`); return { normalMap: load(`${n}_n.webp`), roughnessMap: m, metalnessMap: m, aoMap: m, metalness: 1, roughness: 1.5, envMapIntensity: 0.42, color: '#d5d9e3' }; };
  const metal = { front: relief('front'), ace: relief('ace') }, back = new THREE.MeshStandardMaterial({ map: load('back.webp', true), ...relief('back') });
  back.emissive.set('#fff'); back.emissiveMap = back.map; back.emissiveIntensity = 0.1; for (const k of [metal.front, metal.ace, back]) k.aoMap.channel = 0;
  const edge = new THREE.MeshStandardMaterial({ color: '#dfe4ee', metalness: 1, roughness: 0.45, envMapIntensity: 0.5 });

  // Foil: fine rays and small stars, drawn once.
  const foil = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256; g.fillStyle = '#000'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#fff'; g.lineWidth = 1.6;
    for (let i = 0; i < 16; i++) { g.globalAlpha = 0.35; g.beginPath(); g.moveTo(i * 32 - 256, 0); g.lineTo(i * 32, 256); g.moveTo(i * 32, 0); g.lineTo(i * 32 - 256, 256); g.stroke(); }
    g.globalAlpha = 1; g.fillStyle = '#fff'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const x = i * 32, y = j * 32 + (i % 2) * 0, r = (i + j) % 2 ? 4 : 8; for (const [a, b] of [[x, y], [x + 256, y], [x, y + 256], [x + 256, y + 256]]) { g.beginPath(); for (let q = 0; q < 8; q++) { const e = q * Math.PI / 4, k = q % 2 ? r * 0.28 : r; g.lineTo(a + k * Math.cos(e), b + k * Math.sin(e)); } g.fill(); } }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; })();
  const clear = (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })(), places = new Map();
  const place = (src) => { if (!places.has(src)) { const t = pictures.load(src); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; places.set(src, t); } return places.get(src); };
  // The layers lie at different depths: the place far behind, the monster nearer, frame and writing on top. shine: how much foil.
  function layers(m, far, near, shine) {
    const u = { uFar: { value: far }, uNear: { value: near }, uFoil: { value: foil }, uShine: { value: shine } };
    m.onBeforeCompile = (h) => {
      Object.assign(h.uniforms, u);
      h.vertexShader = h.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAcross, vDown, vOut;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAcross = normalMatrix * vec3(1., 0., 0.); vDown = normalMatrix * vec3(0., 0., 1.); vOut = normalMatrix * vec3(0., 1., 0.);');
      h.fragmentShader = h.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vAcross, vDown, vOut; uniform sampler2D uFar, uNear, uFoil; uniform float uShine; vec3 gleam;`)
        .replace('#include <map_fragment>', `vec4 top = texture2D(map, vMapUv); vec3 eye = normalize(vViewPosition), at = vec3(dot(eye, normalize(vAcross)), dot(eye, normalize(vDown)), max(dot(eye, normalize(vOut)), .3));
          vec2 slip = clamp(at.xy / at.z, -1.2, 1.2) * vec2(1. / 1.866, 1. / 2.72); vec4 near = texture2D(uNear, vMapUv - slip * .07);
          vec3 art = mix(texture2D(uFar, .5 + (vMapUv - .5) * .8 - slip * .2).rgb, near.rgb, near.a);
          diffuseColor.rgb *= mix(art, top.rgb * .9, top.a);
          float grain = texture2D(uFoil, vMapUv * vec2(3., 4.4)).r, hue = at.x * 2.6 + at.y * 1.7 + vMapUv.x * .8 + vMapUv.y * 1.3 + grain * .22, band = pow(.5 + .5 * sin(hue * 6.283 * .8), 3.);
          gleam = (.5 + .5 * cos(6.283 * (hue + vec3(0., .33, .67)))) * uShine * (.18 + .82 * grain) * (.25 + band) * mix(1., .3, near.a) * (1. - top.a * .75) * smoothstep(.02, .5, length(at.xy));`)
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = totalEmissiveRadiance * diffuseColor.rgb * (1. - .6 * top.a) + gleam;');
    };
    m.customProgramCacheKey = () => 'card';
  }

  // The front of a monster or a spell. x: { slug, name, level, atk, defense, deck, attribute, card } or { kind, name, deck, trap }
  function front(x) {
    const key = x.slug ?? `${x.kind} ${x.deck}`; if (faces.has(key)) return faces.get(key);
    const sheet = () => { const c = document.createElement('canvas'), t = new THREE.CanvasTexture(c); c.width = W; c.height = H; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [c.getContext('2d'), t]; };
    const [g, t] = sheet(), [n, near] = x.slug ? sheet() : [null, clear], ace = x.level >= 7 || x.kind === 'sign', kind = ace ? 'ace' : 'front';
    const m = new THREE.MeshStandardMaterial({ map: t, emissive: '#fff', emissiveIntensity: GLOW, ...metal[kind] }); faces.set(key, m);
    const own = x.slug ? (DECK[x.deck] ?? ['#666'])[0] : x.trap ? '#9c2f6e' : '#1f8a80', [g1, g2] = x.slug ? ELEMENT[x.attribute] ?? ELEMENT.LIGHT : x.trap ? ['#f3b8d8', '#7a2458'] : ['#b5ede2', '#0f5f5c'];
    layers(m, place(x.slug ? scene(x.deck, ace) : `${SPELLART}${x.kind === 'field' || x.kind === 'sign' ? `${x.kind}_${x.deck.toLowerCase()}` : x.kind}.webp`), near, ace ? 0.5 : x.level >= 5 || x.kind === 'field' ? 0.32 : 0);
    const draw = (im, over) => {
      const [l, u, w, h] = ace ? [X(-2.72), Y(4.07), 5.44 * U, 8.14 * U] : [X(-2.44), Y(3.78), 4.88 * U, 6.52 * U]; g.clearRect(0, 0, W, H);
      if (im) { const k = Math.min(w / im.width, h / im.height) * (ace ? 1.06 : 1.12); n.clearRect(0, 0, W, H); n.shadowColor = '#0000'; const o = n.createRadialGradient(W / 2, u + h * 0.42, 10, W / 2, u + h * 0.42, h * 0.5); o.addColorStop(0, `${g1}b0`); o.addColorStop(1, `${g1}00`); n.fillStyle = o; n.fillRect(0, 0, W, H); n.shadowColor = '#0b102499'; n.shadowBlur = 14; n.shadowOffsetY = 8; n.drawImage(im, W / 2 - (im.width * k) / 2, u + (h - im.height * k) / 2 - (ace ? h * 0.05 : h * 0.02), im.width * k, im.height * k); near.needsUpdate = true; }
      const s = g.createLinearGradient(0, 0, W, H); s.addColorStop(0, mixed(own, '#fff', 0.38)); s.addColorStop(0.45, own); s.addColorStop(1, mixed(own, '#000', 0.22)); g.fillStyle = s; g.beginPath(); g.rect(0, 0, W, H); g.roundRect(l, u, w, h, 14); g.fill('evenodd');
      const f = g.createLinearGradient(0, Y(-1.0), 0, Y(ace ? -4.1 : -2.74)); f.addColorStop(0, '#0b102400'); f.addColorStop(1, '#0b1024d9'); g.save(); g.beginPath(); g.roundRect(l, u, w, h, 14); g.clip(); g.fillStyle = f; g.fillRect(l, Y(-1.0), w, H); g.restore();
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.font = '700 42px Grenze, Georgia, serif'; g.fillText(short(x), W / 2, Y(ace ? -2.55 : -2.3), w * 0.9);
      const [a, b, q] = [X(-2.0), Y(3.23), 0.6 * U], d = g.createRadialGradient(a - q * 0.3, b - q * 0.35, 2, a, b, q); d.addColorStop(0, '#fff'); d.addColorStop(0.4, g1); d.addColorStop(1, g2); g.fillStyle = d; g.beginPath(); g.arc(a, b, q, 0, 7); g.fill();
      if (over) g.drawImage(over, 0, 0, W, H);
      const sign = (k, sx, sy, size, color) => { g.save(); g.translate(sx - size / 2, sy - size / 2); g.scale(size / 24, size / 24); g.strokeStyle = color; g.lineWidth = 2.2; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(SIGN[k])); g.restore(); };
      if (x.slug) {
        g.font = '700 54px Grenze, Georgia, serif'; g.lineWidth = 6; g.strokeStyle = '#1b203680'; g.strokeText(x.level, a, b + 2); g.fillStyle = '#fff'; g.fillText(x.level, a, b + 2);
        g.fillStyle = '#1b2036'; g.font = '700 50px Grenze, Georgia, serif'; g.fillText(x.atk, X(-1.0), Y(-3.53)); g.fillText(x.defense, X(1.42), Y(-3.53)); sign('atk', X(-2.02), Y(-3.5), 34, '#1b2036'); sign('def', X(0.42), Y(-3.5), 32, '#1b2036');
      } else { sign(x.trap ? 'trap' : 'spell', a, b, 50, '#1b2036'); for (const e of [-1.25, 1.25]) sign(x.trap ? 'trap' : 'spell', X(e), Y(-3.5), 38, own); }
      t.needsUpdate = true;
    };
    draw(); Promise.all([x.card && image(`${BASE}${x.slug}/${x.card}`), image(`${DIR}${kind}.webp`), document.fonts?.load?.('700 38px Grenze').catch(() => {})]).then(([im, over]) => draw(im, over));
    return m;
  }

  // One card. face: what is on its front, or nothing for a card whose front nobody may know. Own materials, so that it can fade by itself.
  function make(face) {
    const o = new THREE.Group(), f = face ? front(face) : back, m = [f.clone(), back.clone(), edge.clone()], body = new THREE.Mesh(slab, m); body.castShadow = body.receiveShadow = true; o.add(body); o.body = body;
    if (face) { m[0].onBeforeCompile = f.onBeforeCompile; m[0].customProgramCacheKey = f.customProgramCacheKey; if (face.level >= 7 || face.kind === 'sign') m[2].color.set('#e8ba68'); }
    o.shine = (k) => { m[0].emissiveIntensity = (face ? GLOW : 0.1) + k; m[2].emissive.set('#ffd890'); m[2].emissiveIntensity = k * 0.6; };
    o.clear = (k) => { body.visible = k > 0.01; body.castShadow = k > 0.6; for (const x of m) { x.transparent = k < 1; x.opacity = k; x.depthWrite = k > 0.5; } };
    o.dispose = () => m.forEach((x) => x.dispose());
    return o;
  }
  // A stack of n cards, each one there, none quite straight. down: backs up.
  function stack(n, down) {
    const o = new THREE.InstancedMesh(slab, [back, back, edge], n), q = new THREE.Object3D(), step = THICK * 0.62; o.castShadow = o.receiveShadow = true;
    for (let i = 0; i < n; i++) { const r = Math.sin(i * 127.1 + n) * 43758.5, a = r - Math.floor(r), b = (a * 7.3) % 1; q.position.set((a - 0.5) * 0.05, (i + 0.5) * step, (b - 0.5) * 0.05); q.rotation.set(0, (b - 0.5) * 0.035, down ? Math.PI : 0); q.scale.set(1, 0.62, 1); q.updateMatrix(); o.setMatrixAt(i, q.matrix); }
    o.high = n * step; return o;
  }
  return { front, make, stack };
}

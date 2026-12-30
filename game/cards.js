// Cards on the table: thrown, turned over, stacked. The same print as in the hand (viewer/print.js), painted once on the blank card
// of blender/press.py. A small picture holds the relief, so that the metal of the frame answers to the light and to the turn of the card.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { BASE, scene, spellPainting as artOf, emblemOf, drawn, overOf, paintingOf } from '../viewer/look.js';
import { BADGE, DOT, EDGE, LINE, RIM, ROUND, facts, title } from '../viewer/print.js';
import { frameURL, grade } from './frames.js';

const CAPS = '"Alegreya SC", Georgia, serif', PLAIN = 'Asap, "Segoe UI", system-ui, sans-serif', DIR = 'assets/cards/', W = 440, H = 641, U = W / 100;
const letters = Promise.all(['800 42px "Alegreya SC"', '700 42px Asap'].map((f) => document.fonts?.load?.(f).catch(() => {})));
export const THICK = 0.05;
const GLOW = 0.3; // the picture stays readable in the shade

export function createCards(loader, { small = false } = {}) {
  const images = new Map(), faces = new Map(), reliefs = new Map(), k = small ? 0.6 : 1;
  const image = (src) => { if (!images.has(src)) images.set(src, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; })); return images.get(src); };
  // Two materials: the front, and the back with the edge. Until the slab has arrived a plain box stands in for it.
  const slab = new THREE.BoxGeometry(1.866, THICK, 2.72); slab.clearGroups(); slab.addGroup(12, 6, 0); slab.addGroup(0, 12, 1); slab.addGroup(18, 18, 1);
  loader.loadAsync(DIR + 'card.glb').then((g) => {
    const part = {}; g.scene.traverse((o) => { if (o.isMesh) part[o.material.name] = o.geometry; });
    slab.copy(mergeGeometries([part.front, part.back], true));
  }).catch(() => {});
  // The relief: slope in red and green, metal in blue. The back brings its own (blender/press.py); on every front the frame is a rounded bar of metal round the picture.
  const flat = () => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 0, 255]), 1, 1); t.needsUpdate = true; return t; };
  function bar() {
    const w = 220, h = 320, a = new Uint8Array(w * h * 4), e = (EDGE / 100) * w;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = Math.min(x, w - 1 - x), dy = Math.min(y, h - 1 - y), d = Math.min(dx, dy), on = d < e, s = on ? Math.cos((d / e) * Math.PI) * 0.62 : 0, i = (y * w + x) * 4;
      a[i] = 128 - (dx <= dy ? s * (x < w / 2 ? 1 : -1) * 127 : 0); a[i + 1] = 128 - (dy < dx ? s * (y < h / 2 ? 1 : -1) * 127 : 0); a[i + 2] = on ? 255 : 0; a[i + 3] = 255;
    }
    const t = new THREE.DataTexture(a, w, h); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
  }
  function relief(kind) {
    if (!reliefs.has(kind)) { const u = { value: kind === 'back' ? flat() : bar() }; reliefs.set(kind, u); if (kind === 'back') image(`${DIR}back_r.webp`).then((i) => { if (!i) return; const t = new THREE.Texture(i); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; u.value.dispose(); u.value = t; }); }
    return reliefs.get(kind);
  }
  function plain(map, tRelief) {
    const m = new THREE.MeshLambertMaterial({ map, color: '#c4c9d6', emissive: '#fff', emissiveMap: map, emissiveIntensity: GLOW });
    m.again = () => { const c = m.clone(); return printed(c, tRelief); }; return printed(m, tRelief);
  }
  function printed(m, tRelief) {
    m.customProgramCacheKey = () => 'print';
    m.onBeforeCompile = (s) => {
      s.uniforms.tRelief = tRelief;
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tRelief; float gold;')
        .replace('#include <normal_fragment_maps>', `vec3 rel = texture2D(tRelief, vMapUv).rgb; gold = smoothstep(.6, .95, rel.b); {
          vec2 sl = (rel.rg - .502) * 1.7, s0 = dFdx(vMapUv), s1 = dFdy(vMapUv); vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); float way = sign(s0.x * s1.y - s1.x * s0.y);
          vec3 T = (q0 * s1.y - q1 * s0.y) * way, D = (q1 * s0.x - q0 * s1.x) * way; float a = dot(T, T), b = dot(D, D); if (a > 1e-20 && b > 1e-20) normal = normalize(normal * sqrt(max(.2, 1. - dot(sl, sl))) + T * sl.x / sqrt(a) - D * sl.y / sqrt(b)); }`)
        .replace('#include <opaque_fragment>', `{
          vec3 V = normalize(vViewPosition), R = (vec4(reflect(-V, normal), 0.) * viewMatrix).xyz; float shine = 0.;
          #if NUM_DIR_LIGHTS > 0
            shine = pow(max(dot(normal, normalize(directionalLights[0].direction + V)), 0.), 48.);
          #endif
          float band = pow(.5 + .5 * sin(R.x * 6. + R.z * 4. + vMapUv.y * 3.), 3.);
          outgoingLight += diffuseColor.rgb * gold * (.4 * band + 1.1 * shine) + vec3(1., .97, .9) * shine * .07; }
          #include <opaque_fragment>`);
    };
    return m;
  }
  const sheet = () => { const c = document.createElement('canvas'), t = new THREE.CanvasTexture(c), g = c.getContext('2d'); c.width = Math.round(W * k); c.height = Math.round(H * k); g.scale(k, k); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return [g, t]; };
  const [gb, tb] = sheet(), back = plain(tb, relief('back')); gb.fillStyle = '#f3eee2'; gb.fillRect(0, 0, W, H); gb.fillStyle = '#1b2570'; gb.fillRect(16, 16, W - 32, H - 32); image(DIR + 'back.webp').then((i) => { if (i) { gb.drawImage(i, 0, 0, W, H); tb.needsUpdate = true; } });

  // The front of a monster or a spell. x: a monster as in index.json, or { kind, name, deck }
  function front(x) {
    const key = x.slug ? `${x.slug}${x.extra ? ' waits' : ''}` : `${x.kind} ${x.deck}`; if (faces.has(key)) return faces.get(key);
    const q = facts(x), [g, t] = sheet(), m = plain(t, relief('front')), own = x.slug ? paintingOf(x) : drawn(x.kind, x.deck) && artOf(x.kind, x.deck), over = own && overOf(x); faces.set(key, m); m.userData.deck = x.deck;
    const e = EDGE * U, w = W - 2 * e, h = H - 2 * e, cover = (i) => { const s = Math.max(w / i.width, h / i.height); g.drawImage(i, e + (w - i.width * s) / 2, e + (h - i.height * s) / 2, i.width * s, i.height * s); };
    const fade = (x0, y0, x1, y1, stops) => { const o = g.createLinearGradient(x0, y0, x1, y1); for (const [at, c] of stops) o.addColorStop(at, c); return o; };
    const badge = (color, x, value) => { // a flat label with a white line round it
      const w = 48 * U, h = 22 * U, u = H - 1.5 * U - h; g.beginPath(); g.roundRect(x, u, w, h, h / 2); g.fillStyle = color; g.fill(); g.strokeStyle = LINE; g.lineWidth = 1.7 * U; g.stroke();
      g.textAlign = 'center'; g.font = `700 ${19 * U}px ${PLAIN}`; g.fillStyle = '#fff'; g.fillText(value, x + w / 2, u + h / 2 + 2);
    };
    const draw = (picture, figure, layer, trim) => {
      g.textBaseline = 'middle'; g.fillStyle = q.call?.rim ?? RIM[q.kind]; g.fillRect(0, 0, W, H);
      g.save(); g.beginPath(); g.roundRect(e, e, w, h, ROUND * U); g.clip(); g.fillStyle = '#171a2c'; g.fillRect(e, e, w, h); if (picture) cover(picture);
      if (figure) { const s = Math.min((w * 0.94) / figure.width, (h * 0.72) / figure.height); g.drawImage(figure, (W - figure.width * s) / 2, H * 0.44 - (figure.height * s) / 2, figure.width * s, figure.height * s); }
      g.fillStyle = fade(0, H * 0.58, 0, H, [[0, '#080a1800'], [0.6, '#080a18b8'], [1, '#080a18e6']]); g.fillRect(e, H * 0.58, w, H * 0.42); g.restore();
      g.strokeStyle = '#080914d9'; g.lineWidth = 0.9 * U; g.beginPath(); g.roundRect(e, e, w, h, ROUND * U); g.stroke();
      if(trim) g.drawImage(trim,0,0,W,H);
      if (layer) { const [a, b, c, d] = over.at; g.drawImage(layer, a * U, b * U, c * U, d * U); } // over the frame, but not over the edge of the slab
      const { rows, size } = title(q.name), s = size * U, low = H - (x.slug ? 37 : q.call ? 15 : 8) * U; g.textAlign = 'center'; g.font = `800 ${s}px ${CAPS}`; for (const [d, c] of [[3, '#000c'], [0, '#fff']]) { g.fillStyle = c; rows.forEach((r, i) => g.fillText(r, W / 2, low - s * 0.45 - (rows.length - 1 - i) * s * 0.96 + d)); }
      if (x.slug) { badge(BADGE.atk, 1.5 * U, q.atk); badge(BADGE.def, W - 49.5 * U, q.def); }
      if (q.call) { // the family sign, and on the card that calls its word
        const b = 24 * U, k = b * 0.74 / 24; g.beginPath(); g.roundRect(1.6 * U, 1.6 * U, b, b, 7 * U); g.fillStyle = q.call.rim; g.fill(); g.strokeStyle = LINE; g.lineWidth = 1.7 * U; g.stroke();
        g.save(); g.translate(1.6 * U + b * 0.13, 1.6 * U + b * 0.13); g.scale(k, k); g.lineCap = g.lineJoin = 'round'; g.lineWidth = 2.5; g.strokeStyle = g.fillStyle = '#fff'; g.stroke(new Path2D(q.call.line)); g.fill(new Path2D(q.call.fill)); g.restore();
        if (!x.slug) { g.font = `700 ${7.5 * U}px ${PLAIN}`; g.fillStyle = '#e4d8ff'; g.fillText(q.call.word, W / 2, H - 9 * U); }
      }
      for (let i = 0; i < q.level; i++) { const r = 2.5 * U, x0 = W - 8 * U - i * 6.1 * U; g.beginPath(); g.arc(x0, 8 * U, r, 0, 7); g.fillStyle = DOT; g.fill(); g.strokeStyle = '#0b2036'; g.lineWidth = 0.9 * U; g.stroke(); } // its level, where levels add up
      if (q.cost) { const r = 11 * U, c = 13.5 * U; for (const [d, k] of [[1.7 * U, '#fff'], [0, '#f3c348']]) { g.fillStyle = k; g.beginPath(); g.arc(c, c, r + d, 0, 7); g.fill(); } g.fillStyle = '#2b1a05'; g.font = `700 ${15.5 * U}px ${PLAIN}`; g.fillText(q.cost, c, c + 2); }
      t.needsUpdate = true;
    };
    draw(); Promise.all([image(own || scene(x.deck, x.slug ? x.level >= 7 : true)), own ? null : x.slug ? x.card && image(`${BASE}${x.slug}/${x.card}`) : image(emblemOf(x.deck)), over ? image(over.src) : null, image(frameURL(q.kind,grade(x))), letters]).then((l) => draw(l[0], l[1], l[2], l[3])); // without a painting: the figure before the place it comes from
    return m;
  }

  // The soft dark under a card. It stays on the ground when the card flies, and grows paler.
  const shade = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 64; c.height = 88; g.shadowColor = '#000'; g.shadowBlur = 10; g.shadowOffsetX = 200; g.beginPath(); g.roundRect(-190, 10, 44, 68, 5); g.fill(); /* only its shadow falls into the picture: Safari has no g.filter */ return { geometry: new THREE.PlaneGeometry(2.66, 3.5).rotateX(-Math.PI / 2), material: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: '#0a0c18', transparent: true, opacity: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }) }; })();
  const at = new THREE.Vector3(), axis = new THREE.Vector3(), turn = new THREE.Quaternion(), size = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  // One card. face: what is on its front, or nothing for a card whose front nobody may know. Own materials, so that it can fade by itself.
  function make(face) {
    const o = new THREE.Group(), m = [(face ? front(face) : back).again(), back.again()], body = new THREE.Mesh(slab, m), dark = new THREE.Mesh(shade.geometry, shade.material.clone()); let left = 1; body.receiveShadow = true; o.add(body, dark); o.body = body; dark.renderOrder = 0;
    dark.updateMatrixWorld = () => { const e = o.matrixWorld.elements, high = Math.max(0, e[13] - THICK); at.set(e[12] + 0.03 + high * 0.12, 0.014, e[14] + 0.05); axis.set(e[8], e[9], e[10]); turn.setFromAxisAngle(UP, Math.atan2(axis.x, axis.z)); dark.matrixWorld.compose(at, turn, size.setScalar(1 + high * 0.08)); dark.material.opacity = 0.55 * left / (1 + high * high * 1.5); dark.visible = high < 3 && left > 0.02; m[0].visible = e[5] > -0.98; }; // lying on its face, its front is not drawn
    o.shine = (x) => { for (const q of m) q.emissiveIntensity = GLOW + x * 0.45; };
    o.clear = (x) => { left = x; body.visible = x > 0.01; for (const q of m) { q.transparent = x < 1; q.opacity = x; q.depthWrite = x > 0.5; } };
    o.dispose = () => { m.forEach((q) => q.dispose()); dark.material.dispose(); };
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

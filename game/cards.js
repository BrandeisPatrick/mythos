// Cards on the table: thrown, turned over, stacked. The same print as in the hand (viewer/print.js), painted once on the blank card
// of blender/press.py. One small picture per kind of card holds its relief, so that gold, varnish and foil answer to the light and to the turn of the card.
import { pt } from './points.js';
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { DECK, BASE, scene, artOf, emblemOf, drawn } from '../viewer/look.js';
import { W as WIDE, H as TALL, INK, PLATE, cell, facts, figure, file, lower, nameSize, place, rich, rule, runs, split, stage, stones } from '../viewer/print.js';
import { pieces, monsterPieces } from '../viewer/signs.js';

const CAPS = '"Alegreya SC", Georgia, serif', BOOK = 'Alegreya, Georgia, serif', DIR = 'assets/cards/', W = 440, H = 641, U = W / WIDE, X = (x) => W / 2 + x * U, Y = (y) => H / 2 - y * U;
const SIGN = { atk: 'M20.5 3.5l-1 5.2-9 9-4.2-4.2 9-9zM4 13l7 7M7 17l-3.5 3.5', def: 'M12 3l7.5 2.6v5.7c0 4.7-3.2 7.9-7.5 9.7-4.3-1.8-7.5-5-7.500-9.700V5.600z', heart: 'M12 20.500C5 15.500 3 12.200 3 8.900 3 6.200 5.100 4 7.700 4c1.700 0 3.300.9 4.300 2.400C13 4.900 14.600 4 16.300 4 18.900 4 21 6.200 21 8.900c0 3.300-2 6.600-9 11.600z' };
const letters = Promise.all(['800 42px "Alegreya SC"', '500 42px Alegreya', '800 42px Alegreya', 'italic 500 42px Alegreya'].map((f) => document.fonts?.load?.(f).catch(() => {})));
export const THICK = 0.05;
const GLOW = 0.3; // the picture stays readable in the shade
const FOIL = 0.6; // how opaque the painted picture is where foil lies under the ink

export function createCards(loader, { small = false } = {}) {
  const images = new Map(), faces = new Map(), reliefs = new Map(), k = small ? 0.6 : 1;
  const image = (src) => { if (!images.has(src)) images.set(src, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; })); return images.get(src); };
  // Two materials: the front, and the back with the edge. Until the slab has arrived a plain box stands in for it.
  const slab = new THREE.BoxGeometry(1.866, THICK, 2.72); slab.clearGroups(); slab.addGroup(12, 6, 0); slab.addGroup(0, 12, 1); slab.addGroup(18, 18, 1);
  loader.loadAsync(DIR + 'card.glb').then((g) => {
    const part = {}; g.scene.traverse((o) => { if (o.isMesh) part[o.material.name] = o.geometry; });
    slab.copy(mergeGeometries([part.front, part.back], true));
  }).catch(() => {});
  // The relief of a kind: slope in red and green, metal in blue. A flat grey point until it is there.
  const flat = () => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 0, 255]), 1, 1); t.needsUpdate = true; return t; };
  function relief(kind) {
    if (!reliefs.has(kind)) { const u = { value: flat() }; reliefs.set(kind, u); image(`${DIR}${kind}_r.webp`).then((i) => { if (!i) return; const t = new THREE.Texture(i); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; u.value.dispose(); u.value = t; }); }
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
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tRelief; float foil, gold;')
        .replace('#include <map_fragment>', `#include <map_fragment>
          foil = clamp((1. - sampledDiffuseColor.a) / ${(1 - FOIL).toFixed(2)}, 0., 1.); diffuseColor.a = opacity;`)
        .replace('#include <normal_fragment_maps>', `vec3 rel = texture2D(tRelief, vMapUv).rgb; gold = smoothstep(.6, .95, rel.b); {
          vec2 sl = (rel.rg - .502) * 1.7, s0 = dFdx(vMapUv), s1 = dFdy(vMapUv); vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); float way = sign(s0.x * s1.y - s1.x * s0.y);
          vec3 T = (q0 * s1.y - q1 * s0.y) * way, D = (q1 * s0.x - q0 * s1.x) * way; float a = dot(T, T), b = dot(D, D); if (a > 1e-20 && b > 1e-20) normal = normalize(normal * sqrt(max(.2, 1. - dot(sl, sl))) + T * sl.x / sqrt(a) - D * sl.y / sqrt(b)); }`)
        .replace('#include <opaque_fragment>', `{
          vec3 V = normalize(vViewPosition), R = (vec4(reflect(-V, normal), 0.) * viewMatrix).xyz; float shine = 0.;
          #if NUM_DIR_LIGHTS > 0
            shine = pow(max(dot(normal, normalize(directionalLights[0].direction + V)), 0.), 48.);
          #endif
          float band = pow(.5 + .5 * sin(R.x * 6. + R.z * 4. + vMapUv.y * 3.), 3.);
          outgoingLight += diffuseColor.rgb * gold * (.4 * band + 1.1 * shine) + vec3(1., .97, .9) * shine * .07;
          vec2 c = (vMapUv - vec2(.5, .44)) * vec2(1., 1.46); float a = atan(c.y, c.x + 1e-5) / 6.2832, ray = smoothstep(.12, .4, abs(fract(a * 64.) - .5)), hue = a * 3. + dot(R.xz, vec2(1.6, 1.2)) + length(c) * .5;
          vec3 rain = .5 + .5 * cos(6.2832 * (hue + vec3(0., .33, .67))); outgoingLight = mix(outgoingLight, outgoingLight * (.62 + .72 * rain) + rain * (.02 + .16 * band + .4 * shine), foil * (.25 + .5 * ray)); }
          #include <opaque_fragment>`);
    };
    return m;
  }
  const sheet = () => { const c = document.createElement('canvas'), t = new THREE.CanvasTexture(c), g = c.getContext('2d'); c.width = Math.round(W * k); c.height = Math.round(H * k); g.scale(k, k); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return [g, t]; };
  const [gb, tb] = sheet(), back = plain(tb, relief('back')); gb.fillStyle = '#f3eee2'; gb.fillRect(0, 0, W, H); gb.fillStyle = '#1b2570'; gb.fillRect(16, 16, W - 32, H - 32); image(DIR + 'back.webp').then((i) => { if (i) { gb.drawImage(i, 0, 0, W, H); tb.needsUpdate = true; } });

  // The front of a monster or a spell. x: { slug, name, level, atk, defense, deck, attribute, card } or { kind, name, deck, trap }
  function front(x) {
    const key = x.slug ?? `${x.kind} ${x.deck}`; if (faces.has(key)) return faces.get(key);
    const q = facts(x), b = place(q.kind, true), [g, t] = sheet(), m = plain(t, relief(q.kind)), own = x.slug || drawn(x.kind, x.deck); faces.set(key, m); m.userData.deck = x.deck;
    const box = ([l, lo, r, hi], d = 0) => [X(l - d), Y(hi + d), (r - l + 2 * d) * U, (hi - lo + 2 * d) * U], [f, ft] = DECK[q.deck] ?? [PLATE[q.kind], '#fff'], low = lower(q.kind);
    const stroke = (n, sx, sy, size, color) => { g.save(); g.translate(sx - size / 2, sy - size / 2); g.scale(size / 24, size / 24); g.strokeStyle = color; g.lineWidth = 2.2; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(SIGN[n])); g.restore(); };
    // a sentence in small print: words with strong ones among them, balanced lines, in the middle of its box
    const small = (text, [l, u, w, h], s, slant) => {
      const face = (b) => { g.font = `${slant ? 'italic ' : ''}${b ? 800 : 500} ${s}px ${BOOK}`; }, bits = runs(text).flatMap((r) => (r.t.match(/\s*\S+/g) ?? []).map((t) => ({ t, b: r.b })));
      const flow = (wide) => { const rows = [[]]; let x = 0; for (const q of bits) { face(q.b); let n = g.measureText(q.t).width; if (x + n > wide && x) { rows.push([]); x = 0; n = g.measureText(q.t.trimStart()).width; } rows.at(-1).push({ ...q, t: x ? q.t : q.t.trimStart(), x, n }); x += n; } return rows; };
      let rows = flow(w); while (rows.length * s * 1.06 > h && s > 10) { s -= 0.5; rows = flow(w); } for (let k = 0.95; k > 0.55; k -= 0.05) { const l = flow(w * k); if (l.length > rows.length) break; rows = l; }
      g.textAlign = 'left'; rows.forEach((row, i) => { const e = row.at(-1); if (!e) return; const x0 = l + (w - e.x - e.n) / 2, y = u + h / 2 + (i - (rows.length - 1) / 2) * s * 1.06; for (const q of row) { face(q.b); g.fillText(q.t, x0 + q.x, y); } });
    };
    const draw = (far, near, frame, signs, crest) => {
      g.fillStyle = '#f3eee2'; g.fillRect(0, 0, W, H); g.fillStyle = PLATE[q.kind]; g.fillRect(...box([-2.7, -4.05, 2.7, 4.05])); g.textBaseline = 'middle';
      const [l, u, w, h] = box(b.win, 0.06), cover = (i, py, z = 1) => { const s = Math.max(w / i.width, h / i.height) * z; g.drawImage(i, l + (w - i.width * s) / 2, u + (h - i.height * s) * py, i.width * s, i.height * s); };
      const stand = () => g.drawImage(near, ...box(figure(x.near, near.width, near.height, q.kind, true)));
      g.save(); g.beginPath(); g.rect(l, u, w, h); g.clip(); g.fillStyle = '#20243a'; g.fillRect(l, u, w, h); if (far) { cover(far, 0.62); if (x.halo) { const o = g.createRadialGradient(l + w / 2, u + h * 0.46, 0, l + w / 2, u + h * 0.46, h * 0.62); for (const [at, k] of [[0, 1], [0.55, 0.45], [1, 0]]) o.addColorStop(at, `rgb(255 255 255/${x.halo * k})`); g.fillStyle = o; g.fillRect(l, u, w, h); } } else if (near && !x.slug) cover(near, 0.36, 1.06);
      if (rich(q.kind)) { g.globalCompositeOperation = 'destination-out'; g.fillStyle = `rgb(0 0 0/${(x.slug ? 1 : 0.35) * (1 - FOIL)})`; g.fillRect(l, u, w, h); g.globalCompositeOperation = 'source-over'; }
      if (near && far && !x.slug) { const s = Math.min(w / near.width, h / near.height) * 0.72; g.drawImage(near, l + (w - near.width * s) / 2, u + (h - near.height * s) / 2, near.width * s, near.height * s); }
      if (near && x.slug && !rich(q.kind)) stand(); g.restore();
      g.fillStyle = f; g.fillRect(...box(b.band)); if (frame) g.drawImage(frame, 0, 0, W, H);
      if (crest) { const [l, u, w, h] = box(b.text), n = h * (x.slug ? 2 : 1.5); g.save(); g.beginPath(); g.rect(l, u, w, h); g.clip(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.14; g.drawImage(crest, l + (w - n) / 2, u + (h - n) / 2, n, n); g.restore(); }
      if (near && x.slug && rich(q.kind)) { const [l, u, w, h] = box(stage(q.kind, true)); g.save(); g.beginPath(); g.rect(l, u, w, h); g.clip(); stand(); g.restore(); }
      const sprite = (n, sx, sy, r) => { if (!signs) return; const [i, j] = cell(n), c = signs.width / 5; g.drawImage(signs, i * c, j * c, c, c, X(sx - r), Y(sy + r), 2 * r * U, 2 * r * U); };
      sprite(q.sign, ...b.sign); if (crest) { const [cx, cy, r] = b.crest; g.save(); g.shadowColor = '#000a'; g.shadowBlur = 6; g.shadowOffsetY = 2; g.drawImage(crest, X(cx - r * 1.1), Y(cy + r * 1.1), r * 2.2 * U, r * 2.2 * U); g.restore(); } if (x.slug) for (const [sx, sy, r, gold] of stones(x.level, q.kind, true, rich(q.kind) ? x.side : 0)) sprite(gold ? 'gold' : 'stone', sx, sy, r);
      const [nl, nu, , nh] = box(b.name), size = nameSize(q.name, q.kind, true) * U, rows = split(q.name); g.textAlign = 'left'; g.font = `800 ${size}px ${CAPS}`;
      const light = !['plain', 'sign'].includes(q.kind), ink = q.kind === 'effect' && q.gilt ? '#ffd98a' : INK[q.kind], write = (d) => rows.forEach((r, i) => g.fillText(r, nl, nu + nh / 2 + (i - (rows.length - 1) / 2) * size * 0.92 + size * 0.02 + d)); g.fillStyle = light ? '#0008' : '#fffa'; write(light ? 2 : 1.5); g.fillStyle = ink; write(0); // pressed into the bar
      { const [l, u, , h] = box(b.band); g.fillStyle = ft; g.font = `800 ${0.35 * U}px ${CAPS}`; g.fillText(q.line, l + 0.18 * U, u + h / 2 + 1); }
      { const [l, u, w, h] = box(b.foot), s = 0.23 * U, y = u + h / 2, pale = ['plain', 'sign', 'fused'].includes(q.kind); g.fillStyle = pale ? '#2a1e08' : '#ffffffd9'; g.font = `800 ${s}px ${CAPS}`; g.fillText(q.no, l, y);
        const hw = 0.34 * U, hh = 0.24 * U, hx = l + w - hw, hy = y - hh / 2, o = g.createLinearGradient(hx, hy, hx + hw, hy + hh); ['#7fd3ff', '#ff9ee2', '#ffd76b', '#7ff0b4', '#8fb2ff', '#d99bff'].forEach((c, i) => o.addColorStop(i / 5, c)); g.fillStyle = o; g.fillRect(hx, hy, hw, hh); g.save(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = `rgb(0 0 0/${1 - FOIL})`; g.fillRect(hx, hy, hw, hh); g.restore(); // the stamp: real foil
        sprite(q.stamp, (hx - W / 2) / U - 0.22, (H / 2 - y) / U, 0.18); }
      // the effect in a word or a number
      const bits = (x.slug ? monsterPieces(x.slug) : pieces(x, x.deck)).map((p) => ({ ...p, ink: p.them ? '#9b170f' : '#1d2030' })), [tl, tu, tw, th] = box(low.word); let s = (x.slug ? 0.76 : q.kind === 'trap' ? 0.8 : 0.94) * U;
      if (bits.length) { const wide = () => { g.font = `800 ${s}px ${CAPS}`; return bits.reduce((n, p) => n + (p.sign ? s * 0.94 : 0) + g.measureText(p.text).width + s * 0.24, -s * 0.24); }; while (wide() > tw * 0.86 && s > 20) s -= 1;
        g.textAlign = 'left'; let at = tl + tw / 2 - wide() / 2; const mid = tu + th / 2; for (const p of bits) { if (p.sign) { stroke(p.sign, at + s * 0.42, mid, s * 0.78, p.ink); at += s * 0.94; } g.fillStyle = p.ink; g.fillText(p.text, at, mid + s * 0.02); at += g.measureText(p.text).width + s * 0.24; } }
      if (!x.slug) { const y = Y(rule(q.kind)), o = g.createLinearGradient(X(-1.9), 0, X(1.9), 0); for (const [at, c] of [[0, '#8a6b3a00'], [0.18, '#8a6b3a'], [0.82, '#8a6b3a'], [1, '#8a6b3a00']]) o.addColorStop(at, c); g.fillStyle = o; g.fillRect(X(-1.9), y - 1, 3.8 * U, 2); g.save(); g.translate(W / 2, y); g.rotate(Math.PI / 4); g.fillStyle = '#f4edde'; g.fillRect(-9, -9, 18, 18); g.fillStyle = '#8a6b3a'; g.fillRect(-5, -5, 10, 10); g.restore(); }
      if (q.text && (q.tale || !x.slug)) { g.fillStyle = q.tale ? '#4b4436' : '#1d2030'; small(q.text, box(low.fine), (q.tale ? 0.31 : 0.28) * U, q.tale); }
      if (x.slug) { const [vl, vu, vw, vh] = box(b.nums), y = vu + vh / 2, s = 0.86 * U; for (const [i, v, n, c] of [[0, pt(x.atk), 'atk', '#ffffff'], [1, pt(x.defense), 'def', '#d3daee']]) { g.font = `800 ${s}px ${CAPS}`; const w = g.measureText(v).width, a = s * 0.62, at = vl + vw * (0.25 + i * 0.5) - (a + s * 0.12 + w) / 2; stroke(n, at + a / 2, y, a, `${c}cc`); g.fillStyle = '#0008'; g.fillText(v, at + a + s * 0.12, y + 3); g.fillStyle = c; g.fillText(v, at + a + s * 0.12, y + 1); } g.fillStyle = '#ffffff3d'; g.fillRect(W / 2 - 1, vu + vh * 0.2, 2, vh * 0.6); }
      t.needsUpdate = true;
    };
    draw(); Promise.all([(x.slug || !own) && image(scene(x.deck, x.slug ? x.level >= 7 : true)), x.slug ? x.card && image(`${BASE}${x.slug}/${x.card}`) : image(own ? artOf(x.kind, x.deck) : emblemOf(x.deck)), image(file(q.kind, true)), image(DIR + 'signs.webp'), q.crest && image(emblemOf(q.crest)), letters]).then((l) => draw(...l));
    return m;
  }

  // The soft dark under a card. It stays on the ground when the card flies, and grows paler.
  const shade = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 64; c.height = 88; g.filter = 'blur(5px)'; g.fillStyle = '#000'; g.beginPath(); g.roundRect(10, 10, 44, 68, 5); g.fill(); return { geometry: new THREE.PlaneGeometry(2.66, 3.5).rotateX(-Math.PI / 2), material: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: '#0a0c18', transparent: true, opacity: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }) }; })();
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

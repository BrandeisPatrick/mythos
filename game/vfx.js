// The elements: fire, soul fire, lightning, water, wind, light, shadow and earth, at entrances, blows and around bosses.
// Everything is drawn by two objects: a cloud of small pictures that a shader paints (flames, smoke, drops, stones, sparks)
// and a handful of ribbons that always face the camera (lightning, gusts, rays). Nothing is loaded.
import * as THREE from 'three';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a)), TAU = Math.PI * 2;
const FLAME = 0, PUFF = 1, MOTE = 2, DROP = 3, STREAK = 4, STONE = 5, LEAF = 6, TILE = 7;

// Which element a card has: its deck may decide, otherwise its attribute.
// What a monster gives off is what it is made of, not the sign on its card: a bell does not burn and a ship does not sparkle.
const STUFF = { Kitchen: 'steam', Candy: 'crumb', Clockwork: 'spark', Racer: 'spark', Trooper: 'powder', Starship: 'glow', Topology: 'glow', Puppet: 'wood', Tech: 'bolt', Pixel: 'pixel', Garden: 'leaf', Magician: 'page', Egypt: 'sand', Norse: 'frost', Undead: 'soul', Fish: 'water', Bird: 'wind', Dino: 'dust', Sports: 'dust', Myth: 'marble', Hero: 'glow' };
const OWN = { rimelda: 'frost', frostvane: 'frost', glacendra: 'frost', clepsamir: 'sand', arcwright: 'bolt', blottle: 'ink', amphorax: 'water', heliantheon: 'light', stylodrax: 'light', origamune: 'page', shizuren: 'ink' };
const QUIET = /^(arcwright|obsequia|hushby|umbrisse)$/; // their own clip shows all there is to see at the blow
export function element(c) { return OWN[c.slug] ?? STUFF[c.deck] ?? { FIRE: 'fire', WATER: 'water', WIND: 'wind', LIGHT: 'light', DARK: 'dark', EARTH: 'earth', THUNDER: 'bolt' }[c.attribute] ?? 'light'; }
// How much of it is about: [while it gathers strength, where it strikes, as it arrives, at rest]. Things that do not burn keep still.
const MUCH = { steam: [0.25, 0.5, 0.4, 0.12], crumb: [0, 0.9, 0.6, 0], spark: [0.2, 0.9, 0.35, 0], powder: [0.12, 0.8, 0.6, 0], glow: [0.35, 0.6, 0.4, 0.1], pixel: [0.2, 0.9, 0.4, 0], leaf: [0.25, 0.8, 0.7, 0.06], page: [0.25, 0.8, 0.6, 0.05], sand: [0.35, 0.9, 0.9, 0.12], frost: [0.4, 0.9, 0.8, 0.2], dust: [0.06, 0.7, 0.7, 0], ink: [0.3, 0.9, 0.7, 0.05], marble: [0, 0.8, 0.5, 0], wood: [0, 0.8, 0.5, 0] };
const HUE = { fire: '#ff4d0c', bolt: '#5aa8ff', water: '#2f9dff', light: '#ffb52e', dark: '#7a2bff', earth: '#b98a5a', wind: '#bfeee0', soul: '#25d6a4', steam: '#fff4e6', spark: '#ffb050', powder: '#ffb86a', sand: '#e8b75a', frost: '#cdefff', dust: '#a8987f', page: '#f3ead6', ink: '#1c2550', marble: '#d9cfbd', wood: '#a06f42' }; // the element's own colour
export const tint = (kind, glow) => { const c = new THREE.Color(HUE[kind] ?? glow); if (kind === 'bolt' || kind === 'wind') c.lerp(glow, 0.7); else if (kind !== 'fire' && kind !== 'earth') c.lerp(glow, 0.25); return c; };

// What runs over the body, by element. In: vBody (metres), uTime, uPower, uHue, rim, n3() (noise 0..1); changes outgoingLight.
const ember = `{ vec3 b = vBody; float f = n3(b * 2.6 - vec3(0., uTime * 1.5, 0.)) * .62 + n3(b * 6.5 - vec3(0., uTime * 2.7, 0.)) * .38 + rim * .22;
  float lick = smoothstep(.56, .82, f); float a = lick * min(uPower, 1.); outgoingLight = mix(outgoingLight, pow(max(uHue, vec3(.004)), vec3(mix(1.1, .42, lick * lick))) * 1.35, a * .85); }`;
export const SURFACE = {
  fire: ember,
  soul: `{ vec3 b = vBody; float f = n3(b * 2.2 - vec3(0., uTime * .9, 0.)) * .65 + n3(b * 5.5 - vec3(0., uTime * 1.7, 0.)) * .35; float edge = smoothstep(.05, 0., abs(f - .6)), pale = smoothstep(.6, .8, f); // cold fire: thin licking lines and a breath of light, the face stays to be seen
    outgoingLight = mix(outgoingLight, uHue * .8, pale * .22 * min(uPower, 1.)) + uHue * edge * .6 * uPower; }`,
  bolt: `{ vec3 b = vBody; float k = floor(uTime * 13.), g = floor(uTime * 5.); float gate = smoothstep(.52, .66, n3(b * 1.3 + g * 3.7));
    float w = abs(n3(b * 3. + k * 1.9) + (n3(b * 9. + k) - .5) * .22 - .5); float halo = smoothstep(.13, 0., w) * gate * min(uPower, 1.), core = smoothstep(.022, .004, w) * gate; outgoingLight = mix(outgoingLight, uHue * .6, halo * .7) + (uHue + .25) * core * 1.15 * uPower; }`,
  water: `{ vec3 b = vBody; float w = abs(n3(b * 2.4 + vec3(uTime * .25, -uTime * .5, 0.)) - n3(b * 3.4 - vec3(0., uTime * .4, uTime * .2))); outgoingLight += uHue * smoothstep(.09, 0., w) * .55 * uPower; }`,
  wind: `{ vec3 b = vBody; float w = n3(vec3(b.x * .9 + uTime * .9, b.y * 6. + sin(b.x * 2. + uTime) * .8, b.z * .9)); outgoingLight += uHue * smoothstep(.66, .86, w) * .5 * uPower; }`,
  light: `{ vec3 b = vBody; float y = fract(b.y * .32 - uTime * .28 + n3(b * 1.6) * .12); float w = smoothstep(.0, .1, y) * smoothstep(.2, .1, y); outgoingLight += uHue * (w * .55 + pow(n3(b * 11. + floor(uTime * 3.)), 14.) * 9.) * uPower; }`,
  dark: `{ vec3 b = vBody; float s = n3(b * 2.2 - vec3(0., uTime * .55, 0.)) * .7 + n3(b * 5. - vec3(0., uTime * .9, 0.)) * .3; outgoingLight *= 1. - .5 * smoothstep(.5, .66, s) * min(uPower, 1.); outgoingLight += uHue * smoothstep(.05, 0., abs(s - .57)) * 1.1 * uPower; }`,
  earth: `{ vec3 b = vBody; float w = abs(n3(b * 1.9) + (n3(b * 6.) - .5) * .2 - .5); outgoingLight += uGlow * smoothstep(.03, .004, w) * (.55 + .45 * sin(uTime * 2.2 + b.y * 3.)) * .9 * uPower; }`,
};

const picture = `
  uniform sampler2D noise; uniform float t; varying vec2 q; varying vec4 look, tone; // look: shape, age, seed, 0
  float n(vec2 p){ return texture2D(noise, p).r; }
  vec3 hot(vec3 c, float h){ if (c.g > c.r * 1.6 && c.g > c.b) return c * mix(.3, 1.15, h) + .22 * h * h; // soul fire burns cold: it never hides who stands in it
    return pow(max(c, vec3(.004)), vec3(mix(1., .22, h))) * mix(.9, 1.9, h); } // a colour as it heats up to white
  void main(){
    float shape = floor(look.x + .5), age = look.y, seed = look.z, a = 0., add = tone.a, r = length(q); vec3 c = tone.rgb;
    if (shape < .5) { // a tongue of fire
      float y = q.y * .5 + .5, k = n(vec2(q.x * .16 + seed, y * .22 - t * .55 + seed * 3.)), k2 = n(vec2(q.x * .3 - seed, y * .4 - t * .9));
      float x = q.x + (k - .5) * 1.5 * y, w = .82 * pow(max(1. - y, 0.), .62) * smoothstep(-.02, .2, y);
      float h = (1. - abs(x) / max(w, .001)) * (1.15 - y * .5) + (k2 - .5) * .9 - age * age * 1.3;
      a = smoothstep(.0, .3, h) * smoothstep(0., .12, age + .04); c = hot(c, smoothstep(.25, 1.15, h));
    } else if (shape < 1.5) { // smoke, mist, dust
      float k = n(q * .17 + seed) * .65 + n(q * .4 - seed + t * .03) * .35;
      a = smoothstep(1., .25, r + (k - .5) * 1.3) * smoothstep(age - .25, age + .3, k + .12) * smoothstep(0., .1, age) * (1. - age * age) * .8;
      c *= .55 + .55 * (q.y * .5 + .5) + (k - .5) * .8;
    } else if (shape < 2.5) { a = pow(max(1. - r, 0.), 2.2) * (1. - age * age) * (.75 + .25 * sin(t * 30. + seed * 40.)); c = hot(c, a); }
    else if (shape < 3.5) { // a drop of water
      float w = length(vec2(q.x * 1.25, q.y * (q.y > 0. ? 1. : 1.15))); a = smoothstep(1., .72, w) * (1. - age * age * age);
      float edge = smoothstep(.2, .95, w); c = mix(c * .55 + .12, c * 1.3 + .35, edge) + smoothstep(.34, .1, length(q - vec2(-.3, .35))) * 1.4; a *= .62 + .38 * edge;
    } else if (shape < 4.5) { a = pow(max(1. - abs(q.x), 0.), 1.6) * (1. - q.y * q.y) * (1. - age); c = hot(c, a * .9) * 1.3; }
    else if (shape > 5.5) { // a leaf, or a square: a scrap of paper, a single pixel. They turn over as they fall
      float turn = cos(age * 9. + seed * 40.); vec2 p = vec2(q.x / max(abs(turn), .22), q.y);
      float d = shape < 6.5 ? abs(p.x) - .52 * (1. - p.y * p.y) * (1. - .25 * p.y) : max(abs(p.x), abs(p.y)) - .72;
      a = smoothstep(.04, -.04, d) * step(abs(p.y), 1.) * smoothstep(1., .75, age); c *= .72 + .34 * turn + .12 * p.y; if (shape < 6.5) c *= 1. - .3 * smoothstep(.07, .0, abs(p.x));
    } else { // a rounded stone
      float k = n(q * .12 + seed) - .5; float w = r + k * .55; a = smoothstep(.9, .84, w) * smoothstep(1., .8, age);
      c *= .35 + .75 * clamp(q.y * .6 - q.x * .35 + .5 + k, 0., 1.2);
    }
    a = clamp(a, 0., 1.); if (a < .004) discard;
    gl_FragColor = vec4(c * a, a * (1. - add));
  }`;
const ribbon = `
  uniform float t; varying vec2 q; varying vec4 tone; varying float kind;
  void main(){
    float v = abs(q.x), a = tone.a, core = smoothstep(.2, .06, v), glow = pow(max(1. - v, 0.), 2.6);
    vec3 c = tone.rgb;
    if (kind < .5) { c = c * glow * 1.15 + (vec3(1.) * .7 + c) * core * 2.2; } // lightning: a white heart in a coloured glow
    else if (kind < 1.5) { c = c * pow(max(1. - v, 0.), 1.4) * .85 + c * smoothstep(.75, .95, 1. - abs(v - .55) * 2.) * .35; } // a gust
    else { c = c * pow(max(1. - v, 0.), 1.8) * .7 * (1. - q.y) ; } // a ray
    gl_FragColor = vec4(c * a, 0.);
  }`;

export function createVfx(scene, { small = false } = {}) {
  const N = small ? 260 : 460, R = 18, S = 22, clock = { value: 0 };
  // a tiling noise picture, made once
  const Z = 128, px = new Uint8Array(Z * Z * 4), grid = (g) => Array.from({ length: g * g }, () => Math.random()), layers = [4, 8, 16, 32].map((g) => [g, grid(g)]);
  for (let y = 0; y < Z; y++) for (let x = 0; x < Z; x++) {
    let v = 0, w = 0.5; for (const [g, d] of layers) { const X = x / Z * g, Y = y / Z * g, i = Math.floor(X), j = Math.floor(Y), f = X - i, h = Y - j, a = f * f * (3 - 2 * f), b = h * h * (3 - 2 * h), at = (p, r) => d[(r % g) * g + (p % g)]; v += w * ((at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b); w /= 2; }
    px.fill(Math.max(0, Math.min(255, (v / 0.94 - 0.5) * 1.5 * 255 + 128)), (y * Z + x) * 4, (y * Z + x) * 4 + 4);
  }
  const noise = new THREE.DataTexture(px, Z, Z); noise.wrapS = noise.wrapT = THREE.RepeatWrapping; noise.magFilter = noise.minFilter = THREE.LinearFilter; noise.needsUpdate = true;

  const blend = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide };
  const quad = new THREE.InstancedBufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); quad.setIndex([0, 1, 2, 0, 2, 3]);
  const at = {}; for (const [k, n] of [['aAt', 3], ['aWay', 3], ['aLook', 4], ['aSize', 2], ['aTone', 4]]) { at[k] = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n).setUsage(THREE.DynamicDrawUsage); quad.setAttribute(k, at[k]); }
  const cloud = new THREE.Mesh(quad, new THREE.ShaderMaterial({ ...blend, uniforms: { noise: { value: noise }, t: clock }, fragmentShader: picture, vertexShader: `
    attribute vec3 aAt, aWay; attribute vec4 aLook, aTone; attribute vec2 aSize; varying vec2 q; varying vec4 look, tone;
    void main(){ q = position.xy; look = aLook; tone = aTone; vec4 c = viewMatrix * vec4(aAt, 1.); vec2 up = (viewMatrix * vec4(aWay, 0.)).xy; float l = length(up); up = l < .001 ? vec2(0., 1.) : up / l;
      float s = aLook.w; up = vec2(up.x * cos(s) - up.y * sin(s), up.x * sin(s) + up.y * cos(s)); c.xy += (vec2(up.y, -up.x) * q.x * aSize.x + up * q.y * aSize.y); gl_Position = projectionMatrix * c; }` }));
  cloud.frustumCulled = false; cloud.renderOrder = 8; scene.add(cloud);

  const line = new THREE.BufferGeometry(), lp = new THREE.BufferAttribute(new Float32Array(R * S * 6), 3).setUsage(THREE.DynamicDrawUsage), lq = new THREE.BufferAttribute(new Float32Array(R * S * 4), 2), lt = new THREE.BufferAttribute(new Float32Array(R * S * 8), 4).setUsage(THREE.DynamicDrawUsage), lk = new THREE.BufferAttribute(new Float32Array(R * S * 2), 1).setUsage(THREE.DynamicDrawUsage), ix = [];
  for (let r = 0; r < R; r++) for (let i = 0; i < S; i++) { const o = (r * S + i) * 2; lq.setXY(o, -1, i / (S - 1)); lq.setXY(o + 1, 1, i / (S - 1)); if (i < S - 1) ix.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  line.setAttribute('position', lp); line.setAttribute('aQ', lq); line.setAttribute('aTone', lt); line.setAttribute('aKind', lk); line.setIndex(ix);
  const lines = new THREE.Mesh(line, new THREE.ShaderMaterial({ ...blend, uniforms: { t: clock }, fragmentShader: ribbon, vertexShader: 'attribute vec2 aQ; attribute vec4 aTone; attribute float aKind; varying vec2 q; varying vec4 tone; varying float kind; void main(){ q = aQ; tone = aTone; kind = aKind; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }' }));
  lines.frustumCulled = false; lines.renderOrder = 9; scene.add(lines);

  // ---- the cloud
  const P = Array.from({ length: N }, () => ({ at: V(), v: V(), life: 0, time: 1 })); let next = 0;
  const WHITE = new THREE.Color('#fff'), UP = V(0, 1, 0);
  // o: shape, w and h (half sizes), grow (size at the end), pull (gravity, negative rises), drag, spin, add (1 = light, 0 = matter), lie (stretch along the flight)
  const drift = V(); // while a blow lands: everything flies on in its direction, smoke and flames less
  function puff(p, v, time, c, o) {
    const x = P[next = (next + 1) % N]; x.at.copy(p); x.v.copy(v).addScaledVector(drift, o.shape === PUFF || o.shape === FLAME ? 0.35 : 1); x.time = x.life = time; x.c = c; x.w = o.w; x.h = o.h ?? o.w; x.grow = o.grow ?? 1; x.pull = o.pull ?? 0; x.drag = o.drag ?? 0;
    x.add = o.add ?? 1; x.shape = o.shape; x.seed = Math.random(); x.turn = o.lie || o.shape === FLAME ? 0 : rnd(TAU); x.spin = o.spin ?? 0; x.lie = !!o.lie; x.floor = !!o.floor;
  }
  // ---- the ribbons
  const L = Array.from({ length: R }, () => ({ life: 0, p: Array.from({ length: S }, () => V()) }));
  function strip(o) { const x = L.find((l) => l.life <= 0) ?? L.reduce((a, b) => (a.life < b.life ? a : b)); Object.assign(x, { wait: 0, ends: 1, ...o, life: o.time, next: 0 }); return x; }
  function bolt(from, to, c, w = 0.16, time = 0.22, wild = 0.13, wait = 0) { strip({ kind: 0, c, w, time, wait, draw(l, k) {
    if (clock.value < l.next) return; l.next = clock.value + 0.045;
    const a = typeof from === 'function' ? from() : from, b = typeof to === 'function' ? to() : to, n = a.distanceTo(b) * wild, some = () => [rnd(-n, n), rnd(-n, n) * 0.6, rnd(-n, n)], z = [0, 0, 0], K = [z, some(), some(), some(), some(), z];
    for (let i = 0; i < S; i++) { // a wandering line with fine teeth on it
      const e = i / (S - 1), u = Math.min(4.999, e * 5), k = Math.floor(u), f = u - k, j = n * 0.3 * Math.min(1, e * 6, (1 - e) * 6), o = [0, 1, 2].map((q) => K[k][q] * (1 - f) + K[k + 1][q] * f + rnd(-j, j));
      l.p[i].lerpVectors(a, b, e); l.p[i].x += o[0]; l.p[i].y = Math.max(0.05, l.p[i].y + o[1]); l.p[i].z += o[2];
    }
    l.a = rnd(0.55, 1); } }); }
  function gust(o, c, { r, h, y = 0, turns = 1.2, w = 0.22, time = 0.9, wait = 0, a = 0.8, out = 0 }) { const s = rnd(TAU); strip({ kind: 1, c, w, time, wait, draw(l, k) {
    const mid = o(), head = k * 1.5; l.a = a * Math.sin(Math.min(1, k * 1.05) * Math.PI);
    for (let i = 0; i < S; i++) { const e = head - (i / (S - 1)) * 0.55, g = s + e * TAU * turns, q = r * (1 + out * e) * (0.85 + 0.15 * Math.sin(g * 1.7)); l.p[i].set(mid.x + Math.cos(g) * q, mid.y + y + h * e + Math.sin(g * 2) * 0.08, mid.z + Math.sin(g) * q); } } }); }
  function ray(p, c, { h, w, time, wait = 0, lean = 0.12, a = 0.55 }) { const b = p.clone(), top = p.clone().add(V(rnd(-lean, lean) * h, h, rnd(-lean, lean) * h)); strip({ kind: 2, c, w, time, wait, ends: 0, draw(l, k) { l.a = a * Math.sin(k * Math.PI); for (let i = 0; i < S; i++) l.p[i].lerpVectors(b, top, i / (S - 1)); } }); }

  // ---- where: a point on the body (a bone), or on the ground around it
  const limbs = (m) => (m.limbs ??= (() => { const l = []; m.root.traverse((o) => { if (o.isBone && !/^fx|root|ctrl|ik/i.test(o.name)) l.push(o); }); return l.length ? l : [m.root]; })());
  const body = (m) => { const l = limbs(m); return V().setFromMatrixPosition(l[Math.floor(Math.random() * l.length)].matrixWorld); };
  // Its places for flames: hands, weapon, head, tail tip, wings first; three for a small one, five for a boss.
  const anchors = (m) => (m.anchors ??= (() => { const want = [/hand|paw|claw/i, /sword|staff|lance|blade|gun|lantern|flame|drum|ball/i, /^head/i, /^tail/i, /wing/i, /shoulder|clav|crest|shell/i, /fore|arm/i, /chest|spine|body/i], l = limbs(m), out = [];
    if (/fire|soul/.test(element(m.card))) want.splice(2, 1); // no flame in a face
    for (const w of want) { const f = l.filter((b) => w.test(b.name)); if (/tail/.test(w.source) || /wing/.test(w.source)) f.reverse(); out.push(...f.slice(0, 2)); } return (out.length ? out : l).slice(0, { small: 3, medium: 4, ace: 6 }[m.rank] ?? 4); })());
  const around = (p, r, y = 0.05) => { const a = rnd(TAU); return V(p.x + Math.cos(a) * r, p.y + y, p.z + Math.sin(a) * r); };
  const jobs = [];
  const each = (time, rate, f, wait = 0) => jobs.push({ time, rate, f, wait, age: 0, due: 0 }); // rate: how many a second
  const some = small ? 0.6 : 1;

  const tongue = (p, c, s, v = V(rnd(-0.2, 0.2), rnd(1.2, 2.4), rnd(-0.2, 0.2))) => puff(p, v.multiplyScalar(s), rnd(0.4, 0.75), c, { shape: FLAME, w: 0.3 * s * rnd(0.8, 1.3), h: 0.5 * s * rnd(0.8, 1.3), grow: 0.7 });
  const lick = (p, c, s) => puff(p, V(rnd(-0.1, 0.1), rnd(0.5, 1), rnd(-0.1, 0.1)).multiplyScalar(s), rnd(0.18, 0.32), c, { shape: FLAME, w: 0.2 * s * rnd(0.8, 1.2), h: 0.32 * s * rnd(0.8, 1.2), grow: 0.8 });
  const spot_ = (m) => { const l = anchors(m); return V().setFromMatrixPosition(l[Math.floor(Math.random() * l.length)].matrixWorld); };
  const ember = (p, c, s, k = 1) => puff(p, V(rnd(-1, 1) * k, rnd(1, 3.4) * k, rnd(-1, 1) * k), rnd(0.6, 1.3), c, { shape: MOTE, w: rnd(0.03, 0.08) * s, pull: -0.6, drag: 1.2 });
  const smoke = (p, c, s, v = V(rnd(-0.4, 0.4), rnd(0.4, 1.2), rnd(-0.4, 0.4)), time = rnd(0.8, 1.5)) => puff(p, v, time, c, { shape: PUFF, w: 0.42 * s, grow: 2.1, drag: 1.4, add: 0, spin: rnd(-0.7, 0.7) });
  const DUST = new THREE.Color('#8d7a63'), SOOT = new THREE.Color('#17121c'), MIST = new THREE.Color('#bfe4f4'), ROCK = new THREE.Color('#77644f');

  // One breath of an element at a point, force 0.5 (a wisp) to 2 (a burst)
  const CREAM = new THREE.Color('#fff1dc'), STEAM = new THREE.Color('#6d655c'), HAZE = new THREE.Color('#a39a8c'), GREEN = new THREE.Color('#7fae3f'), chip = (c, k) => c.clone().offsetHSL(0, 0, rnd(-k, k));
  const breath = {
    steam(p, c, s, f) { puff(p, V(rnd(-0.2, 0.2), rnd(0.8, 1.5) * f, rnd(-0.2, 0.2)), rnd(0.8, 1.3), STEAM, { shape: PUFF, w: 0.34 * s, h: 0.5 * s, grow: 2.4, drag: 1.1, add: 0.7, spin: rnd(-0.5, 0.5) }); },
    crumb(p, c, s, f) { puff(p, V(rnd(-1.6, 1.6), rnd(1.2, 3.4), rnd(-1.6, 1.6)).multiplyScalar(f), rnd(0.6, 1), rnd() < 0.4 ? CREAM : chip(c, 0.08), { shape: STONE, w: rnd(0.03, 0.085) * s, pull: 11, add: 0, spin: rnd(-6, 6), floor: true }); },
    spark(p, c, s, f) { puff(p, V(rnd(-3, 3), rnd(0.6, 4), rnd(-3, 3)).multiplyScalar(f), rnd(0.25, 0.5), c, { shape: STREAK, w: 0.022 * s, h: 0.15 * s, pull: 11, lie: true }); },
    powder(p, c, s, f) { if (rnd() < 0.6) smoke(p, rnd() < 0.5 ? DUST : HAZE, s * 0.6 * f); else breath.spark(p, c, s, f); },
    glow(p, c, s, f) { puff(p, V(rnd(-0.9, 0.9), rnd(-0.2, 1.1), rnd(-0.9, 0.9)).multiplyScalar(f), rnd(0.5, 1), c, { shape: MOTE, w: rnd(0.04, 0.1) * s, drag: 0.8 }); },
    pixel(p, c, s, f) { puff(p, V(rnd(-1.8, 1.8), rnd(0.8, 3), rnd(-1.8, 1.8)).multiplyScalar(f), rnd(0.5, 0.9), chip(c, 0.12), { shape: TILE, w: rnd(0.05, 0.11) * s, pull: 7, add: 0, lie: false }); },
    leaf(p, c, s, f) { puff(p, V(rnd(-1.5, 1.5), rnd(0.8, 2.4), rnd(-1.5, 1.5)).multiplyScalar(f), rnd(0.9, 1.6), chip(rnd() < 0.55 ? GREEN : c, 0.06), { shape: LEAF, w: rnd(0.07, 0.12) * s, h: rnd(0.11, 0.18) * s, pull: 2.2, drag: 1.3, add: 0, spin: rnd(-2.5, 2.5) }); },
    page(p, c, s, f) { puff(p, V(rnd(-1.5, 1.5), rnd(0.8, 2.4), rnd(-1.5, 1.5)).multiplyScalar(f), rnd(0.9, 1.6), chip(c, 0.05), { shape: TILE, w: rnd(0.07, 0.12) * s, h: rnd(0.1, 0.16) * s, pull: 2, drag: 1.3, add: 0, spin: rnd(-2.5, 2.5) }); },
    sand(p, c, s, f) { if (rnd() < 0.16) smoke(p, c, s * 0.5 * f, V(rnd(-0.5, 0.5), rnd(0.2, 0.7), rnd(-0.5, 0.5)), rnd(0.6, 1)); else puff(p, V(rnd(-1.1, 1.1), rnd(0.6, 2.4), rnd(-1.1, 1.1)).multiplyScalar(f), rnd(0.5, 0.9), chip(c, 0.08), { shape: STONE, w: rnd(0.016, 0.036) * s, pull: 7, add: 0, floor: true }); },
    frost(p, c, s, f) { if (rnd() < 0.2) smoke(p, MIST, s * 0.5 * f, V(rnd(-0.4, 0.4), rnd(0, 0.4), rnd(-0.4, 0.4)), rnd(0.35, 0.6)); else puff(p, V(rnd(-1, 1), rnd(0.2, 1.4), rnd(-1, 1)).multiplyScalar(f), rnd(0.7, 1.3), c, { shape: MOTE, w: rnd(0.035, 0.08) * s, pull: 0.8, drag: 0.9 }); },
    dust(p, c, s, f) { if (rnd() < 0.3) puff(p, V(rnd(-1.6, 1.6), rnd(1, 3), rnd(-1.6, 1.6)).multiplyScalar(f), rnd(0.5, 0.9), ROCK, { shape: STONE, w: rnd(0.03, 0.08) * s, pull: 11, add: 0, spin: rnd(-6, 6), floor: true }); else smoke(p, DUST, s * 0.6 * f); },
    marble(p, c, s, f) { puff(p, V(rnd(-1.4, 1.4), rnd(0.8, 2.8), rnd(-1.4, 1.4)).multiplyScalar(f), rnd(0.5, 0.9), chip(c, 0.08), { shape: STONE, w: rnd(0.025, 0.075) * s, pull: 11, add: 0, spin: rnd(-6, 6), floor: true }); },
    wood(p, c, s, f) { puff(p, V(rnd(-1.4, 1.4), rnd(0.8, 2.8), rnd(-1.4, 1.4)).multiplyScalar(f), rnd(0.5, 0.9), chip(c, 0.1), { shape: TILE, w: rnd(0.02, 0.04) * s, h: rnd(0.07, 0.15) * s, pull: 10, add: 0, spin: rnd(-6, 6) }); },
    ink(p, c, s, f) { puff(p, V(rnd(-1.4, 1.4), rnd(1, 3), rnd(-1.4, 1.4)).multiplyScalar(f), rnd(0.5, 0.9), c, { shape: DROP, w: rnd(0.04, 0.1) * s, h: rnd(0.07, 0.16) * s, pull: 9, add: 0, lie: true }); },
    fire(p, c, s, f) { tongue(p, c, s * f); if (rnd() < 0.5) ember(p, c, s, f); if (rnd() < 0.12) smoke(p, SOOT, s * 0.8); },
    soul(p, c, s, f) { tongue(p, c, s * f * 0.95); if (rnd() < 0.35) ember(p, c, s, f * 0.7); },
    bolt(p, c, s, f) { if (rnd() < 0.5) puff(p, V(rnd(-4, 4), rnd(0, 4.5), rnd(-4, 4)).multiplyScalar(f), rnd(0.2, 0.45), c, { shape: STREAK, w: 0.025 * s, h: 0.17 * s, pull: 9, lie: true }); else ember(p, c, s, f * 0.8); },
    water(p, c, s, f) { puff(p, V(rnd(-1.5, 1.5), rnd(1.5, 3.6), rnd(-1.5, 1.5)).multiplyScalar(f), rnd(0.5, 0.9), c, { shape: DROP, w: rnd(0.04, 0.1) * s, h: rnd(0.07, 0.16) * s, pull: 9, add: 0, lie: true }); },
    wind(p, c, s, f) { puff(p, V(rnd(-2, 2), rnd(0.6, 2), rnd(-2, 2)).multiplyScalar(f), rnd(0.5, 1), c, { shape: STREAK, w: 0.02 * s, h: 0.16 * s, pull: -0.3, drag: 0.6, lie: true }); },
    light(p, c, s, f) { puff(p, V(rnd(-0.5, 0.5), rnd(0.5, 1.8), rnd(-0.5, 0.5)).multiplyScalar(f), rnd(0.7, 1.4), c, { shape: MOTE, w: rnd(0.05, 0.13) * s, drag: 0.7 }); },
    dark(p, c, s, f) { if (rnd() < 0.55) smoke(p, SOOT, s * 0.85 * f); else if (rnd() < 0.6) tongue(p, c, s * 0.8 * f); else ember(p, c, s, f); },
    earth(p, c, s, f) { if (rnd() < 0.55) puff(p, V(rnd(-1.8, 1.8), rnd(2, 4.6), rnd(-1.8, 1.8)).multiplyScalar(f), rnd(0.7, 1.1), ROCK, { shape: STONE, w: rnd(0.05, 0.14) * s, pull: 11, add: 0, spin: rnd(-6, 6), floor: true }); else smoke(p, DUST, s * 0.8 * f); },
  };
  const size = (m) => Math.max(0.8, Math.min(1.7, m.tall / 2.6));
  const root = (m) => () => m.root.position;

  const HOT = (k) => new THREE.Color(HUE[k]);
  return {
    // Spells. comet: something burning falls from the sky and lands at time; n points in a row for a rain of them.
    comet(from, to, time, s = 1, k = 'fire', wait = 0) {
      const c = HOT(k); let x = 0;
      each(time, 210 * some * Math.min(1, s), (dt, e) => { x = e; const p = from.clone().lerp(to, x ** 1.6), v = V().subVectors(from, to).normalize().multiplyScalar(2.5); tongue(p.clone().add(V(rnd(-0.2, 0.2), rnd(-0.2, 0.2), rnd(-0.2, 0.2)).multiplyScalar(s)), c, 1.5 * s, v.clone()); if (rnd() < 0.6) puff(p, v.multiplyScalar(0.3), 0.16, c, { shape: MOTE, w: 1.1 * s, grow: 0.6 }); if (rnd() < 0.3) ember(p, c, 1.2 * s, 0.6); }, wait);
    },
    burst(k, p, s = 1, force = 1) { const c = HOT(k), n = Math.round(30 * force * some), low = V(p.x, 0.05, p.z); for (let i = 0; i < n; i++) breath[k](p.clone().add(V(rnd(-0.5, 0.5) * s, rnd(-0.4, 0.6) * s, rnd(-0.5, 0.5) * s)), c, s, 1.2); each(0.45 * force, 40 * some, () => breath[k](around(low, rnd(0.3, 1.3) * s), c, s, 1)); },
    // A storm that runs from one side of a row to the other.
    storm(from, to, time) { const c = HOT('wind'), at = V(); let x = 0; each(time, 90 * some, (dt, e) => { x = e; at.lerpVectors(from, to, x); breath.wind(around(at, rnd(0.3, 1.1), rnd(0.2, 1.6)), c, 1.3, 1.4); if (rnd() < 0.45) smoke(around(at, 0.7), DUST, 0.9); }); for (let i = 0; i < 7; i++) gust(() => at, c, { r: 0.4 + i * 0.16, h: 3.4, y: i * 0.08, w: 0.17, time: time + 0.15, turns: 3.2, a: 0.42, out: 1.5, wait: i * 0.04 }); }, // narrow at the foot, wide at the top
    dust(p, r, s = 1) { const n = Math.round((s < 0.7 ? 9 : 22) * some); for (let i = 0; i < n; i++) { const a = (i + rnd()) / n * TAU, x = Math.cos(a), z = Math.sin(a); smoke(V(p.x + x * r, 0.1, p.z + z * r), DUST, 0.62 * Math.max(s, 0.85), V(x * rnd(1.6, 3), rnd(0.15, 0.5), z * rnd(1.6, 3)), rnd(0.6, 1.1)); } }, // where something heavy sets down
    // Light that grows out of the ground along a row.
    bloom(from, to, time, k = 'light') { const c = HOT(k); for (let i = 0; i < 8; i++) ray(from.clone().lerp(to, (i + rnd(0.2, 0.8)) / 8), c, { h: rnd(4, 7), w: 0.62, time: rnd(0.9, 1.3), wait: i * 0.05, lean: 0.05, a: 1 }); each(time, 60 * some, () => breath.light(from.clone().lerp(to, rnd()).add(V(0, rnd(0.2), rnd(-0.5, 0.5))), c, 1.2, 1)); },
    // What cannot be held: rings of sound from a bell, crescents of wind from a wing. The first one arrives after `time`, the others follow it.
    waves(from, to, time, color, wind = false) {
      const d = V().subVectors(to, from).normalize(), u = V().crossVectors(d, UP).normalize(), v = V().crossVectors(u, d), c = new THREE.Color(color);
      for (let i = 0; i < 3; i++) strip({ kind: wind ? 1 : 0, c, w: wind ? 0.3 : 0.1, ends: wind ? 1 : 0, time, wait: i * time * 0.42, draw(l, k) {
        const r = 0.35 + (wind ? 0.75 : 0.6) * k, x = from.x + (to.x - from.x) * k, y = from.y + (to.y - from.y) * k, z = from.z + (to.z - from.z) * k; l.a = (wind ? 1 : 0.62) * Math.min(1, k * 5, (1 - k) * 6 + 0.15);
        for (let j = 0; j < S; j++) { const g = wind ? (j / (S - 1) - 0.5) * 3.6 : j / (S - 1) * TAU, a = Math.cos(g) * r, b = Math.sin(g) * r, bow = wind ? (Math.cos(g) - 1) * 0.35 : 0; l.p[j].set(x + v.x * a + u.x * b + d.x * bow, y + v.y * a + u.y * b + d.y * bow, z + v.z * a + u.z * b + d.z * bow); } } });
    },
    arc(from, to, k = 'bolt') { const c = HOT(k); for (let i = 0; i < 4; i++) bolt(from, to, c, 0.3 - i * 0.05, 0.3, 0.05 + i * 0.03, i * 0.05); },
    // The entrance: the element rises round the monster and lets go of it.
    arrive(m) {
      const k = element(m.card), c = tint(k, m.glow), s = size(m), o = m.root.position.clone(), r = m.wide * 0.42, h = m.tall;
      const ring = (time, rate, f = 1.15, wait = 0) => each(time, rate * some, () => breath[k](around(o, r * rnd(0.75, 1.15)), c, s, f), wait), much = MUCH[k];
      if (much) { ring(0.5, 60 * much[2], 0.9, 0.3); return 10; } // it comes in its own way: the rest is what flies up where it sets down
      if (k === 'fire' || k === 'soul') { ring(0.55, k === 'soul' ? 30 : 38, 0.9); each(0.7, 12 * some, () => breath[k](body(m), c, s, 0.6), 0.4); } // round about it, never in front: the one who comes has to be seen
      if (k === 'bolt') { for (let i = 0; i < 2; i++) { const p = around(o, r * (1.1 + i * 0.2)); bolt(p.clone().add(V(rnd(-1, 1), 6.5, rnd(-1, 1))), p, c, 0.13 * s, 0.14, 0.05, i * 0.16); /* one strikes beside it, one answers: thin, and gone before it stands */ each(0.06, 160, () => breath.bolt(p, c, s, 1.1), i * 0.16); } each(0.8, 8, () => bolt(body(m), body(m), c, 0.09 * s, 0.13, 0.16), 0.35); each(0.7, 5, () => { const p = body(m); bolt(p, V(p.x + rnd(-0.5, 0.5), 0.05, p.z + rnd(-0.5, 0.5)), c, 0.1 * s, 0.14, 0.12); }, 0.4); }
      if (k === 'water') { ring(0.35, 170, 1.25); ring(0.6, 40, 0.8, 0.35); for (let i = 0; i < 3; i++) gust(root(m), c, { r: r * 1.05, h: h * 0.95, w: 0.32 * s, time: 1.1, wait: i * 0.16, a: 1.1 }); }
      if (k === 'wind') { for (let i = 0; i < 6; i++) gust(root(m), c, { r: r * rnd(0.85, 1.25), h: h * rnd(0.6, 1), y: rnd(0.3), turns: 1.5, w: 0.2 * s, time: rnd(0.8, 1.2), wait: i * 0.13, a: 0.8 }); ring(1, 45, 0.9); }
      if (k === 'light') { for (let i = 0; i < 7; i++) ray(around(o, r * rnd(0.1, 1)), c, { h: h * 1.8, w: 0.3 * s, time: rnd(0.7, 1.2), wait: i * 0.09 }); ring(1.1, 45, 1); each(0.9, 28 * some, () => breath.light(body(m), c, s, 0.5), 0.4); }
      if (k === 'dark') { each(0.9, 38 * some, () => { const p = around(o, r * rnd(1, 1.7)); smoke(p, SOOT, s, V(o.x - p.x, 0.7, o.z - p.z).multiplyScalar(1.4)); }); ring(1, 40, 0.95, 0.2); each(0.7, 18 * some, () => ember(body(m), c, s, 0.7), 0.5); }
      if (k === 'earth') { each(0.12, 330 * some, () => { const p = around(o, r); breath.earth(p, c, s, 1.1); }); each(0.3, 60 * some, () => { const p = around(o, r); smoke(p, DUST, s, V(p.x - o.x, 0.35, p.z - o.z).multiplyScalar(1.8), 1.2); }); }
      return { fire: 24, bolt: 15, light: 16 }[k] ?? 12;
    },
    // Before the blow: the element gathers on the body.
    charge(m, time) {
      const k = element(m.card), c = tint(k, m.glow), s = size(m);
      if (k === 'bolt') each(time, 15, () => bolt(body(m), body(m), c, 0.1 * s, 0.12, 0.2)); if (k === 'wind' || k === 'water') for (let i = 0; i < 2; i++) gust(root(m), c, { r: m.wide * 0.4, h: m.tall * 0.8, w: 0.18 * s, time: 0.7, wait: i * 0.2 });
      if (k === 'fire' || k === 'soul') { each(time, 12 * some, () => { const p = spot_(m); lick(p, c, s * 0.8); if (rnd() < 0.4) ember(p, c, s, 0.6); }); return; } // small flames on hands, weapon and tail, none on a face and none left behind in the air
      const rate = 26 * some * (MUCH[k]?.[0] ?? 0.7); if (rate) each(time, rate, () => breath[k](body(m), c, s, 0.6));
    },
    // What flies from the attacker to the target.
    fly(m, from, to, time) {
      const k = element(m.card), c = tint(k, m.glow), s = size(m);
      if (k === 'bolt') { for (let i = 0; i < 3; i++) bolt(from, to, c, (0.3 - i * 0.07) * s, 0.24, 0.05 + i * 0.03, Math.max(0, time - 0.1) + i * 0.04); return; }
      let x = 0; each(time, 90 * some, (dt, e) => { x = e; const p = from.clone().lerp(to, x * x).add(V(rnd(-0.1, 0.1), Math.sin(x * Math.PI) * 0.35, rnd(-0.1, 0.1))); breath[k](p, c, s, 0.8); });
    },
    // The blow lands. dir: where it goes; might: 0 to 1, the strength of the one who strikes; falls: it goes on through him, else it comes back from his shield.
    strike(m, p, dir, might = 0.5, falls = true) {
      if (QUIET.test(m.card.slug)) return; const k = element(m.card), c = tint(k, m.glow), s = size(m) * (0.9 + might * 0.35), n = Math.round((26 + 18 * might) * some * (MUCH[k]?.[1] ?? 1)), low = V(p.x, 0.05, p.z), way = V().copy(dir).setY(0).multiplyScalar(falls ? 2.4 + 2.2 * might : -1.4 - 1.2 * might), at = () => p.clone().add(V(rnd(-0.45, 0.45), rnd(-0.55, 0.55), rnd(-0.45, 0.45)));
      const go = (f) => { drift.copy(way); f(); drift.set(0, 0, 0); };
      if (k === 'fire') { // it licks over the one who is hit and is gone at once
        const lick = () => go(() => { const q = at(); puff(q, V(rnd(-0.2, 0.2), rnd(1.4, 2.6), rnd(-0.2, 0.2)), rnd(0.16, 0.3), c, { shape: FLAME, w: rnd(0.26, 0.42) * s, h: rnd(0.4, 0.62) * s, grow: 1.25 }); if (rnd() < 0.6) ember(q, c, s, 1); });
        for (let i = 0; i < n * (m.rank === 'ace' ? 0.18 : 0.32); i++) lick(); each(0.2, (m.rank === 'ace' ? 22 : 40) * some, lick); return;
      }
      if (k === 'soul') { const pale = c.clone().multiplyScalar(0.55); each(0.32, 26 * some, () => go(() => { const q = around(low, rnd(0.2, 0.6) * s); puff(q, V(0, rnd(0.6, 1.2) * s, 0), rnd(0.22, 0.4), pale, { shape: FLAME, w: rnd(0.16, 0.28) * s, h: rnd(0.24, 0.42) * s, grow: 0.8 }); })); for (let i = 0; i < n * 0.3; i++) go(() => ember(at(), c, s, 0.8)); return; } // a low cold flame, he stays to be seen
      go(() => { for (let i = 0; i < n * (k === 'light' ? 0.45 : 1); i++) breath[k](at(), c, s, 1.1); });
      if (k === 'bolt') for (let i = 0; i < 2; i++) bolt(p.clone(), p.clone().add(V(rnd(-0.7, 0.7), rnd(-0.6, 0.6), rnd(-0.7, 0.7))), c, 0.1 * s, 0.16, 0.16, i * 0.05); // small sparks on the metal, nothing from the sky
      if (k === 'water' || k === 'wind') for (let i = 0; i < 2; i++) gust(() => low, c, { r: 0.7 * s, h: 1.4 * s, w: 0.2 * s, time: 0.5, wait: i * 0.07, out: 0.8, a: 0.8 });
      if (k === 'light') for (let i = 0; i < 4; i++) ray(p, c, { h: rnd(1.2, 2.2) * s, w: 0.18 * s, time: 0.4, lean: 1.2, wait: i * 0.02, a: 0.6 });
      if (k === 'earth' || k === 'dark') go(() => { for (let i = 0; i < 6 * some; i++) { const q = around(low, 0.4); smoke(q, k === 'dark' ? SOOT : DUST, s * 0.8, V(q.x - low.x, 0.25, q.z - low.z).multiplyScalar(4), 0.9); } });
    },
    // The element lives on the monster: flames, arcs, drops or smoke at fixed places on the body (hands, weapon, head, tail, wings).
    // power: about 0.45 for a small one at rest, 0.85 for a boss, 1.35 while it strikes.
    aura(m, dt, power) {
      const k = element(m.card), c = m.tone ??= tint(k, m.glow), s = size(m) * 0.62, pts = anchors(m), one = () => { const b = pts[Math.floor(Math.random() * pts.length)]; return V().setFromMatrixPosition(b.matrixWorld).add(V(rnd(-0.06, 0.06), rnd(-0.04, 0.08), rnd(-0.06, 0.06))); };
      m.due = (m.due ?? 0) + dt * power ** 1.5 * pts.length * some * ({ fire: 5, soul: 3.5, bolt: 3.2, water: 3.5, wind: 3, light: 3.5, dark: 5, earth: 2 }[k] ?? 6 * (MUCH[k]?.[3] ?? 0));
      for (; m.due > 1; m.due--) {
        if (k === 'fire' || k === 'soul') { const p = one(); if (power > 0.3) lick(p, c, s * rnd(0.9, 1.3)); else tongue(p, c, s * rnd(0.7, 1.15), V(rnd(-0.15, 0.15), rnd(0.8, 1.7), rnd(-0.15, 0.15))); if (rnd() < 0.16) ember(p, c, 1, 0.6); }
        else if (k === 'bolt') { const a = one(), b = one(); if (a.distanceTo(b) > 0.15) bolt(a, b, c, 0.085 * s, 0.13, 0.22); if (rnd() < 0.3) breath.bolt(a, c, 0.8, 0.5); }
        else if (k === 'dark') { const p = one(); if (rnd() < 0.6) smoke(p, SOOT, s * 0.75, V(rnd(-0.2, 0.2), rnd(0.3, 0.8), rnd(-0.2, 0.2))); else tongue(p, c, s * 0.75, V(0, rnd(0.6, 1.2), 0)); }
        else if (k === 'water') { const p = one(); puff(p, V(rnd(-0.3, 0.3), rnd(0, 0.6), rnd(-0.3, 0.3)), rnd(0.6, 1), c, { shape: DROP, w: 0.045 * s, h: 0.07 * s, pull: 5, add: 0, lie: true }); }
        else if (k === 'earth') { if (rnd() < 0.5) puff(around(m.root.position, m.wide * rnd(0.25, 0.45), 0.1), V(0, rnd(0.5, 1), 0), rnd(1.2, 2), ROCK, { shape: STONE, w: rnd(0.04, 0.09) * s, pull: 0, drag: 0.4, add: 0, spin: rnd(-2, 2) }); else smoke(around(m.root.position, m.wide * 0.4), DUST, 0.45); }
        else breath[k](one(), c, 0.75, 0.35);
      }
      if ((k === 'wind' || k === 'water') && m.now !== m.clips?.attack && (m.blow = (m.blow ?? rnd(1)) - dt * power) < 0) { m.blow = 0.75; gust(root(m), c, { r: m.wide * rnd(0.34, 0.5), h: m.tall * rnd(0.4, 0.8), y: rnd(0.4), w: 0.13 * s, time: 1.2, a: 0.5 }); }
      if (k === 'light' && (m.blow = (m.blow ?? rnd(1)) - dt * power) < 0) { m.blow = 0.6; ray(around(m.root.position, m.wide * rnd(0.1, 0.4)), c, { h: m.tall * 1.25, w: 0.16 * s, time: 1.1, a: 0.3 }); }
    },
    step(dt, camera) {
      clock.value += dt;
      for (let i = 0; i < jobs.length; i++) { const j = jobs[i]; if ((j.wait -= dt) > 0) continue; j.age += dt; j.due += dt * j.rate; while (j.due > 0) { j.due--; j.f(dt, Math.min(1, j.age / j.time)); } if (j.age >= j.time) jobs.splice(i--, 1); }
      let n = 0;
      for (const x of P) {
        if (x.life <= 0) continue; x.life -= dt; if (x.life <= 0) continue;
        x.v.y -= x.pull * dt; x.v.multiplyScalar(Math.exp(-x.drag * dt)); x.at.addScaledVector(x.v, dt); x.turn += x.spin * dt;
        if (x.at.y < 0.06 && x.v.y < 0) { if (x.floor) { x.at.y = 0.06; x.v.multiplyScalar(0.45); x.v.y *= -0.7; x.spin *= 0.5; } else if (x.shape === DROP) { x.life = 0; continue; } else x.at.y = 0.06; }
        const age = 1 - x.life / x.time, g = 1 + (x.grow - 1) * age, w = x.lie ? x.v : UP;
        at.aAt.setXYZ(n, x.at.x, x.at.y + (x.shape === FLAME ? x.h * 0.6 : 0), x.at.z); at.aWay.setXYZ(n, w.x, w.y, w.z); at.aLook.setXYZW(n, x.shape, age, x.seed, x.turn); at.aSize.setXY(n, x.w * g, x.h * g); at.aTone.setXYZW(n, x.c.r, x.c.g, x.c.b, x.add); n++;
      }
      quad.instanceCount = n; cloud.visible = n > 0; if (n) for (const k in at) at[k].needsUpdate = true;
      let any = false; const T = V(), F = V(), X = V();
      L.forEach((l, r) => {
        if (l.life > 0) { if (l.wait > 0) l.wait -= dt; else l.life -= dt; }
        const on = l.life > 0 && l.wait <= 0; if (on) { any = true; l.draw(l, 1 - l.life / l.time); }
        for (let i = 0; i < S; i++) {
          const o = (r * S + i) * 2; if (!on) { lp.setXYZ(o, 0, -90, 0); lp.setXYZ(o + 1, 0, -90, 0); continue; }
          const p = l.p[i]; T.subVectors(l.p[Math.min(S - 1, i + 1)], l.p[Math.max(0, i - 1)]); F.subVectors(camera.position, p); X.crossVectors(T, F).normalize().multiplyScalar(l.w * (l.ends ? 0.25 + 0.75 * Math.sin((i / (S - 1)) * Math.PI) ** 0.6 : 1));
          lp.setXYZ(o, p.x - X.x, p.y - X.y, p.z - X.z); lp.setXYZ(o + 1, p.x + X.x, p.y + X.y, p.z + X.z);
          const fade = l.kind === 1 ? Math.sin((i / (S - 1)) * Math.PI) : 1; for (const e of [o, o + 1]) { lt.setXYZW(e, l.c.r, l.c.g, l.c.b, l.a * fade); lk.setX(e, l.kind); }
        }
      });
      lines.visible = any; lp.needsUpdate = lt.needsUpdate = lk.needsUpdate = true;
    },
  };
}

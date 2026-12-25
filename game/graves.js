// The graveyards: a small sculpture for each deck (blender/grave.py), into whose mouth the fallen cards fly.
// The model brings its moving parts along, each with the way it moves; here they get their life: a slow breath of light that grows with the number
// of the fallen, a wisp for every one of them, a mouth that shuts on what falls in, and the picture of the last one, glimmering in the depth.
import * as THREE from 'three';
import { W as WIDE, H as TALL, facts, place } from '../viewer/print.js';
import { fileOf } from '../viewer/look.js';

const { lerp, clamp, smoothstep: smooth } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), mild = (t) => t * t * (3 - 2 * t);
export const FULL = 15; // so many lie there when it shines brightest
const FLY = 0.62, APART = 0.24, REACT = 0.68; // seconds: a flight, between two that fall in, until the mouth is open again

// The mouth, seen from above: p runs from -1 to 1, y towards the owner; deep(d) is the same place d metres further down. low, mid, hot: from the dark bottom to the brightest.
const MOUTH = {
  Dragon: ['#ff6a1c', '#2a0603', '#d8330a', '#ffb347', `vec2 q = deep(.12) * 1.5; q += .22 * vec2(fb(q * 1.6 + t * .10), fb(q * 1.6 + 7. - t * .08)); vec2 e = cells(q * 2.1 + vec2(0., t * .05)); float k = smoothstep(.34, .02, e.x), plate = .5 + .5 * n2(q * 6.);
    float heat = fb(deep(.4) * 1.4 - t * .12); c = mix(low * (.55 + plate), mid, k); c = mix(c, hot, k * k * smoothstep(.35, .75, heat)); c += mid * .35 * heat;`],
  Magician: ['#a673ff', '#0a0626', '#4a2ba8', '#e6d2ff', `vec2 q = deep(.5), w = turn(q, .35 * log(length(q) + .12) * 2.2 - t * .10); float a = atan(w.y, w.x), arm = pow(.5 + .5 * sin(a * 2. + fb(w * 2.) * 2.6), 2.) * smoothstep(1.25, .15, length(q));
    c = low + mid * (.35 + .9 * arm * fb(w * 3. + 4.)) + hot * .55 * exp(-length(q) * 5.); c += hot * stars(turn(deep(.7), -t * .05) * 5., t) + hot * .7 * stars(turn(deep(.25), t * .03) * 3.2 + 5., t);`],
  Fish: ['#4fd8ff', '#03214a', '#0e79c9', '#e6fbff', `vec2 q = deep(.10 + .5 * (1. - r)); float l = log(length(q) + .10), a = atan(q.y, q.x) + l * 2.6 - t * 1.1; float f = fb(vec2(a * 1.6, l * 3.4 + t * .5)) * .5 + .5 * sin(a * 3. + fb(q * 3.) * 2.);
    c = mix(low, mid, smoothstep(.0, .95, length(q))); c = mix(c, hot, smoothstep(.62, .95, f) * smoothstep(.12, .55, length(q)) * .85); c += mid * .8 * exp(-length(q) * 4.5);`],
  Tech: ['#8fe6ff', '#04090f', '#1f86b8', '#e8fbff', `vec2 q = deep(.55); float d = length(q), k = 0.; for (int i = 0; i < 4; i++) { float z = fract(float(i) * .25 - t * .11), R = mix(1.05, .06, z); vec2 s = deep(.05 + z * .9); k += smoothstep(.055, .0, abs(length(s) - .92)) * (1. - z) * z * 3.2; }
    vec2 g = abs(fract(q * 5.) - .5); c = low + mid * (.25 + .5 * exp(-d * 2.6)) + hot * k * .75 + mid * .22 * smoothstep(.46, .5, max(g.x, g.y)); c += hot * exp(-d * 9.) * (.8 + .2 * sin(t * 3.));`],
  Sports: ['#ffb45a', '#3c1604', '#e8761a', '#fff0d0', `vec2 q = deep(.2); float f = fb(q * 1.7 + vec2(t * .10, t * .22)), h = fb(q * 3.1 - vec2(t * .16, -t * .3) + f * 1.4); c = mix(low, mid, smoothstep(.2, .75, f)); c = mix(c, hot, smoothstep(.42, .85, h) * .85);`],
  Myth: ['#ffd978', '#5a3204', '#f0a828', '#fffbe6', `vec2 q = deep(.25); float d = length(q), a = atan(q.y, q.x), w = .5 + .5 * sin(a * 16. + sin(t * .5) * 2.), v = .5 + .5 * sin(a * 9. - t * .35); c = mix(low, mid, smoothstep(1.15, .2, d + .16 * w * v)); c = mix(c, hot, smoothstep(.62, .0, d + .12 * w) * .95); c += mid * .3 * fb(vec2(a * 3., d * 4. + t * .5));`],
  Undead: ['#4fe0c8', '#021512', '#138c80', '#d8fff2', `vec2 q = deep(.35); float f = 0.; vec2 s = q * vec2(1.7, 1.2); s.y += t * .55; s.x += .3 * sin(q.y * 3. + t); f = fb(s * 1.5 + fb(s * 2.4 + 3.)); float up = smoothstep(-1.1, 1., q.y);
    c = mix(low, mid, smoothstep(.34, .72, f + up * .22)); c = mix(c, hot, smoothstep(.62, .92, f + up * .18));`],
  Garden: ['#b8f060', '#12300a', '#68bf2e', '#f6ffb0', `vec2 q = deep(.45); float d = length(q), f = fb(q * 2.2 + t * .06); c = mix(mid, low, smoothstep(.1, 1.05, d + .5 * (f - .5))); c += hot * .55 * exp(-d * 3.2); c += hot * .9 * stars(turn(deep(.2), t * .04) * 2.6 + vec2(0., t * .10), t) + hot * .6 * stars(deep(.5) * 3.4 + vec2(t * .06, 0.), t);`],
  Dino: ['#ffab3c', '#0b0705', '#3a1c0a', '#ffc766', `vec2 q = vAt * 1.2; vec2 s = q * 1.6 + .5 * vec2(fb(q * 1.3 + t * .07), fb(q * 1.3 + 5. - t * .06)); float h = fb(s * 1.4), x = fb(s * 1.4 + vec2(.10, 0.)) - h, y = fb(s * 1.4 + vec2(0., .10)) - h; float shine = pow(clamp(1. - length(vec2(x, y) * 9. - vec2(-.45, .55)), 0., 1.), 2.);
    c = low + mid * .7 * h + vec3(.55, .6, .7) * shine * .6; c += (hot * .5 + mid) * smoothstep(.55, .9, fb(deep(.4) * 1.5 + 9. - t * .05)); for (int i = 0; i < 4; i++) { float a = float(i) * 2.4 + 1., z = fract(t * .16 + float(i) * .27); vec2 b = vec2(cos(a), sin(a)) * (.25 + .14 * float(i)); float d = length(vAt - b) / (.05 + .15 * z); c += hot * .8 * (smoothstep(1., .9, d) * smoothstep(.55, 1., d)) * smoothstep(1., .85, z) + hot * .25 * smoothstep(1., .0, d) * (1. - z); }`],
  Shadow: ['#9a8cff', '#020207', '#1c1850', '#e4deff', `vec2 q = vAt; float d = length(q), w = .02 * sin(d * 22. - t * 1.6); q += normalize(q + .001) * w; vec2 m = q - vec2(-.18, -.2); float moon = smoothstep(.40, .37, length(m)) * smoothstep(.36, .42, length(m - vec2(.17, -.07)));
    c = low + mid * .5 * fb(deep(.4) * 1.8 + t * .05) + hot * .55 * moon * (.7 + .3 * n2(q * 8. + t * .6)); c += mid * 2.2 * smoothstep(.72, 1., d); c += hot * .4 * stars(deep(.6) * 4., t);`],
  Candy: ['#ff8cc8', '#7a1246', '#f0559e', '#fff0f8', `vec2 q = deep(.08); float d = length(q), a = atan(q.y, q.x) + d * 4.2 - t * .35, s = smoothstep(-.12, .12, sin(a * 3.)); c = mix(mid, hot * .82, s); c = mix(c, low, smoothstep(.75, 1.15, d)); c += vec3(1.) * .5 * smoothstep(.12, .0, abs(length(vAt - vec2(-.1, .15)) - .62)) * smoothstep(.1, .9, dot(normalize(vAt + .001), normalize(vec2(-.6, -.8))));`],
  Clockwork: ['#ffa24a', '#1c0a04', '#c2501a', '#ffe0a8', `float f = fb(deep(.7) * 2. + vec2(t * .1, -t * .2)); c = mix(mid * .7, hot, smoothstep(.35, .8, f)); vec2 q = deep(.3) - vec2(-.32, .22); float g = gear(turn(q, t * .35), .62, 11.); vec2 s = deep(.45) - vec2(.44, -.34); g = max(g, gear(turn(s, -t * .5), .44, 8.)); c = mix(c, low * .8, g * .93);`],
  Arcade: ['#ff5ad0', '#0a0420', '#3a1a8c', '#aefaff', `vec2 q = floor(deep(.04) * 15.) / 15. + .033; float col = floor(q.x * 15.), z = h1(vec2(col, 3.)), y = fract(q.y * .5 + .5 - t * (.10 + .16 * z) + z * 7.), on = step(.42, h1(vec2(col, 9.))); vec3 kind = mix(vec3(1., .25, .75), vec3(.25, .95, 1.), step(.5, h1(vec2(col, 5.))));
    c = low + mid * .35 * (1. - abs(q.y)); c += kind * on * smoothstep(.45, 1., y) * .8; c += hot * step(.94, y) * on; c *= .78 + .22 * sin(vAt.y * uHalf.y * 95.); vec2 g = abs(fract(deep(.04) * 15.) - .5); c *= 1. - .35 * smoothstep(.40, .5, max(g.x, g.y));`],
  Starship: ['#6cc8ff', '#041230', '#1f7fe0', '#eafaff', `vec2 q = deep(.30); float d = length(q), f = fb(normalize(q + .001) * 1.7 + d * 2.6 - t * .55); c = mix(low, mid, smoothstep(1.2, .3, d + .5 * (f - .5))); c = mix(c, hot, smoothstep(.62, .02, d + .4 * (f - .5)) * .9); c += mid * .6 * smoothstep(.09, .0, abs(d - .80));`],
  Topology: ['#b79cff', '#1a0f3c', '#7a5ce0', '#f3ecff', `vec2 q = deep(.35); float d = length(q), a = atan(q.y, q.x), w = abs(sin(a * 1.5 + d * 3.6 - t * .30)); c = mix(low, mid, smoothstep(1.15, .1, d)); c = mix(c, hot, smoothstep(.22, .04, w) * smoothstep(.08, .45, d) * .7); c += mid * .5 * smoothstep(.75, .1, w) * d + hot * .5 * exp(-d * 5.);`],
  Bird: ['#8ad8ff', '#0c3a6a', '#4aa8e4', '#f4fcff', `vec2 q = deep(.6) * 1.3; float f = fb(q * 1.5 + vec2(t * .07, t * .02)), g = fb(deep(.25) * 2.2 + vec2(t * .11, 4.)); c = mix(low, mid, smoothstep(1.1, .1, length(q))); c = mix(c, hot, smoothstep(.5, .74, f) * .5); c = mix(c, hot, smoothstep(.62, .85, g) * .25);`],
  Egypt: ['#ffc24a', '#2a1404', '#c9781c', '#fff0b8', `vec2 q = deep(.3), w = turn(q, 1.6 * log(length(q) + .15) - t * .12); float s = fb(w * 4.2), d = length(deep(.8)); c = mix(low, mid, smoothstep(.28, .75, s)); c += hot * .8 * smoothstep(.46, .36, d) + mid * .6 * exp(-d * 2.4);`],
  Norse: ['#7fe4ff', '#03141f', '#1c6c94', '#e4fbff', `vec2 q = deep(.4); float f = fb(vec2(q.x * 1.6 + t * .05, q.y * .5)), b = smoothstep(.34, .0, abs(q.y * .6 + .5 * sin(q.x * 1.8 + f * 3. + t * .18))); c = mix(low, mid, .35 + .5 * fb(deep(.7) * 2. - t * .04)); c += mix(mid, vec3(.35, 1., .75), .5) * b * .6; c += hot * .5 * smoothstep(.72, .9, fb(vAt * 3.2 + vec2(t * .03, 0.)));`],
  Puppy: ['#ffc870', '#3a1c0a', '#c47a30', '#fff0c4', `vec2 q = deep(.4); float d = length(q), f = fb(q * 2. + t * .05); c = mix(mid, low, smoothstep(.1, 1.05, d + .4 * (f - .5))); c += hot * .5 * exp(-d * 3.4); c += hot * .7 * stars(deep(.2) * 2.4 + vec2(0., t * .08), t);`],
  Puppet: ['#ffb27a', '#24081a', '#a83a48', '#ffe2ac', `vec2 q = deep(.45); float d = length(q * vec2(.8, 1.)), f = fb(q * 1.6 + vec2(0., t * .10)); c = mix(mid, low, smoothstep(.1, 1.25, d + .5 * (f - .5))); c += hot * .45 * exp(-d * 2.6); for (int i = 0; i < 5; i++) { float k = float(i) - 2., z = .10 + .09 * float(i); vec2 s = deep(z); c += hot * .42 * smoothstep(.022, .004, abs(s.x - k * .34 - .05 * sin(s.y * 2.2 + t * .5 + k * 1.7))) * (1. - z); }`],
  Kitchen: ['#ffb06a', '#4a1408', '#e0603a', '#fff0d0', `vec2 q = turn(deep(.3), t * .08); float f = fb(q * 1.7); c = mix(low, mid, smoothstep(.15, .65, f)); c = mix(c, hot, smoothstep(.62, .9, f) * .5); c += hot * .3 * exp(-length(q) * 3.);`],
  Trooper: ['#ffb35c', '#120d06', '#6a4a1c', '#ffd9a0', `vec2 q = deep(.4); c = low + mid * (.3 + .9 * fb(q * 1.8 + vec2(t * .06, -t * .10))) + hot * .6 * exp(-length(q) * 3.2);`],
  Racer: ['#c6e61e', '#080b04', '#46580f', '#f2ffd0', `vec2 q = deep(.3); float d = length(q), a = atan(q.y, q.x), w = fract(d * 2.2 - t * .25); c = low + mid * (.4 + .5 * smoothstep(.2, 1., w)) + hot * .55 * smoothstep(.86, .98, w) * smoothstep(1.2, .3, d);`],
  Hero: ['#ff5aa8', '#160a1c', '#a01c60', '#ffe0ee', `vec2 q = turn(deep(.35), t * .12); float d = length(q), a = atan(q.y, q.x), n = smoothstep(.30, .42, abs(fract(a / 1.0472) - .5)); c = mix(low, mid, smoothstep(1.1, .1, d) * .75); c += mid * .8 * smoothstep(.10, .02, abs(d - .62)) * (1. - n) + hot * exp(-d * 5.) * .55;`],
};
MOUTH.Pixel = MOUTH.Arcade;
const COMMON = `varying vec2 vAt; varying vec3 vEye; uniform float t, uLit, uFlash, uFace, uHint, uBox; uniform vec3 low, mid, hot; uniform vec2 uHalf; uniform sampler2D tFace; uniform vec4 uWin;
  float h1(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h1(i), h1(i+vec2(1,0)), f.x), mix(h1(i+vec2(0,1)), h1(i+vec2(1,1)), f.x), f.y); }
  float fb(vec2 p){ return n2(p) * .55 + n2(p * 2.1 + 3.7) * .29 + n2(p * 4.3 + 9.1) * .16; }
  vec2 turn(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(p.x * c - p.y * s, p.x * s + p.y * c); }
  vec2 deep(float d){ return vAt - vEye.xz / max(vEye.y, .3) * d / uHalf; }
  vec2 cells(vec2 p){ vec2 i = floor(p), f = fract(p); float a = 9., b = 9.; for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) { vec2 g = vec2(x, y), o = vec2(h1(i + g), h1(i + g + 31.)); float d = length(g + o - f); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return vec2(b - a, a); }
  float stars(vec2 p, float t){ vec2 i = floor(p), f = fract(p) - .5; float h = h1(i + 11.); vec2 o = (vec2(h1(i), h1(i + 7.)) - .5) * .7; float d = length(f - o); return step(.45, h) * (.45 + .55 * sin(t * (1. + 2. * h) + h * 40.)) * (exp(-d * 26.) * 1.6 + exp(-d * 9.) * .16); }
  float gear(vec2 p, float R, float n){ float d = length(p), a = atan(p.y, p.x), e = R * (1. - .15 * smoothstep(-.35, .35, sin(a * n))); return smoothstep(e + .03, e - .03, d) * (1. - smoothstep(R * .56, R * .5, d) * (1. - smoothstep(R * .13, R * .07, abs(sin(a * 2.) * d))) * smoothstep(R * .2, R * .26, d)); }`;
const SHEET = (draw) => `${COMMON}
  void main(){ float r = mix(length(vAt), max(abs(vAt.x), abs(vAt.y)), uBox); vec3 c = low; ${draw}
    float power = .10 + 1.05 * uLit; c = mix(vec3(dot(c, vec3(.3, .59, .11))) * .5, c, .35 + .65 * min(1., uLit * 2.)) * power; c *= mix(.42, 1., smoothstep(1., .74, r)); // the wall keeps its rim in the shade
    if (uFace > 0.) { vec2 w = vAt + .05 * (vec2(n2(vAt * 2.6 + t * .5), n2(vAt * 2.6 + 9. - t * .45)) - .5), q = uWin.xy + w * uHalf * min(uWin.z / uHalf.x, uWin.w / uHalf.y) * .97 / vec2(${WIDE.toFixed(3)}, ${TALL.toFixed(3)}); // the last one, in the depth: the picture on his card
      vec3 f = texture2D(tFace, q).rgb; f = mix(vec3(dot(f, vec3(.3, .59, .11))), f, .6); f = f * mix(vec3(1.), mix(mid, hot, .6) * 1.25, .6) * 1.3 + f * f * hot * .5; float m = smoothstep(.98, .55, r) * (.62 + .22 * n2(vAt * 4. + t * .7)); c = mix(c, f * (.55 + .5 * uLit), uFace * m); }
    c += hot * (uFlash * (1.3 - .7 * r) + uHint * .22);
    gl_FragColor = vec4(c, 1.); #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`.replace('1.); #include', '1.);\n#include');

const files = new Map(); // deck -> its model, once for both sides
const light = (deck) => (MOUTH[deck] ?? MOUTH.Undead)[0];

export function createGraves(loader, { scene, tween, after, add, drop, glowing, small = false, calm = false, cards = null }) {
  const yards = [null, null], quad = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true;
  const model = (deck) => { const name = fileOf(MOUTH[deck] ? deck : 'Undead'); if (!files.has(name)) { const p = loader.loadAsync(`assets/graves/${name}.glb`); files.set(name, p); p.catch(() => files.delete(name)); } return files.get(name); };

  // Light that lies over the mouth and round the foot: soft sheets without hard edges.
  const veil = (o, frag, w, d) => { const m = new THREE.Mesh(quad, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: o, vertexShader: 'varying vec2 p; uniform vec2 uSize; void main(){ p = position.xz * uSize; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec2 p; ${frag}` })); o.uSize = { value: new THREE.Vector2(w, d) }; m.scale.set(w, 1, d); return m; };
  const WISPS = small ? 9 : FULL, PUFFS = small ? 14 : 26;

  function build(y, gltf) {
    const root = new THREE.Group(), u = y.u, own = gltf.scene.clone(); y.root = root; root.add(own); y.parts = []; y.skins = new Map();
    own.traverse((o) => {
      const how = o.userData.m && (typeof o.userData.m === 'string' ? JSON.parse(o.userData.m) : o.userData.m);
      if (how) y.parts.push({ o, how, p: o.position.clone(), q: o.quaternion.clone(), axis: ['turn', 'spin', 'sway'].reduce((a, k) => (how[k] ? { ...a, [k]: V(...how[k]).normalize() } : a), {}), move: how.move && V(...how.move).applyQuaternion(o.quaternion), lift: how.lift && V(...how.lift) });
    });
    const meshes = []; own.traverse((o) => { if (o.isMesh) meshes.push(o); });
    for (const o of meshes) {
      if (o.name.startsWith('pool')) { y.pool = o; continue; }
      const glass = o.material.name.startsWith('glass'), key = o.material; if (!y.skins.has(key)) y.skins.set(key, glass ? pane(o.material, u) : skin(o.material, u)); o.material = y.skins.get(key);
      o.castShadow = !glass; o.receiveShadow = !glass; if (glass) o.renderOrder = 4;
    }
    const box = new THREE.Box3().setFromBufferAttribute(y.pool.geometry.attributes.position).applyMatrix4(new THREE.Matrix4().makeScale(1, 1, 1)); own.updateMatrixWorld(true); box.applyMatrix4(y.pool.matrixWorld); // the place of the mouth, root at the origin
    const mid = box.getCenter(V()), size = box.getSize(V()); y.at = mid.clone(); u.uHalf.value.set(size.x / 2, size.z / 2);
    y.pool.material = new THREE.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec2 vAt; varying vec3 vEye; void main(){ vAt = uv * 2. - 1.; vec4 w = modelMatrix * vec4(position, 1.); vEye = normalize(cameraPosition - w.xyz); vEye = normalize(vec3(dot(vEye, normalize(modelMatrix[0].xyz)), max(vEye.y, .2), dot(vEye, normalize(modelMatrix[2].xyz)))); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: SHEET((MOUTH[y.deck] ?? MOUTH.Undead)[4]), side: THREE.DoubleSide });
    y.pool.receiveShadow = y.pool.castShadow = false;
    // A wisp for each of the fallen, and the puff when one falls in. All of it is worked out on the graphics card.
    const n = WISPS + PUFFS, seed = new Float32Array(n * 3), no = new Float32Array(n), g = new THREE.BufferGeometry(); for (let i = 0; i < n; i++) { seed.set([(i * 0.618034) % 1, (i * 0.754877 + 0.13) % 1, (i * 0.569840 + 0.41) % 1], i * 3); no[i] = i; }
    g.setAttribute('position', new THREE.BufferAttribute(seed, 3)); g.setAttribute('no', new THREE.BufferAttribute(no, 1));
    y.specks = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: `attribute float no; uniform float t, uN, uLit, uPuff, uBlow, uDots, uScale; uniform vec2 uHalf; varying float a; void main(){ vec3 s = position, p; float big;
        if (no < ${WISPS}.) { float w = s.x * 6.283 + t * (.25 + .35 * s.y), k = .28 + .5 * s.z; p = vec3(cos(w) * uHalf.x * k, .07 + .34 * s.y + .07 * sin(t * 1.1 + s.x * 40.), sin(w) * uHalf.y * k); big = .05 + .035 * s.y; a = step(no + .5, uN) * (.5 + .5 * sin(t * 1.7 + s.z * 60.)) * (.45 + .55 * uLit); }
        else { float e = uPuff / (.55 + .5 * s.y), w = s.x * 6.283, o = 1. - (1. - min(e, 1.)) * (1. - min(e, 1.)); p = vec3(cos(w) * uHalf.x * (.5 + .75 * o * (.5 + s.z)), .1 + (.35 + 1.1 * s.y) * o * uBlow, sin(w) * uHalf.y * (.5 + .75 * o * (.5 + s.z))); big = .05 + .09 * s.z; a = step(e, 1.) * (1. - e) * (1. - e) * uBlow; }
        vec4 q = modelViewMatrix * vec4(p, 1.); gl_PointSize = max(1.5, big * uScale * uDots / -q.z); gl_Position = projectionMatrix * q; }`,
      fragmentShader: 'uniform vec3 hot, uGlow; varying float a; void main(){ float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(mix(uGlow * 1.6, hot * 1.8, smoothstep(.5, .0, d)), a * smoothstep(1., .15, d)); }' })); y.specks.frustumCulled = false; y.specks.renderOrder = 6; y.specks.position.copy(y.at); root.add(y.specks);
    // A breath of light over the mouth, a ring of mist that a fall drives out, and the light round the foot of one that may be chosen.
    y.mist = veil(u, 'uniform vec3 uGlow; uniform vec2 uHalf; uniform float t, uLit, uPuff, uBlow, uFlash; void main(){ float r = length(p / uHalf), e = uPuff / .75, R = mix(.7, 1.75, 1. - (1. - min(e, 1.)) * (1. - min(e, 1.))); float a = uLit * .16 * exp(-r * r * 1.3) + uFlash * .5 * exp(-r * r * 1.6) + uBlow * step(e, 1.) * (1. - e) * (1. - e) * .8 * exp(-pow((r - R) * 5.5, 2.)); gl_FragColor = vec4(uGlow * 1.3, a * smoothstep(2.05, 1.7, r)); }', u.uHalf.value.x * 4.2, u.uHalf.value.y * 4.2); y.mist.position.copy(y.at).y += 0.2; y.mist.renderOrder = 5;
    y.halo = veil(u, 'uniform vec3 uGlow; uniform float uHint; void main(){ vec2 q = vec2(abs(p.x) - 1.18, abs(p.y - .61) - .79), c = max(q, 0.); float d = min(length(p - vec2(0., -.18)) - 1.18, length(c) + min(max(q.x, q.y), 0.)); gl_FragColor = vec4(mix(uGlow, vec3(1.), .45) * 1.5, uHint * (d > 0. ? exp(-d * 5.) + .8 * exp(-d * 26.) : 0.) * smoothstep(.8, .5, d)); }', 4, 4.6); y.halo.position.y = 0.03; y.halo.renderOrder = 2;
    root.add(y.mist, y.halo); seat(y); scene.add(root);
  }
  // The painted surface, with the mouth's own light in it (the emissive picture) and a bright edge while it may be chosen.
  function skin(src, u) {
    const m = src.clone(); for (const k of ['map', 'normalMap', 'emissiveMap', 'roughnessMap']) if (m[k]) m[k].anisotropy = 4; m.emissive.set('#fff'); m.envMapIntensity = 1.15;
    m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uHint: u.uHint, uGlow: u.uGlow, uGleam: u.uGleam }); s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uHint, uGleam; uniform vec3 uGlow;\nvoid main() {').replace('#include <opaque_fragment>', `outgoingLight += totalEmissiveRadiance * (uGleam - 1.);
      { float lit = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)); if (lit > .7) outgoingLight *= (.7 + .6 * (1. - exp(-(lit - .7) * 1.4))) / lit; } float rim = 1. - abs(dot(normalize(vViewPosition), normal)); outgoingLight += mix(uGlow, vec3(1.), .4) * uHint * (.10 + 1.1 * rim * rim * rim);
      #include <opaque_fragment>`); };
    m.customProgramCacheKey = () => 'grave'; return m;
  }
  function pane(src, u) {
    const m = new THREE.MeshStandardMaterial({ name: src.name, color: '#fff', vertexColors: true, roughness: 0.06, metalness: 0, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.4 });
    m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uHint: u.uHint }); s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uHint;\nvoid main() {').replace('#include <opaque_fragment>', 'float rim = pow(1. - abs(dot(normalize(vViewPosition), normal)), 3.2); outgoingLight = outgoingLight * .7 + diffuseColor.rgb * (.10 + rim * .9); diffuseColor.a = clamp(.015 + rim * .7 + uHint * .1 + dot(reflectedLight.directSpecular, vec3(.5)), 0., 1.);\n#include <opaque_fragment>'); };
    m.customProgramCacheKey = () => 'pane'; return m;
  }
  const clean = (g) => g.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const k of ['map', 'normalMap', 'emissiveMap', 'roughnessMap']) o.material[k]?.dispose(); o.material.dispose(); } });
  const seat = (y) => { if (!y.root) return; y.root.position.copy(y.pos); y.root.rotation.y = y.yaw; y.root.scale.setScalar(y.size); y.u.uScale.value = y.size; y.root.visible = y.seen; };
  function away(y) { if (!y) return; y.gone = true; if (!y.root) return; scene.remove(y.root); for (const m of y.skins.values()) m.dispose(); for (const o of [y.pool, y.specks, y.mist, y.halo]) o.material.dispose(); y.specks.geometry.dispose(); y.u.uFace.value = 0; }
  const mouth = (y) => (y.root ? y.at.clone().multiplyScalar(y.size).applyAxisAngle(V(0, 1, 0), y.yaw).add(y.pos) : y.pos.clone().setY(0.6));

  // Whoever lies on top shows through the surface: his card's own picture.
  function face(y, card) {
    const key = card ? card.slug ?? `${card.kind} ${card.deck}` : ''; if (y.key === key) return; y.key = key; y.show = 0; y.next = null; if (!card || !cards) return;
    const o = cards.make(card); y.next = o.body.material[0].map; o.dispose(); const [l, low, r, high] = place(facts(card).kind, true).win; y.win = [0.5 + (l + r) / 2 / WIDE, 0.5 - (low + high) / 2 / TALL, (r - l) / 2, (high - low) / 2];
  }
  const settle = (y) => { y.shown = y.n; face(y, y.top); };

  // ---- what flies: a small comet with a tail, and the card itself, if there is one
  const TAIL = small ? 22 : 44;
  function comet(color, big) {
    const at = new Float32Array(TAIL * 3), no = new Float32Array(TAIL).map((_, i) => i / TAIL), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('no', new THREE.BufferAttribute(no, 1));
    const o = add(new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(color) }, k: { value: big }, uDots: dots, f: { value: 1 } }, vertexShader: 'attribute float no; uniform float k, uDots, f; varying float a, h; void main(){ vec4 q = modelViewMatrix * vec4(position, 1.); h = no; a = f * pow(1. - no, 1.6) * (no < .001 ? 1. : .42); gl_PointSize = k * uDots * (no < .001 ? .95 : .55 * (1. - no * .75)) / -q.z; gl_Position = projectionMatrix * q; }', fragmentShader: 'uniform vec3 c; varying float a, h; void main(){ float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(mix(c * 1.4, vec3(1.9), smoothstep(.45, .0, d) * (1. - h)), a * smoothstep(1., .0, d) * smoothstep(1., .3, d)); }' }))); o.frustumCulled = false;
    o.trace = (path, t, fade = 1) => { for (let i = 0; i < TAIL; i++) { const p = path(Math.max(0, t - i * (small ? 0.017 : 0.0085))); at.set([p.x + Math.sin(i * 2.4) * 0.010 * i * (1 - t), p.y, p.z + Math.cos(i * 3.1) * 0.010 * i * (1 - t)], i * 3); } g.attributes.position.needsUpdate = true; o.material.uniforms.f.value = fade; }; return o;
  }
  const dots = { value: 900 };
  // From there up and over, and straight down into the mouth.
  function arc(a, b, high) { const top = b.clone().setY(Math.max(a.y, b.y) + high), p = V(), m = V(); return (t) => { const s = 1 - (1 - t) ** 1.35; m.lerpVectors(a, b, 0.62).setY(top.y * 1.25); const k = s * s * (3 - 2 * s) * 0.35 + s * 0.65; return p.set(0, 0, 0).addScaledVector(a, (1 - k) ** 3).addScaledVector(V((a.x * 2 + b.x) / 3, top.y, (a.z * 2 + b.z) / 3), 3 * k * (1 - k) ** 2).addScaledVector(V(b.x, top.y * 1.05, b.z), 3 * k * k * (1 - k)).addScaledVector(b, k ** 3).clone(); }; }

  function land(y, full) { // it has fallen in: the thing reacts
    y.hit = y.now; y.full = full; y.flash = 1; y.u.uPuff.value = 0; y.u.uBlow.value = full ? 1 : 0.65;
  }
  const api = {
    // The graveyard of player p (0, 1) is that of this deck. at: its place on the ground, turn: degrees, size: 1 on the table.
    place(p, deck, at, { turn = 0, size = 1 } = {}) {
      const old = yards[p]; if (old && old.deck === deck) { old.pos.copy(at); old.yaw = turn * Math.PI / 180; old.size = size; seat(old); return old.ready; }
      away(old); const [glow, low, mid, hot] = (MOUTH[deck] ?? MOUTH.Undead).slice(0, 4).map((c) => new THREE.Color(c)), F = (value) => ({ value });
      const y = yards[p] = { deck, pos: at.clone(), yaw: turn * Math.PI / 180, size, seen: true, n: old?.n ?? 0, shown: old?.shown ?? 0, top: old?.top ?? null, flying: 0, last: -9, hit: -9, full: true, up: -9, flash: 0, lit: 0, run: 0, now: old?.now ?? 0, gape: 0, hinted: false, key: '', show: 0,
        u: { t: F(0), uLit: F(0), uFlash: F(0), uFace: F(0), uHint: F(0), uBox: F(/Undead|Arcade|Pixel/.test(deck) ? 1 : 0), uGleam: F(0.1), uHalf: F(new THREE.Vector2(0.7, 0.7)), tFace: F(blank), uWin: F(new THREE.Vector4(0.5, 0.4, 2, 2)), uN: F(0), uPuff: F(9), uBlow: F(0), uDots: dots, uScale: F(size), uGlow: F(glow), low: F(low), mid: F(mid), hot: F(hot) } };
      y.lit = bright(y.shown); y.key = '-'; face(y, y.top); y.ready = model(deck).then((g) => { if (!y.gone) build(y, g); }).catch(() => {}); return y.ready;
    },
    // How many lie there, and who lies on top. fly: the duel is being shown, so whoever is still in the air is counted when he lands. Call it after take().
    sync(p, n, top = null, fly = false) {
      const y = yards[p]; if (!y) return; const more = n - y.n; y.n = n; y.top = top;
      if (!fly) { settle(y); y.lit = bright(n); return; } if (y.flying) return; if (more > 0) land(y, true); settle(y);
    },
    // One more falls: from there, as a card if it is known, else as a light in this colour. The promise ends when the mouth has it.
    async take(p, from, card = null, color = null, wait = 0) {
      const y = yards[p]; if (!y) return; if (calm || !y.root || !y.seen) { land(y, true); return; } y.flying++;
      const down = Math.max(y.now + wait + FLY, y.last + APART), hold = down - FLY - y.now; y.last = down; if (hold > 0.01) await after(hold, () => {}); if (y.gone) return;
      const end = mouth(y).add(V(0, -0.12, 0)), path = arc(from.clone(), end, 1.7), tail = comet(color ?? light(y.deck), card ? 0.8 : 1.15), slab = card && cards ? cards.make(card) : null; if (slab) { slab.rotation.order = 'YXZ'; scene.add(slab); }
      await tween(FLY, (t) => { tail.trace(path, t); if (slab) { slab.position.copy(path(t)); const e = mild(t); slab.scale.setScalar(lerp(1, 0.34 * y.size, smooth(t, 0.1, 0.9))); slab.rotation.set(-Math.PI / 2 * smooth(t, 0.35, 0.95), y.yaw + e * Math.PI * 2, 0); slab.shine(1.1 * t * t); } }); drop(tail); if (slab) { scene.remove(slab); slab.dispose(); }
      if (y.gone) return; y.flying--; y.shown = Math.min(y.shown + 1, Math.max(y.n, 1)); land(y, y.last <= y.now + 0.02); if (!y.flying) settle(y);
    },
    // One comes back: he rises out of the mouth and goes there.
    async give(p, to = null, card = null) {
      const y = yards[p]; if (!y) return; y.up = y.now; y.flash = 0.9; y.u.uPuff.value = 0; y.u.uBlow.value = 0.8; if (calm || !y.root || !y.seen) return;
      const a = mouth(y).add(V(0, -0.2, 0)), b = a.clone().setY(a.y + 1.75), tail = comet(light(y.deck), 1), slab = card && cards ? cards.make(card) : null, path = to ? arc(b, to.clone().setY(0.3), 0.5) : null; if (slab) { slab.rotation.order = 'YXZ'; scene.add(slab); }
      await tween(0.6, (t) => { const e = 1 - (1 - t) ** 2.2, at = (q) => V().lerpVectors(a, b, 1 - (1 - q) ** 2.2); tail.trace(at, t, path ? 1 : 1 - smooth(t, 0.7, 1)); if (slab) { slab.position.copy(at(t)); slab.rotation.set(Math.PI * 0.28 * e, y.yaw + (1 - e) * 3.6, 0); slab.scale.setScalar(lerp(0.3, 0.72, e) * y.size); slab.shine(1.3 * (1 - e) + 0.15); slab.clear(smooth(t, 0, 0.12)); } });
      if (path && !y.gone) await tween(0.36, (t) => { const e = t * t; tail.trace(path, e, 1 - smooth(t, 0.8, 1)); if (slab) { slab.position.copy(path(e)); slab.rotation.set(lerp(Math.PI * 0.28, 0, e), y.yaw, 0); slab.scale.setScalar(lerp(0.72, 1, e) * lerp(y.size, 1, e)); slab.shine(1.4 * t * t); slab.clear(1 - smooth(t, 0.72, 1)); } });
      else if (slab) await tween(0.3, (t) => slab.clear(1 - t)); drop(tail); if (slab) { scene.remove(slab); slab.dispose(); }
    },
    hint(p, on) { const y = yards[p]; if (y) y.hinted = !!on; },
    show(p, on) { const y = yards[p]; if (y && y.seen !== on) { y.seen = on; if (y.root) y.root.visible = on; } },
    mouth: (p) => (yards[p] ? mouth(yards[p]) : null), get yards() { return yards; }, // where things fall in; for tests
    // view: how many dots of the picture a metre fills at a distance of one metre.
    step(clock, dt, view = 900) {
      dots.value = view;
      for (const y of yards) if (y) {
        y.now = clock; if (!y.root) continue; const u = y.u, since = clock - y.hit, up = clock - y.up; if (u.uPuff.value < 9) u.uPuff.value += dt; y.flash *= Math.exp(-5.5 * dt); if (y.flash < 0.003) y.flash = 0;
        y.lit += (bright(y.shown) - y.lit) * (1 - Math.exp(-4 * dt)); const breath = calm ? 1 : 1 + 0.09 * Math.sin(clock * 1.15 + (y === yards[1] ? 2 : 0)), hint = y.hinted ? 0.8 + (calm ? 0 : 0.2 * Math.sin(clock * 3.4)) : 0; u.uHint.value += (hint - u.uHint.value) * (1 - Math.exp(-7 * dt));
        u.t.value = calm ? 0 : clock % 2000; u.uLit.value = y.lit * breath; u.uFlash.value = y.flash; u.uN.value = y.shown; u.uGleam.value = 0.04 + 0.95 * y.lit * breath + 1.1 * y.flash;
        if (y.next !== undefined && u.tFace.value !== (y.next ?? blank) && u.uFace.value < 0.02) { u.tFace.value = y.next ?? blank; if (y.next) u.uWin.value.set(...y.win); } const see = u.tFace.value === (y.next ?? blank) && y.next ? 1 : 0; u.uFace.value += (see - u.uFace.value) * (1 - Math.exp(-(see ? 2.2 : 12) * dt)); if (u.uFace.value < 0.01 && !see) u.uFace.value = 0;
        const kick = Math.max(0, 1 - since / 0.9), rise = up < 0.75 ? Math.sin(Math.PI * clamp(up / 0.75, 0, 1)) : 0; y.gape += ((y.flying && y.last - clock < 0.34 ? 1 : 0) - y.gape) * (1 - Math.exp(-(y.flying ? 14 : 30) * dt)); y.run += dt * (calm ? 0 : 1 + 9 * kick * kick + 4 * rise);
        for (const q of y.parts) pose(q, y, clock, since, rise);
      }
    },
    // A new duel: the graveyards of other decks give their memory back.
    keep(decks) { const stay = new Set([...decks, ...yards.map((y) => y?.deck)].map((d) => fileOf(MOUTH[d] ? d : 'Undead'))); for (const [k, p] of files) if (!stay.has(k)) { files.delete(k); p.then(clean).catch(() => {}); } },
    dispose() { yards.forEach(away); yards.fill(null); quad.dispose(); blank.dispose(); for (const f of files.values()) f.then(clean).catch(() => {}); files.clear(); },
  };
  const bright = (n) => (n ? 0.36 + 0.64 * Math.min(1, n / FULL) ** 0.75 : 0.06);
  // How far the mouth is shut, t seconds after something fell in: it snaps, holds, and opens again. One of many only makes it swallow.
  const shut = (t, full) => (t < 0 || t > REACT ? 0 : full ? (t < 0.13 ? (t / 0.13) ** 2 : t < 0.36 ? 1 + 0.07 * Math.sin((t - 0.13) * 44) * Math.exp(-(t - 0.13) * 16) : 1 - mild((t - 0.36) / (REACT - 0.36))) : t < 0.26 ? 0.42 * Math.sin(Math.PI * t / 0.26) : 0);
  const Q = new THREE.Quaternion(), RAD = Math.PI / 180;
  function pose({ o, how, p, q, axis, move, lift }, y, clock, since, rise) {
    const i = how.i ?? 0, x = (calm ? 0 : shut(since - (how.late ?? 0) * 0.14 - (how.wave ? i * how.wave : 0), y.full)) - 0.3 * rise - 0.12 * y.gape; o.quaternion.copy(q);
    if (axis.turn) o.quaternion.multiply(Q.setFromAxisAngle(axis.turn, how.turn[3] * RAD * x)); if (axis.sway && !calm) o.quaternion.multiply(Q.setFromAxisAngle(axis.sway, how.sway[3] * RAD * Math.sin(clock / how.sway[4] * 2 * Math.PI + i * 1.7)));
    if (axis.spin) o.quaternion.premultiply(Q.setFromAxisAngle(axis.spin, how.spin[3] * RAD * y.run)); o.position.copy(p); if (move) o.position.addScaledVector(move, x); if (lift) o.position.addScaledVector(lift, Math.max(y.gape, rise));
    if (how.bob && !calm) o.position.y += how.bob[0] * Math.sin(clock / how.bob[1] * 2 * Math.PI + i * 2.1); if (how.hop && since >= 0 && since < 0.7 && !calm) { const e = since / 0.7; o.position.y += how.hop[0] * Math.abs(Math.sin(Math.PI * how.hop[1] * e)) * (1 - e) ** 1.5 * (y.full ? 1 : 0.4); }
    if (how.size) o.scale.setScalar(1 + (how.size - 1) * x);
  }
  return api;
}

// The battleground: one live 3D scene in which the cards lie, the monsters stand and every attack happens.
// The screen (table.js) tells it what is on the table; it draws, moves the camera and says where things are on the screen.
// Metres; x to the right, y up, z towards you. Monsters come from <slug>_web.glb, grounds from assets/grounds/<name>/.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import * as Skeletons from 'three/addons/utils/SkeletonUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { BASE, GROUNDS, DECK } from '../viewer/look.js';
import { createVfx, element, tint, SURFACE } from './vfx.js';

export const role = (c) => (c.level >= 7 ? 'ace' : c.level >= 5 ? 'medium' : 'small');
const SPAN = { small: 2.1, medium: 2.8, ace: 3.9 }; // metres across on the board, so that the rank shows at a glance
export const PITCH = 3, ROW = 3.1, BACK = 6.7, CARD = [1.9, 2.72]; // zone distance, monster row, spell row, card size
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const { lerp, clamp, smoothstep: smooth } = THREE.MathUtils;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, small = Math.min(innerWidth, innerHeight) < 600;
const spot = (p, z, back = false) => V((p ? 2 - z : z - 2) * PITCH, 0, (back ? BACK : ROW) * (p ? -1 : 1)); // zones count from each player's left

// ------------------------------------------------------------ monsters
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = new Map();
const LOOK = { skin: [0.52, 0], bone: [0.42, 0], cloth: [0.82, 0], metal: [0.27, 0.92], gem: [0.1, 0.15], hair: [0.42, 0], face: [0.5, 0] }; // roughness, metalness
function file(card) {
  if (!files.has(card.slug)) {
    const p = loader.loadAsync(`${BASE}${card.slug}/${card.web}`).then(async (g) => { if (small) await shrink(g); return g; });
    files.set(card.slug, p); p.catch(() => files.delete(card.slug));
  }
  return files.get(card.slug);
}
// Frees a monster's memory; it is loaded again when it is needed.
function forget(slug) {
  files.get(slug)?.then((g) => g.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.normalMap?.dispose(); } })).catch(() => {}); files.delete(slug);
}
// Phones get by with smaller pictures: twenty monsters must fit in their memory.
async function shrink(g) {
  const done = new Set();
  g.scene.traverse((o) => { for (const k of ['map', 'normalMap']) { const t = o.material?.[k]; if (t?.image) done.add([t, k === 'map' ? 1024 : 512]); } });
  const pics = new Map();
  for (const [t, w] of done) { const i = t.image; if (i.width <= w) continue; try { if (!pics.has(i)) pics.set(i, await createImageBitmap(i, { resizeWidth: w, resizeHeight: w, resizeQuality: 'high' })); t.image = pics.get(i); t.needsUpdate = true; } catch { return; } }
}
// Monsters come out of their card and go up in ash along a noisy edge: uGone runs from 0 (whole) to 1 (nothing).
const NOISE = `float h3(vec3 p){ p = fract(p * vec3(.1031,.1030,.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
// Drawn like an animated film: light falls in a clear step, not in a slow grey fade; shadows keep their colour; a bright edge towards the light; a fine line of ink outside.
const LIGHTS = THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', 'vec3 irradiance = mix(smoothstep(.04, .3, dotNL) * (.74 + .26 * dotNL), dotNL, uSoft) * directLight.color;');
const tone = { uKey: { value: new THREE.Color('#fff') }, uShade: { value: new THREE.Color('#556') } }; // light and shadow of the ground, set in setGround
const FILM = (metal) => `{ vec3 n = normalize(normal), eye = normalize(vViewPosition), paint = diffuseColor.rgb; paint *= mix(1., .74, smoothstep(.45, .95, dot(paint, vec3(.3, .59, .11)))); // white cloth keeps its folds
       float side = 1. - clamp(dot(eye, n), 0., 1.), high = smoothstep(-.1, .55, vAt.y / uTall);
      float d = dot(n, normalize(vec3(-.5, .62, .6))), step1 = smoothstep(.02, .2, d), step2 = smoothstep(.55, .95, d);
      vec3 shade = uShade * mix(vec3(1.), paint / max(max(paint.r, max(paint.g, paint.b)), .05), .35), film = paint * mix(shade, uKey, step1 * (.86 + .14 * step2)) * (.72 + .28 * high);
      vec3 shine = min(reflectedLight.directSpecular * .5 + reflectedLight.indirectSpecular * .55, vec3(.8));
      outgoingLight = ${metal ? 'mix(outgoingLight * (.55 + .5 * step1), paint * mix(shade, uKey * 1.25, step1), .45)' : 'film + shine + totalEmissiveRadiance'};
      float rim = smoothstep(.66, .8, side) * smoothstep(-.1, .5, n.y * .7 + n.x * .5); outgoingLight += (paint * .8 + .12) * uKey * rim * .55; }`;
const pixel = { value: new THREE.Vector2() }; // the width of the ink line, in clip space
function ink(o, u) {
  const src = o.material, line = new THREE.SkinnedMesh(o.geometry, new THREE.MeshBasicMaterial({ map: src.map, vertexColors: src.vertexColors, color: new THREE.Color('#3a2c40').multiplyScalar(0.55), side: THREE.BackSide }));
  line.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uPixel: pixel });
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt; uniform vec2 uPixel;\nvoid main() {').replace('#include <project_vertex>', `#include <project_vertex>
      vAt = (modelMatrix * vec4(transformed, 1.0)).xyz; vec2 out2 = (projectionMatrix * vec4(transformedNormal, 0.)).xy; gl_Position.xy += out2 / max(length(out2), .0001) * uPixel * min(gl_Position.w, 16.);`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uGone, uTall;\n${NOISE}\nvoid main() {
      if (uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`);
  };
  line.material.customProgramCacheKey = () => 'ink';
  line.bind(o.skeleton, o.bindMatrix); line.frustumCulled = false; line.userData.ink = true; o.add(line); line.position.set(0, 0, 0);
  return line;
}
const time = { value: 0 }; // the scene's clock, for the energy that runs over the bodies
function dress(o, u, el) {
  const src = o.material, [kind] = src.name.split(':'), colors = !!o.geometry.attributes.color;
  if (kind === 'fx') {
    o.material = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    o.renderOrder = 5; return;
  }
  if (kind === 'glow') { o.material = new THREE.MeshBasicMaterial({ vertexColors: colors, map: src.map }); o.material.color.setScalar(1.7); }
  else {
    const [rough, metal] = LOOK[kind] ?? [0.6, 0];
    o.material = new THREE.MeshStandardMaterial({ vertexColors: colors, map: src.map, normalMap: src.normalMap, roughness: rough, metalness: metal, side: THREE.DoubleSide });
    if (src.map) src.map.anisotropy = 4;
    o.castShadow = o.receiveShadow = true;
  }
  // The element on the body itself: its pattern sticks to the skin (positions at rest, in metres).
  const live = !calm && kind !== 'glow' && kind !== 'face', q = o.skeleton?.boneInverses[0]?.elements, fit = { value: (q ? Math.hypot(q[0], q[1], q[2]) : 1) * u.uSize.value };
  o.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uFit: fit, uTime: time, ...tone, uSoft: { value: 0.6 } });
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', `uniform float uSoft; uniform vec3 uKey, uShade;\n${LIGHTS}`);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt, vBody; uniform float uFit;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvBody = position * uFit; vAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt, vBody; uniform float uGone, uFlash, uTall, uTime, uPower; uniform vec3 uGlow, uHue;\n${NOISE}\nvoid main() {
      float ash = uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3);
      if (ash > 0.) discard;`)
      .replace('#include <opaque_fragment>', `
      ${kind === 'glow' ? '' : FILM(kind === 'metal' || kind === 'gem')}
      ${kind === 'glow' ? '' : 'float rim = pow(1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.), 3.); outgoingLight += uGlow * rim * .16;'}
      ${kind === 'glow' ? '' : `float lit = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)); if (lit > .6) outgoingLight *= (.6 + ${kind === 'metal' || kind === 'gem' ? '.75' : '.32'} * (1. - exp(-(lit - .6) * 1.5))) / lit; // pale bodies keep their shape`}
      ${live ? SURFACE[el] : ''}
      outgoingLight = mix(outgoingLight, vec3(1.6), uFlash);
      if (uGone > 0.) outgoingLight += uGlow * 5. * smoothstep(-.09, 0., ash);
      #include <opaque_fragment>`);
  };
  o.material.customProgramCacheKey = () => `m${kind === 'glow'}${live ? el : ''}`;
}
async function raise(card) {
  const gltf = await file(card), root = new THREE.Group(), body = Skeletons.clone(gltf.scene), k = SPAN[role(card)] / Math.max(card.size[0], card.size[1] * 0.8, card.size[2] * 0.85);
  const glow = new THREE.Color(card.accent ?? '#ffffff'), u = { uGone: { value: 1 }, uFlash: { value: 0 }, uTall: { value: card.size[2] * k }, uGlow: { value: glow }, uHue: { value: tint(element(card), glow) }, uPower: { value: 0 }, uSize: { value: k } }, el = element(card);
  const parts = [], lines = []; body.traverse((o) => { if (o.isMesh) parts.push(o); });
  for (const o of parts) { o.frustumCulled = false; dress(o, u, el); if (o.isSkinnedMesh && !/^(fx|glow)/.test(o.name) && o.material.isMeshStandardMaterial) lines.push(ink(o, u)); }
  body.scale.setScalar(k); root.add(body);
  const mixer = new THREE.AnimationMixer(body), clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mixer.clipAction(c)]));
  return { root, mixer, clips, card, lines, k, u, glow, rank: role(card), tall: card.size[2] * k, wide: Math.max(card.size[0], card.size[1]) * k };
}
function play(m, name, fade = 0.15) {
  const a = m.clips[name]; if (!a) return 0;
  a.reset(); a.setLoop(name === 'idle' ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.setEffectiveWeight(1).play();
  if (m.now && m.now !== a) m.now.crossFadeTo(a, fade, false);
  m.now = a; return a.getClip().duration;
}

// ------------------------------------------------------------ the world
export function createWorld(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.5, 400), pmrem = new THREE.PMREMGenerator(renderer);
  const sun = new THREE.DirectionalLight('#fff', 3), fill = new THREE.HemisphereLight('#fff', '#444', 0.5), blaze = new THREE.PointLight('#fff', 0, 14, 1.6), lamp = new THREE.DirectionalLight('#fff', 1.5); // the lamp goes with the camera, so that no monster is ever a silhouette
  sun.castShadow = true; sun.shadow.mapSize.setScalar(small ? 1536 : 2048); sun.shadow.normalBias = 0.04; sun.shadow.bias = -0.0005; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 12, bottom: -12, near: 1, far: 60 });
  scene.add(sun, sun.target, fill, blaze, lamp, lamp.target);
  const dark = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.55 }));
  dark.position.y = 0.012; dark.receiveShadow = true; dark.renderOrder = 1; scene.add(dark);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: small ? 2 : 4 }));
  const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.32, 0.55, 1);
  composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); composer.addPass(new OutputPass());

  // ---- the ground: baked in Blender, with its sky, sun, mist and drifting specks
  const grounds = new Map(), pictures = new THREE.TextureLoader();
  let ground = null, asked = '', veil = 1; // nothing to see until the first ground is there
  async function build(name) {
    const dir = `assets/grounds/${name}/`, info = await (await fetch(`${dir}ground.json`)).json(), root = new THREE.Group();
    const [gltf, sky] = await Promise.all([loader.loadAsync(`${dir}ground.glb`), pictures.loadAsync(`${dir}sky.webp`)]);
    sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace;
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      const s = o.material, map = s.emissiveMap ?? s.map; if (map) { map.anisotropy = 8; map.colorSpace = THREE.SRGBColorSpace; }
      o.material = new THREE.MeshBasicMaterial({ map, color: map ? '#fff' : s.color, transparent: s.transparent || s.alphaTest > 0, alphaTest: s.alphaTest, side: s.side });
      o.material.color.multiplyScalar(info.bright ?? 1); o.userData.still = true;
    });
    root.add(gltf.scene);
    // How bright the sky is, 0 (night) to 1 (white mist): bright grounds need less light on the monsters.
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 32; c.height = 16; g.drawImage(sky.image, 0, 0, 32, 16);
    const q = g.getImageData(0, 0, 32, 10).data; let light = 0; for (let i = 0; i < q.length; i += 4) light += (q[i] * 0.3 + q[i + 1] * 0.59 + q[i + 2] * 0.11) / 255 / (q.length / 4);
    return { name, info, root, sky, light, env: pmrem.fromEquirectangular(sky).texture };
  }
  async function setGround(name) {
    if (asked === name) return; asked = name;
    if (!grounds.has(name)) { const p = build(name); grounds.set(name, p); p.catch(() => grounds.delete(name)); }
    const g = await grounds.get(name).catch(() => null);
    if (asked !== name) return; if (!g) { if (!ground) veil = 0; return; }
    if (ground) { if (on) await tween(0.45, (t) => { veil = t; }); scene.remove(ground.root); }
    if (asked !== name) { ground = null; return; } // chosen anew while the old one faded
    ground = g; const i = g.info;
    for (const k of [...grounds.keys()].filter((k) => k !== name).slice(0, -2)) { // phones have little memory: keep three
      grounds.get(k).then((o) => { o.root.traverse((x) => { if (x.isMesh) { x.geometry.dispose(); x.material.map?.dispose(); x.material.dispose(); } }); o.sky.dispose(); o.env.dispose(); }).catch(() => {}); grounds.delete(k);
    }
    scene.add(g.root); scene.background = g.sky; scene.environment = g.env; scene.backgroundIntensity = i.sky ?? 1; scene.environmentIntensity = (i.env ?? 0.9) * lerp(1.1, 0.5, g.light);
    scene.backgroundRotation.y = scene.environmentRotation.y = i.turn ?? 0;
    scene.fog = i.fog ? new THREE.Fog(i.fog[0], i.fog[1], i.fog[2]) : null;
    sun.color.set(i.sun?.color ?? '#fff'); sun.intensity = (i.sun?.power ?? 3) * lerp(1, 0.7, g.light); sun.position.set(...(i.sun?.from ?? [-8, 16, 6])).setLength(28);
    fill.color.set(i.fill?.[0] ?? '#ccd'); fill.groundColor.set(i.fill?.[1] ?? '#443'); fill.intensity = i.fill?.[2] ?? 0.6;
    dark.material.opacity = i.shadow ?? 0.55; dark.material.color.set(i.shade ?? '#000'); renderer.toneMappingExposure = (i.exposure ?? 1) * lerp(1.3, 1, g.light); lamp.intensity = i.lamp ?? lerp(1.7, 0.45, g.light);
    const even = 1 / renderer.toneMappingExposure; tone.uKey.value.set(i.sun?.color ?? '#fff').lerp(new THREE.Color('#fff'), 0.62).multiplyScalar(0.84 * even); tone.uShade.value.set(i.fill?.[0] ?? '#ccd').lerp(new THREE.Color('#8a86c8'), 0.5).multiplyScalar(0.46 * even);
    specks(i.specks);
    if (veil) { if (on) tween(0.7, (t) => { veil = 1 - t; }); else veil = 0; }
  }
  let dust = null;
  function specks(o) { // embers, snow, petals, dust, bubbles: small soft points that drift
    if (dust) { scene.remove(dust); dust.geometry.dispose(); dust.material.dispose(); dust = null; }
    if (!o || calm) return;
    const n = Math.round((o.n ?? 160) * (small ? 0.6 : 1)), at = new Float32Array(n * 3), seed = new Float32Array(n);
    for (let i = 0; i < n; i++) { at.set([(Math.random() - 0.5) * 36, Math.random() * 14, (Math.random() - 0.5) * 30], i * 3); seed[i] = Math.random(); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('seed', new THREE.BufferAttribute(seed, 1));
    dust = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: o.light ? THREE.AdditiveBlending : THREE.NormalBlending,
      uniforms: { t: { value: 0 }, c: { value: new THREE.Color(o.color ?? '#fff').multiplyScalar(o.light ?? 1) }, v: { value: o.speed ?? 0.4 }, s: { value: (o.size ?? 0.09) * 900 }, w: { value: o.sway ?? 0.6 } },
      vertexShader: `attribute float seed; uniform float t, v, s, w; varying float a; void main(){ vec3 p = position; p.y = mod(p.y + t * v * (.5 + seed), 14.); p.x += sin(t * .5 + seed * 40.) * w; p.z += cos(t * .4 + seed * 70.) * w;
        a = smoothstep(0., 1.5, p.y) * smoothstep(14., 10., p.y) * (.5 + .5 * sin(t * 2. + seed * 90.)); vec4 q = modelViewMatrix * vec4(p, 1.); gl_PointSize = s * (.4 + seed) / -q.z; gl_Position = projectionMatrix * q; }`,
      fragmentShader: 'uniform vec3 c; varying float a; void main(){ float d = length(gl_PointCoord - .5); gl_FragColor = vec4(c, a * smoothstep(.5, .1, d)); }' }));
    dust.frustumCulled = false; dust.renderOrder = 6; scene.add(dust);
  }

  // ---- cards on the stone
  const flat = new THREE.PlaneGeometry(...CARD).rotateX(-Math.PI / 2), faces = new Map();
  function paint(key, draw) { // small canvas pictures: card faces and the back
    if (!faces.has(key)) {
      const c = document.createElement('canvas'), t = new THREE.CanvasTexture(c); c.width = 256; c.height = 366; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      faces.set(key, t); draw(c.getContext('2d'), () => { t.needsUpdate = true; });
    }
    return faces.get(key);
  }
  const rule = (g, c, w, i) => { g.strokeStyle = c; g.lineWidth = w; g.strokeRect(i, i, 256 - 2 * i, 366 - 2 * i); };
  const back = () => paint('back', (g, done) => { g.fillStyle = '#17131c'; g.fillRect(0, 0, 256, 366); const im = new Image(); im.onload = () => { g.drawImage(im, 0, 0, 256, 366); done(); }; im.src = 'assets/ui/back.webp'; });
  const front = (card) => paint(card.slug, (g, done) => {
    const [bg] = DECK[card.deck] ?? ['#444'];
    g.fillStyle = bg; g.fillRect(0, 0, 256, 366); g.fillStyle = '#0d0a10'; g.fillRect(16, 16, 224, 270); rule(g, '#a8854a', 6, 4);
    const s = g.createRadialGradient(128, 150, 10, 128, 150, 160); s.addColorStop(0, `color-mix(in oklab, ${bg} 70%, white)`); s.addColorStop(1, `color-mix(in oklab, ${bg} 45%, black)`); g.fillStyle = s; g.fillRect(18, 18, 220, 266);
    g.fillStyle = '#0d0a10'; g.fillRect(16, 298, 224, 52); g.fillStyle = '#e8d6ae'; g.font = '700 30px Grenze, Georgia, serif'; g.textAlign = 'center'; g.fillText(card.name.split(',')[0], 128, 334, 210); done();
    const im = new Image(); im.onload = () => { const k = Math.min(214 / im.width, 258 / im.height); g.drawImage(im, 128 - im.width * k / 2, 151 - im.height * k / 2, im.width * k, im.height * k); done(); };
    if (card.card) im.src = `${BASE}${card.slug}/${card.card}`;
  });
  function lay(tex, at, p, side) {
    const o = new THREE.Mesh(flat, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, emissive: '#fff', emissiveMap: tex, emissiveIntensity: 0.22, transparent: true }));
    o.position.copy(at).setY(0.03); o.rotation.y = (p ? Math.PI : 0) + (side ? Math.PI / 2 : 0); o.receiveShadow = true; scene.add(o); return o;
  }

  // Once its monster stands, a card has dissolved into light: only its outline stays, across for defence.
  const outline = new THREE.ShapeGeometry((() => { const [w, h] = CARD.map((x) => x / 2), s = new THREE.Shape([[-w, -h], [w, -h], [w, h], [-w, h]].map(([x, y]) => new THREE.Vector2(x, y))), k = 0.055; s.holes.push(new THREE.Path([[-w + k, -h + k], [-w + k, h - k], [w - k, h - k], [w - k, -h + k]].map(([x, y]) => new THREE.Vector2(x, y)))); return s; })()).rotateX(-Math.PI / 2);
  function fade(s, now) {
    const o = s.tile, line = new THREE.Mesh(outline, new THREE.MeshBasicMaterial({ color: s.m.glow.clone().lerp(new THREE.Color('#fff'), 0.25).multiplyScalar(1.3), transparent: true, opacity: 0, depthWrite: false }));
    line.position.y = 0.012; o.add(line);
    tween(now || calm ? 0.01 : 0.9, (t) => { o.material.opacity = 1 - smooth(t, 0.15, 1); o.material.emissiveIntensity = 0.22 + 2.2 * Math.sin(Math.PI * Math.min(t * 1.3, 1)); line.material.opacity = 0.85 * t; }).then(() => { o.receiveShadow = false; });
  }

  // The deck and the fallen lie beside the zones, as high as they have cards.
  const edge = new THREE.CanvasTexture((() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 4; c.height = 64; for (let y = 0; y < 64; y++) { g.fillStyle = y % 4 < 2 ? '#d9cdb4' : '#4a3f35'; g.fillRect(0, y, 4, 1); } return c; })()), piles = [{}, {}];
  edge.wrapT = THREE.RepeatWrapping; edge.colorSpace = THREE.SRGBColorSpace;
  function pile(p, kind, n, tex) {
    const old = piles[p][kind]; if (old?.n === n) return;
    if (old) { scene.remove(old.o); old.side.map.dispose(); old.side.dispose(); old.o.geometry.dispose(); old.o.material[2].dispose(); } piles[p][kind] = null;
    if (!n) return;
    const h = n * 0.028, side = new THREE.MeshStandardMaterial({ map: edge.clone(), roughness: 0.8 }), top = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, emissive: '#fff', emissiveMap: tex, emissiveIntensity: 0.18 });
    side.map.repeat.set(1, n / 16); const o = new THREE.Mesh(new THREE.BoxGeometry(CARD[0], h, CARD[1]), [side, side, top, side, side, side]), k = p ? -1 : 1;
    o.position.set(k * 3 * PITCH, h / 2 + 0.01, k * (kind === 'deck' ? BACK : ROW)); o.rotation.y = (p ? Math.PI : 0) + (kind === 'deck' ? 0 : 0.09); o.castShadow = o.receiveShadow = true; o.visible = W > H; scene.add(o);
    piles[p][kind] = { o, n, side };
  }

  // ---- what is on the table
  const field = [Array(5).fill(null), Array(5).fill(null)], behind = [Array(5).fill(null), Array(5).fill(null)], going = new Set();
  // Bring the scene in line with the duel. Monsters that are new rise from their card; ones that left burn away.
  function sync(d) {
    for (const p of [0, 1]) if (d.side[p].deck) {
      const g = d.side[p].grave, last = g.findLast((c) => c.type === 'monster');
      pile(p, 'deck', d.side[p].deck.length, back()); pile(p, 'grave', g.length, last ? front(d.cards[last.slug]) : back());
    }
    for (const p of [0, 1]) for (let z = 0; z < 5; z++) {
      const m = d.side[p].field[z]; let s = field[p][z];
      if (s && (!m || s.id !== m.id)) { leave(s); s = field[p][z] = null; }
      if (m && !s) { s = field[p][z] = { id: m.id, p, z, at: spot(p, z), hidden: null, pos: null, turn: 0, gone: false }; }
      if (s) {
        const card = d.cards[m.slug]; s.info = card;
        if (s.hidden !== m.hidden || s.pos !== m.pos) {
          if (s.tile) scene.remove(s.tile);
          s.tile = lay(m.hidden ? back() : front(card), s.at, p, m.pos === 'def'); s.hidden = m.hidden; s.pos = m.pos; if (s.m && !m.hidden) fade(s, true);
        }
        if (!m.hidden && !s.body) enter(s);
      }
      const b = !!d.side[p].back[z];
      if (b !== !!behind[p][z]) { if (b) behind[p][z] = lay(back(), spot(p, z, true), p); else { scene.remove(behind[p][z]); behind[p][z] = null; } }
    }
  }
  function enter(s) {
    s.body = raise(s.info).then((m) => {
      if (s.gone) return null;
      s.m = m; m.home = s.at.clone(); m.face = s.p ? 0 : Math.PI; m.root.position.copy(m.home); m.root.rotation.y = m.face; scene.add(m.root);
      summon(s); return m;
    }).catch((e) => { console.warn('no model for', s.info.slug, e.message); return null; });
  }
  function summon(s) {
    const m = s.m, long = Math.max(play(m, m.clips.summon ? 'summon' : 'idle', 0), 1.3);
    fade(s); ring(s.at, m.glow, m.wide * 0.75); if (calm) pillar(s.at, m.glow, m.wide * 0.42, m.tall * 1.5); shine(V(s.at.x, 1.5, s.at.z), m.glow, calm ? 12 : Math.max(18, vfx.arrive(m)), 0.9);
    s.risen = tween(calm ? 0.01 : 1.1, (t) => { m.u.uGone.value = 1 - t; });
    if (m.clips.summon) after(long - 0.3, () => { if (!s.gone && m.now === m.clips.summon) play(m, 'idle', 0.45); }); else m.now.time = Math.random();
    return long;
  }
  function leave(s) {
    s.gone = true; if (s.tile) scene.remove(s.tile);
    if (!s.m) return;
    const m = s.m; going.add(m); ring(m.root.position, m.glow, m.wide * 0.6); sparks(m.root.position, m.tall, m.glow, 40);
    tween(0.9, (t) => { m.u.uGone.value = t; }).then(() => { going.delete(m); scene.remove(m.root); m.mixer.stopAllAction(); m.root.traverse((o) => o.isMesh && o.material.dispose()); });
  }

  // ---- light and sparks; fire, lightning, water and the other elements are in vfx.js
  const vfx = createVfx(scene, { small });
  const add = (o) => { o.renderOrder = 7; scene.add(o); return o; };
  const glowing = (c, k = 2.2, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, ...o });
  function ring(at, color, r) {
    const o = add(new THREE.Mesh(new THREE.RingGeometry(0.955, 1, 72).rotateX(-Math.PI / 2), glowing(color))); o.position.copy(at).setY(0.06);
    tween(0.8, (t) => { o.scale.setScalar(r * (0.3 + 1.1 * (1 - (1 - t) ** 3))); o.material.opacity = 1 - t; }).then(() => drop(o));
  }
  const column = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'), s = g.createLinearGradient(0, 0, 0, 128); c.width = 4; c.height = 128; s.addColorStop(0, '#000'); s.addColorStop(1, '#fff'); g.fillStyle = s; g.fillRect(0, 0, 4, 128); const t = new THREE.CanvasTexture(c); return t; })();
  function pillar(at, color, r, h) {
    const o = add(new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40, 1, true).translate(0, h / 2, 0), glowing(color, 1.2, { map: column }))); o.position.copy(at);
    tween(1.1, (t) => { o.scale.set(1 - t * 0.35, 0.4 + 0.6 * smooth(t, 0, 0.3), 1 - t * 0.35); o.material.opacity = 0.7 * smooth(t, 0, 0.15) * (1 - smooth(t, 0.45, 1)); }).then(() => drop(o));
  }
  const drop = (o) => { scene.remove(o); o.geometry.dispose(); o.material.dispose(); };
  function shine(at, color, power, time) { blaze.position.copy(at); blaze.color.set(color); tween(time, (t) => { blaze.intensity = power * (1 - t) ** 2; }); }
  const N = 160, chips = Array.from({ length: N }, () => ({ p: V(0, -50), v: V(), life: 0, s: 1 }));
  const bits = add(new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.035).scale(0.6, 2.6, 0.6), new THREE.MeshBasicMaterial(), N)); bits.frustumCulled = false;
  let next = 0;
  function sparks(at, tall, color, n, force = 1) {
    for (let i = 0; i < n; i++) {
      const c = chips[next = (next + 1) % N], a = Math.random() * 6.3;
      c.p.set(at.x + Math.cos(a) * 0.4, at.y + Math.random() * tall, at.z + Math.sin(a) * 0.4); c.v.set(Math.cos(a) * 5 * Math.random(), 2 + Math.random() * 5, Math.sin(a) * 5 * Math.random()).multiplyScalar(force);
      c.life = 0.5 + Math.random() * 0.7; c.s = 0.5 + Math.random() * 1.5; bits.setColorAt(next, new THREE.Color(color).lerp(new THREE.Color('#fff'), Math.random() * 0.6).multiplyScalar(2.2));
    }
    bits.instanceColor.needsUpdate = true;
  }

  // ---- time: everything below runs on the scene's own clock, so that tests can step it
  let clock = 0, slow = 0; const jobs = [];
  const tween = (time, f) => new Promise((ok) => jobs.push({ from: clock, time, f, ok }));
  const after = (time, f) => tween(time, () => {}).then(f);
  const pause = (time) => tween(time, () => {});

  // ---- camera: the whole table from your seat, or close to what is happening
  let W = 1, H = 1, safe = [0, 0, 0, 0];
  const cam = { pos: V(0, 20, 20), look: V(), shake: 0 }, want = { pos: V(0, 20, 20), look: V(), quick: 3.2 }, seat = { pos: V(), look: V() };
  // The nearest place from which all points fit between the margins (top, right, bottom, left, in pixels).
  function frame(points, yaw, pitch, m) {
    const dir = V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)), c = new THREE.PerspectiveCamera(camera.fov, W / H, 0.1, 500), mid = new THREE.Box3().setFromPoints(points).getCenter(V());
    const l = -1 + 2 * m[3] / W, r = 1 - 2 * m[1] / W, b = -1 + 2 * m[2] / H, t = 1 - 2 * m[0] / H; let far = 20; const look = mid.clone(), q = V();
    for (let i = 0; i < 24; i++) {
      c.position.copy(look).addScaledVector(dir, far); c.lookAt(look); c.updateMatrixWorld();
      let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
      for (const p of points) { q.copy(p).project(c); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
      const k = Math.max((x1 - x0) / (r - l), (y1 - y0) / (t - b)), half = Math.tan(camera.fov * Math.PI / 360) * far;
      look.addScaledVector(V(1, 0, 0).applyQuaternion(c.quaternion), ((x0 + x1) / 2 - (l + r) / 2) * half * W / H).addScaledVector(V(0, 1, 0).applyQuaternion(c.quaternion), ((y0 + y1) / 2 - (b + t) / 2) * half);
      far *= lerp(1, k, 0.85);
    }
    return { pos: look.clone().addScaledVector(dir, far), look };
  }
  const corners = (x, z0, z1, y = 0) => [V(-x, 0, z0), V(x, 0, z0), V(-x, 0, z1), V(x, 0, z1), V(-x, y, z0), V(x, y, z0)];
  function resize(margins = safe) {
    safe = margins; W = canvas.clientWidth || innerWidth; H = canvas.clientHeight || innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.7 : 2) * sharp); composer.setPixelRatio(renderer.getPixelRatio()); renderer.setSize(W, H, false); composer.setSize(W, H);
    pixel.value.set(2 / W, 2 / H).multiplyScalar(small ? 0.08 : 0.115);
    camera.aspect = W / H; camera.fov = W < H ? 38 : 32; camera.updateProjectionMatrix();
    const tall = W < H, s = frame(corners(2.5 * PITCH + 0.1, -BACK - 1.5, BACK + 1.5, 1.5), 0, tall ? 1.02 : 0.88, safe); seat.pos.copy(s.pos); seat.look.copy(s.look);
    if (mode === 'board') home(true); else if (mode === 'show') aim(true);
    for (const s of piles) for (const k of ['deck', 'grave']) if (s[k]) s[k].o.visible = W > H; // no room for them on an upright phone
  }
  let mode = 'board', sharp = 1;
  const go = (s, quick = 3.2) => { want.pos.copy(s.pos); want.look.copy(s.look); want.quick = quick; };
  // The start page: one monster alone on its ground, the camera sways round it. margins: what lies over the picture.
  let star = null, room = safe, view = null;
  const SIZE = { small: [2.4, 2.6], medium: [3, 3.6], ace: [4, 4.6] };
  function aim(now) {
    const s = field[1][2], [w, h] = s?.m ? [s.m.wide, s.m.tall] : SIZE[role(star)], r = Math.max(w * 0.5, 1), at = spot(1, 2);
    view = frame([V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z + r), V(at.x, h * 1.22, at.z)], 0, 0.15, room); sway(); want.quick = 3; if (now) { cam.pos.copy(want.pos); cam.look.copy(want.look); }
  }
  function sway() { const at = spot(1, 2), a = 0.32 + (calm ? 0 : Math.sin(clock * 0.22) * 0.3); for (const k of ['pos', 'look']) want[k].copy(view[k]).sub(at).applyAxisAngle(V(0, 1, 0), a).add(at); }
  async function show(card, margins) {
    const first = !star; room = margins; mode = 'show';
    if (star?.slug !== card.slug) {
      star = card; const none = () => ({ field: Array(5).fill(null), back: Array(5).fill(null), deck: [], grave: [] }), side = [none(), none()];
      side[1].field[2] = { id: `show-${card.slug}`, slug: card.slug, pos: 'atk', hidden: false }; sync({ side, cards: { [card.slug]: card } });
    }
    aim(first); const s = field[1][2]; await s?.body;
    if (mode !== 'show' || star !== card || !s?.m) return;
    aim(first); setTimeout(() => { if (mode === 'show') for (const k of files.keys()) if (k !== star.slug) forget(k); }, 1500);
  }
  function home(now) { mode = 'board'; star = null; go(seat, 2.6); for (const s of field.flat()) if (s?.m) s.m.root.visible = true; if (now) { cam.pos.copy(want.pos); cam.look.copy(want.look); } }
  const box = (m, at = m.root.position) => { const r = m.wide / 2 * 0.8; return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, m.tall, at.z)]; };
  // The monster with the table around it and air above, for its entrance; small ones do not fill the screen like a boss.
  const stage = (m) => { const at = m.root.position, r = Math.max(m.wide * 0.75, 2.3), h = Math.max(m.tall * 1.3, 3.2); return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, h, at.z)]; };
  // Hide what stands between the camera and the scene.
  function clear(keep, from, look) {
    const a = V().subVectors(look, from).setY(0), n = a.length(); a.normalize();
    for (const s of field.flat()) if (s?.m) { const v = V().subVectors(s.m.root.position, from).setY(0), t = v.dot(a), off = v.addScaledVector(a, -t).length(); s.m.root.visible = keep.includes(s) || !(t < n - 0.8 && off < 2.6 + t * 0.12); }
  }

  // Show one monster as it arrives. Returns when the camera may go back.
  async function present(p, z, long = true) {
    const s = field[p][z]; if (!s) return;
    await Promise.race([s.body, new Promise((ok) => setTimeout(ok, long ? 8000 : 1500))]); // a slow connection never stops the duel
    if (!s.m) return;
    const time = Math.max(s.m.clips.summon?.getClip().duration ?? 0, 1.5);
    if (long && !calm) { const c = frame(stage(s.m), p ? 0.45 : Math.PI - 0.5, 0.33, [H * 0.2, W * 0.13, H * 0.26, W * 0.13]); mode = 'close'; clear([s], c.pos, c.look); go(c, 4); s.m.mixer.setTime(0); play(s.m, s.m.clips.summon ? 'summon' : 'idle', 0); }
    await pause(long ? time + 0.35 : Math.min(time, 0.9));
    if (long) home();
  }

  // One attack. a, b: [player, zone] or b = null for a blow at the rival. fall: who is destroyed. close: bring the camera down.
  async function fight(a, b, { fall = [], close = true, onHit } = {}) {
    const A = field[a[0]][a[1]], B = b && field[b[0]][b[1]];
    await Promise.race([Promise.all([A?.body, B?.body]), new Promise((ok) => setTimeout(ok, 8000))]);
    if (!A?.m) { onHit?.(); return; }
    const m = A.m, t = B?.m, info = m.card.clips.attack, melee = m.card.range === 'melee', k = m.k, speed = close ? 1 : 1.35;
    const end = B ? B.at.clone() : V(A.at.x * 0.4, 0, a[0] ? BACK + 1.6 : -BACK - 1.6), dir = V().subVectors(end, A.at).normalize();
    const reach = (melee ? (m.card.reach ?? 3.2) * k + (t ? t.wide * 0.16 : 0) : 6 * k), stand = end.clone().addScaledVector(dir, -reach), face = Math.atan2(dir.x, dir.z);
    const def = t?.m?.clips?.defend ?? t?.clips.defend, G = t?.card.clips.defend, wait = def ? Math.max(0, (G.guard[0] + G.guard[1]) / 2 - info.hit) : 0, late = def ? Math.max(0, info.hit - (G.guard[0] + G.guard[1]) / 2) : 0;
    if (close && !calm) {
      const pts = [...box(m, stand), stand.clone().setY(m.tall * (melee ? 1.45 : 1.15)), ...(melee ? box(m, A.at.clone().lerp(stand, 0.12)) : []), ...(t ? box(t) : [end, end.clone().setY(2)])], side = A.at.x + end.x > 0 ? -1 : 1, tall = W < H;
      const c = frame(pts, (a[0] ? Math.PI * 0 : 0) + side * (tall ? 0.55 : 1.05), tall ? 0.5 : 0.36, [H * 0.23, W * 0.16, H * 0.23, W * 0.16]);
      mode = 'close'; clear([A, B], c.pos, c.look); go(c, 3.4); await pause(0.35);
    }
    m.mixer.timeScale = speed; if (t) t.mixer.timeScale = speed;
    const goal = end.clone().addScaledVector(dir, t ? -t.wide * 0.18 : 0).setY(t ? Math.min(t.tall * 0.45, 1.7) : 1.4);
    // The defend move plays on every attack, whatever the position.
    if (def) { t.turn = Math.atan2(-dir.x, -dir.z); after(late / speed, () => play(t, 'defend', 0.12)); }
    await pause(wait / speed);
    play(m, 'attack', 0.12); m.turn = face;
    if (!calm) { const h = info.hit / speed, go = Math.min(h * 0.45, 0.4); vfx.charge(m, h * 0.8); if (!melee) after(h - go, () => vfx.fly(m, m.root.position.clone().addScaledVector(dir, m.wide * 0.35).setY(m.tall * 0.55), goal, go)); }
    const hit = info.hit / speed, from = A.at.clone(), run = Math.min(hit * 0.62, 0.5);
    const lunge = after(melee ? hit - run : 0, () => tween(melee ? run * 0.92 : Math.min(hit * 0.7, 0.6), (x) => { const e = x * x * (3 - 2 * x); m.root.position.lerpVectors(from, stand, e).setY(melee ? Math.sin(x * Math.PI) * 0.35 : 0); }));
    await pause(hit); await lunge;
    const at = goal, lost = fall.includes('b');
    sparks(at, 0.6, m.glow, lost || !t ? 40 : 24, 1.2); if (!calm) vfx.strike(m, at, dir, lost || !t ? 1.6 : 1); ring(end, m.glow, 2.6); shine(at, m.glow, 34, 0.45);
    if (!calm) { cam.shake = lost || !t ? 0.32 : 0.16; slow = 0.07; }
    if (t) { t.u.uFlash.value = 0.1; tween(0.1, (x) => { t.u.uFlash.value = 0.1 * (1 - x); }); const shove = lost ? 0.7 : 0.28; tween(0.55, (x) => { t.root.position.copy(B.at).addScaledVector(dir, shove * Math.sin(Math.min(1, x * 1.6) * Math.PI / 2) * (lost ? 1 : 1 - x)); }); }
    onHit?.();
    await pause(0.3);
    if (lost && B) { field[b[0]][b[1]] = null; leave(B); }
    if (fall.includes('a')) { field[a[0]][a[1]] = null; leave(A); }
    else {
      after(Math.max(info.seconds / speed - hit - 0.5, 0.1), () => { if (A.gone) return; const s = m.root.position.clone(); play(m, 'idle', 0.45); m.turn = m.face; tween(0.45, (x) => { const e = x * x * (3 - 2 * x); m.root.position.lerpVectors(s, A.at, e).setY(Math.sin(x * Math.PI) * 0.3); }).then(() => { m.mixer.timeScale = 1; }); });
    }
    if (t && !lost) after(Math.max(((G?.seconds ?? 1) - (G ? (G.guard[0] + G.guard[1]) / 2 : 0)) / speed - 0.3, 0.2), () => { if (B.gone) return; t.mixer.timeScale = 1; play(t, 'idle', 0.45); t.turn = t.face; t.root.position.copy(B.at); });
    await pause(close ? (lost ? 0.85 : 0.6) : 0.25);
    if (close) home();
    await pause(close ? 0.45 : 0.2);
  }

  // ---- the loop
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(), E = new THREE.Euler();
  function step(dt) {
    if (slow > 0) { slow -= dt; dt *= 0.12; }
    clock += dt;
    for (let i = 0; i < jobs.length; i++) { const j = jobs[i], t = j.time <= 0 ? 1 : Math.min((clock - j.from) / j.time, 1); j.f(t); if (t >= 1) { jobs.splice(i--, 1); j.ok(); } }
    for (const m of [...field.flat().map((s) => s?.m), ...going]) if (m) {
      m.mixer.update(dt);
      if (m.turn !== undefined) { let r = (m.turn - m.root.rotation.y) % (2 * Math.PI); if (r > Math.PI) r -= 2 * Math.PI; if (r < -Math.PI) r += 2 * Math.PI; m.root.rotation.y += r * (1 - Math.exp(-14 * dt)); }
    }
    chips.forEach((c, i) => { c.life -= dt; c.v.y -= 12 * dt; c.p.addScaledVector(c.v, dt); if (c.p.y < 0.05 && c.life > 0) { c.p.y = 0.05; c.v.y *= -0.35; } M.compose(c.p, Q.setFromEuler(E.set(clock * 7 + i, clock * 5, i)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 3) : 0)); bits.setMatrixAt(i, M); });
    bits.instanceMatrix.needsUpdate = true;
    if (dust) dust.material.uniforms.t.value = clock;
    time.value = clock;
    if (!calm) for (const s of field.flat()) if (s?.m && !s.hidden) { // stronger while it arrives or strikes
      const m = s.m, busy = m.now === m.clips.attack || m.now === m.clips.summon, rest = { small: 0.45, medium: 0.6, ace: 0.85 }[m.rank]; m.u.uPower.value += ((busy ? 1.35 : rest) - m.u.uPower.value) * (1 - Math.exp(-6 * dt));
      if (m.root.visible) vfx.aura(m, dt, m.u.uPower.value);
    }
    if (mode === 'show' && view) sway();
    if (small) for (const s of field.flat()) if (s?.m) for (const l of s.m.lines) l.visible = mode !== 'board'; // on phones only where it can be seen
    const f = calm ? 1 : 1 - Math.exp(-want.quick * dt); cam.pos.lerp(want.pos, f); cam.look.lerp(want.look, f); cam.shake *= Math.exp(-7 * dt);
    const drift = calm ? 0 : mode === 'board' ? 0.12 : 0.05;
    camera.position.copy(cam.pos).add(S.set(Math.sin(clock * 0.3) * drift + Math.sin(clock * 71) * cam.shake, Math.cos(clock * 93) * cam.shake, 0)); camera.lookAt(cam.look); camera.updateMatrixWorld(); lamp.position.copy(camera.position).add(S.set(-6, 9, 0)); lamp.target.position.copy(cam.look); lamp.target.updateMatrixWorld();
    vfx.step(dt, camera);
    canvas.style.opacity = 1 - veil;
  }
  let on = false, last = 0, tick = null, late = 0, seen = 0;
  function loop(t) {
    if (!on) return;
    requestAnimationFrame(loop);
    const real = (t - last) / 1000; last = t;
    for (let r = Math.min(real, 0.25); r > 1e-4; r -= 0.05) step(Math.min(r, 0.05)); // a slow device drops pictures, but the show keeps its pace
    // Slow devices draw fewer pixels, then lose the bloom.
    if (document.visibilityState === 'visible' && real < 0.5) { late += real; if (++seen === 45) { if (late / seen > 0.027) { if (sharp > 0.6) { sharp *= 0.82; resize(); } else bloom.enabled = false; } seen = late = 0; } }
    composer.render(); tick?.();
  }
  const P = V();
  const project = (v) => { P.copy(v).project(camera); return [(P.x + 1) / 2 * W, (1 - P.y) / 2 * H]; };
  resize();
  return {
    sync, setGround, fight, present, resize, home, show, step,
    preload: (cards) => cards.reduce((q, c) => q.then(() => file(c)).catch(() => {}), Promise.resolve()),
    // Where a zone is on the screen: [left, top, width, height].
    rect(p, z, behindRow = false) { const s = spot(p, z, behindRow), w = CARD[0] / 2 + 0.25, h = CARD[1] / 2 + 0.1, q = [[-w, -h], [w, -h], [-w, h], [w, h]].map(([x, y]) => project(V(s.x + x, 0, s.z + y))), x = q.map((a) => a[0]), y = q.map((a) => a[1]); return [Math.min(...x), Math.min(...y), Math.max(...x) - Math.min(...x), Math.max(...y) - Math.min(...y)]; },
    head(p, z) { const s = field[p][z]; return s?.m ? project(V(s.at.x, s.m.tall, s.at.z)) : null; },
    get mode() { return mode; }, get camera() { return camera; }, get field() { return field; }, set onframe(f) { tick = f; },
    run() { if (on) return; on = true; requestAnimationFrame((t) => { last = t; loop(t); }); }, stop() { on = false; },
    draw() { composer.render(); },
    async go(s, dt = 1 / 30) { for (let t = 0; t < s; t += dt) { step(dt); await null; await new Promise((ok) => setTimeout(ok)); } }, // for automated checks
    skip() { for (let i = 0; i < 40; i++) step(0.05); },
  };
}

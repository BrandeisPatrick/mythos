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
import { createCards, THICK } from './cards.js';
import { createSeals } from './seals.js';
import { createVfx, element, tint, SURFACE } from './vfx.js';
import { quicken, parting } from './life.js';

export const role = (c) => (c.level >= 7 ? 'ace' : c.level >= 5 ? 'medium' : 'small');
const SPAN = { small: 2.5, medium: 3.1, ace: 4.1 }; // metres across on the board
// The rank shows at a glance: how much of the picture a monster fills (square metres, seen from the table's camera) and how tall, wide and deep it may stand, by level.
// tools/measure.mjs has measured every body without its spears and wing tips; card.look holds the result.
const FILL = [2, 2, 2, 2, 2.6, 4.2, 5.4, 7.6, 9], TALL = [2.3, 2.3, 2.3, 2.35, 2.6, 3.1, 3.4, 4, 4.3], ROOM = { small: [2.6, 3.2], medium: [3.4, 4.6], ace: [4.1, 5.5] };
function scaleOf(c) {
  const l = c.look, r = role(c), more = c.extra ? 1.06 : 1; if (!l) return SPAN[r] / Math.max(c.size[0], c.size[1] * 0.8, c.size[2] * 0.85);
  return Math.min(Math.sqrt(FILL[Math.min(c.level, 8)] / l.area) * more, TALL[Math.min(c.level, 8)] * more / l.tall, (ROOM[r][0] + (c.level === 6 ? 0.45 : 0)) / l.wide, ROOM[r][1] / l.deep);
}
export const PITCH = 3, ROW = 3.1, BACK = 6.7, CARD = [1.9, 2.72]; // zone distance, monster row, spell row, card size
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const { lerp, clamp, smoothstep: smooth } = THREE.MathUtils;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, small = Math.min(innerWidth, innerHeight) < 600;
const spot = (p, z, back = false) => V((p ? 2 - z : z - 2) * PITCH, 0, (back ? BACK : ROW) * (p ? -1 : 1)); // zones count from each player's left

// ------------------------------------------------------------ monsters
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = new Map();
const LOOK = { skin: [0.52, 0], bone: [0.42, 0], cloth: [0.82, 0], metal: [0.27, 0.92], gem: [0.1, 0.15], hair: [0.42, 0], face: [0.5, 0] }; // roughness, metalness
function file(card, soon) { // soon: nobody waits for it yet, pictures go first
  if (!files.has(card.slug)) {
    const stop = new AbortController(), gone = () => { if (stop.signal.aborted) throw new DOMException('no longer needed', 'AbortError'); }, dir = `${BASE}${card.slug}/`;
    const p = fetch(dir + card.web, { signal: stop.signal, priority: soon ? 'low' : 'auto' }).then((q) => { if (!q.ok) throw new Error(`${q.status} for ${card.slug}`); return q.arrayBuffer(); }).then((b) => { gone(); return loader.parseAsync(b, dir); }).then(async (g) => { await Promise.all([far(g), small && shrink(g, card)]); if (stop.signal.aborted) free(g); gone(); onceUp(g.scene); p.done = true; return g; });
    Object.assign(p, { stop, card, from: dir + card.web }); files.set(card.slug, p); p.catch(() => { if (files.get(card.slug) === p) files.delete(card.slug); });
  }
  return files.get(card.slug);
}
// A decoded picture is needed only until the graphics card has it: then its memory goes back (four to nine megabytes each).
const pictures_ = (scene) => { const l = new Map(); scene.traverse((o) => { for (const k of ['map', 'normalMap', 'emissiveMap']) { const t = o.material?.[k]; if (t?.image?.close) l.has(t.image) ? l.get(t.image).add(t) : l.set(t.image, new Set([t])); } }); return l; };
function onceUp(scene) { for (const [image, all] of pictures_(scene)) for (const t of all) t.onUpdate = () => { t.onUpdate = null; all.delete(t); if (!all.size) image.close(); }; }
// The far body (tools/web.mjs): a lighter list of triangles over the same points. Both lists lie one behind the other in one index; which part is drawn is said just before each drawing.
async function far(g) {
  const l = []; g.scene.traverse((o) => { if (o.isMesh && o.geometry.userData.far !== undefined) l.push(o.geometry); });
  await Promise.all(l.map(async (q) => { try {
    const a = q.index.array, b = (await g.parser.getDependency('accessor', q.userData.far)).array, all = new (a.BYTES_PER_ELEMENT > b.BYTES_PER_ELEMENT ? a : b).constructor(a.length + b.length); all.set(a); all.set(b, a.length);
    q.setIndex(new THREE.BufferAttribute(all, 1)); q.userData.lists = [[0, a.length], [a.length, b.length]]; q.setDrawRange(0, a.length);
  } catch {} }));
}
const pickBody = (o, u) => { const l = o.geometry.userData.lists; if (!l) return;
  o.onBeforeRender = () => o.geometry.setDrawRange(...l[u.far ? 1 : 0]); o.onBeforeShadow = () => o.geometry.setDrawRange(...l[1]);
};
// The graphics card has forgotten everything, as phones do to a page in the background: the pictures are read once more, for the same bodies.
async function recall(slug, p) {
  const old = await p, g = await loader.parseAsync(await (await fetch(p.from)).arrayBuffer(), ''); if (small) await shrink(g, p.card); const list = (x) => { const l = []; x.scene.traverse((o) => { for (const k of ['map', 'normalMap']) l.push(o.material?.[k]); }); return l; }, a = list(old), b = list(g);
  if (files.get(slug) !== p) return free(g); a.forEach((t, i) => { if (t && b[i] && t.source !== b[i].source) { t.source = b[i].source; t.needsUpdate = true; } }); onceUp(old.scene);
}
// Frees a monster's memory, or stops its download; it is loaded again when it is needed.
function free(g) { for (const image of pictures_(g.scene).keys()) image.close(); g.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.normalMap?.dispose(); } }); }
function forget(slug) { const p = files.get(slug); if (!p) return; files.delete(slug); if (!p.done) p.stop.abort(); p.then(free).catch(() => {}); }
// Phones get by with smaller pictures: twenty monsters must fit in their memory.
async function shrink(g, card) {
  const done = new Set();
  const boss = card.level >= 7; g.scene.traverse((o) => { for (const k of ['map', 'normalMap']) { const t = o.material?.[k]; if (t?.image) done.add([t, k === 'map' ? (boss ? 1536 : 1024) : boss ? 1024 : 768]); } });
  const pics = new Map();
  for (const [t, w] of done) { const i = t.image; if (i.width <= w) continue; try { if (!pics.has(i)) pics.set(i, await createImageBitmap(i, { resizeWidth: w, resizeHeight: w, resizeQuality: 'high' })); t.image = pics.get(i); t.needsUpdate = true; } catch { return; } }
  for (const i of pics.keys()) i.close?.();
}
// Monsters come out of their card and go up in ash along a noisy edge: uGone runs from 0 (whole) to 1 (nothing).
const NOISE = `float h3(vec3 p){ p = fract(p * vec3(.1031,.1030,.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
// Drawn like an animated film: light falls in a clear step, not in a slow grey fade; shadows keep their colour; a bright edge towards the light; a fine line of ink outside.
const LIGHTS = THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', 'vec3 irradiance = mix(smoothstep(.04, .3, dotNL) * (.74 + .26 * dotNL), dotNL, uSoft) * directLight.color;');
const tone = { uKey: { value: new THREE.Color('#fff') }, uShade: { value: new THREE.Color('#556') } }; // light and shadow of the ground, set in setGround
const RICH = { Tech: [1.75, 0.2, 0.045], Myth: [1.12, 0.75, 0] }; // colour strength of pale parts; how deep metal is; cool light on black armour: steel keeps its blue, gold its depth, black its shape
const FILM = (metal) => `{ vec3 n = normalize(normal), eye = normalize(vViewPosition), paint = diffuseColor.rgb; ${metal ? 'vec3 deep = mix(vec3(1.), paint / max(max(paint.r, max(paint.g, paint.b)), .05), uRich.y); paint *= deep; outgoingLight *= deep;' : ''} paint *= mix(1., .74, smoothstep(.45, .95, dot(paint, vec3(.3, .59, .11)))); // white cloth keeps its folds
       float side = 1. - clamp(dot(eye, n), 0., 1.), high = smoothstep(-.1, .55, vAt.y / uTall);
      float d = dot(n, normalize(vec3(-.5, .62, .6))), step1 = smoothstep(.02, .2, d), step2 = smoothstep(.55, .95, d);
      vec3 shade = uShade * mix(vec3(1.), paint / max(max(paint.r, max(paint.g, paint.b)), .05), .35), film = paint * mix(shade, uKey, step1 * (.86 + .14 * step2)) * (.72 + .28 * high);
      vec3 shine = min(reflectedLight.directSpecular * .5 + reflectedLight.indirectSpecular * .55, vec3(.8));
      outgoingLight = ${metal ? 'mix(outgoingLight * (.55 + .5 * step1), paint * mix(shade, uKey * 1.25, step1), .45)' : 'film + shine + totalEmissiveRadiance'};
      float rim = smoothstep(.66, .8, side) * smoothstep(-.1, .5, n.y * .7 + n.x * .5); outgoingLight += (paint * .8 + .12) * uKey * rim * .55;
      outgoingLight += uRich.z * vec3(.62, .92, 1.35) * (.25 + .75 * step1 + .6 * step2) * (1. - smoothstep(0., .3, max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b))));
      float most = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)), pale = 1. - smoothstep(.1, .7, 1. - min(outgoingLight.r, min(outgoingLight.g, outgoingLight.b)) / max(most, .001));
      outgoingLight = max(vec3(0.), mix(vec3(dot(outgoingLight, vec3(.3, .59, .11))), outgoingLight, mix(1., uRich.x, pale))); }`;
const pixel = { value: new THREE.Vector2() }; // the width of the ink line, in clip space
function ink(o, u) {
  const src = o.material, line = new THREE.SkinnedMesh(o.geometry, new THREE.MeshBasicMaterial({ map: src.map, vertexColors: src.vertexColors, color: new THREE.Color('#3a2c40').multiplyScalar(0.55), side: THREE.BackSide, polygonOffsetFactor: 1.5, polygonOffsetUnits: 6 })); // set back for the far body: its fins and wings lie less exactly, and the ink would shine through; cloaks are kept exact (tools/web.mjs)
  line.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uPixel: pixel });
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt; uniform vec2 uPixel;\nvoid main() {').replace('#include <project_vertex>', `#include <project_vertex>
      vAt = (modelMatrix * vec4(transformed, 1.0)).xyz; gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1. + .07 / length(mvPosition.xyz)), 1.); /* a little behind the surface: a single sheet seen from its back keeps its colour */ vec2 out2 = (projectionMatrix * vec4(transformedNormal, 0.)).xy; gl_Position.xy += out2 / max(length(out2), .0001) * uPixel * min(gl_Position.w, 16.) * min(length(transformedNormal) * 40., 1.);`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uGone, uTall, uFade;\n${NOISE}\nvoid main() { ${THIN}
      if (uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`);
  };
  line.material.customProgramCacheKey = () => 'ink';
  line.bind(o.skeleton, o.bindMatrix); line.frustumCulled = false; line.userData.ink = true; o.add(line); line.position.set(0, 0, 0);
  return line;
}
// The shadow goes with the body: it comes and falls to ash along the same edge.
function shade(u) {
  const m = new THREE.MeshDepthMaterial();
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uGone: u.uGone, uTall: u.uTall, uFade: u.uFade });
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uGone, uTall, uFade;\n${NOISE}\nvoid main() { ${THIN}
      if (uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`);
  };
  m.customProgramCacheKey = () => 'shade'; return m;
}
// Whoever stands before the fighters fades away, point by point, and comes back the same way: uFade runs from 0 (there) to 1 (away).
const THIN = 'if (uFade > 0. && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) < uFade) discard;';
const time = { value: 0 }; // the scene's clock, for the energy that runs over the bodies
function dress(o, u, el, dark) {
  const src = o.material, [kind] = src.name.split(':'), colors = !!o.geometry.attributes.color;
  if (kind === 'fx') {
    o.material = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    // Veils and light go up in ash with the body when it falls (uFell); while it comes out of its card they are there from the first moment, as its entrance is made of them.
    o.material.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uFell, uTall, uFade;\n${NOISE}\nvoid main() { ${THIN}
      float ash = uFell * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3);
      if (ash > 0.) discard;`);
    };
    o.material.customProgramCacheKey = () => 'fx';
    o.renderOrder = 5; return;
  }
  if (kind === 'glow') { o.material = new THREE.MeshBasicMaterial({ vertexColors: colors, map: src.map }); o.material.color.setScalar(1.7); }
  else {
    const [rough, metal] = LOOK[kind] ?? [0.6, 0];
    o.material = new THREE.MeshStandardMaterial({ vertexColors: colors, map: src.map, normalMap: src.normalMap, roughness: rough, metalness: metal, side: THREE.DoubleSide });
    if (src.map) src.map.anisotropy = 8;
    o.castShadow = o.receiveShadow = true; o.customDepthMaterial = dark;
  }
  // The element on the body itself: its pattern sticks to the skin (positions at rest, in metres).
  const live = !calm && kind !== 'glow' && kind !== 'face', q = o.skeleton?.boneInverses[0]?.elements, fit = { value: (q ? Math.hypot(q[0], q[1], q[2]) : 1) * u.uSize.value };
  o.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uFit: fit, uTime: time, ...tone, uSoft: { value: 0.6 } });
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', `uniform float uSoft; uniform vec3 uRich; uniform vec3 uKey, uShade;\n${LIGHTS}`);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt, vBody; uniform float uFit;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvBody = position * uFit; vAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt, vBody; uniform float uGone, uFlash, uTall, uTime, uPower, uFade; uniform vec3 uGlow, uHue;\n${NOISE}\nvoid main() { ${THIN}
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
  o.material.customProgramCacheKey = () => `m${kind === 'glow' ? kind : kind === 'metal' || kind === 'gem'}${live ? el : ''}`; // metal has a program of its own: with the same name the first one built would serve for both
}
async function raise(card) {
  const gltf = await file(card), root = new THREE.Group(), body = Skeletons.clone(gltf.scene), k = scaleOf(card);
  const glow = new THREE.Color(card.accent ?? '#ffffff'), u = { uGone: { value: 1 }, uFade: { value: 0 }, uFell: { value: 0 }, uFlash: { value: 0 }, uTall: { value: card.size[2] * k }, uGlow: { value: glow }, uHue: { value: tint(element(card), glow) }, uPower: { value: 0 }, uSize: { value: k }, uRich: { value: new THREE.Vector3(...(RICH[card.deck] ?? [1, 0, 0])) } }, el = element(card);
  const parts = [], lines = []; body.traverse((o) => { if (o.isMesh) parts.push(o); });
  const dark = shade(u); const which = { far: false }, worn = parts.some((o) => o.material.name?.startsWith('cloth')); for (const o of parts) { o.frustumCulled = false; dress(o, u, el, dark); pickBody(o, which); if (o.isSkinnedMesh && !/^(fx|glow)/.test(o.name) && o.material.isMeshStandardMaterial) { const l = ink(o, u); pickBody(l, which); l.onBeforeRender = ((set) => () => { set?.(); l.material.polygonOffset = which.far && !worn; })(l.onBeforeRender); lines.push(l); } }
  body.scale.setScalar(k); root.add(body);
  const mixer = new THREE.AnimationMixer(body), clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mixer.clipAction(c)]));
  const m = { root, mixer, clips, card, lines, which, k, u, glow, rank: role(card), tall: card.size[2] * k, wide: Math.max(card.size[0], card.size[1]) * k, bend: null };
  const limb = gltf.limbs ??= limbs(gltf.scene), bone = parts.find((o) => o.isSkinnedMesh)?.skeleton.bones[limb?.heart ?? 0] ?? root; bendable(m, parts, limb); root.rotation.order = 'YXZ';
  m.heart = () => { const at = V().setFromMatrixPosition(bone.matrixWorld), b = m.bend; if (b) { const x = at.dot(b.dir) - root.position.dot(b.dir) - b.keep; if (x > 0) at.addScaledVector(b.dir, x * (b.ratio - 1)); } return at; }; return m; // where its body really is, also in the middle of a leap
}
// Whoever shoots stays where he is: his clip lands its blow six metres of the model ahead, here everything it sends out is drawn in along the line of fire,
// so that it ends at the enemy. m.bend = { dir, keep, ratio }: what lies further ahead than `keep` metres comes nearer by `ratio`.
// Which bones belong together: 0 the body, 1 an effect of its own (with the box of what hangs on it), 2 something else that flies, a falcon or a fist.
function limbs(scene) {
  let all = null; scene.traverse((o) => { if (o.isSkinnedMesh) (all ??= []).push(o); }); if (!all) return null;
  const { bones } = all[0].skeleton, boxes = bones.map(() => new THREE.Box3()), v = V();
  for (const o of all) { const at = o.geometry.attributes.position, si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight; for (let i = 0; i < at.count; i++) { let k = 0; for (let j = 1; j < 4; j++) if (sw.getComponent(i, j) > sw.getComponent(i, k)) k = j; boxes[si.getComponent(i, k)].expandByPoint(v.fromBufferAttribute(at, i)); } }
  const top = bones.map((b) => { let x = b; while (x.parent?.isBone) x = x.parent; return bones.indexOf(x); }), root = bones.findIndex((b) => b.name === 'root'), many = (b) => { let n = 0; b.traverse(() => n++); return n; };
  const body = Math.max(0, bones.indexOf(bones.filter((b) => b.parent === bones[root] && !/^fx/.test(b.name)).sort((a, b) => many(b) - many(a))[0])); // the body is what most bones hang on, not the first in the file
  return { heart: body, bones: bones.map((b, i) => ({ kind: /^fx/.test(b.name) ? 1 : top[i] === root ? 0 : 2, by: top[i] === root ? body : top[i] })), boxes };
}
function bendable(m, parts, limb) {
  const c = V(), h = V();
  for (const s of new Set(parts.filter((o) => o.isSkinnedMesh).map((o) => o.skeleton))) s.update = function () {
    THREE.Skeleton.prototype.update.call(this); const b = m.bend, q = m.shed ?? 0; if (!limb || !(b || q)) return;
    if (q) for (let i = 0; i < this.bones.length; i++) if (limb.bones[i].kind === 1 && !limb.boxes[i].isEmpty()) { // a broken shield: every piece of light shrinks into its middle
      const e = this.boneMatrices, k = i * 16; limb.boxes[i].getCenter(c); for (let r = 0; r < 3; r++) e[k + 12 + r] += q * (e[k + r] * c.x + e[k + 4 + r] * c.y + e[k + 8 + r] * c.z); for (let j = 0; j < 12; j++) e[k + j] *= 1 - q;
    }
    if (!b) return; const { dir, keep, ratio } = b, less = ratio - 1, o = m.root.position.dot(dir), M = this.boneMatrices, ahead = (q) => q.dot(dir) - o - keep;
    for (let i = 0; i < this.bones.length; i++) {
      const l = limb.bones[i], k = i * 16;
      if (l.kind === 1) {
        const box = limb.boxes[i]; if (box.isEmpty()) continue; box.getCenter(c); const e = M, x = e[k] * c.x + e[k + 4] * c.y + e[k + 8] * c.z + e[k + 12], y = e[k + 1] * c.x + e[k + 5] * c.y + e[k + 9] * c.z + e[k + 13], z = e[k + 2] * c.x + e[k + 6] * c.y + e[k + 10] * c.z + e[k + 14];
        if (ahead(h.set(x, y, z)) <= 0) continue; // the whole piece is drawn in, a ray becomes shorter
        for (let j = 0; j < 16; j += 4) { const w = less * (M[k + j] * dir.x + M[k + j + 1] * dir.y + M[k + j + 2] * dir.z - (j === 12 ? o + keep : 0)); M[k + j] += w * dir.x; M[k + j + 1] += w * dir.y; M[k + j + 2] += w * dir.z; }
      } else { const w = less * Math.max(0, ahead(h.setFromMatrixPosition(this.bones[l.by].matrixWorld))); if (w) { M[k + 12] += w * dir.x; M[k + 13] += w * dir.y; M[k + 14] += w * dir.z; } }
    }
  };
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
  canvas.addEventListener('webglcontextrestored', () => { for (const [slug, p] of files) if (p.done) recall(slug, p).catch(() => {}); for (const p of grounds.values()) p.then((g) => { g.env.dispose(); g.env = glimmer(g.sky); if (g === ground) scene.environment = g.env.texture; }).catch(() => {}); });
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.5, 400);
  const sun = new THREE.DirectionalLight('#fff', 3), fill = new THREE.HemisphereLight('#fff', '#444', 0.5), blaze = new THREE.PointLight('#fff', 0, 14, 1.6), lamp = new THREE.DirectionalLight('#fff', 1.5); // the lamp goes with the camera, so that no monster is ever a silhouette
  sun.castShadow = true; sun.shadow.mapSize.setScalar(small ? 1536 : 2048); sun.shadow.normalBias = 0.04; sun.shadow.bias = -0.0005; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 12, bottom: -12, near: 1, far: 60 });
  scene.add(sun, sun.target, fill, blaze, lamp, lamp.target);
  const dark = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.55 }));
  dark.position.y = 0.012; dark.receiveShadow = true; dark.renderOrder = 1; scene.add(dark);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: small ? 2 : 4 })); // a phone's dots are too small to tell two samples from four
  const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.32, 0.55, 1);
  composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); const last_ = new OutputPass(); last_.needsSwap = false; composer.addPass(last_); // it goes to the screen, so the composer's second buffer is never drawn into and never made

  // Where the scenery stands, in boxes of half a metre: enough to know whether something is in the camera's way.
  const CELL = 0.5, cell = (x, y, z) => (Math.floor(x / CELL) + 512) * 1048576 + (Math.floor(y / CELL) + 512) * 1024 + Math.floor(z / CELL) + 512;
  function solid(root) {
    const set = new Set(), a = V(), b = V(), c = V(), q = V(); root.updateMatrixWorld(true);
    root.traverse((o) => {
      if (!o.isMesh || (o.material.transparent && !o.material.alphaTest) || o.material.isShaderMaterial) return; const g = o.geometry, at = g.attributes.position, ix = g.index, n = ix ? ix.count : at.count;
      for (let i = 0; i < n; i += 3) {
        [a, b, c].forEach((v, k) => v.fromBufferAttribute(at, ix ? ix.getX(i + k) : i + k).applyMatrix4(o.matrixWorld)); if (Math.max(a.y, b.y, c.y) < 0.5 || Math.min(a.length(), b.length(), c.length()) > 45) continue;
        const m = Math.min(24, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / CELL)); for (let u = 0; u <= m; u++) for (let v = 0; v <= m - u; v++) { q.copy(a).multiplyScalar(1 - (u + v) / m || 0).addScaledVector(b, u / m || 0).addScaledVector(c, v / m || 0); if (q.y > 0.5) set.add(cell(q.x, q.y, q.z)); }
      }
    }); return set;
  }
  // How much of these points the scenery hides from there, 0 to 1.
  function hidden(from, points) {
    const block = ground?.block; if (!block?.size) return 0; let n = 0; const v = V();
    for (const p of points) { const far = from.distanceTo(p), k = Math.ceil(far / 0.3); for (let i = 0; i < k - 2; i++) { v.lerpVectors(from, p, i / k); if (v.y > 0.5 && block.has(cell(v.x, v.y, v.z))) { n++; break; } } }
    return n / points.length;
  }
  // How much of the whole picture something in the foreground covers: lines through a grid of it, almost as far as the scene.
  function covered(c) {
    const f = V().subVectors(c.look, c.pos), far = f.length() * 0.8, x = V().crossVectors(f, V(0, 1, 0)).normalize(), y = V().crossVectors(x, f).normalize(), k = Math.tan(camera.fov * Math.PI / 360) * far, at = f.normalize().multiplyScalar(far).add(c.pos), points = [];
    for (const u of [-0.8, -0.4, 0, 0.4, 0.8]) for (const v of [-0.6, 0, 0.6]) points.push(at.clone().addScaledVector(x, u * k * W / H).addScaledVector(y, v * k)); return hidden(c.pos, points);
  }
  // The best place to look from: nothing of the scenery in the way. In a wide picture the first free one of these directions; on an upright phone there is
  // little room, so there the nearest one from which the two (pair) stand side by side, and never farther than the seat. see: what must be seen, if not all points.
  function sight(points, yaws, pitches, m, { see = points, pair } = {}) {
    let best = null; const tall = W < H;
    for (const [j, p] of pitches.entries()) for (const [i, y] of yaws.entries()) {
      const c = frame(points, y, p, m), h = hidden(c.pos, see), q = covered(c); c.bad = h * 60 + q * 8;
      if (tall) { c.bad += c.pos.distanceTo(c.look) * 0.3 + (i + j) * 0.12; if (pair) { const [a, b] = pair.map((q) => span(c, q)), w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), t = Math.min(a[3], b[3]) - Math.max(a[1], b[1]); if (w > 0 && t > 0) c.bad += 9 * w * t / Math.min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])); } } else if (!h && !q) return c; else c.bad += (i + j * 2) * 0.25;
      if (!best || c.bad < best.bad) best = c;
    }
    return best;
  }
  // What no better place could avoid, and what slides past on the way there: scenery that stands before those who play the scene parts, and closes again behind them.
  const hole = { value: [new THREE.Vector4(), new THREE.Vector4()] }, ajar = { value: 0 };
  let actors = [];
  function part(dt) {
    let shut = false; const from = camera.position;
    if (mode === 'close' && ground) {
      const x = V().crossVectors(V().subVectors(cam.look, from).setY(0), V(0, 1, 0)).normalize();
      for (const [i, h] of hole.value.entries()) {
        const s = actors[i], m = s?.m; if (!m || !s.ready) { if (!s) h.w = 0; continue; }
        const at = m.heart().setY(m.root.position.y), p = (u, v) => at.clone().addScaledVector(x, u * m.wide * 0.35).setY(at.y + v * m.tall); if (!shut) shut = hidden(from, [p(0, 0.5), p(0, 0.95), p(-1, 0.5), p(1, 0.5), p(0, 0.2)]) > 0;
        const c = p(0, 0.5).applyMatrix4(camera.matrixWorldInverse); h.set(c.x, c.y, c.z, Math.max(m.tall, m.wide) * 0.7);
      }
      if (!shut) for (const u of [-1, 0, 1]) for (const v of [-1, 0, 1]) for (const w of [-1, 0, 1]) if (from.y + v > 0.5 && ground.block.has(cell(from.x + u, from.y + v, from.z + w))) shut = true; // the camera itself is in something
    }
    ajar.value = clamp(ajar.value + (shut ? dt / 0.25 : -dt / 0.5), 0, 1); const open = ajar.value > 0;
    if (ground && ground.open !== open) { ground.open = open; for (const o of ground.walls) o.material = o.userData.dress[+open]; }
  }
  // The part of the picture (left, bottom, right, top, -1 to 1) that these points take up from there, and how far away the nearest is.
  const eye = new THREE.PerspectiveCamera();
  function span(c, points) {
    eye.fov = camera.fov; eye.aspect = W / H; eye.updateProjectionMatrix(); eye.position.copy(c.pos); eye.lookAt(c.look); eye.updateMatrixWorld(); const o = [9, 9, -9, -9, 1e9], q = V(), f = V().subVectors(c.look, c.pos).normalize();
    for (const p of points) { const d = q.subVectors(p, c.pos).dot(f); o[4] = Math.min(o[4], d); if (d < 0.1) continue; q.copy(p).project(eye); o[0] = Math.min(o[0], q.x); o[1] = Math.min(o[1], q.y); o[2] = Math.max(o[2], q.x); o[3] = Math.max(o[3], q.y); }
    return o;
  }

  // ---- the ground: baked in Blender, with its sky, sun, mist and drifting specks
  const grounds = new Map(), pictures = new THREE.TextureLoader();
  let ground = null, asked = '', veil = 1; // nothing to see until the first ground is there
  // The light of the sky, from a picture of half the size (a quarter of the memory); what computing it needs is given back at once.
  function glimmer(sky) {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; c.getContext('2d').drawImage(sky.image, 0, 0, 1024, 512); const t = new THREE.CanvasTexture(c), make = new THREE.PMREMGenerator(renderer);
    t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const out = make.fromEquirectangular(t); make.dispose(); t.dispose(); return out;
  }
  // The sky itself, straight from its picture; three.js would first copy it into a cube of 48 megabytes.
  const dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.ShaderMaterial({ side: THREE.BackSide, depthTest: false, depthWrite: false, toneMapped: false, uniforms: { map: { value: null }, power: { value: 1 }, turn: { value: new THREE.Matrix3() } },
    vertexShader: 'varying vec3 vWay; void main(){ vWay = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
    fragmentShader: '#include <common>\nuniform sampler2D map; uniform float power; uniform mat3 turn; varying vec3 vWay; void main(){ gl_FragColor = vec4(texture2D(map, equirectUv(normalize(turn * vWay))).rgb * power, 1.); }' }));
  dome.frustumCulled = false; dome.renderOrder = -1000; dome.visible = false; scene.add(dome);
  async function build(name) {
    const dir = `assets/grounds/${name}/`, info = await (await fetch(`${dir}ground.json`)).json(), root = new THREE.Group();
    const [gltf, sky] = await Promise.all([loader.loadAsync(`${dir}ground.glb`), pictures.loadAsync(`${dir}sky.webp`)]);
    sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace; sky.generateMipmaps = false; sky.minFilter = THREE.LinearFilter;
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      const s = o.material, map = s.emissiveMap ?? s.map; if (map) { map.anisotropy = 8; map.colorSpace = THREE.SRGBColorSpace; }
      o.material = new THREE.MeshBasicMaterial({ map, color: map ? '#fff' : s.color, transparent: s.transparent || s.alphaTest > 0, alphaTest: s.alphaTest, side: s.side });
      o.material.color.multiplyScalar(info.bright ?? 1); o.userData.still = true;
    });
    root.add(gltf.scene); const live = quicken(gltf.scene, info), walls = []; // walls: what can stand before the camera
    gltf.scene.traverse((o) => { if (!o.isMesh || o.material.transparent || o.material.isShaderMaterial) return; o.geometry.computeBoundingBox(); if (o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).max.y > 0.5) { o.userData.dress = [o.material, parting(o.material, hole, ajar)]; walls.push(o); } });
    // How bright the sky is, 0 (night) to 1 (white mist): bright grounds need less light on the monsters.
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 32; c.height = 16; g.drawImage(sky.image, 0, 0, 32, 16);
    const q = g.getImageData(0, 0, 32, 10).data; let light = 0; for (let i = 0; i < q.length; i += 4) light += (q[i] * 0.3 + q[i + 1] * 0.59 + q[i + 2] * 0.11) / 255 / (q.length / 4);
    return { name, info, root, sky, light, env: glimmer(sky), block: solid(root), live, walls };
  }
  async function setGround(name) {
    if (asked === name) return; asked = name;
    if (!grounds.has(name)) { const p = build(name); grounds.set(name, p); p.catch(() => grounds.delete(name)); }
    const g = await grounds.get(name).catch(() => null);
    if (asked !== name) return; if (!g) { if (!ground) veil = 0; return; }
    if (ground) { if (on) await tween(0.45, (t) => { veil = t; }); scene.remove(ground.root); }
    if (asked !== name) { ground = null; return; } // chosen anew while the old one faded
    ground = g; const i = g.info;
    for (const k of [...grounds.keys()].filter((k) => k !== name).slice(0, small ? undefined : -2)) { // each is some fifty megabytes: phones keep one, others three
      grounds.get(k).then((o) => { o.root.traverse((x) => { if (x.geometry) { x.geometry.dispose(); x.material.map?.dispose(); for (const q of x.userData.dress ?? [x.material]) q.dispose(); } }); o.sky.dispose(); o.env.dispose(); o.gone = true; }).catch(() => {}); grounds.delete(k);
    }
    scene.add(g.root); dome.visible = true; dome.material.uniforms.map.value = g.sky; dome.material.uniforms.power.value = i.sky ?? 1; scene.environment = g.env.texture; scene.environmentIntensity = (i.env ?? 0.9) * lerp(1.1, 0.5, g.light);
    scene.environmentRotation.y = i.turn ?? 0; dome.material.uniforms.turn.value.setFromMatrix4(new THREE.Matrix4().makeRotationY(i.turn ?? 0)).transpose();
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

  // ---- cards on the stone: real slabs that are thrown, land, turn over and burn away
  const cards = createCards(loader, { small }), LIE = THICK / 2 + 0.012;
  const mild = (t) => t * t * (3 - 2 * t);
  // Lays a card at a place. from: where it comes flying from, or nothing if it simply lies there.
  function lay(face, at, p, { hidden = false, side = false, from = null } = {}) {
    const o = cards.make(face), yaw = (p ? Math.PI : 0) + (side ? Math.PI / 2 : 0), roll = hidden ? Math.PI : 0; o.rotation.order = 'YXZ'; o.at = at.clone().setY(LIE); o.yaw = yaw; o.roll = roll; scene.add(o); pose(o, 1);
    if (!from || calm) return o;
    const a = from.clone(), high = 2.4, turn = (p ? -1 : 1) * (1.1 + Math.random() * 0.5); o.position.copy(a);
    o.body.castShadow = true; o.landed = tween(0.5, (t) => { const e = 1 - (1 - t) ** 2.2; o.position.lerpVectors(a, o.at, e); o.position.y = lerp(a.y, LIE, t * t) + high * Math.sin(Math.PI * t) * (1 - t * 0.55); o.rotation.set((1 - mild(t)) * (p ? 0.9 : -0.9), yaw + turn * (1 - e), roll + (1 - e) * turn * 0.5); })
      .then(() => { pose(o, 1); o.body.castShadow = false; if (o.parent) { puff(o.at); cam.shake = Math.max(cam.shake, 0.05); } });
    return o;
  }
  function pose(o) { o.position.copy(o.at); o.rotation.set(0, o.yaw, o.roll); }
  // Turns a card over or across: it is lifted, turned in the air and set down.
  function turnCard(o, p, { hidden, side }) {
    const y0 = o.yaw, r0 = o.roll; o.yaw = (p ? Math.PI : 0) + (side ? Math.PI / 2 : 0); o.roll = hidden ? Math.PI : 0; if (calm) return pose(o);
    const y1 = o.yaw, r1 = o.roll, high = r0 === r1 ? 0.25 : 1.35; o.landed = tween(r0 === r1 ? 0.3 : 0.5, (t) => { const e = mild(t); o.position.y = LIE + high * Math.sin(Math.PI * t); o.rotation.set(0, lerp(y0, y1, e), lerp(r0, r1, e)); }).then(() => pose(o));
  }
  function burn(o, color = '#ffd27a') {
    if (calm || !o.body.visible) { scene.remove(o); o.dispose(); return; }
    sparks(o.at, 0.4, new THREE.Color(color), 16, 0.6); const y = o.position.y;
    tween(0.5, (t) => { o.position.y = y + t * 1.1; o.rotation.x = t * 0.5; o.shine(1.6 * Math.sin(Math.PI * Math.min(1, t * 1.4))); o.clear(1 - mild(t)); }).then(() => { scene.remove(o); o.dispose(); });
  }
  function puff(at) { // the air a card pushes away as it lands
    const o = add(new THREE.Mesh(edgeRing, new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: 0.3, depthWrite: false }))); o.position.copy(at).setY(0.03);
    tween(0.35, (t) => { o.scale.setScalar(1 + t * 0.55); o.material.opacity = 0.3 * (1 - t) ** 2; }).then(() => { scene.remove(o); o.material.dispose(); });
  }

  // Once its monster stands, a card has dissolved into light: only its outline stays, across for defence.
  const outline = new THREE.ShapeGeometry((() => { const [w, h] = CARD.map((x) => x / 2), s = new THREE.Shape([[-w, -h], [w, -h], [w, h], [-w, h]].map(([x, y]) => new THREE.Vector2(x, y))), k = 0.055; s.holes.push(new THREE.Path([[-w + k, -h + k], [-w + k, h - k], [w - k, h - k], [w - k, -h + k]].map(([x, y]) => new THREE.Vector2(x, y)))); return s; })()).rotateX(-Math.PI / 2);
  const edgeRing = outline.clone().scale(1.02, 1, 1.02);
  function fade(s, now) {
    const o = s.tile, line = new THREE.Mesh(outline, new THREE.MeshBasicMaterial({ color: s.m.glow.clone().lerp(new THREE.Color('#fff'), 0.25).multiplyScalar(1.3), transparent: true, opacity: 0, depthWrite: false }));
    o.add(line); o.faded = true;
    tween(now || calm ? 0.01 : 0.9, (t) => { o.clear(1 - smooth(t, 0.15, 1)); o.shine(2 * Math.sin(Math.PI * Math.min(t * 1.3, 1))); line.material.opacity = 0.85 * t; });
  }

  // The twenty places are sheets of frosted glass in the colours of the two decks.
  const panes = (() => {
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 208; c.height = 256;
    const box = (d, r) => { g.beginPath(); g.roundRect(d, d, 208 - 2 * d, 256 - 2 * d, r); }, l = g.createLinearGradient(0, 0, 150, 256); l.addColorStop(0, '#ffffff66'); l.addColorStop(0.5, '#ffffff33'); l.addColorStop(1, '#ffffff4d');
    box(5, 20); g.fillStyle = l; g.fill(); g.strokeStyle = '#ffffffd9'; g.lineWidth = 3; g.stroke();
    const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
    const o = new THREE.InstancedMesh(new THREE.PlaneGeometry(2.46, 3.02).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false }), 24), at = new THREE.Matrix4();
    o.frustumCulled = false; o.renderOrder = 0; for (let i = 0; i < 20; i++) { const s = spot(i < 10 ? 0 : 1, i % 5, i % 10 > 4); o.setMatrixAt(i, at.makeTranslation(s.x, 0.008, s.z)); o.setColorAt(i, new THREE.Color('#fff')); }
    for (let i = 20; i < 24; i++) o.setColorAt(i, new THREE.Color(i % 2 ? '#fff' : '#e9b949'));
    o.beside = (yes) => { for (let i = 20; i < 24; i++) { const v = home0(i < 22 ? 0 : 1, i % 2 ? 'ground' : 'extra'); o.setMatrixAt(i, at.makeTranslation(v.x, yes ? 0.008 : -50, v.z)); } o.instanceMatrix.needsUpdate = true; };
    scene.add(o); return o;
  })();
  function stain(p, color, lit = false) { // lit: the spell of the ground is at work, the whole side shines
    const key = `${color} ${lit}`; if (!color || panes.key?.[p] === key) return; (panes.key ??= [])[p] = key; panes[p] = color; const c = new THREE.Color({ '#15171c': '#9fb6d2', '#2f2d66': '#7f7ce6' }[color] ?? color).lerp(new THREE.Color('#fff'), lit ? 0.34 : 0.2).multiplyScalar(lit ? 1.45 : 1); for (let i = 0; i < 10; i++) panes.setColorAt(p * 10 + i, c); panes.setColorAt(21 + 2 * p, c); panes.instanceColor.needsUpdate = true; }

  // The deck and the fallen lie beside the zones, as high as they have cards; the one that fell last lies open on top.
  // On the other side of the zones: the spell of the ground, and below it the fused monster that waits, open to both.
  // Under a fused monster that is ready: light that spills out from beneath its card and breathes.
  const halo = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 128; g.filter = 'blur(9px)'; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(30, 22, 68, 84, 8); g.fill(); return { geometry: new THREE.PlaneGeometry(3.6, 4.3).rotateX(-Math.PI / 2), material: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: new THREE.Color('#ffc23d').multiplyScalar(1.6), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }) }; })();
  const PILES = ['deck', 'grave', 'extra', 'ground'], piles = [{}, {}], home0 = (p, kind) => { const k = p ? -1 : 1; return V(k * (kind === 'deck' || kind === 'grave' ? 3 : -3) * PITCH, 0, k * (kind === 'deck' || kind === 'extra' ? BACK : ROW)); };
  function pile(p, kind, n, top, fly = false) {
    const old = piles[p][kind], key = `${n} ${top?.slug ?? top?.kind ?? ''}`; if (old?.key === key) return;
    if (old) { scene.remove(old.o); old.o.traverse((x) => x.isInstancedMesh && x.dispose()); old.top?.dispose(); } piles[p][kind] = null;
    if (old && kind === 'deck' && old.n - n > 0 && old.n - n < 3 && !calm && W > H) for (let i = 0; i < old.n - n; i++) after(i * 0.16, () => dealt(p, old.o.high));
    if (old && !n && fly && kind === 'extra' && old.top) { const o = lay(old.face, home0(p, kind), p); burn(o, '#ffd36b'); } // it goes up in light and comes down as the monster
    if (!n) return;
    const o = new THREE.Group(), pack = kind === 'deck' ? cards.stack(n, true) : n > 1 ? cards.stack(n - 1, false) : null; if (pack) o.add(pack); o.high = pack?.high ?? 0;
    let last = null; if (kind !== 'deck') { last = cards.make(top); last.position.y = o.high + THICK / 2; last.rotation.y = 0.06; o.add(last); }
    o.position.copy(home0(p, kind)).setY(0.01); o.rotation.y = (p ? Math.PI : 0) + (kind === 'grave' ? 0.09 : 0); o.visible = W > H; scene.add(o); if (kind === 'extra' || kind === 'ground') last.rotation.y = 0;
    if (kind === 'extra') { const e = new THREE.Mesh(edgeRing, new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffcf5a').multiplyScalar(1.5), transparent: true, opacity: 0.9, depthWrite: false })); e.position.y = o.high + THICK + 0.012; e.scale.setScalar(1.03); o.add(e); o.gold = e.material; const g = new THREE.Mesh(halo.geometry, halo.material.clone()); g.position.y = 0.02; o.add(g); o.halo = g.material; }
    piles[p][kind] = { o, n, key, top: last, face: top };
    if (fly && W > H && !calm && (kind === 'ground' || (kind === 'extra' && old !== undefined))) { const a = sky(p).setY(kind === 'extra' ? 5 : 3.4), b = o.position.clone(), y = o.rotation.y; tween(0.6, (t) => { const e = 1 - (1 - t) ** 2.4; o.position.lerpVectors(a, b, e); o.position.y = lerp(a.y, b.y, t * t) + 1.6 * Math.sin(Math.PI * t) * (1 - t * 0.5); o.rotation.y = y + (1 - e) * 1.4; }).then(() => { if (o.parent) { puff(b); cam.shake = Math.max(cam.shake, 0.05); } }); }
  }
  // A card leaves the deck for the hand of its owner.
  function dealt(p, high) {
    const o = cards.make(null), a = home0(p, 'deck').setY(high + 0.1), b = V(p ? 2 : -1, p ? 3 : 4.5, p ? -BACK - 6 : BACK + 5.5); o.rotation.order = 'YXZ'; scene.add(o);
    tween(0.55, (t) => { const e = mild(t); o.position.lerpVectors(a, b, e); o.position.y += Math.sin(Math.PI * t) * 1.2; o.rotation.set((p ? -1 : 1) * e * 0.9, (p ? Math.PI : 0) + e * 0.5, Math.PI + e * 0.4); }).then(() => { scene.remove(o); o.dispose(); });
  }

  // ---- what is on the table
  const field = [Array(5).fill(null), Array(5).fill(null)], behind = [Array(5).fill(null), Array(5).fill(null)], going = new Set();
  // Bring the scene in line with the duel. Monsters that are new rise from their card; ones that left burn away.
  const open = (d, p, c) => c && (c.slug ? d.cards[c.slug] : d.face?.(c.kind, p) ?? null); // what is painted on the front
  const sky = (p) => V(p ? -1.5 : 1, 3.4, p ? -BACK - 5 : BACK + 4.5); // cards come from the hand of their owner
  function sync(d) {
    const fly = mode === 'board' && clock > 0.5 && !d.still; d.colors?.forEach((c, p) => stain(p, c, !!d.side[p].ground));
    for (const p of [0, 1]) if (d.side[p].deck) {
      const g = d.side[p].grave; if (d.side[p].back) seals.sync(p, d.side[p].back.some((b) => b?.up && b.kind === 'sign'), d.side[p].count ?? 0, fly);
      pile(p, 'deck', d.side[p].deck.length); pile(p, 'grave', g.length, open(d, p, g.at(-1)));
      const x = d.side[p].extra ?? [], land = d.side[p].ground; pile(p, 'extra', x.length, open(d, p, x[0]), clock > 0.5 && !d.still); pile(p, 'ground', land ? 1 : 0, open(d, p, land), fly); if (piles[p].extra) piles[p].extra.ready = !!d.side[p].ready;
    }
    for (const p of [0, 1]) for (let z = 0; z < 5; z++) {
      const m = d.side[p].field[z]; let s = field[p][z];
      if (s && (!m || s.id !== m.id)) { leave(s); s = field[p][z] = null; }
      if (m && !s) { s = field[p][z] = { id: m.id, p, z, at: spot(p, z), hidden: null, pos: null, turn: 0, gone: false }; }
      if (s) {
        const card = d.cards[m.slug]; if (m.hidden && s.body) { const o = s; s = field[p][z] = { id: o.id, p, z, at: o.at, hidden: false, pos: o.pos, turn: 0, gone: false, tile: lay(card, o.at, p, { side: o.pos === 'def' }) }; leave(o); } s.info = card; // turned face-down again: the figure goes, its card is there once more
        if (s.hidden !== m.hidden || s.pos !== m.pos) {
          const face = m.hidden && p ? null : card, side = m.pos === 'def';
          if (!s.tile) s.tile = lay(face, s.at, p, { hidden: m.hidden, side, from: !fly ? null : card.extra && W > H ? home0(p, 'extra').setY(1) : sky(p) });
          else { if (s.hidden && !m.hidden && p) { const o = s.tile, x = lay(card, s.at, p, { hidden: true, side: s.pos === 'def' }); scene.remove(o); o.dispose(); s.tile = x; } turnCard(s.tile, p, { hidden: m.hidden, side }); }
          s.hidden = m.hidden; s.pos = m.pos;
        }
        if (!m.hidden && !s.body) enter(s);
      }
      const b = d.side[p].back[z];
      if (!!b !== !!behind[p][z]) { if (b) { behind[p][z] = lay(p && !b.up ? null : open(d, p, b), spot(p, z, true), p, { hidden: !b.up, from: fly ? sky(p) : null }); behind[p][z].sealed = b.up && b.kind === 'sign'; } else { burn(behind[p][z]); behind[p][z] = null; } }
    }
  }
  // How a monster stands while nothing happens: the rival's look at you, your own show their side and face too, turned towards the middle.
  const rest = (s) => { if (s.p) return 0; const L = s.info.look, k = L ? scaleOf(s.info) : 0; let a = 0.95; while (L && a > 0.36 && (L.wide * Math.cos(a) + L.deep * Math.sin(a)) * k > 3.9) a -= 0.05; return Math.PI + (s.at.x > 0.1 ? a : -a); }; // long bodies look more straight ahead, or they lie across their neighbours
  // Everything the graphics card needs for a monster is made while it is still on its way: programs beside the running picture, its shapes and
  // pictures one by one between two pictures. now: it is being played, nothing is spread out any more. A finished one waits in `made` for its entrance.
  const made = new Map(), chores = [], corner = new THREE.WebGLRenderTarget(1, 1), stagehand = new THREE.Scene(), dummy = new THREE.Mesh(undefined, new THREE.MeshBasicMaterial()); dummy.frustumCulled = false; stagehand.add(dummy);
  let odd = false; // the last picture carried such a load: it says nothing about the device
  const chore = (f) => new Promise((ok, no) => { chores.push(() => { try { ok(f()); } catch (e) { no(e); } }); if (!on) work(true); });
  function work(all) { while (chores.length) { odd = true; chores.shift()(); if (!all) break; } }
  function upload(m) {
    const maps = new Set(), shapes = new Set(); m.root.traverse((o) => { if (o.isMesh) { shapes.add(o.geometry); for (const k of ['map', 'normalMap']) if (o.material[k]) maps.add(o.material[k]); } });
    return Promise.all([...[...maps].map((t) => chore(() => renderer.initTexture(t))), chore(() => { const was = renderer.getRenderTarget(); renderer.setRenderTarget(corner); for (const g of shapes) { const { start, count } = g.drawRange; g.setDrawRange(0, 3); dummy.geometry = g; renderer.render(stagehand, camera); g.setDrawRange(start, count); } renderer.setRenderTarget(was); })]);
  }
  function prepare(card, now) {
    let p = made.get(card.slug); if (!p) {
      p = raise(card).then(async (m) => {
        const was = renderer.getRenderTarget(); renderer.setRenderTarget(composer.renderTarget1); odd = true; const programs = renderer.compileAsync(m.root, camera, scene); renderer.setRenderTarget(was);
        await Promise.all([Promise.race([programs, new Promise((ok) => setTimeout(ok, 1200))]), upload(m)]); return m;
      }); made.set(card.slug, p); p.catch(() => { if (made.get(card.slug) === p) made.delete(card.slug); });
    }
    if (now) { made.delete(card.slug); work(true); } return p;
  }
  const undress = (m) => m.root.traverse((o) => { if (o.isMesh) { o.material.dispose(); o.customDepthMaterial?.dispose(); o.skeleton?.dispose(); } });
  function enter(s) {
    s.body = prepare(s.info, true).then((m) => {
      if (s.gone) return null;
      s.m = m; m.home = s.at.clone(); m.face = rest(s); m.root.position.copy(m.home); m.root.rotation.y = m.face; m.root.visible = false; scene.add(m.root);
      s.up = (s.tile?.landed ?? Promise.resolve()).then(() => { if (!s.gone) { s.ready = m.root.visible = true; summon(s); } }); return m;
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
    s.gone = true; if (s.tile) { if (s.m) { scene.remove(s.tile); s.tile.dispose(); } else burn(s.tile); }
    if (!s.m) return;
    const m = s.m; going.add(m); ring(m.root.position, m.glow, m.wide * 0.6); sparks(m.root.position, m.tall, m.glow, 40);
    tween(0.9, (t) => { m.u.uGone.value = m.u.uFell.value = t; }).then(() => { going.delete(m); scene.remove(m.root); m.mixer.stopAllAction(); m.root.traverse((o) => { if (o.isMesh) { o.material.dispose(); o.customDepthMaterial?.dispose(); o.skeleton?.dispose(); } }); if (kept && !kept.has(m.card.slug)) keep(kept); });
  }

  // ---- glass: what guards a player, and how it breaks
  const G = 44, splinters = Array.from({ length: G }, () => ({ p: V(0, -50), v: V(), r: V(), w: V(), life: 0, s: 1 }));
  const glass = new THREE.InstancedMesh(new THREE.CircleGeometry(0.2, 3).scale(1, 1.5, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }), G); glass.frustumCulled = false; glass.renderOrder = 8; scene.add(glass);
  let chip = 0;
  function shatter(at, dir, color, n, force) {
    const across = V(-dir.z, 0, dir.x);
    for (let i = 0; i < n; i++) { const c = splinters[chip = (chip + 1) % G], u = Math.random() * 2 - 1, h = Math.random() * 2.4; c.p.copy(at).addScaledVector(across, u * 1.5).setY(0.1 + h); c.v.copy(dir).multiplyScalar(2 + Math.random() * 6 * force).addScaledVector(across, u * 4 * force).setY(1 + Math.random() * 4 * force); c.r.set(Math.random() * 6, Math.random() * 6, 0); c.w.set(Math.random() * 9 - 4.5, Math.random() * 9 - 4.5, Math.random() * 5); c.life = 0.7 + Math.random() * 0.5; c.s = 0.6 + Math.random() * 1.1; glass.setColorAt(chip, new THREE.Color(color).lerp(new THREE.Color('#fff'), 0.35 + Math.random() * 0.4)); }
    glass.instanceColor.needsUpdate = true;
  }
  // The pane of light in front of a player: it shows itself just before the blow and holds nothing.
  function guard(at, dir, color, time) {
    const o = add(new THREE.Mesh(new THREE.CircleGeometry(1.7, 6), glowing(color, 0.55))), e = add(new THREE.Mesh(new THREE.RingGeometry(1.62, 1.7, 6), glowing(color, 2))); for (const x of [o, e]) { x.position.copy(at).setY(1.5); x.rotation.y = Math.atan2(dir.x, dir.z); }
    tween(time, (t) => { const k = smooth(t, 0, 0.4); for (const x of [o, e]) x.scale.setScalar(0.7 + 0.3 * k); o.material.opacity = 0.5 * k; e.material.opacity = k; }).then(() => { drop(o); drop(e); });
  }
  // The blow runs on across the table to whoever it was meant for.
  function wave(at, dir, color, k) {
    const o = add(new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 48, 1, -0.95, 1.9).rotateX(-Math.PI / 2), glowing(color, 1.6 + k))); o.position.copy(at).setY(0.12); o.rotation.y = Math.atan2(dir.x, dir.z) - Math.PI / 2;
    tween(0.55, (t) => { o.scale.setScalar(1 + t * (5 + 5 * k)); o.material.opacity = (1 - t) ** 1.5; }).then(() => drop(o));
  }

  // ---- light and sparks; fire, lightning, water and the other elements are in vfx.js
  const vfx = createVfx(scene, { small });
  const add = (o) => { o.renderOrder = 7; scene.add(o); return o; };
  const glowing = (c, k = 2.2, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, ...o });
  // Light without a hard edge: it thins out towards the outline.
  const soft = (m) => { m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vThick;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvThick = abs(dot(normalize(normalMatrix * normal), normalize(-mvPosition.xyz)));');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vThick;\nvoid main() {').replace('#include <opaque_fragment>', 'diffuseColor.a *= vThick * vThick;\n#include <opaque_fragment>');
  }; m.customProgramCacheKey = () => 'soft'; return m; };
  // A monster uses what it can do: two rings of its own colour run out from under it.
  function power(p, z) { const f = field[p][z]; if (!f?.m) return; const c = new THREE.Color(f.info.accent ?? '#ffffff'); ring(f.at, c, 1.1); pause(0.16).then(() => ring(f.at, c, 1.7)); }
  function ring(at, color, r) {
    const o = add(new THREE.Mesh(new THREE.RingGeometry(0.955, 1, 72).rotateX(-Math.PI / 2), glowing(color))); o.position.copy(at).setY(0.06);
    tween(0.8, (t) => { o.scale.setScalar(r * (0.3 + 1.1 * (1 - (1 - t) ** 3))); o.material.opacity = 1 - t; }).then(() => drop(o));
  }
  const column = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'), s = g.createLinearGradient(0, 0, 0, 128); c.width = 4; c.height = 128; s.addColorStop(0, '#000'); s.addColorStop(1, '#fff'); g.fillStyle = s; g.fillRect(0, 0, 4, 128); const t = new THREE.CanvasTexture(c); return t; })();
  function pillar(at, color, r, h) {
    const o = add(new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40, 1, true).translate(0, h / 2, 0), soft(glowing(color, 1.2, { map: column })))); o.position.copy(at);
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
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * sharp); composer.setPixelRatio(renderer.getPixelRatio()); renderer.setSize(W, H, false); composer.setSize(W, H);
    pixel.value.set(2 / W, 2 / H).multiplyScalar(small ? 0.08 : 0.115);
    camera.aspect = W / H; camera.fov = W < H ? 38 : 32; camera.updateProjectionMatrix();
    const tall = W < H, s = frame(corners(2.5 * PITCH + 0.1, -BACK - 1.5, BACK + 1.5, 1.5), 0, tall ? 1.02 : 0.88, safe); seat.pos.copy(s.pos); seat.look.copy(s.look);
    if (mode === 'board') home(true); else if (mode === 'show') aim(true);
    panes.beside(W > H); for (const s of piles) for (const k of PILES) if (s[k]) s[k].o.visible = W > H; // no room for them on an upright phone
  }
  let mode = 'board', sharp = 1, auto = true, speed = 1, table = 0; // table: counts up when a duel is left or begun; a scene that belongs to the one before stops where it is
  const watch = () => { const now = table; return () => now !== table; };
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
    const first = !star; room = margins; if (mode !== 'show') { table++; seals.clear(); } mode = 'show';
    if (star?.slug !== card.slug) {
      star = card; const none = () => ({ field: Array(5).fill(null), back: Array(5).fill(null), deck: [], grave: [] }), side = [none(), none()];
      side[1].field[2] = { id: `show-${card.slug}`, slug: card.slug, pos: 'atk', hidden: false }; sync({ side, cards: { [card.slug]: card } });
    }
    for (const [k, p] of files) if (!p.done && k !== card.slug) forget(k); // nobody waits for them any more
    aim(first); const s = field[1][2]; await s?.body;
    if (mode !== 'show' || star !== card || !s?.m) return;
    aim(first); setTimeout(() => { if (mode === 'show') keep([star.slug]); }, 1500);
  }
  // Frees every monster but these and those that are in the picture.
  // Fetches models ahead, one after the other, in the order given; a new list replaces what has not begun. only: also stops what is under way and not in the list.
  let queue = [], pulling = false;
  function preload(cards, only) {
    queue = [...cards]; if (only) for (const [k, p] of files) if (!p.done && !cards.some((c) => c.slug === k) && !field.flat().some((s) => s?.info?.slug === k)) forget(k);
const each = cards.map((c) => new Promise((ok) => { const look = () => { const p = files.get(c.slug); if (p) p.then(ok, ok); else if (queue.includes(c)) setTimeout(look, 150); else ok(); }; look(); }));
    pull(); return { first: each[0] ?? Promise.resolve(), all: Promise.all(each) };
  }
  async function pull() { if (pulling) return; pulling = true; while (queue.length) { const c = queue.shift(); if (!files.has(c.slug) || !files.get(c.slug).done) await file(c, true).catch(() => {}); if (files.has(c.slug) && !made.has(c.slug) && !field.flat().some((s) => s?.info?.slug === c.slug)) await prepare(c).catch(() => {}); } pulling = false; }
  let kept = null; // whoever else is still turning to ash goes when it is over, see leave()
  function keep(slugs) { kept = new Set(slugs); const stay = new Set([...slugs, ...field.flat().map((s) => s?.info?.slug), ...[...going].map((m) => m.card.slug)]); for (const k of [...files.keys()]) if (!stay.has(k)) { made.get(k)?.then(undress, () => {}); made.delete(k); forget(k); } }
  function reset() { table++; seals.clear(); home(true); }
  function home(now) { mode = 'board'; waiting = false; rite = -1; lit = null; star = null; go(seat, 2.6); if (now) { cam.pos.copy(want.pos); cam.look.copy(want.look); back(); } else after(0.3, () => mode === 'board' && back()); }
  const back = () => { for (const s of field.flat()) if (s) s.away = false; }; // whoever stood in the way turns up again when the camera is out of his reach
  const box = (m, at = m.root.position) => { const r = m.wide / 2 * 0.8; return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, m.tall, at.z)]; };
  const block = (m, at = m.root.position) => { const r = m.wide / 2 * 0.75; return [0, 0.5, 1].flatMap((h) => [[r, 0], [-r, 0], [0, r], [0, -r]].map(([x, z]) => V(at.x + x * (1 - h * 0.4), m.tall * h, at.z + z * (1 - h * 0.4)))); }; // the room it takes up
  // The monster with the table around it and air above, for its entrance; small ones do not fill the screen like a boss.
  const stage = (m) => { const at = m.root.position, r = Math.max(m.wide * 0.75, 2.3), h = Math.max(m.tall * 1.3, 3.2); return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, h, at.z)]; };
  const seals = createSeals(loader, { scene, tween, after, sparks, ring, shine, pillar, glowing, add, drop, calm });
  let rite = -1; // whose seals are being watched: they stay in sight until the camera goes back
  const card0 = (p) => behind[p].find((o) => o?.sealed)?.at ?? spot(p, 2, true);
  // The seals: 'rise' from their card, 'light' one, one goes 'out', all 'shatter', or they 'win'. close: the camera comes to them.
  async function seal(what, p, now, close) {
    const left = watch();
    if (close && !calm) { const tall = W < H, c = frame([...seals.spots.filter((v, i) => i % 2 === p), V(-4.1, 0, 0), V(4.1, 0, 0), V(0, 3.9, 0), V(0, 0, 1)], p ? 0.2 : -0.2, 0.36, [H * 0.1, W * (tall ? 0.03 : 0.12), H * 0.24, W * (tall ? 0.03 : 0.12)]); clear([], c, [seals.spots.filter((v, i) => i % 2 === p)]); mode = 'close'; rite = p; go(c, 3.4); await pause(what === 'win' ? 0.2 : 0.35); if (left()) return; }
    const wall = field[p].filter((s) => s?.m && s.pos === 'def'), from = wall.length ? wall[Math.floor(wall.length / 2)].at : null;
    await (what === 'rise' ? seals.rise(p, card0(p)) : what === 'light' ? seals.light(p, now, from) : what === 'out' ? seals.out(p, now) : what === 'shatter' ? seals.shatter(p) : seals.win(p));
    if (left()) return; if (what === 'win') cam.shake = 0.3; await pause(0.25); if (close && !left()) home();
  }

  // Whoever stands before the scene fades away: all who are nearer to the camera than it and in the picture, and all who cover a part of it. scene: the points of each one who plays in it, way: where somebody comes from.
  function clear(keep, c, scene, way = []) {
    actors = keep.filter((s) => s?.m);
    const show = [...scene, ...way].map((q) => span(c, q)), near = Math.min(...show.slice(0, scene.length).map((o) => o[4])) - 0.4;
    for (const s of field.flat()) if (s?.m) {
      const o = span(c, block(s.m)), seen = o[4] > 0.1 && o[0] < 1 && o[2] > -1 && o[1] < 1 && o[3] > -1, over = show.some((a) => o[4] < a[4] && Math.min(a[2], o[2]) - Math.max(a[0], o[0]) > 0.02 && Math.min(a[3], o[3]) - Math.max(a[1], o[1]) > 0.02);
      s.away = !keep.includes(s) && (o[4] <= 0.1 || (seen && (over || o[4] < near)));
    }
  }

  // The end: the winner's strongest monster shows itself once more, and the camera stays with it.
  async function triumph(p, z) {
    const s = field[p][z], left = watch(); if (!s?.m || calm) return false; hold++;
    const m = s.m, r = Math.max(m.wide * 0.5, 1), at = [V(s.at.x - r, 0, s.at.z), V(s.at.x + r, 0, s.at.z), V(s.at.x, m.tall * 1.12, s.at.z)], turn = m.face + (s.at.x > 0.1 ? -0.42 : 0.42) * (p ? 1 : -1), c = sight(at, [turn, m.face, 2 * m.face - turn, turn + 0.3, turn - 0.3, m.face + 0.8, m.face - 0.8], [0.16, 0.3],  [H * 0.05, W * 0.12, H * 0.42, W * 0.12]); mode = 'close'; lit = [s.at]; actors = [s]; for (const o of field.flat()) if (o?.m && o !== s) o.away = true; go(c, 2.6); await pause(0.45); if (left()) return true;
    play(m, m.clips.summon ? 'summon' : 'attack', 0.2); vfx.arrive(m); ring(s.at, m.glow, m.wide); shine(V(s.at.x, 1.5, s.at.z), m.glow, 20, 1.2); cam.shake = 0.12;
    const time = Math.max(m.clips.summon?.getClip().duration ?? 0, 1.5); after(time - 0.3, () => { if (!left() && !s.gone) play(m, 'idle', 0.45); });
    await pause(1.5); return true;
  }

  // Spells happen on the table. p: whom they meet, z: which zone, or none for all. Returns when they land.
  const line = (p, k = 0) => [V(-5.4, 0.2, (p ? -1 : 1) * (BACK + k)), V(5.4, 0.2, (p ? -1 : 1) * (BACK + k))];
  // The camera leans towards the place where a spell works, and back again.
  function lean(at, k = 0.36) { if (mode !== 'board') return () => {}; const n = ++leaning; go({ pos: seat.pos.clone().lerp(at, k), look: seat.look.clone().lerp(at, 0.75) }, 4.2); return () => { if (n === leaning && mode === 'board') go(seat, 2.6); }; }
  let leaning = 0;
  // Strength climbs a monster (or leaves it): hoops of light run along the body, and at the end it shines.
  function hoops(s, color, up = true, k = 1) {
    const m = s.m, r = clamp(m.wide * 0.34, 0.6, 1.25), h = m.tall;
    for (let i = 0; i < 4; i++) after(i * 0.13, () => { if (s.gone) return; const o = add(new THREE.Mesh(new THREE.TorusGeometry(1, 0.011, 6, 72).rotateX(Math.PI / 2), glowing(color, 1.5 * k))); tween(0.62, (t) => { const y = up ? t : 1 - t; o.position.copy(m.root.position).setY(0.05 + h * 1.05 * y); o.scale.setScalar(r * (1.08 - 0.5 * y * y)); o.material.opacity = Math.sin(Math.PI * Math.min(1, t * 1.05)); }).then(() => drop(o)); });
    if (up) after(0.5, () => { if (s.gone) return; tween(0.5, (t) => { m.u.uFlash.value = 0.05 * k * Math.sin(Math.PI * t); }).then(() => { m.u.uFlash.value = 0; }); sparks(m.root.position, h, color, Math.round(20 * k), 0.7); shine(m.root.position.clone().setY(h * 0.7), color, 26 * k, 0.6); });
  }
  const low = (p, z) => (z === 5 ? (W > H ? home0(p, 'ground') : V(0, 0, (p ? -1 : 1) * BACK)) : spot(p, z ?? 2, true)); // a card behind the monsters, or the ground card
  async function cast(what, p, z) {
    if (calm) return;
    const row = (k) => V(0, 0.8, (p ? -1 : 1) * k), back = lean(what === 'needle' ? low(p, z) : z !== undefined && field[p][z] ? field[p][z].at.clone().setY(1) : row(what === 'arm' || what === 'sap' || what === 'hush' ? 2 : BACK));
    try { await deed(what, p, z); } finally { after(what === 'arm' ? 0.45 : 0.3, back); }
  }
  async function deed(what, p, z) {
    const s = z === undefined ? null : field[p][z], at = s?.at ?? spot(p, z ?? 2), m = s?.m, h = m ? Math.min(m.tall * 0.5, 1.6) : 0.4, goal = at.clone().setY(h), left = watch(), side = p ? -1 : 1;
    if (what === 'star') { vfx.comet(V(at.x + 5.5, 10.5, at.z - 4), goal, 0.6, 1.25); await pause(0.58); if (left()) return; vfx.burst('fire', goal, 1.3, 1.5); sparks(goal, 1, '#ffb05a', 40, 1.3); ring(at, '#ff8a3c', 3); shine(goal, '#ff7a2a', 44, 0.6); cam.shake = 0.3; slow = 0.06; await pause(0.12); }
    if (what === 'cinders') { // a rain of fire upon the player: it breaks on the pane before his seat
      const end = V(0, 0, side * (BACK + 0.4)), dir = V(0, 0, side), hot = '#ff8a3c'; guard(end, dir, hot, 0.95);
      for (let i = 0; i < 6; i++) { const e = V((i * 2.2 % 6 - 2.5) * 0.62, 0.7 + (i * 1.7 % 3) * 0.5, end.z), t = 0.46, w = i * 0.085; vfx.comet(e.clone().add(V(2.5, 8, -side * 3)), e, t, 0.95, 'fire', w); after(t + w, () => { if (!left()) { vfx.burst('fire', e, 0.8, 0.5); ring(e.clone().setY(0), hot, 1.5); cam.shake = Math.max(cam.shake, 0.08); } }); }
      await pause(0.9); if (left()) return; shatter(end, dir, hot, 26, 0.8); shine(end.clone().setY(1.5), hot, 40, 0.6); cam.shake = 0.22;
    }
    if (what === 'arm' || what === 'sap') { const up = what === 'arm', on = z === undefined ? field[p].filter((f) => f?.m && !f.hidden) : [s].filter((f) => f?.m); if (!on.length) return; if (up && z !== undefined) { vfx.comet(at.clone().setY(9), goal, 0.34, 0.8, 'light'); await pause(0.34); if (left()) return; vfx.burst('light', goal, 0.9, 0.7); } for (const f of on) { ring(f.at, up ? '#ffd36b' : '#8f5cff', 1.8); hoops(f, up ? '#ffd36b' : '#9a6cff', up, z === undefined ? 0.7 : 1); if (!up) vfx.burst('dark', f.at.clone().setY(0.3), 0.7, 0.4); } await pause(z === undefined ? 0.5 : 0.75); }
    if (what === 'storm') { const [a, b] = line(p); vfx.storm(p ? b : a, p ? a : b, 0.75); await pause(0.6); }
    if (what === 'needle') { // one thin bolt, straight down into one card
      const o = low(p, z), top = V(o.x + 0.6, 11, o.z - 0.8), c = '#a9d8ff'; ring(o, c, 0.7); await pause(0.18); if (left()) return; for (let i = 0; i < 2; i++) vfx.arc(top, o.clone().setY(0.1), 'bolt'); vfx.burst('bolt', o.clone().setY(0.3), 0.7, 1.1); sparks(o, 0.5, c, 26, 1); ring(o, c, 1.7); shine(o.clone().setY(1.2), c, 40, 0.4); cam.shake = 0.2; slow = 0.04; await pause(0.16);
    }
    if (what === 'bloom') { const [a, b] = line(p, 0.9); vfx.bloom(a, b, 0.9); shine(V(0, 2, side * BACK), '#ffe2a0', 14, 0.9); await pause(0.45); }
    if (what === 'mirror') { vfx.arc(V(at.x * 0.4, 1.2, -side * BACK), goal, 'bolt'); await pause(0.16); if (left()) return; shatter(at, V(0, 0, side), '#c9b8ff', 22, 0.8); vfx.burst('light', goal, 1, 0.8); ring(at, '#c9b8ff', 2.4); shine(goal, '#c9b8ff', 34, 0.45); cam.shake = 0.2; await pause(0.1); }
    if (what === 'maw') { vfx.burst('dark', at.clone().setY(0.2), 1.3, 1.3); ring(at, '#8f3cff', 2.2); after(0.12, () => ring(at, '#8f3cff', 1.3)); shine(goal, '#7a2bff', 22, 0.6); cam.shake = 0.14; await pause(0.35); }
    if (what === 'hush') { for (const f of z === undefined ? field[p] : [s]) if (f?.m) { ring(f.at, '#8f7cff', 1.6); vfx.burst('dark', f.at.clone().setY(0.3), 0.8, 0.4); } await pause(0.35); }
  }

  // Two of a side become one. The camera comes to them; both rise, circle each other faster and closer, turn to light and meet; the light falls where the new one will stand.
  async function fuse(p, two, z, gone, close = true) {
    if (calm) return gone(); const left = watch(), on_ = spot(p, z), S2 = two.map((q) => field[p][q]).filter((s) => s?.m), mid = V(clamp((spot(p, two[0]).x + spot(p, two[1]).x) / 2, -PITCH, PITCH), 0, on_.z), high = 2.6, gold = '#ffd36b'; hold++;
    if (close) { const r = W < H ? 2.6 : 3.4, see = [V(mid.x - r, 0, mid.z), V(mid.x + r, 0, mid.z), V(mid.x, W < H ? 5.6 : 6.4, mid.z), V(mid.x, 0, mid.z + 1.6)], c = sight(see, (p ? [0.35, -0.35, 0, 0.7, -0.7] : [-0.35, 0.35, 0, -0.7, 0.7]), [0.26, 0.4], [H * 0.08, W * 0.1, H * 0.2, W * 0.1]); mode = 'close'; lit = [mid]; clear(S2, c, [see]); go(c, 5.5); await pause(0.45); if (left()) return gone(); }
    for (const [i, s] of S2.entries()) { // the figures themselves leave the ground
      const from = s.m.root.position.clone(), a0 = Math.atan2(from.z - mid.z, from.x - mid.x) || (i ? 0 : Math.PI), r0 = Math.max(from.distanceTo(mid), 1.2), h = Math.min(s.m.tall * 0.5, 1.6); s.m.turn = undefined;
      ring(from, gold, 2.2); vfx.bloom(from.clone().add(V(-0.8, 0, 0)), from.clone().add(V(0.8, 0, 0)), 0.8); shine(from.clone().setY(1.5), gold, 16, 1.2);
      tween(1.25, (t) => { if (s.gone) return; const e = mild(t), a = a0 + e * e * Math.PI * 2.2, q = r0 * (1 - e * 0.72); s.m.root.position.set(mid.x + Math.cos(a) * q, e * (high - h) + 0.2 * Math.sin(t * 9) * (1 - t), mid.z + Math.sin(a) * q * 0.7); s.m.root.rotation.y += 0.04 + e * 0.16; s.m.root.scale.setScalar(1 - 0.4 * smooth(t, 0.55, 1)); s.m.u.uFlash.value = smooth(t, 0.35, 1) * 0.9; });
      for (let q = 0; q < 5; q++) after(0.3 + q * 0.18, () => { if (!left() && !s.gone) sparks(s.m.root.position.clone().setY(s.m.root.position.y + h), 0.7, gold, 8, 0.5); });
    }
    await pause(S2.length ? 1.2 : 0.3); if (left()) return gone(); const top = mid.clone().setY(high); gone();
    vfx.burst('light', top, 2, 2.2); shine(top, '#ffe9b0', 80, 0.7); cam.shake = 0.18; slow = 0.1; for (const [t, w] of [[0, 3], [0.08, 2]]) after(t, () => ring(top.clone(), gold, w)); await pause(0.34); if (left()) return;
    vfx.comet(top, on_.clone().setY(0.2), 0.32, 1.7, 'light'); await pause(0.33); if (left()) return;
    vfx.burst('light', on_.clone().setY(0.5), 1.7, 2.2); for (const [t, w] of [[0, 3.6], [0.1, 2.4], [0.2, 1.3]]) after(t, () => ring(on_, gold, w)); vfx.bloom(on_.clone().add(V(-1.2, 0, 0)), on_.clone().add(V(1.2, 0, 0)), 0.7); cam.shake = 0.34; slow = 0.06; await pause(0.25);
  }

  // The camera of an entrance: before the monster, a little to its side.
  function hero(s, m = s.m) {
    const o = (s.at.x > 0.1 ? -0.5 : 0.45) * (s.p ? 1 : -1), side = W < H ? 0.06 : 0.13;
    return sight(stage(m), [o, -o, o * 0.4, -o * 0.4, o * 2, o * -2, o * 3, 0].map((y) => m.face + y), [0.33, 0.48], [H * 0.2, W * side, H * 0.26, W * side], { see: block(m) });
  }
  // Show one monster as it arrives. Returns when the camera may go back.
  async function present(p, z, long = true, onRise) { // onRise: the monster stands there now
    const s = field[p][z], left = watch(); if (!s) return; hold++;
    await Promise.race([s.body, new Promise((ok) => setTimeout(ok, long ? 8000 : 1500))]); // a slow connection never stops the duel
    if (!s.m || left()) return;
    if (s.up) await Promise.race([s.up, pause(0.9)]); if (left()) return; onRise?.();
    const time = Math.max(s.m.clips.summon?.getClip().duration ?? 0, 1.5);
    if (long && !calm) { const c = hero(s); mode = 'close'; lit = [s.at]; clear([s], c, [block(s.m)]); go(c, 4); s.m.mixer.setTime(0); play(s.m, s.m.clips.summon ? 'summon' : 'idle', 0); }
    await pause(long ? time + 0.35 : Math.min(time, 0.9));
    if (long && !left()) home();
  }

  // Thrown back by a blow: off its feet, leaning over, slower than the world around it.
  function hurl(m, dir, far) {
    const from = m.root.position.clone(), ahead = V().subVectors(m.heart(), from).setY(0).length(), lean = -0.75 / (1 + ahead), light = { small: 1.25, medium: 1, ace: 0.6 }[m.rank]; m.mixer.timeScale = 0.25;
    tween(0.8, (x) => { const e = 1 - (1 - x) ** 2.4; m.root.position.copy(from).addScaledVector(dir, far * light * e).setY(from.y + Math.sin(Math.min(1, x * 1.25) * Math.PI) * 0.55 * light); m.root.rotation.x = lean * Math.min(1, x * 2.2); });
  }
  // The way home shows the weight: the small ones spring, the middle ones step back, the great ones walk and the table feels it.
  function walk(m, from, to) {
    const near = from.distanceTo(to) < 0.6, [time, hop, steps] = { small: [0.42, 0.55, 1], medium: [0.55, 0.26, 1], ace: [0.95, 0.13, 2] }[m.rank]; let n = 0;
    return tween(near ? 0.45 : time, (x) => { const e = x * x * (3 - 2 * x); m.root.position.lerpVectors(from, to, e).setY(near ? 0 : Math.abs(Math.sin(x * Math.PI * steps)) * hop); if (steps > 1 && !near && !calm && Math.floor(x * steps) > n) { n++; cam.shake = Math.max(cam.shake, 0.045); } });
  }

  // One attack. a, b: [player, zone] or b = null for a blow at the rival. fall: who is destroyed. close: bring the camera down.
  // harm: how much life it costs; it decides how heavy the blow looks. linger: more blows of this side may follow, the camera waits for them.
  let hold = 0, flank = 0, waiting = false, cheer = 0; // cheer: how excited the stands are
  async function fight(a, b, { fall = [], close = true, harm = 0, linger = false, onAct, onHit, onFall } = {}) {
    hold++; waiting = false; const weight = Math.min(1, harm / 2800);
    const A = field[a[0]][a[1]], B = b && field[b[0]][b[1]], left = watch();
    await Promise.race([Promise.all([A?.body, B?.body]), new Promise((ok) => setTimeout(ok, 8000))]);
    if (left()) return; if (!A?.m) { onHit?.(); return; }
    if (B?.up) { await Promise.race([B.up.then(() => B.risen), pause(1.3)]); if (left()) return; } // just turned over: first it stands there whole
    const m = A.m, t = B?.m, info = m.card.clips.attack, melee = m.card.range === 'melee', k = m.k, speed = close ? 1 : 1.35;
    const end = B ? B.at.clone() : V(A.at.x * 0.4, 0, a[0] ? BACK + 1.6 : -BACK - 1.6), dir = V().subVectors(end, A.at).normalize();
    // The blow lands on the shield, not behind it, and the body stays outside: that is how far away it stops. Nobody steps back to strike.
    const L = m.card.look, shield = t ? (t.card.look?.guard ?? t.wide / t.k * 0.25) * t.k : 0, far = end.distanceTo(A.at);
    const blowAt = (melee ? m.card.reach ?? 3.2 : 6) * k, inside = L && melee ? (L.body + L.deep * 0.3) * k : 0, reach = Math.min(Math.max(blowAt + shield * 0.5, inside + shield * 0.8), far), stand = end.clone().addScaledVector(dir, -reach), face = Math.atan2(dir.x, dir.z);
    const def = t?.m?.clips?.defend ?? t?.clips.defend, G = t?.card.clips.defend, wait = def ? Math.max(0, (G.guard[0] + G.guard[1]) / 2 - info.hit) : 0, late = def ? Math.max(0, info.hit - (G.guard[0] + G.guard[1]) / 2) : 0;
    if (close && !calm) {
      const tall = W < H, two = [block(m, stand), t ? block(t) : [end, end.clone().setY(2)]], pts = [...box(m, stand), stand.clone().setY(m.tall * (melee ? 1.45 : 1.15)), ...box(m, A.at.clone().lerp(stand, melee ? (tall ? 0.45 : 0.12) : 0.3)), ...(t ? box(t) : two[1])], side = flank && mode === 'close' ? flank : A.at.x + end.x > 0 ? -1 : 1; flank = side;
      // Wide: from the side. Upright: along the attack, over the shoulder of whoever is on your side of the table.
      const turn = side * 1.05, line = Math.atan2(dir.x * Math.sign(dir.z), Math.abs(dir.z)), off = [0.45, 0.3, 0.6, 0.15, 0.8].flatMap((x) => [line + x * side, line - x * side]).filter((x) => Math.abs(x) < 1.35);
      const c = sight(pts, tall ? off : [1, 0.75, -1, 0.5, -0.75, -0.5, 0.25, -0.25].map((x) => x * turn), tall ? [0.5, 0.64, 0.4] : m.rank === 'ace' ? [0.27, 0.36, 0.5] : [0.36, 0.5, 0.64], [H * 0.23, W * (tall ? 0.06 : 0.16), H * 0.23, W * (tall ? 0.06 : 0.16)], { see: [...two.flat(), ...block(m)], pair: two });
      mode = 'close'; lit = [stand, end]; clear([A, B], c, two, [block(m)]); go(c, 3.4); await pause(0.35); if (left()) return;
    }
    m.mixer.timeScale = speed; if (t) t.mixer.timeScale = speed;
    { const keep = 0.9 * k, ratio = Math.min(blowAt > reach - shield * 0.5 + 0.05 ? (reach - shield * 0.5 - keep) / (blowAt - keep) : 1, inside > reach - shield * 0.8 + 0.05 ? (reach - shield * 0.8 - keep) / (inside - keep) : 1); if (ratio < 1) m.bend = { dir, keep, ratio: Math.max(0.2, ratio) }; }
    const goal = end.clone().addScaledVector(dir, t ? -Math.max(t.wide * 0.18, shield * 0.6) : 0).setY(t ? Math.min(t.tall * 0.45, 1.7) : 1.4);
    // The defend move plays on every attack, whatever the position.
    if (def) { t.turn = Math.atan2(-dir.x, -dir.z); after(late / speed, () => play(t, 'defend', 0.12)); }
    await pause(wait / speed); if (left()) return;
    play(m, 'attack', 0.12); m.turn = face; onAct?.(info.hit / speed);
    if (!calm) { const h = info.hit / speed, go = Math.min(h * 0.45, 0.4); vfx.charge(m, h * 0.8); if (!melee) after(h - go, () => vfx.fly(m, m.root.position.clone().addScaledVector(dir, m.wide * 0.35).setY(m.tall * 0.55), goal, go)); }
    const hit = info.hit / speed, from = A.at.clone(), run = Math.min(hit * 0.62, 0.5);
    const lunge = after(melee ? hit - run : 0, () => tween(melee ? run * 0.92 : Math.min(hit * 0.7, 0.6), (x) => { const e = x * x * (3 - 2 * x); m.root.position.lerpVectors(from, stand, e).setY(melee ? Math.sin(x * Math.PI) * 0.35 : 0); }));
    if (!t && !calm) after(Math.max(0, hit - 0.35), () => { if (!left()) guard(end, dir, panes[1 - a[0]] ?? m.glow, 0.36); });
    await pause(hit); await lunge; if (left()) return;
    const at = goal, lost = fall.includes('b');
    sparks(at, 0.6, m.glow, lost || !t ? 40 : 24, 1 + weight * 0.5); if (!calm) vfx.strike(m, at, dir, (lost || !t ? 1.3 : 0.9) + weight * 0.7); ring(end, m.glow, 2.2 + weight * 1.4); shine(at, m.glow, 26 + weight * 26, 0.45);
    if (!t && !calm) { shatter(end, dir, panes[1 - a[0]] ?? m.glow, Math.round(14 + weight * 28), 0.6 + weight * 0.6); wave(end, dir, m.glow, weight); after(0.12, () => { if (!left()) wave(end, dir, m.glow, weight * 0.6); }); }
    cheer = lost || !t ? 1 : 0.6;
    if (!calm) { cam.shake = Math.max(lost || !t ? 0.16 : 0.1, 0.1 + weight * 0.38); slow = 0.04 + weight * 0.11 + (m.rank === 'ace' ? 0.04 : 0); }
    // Three endings: the shield holds, the shield breaks and its owner is thrown back, or the blow comes back and throws the attacker home.
    const beaten = fall.includes('a');
    if (t) { t.u.uFlash.value = 0.1; tween(0.1, (x) => { t.u.uFlash.value = 0.1 * (1 - x); }); if (!lost) tween(0.55, (x) => { t.root.position.copy(B.at).addScaledVector(dir, 0.28 * Math.sin(Math.min(1, x * 1.6) * Math.PI / 2) * (1 - x)); }); }
    if (lost && !calm) { shatter(at.clone().setY(0), dir, t.glow, 30, 0.9); shatter(at.clone().setY(0.4), dir, '#ffffff', 10, 1.2); }
    if (lost) { tween(0.2, (x) => { t.shed = x; }); hurl(t, dir, 1.9); }
    if (t && beaten) after(0.12, () => { if (left() || A.gone) return; const back = dir.clone().negate(), goal = m.heart(), gap = goal.distanceTo(at) > 3; if (gap && !calm) vfx.fly(t, at, goal, 0.16); after(gap ? 0.16 : 0, () => { if (left() || A.gone) return; if (!calm) { vfx.strike(t, m.heart(), back, 0.9); wave(at, back, t.glow, 0.5); cam.shake = 0.2; slow = 0.05; } hurl(m, back, 2.2); }); });
    onHit?.();
    await pause(beaten && t ? 0.42 : 0.24); if (left()) return;
    if (lost && B) { field[b[0]][b[1]] = null; leave(B); onFall?.('b'); }
    if (beaten) { field[a[0]][a[1]] = null; leave(A); onFall?.('a'); }
    else {
      after(Math.max(info.seconds / speed - hit - 0.5, 0.1), () => { if (A.gone) return; const s = m.root.position.clone(); m.bend = null; play(m, 'idle', 0.45); m.turn = m.face; walk(m, s, A.at).then(() => { m.mixer.timeScale = 1; }); });
    }
    if (t && !lost) after(Math.max(((G?.seconds ?? 1) - (G ? (G.guard[0] + G.guard[1]) / 2 : 0)) / speed - 0.3, 0.2), () => { if (B.gone) return; t.mixer.timeScale = 1; play(t, 'idle', 0.45); t.turn = t.face; t.root.position.copy(B.at); });
    await pause(close ? (lost ? 0.85 : 0.6) : 0.25); if (left()) return;
    if (close && linger) { const mine = hold; waiting = true; after(1.3, () => { if (mine === hold && mode === 'close' && !left()) home(); }); } else if (close) home();
    await pause(linger ? 0.1 : close ? 0.45 : 0.2);
  }

  // ---- the loop
  const FAR = 330; // dots of the picture that a monster is high
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(), E = new THREE.Euler();
  function step(dt) {
    if (slow > 0) { slow -= dt; dt *= 0.12; }
    clock += dt;
    for (let i = 0; i < jobs.length; i++) { const j = jobs[i], t = j.time <= 0 ? 1 : Math.min((clock - j.from) / j.time, 1); j.f(t); if (t >= 1) { jobs.splice(i--, 1); j.ok(); } }
    for (const m of [...field.flat().map((s) => s?.m), ...going]) if (m) {
      m.mixer.update(dt);
      if (m.turn !== undefined) { // turning starts and ends softly
        let x = (m.root.rotation.y - m.turn) % (2 * Math.PI); if (x > Math.PI) x -= 2 * Math.PI; if (x < -Math.PI) x += 2 * Math.PI; const w = 17, v = (m.spin ?? 0) + w * x, e = Math.exp(-w * dt), to = (x + v * dt) * e; m.spin = ((m.spin ?? 0) - w * v * dt) * e; m.root.rotation.y += to - x;
      }
      if (!calm) { m.lull = clamp((m.lull ?? 0) + (m.now === m.clips.idle ? dt : -dt * 4), 0, 1); const b = Math.sin(clock * 1.75 + m.root.id) * 0.013 * m.lull; m.root.scale.set(1 - b * 0.5, 1 + b, 1 - b * 0.5); } // breathing that can be seen from the table
    }
    for (const s of field.flat()) if (s?.m) { const f = s.m.u.uFade; f.value = clamp(f.value + (s.away ? 1 : -1) * (calm ? 9 : dt / 0.38), 0, 1); s.m.root.visible = !!s.ready && f.value < 1; }
    chips.forEach((c, i) => { c.life -= dt; c.v.y -= 12 * dt; c.p.addScaledVector(c.v, dt); if (c.p.y < 0.05 && c.life > 0) { c.p.y = 0.05; c.v.y *= -0.35; } M.compose(c.p, Q.setFromEuler(E.set(clock * 7 + i, clock * 5, i)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 3) : 0)); bits.setMatrixAt(i, M); });
    bits.instanceMatrix.needsUpdate = true;
    if (splinters.some((c) => c.life > -0.2)) { splinters.forEach((c, i) => { c.life -= dt; c.v.y -= 9 * dt; c.p.addScaledVector(c.v, dt); c.r.addScaledVector(c.w, dt); M.compose(c.p, Q.setFromEuler(E.set(c.r.x, c.r.y, c.r.z)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 3) : 0)); glass.setMatrixAt(i, M); }); glass.instanceMatrix.needsUpdate = true; }
    if (dust) dust.material.uniforms.t.value = clock;
    cheer *= Math.exp(-1.1 * dt); if (ground && !calm) ground.live(clock, dt, cheer);
    time.value = clock;
    if (!calm) for (const s of field.flat()) if (s?.m && !s.hidden) { // stronger while it arrives or strikes
      const m = s.m, busy = m.now === m.clips.attack || m.now === m.clips.summon, fine = /DARK|LIGHT/.test(m.card.attribute), calmly = { small: 0.12, medium: 0.16, ace: 0.28 }[m.rank] * (fine ? 0.5 : 1); m.u.uPower.value += ((busy ? (fine ? 0.75 : 1.2) : calmly) - m.u.uPower.value) * (1 - Math.exp(-6 * dt));
      if (m.root.visible && !s.away) vfx.aura(m, dt, m.u.uPower.value);
    }
    for (const { extra: x } of piles) if (x) { const a = x.ready ? 0.75 + 0.25 * Math.sin(clock * 3.2) : 0; x.o.halo.opacity += (a - x.o.halo.opacity) * Math.min(1, dt * 5); x.o.gold.opacity = 0.75 + 0.25 * a; x.top.shine(0.35 * x.o.halo.opacity); }
    panes.visible = mode !== 'show'; if (mode === 'show' && view) sway();
    if (small) for (const s of field.flat()) if (s?.m) for (const l of s.m.lines) l.visible = mode !== 'board'; // on phones only where it can be seen
    const f = calm ? 1 : 1 - Math.exp(-want.quick * dt); cam.pos.lerp(want.pos, f); cam.look.lerp(want.look, f); cam.shake *= Math.exp(-7 * dt);
    const drift = calm ? 0 : mode === 'board' ? 0.12 : 0.05;
    camera.position.copy(cam.pos).add(S.set(Math.sin(clock * 0.3) * drift + Math.sin(clock * 71) * cam.shake, Math.cos(clock * 93) * cam.shake, 0)); camera.lookAt(cam.look); camera.updateMatrixWorld(); lamp.position.copy(camera.position).add(S.set(-6, 9, 0)); lamp.target.position.copy(cam.look); lamp.target.updateMatrixWorld();
    // Small in the picture: the far body does. A little play between the two, so that nothing flickers.
    const dots = renderer.getPixelRatio() * H / (2 * Math.tan(camera.fov * Math.PI / 360)); for (const m of [...field.flat().map((s) => s?.m), ...going]) if (m) { const high = Math.max(m.tall, m.wide * 0.7) * dots / camera.position.distanceTo(m.root.position); m.which.far = high < (m.which.far ? 1.1 : 1) * (spare ? 1.6 : 1) * FAR; }
    part(dt); vfx.step(dt, camera); seals.step(clock, mode === 'close', camera.position, dt, rite); aimSun();
    canvas.style.opacity = 1 - veil;
  }
  let under = null, drawn = 0; // whether a page covers the scene: then six pictures a second are enough
  let on = false, last = 0, tick = null, late = 0, seen = 0, spare = 0, shot = 0, hurry = false;
  let calmed = 0, patience = 10, climbed = -99;
  // The steps, least visible first: coarser bodies a little nearer, no soft glow; no specks; shadows every other picture; then sharpness, at last without smoothed edges.
  function thrift(n) { spare = n; bloom.enabled = n < 1; const k = n > 4 ? (small ? 0 : 2) : small ? 2 : 4, b = composer.renderTarget1; if (b.samples !== k) { b.samples = k; b.dispose(); } if (dust) dust.visible = n < 2; renderer.shadowMap.autoUpdate = n < 3; const s = [1, 1, 1, 1, 0.82, 0.7, 0.6][n]; if (s !== sharp) { sharp = s; resize(); } }
  // Close to a monster the shadows are drawn for it alone: four times as fine at the same cost.
  let lit = null, near = null;
  function aimSun() {
    if (near === lit) return; near = lit; const c = sun.shadow.camera, at = lit ? lit.reduce((a, b) => a.add(b), V()).divideScalar(lit.length) : V(), r = lit ? Math.max(4.5, lit[0].distanceTo(lit.at(-1)) / 2 + 3.6) : 0;
    sun.position.sub(sun.target.position).add(at); sun.target.position.copy(at); sun.target.updateMatrixWorld(); Object.assign(c, lit ? { left: -r, right: r, top: r, bottom: -r } : { left: -13, right: 13, top: 12, bottom: -12 }); c.updateProjectionMatrix();
  }
  function loop(t) {
    if (!on) return;
    requestAnimationFrame(loop); if (small && t - last < 10.5) return; // sixty pictures a second are enough for a phone, also on a faster screen
    const real = (t - last) / 1000; last = t;
    for (let r = Math.min(real, 0.25) * speed; r > 1e-4; r -= 0.05) step(Math.min(r, 0.05)); // a slow device drops pictures, but the show keeps its pace
    // A slow device gives up what surrounds the monsters first (soft glow, drifting specks, a new shadow for every picture), and only then sharpness.
    // What a monster in preparation costs does not count. After ten calm seconds a step comes back; if that was too much, the next try waits twice as long.
    if (auto && document.visibilityState === 'visible' && real < 0.5 && !odd) { late += real; if (++seen === 45) {
      const mean = late / seen; seen = late = 0; if (mean > 0.027) { calmed = 0; if (spare < 6) { if (clock - climbed < 8) patience = Math.min(160, patience * 2); thrift(spare + 1); } }
      else if (mean < 0.0195) { calmed += mean * 45; if (calmed > patience && spare > 0) { calmed = 0; climbed = clock; thrift(spare - 1); } } else calmed = 0;
    } } odd = false;
    if (renderer.shadowMap.autoUpdate === false) renderer.shadowMap.needsUpdate = ++shot % 2 === 0;
    if (!under?.() || t - drawn > 160) { drawn = t; composer.render(); } else odd = true; tick?.(); if (chores.length) work(real > 0.1);
  }
  const P = V();
  const project = (v) => { P.copy(v).project(camera); return [(P.x + 1) / 2 * W, (1 - P.y) / 2 * H]; };
  resize();
  return {
    sync, keep, setGround, fight, present, triumph, cast, fuse, seal, power, resize, home, reset, show, step,
    preload,
    // Where a zone is on the screen: [left, top, width, height].
    rect(p, z, behindRow = false) { const s = PILES.includes(z) ? home0(p, z) : spot(p, z, behindRow), w = CARD[0] / 2 + 0.25, h = CARD[1] / 2 + 0.1, q = [[-w, -h], [w, -h], [-w, h], [w, h]].map(([x, y]) => project(V(s.x + x, 0, s.z + y))), x = q.map((a) => a[0]), y = q.map((a) => a[1]); return [Math.min(...x), Math.min(...y), Math.max(...x) - Math.min(...x), Math.max(...y) - Math.min(...y)]; },
    head(p, z) { const s = field[p][z]; return s?.m ? project(V(s.at.x, s.m.tall, s.at.z)) : null; },
    get mode() { return mode; }, get waiting() { return waiting; }, get camera() { return camera; }, get field() { return field; }, get aim() { return want; }, get parted() { return { hole: hole.value, ajar: ajar.value }; }, set onframe(f) { tick = f; }, set under(f) { under = f; }, stands: (slug) => !!files.get(slug)?.done,
    run() { if (on) return; on = true; requestAnimationFrame((t) => { last = t; loop(t); }); }, stop() { on = false; },
    draw() { composer.render(); },
    async go(s, dt = 1 / 30) { for (let t = 0; t < s; t += dt) { step(dt); await null; await new Promise((ok) => setTimeout(ok)); } }, // for automated checks
    set speed(x) { speed = x; },
    quality(x) { auto = x === 'auto'; seen = late = 0; calmed = 0; patience = 10; thrift(x === 'low' ? 6 : 0); }, get spare() { return spare; },
    // Runs to the end of the scene that is being watched. A scene is a chain of steps, each begun by the one before: hence a breath in between.
    async skip() {
      if (hurry) return; hurry = true; const left = watch();
      for (let i = 0, more = 2; i < 80 && more && !left(); i++) { if (mode === 'board') more--; for (let q = 0; q < 4; q++) step(0.05); await new Promise((ok) => setTimeout(ok)); }
      hurry = false;
    },
  };
}

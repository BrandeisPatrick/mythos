// The battleground: one live 3D scene in which the cards lie, the monsters stand and every attack happens.
// The screen (table.js) tells it what is on the table; it draws, moves the camera and says where things are on the screen.
// Metres; x to the right, y up, z towards you. Monsters come from <slug>_web.glb, grounds from assets/grounds/<name>/.
import * as THREE from 'three';
import * as Skeletons from 'three/addons/utils/SkeletonUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { lens as liquid } from './lens.js';
import { BASE, GROUNDS, DECK } from '../viewer/look.js';
import { createCards, THICK } from './cards.js';
import { createGraves } from './graves.js';
import { createProps, DEEDS } from './props.js';
import { createTokens } from './tokens.js'; import { createRites } from './rites.js';
import { createVfx, element, tint, SURFACE } from './vfx.js';
import { quicken } from './life.js';
import { surface, surfaceKey, work, broad, UNFILM, loadDetail } from './surface.js';
import { TIERS, STEPS, LAST, plan, firstTier, trial, learn, createPilot } from './tier.js';
import { reader, grab, join, raw, tidy } from './read.js';
import { rig, move, dash } from './motion.js'; import { createStory } from './story.js'; import * as ACTS from './acts.js';

import { role, scaleOf } from './sizes.js'; export { role };
export const PITCH = 3, ROW = 3.1, BACK = 6.7, CARD = [1.9, 2.72]; // zone distance, monster row, spell row, card size
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const { lerp, clamp, smoothstep: smooth } = THREE.MathUtils;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, small = Math.min(innerWidth, innerHeight) < 600;
let T = plan('middle', small); // what this device can bear (tier.js), chosen in createWorld
const spot = (p, z, back = false) => V((p ? 2 - z : z - 2) * PITCH, 0, (back ? BACK : ROW) * (p ? -1 : 1)); // zones count from each player's left

// ------------------------------------------------------------ monsters
const pick = (boss) => reader((slope, w) => Math.min(w, (slope ? T.slope : T.skin)[boss])), loaders = [pick(0), pick(1)], loader = reader((_, w) => w), files = new Map(); // the pictures of a monster are opened in the size this tier needs
function file(card, soon) { // soon: nobody waits for it yet, pictures go first
  if (!files.has(card.slug)) {
    const stop = new AbortController(), gone = () => { if (stop.signal.aborted) throw new DOMException('no longer needed', 'AbortError'); }, dir = `${BASE}${card.slug}/`;
    let far = 0, p = null; p = grab(dir + card.web, { signal: stop.signal, priority: soon ? 'low' : 'auto', mark: card.mark, size: card.bytes, part: (x) => { far = x; if (p) p.part = x; } }).then((b) => { gone(); return open_(b, card); }).then((g) => { if (stop.signal.aborted) free(g); gone(); onceUp(g.scene); p.done = true; return g; }); p.part = far; // the first report may come at once
    Object.assign(p, { stop, card, from: dir + card.web }); files.set(card.slug, p); p.catch(() => { if (files.get(card.slug) === p) files.delete(card.slug); });
  }
  return files.get(card.slug);
}
async function open_(b, card) { const g = await loaders[card.level >= 7 ? 1 : 0].parseAsync(b, ''); await Promise.all([far(g), shrink(g, card)]); join(g, T.lean); broad(g.scene); return g; }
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
const pickBody = (o, u, far = 1) => { const l = o.geometry.userData.lists; if (!l) return; // far 2: the still lighter one of the ink (surface.js, broad)
  o.onBeforeRender = () => o.geometry.setDrawRange(...l[u.far ? far : 0]); o.onBeforeShadow = () => o.geometry.setDrawRange(...(l[2] ?? l[1]));
};
// The graphics card has forgotten everything, as phones do to a page in the background: the pictures are read once more, for the same bodies.
async function recall(slug, p) {
  const old = await p, g = await open_(await grab(p.from, { mark: p.card.mark }), p.card); const list = (x) => { const l = []; x.scene.traverse((o) => { for (const k of ['map', 'normalMap']) l.push(o.material?.[k]); }); return l; }, a = list(old), b = list(g);
  if (files.get(slug) !== p) return free(g); a.forEach((t, i) => { if (t && b[i] && t.source !== b[i].source) { t.source = b[i].source; t.needsUpdate = true; } }); onceUp(old.scene);
}
// Frees a monster's memory, or stops its download; it is loaded again when it is needed.
function free(g) { for (const image of pictures_(g.scene).keys()) image.close(); g.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.normalMap?.dispose(); } }); }
function forget(slug) { const p = files.get(slug); if (!p) return; files.delete(slug); if (!p.done) p.stop.abort(); p.then(free).catch(() => {}); }
// Phones get by with smaller pictures: twenty monsters must fit in their memory. Only for browsers that cannot open them smaller right away (read.js).
async function shrink(g, card) {
  const done = new Set();
  const boss = card.level >= 7; g.scene.traverse((o) => { for (const k of ['map', 'normalMap']) { const t = o.material?.[k]; if (t?.image) done.add([t, (k === 'map' ? T.skin : T.slope)[boss ? 1 : 0]]); } });
  const pics = new Map();
  for (const [t, w] of done) { const i = t.image; if (i.width <= w) continue; try { if (!pics.has(i)) pics.set(i, await createImageBitmap(i, { resizeWidth: w, resizeHeight: w, resizeQuality: 'high' })); t.image = pics.get(i); t.needsUpdate = true; } catch { return; } }
  for (const i of pics.keys()) i.close?.();
}
// Monsters come out of their card and go up in ash along a noisy edge: uGone runs from 0 (whole) to 1 (nothing).
const NOISE = `float h3(vec3 p){ p = fract(p * vec3(.1031,.1030,.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
// Drawn like an animated film: light falls in a clear step, not in a slow grey fade; shadows keep their colour; a bright edge towards the light (surface.js); a fine line of ink outside.
const tone = { uLit: { value: new THREE.Color('#fff') }, uDusk: { value: new THREE.Color('#ccd') }, uBack: { value: new THREE.Color('#fff') }, uEven: { value: 1 }, uWhite: { value: 0.75 } }; // light and shadow of the ground, set in setGround
const pixel = { value: new THREE.Vector2() }; // the width of the ink line, in clip space
function ink(o, u) {
  const src = o.material, painted = !!o.geometry.userData.paint, line = new THREE.SkinnedMesh(o.geometry, new THREE.MeshBasicMaterial({ map: src.map, vertexColors: src.vertexColors, side: THREE.BackSide, polygonOffsetFactor: 1.5, polygonOffsetUnits: 6 })); // set back for the far body: its fins and wings lie less exactly, and the ink would shine through; cloaks are kept exact (tools/web.mjs)
  line.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uPixel: pixel, uEven: tone.uEven });
    s.vertexShader = s.vertexShader.replace('void main() {', `varying vec3 vAt; uniform vec2 uPixel; uniform float uEdge; attribute vec4 aLine; ${painted ? 'attribute vec4 color;' : ''}\nvoid main() {`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = -aLine.xyz; // three turns the normals of a back side inwards: turned once more they point out').replace('#include <project_vertex>', `#include <project_vertex>
      vAt = (modelMatrix * vec4(transformed, 1.0)).xyz; float away = length(mvPosition.xyz); gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1. + (.05 + .006 * away) / away), 1.); // a little behind the surface: no line in small gaps, and a single sheet seen from its back keeps its colour
      vec2 out2 = (projectionMatrix * vec4(transformedNormal, 0.)).xy; float thick = clamp(sqrt(9. / away), .72, 1.15) * ${painted ? 'mix(.25, 1., smoothstep(.2, .6, color.r))' : '1.'}; // as wide on the screen near as far, only at the size of the table finer; it runs out in hollows
      gl_Position.xy += out2 / max(length(out2), .0001) * uPixel * thick * (1. + .8 * uEdge) * gl_Position.w * min(length(transformedNormal) * 40., 1.);`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt; uniform float uGone, uTall, uFade, uEdge, uDim; uniform vec3 uGlow;\n${NOISE}\n${UNFILM}\nvoid main() { ${THIN}
      if (uGone > 0. && uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`)
      .replace('#include <color_fragment>', TAME + '\ndiffuseColor.rgb = unfilm(rich(diffuseColor.rgb, 1.3) * vec3(.075, .045, .08) + vec3(.004, .0025, .008)); // the ink takes the colour of what it surrounds').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight * (1. - .5 * uDim), uGlow * 2.2 + .12, uEdge);\n#include <opaque_fragment>');
  };
  line.material.customProgramCacheKey = () => `ink${+painted}`;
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
      if (uGone > 0. && uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`);
  };
  m.customProgramCacheKey = () => 'shade'; return m;
}
// Whoever stands before the fighters fades away, point by point, and comes back the same way: uFade runs from 0 (there) to 1 (away).
const THINNED = 0.65, THIN = 'if (uFade > 0. && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) < uFade) discard;';
// At the edge of a paper-thin triangle the smoothed picture reads its colour from far outside it: one such point, a hundred times too bright, tinted the whole picture.
const TAME = '#include <color_fragment>\ndiffuseColor = clamp(diffuseColor, vec4(0.), vec4(vec3(1.8), 1.));';
// A mummy: linen wound round the whole body in two crossing layers, darker where a band ends, and a faint amber glow in the gaps. uWrap: 0 or 1.
const LINEN = `vec4 wound(vec3 q, float tall) { // rgb the linen, a the gap between two bands
  float k = 3.2 / clamp(tall, .9, 2.1), a = (q.y + .34 * sin(q.x * 1.9 + q.z * 1.3)) * k * 2., b = (q.y - .4 * sin(q.x * 1.3 - q.z * 2.1 + 1.)) * k * 2. + .37, upper = step(.42, h3(vec3(floor(a), 3., 7.))), t = mix(b, a, upper), f = fract(t);
  float gap = 1. - smoothstep(.12, .32, f) * smoothstep(1., .9, f), fold = .62 + .38 * smoothstep(.15, .85, f), old = h3(vec3(floor(t), upper, 1.));
  return vec4(mix(vec3(.36, .27, .16), vec3(.62, .52, .35), old * .65 + .35 * n3(q * 7.)) * fold * (.97 + .03 * sin(t * 60.)), gap); }`;
const BOUND = `if (uWrap > 0.) { vec4 linen = wound(vBody, uTall); diffuseColor.rgb = mix(diffuseColor.rgb, mix(linen.rgb, vec3(.05, .024, .01), linen.a * .92), uWrap * .94); }`;
// All elements in one program, chosen by a number: no monster needs a program of its own that would have to be made in the middle of a duel.
const ELEMENTS = Object.keys(SURFACE), ALIVE = `if (uPower > .004) { ${ELEMENTS.map((k, i) => `if (uEl == ${i}.) ${SURFACE[k]}`).join('\n else ')} }`;
const time = { value: 0 }; // the scene's clock, for the energy that runs over the bodies
const SHEET = { himmelhorn: 0.72 }; // whoever shines over a wide area shines less, or nothing of him could be seen
function dress(o, u, el, dark, slug) {
  const src = o.material, [kind] = src.name.split(':'), colors = !!o.geometry.attributes.color;
  if (kind === 'fx') {
    o.material = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    // Veils and light go up in ash with the body when it falls (uFell); while it comes out of its card they are there from the first moment, as its entrance is made of them.
    o.material.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt, vSide, vEye;\nvoid main() {').replace('#include <project_vertex>', `#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz; vEye = mvPosition.xyz;
#ifdef USE_SKINNING
vSide = transformedNormal;
#else
vSide = mvPosition.xyz;
#endif`);
      s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt, vSide, vEye; uniform float uFell, uTall, uFade, uWrap;\n${NOISE}\nvoid main() { ${THIN}
      if (uFell > 0. && uFell * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3) > 0.) discard;`).replace('#include <color_fragment>', TAME + '\nif (uWrap > 0.) { float g = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)); diffuseColor.rgb = vec3(1., .62, .24) * g * .8; diffuseColor.a *= .55; } diffuseColor.a *= smoothstep(.04, .88, abs(dot(normalize(vSide), normalize(vEye)))); // clouds and light run out softly at their rim');
    };
    o.material.customProgramCacheKey = () => 'fx';
    o.renderOrder = 5; return;
  }
  if (kind === 'glow') { o.material = new THREE.MeshBasicMaterial({ vertexColors: colors, map: src.map }); o.material.color.setScalar(SHEET[slug] ?? 1.7); }
  else {
    o.material = surface(kind, src, o.geometry, { sides: T.sides, plain: !T.tiles });
    if (src.map) src.map.anisotropy = T.sharpen;
    o.castShadow = o.receiveShadow = true; o.customDepthMaterial = dark;
  }
  // The element on the body itself: its pattern sticks to the skin (positions at rest, in metres).
  const live = !calm && T.live && kind !== 'glow' && kind !== 'face', q = o.skeleton?.boneInverses[0]?.elements, fit = { value: (q ? Math.hypot(q[0], q[1], q[2]) : 1) * u.uSize.value };
  o.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uFit: fit, uTime: time }); if (kind !== 'glow') work(s, o.material, tone);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt, vBody; uniform float uFit;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvBody = position * uFit; vAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vAt, vBody; uniform float uGone, uFlash, uTall, uTime, uPower, uFade, uDim, uInk, uEl, uWrap, uHit; uniform vec3 uGlow, uHue, uHitBy;\n${NOISE}\n${LINEN}\nvoid main() { ${THIN}
      float ash = -1.; if (uGone > 0.) { ash = uGone * 1.25 - (n3(vAt * 5.) * .6 + n3(vAt * 17.) * .25 + clamp(vAt.y / uTall, 0., 1.) * .3); if (ash > 0.) discard; }`)
      .replace('#include <color_fragment>', TAME + (kind === 'glow' || kind === 'face' ? '\nif (uWrap > 0.) diffuseColor.rgb = vec3(1., .55, .16) * max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b));' : `\n${BOUND}`)).replace('#include <opaque_fragment>', `
      ${kind === 'glow' ? '' : 'float rim = pow(1. - clamp(dot(normalize(vViewPosition), nonPerturbedNormal), 0., 1.), 3.); outgoingLight += uGlow * rim * .16; outgoingLight += uHitBy * smoothstep(.12, .7, rim) * uHit; // hit: a thin rim in the colour of the one who struck'}
      ${kind === 'glow' ? '' : `if (uWrap > 0.) { ${kind === 'face' ? '' : 'float bare = wound(vBody, uTall).a; outgoingLight *= 1. - .72 * bare; outgoingLight += vec3(1., .42, .08) * smoothstep(.8, 1., bare) * (.07 + .05 * sin(uTime * 1.7 + vBody.y * 2.));'} outgoingLight += vec3(1., .5, .14) * rim * .3; }`}
      ${live ? ALIVE.replace('uPower > .004', 'uPower > .004 && uWrap < .5') : ''}
      outgoingLight = mix(outgoingLight, vec3(1.6), uFlash); if (uDim > 0.) { float grey = dot(outgoingLight, vec3(.3, .59, .11)); outgoingLight = mix(outgoingLight, mix(vec3(grey), outgoingLight, .7) * .5, uDim); } // who only looks on stands in the half-dark
      ${kind === 'glow' ? '' : 'outgoingLight = mix(outgoingLight, uGlow * .015 + .004, uInk); // the moment of the blow: a dark shape before the light'}
      if (uGone > 0.) outgoingLight += uGlow * 2. * smoothstep(-.09, 0., ash);
      outgoingLight = clamp(outgoingLight, vec3(0.), vec3(7.)); // and the light on it likewise
      #include <opaque_fragment>`);
  };
  o.material.customProgramCacheKey = () => `m${kind === 'glow' ? 'glow' : surfaceKey(o.material)}${+live}`;
}
async function raise(card) {
  const gltf = await file(card), root = new THREE.Group(), body = Skeletons.clone(gltf.scene), k = scaleOf(card);
  const glow = new THREE.Color(card.accent ?? '#ffffff'), u = { uGone: { value: 1 }, uFade: { value: 0 }, uFell: { value: 0 }, uFlash: { value: 0 }, uHit: { value: 0 }, uHitBy: { value: new THREE.Color('#fff') }, uTall: { value: card.size[2] * k }, uEdge: { value: 0 }, uDim: { value: 0 }, uInk: { value: 0 }, uGlow: { value: glow }, uHue: { value: tint(element(card), glow) }, uPower: { value: 0 }, uSize: { value: k }, uEl: { value: ELEMENTS.indexOf(element(card)) }, uWrap: { value: 0 } }, el = element(card);
  const parts = [], lines = [], bones_ = new Map(), own = []; body.traverse((o) => { if (o.isMesh) parts.push(o); }); gltf.scene.traverse((o) => { if (o.isMesh) own.push(o); });
  parts.forEach((o, i) => { const s = own[i].skeleton; if (!s) return; if (bones_.has(s)) o.bind(bones_.get(s), o.bindMatrix); else bones_.set(s, o.skeleton); }); // the copy gives every part bones of its own: once is enough
  const dark = shade(u); const which = { far: false }, worn = gltf.worn; for (const o of parts) { o.frustumCulled = false; dress(o, u, el, dark, card.slug); pickBody(o, which); if (o.isSkinnedMesh && !/^(fx|glow)/.test(o.name) && o.material.isMeshStandardMaterial) { const l = ink(o, u); pickBody(l, which, 2); l.onBeforeRender = ((set) => () => { set?.(); l.material.polygonOffset = (which.far || gltf.lean) && !worn; })(l.onBeforeRender); lines.push(l); } }
  body.scale.setScalar(k); root.add(body);
  const mixer = new THREE.AnimationMixer(body), ward = gltf.ward ??= guarded(gltf, card), clips = Object.fromEntries([...gltf.animations, ...(ward ? [ward] : [])].map((c) => [c.name, mixer.clipAction(c)]));
  const m = { root, mixer, clips, card, lines, which, parts, dark, whole: false, k, u, glow, rank: role(card), tall: card.size[2] * k, wide: Math.max(card.size[0], card.size[1]) * k, bend: null };
  const limb = gltf.limbs ??= limbs(gltf.scene), bone = parts.find((o) => o.isSkinnedMesh)?.skeleton.bones[limb?.heart ?? 0] ?? root; bendable(m, parts, limb); root.rotation.order = 'YXZ'; if (!calm) m.motion = move(m, rig(gltf, card, body), body); // weight and life over the clips: motion.js
  m.heart = (now) => { if (now) bone.updateWorldMatrix(true, false); const at = V().setFromMatrixPosition(bone.matrixWorld), b = m.bend; if (b) { const x = at.dot(b.dir) - root.position.dot(b.dir) - b.keep; if (x > 0) at.addScaledVector(b.dir, x * (b.ratio - 1)); } return at; }; return m; // where its body really is, also in the middle of a leap; now: not as in the last picture but at this moment
}
// Whoever shoots stays where he is: his clip lands its blow six metres of the model ahead, here everything it sends out is drawn in along the line of fire,
// so that it ends at the enemy, or out to him if he stands farther off. m.bend = { dir, keep, ratio, slope }: what lies further ahead than `keep` metres comes nearer by `ratio`,
// and rises or sinks by slope(name of the bone) a metre, so that it meets him at the right height; what runs along the ground stays there.
// Which bones belong together: 0 the body, 1 an effect of its own (with the box of what hangs on it), 2 something else that flies, a falcon or a fist.
function limbs(scene) {
  let all = null; scene.traverse((o) => { if (o.isSkinnedMesh) (all ??= []).push(o); }); if (!all) return null;
  const { bones } = all[0].skeleton, boxes = bones.map(() => new THREE.Box3()), v = V();
  for (const o of all) { const at = o.geometry.attributes.position, si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight, I = raw(si), G = raw(sw); for (let i = 0; i < at.count; i++) { const w = i * G.step + G.from; let k = 0; for (let j = 1; j < 4; j++) if (G.array[w + j] > G.array[w + k]) k = j; boxes[I.array[i * I.step + I.from + k]].expandByPoint(v.fromBufferAttribute(at, i)); } }
  const top = bones.map((b) => { let x = b; while (x.parent?.isBone) x = x.parent; return bones.indexOf(x); }), root = bones.findIndex((b) => b.name === 'root'), many = (b) => { let n = 0; b.traverse(() => n++); return n; };
  const body = Math.max(0, bones.indexOf(bones.filter((b) => b.parent === bones[root] && !/^fx/.test(b.name)).sort((a, b) => many(b) - many(a))[0])); // the body is what most bones hang on, not the first in the file
  let core = bones[body] ?? bones[0]; for (let i = 0, all = many(core); i < 6; i++) { const next = core.children.find((b) => b.isBone && !/^fx/.test(b.name) && many(b) > all * 0.6); if (!next) break; core = next; } // where the weight of it is: the deepest bone that still carries most of the body (the one above may lie on the floor and stay behind)
  return { heart: Math.max(0, bones.indexOf(core)), bones: bones.map((b, i) => ({ kind: /^fx/.test(b.name) ? 1 : top[i] === root ? 0 : 2, by: top[i] === root ? body : top[i] })), boxes };
}
function bendable(m, parts, limb) {
  const c = V(), h = V(), sz = V(), mute = ACTS.mutes(m.card);
  for (const s of new Set(parts.filter((o) => o.isSkinnedMesh).map((o) => o.skeleton))) s.update = function () {
    THREE.Skeleton.prototype.update.call(this); const b = m.bend, q = m.shed ?? 0, H = m.hug, off = m.now === m.clips.attack && mute; if (!limb || !(b || q || H || off)) return;
    if (off) for (const i of (this.off_ ??= this.bones.flatMap((x, i) => (mute.test(x.name) ? [i] : [])))) for (let j = 0, e = this.boneMatrices; j < 12; j++) e[i * 16 + j] = 0; // what acts.js mutes shrinks to nothing
    if (q) for (let i = 0; i < this.bones.length; i++) if (limb.bones[i].kind === 1 && !limb.boxes[i].isEmpty()) { // a broken shield: every piece of light shrinks into its middle
      const e = this.boneMatrices, k = i * 16; limb.boxes[i].getCenter(c); for (let r = 0; r < 3; r++) e[k + 12 + r] += q * (e[k + r] * c.x + e[k + 4 + r] * c.y + e[k + 8 + r] * c.z); for (let j = 0; j < 12; j++) e[k + j] *= 1 - q;
    }
    // Whoever winds round his enemy (acts.js: grabs) fits him: what lies near the middle of the enemy is pushed out, or drawn in, to his real girth. m.hug = { at, r, more, k }
    if (H?.k) for (let i = 0, e = this.boneMatrices; i < this.bones.length; i++) {
      const l = limb.bones[i], j = i * 16; if (l.kind === 1) { const box = limb.boxes[i]; if (box.isEmpty()) continue; box.getCenter(c); h.set(e[j] * c.x + e[j + 4] * c.y + e[j + 8] * c.z + e[j + 12], 0, e[j + 2] * c.x + e[j + 6] * c.y + e[j + 10] * c.z + e[j + 14]); } else h.setFromMatrixPosition(this.bones[i].matrixWorld);
      const x = h.x - H.at.x, z = h.z - H.at.z, d = Math.hypot(x, z); if (d < H.r * 0.4) continue; const w = H.more * H.k * (1 - THREE.MathUtils.smoothstep(d, H.r * 1.9, H.r * 2.8)) / d; e[j + 12] += x * w; e[j + 14] += z * w;
    }
    if (b?.dip && m.now === m.clips.attack) { // a low enemy: what is high and far ahead comes down to him for the blow, the feet stay where they are
      const T = m.now.time - m.card.clips.attack.hit, { smoothstep: s_ } = THREE.MathUtils, w = b.dip * s_(T, -0.4, -0.06) * (1 - s_(T, 0.2, 0.55)) * (1 - (b.off ?? 0)), o = m.root.position.dot(b.dir);
      if (w > 0.001) for (let i = 0; i < this.bones.length; i++) { h.setFromMatrixPosition(this.bones[limb.bones[i].kind === 2 ? limb.bones[i].by : i].matrixWorld); this.boneMatrices[i * 16 + 13] -= w * s_(h.dot(b.dir) - o, 0, Math.max(0.5, b.tip * 0.7)) * s_(h.y, 0.25, 0.9); }
    }
    if (!b) return; const { dir, keep, tip } = b, on_ = 1 - (b.off ?? 0), less = (b.ratio - 1) * on_, ratio = 1 + less, o = m.root.position.dot(dir), M = this.boneMatrices, ahead = (q) => q.dot(dir) - o - keep;
    for (let i = 0; i < this.bones.length; i++) {
      const l = limb.bones[i], k = i * 16;
      if (l.kind === 1) {
        const box = limb.boxes[i]; if (box.isEmpty()) continue; box.getCenter(c); const e = M, x = e[k] * c.x + e[k + 4] * c.y + e[k + 8] * c.z + e[k + 12], y = e[k + 1] * c.x + e[k + 5] * c.y + e[k + 9] * c.z + e[k + 13], z = e[k + 2] * c.x + e[k + 6] * c.y + e[k + 10] * c.z + e[k + 14];
        const all = ahead(h.set(x, y, z)); if (all <= 0) continue; // the whole piece is moved; a ray becomes longer or shorter
        if (tip !== undefined) { const to = all * ratio + keep, w = (to > tip ? to + (tip - to) * 0.8 * on_ : to) - keep - all; M[k + 12] += w * dir.x; M[k + 14] += w * dir.z; continue; } // a runner: nothing bursts far beyond the point with which he strikes
        // Only a long thin ray grows or shrinks along the way, a ball or a ring keeps its shape.
        const size = box.getSize(sz), over = (u, v) => Math.abs((e[k] * u + e[k + 2] * v) * size.x) + Math.abs((e[k + 4] * u + e[k + 6] * v) * size.y) + Math.abs((e[k + 8] * u + e[k + 10] * v) * size.z), long = over(dir.x, dir.z), high = Math.abs(e[k + 1] * size.x) + Math.abs(e[k + 5] * size.y) + Math.abs(e[k + 9] * size.z), ray = long > 1.6 * m.k && long > 3 * Math.max(over(-dir.z, dir.x), high) && !/^fx_?(ring|wave|pool|well|pillar|arrow|shot|slug|dart|orb|ball|comet|plume)/.test(this.bones[i].name);
        const up = b.slope ? on_ * b.slope(this.bones[i].name) * THREE.MathUtils.smoothstep(y, 0.3 * m.k, 0.8 * m.k) : 0;
        for (let j = 0; j < 16; j += 4) { const g = M[k + j] * dir.x + M[k + j + 1] * dir.y + M[k + j + 2] * dir.z - (j === 12 ? o + keep : 0), w = ray ? less * g : j === 12 ? less * all : 0; M[k + j] += w * dir.x; M[k + j + 1] += w * dir.y; M[k + j + 2] += w * dir.z; if (up && (ray || j === 12)) M[k + j + 1] += up * (ray ? g + w : all * ratio); }
      } else { const w = less * Math.max(0, ahead(h.setFromMatrixPosition(this.bones[l.by].matrixWorld))); if (w) { M[k + 12] += w * dir.x; M[k + 13] += w * dir.y; M[k + 14] += w * dir.z; } }
    }
  };
}
// On its guard: whoever stands in defence breathes in the pose with which it meets a blow, without the shield of light. Made of two clips: the idle one, drawn towards a moment of the other.
function guarded(gltf, card) {
  const idle = gltf.animations.find((c) => c.name === 'idle'), def = gltf.animations.find((c) => c.name === 'defend'), at = card.clips?.defend?.guard; if (gltf.animations.some((c) => c.name === 'stance')) return null; /* it brings its own */ if (!idle || !def || !at) return null;
  const t = at[0] + Math.min(0.2, (at[1] - at[0]) / 2), k = 0.72, there = new Map(def.tracks.map((q) => [q.name, q.createInterpolant().evaluate(t).slice()])), a = new THREE.Quaternion(), b = new THREE.Quaternion(), tracks = [];
  const blend = (v, w) => { if (w.length === 4) { a.fromArray(v).slerp(b.fromArray(w), k); return a.toArray(); } return Array.from(v, (x, i) => x + (w[i] - x) * k); };
  for (const q of idle.tracks) { const n = q.getValueSize(), w = there.get(q.name); there.delete(q.name); if (!w || /^fx/.test(q.name)) { tracks.push(q); continue; } const v = new Float32Array(q.values.length); for (let i = 0; i < v.length; i += n) v.set(blend(q.values.slice(i, i + n), w), i); tracks.push(new q.constructor(q.name, q.times, v, n === 4 ? undefined : q.getInterpolation())); }
  for (const [name, w] of there) { if (/^fx/.test(name)) continue; const [bone, what] = name.split('.'), o = gltf.scene.getObjectByName(bone), v = o?.[what]?.toArray().slice(0, w.length); if (v) tracks.push(new (w.length === 4 ? THREE.QuaternionKeyframeTrack : THREE.VectorKeyframeTrack)(name, [0], blend(v, w))); }
  return new THREE.AnimationClip('stance', idle.duration, tracks);
}
function play(m, name, fade = 0.15) { // quickly into a blow, slowly back to rest
  if (!calm) fade = name === 'attack' && fade ? 0.09 : name === 'idle' && fade >= 0.45 ? 0.6 : fade;
  if (name === 'idle' && m.wary && m.clips.stance) name = 'stance';
  const a = m.clips[name]; if (!a) return 0;
  a.reset(); a.setLoop(/^(idle|stance|walk|back)$/.test(name) ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.setEffectiveWeight(1).play(); m.motion?.begin(a);
  if (m.now && m.now !== a) m.now.crossFadeTo(a, fade, false);
  m.now = a; return a.getClip().duration;
}

// ------------------------------------------------------------ the world
export function createWorld(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  // ---- the tier: remembered from the last visit, or chosen by what the device says of itself and a short test drawing. ?tier=weak shows any of them.
  const pilot = createPilot(), KEY = 'mythos-tier', note = (v) => { try { if (v === undefined) return JSON.parse(localStorage[KEY] ?? 'null'); localStorage[KEY] = JSON.stringify(v); } catch {} return null; }, alive = (v) => { try { if (v === undefined) return !!sessionStorage[KEY]; if (v) sessionStorage[KEY] = 1; else sessionStorage.removeItem(KEY); } catch {} return false; };
  let memo = null; const forced = TIERS.find((t) => new URLSearchParams(location.search).get('tier') === t);
  {
    const gl = renderer.getContext(), gpu = String(gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER) ?? ''), old = note();
    if (forced || navigator.webdriver) memo = { gpu, tier: forced ?? (small ? 'middle' : 'strong'), step: 0, high: 'strong', sure: true, dry: true }; // a check wants the same picture every time
    else if (old?.gpu === gpu && TIERS.includes(old.tier)) { memo = alive() ? learn(old, { step: 0, low: 0, free: 0, crashed: true }) : old; note(memo); } // the page had to be loaded again in the middle of a picture: it asked too much
    else { const power = trial(); memo = { gpu, tier: firstTier({ gpu, memory: navigator.deviceMemory, cores: navigator.hardwareConcurrency, small, power }), step: 0, high: 'strong', sure: false, power: Math.round(power) }; note(memo); }
    T = plan(memo.tier, small);
  }
  const settle = () => { if (auto && !memo.dry) note(learn(memo, { step: pilot.step, low: pilot.low, free: pilot.free, crashed: failing })); };
  document.addEventListener('visibilitychange', () => { const shown = document.visibilityState === 'visible'; if (!memo.dry) alive(shown && on); if (!shown) settle(); else { last = performance.now(); pilot.forget(); awake(); } });
  addEventListener('pagehide', () => { alive(false); settle(); });
  let lost = false, failing = false; // failing: it was taken away while somebody was looking, so there was too little of it
  canvas.addEventListener('webglcontextlost', () => { lost = true; if (document.visibilityState === 'visible') failing = true; });
  canvas.addEventListener('webglcontextrestored', () => { lost = false; pilot.forget(); if (tiles_) loadDetail(renderer, T.tiles, true); for (const [slug, p] of files) if (p.done) recall(slug, p).catch(() => {}); for (const p of grounds.values()) p.then((g) => { g.env.dispose(); g.env = glimmer(g.sky); if (g === ground) scene.environment = g.env.texture; }).catch(() => {}); });
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.5, 400);
  const sun = new THREE.DirectionalLight('#fff', 3), fill = new THREE.HemisphereLight('#fff', '#444', 0.5), blaze = new THREE.PointLight('#fff', 0, 14, 1.6), lamp = new THREE.DirectionalLight('#fff', 1.5); // the lamp goes with the camera, so that no monster is ever a silhouette
  sun.castShadow = T.shadow > 0; sun.shadow.mapSize.setScalar(T.shadow || 1024); sun.shadow.normalBias = 0.04; sun.shadow.bias = -0.0005; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 12, bottom: -12, near: 1, far: 60 });
  scene.add(sun, sun.target, fill, blaze, lamp, lamp.target);
  let tiles_ = false; const fine = () => { if (T.tiles && !tiles_) { tiles_ = true; loadDetail(renderer, T.tiles); } }; // the fine structure comes after the first monster
  const dark = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.55 }));
  dark.position.y = 0.012; dark.receiveShadow = true; dark.renderOrder = 1; scene.add(dark);
  function film() { return T.film && renderer.extensions.has('EXT_color_buffer_float') ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat } : { type: THREE.HalfFloatType, format: THREE.RGBAFormat }; }
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { ...film(), samples: T.samples })); // a phone's dots are too small to tell two samples from four
  const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.32, 0.55, 1);
  composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); const last_ = new OutputPass(), panes = liquid(last_); last_.needsSwap = false; composer.addPass(last_); // it goes to the screen, so the composer's second buffer is never drawn into and never made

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
    const f = V().subVectors(c.look, c.pos), far = f.length() * 0.8, x = V().crossVectors(f, V(0, 1, 0)).normalize(), y = V().crossVectors(x, f).normalize(), k = Math.tan(lens * Math.PI / 360) * far, at = f.normalize().multiplyScalar(far).add(c.pos), points = [];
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
  // The part of the picture (left, bottom, right, top, -1 to 1) that these points take up from there, and how far away the nearest is.
  const eye = new THREE.PerspectiveCamera();
  function span(c, points) {
    eye.fov = c.fov ?? lens; eye.aspect = W / H; eye.updateProjectionMatrix(); eye.position.copy(c.pos); eye.lookAt(c.look); eye.updateMatrixWorld(); const o = [9, 9, -9, -9, 1e9], q = V(), f = V().subVectors(c.look, c.pos).normalize();
    for (const p of points) { const d = q.subVectors(p, c.pos).dot(f); o[4] = Math.min(o[4], d); if (d < 0.1) continue; q.copy(p).project(eye); o[0] = Math.min(o[0], q.x); o[1] = Math.min(o[1], q.y); o[2] = Math.max(o[2], q.x); o[3] = Math.max(o[3], q.y); }
    return o;
  }

  // How far everything is that the first picture needs, from 0 to 1: the ground, and whoever stands on it, by what has really arrived. ready: it has been drawn.
  let far_ = 0, laid = false, first = false, bare = false, isReady; const parts_ = {}, ready = new Promise((ok) => { isReady = ok; }), stage__ = (k, x) => { parts_[k] = Math.max(parts_[k] ?? 0, x); };
  const awaited = () => field.flat().filter((s) => s && !s.hidden && !s.lies);
  function progress() {
    if (first) return 1; const l = awaited(), body = !laid ? 0 : l.reduce((n, s) => n + (s.m || s.failed ? 1 : 0.8 * (files.get(s.info.slug)?.part ?? 0)) / l.length, l.length ? 0 : 1);
    return (far_ = Math.max(far_, 0.04 + 0.95 * (0.45 * (parts_.ground ?? 0) + 0.55 * body)));
  }
  const arrived = () => { if (first || !laid || !parts_.ground || parts_.ground < 1 || veil > 0.6 || awaited().some((s) => !(s.ready || s.failed))) return; first = true; isReady(); fine(); };
  setTimeout(() => fine(), 15000); // should something never come

  // ---- the ground: baked in Blender, with its sky, sun, mist and drifting specks
  const grounds = new Map(), pictures = new THREE.TextureLoader(), soil = reader((_, w) => w * T.soil);
  let ground = null, asked = '', veil = 1; // nothing to see until the first ground is there
  // The light of the sky, from a picture of half the size (a quarter of the memory); what computing it needs is given back at once.
  function glimmer(sky) {
    const c = document.createElement('canvas'); c.width = T.sky; c.height = T.sky / 2; c.getContext('2d').drawImage(sky.image, 0, 0, T.sky, T.sky / 2); const t = new THREE.CanvasTexture(c), make = new THREE.PMREMGenerator(renderer);
    t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const out = make.fromEquirectangular(t); make.dispose(); t.dispose(); return out;
  }
  // The sky itself, straight from its picture; three.js would first copy it into a cube of 48 megabytes.
  const dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.ShaderMaterial({ side: THREE.BackSide, depthTest: false, depthWrite: false, toneMapped: false, uniforms: { map: { value: null }, power: { value: 1 }, turn: { value: new THREE.Matrix3() } },
    vertexShader: 'varying vec3 vWay; void main(){ vWay = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
    fragmentShader: '#include <common>\nuniform sampler2D map; uniform float power; uniform mat3 turn; varying vec3 vWay; void main(){ gl_FragColor = vec4(texture2D(map, equirectUv(normalize(turn * vWay))).rgb * power, 1.); }' }));
  dome.frustumCulled = false; dome.renderOrder = -1000; dome.visible = false; scene.add(dome);
  // Lamps and the like at the front corners would stand before the cards there, for the camera sits low: at the near edge they are only low lights in the floor.
  const FLAT = new Set(['topology', 'starship', 'bird', 'trooper', 'racer', 'puppy', 'egypt', 'norse', 'puppet', 'hero', 'kitchen']); // these were built low in front from the start
  function clearFront(o) {
    const at = o.geometry.attributes.position, v = V(), back = o.matrixWorld.clone().invert();
    for (let i = 0; i < at.count; i++) { v.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld); if (v.z > 8.3 && v.z < 13.2 && Math.abs(v.x) < 10 && v.y > 0.1) { v.y = 0.1 + (v.y - 0.1) * 0.12; v.applyMatrix4(back); at.setXYZ(i, v.x, v.y, v.z); } }
  }
  // The scenery steps back a little behind the drawn bodies: colours and fine drawing softer.
  function quiet(m) { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#ifdef USE_MAP
      vec4 sampledDiffuseColor = texture2D(map, vMapUv, .5); sampledDiffuseColor.rgb = mix(vec3(dot(sampledDiffuseColor.rgb, vec3(.3, .59, .11))), sampledDiffuseColor.rgb, .84); diffuseColor *= sampledDiffuseColor;
    #endif`); }; m.customProgramCacheKey = () => 'quiet'; }
  async function build(name) {
    const dir = `assets/grounds/${name}/`, info = await (await fetch(`${dir}ground.json`)).json(), root = new THREE.Group();
    const [gltf, sky] = await Promise.all([grab(`${dir}ground.glb`, { size: info.bytes, part: (x) => stage__('ground', x * 0.9) }).then((b) => soil.parseAsync(b, dir)), pictures.loadAsync(`${dir}sky.webp`)]);
    sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace; sky.generateMipmaps = false; sky.minFilter = THREE.LinearFilter;
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      const s = o.material, map = s.emissiveMap ?? s.map; if (map) { map.anisotropy = T.sharpen; map.colorSpace = THREE.SRGBColorSpace; }
      o.material = new THREE.MeshBasicMaterial({ map, color: map ? '#fff' : s.color, transparent: s.transparent || s.alphaTest > 0, alphaTest: s.alphaTest, side: s.side });
      o.material.color.multiplyScalar(info.bright ?? 1); o.userData.still = true; quiet(o.material);
    });
    if (!info.low && !FLAT.has(name)) { gltf.scene.updateMatrixWorld(true); gltf.scene.traverse((o) => { if (o.isMesh) clearFront(o); }); }
    root.add(gltf.scene); const live = quicken(gltf.scene, info);
    // How bright the sky is, 0 (night) to 1 (white mist): bright grounds need less light on the monsters.
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 32; c.height = 16; g.drawImage(sky.image, 0, 0, 32, 16);
    const q = g.getImageData(0, 0, 32, 10).data; let light = 0; for (let i = 0; i < q.length; i += 4) light += (q[i] * 0.3 + q[i + 1] * 0.59 + q[i + 2] * 0.11) / 255 / (q.length / 4);
    return { name, info, root, sky, light, env: glimmer(sky), block: solid(root), live };
  }
  async function setGround(name) {
    if (asked === name) return; asked = name;
    if (!grounds.has(name)) { const p = build(name); grounds.set(name, p); p.catch(() => grounds.delete(name)); }
    const g = await grounds.get(name).catch(() => null);
    if (asked !== name) return; stage__('ground', 1); if (!g) { asked = ''; if (!ground) veil = 0, bare = true; return; } bare = false;
    if (ground) { for (let i = 0; on && brawl && i < 60; i++) await pause(0.1); const old = ground; if (on) await tween(0.45, (t) => { veil = t; }); scene.remove(old.root); if (ground === old) ground = null; }
    if (asked !== name) return; // chosen anew while the old one faded: the newer call brings its own
    ground = g; const i = g.info;
    for (const k of [...grounds.keys()].filter((k) => k !== name).slice(0, small ? undefined : -2)) { // each is some fifty megabytes: phones keep one, others three
      grounds.get(k).then((o) => { o.root.traverse((x) => { if (x.geometry) { x.geometry.dispose(); x.material.map?.dispose(); x.material.dispose(); } }); o.sky.dispose(); o.env.dispose(); o.gone = true; }).catch(() => {}); grounds.delete(k);
    }
    scene.add(g.root); dome.visible = true; dome.material.uniforms.map.value = g.sky; dome.material.uniforms.power.value = i.sky ?? 1; scene.environment = g.env.texture; scene.environmentIntensity = (i.env ?? 0.9) * lerp(1.1, 0.5, g.light);
    scene.environmentRotation.y = i.turn ?? 0; dome.material.uniforms.turn.value.setFromMatrix4(new THREE.Matrix4().makeRotationY(i.turn ?? 0)).transpose();
    scene.fog = i.fog ? new THREE.Fog(i.fog[0], i.fog[1], i.fog[2]) : null;
    sun.color.set(i.sun?.color ?? '#fff'); sun.intensity = (i.sun?.power ?? 3) * lerp(1, 0.7, g.light); sun.position.set(...(i.sun?.from ?? [-8, 16, 6])).setLength(28);
    fill.color.set(i.fill?.[0] ?? '#ccd'); fill.groundColor.set(i.fill?.[1] ?? '#443'); fill.intensity = i.fill?.[2] ?? 0.6;
    dark.material.opacity = i.shadow ?? 0.55; dark.material.color.set(i.shade ?? '#000'); renderer.toneMappingExposure = (i.exposure ?? 1) * lerp(1.3, 1, g.light); lamp.intensity = i.lamp ?? lerp(1.7, 0.45, g.light);
    { // the light on the bodies, as the screen shall show it: a clear light with a breath of the sun, a dusk with the hue of the sky, and what comes from behind
      const W = new THREE.Color('#fff'), full = (c) => c.multiplyScalar(1 / Math.max(c.r, c.g, c.b, 0.01)), sky = new THREE.Color(i.fill?.[0] ?? '#ccd');
      tone.uEven.value = 1 / renderer.toneMappingExposure; { const x = 0.88 / 0.6 * renderer.toneMappingExposure; tone.uWhite.value = (x * (x + 0.0245786) - 0.000090537) / (x * (0.983729 * x + 0.432951) + 0.238081); } tone.uLit.value.copy(full(new THREE.Color(i.sun?.color ?? '#fff'))).lerp(W, 0.7).multiplyScalar(lerp(0.95, 1, g.light)); tone.uDusk.value.copy(full(sky.clone().lerp(new THREE.Color('#a9a6e6'), 0.5))).lerp(W, 0.35); tone.uBack.value.copy(full(sky)).lerp(W, 0.55);
    }
    specks(i.specks);
    if (veil) { if (on) tween(0.7, (t) => { veil = 1 - t; }); else veil = 0; }
  }
  let dust = null;
  function specks(o) { // embers, snow, petals, dust, bubbles: small soft points that drift
    if (dust) { scene.remove(dust); dust.geometry.dispose(); dust.material.dispose(); dust = null; }
    if (!o || calm) return;
    const n = Math.round((o.n ?? 160) * T.specks), at = new Float32Array(n * 3), seed = new Float32Array(n);
    for (let i = 0; i < n; i++) { at.set([(Math.random() - 0.5) * 36, Math.random() * 14, (Math.random() - 0.5) * 30], i * 3); seed[i] = Math.random(); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('seed', new THREE.BufferAttribute(seed, 1));
    dust = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: o.light ? THREE.AdditiveBlending : THREE.NormalBlending,
      uniforms: { t: { value: 0 }, c: { value: new THREE.Color(o.color ?? '#fff').multiplyScalar(o.light ?? 1) }, v: { value: o.speed ?? 0.4 }, s: { value: (o.size ?? 0.09) * 900 }, w: { value: o.sway ?? 0.6 } },
      vertexShader: `attribute float seed; uniform float t, v, s, w; varying float a; void main(){ vec3 p = position; p.y = mod(p.y + t * v * (.5 + seed), 14.); p.x += sin(t * .5 + seed * 40.) * w; p.z += cos(t * .4 + seed * 70.) * w;
        a = smoothstep(0., 1.5, p.y) * smoothstep(14., 10., p.y) * (.5 + .5 * sin(t * 2. + seed * 90.)); vec4 q = modelViewMatrix * vec4(p, 1.); gl_PointSize = s * (.4 + seed) / -q.z; gl_Position = projectionMatrix * q; }`,
      fragmentShader: 'uniform vec3 c; varying float a; void main(){ float d = length(gl_PointCoord - .5); gl_FragColor = vec4(c, a * smoothstep(.5, .1, d)); }' }));
    dust.frustumCulled = false; dust.renderOrder = 6; dust.visible = STEPS[spare].specks > 0 && !document.documentElement.dataset.look; scene.add(dust);
  }

  // ---- cards on the stone: real slabs that are thrown, land, turn over and burn away
  const cards = createCards(loader, { small: small || T.tier === 'weak' }), LIE = THICK / 2 + 0.012;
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
    if (calm || !o.body.visible || o.faded) { if (o.faded && !calm) sparks(o.at, 0.8, new THREE.Color(color), 24, 0.8); scene.remove(o); o.dispose(); return; }
    sparks(o.at, 0.4, new THREE.Color(color), 16, 0.6); const y = o.position.y;
    tween(0.5, (t) => { o.position.y = y + t * 1.1; o.rotation.x = t * 0.5; o.shine(1.6 * Math.sin(Math.PI * Math.min(1, t * 1.4))); o.clear(1 - mild(t)); }).then(() => { scene.remove(o); o.dispose(); });
  }
  function puff(at) { // the air a card pushes away as it lands
    const o = add(new THREE.Mesh(edgeRing, new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: 0.3, depthWrite: false }))); o.position.copy(at).setY(0.03);
    tween(0.35, (t) => { o.scale.setScalar(1 + t * 0.55); o.material.opacity = 0.3 * (1 - t) ** 2; }).then(() => { scene.remove(o); o.material.dispose(); });
  }

  // Once its monster stands, a card has dissolved into light.
  const outline = new THREE.ShapeGeometry((() => { const [w, h] = CARD.map((x) => x / 2), s = new THREE.Shape([[-w, -h], [w, -h], [w, h], [-w, h]].map(([x, y]) => new THREE.Vector2(x, y))), k = 0.055; s.holes.push(new THREE.Path([[-w + k, -h + k], [-w + k, h - k], [w - k, h - k], [w - k, -h + k]].map(([x, y]) => new THREE.Vector2(x, y)))); return s; })()).rotateX(-Math.PI / 2);
  const edgeRing = outline.clone().scale(1.02, 1, 1.02);
  function fade(s, now, stay = 0) { // stay: so many seconds longer it lies there, because somebody is still coming out of it
    const o = s.tile, all = now || calm ? 0.01 : 0.9; o.faded = true; if (all < 0.9) stay = 0;
    tween(all + stay, (x) => { const t = x * (all + stay) / all; o.clear(1 - smooth(t - stay / all, 0.15, 1)); o.shine(2 * Math.sin(Math.PI * Math.min(t * 1.3, 1))); });
  }

  // Rings on the ground, still ones: a whole white one lies under whoever was touched or may be, a broken one under whoever will be given up, gold for a great one, in the colour of its idea (CALLING) for an ace. Each has an edge of ink, so that it is seen on any floor.
  // A free place shows its ring only while a card looks for one (table.js says when).
  const marks = (() => {
    const l = new Map(), flat = new THREE.PlaneGeometry(2.18, 2.18).rotateX(-Math.PI / 2), ring = (wide, gaps, full) => {
      const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 512; g.lineCap = gaps ? 'butt' : 'round'; if (full) { g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.arc(256, 256, 236, 0, 7); g.fill(); }
      for (const [w, col] of [[wide + 12, 'rgba(21,26,45,.5)'], [wide, '#fff']]) for (let i = 0; i < (gaps || 1); i++) { const at = i * Math.PI * 2 / (gaps || 1), more = col === '#fff' ? 0 : 0.02; g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(256, 256, 236, at - more, at + (gaps ? Math.PI * 2 / gaps * 0.66 : 7) + more); g.stroke(); }
      const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; return map; };
    const whole = ring(19), broken = ring(17, 9), plate = ring(19, 0, true), PAYS = [1, 1.05], LOOKS = { place: [0.85, 1], over: [1, 1.1], aim: [1, 1], other: [0.4, 1], on: [1, 1.05], paid: [1, 1.05, '#fff', plate], give: [1, 1.05, '#ffd071', broken] }; // how strong, how large, the colour, and another drawing
    return {
      set(key, how, at, r) {
        let o = l.get(key); if (!how && !o) return;
        if (!o) { o = new THREE.Mesh(flat, new THREE.MeshBasicMaterial({ map: whole, transparent: true, opacity: 0, depthWrite: false })); o.renderOrder = 2; o.r = r * 0.7; o.position.set(at.x, 0.03, at.z); l.set(key, o); scene.add(o); }
        o.how = how || null; if (how) { const own = how.startsWith('paid') && how.slice(4), look = LOOKS[own ? 'paid' : how] ?? PAYS; o.to = r * look[1]; o.goal = at; o.material.color.set(how[0] === '#' ? how : own || (look[2] ?? '#fff')); o.material.map = how[0] === '#' ? (plain_ ? whole : broken) : look[3] ?? whole; } // a colour: this one pays for the ace
      },
      step(dt) {
        const k = calm ? 1 : 1 - Math.exp(-11 * dt);
        for (const [key, o] of l) {
          const a = o.how ? (LOOKS[o.how.startsWith('paid') ? 'paid' : o.how] ?? PAYS)[0] : 0; o.material.opacity += (a - o.material.opacity) * k; o.r += ((o.how ? o.to : o.r * 1.02) - o.r) * k; o.scale.setScalar(o.r); if (o.how) { o.position.x += (o.goal.x - o.position.x) * k; o.position.z += (o.goal.z - o.position.z) * k; }
          if (!o.how && o.material.opacity < 0.01) { scene.remove(o); o.material.dispose(); l.delete(key); }
        }
      },
    };
  })();
  // Whose side it is: a breath of the deck's colour over its half of the ground; the spell of the ground makes it shine.
  const sides = [0, 1].map((p) => {
    const o = new THREE.Mesh(new THREE.PlaneGeometry(25, 11).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color('#fff') }, a: { value: 0 }, s: { value: p ? 1 : -1 } }, // it shines at the edge of the table; where the monsters stand, which wear the same colour, the floor stays its own
      vertexShader: 'varying vec2 at; void main(){ at = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform vec3 c; uniform float a, s; varying vec2 at; void main(){ float d = length(at * vec2(1., 1.02)), z = 5.2 + s * at.y * 5.5; gl_FragColor = vec4(c, a * mix(.22, 1., smoothstep(3.4, 6., z)) * pow(max(0., 1. - d), 1.35)); }' }));
    o.position.set(0, 0.006, (p ? -1 : 1) * 5.2); o.renderOrder = 0; scene.add(o); return o;
  });
  const tint_ = []; // the colour of each player, for the glass that guards him
  function stain(p, color, lit = false) { // lit: the spell of the ground is at work, the whole side shines
    const key = `${color} ${lit}`; if (!color || stain[p] === key) return; stain[p] = key; tint_[p] = color; const u = sides[p].material.uniforms; u.c.value.set({ '#15171c': '#9fb6d2', '#2f2d66': '#7f7ce6' }[color] ?? color).lerp(new THREE.Color('#fff'), lit ? 0.25 : 0.08); base_[p] = (lit ? 0.75 : 0.34) * (plain_ ? 0.4 : 1); glow_(p); }
  // The table takes sides: the light leaves the half of whoever loses, and every thousand lost runs a star of fine cracks through the glaze, from where the
  // blow fell. Healing closes the youngest. They are drawn before the shadows (dark, 0.012, order 1), which would hide them otherwise.
  const base_ = [0.34, 0.34], share = [1, 1], glows = [{ n: 0 }, { n: 0 }]; let plays = null; // plays: whose turn it is; null: nobody has begun yet; both halves are equally bright where nobody asks
  function glow_(p, wait = 0, time = 0.8) {
    const u = sides[p].material.uniforms, l = glows[p], a = u.a.value, b = base_[p] * (0.4 + 0.6 * Math.min(1, share[p]) + 0.4 * (1 - Math.min(1, share[1 - p]))) * (plays === null || plays === p ? 1 : 1 / 3); if (Math.abs((l.to ?? -1) - b) < 1e-4) return; l.to = b; const n = ++l.n, all = wait + time;
    tween(calm ? 0.01 : all, (x) => { if (n === l.n) u.a.value = lerp(a, b, mild(clamp((x * all - wait) / time, 0, 1))); }); } // the last one asked for wins
  // The turn changes: the half of whoever has played sinks to a third, then the other one rises to what it always was. -1: a duel is about to begin, both are low.
  const plain_ = !!document.documentElement.dataset.look; // the new look (?look=3): nothing glows, bursts or moves by itself on the table
  function turn(p) { plays = p; if (p !== 0) glow_(0, 0, 0.4); if (p !== 1) glow_(1, 0, 0.4); if (p === 0 || p === 1) glow_(p, 0.25, 0.55); }
  function toll(p, life, full) { share[p] = Math.max(0, life) / full; glow_(p); glow_(1 - p); }

  // While you are asked something the table itself sinks a little; whoever stands on it, the cards and the rings stay as bright as they are.
  const dusk = new THREE.Mesh(new THREE.PlaneGeometry(44, 34).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec2 at; void main(){ at = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float a; varying vec2 at; void main(){ gl_FragColor = vec4(.01, .015, .05, a * smoothstep(1., .55, length(at))); }' })); dusk.position.y = 0.008; dusk.renderOrder = 0.5; dusk.visible = false; scene.add(dusk); let asks_ = false;
  function sink(on) { if (asks_ === on) return; asks_ = on; const u = dusk.material.uniforms.a, a = u.value, b = on ? 0.42 : 0; dusk.visible = true; tween(calm ? 0.01 : 0.35, (x) => { if (asks_ !== on) return; u.value = lerp(a, b, mild(x)); dusk.visible = u.value > 0.005; }); }
  // A card of yours that could answer: a white edge all round it, thin for the others, strong for the one that is meant.
  const brim = (() => { const [w, h] = CARD.map((x) => x / 2), box = (k) => [[-w - k, -h - k], [w + k, -h - k], [w + k, h + k], [-w - k, h + k]].map(([x, y]) => new THREE.Vector2(x, y)), s = new THREE.Shape(box(0.1)); s.holes.push(new THREE.Path(box(0).reverse())); return new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2); })();
  function edge(o, a) {
    if ((o.edged ?? 0) === a) return; o.edged = a; if (!o.brim) { const m = o.brim = new THREE.Mesh(brim, new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })), was = o.dispose; m.renderOrder = 2; o.add(m); o.dispose = () => { was(); m.material.dispose(); }; }
    const m = o.brim.material, from = m.opacity; tween(calm ? 0.01 : 0.2, (x) => { if (o.edged === a) m.opacity = lerp(from, a, x); });
  }

  // The deck lies beside the zones, as high as it has cards, and below it stands the graveyard.
  // On the other side of the zones: the spell of the ground, and below it the fused monster that waits, open to both.
  // Under a fused monster that is ready: light that spills out from beneath its card and breathes.
  const frame_ = new THREE.PlaneGeometry(CARD[0] + 0.18, CARD[1] + 0.18).rotateX(-Math.PI / 2); // the new look: a plain frame in the deck's colour round the ace that is ready
  const halo = (() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 128; g.shadowColor = '#fff'; g.shadowBlur = 18; g.shadowOffsetX = 300; g.beginPath(); g.roundRect(-270, 22, 68, 84, 8); g.fill(); /* as the dark under a card in cards.js */ return { geometry: new THREE.PlaneGeometry(3.6, 4.3).rotateX(-Math.PI / 2), material: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: new THREE.Color('#9a74ff').multiplyScalar(1.8), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }) }; })();
  const PILES = ['deck', 'extra', 'ground'], piles = [{}, {}], home0 = (p, kind) => { const k = p ? -1 : 1; return V(k * (kind === 'deck' || kind === 'grave' ? 3 : -3) * PITCH, 0, k * (kind === 'deck' || kind === 'extra' ? BACK : kind === 'ground' ? ROW - 0.9 : ROW)); };
  // The relic of a deck that lives for its ace stands at the head of the pile where the ace waits, from the first second; upright both lie small on the line between the two sides.
  const post = (p) => (W > H ? [home0(p, 'extra').add(V(0, 0, p ? 2.15 : -2.15)), 0.95] : [V(p ? -0.45 : 0.45, 0, 0), 0.5]);
  const rests = (p, kind) => (W > H || kind === 'ground' ? [home0(p, kind), 1] : [V((p ? -1 : 1) * (kind === 'deck' ? 2.5 : 1.45), 0, 0), 0.44]), shown = (kind) => W > H || kind !== 'ground', settles = (o, p, kind) => { const [at, k] = rests(p, kind); o.position.copy(at).setY(0.01); o.scale.setScalar(k); o.visible = shown(kind); }; // upright the deck and who waits beside it lie small beside the graveyard, on the line between the two sides; for the ground there is no room
  function pile(p, kind, n, top, fly = false) {
    const old = piles[p][kind], key = `${n} ${top?.slug ?? top?.kind ?? ''}`; if (old?.key === key) return;
    if (old) { scene.remove(old.o); old.o.traverse((x) => x.isInstancedMesh && x.dispose()); old.top?.dispose(); } piles[p][kind] = null;
    if (old && kind === 'deck' && old.n - n > 0 && old.n - n < 3 && !calm && W > H) for (let i = 0; i < old.n - n; i++) after(i * 0.16, () => dealt(p, old.o.high));
    if (old && !n && fly && kind === 'extra' && old.top) { const o = lay(old.face, home0(p, kind), p); burn(o, '#ffd36b'); } // it goes up in light and comes down as the monster
    if (!n) return;
    const o = new THREE.Group(), pack = kind === 'deck' ? cards.stack(n, true) : n > 1 ? cards.stack(n - 1, false) : null; if (pack) o.add(pack); o.high = pack?.high ?? 0;
    let last = null; if (kind !== 'deck') { last = cards.make(top); last.position.y = o.high + THICK / 2; last.rotation.y = 0.06; o.add(last); }
    settles(o, p, kind); o.rotation.y = p ? Math.PI : 0; scene.add(o); if (kind === 'extra' || kind === 'ground') last.rotation.y = 0;
    if (kind === 'extra' && old && !old.face && top && !calm) tween(0.55, (t) => { last.rotation.z = Math.PI * (1 - mild(t)); last.position.y = o.high + THICK / 2 + 0.9 * Math.sin(Math.PI * t); }); // the owner's second turn has come: it shows itself
    if (kind === 'extra') { const g = plain_ ? new THREE.Mesh(frame_, new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, toneMapped: false })) : new THREE.Mesh(halo.geometry, halo.material.clone()); if (plain_) g.position.x = 0; g.position.y = 0.02; o.add(g); o.halo = g.material; }
    piles[p][kind] = { o, n, key, top: last, face: top };
    if (fly && W > H && !calm && (kind === 'ground' || (kind === 'extra' && old !== undefined && n > (old?.n ?? 0)))) { const a = sky(p).setY(kind === 'extra' ? 5 : 3.4), b = o.position.clone(), y = o.rotation.y; tween(0.6, (t) => { const e = 1 - (1 - t) ** 2.4; o.position.lerpVectors(a, b, e); o.position.y = lerp(a.y, b.y, t * t) + 1.6 * Math.sin(Math.PI * t) * (1 - t * 0.5); o.rotation.y = y + (1 - e) * 1.4; }).then(() => { if (o.parent) { puff(b); cam.shake = Math.max(cam.shake, 0.05); } }); }
  }
  // A card leaves the deck for the hand of its owner.
  function dealt(p, high) {
    if (plain_ && !p) return; // its own cards come out of look3.js, face to face with the hand
    const o = cards.make(null), a = home0(p, 'deck').setY(high + 0.1), b = V(p ? 2 : -1, p ? 3 : 4.5, p ? -BACK - 6 : BACK + 5.5); o.rotation.order = 'YXZ'; scene.add(o);
    tween(0.55, (t) => { const e = mild(t); o.position.lerpVectors(a, b, e); o.position.y += Math.sin(Math.PI * t) * 1.2; o.rotation.set((p ? -1 : 1) * e * 0.9, (p ? Math.PI : 0) + e * 0.5, Math.PI + e * 0.4); }).then(() => { scene.remove(o); o.dispose(); });
  }

  // The graveyard of each player: whoever leaves the table flies there from where he stood, and comes out of it again when he is called back.
  const dead = [new Map(), new Map()]; let left_ = []; // who lay there at the last look, card by card; who has just left the table: { id, p, at, glow, time }
  const gone = (id, p, at, glow, wait = 0) => left_.push({ id, p, at, glow, wait, time: clock });
  const plot = (p) => (W > H ? [home0(p, 'grave'), { size: 1 }] : [V(p ? -3.85 : 3.85, 0, 0), { size: 0.52 }]); // upright there is no room beside the zones: a small one stands on the line between the two sides
  const falls = (d, id) => !calm && [0, 1].some((p) => !dead[p].has(id) && d.side[p].grave?.some((c) => c.id === id)); // he is on his way there
  function bury(d, fly) {
    for (const p of [0, 1]) {
      const g = d.side[p].grave, old = dead[p]; if (!g || !d.decks) continue; graves.place(p, d.decks[p], ...plot(p)); dead[p] = new Map(g.map((c, i) => [c.id ?? `${c.slug} ${i}`, c]));
      if (fly) for (const [id, c] of dead[p]) if (!old.has(id)) { const l = left_.find((x) => x.id === id) ?? left_.find((x) => x.id === undefined && x.p === p); left_ = left_.filter((x) => x !== l); graves.take(p, l?.at ?? sky(p), open(d, p, c), l?.glow, l?.wait); }
      graves.sync(p, g.length, open(d, p, g.at(-1)), fly);
    }
    left_ = left_.filter((x) => clock - x.time < 9);
  }

  // ---- what is on the table
  const field = [Array(5).fill(null), Array(5).fill(null)], behind = [Array(5).fill(null), Array(5).fill(null)], going = new Set();
  // Bring the scene in line with the duel. Monsters that are new rise from their card; ones that left burn away.
  const open = (d, p, c) => c && (c.slug ? (c.extra ? { ...d.cards[c.slug], extra: true } : d.cards[c.slug]) : d.face?.(c.kind, p) ?? null); // what is painted on the front
  const sky = (p) => V(p ? -1.5 : 1, 3.4, p ? -BACK - 5 : BACK + 4.5); // cards come from the hand of their owner
  function sync(d) {
    if (d.crests && d.colors) { crest_ = d.crests; d.crests.forEach((x, p) => x && crest(x, d.colors[p])); }
    const fly = mode === 'board' && clock > 0.5 && !d.still; d.colors?.forEach((c, p) => stain(p, c, !!d.side[p].ground));
    for (const p of [0, 1]) if (d.side[p].deck) {
      pile(p, 'deck', d.side[p].deck.length);
      const x = d.side[p].extra ?? [], land = d.side[p].ground; pile(p, 'extra', x.length, open(d, p, d.side[p].waiting ?? x[0]), clock > 0.5 && !d.still); pile(p, 'ground', land ? 1 : 0, open(d, p, land), fly); if (piles[p].extra) { const { ready } = d.side[p], e = piles[p].extra; e.ready = !!ready; if (typeof ready === 'string') e.o.halo.color.set(ready).multiplyScalar(plain_ ? 1 : 1.8); }
    }
    for (const p of [0, 1]) for (let z = 0; z < 5; z++) {
      const m = d.side[p].field[z]; let s = field[p][z];
      if (s && (!m || s.id !== m.id)) { leave(s); s = field[p][z] = null; }
      const grave = m && !s && fly ? dead.findIndex((l, q) => l.has(m.id) && !d.side[q].grave?.some((c) => c.id === m.id)) : -1; if (grave >= 0) graves.give(grave); // called back
      if (m && !s) { s = field[p][z] = { id: m.id, p, z, at: spot(p, z), hidden: null, pos: null, turn: 0, gone: false }; }
      if (s) {
        const card = d.cards[m.slug]; s.lies = m.hidden; s.wrap = m.mummy; if (m.hidden && s.body) { const o = s; s = field[p][z] = { id: o.id, p, z, at: o.at, lies: true, hidden: false, pos: o.pos, turn: 0, gone: false, tile: lay(card, o.at, p, { side: o.pos === 'def' }) }; leave(o); } s.info = card; // turned face-down again: the figure goes, its card is there once more
        if (!s.body && !s.tile && !m.hidden && story.awaited(p, z)) { s.hidden = false; s.pos = m.pos; follows(s, story.awaited(p, z)); }
        if (!s.body && !s.tile && up.has(m.id)) { s.hidden = false; s.pos = m.pos; swoop(s); }
        if (s.hidden !== m.hidden || s.pos !== m.pos) {
          const face = m.hidden && p ? null : card, side = m.pos === 'def';
          if (!s.tile && s.body); // it came from the air: no card lies under it
          else if (!s.tile) s.tile = lay(face, s.at, p, { hidden: m.hidden, side, from: !fly ? null : grave >= 0 ? graves.mouth(grave).add(V(0, 1.1, 0)) : card.extra && W > H ? home0(p, 'extra').setY(1) : sky(p) });
          else if (s.tile) { if (s.hidden && !m.hidden && p) { const o = s.tile, x = lay(card, s.at, p, { hidden: true, side: s.pos === 'def' }); scene.remove(o); o.dispose(); s.tile = x; } turnCard(s.tile, p, { hidden: m.hidden, side }); }
          s.hidden = m.hidden; s.pos = m.pos; wary(s);
        }
        if (!m.hidden && !s.body) enter(s); s.gear = m.hidden ? 0 : m.drive ?? 0; drive(s); s.hang = m.hidden || !['Tech', 'Candy'].includes(card.deck) ? [] : (m.parts ?? []).map((x) => ({ id: x.id, card: d.cards[x.slug] })); fit(s, fly);
      }
      tokens.set(p, z, s, m?.gain);
      const b = d.side[p].back[z];
      if (b?.up && behind[p][z] && !behind[p][z].open) { const o = behind[p][z]; if (p) { const x = lay(open(d, p, b), spot(p, z, true), p, { hidden: true }); x.no = o.no; scene.remove(o); o.dispose(); behind[p][z] = x; } behind[p][z].open = true; behind[p][z].sealed = b.kind === 'sign'; turnCard(behind[p][z], p, { hidden: false }); } // a set card that stays is turned up where it lies
      else if (b && !b.up && !p && behind[p][z]?.open) { behind[p][z].open = false; turnCard(behind[p][z], p, { hidden: true }); } // yours has not answered: it lies as before
      if (b && behind[p][z]) edge(behind[p][z], b.edge ?? 0);
      if (!!b !== !!behind[p][z]) { if (b) { behind[p][z] = lay(p && !b.up ? null : open(d, p, b), spot(p, z, true), p, { hidden: !b.up, from: fly ? sky(p) : null }); behind[p][z].sealed = b.up && b.kind === 'sign'; behind[p][z].no = b.id; behind[p][z].open = !!b.up; } else { const o = behind[p][z]; if (fly && (falls(d, o.no) || o.no === undefined)) gone(o.no, p, o.at.clone().setY(0.3)); if (fly && falls(d, o.no)) { scene.remove(o); o.dispose(); } else burn(o); behind[p][z] = null; } }
    }
    { const keep_ = new Set(); for (const p of [0, 1]) for (const a of d.side[p].aims ?? []) { const k = target(p, a); if (k) keep_.add(k); } for (const [k, o] of sights) o.over = !keep_.has(k); }
    rites.sync(field, d.side, post); tie(d.side); for (const p of [0, 1]) circling(p, d.side[p].sky ?? []);
    for (const p of [0, 1]) if (d.side[p].lone) props.sync(p, d.decks[p], post(p)[0], false, null, undefined, post(p)[1]); else { const z = d.side[p].back?.findIndex((b) => b?.up && b.kind === 'way') ?? -1; props.sync(p, z < 0 ? null : d.decks?.[p], z < 0 ? null : spot(p, z, true), fly, z < 0 ? null : behind[p][z]?.landed, () => { const o = behind[p][z]; if (o && !o.faded) fade({ tile: o }, !fly); }); }
    if (fly) { d.decks?.forEach(props.warm); DEEDS.forEach(props.ready); } bury(d, fly); laid = true; awake();
    nearer();
  }
  const SHOWN = { engrenix: 0.4, trochelios: 0.4, gaussel: 0.45, cabochip: 0.5, maestrigon: 1.15, matronyx: 1.15, finnarel: 1.3 }; // their front is all they are (a stage in the chest, a shrine that opens), and their strings would count as width; the fin is a line from behind. A wheel, a cog, a magnet and a flat stone turn less, or one sees only their edge
  const BODY = { kernelith: 3.8, springald: 2.7, matronyx: 2.6, maestrigon: 3.85, gantodile: 1.5 }; // where the body of a puppet ends, in metres of its model: its number stands there and not at the end of the threads
  // How a monster stands while nothing happens: the rival's look at you, your own show their side and face too, turned towards the middle.
  const rest = (s) => { const x = s.at.x; const on = s.pos === 'def', L_ = s.info.look; if (s.p) return mode === 'show' ? 0 : on && (!L_ || L_.deep * scaleOf(s.info) < 4.2) ? (x > 0.1 ? -1.05 : 1.05) : -clamp(x * 0.045, -0.3, 0.3); const L = s.info.look, k = L ? scaleOf(s.info) : 0; let a = on ? 1.4 : SHOWN[s.info.slug] ?? 0.9; while (L && a > (s.info.deck === 'Fish' ? 0.22 : 0.36) && !SHOWN[s.info.slug] && (L.wide * Math.cos(a) + L.deep * Math.sin(a)) * k > (s.info.deck === 'Fish' ? 3.1 : 3.9)) a -= 0.05; return Math.PI + (x > 0.1 ? a : -a); }; // long bodies look more straight ahead, or they lie across their neighbours. A shark is all length and its tail sweeps: it needs more room. On guard they stand sideways, as the card of a defender lies sideways
  const wary = (s, fade = 0.4) => { const m = s.m; if (!m) return; m.wary = s.pos === 'def'; m.face = rest(s); if (mode === 'board') m.turn = m.face; if (m.now === m.clips.idle || m.now === m.clips.stance) play(m, 'idle', fade); };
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
        const was = renderer.getRenderTarget(); renderer.setRenderTarget(composer.readBuffer); odd = true; const programs = renderer.compileAsync(m.root, camera, scene); renderer.setRenderTarget(was);
        await Promise.all([Promise.race([programs, new Promise((ok) => setTimeout(ok, 1200))]), upload(m)]); return m;
      }); made.set(card.slug, p); p.catch(() => { if (made.get(card.slug) === p) made.delete(card.slug); });
    }
    if (now) { made.delete(card.slug); work(true); } return p;
  }
  const undress = (m) => m.root.traverse((o) => { if (o.isMesh) { o.material.dispose(); o.customDepthMaterial?.dispose(); o.skeleton?.dispose(); } });
  function enter(s) {
    s.body = prepare(s.info, true).then((m) => {
      if (s.gone) return null;
      s.m = m; drive(s); fit(s, false); m.u.uWrap.value = +!!s.wrap; m.wary = s.pos === 'def'; m.home = s.at.clone(); m.face = rest(s); if (m.motion) { m.motion.gaze = s.p ? 0 : Math.PI; m.motion.onland = () => { if (m.root.visible && !s.gone) lands(m); }; } m.root.position.copy(m.home); m.root.rotation.y = m.face; m.root.visible = false; scene.add(m.root);
      s.up = (s.tile?.landed ?? Promise.resolve()).then(() => { if (!s.gone) { s.ready = m.root.visible = true; summon(s); } }); return m;
    }).catch((e) => { console.warn('no model for', s.info.slug, e.message); s.failed = true; return null; });
  }
  // A great one sets down: dust, and those beside it give way a little. The camera stays as it is.
  function lands(m) {
    const at = m.root.position; vfx.dust(at, m.wide * 0.42, clamp(m.tall / 3.4, 0.7, 1.5));
    for (const s of field.flat()) if (s?.m && s.m !== m && s.ready) { const x = s.m.root.position.x - at.x, z = s.m.root.position.z - at.z, far = Math.hypot(x, z); if (far > 0.1 && far < 7) s.m.motion?.push(x, z, 0.32 * (1 - far / 8)); }
  }
  // Decks that join and part in their own way. It comes out of the one before, so no card is laid down and no light rises.
  const story = createStory({ spot, deck: (p) => home0(p, 'deck').setY(0.8), relic: (p) => post(p)[0].setY(0.8), tween: (t, f) => tween(t, f), after: (t, f) => after(t, f), pause: (t) => pause(t), play, prepare: (c) => prepare(c), undress: (m) => undress(m), going, scene, ring: (...x) => ring(...x), burst: (...x) => vfx.burst(...x), sparks: (...x) => sparks(...x), watch: () => watch(), plain: () => T.tier === 'weak', sees: (...x) => sees(...x), near: (m, s) => greets(m, s) });
  // The look of the game: whoever comes in the way of his deck comes out of his card all the same. It lies open under him, and the camera glides to him once, as it does for the others (present).
  // The camera sets off while those who pay are still on their way (S), so that it is there when he comes; then his card is laid down.
  // Your own ace looks at you first and turns to the enemy when the camera draws back (home). So it only leans in from your seat and never has to fly round him.
  const eyes_ = (s) => plain_ && !calm && !s.p && s.info.level >= 7 ? (s.at.x > 0.1 ? -0.35 : 0.35) : null;
  const hails = (s, m) => { const a = eyes_(s); if (a !== null) { m.root.rotation.y = m.turn = a; m.spin = 0; if (!m.hails) sinks(1); m.hails = true; } };
  // The card he waited on lies right in front of the lens then: it slips into the table and comes back afterwards, with whatever hangs around him.
  let sunk_ = 0; const sinks = (to) => { const o = piles[0].extra?.o, a = sunk_, y0 = 0.01; sunk_ = to; tween(0.35, (t) => { if (sunk_ === to && o?.parent) { const e = lerp(a, to, mild(t)); o.position.y = y0 - (o.high + 0.3) * e; o.visible = e < 0.99 && shown('extra'); } }); };
  const turns = (now) => { for (const s of field.flat()) if (s?.m?.hails) { const m = s.m; m.hails = false; sinks(0); m.turn = m.face; if (now) { m.root.rotation.y = m.face; m.spin = 0; } else { m.swing = 6; after(1.2, () => { if (m.swing === 6) m.swing = undefined; }); } } };
  let close_ = false; function sees(p, z, info, m, S = []) {
    if (!plain_ || calm || !close_) return; const s = { p, z, at: spot(p, z), info, pos: 'atk' }; m.home ??= s.at.clone(); m.face ??= rest(s); const room = reach(s, m), c = hero(s, m, room); mode = 'close'; lit = [s.at]; clear(S, c, [room]); go(c, 2.4);
  }
  function greets(m, s) {
    if (!plain_ || calm || !close_) return; if (mode !== 'close') sees(s.p, s.z, s.info, m); s.near = true; hails(s, m); const o = s.tile = lay(s.info, s.at, s.p, {}); fade(s, false, 2.6); tween(0.45, (t) => o.scale.setScalar(1 + 0.55 * mild(t))); clear([s], want, [reach(s, m)]);
  }
  function follows(s, show) {
    s.body = prepare(s.info, true).then((m) => {
      if (s.gone) return null; s.m = m; drive(s); fit(s, false); m.u.uWrap.value = 0; m.wary = s.pos === 'def'; m.home = s.at.clone(); m.face = rest(s); if (m.motion) m.motion.gaze = s.p ? 0 : Math.PI;
      m.root.position.copy(m.home); m.root.rotation.y = m.turn = m.face; scene.add(m.root); s.ready = m.root.visible = true; s.told = true; s.risen = show(m, s); return m;
    }).catch((e) => { console.warn('no model for', s.info.slug, e.message); s.failed = true; return null; });
  }
  function summon(s) {
    const m = s.m, from = calm || !m.clips.summon ? 0 : ACTS.begins(m.card), long = Math.max(play(m, m.clips.summon ? 'summon' : 'idle', 0) - from, 1.3); if (from) m.now.time = from;
    if (plain_ && !calm && s.info.level >= 7 && s.tile) { // the new look: a great one climbs out of his card. He comes up through it, the table hides what is still below; the card lies open under him until he stands
      const o = s.tile, high = m.tall * 1.02; m.u.uGone.value = 0; m.root.position.y = -high; fade(s, false, 2.6); ring(s.at, m.glow, 1.4); tween(0.45, (t) => o.scale.setScalar(1 + 0.55 * mild(t)));
      s.risen = tween(1.15, (t) => { m.root.position.y = -high * (1 - mild(Math.min(1, t * 1.02))) ; }).then(() => { m.root.position.y = m.home.y; }); if (m.clips.summon) after(long - 0.3, () => { if (!s.gone && m.now === m.clips.summon) play(m, 'idle', 0.45); }); return long;
    }
    fade(s, false, ACTS.stays(m.card)); ring(s.at, m.glow, m.wide * 0.75); if (calm) pillar(s.at, m.glow, m.wide * 0.42, m.tall * 1.5); shine(V(s.at.x, 1.5, s.at.z), m.glow, calm ? 12 : Math.max(18, vfx.arrive(m)), 0.9);
    if (!calm && ACTS.rushes(m.card)) { m.root.rotation.y = m.turn = s.p ? 0 : Math.PI; m.spin = 0; after(ACTS.rushes(m.card), () => { if (!s.gone && m.now === m.clips.summon) { m.swing = 7; m.turn = m.face; after(0.8, () => { m.swing = undefined; }); } }); } // he comes along his own column, not through his neighbour, and turns into his place while he brakes
    s.risen = tween(calm ? 0.01 : ACTS.unveil(m.card), (t) => { m.u.uGone.value = 1 - t; });
    if (m.clips.summon) after(long - 0.3, () => { if (!s.gone && m.now === m.clips.summon) play(m, 'idle', 0.45); }); else m.now.time = Math.random();
    return long;
  }
  function leave(s) {
    if (s.story) { s.gone = true; if (s.tile) { scene.remove(s.tile); s.tile.dispose(); } return; } // it goes on in another shape, see story.js
    if (s.kept) { s.gone = true; if (s.tile) { scene.remove(s.tile); s.tile.dispose(); } scene.remove(s.m.root); return; } // it is in the air
    if (s.dived) { s.gone = true; if (s.tile) { scene.remove(s.tile); s.tile.dispose(); } scene.remove(s.m.root); s.m.mixer.stopAllAction(); undress(s.m); return; } // the sea has it already
    s.gone = true; gone(s.id, s.p, s.at.clone().setY(s.m ? Math.min(s.m.tall * 0.5, 1.6) : 0.4), s.m?.glow, s.m ? 0.3 : 0.1); if (s.tile) { if (s.m) { scene.remove(s.tile); s.tile.dispose(); } else burn(s.tile); }
    if (!s.m) return;
    const m = s.m, air = m.lands === undefined ? 0 : Math.max(0, m.lands - clock); going.add(m); if (m.lands === undefined) { ring(m.root.position, m.glow, m.wide * 0.6); sparks(m.root.position, m.tall, m.glow, 40); } // air: struck down, he is still flying
    // One that has learnt how to fall (clip 'defeat') sinks down first and dissolves on the way: a second and a half in all.
    const down = calm ? null : m.clips.fall ?? m.clips.defeat, struck = m.lands !== undefined && !calm, wait = struck ? air + 0.5 : down ? 0.65 : 0; if (struck) after(air + 0.12, () => { m.mixer.timeScale = m.rests ?? 0.4; }); else if (down) { m.bend = m.hug = null; m.mixer.timeScale = Math.max(down.getClip().duration / 1.3, 1); play(m, m.clips.fall ? 'fall' : 'defeat', 0.12); } // struck: he is falling already, see hurl()
    const late = !struck && !down && m.motion?.fall() ? 0.3 : 0; // whoever has no clip for it gives way first (motion.js), then the ash; it takes no longer than before
    tween(0.9 + wait, (t) => { m.u.uGone.value = m.u.uFell.value = Math.max(0, (t * (0.9 + wait) - wait - late) / (0.9 - late)); }).then(() => { going.delete(m); scene.remove(m.root); m.mixer.stopAllAction(); m.root.traverse((o) => { if (o.isMesh) { o.material.dispose(); o.customDepthMaterial?.dispose(); o.skeleton?.dispose(); } }); if (kept && !kept.has(m.card.slug)) keep(kept); });
  }

  // ---- glass: what guards a player, and how it breaks
  const G = 44, splinters = Array.from({ length: G }, () => ({ p: V(0, -50), v: V(), r: V(), w: V(), life: 0, s: 1 }));
  const glass = new THREE.InstancedMesh(new THREE.CircleGeometry(0.2, 3).scale(1, 1.5, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.6, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }), G); glass.frustumCulled = false; glass.renderOrder = 8; scene.add(glass);
  let chip = 0;
  function shatter(at, dir, color, n, force) {
    const across = V(-dir.z, 0, dir.x);
    for (let i = 0; i < n; i++) { const c = splinters[chip = (chip + 1) % G], u = Math.random() * 2 - 1, h = Math.random() * 2.4; c.p.copy(at).addScaledVector(across, u * 1.5).setY(0.1 + h); c.v.copy(dir).multiplyScalar(2 + Math.random() * 6 * force).addScaledVector(across, u * 4 * force).setY(1 + Math.random() * 4 * force); c.r.set(Math.random() * 6, Math.random() * 6, 0); c.w.set(Math.random() * 9 - 4.5, Math.random() * 9 - 4.5, Math.random() * 5); c.life = 0.7 + Math.random() * 0.5; c.s = 0.35 + Math.random() * 0.6; glass.setColorAt(chip, new THREE.Color(color).lerp(new THREE.Color('#fff'), 0.35 + Math.random() * 0.4)); }
    glass.instanceColor.needsUpdate = true;
  }
  // The crest of a player: it rises where the blow will fall when no monster stands in the way, and breaks.
  const crests = new Map(); let crest_ = []; // crest_: the two players' signs, asked for early so that no blank disc is ever shown
  function crest(src, color) {
    if (crests.has(src)) return crests.get(src); const c = document.createElement('canvas'), g = c.getContext('2d'), t = new THREE.CanvasTexture(c), i = new Image(); c.width = c.height = 256; t.colorSpace = THREE.SRGBColorSpace; crests.set(src, t);
    const disc = (r, fill) => { g.fillStyle = fill; g.beginPath(); g.arc(128, 128, r, 0, 7); g.fill(); }; disc(127, '#fff'); disc(116, color); disc(102, '#0003'); disc(98, color);
    i.onload = () => { const k = 176 / Math.max(i.width, i.height); g.drawImage(i, 128 - i.width * k / 2, 128 - i.height * k / 2, i.width * k, i.height * k); t.needsUpdate = true; }; i.src = src; return t;
  }
  // Half to the one who strikes, half to the eye: a disc seen from its edge is no disc.
  const facing = (at, dir) => { const a = Math.atan2(-dir.x, -dir.z), b = Math.atan2(seat.pos.x - at.x, seat.pos.z - at.z); let d = (b - a) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; if (Math.abs(d) > Math.PI / 2) d -= Math.sign(d) * Math.PI; /* its back shows the sign as well */ return a + d * 0.6; };
  // It breaks: sixteen pieces of the disc, with its picture on them, fly on the way the blow went and fall to the floor.
  function crack(at, dir, color, src, k_, force) {
    const R = [0, 0.62, 1.5].map((x) => x * k_), n = 8, pos = [], uv = [], piece = [], yaw = facing(at, dir), jag = Array.from({ length: n }, () => (Math.random() - 0.5) * 0.45), corner = (r, i) => { const a = (i + jag[i % n]) / n * 2 * Math.PI, q = r === 1 ? R[1] * (1 + jag[(i + 3) % n] * 0.6) : R[r]; return [Math.cos(a) * q, Math.sin(a) * q]; };
    for (let i = 0; i < n; i++) for (const ring of [0, 1]) { const a = corner(1, i), b = corner(1, i + 1), c = corner(2, i), d = corner(2, i + 1), m = [(c[0] + d[0]) / 2, (c[1] + d[1]) / 2], l = Math.hypot(...m), e = [m[0] / l * R[2], m[1] / l * R[2]], t = ring ? [a, c, e, a, e, b, e, d, b] : [[0, 0], a, b], mid = t.reduce((x, y) => [x[0] + y[0] / t.length, x[1] + y[1] / t.length], [0, 0]);
      piece.push({ from: pos.length / 3, n: t.length, mid, v: V(dir.x, 0, dir.z).multiplyScalar((1.6 + Math.random() * 2.2) * force).add(V(Math.cos(yaw) * mid[0], 0, -Math.sin(yaw) * mid[0]).multiplyScalar(1.1)).setY(mid[1] * 0.9 + 0.6 + Math.random()), w: V(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).multiplyScalar(9) }); for (const q of t) { pos.push(q[0] - mid[0], q[1] - mid[1], 0); uv.push(q[0] / (3 * k_) + 0.5, q[1] / (3 * k_) + 0.5); } }
    const g = new THREE.BufferGeometry(), rest = Float32Array.from(pos), P_ = new THREE.BufferAttribute(new Float32Array(pos.length), 3), q = V(), turn = new THREE.Quaternion(), spin = new THREE.Quaternion(), base = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw), E_ = new THREE.Euler(); g.setAttribute('position', P_); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    const o = add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: src ? crest(src, color) : null, color: src ? '#fff' : color, transparent: true, side: THREE.DoubleSide, toneMapped: false }))), high = 0.4 + 1.25 * k_; o.frustumCulled = false;
    tween(0.75, (x) => { const t = x * 0.75; for (const p of piece) { const c = q.set(p.mid[0], p.mid[1], 0).applyQuaternion(base), X = at.x + c.x + p.v.x * t, Y = Math.max(0.06, high + c.y + p.v.y * t - 6.5 * t * t), Z = at.z + c.z + p.v.z * t; spin.setFromEuler(E_.set(p.w.x * t, p.w.y * t, p.w.z * t)); turn.copy(base).multiply(spin); for (let i = p.from; i < p.from + p.n; i++) { q.fromArray(rest, i * 3).applyQuaternion(turn); P_.setXYZ(i, X + q.x, Math.max(0.03, Y + q.y), Z + q.z); } } P_.needsUpdate = true; o.material.opacity = x < 0.6 ? 1 : (1 - x) / 0.4; }).then(() => drop(o));
  }
  function guard(at, dir, color, time, src, k_ = 1) {
    const o = add(new THREE.Mesh(new THREE.CircleGeometry(1.5, 48), new THREE.MeshBasicMaterial({ map: src ? crest(src, color) : null, color: src ? '#fff' : color, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }))); o.position.copy(at); o.rotation.y = facing(at, dir);
    tween(time, (t) => { const k = Math.min(1, t * 2.2), e = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2; o.scale.setScalar(Math.max(0.01, e * k_)); o.position.y = 0.4 + 1.25 * e * k_; o.material.opacity = Math.min(1, k * 1.6); }).then(() => drop(o));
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
  // A racer has flames at its back: small and blue the small ones, long and white-hot the great one. They hang on the body and go with it.
  const SPARE = new Set(['kartouche', 'rimbolo']); // single parts of a machine, round and high in the air: their flame leaves the middle of the body
  const plume = new THREE.ConeGeometry(1, 1, 14, 6, true).translate(0, -0.5, 0).rotateX(Math.PI / 2), FIRE = [null, [0.16, 0.45, '#2f7dff', '#a9d4ff'], [0.24, 1.15, '#ff6a12', '#ffd36b'], [0.33, 2.1, '#ff3d8a', '#fff2d8']];
  function drive(s) {
    const m = s.m, g = s.gear ?? 0; if (!m || (m.gear ?? 0) === g) return; const up = g > (m.gear ?? 0) && m.gear; m.gear = g;
    if (!m.jets) {
      m.jets = [-1, 1].map((x) => {
        const o = new THREE.Mesh(plume, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uTime: time, uFade: m.u.uFade, uGone: m.u.uGone, a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, k: { value: 0 } },
          vertexShader: 'varying vec3 at; varying float thick; uniform float uTime; void main() { at = position; float t = -position.z; vec3 q = position; q.xy *= 1. + .25 * sin(t * 9. + uTime * 31.) * t; q.z *= 1. + .13 * sin(uTime * 43.) + .08 * sin(uTime * 71.); vec4 v = modelViewMatrix * vec4(q, 1.); thick = abs(dot(normalize(normalMatrix * normal), normalize(v.xyz))); gl_Position = projectionMatrix * v; }',
          fragmentShader: 'varying vec3 at; varying float thick; uniform vec3 a, b; uniform float k, uFade, uGone; void main() { float t = clamp(1. + at.z, 0., 1.); /* 1 at the far end */ t = 1. - t; float w = (1. - t); gl_FragColor = vec4(mix(a, b, w * w) * (1.2 + 1.6 * w * w), k * w * thick * (1. - uFade) * (1. - smoothstep(0., .5, uGone))); }' }));
        const [wide, deep, tall] = m.card.size, mid = SPARE.has(m.card.slug) ? m.card.look.tall - tall / 2 : tall * 0.3; o.position.set(x * wide * m.k * 0.13, mid * m.k, -deep * m.k * 0.43); o.renderOrder = 6; o.frustumCulled = false; m.root.add(o); return o;
      });
    }
    const f = FIRE[g], from = m.jets[0].scale.z, k0 = m.jets[0].material.uniforms.k.value;
    if (f) for (const o of m.jets) { o.material.uniforms.a.value.set(f[2]); o.material.uniforms.b.value.set(f[3]); }
    tween(calm ? 0.01 : 0.35, (t) => { for (const o of m.jets) { const over = up && !calm ? 1 + 0.9 * Math.sin(Math.PI * t) : 1; o.scale.set(f?.[0] ?? 0.1, f?.[0] ?? 0.1, lerp(from, f?.[1] ?? 0.05, t) * over); o.material.uniforms.k.value = lerp(k0, f ? 1 : 0, t); } });
    if (up && !calm) { const b = m.root.children[0], h = m.tall; tween(0.42, (t) => { const j = Math.sin(Math.PI * t) * (1 - t); b.position.z = 0.55 * j; b.rotation.x = -0.16 * j; }); sparks(m.root.position.clone().setY(h * 0.3), 0.3, f[3], 14, 0.7); shine(m.root.position.clone().setY(h * 0.5), f[2], 16, 0.4); }
  }
  // Tech: what is docked onto a machine. The small one circles it, closer and closer, snaps on and stays there, in its far body, without ink and shadow; at most three are shown (two on a phone).
  const SLOT = [[1, 0.72, 0.35], [-1, 0.72, 0.35], [0, 1.12, 0.1]]; // to the right, to the left and above, as seen from your seat
  function fit(s, fly) {
    const m = s.m, want = (s.hang ?? []).slice(0, small ? 2 : 3); if (!m) return; m.hung ??= []; const melts = s.info.deck === 'Candy'; // a cake that goes into another one becomes a tier, and those stand beside it (tokens.js)
    for (const h of [...m.hung]) if (!want.some((x) => x.id === h.id)) { // thrown off
      m.hung.splice(m.hung.indexOf(h), 1); h.gone = true; if (!h.m) continue; const b = h.m, from = b.root.position.clone(), out = V(Math.sign(from.x || 1) * 1.6, 0.6, 0.4);
      going.add(b); tween(calm ? 0.01 : 0.55, (t) => { b.root.position.copy(from).addScaledVector(out, t); b.root.rotation.z = t * 3; b.u.uGone.value = t; }).then(() => { going.delete(b); m.root.remove(b.root); undress(b); });
    }
    for (const x of want) if (!m.hung.some((h) => h.id === x.id)) {
      const free = [0, 1, 2].find((i) => !m.hung.some((h) => h.slot === i)), h = { id: x.id, slot: free, m: null, at: V(), turn: 0 }; m.hung.push(h); if (melts && (!fly || calm)) continue; if (melts) s.coming = (s.coming ?? 0) + 1; const lands_ = () => { if (melts) s.coming--; }, [a, up, deep] = SLOT[free]; // its tier is there when it arrives
      prepare(x.card, true).then((b) => {
        if (h.gone || s.gone) { lands_(); return undress(b); } const k = clamp(m.tall * 0.56, 1.05, 1.5) / Math.max(b.tall, b.wide), end = V(a * clamp(m.wide * 0.42, 0.75, 1.25), Math.max(m.tall, 1.6) * (m.wide > 3 ? Math.max(up, 1) : up), deep).applyAxisAngle(UP_, -m.face); h.m = b; b.which.far = true; for (const l of b.lines) l.visible = false; for (const o of b.parts) o.castShadow = false; b.lines.length = 0;
        b.root.scale.setScalar(k); b.u.uGone.value = 0; m.root.add(b.root); play(b, 'idle', 0); h.at.copy(end); if (!fly || calm) return;
        const start = Math.atan2(end.x || 0.01, end.z), far_ = Math.max(2, m.wide * 0.9); ring(s.at, m.glow, 1.1);
        tween(0.85, (t) => { const e = 1 - (1 - t) ** 2, w = start + (1 - e) * 7, r_ = lerp(far_, Math.hypot(end.x, end.z), e); h.at.set(Math.sin(w) * r_, lerp(m.tall * 0.35, end.y, e) + Math.sin(Math.PI * t) * 0.3, Math.cos(w) * r_); h.turn = (1 - e) * 7; b.u.uGone.value = Math.max(0, 0.6 - t * 3); })
          .then(() => { lands_(); if (s.gone || h.gone) return; h.at.copy(end); h.turn = 0; const p = b.root.getWorldPosition(V()); sparks(p, 0.2, m.glow, 14, 0.6); shine(p, m.glow, 12, 0.35); if (melts) tween(0.35, (t) => { b.u.uGone.value = Math.max(b.u.uGone.value, t); }).then(() => { if (h.gone) return; h.m = null; m.root.remove(b.root); undress(b); }); });
      }).catch(lands_);
    }
  }
  // They go with the body also when it leaps: held at its heart, not at its zone. Called for every picture.
  const UP_ = V(0, 1, 0), HEART = V(); function carry(m, dt) {
    if (!m.hung?.length) return; m.root.updateMatrixWorld(); const heart = m.root.worldToLocal(HEART.copy(m.heart())); if (!m.heart0 && [m.clips.idle, m.clips.stance].includes(m.now) && m.now.getEffectiveWeight() > 0.98) m.heart0 = heart.clone(); // where its heart is at rest: an ace comes with its parts, and while it unfolds nothing is measured
    for (const h of m.hung) if (h.m) { h.m.mixer.update(dt); h.m.root.position.copy(h.at).add(heart).sub(m.heart0 ?? heart); h.m.root.rotation.y = h.turn - m.face + 0.5; for (const k of ['uFade', 'uDim', 'uFlash', 'uInk']) h.m.u[k].value = m.u[k].value; if (m.u.uGone.value > 0) h.m.u.uGone.value = Math.max(h.m.u.uGone.value, m.u.uGone.value); if (m.hails) h.shy = 1; if (h.shy) { h.m.u.uGone.value = Math.max(m.u.uGone.value, h.shy); if (!m.hails) h.shy = Math.max(0, h.shy - dt * 2); if (!h.shy) h.m.u.uGone.value = m.u.uGone.value; } }
  }
  // Birds that take off: they climb in a turn out of the picture, and only a shadow circles over their zone until they swoop down again. up: by the number of the card.
  const up = new Map(), wing = new THREE.PlaneGeometry(2.7, 2.7).rotateX(-Math.PI / 2);
  const dim = (() => { // a bird seen from below, soft at its edge; its beak points up in the picture
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 128; g.translate(64, 60); g.shadowColor = '#fff'; g.shadowBlur = 3; g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -25);
    for (const k of [1, -1]) { const q = (...l) => g.bezierCurveTo(...l.map((x, i) => (i % 2 ? x : x * k))); if (k < 0) g.moveTo(0, -25); q(3, -21, 4, -17, 4, -13); q(18, -21, 40, -19, 61, 5); q(51, -4, 46, -4, 43, 0); q(37, -8, 31, -7, 28, -3); q(21, -9, 11, -7, 5, 3); q(5, 12, 4, 18, 4, 23); q(7, 30, 10, 36, 11, 43); q(8, 39, 4, 41, 0, 44); }
    g.fill('nonzero'); return new THREE.MeshBasicMaterial({ color: '#05070c', alphaMap: new THREE.CanvasTexture(c), transparent: true, opacity: 0.5, depthWrite: false });
  })();
  async function soar(p, z) {
    const s = field[p][z], left = watch(); if (!s?.m || calm) return; const m = s.m, at = s.at.clone(), a0 = m.root.rotation.y, way_ = p ? -1 : 1; m.turn = undefined; ring(at, '#dff2ff', 1.4); vfx.burst('wind', at.clone().setY(0.4), 0.9, 0.7);
    await tween(0.95, (t) => { const e = t * t, w = e * 4.2; m.root.position.set(at.x + Math.sin(w) * 1.3 * e, 10.5 * e, at.z - way_ * (1 - Math.cos(w)) * 1.1 * e); m.root.rotation.y = a0 + w; m.root.rotation.z = -0.45 * Math.sin(Math.PI * Math.min(1, t * 1.2)); m.root.rotation.x = -0.35 * t; });
    if (left()) return; s.ready = false; s.dived = true; s.kept = true; m.root.visible = false; up.set(s.id, { m, card: s.info, p });
  }
  const shades = new Map(); // the shadows on the ground
  function circling(p, list) {
    for (const [id, x] of up) if (x.p === p && !list.some((o) => o.id === id)) { undress(x.m); up.delete(id); } // it does not come back as itself
    for (const [id, o] of shades) if (o.p === p && !list.some((x) => x.id === id)) { scene.remove(o.mesh); shades.delete(id); }
    for (const x of list) if (!shades.has(x.id)) { const mesh = new THREE.Mesh(wing, dim); mesh.renderOrder = 1; scene.add(mesh); shades.set(x.id, { p, mesh, at: spot(p, x.z), w: x.id % 6 }); }
  }
  function shadows_(dt) { for (const o of shades.values()) { o.w += dt * 0.9; const flap = 0.86 + 0.14 * Math.sin(clock * 5 + o.w); o.mesh.position.set(o.at.x + Math.cos(o.w) * 0.8, 0.03, o.at.z - Math.sin(o.w) * 0.8); o.mesh.rotation.y = o.w; o.mesh.scale.set(0.95 * flap, 1, 0.95); } }
  // Back from the sky, without a card.
  function swoop(s) {
    const old = up.get(s.id); up.delete(s.id); const come = (m) => {
      if (s.gone) return undress(m); s.m = m; m.u.uWrap.value = 0; m.u.uGone.value = 0; m.wary = s.pos === 'def'; m.home = s.at.clone(); m.face = rest(s); if (m.motion) m.motion.gaze = s.p ? 0 : Math.PI; scene.add(m.root); s.ready = m.root.visible = true; play(m, 'idle', 0.2); const side = s.p ? -1 : 1; m.turn = undefined;
      s.risen = tween(calm ? 0.01 : 0.85, (t) => { const e = 1 - (1 - t) ** 2.4; m.root.position.set(s.at.x + 3.2 * (1 - e), 9 * (1 - e), s.at.z + side * 2.4 * (1 - e)); m.root.rotation.set(0.45 * (1 - e), m.face + 1.6 * (1 - e), 0.35 * (1 - e)); }).then(() => { m.root.position.copy(s.at); m.root.rotation.set(0, m.face, 0); m.turn = m.face; if (!s.gone && !calm) ring(s.at, '#dff2ff', 1.5); }); return m;
    };
    s.body = old ? Promise.resolve(come(old.m)) : prepare(s.info, true).then(come).catch(() => { s.failed = true; return null; });
  }
  // Taking aim: a thin steady beam from the ship to the one it means, and a slowly turning reticle under him, for a whole turn. The shot runs down the same line.
  const sights = new Map(), ray = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true).translate(0, 0.5, 0).rotateX(Math.PI / 2), RED = '#ff5a3c';
  const reticle = (() => { const l = [new THREE.RingGeometry(0.93, 1, 48)]; for (let i = 0; i < 4; i++) l.push(new THREE.PlaneGeometry(0.06, 0.34).translate(0, 0.94, 0).rotateZ(i * Math.PI / 2)); const pos = [], idx = []; for (const g of l) { const n = pos.length / 3; pos.push(...g.attributes.position.array); idx.push(...[...g.index.array].map((i) => i + n)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return g.rotateX(-Math.PI / 2); })();
  function target(p, { id, by }) {
    const key = `${p} ${id}`, t = field[1 - p].find((x) => x?.id === id); if (!t || calm) return null;
    if (!sights.has(key)) { const beam = add(new THREE.Mesh(ray, glowing(RED, 1.1, { opacity: 0 }))), spot_ = add(new THREE.Mesh(reticle, glowing(RED, 1.2, { opacity: 0 }))); sights.set(key, { beam, spot: spot_, k: 0, b: 0, w: 0 }); }
    const o = sights.get(key); o.t = t; o.s = field[p].find((x) => x?.id === by) ?? null; return key;
  }
  function aiming(dt) {
    for (const [key, o] of sights) {
      const dead_ = o.over || o.t.gone || !o.t.m, ship = !dead_ && o.s?.m && !o.s.gone && !o.s.hidden; o.b = clamp(o.b + (ship ? dt * 2.2 : -dt * 4), 0, 1); o.k = clamp(o.k + (dead_ ? -dt * 4 : dt * 2.2), 0, 1); if (dead_ && o.k <= 0) { scene.remove(o.beam); scene.remove(o.spot); o.beam.material.dispose(); o.spot.material.dispose(); sights.delete(key); continue; }
      const board = mode === 'board' && !stage_; o.beam.visible = o.spot.visible = board; if (!board || !o.t.m) continue;
      const a = o.s?.m ? o.s.m.root.position.clone().setY(Math.min(o.s.m.tall * 0.6, 1.8)) : null, b = o.t.m.root.position.clone().setY(Math.min(o.t.m.tall * 0.5, 1.5)); o.w += dt * 0.5;
      if (a) { o.beam.position.copy(a); o.beam.lookAt(b); o.beam.scale.set(0.022, 0.022, a.distanceTo(b)); } o.beam.material.opacity = 0.62 * o.b; o.beam.visible = o.b > 0; o.spot.position.copy(o.t.at).setY(0.05); o.spot.rotation.y = o.w; o.spot.scale.setScalar(clamp(o.t.m.wide * 0.5, 0.95, 1.35) * (1.5 - 0.5 * o.k)); o.spot.material.opacity = 0.7 * o.k;
    }
  }
  async function shoot(p, z, q, t) {
    const s = z === null ? null : field[p][z], x = field[q][t], left = watch(); if (!x?.m || calm) return; const a = s?.m ? s.m.root.position.clone().setY(Math.min(s.m.tall * 0.6, 1.8)) : x.at.clone().add(V(1.5, 11, p ? -5 : 5)), b = x.m.root.position.clone().setY(Math.min(x.m.tall * 0.5, 1.5));
    vfx.comet(a, b, 0.34, 0.34, 'light'); await pause(0.34); if (left()) return; ring(x.at, RED, 1.5); sparks(b, 0.4, RED, 16, 0.7); shine(b, RED, 8, 0.4); await pause(0.12);
  }
  // The knots of Topology: a braid of three strands on the ground from the one who bars to the one across, who cannot attack. It ties itself, and opens again.
  const braid = [0, 1, 2].map((i) => { const l = []; for (let q = 0; q <= 26; q++) { const t = q / 26, w = t * Math.PI * 5 + i * 2.0944; l.push(V(Math.sin(w) * 0.36 * Math.sin(Math.PI * Math.min(1, 0.12 + t * 0.88)), 0.09 + 0.055 * Math.cos(w), t)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(l), 52, 0.065, 5); }), ties = new Map(), loop_ = new THREE.TorusGeometry(1.12, 0.075, 6, 40).rotateX(Math.PI / 2), MINT = ['#c4e6dc', '#3fbf9f', '#7fd6bf'];
  function tie(sides) {
    const want = new Map(); for (const p of [0, 1]) for (const z of sides[p].knots ?? []) want.set(`${p} ${z}`, [p, z]);
    for (const [k, o] of ties) if (!want.has(k)) o.over = true;
    for (const [k, [p, z]] of want) { const o = ties.get(k); if (o) { o.over = false; continue; } const g = new THREE.Group(), all = new THREE.Group(); g.position.copy(spot(p, z)).setY(0); g.rotation.y = p ? 0 : Math.PI; for (const [i, geo] of braid.entries()) { const x = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: MINT[i], emissive: MINT[i], emissiveIntensity: 0.06, transparent: true })); g.add(x); } const o_ = new THREE.Mesh(loop_, g.children[1].material); o_.position.copy(spot(1 - p, 4 - z)).setY(0.1); all.add(g, o_); scene.add(all); ties.set(k, { g, all, loop: o_, k: calm ? 1 : 0 }); }
  }
  function tying(dt) {
    for (const [k, o] of ties) { o.k = clamp(o.k + (o.over ? -dt * 2.5 : dt * 1.6), 0, 1); if (o.over && !o.k) { scene.remove(o.all); for (const x of o.g.children) x.material.dispose(); ties.delete(k); continue; } const e = 1 - (1 - o.k) ** 3; o.all.visible = mode === 'board' && !stage_; o.g.scale.set(1, 1, Math.max(0.01, e * (ROW * 2 - 1.1))); o.loop.scale.setScalar(1.5 - 0.5 * smooth(o.k, 0.55, 1)); o.loop.visible = o.k > 0.5; for (const x of o.g.children) x.material.opacity = Math.min(1, o.k * 2) * 0.92; }
  }
  // The tide: a small fish leaps, dives into the board as into water, and comes up as a card that flies to its owner's hand.
  async function dive(p, z, card, wait = 0) {
    const s = field[p][z], left = watch(); if (!s?.m || calm) return; if (wait) await pause(wait); if (left() || s.gone) return;
    const m = s.m, at = s.at.clone(), a = m.root.rotation.y, go_ = V(Math.sin(a), 0, Math.cos(a)), end = at.clone().addScaledVector(go_, 0.7), c = '#4fc3ff'; m.turn = undefined;
    const wet = (o, r) => { ring(o, '#bfeaff', r); after(0.12, () => ring(o, c, r * 0.72)); vfx.burst('water', o.clone().setY(0.25), clamp(m.wide * 0.36, 0.7, 1.3), 1.5); };
    after(0.34, () => { if (!left()) { wet(end, Math.max(1.1, m.wide * 0.5)); shine(end.clone().setY(1), c, 26, 0.5); } });
    await tween(0.72, (t) => { const e = t * t; m.root.position.copy(at).addScaledVector(go_, 0.7 * t).setY(1.5 * Math.sin(Math.PI * Math.min(1, t * 1.25)) - (m.tall + 2.6) * smooth(t, 0.3, 1)); m.root.rotation.x = lerp(-0.35, 1.45, smooth(t, 0.05, 0.62)); m.root.scale.setScalar(1 - 0.12 * e); });
    s.ready = false; s.dived = true; m.root.visible = false; if (left()) return;
    const o = cards.make(card), goal = sky(p); o.rotation.order = 'YXZ'; scene.add(o); ring(end, c, 0.9); vfx.burst('water', end.clone().setY(0.1), 0.6, 0.6);
    await tween(0.62, (t) => { const e = t * t * (3 - 2 * t), up = smooth(t, 0, 0.45); o.position.lerpVectors(end, goal, smooth(t, 0.25, 1)); o.position.y = lerp(-1, 1.7, up) + (goal.y - 1.7) * smooth(t, 0.45, 1); o.rotation.set((p ? -1 : 1) * lerp(1.35, 0.9, e), (p ? Math.PI : 0) + 0.5 * (1 - e), 0); });
    scene.remove(o); o.dispose();
  }
  // A monster uses what it can do: two rings of its own colour run out from under it.
  function power(p, z) { const f = field[p][z]; if (!f?.m) return; const c = new THREE.Color(f.info.accent ?? '#ffffff'); ring(f.at, c, 1.1); pause(0.16).then(() => ring(f.at, c, 1.7)); }
  function ring(at, color, r, time = 0.8) {
    const o = add(new THREE.Mesh(new THREE.RingGeometry(0.955, 1, 72).rotateX(-Math.PI / 2), glowing(color))); o.position.copy(at).setY(0.06);
    tween(time, (t) => { o.scale.setScalar(r * (0.3 + 1.1 * (1 - (1 - t) ** 3))); o.material.opacity = 1 - t; }).then(() => drop(o));
  }
  // The shield answers where it is hit: one upright ring, half turned to the eye.
  function clang(at, dir, color, r) {
    const o = add(new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 56), glowing(color, 1.5, { side: THREE.DoubleSide }))); o.position.copy(at); o.rotation.y = facing(at, dir);
    tween(0.42, (t) => { o.scale.setScalar(r * (0.35 + 0.85 * (1 - (1 - t) ** 3))); o.material.opacity = 0.8 * (1 - t) ** 1.3; }).then(() => drop(o));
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
  let clock = 0, slow = 0, drag = 0, thick = 1, real = 0; const jobs = []; // slow: seconds in which the bodies stand still at a blow; drag: seconds of slow motion (thick) after it
  const linger_ = (k, time) => { thick = k; drag = time; };
  const tween = (time, f) => new Promise((ok) => jobs.push({ from: clock, time, f, ok }));
  const after = (time, f) => tween(time, () => {}).then(f);
  const pause = (time) => tween(time, () => {});

  // ---- camera: the whole table from your seat, or close to what is happening
  let W = 1, H = 1, safe = [0, 0, 0, 0], lens = 32; // lens: the angle a picture is made for; wide ones only for a moment, see through()
  const through = (angle, make) => { const was = lens; lens = angle; try { return make(); } finally { lens = was; } };
  const cam = { pos: V(0, 20, 20), look: V(), shake: 0, roll: 0, kick: V(), fov: 32 }, want = { pos: V(0, 20, 20), look: V(), quick: 3.2, roll: 0, fov: 32 }, seat = { pos: V(), look: V() }, ease_ = { pos: V(0, 20, 20), look: V() }; // ease_: runs ahead of the camera, so that it neither starts nor stops with a jerk
  const jump = () => { ease_.pos.copy(cam.pos); ease_.look.copy(cam.look); };
  // The nearest place from which all points fit between the margins (top, right, bottom, left, in pixels).
  function frame(points, yaw, pitch, m) {
    const dir = V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)), c = new THREE.PerspectiveCamera(lens, W / H, 0.1, 500), mid = new THREE.Box3().setFromPoints(points).getCenter(V());
    const l = -1 + 2 * m[3] / W, r = 1 - 2 * m[1] / W, b = -1 + 2 * m[2] / H, t = 1 - 2 * m[0] / H; let far = 20; const look = mid.clone(), q = V();
    for (let i = 0; i < 24; i++) {
      c.position.copy(look).addScaledVector(dir, far); c.lookAt(look); c.updateMatrixWorld();
      let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
      for (const p of points) { q.copy(p).project(c); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
      const k = Math.max((x1 - x0) / (r - l), (y1 - y0) / (t - b)), half = Math.tan(lens * Math.PI / 360) * far;
      look.addScaledVector(V(1, 0, 0).applyQuaternion(c.quaternion), ((x0 + x1) / 2 - (l + r) / 2) * half * W / H).addScaledVector(V(0, 1, 0).applyQuaternion(c.quaternion), ((y0 + y1) / 2 - (b + t) / 2) * half);
      far *= lerp(1, k, 0.85);
    }
    return { pos: look.clone().addScaledVector(dir, far), look, fov: lens };
  }
  const corners = (x, z0, z1, y = 0) => [V(-x, 0, z0), V(x, 0, z0), V(-x, 0, z1), V(x, 0, z1), V(-x, y, z0), V(x, y, z0)];
  function scale() { renderer.setPixelRatio(Math.min(devicePixelRatio, T.dots) * sharp); composer.setPixelRatio(renderer.getPixelRatio()); renderer.setSize(W, H, false); composer.setSize(W, H); }
  function resize(margins = safe, foot = foot_) {
    safe = margins; foot_ = foot; W = canvas.clientWidth || innerWidth; H = canvas.clientHeight || innerHeight;
    scale(); awake();
    pixel.value.set(2 / W, 2 / H).multiplyScalar(small ? 1.3 : 1.6);
    camera.aspect = W / H; camera.fov = cam.fov = want.fov = lens = W < H ? 38 : 32; camera.updateProjectionMatrix();
    const tall = W < H; sit();
    if (mode === 'board') home(true); else if (mode === 'show') aim(true);
    piles.forEach((s, p) => { for (const k of PILES) if (s[k]) settles(s[k].o, p, k); });
    for (const [p, y] of graves.yards.entries()) if (y) graves.place(p, y.deck, ...plot(p));
  }
  function give(margins) { safe = margins; sit(); if (mode === 'board') home(true); } // the same picture with other margins
  // Your seat. Upright the picture is narrow: there the camera comes as near as those who stand on the table allow.
  let span_ = [0, 0, 0], opening = false; // opening: a card looks for its place, all of them must be in the picture
  function reach_() {
    if (W > H) return [2.5 * PITCH + 0.1, -BACK - 1.5, BACK + 1.5]; let x = 4.7; const deep = [ROW + 2.6, ROW + 2.6];
    for (const s of field.flat()) if (s) x = Math.max(x, Math.abs(s.at.x) + (s.lies || !s.info?.look ? 1.5 : Math.min(2.6, scaleOf(s.info) * s.info.look.wide * 0.55) + 0.3));
    if (opening) x = 2 * PITCH + 1.3; behind.forEach((l, p) => l.forEach((o) => { if (o) { x = Math.max(x, Math.abs(o.at.x) + 1.3); deep[p] = BACK + 1.6; } }));
    return [Math.min(x, 2.5 * PITCH + 0.1), -deep[1], deep[0]];
  }
  const high_ = (s) => { const k = s.info?.look && scaleOf(s.info); return Math.max(s.m?.tall ?? 0, s.m?.high ?? 0, k ? k * Math.max(s.info.look.tall, s.info.look.high ?? 0) : 1.6); }; // up to where he reaches, also when he floats
  function mine_() { const l = field[0].map((s, z) => (s ? spot(0, z).x : null)).filter((x) => x !== null), a = Math.min(...l, l.length ? 9 : -2 * PITCH), b = Math.max(...l, l.length ? -9 : 2 * PITCH), more = Math.max(0, 2 * PITCH - (b - a)) / 2 + Math.max(1.5, ...field[0].map((s) => Math.min(2.2, (s?.m?.wide ?? 0) * 0.45))), high = clamp(Math.max(0, ...field[0].map((s) => (s ? high_(s) : 0))), 1.8, 6.5) * 1.05; return [a - more, b + more].flatMap((x) => [V(x, 0, ROW - 0.9), V(x, 0, ROW + 1.5), V(x, high, ROW)]); } // those of yours who stand there, at least three places wide
  let desk_ = null; // the margins while a price is chosen (?drawer=1): then your own row fills what is left of the picture
  let foot_ = 0; // upright: so many pixels at the foot belong to your life and the button
  function sit() { const r = span_ = reach_(), tall = W < H, at = (up) => frame(corners(...r, 3), 0, tall ? 0.8 : 0.62, tall ? [safe[0] + H * 0.17 - up, safe[1], safe[2] + up, safe[3]] : safe); let s = desk_ ? frame(mine_(), 0, tall ? 0.72 : 0.55, desk_) : at(0); // low enough to look the monsters in the face; upright the table lies further down, near the hand
    // On a short screen the table moves up until your monsters' numbers, and the cards you have set, stand clear of your life and the button; never so far that the rival's numbers come under his.
    if (tall && foot_ && !desk_) { const y = (p, n) => (1 - span(s, [p])[n]) / 2 * H, set = behind[0].some(Boolean); let up = 0; for (let i = 0; i < 3; i++) { const low = Math.min((set ? y(V(0, 0, BACK + 1.4), 1) : y(V(0, 0, ROW + 1.25), 1) + 14) + 4 - (H - foot_), y(V(0, 2.8, -ROW), 3) - 30 - safe[0]); if (low < 1) break; s = at(up += low); } }
    seat.pos.copy(s.pos); seat.look.copy(s.look); }
  // zones: who has to be seen between the margins m. The camera only moves if one of them is not, and then stays until the question is over.
  function desk(m, zones = []) {
    if (!m && !desk_) return; if (m && desk_ && m.every((x, i) => x <= desk_[i] + 2)) return;
    if (m && !desk_) { const l = zones.flatMap((z) => { const s = field[0][z], at = spot(0, z), h = s ? high_(s) : 1; return [V(at.x - 1.1, 0, ROW + 1), V(at.x + 1.1, 0, ROW + 1), V(at.x, h, ROW)]; }), o = l.length && span({ pos: seat.pos, look: seat.look, fov: lens }, l); if (!o || (o[0] >= -1 + 2 * m[3] / W && o[2] <= 1 - 2 * m[1] / W && o[1] >= -1 + 2 * m[2] / H && o[3] <= 1 - 2 * m[0] / H)) return; }
    desk_ = m; sit(); if (mode === 'board') go(seat, 5); }
  function nearer() { if (W > H || desk_) return; const r = reach_(); if (r.every((x, i) => Math.abs(x - span_[i]) < 0.25)) return; sit(); if (mode === 'board') go(seat, 3.4); }
  let mode = 'board', sharp = 1, auto = true, speed = 1, table = 0; // table: counts up when a duel is left or begun; a scene that belongs to the one before stops where it is
  const watch = () => { const now = table; return () => now !== table; };
  const go = (s, quick = 3.2) => { want.pos.copy(s.pos); want.look.copy(s.look); want.quick = quick; want.roll = s.roll ?? 0; want.fov = s.fov ?? lens; want.follow = s.follow ?? null; };
  // The start page: one monster alone on its ground, the camera sways round it. margins: what lies over the picture.
  let star = null, room = safe, view = null;
  const SIZE = { small: [2.4, 2.6], medium: [3, 3.6], ace: [4, 4.6] };
  function aim(now) {
    const s = field[1][2], [w, h] = s?.m ? [s.m.wide, s.m.tall] : SIZE[role(star)], r = Math.max(w * 0.5, 1), at = spot(1, 2);
    view = frame([V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z + r), V(at.x, h * 1.22, at.z)], 0, 0.15, room); sway(); want.quick = 3; if (now) { cam.pos.copy(want.pos); cam.look.copy(want.look); jump(); }
  }
  function sway() { const at = spot(1, 2), a = 0.32 + (calm ? 0 : Math.sin(clock * 0.22) * 0.3); for (const k of ['pos', 'look']) want[k].copy(view[k]).sub(at).applyAxisAngle(V(0, 1, 0), a).add(at); }
  async function show(card, margins) {
    const first = !star; room = margins; if (mode !== 'show') { table++; props.clear(); tokens.clear(); rites.clear(); } mode = 'show';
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
  async function pull() { if (pulling) return; pulling = true; while (queue.length) { const c = queue.shift(); if (queue[0]) file(queue[0], true).catch(() => {}); if (!files.has(c.slug) || !files.get(c.slug).done) await file(c, true).catch(() => {}); if (files.has(c.slug) && !made.has(c.slug) && !field.flat().some((s) => s?.info?.slug === c.slug)) await prepare(c).catch(() => {}); } pulling = false; }
  let kept = null; // whoever else is still turning to ash goes when it is over, see leave()
  let playing = null;
  function keep(slugs, decks) { if (decks) { playing = decks; setTimeout(() => { cards.keep(playing); graves.keep(playing); }, 1500); } kept = new Set(slugs); // the last cards of the duel before are still burning
    const stay = new Set([...slugs, ...field.flat().map((s) => s?.info?.slug), ...[...going].map((m) => m.card.slug)]); for (const k of [...files.keys()]) if (!stay.has(k)) { made.get(k)?.then(undress, () => {}); made.delete(k); forget(k); } }
  function reset() { table++; desk_ = null; sit(); sink(false); for (const x of up.values()) undress(x.m); up.clear(); props.clear(); tokens.clear(); rites.clear(); home(true); }
  function home(now) { turns(now); const back_ = dismiss(); mode = 'board'; waiting = false; lit = null; star = null; if (back_ && !now) { cut({ pos: seat.pos.clone().lerp(seat.look, 0.1), look: seat.look }); back(); } go(seat, 1.8); if (now) { cam.pos.copy(want.pos); cam.look.copy(want.look); cam.fov = want.fov; jump(); camera.position.copy(cam.pos); camera.lookAt(cam.look); camera.updateMatrixWorld(); /* the places on the table lie right before the first picture */ back(); } else after(0.3, () => mode === 'board' && back()); }
  const back = () => { for (const s of field.flat()) if (s) s.away = false; }; // whoever stood in the way turns up again when the camera is out of his reach
  const box = (m, at = m.root.position) => { const r = m.wide / 2 * 0.8; return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, m.tall, at.z)]; };
  const block = (m, at = m.root.position) => { const r = m.wide / 2 * 0.75; return [0, 0.5, 1].flatMap((h) => [[r, 0], [-r, 0], [0, r], [0, -r]].map(([x, z]) => V(at.x + x * (1 - h * 0.4), m.tall * h, at.z + z * (1 - h * 0.4)))); }; // the room it takes up
  // The monster with the table around it and air above, for its entrance; small ones do not fill the screen like a boss.
  const stage = (m) => { const at = m.root.position, r = Math.max(m.wide * 0.75, 2.3), h = Math.max(m.tall * 1.3, 3.2); return [V(at.x - r, 0, at.z), V(at.x + r, 0, at.z), V(at.x, 0, at.z - r), V(at.x, 0, at.z + r), V(at.x, h, at.z)]; };
  const graves = createGraves(reader((_, w) => Math.min(w, T.yard)), { scene, tween, after, add, drop, glowing, small, calm, cards });
  const props = createProps(reader((_, w) => Math.min(w, T.yard)), { scene, small, calm }), tokens = createTokens(scene, { calm }), rites = createRites(scene, { calm }); // spells with a body: relics on the power cards, and what a spell calls up
  // ---- the battle stage. For a fight everybody leaves the zones: the two stand face to face in the middle, yours on the left, and the rest of both sides
  // stands behind them in a loose half circle and looks on. The picture cuts there and back, so nobody slides over the table.
  let pair_ = []; // the two who fight
  let stage_ = 0, shows = 0; // the number of the battle that is on, 0 on the table
  const cut = (c) => { go(c, 3); cam.pos.copy(c.pos); cam.look.copy(c.follow ? c.follow() : c.look); cam.roll = c.roll ?? 0; cam.fov = want.fov; jump(); };
  function muster() {
    stage_ = ++shows; const tall = W < H;
    for (const p of [0, 1]) {
      const side = p ? 1 : -1, l = field[p].filter((s) => s?.m && !s.lies && !s.gone).sort((x, y) => pair_.includes(x) - pair_.includes(y) || y.m.tall - x.m.tall || x.z - y.z); let near_ = 0.12, far_ = 1.02;
      for (const [i, s] of l.entries()) { // of those who look on the tallest stands in the gap between the two, the next outside of them, then in turn; the two themselves leave a place free behind them
        const w = clamp((s.info.look?.wide ?? 2) * s.m.k, 1.7, 4.4), arc = (w + 0.3) / 8.4; let turn;
        if (i % 2 === 0) { turn = near_ + arc / 2; near_ += arc; } else { turn = far_; far_ = turn + arc * 0.8; if (far_ > 1.5) far_ = 0.7; }
        const at = tall ? (p ? V(side * (0.3 + i * 1.9 * (i % 2 ? -0.6 : 0.6)), 0, -6.4 - i * 0.5) : V(i % 2 ? -3.6 : 3.1, 0, 0.9 - i * 1.4)) : V(side * Math.sin(Math.min(turn, 1.45)) * 8.4, 0, 0.6 - Math.cos(Math.min(turn, 1.45)) * 7.6 - chance_(s) * 0.7);
        s.post = at; const m = s.m; m.root.position.copy(at); m.eyes = Math.atan2(-at.x * 0.8, 0.8 - at.z); m.root.rotation.y = m.turn = m.eyes; m.spin = 0; s.away = false; m.u.uFade.value = 0; m.mixer.timeScale = 0.6;
      }
    }
  }
  const chance_ = (s) => { let h = 7; for (const c of `${s.id}`) h = (h * 31 + c.charCodeAt(0)) % 997; return h / 997 - 0.5; }; // the same for everybody who looks on
  function dismiss() {
    beyond.leave(); if (!stage_) return false; stage_ = 0;
    for (const s of field.flat()) if (s?.m) { const m = s.m; m.root.position.copy(s.at); m.root.rotation.x = 0; m.face = rest(s); m.root.rotation.y = m.turn = m.face; m.spin = 0; m.bend = m.hug = null; m.shed = 0; m.mixer.timeScale = 1; s.post = null; if (m.now !== m.clips.idle && m.now !== m.clips.stance) play(m, 'idle', 0.25); }
    for (const m of going) m.root.visible = false; return true;
  }
  const AMBER = new THREE.Color('#ff9a3c'); // instead of a pure red over the whole picture
  // As in an animated film the picture leaves the place for the moments of force: whoever acts is alone before streaks in the colour of the one who strikes.
  // way: 0 they burst from a point (at), 1 they rush past sideways, 2 they rise like a curtain. heat: it goes white. night: it goes dark.
  const beyond = (() => {
    const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { c: { value: new THREE.Color() }, at: { value: new THREE.Vector2() }, w: { value: 1.7 }, t: { value: 0 }, way: { value: 0 }, heat: { value: 0 }, night: { value: 0 }, sg: { value: 1 } },
      vertexShader: 'varying vec2 q; void main(){ q = position.xy; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `precision highp float; uniform vec3 c; uniform vec2 at; uniform float w, t, way, heat, night, sg; varying vec2 q; float h(float n){ return fract(sin(n * 91.345 + 3.1) * 47453.5); }
        float lane(float x, float n, float s, float v, float seed){ float i = mod(floor(x * n), n) + seed, f = fract(x * n), a = h(i), b = h(i + 57.), l = .5 + .5 * sin(s * (1.5 + 3. * b) - t * v * (.6 + b) + a * 40.); return smoothstep(.35, 1., a) * smoothstep(.25, .95, l) * pow(sin(f * 3.14159), 1.3); }
        void main(){ vec2 d = (q - at) * vec2(w, 1.); float r = length(d), x, s, far; if (way < .5) { x = atan(d.y, d.x) / 6.28318 + .5; s = log(r + .12) * 2.4; far = smoothstep(.05, 1.9, r); } else if (way < 1.5) { x = q.y * .5 + .5; s = -sg * q.x * w; far = abs(q.y) * .8 + .12; } else { x = q.x * .5 + .5; s = q.y * 1.2; far = smoothstep(.0, 1.05, abs(q.x - at.x)) ; }
          float a = lane(x, 13., s, 9., 0.), b = lane(x, 37., s, 14., 100.), e = lane(x, 101., s, 22., 300.);
          float gold = smoothstep(.05, .5, min(c.r, c.g) - c.b); vec3 deep = mix(c * c * .9 + c * .1, c * vec3(.95, .36, .25), gold), warm = mix(c, vec3(1.), .16);
          vec3 o = mix(warm * .8, deep * .3, smoothstep(0., .55, far)); o = mix(o, deep * .055, smoothstep(.4, 1., far)); o += mix(deep, c, .5) * (a * .5 + b * .5) * (1. - .3 * far) + mix(c, vec3(1.), .5) * e * .45 - deep * .12 * lane(x, 23., s + 9., 6., 200.); o = mix(o, deep * .02 + o * .14, night);
          gl_FragColor = vec4(mix(o, mix(mix(c, vec3(1.), .72) * 1.12, mix(c, vec3(1.), .3) * .9, smoothstep(.1, 1.7, r)), heat), 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` }));
    o.frustumCulled = false; o.visible = false; o.renderOrder = -2000; scene.add(o); const U = o.material.uniforms; let on = false, who = [], flash = 0, heat = 0, point = null; const rim = new THREE.Color();
    const ink = (k) => { for (const m of who) m.u.uInk.value = k; };
    return {
      get on() { return on; },
      enter(m, l, { way = 0, at = null, sg = 1, hot = 0, night = 0 } = {}) { ink(0); on = o.visible = true; who = l.filter(Boolean); { const s = field.flat().find((x) => x?.m === m) ?? pair_.find((x) => x?.m === m), c = U.c.value.copy(s ? sides[s.p].material.uniforms.c.value : m.glow); if (Math.max(c.r, c.g, c.b) - Math.min(c.r, c.g, c.b) < 0.45 * Math.max(c.r, c.g, c.b)) c.copy(m.glow); const top = Math.max(c.r, c.g, c.b, 0.001); c.multiplyScalar(0.85 / top); if (c.r > 0.8 && c.g < 0.2 && c.b < 0.2) c.g += 0.1; } rim.copy(U.c.value).lerp(new THREE.Color('#fff'), 0.45); U.way.value = way; U.sg.value = sg; U.night.value = night; heat = hot; point = at; flash = 0; },
      warm(to, time) { const a = heat; tween(time, (x) => { heat = lerp(a, to, x); }); },
      strike(time) { flash = time; }, // the blow: dark shapes before the light, by the real clock
      leave() { if (!on) return; ink(0); on = o.visible = false; who = []; flash = 0; },
      step(wall) { if (!on) return; if (mode !== 'close') return this.leave(); if (flash > 0) { flash -= wall; heat = 0.16; } else heat = Math.max(0, heat - wall * 0.5); const k = flash > 0 ? 1 : 0; ink(k); U.heat.value = Math.max(k, heat); U.t.value = real; U.w.value = W / H; if (point) { P.copy(point.isVector3 ? point : point()).project(camera); U.at.value.set(clamp(P.x, -1.2, 1.2), clamp(P.y, -1.2, 1.2)); } else U.at.value.set(0, 0); },
      // Only those who act and what flies through the air is drawn, and the light comes from behind them.
      paint() {
        if (!on) { composer.render(); return; } const off = scene.children.filter((q) => q.visible && !q.isLight && q !== o && (flash > 0 || (q.renderOrder < 7 && q !== bits && q !== glass)) && !who.some((m) => m.root === q)), was = [sun.intensity, fill.intensity, scene.environmentIntensity, lamp.intensity], hue = lamp.color.clone(), from = lamp.position.clone();
        for (const q of off) q.visible = false; sun.intensity *= 0.62; fill.intensity *= 0.55; scene.environmentIntensity *= 0.6; lamp.intensity = 4.2; lamp.color.copy(rim); lamp.position.copy(cam.look).multiplyScalar(2).sub(camera.position).add(S.set(0, 7, 0));
        composer.render(); for (const q of off) q.visible = true; [sun.intensity, fill.intensity, scene.environmentIntensity, lamp.intensity] = was; lamp.color.copy(hue); lamp.position.copy(from);
      },
    };
  })();
  // Streaks of speed: behind the fighters (deep: how far away, in metres) for the moment of the blow, or over the whole picture for a cut.
  const rays = (() => {
    const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color() }, a: { value: 0 }, z: { value: 0 }, at: { value: new THREE.Vector2() }, w: { value: 1.7 }, t: { value: 0 }, way: { value: 0 }, low: { value: -9 }, night: { value: 0 } },
      vertexShader: 'uniform float z; varying vec2 q; void main(){ q = position.xy; gl_Position = vec4(position.xy, z, 1.); }',
      fragmentShader: `uniform vec3 c; uniform vec2 at; uniform float a, w, t, way, low, night; varying vec2 q; float h(float n){ return fract(sin(n * 91.345) * 47453.5); } float v(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
        void main(){ vec2 d = (q - at) * vec2(w, 1.); float r = length(d), u = way > .5 ? q.y * 9. : atan(d.y, d.x) * 9., s = way > .5 ? q.x * w : log(r + .08) * 1.6;
          float n = v(u * 2.3 + 40.) * .5 + v(u * 7.1 + 11.) * .32 + v(u * 19. + t * 5.) * .18, l = smoothstep(.42, .8, n + .16 * sin(s * 3. - t * 26. + n * 20.)), hole = way > .5 ? 1. : smoothstep(.1, .75, r);
          vec3 o = mix(c * .16, c * 1.15, l) + vec3(1.) * smoothstep(.74, .92, n) * .8; gl_FragColor = vec4(mix(mix(c * 1.7 + .5, o, hole), c * .06, night), a * smoothstep(low, low + .5, q.y)); // it rises from the ground without an edge
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` }));
    o.frustumCulled = false; o.visible = false; scene.add(o); let mine = 0; const U = o.material.uniforms;
    return (color, { deep = 0, at = null, way = 0, rise = 0.08, stay = 0.2, fall = 0.15, k = 0.85, dark = 0 } = {}) => {
      if (calm) return; const n = ++mine; o.visible = true; o.renderOrder = deep ? 3 : 99; o.material.depthTest = !!deep; U.c.value.set(color); { const c = U.c.value, share = c.r / (c.r + c.g + c.b + 0.001); if (share > 0.72) c.lerp(AMBER, 0.65); } U.w.value = W / H; U.way.value = way;
      tween(rise + stay + fall, (x) => {
        if (n !== mine) return; const s = x * (rise + stay + fall); U.night.value = s < dark ? 1 : 0; U.a.value = k * Math.min(1, rise ? s / rise : 1) * (1 - smooth(s, rise + stay, rise + stay + fall)); U.t.value = clock;
        if (at) { const v = at.clone().project(camera); U.at.value.set(v.x, v.y); } else U.at.value.set(0, 0); if (deep) { U.z.value = clamp(V(0, 0, -deep).applyMatrix4(camera.projectionMatrix).z, -1, 0.9999); const f = V(0, 0, -1).applyQuaternion(camera.quaternion), g = f.clone().setY(0).normalize(), n = (deep + camera.position.y * f.y) / Math.max(0.2, g.dot(f)); U.low.value = V(camera.position.x + g.x * n, 0, camera.position.z + g.z * n).project(camera).y - 0.02; } else U.low.value = -9;
      }).then(() => { if (n === mine) o.visible = false; });
    };
  })();
  // Who looks on feels the blow: they lean back a moment later the farther away they stand, and the winners' side hops.
  function feel(at, won, strong) {
    if (calm) return; const mine = stage_;
    for (const s of field.flat()) if (s?.m && s.post && !pair_.includes(s)) { const m = s.m, y = s.post.y; after(0.04 + m.root.position.distanceTo(at) / 25, () => tween(0.55, (x) => { if (mine === stage_) m.root.rotation.x = -0.14 * strong * Math.sin(Math.min(1, x * 1.4) * Math.PI) * (1 - x * 0.5); })); if (won === field.findIndex((l) => l.includes(s))) after(0.6 + Math.abs(chance_(s)) * 0.3, () => tween(0.5, (x) => { if (mine === stage_ && !pair_.includes(s)) m.root.position.y = y + Math.abs(Math.sin(x * Math.PI * 2)) * 0.22 * (1 - x * 0.4); })); }
  }
  let angle = -1; // the last place of the camera, never twice the same
  // Behind the fighters: farther than their last tail.
  const past = (at, ...l) => { const f = V(0, 0, -1).applyQuaternion(camera.quaternion); return Math.max(camera.position.distanceTo(at) + 2.6, ...l.filter(Boolean).flatMap((m) => block(m).map((q) => q.sub(camera.position).dot(f) * 1.02 + m.wide * 0.2))); };
  // The outline of a fighter lights up in its own colour while it gathers strength.
  function blaze_(m, k, time) { const a = m.u.uEdge.value; tween(time, (x) => { m.u.uEdge.value = lerp(a, k, x); }); }

  // Whoever stands before the scene fades away: all who are nearer to the camera than it and in the picture, and all who cover a part of it. scene: the points of each one who plays in it, way: where somebody comes from.
  const snap = () => { for (const s of field.flat()) if (s?.m) s.m.u.uFade.value = s.away ? 1 : 0; }; // after a cut nobody is still fading
  function clear(keep, c, scene, way = []) {
    const show = [...scene, ...way].map((q) => span(c, q)), near = Math.min(...show.slice(0, scene.length).map((o) => o[4])) - 0.4;
    for (const s of field.flat()) if (s?.m) {
      const o = span(c, plain_ && s.m.home ? reach(s, s.m) : block(s.m)), seen = o[4] > 0.1 && o[0] < 1 && o[2] > -1 && o[1] < 1 && o[3] > -1, over = show.some((a) => { const w = Math.min(a[2], o[2]) - Math.max(a[0], o[0]), h = Math.min(a[3], o[3]) - Math.max(a[1], o[1]); return w > 0.02 && h > 0.02 && (o[4] < a[4] || w * h > (plain_ ? 0.04 : 0.22) * (a[2] - a[0]) * (a[3] - a[1])); }); // in front of it, or so much of one shape with it that the two look tangled
      s.away = !keep.includes(s) && (o[4] <= 0.1 || (plain_ && seen && (o[0] < -1 || o[2] > 1)) /* nobody is cut by the edge */ || (seen && (over || (!stage_ && o[4] < near))));
    }
  }

  // The end: the winner's strongest monster shows itself once more, and the camera stays with it.
  // The room a monster really needs while it moves: its body at rest, widened by the way its bones travel in this movement (from: which part of it, 0 to 1, is left out).
  function sweep(m, name, from) {
    const bones = []; m.root.traverse((o) => { if (o.isBone) bones.push(o); }); const q = V(), of = () => { m.root.updateMatrixWorld(true); const b = new THREE.Box3(); for (const o of bones) b.expandByPoint(q.setFromMatrixPosition(o.matrixWorld)); return b; };
    m.mixer.stopAllAction(); m.now = null; play(m, 'idle', 0); m.mixer.update(0); const still = of(), body = new THREE.Box3(); for (const o of m.parts) if (o.isSkinnedMesh && !/_fx/.test(o.name)) { /* beams and sparks wait far away until they are needed */ o.computeBoundingBox(); body.union(o.boundingBox.clone().applyMatrix4(o.matrixWorld)); }
    if (body.isEmpty() || still.isEmpty()) return null; const low = still.min.clone().sub(body.min), high = body.max.clone().sub(still.max), all = body.clone(), a = m.clips[name];
    if (a) { play(m, name, 0); for (let k = 0; k <= 8; k++) { a.time = a.getClip().duration * lerp(from, 0.98, k / 8); m.mixer.update(0); const b = of(); b.min.sub(low); b.max.add(high); all.union(b); }
      const x = V(), y = V(); all.getSize(x); body.getSize(y); if (Math.max(x.x, x.z) > Math.max(y.x, y.z) * 1.4 || all.max.y > body.max.y * 1.35) { m.mixer.stopAllAction(); m.now = null; play(m, 'idle', 0); m.mixer.update(0); return body; } // who sweeps in from afar simply stays where it is
      a.time = a.getClip().duration * from; m.mixer.update(0); }
    return all;
  }
  async function triumph(p, z) {
    const s = field[p][z], left = watch(); if (!s?.m || calm) return false; hold++;
    const sharp = dismiss(), m = s.m, r = Math.max(m.wide * 0.5, 1), room = sweep(m, 'summon', 0.4), at = !room ? [V(s.at.x - r, 0, s.at.z), V(s.at.x + r, 0, s.at.z), V(s.at.x, m.tall * 1.3, s.at.z)] : [0, 1].flatMap((h) => [[0, 0.5], [1, 0.5], [0.5, 0], [0.5, 1], [0.12, 0.12], [0.88, 0.88], [0.12, 0.88], [0.88, 0.12]].map(([x, y]) => V(lerp(room.min.x, room.max.x, x), h ? room.max.y : Math.max(0, Math.min(room.min.y, 0.4)), lerp(room.min.z, room.max.z, y)))), turn = m.face + (s.at.x > 0.1 ? -0.42 : 0.42) * (p ? 1 : -1), c = sight(at, [turn, m.face, 2 * m.face - turn, turn + 0.3, turn - 0.3, m.face + 0.8, m.face - 0.8], [0.16, 0.3], W > H && H <= 560 ? [H * 0.06, W * 0.04, H * 0.08, Math.max(W * 0.48, 336) + W * 0.04] : [H * 0.05, W * 0.12, H * 0.42, W * 0.12]); mode = 'close'; lit = [s.at]; for (const o of field.flat()) if (o?.m) o.away = o !== s; // also the winner itself comes back if it had made way for the seals
     if (sharp) cut(c); go(c, 2.6); await pause(0.45); if (left()) return true;
    vfx.arrive(m); ring(s.at, m.glow, m.wide); shine(V(s.at.x, 1.5, s.at.z), m.glow, 20, 1.2); cam.shake = 0.12;
    after(Math.max((m.clips.summon?.getClip().duration ?? 0) * 0.6 - 0.75, 0.3), () => { if (!left() && !s.gone) play(m, 'idle', 0.45); });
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
  // by: the spell itself, if it is one; those with a body of their own call it up (props.js).
  async function cast(what, p, z, by = '') {
    if (calm) return;
    const row = (k) => V(0, 0.8, (p ? -1 : 1) * k), back = lean(what === 'vault' ? V(0, 0.8, 1.6) : what === 'needle' ? low(p, z) : z !== undefined && field[p][z] ? field[p][z].at.clone().setY(1) : row(what === 'arm' || what === 'sap' || what === 'hush' ? 2 : BACK));
    try { await deed(what, p, z, by); } finally { after(what === 'arm' ? 0.45 : 0.3, back); }
  }
  async function deed(what, p, z, by) {
    const s = z === undefined ? null : field[p][z], at = s?.at ?? spot(p, z ?? 2), m = s?.m, h = m ? Math.min(m.tall * 0.5, 1.6) : 0.4, goal = at.clone().setY(h), left = watch(), side = p ? -1 : 1, front = p ? 0 : Math.PI; // front: turned as the monsters of this side look, towards the other
    if (what === 'star') { vfx.comet(V(at.x + 5.5, 10.5, at.z - 4), goal, 0.6, 1.25); await pause(0.58); if (left()) return; vfx.burst('fire', goal, 1.3, 1.5); sparks(goal, 1, '#ffb05a', 40, 1.3); ring(at, '#ff8a3c', 3); shine(goal, '#ff7a2a', 44, 0.6); cam.shake = 0.3; slow = 0.06; await pause(0.12); }
    if (what === 'cinders') { // a rain of fire upon the player: it breaks on the pane before his seat
      const end = V(0, 0, side * (BACK + 0.4)), dir = V(0, 0, side), hot = '#ff8a3c'; guard(end, dir, tint_[p] ?? hot, 0.95, crest_[p], 0.8);
      for (let i = 0; i < 6; i++) { const e = V((i * 2.2 % 6 - 2.5) * 0.62, 0.7 + (i * 1.7 % 3) * 0.5, end.z), t = 0.46, w = i * 0.085; vfx.comet(e.clone().add(V(2.5, 8, -side * 3)), e, t, 0.95, 'fire', w); after(t + w, () => { if (!left()) { vfx.burst('fire', e, 0.8, 0.5); ring(e.clone().setY(0), hot, 1.5); cam.shake = Math.max(cam.shake, 0.08); } }); }
      await pause(0.9); if (left()) return; shatter(end, dir, hot, 26, 0.8); shine(end.clone().setY(1.5), hot, 40, 0.6); cam.shake = 0.22;
    }
    if (what === 'arm' || what === 'sap') { const up = what === 'arm', on = z === undefined ? field[p].filter((f) => f?.m && !f.hidden) : [s].filter((f) => f?.m); if (!on.length) return; if (up && z !== undefined) { if (by !== 'equip' || !(await props.deed('equip', at.clone().setY(0), front, 1, pause))) { vfx.comet(at.clone().setY(9), goal, 0.34, 0.8, 'light'); await pause(0.34); } if (left()) return; vfx.burst('light', goal, 0.9, 0.7); } for (const f of on) { ring(f.at, up ? '#ffd36b' : '#8f5cff', 1.8); hoops(f, up ? '#ffd36b' : '#9a6cff', up, z === undefined ? 0.7 : 1); if (!up) vfx.burst('dark', f.at.clone().setY(0.3), 0.7, 0.4); } await pause(z === undefined ? 0.5 : 0.75); }
    if (what === 'vault') await props.deed('draw', V(0, 0, 0), side > 0 ? 0 : Math.PI, 1, pause);
    if (what === 'gate') { /* always beyond the monster, seen from your seat: it stands before the light */ ring(at, '#ffe2a0', 2.2); await props.deed('revive', V(at.x, 0, at.z - 0.7), 0, 1, pause); }
    if (what === 'storm') { const [a, b] = line(p); vfx.storm(p ? b : a, p ? a : b, 0.75); await pause(0.6); }
    if (what === 'needle') { // one thin bolt, straight down into one card
      const o = low(p, z), top = V(o.x + 0.6, 11, o.z - 0.8), c = '#a9d8ff'; ring(o, c, 0.7); await pause(0.18); if (left()) return; for (let i = 0; i < 2; i++) vfx.arc(top, o.clone().setY(0.1), 'bolt'); vfx.burst('bolt', o.clone().setY(0.3), 0.7, 1.1); sparks(o, 0.5, c, 26, 1); ring(o, c, 1.7); shine(o.clone().setY(1.2), c, 40, 0.4); cam.shake = 0.2; slow = 0.04; await pause(0.16);
    }
    if (what === 'bell') { // twelve o'clock: the bell swings over the middle, and its sound runs over the side of p as rings of light
      const rung = props.deed('hush', V(0, 0, 0), front, 1.25, pause), gold = '#ffd36b'; for (let i = 0; i < 3; i++) after(0.25 + i * 0.34, () => { if (left()) return; ring(V(0, 0, 0), gold, 4.5 + i * 1.6); shine(V(0, 2, 0), gold, 34, 0.5); if (!plain_) cam.shake = Math.max(cam.shake, 0.14); });
      await rung; if (left()) return; for (const f of field[p]) if (f?.m) { ring(f.at, gold, 2); vfx.burst('light', f.at.clone().setY(0.6), 1, 0.8); } if (!plain_) cam.shake = 0.24; await pause(0.2);
    }
    if (what === 'bloom') { const [a, b] = line(p, 0.9); vfx.bloom(a, b, 0.9); shine(V(0, 2, side * BACK), '#ffe2a0', 14, 0.9); await pause(0.45); }
    if (what === 'mirror') { if (by !== 'mirror' || !(await props.deed('mirror', V(at.x, 0, at.z - side * (clamp((m?.deep ?? m?.wide ?? 2) * 0.5, 0.6, 1.6) + 0.7)), side > 0 ? 0 : Math.PI, 1, pause))) { vfx.arc(V(at.x * 0.4, 1.2, -side * BACK), goal, 'bolt'); await pause(0.16); } if (left()) return; shatter(at, V(0, 0, side), '#c9b8ff', 22, 0.8); vfx.burst('light', goal, 1, 0.8); ring(at, '#c9b8ff', 2.4); shine(goal, '#c9b8ff', 34, 0.45); cam.shake = 0.2; await pause(0.1); }
    if (what === 'maw') { if (by === 'pit') await props.deed('pit', at.clone().setY(0), side > 0 ? 0 : Math.PI, clamp((m?.wide ?? 2) / 2.6, 0.85, 1.35), pause); if (left()) return; vfx.burst('dark', at.clone().setY(0.2), 1.3, 1.3); ring(at, '#8f3cff', 2.2); after(0.12, () => ring(at, '#8f3cff', 1.3)); shine(goal, '#7a2bff', 22, 0.6); cam.shake = 0.14; await pause(0.35); }
    if (what === 'hush') { if (by === 'hush' && await props.deed('hush', V(0, 0, 0), side > 0 ? 0 : Math.PI, 1, pause)) await pause(0.12); else if (by === 'dusk') await props.deed('dusk', at.clone().setY(0), front, m ? clamp(Math.max(m.wide / 2.7, (s.info.look?.deep ?? 2) * scaleOf(s.info) / 2.4, m.tall / 2.8), 0.9, 1.45) : 0.9, pause); if (left()) return; for (const f of z === undefined ? field[p] : [s]) if (f?.m) { ring(f.at, '#8f7cff', 1.6); vfx.burst('dark', f.at.clone().setY(0.3), 0.8, 0.4); } await pause(0.35); }
  }

  // Cards that fly out of the hand of p, or out of a graveyard (yard: whose), to where they are needed.
  const throws = (p, held) => (to, time) => { for (const [i, c] of held.entries()) { // they fly out of the hand as cards, side by side, and grow small where they are needed
    const o = cards.make(c), x = i - (held.length - 1) / 2, a = c.yard === undefined ? sky(p).add(V(x * 1.2, -1.4, p ? 1.2 : -1.2)) : (graves.mouth(c.yard) ?? sky(p)).add(V(0, 0.4, 0)); if (c.yard !== undefined) graves.give(c.yard); o.rotation.order = 'YXZ'; scene.add(o);
    const at = (t) => { const e = mild(t); o.position.lerpVectors(a, to, e); o.position.x += x * 0.9 * Math.sin(Math.PI * Math.min(1, t * 1.1)); o.position.y += Math.sin(Math.PI * t) * 0.8; o.rotation.set((p ? -1 : 1) * (0.95 - 0.3 * e), (p ? Math.PI : 0) + x * 0.25 * (1 - e), 0); o.scale.setScalar(0.72 - 0.64 * smooth(t, 0.6, 1)); }; at(0); tween(time, at).then(() => { scene.remove(o); o.dispose(); });
  } };
  // A gear goes into the clock: from its zone, or as a card out of the hand.
  async function feed(p, q, gone) { if (calm) return gone(); hold++; if (typeof q === 'number') return story.feed(p, field[p][q], gone); throws(p, [q])(post(p)[0].setY(0.8), 0.5); gone(); await pause(0.45); }
  // Two of a side become one. The camera comes to them; both rise, circle each other faster and closer, turn to light and meet; the light falls where the new one will stand.
  // Taken apart. to: [{ z, slug }]. False: this one has no clip for it.
  async function part(p, z, to, gone) { const s = field[p][z]; if (calm || !s?.m) return false; hold++; return story.part(p, s, to, gone); }
  async function fuse(p, of, z, gone, close = true, into = null) { // of: the zones they stand on, and for those who come from the hand or a graveyard (yard: whose) their card; into: the card of the one they become
    const two = of.filter((q) => typeof q === 'number'), held = of.filter((q) => typeof q !== 'number');
    const thrown = held.length ? throws(p, held) : null;
    if (calm) return gone(); const left = watch(), on_ = spot(p, z), S2 = two.map((q) => field[p][q]).filter((s) => s?.m), mid = V(S2.length ? clamp(S2.reduce((n, s) => n + s.at.x / S2.length, 0), -PITCH, PITCH) : on_.x, 0, on_.z), high = 2.6, gold = plain_ ? tint_[p] ?? '#ffffff' : '#ffd36b'; hold++; close_ = close; // the new look: rings in the deck's colour, no burst of light, and the camera moves only once, to the one who comes (present)
    if (close && !plain_) { const r = W < H ? 2.6 : 3.4, see = [V(mid.x - r, 0, mid.z), V(mid.x + r, 0, mid.z), V(mid.x, W < H ? 5.6 : 6.4, mid.z), V(mid.x, 0, mid.z + 1.6)], c = sight(see, (p ? [0.35, -0.35, 0, 0.7, -0.7] : [-0.35, 0.35, 0, -0.7, 0.7]), [0.26, 0.4], [H * 0.08, W * 0.1, H * 0.2, W * 0.1]); mode = 'close'; lit = [mid]; clear(S2, c, [see]); go(c, 5.5); await pause(0.45); if (left()) return gone(); }
    if (into && await story.join(p, S2, z, into, gone, thrown)) return; const swift_ = plain_ && close, long = swift_ ? 0.85 : 1.25; thrown?.(mid.clone().setY(high), long - 0.1);
    if (swift_ && into) prepare(into).then((m) => after(0.3, () => { if (!left()) sees(p, z, into, m, S2); })).catch(() => {});
    for (const [i, s] of S2.entries()) { // the figures themselves leave the ground
      const from = s.m.root.position.clone(), a0 = Math.atan2(from.z - mid.z, from.x - mid.x) || (i ? 0 : Math.PI), r0 = Math.max(from.distanceTo(mid), 1.2), h = Math.min(s.m.tall * 0.5, 1.6); s.m.turn = undefined;
      ring(from, gold, 2.2); vfx.bloom(from.clone().add(V(-0.8, 0, 0)), from.clone().add(V(0.8, 0, 0)), 0.8); shine(from.clone().setY(1.5), gold, 16, 1.2);
      tween(long, (t) => { if (s.gone) return; const e = mild(t), a = a0 + e * e * Math.PI * 2.2, q = r0 * (1 - e * 0.72); s.m.root.position.set(mid.x + Math.cos(a) * q, e * (high - h) + 0.2 * Math.sin(t * 9) * (1 - t), mid.z + Math.sin(a) * q * 0.7); s.m.root.rotation.y += 0.04 + e * 0.16; s.m.grow = 1 - 0.4 * smooth(t, 0.55, 1); s.m.u.uFlash.value = smooth(t, 0.35, 1) * 0.4; });
      for (let q = 0; q < 5; q++) after(0.3 + q * 0.18, () => { if (!left() && !s.gone) sparks(s.m.root.position.clone().setY(s.m.root.position.y + h), 0.7, gold, 8, 0.5); });
    }
    await pause(of.length ? long - 0.05 : 0.3); if (left()) return gone(); const top = mid.clone().setY(high); gone(); if (swift_) { for (const [t, w] of [[0, 3.6], [0.12, 2.4]]) after(t, () => ring(on_, gold, w)); return pause(0.1); }
    if (!plain_) { vfx.burst('light', top, 2, 2.2); shine(top, '#ffe9b0', 40, 0.7); } slow = 0.1; for (const [t, w] of [[0, 3], [0.08, 2]]) after(t, () => ring(top.clone(), gold, w)); await pause(0.34); if (left()) return;
    if (!plain_) vfx.comet(top, on_.clone().setY(0.2), 0.32, 1.7, 'light'); await pause(0.33); if (left()) return;
    if (!plain_) vfx.burst('light', on_.clone().setY(0.5), 1.7, 2.2); for (const [t, w] of [[0, 3.6], [0.1, 2.4], [0.2, 1.3]]) after(t, () => ring(on_, gold, w)); if (!plain_) vfx.bloom(on_.clone().add(V(-1.2, 0, 0)), on_.clone().add(V(1.2, 0, 0)), 0.7); slow = 0.06; await pause(0.25);
  }

  // The camera of an entrance: before the monster, a little to its side.
  // All of him, also when he swims or flies: from his card up to where he reaches, and as wide as he is from any side.
  const reach = (s, m) => { const at = m.home, k = scaleOf(s.info), L = s.info.look ?? {}, r = Math.max(m.wide, (L.deep ?? 0) * k) / 2 * (W < H ? 1.2 : 0.95), h = Math.max(m.tall, k * (L.high ?? 0)) * 1.04; return [0, 0.5, 1].flatMap((y) => [[r, 0], [-r, 0], [0, r], [0, -r]].map(([x, z]) => V(at.x + x, h * y, at.z + z))); };
  function hero(s, m = s.m, room = null) {
    const o = (s.at.x > 0.1 ? -0.5 : 0.45) * (s.p ? 1 : -1), side = W < H ? 0.06 : 0.13;
    const own = eyes_(s) !== null, a = s.at.x > 0.1 ? -1 : 1; if (plain_) return sight(room ?? block(m), own ? [0, a * 0.2, -a * 0.2, a * 0.45, -a * 0.45, a * 0.7, -a * 0.7] : [o * 0.5, -o * 0.5, o, -o, 0, o * 1.6, -o * 1.6].map((y) => m.face + y), [0.12, 0.2, 0.33], W < H ? [H * 0.2, W * 0.06, H * 0.22, W * 0.06] : [H * 0.11, W * 0.05, H * 0.13, W * 0.05]); // the new look: near and low, he fills the picture
    return sight(stage(m), [o, -o, o * 0.4, -o * 0.4, o * 2, o * -2, o * 3, 0].map((y) => m.face + y), [0.33, 0.48], [H * 0.2, W * side, H * 0.26, W * side], { see: block(m) });
  }
  const told = (p, z) => !!field[p][z]?.told; // he came in the way of his deck and stands there already
  // Show one monster as it arrives. Returns when the camera may go back.
  async function present(p, z, long = true, onRise) { // onRise: the monster stands there now
    const s = field[p][z], left = watch(); if (!s) return; hold++;
    await Promise.race([s.body, new Promise((ok) => setTimeout(ok, long ? 8000 : 1500))]); // a slow connection never stops the duel
    if (!s.m || left()) return; if (s.told) { onRise?.(); if (!s.near || !long) return pause(0.2); s.near = false; await pause(s.info.slug === 'campanorex' ? 0.5 : 0.85); /* his bell strikes next */ if (!left()) home(); return; } // it has just been seen coming; near: the camera is still with him
    if (s.up) await Promise.race([s.up, pause(0.9)]); if (left()) return; onRise?.();
    const time = Math.max(s.m.clips.summon?.getClip().duration ?? 0, 1.5);
    if (long && !calm) { hails(s, s.m); const room = plain_ && s.info.level >= 7 ? reach(s, s.m) : null, c = hero(s, s.m, room); mode = 'close'; lit = [s.at]; clear([s], c, [room ?? block(s.m)]); go(c, plain_ ? 1.9 : 4); s.m.mixer.setTime(0); play(s.m, s.m.clips.summon ? 'summon' : 'idle', 0); }
    await pause(long ? (eyes_(s) !== null || (plain_ && !calm && s.info.level >= 7) ? Math.min(time + 0.35, 2.1) : time + 0.35) : Math.min(time, 0.9));
    if (long && !left()) home();
  }

  // Thrown back by a blow: off its feet, leaning over, slower than the world around it.
  // The beaten one goes the way the blow went, and touches the ground before he turns to ash. how: ACTS.force(). m.lands: when he touches it; his own fall begins there, see leave().
  function hurl(m, dir, how, might, near = false) { // near: to the side of the eye, because the one who struck him would hide him
    if (how === 'roll' && (calm || m.rank === 'ace')) how = 'hold'; // nobody turns a colossus over
    const from = m.root.position.clone(), light = { small: 1.2, medium: 1, ace: 0.62 }[m.rank], clip = calm ? null : m.clips.fall ?? m.clips.defeat, own = !calm && !m.clips.fall && m.clips.defeat, way = dir.clone(); // 'defeat' lays him down by itself, 'fall' only brings him to his knees
    if (how === 'side') { const e = seat.pos.clone().sub(from).setY(0), l = [1, -1].map((s) => V(dir.x * 0.64 - dir.z * 0.77 * s, 0, dir.z * 0.64 + dir.x * 0.77 * s)); way.copy((l[0].dot(e) < l[1].dot(e)) !== near ? l[0] : l[1]); }
    const [far, high, air, wait] = { push: [0.9 + 0.8 * might, 0.55, 0.44, 0], down: [0.25, 0, own ? 0.16 : 0.3, 0], up: [0.6 + 0.3 * might, 1.4, 0.62, 0], side: [1.1 + 0.3 * might, 0.25, 0.4, 0], hold: [0.5 + 0.3 * might, 0.12, 0.3, 0.18], roll: [0.45, 0, 0.66, 0.03], pull: [-1.1 - 0.5 * might, 0.3, 0.42, 0.02], bound: [0, 0, 0.8, 0] }[how], long = !own && m.card.look?.deep > 0.95 * m.card.look?.tall, flat = m.rank === 'ace' ? -0.9 : -1.3, end = (long ? -0.12 : own ? (how === 'down' || how === 'bound' ? -0.1 : -0.5) : flat) * (calm ? 0.4 : 1) * (how === 'pull' ? -0.7 : 1), roll = (long ? -flat : how === 'side' ? 0.45 : 0) * (calm ? 0.4 : 1) * (Math.sign(way.x * dir.z - way.z * dir.x) || 1); // a long body rolls on its side, or it would stand on its tail. // his own fall lays him down, without one he tips over
    m.lands = clock + wait + air; if (how === 'down') m.motion?.squeeze(-1.1); m.mixer.timeScale = 0.25;
    if (clip) { const d = clip.getClip().duration, to = own ? 0.58 : 0.42; m.bend = m.hug = null; play(m, own ? 'defeat' : 'fall', 0.12); clip.time = d * 0.14; m.mixer.timeScale = d * (to - 0.14) / (wait + air + 0.12); m.rests = d * (1 - to) / 1.1; } // such clips stand about at first: he is past that, and on the floor when he lands
    if (how === 'roll') { // the jaws hold him and turn over once: he goes round with them, about the line of the bite, and only then he is thrown aside
      const high_ = Math.min(m.tall * 0.42, 0.85), low = Math.max(0, m.tall - 2 * high_), across = V(-dir.z, 0, dir.x);
      after(wait, () => tween(air, (x) => { const q = clamp(x / 0.72, 0, 1), a = Math.PI * 2 * q * q * (3 - 2 * q), z = Math.max(0, (x - 0.72) / 0.28); m.root.position.copy(from).addScaledVector(across, high_ * Math.sin(a)).addScaledVector(dir, far * light * z).setY((high_ + low / 2) * (1 - Math.cos(a)) + z * (1 - z) * 0.8); m.root.rotation.z = a; m.root.rotation.x = end * z; }).then(() => { m.root.rotation.z = 0; m.root.position.y = 0; vfx.dust(m.root.position, m.wide * 0.3, 0.45 * light); })); return;
    }
    after(wait, () => tween(air, (x) => { const e = 1 - (1 - x) ** 1.5; m.root.position.copy(from).addScaledVector(way, far * light * e).setY(from.y * (1 - x) + 4 * x * (1 - x) * high * light); const t = x * air, k = how === 'bound' ? x * x : t < 0.06 ? 0.4 * t / 0.06 : 0.4 + 0.6 * (t - 0.06) / Math.max(0.01, air - 0.06), upright = own ? 1 - THREE.MathUtils.smoothstep(x, 0.75, 1) : 1; m.root.rotation.x = end * k * upright; m.root.rotation.z = roll * k * upright; }).then(() => { m.root.position.y = 0; vfx.dust(m.root.position, m.wide * 0.3, 0.45 * light); }));
  }
  // The way home shows the weight: the small ones spring, the middle ones step back, the great ones walk and the table feels it.
  // Whoever flies or drives turns its nose home first and swings round on its place; nobody slides backwards.
  function walk(m, from, to, over = () => false) { // over: the battle has ended, he stands on his zone again
    const near = (m.clips.walk && !ACTS.hovers(m.card) && m.mid ? m.heart().setY(0) : from).distanceTo(to) < 0.6, flies = ACTS.hovers(m.card) && !near && !calm, [time, hop, steps] = { small: [0.46, 0.4, 1], medium: [0.58, 0.22, 1], ace: [0.95, 0.13, 2] }[m.rank], home_ = Math.atan2(to.x - from.x, to.z - from.z), stride = !calm && !near && m.clips.walk && m.card.clips.walk?.stride * m.k, b = m.bend, h = m.hug, k = h?.k ?? 0;
    const back = (stride && m.clips.attack?.isRunning() && ACTS.turned(m.card)) || 0, legs = stride && !ACTS.hovers(m.card), w_ = ACTS.swings(m.card, m.rank), a0 = m.root.rotation.y; // back: he has struck with his tail and does not look straight at the enemy
    const blow = legs && m.clips.attack?.isRunning() ? m.clips.attack : null, off = blow && m.mid ? own_(m).sub(m.mid).setY(0) : null, begin = from.clone(), left = () => { const w = blow.getEffectiveWeight(), c = Math.cos(m.root.rotation.y), s = Math.sin(m.root.rotation.y); return V((off.x * c + off.z * s) * w, 0, (off.z * c - off.x * s) * w); }; if (off) begin.add(left()); // where his own clip has carried him, there he sets off: as far as it fades out the way takes over, nobody is pulled back
    if (flies || stride) { m.turn = home_; m.swing = w_; } if (!stride && m.now === m.clips.attack) play(m, 'idle', 0.45); if (blow && !(off && m.clips.back && ACTS.backs(m.card))) { if (m.now !== blow) m.now.stop(); m.now = blow; play(m, 'walk', 0.25); } else if (stride && !blow) play(m, 'walk', 0.15); if (!calm) tween(0.45, (x) => { if (b) b.off = x; if (h) h.k = k * (1 - x); }).then(() => { if (m.bend === b) m.bend = null; if (m.hug === h) m.hug = null; }); else m.bend = m.hug = null; // what was drawn out to the enemy comes back with the body. stride: metres of the model for one round of the clip; it runs just as fast as he moves, so no foot slides and no fin beats for nothing
    if (blow && off && m.clips.back && ACTS.backs(m.card)) { // the heavy ones give ground backwards: a shallow curve, tail first, the eyes on the enemy, and the heading changes only by the little to how he stands
      const pace = m.card.clips.back.stride * m.k, clip_ = m.clips.back.getClip().duration, h0 = a0 + back, turn = Math.atan2(Math.sin(m.face - h0), Math.cos(m.face - h0)), way = begin.distanceTo(to), T = Math.max(clamp(way * clip_ / (1.3 * pace), 1.35, 2), Math.abs(turn) / (back ? 1.22 : 1.4)), g = 0.08, z_ = 0.2, s_ = (x) => { const v = 1 / (1 - (g + z_) / 2); return x < g ? v * x * x / (2 * g) : x > 1 - z_ ? 1 - v * (1 - x) ** 2 / (2 * z_) : v * (x - g / 2); }; // off at once, out of the swing of the blow, and softly down; the rhythm of the steps lies in the clip
      const a = V(-Math.sin(h0), 0, -Math.cos(h0)).multiplyScalar(way * 0.7), z = V(-Math.sin(m.face), 0, -Math.cos(m.face)).multiplyScalar(way * 0.7), at = (e) => begin.clone().multiplyScalar(2 * e ** 3 - 3 * e * e + 1).addScaledVector(a, e ** 3 - 2 * e * e + e).addScaledVector(to, 3 * e * e - 2 * e ** 3).addScaledVector(z, e ** 3 - e * e); let was = begin.clone(), t0 = 0; m.turn = undefined; m.spin = 0;
      const TURNS = Math.max(2, Math.round(2 * way / pace)); // who stands broadside after his blow (back) takes a piece of the turn with every step, all the way home
      if (m.now !== blow) m.now.stop(); m.now = blow; play(m, 'back', 0.35);
      return m.going = tween(T, (x) => { if (over()) return; const e = s_(x), here = at(e), dt = (x - t0) * T; m.root.rotation.y = h0 + turn * (back ? e - 0.35 * Math.sin(TURNS * Math.PI * 2 * e) / (TURNS * Math.PI * 2) : e) - back * blow.getEffectiveWeight(); if (m.now === m.clips.back && dt > 0) m.mixer.timeScale = clamp((here.distanceTo(was) / dt + Math.abs(turn) / T * m.card.look.deep * m.k * 0.12) / pace * clip_, 0.6, blow.getEffectiveWeight() > 0.02 ? 1.1 : 2.6); was = here; t0 = x; m.root.position.copy(here).setY(0).sub(left()); }).then(() => { m.going = null; m.swing = undefined; m.turn = m.face; m.spin = 0; if (m.now === m.clips.back) { m.mixer.timeScale = 1; play(m, 'idle', 0.35); } });
    }
    const way = begin.distanceTo(to), clip_ = stride && m.clips.walk.getClip().duration, lead = legs ? clamp(2.4 / w_, 0.22, 0.5) : 0, go = near ? 0.45 : legs ? clamp(way * clip_ / (1.7 * stride), time, 1.45) : stride ? clamp(way * clip_ / (2 * stride), time * 1.35, 1.7) : flies ? time * 1.35 * Math.sqrt(9 / w_) : time, long = go + lead * 1.3, half = legs ? m.card.look.deep * m.k * 0.22 : 0; // a heavy one with short steps takes longer, or his clip would have to run faster than legs can. Who walks turns first, then goes, then turns to the front again, and steps all the while (lead)
    const trip = tween(long, (x) => { if (over()) return; const q = clamp((x * long - lead * 0.55) / go, 0, 1), e = q * q * (3 - 2 * q); if ((flies || stride) && (legs ? x * long > long - lead * 1.75 : x > 0.62)) m.turn = m.face; if (stride && m.now === m.clips.walk) m.mixer.timeScale = legs ? clamp((6 * q * (1 - q) * way / go + Math.min(6, Math.abs(m.spin ?? 0)) * half) / stride * clip_, 0.7, 2.8) : clamp(6 * q * (1 - q) * way / long / stride * clip_, 0.5, 3); m.root.position.lerpVectors(begin, to, e).setY(near || flies || stride ? 0 : Math.abs(Math.sin(x * Math.PI * steps)) * hop); if (off) m.root.position.sub(left()); }).then(() => { m.going = null; m.swing = undefined; if (stride && m.now === m.clips.walk) { m.mixer.timeScale = 1; play(m, 'idle', 0.3); } }); if (stride) m.going = trip; return trip;
  }

  // Whoever flies a curve himself at the end of his blow is carried home while his nose points there; what is left of the turn he flies out over his own place.
  function curve(m, s) {
    m.mixer.timeScale = Math.min(m.mixer.timeScale, 1.05); // a wide curve takes its time
    const [t0, t1] = ACTS.circles(m.card), own = m.clips.attack, from = m.root.position.clone(), long = Math.max(0.1, (m.card.clips.attack.seconds - (own.at_ ?? own.time)) / (m.mixer.timeScale || 1)), b = m.bend; let last = 0;
    return m.going = tween(long, (x) => { if (s.gone || m.now !== own) return; const q = x < 1 ? clamp((own.time - t0) / (t1 - t0), last, 1) : 1, e = q * q * (3 - 2 * q); last = q; if (b) b.off = e; if (q > 0) { m.swing = 4.5; m.turn = m.face; } m.root.position.set(from.x + (s.at.x - from.x) * e, 0, from.z + (s.at.z - from.z) * e); })
      .then(() => { m.going = null; if (s.gone) return; if (m.bend === b) m.bend = null; m.swing = undefined; if (m.now !== own) return; m.root.position.copy(s.at); m.mixer.timeScale = 1; m.turn = m.face; play(m, 'idle', 0.3); });
  }

  // One attack. a, b: [player, zone] or b = null for a blow at the rival. fall: who is destroyed. close: bring the camera down.
  // harm: how much life it costs; it decides how heavy the blow looks. linger: more blows of this side may follow, the camera waits for them.
  let brawl = 0; // how many fights are being shown just now
  async function duel_(...a) { for (let i = 0; on && veil > 0.03 && !bare && i < 30; i++) await pause(0.1); brawl++; try { return await fight(...a); } finally { brawl--; } } // nobody strikes in the dark
  let hold = 0, waiting = false, cheer = 0; // cheer: how excited the stands are
  const FILM = false; // the film-like scenes with cuts, streaks and flashes: off, they gave a player a headache
  async function fight(a, b, { fall = [], close = true, harm = 0, linger = false, final = false, crest: mark_, onAct, onHit, onFall } = {}) {
    hold++; waiting = false; const weight = Math.min(1, harm / 2800);
    const A = field[a[0]][a[1]], B = b && field[b[0]][b[1]], left = watch();
    await Promise.race([Promise.all([A?.body, B?.body]), new Promise((ok) => setTimeout(ok, 8000))]);
    if (left()) return; if (!A?.m) { onHit?.(); return; }
    if (B?.up) { await Promise.race([B.up.then(() => B.risen), pause(1.3)]); if (left()) return; } // just turned over: first it stands there whole
    if (A.m.going || B?.m?.going) { await Promise.race([Promise.all([A.m.going, B?.m?.going]), pause(1.8)]); if (left() || !A.m) return; } // whoever is still on his way home gets there first
    const m = A.m, t = B?.m, might = clamp((m.card.atk - 500) / 2700, 0, 1), info = m.card.clips.attack, melee = m.card.range === 'melee', k = m.k, speed = clamp(info.hit / ACTS.beat(m.card), m.rank === 'ace' ? 1 : 1.15, 2.2), girth = melee && t && ACTS.grabs(m.card) * k; // whoever strikes, the blow falls soon after the tap
    const staged = FILM && close && !calm, tall = W < H, first = staged && !stage_; pair_ = [A, B]; if (first) muster(); const battle = stage_, over = () => stage_ !== battle || left();
    let end = B ? B.at.clone() : V(A.at.x * 0.4, 0, (a[0] ? 1 : -1) * (field[1 - a[0]].some(Boolean) ? BACK + 1.6 : ROW + 1.8)), dir = V().subVectors(end, A.at).normalize(); if (staged) dir = (tall ? V(0.7, 0, -1) : V(1, 0, -0.1)).normalize().multiplyScalar(a[0] ? -1 : 1);
    // He runs in a straight line; so that he does not hide the one he hits the eye leans further to the side (below).
    // The blow lands on the shield, not behind it, and the body stays outside: that is how far away it stops. Nobody steps back to strike.
    const L = m.card.look, shield = t ? (t.card.look?.guard ?? t.wide / t.k * 0.25) * t.k : 0, far = staged ? (tall ? 5.2 : 7) : end.distanceTo(A.at);
    // If he falls it goes into his body, if he holds its foremost point (look.tip) meets the shield.
    const lost = fall.includes('b'), holds = t && !lost, slim_ = t && lost && melee && !staged ? ACTS.slim(m.card, t.tall) : [0, 0], into = (ACTS.into(m.card) + slim_[0]) * k, blowAt = (melee ? (!girth && L?.tip) || (m.card.reach ?? 3.2) : 6) * k, inside = L && melee ? (L.body + L.deep * 0.3) * k : 0, reach = girth ? Math.min(blowAt, far) : melee || staged ? Math.min(holds ? Math.max(blowAt + shield * 0.9, inside + shield * 0.8) : Math.max(blowAt - 0.1, inside) - into, far) : far; // whoever shoots stays where he is if (staged) end = V(0, 0, 0.6).addScaledVector(dir, reach / 2);
    const stand = end.clone().addScaledVector(dir, -reach).add(V(-dir.z, 0, dir.x).multiplyScalar(slim_[1] * k)), begin = staged ? stand.clone().addScaledVector(dir, melee ? (tall ? -1.3 : -2.4) : 0) : A.at.clone(), post = B && (staged ? end.clone() : B.at), face = Math.atan2(dir.x, dir.z);
    const sg = dir.x > 0 ? 1 : -1; // to which side of the picture he strikes
    const def = t?.m?.clips?.defend ?? t?.clips.defend, G = t?.card.clips.defend, wait = def ? Math.max(0, G.guard[0] + 0.1 - info.hit) : 0, late = def ? Math.max(0, info.hit - (G.guard[0] + G.guard[1]) / 2) : 0, wait_ = wait;
    const ends = !t ? 'direct' : fall.includes('b') && fall.length < 2 ? 'kill' : fall.includes('a') && fall.length < 2 ? 'back' : 'hold', great = staged && m.rank === 'ace' && !A.grand; let shots = null, turn = 0; if (great) A.grand = true;
    if (staged) {
      for (const s of field.flat()) if (s) s.away = false;
      const two = [block(m, stand), t ? block(t, end) : [end, end.clone().setY(2.2)]], m2 = [H * 0.16, W * 0.07, H * 0.12, W * 0.07], wait = tall ? [0.42, 0.55] : [0.09, 0.16, 0.26];
      const shot = (points, yaws, pitch = wait, mar = m2, roll = 0, pair) => Object.assign(sight(points, yaws, pitch, mar, { see: two.flat(), pair }), { roll: calm ? 0 : roll }), both = [...box(m, stand), ...(t ? box(t, end) : two[1])];
      { let n; do n = Math.floor(Math.random() * 4); while (n === angle); angle = n; } const y0 = [-0.4, -0.17, 0.17, 0.4][angle], side = V(-dir.z, 0, dir.x);
      const yaw = tall ? [0.12, -0.2, -0.45, 0.4, -0.7] : ends === 'hold' ? [0.72, 0.5, 0.3].map((x) => x * sg) : ends === 'direct' ? [1.1, 0.9, 0.7, 0.4].map((x) => x * sg) : ends === 'back' ? [0.14 * sg, 0.3 * sg, 0] : [y0, y0 * 0.5, -y0 * 0.5, -y0, 0];
      turn = yaw[0]; shots = { clash: shot([...both, ...(ends === 'direct' ? [end.clone().addScaledVector(side, 1.6), end.clone().addScaledVector(side, -1.6), end.clone().setY(3)] : []), ...box(m, tall ? begin : begin.clone().lerp(stand, 0.6))], yaw, tall ? [0.42, 0.56, 0.7] : wait, m2, tall ? 0 : ends === 'direct' ? 0.05 * sg : 0, tall ? two : undefined) };
      { // The shots of force. He looks to the side he strikes to, his target back at him, so that everybody knows who is who although each is alone.
        const upper = (m, at, low) => { const r = m.wide / 2 * 0.62; return [low, 1].flatMap((h) => [[r, 0], [-r, 0], [0, r], [0, -r]].map(([x, z]) => V(at.x + x * (1.1 - h * 0.45), m.tall * h, at.z + z * (1.1 - h * 0.45)))); }, side_ = (his, mine_) => (sg > 0 ? [his, mine_] : [mine_, his]);
        const pane = [0, 2.9].flatMap((y) => [end.clone().addScaledVector(side, 1.5).setY(y), end.clone().addScaledVector(side, -1.5).setY(y)]);
        shots.alone = through(tall ? 52 : 46, () => frame(upper(m, begin, 0.3), face - 0.62 * sg, -0.13, [H * (tall ? 0.2 : 0.08), W * (tall ? 0.03 : 0.16), H * (tall ? 0.26 : 0.02), W * (tall ? 0.03 : 0.16)])); shots.alone.roll = -0.05 * sg;
        { // from where the blow goes: a runner grows until he fills the picture, a shot flies past the lens. The eye stays on his face.
          const face_ = () => m.heart().setY(m.root.position.y + m.tall * (melee ? 0.66 : 0.55)), wide_ = tall ? 74 : 60, ahead = melee && L ? Math.min(L.nose ?? 0, L.body + L.deep * 0.55) * k : m.wide * 0.25, near = ahead + m.tall * (tall ? 0.5 : 0.42) / Math.tan(wide_ * Math.PI / 360);
          const pos = (ends === 'direct' ? stand.clone().addScaledVector(dir, Math.max(reach + 1.1, ahead + m.tall * 0.62)) : melee ? stand.clone().addScaledVector(dir, near) : end.clone().addScaledVector(dir, 0.6)).addScaledVector(side, melee ? 0.7 : ends === 'direct' ? 2.6 : 1.1).setY(Math.max(0.5, m.tall * (melee ? 0.55 : 0.34))), gap = pos.distanceTo(stand) - ahead;
          shots.rush = { pos, look: face_(), follow: face_, fov: melee && t ? wide_ : clamp(360 / Math.PI * Math.atan(m.tall * (tall ? 0.85 : melee ? 0.56 : 0.66) / gap), 26, 72), roll: 0.08 * sg };
        }
        if (t) { shots.wary = through(tall ? 50 : 42, () => frame(upper(t, end, 0.3), face + Math.PI + 0.55 * sg, -0.1, [H * (tall ? 0.22 : 0.1), W * (tall ? 0.04 : 0.16), H * (tall ? 0.26 : 0.04), W * (tall ? 0.04 : 0.16)])); shots.wary.roll = 0.05 * sg; }
        if (t) { // Who strikes may stand in the foreground, but he must not fill it: from the side then, and from farther off.
          const [r, l] = side_(tall ? 0.04 : 0.08, tall ? 0.16 : 0.36), mid = stand.clone().addScaledVector(dir, L ? L.body * k : 0), long = L ? L.deep * k / 2 : m.wide / 2, broad = L ? L.wide * k / 2 : m.wide / 2, guard_ = [0.2, 1].flatMap((h) => [-1, 1].map((v) => end.clone().addScaledVector(dir, -shield).addScaledVector(side, v * t.tall * 0.45).setY(t.tall * h))), him = [0, m.tall * 0.9].flatMap((y) => [-1, 1].flatMap((u) => [-1, 1].map((v) => mid.clone().addScaledVector(dir, u * long).addScaledVector(side, v * broad).setY(y)))); let least = 9;
          for (const [i, [a, more]] of [[0.8, 0], [1.05, 0], [1.3, 0], [1.05, 1], [1.35, 1]].entries()) {
            const c = through(tall ? 54 : 48, () => frame([...upper(t, end, 0.08), ...(tall ? guard_ : []), ...(more ? [mid.clone().setY(m.tall * 0.9), mid.clone().addScaledVector(dir, -long * 0.4)] : [])], face + Math.PI + (tall ? a - 0.2 : a) * sg, -0.06, more ? [H * 0.12, W * 0.08, H * 0.1, W * 0.08] : [H * (tall ? 0.22 : 0.12), W * r, H * (tall ? 0.26 : 0.08), W * l]));
            const p = span(c, him), q = span(c, box(t, end)), x = (n) => clamp(n, -1, 1), share = p[4] < 0.8 ? 1.5 : (x(p[2]) - x(p[0])) * (x(p[3]) - x(p[1])) / 4, over_ = Math.max(0, Math.min(p[2], q[2]) - Math.max(p[0], q[0])) / Math.max(0.01, q[2] - q[0]), bad = Math.max(0, share - 0.3) * 2 + over_ * 0.7 + i * 0.07;
            if (bad < least) { least = bad; shots.taken = c; }
          }
          shots.taken.roll = -0.04 * sg;
        }
      }
      if (!tall && (ends === 'back' || (ends === 'kill' && (m.rank === 'ace' || Math.random() < 0.4)))) { // over the shoulder of the one who struck, from where he covers the other least
        const goal = end.clone().addScaledVector(dir, ends === 'kill' ? 2 : 0), him = block(m, stand), it = block(t, goal); let least = 9;
        for (const x of [-0.75, -0.55, -0.95, -0.4]) { const c = shot([...him, ...box(t, goal)], [x * sg], [0.08], [H * 0.14, W * 0.08, H * 0.08, W * 0.08], ends === 'back' ? -0.07 * sg : 0), p = span(c, him), q = span(c, it), cover = Math.max(0, Math.min(p[2], q[2]) - Math.max(p[0], q[0])) / (q[2] - q[0]) + c.bad * 0.2; if (cover < least - 0.12) { least = cover; shots.after = c; } }
        if (least > 0.75) delete shots.after;
      }
      if (shots.after?.bad > 6) delete shots.after;
      m.turn = undefined; if (t) t.turn = undefined; m.spin = 0; if (t) t.spin = 0;
      if (first) { // everybody is there: the two sides, and the two who step forward
        m.root.position.copy(begin); m.root.rotation.y = face; if (t) { t.root.position.copy(end); t.root.rotation.y = face + Math.PI; }
        const all = field.flat().filter((s) => s?.m && !s.lies).flatMap((s) => box(s.m)); mode = 'close'; lit = [V(-6, 0, -1.5), V(6, 0, -1.5)];
        const wide = shot([...all, ...two.flat()], [turn, turn * 0.5, 0, -turn * 0.5].map((x) => clamp(x, -0.3, 0.3)), tall ? [0.5, 0.6] : [0.2, 0.28], [H * 0.12, W * 0.03, H * 0.1, W * 0.03]); cut(wide); rays(m.glow, { way: 1, rise: 0, stay: 0.05, fall: 0.2, k: 1 }); go({ pos: wide.pos.clone().lerp(shots.clash.pos, 0.3), look: wide.look.clone().lerp(shots.clash.look, 0.3) }, 1.6); await pause(0.62); if (left()) return;
      } else { // the next one: the picture goes straight to him
        lit = [V(-6, 0, -1.5), V(6, 0, -1.5)]; mode = 'close'; m.root.position.copy(begin); m.root.rotation.y = face; if (t) { t.root.position.copy(end); t.root.rotation.y = face + Math.PI; }
      }
      shots.show = (c) => { beyond.leave(); cut(c); clear([A, B], c, two); snap(); };
      // He alone: the camera climbs up his body while he gathers his strength.
      const c = shots.alone, low = { ...c, pos: c.pos.clone().setY(c.pos.y - m.tall * 0.12), look: c.look.clone().setY(c.look.y - m.tall * 0.3) }; beyond.enter(m, [m], { way: 2, sg, night: final ? 0.6 : 0 }); cut(low); go(c, great ? 3 : 4.5); blaze_(m, 0.5, 0.3);
      await pause(Math.max(great ? 0.45 : 0, 0.62 - (wait_ + info.hit - 0.46))); if (left()) return;
    }
    m.mixer.timeScale = speed; if (t) t.mixer.timeScale = speed;
    if (close && !calm && !staged) { // the eye stays where the player sits and only leans in: no cut, no turn, no roll
      const flies = t && !girth && fall.includes('b') ? [end.clone().addScaledVector(dir, 1.5), end.clone().addScaledVector(dir, 1.5).setY(t.tall * 0.8)] : [], room_ = [block(m, melee ? stand : begin), t ? [...block(t, end), ...flies] : [end.clone().setY(0), end.clone().setY(2.4)]], mar = tall ? [H * 0.26, W * 0.1, H * 0.28, W * 0.1] : [H * 0.2, W * 0.2, H * 0.14, W * 0.2], least = seat.pos.distanceTo(seat.look) * (tall ? 0.5 : 0.4);
      const top_ = melee && L?.high > 1.15 * L.tall ? [stand.clone().setY(L.high * k * 1.1 + 0.35)] : !melee && L?.high > 1.15 * L.tall ? [A.at.clone().setY(L.high * k * 1.1 + 0.35)] : []; // whoever leaps keeps air above him
      const lean_ = (y, pitch, more = []) => { const c = frame([...room_.flat(), ...top_, ...more], y, pitch, mar), far_ = c.pos.distanceTo(c.look); if (far_ < least) c.pos.sub(c.look).multiplyScalar(least / far_).add(c.look); return c; };
      let c, best = 9, from_ = null; // whoever stands in front must not hide the other when the blow lands: the eye leans further to the side then, or looks more from above
      const front = [block(m, stand), room_[1]], hide = (c) => { const [p, q] = front.map((x) => span(c, x)), [f, h] = p[4] < q[4] ? [p, q] : [q, p]; return Math.max(0, Math.min(f[2], h[2]) - Math.max(f[0], h[0])) * Math.max(0, Math.min(f[3], h[3]) - Math.max(f[1], h[1])) / Math.max(1e-4, (h[2] - h[0]) * (h[3] - h[1])); };
      const mid = end.clone().lerp(stand, 0.5), across = (c) => { const x = c.pos.x - mid.x, z = c.pos.z - mid.z; return Math.abs(x * dir.x + z * dir.z) / Math.hypot(x, z); }; // 0: both in profile, 1: one of them only from behind
      for (const y of melee ? [0.4, -0.4, 0.58, -0.58, 0.76, -0.76, 0.95, -0.95] : [0.4, -0.4, 0.22, -0.22, 0.56, -0.56]) for (const up of [0, 0.1]) { const o = lean_(y, (tall ? 0.74 : 0.6) + up), bad = (t ? hide(o) : 0) + 0.7 * across(o) + 0.25 * Math.abs(y) + 0.4 * up; if (bad < best - 0.02) { best = bad; c = o; from_ = [y, (tall ? 0.74 : 0.6) + up]; } }
      if (melee) c = lean_(...from_, block(m, A.at.clone().lerp(stand, 0.2))); // one lean for the whole fight: wide enough for his run, at rest when the blow falls
      go(c, clamp(2.3 * speed / (wait + info.hit), 2, 3.4));
      // Whoever hides the fight fades: he who stands before one of the two, before the place where they meet or before the way of the shot, and he who stands so close behind that both look like one.
      mode = 'close'; { const spot_ = end.clone().addScaledVector(dir, holds ? -shield : 0), side_ = V(c.pos.z - c.look.z, 0, c.look.x - c.pos.x).normalize(), tall_ = t ? Math.max(t.tall, 1.6) : 2.6, place = (at, w, h) => [-1, 1].flatMap((v) => [0.3, h].map((y) => at.clone().addScaledVector(side_, v * w).setY(y))), fat = melee && L ? [block(m, stand.clone().addScaledVector(dir, L.body * k))] : [];
        const two = [...room_, ...fat, place(spot_, 1.1, tall_), ...(melee ? [] : [1 / 3, 2 / 3].map((x) => place(A.at.clone().lerp(end, x), 0.5, 1.9)))].map((q) => span(c, q)), size = (q) => Math.max(1e-4, (q[2] - q[0]) * (q[3] - q[1])), cut_ = (q, o) => Math.max(0, Math.min(q[2], o[2]) - Math.max(q[0], o[0])) * Math.max(0, Math.min(q[3], o[3]) - Math.max(q[1], o[1]));
        const broad = (s) => { const q = s.m, r = q.wide / 2; return [0.1, 0.9].flatMap((h) => [-1, 1].map((v) => q.root.position.clone().addScaledVector(side_, v * r).setY(q.tall * h))); };
        for (const s of field.flat()) if (s?.m) { const o = span(c, block(s.m)), w = span(c, broad(s)), beside = B && s.p === B.p; s.away = s !== A && s !== B && two.some((q, i) => { const before = o[4] < q[4] - 0.3; if (before) return cut_(q, o) > 0.18 * Math.min(size(q), size(o)) || cut_(q, w) > 0.3 * size(q); return cut_(q, o) > (beside && i === 1 ? 0.6 : 0.26) * Math.min(size(q), size(o)); }); } }
    }
    if (girth) { const l = t.card.look, own = l ? (l.wide + l.deep) / 4 * t.k : t.wide / 2, H = m.hug = { at: end, r: girth, more: clamp(own * 0.95, 0.55, 2.4) + 0.12 * k - girth, k: 0 }, h = info.hit / speed; after(wait / speed, () => tween(h * 0.6, (x) => { H.k = x * x * (3 - 2 * x); })); }
    else { const keep = 0.9 * k, room = reach - (holds ? shield * 0.9 : -0.1), free = reach - (holds ? shield * 0.8 : 0), deep_ = holds ? 0 : into, ratio = Math.min(blowAt > room + deep_ + 0.05 ? (room - keep) / (blowAt - keep) : 1, inside > free + deep_ + 0.05 ? (free - keep) / (inside - keep) : 1); if (melee || staged) m.bend = { dir, keep, ratio: clamp(ratio, 0.2, 1), tip: Math.min(blowAt, room), dip: t && !calm ? ACTS.stoop(m.card, k, t.tall) : 0 }; // what it throws up ahead of its foremost point (rings, bursts) comes back to there
      else { const S = ACTS.shot(m.card.slug), keep = S.from * k, long = Math.max(0.8, reach - (holds ? shield * 0.95 : -0.1) - keep), high = t ? Math.min(t.tall * 0.45, 1.7) : 1.4; m.bend = { dir, keep, ratio: Math.max(0.2, long / ((S.end - S.from) * k)), slope: (name) => (high - S.high(name) * k) / long }; } }
    const goal = end.clone().addScaledVector(dir, holds && !girth ? -shield * 0.9 : 0).setY(t ? Math.min(t.tall * 0.45, 1.7) : 1.4);
    // The defend move plays on every attack, whatever the position.
    if (def) { t.turn = Math.atan2(-dir.x, -dir.z); if (staged) blaze_(t, 0.5, 0.25); after(late / speed, () => play(t, 'defend', 0.12)); }
    await pause(wait / speed); if (left()) return;
    m.mid = own_(m); m.off = 0; play(m, 'attack', 0.12); m.turn = !staged && melee ? Math.atan2(end.x - A.at.x, end.z - A.at.z) : face; onAct?.(info.hit / speed);
    if (!calm) { const h = info.hit / speed; vfx.charge(m, Math.max(0.12, melee ? h - Math.min(h * 0.62, 0.55) : h - 0.28)); } // what flies is in the clip of every shooter
    const hit = info.hit / speed, from = begin.clone(), [runs_, early] = (!staged && melee && ACTS.paces(m.card)) || [0, 0], run = staged ? Math.min(hit, 0.5) : girth ? hit : runs_ || Math.min(hit * 0.62, { small: 0.42, medium: 0.5, ace: 0.6 }[m.rank]), turn_ = stand.clone().addScaledVector(dir, -Math.min(2.6, from.distanceTo(stand) * 0.5)), leap = staged ? { small: 0.75, medium: 0.5, ace: 0.4 }[m.rank] : ACTS.leap(m.card);
    const lunge = after(melee ? hit - run - early : 0, () => tween(melee ? (staged ? run - 0.14 : girth ? hit * 0.42 : run * 0.92) : Math.min(hit * 0.7, 0.6), (x) => { const e = staged ? 1 - (1 - x) ** 2 : melee && !calm ? dash(x) : x * x * (3 - 2 * x), at = m.root.position; if (staged || !melee) at.lerpVectors(from, stand, e); else { const g = 1 - e; at.copy(from).multiplyScalar(g * g).addScaledVector(turn_, 2 * g * e).addScaledVector(stand, e * e); const q = x * x * (3 - 2 * x), px = (1 - q) * (turn_.x - from.x) + q * (stand.x - turn_.x), pz = (1 - q) * (turn_.z - from.z) + q * (stand.z - turn_.z); if (px * px + pz * pz > 0.01) m.turn = x > 0.7 ? face : Math.atan2(px, pz); } at.setY(melee ? Math.sin(x * Math.PI) * leap : 0); }).then(() => { if (staged && melee && !over()) { puff(stand); if (m.rank === 'ace') cam.shake = Math.max(cam.shake, 0.06); } }));
    if (!t && !calm) after(Math.max(0, hit - 0.55), () => { if (!left()) guard(end, dir, tint_[1 - a[0]] ?? m.glow, Math.min(hit, 0.55), mark_, melee ? 1 : 1.25); });
    if (staged && t && hit > 1.1) after(hit - 0.46 - 0.4, () => { if (over()) return; const c = shots.wary; beyond.enter(t, [t], { way: 1, sg: -sg, night: final ? 0.6 : 0 }); cut(c); go({ ...c, pos: c.pos.clone().lerp(c.look, 0.14) }, 3); }); // a long wind-up: a look at the one it is meant for
    if (staged) { // the blow comes at the picture until it fills it, then the one who takes it, alone
      after(Math.max(0, hit - 0.46), () => { if (over()) return; const c = shots.rush, near = { ...c, pos: c.pos.clone().lerp(m.heart(), melee ? 0.04 : 0.1) }; beyond.enter(m, [m], { way: 0, at: () => m.heart(), sg, night: final ? 0.6 : 0 }); cut(c); go(near, 5); if (final) linger_(0.45, 0.5); });
      if (t) after(Math.max(0.05, hit - 0.16), () => { if (over()) return; const c = shots.taken; beyond.enter(m, [m, t], { way: 0, at: goal, sg, hot: melee ? 0 : 0.5, night: final ? 0.75 : 0 }); if (!melee) beyond.warm(0, 0.09); cut(c); go({ ...c, pos: c.pos.clone().lerp(c.look, 0.1) }, 3); if (final) linger_(0.4, 0.4); });
    }
    if (!melee && !calm && !staged && !ACTS.leans(m.card)) for (const [at_, how] of [[hit * 0.3, -0.7], [hit - 0.24, 1.4], [hit, -0.8]]) after(Math.max(0, at_), () => { if (!left() && !A.gone) m.motion?.heave(dir.x, dir.z, how); }); // back, into the shot, and the recoil
    await pause(hit); await lunge; if (left()) return;
    const at = goal, stay_ = { small: 0.12, medium: 0.15, ace: 0.24 }[m.rank] + ACTS.dwells(m.card) + (ACTS.through(m.card) ? 0.1 : 0); // how long the one who struck stays before he goes home: only until the other has reacted, longer if his blow has a second half; the eye stays a moment longer (below)
    if (!girth) m.mixer.timeScale = clamp((info.seconds - info.hit) / (stay_ + 0.89), 0.9, 1.9);
    if (/spark|bolt|glow|light|fire/.test(element(m.card))) sparks(at, 0.6, m.glow, Math.round(8 + 14 * might), 1); if (!calm) vfx.strike(m, at, dir, might, !holds); shine(at, m.glow, 6 + might * 9, 0.4);
    if (t && ACTS.force(m.card) === 'down' && !m.parts.some((o) => o.skeleton?.bones.some((b) => /^fx_?(ring|wave)/.test(b.name)))) ring(end, m.glow, 1.1 + 1.3 * might, 0.5); // only a blow from above goes through the floor, and only if its clip does not show that itself
    if (holds && !girth && !calm) clang(at, dir, t.glow, clamp(shield * 0.7, 0.7, 1.7));
    if (!t && !calm) { crack(end, dir, tint_[1 - a[0]] ?? m.glow, mark_, melee ? 1 : 1.25, 0.7 + weight * 0.8); shatter(end, dir, tint_[1 - a[0]] ?? m.glow, 6, 0.6 + weight * 0.4); wave(end, dir, m.glow, weight); } // the wave runs on to him
    cheer = lost || !t ? 1 : 0.6; if (staged) { beyond.strike(lost || !t ? 0.1 : 0.06); after(0.16, () => { if (!over()) shots.show(shots.after ?? shots.clash); }); after(0.25, () => { blaze_(m, 0, 0.4); if (t) blaze_(t, 0, 0.4); }); }
    if (staged) { // the heavier the blow, the longer the bodies stand still and the more the camera feels it
      const boss = m.rank === 'ace', firm = /LIGHT|THUNDER|WIND/.test(m.card.attribute) ? 1.25 : 1; slow = (ends === 'back' ? 0.08 : ends === 'hold' ? (boss ? 0.16 : 0.11) : ends === 'direct' ? 0.13 + weight * 0.1 : boss ? 0.23 : 0.12) * firm; m.jolt = 0.03; if (t) t.jolt = boss ? 0.08 : 0.05;
      cam.shake = (ends === 'direct' ? 0.1 + weight * 0.12 : ends === 'kill' ? (boss ? 0.18 : 0.08) : ends === 'hold' ? 0.08 : 0.03) * (small ? 0.65 : 1); cam.kick.copy(dir).multiplyScalar(ends === 'direct' ? 0.5 : boss ? 0.3 : 0.13); feel(at, ends === 'kill' || ends === 'direct' ? a[0] : ends === 'back' ? 1 - a[0] : -1, boss || weight > 0.6 ? 1 : 0.6);
      if (ends === 'hold') after(0.02, () => linger_(0.3, 0.22)); if (ends === 'direct') after(0.02, () => linger_(0.4, 0.14));
      if (ends === 'kill') after(0.17, () => { if (!over()) linger_(0.55, 0.35); });
      if (ends === 'back') after(0.03, () => { linger_(0.3, 0.3); blaze_(t, 1, 0.1); blaze_(m, 0, 0.1); });
    } else if (!calm && (holds || !ACTS.through(m.card))) after(0.05, () => { if (!left()) slow = (melee ? 0.03 + 0.11 * might : 0.02 + 0.05 * might) + (holds ? 0.03 : 0); }); // the bodies stop just after the touch, what flies flies on
    if (t) t.motion?.push(dir.x, dir.z, girth ? 0.3 : (lost ? 1.5 : 0.8) + weight * 0.5); if (melee) m.motion?.squeeze(-0.3); // a body gives way to a blow
    if (melee && !holds && !girth && !calm && !fall.includes('a')) { const on_ = ACTS.through(m.card); if (on_) { const s = m.root.position.clone(); tween(0.62, (x) => { if (!A.gone) m.root.position.copy(s).addScaledVector(dir, on_ * k * (1 - (1 - x) ** 1.6)); }); } } // who falls, or nobody, does not stop a chariot
    // Three endings: the shield holds, the shield breaks and its owner is thrown back, or the blow comes back and throws the attacker home.
    const beaten = fall.includes('a');
    if (t && !calm) { t.u.uHitBy.value.copy(m.glow); tween(0.25, (x) => { t.u.uHit.value = 0.9 * (1 - x) ** 1.5; }); }
    if (holds) { // the shield swells, its owner gives way a little and comes back, the one who struck rebounds
      const give = (0.25 + 0.65 * might) * { small: 1.2, medium: 1, ace: 0.8 }[t.rank], tip = 0.035 + 0.087 * might; if (!girth) after(0.06, () => tween(0.75, (x) => { const e = x < 0.16 ? Math.sin(x / 0.16 * Math.PI / 2) : 1 - THREE.MathUtils.smoothstep(x, 0.16, 1); t.root.position.copy(post).addScaledVector(dir, give * e); if (!calm) t.root.rotation.x = -tip * e; })); // a moment after the touch, or nobody sees that they touched
      if (!calm) tween(0.3, (x) => { t.shed = -0.18 * Math.sin(x * Math.PI); }).then(() => { t.shed = 0; });
      if (melee && !girth && !beaten && !calm) { const s = m.root.position.clone(); after(0.12, () => tween(0.24, (x) => { if (!A.gone) m.root.position.copy(s).addScaledVector(dir, -0.25 * k * x * x * (3 - 2 * x)); })); }
      if (girth && !calm) after(0.3, () => { const H = m.hug; if (left() || !H) return; t.motion?.squeeze(0.9); tween(0.3, (x) => { H.k = 1 + 0.35 * Math.sin(x * Math.PI / 2); }); }); // he throws the coil off
    }
    if (lost && !calm) shatter(at.clone().setY(0), dir, t.glow, Math.round(10 + 12 * might), 0.7 + 0.4 * might);
    const grip = lost && !calm && t.rank !== 'ace' ? ACTS.gripped(m.card) : null, jaw = grip && m.root.getObjectByName(grip[0]);
    if (jaw) { // he hangs in the jaws, goes with them wherever they shake him, and is thrown only when they open
      m.root.updateMatrixWorld(true); const s = t.root.position.clone(), heart = t.heart().clone(), up_ = heart.y - s.y, tooth = jaw.worldToLocal(heart.clone()), bite_ = V(0, tooth.length() * grip[2], 0); t.lands = clock + grip[1] + 0.44; t.mixer.timeScale = 0.6; tween(0.2, (x) => { t.shed = x; });
      let x_ = 0; m.prey = () => { if (left() || A.gone) return; const q = jaw.localToWorld(tooth.clone().lerp(bite_, THREE.MathUtils.smoothstep(x_, 0, 0.25))); t.root.position.set(q.x, Math.max(0, q.y - up_), q.z); }; // called when the head has moved, or he would lag a picture behind it
      tween(grip[1], (x) => { x_ = x; t.root.rotation.z = 0.35 * Math.sin(x * Math.PI * 5) * (1 - x); }).then(() => { m.prey = null; t.root.rotation.z = 0; if (!left()) hurl(t, dir, 'push', might); });
    } else if (lost) { tween(0.2, (x) => { t.shed = x; }); if (girth) t.motion?.squeeze(-0.9); hurl(t, dir, girth ? 'bound' : ACTS.force(m.card), might, ACTS.through(m.card) > 0); }
    if (t && beaten) after(staged ? 0.2 : 0.12, () => { if (left() || A.gone) return; const back = dir.clone().negate(), goal = m.heart(), gap = goal.distanceTo(at) > 3; if (gap && !calm) vfx.fly(t, at, goal, 0.16); after(gap ? 0.16 : 0, () => { if (left() || A.gone) return; if (!calm) { vfx.strike(t, m.heart(), back, clamp((t.card.atk - 500) / 2700, 0, 1), true); slow = staged ? 0.14 : 0.05; if (staged) { m.jolt = 0.05; rays(t.glow, { deep: past(m.heart(), m, t), at: m.heart(), rise: 0.02, stay: 0.22, dark: 0.06 }); } } hurl(m, back, 'push', 1); }); });
    if (final && staged) { slow = 0.34; drag = 0; } onHit?.(project(at));
    await pause(beaten && t ? (staged ? 0.62 : 0.42) : 0.24); if (left()) return; if (jaw) await pause(grip[1]); if (left()) return;
    if (lost && B) { field[b[0]][b[1]] = null; leave(B); onFall?.('b'); }
    if (beaten) { field[a[0]][a[1]] = null; leave(A); onFall?.('a'); }
    else if (melee && !staged && !calm && ACTS.circles(m.card)) curve(m, A);
    else {
      after(girth ? Math.max(info.seconds / speed - hit - 0.5, 0.1) : stay_, () => { if (A.gone || (staged && over())) return; const s = m.root.position.clone(); if (staged || !m.clips.walk) play(m, 'idle', 0.45); m.turn = staged ? m.eyes : m.face; walk(m, s, staged ? A.post ?? A.at : A.at, staged ? over : undefined).then(() => { m.mixer.timeScale = 1; }); });
    }
    if (t && !lost) after(Math.max(((G?.seconds ?? 1) - (G ? info.hit + wait - late : 0)) / speed - 0.3, 0.2), () => { if (B.gone || (staged && over())) return; t.mixer.timeScale = 1; play(t, 'idle', 0.45); if (staged) return; t.turn = t.face; });
    await pause(staged ? (lost ? 0.85 : 0.6) : close ? (girth ? 0.6 : 0.12) + stay_ + 0.12 : 0.25); if (left()) return;
    if (final && close && !calm) { await pause(0.55); return; } // the winner takes over from here
    if (close && linger && mode === 'close') { const mine = hold; waiting = true; after(1.3, () => { if (mine === hold && mode === 'close' && !left()) home(); }); } else if (close) home();
    await pause(linger ? 0.1 : close ? 0.25 : 0.2);
  }

  // Where no shadows are drawn, a soft dark spot lies under everybody; all of them are one drawing.
  const under_ = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color() }, a: { value: 0.5 } }, vertexShader: 'varying vec2 q; void main(){ q = position.xz * 2.; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'uniform vec3 c; uniform float a; varying vec2 q; void main(){ float d = max(0., 1. - length(q)); gl_FragColor = vec4(c, a * smoothstep(0., .75, d)); }' }), 24); under_.frustumCulled = false; under_.renderOrder = 1; under_.visible = false; scene.add(under_);
  // Where the shadow lies: under the body, also when the clip carries it metres away from its place. y: how high it is above the way it stands.
  const at_ = V(), own_ = (m) => { const o = m.root.position, r = m.root.rotation.y, c = Math.cos(r), s = Math.sin(r), h = m.heart(true).sub(o); return h.set(h.x * c - h.z * s, h.y, h.x * s + h.z * c); }; // where its heart is, seen from itself. m.mid: the same while it stood, set when a fight begins
  function under__(m) {
    const o = m.root.position; if (!m.mid) return at_.copy(o); const on = m.now === m.clips.attack; m.off = clamp((m.off ?? 0) + (on ? 0.2 : -0.05), 0, 1); if (!m.off) { m.mid = null; return at_.copy(o); }
    const h = own_(m).sub(m.mid).multiplyScalar(m.off), r = m.root.rotation.y, c = Math.cos(r), s = Math.sin(r); return at_.set(o.x + h.x * c + h.z * s, o.y + Math.max(0, h.y), o.z - h.x * s + h.z * c);
  }
  function spots() {
    let n = 0; if (!T.shadow) for (const m of [...field.flat().map((s) => s?.ready && s.m), ...going]) if (m && n < 24) { const k = (1 - m.u.uGone.value) * (1 - m.u.uFade.value), at = under__(m), high = 1 / (1 + Math.max(0, at.y) * 0.5), r = Math.min(m.wide, 3.4) * 0.92 * k * high; if (r < 0.05) continue; under_.setMatrixAt(n++, M.compose(P.set(at.x + 0.12, 0.013, at.z + 0.05), Q.identity(), S.set(r, 1, r * 0.8))); }
    under_.visible = n > 0; if (!n) return; under_.count = n; under_.instanceMatrix.needsUpdate = true; under_.material.uniforms.c.value.copy(dark.material.color); under_.material.uniforms.a.value = Math.min(0.8, dark.material.opacity * 1.25);
  }

  // ---- the loop
  const FAR = 330; // dots of the picture that a monster is high
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(), E = new THREE.Euler();
  function step(dt) {
    const wall = dt, air = slow > 0 ? wall * 0.6 : -1; real += wall; if (slow > 0) { slow -= wall; dt *= 0.05; } else if (drag > 0) { drag -= wall; dt *= thick; }
    clock += dt;
    for (let i = 0; i < jobs.length; i++) { const j = jobs[i], t = j.time <= 0 ? 1 : Math.min((clock - j.from) / j.time, 1); j.f(t); if (t >= 1) { jobs.splice(i--, 1); j.ok(); } }
    for (const m of [...field.flat().map((s) => s?.m), ...going]) if (m) {
      { const whole = m.u.uGone.value <= 0 && m.u.uFade.value <= 0; if (whole !== m.whole) { m.whole = whole; for (const o of m.parts) if (o.castShadow) o.customDepthMaterial = whole ? undefined : m.dark; } } // the shadow of a whole body needs no ash
      m.motion?.before(dt); m.mixer.update(dt); m.motion?.after(dt); m.prey?.(); carry(m, dt); if (m.jolt) { m.root.children[0].position.x = slow > 0 ? Math.sin(real * 95) * m.jolt : 0; if (slow <= 0) m.jolt = 0; } // a blow makes both tremble
      if (m.turn !== undefined) { // turning starts and ends softly
        let x = (m.root.rotation.y - m.turn) % (2 * Math.PI); if (x > Math.PI) x -= 2 * Math.PI; if (x < -Math.PI) x += 2 * Math.PI; const w = m.swing ?? 17, v = (m.spin ?? 0) + w * x, e = Math.exp(-w * dt), to = (x + v * dt) * e; m.spin = ((m.spin ?? 0) - w * v * dt) * e; m.root.rotation.y += to - x;
      }
    }
    for (const s of field.flat()) if (s?.m) { const q = s.m.u.uDim, to = stage_ && !pair_.includes(s) ? 1 : 0; q.value += (to - q.value) * (calm ? 1 : 1 - Math.exp(-6 * dt)); }
    for (const s of field.flat()) if (s?.m) { const f = s.m.u.uFade, to = s.away ? 1 : mode === 'board' && s.thin ? THINNED : 0, most = calm ? 9 : dt / 0.38; f.value += clamp(to - f.value, -most, most); s.m.root.visible = !!s.ready && f.value < 1; }
    bits.visible = chips.some((c) => c.life > -0.2); if (bits.visible) { const dt_ = air < 0 ? dt : air; chips.forEach((c, i) => { c.life -= dt_; c.v.y -= 12 * dt_; c.p.addScaledVector(c.v, dt_); if (c.p.y < 0.05 && c.life > 0) { c.p.y = 0.05; c.v.y *= -0.35; } M.compose(c.p, Q.setFromEuler(E.set(clock * 7 + i, clock * 5, i)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 3) : 0)); bits.setMatrixAt(i, M); });
    bits.instanceMatrix.needsUpdate = true; }
    glass.visible = splinters.some((c) => c.life > -0.2); if (glass.visible) { const dt_ = air < 0 ? dt : air; splinters.forEach((c, i) => { c.life -= dt_; c.v.y -= 9 * dt_; c.p.addScaledVector(c.v, dt_); c.r.addScaledVector(c.w, dt_); M.compose(c.p, Q.setFromEuler(E.set(c.r.x, c.r.y, c.r.z)), S.setScalar(c.life > 0 ? c.s * Math.min(1, c.life * 3) : 0)); glass.setMatrixAt(i, M); }); glass.instanceMatrix.needsUpdate = true; }
    if (dust) dust.material.uniforms.t.value = clock;
    cheer *= Math.exp(-1.1 * dt); if (ground && !calm && !plain_) ground.live(clock, dt, cheer); /* the new look: nothing round the monsters moves by itself */
    time.value = clock; shadows_(dt); aiming(dt); tying(dt);
    if (!calm) for (const s of field.flat()) if (s?.m && !s.hidden) { // stronger while it arrives or strikes
      const m = s.m, busy = m.now === m.clips.attack || m.now === m.clips.summon, fine = /DARK|LIGHT/.test(m.card.attribute), calmly = { small: 0.04, medium: 0.05, ace: 0.08 }[m.rank] * (fine ? 0.5 : 1); m.power ??= 0; m.power += ((busy ? (fine ? 0.75 : 1.2) : calmly) - m.power) * (1 - Math.exp(-6 * dt)); m.u.uPower.value = small && mode === 'board' ? Math.max(0, m.power - 0.085) : m.power; // at rest and from afar nobody sees it on a phone
      if (m.root.visible && !s.away && (!beyond.on || pair_.includes(s))) vfx.aura(m, dt, m.power);
    }
    for (const { extra: x } of piles) if (x) { const a = !x.ready ? 0 : plain_ ? 1 : 0.75 + 0.25 * Math.sin(clock * 3.2); x.o.halo.opacity += (a - x.o.halo.opacity) * Math.min(1, dt * 5); if (!plain_) x.top.shine(0.35 * x.o.halo.opacity); }
    marks.step(dt); for (const o of sides) o.visible = mode !== 'show'; if (mode === 'show' && view) sway();
    if (T.tier === 'weak') { const l = field.flat().filter((s) => s?.m), few = l.length < 8; for (const s of l) { const yes = few || (mode !== 'board' && (pair_.includes(s) || s.m.now === s.m.clips.summon)); for (const x of s.m.lines) x.visible = yes; } } // a full table is too much for a weak phone: then only the two who fight and whoever arrives are drawn with ink
    const f = calm ? 1 : 1 - Math.exp(-want.quick * wall); if (want.follow) want.look.copy(want.follow()); { const g = calm ? 1 : 1 - Math.exp(-2 * want.quick * wall); ease_.pos.lerp(want.pos, g); ease_.look.lerp(want.look, g); cam.pos.lerp(ease_.pos, g); cam.look.lerp(want.follow ? want.look : ease_.look, want.follow ? 1 - Math.exp(-14 * dt) : g); } cam.roll += (want.roll - cam.roll) * f; cam.fov += (want.fov - cam.fov) * f; if (Math.abs(camera.fov - cam.fov) > 0.01) { camera.fov = cam.fov; camera.updateProjectionMatrix(); } cam.shake *= Math.exp(-7 * wall); cam.kick.multiplyScalar(Math.exp(-9 * wall));
    const drift = calm ? 0 : mode === 'board' ? 0.12 : 0.05;
    camera.position.copy(cam.pos).add(cam.kick).add(S.set(Math.sin(clock * 0.3) * drift + Math.sin(real * 47) * Math.min(cam.shake, 0.045), Math.cos(real * 59) * Math.min(cam.shake, 0.045), 0)); camera.lookAt(cam.look); if (cam.roll) camera.rotateZ(cam.roll); camera.updateMatrixWorld(); lamp.position.copy(camera.position).add(S.set(-6, 9, 0)); lamp.target.position.copy(cam.look); lamp.target.updateMatrixWorld();
    // Small in the picture: the far body does. A little play between the two, so that nothing flickers.
    const dots = renderer.getPixelRatio() * H / (2 * Math.tan(camera.fov * Math.PI / 360)); for (const m of [...field.flat().map((s) => s?.m), ...going]) if (m) { const high = Math.max(m.tall, m.wide * 0.7) * dots / camera.position.distanceTo(m.root.position); if (m.motion) m.motion.level = T.tier === 'weak' || high < 42 ? 0 : high < 75 || spare > 4 ? 1 : 2; m.which.far = high < (m.which.far ? 1.1 : 1) * (spare ? 1.6 : 1) * FAR; }
    spots(); beyond.step(wall); vfx.step(air < 0 ? dt : air, camera); for (const p of [0, 1]) graves.show(p, W > H ? mode !== 'show' : mode === 'board' && !stage_); graves.step(clock, dt, dots); props.step(dt); tokens.step(dt, mode === 'board'); rites.step(dt, mode === 'board'); aimSun();
    canvas.style.opacity = 1 - veil;
  }
  let under = null, drawn = 0, draws = 0; // whether a page covers the scene: then six pictures a second are enough
  let on = false, last = 0, beat = 0, tick = null, spare = 0, shot = 0, shots = 1, hurry = false, stirred = 0;
  const awake = () => { stirred = performance.now(); };
  for (const k of ['pointerdown', 'pointermove', 'keydown', 'wheel']) addEventListener(k, awake, { capture: true, passive: true });
  // Nothing is going on: nobody moves but in his sleep, and the camera has come to rest.
  const still = () => (mode === 'board' || mode === 'show') && !jobs.length && !going.size && !chores.length && !props.lively && !tokens.lively && !rites.lively && slow <= 0 && cam.pos.distanceToSquared(want.pos) < (mode === 'show' ? 1 : 0.02);
  // The steps are in tier.js. composer.readBuffer is the one buffer that the scene is drawn into.
  function thrift(n) {
    const q = STEPS[n], b = composer.readBuffer, k = q.smooth ? T.samples : T.samples > 2 ? 2 : 0; spare = n; bloom.enabled = T.glow && !!q.glow && !plain_; if (b.samples !== k) { b.samples = k; b.dispose(); } if (dust) dust.visible = q.specks > 0 && !plain_;
    document.documentElement.dataset.tier = T.tier === 'weak' || n > 1 ? 'weak' : T.tier; // the glass of the keys blurs what lies behind only where that is cheap (skin.css)
    shots = q.shots; if (q.sharp !== sharp) { sharp = q.sharp; scale(); }
  }
  // Another tier while the game runs, chosen in the settings: the picture changes at once, bodies and pictures from the next monster on.
  function shift(tier) {
    T = plan(tier, small); const b = composer.readBuffer, m = sun.shadow; Object.assign(b.texture, film()); b.samples = -1; sun.castShadow = T.shadow > 0; if (T.shadow) { m.map?.dispose(); m.map = null; m.mapSize.setScalar(T.shadow); }
    const here = new Set(field.flat().map((s) => s?.info?.slug)); for (const k of [...files.keys()]) if (!here.has(k)) { made.get(k)?.then(undress, () => {}); made.delete(k); forget(k); }
    if (first) fine(); if (ground) specks(ground.info.specks); scale();
  }
  // Close to a monster the shadows are drawn for it alone: four times as fine at the same cost.
  let lit = null, near = null;
  function aimSun() {
    if (near === lit) return; near = lit; const c = sun.shadow.camera, at = lit ? lit.reduce((a, b) => a.add(b), V()).divideScalar(lit.length) : V(), r = lit ? Math.max(4.5, lit[0].distanceTo(lit.at(-1)) / 2 + 3.6) : 0;
    sun.position.sub(sun.target.position).add(at); sun.target.position.copy(at); sun.target.updateMatrixWorld(); Object.assign(c, lit ? { left: -r, right: r, top: r, bottom: -r } : { left: -13, right: 13, top: 12, bottom: -12 }); c.updateProjectionMatrix();
  }
  function loop(t) {
    if (!on) return;
    requestAnimationFrame(loop); const rate = Math.min(T.fps, STEPS[spare].fps), rests = still(), idle = rests && t - stirred > 2500 && T.idle < rate, wish = idle ? T.idle : rate;
    if (t - last < (wish >= 60 ? (small ? 10.5 : 0) : 1000 / wish - 4.5)) return; // sixty pictures a second are enough for a phone, also on a faster screen; a table where nothing happens needs half of them
    const real = (t - last) / 1000; last = t;
    for (let r = Math.min(real, 0.25) * speed; r > 1e-4; r -= 0.05) step(Math.min(r, 0.05)); // a slow device drops pictures, but the show keeps its pace
    // A slow device gives up what surrounds the monsters first and only then sharpness, and never while something is going on. What a monster in preparation costs does not count.
    if (auto && !memo.dry && document.visibilityState === 'visible' && real < 0.5 && !odd) { const n = pilot.tick(real, { quiet: rests, want: wish, idle }); if (n !== null) thrift(n); } else if (odd || real >= 0.5) pilot.forget(); odd = false;
    { const each = rests && small ? Math.max(2, shots) : shots; renderer.shadowMap.autoUpdate = each < 2; if (each > 1) renderer.shadowMap.needsUpdate = ++shot % each === 0; } // who only breathes gets a new shadow for every second picture
    if (lost) return; // nothing can be drawn until the graphics card is back
    if (!under?.() || t - drawn > 160) { panes.look(W, H, Math.min(0.1, (t - drawn) / 1000)); drawn = t; draws++; beyond.paint(); arrived(); } else odd = true; if (!rests || ++beat % 4 === 0) tick?.(); if (chores.length) work(real > 0.1);
  }
  const P = V();
  const project = (v) => { P.copy(v).project(camera); return [(P.x + 1) / 2 * W, (1 - P.y) / 2 * H]; };
  resize();
  return {
    sync, keep, toll, turn, sink, desk, setGround, fight: duel_, present, told, triumph, cast, dive, soar, shoot, fuse, feed, part, power, resize, give, home, reset, show, step,
    preload, known: (cards) => tidy(cards, BASE), // the list of monsters is there: old versions kept from earlier visits go
    // Where a zone is on the screen: [left, top, width, height].
    rect(p, z, behindRow = false) {
      const f = typeof z === 'number' && !behindRow ? field[p][z] : null, stands = f?.m && !f.lies, [yard, { size: k }] = z === 'grave' ? plot(p) : [null, {}], [heap, small_] = PILES.includes(z) ? rests(p, z) : [null, 1], s = yard ?? heap ?? (behindRow ? spot(p, z, true) : spot(p, z)), w = yard ? 1.25 * k : stands ? clamp(f.m.wide * 0.42, 1.15, 2.1) : (CARD[0] / 2 + 0.25) * small_, h = yard ? 1.4 * k : stands ? 1.25 : (CARD[1] / 2 + 0.1) * small_, q = [[-w, -h], [w, -h], [-w, h], [w, h]].map(([x, y]) => project(V(s.x + x, 0, s.z + y))), x = q.map((a) => a[0]), y = q.map((a) => a[1]); if (yard) y.push(project(V(s.x, 1.1 * k, s.z - 0.9 * k))[1]); if (z === 'extra' && props.state[p]?.free) { const [t, g] = post(p); for (const h of [0, 1.3 * g]) { const q = project(V(t.x, h, t.z)); x.push(q[0] - 30 * g, q[0] + 30 * g); y.push(q[1]); } } if (stands) { const top = project(V(s.x, f.m.tall, s.z))[1]; y.push(lerp(Math.min(...y), top, p ? 0.8 : 0.55)); const lack = 44 - (Math.max(...y) - Math.min(...y)); if (lack > 0) y.push(p ? Math.max(...y) + lack : Math.min(...y) - lack); } return [Math.min(...x), Math.min(...y), Math.max(...x) - Math.min(...x), Math.max(...y) - Math.min(...y)]; }, // a standing monster can be touched on its body too
    // The ring under a zone: 'place', 'over', 'aim', 'other' (could be hit too, but another one is meant), 'on', 'give' or nothing.
    mark(p, z, how) { const s = field[p][z], at = spot(p, z); marks.set(`${p} ${z}`, mode === 'board' ? how : '', at, s ? (s.lies || !s.m ? 1.75 : clamp(s.m.wide * 0.5, 1.2, 2.3)) : 1.02); },
    faint: (p, z) => { const s = field[p][z]; return !!s?.dived || !!s?.m && s.ready && s.m.u.uFade.value > (s.thin ? THINNED + 0.05 : 0.3); }, thin(l) { field[0].forEach((s, z) => { if (s) s.thin = l.includes(z); }); }, // thin: yours who stand before somebody you aim at let him be seen
    get veil() { return ground ? veil : 0; }, // he made room for a fight and is not back yet; how dark the table is
    get relics() { return props.state; }, get tokens() { return tokens.state; }, get rites() { return rites.state; }, body: (spell) => props.has(spell), // does this spell have an object of its own?
    relic: (p) => props.work(p), // the deck's power does something: what stands on its card makes its gesture
    count: (p, n, of, soon) => props.count(p, n, of, soon), // what the deck has gathered, shown by that thing itself
    yard: (p, on) => graves.hint(p, on), // a graveyard that may be opened or is meant lights up
    open(yes) { if (opening === yes) return; opening = yes; nearer(); },
    floor: (x, z) => project(V(x, 0, z)), // a place on the table, on the screen
    head(p, z) { // the top of whoever stands there. Some float: how high they really are is measured once in every rest
      const s = field[p][z], m = s?.m; if (!m || s.lies) return null; const now = m.now; if (now && now !== m.known && (now === m.clips.idle || now === m.clips.stance) && now.time > 0 && now.getEffectiveWeight() > 0.98) { let y = m.tall; m.root.traverse((o) => { const h = o.isBone && o.matrixWorld.elements[13] + 0.08 * m.tall; if (h > y && h < m.tall * 2.2) y = h; }); m.known = now; m.high = y; }
      const top = BODY[m.card.slug] * m.k || (m.high ?? m.tall), at = project(V(s.at.x, top, s.at.z)), long = p ? Math.max(0, (s.info.max?.[1] ?? 0) * m.k) : 0; // a long, flat one of the rival reaches away from us, and what is further away stands higher on the screen
      if (long > 0.4 && top < long * 2) at[1] = Math.min(at[1], project(V(s.at.x, top * 0.85, s.at.z - Math.min(long, 3)))[1]);
      return at;
    },
    get mode() { return mode; }, get waiting() { return waiting; }, get camera() { return camera; }, get field() { return field; }, get aim() { return want; }, set onframe(f) { tick = f; }, set under(f) { under = f; }, stands: (slug) => !!files.get(slug)?.done,
    run() { if (on) return; on = true; panes.on(true); awake(); if (!memo.dry) alive(true); requestAnimationFrame((t) => { last = t; loop(t); }); }, stop() { on = false; work(true); /* no picture follows that would do what still waits */ panes.on(false); renderer.shadowMap.autoUpdate = true; alive(false); },
    draw() { panes.look(W, H, 1); if (!lost) beyond.paint(); },
    async go(s, dt = 1 / 30) { for (let t = 0; t < s; t += dt) { step(dt); await null; await new Promise((ok) => setTimeout(ok)); } }, // for automated checks
    set speed(x) { speed = x; },
    // 'auto', or a tier that stays: 'low', 'mid', 'high'.
    quality(x) { auto = x === 'auto'; const t = { low: 'weak', mid: 'middle', high: 'strong' }[x] ?? memo.tier; if (t !== T.tier) shift(t); const n = auto ? memo.step : 0; pilot.set(n, T.fps); thrift(n); },
    get tier() { return T.tier; }, get draws() { return draws; }, get progress() { return progress(); }, get bare() { return !ground; }, get missing() { return bare || awaited().some((s) => s.failed); }, ready, // progress: 0 to 1, by what has really arrived; ready: a promise, kept when the first whole picture has been drawn; missing: its ground or a monster did not come
    get spare() { return spare; }, get resting() { return still() && performance.now() - stirred > 2500 && T.idle < Math.min(T.fps, STEPS[spare].fps); }, // resting: fewer pictures are drawn on purpose, see loop()
    // Runs to the end of the scene that is being watched. A scene is a chain of steps, each begun by the one before: hence a breath in between.
    async skip() {
      if (hurry) return; hurry = true; const left = watch();
      for (let i = 0, more = 2; i < 80 && more && !left(); i++) { if (mode === 'board') more--; for (let q = 0; q < 4; q++) step(0.05); await new Promise((ok) => setTimeout(ok)); }
      hurry = false;
    },
  };
}

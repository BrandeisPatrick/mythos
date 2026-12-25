// What the bodies are made of: cloth is woven, leather grained, metal hammered, bone porous. Used by the game (world.js) and the viewer (toon.js).
// The fine structure is one stack of sixteen seamless tiles (tools/detail.py): slope, tone and roughness. It sticks to the body, laid on from
// three sides at rest, in centimetres of the table. The light is that of a drawn film: two clean tones with a hard
// edge and a third in the hollows, a shade of its own hue for every stuff, highlights cut hard, metal from a painted ball, a clear edge against the light.
import * as THREE from 'three';

export const LAYERS = ['weave', 'brocade', 'leather', 'scales', 'hide', 'hammered', 'brushed', 'bone', 'stone', 'lacquer', 'skin', 'hair', 'bark', 'veins', 'crystal', 'fur'];
// Of each: size of a tile in metres, depth of its relief, strength of its tone, how much its roughness changes
const MADE = {
  weave: [0.4, 0.3, 0.7, 0.3], brocade: [0.8, 0.5, 1, 0.5], leather: [0.56, 0.42, 0.85, 0.5], scales: [0.72, 0.9, 1, 0.5],
  hide: [1.05, 0.62, 0.85, 0.4], hammered: [0.7, 0.13, 0.5, 0.7], brushed: [0.9, 0.05, 0.35, 0.6], bone: [0.9, 0.55, 1, 0.5],
  stone: [1, 0.9, 1, 0.3], lacquer: [1, 0.18, 0.7, 0.9], skin: [0.6, 0.4, 0.7, 0.5], hair: [0.7, 0.8, 0.9, 0.4],
  bark: [1, 1, 0.95, 0.3], veins: [0.85, 0.6, 0.9, 0.4], crystal: [0.8, 0.3, 0.9, 0.3], fur: [0.75, 0.75, 1, 0.3],
};
const KIND = { skin: 'skin', bone: 'lacquer', metal: 'brushed', cloth: 'weave', gem: 'crystal', hair: 'hair', stone: 'stone', face: 'skin' }; // what a part is made of if its file does not say (tools/paint.mjs)
const METAL = { metal: 0.92, gem: 0.15 };

// ---- the stack of tiles
const blank = (n) => { const t = new THREE.DataArrayTexture(new Uint8Array(4 * n).fill(128), 1, 1, n); t.needsUpdate = true; return t; };
export const detail = { value: blank(LAYERS.length) };
let asked = null;
// Fetches the picture, turns its relief into slopes and hands the stack to the graphics card. again: the card has forgotten it.
export function loadDetail(renderer, S = 512, again = false) { // S: width of a tile
  if (asked && !again) return asked;
  return (asked = (async () => {
    const n = LAYERS.length, image = await createImageBitmap(await (await fetch(new URL(`../assets/surface/detail_${S}.webp`, import.meta.url))).blob()), c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }), out = new Uint8Array(S * S * 4 * n); c.width = c.height = S;
    const tile = (row, k) => { g.drawImage(image, (k % 4) * S, (row * 4 + (k >> 2)) * S, S, S, 0, 0, S, S); return g.getImageData(0, 0, S, S).data; };
    for (let k = 0; k < n; k++) {
      const h = new Float32Array(S * S), steep = 127 * 4 * S / 512; { const d = tile(0, k); for (let i = 0; i < h.length; i++) h[i] = d[i * 4] / 255; } const tone = tile(1, k), rough = tile(2, k), q = S - 1, at = k * S * S * 4;
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const l = (x - 1) & q, r = (x + 1) & q, u = ((y - 1) & q) * S, v = y * S, w = ((y + 1) & q) * S, i = v + x, o = at + i * 4;
        out[o] = 128 + Math.max(-127, Math.min(127, (h[u + r] + 2 * h[v + r] + h[w + r] - h[u + l] - 2 * h[v + l] - h[w + l]) / 8 * steep)); out[o + 1] = 128 + Math.max(-127, Math.min(127, (h[w + l] + 2 * h[w + x] + h[w + r] - h[u + l] - 2 * h[u + x] - h[u + r]) / 8 * steep));
        out[o + 2] = tone[i * 4]; out[o + 3] = rough[i * 4];
      }
      await new Promise((ok) => setTimeout(ok)); // one tile between two pictures
    }
    image.close(); const t = new THREE.DataArrayTexture(out, S, S, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
    t.onUpdate = () => { t.onUpdate = null; t.image.data = null; }; renderer?.initTexture(t); const old = detail.value; detail.value = t; old.dispose();
  })().catch((e) => { console.warn('no fine structure:', e.message); }));
}

// ---- the material and its share of the shader
export function surface(kind, src, geometry, { sides = 3, plain = false } = {}) { // sides: 1 = the structure is laid on only from the side a point faces most; plain: no structure and no sky in the bodies, for weak phones
  const painted = !!geometry.userData.paint, m = new THREE.MeshStandardMaterial({ vertexColors: !painted && !!geometry.attributes.color, map: src.map, normalMap: src.normalMap, roughness: 0.5, metalness: METAL[kind] ?? 0, side: THREE.DoubleSide });
  m.userData = { kind, painted, one: sides < 3, plain, made: { value: Math.max(0, LAYERS.indexOf(KIND[kind] ?? 'lacquer')) } };
  return m;
}
export const surfaceKey = (m) => { const { kind, painted, one, plain } = m.userData; return `${kind === 'metal' ? 'M' : kind === 'gem' ? 'G' : 'B'}${+painted}${+one}${+plain}`; };

// ---- the look of a drawn film. Of each stuff: the colour that its shade is multiplied with, how warm the breath between light and shade is | where its hard highlight begins (1 = none), how bright that is, how soft the edge of the shade, how bright the edge against the light
const DRAWN = {
  weave: [[0.44, 0.38, 0.56, 0.05], [1, 0, 0.022, 0.7]], brocade: [[0.42, 0.35, 0.55, 0.1], [0.93, 0.12, 0.022, 0.7]], leather: [[0.46, 0.34, 0.44, 0.3], [0.94, 0.3, 0.022, 0.8]], scales: [[0.4, 0.37, 0.56, 0.2], [0.95, 0.4, 0.016, 1]],
  hide: [[0.4, 0.29, 0.44, 0.35], [0.96, 0.2, 0.018, 0.9]], hammered: [[0.4, 0.34, 0.5, 0.2], [0.955, 0.8, 0.009, 1]], brushed: [[0.36, 0.38, 0.56, 0], [0.955, 0.8, 0.009, 1]], bone: [[0.54, 0.4, 0.5, 0.35], [0.975, 0.35, 0.016, 0.8]],
  stone: [[0.42, 0.38, 0.62, 0.1], [1, 0, 0.014, 0.8]], lacquer: [[0.52, 0.32, 0.4, 0.45], [0.978, 0.7, 0.01, 0.9]], skin: [[0.6, 0.41, 0.48, 0.55], [0.965, 0.18, 0.02, 0.8]], hair: [[0.42, 0.37, 0.58, 0.1], [0.94, 0.32, 0.045, 1]],
  bark: [[0.45, 0.35, 0.5, 0.2], [1, 0, 0.018, 0.6]], veins: [[0.38, 0.46, 0.52, 0.2], [0.96, 0.3, 0.02, 0.9]], crystal: [[0.42, 0.34, 0.62, 0], [0.97, 1, 0.012, 1]], fur: [[0.48, 0.38, 0.52, 0.2], [1, 0, 0.07, 0.9]],
};
const list = (f) => `vec4[16](${LAYERS.map((k) => `vec4(${f(k).map((x) => x.toFixed(3)).join(',')})`).join(',')})`;
const VERTEX = `flat varying vec4 vMade, vTint, vShine; flat varying vec2 vPart; varying vec3 vRest, vForm; varying vec4 vWorn;
  const vec4 MADE[16] = ${list((k) => MADE[k])}, TINT[16] = ${list((k) => DRAWN[k][0])}, SHINE[16] = ${list((k) => DRAWN[k][1])};
  uniform float uMade; attribute vec4 aForm;
  #ifdef PAINTED
    attribute vec4 color;
  #endif
`;
const VERTEX_MAIN = `
  vRest = normal; float part = uMade * 16. + 3.; vec3 at = position * uFit; float broad = sin(at.x * 2.3 + at.y * 1.7 + 1.9 * sin(at.y * 1.3 - at.z * 2.1)) * .5 + sin(at.y * 4.3 - at.x * 3.1 + 1.6 * sin(at.z * 3.7 + at.x * 1.9)) * .4; vWorn = vec4(1., .5, 1., broad); // broad: large soft patches over the whole body
  #ifdef PAINTED
    part = floor(color.b * 255. + .5); vWorn.xyz = color.rga;
  #endif
  vec3 form = aForm.xyz;
  #ifdef USE_SKINNING
    form = vec4(skinMatrix * vec4(form, 0.)).xyz;
  #endif
  vForm = normalize(normalMatrix * form + 1e-6);
  int made = int(part) / 16; float own = part - float(made) * 16.; vMade = MADE[made]; if (own > 7.5) vMade.yzw = vec3(0., .4, .1); vTint = TINT[made]; vShine = SHINE[made]; vPart = vec2(float(made), mod(own, 8.) / 6.); // 8 and more: painted by hand, no grain on it
`;
// What the film (ACES) will do to a colour, undone beforehand: what is written here is what the screen shows, clean and unfaded, and the scenery stays as it was graded.
const rows = (m) => { const e = m.elements; return `mat3(${[...e].map((x) => x.toFixed(6)).join(',')})`; }, M3 = (...a) => new THREE.Matrix3().set(...a);
const ACES_IN = M3(0.59719, 0.35458, 0.04823, 0.076, 0.90834, 0.01566, 0.0284, 0.13383, 0.83777), ACES_OUT = M3(1.60475, -0.53108, -0.07367, -0.10208, 1.10813, -0.00605, -0.00327, -0.07276, 1.07602);
export const UNFILM = `uniform float uEven;
  vec3 unfilm(vec3 c) { vec3 y = min(${rows(ACES_OUT.invert())} * clamp(c, 0., 1.), .965), a = 1. - .983729 * y, b = .0245786 - .4329510 * y, q = -.000090537 - .238081 * y; vec3 v = (-b + sqrt(max(b * b - 4. * a * q, 0.))) / (2. * a); return max(${rows(ACES_IN.invert())} * v, 0.) * .6 * uEven; }
  const vec3 LIGHTNESS = vec3(.3, .59, .11);
  vec3 rich(vec3 c, float k) { return max(mix(vec3(dot(c, LIGHTNESS)), c, k), 0.); }
`;
const FRAGMENT = `
  precision highp sampler2DArray; uniform sampler2DArray uDetail; uniform sampler2D uBall; uniform vec3 uLit, uDusk, uBack; uniform float uWhite;
  flat varying vec4 vMade, vTint, vShine; flat varying vec2 vPart; varying vec3 vRest, vForm; varying vec4 vWorn; float sunlit = 1.;
  float top(vec3 c) { return max(c.r, max(c.g, c.b)); }
  ${UNFILM}
  // The same colour in the shade: never only darker, but turned towards violet: yellow to orange, orange to red, green to teal, white to a pale blue.
  vec3 shaded(vec3 c, vec3 tint) { float m = max(top(c), .01); vec3 s = rich(c, 1.22) * tint; s.g *= 1. - .34 * clamp((c.r - c.b) / m, 0., 1.); s.b += .22 * max(c.g - max(c.r, c.b), 0.) * tint.b; return s; }
`;
// The picture of the skin, cleaned while it is drawn: what differs only a little from its surroundings is grain and goes, what differs much is a drawn motif and stays sharp.
const CLEAN = `
  #ifdef USE_MAP
  { vec3 sharp = sqrt(texture2D(map, vMapUv).rgb), soft = sqrt(texture2D(map, vMapUv, 2.4).rgb), d = sharp - soft; float far = max(abs(d.r), max(abs(d.g), abs(d.b))); sharp = soft + d * mix(.25, 1., smoothstep(.05, .17, far)); diffuseColor.rgb *= sharp * sharp; }
  #endif
`;
const SAMPLE = `
  vec3 px = dFdx(vBody), py = dFdy(vBody); float dot_ = sqrt(max(dot(px, px), dot(py, py))), fine = smoothstep(.02, .006, dot_), tone = 0.; // fine: 1 near, 0 at the size of the table
  #ifndef PLAIN
  if (fine > 0. && vMade.y > 0.) { vec3 body = vBody / vMade.x, s = abs(vRest); tone = (texture(uDetail, vec3(s.x > s.y && s.x > s.z ? vec2(body.z, -body.y) : s.y > s.z ? body.xz : vec2(body.x, -body.y), vPart.x)).b - .5) * 2. * fine * vMade.z; }
  #endif
  vec3 flatN = nonPerturbedNormal, form = normalize(vForm) * faceDirection;
`;
const FILM = (kind) => `{
  vec3 eye = normalize(vViewPosition), L = normalize(vec3(-.6, .63, .46)), H = normalize(L + eye), paint = min(rich(diffuseColor.rgb, 1.14), 1.);
  float open = min(vWorn.x * 1.6, 1.), near = min(vWorn.z * 1.3, 1.), bend = (vWorn.y - .5) * 2., high = smoothstep(-.05, .75, vAt.y / uTall), hollow = clamp((1. - open) * .7 + (1. - near) * .6 + max(-bend, 0.) * .25, 0., 1.);
  paint *= 1. + (vWorn.w * .5 + (vPart.y - .5) * .6) * vec3(.13, .1, .08) + tone * .1;                       // no two parts quite alike
  paint = mix(paint, paint * 1.22 + .035, smoothstep(.2, .5, bend * open) * .55 * (.4 + .6 * fine));                 // edges caught by the light
  paint = paint * .95 + .006 + (1. - fine) * (sqrt(paint) * .035 + paint * .06);                                 // seen small a body needs to be lighter                                   // black is never quite black, white leaves room for a highlight
  // the shape for light and shade is a broad one: the body, not every dent
  vec3 n = normalize(form + normal * mix(.12, .3, fine)), crisp = normalize(form * .35 + normal);
  float d = dot(n, L) - hollow * .5 + tone * .05 - .07, w = max(vShine.z, fwidth(d) * 1.4), sunny = smoothstep(.25, .75, sunlit);
  float light = smoothstep(-w, w, d) * mix(1. - .8 * fine, 1., sunny), more = smoothstep(.62 - w, .62 + w * 1.5, d) * light, deep = smoothstep(.36, .56, hollow + (1. - light) * max(-d, 0.) * .4);
  vec3 dusk = shaded(paint, vTint.rgb * uDusk), lit = paint * uLit, film;${kind === 'metal' ? `
  float gold = smoothstep(.12, .4, (paint.r - paint.b) / max(top(paint), .05)); dusk = mix(dusk, paint * vec3(.62, .3, .2) * uDusk, gold); // gold and copper turn to a burnt orange, never to olive` : ''}
  float edge = 1. - clamp(dot(eye, normalize(form + flatN)), 0., 1.), lost = 1. - hollow;
  ${kind === 'metal' ? `
  vec3 bx = normalize(vec3(eye.z, 0., -eye.x)), by = cross(eye, bx); vec4 ball = texture2D(uBall, vec2(dot(bx, crisp), dot(by, crisp)) * .49 + .5); // a painted ball of metal, looked up by the way the surface faces
  float v = clamp(ball.r * mix(.62, 1., light) - hollow * .3 + tone * .05, 0., 1.);
  film = v < .5 ? mix(dusk * mix(.3, .75, gold), lit * mix(.8, .92, gold), smoothstep(.0, .5, v)) : mix(lit * mix(.8, .92, gold), mix(lit, vec3(top(lit)), .25) * 1.75 + .02, smoothstep(.5, 1., v));` : `
  film = mix(dusk, lit, light);
  film = mix(film, dusk * dusk / max(top(dusk), .02) * .62 + dusk * .12, deep * .8);
  film += rich(paint, 1.5) * vec3(.62, .2, .1) * light * (1. - light) * 4. * vTint.w * .55 * lost;                 // where light turns into shade it glows warm for a moment
  film *= 1. + more * .09;`}
  ${kind === 'gem' ? `if (vPart.x == 14.) { // light falls through a gem and comes out on the far side
    float through = smoothstep(.15, .75, dot(n, normalize(vec3(.45, -.75, .3))) + .25); film = mix(rich(paint, 1.3) * mix(vec3(.3), uLit, light * .8), min(rich(paint, 1.25) * 1.9 + .05, vec3(.95)), through); film *= 1. - .45 * smoothstep(.45, .7, edge); }` : ''}
  ${kind === 'metal' ? '' : `if (vShine.y > 0.) { float h = vPart.x == 11. ? 0. : dot(normalize(flatN * .25 + form), H), aa = max(fwidth(h), .004), k = smoothstep(vShine.x - aa, vShine.x + aa, h); 
    if (vPart.x == 11.) { float ring = dot(n, normalize(L + eye * .6 + vec3(0., .35, 0.))) + tone * .05; k = smoothstep(.84, .87, ring) * smoothstep(.95, .92, ring) * .9; }
    film = mix(film, mix(paint * 1.4, vec3(1.), .62) * uLit, k * vShine.y * lost * mix(.15, 1., light)); }`}
  float back = smoothstep(.0, .35, dot(n, normalize(vec3(.72, .42, -.2)))), rim = smoothstep(.52, .6 + fwidth(edge), edge) * back * vShine.w * lost * lost * smoothstep(.05, .3, fwidth(edge) / max(dot_, 1e-5)); // against the light: a clear edge on the shaded side
  film = mix(film, (paint * 1.5 + .12) * uBack, rim * .7);
  film *= mix(mix(vec3(.84, .83, .9), vec3(.68, .66, .78), fine), vec3(1.03), high);                                                        // the feet stand in the dusk of the ground
  film = mix(film, dusk, smoothstep(.78, .84, edge) * (1. - back) * .55 * fine);                                // a dark seam where a form turns away, as a pencil would set it
  film = min(film, uWhite);${kind === 'metal' ? ` film = mix(film, mix(paint, vec3(1.), .7) * uLit * .9, ball.g * .85 * lost * mix(.3, 1., light));` : ''} // white stays below what glows; only the hard lights of metal go above
  outgoingLight = unfilm(film) + totalEmissiveRadiance; }`;

// Nothing of the renderer's own light is used but the shadow of the sun.
const PARS = THREE.ShaderChunk.lights_physical_pars_fragment.replace(/#define RE_Direct\s+RE_Direct_Physical/, `void RE_Direct_Film(const in IncidentLight l, const in vec3 p, const in vec3 n, const in vec3 eye, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) {}
#define RE_Direct RE_Direct_Film`);
const BEGIN = THREE.ShaderChunk.lights_fragment_begin.replace('directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow(', 'directLight.color *= sunlit = ( directLight.visible && receiveShadow ) ? getShadow(');

// The painted ball: red the tones of metal, dark floor, a hard bright horizon, a calm sky and a light from the upper left; green the hard highlights. Drawn once, 128 wide, with smaller copies so that nothing glitters far away.
const ball = { value: null };
function paintBall(S = 128) {
  const out = new Uint8Array(S * S * 4), step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    let nx = ((x + 0.5) / S * 2 - 1) / 0.98, ny = ((y + 0.5) / S * 2 - 1) / 0.98; const r = Math.hypot(nx, ny); if (r > 0.999) { nx *= 0.999 / r; ny *= 0.999 / r; } const nz = Math.sqrt(1 - nx * nx - ny * ny);
    const up = 2 * nz * ny - 0.32 * 2 * nz * nx + 0.1 * nx, l = nx * -0.52 + ny * 0.66 + nz * 0.54, slant = nx * 0.8 + ny * 0.6 - 0.12;
    let v = mix(0.3, 0.02, step(-0.75, -0.12, up)); v = mix(v, 0.78, step(-0.1, -0.02, up)); v = mix(v, 0.56, step(0.2, 0.34, up)); v = mix(v, 0.4, step(0.62, 0.72, up)); v = mix(v, 0.9, step(0.9, 0.95, up) * (nx < 0.3 ? 1 : 0.3));
    v += 0.16 * step(0.55, 0.62, l) - 0.12 * step(0.1, -0.1, l); v = mix(v, 0.62, step(0.8, 0.86, r) * step(0.35, 0.6, nx * 0.7 - ny * 0.7) * 0.9); // light that comes back from below right
    const hot = step(0.965, 0.978, nx * -0.42 + ny * 0.56 + nz * 0.71) + 0.55 * step(0.035, 0.02, Math.abs(slant + 0.62)) * step(0.9, 0.7, r), i = (y * S + x) * 4;
    out[i] = Math.max(0, Math.min(1, v)) * 255; out[i + 1] = Math.min(1, hot) * 255; out[i + 3] = 255;
  }
  const t = new THREE.DataTexture(out, S, S); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

// Changes the shader of a material made by surface(). The caller has declared vAt, vBody (metres at rest) and uTall.
export function work(s, m, light) {
  const { kind, painted, one, plain, made } = m.userData; ball.value ??= paintBall(); Object.assign(s.uniforms, light, { uDetail: detail, uMade: made, uBall: ball });
  const flags = `${painted ? '#define PAINTED\n' : ''}${one ? '#define SMALL\n' : ''}${plain ? '#define PLAIN\n' : ''}`;
  s.vertexShader = flags + s.vertexShader.replace('void main() {', `${VERTEX}\nvoid main() {`).replace('#include <project_vertex>', `#include <project_vertex>\n${VERTEX_MAIN}`);
  s.fragmentShader = flags + s.fragmentShader.replace('#include <lights_physical_pars_fragment>', PARS).replace('#include <lights_fragment_begin>', BEGIN).replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '')
    .replace('void main() {', `${FRAGMENT}\nvoid main() {`).replace('#include <map_fragment>', CLEAN).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${SAMPLE}`)
    .replace('#include <opaque_fragment>', `${FILM(kind)}\n#include <opaque_fragment>`);
}

// ---- the broad shape. Every point gets two more directions: aForm, the way the body faces there without its dents, scales and feathers (the mean over a neighbourhood of
// a twentieth of its size, of all that faces the same way), for light and shade in large clean areas; aLine, the same for all points that lie in one place, so that the ink has no gaps.
const raw = (a) => (a.isInterleavedBufferAttribute ? { array: a.data.array, step: a.data.stride, from: a.offset } : { array: a.array, step: a.itemSize, from: 0 });
export function broad(scene, N = 26) {
  const sets = new Map(); scene.traverse((o) => { if (o.isMesh && !/^fx/.test(o.material.name) && o.geometry.index) { const k = o.skeleton?.uuid ?? o.uuid; sets.set(k, [...(sets.get(k) ?? []), o.geometry]); } });
  for (const l of sets.values()) {
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], P = l.map((g) => { const { array, step, from } = raw(g.attributes.position), n = g.attributes.position.count, out = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { const v = out[i * 3 + c] = array[i * step + from + c]; if (v < lo[c]) lo[c] = v; if (v > hi[c]) hi[c] = v; } return out; });
    const Q = l.map((g) => { const { array, step, from } = raw(g.attributes.normal), n = g.attributes.normal.count, out = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = array[i * step + from], b = array[i * step + from + 1], c = array[i * step + from + 2], k = 1 / (Math.hypot(a, b, c) || 1); out[i * 3] = a * k; out[i * 3 + 1] = b * k; out[i * 3 + 2] = c * k; } return out; });
    const cell = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1e-9) / N, D = lo.map((a, c) => Math.ceil((hi[c] - a) / cell) + 3), sy = D[0], sz = D[0] * D[1], cells = sz * D[2]; let G = new Float32Array(cells * 18), F = new Float32Array(cells * 18);
    l.forEach((g, k) => { // the area of every triangle, sorted by the side it faces
      const p = P[k], q = Q[k], ix = g.index.array, end = g.userData.lists?.[0][1] ?? ix.length;
      for (let i = 0; i < end; i += 3) {
        const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], area = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx);
        const n = [q[a] + q[b] + q[c], q[a + 1] + q[b + 1] + q[c + 1], q[a + 2] + q[b + 2] + q[c + 2]], at = Math.round(((p[a] + p[b] + p[c]) / 3 - lo[0]) / cell + 1) + sy * Math.round(((p[a + 1] + p[b + 1] + p[c + 1]) / 3 - lo[1]) / cell + 1) + sz * Math.round(((p[a + 2] + p[b + 2] + p[c + 2]) / 3 - lo[2]) / cell + 1);
        for (let s = 0; s < 3; s++) { const w = n[s] * n[s] * area, o = at * 18 + (s * 2 + (n[s] < 0 ? 1 : 0)) * 3; G[o] += n[0] * w; G[o + 1] += n[1] * w; G[o + 2] += n[2] * w; }
      }
    });
    for (const s of [18, sy * 18, sz * 18]) { const n = G.length; for (let i = 0; i < n; i++) F[i] = 2 * G[i] + (i >= s ? G[i - s] : 0) + (i + s < n ? G[i + s] : 0); [G, F] = [F, G]; }
    let all = 0; for (const p of P) all += p.length / 3; let size = 1; while (size < all * 2) size <<= 1; const slot = new Int32Array(size).fill(-1), key = new Float32Array(all * 3), sum = new Float32Array(all * 3), own = P.map((p) => new Int32Array(p.length / 3)); let used = 0;
    P.forEach((p, k) => { const q = Q[k]; for (let i = 0; i < p.length; i += 3) { let h = (Math.imul(p[i] * 7919 | 0, 73856093) ^ Math.imul(p[i + 1] * 7919 | 0, 19349663) ^ Math.imul(p[i + 2] * 7919 | 0, 83492791)) & (size - 1), s; while ((s = slot[h]) >= 0 && (key[s * 3] !== p[i] || key[s * 3 + 1] !== p[i + 1] || key[s * 3 + 2] !== p[i + 2])) h = (h + 1) & (size - 1); if (s < 0) { s = slot[h] = used++; key[s * 3] = p[i]; key[s * 3 + 1] = p[i + 1]; key[s * 3 + 2] = p[i + 2]; } own[k][i / 3] = s; for (let c = 0; c < 3; c++) sum[s * 3 + c] += q[i + c]; } });
    // The ink at the size of the table: the far body with its points drawn together, finer than a dot of the screen. Kept behind the other lists of triangles.
    const fine = cell * N / 100; l.forEach((g, k) => {
      const J = g.attributes.skinIndex && raw(g.attributes.skinIndex), S = J && raw(g.attributes.skinWeight), bone = (i) => { if (!J) return 0; let b = 0, w = -1; for (let c = 0; c < 4; c++) { const v = S.array[i * S.step + S.from + c]; if (v > w) { w = v; b = J.array[i * J.step + J.from + c]; } } return b; }; // only what moves with the same bone: else the teeth of an open mouth hang together
      const p = P[k], ix = g.index.array, r = g.userData.lists?.[1] ?? [0, ix.length], n = p.length / 3, rep = new Int32Array(n).fill(-1), box = new Map(), out = new ix.constructor(r[1]); let m = 0;
      const to = (i) => { let v = rep[i]; if (v < 0) { const j = i * 3, h = Math.round((p[j] - lo[0]) / fine) + 512 * (Math.round((p[j + 1] - lo[1]) / fine) + 512 * (Math.round((p[j + 2] - lo[2]) / fine) + 512 * bone(i))); v = box.get(h) ?? i; if (v === i) box.set(h, i); rep[i] = v; } return v; };
      for (let i = r[0]; i < r[0] + r[1]; i += 3) { const a = to(ix[i]), b = to(ix[i + 1]), c = to(ix[i + 2]); if (a !== b && b !== c && c !== a) { out[m++] = a; out[m++] = b; out[m++] = c; } }
      const all = new ix.constructor(ix.length + m), near = g.userData.lists?.[0] ?? [0, ix.length]; all.set(ix); all.set(out.subarray(0, m), ix.length); g.setIndex(new THREE.BufferAttribute(all, 1)); g.userData.lists = [near, r, [ix.length, m]]; g.setDrawRange(...near);
    });
    l.forEach((g, k) => {
      const p = P[k], q = Q[k], n = p.length / 3, form = new Int8Array(n * 4), line = new Int8Array(n * 4);
      for (let i = 0; i < n; i++) {
        const j = i * 3, fx = (p[j] - lo[0]) / cell + 1, fy = (p[j + 1] - lo[1]) / cell + 1, fz = (p[j + 2] - lo[2]) / cell + 1, x0 = fx | 0, y0 = fy | 0, z0 = fz | 0; let X = 0, Y = 0, Z = 0;
        for (let c = 0; c < 8; c++) { const ox = c & 1, oy = (c >> 1) & 1, oz = c >> 2, w = (ox ? fx - x0 : 1 - fx + x0) * (oy ? fy - y0 : 1 - fy + y0) * (oz ? fz - z0 : 1 - fz + z0), at = (x0 + ox + sy * (y0 + oy) + sz * (z0 + oz)) * 18; if (w > 0) for (let s = 0; s < 3; s++) { const v = q[j + s], o = at + (s * 2 + (v < 0 ? 1 : 0)) * 3, m = w * v * v; X += G[o] * m; Y += G[o + 1] * m; Z += G[o + 2] * m; } }
        let r = Math.hypot(X, Y, Z); if (r > 0) { X = X / r * 0.75 + q[j] * 0.25; Y = Y / r * 0.75 + q[j + 1] * 0.25; Z = Z / r * 0.75 + q[j + 2] * 0.25; r = Math.hypot(X, Y, Z); } if (!(r > 0.05)) { X = q[j]; Y = q[j + 1]; Z = q[j + 2]; r = 1; } form[i * 4] = X / r * 127; form[i * 4 + 1] = Y / r * 127; form[i * 4 + 2] = Z / r * 127;
        const s = own[k][i] * 3; r = Math.hypot(sum[s], sum[s + 1], sum[s + 2]); const good = r > 0.4; for (let c = 0; c < 3; c++) line[i * 4 + c] = (good ? sum[s + c] / r : q[j + c]) * 127; line[i * 4 + 3] = 127;
      }
      g.setAttribute('aForm', new THREE.BufferAttribute(form, 4, true)); g.setAttribute('aLine', new THREE.BufferAttribute(line, 4, true));
    });
  }
}

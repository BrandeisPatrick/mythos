// What the bodies are made of: cloth is woven, leather grained, metal hammered, bone porous. Used by the game (world.js) and the viewer (toon.js).
// The fine structure is one stack of sixteen seamless tiles (tools/detail.py): slope, tone and roughness. It sticks to the body, laid on from
// three sides at rest, in centimetres of the table. On top of it the painter's rules: hollows darker and richer, worn edges lighter, broad strokes of
// the brush, light that breaks along the grain, and an own kind of highlight for metal, cloth, skin, hair and gems.
import * as THREE from 'three';

export const LAYERS = ['weave', 'brocade', 'leather', 'scales', 'hide', 'hammered', 'brushed', 'bone', 'stone', 'lacquer', 'skin', 'hair', 'bark', 'veins', 'crystal', 'fur'];
// Of each: size of a tile in metres, depth of its relief, strength of its tone, how much its roughness changes | roughness, highlight, sheen, wear of the edges
const MADE = {
  weave: [0.4, 0.3, 0.7, 0.3, 0.92, 0.05, 0.5, 0.45], brocade: [0.8, 0.5, 1, 0.5, 0.7, 0.2, 0.42, 0.3], leather: [0.56, 0.42, 0.85, 0.5, 0.58, 0.42, 0.06, 0.9], scales: [0.72, 0.9, 1, 0.5, 0.5, 0.4, 0.08, 0.5],
  hide: [1.05, 0.62, 0.85, 0.4, 0.66, 0.26, 0.1, 0.45], hammered: [0.7, 0.13, 0.5, 0.7, 0.3, 1, 0, 0.8], brushed: [0.9, 0.05, 0.35, 0.6, 0.27, 1, 0, 0.8], bone: [0.9, 0.55, 1, 0.5, 0.6, 0.24, 0.05, 0.5],
  stone: [1, 0.9, 1, 0.3, 0.9, 0.06, 0.03, 0.8], lacquer: [1, 0.18, 0.7, 0.9, 0.32, 0.6, 0, 0.75], skin: [0.6, 0.4, 0.7, 0.5, 0.6, 0.22, 0.12, 0.2], hair: [0.7, 0.8, 0.9, 0.4, 0.5, 0.5, 0.1, 0.3],
  bark: [1, 1, 0.95, 0.3, 0.9, 0.08, 0.04, 0.6], veins: [0.85, 0.6, 0.9, 0.4, 0.6, 0.24, 0.3, 0.3], crystal: [0.8, 0.3, 0.9, 0.3, 0.14, 1, 0, 0.8], fur: [0.75, 0.75, 1, 0.3, 0.8, 0.12, 0.35, 0.3],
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

const list = (a, b) => `vec4[16](${LAYERS.map((k) => `vec4(${MADE[k].slice(a, b).map((x) => x.toFixed(3)).join(',')})`).join(',')})`;
const VERTEX = `flat varying vec4 vMade, vGrip; flat varying vec2 vPart; varying vec3 vRest; varying vec4 vWorn;
  const vec4 MADE[16] = ${list(0, 4)}, GRIP[16] = ${list(4, 8)};
  uniform float uMade;
  #ifdef PAINTED
    attribute vec4 color;
  #endif
`;
const VERTEX_MAIN = `
  vRest = normal; float part = uMade * 16. + 3.; vec3 at = position * uFit; float broad = sin(at.x * 2.3 + at.y * 1.7 + 1.9 * sin(at.y * 1.3 - at.z * 2.1)) * .5 + sin(at.y * 4.3 - at.x * 3.1 + 1.6 * sin(at.z * 3.7 + at.x * 1.9)) * .4; vWorn = vec4(1., .5, 1., broad); // broad: large soft patches over the whole body
  #ifdef PAINTED
    part = floor(color.b * 255. + .5); vWorn.xyz = color.rga;
  #endif
  int made = int(part) / 16; float own = part - float(made) * 16.; vMade = MADE[made]; if (own > 7.5) vMade.yzw = vec3(0., 1., .1); vGrip = GRIP[made]; if (made == 14 && own > 7.5) vGrip.w = 0.; /* painted glass, above all eyes: a small ball is bent everywhere, that is no worn edge */ vPart = vec2(float(made), mod(own, 8.) / 6.); // 8 and more: plain, the shine of the material without its relief and with a trace of its tone
`;
const FRAGMENT = `
  precision highp sampler2DArray;
  uniform sampler2DArray uDetail; uniform vec3 uKey, uShade; flat varying vec4 vMade, vGrip; flat varying vec2 vPart; varying vec3 vRest; varying vec4 vWorn; float sunlit = 1.;
  float top(vec3 c) { return max(c.r, max(c.g, c.b)); }
  vec3 deep(vec3 c) { float m = top(c), low = min(c.r, min(c.g, c.b)); return c * mix(vec3(.62, .6, .78), c / max(m, .02), smoothstep(.04, .4, (m - low) / max(m, .02))) ; } // the same colour in the shade: richer, never grey
`;
// The structure at this point: d = slope, tone, roughness; its slope on the body is turned into a slope in the picture, so that skinning needs no thought.
const SAMPLE = `
  vec3 px = dFdx(vBody), py = dFdy(vBody), body = vBody / vMade.x, side3 = abs(normalize(vRest)), slope = vec3(0.), w = side3 * side3; vec4 grain = vec4(.5); w *= w * side3;
  #ifndef PLAIN
  { float most = max(w.x, max(w.y, w.z)); bvec3 m = bvec3(w.x >= most, w.y >= most && w.x < most, w.z >= most && w.x < most && w.y < most);
    vec4 a = texture(uDetail, vec3(m.x ? vec2(body.z, -body.y) : m.y ? body.xz : vec2(body.x, -body.y), vPart.x)); vec2 g = a.rg - .5; grain = a; slope = m.x ? vec3(0., -g.y, g.x) : m.y ? vec3(g.x, 0., g.y) : vec3(g.x, -g.y, 0.); // the side it faces most
    #ifndef SMALL
    if (max(dot(px, px), dot(py, py)) < .00014 * vMade.x * vMade.x) { // near enough to see: the other sides as well, so that no seam shows
      vec3 v = max(w - most * .12, 0.), bx = px / vMade.x, by = py / vMade.x; v /= v.x + v.y + v.z; float k = m.x ? v.x : m.y ? v.y : v.z; grain *= k; slope *= k;
      if (!m.x && v.x > 0.) { a = textureGrad(uDetail, vec3(body.z, -body.y, vPart.x), vec2(bx.z, -bx.y), vec2(by.z, -by.y)); grain += a * v.x; slope += vec3(0., .5 - a.g, a.r - .5) * v.x; }
      if (!m.y && v.y > 0.) { a = textureGrad(uDetail, vec3(body.xz, vPart.x), bx.xz, by.xz); grain += a * v.y; slope += vec3(a.r - .5, 0., a.g - .5) * v.y; }
      if (!m.z && v.z > 0.) { a = textureGrad(uDetail, vec3(body.x, -body.y, vPart.x), vec2(bx.x, -bx.y), vec2(by.x, -by.y)); grain += a * v.z; slope += vec3(a.r - .5, .5 - a.g, 0.) * v.z; }
    }
    #endif
  }
  #endif
  float tone = (grain.b - .5) * (vMade.y > 0. ? 2. : .3), broad = vWorn.w;
  vec3 flatN = nonPerturbedNormal, r1 = cross(dFdy(-vViewPosition), normal), r2 = cross(normal, dFdx(-vViewPosition)); float det = dot(dFdx(-vViewPosition), r1);
  { vec2 dh = vec2(dot(slope, px), dot(slope, py)) * vMade.y * 5.; normal = normalize(abs(det) * normal - sign(det) * (dh.x * r1 + dh.y * r2)); }
`;
// The paint: strokes and grain in the colour, hollows, edges.
const PAINT = (kind) => `
  float open = min(vWorn.x * 1.55, 1.), near = min(vWorn.z * 1.25, 1.), bend = (vWorn.y - .5) * 2.;
  vec3 c = diffuseColor.rgb; float t = tone * vMade.z, more = broad * .5 + (vPart.y - .5) * .5;
  c *= 1. + more * vec3(.3, .24, .18);                                                                // no two parts, no two places quite alike
  c = mix(c, deep(c) * .55, clamp(-t, 0., 1.)); c = mix(c, c * 1.3${kind === 'metal' ? '' : ' + top(c) * .08 + .035 * vGrip.y'}, clamp(t, 0., 1.));
  float hollow = clamp(1. - open + max(-bend, 0.) * .55 + (1. - near) * .5, 0., 1.); c = mix(c, deep(c) * .5, hollow * .7);
  float worn = smoothstep(.16, .5, bend * open + tone * .22 + broad * .12) * vGrip.w; c = mix(c, ${kind === 'metal' ? 'c * 1.45 + .02' : 'vGrip.y > .9 ? max(c * 1.5, mix(c, vec3(.4, .43, .5), .75)) : c * 1.35 + vec3(.1, .095, .085) * (.4 + top(c))'}, worn * .7);
  diffuseColor.rgb = c;
  roughnessFactor = clamp(vGrip.x + (grain.a - .5) * vMade.w * 1.4 + hollow * .2 - worn * ${kind === 'metal' ? '.12' : '-.06'}, .06, 1.);
`;
// Light like in a painted film: a clear step, broken up by the grain; hollows fall into the shade first; the shade keeps its colour.
// Everything that is neither metal nor stone from a jeweller.
const SOLID = `
  film = paint * mix(shade, uKey, step1 * (.84 + .16 * step2)) * (.72 + .28 * high);
  film += paint * vec3(.5, .13, .07) * uKey * step1 * (1. - step1) * 1.3 * smoothstep(.0, .3, paint.r - paint.b * .6) * (1. - white); // a warm breath where light turns to shade
  float dull = roughnessFactor, spot; vec3 T = vec3(0.);
  if (vPart.x == 11.) { vec2 dy = vec2(dFdx(vBody.y), dFdy(vBody.y)); T = normalize(sign(det) * (dy.x * r1 + dy.y * r2) + 1e-6); float a = dot(normalize(T + n * tone * .5), H), b = dot(normalize(T + n * (tone * .6 - .25)), H); spot = pow(max(1. - a * a, 0.), 26.) * .8 + pow(max(1. - b * b, 0.), 60.) * .5; } // hair shines in rings
  else spot = pow(max(dot(n, H), 0.), 3. + 120. * pow(1. - dull, 3.)) * (1.25 - dull);
  film += mix(paint, vec3(1.), .55) * uKey * spot * vGrip.y * (.35 + .65 * step1) * (1. - hollow) * (.75 + .5 * tone);
  film += reflectedLight.indirectSpecular * vGrip.y * 1.1 * (1. - hollow);
  film += (paint * .75 + .05) * mix(shade, uKey, .6) * pow(edge, 2.6) * vGrip.z * (1. + tone * .5);`;
const FILM = (kind) => `{
  vec3 n = normal, eye = normalize(vViewPosition), paint = diffuseColor.rgb; float white = smoothstep(.45, .95, dot(paint, vec3(.3, .59, .11))); paint *= mix(1., .76, white);
  float side = 1. - clamp(dot(eye, n), 0., 1.), edge = 1. - clamp(dot(eye, flatN), 0., 1.), high = smoothstep(-.1, .55, vAt.y / uTall);
  vec3 L = normalize(vec3(-.5, .62, .6)), H = normalize(L + eye);
  float d = dot(n, L) + tone * .1 * vMade.z - hollow * .35, sun = mix(.45, 1., sunlit), step1 = smoothstep(.0, .24, d) * sun, step2 = smoothstep(.5, .95, d) * sun;
  vec3 shade = uShade * mix(vec3(1.), paint / max(top(paint), .05), .45);
  vec3 film;${kind === 'metal' ? `
  vec3 r = reflect(-eye, n); float up = r.y + r.x * -.18 + broad * .16 + tone * .06, soft = .03 + roughnessFactor * .3; // the sky of a painter: dark floor, bright horizon, deep blue above
  float sky = mix(.42, .06, smoothstep(-.85, -.08, up)); sky = mix(sky, 1.25, smoothstep(-soft, soft, up)); sky = mix(sky, .5, smoothstep(.16, .3 + soft, up)); sky = mix(sky, .3, smoothstep(.45, .8, up)); sky = mix(sky, 1., smoothstep(.84, .97, up));
  vec3 bright = mix(paint, top(paint) * vec3(1.04, .97, .84), .2) * 2.; film = sky < .5 ? mix(deep(paint) * uShade * .9, paint * mix(uShade * 1.4, uKey, .6), sky * 2.) : mix(paint * mix(uShade * 1.4, uKey, .6), bright * uKey, sky - .5);
  film *= mix(.6, 1.1, step1) * (.74 + .26 * high);
  float hot = pow(max(dot(n, H), 0.), 6. + 110. * (1. - roughnessFactor) * (1. - roughnessFactor)); film += mix(paint, vec3(1.), .35) * uKey * hot * (.3 + .7 * step1) * (1.15 - roughnessFactor) * 1.5 * (1. - hollow);
  film += reflectedLight.indirectSpecular * .5 * (1. - hollow * .8) + min(reflectedLight.directSpecular, vec3(1.)) * .22;` : kind === 'gem' ? `
  if (vPart.x == 14.) {
  vec3 way = normalize(vAt - cameraPosition); float inner = (textureGrad(uDetail, vec3((vBody.xy + way.xy * .16 + vBody.z * .4) * 1.7, 14.), px.xy * 1.7, py.xy * 1.7).b - .5) * 2.; // what lies deep inside moves against what lies on top
  vec3 heart = mix(deep(paint) * .6, paint * 1.25 + .06, clamp(.42 + inner * .7 + edge * .3, 0., 1.)); film = heart * mix(shade * 1.25, uKey, clamp(step1 * .7 + smoothstep(.0, -.7, d) * .45, 0., 1.)) * (.76 + .24 * high); // light falls through and comes out below
  float hot = pow(max(dot(n, H), 0.), 160.) * 1.6 + smoothstep(.55, .9, side) * .22; film += uKey * hot + reflectedLight.indirectSpecular * .9 + min(reflectedLight.directSpecular * .3, vec3(.5));
  } else {${SOLID}
  }` : SOLID}
  outgoingLight = film + totalEmissiveRadiance;
  float rim = smoothstep(.66, .8, edge) * smoothstep(-.1, .5, n.y * .7 + n.x * .5); outgoingLight += (paint * .8 + .1) * uKey * rim * .5 * (1. - hollow * .7); }`;

// Only the highlights are left to the renderer, and those of the lamps only on metal and gems: the rest of its light is not used, so it is not computed.
const PARS = (kind) => THREE.ShaderChunk.lights_physical_pars_fragment.replace(/#define RE_Direct\s+RE_Direct_Physical/, `void RE_Direct_Film(const in IncidentLight l, const in vec3 p, const in vec3 n, const in vec3 eye, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { ${gleams(kind) ? 'float k = saturate(dot(n, l.direction)); if (k > 0.) o.directSpecular += k * l.color * BRDF_GGX(l.direction, eye, n, m);' : ''} }
#define RE_Direct RE_Direct_Film`);
const BEGIN = THREE.ShaderChunk.lights_fragment_begin.replace('directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow(', 'directLight.color *= sunlit = ( directLight.visible && receiveShadow ) ? getShadow(');

// Changes the shader of a material made by surface(). The caller has declared vAt, vBody (metres at rest) and uTall.
export function work(s, m, light) {
  const { kind, painted, one, plain, made } = m.userData; Object.assign(s.uniforms, light, { uDetail: detail, uMade: made });
  const flags = `${painted ? '#define PAINTED\n' : ''}${one ? '#define SMALL\n' : ''}${plain ? '#define PLAIN\n' : ''}`;
  s.vertexShader = flags + s.vertexShader.replace('void main() {', `${VERTEX}\nvoid main() {`).replace('#include <project_vertex>', `#include <project_vertex>\n${VERTEX_MAIN}`);
  s.fragmentShader = flags + s.fragmentShader.replace('#include <lights_physical_pars_fragment>', PARS(kind)).replace('#include <lights_fragment_begin>', BEGIN)
    .replace('#include <lights_fragment_maps>', `#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)${plain && !gleams(kind) ? ' && 0' : ''}\n if (vGrip.y > .15) radiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness);\n#endif`)
    .replace('#include <lights_fragment_end>', 'reflectedLight.indirectSpecular += radiance * (material.specularColorBlended * material.dfg.x + material.specularF90 * material.dfg.y);')
    .replace('void main() {', `${FRAGMENT}\nvoid main() {`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${SAMPLE}${PAINT(kind)}`)
    .replace('#include <opaque_fragment>', `${FILM(kind)}\n#include <opaque_fragment>`);
}
export const gleams = (kind) => kind === 'metal' || kind === 'gem';

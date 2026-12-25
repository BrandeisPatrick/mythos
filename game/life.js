// What moves on a ground: water and lava flow, flames lick, wheels turn, cloth and leaves sway, the crowd stirs.
// blender/ground.py marks the shapes (move=dict(do=...)); here they get their shader or their turn. Everything hangs on one clock, so it can stand still.
import * as THREE from 'three';

const N2 = `float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }`;
const HAZE = 'vec3 hazy(vec3 c, vec3 at){ return mix(c, uHaze.rgb, uHaze.a * smoothstep(17., 46., length(at))); }'; // far things fade, as in the baked pictures

// Shapes that keep their baked picture and only shift: how far (w: 0 where they are held, 1 at the loose end), in the world.
const SHIFT = {
  sway: 'float k = _w * uAmp; at.xyz += k * vec3(sin(uTime * 1.3 + at.x * .4 + at.y * .5), .2 * sin(uTime * 1.9 + at.x), cos(uTime * 1.1 + at.z * .45 + at.y * .6));',
  bob: 'at.y += uAmp * sin(uTime * .9 + at.x * .35 + at.z * .27);',
  // The wave runs round the stands, everybody fidgets a little, and all of them jump when a blow lands.
  crowd: 'float a = atan(at.z, at.x); at.y += .55 * pow(max(0., sin(a * .5 - uTime * .35)), 60.) + .05 * sin(uTime * 2.6 + at.x * 1.1 + at.z * 1.7) + uJoy * .3 * abs(sin(uTime * 8. + at.x * 1.3 + at.z * .9));',
};
const FLOW = { // the land around: the same picture, drawn along by slow eddies; two phases that fade into each other
  water: 'c.rgb += uGlint * smoothstep(.62, .8, n2(p * 1.2 + vec2(uTime * .5, 0.)) * n2(p * 1.6 - vec2(0., uTime * .4)) * 1.7) * (1. - smoothstep(20., 40., length(p)));',
  lava: 'c.rgb *= .72 + .75 * n2(p * .22 + vec2(uTime * .12, -uTime * .07));',
  mist: '',
  fog: 'float f = .6 * n2(p * .1 + uTime * .06) + .4 * n2(p * .23 - uTime * .05); c.rgb = mix(c.rgb, uGlint, .75 * smoothstep(.42, .72, f));',
};

export function quicken(root, info) {
  const time = { value: 0 }, joy = { value: 0 }, haze = { value: new THREE.Vector4(...new THREE.Color(info.haze?.[0] ?? '#000').toArray(), info.haze?.[1] ?? 0) }, turns = [], bright = info.bright ?? 1, col = (c, k = 1) => ({ value: new THREE.Color(c).multiplyScalar(k * bright) });
  const patch = (m, key, uniforms, vertex, fragment) => {
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { uTime: time, uJoy: joy, uHaze: haze }, uniforms);
      s.vertexShader = s.vertexShader.replace('void main() {', `attribute float _w; uniform float uTime, uAmp, uJoy; varying vec3 vAt;\nvoid main() {`).replace('#include <project_vertex>', `vec4 at = modelMatrix * vec4(transformed, 1.); ${vertex} vAt = at.xyz; vec4 mvPosition = viewMatrix * at; gl_Position = projectionMatrix * mvPosition;`);
      if (fragment) s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform float uTime; uniform vec4 uHaze; varying vec3 vAt; ${fragment.head ?? ''}\n${N2}\nvoid main() {`).replace('#include <map_fragment>', fragment.map ?? '#include <map_fragment>').replace('#include <opaque_fragment>', `${fragment.end ?? ''}\n#include <opaque_fragment>`);
    }; m.customProgramCacheKey = () => key;
  };
  const parts = []; root.updateMatrixWorld(true); root.traverse((o) => { if (o.isMesh) parts.push(o); });
  for (const o of parts) {
    const g = o.geometry, v = o.userData.move ? JSON.parse(o.userData.move) : null;
    if (!v) {
      const f = info.flow; if (f && o.material.transparent && o.material.map) patch(o.material, `flow ${f.do}`, { uFlow: { value: new THREE.Vector3(f.speed ?? 0.08, f.far ?? 0.02, 0) }, uGlint: col(f.glint ?? '#fff', f.shine ?? 0.3) }, '', { head: 'uniform vec3 uFlow, uGlint;', map: `
        vec2 p = vAt.xz, d = vec2(n2(p * .11 + 7.), n2(p * .11 + 31.)) * 2. - 1.; float ph = uTime * uFlow.x, p0 = fract(ph), p1 = fract(ph + .5); d *= uFlow.y;
        vec4 c = mix(texture2D(map, vMapUv + d * (p0 - .5)), texture2D(map, vMapUv + d * (p1 - .5)), abs(p0 * 2. - 1.)); ${FLOW[f.do]} diffuseColor *= c;` });
      continue;
    }
    if (SHIFT[v.do]) { patch(o.material = o.material.clone(), v.do, { uAmp: { value: v.amp ?? 0.1 } }, SHIFT[v.do]); o.frustumCulled = false; }
    else if (v.do === 'pulse') patch(o.material = o.material.clone(), 'pulse', { uAmp: { value: v.amp ?? 0.3 }, uRate: { value: v.speed ?? 1.5 } }, '', { head: 'uniform float uAmp, uRate;', end: 'outgoingLight *= 1. + uAmp * sin(uTime * uRate - length(vAt.xz) * .22 + vAt.y * .35);' });
    else if (v.do === 'turn' || v.do === 'swing') { // about a point and an axis, given as Blender counts: x, y away, z up
      const [x, y, z] = v.at, [i, j, k] = v.axis, pivot = new THREE.Group(); pivot.position.set(x, z, -y); root.add(pivot); pivot.updateMatrixWorld(true); pivot.attach(o); turns.push({ pivot, axis: new THREE.Vector3(i, k, -j).normalize(), ...v });
    } else if (v.do === 'flame') {
      o.material = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTime: time, uHaze: haze, uCol: col(v.col), uHot: col(v.hot ?? '#fff0c0') },
        vertexShader: `uniform float uTime; varying vec3 vAt; varying vec4 f; void main(){ float s = floor(uv.x), a = uv.x * 6.2832, v = uv.y; vec4 at = modelMatrix * vec4(position, 1.);
          vec2 n = vec2(cos(a), -sin(a)); f = vec4(abs(dot(normalize(cameraPosition.xz - at.xz), n)), v, s, n.x * 1.5 + n.y * 2.1); at.xz += v * v * .16 * vec2(sin(uTime * 4.7 + s * 2.3), cos(uTime * 3.9 + s * 1.7)); vAt = at.xyz; gl_Position = projectionMatrix * viewMatrix * at; }`,
        fragmentShader: `uniform float uTime; uniform vec4 uHaze; uniform vec3 uCol, uHot; varying vec3 vAt; varying vec4 f; ${N2} ${HAZE}
          void main(){ float n = n2(vec2(f.w + f.z * 3.7, f.y * 2.6 - uTime * 2.1)) * .65 + n2(vec2(f.w * 2.3 + f.z, f.y * 5. - uTime * 3.4)) * .35, b = f.x * (1.12 - f.y) + (n - .5) * 1.25 * f.y; if (b < .16) discard;
          gl_FragColor = vec4(hazy(mix(uCol * .75, uHot * 1.25, smoothstep(.2, .85, b)), vAt), 1.); }` });
    } else if (v.do === 'fall') {
      const hot = !!v.hot; o.renderOrder = 0;
      o.material = new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: hot, uniforms: { uTime: time, uHaze: haze, uDeep: col(v.a, v.shine ?? 0.8), uFoam: col(v.b, v.shine ?? 0.8), uHot: col(v.hot ?? v.b, 1.3), uRate: { value: v.speed ?? 1 } },
        vertexShader: 'varying vec3 vAt; varying vec2 f; void main(){ vec4 at = modelMatrix * vec4(position, 1.); vAt = at.xyz; f = uv; gl_Position = projectionMatrix * viewMatrix * at; }',
        fragmentShader: `uniform float uTime, uRate; uniform vec4 uHaze; uniform vec3 uDeep, uFoam, uHot; varying vec3 vAt; varying vec2 f; ${N2} ${HAZE}
          void main(){ float s = floor((f.x + 2.) / 4.), u = f.x - s * 4., y = vAt.y, v = f.y, t = uTime * uRate, q = n2(vec2(u * 5. + s * 9., y * .2 + t * .55)) * .6 + n2(vec2(u * 13. + s * 5., y * .45 + t * 1.1)) * .4, rag = n2(vec2(u * 3. + s * 7., y * .5 + t * .7)) - .5;
          float a = ${hot ? 'smoothstep(1.02, .94, abs(u) + rag * .25)' : 'smoothstep(1.02, .7, abs(u) + rag * .5) * smoothstep(0., .05, v) * (1. - .92 * smoothstep(.8, 1., v)) * (.62 + .5 * q)'}; if (a < .02) discard;
          vec3 c = mix(uDeep, uFoam, smoothstep(.3, .72, q + .35 * smoothstep(.16, 0., v) + .4 * smoothstep(.7, 1., v))); ${hot ? 'c = mix(c, uHot, smoothstep(.55, .85, q)); c = mix(c, uDeep * .25, smoothstep(.36, .2, q));' : ''} gl_FragColor = vec4(hazy(c, vAt), min(a, 1.)); }` });
    }
  }
  if (info.stars) root.add(stars(info.stars, time));
  return (now, dt = 0, cheer = 0) => { time.value = now; joy.value = cheer; for (const t of turns) t.pivot.quaternion.setFromAxisAngle(t.axis, t.do === 'turn' ? now * t.speed + (t.beat ? ticked(now * t.beat) * t.step : 0) : (t.amp ?? 0.1) * Math.sin(now * (t.speed ?? 1) + (t.phase ?? 0))); };
}
// A second dress for scenery that can part: a soft hole opens round each of the two in hole (seen from the camera: x, y, z, radius) and right before the lens.
// It is worn only while something is in the way, as a shader that can leave points out is slower.
export function parting(m, hole, ajar) {
  const c = m.clone();
  c.onBeforeCompile = (s, r) => {
    m.onBeforeCompile(s, r); Object.assign(s.uniforms, { uHole: hole, uAjar: ajar });
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vSee;\nvoid main() {').replace(/#include <project_vertex>|gl_Position = projectionMatrix \* mvPosition;/, (x) => `${x}\nvSee = mvPosition.xyz;`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vSee; uniform vec4 uHole[2]; uniform float uAjar;
      void main() { float far = -vSee.z, a = smoothstep(3.2, 1.6, far);
        for (int i = 0; i < 2; i++) { vec4 h = uHole[i]; if (h.w > 0. && far < -h.z - h.w * .4) a = max(a, smoothstep(1.5, .9, length(vSee.xy / far + h.xy / h.z) * -h.z / h.w)); }
        if (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) < a * uAjar) discard;`);
  };
  c.customProgramCacheKey = () => `${m.customProgramCacheKey()} parts`; return c;
}
const ticked = (x) => Math.floor(x) + THREE.MathUtils.smoothstep(x % 1, 0, 0.22); // the hand of a clock: it jumps, then rests
// Stars as sharp points far away, each twinkling at its own pace. list: 'direction,height,size ...' in thousandths of a radian and hundredths.
function stars(list, uTime) {
  const l = list.split(' ').map((x) => x.split(',').map(Number)), at = new Float32Array(l.length * 3), k = new Float32Array(l.length);
  l.forEach(([a, e, s], i) => { a /= 1000; e /= 1000; at.set([300 * Math.cos(e) * Math.cos(a), 300 * Math.sin(e), -300 * Math.cos(e) * Math.sin(a)], i * 3); k[i] = s / 100; });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('k', new THREE.BufferAttribute(k, 1));
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime, uSize: { value: 2.6 * Math.min(devicePixelRatio, 2) } },
    vertexShader: 'attribute float k; uniform float uTime, uSize; varying float a; void main(){ a = min(1., .35 + k) * (.75 + .25 * sin(uTime * (1. + fract(position.x) * 2.) + position.z)); gl_PointSize = uSize * (.7 + k); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying float a; void main(){ gl_FragColor = vec4(vec3(1., .97, .92) * 1.3, a * smoothstep(.5, .15, length(gl_PointCoord - .5))); }' }));
  o.frustumCulled = false; return o;
}

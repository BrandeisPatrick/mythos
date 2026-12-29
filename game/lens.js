// Liquid glass over the table: the last drawing pass bends the picture behind every element of the class "pane", the way thick glass does at its round rim.
// Browsers cannot do that by themselves (Safari has no lens for what lies behind an element), and it costs less than their blur: only the dots under a pane are drawn differently.
// The element itself holds nothing but its sign or word. Where no table is drawn (start page, sheets), game/skin.css makes the glass.
import * as THREE from 'three';

const MOST = 14, L = document.documentElement;
const HEAD = `uniform vec4 uPane[${MOST}]; uniform vec2 uRim[${MOST}]; uniform vec2 uField; uniform float uSoft;
  float there = 0., deep = 0., thick = 1.; vec2 way = vec2(0.);`; // there: how much glass, deep: distance from its edge, way: where the edge lies
const BEND = `vec2 at = vUv * uField;
  for (int i = 0; i < ${MOST}; i++) { if (uRim[i].y <= 0.) continue; vec2 q = at - uPane[i].xy, a = abs(q) - uPane[i].zw + uRim[i].x; float d = length(max(a, 0.)) + min(max(a.x, a.y), 0.) - uRim[i].x;
    if (d < .5) { deep = -d; there = uRim[i].y * clamp(.5 - d, 0., 1.); thick = uRim[i].x; way = sign(q) * (max(a.x, a.y) > 0. ? normalize(max(a, 0.) + 1e-4) : a.x > a.y ? vec2(1., 0.) : vec2(0., 1.)); } }
  if (there > 0.) { float t = clamp(1. - deep / thick, 0., 1.); vec2 off = -way * (1. - sqrt(1. - t * t * .98)) * thick * 2.1; vec3 c = vec3(0.);
    for (int k = 0; k < 6; k++) { float w = float(k) * 1.0472 + .4; vec2 j = vec2(cos(w), sin(w)) * uSoft * (mod(float(k), 2.) < .5 ? 1. : .5); c += vec3(texture2D(tDiffuse, (at + off * .9 + j) / uField).r, texture2D(tDiffuse, (at + off + j) / uField).g, texture2D(tDiffuse, (at + off * 1.1 + j) / uField).b); }
    gl_FragColor.rgb = mix(gl_FragColor.rgb, c / 6., there); }`;
// Darker, so that white can be read on it, richer, and lit from the upper left: a bright line where the rim faces the light, a fainter one across from it.
const SHINE = `if (there > 0.) { float t = clamp(1. - deep / thick, 0., 1.), k = dot(way, vec2(-.55, .835)), line = smoothstep(2.4, .4, deep); vec3 c = gl_FragColor.rgb; float grey = dot(c, vec3(.3, .59, .11));
    c = max(mix(vec3(grey), c, 1.3), 0.) * mix(.58, .92, t * t) + .012; c += line * (k > 0. ? .1 + .75 * k * k : .1 + .4 * k * k) + t * t * t * .07; gl_FragColor.rgb = mix(gl_FragColor.rgb, c, there); }`;

export function lens(pass) {
  const u = pass.uniforms, m = pass.material, all = L.dataset.look ? [] : document.getElementsByClassName('pane'), known = new WeakMap(); let shown = [];
  Object.assign(u, { uPane: { value: Array.from({ length: MOST }, () => new THREE.Vector4()) }, uRim: { value: Array.from({ length: MOST }, () => new THREE.Vector2()) }, uField: { value: new THREE.Vector2(1, 1) }, uSoft: { value: 1.6 } });
  m.uniforms = u; m.fragmentShader = m.fragmentShader.replace('void main() {', `${HEAD}\nvoid main() {`).replace('gl_FragColor = texture2D( tDiffuse, vUv );', `$&\n${BEND}`).replace('// color space', SHINE);
  return {
    // Before every picture: where the panes are. One that comes or goes does so within a sixth of a second.
    look(W, H, dt = 1 / 60) {
      u.uField.value.set(W, H); let n = 0;
      for (const e of all) {
        const s = known.get(e) ?? { k: 0 }, on = e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && !e.matches('.nopane *'); if (!on && s.k <= 0) continue; if (n === MOST) break;
        const r = on ? e.getBoundingClientRect() : s.r; if (!r?.width) continue; if (s.w !== r.width) { s.w = r.width; s.round = parseFloat(getComputedStyle(e).borderTopLeftRadius) || 1; }
        s.r = r; s.k = Math.min(1, Math.max(0, s.k + (on ? dt : -dt) * 6)); known.set(e, s);
        u.uPane.value[n].set(r.left + r.width / 2, H - r.top - r.height / 2, r.width / 2, r.height / 2); u.uRim.value[n++].set(Math.min(s.round, r.width / 2, r.height / 2), s.k);
      }
      for (let i = n; i < MOST; i++) u.uRim.value[i].y = 0; shown = n;
    },
    get shown() { return shown; }, on(yes) { if (!L.dataset.look) L.toggleAttribute('data-lens', yes); },
  };
}

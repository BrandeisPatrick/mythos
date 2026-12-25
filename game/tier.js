// How much a device can bear: three tiers, the first choice between them, and the pilot that corrects it by what is measured (docs/PERFORMANCE.md).
// Nothing here knows three.js, so all of it can be tested without a browser.
export const TIERS = ['weak', 'middle', 'strong'];

// What each tier draws. small: a phone, whose dots are too fine to tell some of it.
// dots: at most so many of the screen's dots to a point. film: half the memory for the picture that is drawn into. shadow: width of its picture, 0 = a soft dark
// spot instead. tiles: the fine structure of the bodies, sides: from how many sides it is laid on. live: the element runs over the skin. lean: only the far body,
// with only the points it needs. skin, slope: widest pictures of a monster's colours and relief [others, bosses]. soil: share of the ground's pictures.
// yard: widest picture of a graveyard. sky: width of the picture the reflections come from. specks: share of what drifts. fps, idle: pictures a second, and when nothing happens.
export function plan(tier, small) {
  const P = {
    weak: { dots: 1.5, samples: 2, film: true, shadow: 0, glow: false, tiles: 0, sides: 1, live: false, lean: true, skin: [512, 768], slope: [512, 512], soil: 0.5, yard: 256, sky: 512, specks: 0.3, sharpen: 2, fps: 30, idle: 20 },
    middle: { dots: 2, samples: 2, film: false, shadow: 1536, glow: true, tiles: 256, sides: 1, live: true, lean: false, skin: [1024, 1536], slope: [768, 1024], soil: 0.75, yard: 512, sky: 1024, specks: 0.6, sharpen: 8, fps: 60, idle: 30 },
    strong: { dots: 2, samples: 2, film: false, shadow: 2048, glow: true, tiles: 512, sides: 3, live: true, lean: false, skin: [1024, 1536], slope: [1024, 1024], soil: 1, yard: 512, sky: 1024, specks: 0.6, sharpen: 8, fps: 60, idle: 30 },
  }[tier];
  if (!small && tier !== 'weak') Object.assign(P, tier === 'strong' ? { samples: 4, skin: [2048, 2048], slope: [2048, 2048], yard: 1024, specks: 1, idle: 60 } : { shadow: 2048, dots: 1.5, tiles: 512, soil: 1, yard: 1024, specks: 1 });
  return { tier, small, ...P };
}
// The steps the pilot goes when a device cannot keep up, least visible first: no soft glow and coarser bodies a little nearer; no specks; a new shadow only for every
// second picture; then sharpness; a steady 30 instead of an unsteady 45; at last no smoothed edges.
export const STEPS = [
  { glow: 1, near: 1, specks: 1, shots: 1, sharp: 1, fps: 60, smooth: 1 }, { glow: 0, near: 1.6, specks: 1, shots: 1, sharp: 1, fps: 60, smooth: 1 }, { glow: 0, near: 1.6, specks: 0, shots: 1, sharp: 1, fps: 60, smooth: 1 },
  { glow: 0, near: 1.6, specks: 0, shots: 2, sharp: 1, fps: 60, smooth: 1 }, { glow: 0, near: 1.6, specks: 0, shots: 2, sharp: 0.82, fps: 60, smooth: 1 }, { glow: 0, near: 1.6, specks: 0, shots: 2, sharp: 0.82, fps: 30, smooth: 1 }, { glow: 0, near: 1.6, specks: 0, shots: 3, sharp: 0.66, fps: 30, smooth: 0 },
];
export const LAST = STEPS.length - 1;

// ---- the first choice
// By the name of the graphics card; null: the name says nothing (Apple tells every phone alike, some browsers hide it).
export function byName(name = '') {
  const n = name.toLowerCase(), is = (r) => r.test(n); let m;
  if (is(/swiftshader|llvmpipe|softpipe|basic render|software/)) return 'weak';
  if ((m = n.match(/adreno[^0-9]*(\d{3})/))) { const k = +m[1]; return k < 616 || k === 702 ? 'weak' : k < 730 ? 'middle' : 'strong'; }
  if ((m = n.match(/mali-g(\d+)/))) { const k = +m[1]; return k < 68 ? 'weak' : k < 700 ? 'middle' : 'strong'; }
  if (is(/immortalis/)) return 'strong'; if (is(/mali/)) return 'weak';
  if ((m = n.match(/xclipse\D*(\d+)/))) return +m[1] < 900 ? 'middle' : 'strong';
  if (is(/powervr|videocore|vivante|tegra/)) return 'weak';
  if (is(/apple m\d/)) return 'strong'; if (is(/apple/)) return null;
  if (is(/geforce|nvidia|quadro|rtx/)) return is(/geforce (?:gt )?[2-7]\d\d\b/) ? 'middle' : 'strong'; if (is(/radeon (?:rx|pro)/)) return 'strong'; if (is(/arc\b|iris/)) return 'strong'; if (is(/intel|radeon|amd/)) return 'middle';
  return null;
}
const less = (a, b) => (TIERS.indexOf(a) < TIERS.indexOf(b) ? a : b);
// memory: gigabytes as the browser tells them (rounded, at most 8; Apple says nothing), cores, power: billions of small sums a second in trial(), 0 = not tried.
export function firstTier({ gpu = '', memory, cores, small, power = 0 }) {
  let t = byName(gpu); if (!t) t = !power ? 'middle' : power < 60 ? 'weak' : power > 600 && !small ? 'strong' : 'middle';
  else if (power && power < 25) t = less(t, 'weak'); // a good name, and yet it hardly moves
  if (memory && memory <= 2) t = 'weak'; else if (memory && memory <= 4 && small) t = less(t, 'middle');
  if (cores && cores <= 2) t = less(t, 'middle'); if (cores && cores <= 4 && small && t !== 'weak' && memory && memory <= 4) t = 'weak'; return t;
}
// A test drawing, at most about 200 ms, on a canvas of its own: how many billion multiply-and-adds a second. The clock of a phone's card needs a moment to rise, so the best round counts.
export function trial(ms = 180) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const gl = c.getContext('webgl2', { antialias: false, powerPreference: 'high-performance' }); if (!gl) return 0;
  try {
    const p = gl.createProgram(); for (const [k, t] of [[gl.VERTEX_SHADER, '#version 300 es\nvoid main(){ gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }'], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; uniform vec4 k; out vec4 o; void main(){ vec4 a = gl_FragCoord.xyxy * .001; for (int i = 0; i < 64; i++) a = a.yzwx * a + k; o = fract(a); }']]) { const s = gl.createShader(k); gl.shaderSource(s, t); gl.compileShader(s); gl.attachShader(p, s); }
    gl.linkProgram(p); gl.useProgram(p); gl.uniform4f(gl.getUniformLocation(p, 'k'), 0.31, 0.17, 0.23, 0.29); gl.viewport(0, 0, 512, 512); const px = new Uint8Array(4), start = performance.now(), each = 512 * 512 * 64 * 4 / 1e9; let n = 1, best = 0;
    gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); // the first one also makes the program
    for (let t = performance.now(); t - start < ms;) { for (let i = 0; i < n; i++) gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const now = performance.now(), took = now - t; t = now; if (took > 4) best = Math.max(best, n * each / took * 1000); if (took > ms / 3) break; if (took < 25) n *= 2; }
    return best;
  } catch { return 0; } finally { gl.getExtension('WEBGL_lose_context')?.loseContext(); }
}
// ---- what is remembered for the next visit: { gpu, tier, step, high }. high: the highest tier that may still be tried, lowered whenever one was too much.
// How a visit ended says what the next one begins with: at the last step for long: one tier lower; without a single step for long: one tier higher, once.
export function learn(m, { step, low, free, crashed }) {
  const i = TIERS.indexOf(m.tier), top = TIERS.indexOf(m.high ?? 'strong');
  if ((crashed || low > 30) && i > 0) return { ...m, tier: TIERS[i - 1], high: TIERS[i - 1], step: 0 };
  if (free > 300 && step === 0 && m.sure === false && i < top) return { ...m, tier: TIERS[i + 1], step: 0 };
  return { ...m, step: Math.min(step, LAST) };
}

// ---- the pilot: down quickly, up slowly, never back and forth, and never while something is going on (quiet).
// It gets the time of every picture and answers with a new step, or null. idle: nothing happens and the rate is lowered on purpose.
export function createPilot({ fps = 60, step = 0, last = LAST } = {}) {
  let sum = 0, n = 0, slow = 0, calm = 0, wait = 15, climbed = -1e9, now = 0, goal = 0, low = 0, free = 0, rate = 0; const tried = {}; // tried: how often a step up was too much
  const at = (s) => Math.min(fps, STEPS[s].fps);
  return {
    get step() { return step; }, get low() { return low; }, get free() { return free; },
    set(s, f = fps) { step = goal = s; fps = f; sum = n = slow = calm = 0; },
    forget() { sum = n = 0; }, // the last moments say nothing: something was loaded, or a page lay over the table
    tick(real, { quiet = true, want = at(step), idle = false } = {}) {
      now += real; if (want !== rate) { rate = want; sum = n = 0; } sum += real; n++;
      if (sum >= 1 && n >= 12) {
        const over = sum / n * want, long = sum; sum = n = 0; // over: 1 = exactly as many pictures as wanted
        if (over > 1.36) { calm = 0; slow += over > 2 ? 2 : 1; } else { slow = 0; if (over >= 1.15) calm = 0; else if (!idle) { calm += long; if (step === 0) free += long; } } // an idle table proves nothing
        if (step === last && over > 1.36) low += long;
        if (slow >= 2 && goal <= step) { slow = 0; if (step < last) { goal = step + 1; if (now - climbed < 12) { tried[step] = (tried[step] ?? 0) + 1; wait = Math.min(240, wait * 2.5); } } }
        else if (calm > wait && step > 0 && goal >= step && (tried[step - 1] ?? 0) < 2) { calm = 0; goal = step - 1; }
      }
      if (goal === step || !quiet) return null; if (goal < step) climbed = now; step = goal; sum = n = slow = calm = 0; return step;
    },
  };
}

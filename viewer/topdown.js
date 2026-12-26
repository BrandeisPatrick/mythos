// The battle scene from above. Everything on it was rendered in Blender: the arena is one picture, and each monster's
// moves are strips of pictures (see blender/battle.py). This file only plays them, with camera moves, sparks and shake.
import { BASE } from './look.js';

const PLATE = { src: 'assets/board/arena.webp', width: 20 }; // metres across
const LEAN = Math.sin(58 * Math.PI / 180), REACH = 7.4, CLOSE = 4.5; // camera pitch; how far apart they stand; how near a blow lands
const SPAN = { small: 2.7, medium: 3.7, ace: 5 }; // metres across, so that the role shows at a glance
export const role = (c) => (c.level >= 7 ? 'ace' : c.level >= 5 ? 'medium' : 'small');
const smooth = (x, a = 0, b = 1) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const picture = async (src) => { const i = new Image(); i.src = src; await i.decode(); return i; };
const MOVES = ['idle', 'attack', 'defend'];
const get = async (src) => { const r = await fetch(src); if (!r.ok) throw new Error(`Missing ${src}`); return r; };
// The three moves of a side travel in one file (idle, attack, defend, measures; card.moves holds the lengths). Older ones are loose files.
const bundles = new Map();
async function bundle(c, who) {
  const key = `${c.slug}_${who}`;
  if (!bundles.has(key)) { const p = get(`${BASE}${c.slug}/battle/moves_${who}.webp`).then((r) => r.blob()); bundles.set(key, p); p.catch(() => bundles.delete(key)); }
  if (bundles.size > 6) bundles.delete(bundles.keys().next().value);
  const b = await bundles.get(key), at = [0];
  for (const n of c.moves[who]) at.push(at.at(-1) + n);
  return (i, type) => b.slice(at[i], at[i + 1], type);
}
const measures = async (c, who) => (c.moves ? JSON.parse(await (await bundle(c, who))(3, 'application/json').text()) : (await get(`${BASE}${c.slug}/battle/strips.json`)).json());
const strip = async (c, who, move, file) => (c.moves ? createImageBitmap((await bundle(c, who))(MOVES.indexOf(move), 'image/webp')) : picture(`${BASE}${c.slug}/battle/${file}`));

export function createStage(canvas) {
  const g = canvas.getContext('2d'), cache = new Map(), side = { you: null, foe: null }, bits = [], queue = [];
  const cam = { x: 0, y: 0.6, zoom: 1, tx: 0, ty: 0.6, tzoom: 1, shake: 0 };
  let W = 0, H = 0, unit = 100, gap = REACH, near = 1, broad = 8, lean = 0, eye = 0.6, tall = 7, clock = 0, busy = false, running = false, last = 0, plate = null;

  // One side of one monster. The measures come first; the pictures of a move only when a fight needs them.
  const load = async (c, who = 'you', moves = ['idle', 'attack']) => {
    const key = `${c.slug}_${who}`;
    if (!cache.has(key)) {
      const p = measures(c, who).then((book) => {
        const clips = Object.fromEntries(MOVES.map((n) => [n, { ppm: book.ppm, ...book.clips[`${who}_${n}`] }]));
        // How far it reaches behind itself: books, tails and wings count, great waves only in part. Always from your side's
        // pictures, where the shadow falls the other way; the rival's are the same thing turned round.
        const k = Math.min(Math.max(SPAN[role(c)] / Math.max(...c.size), 0.5), c.range === 'ranged' ? 1 : 1.25);
        const most = (clip, f) => { const s = book.clips[clip], e = s.frames.map(f).sort((x, y) => x - y); return e[Math.floor(e.length * 0.7)] / (s.ppm ?? book.ppm) * k; };
        const back = ['idle', 'attack'].map((n) => most(`you_${n}`, (f) => -f[4])), up = Math.max(most(`${who}_idle`, (f) => -f[5]), Math.min(most(`${who}_attack`, (f) => -f[5]), 3.4)), down = Math.min(most(`${who}_idle`, (f) => f[5] + f[3]), 0.9);
        return { info: c, clips, k, up, down, back: Math.min(Math.max(...back), Math.max(...c.size) * k * 0.5 + 1) };
      });
      cache.set(key, p); p.catch(() => cache.delete(key));
    }
    const m = await cache.get(key);
    await Promise.all([arena(), ...moves.map((n) => {
      const s = m.clips[n]; s.used = ++uses;
      return (s.wait ??= strip(c, who, n, s.file).then((i) => { s.img = i; held.add(s); tidy(); }, (e) => { s.wait = null; throw e; }));
    })]);
    return m;
  };
  // Unpacked, a long move is over 100 MB. Let go of the ones used longest ago, so that phones do not run out of memory.
  let uses = 0;
  const held = new Set(), weight = (s) => s.img.width * s.img.height * 4;
  function tidy() {
    const now = new Set([side.you, side.foe].flatMap((m) => (m ? Object.values(m.clips) : []))), old = [...held].sort((a, b) => a.used - b.used);
    let sum = old.reduce((n, s) => n + weight(s), 0);
    for (const s of old) if (sum > 300e6 && uses - s.used > 4 && !now.has(s)) { sum -= weight(s); held.delete(s); s.img.close?.(); s.img = s.wait = null; }
  }
  const arena = () => (plate ??= picture(PLATE.src).then((i) => (plate = i)));

  async function place(you, foe, who = 'you', guard = true) { // who will attack: a shot decides how far apart they stand
    const moves = (w) => (w === who ? ['idle', 'attack'] : guard ? ['idle', 'defend'] : ['idle']);
    const [a, b] = await Promise.all([you && load(you, 'you', moves('you')), foe && load(foe, 'foe', moves('foe'))]);
    side.you = a && { ...a, s: -1 }; side.foe = b && { ...b, s: 1 };
    // Small monsters stand closer together and the camera comes down to them.
    const wide = [side.you, side.foe].map((m) => (m ? Math.max(...m.info.size) * m.k : 3.6)), t = smooth((wide[0] + wide[1]) / 2, 2.4, 5);
    gap = 5.2 + (REACH - 5.2) * t; near = 1.32 - 0.32 * t;
    if (side[who]?.info.range === 'ranged') gap = REACH * side[who].k;
    const [l, r] = [side.you, side.foe].map((m) => m?.back ?? 1.8);
    broad = gap / Math.SQRT2 + l + r + 0.25; lean = (r - l) / 2; tall = gap / Math.SQRT2 * LEAN + (side.foe?.up ?? 2) + (side.you?.down ?? 0.8) + 0.35; eye = ((side.foe?.up ?? 2) - (side.you?.down ?? 0.8)) / 2;
    for (const m of [side.you, side.foe]) if (m) Object.assign(m, { d: gap / 2 / Math.SQRT2, push: 0, pushV: 0, dash: 0, gone: 0, flash: 0, clip: 'idle', from: clock - Math.random() * 2 });
    queue.length = bits.length = 0; busy = false; size(); look(0, eye, whole(1)); Object.assign(cam, { x: cam.tx, y: eye, zoom: cam.tzoom * 1.05, shake: 0 });
  }
  const look = (x, y, zoom) => { cam.tx = x + lean * smooth(broad * unit * zoom * near / W, 0.8, 1); cam.ty = y; cam.tzoom = zoom * near; }; // on a narrow screen, centre on what is really there
  const whole = (z) => Math.min(z * near, W / unit / broad, H / unit / tall) / near; // no closer than what keeps both in the picture
  const spot = (m) => { const d = m.s * (m.d - m.dash) + m.s * m.push; return [d, d * LEAN]; }; // across, up the screen
  const play = (m, clip) => { m.clip = clip; m.from = clock; };

  // ---------------------------------------------------------- drawing
  function size() {
    const r = Math.min(devicePixelRatio || 1, 2), w = canvas.clientWidth, h = canvas.clientHeight;
    if (w !== W || h !== H || canvas.width !== Math.round(w * r)) { W = w; H = h; canvas.width = Math.round(w * r); canvas.height = Math.round(h * r); }
    g.setTransform(r, 0, 0, r, 0, 0); g.imageSmoothingQuality = 'high';
    unit = Math.max(Math.min(W / 8.4, H / 8.6), W / PLATE.width * 1.1, H / PLATE.width * 1.1);
  }
  const keep = (v, room) => Math.min(Math.max(v, -Math.max(room, 0)), Math.max(room, 0)); // never look past the edge of the arena
  const at2 = (x, y, z) => [W / 2 + (x - keep(cam.x, PLATE.width / 2 - W / 2 / z)) * z, H / 2 - (y - keep(cam.y, PLATE.width / 2 - H / 2 / z)) * z];
  function sprite(m, z) {
    const c = m.clips[m.clip], n = c.frames.length, info = m.info.clips[m.clip];
    if (!c.img) return;
    let f = (clock - m.from) * c.fps;
    f = m.clip === 'idle' ? ((f % n) + n) % n : Math.min(f, n - 1);
    const [px, py] = spot(m), [sx, sy] = at2(px, py, z), q = z / c.ppm * m.k;
    const one = (i, a, mode) => {
      const [x, y, w, h, ox, oy] = c.frames[i];
      g.globalAlpha = a; g.globalCompositeOperation = mode ?? 'source-over';
      g.drawImage(c.img, x, y, w, h, sx + ox * q, sy + oy * q, w * q, h * q);
    };
    const out = m.gone ? 1 - smooth(clock - m.gone, 0.05, 0.45) : 1;
    if (out <= 0) return;
    const i = Math.floor(f);
    one(i, out);
    if (m.clip === 'idle' && !calm) one((i + 1) % n, out * (f - i)); // idle is slow: melt from picture to picture
    const lit = Math.max(m.flash, m.gone ? smooth(clock - m.gone, 0, 0.12) : 0);
    if (lit > 0) { one(i, lit * out, 'lighter'); one(i, lit * out * 0.35, 'lighter'); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  function draw() {
    size();
    const z = Math.max(unit * cam.zoom, W / PLATE.width * 1.02, H / PLATE.width * 1.02), j = cam.shake * 14;
    g.fillStyle = '#0c3a42'; g.fillRect(0, 0, W, H);
    g.save(); g.translate((Math.random() - 0.5) * j, (Math.random() - 0.5) * j);
    if (plate?.width) { const s = PLATE.width * z, [x, y] = at2(-PLATE.width / 2, PLATE.width / 2, z); g.drawImage(plate, x, y, s, s); }
    for (const m of [side.foe, side.you]) if (m) sprite(m, z);
    for (const b of bits) {
      const [x, y] = at2(b.x, b.y, z), a = 1 - b.t / b.life;
      g.globalAlpha = Math.min(1, a * 1.6);
      if (b.glow) {
        g.globalCompositeOperation = 'lighter';
        const r = b.r * z * (0.6 + 0.7 * smooth(b.t / b.life)), gr = g.createRadialGradient(x, y, 0, x, y, r);
        gr.addColorStop(0, b.c); gr.addColorStop(1, 'transparent'); g.globalAlpha = a * a * b.glow; g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
        g.globalCompositeOperation = 'source-over';
      } else if (b.ring) { g.strokeStyle = b.c; g.lineWidth = 0.1 * z * a * a; g.beginPath(); g.ellipse(x, y, b.r * z * smooth(b.t / b.life), b.r * z * smooth(b.t / b.life) * LEAN, 0, 0, 7); g.stroke(); }
      else { g.fillStyle = b.c; g.save(); g.translate(x, y); g.rotate(b.a); const l = b.r * z, w = l * 0.38; g.beginPath(); g.moveTo(l, 0); g.lineTo(0, w); g.lineTo(-l, 0); g.lineTo(0, -w); g.fill(); g.restore(); }
    }
    g.globalAlpha = 1; g.restore();
  }
  function burst(x, y, colour, n, big = 1) {
    if (calm) n = Math.min(n, 8);
    bits.push({ x, y, t: 0, life: 0.5, r: 2.4 * big, c: colour, glow: 0.9 }, { x, y: y - 0.7, t: 0, life: 0.45, r: 2.3 * big, c: colour, ring: true });
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283, v = (2 + Math.random() * 6) * big;
      bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v + 1.5, t: 0, life: 0.35 + Math.random() * 0.45, r: 0.05 + Math.random() * 0.1, c: i % 3 ? colour : '#fff6df', a: Math.random() * 6 });
    }
  }

  // ---------------------------------------------------------- fighting
  const at = (t, f) => queue.push([clock + t, f]);
  const middle = (m) => { const [x, y] = spot(m); return [x, y + Math.min(m.info.size[2], 3) * m.k * 0.45 * Math.cos(58 * Math.PI / 180) + 0.35]; };
  function shatter(m) {
    m.gone = clock; if (!calm) cam.shake = 0.8;
    const [x, y] = middle(m); burst(x, y, m.info.accent ?? '#ffb060', 46, 1.25);
  }
  // who: 'you' or 'foe' attacks. guard: the other side defends. fall: sides destroyed. Resolves when it is over.
  function fight({ who = 'you', guard = false, fall = [], onHit } = {}) {
    const A = side[who], T = side[who === 'you' ? 'foe' : 'you'];
    if (busy || !A) return Promise.resolve();
    busy = true;
    const a = A.info.clips.attack, D = guard && T ? T.info.clips.defend : null, melee = A.info.range !== 'ranged';
    const mid = D ? (D.guard[0] + D.guard[1]) / 2 : 0, a0 = 0.25 + (D ? Math.max(0, mid - a.hit) : 0), d0 = D ? Math.max(0, 0.25 + a.hit - mid) : 0;
    const hit = a0 + a.hit, home = gap / 2 / Math.SQRT2;
    let end = Math.max(a0 + a.seconds, D ? d0 + D.seconds : hit + 0.8);
    if (fall.length) end = Math.max(end, hit + 1.5);
    // A small monster's beam is shorter: it steps up so that the beam still reaches.
    A.d = melee ? home : home - Math.max(gap - REACH * A.k, 0) / Math.SQRT2;
    A.lunge = melee ? { from: clock + hit - 0.34, hit: clock + hit, hold: clock + hit + 0.25, end: clock + end - 0.1, far: Math.max(gap - (A.info.reach ?? CLOSE) * A.k, 0) / Math.SQRT2 } : null;
    at(a0, () => play(A, 'attack'));
    if (D) at(d0, () => play(T, 'defend'));
    if (!calm) {
      const [ax, ay] = middle(A), [tx, ty] = T ? middle(T) : [-ax, -ay + 1.2];
      // Fists and blades: come only as close as both still fit, and in a narrow window look between them.
      const far = A.lunge?.far ?? 0, fw = W / unit / (broad - far) / near, fh = H / unit / (tall - far * LEAN) / near, blow = Math.min(1.3, Math.max(Math.min(fw, fh), whole(1)));
      const tx2 = 1 - smooth(fw, 1, 1.3), ty2 = 1 - smooth(fh, 1, 1.3), mix = (a, b, t) => a + (b - a) * t;
      at(0, () => (melee ? look(ax * 0.55 * (1 - tx2), eye + (ay - eye) * 0.55 * (1 - ty2), Math.min(1.22, blow)) : look(ax * 0.3, eye + (ay - eye) * 0.3, whole(1.15))));
      at(hit - 0.2, () => (melee ? look(mix(tx * 0.6, -A.s * far / 2, tx2), eye + mix((ty - eye) * 0.6, -A.s * far * LEAN / 2, ty2), blow) : look(0, eye, whole(1.1))));
      at(hit + (fall.length ? 1.05 : 0.7), () => look(0, eye, whole(1)));
    }
    at(hit, () => {
      const [x, y] = T ? middle(T) : [A.s * -home, A.s * -home * LEAN + 0.8], back = D ? 0.9 : 0.25;
      burst(x + A.s * back, y + A.s * back * LEAN, A.info.accent ?? '#ffb060', D ? 22 : 38);
      if (T) { T.pushV = D ? 1.6 : 4; if (!D) T.flash = 0.5; }
      if (!calm) cam.shake = D ? 0.45 : 0.9;
      onHit?.();
    });
    if (T && !D) at(hit + 0.1, () => { T.flash = 0; });
    for (const w of fall) if (side[w]) at(hit + (w === who ? 0.5 : 0.35), () => shatter(side[w]));
    at(a0 + a.seconds, () => { if (!fall.includes(who)) play(A, 'idle'); });
    if (D) at(d0 + D.seconds, () => { if (!T.gone) play(T, 'idle'); });
    return new Promise((ok) => at(end + 0.05, () => { busy = false; A.lunge = null; A.dash = 0; ok(); }));
  }

  // ---------------------------------------------------------- clock
  function step(dt) {
    clock += dt;
    for (let i = 0; i < queue.length; i++) if (queue[i][0] <= clock) { const [q] = queue.splice(i--, 1); q[1](); }
    for (const m of [side.you, side.foe]) {
      if (!m) continue;
      m.pushV += (-m.push * 60 - m.pushV * 9) * dt; m.push += m.pushV * dt;
      const l = m.lunge;
      m.dash = l ? l.far * (clock < l.hold ? smooth(clock, l.from, l.hit) : 1 - smooth(clock, l.hold, Math.max(l.end, l.hold + 0.2))) : 0;
    }
    const e = 1 - Math.exp(-dt * 6.5);
    cam.x += (cam.tx - cam.x) * e; cam.y += (cam.ty - cam.y) * e; cam.zoom += (cam.tzoom - cam.zoom) * e; cam.shake *= Math.exp(-dt * 8);
    for (let i = bits.length; i--;) { const b = bits[i]; b.t += dt; if (b.t >= b.life) bits.splice(i, 1); else if (b.vx !== undefined) { b.x += b.vx * dt; b.y += b.vy * dt; b.vy -= 9 * dt; b.a += dt * 5; } }
  }
  function frame(t) {
    if (!running) return;
    step(Math.min((t - last) / 1000, 0.05)); last = t; draw();
    requestAnimationFrame(frame);
  }
  return {
    side, load, place, fight,
    get busy() { return busy; },
    get megabytes() { return Math.round([...held].reduce((n, s) => n + weight(s), 0) / 1e6); }, // of unpacked pictures, for checks
    run() { if (running) return; running = true; requestAnimationFrame((t) => { last = t; frame(t); }); },
    stop() { running = false; },
    skip() { for (let i = 0; busy && i < 900; i++) step(1 / 60); },
    step(s) { for (let t = 0; t < s - 1e-9; t += 1 / 60) step(1 / 60); draw(); }, // for automated checks
  };
}

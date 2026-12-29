// Weight and life for every monster, laid over its clips: nothing in the files changes. world.js calls rig() once per file, move() once per monster, and then
// for every picture before(dt), its mixer, after(dt). Per monster it does four things:
//   time    the attack gathers slowly, strikes fast and swings through after the blow; what is shot is a quarter of a second in the air; the blow itself falls exactly when it did before
//   body    hips lead, chest and head follow a little later; it leans against its own movement and gives way to a blow; it breathes, shifts its weight and looks about
//   feet    whatever the body does, legs that carry it are bent anew so that the feet stay where the clip puts them (two bones and a foot)
//   loose   tails, wing tips, ears, hair, cloth and tentacles are springs in the world: they stay behind, swing past and settle
// Springs are solved exactly for any step, so 30 and 60 pictures a second look alike. No memory is asked for while it runs.
import * as THREE from 'three';
import { hovers, grabs, leaves, paces, turned } from './acts.js';

// ---- which bone is what, by its name. Sides (L, R) and what belongs to an effect (fx) are cut off before.
// Loose: [name, swings a second, damping (1 = no swinging), furthest turn, share of a breeze], the first that fits.
const LOOSE = [
  [/^(sk|gw|cl|rb|si|so|tl\d+x|pn\d+x)\d+$|^rob\d+a$/, 3.4, 0.34, 0.14, 0.012], [/^(sk|cl|rb|si|so|tl\d+x|pn\d+x|rob)\d+b$/, 2.6, 0.3, 0.32, 0.03], // skirts: the upper half hangs firmly, the lower one swings
  [/^(cape|cloak)[a-zLMR]*\d(_\d)?$|^c[ab]_\d$|^(scarf|flow)\w*$|^band\d+a\d$|^(veil|veilb|rag\d|tas\d|ribbon|thr\d|lock\d|slv\d?|paper\d)$/, 1.9, 0.3, 0.36, 0.045],
  [/^hem(\d|[bfBF])?$/, 3, 0.35, 0.08, 0.012],
  [/^tail\d*$|^tail\d_\d$|^t\d_\d$/, 2.1, 0.33, 0.26, 0.05],
  [/^wing[2-6]$|^wg\d_2$|^wf\d[ab]$|^whand$|^f\d\d$|^tip$|^w[ab]2$/, 3.1, 0.36, 0.15, 0.012], [/^pw\d\d[ab]$/, 3, 0.34, 0.15, 0.02],
  [/^(pec2|dors\d|fluke[U]?|fin|lobe|fan\d?|tfan\d?)$/, 3.2, 0.32, 0.2, 0.02],
  [/^(hair|mane|beard|crest|wattle|whl|whr|wisk|lick|mantle)\d?$|^(tuft|man)\d_\d+$|^(plume|low[23])$/, 2.7, 0.3, 0.28, 0.035],
  [/^ear$/, 4.6, 0.28, 0.34, 0], [/^(jaw|jw|jaw[CLR])$/, 6, 0.42, 0.09, 0],
  [/^(cheese|salad)\d_\d$/, 2.4, 0.26, 0.22, 0.02], // what hangs over the edge of a dish
  [/^(pt|ray)\d+_\d+$|^(petal|leaf)\d+$|^leafa$/, 3.6, 0.32, 0.13, 0.018], [/^(cane\d+|twig\d)$/, 1.5, 0.3, 0.05, 0.014],
  [/^(arm|thread)\d+_\d+$|^tong(ue)?\d?$|^trunk[1-4]$/, 2, 0.36, 0.24, 0.05], [/^(link\d|weight|clapper|lamp)$/, 1.7, 0.2, 0.3, 0], [/^(flame|wisp)$/, 2.6, 0.32, 0.28, 0.06],
];
// The trunk of the body, from the hips up to the head; and piles, which bend like one.
const TRUNK = /^(spine|belly|chest|torso|waist|neck\w?\d?|nape\w?|head[CLR]?|hd\d?|side\d|rise\d|n[ab]\d|o_chest|o_head)$/, HEAD = /^(head[CLR]?|hd\d?|o_head)$/;
const PILE = { cupalier: /^(t\d|spire)$/, macarella: /^s\d$/, clubossus: /^(lay\d|cleaver)$/, crostaceus: /^disc$/, submoray: /^s\d$/, vellumyr: /^b[2-7]$/, markadder: /^b\d$/, folianix: /^b[2-5]$/, blottle: /^w\d$/, krullor: /^lean$/, sarakappa: /^w\d$/, girasolde: /^sp\d$/, solenake: /^n\d$/, snaptrix: /^stem\d$/, saguardian: /^(c[1-7]|ball)$/ };
const OWN = { pavorion: [/^rib\d$/, 3, 0.34, 0.16, 0.02], drakhavn: [/^w[12]$/, 2.8, 0.36, 0.14, 0.012], hrafnor: [/^w[bc]$/, 3.2, 0.36, 0.14, 0.01], alarin: [/^sL\d$/, 3.4, 0.34, 0.12, 0.012], rotorix: [/^t\d\d$/, 2.1, 0.34, 0.24, 0.05], alcyrix: [/^wing[3]$/, 3.1, 0.36, 0.15, 0.012] };
const SWIMS = [/^tail\d$/, 6, 0.7, 0.04, 0]; // the tail of a shark drives it: a slack spring there would wag against the stroke
const CARRIES = /^(hips|root|rig|body|base|rump|loin|croup|withers|hop|pack|core|hull)$/; // what legs hang on besides the trunk
// How much a deck gives way: flesh and cloth wholly, machines hardly (they only take a recoil), and which loose parts a machine has at all.
const SOFT = { Fish: 0.62, Tech: 0.3, Starship: 0.3, Racer: 0.3, Trooper: 0.35, Clockwork: 0.35, Topology: 0.5, Pixel: 0.45, Puppet: 0.75 }, HARD = new Set(['Tech', 'Starship', 'Racer', 'Trooper', 'Clockwork']), STILL = /^(cape|thread|arm\d+_\d|tail\d|lobe|jaw)/;
// Dishes: layers that lie on one another, each on a bone of its own; and how much a soft body quivers (1: a bun, less: cake).
const LAYER = /^(low|meat|cheese|salad|tomato|fish|top|crown)\d$/, CAKE = { macarella: 0.6, cupalier: 0.45, crostaceus: 0.5, confectra: 0.5, rouladon: 0.7, krullor: 0.6, torteron: 0.4, clubossus: 0.8, submoray: 0.5, emmentail: 0.4, mantamelt: 0.4 };
const ARM = /^(upper|arm1|uarm|up|warm)$/; // hangs down when its owner falls
const CARRIED = new Set(['pipraptor', 'domelet', 'stegorin', 'ankylord', 'tricerion', 'regnath']); // dinosaurs that carry the tail as a counterweight, see blender/decks/dino.py
const PART = /_\d+$/; // the Pixel deck: single blocks that sit on a bone, they must not come loose from it
const TAU = Math.PI * 2, clamp = (x, a, b) => (x < a ? a : x > b ? b : x), wrap = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; };
const bare = (n) => n.replace(/([a-z\d])[LR]$/, '$1').replace(/^([a-z]+\d*)[LR](_\d+)$/, '$1$2');

// ---- once per file: the plan of its skeleton
export function rig(gltf, card, body) {
  if (gltf.rig_) return gltf.rig_;
  const bones = [], meshes = []; body.updateMatrixWorld(true); body.traverse((o) => { if (o.isBone && !/^fx/.test(o.name)) bones.push(o); if (o.isSkinnedMesh) meshes.push(o); });
  const idle = gltf.animations.find((c) => c.name === 'idle'), k = body.scale.x || 1, low = new Map(), far = new Map(), v = new THREE.Vector3(), M = new THREE.Matrix4(), back = new THREE.Matrix4().copy(body.matrixWorld).invert();
  const mixer = new THREE.AnimationMixer(body); if (idle) { mixer.clipAction(idle).play(); mixer.update(0); } body.updateMatrixWorld(true);
  // Where the skin of each bone reaches: how deep down in the idle stance, and how far from its joint. A look at some thousand points is enough.
  let total = 0; for (const o of meshes) total += o.geometry.attributes.position.count; const each = Math.max(1, Math.round(total / 9000));
  for (const o of meshes) {
    const s = o.skeleton, at = o.geometry.attributes.position, I = o.geometry.attributes.skinIndex, G = o.geometry.attributes.skinWeight, mats = s.bones.map((b, i) => new THREE.Matrix4().multiplyMatrices(s.boneInverses[i], o.bindMatrix)), all = s.bones.map((b) => new THREE.Matrix4().multiplyMatrices(back, b.matrixWorld));
    for (let i = 0; i < at.count; i += each) { let j = 0; for (let q = 1; q < 4; q++) if (G.getComponent(i, q) > G.getComponent(i, j)) j = q; const b = I.getComponent(i, j), n = s.bones[b].name; v.fromBufferAttribute(at, i).applyMatrix4(mats[b]); const l = v.length() * s.bones[b].getWorldScale(P_).x / k; if (!(far.get(n) >= l)) far.set(n, l); v.applyMatrix4(all[b]); if (!(low.get(n) <= v.y)) low.set(n, v.y); }
  }
  const tall = card.size[2], floor = Math.max(0.1, tall * 0.035), deck = card.deck, hard = HARD.has(deck), pile = PILE[card.slug], own = OWN[card.slug], by = new Map(bones.map((b) => [b.name, b]));
  const loose = (b) => { const n = bare(b.name); if (own?.[0].test(n)) return own; if (deck === 'Fish' && /^tail\d$/.test(n)) return SWIMS; if (pile?.test(n) || (deck === 'Pixel' && PART.test(n)) || (hard && !STILL.test(n))) return null; return LOOSE.find(([r]) => r.test(n)) ?? null; };
  const kids = (b) => b.children.filter((x) => x.isBone && !/^fx/.test(x.name)), trunk = (b) => { const n = bare(b.name); if (deck === 'Racer' || (deck === 'Pixel' && PART.test(n))) return false; return !!(pile ? pile.test(n) || TRUNK.test(n) : TRUNK.test(n)); };
  const root = by.get('root') ?? bones[0], tops = kids(root), many = (b) => { let n = 0; b.traverse(() => n++); return n; }, heart = [...tops].sort((a, b) => many(b) - many(a))[0] ?? root;
  const inside = (b, a) => { for (let x = b; x; x = x.parent) if (x === a) return true; return false; };
  // Legs: from what touches the ground up to where it hangs on the body. Three joints are needed: hip, knee, foot; what lies beyond goes with the foot.
  const legs = [], done = new Set(); let other = false; // other: something else than a foot stands on the ground
  for (const b of bones) {
    if (!(low.get(b.name) < floor) || b === root || loose(b) || !inside(b, heart)) continue; const chain = [b]; let x = b;
    while (x.parent?.isBone && x !== heart && !trunk(x.parent) && !CARRIES.test(bare(x.parent.name))) chain.unshift((x = x.parent));
    if (x === heart || trunk(b) || !x.parent?.isBone || chain.length < 3) { if (!done.has(x) && !legs.some((l) => l[0] === x)) other = true; continue; }
    if (!done.has(x)) { done.add(x); legs.push(chain.slice(0, 3)); }
  }
  // A thigh or shin that nearly touches the ground belongs to its leg and is no second thing that stands there.
  if (other) other = bones.some((b) => low.get(b.name) < floor * 0.7 && b !== root && !loose(b) && inside(b, heart) && ![...done].some((x) => inside(b, x)));
  const lowest = Math.min(9, ...[...low].filter(([n]) => by.has(n) && !(loose(by.get(n)) && /^(low|hem|tail|scarf|lick)/.test(n))).map(([, y]) => y)), props = tops.filter((b) => b !== heart && !/^(gown|sky|cross|pool|pad|sea|ground)/.test(b.name));
  const mode = deck === 'Puppet' || card.slug === 'kasaguro' ? 'hung' : legs.length > 1 && !other ? 'legs' : !legs.length && lowest > floor && card.slug !== 'clubossus' ? 'float' : 'stands';
  // Whoever holds something that does not hang on his hand (a staff on its own bone) must keep his hands on it.
  if (props.length && mode !== 'float') for (const s of ['L', 'R']) { const a = by.get(`upper${s}`), b = by.get(`fore${s}`), c = by.get(`hand${s}`); if (a && b && c && c.parent === b && b.parent === a) legs.push([a, b, c]); }
  // The list of all that is moved, and of all that carries it, parents first.
  const need = new Set(), add = (b) => { for (let x = b; x && x !== body; x = x.parent) need.add(x); }, kind = new Map();
  for (const b of bones) { if (trunk(b) && b !== heart) kind.set(b, 'trunk'); else { const l = loose(b); if (l && !legs.some((g) => g.includes(b))) kind.set(b, l); } } kind.set(heart, 'heart');
  if (mode === 'float') for (const b of props) if (/^(blade|sword)/.test(b.name)) kind.set(b, 'near'); // its sword, its lamp: floats along
  // The layers of a dish, from the lowest up; the lowest stays where it lies.
  const layers = deck === 'Kitchen' ? kids(heart).filter((b) => LAYER.test(bare(b.name))).sort((a, b) => a.position.y - b.position.y) : [], jelly = layers.length || (deck === 'Kitchen' && kids(heart).some((b) => /^block\d$/.test(b.name))) ? 1 : CAKE[card.slug] ?? 0;
  layers.forEach((b, i) => { if (i) kind.set(b, 'layer'); }); for (const b of bones) if (!kind.has(b) && /[LR]$/.test(b.name) && ARM.test(bare(b.name)) && kids(b).length && !legs.some((l) => l.includes(b))) kind.set(b, 'arm');
  for (const b of kind.keys()) add(b); for (const l of legs) l.forEach(add);
  const order = []; body.traverse((o) => { if (need.has(o)) order.push(o); }); const at = new Map(order.map((o, i) => [o, i])), depth = (b) => { let n = 0; for (let x = b.parent; x && x !== body; x = x.parent) if (kind.get(x) === 'trunk') n++; return n; }, chain = (b) => { let n = 0; for (let x = b.parent; x && x !== body && Array.isArray(kind.get(x)) && kind.get(x) === kind.get(b); x = x.parent) n++; return n; };
  const deep = Math.max(1, ...order.map((b) => (kind.get(b) === 'trunk' ? depth(b) + 1 : 0)));
  const nodes = order.map((b, i) => {
    const q = kind.get(b), n = { name: b.name, up: b.parent === body ? -1 : at.get(b.parent), kind: 0, leg: -1, c: false }; if (!q) return n;
    if (q === 'heart') n.kind = 1; else if (q === 'near') n.kind = 4;
    else if (q === 'layer') { const i = layers.indexOf(b); n.kind = 5; n.high = i / Math.max(1, layers.length - 1); n.top = i === layers.length - 1; }
    else if (q === 'arm') { const t = kids(b)[0].position; n.kind = 6; n.tip = [t.x, t.y, t.z]; }
    else if (q === 'trunk') { const d = depth(b); n.kind = 2; n.d = d; n.head = HEAD.test(bare(b.name)); n.chest = bare(b.name) === 'chest' || (!!pile && d === 0); n.share = (n.head ? 1.5 : 1) / (deep + 0.5) * (pile ? 0.65 : 1); n.rate = Math.max(8.5, 15 - 7 * d / deep); }
    else {
      let long = chain(b) + 1; for (let x = b; (x = kids(x).find((y) => kind.get(y) === q)); ) long++; const j = chain(b), next = kids(b), far_ = far.get(b.name) ?? 0; n.kind = 3; n.f = q[1] * (1 - 0.06 * Math.min(j, 5)); n.z = q[2]; n.max = q[3] * (deck === 'Topology' || deck === 'Pixel' ? 0.6 : 1) * (low.get(b.name) < 0 && q[3] > 0.2 ? 0.6 : 1) * Math.min(1, (deck === 'Fish' ? 2 : 3) / long) * (hard ? 0.6 : 1); n.wind = q[4]; n.j = j;
      if (CARRIED.has(card.slug) && /^tail/.test(bare(b.name))) { n.wind = 0.006; n.z = 0.8; n.max *= 0.5; n.tail = true; } // a counterweight is carried: it answers the hip in its own clip, no breeze and no swinging on lifts it
      // Along which line it hangs: to the next bone of its chain, or (Blender's bones point along their own y) as far as its skin reaches.
      const t = next.length === 1 && next[0].position.length() > 1e-3 ? next[0].position.clone() : new THREE.Vector3(0, Math.max(0.05, far_ * 0.8), 0); n.tip = [t.x, t.y, t.z];
    }
    return n;
  });
  legs.forEach((l, i) => { const [a, b, c] = l.map((x) => at.get(x)); nodes[a].leg = i; for (let x = c; x >= 0; x = nodes[x].up) nodes[x].c = true; l.at_ = [a, b, c]; });
  const lands = hovers(card) ? null : arrival(gltf, mixer, heart, body); // who flies in brakes by himself
  mixer.stopAllAction(); mixer.uncacheRoot(body); body.updateMatrixWorld(true);
  const quads = legs.some((l) => { for (let x = nodes[l.at_[0]].up; x >= 0; x = nodes[x].up) if (nodes[x].kind === 2) return true; return false; });
  for (const n of nodes) if (n.kind === 2 && n.c) n.share *= 0.3; // a chest that stands on legs of its own cannot give way much
  return (gltf.rig_ = { nodes, deep, legs: legs.map((l) => l.at_), mode, heart: at.get(heart), size: Math.min(tall, 4.5), quads, gown: tops.some((b) => /^gown/.test(b.name)), hard, soft: SOFT[deck] ?? 1, clips: { ...curves(gltf, card), summon: lands }, jelly, living: !hard && deck !== 'Topology' && deck !== 'Kitchen' && deck !== 'Pixel', tall });
}

// ---- time: which moment of a clip is shown at which moment. Every clip is a chain of even pushes, as fast at its end as at its start; so the wind-up is stretched
// and runs out into a hold, the strike is drawn together and is fastest when it lands, and after the blow it runs on and slows down towards the end (who holds on to his enemy stays a moment). 0, the blow and the end stay.
function curves(gltf, card) {
  const clip = gltf.animations.find((c) => c.name === 'attack'), H = card.clips?.attack?.hit; if (!clip || !H || H >= clip.duration) return {};
  const step = 1 / 30, n = Math.ceil(H / step) + 1, fast = new Float32Array(n + 1); // how fast the body turns in itself, thirty times a second
  for (const t of clip.tracks) { if (/^fx/.test(t.name) || t.getValueSize() !== 4) continue; const f = t.createInterpolant(); let a = null; for (let i = 0; i <= n; i++) { const r = f.evaluate(Math.min(i * step, clip.duration)); if (a) fast[i] += Math.sqrt(Math.max(0, 1 - Math.abs(a[0] * r[0] + a[1] * r[1] + a[2] * r[2] + a[3] * r[3]))); a ??= new Float32Array(4); a.set(r); } }
  let top = n - 1; for (let i = Math.max(1, n - 11); i <= n; i++) if (fast[i] > fast[top]) top = i; let p = top; while (p > 1 && fast[p] > fast[top] * 0.22 && (n - p) * step < 0.42) p--;
  const P = Math.min((p - 1) * step, H - 0.1); const R = leaves(card); return { attack: { H, P: P > 0.15 && !paces(card) ? P : 0, E: clip.duration, R: R > 0.2 && R < H ? R : 0, holds: grabs(card) > 0, even: !!turned(card) } };
}
// When a monster has come to stand in its entrance: { T, E, falls }. falls: it came down from above.
function arrival(gltf, mixer, heart, body) {
  const clip = gltf.animations.find((c) => c.name === 'summon'); if (!clip) return null; mixer.stopAllAction(); const a = mixer.clipAction(clip).play(), y = [], E = clip.duration, step = 0.1;
  for (let t = 0; t < E; t += step) { a.time = t; mixer.update(0); heart.updateWorldMatrix(true, false); y.push(heart.matrixWorld.elements[13]); }
  const end = y.at(-1), drop = y[0] - end; let i = 0; if (drop > 0.8) { while (i < y.length - 1 && y[i] > end + drop * 0.12) i++; } else { i = y.length - 1; while (i > 0 && Math.abs(y[i] - end) < 0.12) i--; i++; }
  return { T: clamp(i * step, 0.5, E - 0.5), E, falls: drop > 0.8 };
}
// The entrance of a great one: it hangs in the air for a moment, comes down ever faster, and its weight is there.
const landing = (c) => clamp(c.T, 0.7, Math.max(0.7, c.E - 0.75));
function comes(c, t) {
  const L = landing(c); if (t >= L) return c.T + (c.E - c.T) * ((t - L) / Math.max(0.01, c.E - L)); if (!c.falls) return t * c.T / L;
  const h = Math.min(0.25, L - 0.42), S = c.T * 0.16; return t < h ? S * (1 - (1 - t / h) ** 2) : S + (c.T - S) * ((t - h) / (L - h)) ** 1.6;
}
const lifted = (c, t) => { const L = landing(c), u = t - (L - 0.55); if (c.falls || u <= 0 || t >= L) return 0; if (u < 0.3) return smooth_(u / 0.3); return u < 0.42 ? 1 : 1 - ((u - 0.42) / 0.13) ** 2; }; // who comes out of the ground rises a little too far and then sets down
const smooth_ = (x) => x * x * (3 - 2 * x);
function shown(c, t, speed) {
  const { H, P, E, R } = c, w = Math.min(0.24 * speed, H * 0.4);
  if (R && t < H && H - R < w) { const T = H - w; return t >= T ? R + (H - R) * ((t - T) / w) ** 1.1 : shown({ H: R, P: Math.max(0, Math.min(P, R - 0.1)), E }, t * R / T, speed * R / T); } // what flies is seen flying
  if (t < H) { if (!P) return t; const d = Math.min(H - P, Math.max(0.12 * speed, (H - P) * 0.55)), s = H - d; if (t < s) { const u = 1 - t / s; return P * (1 - u ** 1.35); } return P + (H - P) * ((t - s) / d) ** 1.45; }
  const L = E - H, u = Math.min(1, (t - H) / L); return H + L * (c.even ? u : c.holds ? u ** 1.22 : 1 - (1 - u) ** 1.35);
}
// The way to the enemy: a small step back first, then ever faster until it lands.
export const dash = (x) => 1.13 * x ** 2.1 - 0.13 * x;

// ---- small helpers that write into places which are there already
const P_ = new THREE.Vector3(); let ax = 0, ay = 0, az = 0, aw = 1, cx = 0, cy = 0, cz = 0;
const mul = (x, y, z, w, X, Y, Z, W) => { ax = w * X + x * W + y * Z - z * Y; ay = w * Y - x * Z + y * W + z * X; az = w * Z + x * Y - y * X + z * W; aw = w * W - x * X - y * Y - z * Z; };
const spin = (x, y, z, w, X, Y, Z) => { const a = 2 * (y * Z - z * Y), b = 2 * (z * X - x * Z), c = 2 * (x * Y - y * X); cx = X + w * a + y * c - z * b; cy = Y + w * b + z * a - x * c; cz = Z + w * c + x * b - y * a; };
const turnBy = (x, y, z) => { const h = Math.sqrt(x * x + y * y + z * z) / 2; if (h < 1e-6) { ax = x / 2; ay = y / 2; az = z / 2; aw = 1; return; } const s = Math.sin(h) / h / 2; ax = x * s; ay = y * s; az = z * s; aw = Math.cos(h); };
// From one direction to another (both of length 1).
const between = (x, y, z, X, Y, Z) => { const w = 1 + x * X + y * Y + z * Z; if (w < 1e-4) { ax = ay = az = 0; aw = 1; return; } const a = y * Z - z * Y, b = z * X - x * Z, c = x * Y - y * X, l = 1 / Math.sqrt(a * a + b * b + c * c + w * w); ax = a * l; ay = b * l; az = c * l; aw = w * l; };
// A damped spring after dt, exactly: place = A place + B speed, speed = C place + D speed.
let A_ = 1, B_ = 0, C_ = 0, D_ = 1;
const spring = (w, z, dt) => { const e = Math.exp(-z * w * dt), q = w * Math.sqrt(1 - z * z), s = Math.sin(q * dt), c = Math.cos(q * dt), r = z * w / q; A_ = e * (c + r * s); B_ = e * s / q; C_ = -e * s * w * w / q; D_ = e * (c - r * s); };

// ---- one monster
// m: { root, mixer, clips, now, k }. level: 0 only the time of its clips (weak devices, or so far away that nobody sees more), 1 the body, 2 also what is loose.
export function move(m, plan, body) {
  const { nodes, legs, mode, heart, soft, hard, size, clips, living, jelly } = plan, carried = CARRIED.has(m.card?.slug) ? (/pipraptor|domelet/.test(m.card.slug) ? 0.014 : 0.034) : 0, N = nodes.length, k = m.k, all = new Map(); body.traverse((x) => { if (!all.has(x.name)) all.set(x.name, x); }); const bones = nodes.map((n) => all.get(n.name));
  const F = (n) => new Float64Array(N * n), base = F(4), L = F(4), Q = F(4), P = F(3), S = F(1), cQ = F(4), cP = F(3), o = F(3), ov = F(3), was = F(3), wv = F(3), lag = F(4), lagv = F(4), done = new Uint8Array(N), late = new Float64Array(8), phase = Float64Array.from(nodes, (n) => (n.j ?? 0) * -0.7 + (n.name.charCodeAt(n.name.length - 1) % 7) * 0.35);
  let held = false, fresh = true, landed = true, lift = 0, down = -1, blowX = 0, blowZ = 0, blowAt = -9, heaved = -9, quiver = 3 + Math.random() * 6, last = null, clock = Math.random() * 50, tight = 0, chest = nodes.findIndex((n) => n.chest), wide = 1; if (plan.quads) chest = -1;
  let nose = null; const at = { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, yaw: 0, w: 0, hy: 0, hv: 0 }, tilt = new Float64Array(6), short = [0, 0, 0], press = [0, 0], pace = 0.9 + Math.random() * 0.22, breath = (2.05 - Math.min(size, 4.5) * 0.17) * (0.93 + Math.random() * 0.14);
  // What it does while it waits, each in its own time: [place, speed, goal]
  const weight = [0, 0, 0], look = [0, 0, 0], nod = [0, 0, 0]; let side = Math.random() < 0.5 ? 1 : -1, nextWeight = Math.random() * 4, nextLook = 3 + Math.random() * 9, glance = 0, until = 0, shake = -1, rest = 0;
  const ease = (s, w, z, dt) => { spring(w, z, dt); const d = s[0] - s[2], v = s[1]; s[0] = s[2] + A_ * d + B_ * v; s[1] = C_ * d + D_ * v; return s[0]; };
  const heads = nodes.filter((n) => n.head).length, necks = nodes.filter((n) => n.kind === 2 && !n.head && /neck|nape|side|^n[ab]?\d|rise/.test(n.name)).length;

  function back() { if (!held) return; held = false; for (let i = 0, j = 0; i < N; i++, j += 4) if (nodes[i].kind || done[i]) { const q = bones[i].quaternion; q._x = base[j]; q._y = base[j + 1]; q._z = base[j + 2]; q._w = base[j + 3]; } bones[heart].position.set(home[0], home[1], home[2]); if (chest >= 0) bones[chest].scale.setScalar(wide); for (const i of near) bones[i].position.set(o0[i * 3], o0[i * 3 + 1], o0[i * 3 + 2]); }
  const home = [0, 0, 0], o0 = F(3), near = nodes.flatMap((n, i) => (n.kind === 4 || n.kind === 5 ? [i] : []));
  const run = m.mixer.update.bind(m.mixer); m.mixer.update = (dt) => { back(); return run(dt); }; // the clips always find the bones as they left them

  const R_ = m.root.rotation, foot = body.position.y, set = (y) => { lift = y; body.position.y = foot + y; };
  return {
    level: 2, gaze: null, plan, onland: null, // onland: called when a great one sets down in its entrance
    begin(a) { last = null; if (a.getClip().name === 'summon') { landed = m.rank !== 'ace' || !clips.summon; } else { landed = true; set(0); } },
    plain() { landed = true; set(0); }, // the clip runs as it is
    // It is destroyed and falls the way the blow went. How long it may take is up to the caller. False: too far away, nothing is shown.
    fall() { if (this.level < 1) return false; if (clock - blowAt > 1.2) { blowX = -Math.sin(m.root.rotation.y); blowZ = -Math.cos(m.root.rotation.y); } down = 0; return true; },
    // A blow or a push: x, z the way it goes, how: 1 for an ordinary one. head: how much of it whips on in the head.
    push(x, z, how = 1) { blowX = x; blowZ = z; blowAt = clock; const l = Math.hypot(x, z) || 1, g = how / l; for (let i = 0; i < N; i++) { const n = nodes[i]; if (n.kind === 2) { const s = g * 11 * n.share * soft * (n.head ? 1.25 : 1); ov[i * 3] += z * s; ov[i * 3 + 2] -= x * s; ov[i * 3 + 1] += (n.head ? 0.5 : 0.25) * s * side; } else if (n.kind === 3) { const s = g * 2.2 * Math.sqrt(k); ov[i * 3] += x * s; ov[i * 3 + 1] += 0.35 * Math.abs(s); ov[i * 3 + 2] += z * s; } } tilt[3] += z * g * 2.6 * soft; tilt[5] -= x * g * 2.6 * soft; if (!hard) press[1] -= (0.75 + jelly * 0.45) * Math.abs(how); side = -side; },
    // Who shoots throws the whole body into the shot (how < 0: back). It is no blow: nothing is pressed together and he does not fall that way.
    heave(x, z, how) { if (mode === 'hung' || this.level < 1) return; const l = Math.hypot(x, z) || 1, g = how / l, f = Math.max(soft, 0.75); tilt[3] += z * g * 2.6 * f; tilt[5] -= x * g * 2.6 * f; heaved = clock; for (let i = 0; i < N; i++) { const n = nodes[i]; if (n.kind === 2) { const s = g * 5 * n.share * soft; ov[i * 3] += z * s; ov[i * 3 + 2] -= x * s; } } },
    squeeze(v) { if (!hard) press[1] += v; },
    forget() { fresh = true; },
    before(dt) { // the time of the clip
      const a = m.now; if (!a) return; const name = a.getClip().name; if (a !== last) { last = a; a.at_ = a.time; a.sp_ = clamp(m.mixer.timeScale || 1, 0.6, 2.2); }
      if (name === 'attack' && clips.attack) { const c = clips.attack, sp = m.mixer.timeScale || 1, t = a.at_ + dt * sp; if (a.at_ < c.E && dt > 0 && sp > 0) { a.timeScale = Math.max(0, shown(c, Math.min(t, c.E), a.sp_) - a.time) / (dt * sp); a._effectiveTimeScale = a.timeScale; } a.at_ = t; const u = t - c.H; tight = u > -0.2 && u < 0.04 ? 1 : 0; }
      else if (name === 'summon' && !landed) { const c = clips.summon, t = a.at_ + dt * (m.mixer.timeScale || 1); if (dt > 0) a.timeScale = a._effectiveTimeScale = Math.max(0, comes(c, Math.min(t, c.E)) - a.time) / (dt * (m.mixer.timeScale || 1)); a.at_ = t; set(lifted(c, t) * Math.min(0.34, m.tall * 0.09)); tight = 0; if (t >= landing(c)) { landed = true; set(0); a.timeScale = (c.E - c.T) / Math.max(0.1, c.E - landing(c)); if (this.level > 0) { press[1] -= hard ? 0 : 0.95 + jelly * 0.4; tilt[3] += Math.cos(R_.y) * 0.5 * soft; tilt[5] -= Math.sin(R_.y) * 0.5 * soft; } this.onland?.(); } }
      else { tight = 0; if (name === 'idle' || name === 'stance') a.timeScale = a._effectiveTimeScale = pace; }
    },
    after(dt) {
      if (dt <= 0 || !m.root.visible) { fresh = true; return; }
      clock += dt; const R = m.root, r = R.quaternion, rp = R.position, idle = m.now === m.clips.idle || m.now === m.clips.stance; rest = clamp(rest + (idle ? dt * 1.6 : -dt * 6), 0, 1);
      // how the whole of it moves over the table
      const yaw = R.rotation.y; if (fresh || Math.hypot(rp.x - at.x, rp.y - at.y, rp.z - at.z) > 1.7) { at.x = rp.x; at.y = rp.y; at.z = rp.z; at.vx = at.vy = at.vz = at.w = 0; at.yaw = yaw; at.hv = NaN; if (fresh) { tilt.fill(0); ov.fill(0); o.fill(0); was.fill(1e9); } }
      const jump = fresh, vx = (rp.x - at.x) / dt, vy = (rp.y - at.y) / dt, vz = (rp.z - at.z) / dt, w = wrap(yaw - at.yaw) / dt, dx = clamp(vx - at.vx, -14, 14), dz = clamp(vz - at.vz, -14, 14), dw = clamp(w - at.w, -9, 9); at.x = rp.x; at.y = rp.y; at.z = rp.z; at.vx = vx; at.vy = vy; at.vz = vz; at.yaw = yaw; at.w = w; fresh = false;

      // pressed together when it lands, takes off or is hit, and long again after it: five parts in a hundred at most
      if (jelly && idle && clock > quiver) { quiver = clock + 5 + Math.random() * 7; press[1] -= 0.3 * jelly; } // now and then a soft body quivers
      spring(hard ? 24 : jelly ? 15 - size : 17 - size, jelly ? 0.34 - 0.14 * jelly : 0.34, dt); { const p = press[0], v = press[1]; press[0] = clamp(A_ * p + B_ * v, -0.055 - 0.04 * jelly, 0.045 + 0.02 * jelly); press[1] = C_ * p + D_ * v; }
      { const b = chest >= 0 || !living ? 0 : Math.sin(clock * breath) * 0.012 * rest, y = 1 + press[0] + b - (down >= 0 && !hard && mode === 'stands' ? 0.16 * Math.min(1, down / 0.5) ** 2 : 0), x = 1 / Math.sqrt(y); R.scale.set(x * (m.grow ?? 1), y * (m.grow ?? 1), x * (m.grow ?? 1)); } // grow: the size somebody else gives it for a while
      if (this.level < 1) return;
      if (down >= 0) down += dt; const sag = down < 0 ? 0 : Math.min(1, down / 0.38) ** 1.7, bl = Math.hypot(blowX, blowZ) || 1, bx_ = blowZ / bl, bz_ = -blowX / bl; // about this line it falls over

      // while it waits: from one leg to the other, a look about, now and then a shake of the head
      if (living) {
        if (idle && clock > nextWeight) { side = -side; weight[2] = side * (0.55 + Math.random() * 0.45); nextWeight = clock + 2.4 + Math.random() * 3.8; }
        if (idle && clock > nextLook) { if (Math.random() < 0.22) { shake = clock; nextLook = clock + 6 + Math.random() * 9; } else { glance = (Math.random() < 0.5 ? -1 : 1) * (0.22 + Math.random() * 0.3); nod[2] = -0.1 + Math.random() * 0.2; until = clock + 0.7 + Math.random() * 1.3; nextLook = until + 4 + Math.random() * 8; } }
        if (!idle) { weight[2] = 0; until = 0; shake = -1; } if (clock > until) { glance = 0; nod[2] = 0; }
      }
      const sway = ease(weight, 3.1, 0.85, dt), eye = this.gaze === null || !living ? 0 : clamp(wrap(this.gaze - yaw), -0.42, 0.42) * (Math.abs(wrap(this.gaze - yaw)) > 2.4 ? 0 : 1); look[2] = eye + glance * rest; const see = ease(look, 9, 0.8, dt), dip = ease(nod, 8, 0.8, dt);
      const shook = shake > 0 && clock - shake < 0.75 ? Math.sin((clock - shake) * 25) * Math.sin((clock - shake) / 0.75 * Math.PI) * 0.17 : 0, lungs = Math.sin(clock * breath) * rest * (living ? 1 : 0), fx = Math.sin(yaw), fz = Math.cos(yaw);

      // the whole leans against its own movement
      const lean = soft * (mode === 'float' ? 0.075 : mode === 'legs' ? 0.045 : mode === 'hung' ? 0 : 0.018), most = mode === 'float' ? 0.2 : mode === 'legs' ? 0.14 : clock - heaved < 0.9 ? 0.13 : 0.045; spring(mode === 'float' ? 8 : 12, 0.45, dt); tilt[3] -= dz * lean * 6; tilt[5] += dx * lean * 6;
      for (let q = 0; q < 3; q++) { const p = tilt[q], v = tilt[q + 3]; tilt[q] = clamp(A_ * p + B_ * v, -most, most); tilt[q + 3] = C_ * p + D_ * v; }

      // every bone as the clip has it, and where that puts the feet
      for (let i = 0, j = 0; i < N; i++, j += 4) { const q = bones[i].quaternion; base[j] = L[j] = q._x; base[j + 1] = L[j + 1] = q._y; base[j + 2] = L[j + 2] = q._z; base[j + 3] = L[j + 3] = q._w; done[i] = 0; }
      { const p = bones[heart].position; home[0] = p.x; home[1] = p.y; home[2] = p.z; } if (chest >= 0) wide = bones[chest].scale.x; for (const i of near) { const p = bones[i].position; o0[i * 3] = p.x; o0[i * 3 + 1] = p.y; o0[i * 3 + 2] = p.z; }
      const shift = mode === 'legs' && !plan.gown ? sway * size * k * 0.036 : 0, sink = mode === 'legs' && !plan.gown ? Math.abs(sway) * size * k * -0.009 : 0;
      const Hz = mode === 'float' ? Math.sin(clock * breath * 0.61) * size * k * 0.012 * rest : 0, side_ = mode === 'float' ? Math.sin(clock * breath * 0.37 + 1) * size * k * 0.012 * rest : 0;
      for (let i = 0, j = 0, t = 0; i < N; i++, j += 4, t += 3) {
        const n = nodes[i], b = bones[i], u = n.up, p = b.position; let qx, qy, qz, qw, px, py, pz, s;
        if (u < 0) { qx = r._x; qy = r._y; qz = r._z; qw = r._w; px = rp.x; py = rp.y + lift; pz = rp.z; s = k; } else { const e = u * 4, f = u * 3; qx = Q[e]; qy = Q[e + 1]; qz = Q[e + 2]; qw = Q[e + 3]; px = P[f]; py = P[f + 1]; pz = P[f + 2]; s = S[u]; }
        S[i] = s * b.scale.x;
        if (n.c) { if (u < 0) { mul(qx, qy, qz, qw, base[j], base[j + 1], base[j + 2], base[j + 3]); spin(qx, qy, qz, qw, p.x * s, p.y * s, p.z * s); cP[t] = px + cx; cP[t + 1] = py + cy; cP[t + 2] = pz + cz; } else { const e = u * 4, f = u * 3; mul(cQ[e], cQ[e + 1], cQ[e + 2], cQ[e + 3], base[j], base[j + 1], base[j + 2], base[j + 3]); spin(cQ[e], cQ[e + 1], cQ[e + 2], cQ[e + 3], p.x * s, p.y * s, p.z * s); cP[t] = cP[f] + cx; cP[t + 1] = cP[f + 1] + cy; cP[t + 2] = cP[f + 2] + cz; } cQ[j] = ax; cQ[j + 1] = ay; cQ[j + 2] = az; cQ[j + 3] = aw; }
        if (done[i]) continue; // a knee or a foot: its hip has seen to it
        spin(qx, qy, qz, qw, p.x * s, p.y * s, p.z * s); let X = px + cx, Y = py + cy, Z = pz + cz;

        if (n.kind === 2) { // the trunk: a little later than the clip, and it gives way
          spring(n.rate * (1.55 + 1.6 * tight), 0.62, dt); const g = jump ? 0 : 1; let sgn = lag[j] * L[j] + lag[j + 1] * L[j + 1] + lag[j + 2] * L[j + 2] + lag[j + 3] * L[j + 3] < 0 ? -1 : 1, l = 0;
          for (let q = 0; q < 4; q++) { const to = L[j + q], d = (lag[j + q] * sgn - to) * g, v = lagv[j + q] * sgn * g; lag[j + q] = to + A_ * d + B_ * v; lagv[j + q] = C_ * d + D_ * v; l += lag[j + q] * lag[j + q]; }
          l = 1 / Math.sqrt(l); for (let q = 0; q < 4; q++) L[j + q] += (lag[j + q] * l - L[j + q]) * (0.35 + 0.65 * soft);
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); let bx = ax, by = ay, bz = az, bw = aw;
          spring(n.rate, 0.46, dt); const f = n.share * soft * 0.6; ov[t] -= dz * f; ov[t + 2] += dx * f; ov[t + 1] -= dw * f * 0.55; const lim = 0.62 * n.share * (0.4 + 0.6 * soft);
          for (let q = t; q < t + 3; q++) { const d = o[q], v = ov[q]; o[q] = clamp(A_ * d + B_ * v, -lim, lim); ov[q] = C_ * d + D_ * v; }
          let ex = o[t], ey = o[t + 1], ez = o[t + 2]; const roll = n.head ? shook : -sway * 0.075 / plan.deep, pitch = lungs * (n.head ? 0.03 : n.chest ? -0.045 : 0) + (n.head ? dip : 0); // to the side about its line of sight, up and down across it
          ex += fx * roll + fz * pitch; ez += fz * roll - fx * pitch; ey += n.head ? see * (necks ? 0.55 : 0.85) : necks && /neck|nape|side|^n[ab]?\d|rise/.test(n.name) ? see * 0.4 / Math.max(1, necks / Math.max(1, heads)) : 0;
          if (down >= 0) { const g = Math.min(1, Math.max(0, down - 0.03 * n.d) / 0.38), f = g * g * n.share * (hard ? 0.5 : 1.25); ex += bx_ * f; ez += bz_ * f; } // one after the other, the head last
          turnBy(ex, ey, ez); mul(ax, ay, az, aw, bx, by, bz, bw);
        } else if (i === heart) { // the hips or the whole body
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); const bx = ax, by = ay, bz = az, bw = aw; let ex = tilt[0], ez = tilt[2]; if (sag) { const f = sag * (hard ? 0.3 : mode === 'legs' ? 0.62 : mode === 'float' ? 0.6 : mode === 'hung' ? 0 : 0.2); ex += bx_ * f; ez += bz_ * f; Y -= sag * Math.max(0, Y - rp.y) * (mode === 'legs' ? 0.5 : mode === 'float' ? 0.5 : 0); } const roll = mode === 'legs' ? sway * 0.058 : mode === 'float' && living ? sway * 0.035 : 0; ex += fx * roll; ez += fz * roll;
          X += fz * (shift + side_); Z -= fx * (shift + side_); Y += sink + Hz; if (mode === 'legs') { X += short[0]; Y += short[1]; Z += short[2]; const e = Math.exp(-9 * dt); short[0] *= e; short[1] *= e; short[2] *= e; } turnBy(ex, 0, ez); mul(ax, ay, az, aw, bx, by, bz, bw);
          { const v = (Y - (Number.isFinite(at.hv) ? at.hy : Y)) / dt, a = Number.isFinite(at.hv) ? v - at.hv : 0; at.hy = Y; at.hv = v; if (!hard) press[1] -= clamp(a, -8, 8) * 0.062; } // its own weight presses it together
        } else if (n.kind === 4) { // floats beside it
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); const bx = ax, by = ay, bz = az, bw = aw; pull(t, X, Y, Z, dt, 7.5 * (1 + tight * 2), 0.42, 0.3 * k * soft, 1, 0.3); X += o[t]; Y += o[t + 1]; Z += o[t + 2]; ax = bx; ay = by; az = bz; aw = bw;
        } else if (n.kind === 5) { // a layer of a dish: the higher it lies, the later it comes; it slides and tips a little and never sinks into the one below
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); const bx = ax, by = ay, bz = az, bw = aw, max = (0.03 + 0.075 * n.high) * k; pull(t, X, Y, Z, dt, (3.1 - 0.9 * n.high) * TAU, 0.24, max, 0.45, 0.25); X += o[t]; Y += Math.max(0, o[t + 1]) * 0.5; Z += o[t + 2];
          const f = (n.top ? 1.5 : 0.7) / k; let ex = o[t + 2] * f, ez = -o[t] * f; if (n.top) { ex += fz * press[0] * 1.1; ez -= fx * press[0] * 1.1; } if (sag) { const g = Math.min(1, Math.max(0, down - 0.06 * (1 - n.high)) / 0.4) ** 1.7 * n.high; X -= bz_ * g * 0.75 * k; Z += bx_ * g * 0.75 * k; Y -= g * Math.max(0, Y - rp.y) * 0.45; ex += bx_ * g * 0.5; ez += bz_ * g * 0.5; } // when it falls the layers slide off one another
          turnBy(ex, 0, ez); mul(ax, ay, az, aw, bx, by, bz, bw);
        } else if (n.kind === 6) { // an arm: only a fall changes it, then it hangs
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); if (sag) { const bx = ax, by = ay, bz = az, bw = aw; spin(bx, by, bz, bw, n.tip[0], n.tip[1], n.tip[2]); const l = 1 / Math.max(1e-6, Math.sqrt(cx * cx + cy * cy + cz * cz)), g = sag * 0.6; let ex = cx * l * (1 - g), ey = cy * l * (1 - g) - g, ez = cz * l * (1 - g); const e = 1 / Math.max(1e-6, Math.sqrt(ex * ex + ey * ey + ez * ez)); between(cx * l, cy * l, cz * l, ex * e, ey * e, ez * e); mul(ax, ay, az, aw, bx, by, bz, bw); }
        } else if (n.kind === 3 && this.level > 1) { // loose: its end is a weight on a spring
          mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]); const bx = ax, by = ay, bz = az, bw = aw, g = S[i]; spin(bx, by, bz, bw, n.tip[0] * g, n.tip[1] * g, n.tip[2] * g); const l = Math.sqrt(cx * cx + cy * cy + cz * cz);
          if (l > 0.004) {
            const tx = cx, ty = cy, tz = cz, air = n.wind * l; pull(t, X + tx, Y + ty, Z + tz, dt, n.f * TAU, n.z, n.max * l, 1, 0.22);
            const wave = Math.sin(clock * 1.5 + phase[i]) * air, wave2 = Math.sin(clock * 0.93 + phase[i] * 1.3) * air * 0.6; let ex = tx + o[t] + fz * wave, ey = ty + o[t + 1] + wave2, ez = tz + o[t + 2] - fx * wave;
            const low = 0.05 * k; if (Y + ey < low && ey < ty) ey = Math.min(ty, low - Y); // never deeper into the ground than the clip has it
            const e = 1 / Math.sqrt(ex * ex + ey * ey + ez * ez); between(tx / l, ty / l, tz / l, ex * e, ey * e, ez * e); mul(ax, ay, az, aw, bx, by, bz, bw);
            if (carried && n.tail) { const a = clamp(-late[Math.min(7, n.j + 1)] * carried, -0.1, 0.1) / 2, qx_ = ax, qy_ = ay, qz_ = az, qw_ = aw; mul(0, Math.sin(a), 0, Math.cos(a), qx_, qy_, qz_, qw_); } // it stays behind on the outside of the curve and comes round after the hip
          } else { ax = bx; ay = by; az = bz; aw = bw; }
        } else mul(qx, qy, qz, qw, L[j], L[j + 1], L[j + 2], L[j + 3]);

        Q[j] = ax; Q[j + 1] = ay; Q[j + 2] = az; Q[j + 3] = aw; P[t] = X; P[t + 1] = Y; P[t + 2] = Z;
        if (i === heart && carried) { // how quickly he turns; every joint of the tail hears of it a little later
          spin(ax, ay, az, aw, 0, 1, 0); const h = Math.atan2(cx, cz), turn = nose === null || dt <= 0 || jump || (m.now !== m.clips.walk && !idle) ? 0 : clamp(wrap(h - nose) / dt, -6, 6); nose = h; const e = 1 - Math.exp(-9 * dt); late[0] += (turn - late[0]) * e; for (let q = 1; q < 8; q++) late[q] += (late[q - 1] - late[q]) * e; ax = Q[j]; ay = Q[j + 1]; az = Q[j + 2]; aw = Q[j + 3];
        }
        if (n.leg >= 0) stand(legs[n.leg], i);
        if (i === heart || n.kind === 4 || n.kind === 5) { // back into the measure of its parent
          spin(-qx, -qy, -qz, qw, X - px, Y - py, Z - pz); b.position.set(cx / s, cy / s, cz / s); }
        if (n.kind || done[i]) put(i, qx, qy, qz, qw);
      }
      if (chest >= 0) bones[chest].scale.setScalar(wide * (1 + lungs * 0.013)); held = true;
    },
  };
  function put(i, x, y, z, w) { const j = i * 4, q = bones[i].quaternion; mul(-x, -y, -z, w, Q[j], Q[j + 1], Q[j + 2], Q[j + 3]); const l = 1 / Math.sqrt(ax * ax + ay * ay + az * az + aw * aw); q._x = ax * l; q._y = ay * l; q._z = az * l; q._w = aw * l; }
  // The weight at the end of a loose bone. It should be at X, Y, Z; o is how far off it is. drag: how much the air holds it back.
  function pull(t, X, Y, Z, dt, w, z, max, g, drag) {
    let vx = (X - was[t]) / dt, vy = (Y - was[t + 1]) / dt, vz = (Z - was[t + 2]) / dt; const far = vx * vx + vy * vy + vz * vz > 3600 || Math.abs(X - was[t]) + Math.abs(Y - was[t + 1]) + Math.abs(Z - was[t + 2]) > 1.7 * Math.max(1, k); was[t] = X; was[t + 1] = Y; was[t + 2] = Z;
    if (far) { wv[t] = wv[t + 1] = wv[t + 2] = 0; return; } spring(w, z, dt); const d = 2 * z * w * drag * dt; let ox = o[t], oy = o[t + 1], oz = o[t + 2], sx = ov[t] - g * (vx - wv[t]) - vx * d, sy = ov[t + 1] - g * (vy - wv[t + 1]) - vy * d, sz = ov[t + 2] - g * (vz - wv[t + 2]) - vz * d; wv[t] = vx; wv[t + 1] = vy; wv[t + 2] = vz;
    const a = A_ * ox + B_ * sx, b = A_ * oy + B_ * sy, c = A_ * oz + B_ * sz; sx = C_ * ox + D_ * sx; sy = C_ * oy + D_ * sy; sz = C_ * oz + D_ * sz; ox = a; oy = b; oz = c;
    const l = Math.sqrt(ox * ox + oy * oy + oz * oz); if (l > max) { const f = max / l; ox *= f; oy *= f; oz *= f; const out = (sx * ox + sy * oy + sz * oz) / (max * max); if (out > 0) { sx -= out * ox; sy -= out * oy; sz -= out * oz; } } // at the end of its rope: it slides along it
    o[t] = ox; o[t + 1] = oy; o[t + 2] = oz; ov[t] = sx; ov[t + 1] = sy; ov[t + 2] = sz;
  }
  // Hip, knee and foot: the hip is where the body has carried it; knee and hip turn until the foot is where the clip has it.
  function stand([a, b, c], u) {
    const A = a * 4, B = b * 4, C = c * 4, a3 = a * 3, b3 = b * 3, c3 = c * 3, pb = bones[b].position, pc = bones[c].position, s = S[a], sb = s * bones[b].scale.x; S[b] = sb; S[c] = sb * bones[c].scale.x;
    // the foot as the clip has it
    mul(cQ[A], cQ[A + 1], cQ[A + 2], cQ[A + 3], base[B], base[B + 1], base[B + 2], base[B + 3]); const kx = ax, ky = ay, kz = az, kw = aw; spin(cQ[A], cQ[A + 1], cQ[A + 2], cQ[A + 3], pb.x * s, pb.y * s, pb.z * s); let X = cP[a3] + cx, Y = cP[a3 + 1] + cy, Z = cP[a3 + 2] + cz; spin(kx, ky, kz, kw, pc.x * sb, pc.y * sb, pc.z * sb); X += cx; Y += cy; Z += cz; mul(kx, ky, kz, kw, base[C], base[C + 1], base[C + 2], base[C + 3]); const fx = ax, fy = ay, fz = az, fw = aw;
    // the leg as it hangs now
    const hx = P[a3], hy = P[a3 + 1], hz = P[a3 + 2]; let ux, uy, uz, wx, wy, wz; spin(Q[A], Q[A + 1], Q[A + 2], Q[A + 3], pb.x * s, pb.y * s, pb.z * s); ux = cx; uy = cy; uz = cz; mul(Q[A], Q[A + 1], Q[A + 2], Q[A + 3], base[B], base[B + 1], base[B + 2], base[B + 3]); let bx = ax, by = ay, bz = az, bw = aw; spin(bx, by, bz, bw, pc.x * sb, pc.y * sb, pc.z * sb); wx = cx; wy = cy; wz = cz;
    const l1 = Math.sqrt(ux * ux + uy * uy + uz * uz), l2 = Math.sqrt(wx * wx + wy * wy + wz * wz), gx = X - hx, gy = Y - hy, gz = Z - hz, D = Math.min(Math.sqrt(gx * gx + gy * gy + gz * gz), (l1 + l2) * 0.9995);
    if (l1 > 1e-4 && l2 > 1e-4 && D > 1e-4) {
      let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx; const nl = Math.sqrt(nx * nx + ny * ny + nz * nz);
      if (nl > 1e-6 * l1 * l2) { const now = Math.atan2(nl, ux * wx + uy * wy + uz * wz), to = Math.acos(clamp((D * D - l1 * l1 - l2 * l2) / (2 * l1 * l2), -1, 1)), e = (to - now) / nl; turnBy(nx * e, ny * e, nz * e); const x = ax, y = ay, z = az, w = aw; spin(x, y, z, w, wx, wy, wz); wx = cx; wy = cy; wz = cz; mul(x, y, z, w, bx, by, bz, bw); bx = ax; by = ay; bz = az; bw = aw; }
      const ex = ux + wx, ey = uy + wy, ez = uz + wz, el = 1 / Math.sqrt(ex * ex + ey * ey + ez * ez), gl = 1 / Math.sqrt(gx * gx + gy * gy + gz * gz); between(ex * el, ey * el, ez * el, gx * gl, gy * gl, gz * gl); const x = ax, y = ay, z = az, w = aw;
      mul(x, y, z, w, Q[A], Q[A + 1], Q[A + 2], Q[A + 3]); Q[A] = ax; Q[A + 1] = ay; Q[A + 2] = az; Q[A + 3] = aw; mul(x, y, z, w, bx, by, bz, bw); bx = ax; by = ay; bz = az; bw = aw; spin(x, y, z, w, ux, uy, uz); ux = cx; uy = cy; uz = cz; spin(x, y, z, w, wx, wy, wz); wx = cx; wy = cy; wz = cz;
    }
    Q[B] = bx; Q[B + 1] = by; Q[B + 2] = bz; Q[B + 3] = bw; P[b3] = hx + ux; P[b3 + 1] = hy + uy; P[b3 + 2] = hz + uz; Q[C] = fx; Q[C + 1] = fy; Q[C + 2] = fz; Q[C + 3] = fw; P[c3] = P[b3] + wx; P[c3 + 1] = P[b3 + 1] + wy; P[c3 + 2] = P[b3 + 2] + wz;
    { const f = mode === 'legs' ? 0.6 : 0, lx = short[0] + (X - P[c3]) * f, ly = short[1] + (Y - P[c3 + 1]) * f, lz = short[2] + (Z - P[c3 + 2]) * f, l = Math.sqrt(lx * lx + ly * ly + lz * lz), e = l > 0.12 * k ? 0.12 * k / l : 1; short[0] = lx * e; short[1] = ly * e; short[2] = lz * e; } // a leg too short for its foot draws the body after it
    done[a] = done[b] = done[c] = 1; put(b, Q[A], Q[A + 1], Q[A + 2], Q[A + 3]); put(c, bx, by, bz, bw);
  }
}

// Spells with a body (blender/decks/_SPELLS.md): the relic that stands on a deck's power card for as long as the power works,
// and the one big object that a spell calls onto the field for a moment. Files: assets/props/relic_<deck>.glb and deed_<spell>.glb, with their movements in them.
import * as THREE from 'three';
import * as Skeletons from 'three/addons/utils/SkeletonUtils.js';
import { fileOf } from '../viewer/look.js';

export const RELICS = ['Bird', 'Candy', 'Clockwork', 'Dino', 'Dragon', 'Egypt', 'Fish', 'Garden', 'Hero', 'Kitchen', 'Magician', 'Myth', 'Norse', 'Pixel', 'Puppet', 'Racer', 'Shadow', 'Sports', 'Starship', 'Tech', 'Topology', 'Trooper', 'Undead'], DEEDS = ['draw', 'dusk', 'equip', 'hush', 'mirror', 'pit', 'revive']; // decks and spells whose model is there; all others do without
const LARGE = 1.4; // relics are built 1.25 high and stand a little larger
export const STRIKE = 0.55, OVER = 1.3; // seconds: when a spell's object strikes, and when it is gone at the latest

export function createProps(loader, { scene, small = false, calm = false }) {
  const files = new Map(), relics = [null, null], busy = new Set(), told = [null, null], V = new THREE.Vector3();
  const model = (name) => { if (!files.has(name)) { const f = loader.loadAsync(`assets/props/${name}.glb`); files.set(name, f); f.catch(() => files.delete(name)); } return files.get(name); };
  // A body of its own for each place: movement, materials and pictures stay shared.
  function make(gltf) {
    const root = new THREE.Group(), own = Skeletons.clone(gltf.scene), mixer = new THREE.AnimationMixer(own), clips = {}; root.add(own);
    for (const c of gltf.animations) clips[c.name] = mixer.clipAction(c);
    own.traverse((o) => { if (!o.isMesh) return; const see = o.material.transparent; o.castShadow = !see; o.receiveShadow = !see; o.frustumCulled = false; for (const k of ['map', 'normalMap', 'emissiveMap', 'roughnessMap']) if (o.material[k]) o.material[k].anisotropy = small ? 2 : 4; });
    return { root, own, mixer, clips, now: null, ...lamps(own) };
  }
  // A relic that counts has a light for each step, on bones of its own (tick1 to tickN, blender/props/ticks.py), and may have a hand. They belong to the game, not to the movements.
  function lamps(own) {
    const ticks = [], glow = new Set(); let hand = null; own.traverse((o) => { const n = +/^tick(\d+)/.exec(o.name)?.[1]; if (n) (ticks[n - 1] ??= []).push(o); else if (o.name === 'hand') hand = { bone: o, rest: o.quaternion.clone(), from: 0, to: 0, at: 0 }; });
    if (!ticks.length) return {}; own.traverse((o) => { if (o.isMesh && /^glow/.test(o.material.name)) { o.material = o.material.clone(); glow.add(o.material); } });
    return { ticks: ticks.map((bones) => ({ bones, k: 0 })), hand, glow: [...glow].map((m) => ({ m, full: m.emissiveIntensity })), soon: 0, stir: 0 };
  }
  // The rival's stands behind his monsters. So that its count is seen above them it stands at the far edge of its zone, and a flat one is raised towards you like a clock on a desk.
  function leans(b) { const by = b.hand ? 0.3 : 0; b.root.position.z -= 0.35; b.root.rotation.x = by; b.root.position.y += Math.sin(by) * 0.72 * LARGE; }
  // What has been counted, as light: each step lights up with a small soft swell, the hand turns to the last one. Shortly before the great moment the light breathes. now: without the way there.
  const UP = 0.42, TURN = 0.5, Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), ease = (t) => t * t * (3 - 2 * t);
  function lit(b, dt, now) {
    if (!b.ticks) return; const { n = 0, of = b.ticks.length, soon = false } = b.tally ?? {}; if (now || b.stir > 0) awakened(b, dt, now, n, of);
    for (const { bones, k } of b.ticks) { const x = k <= 0 ? 1e-3 : ease(k) + 0.16 * Math.sin(Math.PI * k) * k; for (const o of bones) o.scale.setScalar(x); }
    if (b.hand) b.hand.bone.quaternion.copy(b.hand.rest).multiply(Q.setFromAxisAngle(Y, -b.hand.at));
    b.soon = calm ? 0 : Math.min(1, Math.max(0, b.soon + (soon ? dt : -dt) * 1.5)); b.breath = b.soon ? (b.breath ?? 0) + dt : 0; for (const { m, full } of b.glow) m.emissiveIntensity = full * (1 - 0.42 * b.soon * (0.5 - 0.5 * Math.cos(b.breath * 1.9)));
  }
  function awakened(b, dt, now, n, of) {
    b.stir -= dt; b.ticks.forEach((t, i) => { const to = i < n ? 1 : 0; t.k = now ? to : to > t.k ? Math.min(1, t.k + dt / UP) : Math.max(0, t.k - dt / UP); });
    const h = b.hand; if (!h) return; const T = 2 * Math.PI, to = n / of * T; if (to !== h.to) { h.from = h.at; h.to = to; h.end = h.at + ((((to - h.at + Math.PI) % T) + T) % T) - Math.PI; h.way = 0; } // the shorter way round: past twelve it runs on, and twelve is also nought
    h.way = now ? 1 : Math.min(1, (h.way ?? 1) + dt / TURN); h.at = h.from + ((h.end ?? h.to) - h.from) * ease(h.way);
  }
  function play(x, name, fade = 0.2, { loop = false, back = false } = {}) {
    const a = x.clips[name]; if (!a) return 0; if (x.now && x.now !== a) x.now.fadeOut(fade);
    a.reset(); a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.timeScale = back ? -1 : 1; if (back) a.time = a.getClip().duration; if (x.now && x.now !== a) a.fadeIn(fade); a.play(); x.now = a; x.left = loop ? Infinity : a.getClip().duration; return a.getClip().duration;
  }
  const off = (x) => { x.mixer.stopAllAction(); x.mixer.uncacheRoot(x.own); scene.remove(x.root); busy.delete(x); for (const { m } of x.glow ?? []) m.dispose(); };
  return {
    // The relic of side p: deck (or null when no power card lies open), at, and whether it is seen to come and go. It waits until its card has landed; stands: the card may dissolve under it.
    sync(p, deck, at, fly, landed, stands, size = LARGE) {
      const old = relics[p], want = deck && RELICS.includes(deck) ? deck : null; if ((old?.deck ?? null) === want && (!want || (old.at.equals(at) && old.size === size))) return;
      if (old) { relics[p] = null; old.gone = true; if (old.body) { if (fly && !calm && old.body.clips.rise) { play(old.body, 'rise', 0.1, { back: true }); old.body.then = () => off(old.body); } else off(old.body); } }
      if (!want) return; const r = relics[p] = { deck: want, at: at.clone(), body: null, size };
      Promise.all([model(`relic_${fileOf(want)}`), landed]).then(([g]) => { if (r.gone) return; stands?.(); const b = r.body = make(g); b.tally = told[p]; lit(b, 0, true); b.root.position.copy(r.at); b.root.rotation.y = p ? Math.PI : 0; const read = b.hand && size !== LARGE; b.root.scale.setScalar(size * (read ? 1.4 : 1)); if (read) { b.root.rotation.x = p ? -0.35 : 0.35; b.root.position.y += 0.2 * size; } /* beside the ace a clock stands larger and turned up: it has to be read */ if (p && b.ticks && size === LARGE) leans(b); scene.add(b.root); busy.add(b);
        const rest = () => { play(b, 'idle', 0.25, { loop: true }); b.then = null; }; if (fly && !calm && play(b, 'rise', 0)) b.then = rest; else rest(); b.rest = rest; }, () => {});
    },
    // The power does something: its relic makes its gesture. True if there is one to see.
    work(p) { const b = relics[p]?.body; if (!b || calm || !play(b, 'work', 0.12)) return false; b.then = b.rest; return true; },
    // What the deck of side p has gathered, n of so many; soon: the next steps bring it to its end.
    count(p, n, of, soon = false) { const was = told[p]; if (was?.n === n && was.of === of && was.soon === soon) return; told[p] = { n, of, soon }; const b = relics[p]?.body; if (!b?.ticks) return; b.tally = told[p]; if (calm) lit(b, 0, true); else b.stir = 0.6; },
    has: (spell) => !calm && DEEDS.includes(spell),
    ready: (spell) => { if (!calm && DEEDS.includes(spell)) model(`deed_${spell}`).catch(() => {}); }, // fetched early, so that it is there when it is called
    warm: (deck) => { if (RELICS.includes(deck)) model(`relic_${fileOf(deck)}`).catch(() => {}); },
    // A spell's object appears at a place; settles at the moment it strikes. When its file is not there in time the spell goes on without it.
    async deed(spell, at, turn = 0, size = 1, pause) {
      if (calm || !DEEDS.includes(spell)) return false; const g = await Promise.race([model(`deed_${spell}`).catch(() => null), pause(0.6).then(() => null)]); if (!g) return false;
      const b = make(g); b.root.position.copy(at); b.root.rotation.y = turn; b.root.scale.setScalar(size); scene.add(b.root); busy.add(b); b.then = () => off(b); play(b, 'work', 0); b.left = Math.min(b.left, OVER); await pause(STRIKE); return true;
    },
    get lively() { return [...busy].some((b) => b.left < Infinity || b.stir > 0); }, // something comes, goes or strikes: every picture counts
    step(dt) { for (const b of [...busy]) { b.mixer.update(dt); lit(b, dt); if (b.left < Infinity && (b.left -= dt) <= 0) { b.left = Infinity; b.then?.(); } } },
    // Where the relic of side p ends at the top, for whoever draws beside it.
    top: (p) => (relics[p]?.body ? V.copy(relics[p].at).setY(1.25 * relics[p].size) : null),
    get state() { return relics.map((r) => r && { deck: r.deck, there: !!r.body, free: r.size !== LARGE, at: r.at.toArray(), doing: r.body?.now?.getClip().name ?? '', lit: r.body?.ticks?.filter((t) => t.k > 0.5).length, hand: r.body?.hand && +(r.body.hand.at * 180 / Math.PI).toFixed(1) }); }, // for automated checks
    clear() { for (const p of [0, 1]) { const r = relics[p]; relics[p] = told[p] = null; if (r) { r.gone = true; if (r.body) off(r.body); } } for (const b of [...busy]) off(b); },
    dispose() { this.clear(); for (const f of files.values()) f.then((g) => g.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const k of ['map', 'normalMap', 'emissiveMap', 'roughnessMap']) o.material[k]?.dispose(); o.material.dispose(); } })).catch(() => {}); files.clear(); },
  };
}

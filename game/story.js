// Decks whose figures come together and go apart by moves of their own, instead of rising as light:
//   Kitchen   what is on the table flies up and falls as layers onto one another; taken apart, the layers slide off and each one lands on its own zone
//   Topology  two dragons fly out of their own knots and round one another, and one longer dragon flies on, head first, into the new knot; untied, he flies out of it and each smaller one into its own
// The clips are in the files: 'summon' and 'apart' of a dish, 'tie' (a line becomes a knot) and 'untie' of a dragon. Who lacks them is shown as before.
// Decks that live for an ace (STYLES.X.ace) have one short scene each, see SCENES: how those who pay leave the table, and how the ace comes out of it.
// h: what the world lends: spot, tween, after, pause, play, prepare, undress, going, scene, watch, plain() (a weak device: only the short way).
const LAYER = { bun: /^top/, patty: /^meat/, cheddar: /^cheese/, fillet: /^fish/, tomato: /^tomato/, lettuce: /^salad/ };
const mild = (t) => t * t * (3 - 2 * t), late = (ms) => new Promise((ok) => setTimeout(ok, ms, null));
// One line for each ace. time: seconds until those who pay are gone; come: seconds for the entrance of the ace. pay(m, x): what one of them does; x: { from, at (where the ace will stand), t: 0 to 1, e: the same, gently, i, n, a0 (how it stood), p, h, side: -1 left of it, 1 right }. start(h, at, S), done(h, at): what else is seen before and as it comes. stay: they do not leave the table. to, fly: where cards from the hand or a graveyard fly, and in which part of the time.
const TURN = 2 * Math.PI, SCENES = {
  // They circle where he will come up, faster and deeper, and go under with him.
  megalorn: { time: 0.85, come: 1.25, pay(m, { from, at, t, e, i, n }) {
    const a = Math.atan2(from.z - at.z, from.x - at.x) * (1 - e) + (i / n + e * 1.15) * TURN, r = 1.9 - 0.7 * e, k = Math.min(1, t * 2.2); m.root.position.set(at.x + Math.cos(a) * r, 0, at.z + Math.sin(a) * r * 0.75); m.root.position.lerpVectors(from, m.root.position.clone(), mild(k)); m.root.position.y = 0.2 * Math.sin(Math.PI * k) - 1.7 * Math.max(0, t - 0.55) / 0.45; m.root.rotation.y = -a; m.grow = 1 - 0.35 * e;
  }, start: (h, at) => { for (const w of [0, 0.45]) h.after(w, () => h.ring(at, '#3f8fbe', 1.8 + w * 2)); }, done: (h, at) => { h.burst('water', at.clone().setY(0.3), 1.5, 1.6); h.ring(at, '#5fb4dc', 2.8); } },
  // Each jumps up and lands on the one before: two tiers, and out of them grows the ace.
  torteron: { time: 0.8, come: 1.0, pay(m, { from, at, t, i, a0 }) {
    const k = Math.min(1, Math.max(0, (t - i * 0.22) / 0.66)); m.root.position.lerpVectors(from, at, mild(k)); m.root.position.y = 2.6 * Math.sin(Math.PI * k) + 0.75 * i * k; m.root.rotation.y = a0 + k * Math.PI; m.grow = 1 - 0.3 * k;
  }, done: (h, at) => { h.sparks(at.clone().setY(1), 1.2, '#ff9dbf', 16, 0.6); h.ring(at, '#c2457a', 2.4); } },
  // The machine turns to its pole, shivers once as the last part clicks on, and unfolds.
  polarion: { time: 0.7, come: 0.95, pay(m, { from, at, t, e, a0 }) {
    m.root.position.lerpVectors(from, at, e); m.root.position.y = 0.5 * Math.sin(Math.PI * Math.min(1, t * 1.3)); const k = Math.max(0, (t - 0.72) / 0.28); m.root.rotation.y = a0 + TURN * mild(Math.min(1, t / 0.72)) + 0.09 * Math.sin(k * 26) * (1 - k); m.grow = 1 - 0.12 * k;
  }, done: (h, at) => { h.sparks(at.clone().setY(1), 1, '#9fe8ff', 18, 0.7); h.ring(at, '#2f8fa8', 2.4); } },
  // They burst into the line in hard steps, blink twice, and the boss is built out of them.
  draxelor: { time: 0.85, come: 0.8, pay(m, { from, at, t, i, n, a0 }) {
    const k = Math.min(1, Math.floor(t * 9) / 5), line = (i - (n - 1) / 2) * 1.15; m.root.position.set(from.x + (at.x + line - from.x) * k, 0.45 * (k > 0 && k < 1 ? 1 : 0), from.z + (at.z - from.z) * k); m.root.rotation.y = a0 + Math.PI / 2 * Math.round(k * 4); m.grow = 1 - 0.5 * k; m.u.uGone.value = t > 0.66 && Math.floor((t - 0.66) * 12) % 2 ? 0.55 : 0;
  }, done: (h, at) => { h.sparks(at.clone().setY(0.8), 1.4, '#ffc93d', 26, 0.8); } },
  // The plant sinks back into the earth, roots run out from it, and the great one breaks through where it stood.
  sylvagrand: { time: 0.7, come: 1.3, pay(m, { from, t, e, a0 }) { m.root.position.copy(from).setY(-1.6 * mild(Math.max(0, (t - 0.3) / 0.7))); m.root.rotation.y = a0 + 0.7 * e; m.grow = 1 + 0.16 * Math.sin(Math.PI * Math.min(1, t * 1.6)) - 0.35 * e; },
    start: (h, at) => { for (const w of [0.1, 0.35]) h.after(w, () => h.ring(at, '#4c9a2a', 1.6 + w * 3)); }, done: (h, at) => { h.burst('earth', at.clone().setY(0.2), 1.4, 1.5); h.ring(at, '#4c9a2a', 2.8); } },
  // The two run together over the table as ink, flat and fast, and the great book opens out of the blot.
  folianix: { time: 0.75, come: 1.3, pay(m, { from, at, t, e, a0, i }) { const k = mild(Math.max(0, (t - 0.18) / 0.82)); m.root.position.lerpVectors(from, at, k); m.root.position.z += (i % 2 ? 1 : -1) * 0.6 * Math.sin(Math.PI * k); m.root.position.y = 0.35 * Math.sin(Math.PI * Math.min(1, t * 3)) - 0.45 * e; m.root.rotation.y = a0 + 5 * k; m.grow = 1 - 0.4 * e; },
    start: (h, at, S) => { for (const s of S) for (const w of [0.14, 0.32, 0.5, 0.66]) h.after(w, () => h.burst('ink', s.m.root.position.clone().setY(0.15), 0.5, 0.5)); }, done: (h, at) => { h.burst('ink', at.clone().setY(0.2), 1.1, 1.3); h.burst('page', at.clone().setY(1), 1.2, 1.2); h.ring(at, '#5a3aa8', 2.6); } },
  // The two cards fly out of the graveyard onto the deck, the sand stirs, and he comes up through it.
  khepharon: { time: 0.85, come: 1.4, to: (h, p) => h.deck(p), start: (h, at) => { for (const w of [0.35, 0.6]) h.after(w, () => { h.ring(at, '#b8862e', 1.4 + w * 2); h.burst('sand', at.clone().setY(0.1), 0.8, 0.9); }); }, done: (h, at) => { h.burst('sand', at.clone().setY(0.3), 1.4, 1.7); h.ring(at, '#b8862e', 3); } },
  // The prey flies out of the rival's graveyard into the jaws. They snap at it, and the young one grows and grows until it is the great one.
  regnath: { time: 1.05, come: 1.2, fly: 0.5, to: (h, p, S, at) => (S[0]?.m.root.position ?? at).clone().setY(1.5), pay(m, { from, at, t, a0 }) { const reach = Math.sin(Math.PI * Math.min(1, t / 0.5)), grow = mild(Math.max(0, (t - 0.5) / 0.5)), gulp = t > 0.46 ? Math.sin((t - 0.46) * 24) * Math.exp(-(t - 0.46) * 9) : 0; m.root.position.lerpVectors(from, at, grow); m.root.position.y = 0.45 * reach; m.root.rotation.y = a0; m.root.rotation.x = -0.28 * reach; m.grow = 1 + 0.34 * grow + 0.16 * gulp; },
    done: (h, at) => { h.burst('dust', at.clone().setY(0.2), 1.6, 1.8); h.ring(at, '#8d4f2a', 3); } },
  // They rise a little and become breath that blows away in the cold, and the ship breaks out of the ground.
  drakhavn: { time: 0.8, come: 1.4, pay(m, { from, at, t, e, a0, side }) { m.root.position.lerpVectors(from, at, 0.55 * e); m.root.position.y = 0.7 * e; m.root.rotation.y = a0 + side * 0.5 * e; m.grow = 1 + 0.12 * e; m.u.uGone.value = Math.max(0, (t - 0.55) / 0.45) * 0.7; },
    start: (h, at, S) => { for (const [i, s] of S.entries()) for (const w of [0.2, 0.45]) h.after(w + i * 0.1, () => h.burst('frost', s.m.root.position.clone().setY(1), 0.8, 1)); }, done: (h, at) => { h.burst('frost', at.clone().setY(0.3), 1.5, 1.8); h.burst('earth', at.clone().setY(0.2), 1.1, 1.3); h.ring(at, '#3c86a8', 3); } },
  // Both hold still in their guard, a ring of gold runs out from under each to where he will rise. They stay and carry him: the band that is left hangs in rites.js.
  heliantheon: { time: 0.75, come: 1.35, stay: true, start(h, at, S) { for (const [i, s] of S.entries()) { h.play(s.m, 'defend', 0.15); h.after(i * 0.12, () => h.ring(s.m.root.position.clone(), '#d99a1c', 1.9)); } h.after(0.4, () => h.ring(at, '#d99a1c', 2.2)); }, done: (h, at) => { h.burst('light', at.clone().setY(0.3), 1.2, 1.4); h.ring(at, '#d99a1c', 3); } },
  // Strings pull both puppets up out of the light, one after the other, and on the same strings the great one is let down.
  maestrigon: { time: 0.8, come: 1.15, pay(m, { from, at, t, i }) {
    const k = Math.min(1, Math.max(0, (t - i * 0.15) / 0.85)), up = k * k * k; m.root.position.set(from.x + (at.x - from.x) * 0.5 * mild(k), 5.6 * up - 0.12 * Math.sin(Math.PI * Math.min(1, k * 3)), from.z); m.root.rotation.z = 0.16 * Math.sin(k * 9) * (1 - k); m.u.uGone.value = Math.max(0, (k - 0.6) / 0.4);
  }, done: (h, at) => h.ring(at, '#8a1c30', 2.4) },
  // They turn round, run to where the tank will come down and are taken up by its light; then it drops from above.
  bastigon: { time: 0.85, come: 1.1, pay(m, { from, at, t, i, n, a0 }) {
    const k = Math.min(1, Math.max(0, (t - 0.12 - i * 0.05) / 0.72)), way = Math.atan2(at.x - from.x, at.z - from.z) || a0, turn = Math.atan2(Math.sin(way - a0), Math.cos(way - a0)); m.root.rotation.y = a0 + turn * Math.min(1, t * 5); m.root.position.lerpVectors(from, at, k * 0.94); m.root.position.x += (i - (n - 1) / 2) * 0.5 * k; m.root.position.y = 0.16 * Math.abs(Math.sin(k * 14)) * (1 - k) + 1.1 * Math.max(0, (k - 0.75) / 0.25) ** 2; m.grow = 1 - 0.35 * k; m.u.uGone.value = Math.max(0, (k - 0.72) / 0.28);
  }, start: (h, at) => { for (const w of [0, 0.4]) h.after(w, () => h.ring(at, '#b8842c', 1.6 + w * 2)); }, done: (h, at) => { h.burst('earth', at.clone().setY(0.2), 1.1, 1.3); h.ring(at, '#b8842c', 3); } },
  // The bell has rung: they stand in line, bow and glide one after another into the dark, out of which she steps.
  obsequia: { time: 0.95, come: 1.0, pay(m, { from, at, t, i, n, a0 }) {
    const k = mild(Math.min(1, t * 2.2)), g = mild(Math.min(1, Math.max(0, (t - 0.45 - i * 0.09) / 0.36))), x = at.x + (i - (n - 1) / 2) * 1.05; m.root.position.set((from.x + (x - from.x) * k) * (1 - g) + at.x * g, 0.12 * Math.sin(Math.PI * k), (from.z + (at.z + 0.5 - from.z) * k) * (1 - g) + at.z * g); m.root.rotation.y = a0 * (1 - k); m.grow = 1 - 0.35 * g; m.u.uGone.value = Math.max(0, (g - 0.25) / 0.75);
  }, start: (h, at) => h.ring(at, '#2f7f86', 2.6), done: (h, at) => { h.sparks(at.clone().setY(0.6), 1.6, '#8fd0cc', 16, 0.4); h.ring(at, '#2f7f86', 2.2); } },
  // The two have left a turn ago (soar in world.js). Now a gust runs out from the place, and he comes down, talons first.
  kondorath: { time: 0.25, come: 1.3, pay() {}, start: (h, at) => h.ring(at, '#6f8fb5', 1.6), done: (h, at) => h.after(0.7, () => { h.burst('wind', at.clone().setY(0.3), 1.3, 1.3); h.ring(at, '#6f8fb5', 3); }) },
  // The follower pulls in behind the leader, both race once along the row and melt into one line, and out of it bursts the ace.
  torquebull: { time: 0.8, come: 0.8, pay(m, { from, at, t, i }) {
    const k = Math.min(1, Math.max(0, (t - i * 0.07) / 0.93)), e = k * k * (3 - 2 * k), way = at.x > 0.1 ? -1 : 1, a = Math.PI * 2 * e, X = (w) => at.x + way * 2.6 * (1 - Math.cos(w)), Z = (w) => at.z - 1.15 * Math.sin(w), in_ = Math.min(1, k * 3.2); m.root.position.set(from.x + (X(a) - from.x) * in_, 0, from.z + (Z(a) - from.z) * in_); m.root.rotation.y = Math.atan2(way * Math.sin(a) * 2.6 + 1e-4, -1.15 * Math.cos(a)); m.root.rotation.z = -0.22 * way * Math.sin(Math.PI * k); m.grow = 1 - 0.3 * Math.max(0, (k - 0.7) / 0.3);
  }, done: (h, at) => { h.sparks(at.clone().setY(0.6), 0.8, '#dfff5a', 24, 1.1); h.ring(at, '#7f9a1c', 2.8); } },
  // The three run together, put their hands in and jump once, all at the same moment; out of the huddle comes the captain.
  overtime: { time: 0.85, come: 1.0, pay(m, { from, at, t, i, n, a0 }) {
    const k = mild(Math.min(1, t / 0.55)), a = (i / n) * TURN + 0.5, X = at.x + 1.05 * Math.cos(a), Z = at.z + 1.05 * Math.sin(a), j = Math.max(0, (t - 0.6) / 0.4); m.root.position.set(from.x + (X - from.x) * k, 0.16 * Math.abs(Math.sin(k * 9)) * (1 - k) + 0.7 * Math.sin(Math.PI * j), from.z + (Z - from.z) * k); m.root.rotation.y = a0 + (Math.atan2(at.x - X, at.z - Z) - a0) * k; m.root.rotation.x = 0.2 * k * (1 - j);
  }, start: (h, at) => h.after(0.5, () => h.ring(at, '#d9601a', 1.6)), done: (h, at) => { h.burst('dust', at.clone().setY(0.2), 1.2, 1.2); h.ring(at, '#f47b20', 2.9); } },
  // The ships jump: all lift off, swing nose to nose into one line and stretch into a single streak of light, and out of it slides the flagship.
  dawnkeel: { time: 0.85, come: 1.05, pay(m, { from, at, t, i, a0 }) {
    const k = mild(Math.min(1, t / 0.62)), j = Math.max(0, (t - 0.62) / 0.38), X = at.x + (i - 1) * 1.1 * (1 - j); m.root.position.set(from.x + (X - from.x) * k, 1.5 * k, from.z + (at.z - from.z) * k); m.root.rotation.y = a0; m.root.rotation.x = -0.12 * Math.sin(Math.PI * k); m.grow = 1 - 0.45 * j;
  }, start: (h, at) => { h.ring(at, '#7fc4e8', 1.4); h.after(0.45, () => h.sparks(at.clone().setY(1.5), 1.1, '#d8f4ff', 22, 0.5)); }, done: (h, at) => { h.burst('light', at.clone().setY(1.2), 1.1, 1.3); h.ring(at, '#7fc4e8', 3); } },
  // The lantern goes ahead, the others walk behind it in one winding line; one after another they turn to smoke where the fox will stand, and out of the smoke she comes.
  kohakura: { time: 0.95, come: 1.1, pay(m, { from, at, t, i, a0 }) {
    const k = Math.min(1, Math.max(0, (t - i * 0.14) / 0.66)), e = mild(k), w = Math.sin(Math.PI * e); m.root.position.set(from.x + (at.x - from.x) * e, 0.1 * Math.abs(Math.sin(k * 11)), from.z + (at.z - from.z) * e + 1.1 * w); m.root.rotation.y = a0 + 0.9 * w * (from.x > at.x ? -1 : 1); m.grow = 1 - 0.35 * Math.max(0, (k - 0.7) / 0.3); m.u.uGone.value = Math.max(0, (k - 0.72) / 0.28) * 0.9;
  }, start: (h, at) => { for (const w of [0.55, 0.68, 0.81]) h.after(w, () => h.burst('dark', at.clone().setY(0.4), 0.7, 0.8)); }, done: (h, at) => { h.burst('dark', at.clone().setY(0.4), 1.3, 1.4); h.ring(at, '#7a5cff', 2.9); h.after(0.45, () => h.sparks(at.clone().setY(1.4), 1.3, '#ffb35c', 27, 0.7)); } },
  // The last gear flies into the clock, the bell strikes twelve, and the tower takes wing.
  campanorex: { time: 0.5, come: 1.15, to: (h, p) => h.relic(p), pay(m, { from, t, e, a0, p, h }) { m.root.position.lerpVectors(from, h.relic(p), e); m.root.position.y += 1.3 * Math.sin(Math.PI * t); m.root.rotation.y = a0 + 5 * e; m.grow = 1 - 0.85 * e; }, start: (h, at) => h.after(0.3, () => h.ring(at, '#d9a24a', 1.8)), done: (h, at) => { h.sparks(at.clone().setY(1.2), 1.4, '#ffd36b', 30, 0.8); h.ring(at, '#c8744e', 3); } },
};
export function createStory(h) {
  const coming = new Map(), key = (p, z) => `${p} ${z}`; // who is awaited on which zone, and how he comes: show(m, s) -> a promise
  const clip = (m, name, time, fade = 0.12) => { const l = h.play(m, name, fade); m.motion?.plain(); if (l) m.now.timeScale = l / time; }; // a clip in so many seconds
  const rest = (m, s, fade) => { if (!s.gone) h.play(m, 'idle', fade); };
  // The old figure leaves the field without falling, and dissolves where it is; a moment later than the new one appears, so that the zone is never empty.
  function fades(m, time, wait = 0.14) { h.going.add(m); m.turn = undefined; h.tween(time + wait, (t) => { m.u.uGone.value = Math.max(0, (t * (time + wait) - wait) / time); }).then(() => { h.going.delete(m); h.scene.remove(m.root); m.mixer.stopAllAction(); h.undress(m); }); }
  const lets = (s) => { s.story = true; };
  const appear = (m, time) => { m.u.uGone.value = 1; h.tween(time, (t) => { m.u.uGone.value = (1 - t) ** 1.6; }); };
  const swift = (m, s) => { appear(m, 0.2); m.motion?.squeeze(-0.4); rest(m, s, 0); return h.pause(0.2); };

  // Two or more become one on zone z. gone(true): the table now shows the new one; without true only that the old ones have left. False: this deck has no such story.
  // thrown(to, time): those who come from the hand fly there as cards.
  async function join(p, S, z, into, gone, thrown) {
    if (SCENES[into?.slug]) return ace(p, S, z, into, gone, thrown);
    if (into?.deck !== 'Kitchen' && into?.deck !== 'Topology') return false; const left = h.watch(), next = await Promise.race([h.prepare(into).catch(() => null), late(1500)]); if (left()) { gone(); return true; }
    const dish = into.deck === 'Kitchen'; if (!next || !next.clips[dish ? 'apart' : 'tie']) return false;
    const at = h.spot(p, z), plain = h.plain(), n = S.length || thrown, step = S.length > 1 ? Math.min(0.1, 0.3 / (S.length - 1)) : 0, fly = plain ? 0.3 : 0.5; let show;
    if (dish) S = [...S].sort((a, b) => (b.info.slug === 'bun') - (a.info.slug === 'bun')); // the bread first
    for (const [i, s] of S.entries()) {
      const m = s.m, from = m.root.position.clone(), a0 = m.root.rotation.y, side = Math.sign(from.x - at.x) || (i % 2 ? 1 : -1); m.turn = undefined;
      if (dish) h.after(i * step, () => h.tween(fly, (t) => { if (s.gone) return; const e = mild(t); m.root.position.lerpVectors(from, at, e).setY(plain ? 0.9 * Math.sin(Math.PI * t) : 3.1 * (1 - (1 - t) ** 2.2)); m.root.rotation.y = a0 + e * 0.7; m.grow = 1 - 0.18 * e; }));
      else { if (!plain && m.clips.untie) clip(m, 'untie', 0.95); h.tween(plain ? fly : 0.85, (t) => { if (s.gone) return; const e = mild(t); m.root.position.lerpVectors(from, at, e * 0.82); m.root.position.y = 0.25 * Math.sin(Math.PI * t); m.root.rotation.y = a0 + e * Math.atan2(Math.sin(-side * 1.2 - a0), Math.cos(-side * 1.2 - a0)); }); }
    }
    h.after(fly * 0.6, () => { if (!left()) h.sees?.(p, z, into, next, S); });
    thrown?.(at.clone().setY(dish && !plain ? 2.9 : 0.8), dish ? fly + 0.06 : plain ? fly : 0.8);
    await h.pause(n ? (dish ? fly + step * Math.max(0, S.length - 1) - 0.08 : plain ? fly : 0.72) : 0); if (left()) { gone(); return true; }
    if (plain) show = swift;
    else if (dish) show = async (m, s) => { const E = m.clips.summon.getClip().duration, lies = Math.max(0.5, E - 34 / 30); clip(m, 'summon', 0.78 * E / lies, 0); appear(m, 0.22); await h.pause(0.78); if (s.gone) return; m.motion?.squeeze(-0.55); rest(m, s, 0.3); await h.pause(0.16); };
    else show = async (m, s) => { clip(m, 'tie', 1.3, 0); appear(m, 0.24); await h.pause(1.22); m.motion?.squeeze(-0.3); rest(m, s, 0.35); await h.pause(0.12); };
    let done; const shown = new Promise((ok) => { done = ok; }); coming.set(key(p, z), (m, s) => { h.near?.(m, s); return show(m, s).then(done); }); for (const s of S) lets(s); gone(true); for (const s of S) fades(s.m, plain ? 0.15 : 0.24, dish && !plain ? 0.04 : 0.14);
    await Promise.race([shown, h.pause(2.6)]); coming.clear(); return true;
  }

  // An ace is called, see SCENES. A weak device only sees them go and it come.
  async function ace(p, S, z, into, gone, thrown) {
    const { time, come, fly, to, pay, start, done, stay } = SCENES[into.slug], left = h.watch(), next = await Promise.race([h.prepare(into).catch(() => null), late(1500)]); if (left()) { gone(); return true; } if (!next?.clips.summon) return false;
    const at = h.spot(p, z), plain = h.plain(), long = plain ? 0.35 : time; thrown?.(to?.(h, p, S, at) ?? at.clone().setY(1), long * (fly ?? 1)); if (!plain) start?.(h, at, S); h.after(long * 0.5, () => { if (!left()) h.sees?.(p, z, into, next, S); });
    if (pay) for (const [i, s] of S.entries()) { const m = s.m, from = m.root.position.clone(), a0 = m.root.rotation.y, side = Math.sign(from.x - at.x) || (i % 2 ? 1 : -1); m.turn = undefined; h.tween(long, (t) => { if (!s.gone) pay(m, { from, at, t, e: mild(t), i, n: S.length, a0, side, p, h }); }); }
    await h.pause(long); if (left()) { gone(); return true; }
    let over; const shown = new Promise((ok) => { over = ok; }); coming.set(key(p, z), async (m, s) => { h.near?.(m, s); if (plain) { await swift(m, s); return over(); } clip(m, 'summon', come, 0); appear(m, 0.3); done?.(h, at); await h.pause(come - 0.12); m.motion?.squeeze(-0.4); rest(m, s, 0.4); await h.pause(0.12); over(); });
    if (stay) S = []; for (const s of S) lets(s); gone(true); for (const s of S) fades(s.m, 0.16, 0.02); await Promise.race([shown, h.pause(3)]); coming.clear(); return true;
  }

  // A gear leaps up and spins into the clock beside the deck.
  async function feed(p, s, gone) {
    if (!s?.m) return gone(); const m = s.m, from = m.root.position.clone(), to = h.relic(p), a0 = m.root.rotation.y; m.turn = undefined; lets(s); gone(); s.gone = true; h.going.add(m);
    await h.tween(h.plain() ? 0.25 : 0.5, (t) => { const e = mild(t); m.root.position.lerpVectors(from, to, e); m.root.position.y += 1.3 * Math.sin(Math.PI * t); m.root.rotation.y = a0 + 5 * e; m.grow = 1 - 0.85 * e; }); fades(m, 0.08, 0);
  }

  // One becomes several again. to: [{ z, slug }], in the order in which they are laid down.
  async function part(p, s, to, gone) {
    const m = s?.m, dish = s?.info.deck === 'Kitchen', name = dish ? 'apart' : 'untie'; if (!m?.clips[name] || (!dish && s.info.deck !== 'Topology')) return false;
    const left = h.watch(), plain = h.plain(), at = m.root.position.clone(), bones = []; m.root.traverse((o) => { if (o.isBone) bones.push(o); });
    if (!plain) { clip(m, name, dish ? 0.9 : 0.95); await h.pause(dish ? 0.8 : 0.75); if (left()) { gone(); return true; } }
    let open = to.length, done; const shown = new Promise((ok) => { done = ok; }); m.root.updateMatrixWorld(true);
    for (const [i, x] of to.entries()) {
      const end = h.spot(p, x.z), b = dish && !plain ? bones.find((o) => LAYER[x.slug]?.test(o.name)) : null, from = b ? at.clone().setFromMatrixPosition(b.matrixWorld) : at.clone(); if (!b) from.x += (Math.sign(end.x - at.x) || (i % 2 ? 1 : -1)) * 0.35; from.y = Math.max(0.05, Math.min(from.y, 2.4));
      coming.set(key(p, x.z), async (m, s) => { // each lifts off where its layer lies, the one laid down first goes first
        m.root.position.copy(from); appear(m, 0.16); const time = plain ? 0.3 : dish ? 0.42 : 0.9, tied = !dish && !plain && m.clips.tie; if (tied) clip(m, 'tie', 1.1, 0); else rest(m, s, 0); await h.pause(plain ? 0 : i * (dish ? Math.min(0.08, 0.32 / to.length) : 0)); if (s.gone) return;
        const far = from.distanceTo(end); await h.tween(time, (t) => { if (s.gone) return; const e = dish ? t : mild(t); m.root.position.lerpVectors(from, end, e); m.root.position.y += dish ? Math.sin(Math.PI * t) * (0.5 + far * 0.12) : 0; m.grow = dish ? 0.85 + 0.15 * t : 1; }); if (s.gone) return;
        m.grow = 1; m.root.position.copy(end); m.motion?.squeeze(dish ? -0.6 : -0.25); if (tied) { await h.pause(0.16); rest(m, s, 0.35); } if (!--open) done();
      });
    }
    lets(s); gone(); fades(m, plain ? 0.15 : 0.22); await Promise.race([shown, h.pause(2.2)]); coming.clear(); return true;
  }
  return { join, part, feed, awaited: (p, z) => coming.get(key(p, z)) };
}

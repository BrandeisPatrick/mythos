// All sound: effects and music (audio/make.py renders the files, audio/README.md says where each one belongs).
//   sound.wake()                                 inside the first touch or key: browsers start audio only there
//   sound.play('hit_heavy', { gain, rate, pan, delay })   gain 1 = as mixed, rate 1 = as recorded, pan -1..1, delay in seconds
//   sound.music('Dragon')                        cross-fades to that piece; null fades out
//   sound.hush()                                 stops the effects, for a scene that is skipped
//   sound.tension(true)                          a tense layer over any music while a life is nearly gone; false takes it away
//   sound.level = { fx: 0.8, music: 0.5 }        0..1 each; one alone leaves the other as it is
// Nothing here ever throws or waits: without audio, without a file or without permission the game is simply silent.

// How loud each effect sits in the mix, in dB (the files themselves are all equally loud).
const MIX = {
  tap: -11, pick: -10, draw: -7, lay: -5, turn: -5, set: -6, summon_small: -5, summon_medium: -3, summon_ace: 0,
  fire: -7, bolt: -8, water: -7, wind: -7, earth: -6, light: -8, dark: -6, soul: -8,
  swing: -7, hit_light: -3, hit_heavy: 0, guard: -3, pierce: -2, fall: -5, life: -4, heal: -5, spell: -5, trap: -3, equip: -5, field: -4,
  seal_1: -4, seal_2: -4, seal_3: -4, seal_4: -4, seal_5: -1, power: -8, turn_you: -4, turn_foe: -5, win: 0, lose: -2, vs: 0, fuse: 0, ready: -10,
  boss_dragon: -2, boss_magician: -3, boss_fish: -3, boss_tech: -3, boss_sports: -3, boss_myth: -2, boss_undead: -3, boss_garden: -3, boss_dino: -2, boss_shadow: -3, boss_candy: -4, boss_clockwork: -3, boss_arcade: -4,
};
// Under these the music steps back: by how many dB, for how many seconds.
const DUCK = { summon_medium: [3, 0.7], summon_ace: [7, 1.7], hit_light: [2.5, 0.25], hit_heavy: [6, 0.7], guard: [3, 0.4], pierce: [4, 0.4], trap: [4, 0.7], field: [4, 1.4], seal_5: [7, 2.6], vs: [7, 1.8], fuse: [7, 2.8], win: [14, 4], lose: [14, 4] };
for (const n of Object.keys(MIX)) if (n.startsWith('boss_')) DUCK[n] = [8, 1.9]; // the boss calls: over summon_ace, a little deeper than it
// Length of each loop in seconds, written here by audio/make.py. Around the loop the files carry PAD seconds of itself, so the cut lies inside the music.
const LOOP = { home: 72.734694, dragon: 68.571429, magician: 80, fish: 76.800000, tech: 80, sports: 73.920000, myth: 76.190476, undead: 71.111111, garden: 68.571429, dino: 72, shadow: 68.571429, candy: 77.142857, clockwork: 76.800000, arcade: 76.371429, tension: 20 };
const PAD = 0.5, FADE = 1.5, VOICES = 24, TWIN = 0.03, SAME = 4;
const clamp = (x, a, b, or) => (x !== null && x !== '' && Number.isFinite(+x) ? Math.min(b, Math.max(a, +x)) : or), amp = (db) => 10 ** (db / 20);

// Levels in dB for the current Unity player. The exporter uses the same list
// for native PlayOneShot and for the files supplied to the browser mixer.
const TABLE = {
  tap:-16, pick:-13, card_pick:-7, draw:-10, lay:-8, card_down:-2, set:-8, turn:-7,
  summon_small:-8, summon_medium:-7, unfold:-7, emerge:-5, spell:-7, trap:-5, fuse:-5,
  sync_call:-4, stack_call:-5, ritual_call:-5,
  breach:-3, keel:-3, engine:-4, tread:-3, kindle:-6, wing:-6, latch:-8, wake:-8,
  loose:-1, swing:-6, beam:-5, arc_hit:-2, bite:-3,
  collision:-2, break_ice:0, ice_shot:0, ricochet:-4, hit_light:-4, scatter:-10,
  fire:-9, bolt:-8, wind:-9, turn_you:-6, turn_foe:-6, win:-2, lose:-5,
};
export const tableGains = Object.freeze(Object.fromEntries(Object.entries(TABLE)
  .map(([name,db])=>[name,Math.round(.64*amp(db)*100000)/100000])));

export function createSound({ base = 'assets/sound/' } = {}) {
  let mix = MIX;
  const asked = (() => { try { return new URLSearchParams(location.search).has('sound'); } catch { return false; } })();
  const Audio = globalThis.AudioContext ?? globalThis.webkitAudioContext, mute = !Audio || (!!globalThis.navigator?.webdriver && !asked);
  const level = { fx: 0.8, music: 0.5 }, files = new Map(), voices = new Set();
  let ctx = null, fxBus, songBus, duck, low = 1, until = 0, want = null, song = null, turn = 0, coming = null, tense = null, tight = false, fetching = false, fetch_ = null, awake = false, woke = 0, called = 0;

  const quiet = (f) => { try { return f(); } catch { return undefined; } };
  const hidden = () => globalThis.document?.visibilityState === 'hidden';
  const version = new URL(import.meta.url).searchParams.get('v');
  const url = (path) => {
    const file = new URL(base + path, globalThis.document?.baseURI ?? import.meta.url);
    if (version) file.searchParams.set('v', version);
    return file;
  };
  const loud = (x) => x * x; // the ear hears a slider this way
  // One move of a value from wherever it is now; no jumps, hence no clicks.
  const glide = (p, to, time, at = ctx.currentTime) => { const v = p.value; p.cancelScheduledValues(at); p.setValueAtTime(v, at); p.linearRampToValueAtTime(to, at + time); };

  function open() {
    if (ctx || mute) return ctx;
    ctx = new Audio({ latencyHint: 'interactive' });
    const end = ctx.createDynamicsCompressor(); // only a safety net for many sounds at once
    end.threshold.value = -5; end.knee.value = 4; end.ratio.value = 12; end.attack.value = 0.002; end.release.value = 0.16;
    fxBus = ctx.createGain(); songBus = ctx.createGain(); duck = ctx.createGain(); fxBus.gain.value = loud(level.fx); songBus.gain.value = loud(level.music);
    fxBus.connect(end); duck.connect(songBus); songBus.connect(end); end.connect(ctx.destination);
    ctx.onstatechange = () => quiet(() => { if (awake && ctx.state === 'running' && performance.now() - woke > 700) start(); });
    return ctx;
  }
  // Sleeps while the page is hidden, comes back with it. iOS may also stop the audio itself (a call): the next touch brings it back.
  function rouse() {
    if (!ctx || !awake) return;
    if (hidden()) { if (ctx.state === 'running') ctx.suspend().catch(() => {}); } else if (ctx.state !== 'running') ctx.resume().catch(() => {});
  }
  // Old Safari knows only the form with callbacks.
  const decode = (on, data) => new Promise((ok, no) => { const p = on.decodeAudioData(data, ok, no); p?.then?.(ok, no); });
  const fetched = async (path, signal) => { const r = await fetch(url(path), { signal }); if (!r.ok) throw new Error(`${r.status}`); return r.arrayBuffer(); };

  // ---- effects
  function load(name) { // a sound that is missing is asked for once and then left alone; a lost connection may be tried again
    if (!files.has(name)) {
      const f = { buffer: null }; files.set(name, f);
      f.ready = fetched(`fx/${name}.mp3`).then((d) => decode(ctx, d)).then((b) => (f.buffer = b)).catch((e) => { if (e instanceof TypeError) setTimeout(() => files.delete(name), 5000); return null; });
    }
    return files.get(name);
  }
  function stop(v, time = 0.03) { voices.delete(v); quiet(() => { glide(v.gain.gain, 0, time); v.source.stop(ctx.currentTime + time + 0.01); }); }
  function sing(name, buffer, { gain, rate, pan }, at) {
    const now = ctx.currentTime; at = Math.max(at, now);
    const same = [...voices].filter((v) => v.name === name); if (same.some((v) => Math.abs(v.at - at) < TWIN)) return; // twice at the same moment is only louder
    if (same.length >= SAME) stop(same[0]); while (voices.size >= VOICES) stop([...voices].sort((a, b) => a.weight - b.weight || a.at - b.at)[0]);
    const source = ctx.createBufferSource(), g = ctx.createGain(), v = { name, source, gain: g, at, weight: (mix[name] ?? -5) + 20 * Math.log10(gain + 1e-3) };
    source.buffer = buffer; source.playbackRate.value = rate; g.gain.value = gain * amp(mix[name] ?? -5); source.connect(g);
    if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = pan; g.connect(p); p.connect(fxBus); v.out = p; } else { g.connect(fxBus); v.out = g; }
    voices.add(v); source.onended = () => { voices.delete(v); quiet(() => { source.disconnect(); g.disconnect(); v.out.disconnect(); }); };
    source.start(at); if (DUCK[name]) dip(...DUCK[name], at);
  }
  function dip(db, hold, at) { // a deeper or longer step back wins over the one that is running
    const to = amp(-db), now = ctx.currentTime, p = duck.gain, end = at + hold; if (now < until && to >= low && end <= until) return;
    low = now < until ? Math.min(low, to) : to; until = Math.max(end, now < until ? until : 0); const v = p.value;
    p.cancelScheduledValues(now); p.setValueAtTime(v, now); p.setValueAtTime(v, at); p.linearRampToValueAtTime(low, at + 0.06); p.setValueAtTime(low, until); p.linearRampToValueAtTime(1, until + 0.9);
  }

  // ---- music: decoded whole at 32 kHz (two thirds of the memory, nothing audible lost) and looped to the sample
  async function tune(name, signal) {
    const data = await fetched(`music/${name}.mp3`, signal); let b;
    try { const Off = globalThis.OfflineAudioContext ?? globalThis.webkitOfflineAudioContext; b = await decode(new Off(2, 1, 32000), data.slice(0)); } catch { b = await decode(ctx, data); }
    return b;
  }
  function leave(s, time = FADE) { if (!s) return; quiet(() => { glide(s.gain.gain, 0, time); s.source.stop(ctx.currentTime + time + 0.05); }); s.source.onended = () => quiet(() => { s.source.disconnect(); s.gain.disconnect(); s.source.buffer = null; }); }
  function loop(name, buffer) { // starts at the beginning of the piece, fades in
    const source = ctx.createBufferSource(), gain = ctx.createGain(), length = LOOP[name] ?? buffer.duration - 2 * PAD;
    source.buffer = buffer; source.loop = true; source.loopStart = PAD * 0.6; source.loopEnd = PAD * 0.6 + length; gain.gain.value = 0; source.connect(gain); gain.connect(duck);
    source.start(0, PAD); glide(gain.gain, 1, FADE); return { name, source, gain };
  }
  async function strain() { // the layer: comes and goes by itself, whatever piece is playing
    if (!ctx || !awake) return;
    if (!tight || level.music === 0) { leave(tense); tense = null; return; }
    if (tense || fetching) return;
    fetching = true; let b = null; try { b = await tune('tension'); } catch {} fetching = false;
    quiet(() => { if (b && tight && !tense && level.music > 0) tense = loop('tension', b); });
  }
  async function start() {
    if (!ctx || !awake) return;
    strain();
    if ((song?.name ?? null) === want) { turn++; coming = null; fetch_?.abort(); return; } // it plays already; whatever was on its way is not wanted any more
    if (want !== null && coming === want) return;
    const name = want, mine = ++turn; coming = name; fetch_?.abort(); fetch_ = new AbortController(); // a piece that nobody wants any more stops loading
    if (name === null || level.music === 0) { coming = null; leave(song); song = null; return; } // nothing is loaded while the music is off
    try {
      const buffer = await tune(name, fetch_.signal); if (mine !== turn) return;
      coming = null; leave(song); song = null;
      song = loop(name, buffer);
    } catch (e) { if (mine !== turn) return; coming = null; if (!(e instanceof TypeError)) { leave(song); song = null; } } // no such piece: silence; no connection: the old one goes on
  }

  const api = {
    get ready() { return !!ctx && ctx.state === 'running'; },
    get level() { return { ...level }; },
    set level(v) {
      quiet(() => {
        for (const k of ['fx', 'music']) { level[k] = clamp(v?.[k], 0, 1, level[k]); if (ctx) glide(k === 'fx' ? fxBus.gain : songBus.gain, loud(level[k]), 0.08); }
        if (ctx && level.music === 0 && song) { turn++; coming = null; leave(song, 0.1); song = null; strain(); } else start();
      });
    },
    wake() { // cheap enough for every touch
      quiet(() => {
        if (mute || (awake && ctx?.state === 'running')) return;
        const first = !awake; open(); awake = true; rouse(); if (first) woke = performance.now();
        if (first) { const s = ctx.createBufferSource(); s.buffer = ctx.createBuffer(1, 1, 22050); s.connect(ctx.destination); s.start(0); for (const n of ['tap', 'pick', 'draw', 'lay', 'turn']) load(n); } // the silent sample opens iOS
        if (first) setTimeout(() => quiet(start), 700); else start(); // the first touch may be the one that begins a duel: then the music of the start page is not fetched
      });
    },
    play(name, how) {
      quiet(() => {
        const { gain, rate, pan, delay } = how ?? {};
        if (!ctx || !awake || hidden() || level.fx === 0) return;
        if (ctx.state !== 'running' && performance.now() - woke > 600) return; // only the very first touch may still wait for the audio to open
        const o = { gain: clamp(gain, 0, 4, 1), rate: clamp(rate, 0.25, 4, 1), pan: clamp(pan, -1, 1, 0) }, at = ctx.currentTime + clamp(delay, 0, 30, 0), f = load(name), mine = called;
        if (f.buffer) sing(name, f.buffer, o, at);
        else f.ready.then((b) => quiet(() => { if (b && mine === called && !hidden() && ctx.currentTime - at < 0.35) sing(name, b, o, at); })); // too late is worse than not at all
      });
    },
    // Fades out every effect that sounds or is still to come: for a scene that is skipped.
    hush(time = 0.15) { quiet(() => { called++; for (const v of [...voices]) stop(v, clamp(time, 0.01, 2, 0.15)); if (ctx && until > ctx.currentTime) { until = 0; glide(duck.gain, 1, 0.6); } }); },
    // Fetches effects ahead of time, best at the start of a duel. Without names: all of them (about 1.1 MB).
    tableMix() { mix = TABLE; },
    load(names = Object.keys(mix)) { quiet(() => { if (ctx && awake) for (const n of names) load(n); }); },
    music(name) { quiet(() => { want = name ? String(name).toLowerCase() : null; start(); }); },
    // Goes with the music: same level, same steps back. Call it as often as you like.
    tension(on) { quiet(() => { tight = !!on; strain(); }); },
    get state() { return { mute, tension: !!tense, context: ctx?.state ?? null, voices: voices.size, music: song?.name ?? null, want, duck: duck?.gain.value ?? 1, loaded: [...files].filter(([, f]) => f.buffer).map(([n]) => n) }; }, // for tests
    get tap() { return ctx ? { ctx, fxBus, songBus } : null; }, // for tests
  };
  quiet(() => document.addEventListener('visibilitychange', () => quiet(rouse)));
  quiet(() => addEventListener('pageshow', () => quiet(rouse)));
  return api;
}
export const sound = createSound();

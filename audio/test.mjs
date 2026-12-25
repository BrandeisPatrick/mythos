// Tries game/sound.js in the browser, by numbers: an analyser listens where the ear would.
//   node audio/test.mjs [seconds of music, default 20]
import { serve, browser } from '../tools/sheet.mjs';

const long = +(process.argv[2] ?? 20), s = await serve(), b = await browser(), errs = [];
const need = (ok, say) => { console.log(ok ? 'ok  ' : 'BAD ', say); if (!ok) process.exitCode = 1; };
const open = async (query) => {
  const p = await b.newPage(); p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`${s.url}/game/seals.js`); // any page of this address; the module is tried without the game
  await p.route('**/blank.html*', (r) => r.fulfill({ contentType: 'text/html', body: `<base href="${s.url}/"><button>x</button>` })); await p.goto(`${s.url}/blank.html${query}`);
  await p.evaluate(async () => {
    window.sound = (await import('/game/sound.js')).sound; window.rest = (ms) => new Promise((ok) => setTimeout(ok, ms));
    window.ear = (node = sound.tap.fxBus) => { const a = sound.tap.ctx.createAnalyser(); a.fftSize = 2048; node.connect(a); const x = new Float32Array(2048); return () => { a.getFloatTimeDomainData(x); return Math.sqrt(x.reduce((q, v) => q + v * v, 0) / 2048); }; };
    document.querySelector('button').onclick = () => sound.wake();
  }); return p;
};
try {
  { const p = await open(''); await p.click('button'); need(await p.evaluate(() => { sound.play('tap'); sound.music('Dragon'); sound.level = { fx: 1 }; return sound.state.mute && sound.state.context === null; }), 'silent in automated tests'); await p.close(); }
  const p = await open('?sound'), look = (f, x) => p.evaluate(f, x);
  need(await look(() => { sound.play('tap'); sound.music('home'); return sound.state.context === null && sound.state.want === 'home'; }), 'before the first touch: silent, no error, the music is remembered');
  await p.click('button'); await p.waitForFunction(() => sound.ready && sound.state.music === 'home', null, { timeout: 15000 }); need(true, 'after the touch: running, the remembered music plays');
  await look(async () => { window.hear = ear(); sound.load(); }); await p.waitForFunction(() => sound.state.loaded.length === 55, null, { timeout: 15000 }); need(true, '55 effects loaded');
  need(await look(async () => { sound.play('hit_heavy'); await rest(120); return hear() > 0.02; }), 'an effect is heard');
  need(await look(async () => { for (let i = 0; i < 300; i++) { sound.play(sound.state.loaded[i % 55], { rate: 1 + i / 1000, pan: Math.sin(i), delay: (i % 7) * 0.05 }); } const n = sound.state.voices; return n <= 24 && n > 15 ? n : false; }), '300 calls at once: at most 24 voices');
  need(await look(async () => { let most = 0; for (let i = 0; i < 80; i++) { sound.play('tap'); sound.play('hit_light'); await rest(12); most = Math.max(most, sound.state.voices); } return most <= 24; }), 'fast taps');
  need(await look(async () => { await rest(4500); return sound.state.voices === 0; }), 'all voices are given back');
  need(await look(async () => { for (const a of [['nothing'], [null], [undefined, null && 0], ['tap', { gain: NaN, rate: 'x', pan: 9, delay: -3 }], ['tap', { gain: Infinity }], [{}]]) sound.play(...a); sound.level = null; sound.level = { fx: 'a', music: -3 }; const l = sound.level; sound.level = { music: 0.5, fx: 0.8 }; await rest(300); return l.fx === 0.8 && l.music === 0; }), 'nonsense does no harm');
  await p.waitForFunction(() => sound.state.music === 'home');
  need(await look(async () => { sound.play('summon_ace'); await rest(500); const d = sound.state.duck; await rest(3500); return d < 0.55 && sound.state.duck > 0.98; }), 'the music steps back under an ace and returns');
  need(await look(async () => { sound.play('summon_ace'); sound.play('hit_heavy', { delay: 0.6 }); await rest(500); const d = sound.state.duck; sound.hush(); await rest(900); return d < 0.6 && sound.state.voices === 0 && sound.state.duck > 0.98 && hear() < 0.001; }), 'a skipped scene falls silent, also what was still to come');
  need(await look(async () => { sound.music('Dragon'); sound.music('Fish'); sound.music('Myth'); await rest(60); sound.music('home'); await rest(4000); return sound.state.music === 'home'; }), 'a change of mind while loading');
  need(await look(async () => { sound.music('Racer'); await rest(1500); return sound.state.music === null; }), 'a deck without music: silence');
  need(await look(async () => { sound.level = { music: 0 }; sound.music('Garden'); await rest(500); const off = sound.state.music; sound.level = { music: 0.5 }; await rest(4000); return off === null && sound.state.music === 'garden'; }), 'music off loads nothing, on again brings it back');
  const r = await look(async (long) => { // the piece runs; nothing may drop out
    const e = ear(sound.tap.songBus), l = []; await rest(1500); const t0 = sound.tap.ctx.currentTime, w0 = performance.now(); while (performance.now() - w0 < long * 1000) { l.push(e()); await rest(50); }
    return { least: Math.min(...l), mean: l.reduce((a, x) => a + x, 0) / l.length, drift: (sound.tap.ctx.currentTime - t0) - (performance.now() - w0) / 1000 };
  }, long); need(r.least > r.mean * 0.02 && Math.abs(r.drift) < 0.3, `${long} s of music without a hole: ${JSON.stringify(r)}`);
  need(await look(async () => { // the seam itself, played offline from the decoded file with the loop points of the module
    const text = await (await fetch('/game/sound.js')).text(), LOOP = Function(`return ${text.match(/const LOOP = (\{[^}]*\})/)[1]}`)(), bad = [];
    for (const [n, len] of Object.entries(LOOP)) {
      const d = await (await fetch(`/assets/sound/music/${n}.mp3`)).arrayBuffer(), buf = await new OfflineAudioContext(2, 1, 32000).decodeAudioData(d), o = new OfflineAudioContext(1, 32000 * 2, 32000), q = o.createBufferSource(); q.buffer = buf; q.loop = true; q.loopStart = 0.3; q.loopEnd = 0.3 + len; q.connect(o.destination); q.start(0, len - 0.7);
      const x = (await o.startRendering()).getChannelData(0); let normal = 0, seam = 0, err = 0, pow = 0; for (let i = 2; i < x.length; i++) { const v = Math.abs(x[i] - 2 * x[i - 1] + x[i - 2]); if (Math.abs(i - 32000) < 8) seam = Math.max(seam, v); else normal = Math.max(normal, v); } // a click is a sudden bend
      const y = buf.getChannelData(0), a = Math.round(0.3 * 32000), c = Math.round((0.3 + len) * 32000); for (let i = 0; i < 6000; i++) { err += (y[a + i] - y[c + i]) ** 2; pow += y[a + i] ** 2; } // the file repeats itself there
      if (seam > normal || err > pow * 0.05 || buf.duration < len + 0.95) bad.push([n, seam / normal, err / pow, buf.duration - len]);
    }
    window.bad = bad; return Object.keys(LOOP).length === 15 && !bad.length;
  }), 'fifteen seams without a click ' + JSON.stringify(await look(() => window.bad)));
  const t = await look(async () => {
    const till = async (f) => { for (let i = 0; i < 160; i++) { if (f()) return true; await rest(50); } return false; }, st = () => sound.state, r = {};
    sound.tension(true); sound.tension(true); r.comes = await till(() => st().tension); sound.music('Fish'); r.stays = await till(() => st().music === 'fish') && st().tension;
    sound.level = { music: 0 }; r.muted = !st().tension && st().music === null; sound.level = { music: 0.5 }; r.returns = await till(() => st().tension && st().music === 'fish');
    sound.tension(false); r.goes = !st().tension && st().music === 'fish'; sound.tension(true); sound.tension(false); await rest(1500); r.undecided = !st().tension; return r;
  }); need(Object.values(t).every(Boolean), `the tension layer ${JSON.stringify(t)}`);
  need(await look(async () => { sound.music(null); await rest(1800); return sound.state.music === null; }), 'null fades out');
  need(await look(async () => { sound.music('Candy'); Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); await rest(400); const a = sound.state.context; delete document.visibilityState; document.dispatchEvent(new Event('visibilitychange')); await rest(600); return a === 'suspended' && sound.state.context === 'running'; }), 'sleeps while the page is hidden');
  need(!errs.length, `no errors ${errs.join(' ')}`);
} finally { await b.close(); s.close(); }

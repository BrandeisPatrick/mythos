// A short test for a real phone: ?phonetest in the address. index.html loads this file only then; nobody else ever sees it.
// First the fullest table, then duels that play themselves, then the same table again: the difference is what the heat has cost. Nothing is sent anywhere; the
// result is a card with a line to copy. How to read it: docs/PERFORMANCE.md. &quick=1: the same in seconds, for tools/phonetest.mjs.
// What the game keeps on the device (duel, tier, wins, favourites) stays as it is: while the test runs the game writes into a box of the test's own.
import { plan, STEPS, LAST, TIERS } from './tier.js';

// ------------------------------------------------------------ sums, without a browser (phonetest.test.js)
export const STAGES = ['table', 'duels', 'again'];
export const LONG = { table: 45, duels: 570, again: 45 }, BRIEF = { table: 6, duels: 8, again: 6 }; // seconds of each part
// A box for what was measured: how many pictures took how many milliseconds, and how many seconds had how many pictures. cap: the most the game wanted of them.
export const box = () => ({ ms: {}, sec: {}, cap: 0, step: null });
export function add(b, ms, cap, step) {
  const k = Math.max(1, Math.round(ms)); b.ms[k] = (b.ms[k] ?? 0) + 1; b.cap = Math.max(b.cap, cap); b.step = step;
}
export const second = (b, n, ms) => { const k = Math.round(n * 1000 / ms); b.sec[k] = (b.sec[k] ?? 0) + 1; };
const sum = (h) => Object.values(h).reduce((a, n) => a + n, 0);
// The value below which this share of the counted lies.
export function part(h, share) { const all = sum(h), l = Object.keys(h).map(Number).sort((a, b) => a - b); let n = 0; for (const k of l) { n += h[k]; if (n >= all * share) return k; } return null; }
export function join(l) { const o = box(); for (const b of l) if (b) { for (const w of ['ms', 'sec']) for (const [k, n] of Object.entries(b[w])) o[w][k] = (o[w][k] ?? 0) + n; o.cap = Math.max(o.cap, b.cap); o.step = b.step ?? o.step; } return o; }
// fps: the middle one of all seconds. low: the speed of the slowest twentieth of the pictures. worst: the longest wait for one, in milliseconds.
export function tell(b) {
  if (!b || !sum(b.sec)) return null; const top = (x) => Math.min(b.cap, Math.round(x));
  return { fps: top(part(b.sec, 0.5)), low: top(1000 / part(b.ms, 0.95)), worst: Math.max(...Object.keys(b.ms).map(Number)), cap: b.cap, step: b.step };
}
// Start and end. The two full tables are the same work, so they are compared; whoever stops before the second one gets the first and the last two minutes of the duels.
export function compare(s) {
  const a = tell(s.box.table), b = tell(s.box.again); if (a && b) return { what: 'table', from: a, to: b };
  const l = s.minutes ?? []; if (l.length > 1) { const k = Math.min(2, l.length >> 1), from = tell(join(l.slice(0, k))), to = tell(join(l.slice(-k))); if (from && to) return { what: 'duels', from, to }; }
  const one = a ?? tell(join(l)); return { what: a ? 'table' : 'duels', from: one, to: null };
}
const clean = (x) => String(x ?? '?').replace(/[|\s]+/g, ' ').trim().slice(0, 90) || '?';
// Everything in one line. A= the first full table, B= the second: middle/slowest twentieth/longest wait/cap, then tier.step. M= the same middle for every minute of the duels.
export function line(s) {
  const one = (b) => { const t = tell(b); return t ? `${t.fps}/${t.low}/${t.worst}ms/cap${t.cap}@${t.step}` : '-'; }, i = s.info ?? {};
  return ['PT1', clean(i.game), clean(i.phone), clean(i.browser), clean(i.screen), `${i.hz ?? '?'}Hz`, `gpu=${clean(i.gpu)}`, `power=${i.power ?? '?'}`, `A=${one(s.box.table)}`, `D=${one(join(s.minutes ?? []))}`, `B=${one(s.box.again)}`,
    `M=${(s.minutes ?? []).map((b) => { const t = tell(b); return t ? `${t.fps}@${t.step}` : '-'; }).join(',') || '-'}`, `min=${(minutes(s)).toFixed(1)}`, `duels=${s.duels}`, `reloads=${s.reloads}`, `crashes=${s.crashes}`, `lost=${s.lost}`, `errors=${s.errors}`, `stuck=${s.stuck}`, `away=${s.away}`, `awake=${s.awake ? 'yes' : 'no'}`, ...(s.quick ? ['quick'] : []), ...(s.fixed ? ['fixed'] : []), ...(s.early ? ['early'] : []), `heat=${s.heat ?? '?'}`].join('|');
}
export const minutes = (s) => STAGES.reduce((n, k) => n + (s.time[k] ?? 0), 0) / 60;
export const fresh = (o = {}) => ({ v: 1, stage: 'table', time: { table: 0, duels: 0, again: 0 }, box: {}, minutes: [], next: 0, duels: 0, reloads: 0, crashes: 0, lost: 0, errors: 0, stuck: 0, away: 0, fights: 0, awake: false, left: '', beat: 0, ...o });
// The page is here again in the middle of a test. Whoever goes on purpose says so first (left); a page that was taken away could not.
// tries: how often in a row it came back without having got any further; the third time that is the result.
export function resume(s, now) { if (s?.v !== 1 || !STAGES.includes(s.stage) || now - s.beat > 30 * 60e3) return null; const far = Math.round(minutes(s) * 60), tries = far > (s.far ?? -1) ? 1 : (s.tries ?? 0) + 1; return { ...s, far, tries, ...(tries > 3 ? { stage: 'done', early: true } : {}), reloads: s.reloads + 1, crashes: s.crashes + (s.left ? 0 : 1), left: '', beat: now }; }
// A shelf that looks like localStorage and keeps everything under one key of the real one.
export function shelf(real, key) {
  let all = {}; try { all = JSON.parse(real.getItem(key)) ?? {}; } catch {} const m = new Map(Object.entries(all)), put = () => { try { if (m.size) real.setItem(key, JSON.stringify(Object.fromEntries(m))); else real.removeItem(key); } catch {} };
  const say = { getItem: (k) => m.get(String(k)) ?? null, setItem(k, v) { m.set(String(k), String(v)); put(); }, removeItem(k) { m.delete(String(k)); put(); }, clear() { m.clear(); put(); }, key: (i) => [...m.keys()][i] ?? null };
  return new Proxy(say, { get: (t, k) => (k === 'length' ? m.size : Object.hasOwn(t, k) ? t[k] : m.get(k)), set(t, k, v) { t.setItem(k, v); return true; }, deleteProperty(t, k) { t.removeItem(k); return true; }, has: (t, k) => k in t || m.has(k), ownKeys: () => [...m.keys()], getOwnPropertyDescriptor: (t, k) => (m.has(k) ? { value: m.get(k), writable: true, enumerable: true, configurable: true } : undefined) });
}

// ------------------------------------------------------------ in the browser
const KEY = 'phonetest', BOX = 'phonetest-box', FULL = [['Dragon', 'Hero'], [['cindermaw', 'ashkarion', 'glacendra', 'frostvane', 'rimelda'], ['aurorin', 'lancerin', 'cinderin', 'murarin', 'galerin']]]; // of all pairs tried the one with the most triangles and drawings
const DUELS = [['Dragon', 'Fish'], ['Garden', 'Kitchen'], ['Topology', 'Trooper'], ['Hero', 'Undead']]; // always the same ones with the same cards, so that two phones can be compared
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), seen = () => document.visibilityState === 'visible';

export async function run() {
  const ask = new URLSearchParams(location.search), quick = ask.has('quick'), goal = quick ? BRIEF : LONG, ui = page(); let local, tab, s = null; try { local = localStorage; tab = sessionStorage; } catch { await ui.sorry(); }
  try { s = JSON.parse(local.getItem(KEY)); } catch {} const save = () => { try { local.setItem(KEY, JSON.stringify(s)); } catch {} };
  const idle = setInterval(() => window.load?.watch(() => 0), 4000); window.load?.watch(() => 0); // while somebody reads, nothing is being loaded and nothing is stuck
  const empty = () => { try { local.removeItem(BOX); tab.removeItem(BOX); } catch {} };
  if (s?.stage === 'done') { empty(); await result(s, save, ui, () => { local.removeItem(KEY); location.reload(); }); }
  if (location.hash) history.replaceState(null, '', location.pathname + location.search); // no invitation of a friend in here
  const back = resume(s, Date.now()); let lock = null;
  if (back) { s = back; if (s.stage === 'done') { save(); location.reload(); await new Promise(() => {}); } } else {
    empty(); const { hz, held } = await ui.start(quick); lock = held;
    s = fresh({ quick, fixed: /^(weak|middle|strong)$/.test(ask.get('tier')), info: { hz, ...await about() }, beat: Date.now() });
  }
  // From here on the game keeps nothing where the player's own things lie. Sound and music are as he likes them.
  const mine = shelf(local, BOX), here = shelf(tab, BOX); mine['mythos-upright'] = 1; for (const k of ['mythos-fx', 'mythos-music']) { const v = local.getItem(k); if (v !== null) mine[k] = v; }
  try { const m = JSON.parse(mine['mythos-tier']), [was, step] = s.last.split('.'); if (TIERS.indexOf(m.tier) > TIERS.indexOf(was)) mine['mythos-tier'] = JSON.stringify({ ...m, tier: was, high: was, step: +step }); } catch {} // the game may try more at its next visit; within one test the work stays the same
  for (const [k, v] of [['localStorage', mine], ['sessionStorage', here]]) try { Object.defineProperty(window, k, { configurable: true, get: () => v }); } catch {}
  if (localStorage !== mine || sessionStorage !== here) { await ui.sorry(); } // then rather no test than a lost duel
  save(); clearInterval(idle); window.load?.watch(() => 0); conduct(s, goal, save, ui, lock);
}

// Who this phone is, as far as the browser tells.
async function about() {
  const u = navigator.userAgent, d = navigator.userAgentData, h = await d?.getHighEntropyValues?.(['model', 'platformVersion', 'fullVersionList']).catch(() => null), m = (r) => u.match(r)?.slice(1).join(' ').replace(/_/g, '.');
  const pad = !d && /Macintosh/.test(u) && navigator.maxTouchPoints > 1; // an iPad calls itself a Mac
  const phone = pad ? 'iPad' : (h?.model && `${h.model} ${d.platform} ${h.platformVersion}`) || m(/(iPhone|iPad)[^)]*? OS ([\d_]+)/) || m(/(Android [\d.]+; [^;)]+)/) || m(/\(([^;)]+)/), brand = h?.fullVersionList?.find((x) => !/not.?a.?brand|chromium/i.test(x.brand));
  const when = new Date(document.lastModified); // when the website was put there
  return { phone, browser: brand ? `${brand.brand} ${brand.version}` : ['CriOS', 'FxiOS', 'EdgiOS', 'SamsungBrowser', 'Firefox', 'Chrome'].map((n) => m(new RegExp(`(${n})/([\\d.]+)`))).find(Boolean) || (m(/Version\/([\d.]+)/) ? `Safari ${m(/Version\/([\d.]+)/)}` : '?'), screen: `${innerWidth}x${innerHeight} of ${screen.width}x${screen.height}@${devicePixelRatio}`, made: Date.now() - when > 60e3 ? when.toISOString().slice(0, 16) : '' };
}

function conduct(s, goal, save, ui, held) {
  let net = null; import('./net.js').then((x) => { net = x; }, () => {}); // its number names the rules and the cards of this version
  let live = false, over = false, w = null, g = null, last = 0, mark = performance.now(), count = 0, span = 0, drawn = -1, gone = 0, saved = 0; // live: what is seen now counts
  const view = document.getElementById('view'), left = () => STAGES.reduce((n, k) => n + Math.max(0, goal[k] - s.time[k]), 0), full = () => s.time[s.stage] >= goal[s.stage];
  // ---- the screen stays on, where the browser allows it. Some give it only within a touch.
  let lock = null; const stay = async (first) => { if (lock || !seen()) return; try { const l = await (first ?? navigator.wakeLock.request('screen')); if (!l || l.released) return; lock = l; s.awake = true; l.addEventListener('release', () => { if (lock === l) lock = null; }); } catch {} }; stay(held);
  ui.shield.addEventListener('click', () => stay());
  addEventListener('error', () => { s.errors++; }); addEventListener('unhandledrejection', () => { s.errors++; });
  view.addEventListener('webglcontextlost', () => { if (over) return; if (seen()) s.lost++; gone = performance.now(); save(); }); view.addEventListener('webglcontextrestored', () => { gone = 0; });
  document.addEventListener('visibilitychange', () => { last = 0; if (over) return; if (seen()) { if (s.left === 'hidden') s.away++; s.left = ''; if (gone) gone = performance.now(); stay(); } else s.left = 'hidden'; save(); });
  addEventListener('pagehide', () => { if (over) return; s.left = 'gone'; save(); }); addEventListener('pageshow', () => { s.left = ''; });
  // ---- every picture that is really drawn, while something moves. At rest the game draws half as many on purpose: that says nothing.
  const bucket = () => (s.stage === 'duels' ? (s.minutes[Math.floor(s.time.duels / 60)] ??= box()) : (s.box[s.stage] ??= box())), cut = () => { last = count = span = 0; };
  const look = (t) => {
    if (over) return; requestAnimationFrame(look); if (!w || !live || !seen() || w.resting || w.bare || (s.stage === 'duels' && !playing())) return cut(); if (w.draws === drawn) return; drawn = w.draws;
    const ms = t - last, was = last; last = t; if (!was) return; const cap = Math.min(plan(w.tier, true).fps, STEPS[w.spare].fps), b = bucket(); s.last = `${w.tier}.${w.spare}`; add(b, ms, cap, s.last); count++; span += ms; if (span >= 1000) { second(b, count, span); count = span = 0; }
  }; requestAnimationFrame(look);
  const playing = () => !!g?.d && !document.body.classList.contains('choosing') && document.getElementById('meet').hidden && document.getElementById('over').hidden;
  // ---- the clock counts only what is seen
  const end = (early) => { if (over) return; over = true; s.early = early; s.stage = 'done'; s.left = ''; try { const gl = view.getContext('webgl2'); s.info.gpu = gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER); s.info.power = JSON.parse(localStorage['mythos-tier'] ?? '{}').power; } catch {} s.info.game = `${net?.VERSION ?? '?'} ${s.info.made}`; localStorage.clear(); save(); lock?.release().catch(() => {}); location.reload(); }; // the card is shown by a page without the game: silent, and the phone can cool down
  ui.stop.onclick = () => end(true);
  setInterval(() => {
    if (over) return; const now = performance.now(), dt = Math.min(1, (now - mark) / 1000); mark = now; if (!seen()) return; if (live && !gone) s.time[s.stage] += dt; s.beat = Date.now(); s.left = '';
    if (gone && now - gone > 15000) { gone = 0; s.left = 'self'; save(); location.reload(); return; } // the graphics card does not come back by itself
    ui.say(s.stage, left(), !!lock || !live); if (now - saved > 2000) { saved = now; save(); }
  }, 250);
  // ---- the parts, one after the other
  (async () => {
    ui.cover('Loading'); const { think, reply } = await import('./rules.js'); while (!window.game || document.body.classList.contains('loading')) { if (window.game?.d) window.game.d.minds = [reply, reply]; await wait(100); } g = window.game; w = g.world; let failed = 0;
    while (!over) { try { if (s.stage === 'duels') await duels(think, reply); else await table(); } catch { s.errors++; live = false; s.running = false; if (++failed > 3) return end(true); await wait(1000); continue; } if (over) return; live = false; cut(); if (s.stage === 'again') return end(false); s.stage = STAGES[STAGES.indexOf(s.stage) + 1]; save(); }
  })();
  // The fullest table: five great ones against five. They breathe, then one after the other strikes. The rules are not asked, so nobody falls.
  async function table() {
    ui.cover('Full table'); const [names, rows] = FULL; let seed = 3; do g.begin(...names, seed++); while (g.d.player !== g.me && seed < 40);
    const d = g.d; rows.forEach((l, p) => l.forEach((slug, i) => { d.side[p].field[[2, 1, 3, 0, 4][i]] = { id: 9000 + p * 10 + i, slug, pos: i === 4 ? 'def' : 'atk', hidden: false, attacked: false, turned: false, plus: 0 }; })); g.draw();
    const all = () => w.field.flat().filter(Boolean); await Promise.race([(async () => { await Promise.all(all().map((x) => x.body)); while (w.bare) await wait(100); })(), wait(90000)]); await wait(1500); s.full = all().filter((x) => x.m).length;
    ui.cover(''); live = true; const busy = setInterval(() => dispatchEvent(new Event('wheel')), 1000); // as if a finger lay on the screen: otherwise the game would soon draw only half as many pictures
    try { for (let i = 0; !over && !full(); i++) {
      for (const to = performance.now() + (s.quick ? 500 : 4000); performance.now() < to && !full();) await wait(100); if (over || full()) break;
      const from = i % 2, z = [2, 1, 3, 0, 4][(i >> 1) % 5]; s.fights++; await Promise.race([w.fight([from, z], [1 - from, 2], { fall: [], close: true, harm: 1200 }).catch(() => {}), wait(12000)]);
    }
    
    } finally { clearInterval(busy); }
  }
  // The computer plays both sides, at the speed of the game and with a moment to think. A duel that stands still for a minute is given up and counted.
  async function duels(think, reply) {
    let moved = performance.now(), state = '', ended = 0; ui.cover('');
    if (!s.running || document.body.classList.contains('choosing')) next(); // after a reload the game itself goes on with the duel it had kept
    function next() { const [a, b] = DUELS[s.next % DUELS.length]; g.begin(a, b, 100 + s.next, 0, true); s.next++; s.running = true; moved = performance.now(); ended = 0; save(); }
    while (!over && !full()) {
      await wait(200); live = playing(); const d = g.d, now = performance.now(); if (!seen() || gone) { moved = now; continue; }
      if (document.body.classList.contains('choosing')) { next(); continue; }
      if (d.winner !== null) { ended ||= now; if (now - ended > 6000) { s.duels++; next(); } continue; }
      document.querySelector('#meet:not([hidden]) #ready.on')?.click(); /* the match-up waits for a touch */ d.minds = [reply, reply]; const is = `${d.turn} ${d.player} ${g.log.rows.length} ${g.busy} ${live}`; if (is !== state) { state = is; moved = now; } if (now - moved > 60000) { s.stuck++; next(); continue; }
      if (g.busy || d.player !== g.me || !live) continue; await wait(900); if (over || full() || g.busy || g.d !== d || d.winner !== null || d.player !== g.me) continue;
      const move = think(d) ?? (() => d.finish()); d.do = () => { delete d.do; return move(); }; await Promise.race([g.act({}).catch(() => { s.errors++; }), wait(60000)]); // the table asks the duel for the move, and gets the one the computer has thought of
    }
    s.running = false;
  }
}

// ------------------------------------------------------------ what is seen of it: one screen before, a quiet line while it runs, one card at the end
const CSS = `#pt{position:fixed;inset:0;z-index:99;color:#fff;font:500 16px/1.3 Asap,system-ui,sans-serif;user-select:none;-webkit-user-select:none;touch-action:manipulation}#pt.top{z-index:101}#pt [hidden]{display:none!important}
#pt .sheet_{position:absolute;inset:0;overflow:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y;background:linear-gradient(rgb(6 8 21/.62),rgb(6 8 21/.86)),#0b1022 url(assets/scenes/topology.webp) center/cover;padding:max(16px,env(safe-area-inset-top)) max(24px,env(safe-area-inset-right)) max(16px,env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left));display:flex}
#pt .in{margin:auto;width:min(100%,760px)}#pt h2{font:800 34px/1 "Alegreya SC",Alegreya,serif;margin:0}#pt p{margin:0}
#pt button{min-height:48px;padding:0 20px;border-radius:13px;font:700 17px/1.1 Asap,system-ui,sans-serif;color:#fff;background:rgb(44 54 98/.92);box-shadow:inset 0 0 0 1px rgb(255 255 255/.26)}#pt button.go{color:#141a30;background:#fff}#pt button[aria-pressed=true]{color:#141a30;background:#fff}#pt button:active{scale:.96}
#pt .ways_{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:18px 0}#pt .ways_ div,#pt .pane_{border-radius:14px;padding:12px 14px;background:rgb(17 21 42/.8);box-shadow:inset 0 0 0 1px rgb(255 255 255/.2)}#pt .ways_ b{display:block;font-size:19px}#pt .ways_ span,#pt .dim{color:#c9d0ea;font-size:15px}
#pt .foot_{display:flex;align-items:center;gap:18px}#pt .foot_ .go{flex:none;min-width:170px;font-size:20px}#pt .turn{display:none;font-weight:700;color:#ffd977}#pt .warn{color:#ffd977;font-weight:700}
#pt .bar_{position:absolute;left:50%;top:max(6px,env(safe-area-inset-top));translate:-50% 0;display:flex;align-items:center;gap:4px;padding-left:14px;border-radius:13px;white-space:nowrap;font-size:14px;background:rgb(17 21 42/.72)}#pt .bar_ button{min-height:44px;padding:0 14px;font-size:14px;background:none;box-shadow:none;text-decoration:underline}
#pt .cover_{position:absolute;inset:0;display:grid;place-items:center;background:#060815;font:800 30px/1 "Alegreya SC",Alegreya,serif}
#pt .two{display:grid;grid-template-columns:1.05fr 1fr;gap:12px}#pt .big_{display:flex;align-items:baseline;gap:12px;font:800 58px/1 "Alegreya SC",Alegreya,serif;font-variant-numeric:lining-nums}#pt .big_ i{font:700 38px/1 Asap;opacity:.8}#pt dl{display:grid;grid-template-columns:auto 1fr;gap:3px 12px;margin:10px 0 0;font-size:15px}#pt dt{color:#c9d0ea}#pt dd{margin:0;font-weight:700}
#pt .heat{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0 14px}#pt .heat button{padding:0 6px}#pt code{display:block;margin:0 0 10px;padding:8px 10px;max-height:76px;overflow:auto;border-radius:10px;background:rgb(5 7 20/.7);font:12px/1.35 ui-monospace,Menlo,monospace;overflow-wrap:anywhere;user-select:text;-webkit-user-select:text}#pt .keys{display:flex;gap:8px}#pt .keys .go{flex:1}
@media(orientation:portrait){#pt .turn{display:block}#pt .ways_,#pt .two{grid-template-columns:1fr}#pt .foot_{flex-wrap:wrap}#pt .foot_ .go{width:100%}#pt .bar_{top:max(58px,calc(env(safe-area-inset-top) + 52px))}}@media(max-height:360px){#pt .ways_{margin:12px 0}#pt h2{font-size:28px}}`;
const NAMES = { table: 'Full table', duels: 'Duels', again: 'Full table' };
const make = (tag, cls = '', text = '') => { const e = document.createElement(tag); if (cls) e.className = cls; e.textContent = text; return e; };
function page() {
  const css = make('style', '', CSS), e = make('div', 'top'); e.id = 'pt'; document.head.append(css); document.body.append(e);
  const shield = make('div'), bar = make('div', 'bar_'), text = make('span'), stop = make('button', '', 'Stop'), cover = make('div', 'cover_'); shield.style.cssText = 'position:absolute;inset:0'; bar.append(text, stop); bar.setAttribute('role', 'status');
  for (const k of ['pointerdown', 'pointermove', 'pointerup', 'click', 'touchstart', 'touchend']) shield.addEventListener(k, (x) => x.stopPropagation(), { passive: true }); // the table is only watched
  const sheet = (...l) => { const a = make('div', 'sheet_'), b = make('div', 'in'); b.append(...l); a.append(b); e.replaceChildren(a); e.className = 'top'; return b; };
  return {
    sheet, shield, stop,
    start: (quick) => new Promise((ok) => {
      const ways = make('div', 'ways_'); for (const [a, b] of [['1 · Full table', '1 minute'], ['2 · Duels', '10 minutes, by themselves'], ['3 · Full table', '1 minute']]) { const x = make('div'); x.append(make('b', '', a), make('span', '', b)); ways.append(x); }
      const foot = make('div', 'foot_'), go = make('button', 'go', 'Start'), side = make('div'), warn = make('p', 'warn'); warn.hidden = true; side.append(make('p', '', 'No charger. Leave the phone lying, do not tap.'), make('p', 'dim', 'Your own duel and wins stay as they are. Nothing is sent.'), warn); foot.append(go, side);
      sheet(make('h2', '', 'Phone test'), make('p', 'dim', quick ? 'A quick run' : 'About 12 minutes'), make('p', 'turn', 'Turn the phone sideways first.'), ways, foot);
      let hz = 0; const gaps = []; let was = 0; const beat = (t) => { if (hz < 0) return; if (was) gaps.push(t - was); was = t; if (gaps.length > 40) gaps.shift(); if (gaps.length > 9) { { const l = [...gaps].sort((a, b) => a - b).slice(gaps.length >> 2, -(gaps.length >> 2)); hz = Math.round(1000 * l.length / l.reduce((a, x) => a + x, 0)); } warn.hidden = hz > 34; if (!warn.hidden) warn.textContent = `This screen only does ${hz} pictures a second. Is Low Power Mode on?`; } requestAnimationFrame(beat); }; requestAnimationFrame(beat);
      go.onclick = () => { const x = hz || null; hz = -1; let held; try { held = navigator.wakeLock?.request('screen'); held?.catch(() => {}); } catch {} /* asked within the touch: some browsers give it only then */ e.className = ''; cover.textContent = 'Loading'; e.replaceChildren(shield, cover); ok({ hz: x, held }); };
    }),
    cover(t) { e.className = ''; cover.textContent = t; cover.hidden = !t; e.replaceChildren(shield, cover, bar); },
    say(stage, left, awake) { const n = Math.ceil(left / 60); text.textContent = `${NAMES[stage]} · ${left < 60 ? `${Math.ceil(left)} s` : `${n} min`} left${awake ? '' : ' · tap to keep the screen on'}`; },
    sorry: () => { sheet(make('h2', '', 'Not in this browser'), make('p', '', 'The test could not keep your own duel apart. Nothing was changed.')); return new Promise(() => {}); },
  };
}
// Never comes back: this page does not load the game.
function result(s, save, ui, anew) {
  const c = compare(s), left = make('div', 'pane_'), right = make('div', 'pane_'), two = make('div', 'two'), code = make('code'), big = make('div', 'big_'), dl = make('dl'), row = (a, b) => dl.append(make('dt', '', a), make('dd', '', b)), end = c.to ?? c.from;
  big.append(make('span', '', c.from ? String(c.from.fps) : '–')); if (c.to) big.append(make('i', '', '→'), make('span', '', String(c.to.fps)));
  left.append(big, make('p', 'dim', !c.from ? 'Stopped before anything was measured' : `pictures a second, ${c.what === 'table' ? 'full table' : 'in duels'}${c.to ? ', start → end' : ''} (at most ${end.cap})`), dl);
  const pair = (k, u = '') => (c.to ? `${c.from[k]}${u} → ${c.to[k]}${u}` : `${c.from[k]}${u}`), look = (x) => { const [t, n] = x.step.split('.'); return `${t} ${n}/${LAST}`; };
  if (c.from) { row('Slow moments', pair('low')); row('Longest wait', pair('worst', ' ms')); row('Graphics', c.to && c.to.step !== c.from.step ? `${look(c.from)} → ${look(c.to)}` : look(end)); }
  row('Reloads', `${s.reloads}`); row('Graphics lost', `${s.lost}`); row('Time', `${minutes(s).toFixed(1)} min, ${s.duels} duels`); row('Phone', `${s.info.phone ?? '?'}`); row('Screen', `${s.info.screen}`); row('Browser', s.info.browser); row('Game', s.info.game ?? '?');
  const heat = make('div', 'heat'), copy = make('button', 'go', 'Copy'), again = make('button', '', 'Again'), play = make('button', '', 'Play'), keys = make('div', 'keys'), show = () => { code.textContent = line(s); for (const b of heat.children) b.setAttribute('aria-pressed', b.textContent.toLowerCase() === s.heat); };
  for (const x of ['Cool', 'Warm', 'Hot']) { const b = make('button', '', x); b.onclick = () => { s.heat = x.toLowerCase(); save(); show(); }; heat.append(b); }
  copy.onclick = async () => { let ok = false; try { await navigator.clipboard.writeText(line(s)); ok = true; } catch { const r = document.createRange(); r.selectNodeContents(code); const q = getSelection(); q.removeAllRanges(); q.addRange(r); try { ok = document.execCommand('copy'); } catch {} } copy.textContent = ok ? 'Copied' : 'Hold the line to copy'; setTimeout(() => { copy.textContent = 'Copy'; }, 2500); };
  again.onclick = anew; play.onclick = () => location.assign(location.pathname); keys.append(copy, again, play); right.append(make('b', '', 'Is the phone cool, warm or hot?'), heat, code, keys); two.append(left, right); show(); ui.sheet(two); return new Promise(() => {});
}

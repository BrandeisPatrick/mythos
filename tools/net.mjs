// Checks online play (game/net.js) with two pages of a headless browser.
//   node tools/net.mjs            two tabs, no internet: handshake, order, broken lines, bad messages, full room
//   node tools/net.mjs online     the real way: PeerJS, its public broker and a direct connection
import { serve, browser } from './sheet.mjs';

const online = process.argv[2] === 'online', s = await serve(), errs = [];
const need = (ok, why) => { if (!ok) throw new Error(why); console.log('ok  ', why); };
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
let b;
if (online) {
  const { createRequire } = await import('node:module'), { execSync } = await import('node:child_process'), req = createRequire(import.meta.url);
  const pw = (() => { try { return req('playwright'); } catch { return req(`${execSync('npm root -g').toString().trim()}/playwright`); } })();
  const server = process.env.HTTPS_PROXY ?? process.env.https_proxy;
  b = await pw.chromium.launch({ proxy: server ? { server, bypass: '127.0.0.1,localhost' } : undefined, args: ['--disable-features=WebRtcHideLocalIpsWithMdns'] });
} else b = await browser();
const c = await b.newContext();
await c.route('**/blank.html*', (r) => r.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html><title>net</title>' }));
async function page(name, pace = 10) {
  const p = await c.newPage();
  p.on('pageerror', (e) => errs.push(`${name}: ${e.message}`));
  if (online) p.on('console', (m) => m.type() === 'error' && console.log(name, m.text().slice(0, 200)));
  await p.goto(`${s.url}/blank.html${online ? '' : `?net=local&pace=${pace}`}`);
  await ready(p); return p;
}
const ready = (p) => p.evaluate(async () => {
  const net = await import('/game/net.js'); window.net = net; window.log = { starts: [], got: [], lost: [], states: [] };
  window.on = { onCode: (x) => { log.code = x; }, onStart: (x) => log.starts.push(x), onAction: (a, h) => log.got.push([a, h]), onLost: (why, id) => log.lost.push([why, id]), onState: (x) => log.states.push(x) };
});
const log = (p) => p.evaluate(() => window.log), until = (p, f, ms = 8000) => p.waitForFunction(f, null, { timeout: ms, polling: 20 });
const open = async (p, deck, ms) => { await p.evaluate((d) => { delete log.code; window.room = net.host(d, on); }, deck); await until(p, () => log.code || log.lost.length, ms); return p.evaluate(() => log.code ?? `lost: ${log.lost[0][0]}`); };
const enter = (p, code, deck) => p.evaluate(([k, d]) => { window.room = net.join(k, d, on); }, [code, deck]);
const say = (p, from, n) => p.evaluate(([f, k]) => { for (let i = f; i < f + k; i++) room.send({ a: 'attack', z: i % 5, t: null, junk: 'x'.repeat(9) }, i); }, [from, n]);
const order = (l, n) => l.got.length === n && l.got.every(([a, h], i) => h === i && a.z === i % 5 && a.t === null && Object.keys(a).length === 3);

try {
  const [A, B] = [await page('host'), await page('guest')];
  if (online) {
    const code = await open(A, 'Dragon', 40000);
    console.log('room', code);
    if (!code.startsWith('lost')) {
      await enter(B, code, 'Undead'); await until(B, () => log.starts.length || log.lost.length, 45000);
      const l = await log(B); console.log('guest', JSON.stringify(l));
      if (l.starts.length) { await say(A, 0, 20); await say(B, 0, 20); await wait(1500); need(order(await log(A), 20) && order(await log(B), 20), 'twenty moves each way over a real connection'); }
    }
    const D = await page('lost'); await enter(D, 'AAAAA', 'Myth'); await until(D, () => log.lost.length, 45000); console.log('unknown code:', (await log(D)).lost[0][0]);
  } else {
    const code = await open(A, 'Dragon');
    need(/^[ACDEFGHJKMNPQRTUWXY34679]{5}$/.test(code), `room code ${code}`);
    need(await A.evaluate((k) => net.inviteLink(k).endsWith(`#room-${k}`) && (location.hash = `#room-${k.toLowerCase()}`, net.roomFromHash() === k) && (location.hash = '#room-O0O0O', net.roomFromHash() === null), code), 'invitation link and back');
    await enter(B, ` ${code.toLowerCase()} `, 'Undead'); await until(A, () => log.starts.length); await until(B, () => log.starts.length);
    let [a, g] = [await log(A), await log(B)];
    need(a.starts[0].me === 0 && g.starts[0].me === 1 && a.starts[0].seed === g.starts[0].seed && a.starts[0].first === g.starts[0].first && a.starts[0].decks.join() === 'Dragon,Undead' && g.starts[0].decks.join() === 'Dragon,Undead', `both start alike, seed ${a.starts[0].seed}`);
    await say(A, 0, 40); await say(B, 0, 40); await wait(300);
    need(order(await log(A), 40) && order(await log(B), 40), 'forty moves each way, in order, stripped of unknown fields');

    const C = await page('third'); await enter(C, code, 'Myth'); await until(C, () => log.lost.length);
    need((await log(C)).lost[0][1] === 'full', `third player: ${(await log(C)).lost[0][0]}`);
    need((await log(A)).lost.length === 0 && (await log(A)).states.at(-1) === 'connected', 'the game goes on');

    await A.evaluate(() => netTest.silence(700)); await until(B, () => log.states.at(-1) === 'waiting');
    await say(A, 40, 10); await say(B, 40, 10); // while nobody hears
    await until(A, () => log.got.length === 50); await until(B, () => log.got.length === 50);
    [a, g] = [await log(A), await log(B)];
    need(order(a, 50) && order(g, 50) && a.states.at(-1) === 'connected' && g.starts.length === 1 && a.starts.length === 1, 'broken line: found each other again, nothing lost or doubled');

    await B.evaluate(() => netTest.deaf(1600)); await say(A, 50, 5); await until(A, () => log.states.at(-1) === 'waiting'); await until(B, () => log.got.length === 55); await until(A, () => log.states.at(-1) === 'connected');
    need(order(await log(B), 55), 'silent line: the heartbeat notices, the moves arrive once');

    const bad = ['', 'x', '{', '[]', 'null', '5', '{"k":7}', 'x'.repeat(5000), ...[{ a: 'hack' }, { a: 'attack', z: 9 }, { a: 'attack', z: '1' }, { a: 'attack', z: 1.5 }, { a: 'summon', id: -1 }, { a: 'summon', id: 1, tributes: [1, 1] }, { a: 'summon', id: 1, tributes: [0, 1, 2, 3, 4, 0] }, { a: 'summon', id: 1, hidden: 'yes' }, null, 'attack'].map((x) => JSON.stringify({ k: 'do', n: 56, a: x, h: 1 })),
      JSON.stringify({ k: 'do', n: 56, a: { a: 'finish' }, h: { x: 1 } }), JSON.stringify({ k: 'do', n: 70, a: { a: 'finish' }, h: 1 }), JSON.stringify({ k: 'do', n: 3, a: { a: 'finish' }, h: 1 }), JSON.stringify({ k: 'ok', n: 1e9 }), JSON.stringify({ k: 'go', v: 1, seed: 1 }), JSON.stringify({ k: 'no', why: 'full' }), JSON.stringify({ k: 'dice', n: '0'.repeat(32) })];
    await A.evaluate((l) => l.forEach((t) => netTest.raw(t)), bad); await wait(200);
    need(order(await log(B), 55) && (await log(B)).lost.length === 0, `${bad.length} bad messages ignored`);
    await say(A, 55, 1); await until(B, () => log.got.length === 56); need(order(await log(B), 56), 'and the next good move still counts');
    need(await A.evaluate(() => { try { room.send({ a: 'attack', z: 12 }); return false; } catch { return true; } }), 'a bad move is refused before it is sent');

    await B.evaluate(() => room.close()); await until(A, () => log.lost.length);
    need((await log(A)).lost[0][1] === 'left' && (await log(B)).lost.length === 0, `leaving: ${(await log(A)).lost[0][0]}`);

    const [D, E] = [await page('host 2', 40), await page('guest 2', 40)], two = await open(D, 'Fish');
    await enter(E, two, 'Tech'); await until(D, () => log.starts.length); await E.evaluate(() => netTest.silence(1e6)); await until(D, () => log.lost.length, 12000); await until(E, () => log.lost.length, 12000);
    need((await log(D)).lost.length === 1 && (await log(E)).lost[0][1] === 'gone', `never found again: ${(await log(E)).lost[0][0]}`);
    const F = await page('nobody', 40); await enter(F, 'AAAAA', 'Tech'); await until(F, () => log.states.at(-1) === 'absent'); need((await log(F)).lost.length === 0, 'nobody there: the guest goes on trying'); await until(F, () => log.lost.length); need((await log(F)).lost[0][1] === 'unknown', (await log(F)).lost[0][0]);
    const G = await page('typo'); await enter(G, 'O0', 'Tech'); await until(G, () => log.lost.length); need((await log(G)).lost[0][1] === 'code', (await log(G)).lost[0][0]);
    const [I, J] = [await page('host 3'), await page('guest 3')], six = await open(I, 'Fish'); await enter(J, six, 'Candy'); await until(I, () => log.starts.length); await say(I, 0, 5); await until(J, () => log.got.length === 5); const { seed } = (await log(I)).starts[0];
    for (const [p, q, n] of [[J, I, 5], [I, J, 10]]) { // the page is loaded again: first the guest's, then the host's
      await p.reload(); await ready(p); await until(q, () => log.states.at(-1) === 'waiting');
      const past = await p.evaluate(() => { window.room = net.rejoin(on); return room?.past; }); need(past?.seed === seed && past.moves[0].length + past.moves[1].length === n, `a reload finds the room and its ${n} moves again`);
      await until(q, () => log.states.at(-1) === 'connected'); await say(p, 0, 5); await until(q, () => log.got.length > 4); need((await log(q)).lost.length === 0, 'and the game goes on');
    }
    const H = await page('old'); await A.evaluate(() => { log.lost = []; }); const three = await open(A, 'Myth');
    await H.evaluate(async (k) => { const ch = new BroadcastChannel(`mythos-duel-${k}`); window.back = []; ch.onmessage = ({ data }) => { if (data.to !== 'old') return; if (data.type === 'open-ok') ch.postMessage({ from: 'old', to: data.from, type: 'data', data: JSON.stringify({ k: 'hi', v: 99, deck: 'Tech', key: '0'.repeat(32), seal: '0'.repeat(64), got: 0 }) }); else back.push(data); }; ch.postMessage({ from: 'old', to: 'host', type: 'open' }); }, three); await wait(300); need((await H.evaluate(() => back.map((x) => x.data).join())).includes('"version"'), 'another version is turned away, the room stays open');
  }
  need(!errs.length, `no errors on the pages ${errs.join('; ')}`);
} catch (e) { console.log('FAILED', e.message, errs.join('; ')); process.exitCode = 1; } finally { await b.close(); s.close(); }

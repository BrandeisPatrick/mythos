// Every file of the game can be read by the browser: also those that need a screen and are therefore loaded by no other test.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..');
test('every file of game/ and viewer/ is sound, and none carries the marks of an unfinished merge', () => {
  const l = ['game', 'viewer'].flatMap((d) => fs.readdirSync(`${root}/${d}`).filter((f) => f.endsWith('.js')).map((f) => `${root}/${d}/${f}`));
  for (const f of l) { const r = spawnSync(process.execPath, ['--check', f], { encoding: 'utf8' }); assert.equal(r.status, 0, r.stderr); }
  for (const f of [...l, `${root}/tools/pack.py`]) assert.doesNotMatch(fs.readFileSync(f, 'utf8'), /^(<{7}|>{7}) /m, f);
});
test('every spell model that the game names lies in assets/props, small enough, with its movements, and none is forgotten', async () => {
  const text = fs.readFileSync(`${root}/game/props.js`, 'utf8'), list = (n) => [...text.match(new RegExp(`${n} = \\[(.*?)\\]`))[1].matchAll(/'(\w+)'/g)].map((m) => m[1]);
  const { fileOf } = await import('../viewer/look.js'), want = [...list('RELICS').map((d) => [`relic_${fileOf(d)}`, ['idle', 'rise', 'work'], 250]), ...list('DEEDS').map((d) => [`deed_${d}`, ['work'], 450])];
  assert.deepEqual(want.map((w) => `${w[0]}.glb`).sort(), fs.readdirSync(`${root}/assets/props`).filter((f) => f.endsWith('.glb')).sort());
  for (const [name, clips, most] of want) {
    const b = fs.readFileSync(`${root}/assets/props/${name}.glb`), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()); assert.ok(b.length < most * 1024, `${name}: ${b.length}`);
    assert.deepEqual(j.animations.map((a) => a.name).sort(), clips, name);
    if (clips.length === 1) assert.ok(Math.max(...j.animations[0].samplers.map((s) => j.accessors[s.input].max[0])) <= 1.35, `${name} is gone in time`);
  }
});
test('what goes over the frame of a card: every layer that viewer/over.js names is there, belongs to a painted card and is small, and none is forgotten', async () => {
  const { OVER } = await import('../viewer/over.js'), a = `${root}/assets`, all = [...fs.readdirSync(`${a}/spells`).map((f) => `spells/${f}`), ...fs.readdirSync(`${a}/monsters`).filter((d) => !d.includes('.')).flatMap((d) => fs.readdirSync(`${a}/monsters/${d}`).map((f) => `monsters/${d}/${f}`))].filter((f) => f.endsWith('_over.webp'));
  assert.deepEqual(all.map((f) => path.basename(f, '_over.webp')).sort(), Object.keys(OVER).sort());
  for (const f of all) { const n = path.basename(f, '_over.webp'), [x, y, w, h] = OVER[n]; assert.ok(fs.existsSync(f.startsWith('spells') ? `${a}/spells/${n}.webp` : `${a}/monsters/${n}/${n}_pic.webp`), n); assert.ok(fs.statSync(`${a}/${f}`).size < 120 * 1024, `${n} is small`); assert.ok(x >= -15 && y >= -15 && x + w <= 115.1 && y + h <= 160.9, `${n} lies on its card`); }
});

// The website is packed by a list of folders (tools/site.mjs). A folder that the game asks for and the list forgets shows empty pages on the play link while every other test is green.
test('the packed website takes along every folder of pictures and sounds that the game names', () => {
  const at = path.resolve(import.meta.dirname, '..'), read = (p) => fs.readFileSync(path.join(at, p), 'utf8'), named = new Set(), code = [...fs.readdirSync(path.join(at, 'game')).filter((x) => /\.(js|css)$/.test(x) && !x.endsWith('.test.js')).map((x) => `game/${x}`), ...read('tools/site.mjs').match(/viewer\/[a-z]+\.(js|css)/g), 'index.html'];
  for (const p of code) for (const [, d] of read(p).matchAll(/assets\/([a-z][a-z0-9]*)\//g)) if (fs.existsSync(path.join(at, 'assets', d))) named.add(d);
  const rules = read('tools/site.mjs').match(/\/\^assets\S*?\$\/(?=\.test)/g).map((r) => new RegExp(r.slice(1, -1))), lost = [...named].flatMap((d) => fs.readdirSync(path.join(at, 'assets', d)).filter((x) => /\.(webp|glb|jpg)$/.test(x) && !rules.some((r) => r.test(`assets/${d}/${x}`))).slice(0, 1).map((x) => `assets/${d}/${x}`));
  assert.ok(named.size > 8 && rules.length > 5, 'folders and rules were found'); assert.deepEqual(lost, [], 'tools/site.mjs forgets them');
});

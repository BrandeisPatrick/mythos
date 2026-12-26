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

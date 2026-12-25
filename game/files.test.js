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

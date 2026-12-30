import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as P from './phonetest.js';

const filled = (ms, n, cap = 60, step = 'middle.0') => { const b = P.box(); for (let i = 0; i < n; i++) P.add(b, ms, cap, step); for (let i = 0; i < n * ms / 1000; i++) P.second(b, 1000 / ms, 1000); return b; };
test('the speed is the middle second, the slow moments are the slowest twentieth, the longest wait is kept', () => {
  const b = filled(17, 900); for (let i = 0; i < 60; i++) P.add(b, 50, 60, 'middle.1'); P.add(b, 700, 60, 'middle.1');
  assert.deepEqual(P.tell(b), { fps: 59, low: 20, worst: 700, cap: 60, step: 'middle.1' });
  assert.equal(P.tell(filled(8, 900)).fps, 60, 'never more than the game wanted'); assert.equal(P.tell(P.box()), null); assert.equal(P.tell(undefined), null);
});
test('a phone that jumps between two and one is told by its seconds, not by its most common picture', () => {
  const b = P.box(); for (let s = 0; s < 30; s++) { for (let i = 0; i < 30; i++) P.add(b, 17, 60, 'middle.0'); for (let i = 0; i < 15; i++) P.add(b, 33, 60, 'middle.0'); P.second(b, 45, 1000); } assert.equal(P.tell(b).fps, 45);
});
test('start and end: the two full tables, or the duels of whoever stopped early', () => {
  const s = P.fresh({ minutes: [filled(17, 300), filled(17, 300), filled(25, 300), filled(33, 300), filled(33, 300)] }), is = () => { const c = P.compare(s); return [c.what, c.from?.fps, c.to?.fps]; }; s.box = { table: filled(17, 300), again: filled(33, 300) };
  assert.deepEqual(is(), ['table', 59, 30]); delete s.box.again; assert.deepEqual(is(), ['duels', 59, 30]); s.minutes = []; assert.deepEqual(is(), ['table', 59, undefined]); assert.equal(P.compare(P.fresh()).from, null);
});
test('the line has every number, and nothing in it can break it', () => {
  const s = P.fresh({ info: { phone: 'a|b\nc', gpu: 'x'.repeat(400), hz: 60 }, box: { table: filled(17, 300), again: filled(33, 300, 60, 'middle.3') }, minutes: [filled(17, 300), undefined, filled(20, 300)], time: { table: 45, duels: 570, again: 45 }, heat: 'warm' }), l = P.line(s);
  for (const r of [/^PT1\|/, /\|A=59\/59\/17ms\/cap60@middle\.0\|/, /\|B=30\/30\/33ms\/cap60@middle\.3\|/, /\|M=59@middle\.0,-,50@middle\.0\|/, /\|min=11\.0\|/, /heat=warm$/]) assert.match(l, r);
  assert.ok(!l.includes('\n') && l.length < 700); assert.match(P.line(P.fresh()), /heat=\?$/); assert.equal(P.line(JSON.parse(JSON.stringify(s))), l, 'it survives being kept');
});
test('a reload is counted, a crash as well, and a test of long ago is not gone on with', () => {
  const s = P.fresh({ beat: 1e9, stage: 'duels' }), now = 1e9 + 5000; assert.equal(P.resume(null, now), null); assert.equal(P.resume({ ...s, stage: 'done' }, now), null); assert.equal(P.resume(s, now + 31 * 60e3), null);
  const a = P.resume({ ...s, left: 'gone' }, now), b = P.resume(a, now); assert.deepEqual([a.reloads, a.crashes, b.reloads, b.crashes], [1, 0, 2, 1]); assert.equal(b.stage, 'duels');
  let c = s; for (let i = 0; i < 3; i++) c = P.resume(c, now); assert.equal(c.stage, 'duels'); assert.equal(P.resume({ ...c, time: { ...c.time, duels: 9 } }, now).stage, 'duels', 'it got further'); c = P.resume(c, now); assert.equal(c.stage, 'done', 'a phone that never gets there gets its card'); assert.ok(c.early); assert.match(P.line(c), /crashes=4/);
});
test('the game writes into a box of its own', () => {
  const m = new Map([['mythos-tier', 'mine']]), real = { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: (k) => m.delete(k) }, s = P.shelf(real, 'box');
  assert.equal(s['mythos-tier'], undefined); assert.equal(s.getItem('mythos-tier'), null); s['mythos-tier'] = 'other'; s.setItem('n', 1); assert.equal(s.n, '1'); assert.equal(s.length, 2); assert.equal(m.get('mythos-tier'), 'mine'); assert.deepEqual([...m.keys()], ['mythos-tier', 'box']);
  const again = P.shelf(real, 'box'); assert.equal(again['mythos-tier'], 'other'); assert.deepEqual(Object.keys(again), ['mythos-tier', 'n']); assert.ok('n' in again); delete again.n; again.removeItem('mythos-tier'); assert.equal(m.has('box'), false); assert.equal(m.get('mythos-tier'), 'mine');
  const no = () => { throw new Error('full'); }; assert.doesNotThrow(() => { P.shelf({ getItem: no, setItem: no, removeItem: no }, 'x').a = 1; });
});
test('only the switch loads it: one place names the file', () => {
  const root = new URL('..', import.meta.url), text = (f) => fs.readFileSync(new URL(f, root), 'utf8'); for (const f of fs.readdirSync(new URL('game', root)).filter((f) => f.endsWith('.js') && !f.startsWith('phonetest'))) assert.ok(!text(`game/${f}`).includes('phonetest.js'), f);
  const l = text('docs/history/browser/index.html.txt').split('\n').filter((x) => x.includes('phonetest.js')); assert.equal(l.length, 1); assert.match(l[0], /^\s*if \(\/\[\?&\]phonetest\\b\/\.test\(location\.search\)\) await /);
});

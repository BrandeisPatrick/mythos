import test from 'node:test';
import assert from 'node:assert/strict';
import { TIERS, STEPS, LAST, plan, byName, firstTier, learn, createPilot } from './tier.js';

test('graphics cards are known by name', () => {
  for (const [n, t] of [['ANGLE (Qualcomm, Adreno (TM) 506, OpenGL ES 3.2)', 'weak'], ['Adreno (TM) 610', 'weak'], ['Adreno (TM) 619', 'middle'], ['Adreno (TM) 660', 'middle'], ['Adreno (TM) 740', 'strong'], ['Adreno (TM) 830', 'strong'], ['Mali-G52 MC2', 'weak'], ['Mali-G57', 'weak'], ['Mali-T830', 'weak'], ['Mali-G78', 'middle'], ['Mali-G610 MC6', 'middle'], ['Mali-G715-Immortalis MC11', 'strong'], ['PowerVR Rogue GE8320', 'weak'], ['Samsung Xclipse 940', 'strong'], ['Apple GPU', null], ['ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)', 'strong'], ['ANGLE (Intel, Intel(R) UHD Graphics 620)', 'middle'], ['ANGLE (NVIDIA, NVIDIA GeForce RTX 3060)', 'strong'], ['', null]]) assert.equal(byName(n), t, n);
});
test('memory and the test drawing have their say', () => {
  assert.equal(firstTier({ gpu: 'Adreno (TM) 740', memory: 2, cores: 8, small: true }), 'weak');
  assert.equal(firstTier({ gpu: 'Adreno (TM) 740', memory: 4, cores: 8, small: true }), 'middle');
  assert.equal(firstTier({ gpu: 'Adreno (TM) 740', memory: 8, cores: 8, small: true }), 'strong');
  assert.equal(firstTier({ gpu: 'Apple GPU', cores: 6, small: true, power: 900 }), 'middle');
  assert.equal(firstTier({ gpu: '', small: true, power: 30 }), 'weak');
});
test('a weaker tier never draws more', () => {
  for (const small of [true, false]) { const [a, b, c] = TIERS.map((t) => plan(t, small)); for (const k of ['dots', 'samples', 'shadow', 'tiles', 'soil', 'yard', 'sky', 'specks', 'fps']) assert.ok(a[k] <= b[k] && b[k] <= c[k], `${k} ${small}`); }
  for (let i = 1; i < STEPS.length; i++) for (const k of ['glow', 'specks', 'sharp', 'fps', 'smooth']) assert.ok(STEPS[i][k] <= STEPS[i - 1][k], k);
});
// A device that needs so many milliseconds for a picture at each step; pictures come in whole beats of the screen.
function run(pilot, cost, seconds, { quiet = () => true } = {}) {
  const log = []; for (let t = 0; t < seconds;) { const want = STEPS[pilot.step].fps, beat = Math.max(want === 30 ? 2 : 1, Math.ceil(cost(pilot.step) / 16.7)) / 60; t += beat; const s = pilot.tick(beat, { quiet: quiet(t) }); if (s !== null) log.push([+t.toFixed(1), s]); } return log;
}
test('a fast device is left alone, a slow one quickly helped', () => {
  assert.deepEqual(run(createPilot(), () => 9, 600), []);
  const l = run(createPilot(), (s) => [40, 32, 28, 22, 15, 15, 15][s], 12); assert.equal(l.at(-1)[1], 4); assert.ok(l.at(-1)[0] < 9, JSON.stringify(l));
});
test('nothing changes in the middle of a fight', () => {
  const l = run(createPilot(), () => 40, 60, { quiet: (t) => t > 20 }); assert.ok(l[0][0] >= 20);
});
test('it does not swing back and forth', () => {
  const l = run(createPilot(), (s) => (s < 3 ? 25 : 12), 3600), ups = l.filter(([, s], i) => i && s < l[i - 1][1]); assert.ok(ups.length <= 2, JSON.stringify(l)); assert.equal(l.at(-1)[1], 3);
});
test('it comes back up after a hot minute', () => {
  const p = createPilot(); run(p, () => 25, 4); assert.ok(p.step > 0); run(p, () => 9, 300); assert.equal(p.step, 0);
});
test('what is learnt from a visit', () => {
  const m = { gpu: 'x', tier: 'middle', step: 0, high: 'strong', sure: false };
  assert.equal(learn(m, { step: LAST, low: 60, free: 0 }).tier, 'weak'); assert.equal(learn(m, { step: LAST, low: 60, free: 0 }).high, 'weak');
  assert.equal(learn(m, { step: 0, low: 0, free: 400 }).tier, 'strong'); assert.equal(learn({ ...m, high: 'middle' }, { step: 0, low: 0, free: 400 }).tier, 'middle');
  assert.equal(learn(m, { step: 0, low: 0, free: 0, crashed: true }).tier, 'weak'); assert.equal(learn(m, { step: 2, low: 0, free: 9 }).step, 2);
});

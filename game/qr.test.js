import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { qr } from './qr.js';

// These pictures were read back once with an independent reader; since then they must stay as they are.
const print = (t) => { const g = qr(t); return [g.length, createHash('sha256').update(g.map((r) => r.map(Number).join('')).join('\n')).digest('hex').slice(0, 16)].join(' '); };
test('the links of the game as pictures', () => {
  assert.equal(print('https://brandeispatrick.github.io/mythos/#room-K7QXM'), '33 1a152b6c4bcedace');
  assert.equal(print('mythos'), '21 1a69e2325a18b2de'); assert.equal(print('q'.repeat(84)), '37 0735dedfe18d207c'); assert.equal(print('x'.repeat(106)), '41 536f804ac066bd50');
});
test('a text that is too long is refused', () => assert.throws(() => qr('x'.repeat(107))));

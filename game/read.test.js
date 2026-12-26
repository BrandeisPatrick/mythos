import test from 'node:test'; import assert from 'node:assert/strict'; import { grab, stock } from './read.js';
globalThis.addEventListener ??= () => {}; // the browser's, for a line that comes back
test('a file that already lies in memory comes like any other: never before its reader is ready', async () => {
  const was = globalThis.fetch; let asked = 0; globalThis.fetch = async () => { asked++; return new Response(new Uint8Array([1, 2, 3])); };
  try {
    await grab('here/a.glb', { stay: true }); // stock() before a duel, on a device that keeps nothing
    const p = grab('here/a.glb', { part: (x) => { p.part = x; } }), b = await p; // as file() in world.js asks for it
    assert.equal(p.part, 1); assert.deepEqual([...new Uint8Array(b)], [1, 2, 3]); assert.equal(asked, 1, 'fetched once');
  } finally { globalThis.fetch = was; }
});

test('a file whose beginning comes again and again is no progress', async () => {
  const real = globalThis.fetch, wait = (ms) => new Promise((ok) => setTimeout(ok, ms)); let asked = 0, cut = true, live = true;
  globalThis.fetch = async () => { asked++; let n = 0; return new Response(new ReadableStream({ pull(c) { if (n++ === 0) c.enqueue(new Uint8Array(500)); else if (cut) c.error(new Error('cut')); else { c.enqueue(new Uint8Array(500)); c.close(); } } })); };
  try {
    const o = stock([{ url: 'https://game.test/a', size: 1000 }], () => live); await wait(300); const first = o.moved; assert.equal(asked, 1); assert.equal(o.done, false);
    await wait(1000); assert.ok(asked >= 2, 'it is asked for again'); assert.equal(o.moved, first, 'the same half once more does not count');
    cut = false; await o.all; assert.equal(o.done, true); assert.ok(o.moved > first, 'the rest does');
  } finally { live = false; globalThis.fetch = real; }
});

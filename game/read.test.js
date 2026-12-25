import test from 'node:test'; import assert from 'node:assert/strict'; import { grab } from './read.js';
test('a file that already lies in memory comes like any other: never before its reader is ready', async () => {
  const was = globalThis.fetch; let asked = 0; globalThis.fetch = async () => { asked++; return new Response(new Uint8Array([1, 2, 3])); };
  try {
    await grab('here/a.glb', { stay: true }); // stock() before a duel, on a device that keeps nothing
    const p = grab('here/a.glb', { part: (x) => { p.part = x; } }), b = await p; // as file() in world.js asks for it
    assert.equal(p.part, 1); assert.deepEqual([...new Uint8Array(b)], [1, 2, 3]); assert.equal(asked, 1, 'fetched once');
  } finally { globalThis.fetch = was; }
});

// What a monster has gathered lies at its feet: as many things as it has gathered, no more, and none are left when it goes.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { createTokens } from './tokens.js';

const run = (t, s) => { for (let x = 0; x < s; x += 0.05) t.step(0.05, true); }, stands = (id, ready = true) => ({ id, ready, away: false, gone: false, at: new THREE.Vector3(3, 0, 3.1) });
const drawn = (scene) => Object.fromEntries(scene.children.map((m) => [m.name.split(' ')[1], m.visible ? m.count : 0]));

test('a cube for each level won, a tier for each cake, a fin for each shark; they come and go one by one', () => {
  const scene = new THREE.Scene(), t = createTokens(scene), a = stands(1), b = stands(2), c = stands(3);
  t.set(0, 0, a, ['Pixel', 0]); t.set(0, 1, b, undefined); run(t, 1); assert.equal(scene.children.length, 0, 'whoever has gathered nothing costs nothing');
  t.set(0, 0, a, ['Pixel', 3]); t.set(0, 1, b, ['Candy', 2]); t.set(1, 2, c, ['Fish', 1]); assert.ok(t.lively); run(t, 3); assert.deepEqual(drawn(scene), { Pixel: 3, Candy: 2, Fish: 1 }); assert.ok(!t.lively, 'then the table is at rest');
  t.set(0, 0, a, ['Pixel', 2]); run(t, 1); assert.equal(drawn(scene).Pixel, 2);
  a.gone = true; t.set(0, 0, null); run(t, 2); assert.equal(drawn(scene).Pixel, 0); assert.equal(t.state.length, 2);
  t.clear(); run(t, 0.1); assert.deepEqual(drawn(scene), { Pixel: 0, Candy: 0, Fish: 0 }); t.dispose(); assert.equal(scene.children.length, 0);
});
test('they wait for their monster, never more than six of one, and in calm mode they are simply there', () => {
  const scene = new THREE.Scene(), t = createTokens(scene, { calm: true }), a = stands(1, false); t.set(0, 0, a, ['Candy', 9]); run(t, 0.2); assert.equal(drawn(scene).Candy ?? 0, 0);
  a.ready = true; t.step(0.05, true); assert.equal(drawn(scene).Candy, 6); t.step(0.05, false); assert.equal(drawn(scene).Candy, 0, 'not in front of a scene'); t.step(0.05, true); assert.equal(drawn(scene).Candy, 6);
});

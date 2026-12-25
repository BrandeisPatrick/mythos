// Loads a monster GLB and dresses it for the duel: its surfaces, ink outline, glowing effects.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { surface, surfaceKey, work, broad, loadDetail } from '../game/surface.js';

// The same surfaces as in the game (game/surface.js), in even light.
const light = { uLit: { value: new THREE.Color(1, 0.98, 0.95) }, uDusk: { value: new THREE.Color(0.9, 0.9, 1) }, uBack: { value: new THREE.Color(0.94, 0.97, 1) }, uEven: { value: 1 }, uWhite: { value: 0.75 } };
function cel(kind, src, o, slug, tall) {
  const m = surface(kind, src, o.geometry), q = o.skeleton?.boneInverses[0]?.elements;
  if (src.map) src.map.anisotropy = 8;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uFit: { value: q ? Math.hypot(q[0], q[1], q[2]) : 1 }, uTall: { value: tall } });
    work(s, m, light);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt, vBody; uniform float uFit;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvBody = position * uFit; vAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vAt, vBody; uniform float uTall;\nvoid main() {');
  };
  m.customProgramCacheKey = () => surfaceKey(m);
  return m;
}

function ink(width) {
  const m = new THREE.MeshBasicMaterial({ color: '#0d0912', side: THREE.BackSide });
  m.onBeforeCompile = (s) => {
    s.uniforms.uWidth = { value: width };
    s.vertexShader = s.vertexShader
      .replace('void main() {', 'uniform float uWidth; attribute vec3 soft;\nvoid main() {')
      .replace('#include <project_vertex>', `
        vec3 on = soft;
        #ifdef USE_SKINNING
          mat4 sk = skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW;
          on = (bindMatrixInverse * sk * bindMatrix * vec4(soft, 0.0)).xyz;
        #endif
        transformed += normalize(on + 1e-6) * uWidth * min(length(on) * 40.0, 1.0); // a part scaled to nothing draws no line
        #include <project_vertex>`);
  };
  m.customProgramCacheKey = () => 'ink';
  return m;
}

// Normals averaged over split vertices, so the outline has no gaps at hard edges.
function softNormals(g) {
  const p = g.attributes.position, n = g.attributes.normal, sum = new Map(), key = [];
  for (let i = 0; i < p.count; i++) {
    const k = `${Math.round(p.getX(i) * 5e3)},${Math.round(p.getY(i) * 5e3)},${Math.round(p.getZ(i) * 5e3)}`;
    key.push(k);
    const a = sum.get(k) ?? [0, 0, 0];
    a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i);
    sum.set(k, a);
  }
  const out = new Float32Array(p.count * 3);
  key.forEach((k, i) => {
    const a = sum.get(k), l = Math.hypot(...a) || 1;
    out.set(a.map((x) => x / l), i * 3);
  });
  g.setAttribute('soft', new THREE.BufferAttribute(out, 3));
}

export async function loadMonster(url, info) {
  const [gltf] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url), loadDetail()]);
  broad(gltf.scene); const size = Math.max(...info.size), meshes = [];
  gltf.scene.traverse((o) => o.isMesh && meshes.push(o));
  const root = new THREE.Group();
  root.add(gltf.scene);
  for (const o of meshes) {
    const [kind] = o.material.name.split(':');
    o.frustumCulled = false;
    if (kind === 'fx') {
      o.material = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false,
        side: THREE.DoubleSide, blending: THREE.NormalBlending });
      o.renderOrder = 5;
      o.userData.fx = true;
      continue;
    }
    if (kind === 'glow') {
      o.material = new THREE.MeshBasicMaterial({ vertexColors: !!o.geometry.attributes.color, map: o.material.map });
      o.material.color.setScalar(1.25);
    } else o.material = cel(kind, o.material, o, info.slug, info.size[2]);
    o.castShadow = o.receiveShadow = kind !== 'glow';
    softNormals(o.geometry);
    const line = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, ink(size * 0.0026)) : new THREE.Mesh(o.geometry, ink(size * 0.0026));
    if (o.isSkinnedMesh) line.bind(o.skeleton, o.bindMatrix);
    line.frustumCulled = false;
    line.userData.line = true;
    o.parent.add(line);
    line.position.copy(o.position); line.quaternion.copy(o.quaternion); line.scale.copy(o.scale);
  }
  const mixer = new THREE.AnimationMixer(root), clips = {};
  for (const c of gltf.animations) clips[c.name] = mixer.clipAction(c);
  return { root, mixer, clips, info };
}

// Key light over the viewer's shoulder, soft fill, no grey mush: colours stay saturated like print.
export function addLights(scene) {
  const key = new THREE.DirectionalLight('#fff4e6', 2.9);
  key.position.set(-6, 9, 6.5);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 0.5, far: 30 });
  key.shadow.normalBias = 0.05;
  key.shadow.bias = -0.0006;
  scene.add(key, new THREE.HemisphereLight('#dfe6ff', '#6a5a80', 0.85));
  return key;
}

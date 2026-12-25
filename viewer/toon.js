// Loads a monster GLB and dresses it for the duel: cel shading, ink outline, glowing effects.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const steps = new THREE.DataTexture(new Uint8Array([70, 70, 150, 255]), 4, 1, THREE.RedFormat);
steps.minFilter = steps.magFilter = THREE.NearestFilter;
steps.needsUpdate = true;

// src is the material from the file: textured (finished models) or vertex coloured (drafts).
function cel(kind, accent, src, geo) {
  const m = new THREE.MeshToonMaterial({ vertexColors: !!geo.attributes.color, map: src.map, normalMap: src.normalMap,
    gradientMap: steps, side: THREE.DoubleSide });
  if (src.normalMap) m.normalScale.setScalar(0.8);
  if (src.map) src.map.anisotropy = 8;
  const shine = { metal: 0.75, gem: 0.8, bone: 0.18, skin: 0.07 }[kind] ?? 0;
  m.onBeforeCompile = (s) => {
    s.uniforms.uShine = { value: shine };
    s.uniforms.uRim = { value: new THREE.Color(accent).lerp(new THREE.Color('#ffffff'), 0.35) };
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', 'uniform float uShine; uniform vec3 uRim;\nvoid main() {')
      .replace('#include <opaque_fragment>', `
        vec3 vd = normalize(vViewPosition);
        vec3 gn = nonPerturbedNormal; // rim and metal bands follow the form, not the fine relief
        float edge = 1.0 - clamp(dot(vd, gn), 0.0, 1.0);
        #if NUM_DIR_LIGHTS > 0
          vec3 ld = directionalLights[0].direction;
          float sp = dot(normalize(ld + vd), normal);
          // Painted metal: a dark horizon line and a bright sky band, as in inked card art.
          float sky = reflect(-vd, normalize(mix(gn, normal, 0.35))).y;
          outgoingLight *= mix(1.0, 0.62 + 0.75 * smoothstep(0.18, 0.24, sky) - 0.3 * smoothstep(0.62, 0.66, sky) + 0.25 * smoothstep(-0.32, -0.38, sky), step(0.7, uShine));
          outgoingLight += uShine * (smoothstep(0.955, 0.965, sp) + 0.35 * smoothstep(0.86, 0.87, sp)) * mix(vec3(1.0), diffuseColor.rgb, 0.45);
          outgoingLight += uRim * 0.38 * smoothstep(0.66, 0.7, edge) * smoothstep(-0.1, 0.35, gn.y + 0.3 * gn.x);
        #endif
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'cel';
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
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url);
  const accent = info.accent ?? '#88aaff', size = Math.max(...info.size), meshes = [];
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
    } else o.material = cel(kind, accent, o.material, o.geometry);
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

"""A Seal of Dawn: a coin-shaped sun wheel, the same from both sides, that floats over the table (game/world.js).
  /opt/blender-venv/bin/python blender/seal.py   -> assets/cards/seal.glb; materials gold, dark, core (the part that burns)
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card as c
import ui as u

TAU, COL = u.TAU, dict(gold=(.86, .56, .18, 1), dark=(.05, .07, .2, 1), core=(1, .75, .3, 1))


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = COL[name]; b.inputs['Metallic'].default_value = float(name == 'gold'); b.inputs['Roughness'].default_value = .3; return m


def lathe(profile, mat, x=0, y=0, n=48):
    a = np.linspace(0, TAU, n, endpoint=False); v = [(x + r * math.cos(t), y + r * math.sin(t), q) for r, q in profile for t in a]; k = len(profile)
    me = bpy.data.meshes.new('part'); me.from_pydata(v, [], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(k - 1) for j in range(n)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return u.add(me, mat)
def hoop(R, w, h, mat, z=0., n=48, k=8): return lathe([(R + w / 2 * math.cos(t), z + h * max(math.sin(t), 0)) for t in np.linspace(math.pi, 0, k)], mat, n=n)
def dome(R, h, mat, x=0, y=0, z=0., n=16, k=5): return lathe([(1e-4, z + h)] + [(R * math.sin(t), z + h * math.cos(t)) for t in np.linspace(.3, math.pi / 2, k)], mat, x, y, n)


def seal():
    u.material = c.material = material; T = .06  # half its thickness
    lathe([(1e-4, .03), (.47, .03)], 'dark'); hoop(.47, .13, T + .035, 'gold', n=40, k=6); hoop(.385, .022, .055, 'gold', n=40, k=3)
    for i in range(16): c.ray(.17, .43 if i % 2 == 0 else .33, .058 if i % 2 == 0 else .034, i * TAU / 16, .07 if i % 2 == 0 else .045, .03, 'gold', k=.3)
    hoop(.2, .055, .1, 'gold', .02, n=28, k=5); dome(.165, .1, 'core', z=.03, n=16, k=4)
    for i in range(8): a = i * TAU / 8 + TAU / 16; dome(.03, .03, 'core', .355 * math.cos(a), .355 * math.sin(a), .03, n=7, k=2)
    for i in range(12): a = i * TAU / 12; dome(.02, .018, 'gold', .47 * math.cos(a), .47 * math.sin(a), T + .03, n=6, k=2)
    for i in range(8):  # points outside, like a small sun
        a = i * TAU / 8; c.ray(.5, .66 if i % 2 == 0 else .6, .07, a, .05, 0, 'gold', k=.15)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); seal(); parts = {}
    for o in list(bpy.context.scene.objects):
        me = o.data.copy(); me.transform(o.matrix_world); n = me.materials[0].name; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = [tuple(p.vertices) for p in me.polygons]; s = [p.use_smooth for p in me.polygons]
        V, F, S = parts.setdefault(n, ([], [], [])); v = v.reshape(-1, 3)
        for side in (1, -1):  # and the back
            k = sum(map(len, V)); V.append(v * (1, 1, side)); F += [tuple(q + k for q in (x if side > 0 else x[::-1])) for x in f]; S += s
        bpy.data.objects.remove(o)
    for n, (V, F, S) in parts.items():
        me = bpy.data.meshes.new(n); me.from_pydata(np.vstack(V).tolist(), [], F); me.polygons.foreach_set('use_smooth', S); me.materials.append(material(n)); bpy.context.scene.collection.objects.link(bpy.data.objects.new(n, me)); print(n, sum(len(x) - 2 for x in F), 'triangles')
    bpy.ops.export_scene.gltf(filepath=os.path.join(c.OUT, 'seal.glb'), export_format='GLB', export_yup=False)

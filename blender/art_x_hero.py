"""The pictures of Hero with the heroes of December 25, and the shared Oathbound Blade. Violet dusk, one light in magenta; the forms show by their outline."""
import math
import os
import subprocess

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import art as kit
import ui
from art import *
from art_spells import air, bend, hold, plume
from art_trooper import UNPACK, place
from art_ways import coin, frame

ui.DECKS.update(ui.NEW)


def cast(slug, *a, **kw):
    """hero() from the file the game itself loads (<slug>_web.glb), unpacked into build/plain first."""
    p, q = os.path.join(kit.ROOT, 'assets', 'monsters', slug, slug + '_web.glb'), os.path.join(kit.ROOT, 'build', 'plain', 'assets', 'monsters', slug, slug + '.glb')
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p):
        os.makedirs(os.path.dirname(q), exist_ok=True)
        subprocess.run(['node', '--input-type=module', '-e', UNPACK, os.path.abspath(p), os.path.abspath(q)], check=True, cwd=kit.ROOT)
    old, kit.ROOT = kit.ROOT, os.path.join(kit.ROOT, 'build', 'plain')
    try: h = hero(slug, *a, **kw)
    finally: kit.ROOT = old
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:   # the vertex colours tell the game how a cloth is woven, they are no paint
        for l in [l for l in m.node_tree.links if l.from_node.type == 'ATTRIBUTE' and l.to_node.type == 'MIX']:
            n = l.to_node; src = next((k.from_socket for k in n.inputs[6].links), None) or next(k.from_socket for i in n.inputs for k in i.links if k.from_node.type == 'TEX_IMAGE')
            for q in [q.to_socket for o_ in n.outputs for q in o_.links]: m.node_tree.links.new(src, q)
    return h


def flat(h, mat):
    """Only his outline: one flat colour, no shadow."""
    for o in h['body']:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.visible_shadow = False
    return h


def prop(slug, bone, size=1.0, glow=.3, more=()):
    """A weapon alone: whatever of a hero hangs on this bone (and on those whose names begin like `more`). Its grip is the origin, its long way is +z."""
    h = hold(cast(slug, 'idle', 0, size=size, glow=glow)); dg = bpy.context.evaluated_depsgraph_get(); a = (h['rig'].matrix_world @ h['rig'].pose.bones[bone].matrix).translation; out = []
    for o in h['body']:
        if bone not in o.vertex_groups: continue
        g = {q.index for q in o.vertex_groups if q.name == bone or more and q.name.startswith(more)}; keep = {v.index for v in o.data.vertices if sum(w.weight for w in v.groups if w.group in g) > .5}
        if not keep: continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); me.transform(e.matrix_world); b = bmesh.new(); b.from_mesh(me)
        bmesh.ops.delete(b, geom=[v for v in b.verts if v.index not in keep], context='VERTS'); b.to_mesh(me); b.free(); out.append(me)
    P = np.array([v.co for me in out for v in me.vertices]) - np.array(a); d = Vector(P[np.linalg.norm(P, axis=1).argmax()]).normalized()
    R = d.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4(); root = link(bpy.data.objects.new('prop', None))
    for me in out: me.transform(R @ Matrix.Translation(-a)); link(bpy.data.objects.new('prop', me)).parent = root
    for o in [*h['rig'].children_recursive, h['rig'], h['root']]: bpy.data.objects.remove(o)
    root['len'] = float(np.linalg.norm(P, axis=1).max()); return root


def stuck(p, at, lean=(0, 0), spin=0, deep=.35):
    """A prop with its point in the ground at `at`; lean in degrees about x and y."""
    R = Euler([math.radians(a) for a in (lean[0], lean[1], 0)]).to_matrix() @ Euler((math.pi, 0, math.radians(spin))).to_matrix()
    p.matrix_world = Matrix.Translation(Vector(at) - R @ Vector((0, 0, p['len'] - deep))) @ R.to_4x4(); return p


@art
def field_hero():
    """Hallowed Ground: the hero with his banner on the roof; in the great setting sun stands who he will be, with the long sword."""
    place('hero', sky=.75, dark=.8, at=(-12.2, .8, 0)); GRADE.update(vignette=.38, bloom=.28)
    cast('masquerin', 'idle', .4, at=(-.42, .1, 0), face=20, size=1.06, glow=.8)
    camera((.3, -4.3, .7), (.25, 2, 1.75), lens=32, focus=(-.6, 0, 1.2), f=6, roll=-2); frame(.05)
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=17, fill_type='NGON', location=(8.4, 64, 15), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(shine('#ffb48a', 1.15))
    cast('aurorin', 'idle', .4, at=(6.6, 42, -.6), face=-6, size=5.9, glow=.6, dark=.12, wear=0)
    mist(.007, '#ffb0b8', lo=(-40, 14, -6), hi=(45, 38, 12), glow='#c86a90')
    lamp('SUN', (5, 9, 5), '#ffb088', 2.2, to=(0, 0, 0))
    lamp('AREA', (-3, -3.2, 3.2), '#e8dcff', 3.8, to=(-.6, 0, 1.2), size=1.6)
    lamp('AREA', (2.6, 2.4, 3.0), '#ff7ab8', 5, to=(-.6, 0, 1.3), size=1.3)


@art
def way_hero():
    """Never the Same Mask: on one side the hero goes behind the sign, on the other comes out as another."""
    place('hero', sky=.45, dark=.6, at=(4, 6, 0)); GRADE.update(vignette=.4, bloom=.3)
    coin('hero', (-.10, -.25, 1.80), .80, face=-4, tilt=5)
    cast('masquerin', 'idle', .4, at=(-.95, .75, 0), face=18, size=1.10, glow=.5, dark=.8)
    cast('galerin', 'idle', .4, at=(1.02, .55, 0), face=-10, size=1.12, glow=.8)
    camera((.12, -5.8, .95), (.12, 0, 1.74), lens=36, focus=(0, -.2, 1.8), f=6, roll=4); frame(.04)
    halo((.6, 8, 3), 5.5, '#ff9ab8', .45, 1.5)
    lamp('SPOT', (3.0, 3.4, 6), '#ff9ac8', 22, to=(.6, .4, 1.8), size=.3, angle=45)
    lamp('AREA', (2.8, -3.4, 3.6), '#f0e8ff', 3.4, to=(.9, .3, 1.4), size=1.5)
    lamp('AREA', (-3.4, -3.2, 3.2), '#c8b8ff', 2.6, to=(-1, .4, 1.4), size=1.5)


@art
def sign_hero():
    """Last Stand: the weapons of the fallen forms stand in the roof; he pulls himself up on his banner, and their light is his."""
    place('hero', sky=.22, dark=.42, at=(0, 6, 0)); GRADE.update(vignette=.45, bloom=.34)
    h = hold(cast('masquerin', 'defeat', 2.0, at=(.05, 0, 0), face=8, size=1.72, glow=1.4))
    for n in ('ar_banner', 'ar_crest'): h['rig'].pose.bones[n].scale = (.001,) * 3
    camera((-.2, -4.4, .7), (.0, 0, 1.55), lens=33, focus=(0, -.2, 1.4), f=6, roll=-3); frame(.04)
    halo((.1, 7, 2.6), 5.2, '#ff5aa8', .8, 1.5)
    stuck(prop('aurorin', 'ar_sword', .92), (-1.02, .7, 0), (3, -5), 0, .45)
    stuck(prop('lancerin', 'ar_lance', 1.25), (-1.60, 1.3, 0), (3, -13), 0, .30)
    b = prop('masquerin', 'ar_banner', 1.30, more=('bann',)); b.matrix_world = Matrix.Translation((.72, .8, 1.58)) @ Euler((math.radians(-3), math.radians(4), math.radians(200))).to_matrix().to_4x4()
    heart = spot_of(h, 'chest')
    lamp('POINT', heart + Vector((.05, -.8, -.1)), '#ff5aa8', .4, size=.2)
    lamp('SPOT', (.5, 4.2, 5.2), '#ff8ac4', 26, to=(0, 0, 1.4), size=.4, angle=60)
    lamp('AREA', (-2.6, -3.4, 3.0), '#e8e0ff', 3.6, to=(0, 0, 1.4), size=1.5)


@art
def make_hero():
    """Quick Change: he turns the clasp; round him stand the six others he can be, each a clear outline before the light."""
    place('hero', sky=.20, dark=.36, at=(0, 6, 0)); GRADE.update(vignette=.42, bloom=.3)
    camera((0, -5.7, 1.15), (0, 0, 1.70), lens=31, focus=(0, -.1, 1.4), f=7); frame(.05)
    halo((0, 6, 3.0), 7.4, '#ff4a9c', .85, 1.3)
    for n, x, z, s, f in (('galerin', -2.25, -.05, .84, 8), ('lancerin', 2.2, -.05, .86, -20), ('murarin', -2.2, 2.05, .72, 10), ('cinderin', 2.3, 2.05, .70, -8), ('alarin', -.95, 2.75, .50, 0), ('aurorin', 1.25, 3.5, .50, -4)):
        flat(cast(n, *(('attack', .62) if n == 'alarin' else ('idle', .3)), at=(x, 2.4, z), face=f, size=s, wear=0), shine('#22083a', .5))
    h = cast('masquerin', 'summon', .72, at=(0, 0, 0), face=6, size=1.16, glow=1.2); mid = spot_of(h, 'chest')
    lamp('POINT', mid + Vector((0, -.7, 0)), '#ff70b4', .8, size=.15)
    lamp('AREA', (-2.4, -3.6, 3.0), '#f0e8ff', 3.2, to=(0, 0, 1.2), size=1.5); lamp('SPOT', (0, 3.6, 5.5), '#ffb0d8', 18, to=(0, 0, 1.4), size=.4, angle=40)


@art
def equip():
    """Oathbound Blade: he lifts the great sword, and from the middle to the point it catches fire."""
    place('hero', sky=.10, dark=.3, at=(0, 6, 0)); GRADE.update(vignette=.42, bloom=.34)
    h = hold(cast('aurorin', 'attack', 64 / 30, at=(0, 0, 0), face=10, size=1.0, glow=.35)); rig = h['rig']
    camera((.1, -4.5, 1.4), (-.38, 0, 2.98), lens=29, focus=(0, -.4, 2.3), f=6, roll=-6)
    b = rig.pose.bones['ar_sword']; dg = bpy.context.evaluated_depsgraph_get(); a = (rig.matrix_world @ b.matrix).translation; best = (0, a)
    for o in h['body']:
        if 'ar_sword' in o.vertex_groups:
            g = o.vertex_groups['ar_sword'].index; e = o.evaluated_get(dg)
            for v in o.data.vertices:
                if any(w.group == g and w.weight > .5 for w in v.groups):
                    q = e.matrix_world @ e.data.vertices[v.index].co; best = max(best, ((q - a).length, q), key=lambda k: k[0])
    l, tip = best; d0 = (tip - a).normalized(); d = Vector((-.27, -.10, .95)).normalized(); print('blade', a, l, d0)
    M = rig.matrix_world @ b.matrix; R = d0.rotation_difference(d).to_matrix().to_4x4(); T = Matrix.Translation(a)
    b.matrix = rig.matrix_world.inverted() @ (T @ R @ T.inverted() @ M); bpy.context.view_layer.update()
    at = lambda k: a + d * l * k
    for i in range(7):
        k = .40 + .095 * i; flame(at(k) - d * .08, .62 + .10 * i, .10 + .012 * i, '#ff6a1a', '#ffe0a0', 3.2, 6, i + 2)
    plume([at(k) for k in (.36, .6, .85, 1.05, 1.3)], [.05, .20, .26, .2, .04], air('#ffd98a', '#ff7a20', 3, .6, 1.5, .5, .2), 24)
    halo(at(.85) + Vector((0, .5, 0)), 1.25, '#ff7a28', .7, 2.2)
    lamp('POINT', at(.75) + Vector((.45, -.5, 0)), '#ff9a48', 2.8, size=.25)
    lamp('SPOT', (3.6, 3.6, 5), '#8f7dff', 40, to=(0, 0, 1.9), size=.4, angle=46); lamp('SPOT', (-3.4, 3.4, 3.4), '#ff9a58', 14, to=(0, 0, 2.0), size=.4, angle=46)
    lamp('AREA', (2.8, -3.6, 2.6), '#c0c8ff', 2.4, to=(0, 0, 2.1), size=2)
    sparks(26, (-1.8, -.6, 2.4), (.8, 1, 4.6), '#ff9a40', .009, 7, 2, (0, 0, 1), .3, 2)

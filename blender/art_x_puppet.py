"""The pictures of Puppet with the marionettes of December 25: a dark stage, black lacquer, and one light in cold violet. Where strings are, they are lines of that light and come out of the dark above."""
import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import art_next as show
import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
from art import *
from art_spells import hold
from art_trooper import place
from art_ways import frame
from art_x_hero import cast

VIOLET, PALE = '#b04aff', '#dc9cff'


def line(a, b, r=.011, power=3.2):
    show.thread_(a, b, r, PALE, power)


def hung(h, far=9.0, r=.010, power=2.6):
    """A figure's own strings end in the air above it; here they go on up, out of the picture."""
    rig, W = h['rig'], h['rig'].matrix_world; ends = []
    for b in rig.pose.bones:
        if b.name.startswith('str_'): ends.append((W @ b.tail, W @ b.head)); b.scale = (.001,) * 3
    bpy.context.view_layer.update()
    for at, top in ends: line(at, at + (top - at).normalized() * far, r, power)
    return h


def only(h, bones):
    """Leaves of a figure what hangs on these bones; the rest is taken away."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(h['body']):
        g = {q.index for q in o.vertex_groups if q.name in bones}
        keep = {v.index for v in o.data.vertices if sum(w.weight for w in v.groups if w.group in g) > .5}
        if keep:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); me.transform(e.matrix_world); b = bmesh.new(); b.from_mesh(me)
            bmesh.ops.delete(b, geom=[v for v in b.verts if v.index not in keep], context='VERTS'); b.to_mesh(me); b.free(); link(bpy.data.objects.new('part', me))
        o.hide_render = True


def tips(h, side='R'):
    """The ends of its fingers, where the lines of light begin."""
    W = h['rig'].matrix_world
    return [W @ h['rig'].pose.bones[f'ray{i}.{side}'].head for i in range(4)]


def night(at=(0, 3, -.6), k=.4, dark=.42, open_=12):
    """The stage by night. The painted town is taken away: between the curtains there is only the dark."""
    place('puppet', sky=.07, dark=dark, at=at); show.house(at, k); GRADE.update(vignette=.5, bloom=.34)
    show.trim(lambda x, y, z: y < 22 or abs(x) > open_ or z > 13.5)
    x, y, z = at; Q = [(x - 16, y + 21.6, z - .1), (x + 16, y + 21.6, z - .1), (x + 16, y + 21.6, z + 22), (x - 16, y + 21.6, z + 22)]; mesh(Q, [(0, 1, 2, 3)], solid('#07040c', .95), name='dark')


def seize(h, names, froms, r=.013):
    for n, a in zip(names, froms):
        try: line(a, spot_of(h, n), r, 3.6)
        except StopIteration: print('no bone', n, [b.name for b in h['rig'].pose.bones])


@art
def field_puppet():
    """The Midnight Theatre: the house itself kneels on the stage. All the light there is comes out of its open chest, where three small ones hang."""
    night((0, 4.5, 0), .55)
    h = hung(cast('maestrigon', 'idle', .3, at=(.10, 1.2, 0), face=-4, size=1.85, glow=1.5), r=.014)
    camera((-.7, -7.2, .55), (.0, 0, 2.95), lens=30, focus=(0, .4, 2.6), f=8, roll=2); frame(.02)
    c = spot_of(h, 'body') + Vector((0, -1.3, 1.0))
    lamp('POINT', c + Vector((0, -.9, -.2)), VIOLET, 11, size=.5); halo(c, 2.7, VIOLET, .30, 2)
    lamp('AREA', (-4.5, -4, 6.5), '#b8b4ff', 15, to=(0, 1, 3.6), size=2); lamp('SPOT', (4.5, 5.5, 9), '#c890ff', 90, to=(0, 1, 3.6), size=.5, angle=45); lamp('SPOT', (-4.5, 5.5, 8), '#8a90ff', 70, to=(0, 1, 3.6), size=.5, angle=45)


@art
def way_puppet():
    """Pulled Strings: a great hand of black lacquer reaches down out of the dark; its lines have the leaping lion of the rival by paws, head and hips, and pull him round in the air."""
    night()
    h = cast('trileon', 'attack', .55, at=(.75, .7, -.75), face=-34, size=1.0, glow=.4)
    p = cast('maestrigon', 'idle', .2, at=(0, 0, 0), face=0, size=3.9, glow=.6, tilt=(46, 0)); q = spot_of(p, 'hand.L'); p['root'].location += Vector((-.66, .1, 4.55)) - q; bpy.context.view_layer.update()
    t = tips(p, 'L'); only(p, ('hand.L', 'arm2.L'))
    camera((.5, -6.1, .85), (.0, 0, 2.42), lens=30, focus=(0, .2, 1.9), f=7, roll=-4); frame(.03)
    seize(h, ('fpaw.R', 'fpaw.L', 'head', 'hips') if t[0].x < t[3].x else ('hips', 'head', 'fpaw.L', 'fpaw.R'), t)
    halo((-.2, 6, 3.0), 4.6, VIOLET, .32, 1.6)
    lamp('POINT', (-1.0, .9, 2.9), VIOLET, 2.2, size=.2)
    lamp('AREA', (-3.4, -4.2, 5.2), '#c8c4ff', 4.5, to=(-.6, 0, 3.8), size=1.2); lamp('AREA', (3.0, -4, 2.4), '#e8e0ff', 2.6, to=(.7, .6, 1.2), size=1.4)
    lamp('SPOT', (3.4, 3.5, 6), '#c080ff', 44, to=(-.2, .2, 3.0), size=.4, angle=60); lamp('SPOT', (-4, 3, 5.5), '#8a90ff', 40, to=(-.5, -.2, 3.4), size=.4, angle=50)


@art
def sign_puppet():
    """The Show Goes On: two lions of the rival, of one den, are made to strike each other; behind them the lit stage of the one who holds the lines."""
    night((0, 5.5, -.6), .5)
    g = cast('maestrigon', 'idle', .3, at=(.1, 3.2, .0), face=0, size=1.66, glow=1.4, dark=.7)
    a = cast('trileon', 'attack', .80, at=(-2.55, .1, -.55), face=74, size=.84, glow=.4); b = cast('trileon', 'attack', .74, at=(2.75, .3, -.45), face=-74, size=.84, glow=.4)
    for q in g['rig'].pose.bones:
        if q.name.startswith('ray') and q.name.endswith('L') or q.name.startswith('str_'): q.scale = (.001,) * 3
    bpy.context.view_layer.update()
    camera((-.10, -6.9, .9), (.12, 0, 2.05), lens=34, focus=(0, .4, 1.6), f=8, roll=3); frame(.05)
    for h, x in ((a, -1.6), (b, 1.8)):
        seize(h, ('fpaw.L', 'fpaw.R', 'head'), [Vector((x + d, 1.2, 7)) for d in (-.5, .5, 0)])
    c = spot_of(g, 'body') + Vector((0, -1.1, .9)); lamp('POINT', c + Vector((0, -.7, -.2)), VIOLET, 7, size=.5); halo(c, 2.2, VIOLET, .28, 2)
    lamp('SPOT', (0, -4.5, 8), '#e4e0ff', 26, to=(0, .2, 1.0), size=.3, angle=40); lamp('AREA', (4, 2.5, 3.5), '#c080ff', 11, to=(1, .3, 1.4), size=1.4); lamp('AREA', (-4, 2.5, 3.5), '#8a90ff', 11, to=(-1, .3, 1.4), size=1.4)

"""Pictures for spells, traps and the ten home grounds: small scenes in the same smooth finish as the monsters.
  /opt/blender-venv/bin/python blender/spells.py [name ...] [spp=48 w=728]     -> assets/spells/<name>.webp
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import battle as B
import forge
from forge import ball, block, crystal, extrude, lathe, leaf, plate, ring, rgb, spline, tube

OUT = os.path.join(B.ROOT, 'assets', 'spells')
rnd = np.random.RandomState(4)
TAU = 2 * math.pi
GOLD, BRONZE, BONE, INK = '#f2b840', '#a8713a', '#f3e6cc', '#1d1826'


def put(*gs, hide_shadow=False):
    """Parts to objects. Each keeps its own paint; hard edges come out softly rounded."""
    for g in gs:
        me = forge._to_mesh(g, 'part')
        name = g.mat
        new = name not in bpy.data.materials
        m = forge._material(name)
        if new:
            B.lit(m)
        me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if g.sharp < 180:
            me.set_sharp_from_angle(angle=math.radians(g.sharp))
        o = bpy.data.objects.new('part', me)
        bpy.context.scene.collection.objects.link(o)
        if not name.startswith('fx') and not getattr(g, 'crisp', False):
            B.soften(o)
        o.visible_shadow = not (hide_shadow or name.startswith('fx'))


def disc(r, z=0.0, n=64):
    """A flat floor that faces up."""
    return lathe([(0, z - .02), (r, z - .02), (r, z), (0, z)], n, 1, 30)  # a little thickness: a lathe closes itself, and faces on top of each other turn black


def band(profile, n=96, res=1, sharp=30):
    """An open ring or bowl: a lathe without the lids it puts on open ends."""
    g = lathe(profile, n, res, sharp)
    lids = {i for i in range(len(g.v)) if np.hypot(*g.v[i][:2]) < 1e-6 and not any(p[0] < 1e-5 and abs(p[1] - g.v[i][2]) < 1e-6 for p in profile)}
    g.f = [f for f in g.f if not lids & set(f)]
    return g


def crisp(g):
    g.crisp = True  # flat things such as cards stay exactly as modelled
    return g


def P(g, c0, c1=None, mat='bone', axis='z'):
    g.mat = mat
    return g.grad(c0, c1, axis) if c1 else g.paint(c0)


def G(g, c):
    g.mat = 'glow'
    return g.paint(c)


def sky(low, mid, high, strength=0.8):
    """A smooth evening behind the scene; it also lights it."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    sc.world = w
    nt, N, L = B.nodes(w)
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc, sp, r = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')
    L(tc.outputs['Generated'], sp.inputs[0]); L(sp.outputs['Z'], r.inputs[0]); L(r.outputs[0], bg.inputs['Color'])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, B.rgb(low), 0.55, B.rgb(high)
    x = e.new(0.2); x.color = B.rgb(mid)
    bg.inputs['Strength'].default_value = strength


def sun(d, col='#fff0dc', e=3.5, ang=0.15):
    li = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    li.data.energy, li.data.color, li.data.angle = e, B.rgb(col)[:3], ang
    li.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(li)


def lamp(p, col, e=200, r=0.4):
    li = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT'))
    li.data.energy, li.data.color, li.data.shadow_soft_size, li.location = e, B.rgb(col)[:3], r, p
    bpy.context.scene.collection.objects.link(li)


def look(eye, at, fov=34):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.angle, cam.location = math.radians(fov), eye
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()


def ground(c, r=60, z=0.0, mat='cloth'):
    put(crisp(P(disc(r, z), c, mat=mat)))


def hills(cols, dist=22, h=4, seed=0):
    q = np.random.RandomState(seed)
    for i, c in enumerate(cols):
        for k in range(5):
            x = (k - 2) * dist * .42 + q.uniform(-2, 2)
            put(P(ball((dist * .34, 4, h * q.uniform(.7, 1.2) * (1 + i * .35)), 40, 20).move(x, dist + i * 7, -.6), c, mat='cloth'))


def star(r, n=5, k=.45, t=.2):
    o = [((r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n)) for i in range(2 * n)]
    return plate(o, t, t * .8, rings=5)


def card(w=1.0, face='#7a3fc0'):
    """A playing card with the game's star on it, upright, front to -Y."""
    h = w * 1.45
    o = lambda w, h, r: [(sx * (w / 2 - r) + r * math.cos(a), sz * (h / 2 - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
                         for a in np.radians(np.linspace(a0, a0 + 90, 6))]
    return [crisp(P(extrude(o(w, h, .1 * w), .05 * w, .01), BONE)), crisp(P(extrude(o(w * .84, h * .88, .06 * w), .02 * w, .004).move(0, -.03 * w), face)),
            P(star(w * .3, 8, .5, .03).move(0, -.05 * w), GOLD, mat='metal')]


def group(gs, rot=(0, 0, 0), at=(0, 0, 0), k=1.0):
    return [g.scale(k).rot(*rot).move(*at) for g in gs]


def glowdisc(r, c, at, a=.8):
    """A soft halo that faces the camera."""
    n, v, f, col = 48, [(0, 0, 0)], [], [(*rgb(c), a)]
    for q, al in ((.35, a * .5), (.7, a * .15), (1, 0)):
        v += [(r * q * math.cos(t), 0, r * q * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]
        col += [(*rgb(c), al)] * n
    f += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(2):
        f += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]
    return forge.Geo(v, f, col, mat='fx').move(*at)


def tufts(c0, c1, n, r0, r1, h=.35, seed=1):
    q = np.random.RandomState(seed)
    for _ in range(n):
        a, r = q.uniform(0, TAU), q.uniform(r0, r1)
        for k in range(3):
            put(P(leaf(h * q.uniform(.8, 1.2), h * .3, .02, .01, .4, .2).rot(q.uniform(-20, 20), 0, k * 120 + q.uniform(0, 60)).move(r * math.cos(a), r * math.sin(a), 0), c0, c1, 'cloth'))


# ================================================================ the ten home grounds

def field_dragon():
    sky('#ff8a3c', '#c2402e', '#2a1230', .7); sun((.5, .9, -.7), '#ffb070', 2.6)
    ground('#3a2430')
    put(G(disc(5.6, .06).move(0, 4, 0), '#ff7a1c'), G(ring(4.0, .16, 64, 8).scale(1, 1, .3).move(0, 4, .1), '#ffd24a'))
    lamp((0, 4, 2), '#ff7a2a', 900, 2)
    for i, a in enumerate(np.linspace(0, TAU, 15, endpoint=False)):  # basalt round the lake
        if math.sin(a) < -.35:
            continue
        h = 1.0 + .9 * (i % 3) + (2.6 if math.sin(a) > .3 else 0)
        put(P(tube([(0, 0, -.5), (0, 0, h * .6), (0, 0, h)], [1.15, 1.0, .75], 6, 3, 'round', sharp=30).move(6.7 * math.cos(a), 4 + 6.4 * math.sin(a), 0), '#2d1c2b', '#6d4450', 'bone'))
    put(P(lathe([(9, -1), (5, 6), (2.6, 10.5), (2.2, 10.2), (0, 9)], 48, 3).move(2, 32, 0), '#3b1c30', '#8d3a34', 'cloth'), G(ball((2.1, 2.1, .5), 32, 12).move(2, 32, 10.2), '#ffb03a'))
    for k in range(4):  # nest
        put(P(ring(1.75 - k * .05, .24, 48, 10).rot(6 * math.sin(k * 2), 6 * math.cos(k * 2), 0).move(0, -1.2, .25 + k * .27), '#4d2f2a', '#9c6238', 'bone'))
    for x, y, c0, c1, s in ((-.75, -1.35, '#8f1f22', '#ff7a4a', 1), (.7, -1.5, '#0e6a66', '#7ff0d8', .94), (.05, -.6, '#a8761a', '#ffe07a', 1.12)):
        egg = lathe([(0, 0), (.42, .12), (.6, .5), (.5, 1.0), (.24, 1.36), (0, 1.46)], 32, 4).scale(s)
        put(P(egg.rot(0, x * 12, 0).move(x, y, .75), c0, c1, 'gem'))
    for _ in range(26):
        put(G(ball(rnd.uniform(.03, .08), 10, 6).move(rnd.uniform(-5, 5), rnd.uniform(0, 7), rnd.uniform(1, 8)), '#ffc04a'))
    look((0, -9.5, 4.6), (0, 1.5, 2.4), 40)


def field_magician():
    sky('#f0a8d8', '#6a4bc0', '#160f3a', .8); sun((.6, .8, -.6), '#ffd8f0', 2.8)
    body = lathe([(1.7, -3), (1.35, 0), (1.2, 3.6), (1.75, 4.1), (1.75, 6.4), (1.3, 6.8)], 40, 3)
    put(P(body, '#5a3f9c', '#cfc0f4', 'bone'))
    for z, r in ((3.9, 1.8), (6.5, 1.82), (.4, 1.42)):
        put(P(ring(r, .12, 48, 10).move(0, 0, z), GOLD, mat='metal'))
    put(P(lathe([(2.1, 6.7), (1.2, 8.0), (.5, 9.8), (0, 11.4)], 40, 4), '#2f2270', '#7a4fd0', 'bone'), P(ball(.22, 16, 10).move(0, 0, 11.5), GOLD, mat='metal'))
    put(G(lathe([(0, 0), (1.18, 0), (1.18, .08), (0, .08)], 48).rot(90).move(0, -1.72, 5.25), '#fff0c0'), P(ring(1.22, .11, 48, 10).rot(90).move(0, -1.76, 5.25), GOLD, mat='metal'))
    for i in range(12):
        a = i * TAU / 12
        put(P(block((.07, .05, .2 if i % 3 else .32), bevel=.01).rot(0, math.degrees(a), 0).move(.95 * math.sin(a), -1.84, 5.25 + .95 * math.cos(a)), INK))
    put(P(leaf(.62, .16, .04, .02).rot(0, 40).move(0, -1.9, 5.25), INK), P(leaf(.85, .13, .04, .02).rot(0, -62).move(0, -1.92, 5.25), INK), P(ball(.1, 12, 8).move(0, -1.92, 5.25), GOLD, mat='metal'))
    for z, a in ((.9, -30), (2.4, 20)):
        put(G(plate([(-.22, 0), (.22, 0), (.22, .5), (0, .85), (-.22, .5)], .06, .02).rot(0, 0, a).move(1.36 * math.sin(math.radians(a)), -1.36 * math.cos(math.radians(a)), z), '#ffd98a'))
    for R, t, c in ((3.3, (62, 0, 20), GOLD), (4.1, (75, 0, -30), '#b9a6ff')):
        put(P(ring(R, .07, 96, 8).rot(*t).move(0, 0, 5.2), c, mat='metal'))
    for x, y, z, r in ((-4.3, 2, 1.6, 1.3), (4.4, 1, 3.2, 1.0), (3.4, -1.5, -.8, .9), (-3.4, -1.6, 6.8, .7)):  # floating islands
        put(P(lathe([(0, -1.5), (.55, -.7), (1, 0), (.9, .14), (0, .2)], 32, 3).scale(r).move(x, y, z), '#5b4a8c', '#a48fd8', 'bone'), P(ball((r * .92, r * .92, .16 * r), 32, 10).move(x, y, z + .16 * r), '#7fe0b0', mat='cloth'),
            P(crystal(.2 * r, .95 * r, 6, seed=3).move(x, y, z + .2 * r), '#ff9ae0', '#fff0ff', 'gem'))
    for _ in range(34):
        x, z = rnd.uniform(-9, 9), rnd.uniform(-3, 13)
        put(G(star(rnd.uniform(.05, .13), 4, .35, .02).move(x, 14, z), '#fff3c8'))
    for i in range(13):
        put(P(ball((rnd.uniform(1.5, 2.8), 1.4, rnd.uniform(.7, 1.1)), 28, 14).move(-9 + i * 1.5, 1 + 3 * (i % 2), -3.1), '#d9b8f0', '#ffffff', 'cloth'))
    look((0, -15, 5.2), (0, 0, 4.4), 42)


def field_fish():
    sky('#0b5a78', '#1f9ab8', '#9af0e4', .75); sun((.2, .5, -1), '#d8fff4', 3.2)
    ground('#d8c79a')
    for i in range(9):  # sand waves
        put(P(tube([(-12, -4 + i * 2.1, 0), (-4, -3.6 + i * 2.1, .05), (4, -4.2 + i * 2.1, .05), (12, -3.8 + i * 2.1, 0)], .16, 10, 8), '#e6d8ae', mat='cloth'))
    for x, y, h, tip, turn in ((2.0, 4.2, 4.6, 5, 0), (4.3, 5.4, 5.4, -4, 0), (-3.6, 6.4, 3.0, -9, 0), (.2, 8.2, 5.2, 0, 0)):  # a drowned temple
        have = set(bpy.data.objects); column(0, 0, h, .52, '#5a9a94', '#e8f4dc')
        for o in set(bpy.data.objects) - have:
            o.rotation_euler, o.location = (0, math.radians(tip), 0), (x, y, -.25)
    put(P(block((4.4, 1.1, .7), bevel=.1).rot(0, 11, 0).move(3.3, 4.8, 5.45), '#5a9a94', '#e8f4dc'), P(block((2.6, 1.0, .7), bevel=.1).rot(0, -14, 24).move(-3.0, 3.6, .3), '#5a9a94', '#d8ead0'))
    def coral(x, y, c0, c1, k=1.0, n=6, seed=0):
        q = np.random.RandomState(seed)
        for i in range(n):
            a = i * TAU / n + q.uniform(-.2, .2); h = k * q.uniform(1.0, 1.8)
            put(P(tube([(0, 0, 0), (.25 * k * math.cos(a), .25 * k * math.sin(a), h * .5), (.62 * k * math.cos(a), .62 * k * math.sin(a), h)], [.17 * k, .15 * k, .2 * k], 14, 6).move(x, y, 0), c0, c1, 'skin'))
    coral(-3.0, .2, '#c02a5a', '#ff9ab0', 1.3, 7, 1); coral(3.5, -1.0, '#d86a1a', '#ffd27a', 1.0, 6, 2); coral(-1.7, 3.6, '#6a35b8', '#d6a8ff', 1.7, 7, 3); coral(4.8, 3.4, '#c02a5a', '#ffb0c0', 1.9, 7, 4)
    for x, y, r, c in ((-1.5, -1.5, .62, '#ffb04a'), (1.6, -1.9, .5, '#ff7a8a'), (-4.4, 2.6, .9, '#39c8b0')):
        put(P(ball((r, r, r * .72), 36, 18).move(x, y, r * .35), c, '#fff0d8', 'skin'))
    put(P(lathe([(0, 0), (.9, .1), (1.2, .45), (1.25, .5), (1.1, .5), (.7, .25), (0, .2)], 40, 3).move(0, -2.3, 0), '#e8a8c0', '#fff0f4'), P(ball(.36, 28, 16).move(0, -2.3, .56), '#fffaf0', mat='gem'))
    for i in range(7):
        x, y, z = [(-2.6, 0, 4.2), (-1.7, 1, 4.9), (-3.4, 1, 5.2), (2.6, -1, 5.6), (-.4, 2, 6.0), (3.4, 0, 6.3), (-2.3, 2, 6.3)][i]
        c = ('#ffd23a', '#ff8a3a')[i % 2]
        put(P(ball((.36, .12, .22), 24, 14).move(x, y, z), c, '#fff6d8', 'skin'), P(leaf(.3, .34, .03, .01, .75).rot(0, 90).move(x + .28, y, z), c), G(ball(.035, 10, 8).move(x - .22, y - .1, z + .05), INK))
    for i in range(18):
        put(P(ball(rnd.uniform(.05, .15), 16, 10).move(rnd.uniform(-4, 4), rnd.uniform(-1, 3), rnd.uniform(1.5, 7.5)), '#c8fff8', mat='gem'))
    look((0, -9.6, 3.2), (0, 1, 3.0), 44)


def field_tech():
    sky('#14306a', '#0c1540', '#05060f', .9); sun((.8, .7, -.5), '#dff0ff', 3.6)
    put(P(ball(9, 72, 40).move(5, 24, -5.5), '#0e4aa0', '#58d8e8', 'skin'), P(ring(12.4, .5, 128, 8).scale(1, 1, .12).rot(24, 14, 0).move(5, 24, -5.5), '#8fd0ff', mat='metal'))
    put(P(lathe([(0, 0), (4.6, 0), (5.0, -.2), (4.6, -.8), (2, -1.6), (0, -1.8)], 8, 1, 30).rot(0, 0, 22.5).move(0, 1, 0), '#5a6884', '#eaf0fa', 'metal'))
    put(G(ring(3.7, .07, 8, 6).rot(0, 0, 22.5).move(0, 1, .04), '#29e6ff'), G(ring(1.5, .06, 64, 6).move(0, 1, .04), '#ff3fa8'), P(disc(1.3, .02).move(0, 1, .02), '#1c2646'))
    for a in range(8):
        t = math.radians(a * 45 + 22.5); x, y = 4.6 * math.cos(t), 1 + 4.6 * math.sin(t)
        put(P(tube([(0, 0, -.2), (0, 0, .7), (0, 0, 1.5)], [.24, .2, .13], 16, 3).move(x, y, 0), '#9fb0cc', '#ffffff', 'bone'), G(ball((.2, .2, .26), 20, 12).move(x, y, 1.72), '#29e6ff'))
    for s in (-1, 1):  # gantry arms
        put(P(tube([(s * 5.2, 3, -1), (s * 5.4, 3.4, 3.2), (s * 3.2, 3.8, 6.2), (s * .9, 4, 6.7)], [.5, .42, .36, .3], 16, 8), '#6d7c9c', '#f4f8ff', 'bone'),
            G(tube([(s * 4.92, 2.62, 0), (s * 5.0, 3.0, 3.1), (s * 2.95, 3.45, 5.85), (s * .9, 3.7, 6.4)], .06, 8, 8), '#ff8a2a'))
    put(P(lathe([(0, 0), (.9, .3), (1.1, 1), (.8, 1.6), (0, 1.8)], 40, 3).move(0, 4, 5.8), '#ff8a2a', '#ffe0b8', 'bone'), G(ball((.5, .2, .3), 24, 12).move(0, 3, 6.7), '#29e6ff'))
    ship = [P(lathe([(0, 2.1), (.35, 1.4), (.6, .3), (.5, -.9), (.3, -1.2), (0, -1.2)], 32, 3), '#e8eef8', mat='bone'), P(ball((.3, .24, .5), 24, 14).move(0, -.42, .75), '#1f6fe0', mat='gem'), G(ball((.28, .28, .2), 20, 10).move(0, 0, -1.25), '#ff8a2a')]
    ship += [P(plate([(0, .5), (1.25, -.7), (1.25, -1.1), (0, -.7)], .12, .03).move(.3, 0, 0).scale(s, 1, 1), '#ff7a1a', mat='bone') for s in (1, -1)]
    put(*group(ship, (0, 0, 0), (0, 1, 2.6), 1.05))
    put(G(lathe([(0, 0), (.32, .12), (0, 1.0)], 24, 3).rot(180).move(0, 1, 1.25), '#ffd27a')); lamp((0, 1, 1), '#ffa050', 120)
    for _ in range(40):
        put(G(ball(rnd.uniform(.02, .06), 8, 6).move(rnd.uniform(-14, 14), 20, rnd.uniform(-2, 17)), '#ffffff'))
    look((0, -10.5, 5.6), (0, 2, 2.7), 42)


def field_sports():
    sky('#f0884a', '#5a4a9c', '#141a3e', .7); sun((.3, .8, -.8), '#fff4e0', 2.6)
    ground('#2f7a44', z=-.03)
    put(P(disc(6.0, 0, 96).scale(1.15, 1, 1).move(0, 3, .0), '#3fa648', mat='cloth'))
    for i in range(-3, 4, 2):
        put(P(block((1.72, 9.2 - abs(i) * .9, .02), bevel=0).move(i * 1.72, 3, .02), '#57c25c', mat='cloth'))
    white = lambda g: G(g, '#f4fff0')
    put(white(ring(1.5, .05, 64, 6).scale(1, 1, .3).move(0, 3, .05)), white(block((11, .09, .03), bevel=0).move(0, 3, .05)), white(ball((.14, .14, .04), 16, 8).move(0, 3, .06)))
    cols = ['#e8482e', '#f2b840', '#2f6fd0', '#f4efe4']
    for k in range(7):  # stands
        r, z = 6.3 + k * .62, .35 + k * .55
        put(far(P(band([(r, z - .6), (r + .62, z - .6), (r + .62, z), (r, z), (r, z - .6)]).scale(1.15, 1, 1).move(0, 3, 0), '#3a3560', '#8078b8', 'cloth'), 1.5))
        n = 46 + k * 3
        for i in range(n):  # the crowd, as neat rows of round heads
            a = (i + .5 * (k % 2)) * TAU / n
            if 3 + (r + .3) * math.sin(a) > 1.7:
                put_batch(cols[(i // 4 + k) % 4], (1.15 * (r + .3) * math.cos(a), 3 + (r + .3) * math.sin(a), z + .2))
    flush_batch()
    for x, y in ((-9.6, 8), (9.6, 8), (-5.2, 13.6), (5.2, 13.6)):  # floodlights
        put(P(tube([(x, y, 0), (x, y, 5), (x * .97, y - .2, 9.4)], [.24, .2, .15], 14, 4), '#8a90b0', '#e8ecf8', 'metal'), P(block((2.4, .3, 1.5), bevel=.12).move(x * .97, y - .3, 10), '#4a4f70', mat='bone'))
        for u in (-.72, 0, .72):
            for w in (-.34, .34):
                put(G(ball((.29, .12, .27), 20, 10).move(x * .97 + u, y - .5, 10 + w), '#fffbe0'))
        put(glowdisc(3.4, '#fff2c0', (x * .97, y - .9, 10), .5)); lamp((x * .8, y - 2, 9), '#fff2d8', 500, 1)
    put(P(lathe([(0, 0), (.5, .02), (.62, .16), (.2, .34), (.16, .8), (.5, 1.2), (.78, 1.9), (.7, 1.92), (0, 1.7)], 40, 4).scale(1.15).move(0, -2.0, .2), '#c07a14', '#ffe07a', 'metal'))
    for s in (-1, 1):
        put(P(tube([(s * .72, 0, 1.95), (s * 1.25, 0, 1.9), (s * 1.12, 0, 1.35), (s * .48, 0, 1.2)], .075, 12, 8).scale(1.15).move(0, -2.0, .2), '#ffd24a', mat='metal'))
    put(P(star(.36, 5, .45, .08).move(0, -2.86, 1.95), '#fff6d8', mat='metal'), P(lathe([(0, 0), (1.1, 0), (1.1, .2), (0, .2)], 40, 1, 40).move(0, -2, 0), '#2a2450'))
    look((0, -12.5, 6.0), (0, 2, 3.4), 44)


BATCH = {}


def far(g, y=0.0):
    g.f = [f for f in g.f if np.mean([g.v[i][1] for i in f]) > y]
    return g


def put_batch(c, p):
    BATCH.setdefault(c, []).append(p)


def flush_batch(r=.2):
    for c, ps in BATCH.items():
        b, vs, fs = ball(r, 10, 7), [], []
        for i, p in enumerate(ps):
            vs.append(b.v + p); fs += [tuple(q + i * len(b.v) for q in f) for f in b.f]
        put(P(forge.Geo(np.vstack(vs), fs, sharp=180), c, mat='skin'))
    BATCH.clear()


def column(x, y, h, r=.5, c0='#d8c8a8', c1='#fffaf0'):
    k = 20
    sec = [((1 if i % 2 else .88) * math.cos(i * TAU / (2 * k)), (1 if i % 2 else .88) * math.sin(i * TAU / (2 * k))) for i in range(2 * k)]
    put(P(tube([(x, y, .4), (x, y, h * .5), (x, y, h)], [r, r * .97, r * .85], res=2, cap='flat', section=sec), c0, c1, 'bone'),
        P(lathe([(0, 0), (r * 1.5, 0), (r * 1.5, .18), (r * 1.2, .4), (0, .4)], 32, 1, 50).move(x, y, 0), c0, c1), P(ring(r * 1.02, .09, 32, 8).move(x, y, h - .08), GOLD, mat='metal'),
        P(lathe([(0, 0), (r * .9, 0), (r * 1.35, .3), (r * 1.4, .5), (0, .5)], 32, 1, 50).move(x, y, h), c0, c1))


def field_myth():
    sky('#ffe0a0', '#f0a87a', '#5a78c8', .85); sun((.55, .85, -.7), '#ffe6b8', 3.6)
    ground('#e0cda4')
    for i in range(9):
        put(P(block((9.4 - i * .42, 1.0, .44), bevel=.05).move(0, -1.4 + i * .8, .22 + i * .4), '#e6d2ac', '#fff8e8', 'bone'))
        put(P(block((2.0, .82, .03), bevel=0).move(0, -1.44 + i * .8, .455 + i * .4), '#a83232', mat='cloth'))
        put(P(block((2.0, .03, .4), bevel=0).move(0, -1.915 + i * .8, .25 + i * .4), '#8c2430', mat='cloth'))
    top = 3.85
    put(P(block((10, 6, .5), bevel=.06).move(0, 8.8, top - .25), '#e6d2ac', '#fff8e8'))
    for x in (-3.5, -1.95, 1.95, 3.5):
        bpy.context.view_layer.update(); n0 = set(bpy.data.objects); column(x, 7.4, 4.3, .46)
        for o in set(bpy.data.objects) - n0:
            o.location.z += top
    put(P(block((9, 2.2, .7), bevel=.08).move(0, 7.6, top + 5.15), '#e6d2ac', '#fff8e8'), P(block((9.1, .1, .2), bevel=.03).move(0, 6.5, top + 5.1), GOLD, mat='metal'),
        P(plate([(-4.9, 0), (4.9, 0), (0, 2.1)], 1.6, .02, sharp=30).move(0, 7.4, top + 5.5), '#e6d2ac', '#fff8e8'))
    put(G(ball((1.35, .5, 1.35), 48, 24).move(0, 8.6, top + 2.7), '#fff0b0'), P(ring(1.55, .15, 64, 10).rot(90).move(0, 8.2, top + 2.7), GOLD, mat='metal'), glowdisc(4, '#ffe08a', (0, 7.9, top + 2.7), .6))
    for i in range(16):
        a = i * 22.5
        put(P(leaf(.75 if i % 2 else 1.05, .34, .08, .04, .3).move(0, 0, 1.72).rot(0, a, 0).move(0, 8.2, top + 2.7), GOLD, mat='metal'))
    lamp((0, 6, top + 2.7), '#ffd070', 350, 1)
    for s in (-1, 1):
        put(P(lathe([(0, 0), (.55, 0), (.4, .2), (.3, 1.3), (.75, 1.75), (.85, 2.0), (.7, 2.0), (0, 1.8)], 32, 3).move(s * 3.6, -2.6, 0), '#a8641a', '#ffd86a', 'metal'))
        for k in range(5):
            a = k * TAU / 5
            put(G(lathe([(0, 0), (.2, .22), (.12, .55), (0, .95)], 16, 3).rot(12 * math.cos(a), 12 * math.sin(a), 0).move(s * 3.6 + .28 * math.cos(a), -2.6 + .28 * math.sin(a), 1.9), ('#ffb03a', '#ff7a2a')[k % 2]))
        lamp((s * 3.4, -3, 2.8), '#ff9a4a', 90)
        for x, y, z, r in ((s * 8, 16, 3, 2.6), (s * 11, 18, 5, 2.2), (s * 6, 20, 1.6, 2.4)):
            put(P(ball((r * 1.7, r, r * .7), 32, 16).move(x, y, z), '#ffd8b8', '#ffffff', 'cloth'))
    look((0, -13, 4.4), (0, 3, 4.6), 42)


def stone_grave(x, y, k=1.0, a=0, c='#8fa8a4'):
    o = [(-.6, 0), (.6, 0), (.6, 1.0)] + [(.6 * math.cos(t), 1.0 + .6 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 11)] + [(-.6, 1.0)]
    put(*group([P(extrude(o, .32, .06), '#5a7474', '#c8dcd6'), P(ring(.27, .045, 32, 8).rot(90).move(0, -.18, 1.05), '#3f5a5c'), P(block((1.6, .8, .26), bevel=.06).move(0, 0, .1), '#5a7474', '#9fb8b2')], (0, 0, a), (x, y, 0), k))


def lantern(x, y, z, c='#5cf0d0', k=1.0, pole=True):
    gs = [G(ball((.24, .24, .32), 24, 14), c), P(lathe([(0, .62), (.1, .52), (.4, .36), (.36, .3), (0, .3)], 24, 2), BRONZE, mat='metal'), P(lathe([(0, -.42), (.3, -.42), (.34, -.3), (0, -.3)], 24, 1), BRONZE, mat='metal')]
    gs += [P(tube([(.32 * math.cos(t), .32 * math.sin(t), -.32), (.36 * math.cos(t), .36 * math.sin(t), 0), (.32 * math.cos(t), .32 * math.sin(t), .33)], .025, 8, 3), BRONZE, mat='metal') for t in np.linspace(0, TAU, 6, endpoint=False)]
    put(*group(gs, at=(x, y, z), k=k)); put(glowdisc(1.5 * k, c, (x, y - .5, z), .45)); lamp((x, y - .6, z), c, 60 * k)
    if pole:
        put(P(tube([(x + .75 * k, y, 0), (x + .75 * k, y, z + .5 * k), (x + .55 * k, y, z + 1.0 * k), (x, y, z + 1.0 * k), (x, y, z + .6 * k)], .055 * k, 12, 6), '#4a3a34', '#9c7a52', 'metal'))


def field_undead():
    sky('#3f8f8c', '#1f3f5c', '#0b0f24', .75); sun((-.4, .8, -.7), '#c8f4ff', 2.0)
    ground('#32564f'); hills(['#27504e', '#1d3c48'], 17, 3)
    put(G(ball(3.0, 64, 32).move(-3.4, 30, 14), '#e8fff0'), glowdisc(8, '#9ff0dc', (-3.4, 28, 14), .45))
    for x, y, k, a in ((-2.7, -1.2, 1.15, 10), (.2, 0, 1.4, -4), (2.9, -.6, 1.1, -14), (-4.4, 2.6, 1.2, 6), (-1.4, 3.4, 1.1, -5), (2.1, 3.2, 1.25, 8), (4.7, 2.7, 1.15, -8), (.4, 6.4, 1.2, 3), (-3.4, 6.6, 1.2, 9), (4.0, 6.8, 1.2, -6)):
        stone_grave(x, y, k, a)
    tree = [([(4.4, 5, -.2), (4.2, 5, 2.2), (4.7, 5, 4.4), (4.1, 5, 6.4)], [.62, .42, .34, .22]), ([(4.6, 5, 4.0), (3.0, 4.8, 5.4), (1.4, 4.6, 5.9), (.6, 4.6, 5.4)], [.26, .2, .13, 0]), ([(4.5, 5, 4.8), (5.8, 5, 6.2), (7.2, 5, 6.4)], [.24, .16, 0]), ([(4.2, 5, 6.2), (3.2, 5, 7.4), (3.4, 5, 8.6)], [.22, .13, 0]), ([(4.15, 5, 6.2), (5.0, 5, 7.6), (4.7, 5, 8.8)], [.2, .12, 0]), ([(2.6, 4.75, 5.6), (2.0, 4.7, 6.8), (1.2, 4.7, 7.2)], [.15, .1, 0])]
    for p, r in tree:
        put(P(tube(p, r, 16, 8), '#3a2f4a', '#8c7ca4', 'skin'))
    lantern(-3.9, -.6, 2.4, k=1.2); lantern(1.4, 4.4, 4.2, k=.95, pole=False); put(P(tube([(1.4, 4.4, 4.75), (1.5, 4.5, 5.9)], .03, 8, 2), BRONZE, mat='metal'))
    for i in range(12):
        put(P(tube([(-7 + i * 1.25, 9.5, 0), (-7 + i * 1.25, 9.5, 2.0), (-7 + i * 1.25, 9.5, 2.7)], [.09, .09, 0], 10, 3), '#26303f', '#5f7488', 'metal'))
    for z in (.7, 1.8):
        put(P(tube([(-8, 9.5, z), (8, 9.5, z)], .06, 8, 2), '#3a4a5c', mat='metal'))
    tufts('#2d6a5a', '#7fd8b0', 26, 1.6, 7, .42)
    look((0, -9.4, 3.6), (0, 2, 2.9), 44)


def flower(x, y, h, r, c0, c1, n=8, heart='#ffd24a'):
    put(P(tube([(x, y, 0), (x + .12, y, h * .5), (x, y, h)], .07 * r + .03, 12, 6), '#2f7a34', '#7fd05a', 'skin'))
    for k in range(2):
        for i in range(n):
            put(P(leaf(r * (1 - .25 * k), r * .62, .05, .02, .62, .22).rot(58 - 22 * k, 0, 360 / n * (i + .5 * k)).move(x, y, h), c0, c1, 'skin'))
    put(P(ball((r * .3, r * .3, r * .2), 24, 14).move(x, y, h + .08), heart, mat='skin'))
    for s in (-1, 1):
        put(P(leaf(h * .42, h * .2, .04, .02, .5, .3).rot(50, 0, 90 * s + 20).move(x, y, h * .25), '#2f7a34', '#8fe06a', 'skin'))


def field_garden():
    sky('#e8ffd0', '#a8e8d8', '#5ab0e0', .9); sun((.5, .8, -.9), '#fff6d8', 3.4)
    ground('#7cc65a'); hills(['#58b060', '#7cc890'], 20, 3.4, 2)
    R = 5.2
    for i in range(10):  # the glasshouse
        a = i * math.pi / 10 + .15
        put(P(tube([(R * math.cos(t) * math.cos(a), 6 + R * math.cos(t) * math.sin(a), 1.2 + R * math.sin(t)) for t in np.linspace(0, math.pi, 17)], .09, 10, 2), '#e8f4ec', mat='metal'))
    for t in (0, .42, .84, 1.2):
        put(P(ring(R * math.cos(t), .09, 72, 8).move(0, 6, 1.2 + R * math.sin(t)), '#e8f4ec', mat='metal'))
    dome = ball(R * .985, 60, 30).move(0, 6, 1.2); dome.mat = 'fx'; dome.paint('#c8fff4', .16); put(dome)
    put(P(band([(R + .12, 0), (R + .12, 1.2), (R - .2, 1.2), (R - .2, 0)], 72).move(0, 6, 0), '#c8a078', '#f4dcc0'), P(ball(.3, 20, 12).move(0, 6, 1.4 + R), GOLD, mat='metal'))
    put(P(tube([(0, 6, 0), (.2, 6, 2), (0, 6, 3.4)], [.42, .3, .26], 16, 6), '#7a5030', '#b88a58', 'skin'))
    for x, y, z, r in ((0, 6, 4.3, 1.5), (-1.3, 5.7, 3.7, 1.05), (1.3, 5.8, 3.8, 1.1), (.2, 5.2, 5.2, .9)):
        put(P(ball(r, 40, 24).move(x, y, z), '#2f9a48', '#b8f07a', 'skin'))
    for i in range(12):
        a, b = rnd.uniform(0, TAU), rnd.uniform(-.2, 1)
        put(P(ball(.17, 16, 10).move(1.75 * math.cos(a), 5.2 - abs(math.sin(a)), 4.2 + b), '#ff6a4a', mat='skin'))
    flower(-2.6, -1.2, 2.5, 1.25, '#e02a6a', '#ffb8d0'); flower(2.7, -.9, 3.0, 1.35, '#6a3ad0', '#d8b8ff'); flower(.2, -2.4, 1.4, .95, '#ff8a2a', '#ffe48a'); flower(-4.4, 1.6, 2.9, 1.1, '#ffffff', '#ffe8f4'); flower(4.7, 1.8, 2.3, 1.05, '#ff5a4a', '#ffd0b0')
    tufts('#3a9a44', '#c0f080', 34, 2, 7, .55, 6)
    look((0, -9.8, 4.0), (0, 2, 3.0), 44)


def field_dino():
    sky('#ffd08a', '#f08a5a', '#6a4a8c', .85); sun((.7, .7, -.6), '#ffe0b0', 3.4)
    ground('#d8955a')
    bands = ['#b84a30', '#e88a4a', '#a83c34', '#f0b070', '#c85a38', '#f4c890', '#b04434']
    def mesa(x, y, r, n, s=.75, q=0):
        for i in range(n):
            k = 1 - .045 * i + .05 * math.sin(i * 2.1 + q)
            put(P(lathe([(0, 0), (r * k, 0), (r * k * 1.03, s * .5), (r * k, s), (0, s)], 36, 3).scale(1, .8, 1).move(x, y, i * s), bands[(i + q) % 7], mat='cloth'))
    mesa(-6.4, 9, 2.9, 10, .8); mesa(6.6, 10, 3.2, 12, .8, 2); mesa(-1.2, 24, 3.6, 8, 1, 3); mesa(12, 22, 4, 9, 1, 1); mesa(-13, 20, 4, 8, 1, 4)
    put(G(ball(2.3, 56, 28).move(2.6, 36, 8.2), '#fff0b8'), glowdisc(7, '#ffd890', (2.6, 34, 8.2), .5))
    for i in range(6):  # a cathedral of ribs
        y, k = 1.2 + i * 1.45, 1 - .06 * abs(i - 2)
        for s in (-1, 1):
            put(P(tube([(0, y, 4.7 * k), (s * 1.5 * k, y, 4.6 * k), (s * 2.6 * k, y - .1, 3.0 * k), (s * 2.3 * k, y - .3, 1.0), (s * 1.6 * k, y - .4, -.1)], [.24, .25, .23, .18, .1], 16, 8), '#d8c098', '#fffaec', 'bone'))
        put(P(ball((.42, .52, .4), 24, 14).move(0, y, 4.75 * k), '#e8d4b0', '#fffaec'), P(leaf(.8, .4, .16, .06, .3).move(0, y, 5.0 * k), '#d8c098', '#fffaec'))
    sk = [P(ball((.95, 1.25, .8), 40, 24), '#e0caa0', '#fffaec'), P(ball((.62, .95, .42), 32, 18).move(0, -1.25, -.25), '#e0caa0', '#fffaec')]
    sk += [P(ball((.27, .16, .3), 24, 14).move(s * .5, -.98, .22), '#3a2430') for s in (-1, 1)] + [P(ball((.09, .08, .12), 12, 8).move(s * .2, -2.1, -.1), '#3a2430') for s in (-1, 1)]
    sk += [P(tube([(s * .55, -.3, .5), (s * .95, -.7, 1.15), (s * .9, -1.4, 1.5)], [.22, .16, 0], 14, 8), '#d8c098', '#fffdf4') for s in (-1, 1)]
    sk += [P(lathe([(0, 0), (.08, .02), (.05, .2), (0, .32)], 12, 2).rot(180).move(.58 * math.sin(t), -1.25 - .85 * math.cos(t), -.42), '#fffdf4') for t in np.linspace(-1.3, 1.3, 9)]
    put(*group(sk, (0, 0, 24), (-1.35, -2.4, .82), .95))
    for x, y, h in ((3.9, -1.0, 3.1), (-5.0, 2.4, 3.7)):
        put(P(tube([(x, y, 0), (x + .3, y, h * .5), (x + .1, y, h)], [.26, .19, .16], 14, 6), '#8a5a34', '#c89058', 'skin'))
        for i in range(9):
            put(P(leaf(1.75, .5, .04, .03, .45, .42).rot(68, 0, i * 40).move(x + .1, y, h), '#2f8a4a', '#b0e070', 'skin'))
    look((0, -10.2, 3.6), (0, 2, 3.0), 44)


def roof(x, y, z, w, d, h, c0='#27304f', c1='#5f74a8'):
    """A sweeping tiled roof: even ribs between two curved eaves."""
    n = max(8, int(w / .42))
    prof = lambda t: (d * (1 - t), h * (t ** 1.7) + .0)
    for s in (-1, 1):
        rows = [[(x + u * w / 2 * (1 - .3 * t) , y + s * prof(t)[0], z + prof(t)[1] + .22 * abs(u) ** 4 * (1 - t)) for u in np.linspace(-1, 1, 17)] for t in np.linspace(0, 1, 9)]
        put(P(forge.loft(rows, 1, 1, .12), c0, c1, 'bone'))
        for i in range(n + 1):
            u = -1 + 2 * i / n
            put(P(tube([(x + u * w / 2 * (1 - .3 * t), y + s * prof(t)[0], z + prof(t)[1] + .22 * abs(u) ** 4 * (1 - t) + .05) for t in np.linspace(0, 1, 6)], .075, 8, 2), c0, c1, 'bone'))
        put(P(tube([(x + u * w / 2, y + s * d, z + .22 * abs(u) ** 4 + .02) for u in np.linspace(-1, 1, 9)], .11, 10, 3), GOLD, mat='metal'))
    put(P(tube([(x - w * .36, y, z + h + .3), (x - w * .3, y, z + h + .1), (x + w * .3, y, z + h + .1), (x + w * .36, y, z + h + .3)], .15, 12, 5), GOLD, mat='metal'))


def field_shadow():
    sky('#7a5ab0', '#2c2a68', '#0c0c26', .8); sun((-.5, .7, -.8), '#cfd8ff', 2.4)
    put(G(ball(4.6, 72, 36).move(2.0, 34, 11.5), '#fff4d8'), glowdisc(11, '#ffe8c0', (2, 32, 11.5), .4))
    roof(0, 0, 0, 11, 3.0, 2.1)
    put(P(block((5.4, 3.6, 2.6), bevel=.05).move(-1.2, 7.6, 2.2), '#f0e4d0', mat='cloth')); roof(-1.2, 7.6, 3.5, 7.6, 3.0, 1.7)
    put(P(block((3.4, 2.6, 2.0), bevel=.05).move(-1.2, 7.6, 6.0), '#f0e4d0', mat='cloth')); roof(-1.2, 7.6, 7.0, 5.4, 2.3, 1.7)
    put(P(tube([(-1.2, 7.6, 8.7), (-1.2, 7.6, 10.6)], [.14, .03], 10, 3), GOLD, mat='metal'), *[P(ring(.34 - .06 * i, .06, 24, 8).move(-1.2, 7.6, 9.1 + .32 * i), GOLD, mat='metal') for i in range(4)])
    for i in range(5):
        put(G(block((.62, .06, 1.15), bevel=.04).move(-3.2 + i * 1.0, 5.76, 2.5), '#ffcf7a'))
        if i in (1, 2, 3):
            put(G(block((.5, .06, .85), bevel=.04).move(-3.2 + i * 1.0, 6.26, 6.0), '#ffcf7a'))
    roof(8.6, 13, 1.5, 7, 3, 1.8); roof(-10, 14, 2.4, 7, 3, 1.8)
    for x, z, c in ((-3.9, 2.0, '#ff5a3a'), (3.7, 2.5, '#ff5a3a'), (4.9, 1.7, '#ffb04a')):  # paper lanterns
        put(G(ball((.46, .46, .54), 28, 16).move(x, -2.7, z), c), *[P(ring(.46 * math.cos(q) + .01, .02, 28, 6).move(x, -2.7, z + .54 * math.sin(q)), INK) for q in (-.9, -.45, 0, .45, .9)], P(tube([(x, -2.7, z + .5), (x, -2.7, 9)], .02, 6, 2), INK), glowdisc(1.4, c, (x, -3.0, z), .35)); lamp((x, -3.2, z), c, 40)
    cat = [P(ball((.42, .5, .62), 28, 16).move(0, 0, .6), '#1c1b34', '#45457c', 'skin'), P(ball((.36, .33, .32), 28, 16).move(0, -.12, 1.4), '#2a2a50', '#55558c', 'skin')]
    cat += [P(leaf(.34, .3, .1, .02, .2).rot(0, s * 14).move(s * .2, -.1, 1.55), '#2a2a50', '#55558c', 'skin') for s in (-1, 1)] + [P(tube([(.2, .35, .2), (.9, .5, .2), (1.2, .4, .9), (.9, .35, 1.5)], [.13, .13, .12, .05], 12, 8), '#1c1b34', '#45457c', 'skin'), P(ring(.27, .05, 28, 8).move(0, -.06, 1.14), '#e8402a')]
    put(*group(cat, (0, 0, 150), (1.6, 0, 2.15), 1.25))
    look((0, -10.6, 5.0), (0, 3, 4.2), 46)


def field_candy():
    sky('#fff0d8', '#ffc4dc', '#a8c8ff', .9); sun((.5, .8, -.8), '#fff4e8', 3.2)
    ground('#ffd3e4'); hills(['#ffb8d4', '#ffe0ec'], 18, 3.2, 3)
    for k, (r, h) in enumerate(((3.3, 1.5), (2.5, 1.4), (1.7, 1.3))):  # a palace of cake
        z = sum((1.5, 1.4, 1.3)[:k])
        put(P(lathe([(0, 0), (r, 0), (r + .04, .1), (r + .04, h - .12), (r - .1, h), (0, h)], 72, 1, 50).move(0, 4, z), '#ff9fc8', '#ffd8e8'), P(ring(r + .02, .1, 72, 10).move(0, 4, z + h * .45), '#fffaf4'))
        n = int(r * 8)
        for i in range(n):  # frosting that runs over the edge, and a row of cream
            a = i * TAU / n
            put(P(tube([(0, 0, .04), (.1, 0, 0), (.14, 0, -.28 - .16 * (i % 3))], [.17, .17, .13], 12, 4).rot(0, 0, math.degrees(a)).move((r - .04) * math.cos(a), 4 + (r - .04) * math.sin(a), z + h), '#fffaf4', mat='skin'))
            if i % 2:
                put(P(lathe([(0, 0), (.17, .02), (.19, .12), (.1, .26), (0, .36)], 16, 3).move((r - .28) * math.cos(a), 4 + (r - .28) * math.sin(a), z + h), '#fff4ea', mat='skin'))
    put(P(ball(.62, 36, 20).move(0, 4, 4.75), '#e0203c', '#ff5a6a', 'gem'), P(tube([(0, 4, 5.3), (.1, 4, 5.8), (.45, 4, 6.2)], .045, 10, 5), '#5a8a3a', mat='skin'))
    put(G(plate([(-.42, 0), (.42, 0), (.42, .6), (.25, .92), (0, 1.02), (-.25, .92), (-.42, .6)], .1, .03).move(0, .66, .05), '#ffe08a'))
    for x, z in ((-1.35, .62), (1.35, .62), (-.75, 2.05), (.75, 2.05), (0, 3.4)):
        put(G(ball((.2, .08, .24), 20, 12).move(x, 4 - math.sqrt(max(.1, (3.36 if z < 1 else 2.56 if z < 3 else 1.76) ** 2 - x * x)), z), '#fff0b0'))
    for x, y, h, c in ((-2.75, -.6, 3.0, '#7ad0ff'), (2.8, -.9, 2.5, '#ffd23a'), (-4.8, 2.4, 3.8, '#a0e080'), (4.9, 2.0, 3.5, '#ff7ab0')):  # lollipops
        put(P(tube([(x, y, 0), (x, y, h)], .075, 12, 2), '#ffffff', mat='bone'), P(ball((.85, .2, .85), 40, 20).move(x, y, h + .6), c, mat='gem'))
        sp = [(x + .74 * t * math.cos(9 * t), y - .2 * math.sqrt(max(0, 1 - .76 * t * t)), h + .6 + .74 * t * math.sin(9 * t)) for t in np.linspace(.03, 1, 22)]
        put(P(tube(sp, .055, 8, 2), '#ffffff', mat='gem'))
    for i in range(16):  # sweets along the path
        s, k = (-1) ** i, i // 2
        put(P(ball((.24, .24, .18), 24, 14).move(s * (1.0 + .06 * k), -4.2 + k * .62, .16), ('#ff6a9a', '#7ad0ff', '#ffd23a', '#a0e080')[k % 4], mat='gem'))
    look((0, -10.4, 4.0), (0, 2, 2.9), 42)


def cog(r, n, t, c0, c1, at, rot=0, mat='metal'):
    """A gear wheel that faces the camera."""
    o = []
    for i in range(n):
        for k, q in ((.0, 1), (.2, 1.16), (.5, 1.16), (.7, 1)):
            a = (i + k) * TAU / n + rot
            o.append((r * q * math.cos(a), r * q * math.sin(a)))
    put(crisp(P(extrude(o, t, .02), c0, c1, mat).move(*at)), P(ring(r * .74, r * .05, 64, 10).rot(90).move(at[0], at[1] - t * .55, at[2]), c1, mat=mat), P(ball((r * .22, t * .7, r * .22), 28, 16).move(at[0], at[1] - t * .4, at[2]), c1, mat=mat))
    for i in range(6):
        a = i * TAU / 6 + rot
        put(P(ball((r * .12, t * .3, r * .12), 18, 10).move(at[0] + r * .48 * math.cos(a), at[1] - t * .5, at[2] + r * .48 * math.sin(a)), '#3a2420'))


def field_clockwork():
    sky('#ffd9a0', '#c88a6a', '#3a3a58', .8); sun((.5, .8, -.7), '#ffe8c8', 3.0)
    ground('#8a6a5a')
    put(P(block((15, .6, 11), bevel=.05).move(0, 9, 5), '#6a4238', '#a86c50', 'cloth'))
    for x in (-5.2, -2.6, 2.6, 5.2):  # station hall
        put(P(tube([(x, 8.4, 0), (x, 8.4, 7.5)], .26, 20, 2), '#8a4a30', '#e09468', 'metal'))
    for k in range(3):
        put(P(tube([(-5.4 * math.cos(t), 8.3 - .5 * k, 5.4 + 3.4 * math.sin(t)) for t in np.linspace(0, math.pi, 21)], .17, 12, 2), '#c8744e', '#ffc098', 'metal'))
    cog(1.6, 14, .4, '#9a5434', '#ffb488', (-3.5, 7.2, 5.6)); cog(1.05, 10, .4, '#b8803a', '#ffe0a0', (-3.9, 7.1, 3.1), .2); cog(1.3, 12, .4, '#9a5434', '#ffb488', (3.7, 7.2, 5.9), .1); cog(.8, 9, .4, '#b8803a', '#ffe0a0', (3.5, 7.1, 3.6))
    put(P(lathe([(0, 0), (1.35, 0), (1.35, .1), (0, .1)], 56, 1, 40).rot(90).move(0, 7.9, 6.1), '#fff6e0'), P(ring(1.42, .16, 64, 12).rot(90).move(0, 7.8, 6.1), GOLD, mat='metal'))
    for i in range(12):
        a = i * TAU / 12
        put(P(block((.09, .05, .26), bevel=.01).rot(0, math.degrees(a), 0).move(1.1 * math.sin(a), 7.74, 6.1 + 1.1 * math.cos(a)), INK))
    put(P(leaf(.75, .16, .04, .02).rot(0, -50).move(0, 7.7, 6.1), INK), P(leaf(1.0, .13, .04, .02).rot(0, 20).move(0, 7.68, 6.1), INK))
    y0 = 1.2  # the engine, seen from the front
    put(P(lathe([(0, -1.2), (1.35, -1.2), (1.42, -1.05), (1.42, 3), (0, 3)], 64, 1, 40).rot(-90).move(0, y0, 2.15), '#a85a38', '#ffb488', 'metal'), P(ring(1.38, .12, 64, 12).rot(90).move(0, y0 - 1.15, 2.15), GOLD, mat='metal'))
    put(P(ball((1.05, .3, 1.05), 48, 20).move(0, y0 - 1.15, 2.15), '#4a2c28', '#7a4a3c', 'metal'), G(ball((.36, .2, .36), 32, 16).move(0, y0 - 1.4, 2.15), '#fff0b8'), P(ring(.44, .09, 40, 10).rot(90).move(0, y0 - 1.45, 2.15), GOLD, mat='metal'), glowdisc(1.7, '#ffe09a', (0, y0 - 1.9, 2.15), .7))
    for i in range(16):
        a = i * TAU / 16
        put(P(ball(.07, 12, 8).move(1.18 * math.cos(a), y0 - 1.24, 2.15 + 1.18 * math.sin(a)), GOLD, mat='metal'))
    put(P(lathe([(.36, 0), (.3, .55), (.48, .85), (.52, 1.0), (.4, 1.0), (0, .92)], 36, 3).move(0, y0 - .4, 3.45), '#4a2c28', '#c8744e', 'metal'))
    for i, (x, z, r) in enumerate(((.35, 5.15, .34), (.95, 5.5, .46), (1.75, 5.8, .6), (2.75, 6.05, .72))):
        put(P(ball(r, 32, 18).move(x, y0 - .2, z), '#f0dcd0', '#ffffff', 'cloth'))
    for i in range(9):  # the plough and the buffers
        x = -1.6 + i * .4
        put(P(tube([(x * .55, y0 - 1.25, 1.0), (x, y0 - 2.2, .12)], .085, 12, 3), '#8a4a30', '#ffb488', 'metal'))
    put(P(block((3.5, .3, .34), bevel=.06).move(0, y0 - 1.25, 1.0), '#8c2430', '#d8483c'))
    for s in (-1, 1):
        put(P(ball((.26, .2, .26), 24, 14).move(s * 1.4, y0 - 1.5, 1.0), GOLD, mat='metal'), P(tube([(s * 1.0, -8, .04), (s * 1.0, 8, .04)], .07, 10, 2), '#d8c8c0', mat='metal'), P(ring(.8, .13, 48, 12).rot(0, 90).move(s * 1.55, y0 + .4, .85), '#4a2c28', '#c8744e', 'metal'))
        for i in range(8):
            a = i * TAU / 8
            put(P(tube([(s * 1.55, y0 + .4, .85), (s * 1.55, y0 + .4 + .76 * math.cos(a), .85 + .76 * math.sin(a))], .045, 8, 2), '#c8744e', mat='metal'))
    for i in range(11):
        put(P(block((3.0, .3, .06), bevel=.02).move(0, -7.5 + i * .9, .01), '#5a4038', mat='cloth'))
    lamp((0, y0 - 2.6, 2.4), '#ffd890', 60)
    look((0, -9.4, 3.6), (0, 2, 3.45), 48)


def field_arcade():
    sky('#8af0ff', '#3aa0e8', '#2a2a8c', .9); sun((.5, .8, -.8), '#ffffff', 3.2)
    cell = lambda x, y, z, c, s=1.0, d=1.0: put(P(block((.96 * s, .96 * s * d, .96 * s), bevel=.1 * s).move(x, y, z), c, mat='skin'))
    for x in range(-6, 7):  # a level built from blocks
        for y in range(0, 4):
            cell(x, y * 1.0 + 1, -.5, ('#35d0f2', '#1fb0dc')[(x + y) % 2])
        cell(x, 1, -1.5, '#1a88c0'); cell(x, 1, -2.5, '#15649c')
    for x, h in ((-5, 2), (-4, 1), (4, 1), (5, 3), (6, 4)):
        for z in range(h):
            cell(x, 3, z + .5, '#ffd23a' if z == h - 1 else '#ff8a3a')
    for i, x in enumerate((-2.0, -1, 0, 1.0)):  # floating blocks
        cell(x, 2, 3.6, ('#ff5aa8', '#ffd23a', '#ff5aa8', '#ffd23a')[i])
    for x in (2.6, 3.6):
        cell(x, 2, 5.2, '#7a5af0')
    art = ['1.....1..', '11...11..', '1111111..', '1211211.1', '1111111.1', '.11111111', '.1.1.1.1.']  # a cat in the clouds
    for r, l in enumerate(art):
        for c, q in enumerate(l):
            if q != '.':
                cell(-3.2 + c * .34, 5, 7.4 - r * .34, '#ffffff' if q == '1' else INK, .34)
    heart = ['.1.1.', '11111', '11111', '.111.', '..1..']
    for k in range(3):
        for r, l in enumerate(heart):
            for c, q in enumerate(l):
                if q == '1':
                    cell(1.3 + k * 1.35 + c * .22, 5, 7.5 - r * .22, '#ff4a6a', .22)
    for x, z in ((-2, 4.85), (-1, 4.85), (0, 4.85), (1, 4.85), (-4, 2.4)):  # coins
        put(P(lathe([(0, 0), (.3, 0), (.34, .05), (.3, .1), (0, .1)], 32, 1, 40).rot(90, 0, 24).move(x, 2, z), '#ffc81e', '#ffe27a', 'gem'))
    hero = ['.111.', '11111', '12121', '11111', '.111.', '.1.1.']
    for r, l in enumerate(hero):
        for c, q in enumerate(l):
            if q != '.':
                cell(-2.55 + c * .3, .9, 1.65 - r * .3, '#3ae08a' if q == '1' else INK, .3, 2)
    for x in range(3):  # the goal
        cell(3.0, 2, .5 + x, '#f4f8ff', .5)
    put(P(tube([(2.6, 1.4, 0), (2.6, 1.4, 3.1)], .09, 14, 2), '#ffffff', mat='bone'))
    for a in range(4):
        for bb in range(3):
            cell(2.6 + .34 + a * .36, 1.4, 3.0 - bb * .36, ('#ffffff', INK)[(a + bb) % 2], .36, .3)
    for x, z, k in ((-5, 4.8, 1), (5.4, 6.2, .8)):
        for dx, dz in ((0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1)):
            cell(x + dx * .7 * k - 1, 7, z + dz * .7 * k, '#ffffff', .7 * k)
    look((0, -11.5, 3.6), (0, 2, 3.0), 42)


def field_racer():
    sky('#ff5a9a', '#5a2a9c', '#0c0c2c', .8); sun((.4, .8, -.6), '#e8e0ff', 2.0)
    ground('#1c1c34')
    L, R = [], []
    for t in np.linspace(0, 1, 26):  # a road that swings to the horizon
        y = -6 + 34 * t; x = 4.6 * math.sin(t * 3.4) * t; w = 3.3
        L.append((x - w, y, .02)); R.append((x + w, y, .02))
    M = [tuple((np.array(a) + b) / 2) for a, b in zip(L, R)]
    put(crisp(P(forge.loft([[tuple(np.array(a) * (1 - k) + np.array(b) * k) for a, b in zip(L, R)] for k in (0, .5, 1)], 1, 1, .02), '#34344e', mat='cloth')))
    for side in (L, R):
        for i in range(25):
            a, b = np.array(side[i]), np.array(side[i + 1])
            put(P(tube([tuple(a + (0, 0, .1)), tuple(b * .96 + a * .04 + (0, 0, .1))], .17, 10, 2), ('#c6e61e', '#ffffff')[i % 2], mat='skin'))
    for i in range(0, 24, 2):
        put(G(block((.16, .85, .03), bevel=0).move(M[i][0], M[i][1] + .3, .06), '#ffffff'))
    for i, (x, w, h) in enumerate(((-11, 3, 7), (-7.6, 2.4, 9.5), (-4.6, 2.2, 6), (8.4, 2.6, 8), (11.4, 3, 10.5), (5.6, 1.8, 5.4), (-14, 3, 10), (14.6, 3, 7))):  # the city
        put(P(block((w, 2, h), bevel=.12).move(x, 25, h / 2), '#241c4c', '#4a3a8c', 'cloth'))
        for a in range(int(w / .55)):
            for c in range(int(h / .85) - 1):
                if (a * 7 + c * 3 + i) % 4:
                    put(G(block((.26, .05, .36), bevel=0).move(x - w / 2 + .45 + a * .55, 23.95, .8 + c * .85), ('#ffd87a', '#ff8ad0')[(a + c + i) % 2]))
    # the car
    lime = lambda g: P(g, '#a4c80e', '#e4ff4a', 'gem')
    car = [lime(block((2.3, 4.7, .56), bevel=.24, seg=4).move(0, 0, .62)), lime(block((2.06, 1.7, .3), taper=(.9, .8), bevel=.13, seg=4).move(0, -1.3, .96)),
           P(block((1.96, 2.3, .72), taper=(.7, .58), bevel=.2, seg=4).move(0, .45, 1.2), '#141a34', '#4a68a8', 'gem'), lime(block((1.36, 1.3, .13), bevel=.06, seg=3).move(0, .45, 1.58)),
           P(block((1.5, .1, .26), bevel=.05).move(0, -2.36, .5), INK), P(block((2.34, .5, .09), bevel=.04).move(0, 2.2, 1.42), '#a4c80e', '#e4ff4a', 'gem')]
    car += [P(block((.26, 1.62, .03), bevel=.01).rot(0, 0, 0).move(s * .27, -1.3, 1.115), INK) for s in (-1, 1)] + [P(block((.26, 1.2, .03), bevel=.01).move(s * .27, .45, 1.655), INK) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-1.45, 1.45):
            car += [P(lathe([(0, -.2), (.36, -.2), (.5, -.14), (.52, 0), (.5, .14), (.36, .2), (0, .2)], 40, 3).rot(0, 90).move(s * 1.08, y, .5), '#14141c'), P(ball((.05, .3, .3), 28, 16).move(s * 1.28, y, .5), '#ffffff', mat='metal'),
                    lime(tube([(s * 1.13, y - .68, .52), (s * 1.16, y - .42, .96), (s * 1.16, y, 1.12), (s * 1.16, y + .42, .96), (s * 1.13, y + .68, .52)], [(.1, .2)] * 5, 12, 6))]
        car += [G(ball((.3, .12, .13), 28, 14).move(s * .74, -2.33, .74), '#fbfff0'), P(tube([(s * .85, 2.05, .9), (s * .85, 2.2, 1.4)], .06, 10, 2), INK)]
    put(*group(car, (0, 0, -28), (.1, -.6, .05), 1.0))
    for x, y in ((-1.64, -2.6), (-.33, -3.3)):
        put(glowdisc(.75, '#f8ffd8', (x, y - .3, .82), .6))
    lamp((-1.8, -4.6, 2.6), '#fff4e0', 160, 1)
    for k in range(5):  # streaks of light behind
        y0, x0 = 1.5, .7 + .36 * k
        g = tube([(x0, y0, .5 + .13 * k), (x0 + 1.4, y0 + 4, .5 + .13 * k), (x0 + 1.8, y0 + 10, .5 + .1 * k)], [.07, .06, 0], 8, 6); put(G(g, ('#ff4a7a', '#ffb03a')[k % 2]))
    put(G(ball(2.6, 56, 28).move(3, 40, 9.6), '#ffd0a0'), glowdisc(7, '#ff9ac0', (3, 38, 9.6), .5))
    look((0, -9.6, 3.0), (0, 2, 2.4), 44)


def field_band():
    sky('#e6207e', '#5a1a7c', '#12081e', .6); sun((.4, .8, -.7), '#ffd0f0', 2.0)
    ground('#2a1030')
    put(P(block((11, 7, .9), bevel=.12).move(0, 4.5, .45), '#3a1440', '#8c2a78', 'bone'))
    for i in range(12):
        put(G(ball((.17, .1, .17), 20, 12).move(-4.95 + i * .9, .98, .45), ('#ffd23a', '#fff4e0')[i % 2]))
    for s in (-1, 1):  # speaker towers
        for k in range(3):
            put(P(block((2.0, 1.4, 2.0), bevel=.14).move(s * 4.0, 5.2, 1.9 + 2.05 * k), '#2a1a34', '#54305e', 'bone'), P(ring(.72, .1, 48, 12).rot(90).move(s * 4.0, 4.48, 1.8 + 2.05 * k), '#e6207e', mat='metal'),
                P(lathe([(0, .3), (.2, .22), (.66, 0), (.7, 0)], 40, 3).rot(-90).move(s * 4.0, 4.6, 1.8 + 2.05 * k), '#1a1020', '#7a4a80'), P(ball((.24, .16, .24), 24, 14).move(s * 4.0, 4.42, 1.8 + 2.05 * k), '#ff7ab8', mat='metal'))
        for k, c in enumerate(('#ff5aa8', '#7ad0ff', '#ffd23a')):  # beams from the rig
            x = s * (.9 + 1.5 * k)
            g = lathe([(.12, 0), (1.25, -7.4)], 32); g.f = [f for f in g.f if len(f) == 4]; g.mat = 'fx'; g.grad(c, c, 'z', a0=.0, a1=.42); put(g.rot(0, s * (-10 + 12 * k), 0).move(x, 5.6, 8.7))
            put(P(ball((.3, .3, .36), 24, 14).move(x, 5.6, 8.8), '#3a2a44', '#8a6a98', 'metal'), G(ball(.2, 20, 12).move(x, 5.4, 8.55), c))
    for z in (8.95, 9.55):
        put(P(tube([(-6.5, 5.7, z), (6.5, 5.7, z)], .08, 10, 2), '#b8a8c8', mat='metal'))
    for i in range(20):
        put(P(tube([(-6.2 + i * .62, 5.7, 8.95 + .6 * (i % 2)), (-5.58 + i * .62, 5.7, 9.55 - .6 * (i % 2))], .05, 8, 2), '#b8a8c8', mat='metal'))
    # drums
    put(P(lathe([(0, -.55), (.95, -.55), (1.0, -.45), (1.0, .45), (.95, .55), (0, .55)], 56, 1, 40).rot(90).move(0, 5.2, 1.95), '#c01468', '#ff6ab0', 'gem'), P(lathe([(0, 0), (.86, 0), (.86, .04), (0, .04)], 48, 1, 40).rot(90).move(0, 4.62, 1.95), '#fff6fa'), P(ring(.98, .08, 56, 10).rot(90).move(0, 4.64, 1.95), '#f4ecff', mat='metal'), P(star(.5, 5, .45, .05).move(0, 4.55, 1.95), '#e6207e'))
    for s in (-1, 1):
        put(P(lathe([(0, -.35), (.52, -.35), (.55, .3), (0, .3)], 40, 1, 40).rot(24, 0, 0).move(s * .75, 5.1, 3.2), '#c01468', '#ff6ab0', 'gem'), P(ring(.55, .05, 40, 8).rot(24, 0, 0).move(s * .75, 4.98, 3.48), '#f4ecff', mat='metal'))
        put(P(lathe([(0, .12), (.2, .1), (.95, 0), (.95, -.02), (0, .06)], 48, 2).rot(18, s * 12, 0).move(s * 1.95, 5.2, 3.9), '#c88a1c', '#ffe89a', 'metal'), P(tube([(s * 1.95, 5.2, .9), (s * 1.95, 5.2, 3.9)], .045, 8, 2), '#d8c8e8', mat='metal'))
    # an original star-tailed guitar in front
    o = [(-.62, 0), (-1.05, -.8), (-.35, -1.35), (0, -.95), (.35, -1.35), (1.05, -.8), (.62, 0), (.85, .62), (.24, .5), (-.24, .5), (-.85, .62)]
    gt = [P(plate(o, .3, .12, rings=5), '#c01468', '#ff5aa8', 'gem'), P(block((.24, .16, 2.5), bevel=.03).move(0, -.14, 1.6), '#3a1c18', '#6a3a28'), P(plate([(-.18, 0), (-.34, .6), (0, .85), (.34, .6), (.18, 0)], .14, .04).move(0, -.12, 2.85), '#e6207e', mat='gem'), P(block((.62, .1, .15), bevel=.04).move(0, -.24, -.1), '#f4ecff', mat='metal'), P(block((.62, .1, .15), bevel=.04).move(0, -.24, -.5), '#f4ecff', mat='metal')]
    gt += [P(block((.24, .03, .035), bevel=0).move(0, -.235, .55 + i * .27), '#ffe89a', mat='metal') for i in range(9)] + [P(tube([(x, -.27, -.75), (x, -.25, 2.9)], .009, 6, 2), '#ffffff', mat='metal') for x in (-.08, -.03, .03, .08)] + [P(ball(.07, 12, 8).move(s * .36, -.12, 3.1 + .2 * k), '#f4ecff', mat='metal') for s in (-1, 1) for k in range(2)]
    put(*group(gt, (-10, 24, 0), (-.3, -.7, 2.2), 1.18)); lamp((0, -3, 4), '#ff9ad0', 130)
    look((0, -11.0, 3.4), (0, 2, 3.7), 46)


def field_western():
    sky('#ffe8b8', '#f4b078', '#6a88c8', .9); sun((.55, .8, -.7), '#fff0d0', 3.6)
    ground('#ecd6a4'); hills(['#d8a878', '#e8c098'], 24, 3.4, 14)
    def house(x, y, w, h, c0, c1, turn=0, door=True, sign=False):
        gs = [P(block((w, 2.6, h), bevel=.04).move(0, 1.3, h / 2), c0, c1, 'cloth'), P(block((w + .3, .24, h * .5), bevel=.05).move(0, -.02, h * 1.02), c0, c1), P(block((w + .6, .34, .22), bevel=.05).move(0, -.05, h * 1.27 + .05), '#fff4dc', mat='bone')]
        gs += [P(block((w - .1, .05, .05), bevel=0).move(0, -.03, .3 + i * .36), c0, mat='cloth') for i in range(int(h * .8 / .36))]
        gs += [P(block((w + .5, 1.5, .14), bevel=.04).rot(-9, 0, 0).move(0, -.75, h * .62), '#a87850', '#d8a878')]
        gs += [P(tube([(s * (w / 2 + .1), -1.35, 0), (s * (w / 2 + .1), -1.35, h * .6)], .085, 12, 2), '#8a5a38', '#c89060') for s in (-1, 1)]
        if door:
            gs += [P(block((1.0, .1, 1.7), bevel=.02).move(0, -.02, .85), '#4a2c20')] + [P(plate([(-.24, -.42), (.24, -.42), (.24, .34), (0, .46), (-.24, .34)], .06, .02).move(s * .25, -.14, 1.0), '#c8743c', '#ffb070') for s in (-1, 1)]
        gs += [G(block((.62, .06, .8), bevel=.03).move(s * w * .32, -.03, h * .84 if h > 3.6 else 1.2), '#ffe6a0') for s in (-1, 1)] + [P(block((.76, .04, .94), bevel=.03).move(s * w * .32, -.0, h * .84 if h > 3.6 else 1.2), '#fff4dc') for s in (-1, 1)]
        if sign:
            gs += [P(star(.42, 5, .45, .1).move(0, -.22, h * 1.04), '#d8e0ec', mat='metal')]
        put(*group(gs, (0, 0, turn), (x, y, 0)))
    house(-4.1, 6.4, 3.4, 4.0, '#b88860', '#ecc898', 24, sign=True); house(4.3, 6.8, 3.6, 3.5, '#88a8a8', '#c8dcd4', -26); house(-6.3, 12.5, 3.4, 3.6, '#c89a90', '#f0ccc0', 30); house(6.8, 13.2, 3.4, 4.3, '#c8a060', '#f4dca0', -30)
    # the water tower at the end of the street
    put(P(lathe([(0, 0), (1.5, 0), (1.55, .1), (1.55, 2.1), (1.5, 2.2), (0, 2.2)], 48, 1, 40).move(.2, 19, 4.4), '#a87048', '#e8b888'), P(lathe([(1.8, 0), (0, 1.3)], 48).move(.2, 19, 6.6), '#7a8ea8', '#c0d0e0'))
    for z in (4.8, 5.5, 6.2):
        put(P(ring(1.57, .05, 48, 8).move(.2, 19, z), '#6a7a90', mat='metal'))
    for a in range(4):
        t = a * TAU / 4 + .78
        put(P(tube([(.2 + 1.7 * math.cos(t), 19 + 1.7 * math.sin(t), 0), (.2 + 1.1 * math.cos(t), 19 + 1.1 * math.sin(t), 4.4)], .12, 12, 2), '#8a5a38', '#c89060'))
    put(G(ball(2.3, 56, 28).move(-1.8, 40, 8.8), '#fff4c8'), glowdisc(7, '#ffe8a8', (-1.8, 38, 8.8), .5))
    def cactus(x, y, k):
        sec = [((1 if i % 2 else .86) * math.cos(i * TAU / 24), (1 if i % 2 else .86) * math.sin(i * TAU / 24)) for i in range(24)]
        for p, r in (([(0, 0, -.1), (0, 0, 1.4), (0, 0, 2.7)], .36), ([(0, 0, 1.0), (.55, 0, 1.05), (.82, 0, 1.4), (.82, 0, 2.1)], .23), ([(0, 0, 1.35), (-.5, 0, 1.4), (-.74, 0, 1.7), (-.74, 0, 2.3)], .21)):
            put(P(tube([tuple(np.array(q) * k + (x, y, 0)) for q in p], r * k, res=6, section=sec), '#4a8a5a', '#a8d08a', 'skin'))
        put(P(ball(.13 * k, 14, 8).move(x, y - .1, 3.08 * k), '#ff6a8a', mat='skin'))
    cactus(3.4, .2, 1.05); cactus(-5.0, 2.6, .9)
    wheel = [P(ring(.95, .1, 56, 12).rot(90), '#a87048', '#d8a070'), P(ball((.2, .24, .2), 20, 12), '#7a8ea8', mat='metal')] + [P(tube([(0, 0, 0), (.9 * math.cos(i * TAU / 10), 0, .9 * math.sin(i * TAU / 10))], .05, 10, 2), '#c89060') for i in range(10)]
    put(*group(wheel, (-12, 0, 14), (-2.5, -1.7, .9)))
    for k in range(9):  # tumbleweed: a loose ball of loops
        put(P(ring(.52, .035, 40, 8).rot(k * 41, k * 67, k * 23).move(.75, -2.4, .55), '#a87c40', '#e0b870'))
    hat = [P(lathe([(0, .0), (1.15, .03), (1.25, .12), (1.16, .14), (.55, .1), (.5, .5), (.36, .74), (0, .66)], 56, 4), '#d8b880', '#fff0cc', 'cloth'), P(ring(.54, .07, 48, 10).scale(1, 1, 1.4).move(0, 0, .2), '#2aa0a0'), P(ball((.12, .05, .12), 16, 10).move(0, -.6, .22), '#e8eef8', mat='metal')]
    put(*group([g.scale(1, .82, 1) for g in hat], (0, 10, 0), (2.15, -2.6, .62), .82), P(block((1.05, .9, .6), bevel=.06).move(2.15, -2.6, .3), '#a87048', '#d8a070'))
    look((0, -10.0, 3.4), (0, 3, 3.1), 44)


# ================================================================ spells and traps

def equip():
    sky('#ffd890', '#d88a5a', '#4a3a78', .8); sun((.6, .8, -.6), '#fff0d8', 3.4)
    ground('#8c9a5a'); hills(['#a8a860', '#c8a070'], 20, 3)
    put(P(ball((2.6, 2.1, 1.5), 40, 20), '#6d6a88', '#c8c4dc', 'bone'), P(ball((1.5, 1.4, .9), 32, 16).move(-2.3, -.4, 0), '#6d6a88', '#b8b4d0'), P(ball((1.2, 1.1, .7), 32, 16).move(2.4, -.6, 0), '#6d6a88', '#b8b4d0'))
    blade = [P(tube([(0, 0, 0), (0, 0, 2.4), (0, 0, 4.0)], [(.44, .13), (.4, .12), (.36, .11)], res=3, cap='flat', section=[(1, 0), (0, 1), (-1, 0), (0, -1)], sharp=30), '#8fa8d8', '#ffffff', 'metal'), G(tube([(0, -.13, .3), (0, -.125, 3.6)], (.05), 8, 2), '#ffd870')]
    hilt = [P(tube([(-1.35, 0, 4.35), (-.8, 0, 4.05), (0, 0, 4.0), (.8, 0, 4.05), (1.35, 0, 4.35)], [.1, .17, .22, .17, .1], 16, 6), GOLD, mat='metal'), P(tube([(0, 0, 4.1), (0, 0, 5.3)], .15, 14, 3), '#7a2438', '#c84a50', 'cloth'), P(ball(.29, 28, 16).move(0, 0, 5.5), GOLD, mat='metal'), P(ball((.2, .14, .2), 20, 12).move(0, -.2, 4.05), '#ff5a4a', mat='gem')]
    hilt += [P(ring(.165, .03, 24, 6).move(0, 0, 4.4 + .2 * i), GOLD, mat='metal') for i in range(4)] + [P(ball(.17, 18, 10).move(s * 1.42, 0, 4.4), GOLD, mat='metal') for s in (-1, 1)]
    put(*group(blade + hilt, (0, 6, 0), (-.1, -.2, 1.0), 1.0))
    for s, c in ((1, '#e8402a'), (-1, '#c02a30')):
        p = [np.array([(.2 + .5 * t) * s + .3 * math.sin(4 * t), -.35 - .1 * t, 5.4 - 1.7 * t]) for t in np.linspace(0, 1, 7)]
        put(P(forge.loft([[tuple(q + (dx, 0, dx * .4)) for q in p] for dx in (0, .17, .34)], 4, 2, .02), c, mat='cloth'))
    put(glowdisc(4.4, '#ffe49a', (0, 1.6, 4.2), .7))
    for i in range(14):
        put(G(star(.09, 4, .35, .02).move(rnd.uniform(-2.8, 2.8), -.6, rnd.uniform(1.6, 6.6)), '#fff3c0'))
    tufts('#5a7a34', '#c8d870', 16, 2.6, 4.4, .5)
    look((0, -11, 3.6), (0, 0, 3.6), 38)


def smite():
    sky('#ff9a6a', '#7a3a8c', '#140f34', .75); sun((.4, .8, -.6), '#ffd8c0', 2.4)
    ground('#4a3560'); hills(['#5a3a78', '#7a4a88', '#a85a80'], 14, 2.6, 3)
    p = np.array([-.8, 1, 4.1]); d = np.array([.62, .1, .78])
    put(*[g for g in group([G(star(1.35, 5, .5, .5), '#fff0a8')], (0, 18, 0), tuple(p))])
    for k, (r, L, c, a) in enumerate(((1.25, 7.5, '#ff7a2a', .75), (.85, 6.6, '#ffc04a', .85), (.45, 5.5, '#fff8d8', .95))):
        g = tube([tuple(p + d * L * t + (0, .5 - .15 * k, 0)) for t in (0, .3, .65, 1)], [r * .9, r, r * .55, 0], 32, 10); g.mat = 'fx'; g.grad(c, c, tuple(d), a0=a, a1=.0); put(g)
    put(glowdisc(4.2, '#ffd070', tuple(p + (0, -.7, 0)), .75)); lamp(tuple(p + (0, -1.5, 0)), '#ffb050', 700, 1)
    for i in range(16):
        q = p + d * rnd.uniform(1, 7) + rnd.uniform(-1.4, 1.4, 3)
        put(G(star(rnd.uniform(.08, .2), 4, .4, .04).move(*q), '#fff0b0'))
    for i in range(24):
        put(G(ball(rnd.uniform(.03, .07), 8, 6).move(rnd.uniform(-10, 10), 24, rnd.uniform(5, 18)), '#ffffff'))
    look((0, -9.5, 3.0), (.4, 1, 4.4), 46)


def mend():
    sky('#d8fff0', '#8fe0d0', '#4a90c8', .9); sun((.4, .8, -.9), '#fffbe8', 3.0)
    ground('#7cc87a'); hills(['#5ab088', '#8cd0b0'], 18, 3, 5)
    put(P(lathe([(0, 0), (3.0, 0), (3.0, .3), (2.5, .4), (2.7, 1.0), (3.1, 1.2), (3.1, 1.45), (2.75, 1.45), (2.6, 1.1), (0, .9)], 72, 2, 50), '#c8c0d8', '#ffffff'), P(disc(2.7, 1.28), '#38d8e0', mat='gem'))
    put(P(lathe([(0, 1), (.5, 1), (.34, 1.6), (.3, 2.8), (.5, 3.1), (1.35, 3.5), (1.5, 3.75), (1.3, 3.75), (0, 3.5)], 56, 3), '#c8c0d8', '#ffffff'), P(disc(1.3, 3.68), '#7ff4ee', mat='gem'))
    for z, r in ((1.45, 2.95), (3.75, 1.42)):
        put(P(ring(r, .08, 72, 10).move(0, 0, z), GOLD, mat='metal'))
    heart = [(16 * math.sin(t) ** 3 / 16, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, TAU, 40, endpoint=False)]
    put(P(plate(heart, .2, .34, rings=8).scale(.85).move(0, 0, 5.35), '#ff4a78', '#ffc0d0', 'gem'), glowdisc(2.6, '#ffd0e0', (0, .6, 5.3), .8))
    for i in range(10):  # falling water
        a = i * TAU / 10
        w = tube([(1.42 * math.cos(a), 1.42 * math.sin(a), 3.75), (1.8 * math.cos(a), 1.8 * math.sin(a), 3.5), (2.0 * math.cos(a), 2.0 * math.sin(a), 2.4), (2.05 * math.cos(a), 2.05 * math.sin(a), 1.3)], [.1, .13, .12, .15], 12, 8)
        put(P(w, '#5ae8ec', '#e8ffff', 'gem'))
    for x, y in ((-1.7, -1.6), (1.5, -1.8), (.1, -2.35)):
        put(P(lathe([(0, 0), (.42, .02), (.46, .06), (0, .04)], 28).move(x, y, 1.32), '#3aa85a', mat='skin'))
        for i in range(7):
            put(P(leaf(.32, .18, .03, .01, .55, .2).rot(42, 0, i * 51).move(x, y, 1.4), '#ff8ab8', '#fff0f6', 'skin'))
    tufts('#3a9a5a', '#b8f098', 26, 3.4, 6, .6, 9)
    for i in range(18):
        put(G(ball(rnd.uniform(.03, .07), 10, 6).move(rnd.uniform(-3, 3), rnd.uniform(-2, 1), rnd.uniform(2, 6.6)), '#f4ffe0'))
    look((0, -10.4, 4.8), (0, 0, 3.0), 38)


def flame(x, y, z, k, lean=0, cols=('#ff5a1c', '#ff9a2a', '#fff0a0')):
    for i, (r, c) in enumerate(zip((1, .68, .38), cols)):
        put(G(lathe([(0, -.55), (.34, -.4), (.46, -.05), (.3, .5), (.1, 1.05), (0, 1.35)], 28, 4).warp(lambda v: v + np.stack([.16 * np.sin(v[:, 2] * 3) * np.clip(v[:, 2], 0, 2), v[:, 2] * 0, v[:, 2] * 0], 1)).scale(r * k).rot(0, lean, 0).move(x, y - i * .38 * k, z - (1 - r) * .25 * k), c))


def burn():
    sky('#ff7a3a', '#8c2434', '#1a0c20', .7); sun((.4, .8, -.7), '#ffb080', 2.0)
    ground('#4a2228'); hills(['#6a2430', '#a83a34'], 16, 3, 7)
    for x, y, z, k in ((0, 0, 3.6, 1.7), (-2.5, 1, 5.6, 1.15), (2.4, .6, 5.1, 1.25), (-1.9, -.5, 1.9, .95), (2.1, -.4, 2.0, .9), (.4, 1.4, 6.9, .95), (-3.7, 1.5, 3.4, .8), (3.8, 1.4, 3.3, .8)):
        flame(x, y, z, k, 14)
        put(glowdisc(1.7 * k, '#ff9a3a', (x, y + .9, z), .5))
    for x, y in ((-2.3, -1.2), (1.6, -1.7), (3.6, 0), (-.4, .3)):  # where they land
        put(G(ring(.55, .06, 40, 8).scale(1, 1, .4).move(x, y, .06), '#ffc04a'), G(ring(.95, .04, 48, 8).scale(1, 1, .4).move(x, y, .05), '#ff6a2a'))
    lamp((0, -2, 3), '#ff8a3a', 420, 1.5)
    for _ in range(34):
        put(G(ball(rnd.uniform(.03, .08), 10, 6).move(rnd.uniform(-4.4, 4.4), rnd.uniform(-1.5, 2), rnd.uniform(.4, 8)), '#ffd070'))
    look((0, -10.6, 2.8), (0, 0, 3.7), 42)


def draw():
    sky('#b8a0f0', '#5a4ab0', '#1a1440', .75); sun((.5, .8, -.8), '#fff0e0', 3.0)
    ground('#4a3f8c')
    chest = [P(block((4.0, 2.6, 1.7), bevel=.16).move(0, 0, .95), '#7a3a24', '#c87840', 'bone')]
    for x in (-1.75, 0, 1.75):
        chest.append(P(block((.36, 2.74, 1.82), bevel=.07).move(x, 0, .95), '#c88420', '#ffd860', 'metal'))
    chest += [P(block((4.14, 2.74, .28), bevel=.08).move(0, 0, 1.76), '#c88420', '#ffd860', 'metal'), P(block((.95, .24, .95), bevel=.12).move(0, -1.42, 1.55), GOLD, mat='metal'), P(ball((.16, .1, .16), 16, 10).move(0, -1.56, 1.65), INK), P(block((.12, .1, .3), bevel=.02).move(0, -1.56, 1.42), INK)]
    lid = [np.array([(x, 1.35 * math.cos(t), 1.25 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]) for x in (-2, -1, 0, 1, 2)]
    L = [P(forge.loft(lid, 1, 1, .2, sharp=60), '#7a3a24', '#d08848', 'bone')] + [P(tube([(x, 1.42 * math.cos(t), 1.32 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], (.2, .1), 10, 2), GOLD, mat='metal') if False else P(tube([(x, 1.4 * math.cos(t), 1.3 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .13, 10, 2), GOLD, mat='metal') for x in (-1.85, 0, 1.85)]
    for g in L:
        g.move(0, -1.35, 0).rot(-72, 0, 0).move(0, 1.35, 1.95)
    put(*chest, *L)
    put(G(block((3.5, 2.1, .1), bevel=0).move(0, 0, 1.9), '#fff0b0'), glowdisc(4.2, '#ffe8a0', (0, .9, 3.8), .8)); lamp((0, -.4, 2.8), '#ffe0a0', 260, .6)
    put(*group(card(1.7, '#7a3fc0'), (-8, -13, 8), (-1.15, -.5, 4.2)), *group(card(1.7, '#1f7f78'), (-8, 13, -8), (1.15, -.3, 4.7)))
    for _ in range(26):
        a = rnd.uniform(0, TAU)
        put(P(lathe([(0, 0), (.24, 0), (.26, .04), (.24, .08), (0, .08)], 24, 2).rot(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0).move(rnd.uniform(-3.4, 3.4), rnd.uniform(-2.9, -1.6), rnd.uniform(.02, .1)), GOLD, mat='metal'))
    for _ in range(22):
        put(G(star(rnd.uniform(.06, .15), 4, .35, .02).move(rnd.uniform(-3.4, 3.4), rnd.uniform(-1, 1), rnd.uniform(2.6, 7)), '#fff6d0'))
    look((0, -11, 5.0), (0, 0, 3.0), 38)


def revive():
    sky('#ffe89a', '#f89a78', '#5a5aa8', .9); sun((.1, -.9, -.35), '#ffe0a0', 2.4); sun((.5, .8, -.7), '#fff0f0', 1.8)
    ground('#7a9a6a'); hills(['#98a870', '#c8a880'], 20, 2.6, 8)
    put(G(ball(2.5, 64, 32).move(0, 16, 3.4), '#fff6c8'), glowdisc(8, '#ffe08a', (0, 14, 3.4), .7))
    for i in range(14):
        a = math.radians(-6 + i * 14.8)
        g = plate([(-.16, 3.2), (.16, 3.2), (.42, 7), (-.42, 7)], .02, 0).rot(0, 90 - math.degrees(a), 0).move(0, 15, 3.4); g.mat = 'fx'; g.paint('#fff0b0', .4); put(g)
    for s in (-1, 1):  # the gate
        put(P(block((1.15, 1.0, 5.0), taper=.86, bevel=.12).move(s * 2.35, 1, 2.5), '#7a7898', '#dcd8ec', 'bone'), P(ring(.42, .08, 32, 8).rot(90).move(s * 2.3, .5, 3.2), GOLD, mat='metal'))
    put(P(block((7.0, 1.25, .9), taper=.92, bevel=.14).move(0, 1, 5.4), '#8a88a8', '#e8e4f4'), P(star(.42, 8, .5, .12).move(0, .32, 5.4), GOLD, mat='metal'))
    put(P(block((3.0, 4.2, .3), bevel=.1).move(0, -.8, .12), '#8a88a8', '#dcd8ec'))
    n = 9  # a bird of light rises
    bird = [G(ball((.36, .3, .62), 28, 16).move(0, 0, 0), '#fff8d8'), G(ball(.27, 24, 14).move(0, -.06, .78), '#fff8d8'), G(lathe([(0, .3), (.09, .05), (0, 0)], 12, 2).rot(90).move(0, -.32, .78), '#ff9a2a')]
    for s in (-1, 1):
        for i in range(n):
            bird.append(G(leaf(2.0 - .09 * i, .36, .04, .02, .7, .05).rot(0, s * (28 + i * 11), 0).move(s * (.22 + .03 * i), .02 * i, .2 - .03 * i), ('#fff0b0', '#ffc85a')[i % 2]))
        for i in range(3):
            bird.append(G(leaf(1.7 - .25 * i, .3, .04, .02, .75, .05).rot(0, 180 + s * (8 + 14 * i), 0).move(s * .1, .05, -.4), ('#ffc85a', '#ff9a4a')[i % 2]))
    put(*group(bird, (0, 0, 0), (0, -.3, 2.9), .98)); put(glowdisc(2.8, '#ffe8a0', (0, .3, 2.9), .6)); lamp((0, -1.2, 2.9), '#ffe0a0', 160)
    for x, y in ((-3.3, -1.4), (3.2, -1.6), (-2.2, -2.8), (2.3, -2.9)):
        flower(x, y, .75, .42, '#ffffff', '#ffe0f0', 6)
    tufts('#4a8a4a', '#c0e080', 26, 3, 5.6, .5, 12)
    look((0, -10.8, 3.2), (0, 0, 3.1), 40)


def hush():
    sky('#8a9ae0', '#3a4a98', '#10163c', .85); sun((.5, .8, -.7), '#dfe6ff', 3.0)
    ground('#38488c'); hills(['#44549c', '#5a6cb4'], 18, 2.8, 10)
    put(G(ball(1.9, 56, 28).move(-4.6, 26, 11.5), '#fff8e0'), glowdisc(5, '#dfe8ff', (-4.6, 24, 11.5), .4))
    for s in (-1, 1):
        put(P(tube([(s * 2.75, .4, 0), (s * 2.6, .4, 3), (s * 2.45, .4, 6.3)], [.34, .29, .26], 18, 4), '#8c2430', '#d8483c', 'skin'), P(lathe([(0, 0), (.62, 0), (.6, .3), (0, .34)], 28, 2).move(s * 2.75, .4, 0), '#3a3a5c', mat='bone'))
    put(P(tube([(-3.8, .4, 6.75), (-2, .4, 6.38), (2, .4, 6.38), (3.8, .4, 6.75)], [.24, .3, .3, .24], 18, 8), '#a82c34', '#e8584a', 'skin'), P(tube([(-2.9, .4, 5.55), (2.9, .4, 5.55)], .17, 14, 3), '#a82c34', '#e8584a', 'skin'))
    put(P(lathe([(1.72, 0), (1.62, .22), (1.4, .7), (1.24, 1.7), (1.12, 2.5), (.75, 3.0), (0, 3.18)], 72, 4).move(0, .4, 1.9), '#7a4a1c', '#ffcf70', 'metal'), P(ball((1.66, 1.66, .1), 40, 8).move(0, .4, 1.92), '#2a1c30'))
    for z, r in ((.26, 1.66), (.95, 1.36), (2.3, 1.18)):
        put(P(ring(r, .075, 72, 10).move(0, .4, 1.9 + z), '#ffe08a', mat='metal'))
    for i in range(12):
        a = i * TAU / 12
        put(P(ball(.1, 14, 8).move(1.3 * math.cos(a), .4 + 1.3 * math.sin(a), 3.3), '#ffe08a', mat='metal'))
    put(P(ring(.3, .09, 32, 10).rot(90).move(0, .4, 5.3), '#ffcf70', mat='metal'))
    z = 3.45  # the ribbon that keeps it silent
    put(P(ring(1.29, .19, 72, 10).scale(1, 1, 1.0).move(0, .4, z), '#4a7af0', '#a8c8ff', 'cloth'))
    for s in (-1, 1):
        put(P(tube([(0, -1.0, z), (s * .55, -1.35, z + .42), (s * 1.0, -1.3, z + .12), (s * .55, -1.25, z - .16), (0, -1.0, z)], [(.1, .2), (.13, .24), (.13, .24), (.12, .22), (.1, .2)], 12, 8), '#4a7af0', '#b8d4ff', 'cloth'),
            P(forge.loft([[(s * (.12 + .32 * t) + dx, -1.18 - .08 * math.sin(3 * t), z - .1 - 1.45 * t) for t in np.linspace(0, 1, 6)] for dx in (-.16, 0, .16)], 3, 2, .04), '#3a62d0', '#a8c8ff', 'cloth'))
    put(P(ball((.22, .18, .24), 20, 12).move(0, -1.22, z), '#dce8ff', mat='cloth'))
    for x, y, h in ((-3.6, -2, .7), (3.5, -1.7, .6), (2.6, -2.8, .4)):
        put(P(ball((h * 1.3, h, h), 28, 16).move(x, y, .1), '#5a6ab0', '#c8d4ff', 'bone'))
    for i in range(16):
        put(G(star(rnd.uniform(.05, .12), 4, .35, .02).move(rnd.uniform(-6, 6), 8, rnd.uniform(4, 10)), '#ffffff'))
    look((0, -11.4, 3.7), (0, 0, 3.5), 40)


def gale():
    sky('#d8fff0', '#7ac8c8', '#3a6a98', .9); sun((.5, .8, -.8), '#f8fff0', 3.0)
    ground('#6ab088'); hills(['#58a090', '#88c4b0'], 18, 3, 11)
    for k in range(3):
        for j, w in ((0, .34), (1, .2)):
            pts, rad = [], []
            for t in np.linspace(0, 1, 46):
                a = t * TAU * 3.1 + k * TAU / 3 + j * .55; r = .3 + 2.75 * t ** 1.35
                pts.append((r * math.cos(a) + .5 * math.sin(t * 4), r * math.sin(a) * .8, .15 + 9.4 * t)); rad.append((w * (.25 + t) * .22, w * (.5 + 1.5 * t)))
            put(P(tube(pts, rad, 12, 2, up=(0, 0, 1)), ('#4ac0a8', '#ffffff')[j], ('#d8fff4', '#ffffff')[j], 'skin'))
    for i, (x, y, z, rx, ry, c) in enumerate(((-2.4, -2.0, 4.6, -20, -28, '#a33a73'), (2.3, -1.9, 3.3, 15, 32, '#a33a73'), (.7, -2.5, 6.0, -30, 14, '#7a3fc0'), (-1.4, -2.2, 2.3, 12, 20, '#1f7f78'), (3.1, -.6, 6.1, 10, -30, '#7a3fc0'))):
        put(*group(card(1.15, c), (rx, ry, 18 * (-1) ** i), (x, y, z)))
    for i in range(22):
        a, z = rnd.uniform(0, TAU), rnd.uniform(.5, 7.4); r = 1.0 + z * .42
        put(P(leaf(.42, .22, .02, .01, .5, .2).rot(rnd.uniform(0, 180), rnd.uniform(0, 180), 0).move(r * math.cos(a), r * math.sin(a) * .7 - .6, z), '#4aa85a', '#d8f090', 'skin'))
    put(*[P(ring(1.0 + .55 * i, .06, 64, 8).scale(1, .8, .5).move(0, 0, .08), '#e8fff8', mat='skin') for i in range(3)])
    look((0, -11.4, 3.5), (0, 0, 3.8), 42)


def mirror():
    sky('#e08ac0', '#6a2a78', '#1a0c2c', .75); sun((.5, .8, -.7), '#ffe0f4', 2.6)
    ground('#5a2a60')
    ov = lambda a, b, n=48: [(a * math.sin(t), b * math.cos(t)) for t in np.linspace(0, TAU, n, endpoint=False)]
    C = (0, 0, 3.7)
    put(P(plate(ov(1.65, 2.3), .1, .02, rings=6).move(*C), '#ff9ae0', '#fff0ff', 'gem'), G(plate(ov(.42, 1.0), .02, .0).rot(0, 24).move(-.55, -.14, 4.5), '#ffffff'))
    fr = [(1.85 * math.sin(t), 0, 2.5 * math.cos(t)) for t in np.linspace(0, TAU, 49)]
    put(P(tube(fr, .27, 16, 2, 'none').move(*C), '#b06a18', '#ffe07a', 'metal'))
    for i in range(16):
        t = i * TAU / 16
        put(P(leaf(.62 if i % 2 else .95, .42, .1, .05, .35).rot(0, math.degrees(math.atan2(math.sin(t) * 2.5, math.cos(t) * 1.85)), 0).move(2.0 * math.sin(t), .05, 3.7 + 2.66 * math.cos(t)), '#c07a1c', '#ffe88a', 'metal'))
        if i % 4 == 0:
            put(P(ball((.21, .2, .21), 20, 12).move(1.85 * math.sin(t), -.24, 3.7 + 2.5 * math.cos(t)), '#ff4a8c', mat='gem'))
    put(P(tube([(0, .1, 1.2), (0, .1, .5)], .2, 14, 2), GOLD, mat='metal'), P(lathe([(0, 0), (1.35, 0), (1.3, .2), (.5, .42), (.2, .7), (0, .7)], 48, 3), '#b06a18', '#ffe07a', 'metal'))
    for s in (-1, 1):  # a chain on each side, ready to snap
        pts = spline([(s * 4.6, -.9, 6.4), (s * 3.2, -1.2, 4.5), (s * 2.6, -1.5, 2.6), (s * 3.6, -1.8, .7), (s * 5, -1.5, .3)], 6)
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]
            g = ring(.27, .08, 24, 8).scale(1, 1.5, 1).rot(90 if i % 2 else 0, 0, 0)
            g = ring(.25, .075, 24, 8).scale(.72, 1, 1).rot(90, 0, 0) if i % 2 else ring(.25, .075, 24, 8).scale(1, .72, 1).rot(0, 90, 0)
            put(P(g.aim(pts[i], d), '#9a8cb8', '#f4ecff', 'metal'))
    for x, y, z, r, a in ((-2.6, -1.3, 1.2, .5, 20), (2.4, -1.6, 5.9, .42, -30), (-2.9, -1.0, 5.6, .55, 50), (1.6, -2.2, 1.0, .36, 80), (-.9, -2.4, .7, .3, 10)):
        put(P(plate([(-.5, -.6), (.6, -.3), (.3, .8), (-.4, .4)], .07, .02, sharp=20).scale(r * 1.4).rot(10, a, 0).move(x, y, z), '#ffb0ec', '#ffffff', 'gem'))
    put(glowdisc(4.2, '#ff8ad8', (0, 1.2, 3.8), .7)); lamp((0, -2.5, 4), '#ff9ae0', 130)
    look((0, -11.6, 3.7), (0, 0, 3.6), 39)


def pit():
    sky('#c07ab0', '#5a2a68', '#180c28', .75); sun((.5, .7, -.9), '#ffe8f0', 3.0)
    n = 13
    for i in range(n):
        for j in range(n + 2):
            x, y = (i - n // 2) * 1.55, (j - 4) * 1.55
            if math.hypot(x, y - .4) > 2.75:
                tilt = 16 * max(0, 1 - (math.hypot(x, y - .4) - 2.75) / 1.3)
                put(P(block((1.47, 1.47, .5), bevel=.09).rot(-tilt * (y - .4) / 3, tilt * x / 3, 0).move(x, y, -.25 + tilt * .012), ('#8a5a90', '#6d4478')[(i + j) % 2], ('#d8a8d0', '#b484b8')[(i + j) % 2], 'bone'))
    for k, (r, z) in enumerate(((2.9, -.15), (2.5, -.9), (2.0, -1.9), (1.4, -3.0))):
        put(P(ring(r, .5 - .06 * k, 64, 14).move(0, .4, z), ('#e8486a', '#c02a5a', '#8c1c50', '#5a1440')[k], ('#ff9aa8', '#f05a80', '#c0386a', '#8c2050')[k], 'skin'))
    put(G(disc(1.5).move(0, .4, -3.0), '#ffd23a'), P(band([(3.1, -.2), (2.2, -1.8), (1.6, -3.3), (0, -3.3)], 64, 3, 180), '#5a1440', '#c02a5a', 'skin').move(0, .4, 0)); lamp((0, .4, -1.8), '#ffb03a', 260, .8)
    for row, (r, z, m, L, lean) in enumerate(((2.55, .12, 14, 1.35, 30), (2.1, -.8, 11, 1.0, 38))):
        for i in range(m):
            a = (i + .5 * row) * TAU / m
            t = lathe([(0, 0), (.3, .05), (.25, .45), (.1, .85), (0, 1.0)], 20, 3).scale(L * .95, L * .95, L).rot(0, -lean, 0).rot(0, 0, math.degrees(a)).move(r * math.cos(a), .4 + r * math.sin(a), z)
            put(P(t, '#e8c8a8', '#fffdf4', 'bone'))
    for s in (-1, 1):  # the eyes of the floor
        put(P(ball((.62, .5, .62), 32, 18).move(s * 2.35, 3.9, .75), '#b03a78', '#ff9ac0', 'skin'), G(ball((.46, .34, .46), 28, 16).move(s * 2.3, 3.58, .88), '#ffe04a'), P(ball((.1, .1, .3), 16, 10).move(s * 2.25, 3.25, .92), INK))
    foot = [P(tube([(0, 0, 3.8), (0, 0, 2.0), (0, .05, .7)], [.62, .5, .42], 24, 5), '#3f7ad0', '#8cc0ff', 'cloth'), P(ring(.5, .13, 32, 10).move(0, 0, .85), GOLD, mat='metal'), P(ball((.5, .88, .42), 32, 18).move(0, -.36, .35), '#7a3a24', '#d08048', 'skin')]
    put(*group(foot, (-14, 8, 10), (.3, .2, 1.5), .9))
    look((0, -9.6, 7.6), (0, .7, .75), 40)


PICTURES = [field_dragon, field_magician, field_fish, field_tech, field_sports, field_myth, field_undead, field_garden, field_dino, field_shadow,
            field_candy, field_clockwork, field_arcade, field_racer, field_band, field_western, equip, smite, mend, burn, draw, revive, hush, gale, mirror, pit]

if __name__ == '__main__':
    from PIL import Image
    opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    want = [a for a in sys.argv[1:] if '=' not in a]
    os.makedirs(OUT, exist_ok=True)
    for fn in PICTURES:
        if want and fn.__name__ not in want:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rnd.seed(4)
        fn()
        B.setup(int(opt.get('spp', 48)))
        w = int(opt.get('w', 728))
        p = os.path.join(opt.get('out', '/tmp'), f'spell_{fn.__name__}.png')
        t = B.render(p, w, round(w * 8 / 7))
        im = Image.open(p).convert('RGB')
        im.resize((560, 640), Image.LANCZOS).save(os.path.join(OUT, fn.__name__ + '.webp'), quality=88, method=5)
        print(f'{fn.__name__} {t:.1f} s', flush=True)

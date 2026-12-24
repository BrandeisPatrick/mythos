"""Pictures of the signature spells of the first eight decks, in the same finish as blender/spells.py.
  /opt/blender-venv/bin/python blender/signs_a.py [dragon magician fish tech sports myth undead garden ...] [spp=48 w=728 out=/tmp test=1]
      -> assets/spells/sign_<deck>.webp   (test=1 leaves only the PNG in `out`)
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import battle as B
import forge
import spells as S
from forge import ball, block, crystal, extrude, lathe, leaf, plate, ring, spline
from spells import BRONZE, GOLD, G, INK, P, TAU, band, column, crisp, disc, glowdisc, ground, group, hills, lamp, look, put, sky, star, stone_grave, sun, tufts

rnd = S.rnd


def tube(path, r, *a, **kw):
    """The kit's tube; round and oval radii may be mixed."""
    if not np.isscalar(r) and any(isinstance(q, tuple) for q in r):
        r = [q if isinstance(q, tuple) else (q, q) for q in r]
    return forge.tube(path, r, *a, **kw)


sin, cos, pi = math.sin, math.cos, math.pi


def fx(g, c0, c1=None, a0=.9, a1=0., axis='z'):
    """Light you can see through, from c0 (alpha a0) to c1 (alpha a1) along an axis."""
    g.mat = 'fx'
    return g.grad(c0, c1 or c0, axis, a0=a0, a1=a1)


def actor(slug, clip, frame, at, turn=0, k=1.0, effects=False):
    """One of our own monsters in a moment of a clip, from its committed .glb; it faces -Y, `turn` degrees about the upright."""
    old, acts0 = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(B.ROOT, 'assets', 'monsters', slug, slug + '.glb'))
    new = [o for o in bpy.data.objects if o not in old]
    rig = next(o for o in new if o.type == 'ARMATURE')
    act = next(a for a in bpy.data.actions if a not in acts0 and a.name.split('.')[0].split('_')[0] == clip)
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    B.pose(rig, act, frame)
    root = bpy.data.objects.new(slug, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
        if o.type == 'MESH' and (o.name.startswith('Icosphere') or ('_fx' in o.name and not effects)):
            o.hide_render = True
    root.location, root.rotation_euler, root.scale = at, (0, 0, math.radians(turn)), (k, k, k)
    bpy.context.scene.frame_set(0)


def embers(n, c, x=(-5, 5), y=(-2, 5), z=(0, 9), r=(.03, .08), seed=3):
    q = np.random.RandomState(seed)
    put(*[G(ball(q.uniform(*r), 10, 6).move(q.uniform(*x), q.uniform(*y), q.uniform(*z)), c) for _ in range(n)])


def beam(p, d, r0, r1, c, a=.5):
    """A shaft of light from p along d, wider at its end, fading."""
    p, d = np.array(p, float), np.array(d, float)
    g = tube([tuple(p + d * t) for t in (0, .5, 1)], [r0, (r0 + r1) / 2, r1], 24, 6, 'none')
    g.mat = 'fx'
    put(g.grad(c, c, tuple(d / np.linalg.norm(d)), a0=a, a1=0.))


# ================================================================ Dragon: Call of the Elder Wyrm

def dragon():
    sky('#ff5a24', '#8a1418', '#12040a', .5); sun((-.3, .9, -.5), '#ff8a50', 1.6)
    ground('#1e090d')
    put(glowdisc(12.5, '#ff4a1c', (0, 17, 9.0), .95), glowdisc(7.0, '#ffb050', (0, 16.6, 10.6), .75))
    D0, D1, D2 = '#0c0205', '#2a070b', '#6a1418'
    c, K = np.array([0, 10.5, 8.35]), 1.42
    at = lambda x, y, z: tuple(c + K * np.array((x, y, z)))
    R = lambda *q: [tuple(K * w for w in a) if isinstance(a, tuple) else K * a for a in q]
    put(P(tube([at(0, 4, -7), at(0, 3, -4), at(0, 1.4, -.8)], R(3.6, 2.6, 1.7), 32, 8), D0, D1, 'skin'))
    put(P(ball((1.62 * K, 2.0 * K, 1.35 * K), 48, 28).move(*at(0, .2, .45)), D0, D2, 'skin'))
    # a long wedge of a muzzle that hangs over the scene
    put(P(tube([at(0, -.2, .45), at(0, -1.5, -.05), at(0, -2.7, -.85), at(0, -3.35, -1.55)], R((1.30, .95), (.98, .74), (.74, .54), (.50, .36)), 32, 8), D0, D2, 'skin'))
    put(P(tube([at(0, -.2, -.95), at(0, -1.4, -1.55), at(0, -2.4, -2.20), at(0, -2.85, -2.55)], R((1.15, .42), (.84, .34), (.58, .28), (.34, .20)), 28, 8), D0, D1, 'skin'))
    put(G(tube([at(0, -.3, -.55), at(0, -1.4, -.95), at(0, -2.4, -1.62), at(0, -2.75, -1.95)], R((1.08, .20), (.80, .18), (.54, .14), (.30, .10)), 24, 8), '#e8400c'))
    for q in (0, 1, 2, 3):                                                # a ridge of plates from brow to nose
        y, z = np.interp(q, (0, 3), (-.75, -2.75)), np.interp(q, (0, 1, 2, 3), (1.20, .86, .30, -.34))
        put(P(leaf(.95 * K, .62 * K, .10, .10, .5, -.1).rot(-62 - 8 * q, 0, 0).move(*at(0, y - .55, z - .10)), D1, '#a8262a', 'skin'))
    for s in (-1, 1):
        put(G(ball((.10 * K, .10 * K, .05 * K), 14, 8).rot(0, s * 24, 0).move(*at(s * .30, -3.62, -1.22)), '#ff6a20'))
        for k, (y, x, z, L) in enumerate(((-2.95, .46, -1.42, .70), (-2.3, .66, -1.02, .46), (-1.7, .82, -.72, .40))):
            put(P(tube([at(s * x, y, z), at(s * x, y - .06, z - L * .6), at(s * x * .95, y + .02, z - L)], R(.13, .10, .03), 14, 6), '#7a4630', '#f0d0a8', 'bone'))
        put(P(tube([at(s * .20, -1.75, .52), at(s * .80, -1.52, .82), at(s * 1.50, -.7, 1.32), at(s * 2.1, .5, 1.75)], R(.20, .32, .30, .08), 20, 8), D0, D2, 'skin'))
        put(G(tube([at(s * .40, -1.80, .20), at(s * .76, -1.66, .34), at(s * 1.18, -1.28, .60)], R(.015, (.17, .115), .015), 18, 8), '#ffe060'), glowdisc(1.15 * K, '#ff8a20', at(s * .78, -1.3, .36), .80))
        for k, (x, z, X, Z, h) in enumerate(((.42, 1.50, .95, 4.7, .33), (.95, 1.30, 2.5, 4.5, .36), (1.40, .90, 3.7, 3.5, .33), (1.58, .30, 3.9, 1.7, .26))):
            path = [at(s * x, .3, z), at(s * (x + (X - x) * .66), .9, z + (Z - z) * .28), at(s * X, .8, z + (Z - z) * .72), at(s * X * .86, .4, Z)]
            put(P(tube(path, R(h, h * .84, h * .50, .05), 20, 10), '#2a080a', '#e07a48', 'bone'))
            q = spline(path, 20)
            for t in (.16, .27, .38):
                i = int(t * len(q)); put(P(ring(h * K * (1 - .34 * t), .07, 28, 8).aim(q[i], q[i + 1] - q[i]), GOLD, mat='metal'))
        for k in range(4):                                                # a mane of plates down the cheek
            put(P(leaf((2.0 - .25 * k) * K, .66 * K, .10, .08, .5, -.1).rot(0, s * (66 + 24 * k), 0).move(*at(s * 1.15, .3 + .2 * k, .1 - .42 * k)), D0, D2, 'skin'))
    lamp(at(0, -4.6, -2.6), '#ff4a18', 300, 1); lamp((0, 15.5, 15), '#ff7a38', 1500, 2)
    # the rock and the one who calls
    put(P(lathe([(3.4, -1), (2.5, .35), (1.5, .80), (0, .86)], 48, 3).scale(1.25, 1, 1), '#12050a', '#4a1a1e', 'bone'))
    for x, y, h in ((-3.6, 1.6, 1.5), (3.7, 1.2, 1.7), (-3.0, -1.2, .8), (3.3, -1.5, .7)):
        put(P(ball((h, h, h * .8), 24, 14).move(x, y, 0), '#12050a', '#3a1418', 'bone'))
    actor('frostvane', 'summon', 30, (0, -.4, .86), 14, 1.12)
    lamp((-2.8, -5.5, 4.8), '#ffe0c8', 620, 1); lamp((0, 2.2, 3.6), '#ff7a30', 420, .8)
    embers(60, '#ffa030', (-4.5, 4.5), (0, 7), (.5, 13), (.02, .06))
    look((0, -11.4, 2.6), (0, 2.2, 5.0), 48)


# ================================================================ Magician: Falling Constellation

GLYPH = (   # our own runes, strokes in a unit square
    [((0, .62), (.36, .22)), ((.36, .22), (0, -.18)), ((0, -.18), (-.36, .22)), ((-.36, .22), (0, .62)), ((0, -.18), (0, -.62)), ((-.44, -.22), (-.24, -.58)), ((.44, -.22), (.24, -.58))],
    [((-.36, -.55), (-.36, .55)), ((-.36, .55), (.38, .12)), ((.38, .12), (-.36, -.18)), ((.10, -.55), (.40, -.30))],
    [((-.40, .50), (.40, -.50)), ((.40, .50), (-.40, -.50)), ((-.48, 0), (-.16, 0)), ((.16, 0), (.48, 0))],
    [((0, .60), (-.45, -.10)), ((-.45, -.10), (.45, -.10)), ((.45, -.10), (0, .60)), ((0, -.10), (0, -.60))],
)


def rune(i, r, p, turn=(0, 0, 0)):
    """A rune cut from light in a round golden rim, front to -Y."""
    gs = [P(lathe([(0, -.06), (.92, -.06), (.92, .05), (0, .05)], 48, 1, 40).rot(90), '#1a0748', '#4a1f9c', 'gem'), P(ring(1.0, .095, 56, 12).rot(90), GOLD, mat='metal'), G(ring(.84, .022, 56, 8).rot(90).move(0, -.08, 0), '#d8b8ff')]
    for a, b in GLYPH[i % 4]:
        gs.append(G(tube([(a[0], -.11, a[1]), ((a[0] + b[0]) / 2, -.12, (a[1] + b[1]) / 2), (b[0], -.11, b[1])], .075, 14, 3), '#fff4d0'))
    put(*group(gs, turn, p, r))


def magician():
    sky('#8a3cc8', '#3c1a86', '#0b0524', .62); sun((.5, .8, -.7), '#e0c8ff', 1.8)
    ground('#1c0d40'); hills(['#241055', '#38197a'], 15, 2.6, 5)
    d = np.array([.50, .16, .85])
    for i, (x, y, z, r, L) in enumerate(((-.70, -.8, 3.20, 1.60, 8.6), (2.55, 2.4, 6.1, .80, 6.0), (-2.75, 2.6, 7.4, .74, 5.0), (2.75, .4, 2.15, .62, 4.4), (.75, 5, 9.1, .60, 4.2))):
        p = np.array([x, y, z])
        for k, (w, c, a) in enumerate(((1.10, '#7a3cff', .62), (.74, '#c88aff', .72), (.38, '#fff2d0', .90))):
            put(fx(tube([tuple(p + d * L * t * (1 - .12 * k) + (0, r * 1.25 - .10 * k, 0)) for t in (0, .3, .65, 1)], [r * w * .86, r * w, r * w * .52, 0], 28, 10), c, c, a, 0., tuple(d)))
        put(glowdisc(r * 2.6, '#a86aff', tuple(p + (0, r * 1.2, 0)), .85))
        rune(i, r, tuple(p), (0, 16 - 9 * i, -8 + 4 * i))
        lamp(tuple(p + (0, -1.6, 0)), '#d0a0ff', 150 * r, .6)
    pts = [(-4.2, 12.6), (-2.5, 14.3), (-.4, 13.2), (1.7, 15.0), (3.9, 13.4), (5.2, 15.4)]          # the constellation they fell from
    q = [(x, 20, z) for x, z in pts]
    for a, b in zip(q, q[1:]):
        put(G(tube([a, b], .035, 8, 2), '#b890ff'))
    for i, p in enumerate(q):
        put(G(star(.42 if i % 2 else .30, 4, .36, .05).move(p[0], 19.7, p[2]), '#fff4d0'))
    # where the first one strikes: a ring of light on the ground
    for r, w in ((2.3, .07), (3.2, .045)):
        put(G(ring(r, w, 80, 8).scale(1, 1, .3).move(-1.2, -.2, .04), '#c090ff'))
    put(glowdisc(3.4, '#8a4aff', (-1.2, .9, .5), .55))
    q = np.random.RandomState(8)
    for _ in range(46):
        put(G(star(q.uniform(.05, .13), 4, .36, .02).move(q.uniform(-9, 9), 22, q.uniform(4, 19)), '#f4e8ff'))
    embers(26, '#ffe0a8', (-4, 4), (-1.5, 2), (.3, 7), (.03, .07), 5)
    look((0, -11.5, 3.4), (0, 1, 4.65), 46)


# ================================================================ Fish: Drowning Current

def fish():
    sky('#2f86d8', '#123f92', '#050f33', .6); sun((.35, .7, -.9), '#d8ecff', 2.8)
    f = lambda r: -4.6 * np.exp(-r / 1.35)                                # the funnel
    rr = np.concatenate([np.linspace(.42, 4, 26), np.linspace(4.6, 26, 10)])
    n = 120
    a = np.linspace(0, TAU, n, endpoint=False)
    v, col = [], []
    for r in rr:
        w = np.cos(3 * (a + 2.6 * np.log(r + .25)))                       # three arms wind down
        z = f(r) + .16 * w * min(r, 2.2) * math.exp(-max(r - 5, 0) / 5)
        v += list(np.stack([r * np.cos(a), r * np.sin(a), z], 1))
        t = np.clip(.42 + .36 * w + .10 * min(r / 5, 1), 0, 1)[:, None]
        base = np.array(forge.rgb('#0a2670')) * (1 - t) + np.array(forge.rgb('#4aa4f4')) * t
        col += [(*c, 1.) for c in base]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rr) - 1) for j in range(n)]
    F = [q[::-1] for q in F]
    put(forge.Geo(np.array(v), F, col, mat='gem', sharp=180))
    for arm in range(3):                                                  # foam along the arms, in rounded ropes
        for off, w0, c in ((0, .115, '#ffffff'), (.22, .07, '#d8ecff'), (.44, .045, '#a8d4ff'), (-.22, .06, '#c4e2ff'), (-.42, .035, '#8cc4ff')):
            r = np.linspace(.55, 7.6, 60)
            th = -2.6 * np.log(r + .25) + arm * TAU / 3 + off * .55
            pts = [(q * cos(t), q * sin(t), float(f(q)) + .16 * min(q, 2.2) * math.exp(-max(q - 5, 0) / 5) + .05) for q, t in zip(r, th)]
            put(P(tube(pts, [w0 * min(1, .35 + q / 3.2) * (1 - (q / 7.7) ** 5) + .004 for q in r], 12, 1), '#a8d0ff', c, 'skin'))
    put(G(disc(.5, -3.45), '#0a1a50')); lamp((0, 0, -1.2), '#6ab8ff', 200, .6)
    # the crown goes down, tilted, still shining
    cr = [P(band([(.98, 0), (1.12, .04), (1.15, .30), (1.06, .62), (.98, .62), (1.04, .30), (.96, .04)], 64, 2, 60), '#b8741a', '#ffe28a', 'metal'),
          P(ring(1.13, .085, 64, 10).move(0, 0, .06), GOLD, mat='metal'), P(ring(1.08, .06, 64, 10).move(0, 0, .58), GOLD, mat='metal')]
    for i in range(8):
        t = i * TAU / 8
        big = i % 2 == 0
        h = 1.05 if big else .66
        cr += [P(tube([(1.05 * cos(t), 1.05 * sin(t), .5), (1.14 * cos(t), 1.14 * sin(t), .5 + h * .55), (1.22 * cos(t), 1.22 * sin(t), .5 + h)], [(.24, .09), (.15, .07), .05], 16, 6), '#c8841e', '#fff0a0', 'metal'),
               P(ball(.145 if big else .10, 18, 12).move(1.24 * cos(t), 1.24 * sin(t), .56 + h), '#fff4d8' if big else GOLD, mat='gem' if big else 'metal'),
               P(ball((.13, .13, .15), 18, 12).move(1.16 * cos(t + TAU / 16), 1.16 * sin(t + TAU / 16), .32), '#e0263c' if i % 2 else '#3ad0ff', mat='gem')]
    put(*group(cr, (-20, 20, 14), (.05, -.05, -.70), 1.42))
    lamp((-1.6, -3.0, 3.4), '#fff0c8', 420, .7); lamp((2.6, 2.2, 1.6), '#8ad0ff', 220, .7)
    put(glowdisc(3.0, '#ffe0a0', (0, 1.6, -.2), .38))
    q = np.random.RandomState(6)
    for _ in range(40):                                                   # spray thrown out round the rim
        t, r = q.uniform(0, TAU), q.uniform(1.9, 4.6)
        put(P(ball(q.uniform(.04, .13), 14, 9).move(r * cos(t), r * sin(t), float(f(r)) + q.uniform(.3, 1.9)), '#d8f0ff', mat='gem'))
    look((0, -9.4, 7.4), (0, .55, -.15), 42)


# ================================================================ Tech: Core Salvage

def tech():
    sky('#3a4456', '#161a24', '#05060a', .6); sun((.5, .8, -.8), '#f0f6ff', 2.6)
    CY, W0, W1, K0, K1 = '#5ae8ff', '#8f99a8', '#fbfdff', '#0b0d12', '#3a404c'
    ground('#14171e', mat='metal')
    # the new machine: a white torso with an open round socket
    o = np.array([0, 2.2, 4.35])
    at = lambda x, y, z: tuple(o + (x, y, z))
    put(P(lathe([(0, -2.7), (1.15, -2.6), (1.55, -1.6), (2.25, .1), (2.5, 1.25), (1.9, 2.05), (.8, 2.3), (0, 2.35)], 56, 4).scale(1.12, .74, 1).move(*o), W0, W1, 'bone'))
    put(P(band([(1.18, -.30), (1.52, -.22), (1.60, .10), (1.42, .34), (1.18, .28), (1.10, 0)], 72, 3, 180).rot(90).move(*at(0, -1.75, .15)), '#5a6270', '#f4f8ff', 'metal'))
    put(P(lathe([(0, 0), (1.22, 0), (1.22, .1), (0, .1)], 56).rot(90).move(*at(0, -1.62, .15)), '#080a10', mat='metal'), G(ring(1.12, .045, 72, 8).rot(90).move(*at(0, -1.98, .15)), CY))
    for i in range(12):
        t = i * TAU / 12
        put(P(ball(.075, 12, 8).move(*at(1.43 * cos(t), -2.08, .15 + 1.43 * sin(t))), '#c8d2e0', mat='metal'))
    for s in (-1, 1):
        put(P(ball((1.18, 1.05, 1.12), 44, 26).move(*at(s * 3.0, -.1, 1.1)), W0, W1, 'bone'), P(ring(.98, .09, 48, 10).rot(0, 90 - s * 14, 0).move(*at(s * 3.32, -.1, 1.0)), '#2a2f3a', mat='metal'),
            G(tube([at(s * 2.35, -1.02, 1.55), at(s * 3.0, -1.18, 1.5), at(s * 3.72, -.82, 1.25)], .05, 10, 6), CY),
            P(tube([at(s * 3.35, 0, .3), at(s * 3.75, -.1, -1.2), at(s * 3.45, -.5, -2.6)], [.52, .44, .50], 24, 6), K0, K1, 'metal'),
            P(tube([at(s * 3.42, -.55, -2.2), at(s * 3.2, -1.1, -3.4), at(s * 2.9, -1.6, -4.4)], [.60, .66, .50], 24, 6), W0, W1, 'bone'),
            G(tube([at(s * 1.72, -1.38, 1.35), at(s * 1.62, -1.62, .2), at(s * 1.18, -1.45, -1.3)], .035, 10, 8), CY))
    # its head, sunk between the shoulders: a long closed visor with a first line of light
    put(P(band([(.95, 1.75), (1.35, 1.85), (1.42, 2.25), (1.15, 2.55), (.90, 2.35)], 56, 3, 180).scale(1.1, .9, 1).move(*o), K0, K1, 'metal'),
        P(ball((.90, 1.02, 1.12), 48, 30).move(*at(0, -.05, 3.05)), W0, W1, 'bone'),                     # a smooth closed helm
        P(tube([(.96 * sin(t) , o[1] - .05 - 1.06 * cos(t), o[2] + 3.02 + .10 * abs(sin(t))) for t in np.linspace(-1.25, 1.25, 13)], [(.05, .06)] + [(.10, .21)] * 11 + [(.05, .06)], 18, 3), '#020306', '#10151e', 'gem'),
        P(tube([at(0, -.86, 3.86), at(0, .10, 4.26), at(0, .95, 3.75)], [(.06, .05), (.15, .16), (.05, .05)], 18, 8), K0, K1, 'metal'),
        P(tube([at(-.62, -.70, 2.42), at(0, -1.12, 2.30), at(.62, -.70, 2.42)], [(.10, .16), (.15, .26), (.10, .16)], 18, 8), K0, K1, 'metal'))
    for s in (-1, 1):
        put(G(tube([(.99 * s * sin(t), o[1] - .05 - 1.19 * cos(t), o[2] + 3.02 + .13 * t) for t in np.linspace(.16, .74, 7)], [.012, .035, .05, .055, .05, .035, .012], 12, 3), '#c8fbff'),
            P(ball((.16, .34, .34), 28, 16).move(*at(s * .90, 0, 3.0)), K0, K1, 'metal'),
            P(tube([at(s * .55, -1.50, 1.85), at(s * 1.35, -1.55, 1.70), at(s * 2.05, -1.00, 1.70)], [(.10, .10), (.14, .10), (.06, .06)], 14, 6), K0, K1, 'metal'))
    for k in range(3):                                                    # dark ribs below the socket
        put(P(tube([at(-1.35 + .16 * k, -1.02 + .10 * k, -1.45 - .36 * k), at(0, -1.42 + .10 * k, -1.62 - .36 * k), at(1.35 - .16 * k, -1.02 + .10 * k, -1.45 - .36 * k)], [.07, .13, .07], 14, 8), K0, K1, 'metal'))
    # the core, on its way in, with arcs of light to the socket
    c = np.array([0, -1.5, 4.5 - .1])
    put(G(ball(.56, 40, 26).move(*c), '#d8fbff'), glowdisc(1.75, CY, tuple(c + (0, .35, 0)), .80), glowdisc(1.0, '#ffffff', tuple(c + (0, -.75, 0)), .55))
    for t in ((90, 0, 0), (64, 0, 36), (64, 0, -36)):
        put(P(ring(.80, .06, 64, 10).rot(*t).move(*c), '#dfe8f4', mat='metal'))
    lamp(tuple(c + (0, -1.6, 0)), CY, 230, .7)
    q = np.random.RandomState(4)
    for i in range(7):
        t = i * TAU / 7 + .3
        a, b = c + .62 * np.array([cos(t), .1, sin(t)]), np.array(at(1.12 * cos(t), -1.9, .15 + 1.12 * sin(t)))
        put(G(tube([tuple(a), tuple(a * .6 + b * .4 + q.uniform(-.14, .14, 3)), tuple(a * .3 + b * .7 + q.uniform(-.14, .14, 3)), tuple(b)], [.03, .035, .03, .015], 8, 5), '#e8fdff'))
    # below: the fallen one, black, with an empty broken socket; its hand still reaches up
    e = np.array([-.1, -2.1, .2])
    ft = lambda x, y, z: tuple(e + (x, y, z))
    put(P(ball((2.5, 1.3, 1.02), 48, 26).move(*ft(.2, .4, 0)), K0, '#4a5260', 'metal'), P(ball((.86, .84, .80), 36, 22).move(*ft(-2.35, -.35, .35)), K0, '#4a5260', 'metal'),
        P(ball((.52, .30, .30), 28, 16).rot(0, 0, 12).move(*ft(-2.45, -1.0, .35)), '#050608', mat='gem'),
        P(band([(.60, -.12), (.84, -.10), (.88, .10), (.72, .20), (.58, .08)], 56, 3, 180).rot(28).move(*ft(.35, -.55, .78)), '#2a2f38', '#9aa4b4', 'metal'), P(disc(.62, .02).rot(28).move(*ft(.35, -.55, .78)), '#020304', mat='metal'))
    for i in range(3):
        put(P(tube([ft(.35 + .3 * (i - 1), -.6, .8), ft(.2 + .42 * (i - 1), -.9, 1.3 + .1 * i), ft(.5 + .55 * (i - 1), -.95, 1.55 - .18 * i)], [.05, .045, .04], 10, 8), '#2a2f38', '#7a8494', 'metal'), G(ball(.075, 12, 8).move(*ft(.5 + .55 * (i - 1), -.95, 1.55 - .18 * i)), CY))
    put(fx(tube([ft(.35, -.6, .8), tuple((e + c) / 2 + (.1, -.1, 0)), tuple(c)], [.13, .05, .10], 16, 8), CY, '#ffffff', .30, .85))
    embers(34, '#c8f8ff', (-3.4, 3.4), (-3, 0), (.6, 8), (.02, .05), 9)
    lamp((-5, -4.5, 9), '#ffffff', 520, 1.5); lamp((5, 5, 8), '#a8d8ff', 700, 1)
    look((0, -12.4, 3.9), (0, 0, 4.0), 41)


# ================================================================ Sports: Call the Champion

def sports():
    sky('#ff9a3c', '#8a3410', '#160a10', .5); sun((.2, .9, -.8), '#ffcf98', 1.2)
    ground('#2a1712', mat='bone')
    # the tunnel: rounded ribs with a wall of light at its end
    for i in range(7):
        y = -.6 + i * 1.7
        k = i / 6
        arch = [(3.35 * cos(t) * (1 if abs(cos(t)) < .97 else 1), y, 3.3 + 3.3 * sin(t)) for t in np.linspace(0, pi, 15)]
        put(P(tube([(3.35, y, -.2), (3.35, y, 1.7)] + arch + [(-3.35, y, 1.7), (-3.35, y, -.2)], [.52] * 19, 20, 3), ('#7a2f0c', '#3a160c')[i % 2], ('#ff9a40', '#a8501c')[i % 2], 'bone'))
        if i % 2 == 0:
            put(G(tube([(2.78 * cos(t), y - .1, 3.3 + 2.78 * sin(t)) for t in np.linspace(.35, pi - .35, 15)], .05, 10, 2), '#ffe0a0'))
    put(G(block((6.4, .1, 7.4), bevel=0).move(0, 12.4, 3.3), '#ffe6b0'), glowdisc(5.6, '#ffc060', (0, 9.6, 3.9), .95), glowdisc(3.4, '#ffffff', (0, 9.2, 4.1), .8))
    lamp((0, 8.6, 5.4), '#ffd08a', 2600, 1.5); lamp((0, 4.6, 6.0), '#ffb050', 700, 1)
    put(P(block((2.7, 15, .05), bevel=.02).move(0, 3.5, .02), '#c8480e', '#ff8a2c', 'cloth'))
    for s in (-1, 1):
        put(G(block((.09, 15, .04), bevel=0).move(s * 1.22, 3.5, .06), '#fff0d0'))
        put(P(tube([(s * 4.9, -1.0, -.2), (s * 4.9, -1.0, 7.2)], [.26, .20], 16, 3), '#3a201a', '#b87848', 'metal'), P(block((1.7, .34, 2.2), bevel=.14).move(s * 4.55, -1.1, 8.0), '#2a1612', mat='bone'))
        for u in (-.40, .40):
            for w in (-.62, 0, .62):
                put(G(ball((.29, .12, .25), 20, 10).move(s * 4.55 + u, -1.32, 8.0 + w), '#fff6d8'))
        put(glowdisc(2.7, '#ffd890', (s * 4.55, -1.7, 8.0), .60))
        beam((s * 4.4, -1.4, 7.8), (-s * 3.9, .3, -7.2), .35, 1.7, '#ffe0a0', .42)
    put(P(star(1.0, 5, .47, .20).move(0, -1.35, 7.35), '#ffe9a8', mat='metal'), P(ring(1.28, .11, 56, 12).rot(90).move(0, -1.12, 7.30), GOLD, mat='metal'))
    actor('uppercroc', 'summon', 33, (0, -.2, .05), 10, 1.62)
    lamp((-2.6, -6.0, 5.0), '#ffe8d0', 820, 1); lamp((2.8, -4.5, 2.0), '#ff9a50', 160, 1)
    embers(40, '#ffd890', (-3.2, 3.2), (-2, 6), (.3, 7), (.02, .06), 2)
    look((0, -12.6, 2.6), (0, .6, 4.0), 43)


# ================================================================ Myth: Aegis of the Ancients

def myth():
    sky('#ffd98a', '#c87a2c', '#3a1a2c', .72); sun((.45, .8, -.8), '#ffe6b0', 3.2)
    ground('#8a5a2a')
    for i in range(8):
        put(P(block((11 - i * .5, 1.0, .46), bevel=.06).move(0, -.6 + i * .85, .20 + i * .42), '#b88a4c', '#fff0cc', 'bone'))
    for x, y in ((-3.9, 5.2), (3.9, 5.2), (-3.1, 9.6), (3.1, 9.6)):
        n0 = set(bpy.data.objects)
        column(x, y, 9.0, .70, '#b08040', '#fff0c8')
        for o in set(bpy.data.objects) - n0:
            o.location.z += 2.4
    put(glowdisc(8.4, '#ffcf6a', (0, 8.4, 6.0), .95), glowdisc(4.4, '#fff4c8', (0, 8.0, 6.0), .8))
    for i in range(18):                                                   # rays that stand behind the shield
        t = i * TAU / 18 + .17
        L = 5.6 if i % 2 else 4.4
        g = tube([(2.6 * cos(t), 3.2, 5.2 + 2.6 * sin(t)), ((2.6 + L) * cos(t), 3.4, 5.2 + (2.6 + L) * sin(t))], [.20, .62], 14, 2, 'none')
        g.mat = 'fx'
        put(g.grad('#ffe8a0', '#ffc860', (cos(t), 0, sin(t)), a0=.55, a1=0.))
    c, R = (0, .9, 5.2), 2.95
    T = lambda g: g.scale(R).rot(90).rot(-5, 0, 7).move(*c)
    put(T(P(lathe([(0, .30), (.30, .285), (.62, .205), (.80, .11), (.80, .03), (0, .03)], 96, 3), '#a8650f', '#ffe48c', 'metal')),
        T(P(band([(.80, .04), (.84, .15), (.93, .19), (1.0, .11), (1.0, -.02), (.90, -.07), (.80, -.02)], 96, 3, 180), '#b8741a', '#fff0a8', 'metal')),
        T(P(ring(.80, .022, 96, 10).move(0, 0, .13), '#fff4c0', mat='metal')), T(P(ring(.44, .022, 80, 10).move(0, 0, .262), '#fff0b0', mat='metal')))
    for i in range(24):
        t = i * TAU / 24
        put(T(P(ball((.034, .034, .026), 14, 9).move(.915 * cos(t), .915 * sin(t), .185), '#fff6d0', mat='metal')))
    lift = lambda r: float(np.interp(r, (0, .30, .62, .80), (.30, .285, .205, .11)))
    for i in range(16):                                                   # a sun beaten into the metal
        t = i * TAU / 16
        L = .30 if i % 2 == 0 else .20
        p = [(r * cos(t), r * sin(t), lift(r) + .012) for r in (.46, .46 + L * .5, .46 + L)]
        put(T(P(tube(p, [(.055, .03), (.045, .026), .006], 14, 5), '#d08a1c', '#fff4b8', 'metal')))
    for s in (-1, 1):                                                     # laurel round the heart
        for k in range(6):
            t = -pi / 2 + s * (.35 + k * .42)
            p = np.array([.355 * cos(t), .355 * sin(t), lift(.355) + .02]); u = np.array([-sin(t) * s, cos(t) * s, 0]); w = np.array([cos(t), sin(t), 0])
            for q in (-1, 1):
                e = p + (u * .8 + w * q * .55) * .115
                put(T(P(tube([tuple(p), tuple((p + e) / 2 + (0, 0, .01)), tuple(e)], [.008, (.032, .016), .004], 12, 5), '#c07a18', '#ffe890', 'metal')))
    put(T(G(ball((.175, .175, .09), 40, 20).move(0, 0, .30), '#fff0b8')), T(P(ring(.20, .030, 56, 12).move(0, 0, .30), GOLD, mat='metal')), glowdisc(2.0, '#fff0b0', (.05, -.4, 5.3), .55))
    lamp((-3.5, -5, 8.5), '#fff0d0', 900, 1.2); lamp((3.4, -4, 2.6), '#ff9a40', 260, 1); lamp((0, 4.4, 5.2), '#ffd070', 700, 1)
    for s in (-1, 1):                                                     # braziers on the steps
        x = s * 3.25
        put(P(lathe([(0, 0), (.5, 0), (.22, .25), (.18, .9), (.62, 1.35), (.72, 1.62), (.60, 1.60), (0, 1.35)], 40, 3).move(x, -1.0, .35), '#8a5010', '#ffd070', 'metal'))
        S.flame(x, -1.0, 1.9, .55)
        lamp((x, -1.6, 2.6), '#ffa040', 110, .4)
    embers(34, '#fff0b0', (-4, 4), (-2, 3), (.6, 9.5), (.025, .065), 7)
    look((0, -11.6, 3.1), (0, 1, 4.75), 45)


# ================================================================ Undead: Grave Dominion

def undead():
    sky('#2f8a78', '#123c40', '#040d14', .6); sun((-.4, .8, -.7), '#b8ffe8', 1.5)
    ground('#1c3a34'); hills(['#17332f', '#10262a'], 16, 3, 6)
    put(G(ball(2.5, 64, 32).move(3.8, 30, 17.5), '#e0fff0'), glowdisc(7.5, '#7af0d0', (3.8, 28, 17.5), .45))
    J0, J1, J2 = '#0f8a70', '#5ff0cc', '#f0fff8'
    for x, y, k, a in ((-3.5, 3.6, 1.35, 9), (3.6, 3.2, 1.35, -10), (-1.9, 7.4, 1.3, 4), (2.2, 7.8, 1.3, -5), (-4.9, 7.0, 1.2, 12), (5.0, 7.2, 1.2, -8)):
        stone_grave(x, y, k, a)
    # the open grave: a broken stone frame, light welling up
    put(G(disc(1.0, .03).scale(2.05, 1.5, 1).move(0, -.1, 0), '#8affdc'))
    for i in range(11):
        t = i * TAU / 11
        x, y = 2.35 * cos(t), -.1 + 1.75 * sin(t)
        put(P(block((1.15, .72, .55), bevel=.12).rot(0, (-16 if cos(t) > 0 else 16) * abs(cos(t)), math.degrees(t) + 90).move(x, y, .16 + .05 * (i % 3)), '#3f5e58', '#b8dcd0', 'bone'))
    put(P(block((2.3, .42, 3.0), bevel=.16).rot(-20, 24, 8).move(-2.75, .6, 1.15), '#2f4a46', '#8fb8ac', 'bone'), P(block((2.1, .42, 2.3), bevel=.16).rot(-24, -30, -10).move(2.8, .4, .95), '#2f4a46', '#8fb8ac', 'bone'))
    # the hand, palm to us: bones that glow, clothed in fire
    o = np.array([0, -.2, 3.75])
    at = lambda x, y, z: tuple(o + (x, y, z))

    def bone(a, b, w):
        """One finger bone: narrow in the middle, a knuckle at each end."""
        a, b = np.array(a), np.array(b)
        g = tube([tuple(a), tuple(a + (b - a) * .2), tuple((a + b) / 2), tuple(a + (b - a) * .8), tuple(b)], [w * .95, w * .92, w * .58, w * .84, w * .88], 20, 5); g.mat = 'skin'
        put(g.grad('#b8f8e0', '#ffffff', 'z'))

    def fire(path, w, a=.42):
        for k, (m, c0, c1, al) in enumerate(((2.5, '#0a6a54', '#1fc094', a * 1.5), (1.7, '#1fb088', '#6af0cc', a * 1.5))):
            g = tube([(x, y + w * m + .16, z + .10) for x, y, z in path], [w * m] * (len(path) - 1) + [.03], 20, 8); g.mat = 'fx'
            put(g.grad(c0, c1, 'z', a0=al, a1=al * .55))
    for x, X, L, w, bend in ((-.80, -1.75, 2.25, .185, .55), (-.27, -.68, 2.85, .205, .62), (.28, .52, 2.90, .205, .62), (.80, 1.62, 2.45, .185, .55)):
        J = [at(x * .55, .06, -.70), at(x * 1.08, 0, .55), at(x * .55 + X * .45, -bend * .10, .55 + L * .44), at(x * .20 + X * .82, -bend * .75, .55 + L * .78), at(X * 1.0, -bend * 1.75, .55 + L * .96)]
        for a, b, k in zip(J, J[1:], (1.05, 1.0, .88, .74)):
            bone(a, b, w * k)
        t = np.array(J[4]) - J[3]
        put(P(tube([J[4], tuple(np.array(J[4]) + t * .30 + (0, -.05, .10)), tuple(np.array(J[4]) + t * .55 + (0, -.16, .02))], [w * .62, w * .42, .03], 14, 6), '#3aa88a', '#e8fff4', 'skin'))
        fire([J[1], J[2], J[3], tuple(np.array(J[4]) + (0, .5, .75))], w)
    J = [at(.38, .02, -.95), at(1.12, -.10, -.30), at(1.80, -.38, .40), at(2.15, -.85, 1.12)]
    for a, b, k in zip(J, J[1:], (1.15, 1.0, .85)):
        bone(a, b, .22 * k)
    fire([J[0], J[1], J[2], tuple(np.array(J[3]) + (.1, .5, .6))], .22)
    for x, z, w in ((-.36, -.80, .26), (.02, -.72, .27), (.38, -.86, .25), (-.20, -1.10, .24), (.24, -1.14, .24)):      # the wrist
        put(P(ball((w, w * .8, w * .85), 20, 12).move(*at(x, 0, z)), '#b0f0d8', '#ffffff', 'skin'))
    bone(at(-.30, .05, -3.9), at(-.26, .02, -1.25), .30); bone(at(.36, .10, -3.9), at(.30, .04, -1.28), .25)
    fire([at(0, .1, -3.9), at(0, .1, -2.4), at(0, .1, -.9), at(0, .1, .9)], .55, .36)
    q = np.random.RandomState(5)
    for i, (x, z, k, ln) in enumerate(((-1.7, 6.0, .62, -8), (-.7, 6.9, .72, -3), (.35, 7.0, .72, 4), (1.4, 6.3, .62, 8), (2.25, 4.9, .5, 12), (-1.35, 3.6, .5, -10), (-1.0, 1.5, .55, -8), (1.1, 1.4, .55, 8))):
        S.flame(x, .9, z - .4, k * .8, ln, ('#0f9a7a', '#4ff0c8', '#e8fff4'))
    put(glowdisc(4.6, '#1fb890', (0, 1.8, 4.8), .75), glowdisc(2.4, '#7affdc', (0, 1.2, 1.0), .6))
    lamp((-1.5, -4.2, 6.4), '#f0fffa', 430, .7); lamp((0, -.3, .9), '#5af0c8', 170, .8); lamp((-4, -5, 7), '#d8fff4', 90, 1)
    embers(44, '#a8ffe4', (-3.4, 3.4), (-1.5, 2.5), (.4, 9), (.025, .075), 11)
    tufts('#1f5a4c', '#5fae98', 26, 3.2, 7, .5, 4)
    look((0, -11.4, 3.3), (0, .8, 4.0), 44)


# ================================================================ Garden: Crimson Harvest

def garden():
    from human import rose
    sky('#7ad060', '#1f6a34', '#04180f', .6); sun((.45, .8, -.9), '#f0ffd8', 2.4)
    ground('#12381c'); hills(['#165226', '#0f3a1e'], 15, 4.5, 2)
    put(glowdisc(7.2, '#ff3a50', (0, 5.0, 5.4), .62), glowdisc(9, '#5ad05a', (0, 9, 6), .45))
    R0, R1, R2 = '#4a0212', '#c80a24', '#ff3a44'

    def bloom(p, r, turn, seed=0, big=False):
        rows = ((3, 14, .62), (5, 30, .82), (6, 48, 1.0), (7, 66, 1.14), (8, 84, 1.24)) if big else ((3, 14, .62), (5, 36, .84), (6, 60, 1.04), (7, 82, 1.14))
        g = rose(r, (R0, R1, R2), rows, seed).aim(p, turn, (0, 0, 1)); g.mat = 'skin'; g.sharp = 180
        put(g)
        n = np.array(turn, float) / np.linalg.norm(turn)
        put(glowdisc(r * 1.7, '#ff4050', tuple(np.array(p) + (0, .35, 0)), .75))
        lamp(tuple(np.array(p) + n * r * 2.0), '#ffb8a0', 60 * r * r, .5)
        lamp(tuple(np.array(p) + n * r * .78), '#ffb060', 26 * r * r, .12 * r)          # it glows from its heart
        for i in range(6):                                                # sepals
            put(P(leaf(r * 1.25, r * .42, .06, .04, .5, .10).rot(0, i * 60 + 12, 0).move(p[0], p[1] + .30 * r, p[2]), '#0f4a20', '#6ad04a', 'skin'))
    bloom((0, 0, 5.15), 1.95, (.05, -1, .22), 2, True)
    bloom((-2.55, .9, 2.25), .92, (-.25, -1, .35), 5); bloom((2.6, .7, 2.65), 1.0, (.25, -1, .30), 7); bloom((-2.65, 2.4, 7.9), .72, (-.3, -1, .1), 9); bloom((2.75, 2.6, 8.2), .66, (.3, -1, .05), 11)

    def vine(pts, r, n, seed):
        """A stem as thick as an arm, with round-tipped thorns."""
        c = spline(pts, 14)
        put(P(tube(pts, r, 22, 12), '#0d4420', '#58b83e', 'skin'))
        q = np.random.RandomState(seed)
        rr = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(r)), r)
        for i in np.linspace(3, len(c) - 5, n).astype(int):
            T = c[i + 1] - c[i]; T /= np.linalg.norm(T)
            v = np.cross(T, (0, 1, 0)); v /= np.linalg.norm(v); a = q.choice([-1, 1]); v = v * a + np.array([0, -q.uniform(.1, .7), 0]); v /= np.linalg.norm(v)
            b, L = c[i] + v * rr[i] * .7, .30 + rr[i] * 1.5
            put(P(tube([tuple(b), tuple(b + v * L * .55 + T * L * .10), tuple(b + v * L * .9 + T * L * .42)], [rr[i] * .55, rr[i] * .32, .025], 14, 6), '#5a0c1c', '#ff6a5a', 'bone'))
    vine([(-4.6, 1.4, -.4), (-3.6, .9, 1.8), (-3.75, 1.0, 4.4), (-2.6, 1.5, 6.9), (-.4, 1.8, 8.5), (1.9, 2.0, 8.9)], [.44, .40, .34, .28, .20, .06], 15, 1)
    vine([(4.5, 1.6, -.4), (3.7, 1.0, 1.6), (3.95, 1.0, 4.2), (3.1, 1.6, 6.7), (1.6, 1.9, 9.6), (-.6, 2.2, 10.6)], [.44, .40, .33, .27, .18, .05], 15, 2)
    vine([(-.4, .9, -.4), (.5, .7, 1.2), (-.25, .7, 2.7), (0, .6, 4.4)], [.36, .32, .28, .26], 8, 3)
    vine([(-5, -.6, .3), (-2.4, -1.2, .75), (.4, -1.5, .35), (2.8, -1.2, .85), (5.2, -.7, .3)], [.30, .28, .26, .28, .30], 13, 4)
    for x, y, z, L, a, b in ((-1.2, .5, 2.0, 1.9, -64, 14), (1.3, .5, 2.2, 1.9, 62, 14), (-3.9, .8, 5.4, 1.5, -40, 10), (4.0, .9, 5.3, 1.5, 44, 10), (-2.0, .3, .6, 1.5, -52, 20), (2.0, .3, .7, 1.5, 54, 20)):
        put(P(leaf(L, L * .52, .07, .06, .45, .18).rot(b, a, 0).move(x, y + 1.5, z), '#0f5a26', '#8ae05a', 'skin'))
    q = np.random.RandomState(3)
    for _ in range(30):                                                   # life rises from them, drop by drop
        x, y, z = q.uniform(-3.2, 3.2), q.uniform(-1.8, .4), q.uniform(.8, 9.6)
        r = q.uniform(.05, .13)
        put(G(lathe([(0, 0), (r, r * .9), (r * .62, r * 2.0), (0, r * 3.1)], 16, 3).move(x, y, z), '#ff5a5a'))
    embers(30, '#ffe0a0', (-3.6, 3.6), (-1.6, 1), (.6, 9.5), (.02, .05), 4)
    lamp((-4.5, -5, 8.5), '#fff4e0', 620, 1.2); lamp((4.5, -4, 3), '#9aff7a', 160, 1)
    look((0, -11.6, 4.6), (0, .6, 4.85), 45)


PICTURES = [dragon, magician, fish, tech, sports, myth, undead, garden]

if __name__ == '__main__':
    from PIL import Image
    opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    want = [a for a in sys.argv[1:] if '=' not in a]
    for fn in PICTURES:
        if want and fn.__name__ not in want:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rnd.seed(4)
        fn()
        B.setup(int(opt.get('spp', 48)))
        w = int(opt.get('w', 728))
        p = os.path.join(opt.get('out', '/tmp'), f'sign_{fn.__name__}.png')
        t = B.render(p, w, round(w * 8 / 7))
        if 'test' not in opt:
            Image.open(p).convert('RGB').resize((560, 640), Image.LANCZOS).save(os.path.join(S.OUT, f'sign_{fn.__name__}.webp'), quality=88, method=5)
        print(f'{fn.__name__} {t:.1f} s', flush=True)

"""Card pictures of the deck Dino with its present animals (Renewal in ART.md), and two shared traps: Maw of the Deep (pit) and Severed Word (deny)."""
import math

import numpy as np

import art_again  # noqa: F401  (loaded first, so that the pictures below win)
import art_signs  # noqa: F401
import art_spells  # noqa: F401
from art import *
from art import GRADE, TAU
from art_again import cast
from art_fields import nod, stand
from art_next import BRIGHT, scene
from art_signs import smoke
from art_spells import V3, block, stone_
from art_ways import coin, frame

ROAR = .8


def half_card(at, h, turn_, a, b, side, burn='#ffb45a', glow=1.0):
    """What is left of a card of the game, h high, on one side of a straight cut from a to b (in parts of its height, middle 0, 0). side: 1 or -1."""
    im = bpy.data.images.load(os.path.abspath(os.path.join(ROOT, 'assets', 'cards', 'back.webp'))); W, H = im.size; w, r = h * W / H, h * .045
    P = [V3((sx * (w / 2 - r) + r * math.cos(t), sy * (h / 2 - r) + r * math.sin(t), 0)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(a0, a0 + 90, 8))]
    a, b = V3((*a, 0)) * h, V3((*b, 0)) * h; d = (b - a).normalized(); n = V3((-d.y, d.x, 0)) * side; Q, cut = [], []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]; s, t = (p - a).dot(n), (q - a).dot(n)
        if s >= 0: Q.append(p)
        if s * t < 0: x = p + (q - p) * (s / (s - t)); Q.append(x); cut.append(x)
    k, z = len(Q), V3((0, 0, h * .012)); m = bpy.data.materials.new('back'); nt, N, L = nodes(m); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); i = N('ShaderNodeTexImage'); i.image = im
    L(i.outputs[0], p.inputs['Base Color']); L(i.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value, p.inputs['Roughness'].default_value = glow, .4
    o = mesh([q + z for q in Q] + [q - z for q in Q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], solid('#c9a24e', .3, .9), False, 'card'); o.data.materials.append(m); o.data.polygons[0].material_index = 1
    l = o.data.uv_layers.new(name='uv'); V = Q + Q
    for q in o.data.loops: l.data[q.index].uv = (V[q.vertex_index].x / w + .5, V[q.vertex_index].y / h + .5)
    e = tube([cut[0], cut[1]], h * .014, shine(burn, 7), 10); e.parent = o; o.location, o.rotation_euler = at, [math.radians(q) for q in turn_]
    return o


@art
def deny():
    """Severed Word: one black blade comes down out of the corner, and the rival's shining card is two pieces that mean nothing."""
    stage(None); backdrop('#4a1226', '#14040c', '#5a1630'); camera((0, -6, 1.6), (0, 0, 1.6), lens=50, focus=(0, -.2, 1.6), f=6); frame(.07)
    half_card((-.24, .10, 1.80), 2.45, (90, 15, 14), (.40, .62), (-.40, -.50), -1, glow=1.2); half_card((.26, .05, 1.36), 2.45, (90, -9, -12), (.40, .62), (-.40, -.50), 1, glow=1.2)
    a, b = V3((2.05, -.75, 4.15)), V3((-1.32, -1.05, .16)); d = (b - a).normalized(); s = d.cross(V3((0, -1, 0))).normalized(); n, V, E = 40, [], []
    for i in range(n):
        k = i / (n - 1); p = a + (b - a) * k + s * .20 * 4 * k * (1 - k); w = .27 * min(1, (1 - k) / .22) ** .75 + .004; V += [p - s * w * .55, p + V3((0, -.05, 0)) - s * w * .12, p + s * w * .45, p + V3((0, .05, 0)) - s * w * .12]; E.append(p + s * w * .45 + V3((0, -.012, 0)))
    mesh(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], solid('#0c0810', .30, .8), False, 'blade'); tube(E, .017, shine('#fff0f4', 8), 8)
    sweep([(2.5, -.2, 3.7), (1.2, -.5, 2.0), (-.2, -.7, .7), (-1.5, -.8, .1)], [.3, .9, .7, .1], '#ff6f92', 1.3, '#ffffff', seed=4, streak=1.3, alpha=.40)
    halo((.0, 5, 1.8), 4.8, '#e04a78', .85, 1.4)
    lamp('AREA', (-3, -4, 4), '#ffe0d0', 3, to=(0, 0, 1.6), size=2); lamp('AREA', (3.4, -2.6, 1.0), '#ff9ab8', 5, to=(.4, -.8, 2.0), size=1.2); lamp('SPOT', (-3, 3.5, 5), '#ffc0a0', 24, to=(0, 0, 1.6), size=.4, angle=50)


def fang(root, tip, lean, r, mat):
    """One tooth of something very large: broad at the root, bent, sharp."""
    a, b, c = V3(root), V3(tip), V3(lean); P = [a * (1 - t) ** 2 + (a + (b - a) * .5 + c) * 2 * t * (1 - t) + b * t * t for t in np.linspace(0, 1, 22)]
    return tube(P, [r * (1 - t ** 1.7) + .006 for t in np.linspace(0, 1, 22)], mat, 24)


@art
def pit():
    """Maw of the Deep: the newcomer has hardly landed when the ground under him turns out to be a mouth."""
    stage(None); backdrop('#0a2230', '#0a2c44', '#2a6c8c'); g = np.random.RandomState(12); st = [stone_(c, .92, 1.5) for c in ('#5a6a76', '#4a5863', '#66747c')]; c = V3((0, .5, 0)); R, h = 2.05, 1.35
    G = {(i, j): ((i - 4.5) * h + (.5 * h if j % 2 else 0) + g.uniform(-.2, .2), (j - 3.2) * h + g.uniform(-.2, .2)) for i in range(10) for j in range(10)}
    for i in range(9):
        for j in range(9):
            C = [V3((*G[q], 0)) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; m = sum(C, V3()) / 4; d = math.hypot(m.x - c.x, m.y - c.y)
            if d < R + .15: continue
            C = [m + (q - m) * .97 for q in C]; k = max(0, 1 - (d - R) / 1.5); a = math.atan2(m.y - c.y, m.x - c.x)
            block([q[:2] for q in C], -.6, 0, st[(i * 3 + j) % 3], i * 9 + j, (.3 * k * math.cos(a), .3 * k * math.sin(a), k * g.uniform(.1, .35)), (24 * k * math.sin(a), -24 * k * math.cos(a), g.normal(0, 3) * k))
    v = cast('regnath', 'attack', ROAR, face=-38, size=1.0, glow=.4, tilt=(-20, 10)); stand(v, .15, .8, -1.05)
    ivory = solid('#c9b892', .5); age(ivory, next(q for q in ivory.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.2)
    for i in range(15):
        a = TAU * (i + .5) / 15 - math.pi / 2; u = V3((math.cos(a), math.sin(a), 0)); f = max(0, -math.sin(a)); z = (2.15, 1.45)[i % 2] * (1 - .42 * f) * g.uniform(.92, 1.08)
        fang(c + u * R * 1.02 + V3((0, 0, -.8)), c + u * R * (.44 + .12 * f) + V3((0, 0, z)), u * .55, .30, ivory)
    gum = solid('#5a1a1c', .5); age(gum, next(q for q in gum.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.2); tube([c + V3((R * 1.05 * math.cos(a), R * 1.05 * math.sin(a), -.34 + .06 * math.sin(15 * a))) for a in np.linspace(0, TAU, 160)], .30, gum, 20)  # the lip of it
    camera((-.3, -6.6, 3.0), (.05, .3, 1.15), lens=40, focus=(0, -.2, 1.4), f=7, roll=-4); frame(.03)
    lamp('POINT', c + V3((0, -.3, -.9)), '#ff5a20', 6, size=.7); lamp('AREA', (-3.6, -4, 5), '#dff0ff', 3.6, to=(0, 0, 1.4), size=1.6); lamp('SPOT', (3.2, 5, 6.5), '#9fe0ff', 60, to=(0, .5, 1.5), size=.5, angle=50); lamp('SPOT', (-4, 4.5, 5), '#9fe0ff', 34, to=(0, .5, 1.5), size=.5, angle=50)
    halo((.2, 9, 3.2), 6.5, '#4fa8cc', .7, 1.4); rocks(16, c + V3((0, 0, .3)), 2.6, .12, mat=st[0], seed=5, lo=.1)


@art
def way_dino():
    """Crushing Advance: the great shield that was to stop him is in two halves; Tricerion's horns come through between them, the crest of the herd stands behind him like a sun."""
    scene('dino', sky=1.15, dark=.95, at=(0, 5, 0)); GRADE.update(BRIGHT); camera((-.2, -6.8, .75), (0, 0, 1.75), lens=36, focus=(-.4, -.8, 1.5), f=7, roll=4)
    h = cast('tricerion', 'attack', .47, face=-54, size=1.30, glow=.5); stand(h, 1.05, .9, .02)
    coin('dino', (2.55, 4.6, 5.15), .95, face=-6, tilt=6, glow=.5)
    iron, brass = solid('#3c4a5a', .38, .85), solid('#c09a50', .3, .9); age(iron, next(q for q in iron.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.3, 'metal'); g = np.random.RandomState(3)
    crack = [(x, y) for x, y in zip((.06, -.10, .02, .15, -.04, .05), np.linspace(-.95, .95, 6))]
    for sg, at, turn in ((-1, (-1.35, -.55, 2.95), (80, 58, -34)), (1, (-1.62, -1.25, 1.02), (78, 78, -30))):
        r = 1.15; E = [(math.cos(a), math.sin(a)) for a in np.linspace(-math.pi / 2 + .25, math.pi / 2 - .25, 28)]; C = [(sg * x * r, y * r) for x, y in E] + [(x * r, y * r) for x, y in crack[::-1]]; k = len(C)
        dome = lambda x, y: .28 * (1 - (x * x + y * y) / r ** 2)
        V = [(x, y, dome(x, y) + .05) for x, y in C] + [(x, y, dome(x, y) - .05) for x, y in C] + [(sg * .45 * r, 0, dome(.45, 0) + .06), (sg * .45 * r, 0, dome(.45, 0) - .04)]
        o = mesh(V, [(i, (i + 1) % k, 2 * k) for i in range(k)] + [((i + 1) % k + k, i + k, 2 * k + 1) for i in range(k)] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], iron, False, 'shield')
        for q in (tube([(sg * x * r, y * r, .02) for x, y in E], .075, brass, 12), tube([(sg * x * r * .60, y * r * .60, .22) for x, y in E], .035, brass, 10), tube([(x * r, y * r, dome(x * r, y * r) + .05) for x, y in crack], .016, shine('#ffd08a', 5), 6)): q.parent = o
        o.location, o.rotation_euler = at, [math.radians(q) for q in turn]
    rocks(22, (-1.7, -1.2, 1.7), 1.3, .07, mat=iron, seed=6, lo=.05); halo((-1.75, -.2, 2.0), 1.0, '#ffe0a0', .9, 2)
    lamp('SPOT', (-4, -5.5, 6), '#fff0d4', 34, to=(0, 0, 1.6), size=.4, angle=42); lamp('AREA', (4, 3.5, 4.5), '#ffb860', 10, to=(.5, .8, 1.8), size=1.6); lamp('AREA', (2.5, -5, 2.0), '#ffe8d0', 3, to=(.2, 0, 1.5), size=2)
    frame(.08)

"""The pictures of Bird with the monsters of December 25, and the shared `burn` with the red archer. Deep blue sky, calm, one thing in each picture.
Read after the other art files, so it takes the place of the scenes of the same names there."""
import math

import numpy as np
from mathutils import Matrix, Vector

import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
import ui
from art import *
from art import GRADE, TAU
from art_again import cast
from art_bird_puppy import bough, plume, wind
from art_fields import bumps, puffs, stand, stone, terrain, vapour, world
from art_spells import air, bend, curve, hold
from art_spells import plume as fire
from art_ways import coin, frame

V3 = Vector
ui.DECKS.update(ui.NEW)
DEEP = dict(vignette=.30, contrast=1.05, sat=1.02, shadow='#10244e', light='#ffe9c4', bloom=.30)


def middle(h, x, y, z):
    """Puts the middle of a hero's box at a place in the air."""
    lo, hi = box_of(h); h['root'].location += V3((x, y, z)) - (lo + hi) / 2; bpy.context.view_layer.update(); return h


def bank(y, z, r, color, seed=1, n=6, step=1.0, bow=.05, soft=.25):
    """A row of clouds from side to side, higher at both ends."""
    q = np.random.RandomState(seed); puffs([(x * step + q.normal(0, .2 * step), y + q.normal(0, .3 * step), z + q.uniform(-.25, .25) * r + bow * x * x * step, r * q.uniform(.8, 1.25)) for x in range(-n, n + 1)], vapour(color, soft=soft), seed, .2)


@art
def field_bird():
    """Hallowed Ground: morning over the Cloud Eyrie. The great condor hangs before the low sun with both wings open, as wide as the sky; the little one on the bough looks up at him."""
    stage(None); backdrop('#f4d9a8', '#143a78', '#5a9ccc'); world(.45); GRADE.update(DEEP)
    camera((.6, -5.8, .7), (.0, 0, 2.2), lens=32, focus=(.2, 5, 3.2), f=8, roll=2)
    middle(cast('kondorath', 'summon', .8, face=-14, size=1.55, glow=.15, tilt=(8, 0)), .12, 6.5, 4.55)
    halo((.6, 16, 4.6), 7.5, '#ffe0a0', 1.1, 1.7)
    bank(20, -1.0, 2.8, '#a8bcdc', 3, 7, 2.6, .06); bank(11, -2.0, 1.9, '#6d8cbc', 5, 7, 1.7, .05); bank(5, -2.6, 1.9, '#38507f', 9, 7, 1.3, .05)
    bough([(-4.6, .9, .05), (-2.2, .2, .28), (-.2, -.05, .26), (1.8, .1, .06), (4.4, .9, .30)], .22, 3, '#7a5a48', '#3a2a2c')
    stand(cast('alcyrix', 'idle', .5, face=150, size=.95, glow=.3), -1.22, -.1, .47)
    lamp('SPOT', (2.5, 13, 8), '#ffdc98', 60, to=(.3, 6.5, 4.4), size=.6, angle=60); lamp('SPOT', (-5, 12, 6), '#ffdc98', 26, to=(.3, 6.5, 4.4), size=.6, angle=60)
    lamp('AREA', (-5, -1, 7), '#bcd8ff', 15, to=(.3, 6.5, 4), size=3); lamp('AREA', (-3, -4, 2.6), '#e8f2ff', 2.6, to=(-1, 0, 1), size=1.6); lamp('SPOT', (1.2, 3.5, 3.5), '#ffe0a0', 9, to=(-1, 0, .9), size=.4, angle=40)


@art
def way_bird():
    """Above the Storm: the small one shoots past the guard, who strikes at the air behind it. The emblem stands in the sky where it came from."""
    stage(None); backdrop('#cfe6f2', '#1a4c94', '#6fb0dc'); world(.5); GRADE.update(DEEP)
    camera((-.3, -6.2, 1.2), (0, 0, 2.05), lens=38, focus=(-.3, -.8, 2.0), f=7, roll=-6)
    coin('bird', (-.62, 2.4, 3.72), 1.30, face=3, tilt=-4, spin=-6)
    stand(cast('steinbjorn', 'attack', .95, face=-50, size=1.12, glow=.6), 1.90, 1.0, -.55)
    middle(cast('alcyrix', 'attack', .92, face=-52, size=1.55, tilt=(8, 0), glow=.3), -.62, -1.4, 1.52)
    wind([[(3.2, -.4, 2.0), (2.2, -.8, 1.85), (1.2, -1.1, 1.75), (.1, -1.3, 1.62)]], '#dff2ff', .9, .5, .5)
    bank(1.4, -.05, .8, '#7e9ccc', 3, 5, .95, .03); bank(-.5, -.45, .62, '#3c568e', 40, 5, .8, .05); bank(-1.2, -1.25, .75, '#33497c', 41, 5, .8, .03); bank(10, .3, 2.2, '#a4c0e2', 60, 5, 2.4, .05)
    lamp('SUN', (0, 0, 9), '#ffe0a8', 2.4, to=V3((0, 0, 9)) + V3((.6, .35, -.75)), size=.3); lamp('SPOT', (3.4, 5, 6), '#fff0c8', 40, to=(.8, .6, 2), size=.4, angle=44)
    lamp('AREA', (-3.4, -4.8, 2.8), '#e6f2ff', 5, to=(0, 0, 2.0), size=2); frame(.06)


@art
def sign_bird():
    """Feather Storm: one beat of the great wings, and the rival's strongest before us folds its own wings and crouches behind them."""
    stage(None); backdrop('#d6e8f2', '#184488', '#69a8d6'); world(.5); GRADE.update(DEEP)
    camera((.5, -6.4, .85), (.05, 0, 2.15), lens=37, focus=(0, .8, 2.8), f=7, roll=4)
    middle(cast('kondorath', 'summon', .5, face=-16, size=1.12, glow=.15, tilt=(6, 0)), -.12, 2.0, 3.85)
    stand(cast('torteron', 'defend', .9, face=8, size=.56, glow=.2, dark=.8), .22, -1.3, -.15)
    bank(9, .4, 2.2, '#9ab8dc', 12, 5, 2.4, .08); bank(3.6, -.7, .9, '#6484b8', 9, 6, 1.2, .04)
    terrain(lambda X, Y: .05 * bumps(X, Y, .8, 2) - .15, stone('reed', '#5c6a86', '#38445e', .9, 1.4, .4, cracks=.1), (-14, 14), (-8, 6))
    wind([[(-1.7, 1.6, 3.4), (-2.2, -.4, 2.5), (-1.6, -2.2, 1.4), (-.3, -3.6, .7)], [(1.7, 1.6, 3.6), (2.4, -.4, 2.9), (2.1, -2.2, 1.9), (1.0, -3.6, 1.0)]], '#ffffff', 1.3, .5, .6)
    for x, y, z, l, r, look in ((-1.4, -1.9, 2.0, .85, 40, (.3, -1, .2)), (1.6, -2.2, 2.35, .8, -50, (-.4, -1, .3)), (-1.0, -2.8, 1.1, .7, 70, (.2, -1, .5)), (1.95, -1.6, 1.3, .6, -35, (-.2, -1, .1)), (-1.9, .2, 3.0, .5, 20, (.4, -1, .2))): plume((x, y, z), l, l * .15, look, r, colors=('#ffffff', '#5a90d0', '#1c3f86'))
    lamp('SUN', (0, 0, 9), '#ffe0a8', 2.4, to=V3((0, 0, 9)) + V3((-.6, -.45, -.7)), size=.25); lamp('SPOT', (2.8, 7, 6.5), '#fff0c8', 20, to=(0, 1.8, 3), size=.4, angle=48)
    lamp('AREA', (-3.2, -5.0, 3.4), '#eaf4ff', 5, to=(0, 1.2, 2.8), size=2.4); frame(.075, 0, .87)


def arrow(tail, tip, r, head=.42, wood='#24140f', steel='#3a2a28'):
    """One arrow: shaft, a broad head with four edges, three feathers at its end."""
    tail, tip = V3(tail), V3(tip); d = (tip - tail).normalized(); a = d.cross(V3((0, 0, 1))).normalized(); b = d.cross(a); n = tip - d * head
    tube([tail, n + d * head * .3], r, solid(wood, .5)); w = head * .34
    P = [tip, n + a * w - d * head * .18, n + b * w * .5, n - a * w - d * head * .18, n - b * w * .5, n + d * head * .12]
    R = Matrix.Rotation(math.radians(55), 3, d); P = [tip + R @ (p - tip) for p in P]
    o = mesh(P, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], solid(steel, .42, .85, '#ff5a18', .16), False, 'head')
    for q in P[1:5]: tube([q, tip], [r * .17, r * .08], shine('#ffa850', 2.6), 6)  # its edges are red hot
    for k in range(3):
        u = Matrix.Rotation(TAU * k / 3 + .4, 3, d) @ a; q = tail + d * r * 3; h = head * .42
        mesh([q, q + d * h * 2.4, q + d * h * 1.9 + u * h * .7, q - d * h * .3 + u * h * .8], [(0, 1, 2, 3)], solid('#7c1420', .7), False, 'feather')
    return d


@art
def burn():
    """Rain of Cinders: the red archer has let go, and one burning arrow comes down at us."""
    stage(None); backdrop('#6a3a50', '#1a1636', '#4a2c50'); world(.75); GRADE.update(vignette=.35, bloom=.40, contrast=1.05)
    camera((.4, -4.6, 1.1), (.15, 0, 2.25), lens=31, focus=(-.2, -.4, 2.2), f=6, roll=6)
    h = cast('cinderin', 'attack', 1.3, face=34, size=1.62, glow=.8); stand(h, -.72, 1.3, -.95)
    tail, tip = V3((-.10, .6, 2.95)), V3((1.12, -2.35, 1.18)); d = arrow(tail, tip, .034, .52)
    g = np.random.RandomState(4); u = d.cross(V3((0, 0, 1))).normalized(); w = d.cross(u); L = (tip - tail).length; b = tip - d * .50
    fire(curve(b, b - d * L * .95 + V3((0, 0, .25))), [.13 * q for q in np.interp(np.linspace(0, 1, 20), (0, .08, .25, 1), (.15, .9, 1.15, .25))], air('#ffb050', '#ff2a08', 2.4, .5, 1.3, 3.5, .02))
    for k in range(18):
        a = TAU * k / 18 + g.uniform(-.2, .2); e = u * math.cos(a) + w * math.sin(a); l = L * g.uniform(.35, 1.1)
        P = [b - d * l * s + e * (.05 + .17 * s ** .7) + V3((0, 0, .22 * s * s)) + (u * math.sin(6 * s + a) + w * math.cos(5 * s + a)) * .10 * s for s in np.linspace(0, 1, 16)]
        fire(P, [.042 * g.uniform(.6, 1.4) * q for q in np.interp(np.linspace(0, 1, 16), (0, .15, .35, 1), (.3, .9, 1, .08))], air('#ffc060', '#ff3a10', 4.5, .85, 1.1, 2, .1), 12)
    halo((-.6, 7, 3.6), 5.4, '#e06a6a', .8, 1.5)
    bank(9, -1.5, 1.8, '#7a5a78', 7, 5, 2.0, .05)
    lamp('POINT', b - d * 1.2 + V3((0, -.2, .3)), '#ff8a3a', 5, size=.4); lamp('AREA', (-3.6, -3.0, 3.8), '#ffd8c8', 7, to=(-.8, 1.4, 2.8), size=1.6); lamp('SPOT', (2.6, 5.5, 5.5), '#ff8a70', 45, to=(-.8, 1.4, 2.6), size=.4, angle=45)
    sparks(16, (-1, -2, .8), (2.4, 1.5, 3.6), '#ff9a40', .009, 8, 4, d, .15, 4, near=2)

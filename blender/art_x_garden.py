"""The Garden pictures with the new monsters: field_garden, sign_garden, way_garden. The monsters are read from the files of the game (<slug>_web.glb).
  /opt/blender-venv/bin/python blender/art.py field_garden sign_garden way_garden [draft=1 out=build/art]
"""
import math
import subprocess

import art as kit
import art_decks  # noqa: F401  (loaded first, so that the pictures below win)
import art_fields as F
import art_signs as S
import art_spells as P
import art_ways as W
from art import *
from art_egypt_norse import plain_
from art_trooper import UNPACK

V3 = Vector


def star(slug, clip, t, x, y, z=0.0, **k):
    """A monster as the game shows it, its feet at (x, y, z): the packed file is opened into build/plain first."""
    a = os.path.join(kit.ROOT, 'assets', 'monsters', slug, slug + '_web.glb')
    b = os.path.join(kit.ROOT, 'build', 'plain', 'assets', 'monsters', slug, slug + '.glb')
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a):
        os.makedirs(os.path.dirname(b), exist_ok=True)
        subprocess.run(['node', '--input-type=module', '-e', UNPACK, os.path.abspath(a), os.path.abspath(b)], check=True, cwd=kit.ROOT)
    old, kit.ROOT = kit.ROOT, os.path.join(kit.ROOT, 'build', 'plain')
    try:
        h = hero(slug, clip, t, **k)
    finally:
        kit.ROOT = old
    return F.stand(plain_(h), x, y, z)


def pond(color='#04100e', r=60, z=0.0):
    """Black still water with a faint swell."""
    m = solid(color, .07)
    nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    n, b = N('ShaderNodeTexNoise'), N('ShaderNodeBump')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 1.6, 3; b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .16, .05
    c = N('ShaderNodeTexCoord'); L(c.outputs['Object'], n.inputs['Vector']); L(n.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    return mesh([(-r, -20, z), (r, -20, z), (r, r, z), (-r, r, z)], [(0, 1, 2, 3)], m, False)


def along(pts, n, wide, seed=1, size=(.6, 1.3)):
    """Places for petals that fly along a curve, thicker in its middle."""
    g, C, out = np.random.RandomState(seed), W.smooth(pts, 80), []
    for _ in range(n):
        i = int(g.uniform(0, 1) * 77) + 1; w = wide * (.35 + .65 * math.sin(math.pi * i / 79))
        out.append((C[i] + V3(g.normal(0, w, 3)), C[i + 1] - C[i - 1], g.uniform(*size)))
    return out


@art
def field_garden():
    """Hallowed Ground: on the black water of the glass garden the black lily opens and shines; over it, out of the night mist, rises the rose itself, wings wide."""
    stage(None, sky=.62); backdrop('#a9c4b4', '#0f2430', '#46707a')
    camera((-.5, -6.0, 1.0), (.15, 0, 2.30), lens=30, focus=(-.35, -.6, .8), f=7, roll=2)
    F.disc((-3.2, 40, 17.5), 8.2, '#eef6dc', 1.0)
    star('sylvagrand', 'idle', .6, .75, 9.0, -1.3, face=-12, size=2.12, glow=2.6)
    F.haze_sheet(5.6, 1.5, 28, 5.6, '#a8cabc', .62, 2, .5)
    pond()
    star('nymphaedra', 'idle', .5, -.30, -.7, .02, face=0, size=.90, glow=3.0)
    lamp('POINT', (-.30, -.95, 1.35), '#5affd0', 1.1, size=.25)
    S.key((-3.2, -4.6, 3.0), '#f2f6f0', 3.4, (-.3, -.5, .7), 1.8)
    S.key((6, 0, 8), '#ffd0c8', 22, (1.0, 8, 5), 3); S.key((-7, 2, 6), '#cfe4e0', 22, (.6, 8, 5), 3)
    lamp('SPOT', (-3, 20, 17), '#efffe6', 140, to=(1, 9, 6), size=1, angle=50)
    S.petals(along([(3.6, 6, 6.0), (2.6, 3, 4.0), (1.5, .6, 2.6), (-1.2, -.8, 1.5)], 14, .35, 3), .17, '#8c1230', '#c03048', 3, .10)
    GRADE.update(vignette=.32, sat=.92, contrast=1.0, bloom=.36)


@art
def sign_garden():
    """Crimson Harvest: everything ripe in the red field rises in one stream of petals and winds itself round the stag, into the sun behind his head."""
    stage(None, sky=.62); backdrop('#e2a184', '#1e2c4c', '#7c6474')
    camera((-.9, -5.6, 1.1), (.05, 0, 2.55), lens=31, focus=(-.4, -.6, 2.8), f=8, roll=-3); W.frame(.065)
    star('verdantis', 'idle', .0, .35, .5, -.25, face=-34, size=.92, glow=1.4)
    F.disc((.2, 30, 15.0), 7.6, '#ffd9a8', 1.0)
    for k, (C, n) in enumerate((([(-3.0, -1.0, .1), (-1.9, -1.7, .75), (-.2, -1.9, 1.15), (1.5, -1.0, 1.75), (1.75, .5, 2.6), (.9, 1.3, 3.4), (-.2, .7, 3.35)], 150), ([(3.0, .6, .2), (2.2, 1.6, 1.1), (.2, 2.0, 1.9), (-1.6, 1.0, 2.5), (-1.7, -.3, 3.3), (-.6, -.2, 3.75), (-.1, .4, 3.4)], 100))):
        S.petals(along(C, n, .13, 4 + k, (.7, 1.5)), .20, '#a80f28', '#d8283c', 4 + k, .18)
        sweep(C, [.08, .30, .40, .40, .34, .26, .12], '#e81c38', 1.1, '#ffa088', seed=3 + k, alpha=.65)
    halo((-.25, .9, 3.3), 1.5, '#ffb060', .5, 2)
    F.terrain(lambda X, Y: -.04 + .12 * F.bumps(X, Y, .5, 3), solid('#26301f', .9), (-22, 22), (-6, 14), 160)
    F.blades(9000, (0, 2.0, -.04), 7, .26, solid('#2c4a30', .8), 4, .02)
    S.key((-3.6, -4.4, 3.8), '#f8f4f0', 5, (0, 0, 2.6), 1.8); S.key((3.6, -2.6, 2.2), '#ffb8a8', 3, (.3, 0, 1.8), 1.6)
    lamp('SPOT', (2.0, 6, 6.5), '#ffdcb0', 50, to=(.1, .3, 2.6), size=.6, angle=52)
    GRADE.update(vignette=.32, sat=.95, contrast=1.0, bloom=.32)


@art
def way_garden():
    """Blood Thorns: the thorns of the seal hold the rival's wolf; he turns to grey stone, and his life runs in one red stream into the great trap."""
    stage(None, sky=.62); backdrop('#b4c4a8', '#1a2c3a', '#5c7c7c')
    camera((-.1, -6.1, 1.2), (.1, 0, 1.95), lens=34, focus=(0, -.6, 1.6), f=8, roll=-3); W.frame(.08)
    star('snaptrix', 'idle', .5, 1.0, 1.5, -.05, face=-24, size=1.0, glow=2.4)
    m = W.coin('garden', (.98, .10, 1.06), .76, face=-8, tilt=-4, spin=6); r = lambda x, y, z: W.on(m, x, y, z)
    h = star('vargrim', 'attack', 1.0, -1.12, -.3, 0, face=42, size=1.06, glow=.2, dark=.8); P.turned(P.mats_of(h), '#a2a8a2', (-1.0, 0, 1.0), n=(-1, 0, -.4), soft=.3, rough=.7, edge='#ff3040', power=1.2, light=1.0, line=.08)
    bark, thorn = solid('#17361f', .6), solid('#c07a2a', .45)
    W.bramble(W.smooth([r(-.8, -.4, .1), (-.35, -1.2, .55), (-1.3, -1.35, .80), (-2.2, -.5, 1.05), (-1.6, .4, 1.55), (-.75, -.5, 1.55), (-1.0, -1.25, 1.10), (-1.9, -1.1, .55)], 160), .075, bark, thorn, None, 1, 5, .3)
    C = [(-1.15, -.5, 1.55), (-1.05, -.7, 2.45), (-.45, -.5, 3.0), (.4, .1, 2.95), (.95, .9, 2.5)]
    sweep(C, [.16, .46, .62, .54, .26], '#f01c34', 2.0, '#ffa898', seed=3); tube(W.smooth(C, 80), [.012 + .035 * i / 79 for i in range(80)], shine('#e8202f', 2.6), 10)
    F.terrain(lambda X, Y: -.02 + .12 * F.bumps(X, Y, .5, 3), solid('#222c20', .9), (-22, 22), (-6, 14), 160); F.blades(7000, (0, 1.6, -.02), 6, .2, solid('#2c4a30', .8), 4, .018)
    S.key((-3.4, -4.4, 3.6), '#f4f6f4', 4.5, (-.8, -.3, 1.2), 1.8); S.key((3.4, -3.8, 3.2), '#ffeadc', 5, (1.0, 1.0, 2.4), 1.6); lamp('SPOT', (.5, 6, 6), '#e4f6ea', 45, to=(.2, .6, 1.9), size=.5, angle=56)
    GRADE.update(vignette=.30, sat=.95, contrast=1.0, bloom=.32)

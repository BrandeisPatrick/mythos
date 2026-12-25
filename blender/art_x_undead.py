"""The pictures of Undead with the monsters the deck has now, and the shared picture `revive`. Read after the other art files, so it takes the place of
the scenes of the same names there.      /opt/blender-venv/bin/python blender/art.py revive [draft=1 out=build/art]"""
import math

from art import *
from art import GRADE, TAU
from art_again import cast, pit
from art_fields import bare, shaft, stand, trim
from art_next import BRIGHT, scene, veil
from art_signs import smoke
from art_ways import coin, frame

V3 = Vector


def grave(at, w, l, light, power=2.2, seed=1, high=3.4, face=0, open_=.62):
    """An open grave as long as a coffin: dark earth thrown up round it, one light standing in it."""
    at = V3(at); R = Matrix.Rotation(math.radians(face), 3, 'Z'); g = np.random.RandomState(seed); earth = solid('#34333d', .95); m, q, V = 72, 10, []
    out = [(0, -l), (w * .55, -l), (w, -l * -.35), (w * .6, l), (-w * .6, l), (-w, l * .35), (-w * .55, -l)]
    P = np.array(out + out[:1], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.linspace(0, d[-1], m, endpoint=False); ring = np.stack([np.interp(s, d, P[:, i]) for i in (0, 1)], 1); wob = 1 + .5 * np.sin(np.arange(m) * TAU * 5 / m + seed) + g.uniform(-.3, .3, m)
    for j in range(q):
        t = j / (q - 1); k = .92 + t * open_; h = w * .34 * math.sin(math.pi * t) ** .7
        V += [at + R @ V3((x * k, y * (1 + (k - 1) * w / l), h * (.8 + .35 * wob[i]) - .03)) for i, (x, y) in enumerate(ring)]
    mesh(V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(q - 1) for i in range(m)], earth, name='earth')
    bare(mesh([at + R @ V3((x, y, .035)) for x, y in ring], [tuple(range(m))], shine(light, power), False, 'grave'))
    rocks(16, at + V3((0, 0, .12)), w * 1.9, w * .14, up=1.2, mat=earth, seed=seed, lo=at.z + .04)
    return earth


def rose(h):
    """The middle of the rose window on Obsequia's staff."""
    e = h['rig'].evaluated_get(bpy.context.evaluated_depsgraph_get()); return h['rig'].matrix_world @ next(b for b in e.pose.bones if 'window' in b.name).head


def behind(p, d):
    """The place d metres behind p, as the camera sees it."""
    e = bpy.context.scene.camera.location; return p + (p - e).normalized() * d


@art
def field_undead():
    """Hallowed Ground: over the yard stands the headmistress, as high as the chapel; the rose window on her staff is the moon, and one small servant stands in its light."""
    scene('undead', sky=.95, dark=.8); GRADE.update(BRIGHT); camera((.6, -9.4, .75), (.25, 0, 4.1), lens=27, focus=(.4, -4.2, 1.0), f=9); trim(lambda x, y, z: not (y > 3 and abs(x) < 8 and z > .3))
    b = cast('obsequia', 'idle', .5, face=8, size=5.3, glow=1.1); veil(b, '#2f6d80', .20, .30); stand(b, 1.3, 13, -5.2); w = rose(b)
    halo(behind(w, 1.5), 6.0, '#8fe6ee', .8, 1.8); smoke((0, 10.0, .6), 24, 4.6, '#1d4552', '#7cc4cc', .8, .9, 3.0, 2.0, .30)
    h = cast('taperling', 'idle', .6, face=22, size=1.3, glow=1.4); stand(h, -.95, -4.3, .02)
    lamp('SPOT', w + V3((0, -3, 0)), '#aef4f6', 120, to=(-.95, -4.2, .4), size=.5, angle=13); lamp('AREA', (-4, -8.5, 4), '#fff4e4', 3.6, to=(-1, -4.3, 1), size=1.6)
    lamp('AREA', (9, 3, 13), '#cfeefa', 22, to=(1, 13, 7), size=4); lamp('AREA', (-6, 1, 8), '#dff6ff', 12, to=(1, 13, 8), size=3)
    frame(.05)


@art
def way_undead():
    """Night Class: when the turn begins servants rise until two stand there. The medal hangs over the yard like a moon; under it two graves have opened."""
    scene('undead', sky=1.0, dark=.85, at=(1, 3, 0)); GRADE.update(BRIGHT); camera((-.2, -6.8, 1.35), (0, 0, 1.75), lens=39, focus=(0, -.8, 1.3), f=8, roll=-2)
    coin('undead', (0, 1.5, 2.45), 1.32, face=-5, tilt=-5, glow=.35, colour='#c8fbff'); smoke((0, .75, .55), 6.2, 1.5, '#27424c', '#7fc4cc', .7, .8, 2, 2.0, .35)
    for s, x, z, k, t, f in (('hushby', -1.12, -.42, 1.42, .6, 16), ('taperling', 1.12, -.36, 1.38, .5, -16)): pit((x, -.75, 0), .56, seed=int(x * 9) + 33, power=2.2, n=0); q = cast(s, 'idle', t, face=f, size=k, glow=1.0); stand(q, x, -.75, z)
    lamp('AREA', (-3.5, -6, 5), '#fff2e0', 5.0, to=(0, -.6, 1.4), size=2); lamp('AREA', (3.5, 4, 5), '#7fdce8', 9, to=(0, 0, 1.8), size=1.6)
    frame(.10)


@art
def sign_undead():
    """Raise the Yard: the headmistress lifts her rose window, and in every free place a grave opens and a servant comes up."""
    scene('undead', sky=.8, dark=.75, at=(0, 7, 0)); GRADE.update(BRIGHT); camera((.35, -6.3, 1.15), (.0, 0, 2.45), lens=36, focus=(0, .6, 2.6), f=8, roll=3)
    b = cast('obsequia', 'attack', 1.0, face=6, size=1.42, glow=1.1); stand(b, .42, 1.7, -1.55); w = rose(b); halo(behind(w, .9), 2.6, '#6fdfe8', 1.0, 1.8)
    for s, x, y, z, k, t, f, r in (('fetchet', -1.18, -1.2, -.42, 1.22, .5, 24, .60), ('hushby', 1.42, -1.2, -.42, 1.22, .8, -18, .52)): pit((x, y, 0), r, seed=int(x * 7) + 40, power=2.4); q = cast(s, 'idle', t, face=f, size=k, glow=1.0); stand(q, x, y, z)
    lamp('POINT', w + V3((0, -.7, 0)), '#8ff0f4', 2.2, size=.4); lamp('AREA', (-3.5, -5.5, 4.4), '#fff2e0', 6.0, to=(.1, .2, 1.9), size=2); lamp('AREA', (4, 5, 5), '#7fdce8', 12, to=(0, 1.5, 2.2), size=1.8)
    frame(.08)


@art
def revive():
    """Dawn of the Fallen: out of the opened grave comes the strongest one that fell, up to the hips already, before one clear pillar of light."""
    scene('undead', sky=.42, dark=.6, at=(0, 7, 0)); GRADE.update(BRIGHT); GRADE.update(shadow='#16204a', bloom=.34); camera((-.55, -5.6, .85), (0, 0, 1.62), lens=36, focus=(0, -.2, 1.6), f=6, roll=-3)
    trim(lambda x, y, z: not (abs(x) < 3.2 and z > .3))
    earth = grave((0, .1, 0), 1.0, .85, '#ffe9bd', 5.0, 4); h = cast('loamund', 'idle', .4, face=-12, size=1.72, glow=1.2); stand(h, .12, .15, -2.0)
    shaft((.12, 1.3, -.1), (.12, 1.5, 10), 2.1, 3.0, '#ffd994', .9, 1.5); shaft((.12, 1.2, -.1), (.12, 1.4, 11), 1.35, 1.7, '#fff0cc', 2.6, 1.0)
    rocks(9, (0, .9, 1.5), 2.4, .17, up=1.7, mat=earth, seed=7, lo=.6, away=None)
    lamp('AREA', (0, 2.2, 3.2), '#ffe2a8', 9, to=(0, .1, 1.4), size=1.6); lamp('POINT', (0, -1.0, .35), '#ffd998', 1.0, size=.4); lamp('AREA', (-3.2, -5, 3.6), '#d6ecff', 4.2, to=(0, 0, 1.7), size=1.8)
    frame(.08)

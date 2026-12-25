"""The three pictures of Hero: the roofs at dusk, the power, the signature card. Violet evening, one magenta light, the second colours of the forms only as light."""
import math

from mathutils import Vector

import ui
from art import *
from art_trooper import place
from art_ways import coin, frame

ui.DECKS.update(ui.NEW)
FORMS = ('#b4de2e', '#2f6fff', '#8f65ff', '#1fc3d0', '#f2701c', '#ffc84a')  # swift, bastion, lance, wing, ember, final


@art
def field_hero():
    """Hallowed Ground: the hero stands on the roof; in the great setting sun between the houses stands who he will be."""
    place('hero', sky=.9, dark=.9, at=(-12.2, .8, 0))
    GRADE.update(vignette=.38, bloom=.28)
    hero('masquerin', 'defend', .9, at=(-.62, .1, 0), face=24, size=1.22, glow=.9)
    camera((.3, -4.3, .7), (.25, 2, 1.75), lens=32, focus=(-.6, 0, 1.2), f=6, roll=-2)
    frame(.05)
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=17, fill_type='NGON', location=(8.4, 64, 15), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(shine('#ffb48a', 1.15))
    hero('aurorin', 'idle', .4, at=(5.6, 42, -4.0), face=-8, size=7.4, glow=2.4, dark=.14, wear=0)
    mist(.007, '#ffb0b8', lo=(-40, 14, -6), hi=(45, 38, 12), glow='#c86a90')
    lamp('SUN', (5, 9, 5), '#ffb088', 2.2, to=(0, 0, 0))
    lamp('AREA', (-3, -3.2, 3.2), '#e8dcff', 5.5, to=(-.6, 0, 1.2), size=1.6)
    lamp('AREA', (2.6, 2.4, 3.0), '#ff7ab8', 5, to=(-.6, 0, 1.3), size=1.3)


@art
def way_hero():
    """Never the Same Mask: the hero has gone behind the sign on one side, and on the other steps out as another."""
    place('hero', sky=.55, dark=.7, at=(4, 6, 0))
    GRADE.update(vignette=.4, bloom=.3)
    coin('hero', (-.02, -.15, 1.82), .84, face=-4, tilt=5)
    hero('masquerin', 'attack', .55, at=(-1.12, .75, .0), face=48, size=1.22, glow=.5)
    hero('murarin', 'defend', .9, at=(1.3, .55, .0), face=-16, size=1.12, glow=.9)
    camera((.05, -5.3, .95), (.05, 0, 1.72), lens=38, focus=(0, -.2, 1.8), f=6, roll=5)
    frame(.04)
    sweep([(-2.2, 1.4, .5), (-1.0, 1.7, 2.5), (.4, 1.8, 3.1), (1.6, 1.5, 2.2), (2.2, 1.2, .9)], [.3, .8, 1.0, .8, .3], '#ff4a9c', 2.4, '#ffd8ec', seed=3)
    halo((.3, 8, 3), 5.5, '#ff9ab8', .45, 1.5)
    lamp('SPOT', (3.0, 3.4, 6), '#ff9ac8', 22, to=(.6, .4, 1.8), size=.3, angle=45)
    lamp('AREA', (2.8, -3.4, 3.6), '#f0e8ff', 5, to=(.8, .3, 1.6), size=1.5)
    lamp('AREA', (-3.4, -3.2, 3.2), '#e8dcff', 3.2, to=(-1, .4, 1.4), size=1.5)
    sparks(18, (-1.6, 0, .5), (1.8, 1.6, 3.2), '#ff9ac8', .009, 6, 4, (1, 0, .3), .2, 5, near=2.6)


@art
def sign_hero():
    """Last Stand: the shells of the fallen forms lie about; their lights run together in the clasp, and the hero rises once more."""
    place('hero', sky=.24, dark=.45, at=(0, 6, 0))
    GRADE.update(vignette=.45, bloom=.34)
    h = hero('masquerin', 'defeat', 1.5, at=(-.05, 0, 0), face=10, size=1.55, glow=1.4)
    camera((-.25, -4.4, .75), (.0, 0, 1.25), lens=36, focus=(0, -.2, 1.2), f=6, roll=-4)
    frame(.05)
    lo, hi = box_of(h); heart = Vector((lo[0] * .5 + hi[0] * .5, lo[1] - .02, lo[2] + (hi[2] - lo[2]) * .60))
    ends = ((-2.9, 1.6, .25), (-2.7, 2.4, 2.3), (-1.4, 3.0, 3.9), (1.5, 3.0, 3.9), (2.8, 2.4, 2.2), (2.9, 1.6, .25))
    for i, (e, c) in enumerate(zip(ends, FORMS)):
        e = Vector(e); m = (e + heart) / 2 + Vector((.25 * (-1) ** i, .3, .45)); sweep([e, m, heart + Vector((0, .35, .05))], [.65, .5, .14], c, 3.2, '#ffffff', seed=i + 2); lamp('POINT', e * .7 + heart * .3, c, .7, size=.3)
    halo(heart, .62, '#ff5aa8', 1.5, 2.2); lamp('POINT', heart + Vector((0, -.45, .1)), '#ff70b4', .9, size=.15)
    lamp('AREA', (-2.6, -3.4, 3.0), '#e8e0ff', 3.6, to=(0, 0, 1.2), size=1.5); lamp('SPOT', (.5, 3.8, 5.5), '#ffd0e4', 20, to=(0, 0, 1.4), size=.4, angle=45)
    sparks(24, (-1.8, -.2, .2), (1.8, 1.6, 3.0), '#ffd0e8', .009, 6, 1, seed=4, near=2.6)


@art
def make_hero():
    """Quick Change: the hero turns the clasp; round about stand the six others he can be, each made of his own light."""
    place('hero', sky=.30, dark=.42, at=(0, 6, 0))
    GRADE.update(vignette=.42, bloom=.3)
    six = (('galerin', .7), ('murarin', .9), ('lancerin', .8), ('alarin', .9), ('cinderin', 1.0), ('aurorin', .6))
    spots = ((-2.55, .25), (-2.2, 1.75), (-1.0, 2.72), (1.0, 2.72), (2.15, 1.75), (2.6, .25))
    for (n, t), (x, z), c in zip(six, spots, FORMS):
        q = hero(n, 'attack' if n not in ('murarin', 'aurorin') else 'idle', t, at=(x, 2.6, z), face=-10 * x, size=.92 if n != 'aurorin' else .72, wear=0); m = shine(c, .62)
        for o in q['body']: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.visible_shadow = False
    h = hero('masquerin', 'attack', .3, at=(0, 0, 0), face=8, size=1.18, glow=1.2)
    camera((0, -5.4, 1.15), (0, 0, 1.62), lens=31, focus=(0, -.1, 1.4), f=7, roll=0)
    frame(.05)
    lo, hi = box_of(h); mid = Vector((0, .35, 1.35))
    for r, w in ((1.32, .030), (1.46, .012)): tube([mid + Vector((r * math.cos(t), 0, r * math.sin(t))) for t in (TAU * i / 96 for i in range(97))], w, shine('#ff6ab0', 3.0))
    for i, c in enumerate(FORMS):
        a = math.radians(200 - 44 * i); orb(mid + Vector((1.39 * math.cos(a), 0, 1.39 * math.sin(a))), .09, c, 1.6, c); lamp('POINT', mid + Vector((1.2 * math.cos(a), -.3, 1.2 * math.sin(a))), c, .35, size=.2)
    halo(mid + Vector((0, .4, 0)), 1.5, '#ff5aa8', .5, 1.6)
    lamp('AREA', (-2.4, -3.6, 3.0), '#f0e8ff', 4.6, to=(0, 0, 1.3), size=1.5); lamp('SPOT', (0, 3.6, 5.5), '#ffb0d8', 18, to=(0, 0, 1.4), size=.4, angle=40)

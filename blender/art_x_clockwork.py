"""Clockwork renewed: the pictures of the deck with its present timepieces, and the evening that falls over the First Bell.
way_clockwork (Clepsamir, the hourglass) shows a current monster and stays in art_renewed.py.
The tracked pendulux.glb is an old one: build it first (blender/monsters/pendulux.py), or an old figure stands in field_clockwork."""
import math

import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
from art import *
from art_renewed import dial
from art_spells import drape, hold, plant, stone_
from art_trooper import place
from art_ways import frame


@art
def field_clockwork():
    """Hallowed Ground: the great clock tower is the place itself, seen from its foot; one small longcase clock stands before it."""
    place('clockwork', sky=.42, dark=.5, at=(0, 6, 0), keep=('floor', 'land')); GRADE.update(vignette=.4, bloom=.3)
    hero('campanorex', 'idle', 0, at=(1.15, 6.2, -.1), face=24, size=1.8, glow=1.0)
    hero('pendulux', 'attack', .6, at=(-1.22, -.1, 0), face=26, size=.70, glow=.5)
    camera((-.35, -4.2, .55), (.15, 4, 3.45), lens=25, focus=(.1, 3, 2), f=8, roll=2); frame(.02)
    halo((2.2, 24, 7.5), 11, '#ffb060', .55, 1.5)
    lamp('SPOT', (7, 13, 9), '#ffb060', 90, to=(.8, 6, 4), size=1, angle=55)
    lamp('AREA', (-5, -1, 6), '#c8d4ff', 34, to=(.9, 6, 5), size=3)
    lamp('AREA', (-2.6, -2.4, 2.4), '#fff0d8', 5, to=(-1.2, -.1, .9), size=1.2)
    mist(.008, '#ffcf9a', lo=(-30, 8, 0), hi=(30, 28, 7), glow='#6a5048')


@art
def sign_clockwork():
    """The Stopped Hour: the circle through which the rival calls is a clock; the great pendulum has struck into it, the hand stands still and the caller is stuck halfway."""
    place('clockwork', sky=.07, dark=.3, at=(0, 5, 0), keep=('floor', 'land')); GRADE.update(vignette=.45, bloom=.32)
    P = dial((.25, 1.0, .04), 2.35, 0, '#a98cff', '#e0d4ff', solid('#1c1826', .5), 3.0)
    hero('frostvane', 'summon', .9, at=(1.25, 3.4, -.9), face=-24, size=1.05, glow=.25, ghost='#a088ff')
    hero('horleon', 'idle', 0, at=(-.40, .45, -.58), face=24, size=.92, glow=.9, tilt=(0, -12))
    camera((.1, -4.6, 1.95), (.0, .7, 1.45), lens=32, focus=(-.5, .3, 1.4), f=6, roll=-4); frame(.075)
    lamp('POINT', (-.35, .3, .35), '#ffa030', 2.2, size=.3)
    lamp('POINT', tuple(P(0, .3, .5)), '#a080ff', 4, size=.5)
    lamp('SPOT', (-3.2, 3.6, 5.5), '#ffd098', 34, to=(-.5, .3, 1.4), size=.4, angle=45)
    lamp('AREA', (-2.4, -3.8, 3.4), '#fff0dc', 7, to=(-.5, .3, 1.4), size=1.6)
    lamp('AREA', (3.6, -2, 3.2), '#a8a0ff', 4, to=(.4, 1.0, 1.2), size=1.5)
    rocks(14, (-.4, .4, .1), 1.2, size=.09, up=.7, mat=solid('#4a4358', .8), seed=3)


@art
def dusk():
    """Curtain of Dusk: the evening falls over the First Bell like a heavy cloth; the glow in its crack is all that is still seen."""
    stage(None); backdrop('#ffb868', '#141a44', '#c8607a')
    h = hold(hero('tintamar', 'idle', 0, face=4, size=1.12, glow=1.3)); plant(h, -.1, .4, 0, 'body')
    drape(h, '#2a3890', '#ffb040', size=(9.0, 9.0), over=(-.4, 1.5), frames=62)
    camera((-.2, -6.0, 1.0), (.0, .2, 1.75), lens=36, focus=(-.2, -.8, 1.7), f=6, roll=-4); frame(.04)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(stone_('#2a2430', .9))
    halo((-1.2, 9, 1.8), 7, '#ffd08a', .9, 1.5)
    lamp('SPOT', (-4.5, 5, 3.2), '#ffb45a', 60, to=(-.3, .3, 1.6), size=.5, angle=50)
    lamp('SPOT', (4.5, 4, 5.5), '#8fa0ff', 34, to=(0, .3, 2.6), size=.5, angle=50)
    lamp('AREA', (-2.6, -5, 4.2), '#d8dcff', 5, to=(-.3, 0, 2.2), size=1.6)
    lamp('AREA', (2.8, -4, 1.2), '#ffcf98', 2, to=(-.3, 0, .8), size=1.4)

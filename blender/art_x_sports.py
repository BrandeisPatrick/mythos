"""Sports renewed: the pictures of the deck with its present things (a stadium that floats, a gun, a sled, a shuttlecock) and its fencer. Orange lacquer, ivory, gold; warm white light.
They take the place of the pictures of the same name in art_renewed.py, whose animals have left the deck."""
import math

import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
from art import *
from art_trooper import place
from art_ways import coin, frame


@art
def field_sports():
    """Hallowed Ground: the home ground itself hangs in the evening sky with every light burning; far below stands the thrower and looks up to it."""
    place('sports', sky=.55, dark=.6, at=(-3, 3, 0), keep=('floor', 'land')); GRADE.update(vignette=.4, bloom=.3)
    hero('stadiodon', 'idle', 0, at=(.60, 9.5, 1.75), face=-10, size=1.98, glow=.75, tilt=(-4, 5))
    hero('helikar', 'idle', 0, at=(-1.02, .3, 0), face=150, size=.50, glow=.5)
    camera((-.2, -4.4, .55), (.2, 4, 3.0), lens=27, focus=(0, 5, 3), f=8, roll=3); frame(.03)
    halo((1.0, 30, 11), 12, '#ff9a50', .55, 1.6)
    lamp('SPOT', (-7, 14, 14), '#ffb070', 80, to=(.5, 9.5, 6), size=1, angle=55)
    lamp('AREA', (4.5, -1, 7.5), '#fff0dc', 24, to=(.6, 9.5, 6), size=3)
    lamp('SPOT', (.55, 8.5, 5.0), '#ffd8a0', 22, to=(-.9, .3, .4), size=.6, angle=40)
    lamp('AREA', (-2.8, -2.6, 2.0), '#c8d4ff', 3, to=(-1.0, .3, .7), size=1.2)
    mist(.007, '#ffcfa8', lo=(-30, 8, 0), hi=(30, 28, 9), glow='#5a4038')


@art
def way_sports():
    """Fresh Legs: the sled has run its lap and falls back below; the fresh one is already in the air above the medal, its flame alight."""
    place('sports', sky=.45, dark=.6, at=(6, 6, 0), keep=('floor', 'land')); GRADE.update(vignette=.4, bloom=.3)
    coin('sports', (-.22, .35, 1.56), .72, face=-6, tilt=6, spin=-14)
    hero('laceron', 'idle', .1, at=(-.80, -.35, -.02), face=40, size=.60, glow=.12)
    hero('volanta', 'attack', .92, at=(1.12, .2, 2.02), face=-52, size=.62, glow=.8, tilt=(0, -34))
    camera((0, -5.3, 1.0), (0, 0, 1.72), lens=37, focus=(0, -.1, 1.8), f=6, roll=-6); frame(.03)
    sweep([(-2.6, 1.3, .5), (-1.2, 1.0, 1.2), (.2, 1.1, 2.1), (1.5, 1.3, 3.2)], [.2, .65, .85, .4], '#ff8a34', 2.2, '#ffe8c8', seed=2)
    halo((1, 8, 4.5), 6, '#ffc890', .4, 1.5)
    lamp('SPOT', (3.0, 3.4, 7), '#fff0d8', 34, to=(.6, .3, 2.6), size=.3, angle=45)
    lamp('AREA', (2.8, -3.6, 4.0), '#fff0e0', 5, to=(.7, 0, 2.6), size=1.5)
    lamp('AREA', (-3.4, -3.0, 2.6), '#c8d4ff', 4, to=(-.9, -.2, .6), size=1.6)
    sparks(16, (-1.6, -.2, .5), (2, 1.4, 3.6), '#ffd8a0', .009, 6, 5, (1, 0, 1), .15, 5, near=2.6)


@art
def sign_sports():
    """Call the Champion: the players' tunnel stands open, all light; the small shuttlecock makes way, and the great gun rolls out with its shot already burning."""
    place('sports', sky=.25, dark=.42, at=(0, 7, 0), keep=('floor', 'land')); GRADE.update(vignette=.44, bloom=.3)
    arch = lambda r, w: [(.45 + w * math.cos(t), 0, 1.9 + r * math.sin(t)) for t in np.linspace(0, math.pi, 25)]
    V = [(x, 5.2, z) for x, _, z in [(.45 + 2.1, 0, -.1)] + arch(1.85, 2.1) + [(.45 - 2.1, 0, -.1)]]
    mesh(V, [list(range(len(V)))], shine('#ffc890', .50), False)
    for k, w, c, p in ((2.28, .16, '#ff6a18', .8), (2.56, .05, '#ffe0b0', 1.6)):
        tube([(.45 + k, 5.0, -.1)] + [(x, 5.0, z) for x, _, z in arch(k - .25, k)] + [(.45 - k, 5.0, -.1)], w, shine(c, p), 10)
    hero('blitzhorn', 'attack', .85, at=(.62, 1.5, 0), face=-30, size=1.02, glow=.42)
    hero('volanta', 'idle', .5, at=(-1.30, -.35, -.18), face=62, size=.40, glow=.3)
    camera((-.25, -4.7, .85), (.1, 0, 1.40), lens=33, focus=(.2, .2, 1.3), f=6, roll=-4); frame(.05)
    for i, x in enumerate((-1.3, 2.6)): sweep([(.45 + (x - .45) * .5, 4.8, 1.5), (x, 2.5, .8), (.45 + (x - .45) * 1.7, .2, .05)], [.3, .7, 1.1], '#ffc890', .7, seed=i + 2)
    lamp('AREA', (.45, 4.6, 2.6), '#ffd0a0', 16, to=(.3, 0, 1.0), size=3)
    lamp('AREA', (-2.6, -3.8, 3.4), '#fff2e4', 7, to=(.3, .6, 1.1), size=1.6)
    lamp('AREA', (3.4, -2.8, 2.6), '#a8b8ff', 4, to=(.6, .6, 1.1), size=1.5)

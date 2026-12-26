"""Shark, with the maelstrom shark (megalorn) and the drill shark (shagrune) of December 25. way_fish (hammerhead and sawshark) shows monsters that are still current and stays as it is.
    /opt/blender-venv/bin/python blender/art.py field_fish sign_fish [draft=1 out=build/art]"""
import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
from art import *
from art import GRADE
from art_renewed import water
from art_trooper import place
from art_ways import frame

COLD = '#7fd8ff'


def throat(h, power, size=.3, colour=COLD, ahead=.9):
    """The whirlpool in the mouth lights the teeth, the jaws and whatever is before them. -> its place"""
    at = spot_of(h, 'maelstrom')
    root = h['root'].location
    out = Vector((at.x - root.x, at.y - root.y, 0)).normalized()
    lamp('POINT', at + out * ahead * h['root'].scale[0] * .5, colour, power, size=size)
    return at


@art
def field_fish():
    """Hallowed Ground: the drill shark shoots up from the sea floor; in the dark water over the ruins opens the mouth in which the maelstrom turns."""
    place('fish', sky=.30, dark=.55, at=(-2, 5, 0)); water('#020b18', '#0b3458', '#2f7fae'); GRADE.update(vignette=.42, bloom=.30, light='#e4f2ff')
    camera((.2, -4.4, .75), (.25, 2, 2.2), lens=29, focus=(-.5, 0, .9), f=7, roll=-3)
    hero('shagrune', 'attack', .62, at=(.38, .55, -.20), face=-50, size=.70, tilt=(-15, 0), glow=1.6)
    g = hero('megalorn', 'idle', .6, at=(1.7, 13.5, 3.35), face=-12, size=2.35, glow=2.6, dark=.75, wear=0)
    at = throat(g, 2.2, .6, ahead=1.6)
    halo((2.0, 24, 9), 14, '#4fb4e0', 1.0, 1.4)
    mist(.006, '#4a9ac8', lo=(-30, 8, -3), hi=(30, 26, 14), glow='#0a3a60')
    lamp('AREA', (-7, 19, 16), '#a8e4ff', 110, to=tuple(at), size=3)
    lamp('SPOT', (1.8, 3.6, 6), '#8ad0f8', 18, to=(-.4, .2, 1.0), size=.5, angle=45)
    lamp('AREA', (-2.6, -3.6, 2.6), '#c4e2ff', 6.5, to=(-.6, 0, 1.0), size=1.5); lamp('AREA', (2.6, -2.4, .7), '#5a9aff', 1.6, to=(-.2, 0, .8), size=1.0)
    sparks(26, (-2.2, -.4, .3), (3, 6, 4.6), '#c8f0ff', .012, 1.6, 1, seed=4, near=2.6)
    frame(.02)


@art
def sign_fish():
    """Drowning Current: out of the maelstrom in the great throat comes a current that takes one rival off its feet and carries it back, towards the hand it came from."""
    stage(None, sky=.5); backdrop('#04142a', '#14527f', '#0a2f52'); GRADE.update(vignette=.38, bloom=.28)
    camera((.1, -6.6, 1.5), (0, 0, 1.50), lens=36, focus=(.3, -2.0, 1.4), f=7, roll=-7)
    g = hero('megalorn', 'attack', .85, at=(-.15, 3.4, .02), face=-4, size=1.22, glow=2.4)
    at = throat(g, .55, .5, ahead=1.3)
    h = hero('hoplyon', 'attack', .55, at=(.55, -2.35, .50), face=24, size=.74, tilt=(-46, -30), glow=.4)
    aim = Vector((.25, -2.6, .95))
    for k in range(6):          # six arms wind out of the throat, close round the rival and open towards us
        a0 = k * TAU / 6 + .2; path = []
        for s in np.linspace(0, 1, 10):
            r, a = .22 + 1.75 * s ** 1.25, a0 - 3.4 * s
            path.append(at.lerp(aim, s) + Vector((math.cos(a) * r, 0, math.sin(a) * r)))
        sweep(path, [.04, .12, .22, .32, .40, .46, .48, .44, .30, .05], ('#4ab4ea', '#2a86c8')[k % 2], (1.2, .8)[k % 2], '#f0fcff', seed=k + 2, alpha=.85)
    halo((0, 14, 4), 10, '#3f9cd0', .7, 1.5)
    lamp('SPOT', (-4, 7, 9), '#a8e4ff', 60, to=(0, 2, 2), size=.5, angle=60); lamp('AREA', (4.2, -4, 6), '#d8eeff', 14, to=(0, 2, 2), size=2)
    lamp('AREA', (-2.6, -5.6, 3.2), '#fff0dc', 5, to=(.6, -2.3, 1.4), size=1.2); lamp('SPOT', (.2, 1.6, 2.2), '#8adcff', 6, to=(.6, -2.3, 1.3), size=.3, angle=50)
    sparks(30, (-2.5, -3, .2), (2.5, 2, 3.4), '#e8fbff', .012, 1.4, 2.4, (.1, -1, .1), .4, 4, near=2.8)
    frame(.04)

"""The three pictures of Racer: the circuit at night, the power, the signature card. Night blue, clear white light, and the lime cars as the brightest colour."""
import math

from mathutils import Vector

from art import *
from art_trooper import place
from art_ways import coin, frame


@art
def field_racer():
    """Hallowed Ground: the smallest car waits on the start line; behind the bend the city's lights have a face, and it is the truck's."""
    place('racer', sky=1.0, dark=1.15, at=(-2.5, 4, 0))
    GRADE.update(vignette=.35, bloom=.3)
    hero('kartouche', 'attack', .55, at=(-.62, .1, 0), face=26, size=1.15, glow=1.0)
    hero('behemotor', 'idle', .5, at=(4.6, 36, -2.5), face=-10, size=5.4, glow=3.0, dark=.16, wear=0)
    camera((.3, -4.4, .62), (.25, 2, 1.65), lens=31, focus=(-.6, 0, .9), f=6, roll=2)
    frame(.05)
    sweep([(-9, 13, .4), (-4, 16, .5), (2, 17.2, .5), (9, 15, .4)], [.3, .7, .7, .3], '#c6e61e', 3.0, '#f6ffd0', seed=2)
    mist(.014, '#8a98e0', lo=(-40, 14, -3), hi=(45, 34, 16), glow='#5a68b8')
    lamp('SUN', (-6, -5, 8), '#dfe6ff', 1.5, to=(0, 0, 0))
    lamp('AREA', (2.8, 2.6, 3.0), '#e4ecff', 5, to=(-.6, 0, .9), size=1.4)
    lamp('AREA', (-3, -3, 3.0), '#fff0e0', 4, to=(-.6, 0, .9), size=1.6)


@art
def way_racer():
    """First Blood: the lights are out, and the newcomer is through the sign already, in the first instant of its race."""
    place('racer', sky=.7, dark=.8, at=(3, 4, 0))
    GRADE.update(vignette=.4, bloom=.32)
    coin('racer', (.42, .5, 2.52), .92, face=-8, tilt=5, glow=.25, colour='#e8ffa0')
    hero('quartermane', 'attack', .85, at=(-.42, -.5, .02), face=34, size=.50, glow=1.0)
    camera((.15, -5.0, .7), (.05, 0, 1.75), lens=36, focus=(-.2, -.6, 1.3), f=6, roll=-6)
    frame(.04)
    sweep([(5.4, 8.5, .9), (3.0, 4.2, .6), (1.3, 1.4, .4), (.2, .0, .25)], [.3, .7, .9, .5], '#b8ccff', 2.0, '#ffffff', seed=2)
    sweep([(-3.6, 5.5, 1.2), (-2.2, 2.6, .7), (-1.6, .4, .3)], [.2, .5, .35], '#b8ccff', 2.2, '#ffffff', seed=5)
    halo((.4, 6, 2.6), 5.0, '#8a98f0', .55, 1.5)
    lamp('SPOT', (2.8, 3.6, 6), '#eaf0ff', 26, to=(.1, 0, 1.4), size=.3, angle=45)
    lamp('AREA', (-3, -3.8, 3.6), '#fff0e0', 7, to=(-.2, 0, 1.4), size=1.6)
    lamp('AREA', (3.4, -3, 3), '#8aa0ff', 3.2, to=(.4, 0, 1.6), size=1.6)
    sparks(22, (-1.6, -.4, .1), (1.8, 2.4, 2.6), '#e4ff80', .009, 6, 5, (-.3, -1, .1), .15, 5, near=2.4)


@art
def sign_racer():
    """Overtake: the shield is planted, the defender looks ahead, and the car is already round it; the glow of its tail lamps still lies in the bend."""
    place('racer', sky=.45, dark=.6, at=(0, 6, 0))
    GRADE.update(vignette=.42, bloom=.34)
    hero('pavisard', 'defend', .9, at=(1.12, 1.0, 0), face=-18, size=1.3, glow=.5, dark=1.0)
    hero('kartouche', 'attack', .8, at=(-.85, -.35, 0), face=30, size=.74, glow=1.0, tilt=(0, -9))
    camera((-.2, -4.6, .95), (.2, 0, 1.45), lens=34, focus=(-.6, -.6, .9), f=6, roll=7)
    frame(.05)
    way = [(6.0, 9.5, .5), (3.6, 5.6, .5), (.8, 4.0, .5), (-1.3, 2.7, .5), (-1.75, 1.2, .5), (-1.0, .1, .45)]
    sweep(way, [.3, .7, .9, 1.0, .9, .4], '#ff3c22', 4.0, '#ffd0a8', seed=2); sweep([(x, y, z + .55) for x, y, z in way], [.2, .35, .45, .45, .35, .2], '#ff5a30', 2.6, '#ffe0c0', seed=7)
    for p in ((-1.7, 1.6, .7), (.6, 3.9, .7)): lamp('POINT', p, '#ff5a34', 1.0, size=.4)
    lamp('SPOT', (3.0, 5.0, 6), '#dfe6ff', 26, to=(.6, 1.2, 1.4), size=.4, angle=45)
    lamp('AREA', (-3, -3.6, 3.2), '#fff0e0', 6, to=(-.6, -.4, .9), size=1.5)
    lamp('AREA', (4, -2.4, 3), '#8aa0ff', 3.4, to=(1, 1.6, 1.4), size=1.6)
    halo((.5, 14, 3), 7, '#7a88e8', .45, 1.5)
    sparks(24, (-1.8, -.6, .1), (1.4, 3, 1.6), '#e4ff80', .010, 7, 6, (-.6, -1, .1), .2, 5, near=2.4)

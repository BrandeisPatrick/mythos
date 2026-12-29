"""Card pictures of the Racer deck with the flying fleet: field_ (the home ground), way_ (First Blood), sign_ (Overtake).
  /opt/blender-venv/bin/python blender/art.py field_racer way_racer sign_racer [draft=1 out=build/art]
Night over the circuit, graphite hulls, and one light, lime: turbines, flames and the line that a racer leaves in the air.
"""
from art import *
from art_fields import stand
from art_trooper import place
from art_ways import coin, frame
from art_x_hero import cast

LIME, PALE = '#c6f03a', '#f4ffd0'
NIGHT = dict(vignette=.40, contrast=1.08, bloom=.32, sat=.92)


@art
def field_racer():
    """Hallowed Ground: small Kartouche on the start line; over the city behind the track hangs Behemotor, a saw blade of light as wide as the stands."""
    place('racer', sky=.55, dark=.75, at=(-2.5, 4, 0)); GRADE.update(NIGHT)
    camera((.2, -4.6, .75), (.15, 2, 1.95), lens=30, focus=(-.3, 0, .9), f=7, roll=2); frame(.05)
    b = cast('behemotor', 'idle', 0, face=-28, size=2.75, glow=1.2, dark=.55, tilt=(44, 0)); stand(b, 1.5, 15.5, 3.75)
    halo((2.4, 22, 9.0), 9, '#9cc820', .40, 1.6)
    h = cast('kartouche', 'attack', .55, face=24, size=.62, glow=1.0); stand(h, -.15, .1, .46)
    lamp('SUN', (-6, -6, 9), '#dfe6ff', 1.3, to=(0, 0, 0))
    lamp('AREA', (-2.4, -3.8, 2.2), '#eef2ff', 9, to=(-.2, 0, .8), size=1.6); lamp('AREA', (2.4, 2.4, 3.2), LIME, 2.6, to=(-.2, 0, .9), size=1.4)
    lamp('AREA', (-9, 6, 14), '#e8eeff', 38, to=(2, 15, 7), size=5)


@art
def way_racer():
    """First Blood: the lights are out, and Monopard is through the sign already, in the first instant of the race."""
    place('racer', sky=.45, dark=.6, at=(3, 4, 0)); GRADE.update(NIGHT)
    camera((.15, -5.2, .9), (.05, 0, 1.85), lens=35, focus=(-.2, -.6, 1.6), f=7, roll=-6); frame(.04)
    coin('racer', (.40, 1.0, 2.78), 1.02, face=-10, tilt=5, glow=.25, colour='#e8ffa0')
    h = cast('monopard', 'attack', 22 / 30, face=-36, size=.43, glow=1.0); stand(h, -.05, -.7, 1.02)
    sweep([(5.4, 5.6, 1.5), (3.2, 3.0, 1.55), (1.7, 1.2, 1.6), (.55, .0, 1.66)], [.25, .5, .6, .25], LIME, 2.4, '#ffffff', seed=2)
    halo((.5, 6, 2.8), 5.0, '#8fae30', .5, 1.5)
    lamp('SPOT', (3.2, 3.6, 6), PALE, 24, to=(.1, 0, 1.6), size=.3, angle=45)
    lamp('AREA', (-2.4, -4.6, 2.6), '#eef2ff', 9, to=(-.2, 0, 1.6), size=1.6); lamp('AREA', (3.4, -3, 2.4), LIME, 2.4, to=(.2, 0, 1.6), size=1.6)
    sparks(18, (-1.6, -.4, .6), (1.8, 2.4, 2.8), '#e4ff80', .009, 6, 5, (-.3, -1, .1), .15, 5, near=2.4)


@art
def sign_racer():
    """Overtake: the shield is planted and looks ahead, and Driftara is already past it; the light of her bend still hangs in the air."""
    place('racer', sky=.36, dark=.5, at=(0, 6, 0)); GRADE.update(NIGHT)
    camera((-.2, -4.9, 1.15), (.15, 0, 1.55), lens=33, focus=(-.5, -.6, 1.2), f=7, roll=6); frame(.05)
    cast('pavisard', 'defend', .9, at=(1.0, 1.7, 0), face=-14, size=.62, glow=.4, dark=1.0)
    h = cast('driftara', 'attack', 49 / 30, face=6, size=.45, glow=1.0, tilt=(10, 0)); stand(h, -.38, -.7, .50)
    way = [(5.6, 6.5, 1.9), (3.6, 3.2, 1.45), (2.2, 1.1, 1.0), (1.1, .1, .78), (.35, -.45, .80)]
    sweep(way, [.25, .50, .55, .40, .12], LIME, 2.6, '#ffffff', seed=2)
    lamp('POINT', (-.8, 1.8, 1.0), LIME, .7, size=.4)
    lamp('SPOT', (3.0, 5.0, 6), '#eaf0ff', 26, to=(.6, 1.2, 1.4), size=.4, angle=45)
    lamp('AREA', (-3.4, -4.4, 2.0), '#eef2ff', 5, to=(-.4, -.4, 1.1), size=1.5); lamp('AREA', (4, -2.4, 3), '#aab8e8', 3.4, to=(1, 1.4, 1.4), size=1.6)
    halo((.5, 14, 3), 7, '#8aa040', .4, 1.5)

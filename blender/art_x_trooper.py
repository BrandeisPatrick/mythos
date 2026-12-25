"""The pictures of Trooper once more, with the machine park: the place, the power, the signature card, and Star of Ruin on the siege tank.
      /opt/blender-venv/bin/python blender/art.py way_trooper [draft=1 out=build/art]"""
import math

import ui
from art import *
from art import GRADE, TAU, spot_of
from art_again import cast
from art_next import scene
from art_spells import V3, bend, boulder, cracks, hold, magma, mats_of, plant, rays, shift, stone_, wash
from art_trooper import place, pod
from art_ways import coin, frame

ui.DECKS.update(ui.NEW)


@art
def field_trooper():
    """Hallowed Ground: the three shields hold the pad round their fire; behind it, as large as a hill in the dust, stands the siege tank."""
    place('trooper', sky=.85, dark=.95, at=(-7.5, 3, 0))
    GRADE.update(vignette=.35, bloom=.3)
    h = cast('pavisard', 'idle', 0, face=-5, size=.54, glow=1.8); plant(h, -.62, -.1, .16, 'hull')
    b = hold(cast('bastigon', 'idle', .4, face=-34, size=4.4, glow=5.0, dark=.26, wear=0)); bend(b, 'gun', x=-1); plant(b, 4.6, 30, -.6, 'hull')
    camera((.35, -4.6, .62), (.25, 2, 1.65), lens=33, focus=(-.6, -.6, .9), f=6, roll=-2)
    q = spot_of(h, 'hull'); halo(q + V3((0, .1, 0)), .9, '#ffa040', 1.2); lamp('POINT', q + V3((0, -.32, 0)), '#ffa040', .35, size=.15)
    frame(.05)
    for p, q, w in (((-5.4, 34, 30), (-2.6, 30, 20.2), 1.2), ((-14.6, 40, 32), (-10.6, 38, 21.4), 1.1)):
        sweep([p, tuple((Vector(p) + Vector(q)) / 2 + Vector((.3, 0, 0))), q], [.4, w * .8, w], '#fff0d0', 1.7, '#ffffff', seed=3)
    pod((-2.4, 30, 19.4), 1.1, (0, 18), 5); pod((-10.4, 38, 20.8), 1.0, (0, 18), 5)
    mist(.013, '#ffd9a0', lo=(-40, 11, -3), hi=(45, 26, 13), glow='#e8a860')
    lamp('SUN', (-7, -4, 7), '#fff0d4', 2.6, to=(0, 0, 0))
    lamp('AREA', (2.6, 2.4, 3.2), '#ffd08a', 5, to=(-.7, 0, 1.0), size=1.4)
    sparks(20, (-2, 0, .4), (3, 6, 3.6), '#ffe0a8', .009, 4, 1, seed=4, near=2.4)


@art
def way_trooper():
    """Never Alone: the siege gun is shot to pieces and sinks; before its smoke has cleared, the dropship is there."""
    place('trooper', sky=.45, dark=.7, at=(4, 8, 0))
    GRADE.update(vignette=.4, bloom=.32)
    coin('trooper', (-.38, .1, 2.30), .76, face=-6, tilt=6, spin=0)
    b = hold(cast('ordnar', 'idle', 0, face=58, size=.47, glow=.0, dark=.45, tilt=(6, 16))); bend(b, 'gun', y=34); plant(b, -1.35, -.3, -.36, 'hull')
    s = cast('salvard', 'attack', .6, face=-24, size=.80, glow=3.0, tilt=(20, 8)); plant(s, .95, .7, 2.62, 'hull')
    camera((-.1, -5.4, .95), (.05, 0, 2.05), lens=36, focus=(.1, 0, 2.2), f=6, roll=-5)
    frame(.03)
    sweep([(3.9, 6, 9.5), (3.2, 4.6, 7.4), (2.4, 3.2, 5.6), (1.6, 2.2, 4.2)], [.5, 1.5, 2.2, 1.5], '#ffa030', 4.0, '#fff0c8', seed=2)
    halo((.9, 8, 3.8), 6, '#ffd090', .5, 1.5)
    for k in range(3): flame((-1.45 + .30 * k, -.35, .72), .55 + .25 * (k % 2), .15, '#ff7a1a', '#ffe0a0', 3.0, 7, k + 2)
    lamp('POINT', (-1.3, -.6, 1.0), '#ff8a30', .7, size=.2)
    lamp('SPOT', (3.4, 3.4, 7), '#ffd894', 22, to=(.9, .6, 2.6), size=.3, angle=45)
    lamp('AREA', (2.6, -3.8, 4), '#fff0dc', 4.0, to=(.8, .5, 2.6), size=1.5)
    lamp('AREA', (-4, -2.5, 2.6), '#8ab4d8', 3.0, to=(-1.0, 0, 1.2), size=1.6)
    sparks(24, (-1.8, 0, .4), (2.6, 2.4, 4.4), '#ffd080', .009, 6, 4, (.2, 0, 1), .2, 5, near=2.4)
    mist(.006, '#e8c89a', hi=(20, 25, 12))


@art
def sign_trooper():
    """Fire from Orbit: the planted pod has called the fire down with its beam, and it stays; the pillar takes the two strongest."""
    place('trooper', sky=.24, dark=.5, at=(0, 6, 0))
    GRADE.update(vignette=.45, bloom=.36)
    h = cast('vexillor', 'idle', 0, face=42, size=.56, glow=3.0, at=(-1.12, .5, 0)); q = spot_of(h, 'pod')
    for w, p, c in ((.62, 1.6, '#ff9a2a'), (.22, 5.0, '#fff0c8')): sweep([q + V3((.04, 0, .02)), q + V3((0, 0, .9)), q + V3((-.10, .1, 2.2)), q + V3((-.22, .2, 4.6))], [w * .9, w, w, w * .9], c, p, seed=2, streak=.3)
    lamp('POINT', q + V3((0, -.1, 1.3)), '#ffb050', .7, size=.15)
    a = cast('cerbaros', 'defend', .7, face=-34, size=1.0, dark=.75, glow=.2, at=(1.55, 3.0, 0))
    d = cast('drakhavn', 'defend', .7, face=-40, size=.80, dark=.7, glow=.2, at=(4.3, 8.4, 0))
    camera((-.1, -5.0, .72), (.35, 2, 2.0), lens=34, focus=(-.9, .2, 1.4), f=6, roll=4)
    frame(.03)
    for w, p, col, sd in ((5.0, 1.1, '#ff8a22', 1), (3.2, 2.0, '#ffb84a', 4), (1.6, 4.5, '#fff0c8', 9)):
        sweep([(2.5, 9.4, -9), (2.5, 9.4, 4), (2.5, 9.4, 17), (2.5, 9.4, 36)], w, col, p, seed=sd, streak=.35, alpha=.9)
    for r, w in ((2.9, .10), (4.2, .06)): ringwave((2.0, 9.0, .12), r, '#ffc050', w, 5, .1)
    rocks(26, (2.0, 8.0, .4), 3.4, .22, 1.2, seed=5)
    lamp('SPOT', (2.0, 8.2, 9), '#ffc870', 46, to=(1.7, 5.4, 0), size=.6, angle=60)
    lamp('AREA', (3.2, 3.4, 4.4), '#ffb860', 9, to=(-.9, .4, 1.4), size=1.6)
    lamp('AREA', (-3.6, -3.4, 3.0), '#b4c8e0', 6, to=(-.9, .4, 1.4), size=1.5)
    sparks(30, (-1, 2, .3), (4.4, 8, 5), '#ffd080', .012, 7, 4, (0, 0, 1), .3, 5, near=3)
    mist(.010, '#d8b488', hi=(20, 25, 12))


@art
def smite():
    """Star of Ruin: it comes down on the strongest one. The star has hit the turret of the siege tank, and the cold steel breaks from there."""
    scene('arena', sky=.34, dark=.6)
    h = hold(cast('bastigon', 'defend', .8, face=36, size=.86, glow=.0, tilt=(5, 9))); bend(h, 'gun', x=9, y=8); plant(h, -.10, .9, -.12, 'hull')
    star = V3((.72, -.30, 2.42)); away = V3((.52, .30, .80)).normalized()
    wash(mats_of(h), '#a4b6dc', 1.5, 0)
    cracks(mats_of(h), '#ff5a10', 1.05, .045, 5, star - away * .2, -away, 2.0, '#2a1010')
    camera((-.05, -5.0, 1.0), (.08, .1, 1.95), lens=32, focus=(-.3, -.5, 1.8), f=5, roll=-5)
    boulder(star, .50, magma('#fff0c0', '#ff8a2a', '#5a1a08', scale=1.7, power=5, share=.62), 3)
    rays(star + V3((0, -.62, 0)), 1.45, '#ffb050')
    halo(star + V3((0, .5, 0)), 2.0, '#ff7a28', .9, 2.2); halo(star + V3((0, -.6, 0)), .62, '#fff0c8', .7, 2.2)
    side = V3((.80, 0, -.60))
    for k, (q, w, c, e) in enumerate(((0, 1.2, '#ff8a2c', '#fff0c0'), (.5, .7, '#ff4a14', '#ffb060'), (-.5, .7, '#ff4a14', '#ffb060'))):
        sweep([star - away * .1 + side * q * .7, star + away * 1.6 + side * q * .95, star + away * 4.6 + side * q * 1.6], [w * .85, w, w * .5], c, 3.2, e, seed=k + 1)
    lamp('POINT', star + V3((-.45, -.85, -.45)), '#ff9a48', 1.5, size=.3)
    lamp('AREA', (-4, -3.0, 3.4), '#a8c0ff', 4.6, to=(-.4, 0, 1.6), size=2.2)
    lamp('SPOT', (-2.8, 4.0, 5.0), '#a4b8ff', 44, to=(-.4, .3, 1.6), size=.4, angle=50)
    halo((-1.2, 6, 2.6), 5.6, '#6a84c8', 1.0, 1.2)
    st = stone_('#4a5468', .7, 1.2); g = np.random.RandomState(3)
    for k in range(18):                                             # what the star has already broken out of it
        q = star - away * g.uniform(.45, .9) + V3((g.uniform(-.2, .9), -.5 + g.normal(0, .2), g.uniform(-1.3, .3))); boulder(q, g.uniform(.05, .15), st, k + 1, .55, (1, .75, 1.2))
    sparks(34, (-2, -1, 1), (3, 3, 4), '#ff9a40', .010, 9, 6, -away, .15, 4, near=2)

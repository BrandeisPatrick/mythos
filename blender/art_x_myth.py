"""The pictures of the Greek deck with its monsters of December 25: marble at first light, deep blue sky, one light in gold.
      /opt/blender-venv/bin/python blender/art.py field_myth [draft=1 out=build/art]"""
import math

import numpy as np

from art import *
from art import GRADE, TAU
import art_fields as F
import art_signs as S
import art_ways as W
from art_decks import meadow
from art_x_hero import cast
from battle import stone
from ground import Geo

V3 = Vector


def actor(slug, clip, t, x, y, z=0.0, **k): return F.stand(cast(slug, clip, t, **k), x, y, z)


def columns(P, mat, h=7.6, r=.5, z=-.1):
    """Fluted columns at the places P."""
    g = Geo(); [g.lathe([(r * 1.24, 0), (r * 1.24, .2), (r, .35), (r * .86, h - .6), (r * 1.2, h - .2), (r * 1.3, h)], (x, y, z), 40, wave=lambda a, t: 1 + .045 * np.cos(a * 16)) for x, y in P]
    return F.geo(g, mat, True, 40)


@art
def field_myth():
    """Temple Steps: the ground itself gives strength. The first sun touches the block on the steps, and the horse breaks out of it; on the hill behind him a column uncoils before the sun."""
    stage(None, sky=.42); backdrop('#ffb878', '#10285e', '#5c6cae')
    camera((-.5, -5.6, .85), (.0, 0, 2.30), lens=31, focus=(-.3, -.6, 2.2), f=8, roll=2)
    F.disc((-7.0, 34, 9.8), 5.4, '#ffd890', 1.0)
    F.terrain(lambda X, Y: -.3 + 2.6 * np.exp(-((X + 4.1) ** 2 + (Y - 17) ** 2) / 26) + .22 * F.bumps(X, Y, .4, 3), stone('hill', '#3c4a4c', '#2c3848', .95, .5, .2, cracks=0), (-22, 24), (2.6, 26), 200)
    actor('tholodon', 'idle', .9, -4.1, 16.5, 2.15, face=30, size=1.0, glow=1.6)
    marble = stone('marble', '#c4b6ba', '#9c8c9c', .6, .5, .12, cracks=.3)
    s = Geo(); [s.box((0, .2 + 3.5, -.24 * (k + 1) + .02), (30, 7 + k * .9, .24), r=.03) for k in range(4)]; F.geo(s, marble, True, 40)
    actor('aurippos', 'idle', .75, .42, .3, .0, face=-38, size=1.32, glow=.8)
    lamp('SPOT', (-4.2, 5.0, 5.6), '#ffd08a', 20, to=(0, 0, 2.6), size=.5, angle=52)
    S.key((-3.4, -4.4, 3.4), '#fff0e0', 2.0, (-.4, -.4, 1.8), 1.8); S.key((3.6, -3, 2.5), '#8898ff', 1.5, (0, 0, 1.6), 2)
    sparks(18, (-2, -1.4, .3), (2.4, 1, 3.6), '#ffe0a0', .010, 5, 2, (-.6, -.3, 1), .4, 3); GRADE.update(vignette=.34, sat=1.06, bloom=.32)


@art
def way_myth():
    """Unbroken Wall: fire breaks on the seal, over it and under it; behind it stands the snake's column, wound shut, not a gap in it."""
    stage(None, sky=.36); backdrop('#d89468', '#101f52', '#44528e')
    camera((-.5, -5.6, .9), (.15, 0, 1.78), lens=36, focus=(-.1, -.5, 1.6), f=6, roll=4); W.frame(.05)
    columns([(2.6, 3.4), (-2.9, 4.2)], stone('marble', '#a89ca4', '#7c7088', .6, .5, .12, cracks=.3), 7.6, .55); actor('tholodon', 'defend', .95, .92, 1.0, -.05, face=8, size=1.34, glow=1.0); c = W.coin('myth', (-.62, -.85, 1.42), .92, face=-22, tilt=-2); r = lambda x, y, z: W.on(c, x, y, z)
    for a, b, w, s_ in (([(-1.2, .2, 4.0), (-1.0, .5, 2.0), (-.85, 1.05, .8), (-.95, 1.9, .1), (-1.0, 3.0, -.4)], '#ff5a14', [.6, .8, .6, .6, .3], 1), ([(-1.1, .1, 3.2), (-.9, .6, 1.5), (-.6, 1.25, .4), (-.5, 2.2, -.3)], '#ffa040', [.22, .34, .26, .12], 6), ([(-1.2, -.2, 4.0), (-.9, -.4, 2.0), (-.35, -1.08, .55), (.55, -1.45, -.25), (1.7, -1.6, -1.4)], '#ff5a14', [.6, .8, .6, .6, .4], 2), ([(-1.0, -.1, 3.2), (-.8, -.55, 1.5), (-.1, -1.22, .25), (.9, -1.5, -.7)], '#ffa040', [.22, .34, .28, .16], 7)): sweep([r(*p) for p in a], w, b, 2.3, '#ffdc98', seed=s_)
    lamp('POINT', r(-.9, .9, 1.4), '#ff7a2a', 1.2, size=.4); lamp('POINT', r(-.9, -.9, 1.4), '#ff7a2a', .8, size=.4)
    S.key((3.8, -4.0, 4.0), '#dfe6ff', 1.8, (.8, .5, 1.8), 2); S.key((-.5, -5, 3.4), '#fff0d8', 1.6, (-.3, -.5, 1.5), 1.4); lamp('SPOT', (2.4, 5, 5.5), '#ffd8a0', 18, to=(.7, .8, 2.2), size=.4, angle=52)
    meadow(('#5a4e58', '#46405a'), -.05); sparks(22, (-2, -2, .4), (2, 1, 3.4), '#ffa040', .010, 6, 5, (1, .2, .2), .4, 4); GRADE.update(vignette=.36, sat=1.08)


@art
def sign_myth():
    """The Seals of Dawn: the dragon that is a temple lifts both gables; over him four sun wheels burn, and the fifth catches light."""
    stage(None, sky=.36); backdrop('#ffb47c', '#0e2658', '#52609e')
    camera((0, -5.6, .9), (0, 0, 3.0), lens=29, focus=(0, -.2, 2.4), f=6)
    F.disc((0, 16, 5.6), 4.9, '#ffcc78', .8); h = actor('stylodrax', 'summon', 1.40, .12, 1.0, -.1, face=-50, size=1.12, glow=1.4)
    marble = stone('marble', '#b8a8a8', '#8c7c8c', .6, .5, .12, cracks=.3); columns([(-3.5, 2.6), (3.5, 2.6)], marble, 8.2)
    g = Geo(); [g.box((0, 2.2, -.2 - k * .2), (12, 5 + k, .2), r=.03) for k in range(3)]; F.geo(g, marble, True, 40)
    eye = bpy.context.scene.camera.location; Q = [S.at_view(x, y, 4.8) for x, y in ((.20, .33), (.31, .18), (.5, .105), (.69, .18), (.80, .33))]
    for i, p in enumerate(Q): S.seal(p, .66, eye, .5 if i < 4 else -.012, .2 * i)
    S.ribbon(S.curve([p + V3((0, .1, 0)) for p in Q], 60), .13, '#ffa030', '#fff4d0', 1.6, 1.5, .1, .12, .2); s = Q[4] + V3((-.18, -.14, .18)); orb(s, .035, '#ffe0a0', 8)
    S.key((-3.2, -4.6, 3.8), '#fff2de', 2.2, (0, .4, 2.4), 2); S.key((3.6, -3.8, 2.2), '#a0b0ff', 1.7, (0, .3, 2.0), 2); lamp('SPOT', (0, 6, 7), '#ffdc98', 20, to=(0, .8, 2.8), size=.6, angle=60); GRADE.update(vignette=.34, sat=1.06)

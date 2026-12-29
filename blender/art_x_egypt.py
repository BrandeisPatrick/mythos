"""Pictures of the deck Egypt in its dark style (December 25): black stone, dark enamel, one warm light.
  /opt/blender-venv/bin/python blender/art.py field_egypt sign_egypt way_egypt [draft=1 out=build/art]
These take the place of the functions of the same name in art_egypt_norse.py. The models must be there as <slug>.glb, fresh from blender/monsters/<slug>.py: some that lie in git (dravenna, cindermaw) are older than the game's own."""
import math

import bmesh

from art import *
from art import GRADE, TAU  # noqa: F401
import art_fields as F
import art_signs as S
import art_spells as P
import art_ways as W
from ground import Geo
from battle import stone

V3 = Vector
AMBER, PALE = '#ffa63c', '#ffe6ae'


def night(low='#d07a3a', mid='#4a3a5c', high='#0d1230', sky=.5):
    """After sunset in the desert: a last warm line, then deep blue."""
    stage(None, sky=sky); backdrop(low, high, mid)


def dunes(level=0., seed=3, color='#7a5236', dark='#3e2f3c', far=(4, 30), swell=.9, x=(-26, 26)):
    """Sand with wind ripples close by and long dunes far off."""
    f = lambda X, Y: level + .10 * F.bumps(X, Y, .5, seed) + .010 * np.sin((X * .7 + Y * 1.7 + F.bumps(X, Y, .6, seed + 2) * 2.6) * 9) * np.clip(1 - (Y - 2) / 6, 0, 1) + swell * np.clip((Y - far[0]) / 8, 0, 1) * (F.bumps(X, Y, .13, seed + 5) + .25)
    return F.terrain(f, stone('sand', color, dark, .95, .5, .15, cracks=0), x, (-7, far[1]), 260)


def strip(h, names):
    """Takes parts of a hero away: every corner that hangs on one of these bones."""
    for o in h['body']:
        bad = {g.index for g in o.vertex_groups if g.name in names}; b = bmesh.new(); b.from_mesh(o.data); l = b.verts.layers.deform.active
        if l and bad:
            bmesh.ops.delete(b, geom=[v for v in b.verts if any(k in bad and w > .5 for k, w in v[l].items())], context='VERTS'); b.to_mesh(o.data)
        b.free()
    bpy.context.view_layer.update(); return h


def head_of(h, name):
    """Where a bone begins (its tail means nothing after the way through glTF)."""
    rig = h['rig']; bpy.context.view_layer.update(); e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return rig.matrix_world @ next(b for b in e.pose.bones if b.name == name).head


@art
def field_egypt():
    """House of Two Suns: over the dunes the black pyramid opens, and its sun falls on a small scarab, who lifts his own towards it."""
    night('#b8683a', '#3c3258', '#0b1030', .42)
    camera((-.7, -5.0, 1.75), (.12, 0, 2.20), lens=30, focus=(-.9, -.6, 1.1), f=7, roll=3)
    p = hero('khepharon', 'summon', 1.72, at=(1.25, 7.0, .75), face=34, size=1.12, glow=1.9, wear=.6)
    c = head_of(p, 'core')
    halo(c + V3((0, 1.5, 0)), 5.2, AMBER, 1.0, 2.0)
    lamp('POINT', c + V3((0, -.2, .5)), '#ffb04a', 46, size=.8)
    k = F.stand(hero('khepsol', 'summon', 1.2, face=66, size=.80, glow=1.0, wear=.7), -1.02, -.7, .30)
    lamp('SPOT', c + V3((-.4, -1.6, 1.6)), '#ffc06a', 75, to=(-.95, -.7, 1.1), size=.5, angle=24, blend=.7)
    F.shaft(tuple(c + V3((-.3, -1.0, .3))), (-1.0, -.5, .3), .5, 1.2, '#ffc878', .20)
    S.key((-3.8, -4.0, 3.2), '#8fa4ff', 5.0, (-.9, -.7, 1.1), 2); S.key((3.0, -3.6, 1.2), '#ffcf98', 2.0, (-.9, -.7, 1.0), 2)
    S.key((-5, 3, 6), '#8f9ae0', 34, (1.4, 7, 4), 4)
    dunes(-.05); sparks(26, (-1.6, -1.6, .3), (1.8, 3, 4), '#ffd48a', .009, 5, 2, (-.5, -.4, -.2), .4, 4)
    GRADE.update(vignette=.34, sat=1.05, bloom=.32)


@art
def sign_egypt():
    """The Weighing: the black scales hold the strongest of each side, and what lies in the bowls runs out as sand."""
    night('#e08a3e', '#7a4a58', '#1a1838', .55)
    camera((.10, -6.7, 1.10), (.0, 0, 2.30), lens=36, focus=(0, -.5, 2.4), f=7, roll=-3); W.frame(.04)
    F.disc((.1, 9, 4.3), 4.3, '#e88a3c', .72)
    a = F.stand(strip(hero('akridos', 'defend', .9, face=-6, size=1.36, glow=.4, wear=.7), ('sun', 'plume')), 0, 0, -.55)
    R, L_ = head_of(a, 'sun'), head_of(a, 'plume')
    r = F.stand(hero('cindermaw', 'attack', .5, face=-34, size=.27, glow=.4), R.x + .02, R.y + .10, R.z - .36)
    l = F.stand(hero('mantepher', 'summon', 1.5, face=30, size=.45, glow=.8), L_.x, L_.y - .05, L_.z - .13)
    for h, z in ((r, R), (l, L_)):
        lo, hi = box_of(h); P.turned(P.mats_of(h), '#d9a55c', (z.x, z.y, lo.z + .42 * (hi.z - lo.z)), n=(0, 0, -1), soft=.10, rough=.4, scale=3, edge='#ffc860', power=5, light=1.4, line=.10)
        for s in (1, 4):
            x = z.x + (.12 if s == 1 else -.15); sweep([(x, z.y - .75, lo.z + .25), (x, z.y - 1.0, lo.z - .25), (x + .04, z.y - 1.02, lo.z - 1.2), (x, z.y - .95, lo.z - 2.6)], [.20, .26, .20, .12], '#ffb040', 2.6, '#fff0c0', seed=s, alpha=.85)
        lamp('POINT', (z.x, z.y - 1.1, lo.z + .1), '#ffb858', 1.3, size=.3).visible_glossy = False
    S.key((-3.8, -5, 4.4), '#ffe6c4', 8, (0, 0, 2.6), 2); S.key((4.0, -4.4, 2.0), '#8ea6ff', 6, (0, 0, 2.4), 2)
    lamp('SPOT', (0, 5.5, 6.5), '#ffb860', 60, to=(0, 0, 2.6), size=.6, angle=60)
    dunes(-1.2, 5, swell=.5); sparks(28, (-2.6, -1.6, -.4), (2.6, .2, 3), '#ffd070', .010, 6, 3, (0, 0, -1), .3, 3)
    GRADE.update(vignette=.34, sat=1.05)


@art
def way_egypt():
    """Sleeper's Curse: the seal is broken, and the scorpion that slept behind it has touched the victor with the drop of light: she turns to sand."""
    night('#7a5068', '#3a3258', '#0f1230', .42)
    camera((-.3, -5.6, 1.10), (.12, 0, 1.72), lens=38, focus=(0, -.4, 1.7), f=6, roll=-4); W.frame(.05)
    m = W.coin('egypt', (-.98, -.75, 1.0), .82, face=24, tilt=-4, spin=-8, glow=.05, colour=AMBER); W.breakage(m, (.66, .40), 205, 1.45, .12, 3, 3); W.breakage(m, (.60, .45), 115, .7, .07, 8, 1)
    s = hero('selkarth', 'attack', .5, face=50, size=1.5, glow=1.6, wear=.7); t = head_of(s, 'sting'); s['root'].location += V3((-.25, 2.3, 3.55)) - t
    t = head_of(s, 'sting') + V3((.05, -.3, -.05))
    d = F.stand(hero('dravenna', 'attack', .62, face=-30, size=1.14, glow=.2), 1.12, -.75, -.15)
    lo, hi = box_of(d); P.turned(P.mats_of(d), '#cfa468', (1.10, -.5, lo.z + .56 * (hi.z - lo.z)), n=(.15, 0, -1), soft=.10, rough=.42, edge='#ffc050', power=5, light=1.3, line=.10)
    halo(t + V3((0, .5, 0)), 1.3, AMBER, .9, 2.4); lamp('POINT', t + V3((.15, -.5, 0)), '#ffb24c', 7, size=.25)
    S.key((-3.4, -4.4, 3.0), '#a8b8ff', 5, (-.6, .3, 1.5), 1.8); S.key((3.4, -3.8, 2.6), '#ffd8a8', 5, (.9, 0, 1.6), 1.6)
    lamp('SPOT', (-1.5, 4.5, 5.5), '#8a9cff', 40, to=(-.3, .6, 1.8), size=.5, angle=55); lamp('SPOT', (3.2, 3.4, 4.6), '#ffb870', 24, to=(.9, 0, 1.6), size=.4, angle=45)
    dunes(-.12, 4, swell=.8); S.stones(9, (-.3, -.7, 1.4), .8, .09, '#2a2a36', 4, .3, away=(1, -.8, .3)); sparks(30, (.4, -1.0, .1), (2.4, .6, 2.2), '#ffd890', .010, 5, 3, (.8, 0, -.4), .5, 6)
    GRADE.update(vignette=.36, sat=1.05)

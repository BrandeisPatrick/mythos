"""The pictures of Norse with the monsters the deck has now, and the shared picture `mend`. Read after the other art files, so it takes the place of
the scenes of the same names there.      /opt/blender-venv/bin/python blender/art.py mend sign_norse [draft=1 out=build/art]
field_norse and way_norse stay in art_egypt_norse.py: Ambolt and Drakhavn are current in them."""
import math

from art import *
from art import GRADE, TAU
import art_fields as F
import art_signs as S
import art_spells as P
import art_ways as W
from art_again import cast
from art_egypt_norse import curl, ice, ridge
from battle import stone
from ground import Geo

V3 = Vector


def upon(h, path, r, mats, lift=.012, n=40, thick=lambda q: math.sin(math.pi * min(max(q, .02), .98)) ** .6):
    """Lines drawn on the body of a hero as the camera sees it. path: points across the picture (0..1 from the left, 0..1 from the bottom);
    mats: [(share of the length, material)]. Call it when hero and camera stand."""
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 700, 800; bpy.context.view_layer.update(); cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get(); own = {o.name for o in h['body']}
    a, b, c, d = (cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)); e = cam.matrix_world.translation; X, Y = a - d, a - b     # corners: right top, right bottom, left bottom, left top
    t = np.linspace(0, len(path) - 1, n); at = [np.interp(t, range(len(path)), [p[i] for p in path]) for i in (0, 1)]; pts = []
    for u, v in zip(*at):
        ray = (c + X * u + Y * v - e).normalized(); o = e.copy()
        for _ in range(12):
            hit, p, nn, _, ob, _ = sc.ray_cast(dg, o, ray)
            if not hit: break
            if ob.name in own: pts.append(p + (nn if nn.dot(ray) < 0 else -nn) * lift); break
            o = p + ray * .01
    k = 0
    for share, mat in mats:
        j = min(len(pts), k + max(2, round(share * len(pts)))); q = pts[max(0, k - 1):j]
        if len(q) > 2: tube(q, [r * thick((max(0, k - 1) + i) / max(1, len(pts) - 1)) for i in range(len(q))], mat)
        k = j
    return pts


@art
def mend():
    """Sacred Spring: the stag of the winter sky has come down to the water at night with three claw marks in his side. He stands in it with lowered head, and the light of the spring rises and closes them."""
    stage(None, sky=.55); backdrop('#1c6a70', '#04121c', '#0d3f4a'); GRADE.update(bloom=.34, vignette=.34, sat=1.06)
    camera((-.35, -5.8, 1.25), (.0, 0, 1.42), lens=36, focus=(-.1, -.3, 1.3), f=8, roll=-2)
    P.water(.30, '#0c4a52', height=.035, rings=((-.9, -.1, .05, .55, 3.0),))
    h = F.stand(cast('himmelhorn', 'defend', .9, face=-58, size=.98, glow=.06, wear=.6, dark=.42), .12, .35, -.12)
    halo((.1, 6.5, 2.9), 4.4, '#8ff0e0', 1.0, 1.5)
    lit, raw = shine('#b8fff0', 5), shine('#ff4a6a', 3.2)
    for i in range(3): upon(h, [(.585 + .050 * i, .520 - .004 * i), (.606 + .050 * i, .472 - .003 * i), (.614 + .050 * i, .418)], .030, [(.42, raw), (.58, lit)])
    sweep([(-2.6, -1.1, .36), (-.6, -1.9, .42), (1.35, -1.2, .75), (1.95, .1, 1.75), (1.45, .5, 2.55), (.55, .0, 2.0)], [.10, .28, .36, .36, .26, .10], '#46e0cc', 1.5, '#eafffb', seed=3, alpha=.75)
    for r_, w in ((1.5, .05), (2.2, .035)): ringwave((-.2, .1, .36), r_, '#7ff4e4', w, 2.2, .05, 3)
    lamp('SPOT', (.8, 4.8, 5.2), '#c8fff4', 55, to=(.1, .5, 1.4), size=.5, angle=48); lamp('POINT', (.35, -.75, .75), '#5ff0dc', 1.3, size=.4).visible_glossy = False
    S.key((-3.4, -4.4, 3.2), '#cfe6ff', 6, (-.4, 0, 1.2), 1.6)
    sparks(30, (-1.6, -1.2, .4), (1.8, 1.4, 3.6), '#d8fff6', .013, 4, 2, (0, 0, 1), .15, 5)


@art
def sign_norse():
    """The Long Winter: the wave of frost breaks over the table and spares neither side: the ring of stones is ice already and its light has gone out, the fire dragon of the rival is ice up to the breast."""
    stage(None, sky=1.0); backdrop('#7fa8d8', '#16306c', '#3f70b0')
    camera((1.0, -6.6, .9), (.1, 0, 2.1), lens=33, focus=(.2, -.3, 1.9), f=7, roll=5); W.frame(.05)
    ridge(17, 6.5, 2.0, '#6a8cbc', '#e4f0ff', 4)
    curl((-1.5, 3.6, -.2), 5.4, 5.6, 3.0, ice(deep='#0f3a68', glow=.03), 3)
    h = F.stand(cast('cindermaw', 'attack', 1.9, face=-14, size=1.12, glow=.8), 1.62, 2.6, -.14); P.turned(P.mats_of(h), '#6fb4dc', (1.62, 0, 1.45), n=(-.45, 0, -1), soft=.12, rough=.6, edge='#c8f2ff', power=1.5, light=1.15, line=.12)
    o = F.stand(cast('steinbjorn', 'idle', 0, face=24, size=.92, glow=.02, tilt=(9, 0)), -1.12, -.1, -.1); P.turned(P.mats_of(o), '#7cbce4', (0, 0, -50), n=(0, 0, 1), soft=.1, rough=.1, light=1.35, line=.02)
    F.terrain(lambda X, Y: .0 + .12 * F.bumps(X, Y, .5, 3), stone('snow', '#88a4cc', '#6484b4', .9, .4, .15, cracks=0), (-22, 22), (-6, 17), 200)
    q = np.random.RandomState(5); g = Geo()
    for i in range(20): x = q.uniform(-2.6, 1.4); y = q.uniform(-1.4, .7); k = q.uniform(.2, .5) * (1.1 - .3 * max(0, x)); g.tube([(x, y, -.1), (x + k * .35, y, k * .6), (x + k * .7, y, k * 1.1)], [.11, .075, .004], 6)
    F.geo(g, ice(glow=.05), True, 40)
    sweep([(-2.6, -1.4, 3.9), (-1.0, -1.9, 3.3), (.6, -1.6, 1.3), (2.2, -1.0, .5)], [.3, .45, .4, .2], '#a8e4ff', .8, '#ffffff', seed=2, alpha=.5)
    S.key((-3.4, -4.6, 4.2), '#e8f6ff', 6, (-.6, 0, 1.8), 2); S.key((4.2, -3.6, 3.0), '#ffd0a8', 8, (1.8, 2, 2.4), 1.4); lamp('SPOT', (-.6, 7, 6), '#bfe8ff', 45, to=(-.4, .4, 2.2), size=.6, angle=56)
    sparks(60, (-3, -2.4, .2), (3, 2, 4.4), '#ffffff', .013, 2.6, 4, (1, -.1, -.5), .25, 3); GRADE.update(vignette=.3, sat=1.08, bloom=.30)

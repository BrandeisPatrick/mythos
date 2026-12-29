"""The older decks with their new creatures: Garden, Cake, Greek, Pixel. Each picture takes the place of the one of the same name in art_fields, art_ways and art_signs.
  /opt/blender-venv/bin/python blender/art.py field_garden way_garden sign_garden field_candy ... sign_pixel [draft=1 out=build/art]
"""
import math

from art import *
from art import GRADE, TAU  # noqa: F401
import art_egypt_norse as N_  # its helpers: under, Put, ridge, place_of, plain_
import art_fields as F
import art_signs as S
import art_spells as P
import art_ways as W
from battle import stone
from ground import Geo

V3 = Vector
under, Put, plain_ = N_.under, N_.Put, N_.plain_
def actor(slug, clip, t, x, y, z=0.0, **k): return F.stand(plain_(hero(slug, clip, t, **k)), x, y, z)


def meadow(color, z=.0, x=(-22, 22), y=(-6, 14), k=.12):
    """Soft ground without a horizon line close by."""
    return F.terrain(lambda X, Y: z + k * F.bumps(X, Y, .5, 3), stone('soil', color[0], color[1], .95, .5, .2, cracks=0), x, y, 200)


def glasshouse(y=9, r=9.5, z=-.5, col='#f2fbf4'):
    """The arched ribs of the glass house, far behind."""
    g = Geo()
    for Y, R in ((y, r), (y + 4, r * 1.16)): g.tube([(R * math.cos(a), Y, R * math.sin(a) + z) for a in np.linspace(0, math.pi, 40)], .10, 8)
    for a in np.linspace(.35, math.pi - .35, 7): g.tube([(r * math.cos(a), y, r * math.sin(a) + z), (r * 1.16 * math.cos(a), y + 4, r * 1.16 * math.sin(a) + z)], .07, 6)
    for a in (.6, 1.1, math.pi / 2, math.pi - 1.1, math.pi - .6): g.tube([(r * 1.16 * math.cos(a), y + 4, -1), (r * 1.16 * math.cos(a), y + 4, r * 1.16 * math.sin(a) + z)], .06, 6)
    return F.geo(g, solid(col, .3, .2))


# ------------------------------------------------------------------ Garden
@art
def field_garden():
    """Glass Garden at sunrise: the dandelion lion shakes out his seeds, and the oldest tree under the glass opens its eyes."""
    stage(None, sky=.75); backdrop('#f6f0c0', '#3a94c4', '#a4dcc8')
    camera((-1.2, -5.6, .8), (.1, 0, 2.05), lens=30, focus=(-.3, -.6, 1.2), f=8, roll=3)
    F.disc((-3.4, 24, 8.4), 2.6, '#fff0a0', 1.1)
    actor('sylvagrand', 'idle', .5, 1.0, 6.6, -.9, face=-10, size=2.35, glow=2.4)
    F.haze_sheet(4.6, 1.2, 20, 4.4, '#e4f4c0', .42, 2, .5)
    glasshouse(); meadow(('#6fae3e', '#4a8a30'), -.02)
    F.blades(9000, (0, 1.6, -.02), 7, .26, solid('#5c9c38', .7), 3, .02)
    actor('taraxleon', 'idle', .55, -.55, -.5, .02, face=36, size=1.02, glow=1.0)
    lamp('SUN', (-5, 2, 6), '#ffe8a8', 1.7, to=(0, 0, 1), size=.2); S.key((-3.2, -4.6, 3.2), '#fffbe6', 3.2, (-.2, -.4, 1.2), 1.8); S.key((4, -3, 4), '#a8e4ff', 3, (1, 3, 2.5), 3); S.key((-2.4, 2.5, 5.5), '#fff2b0', 9, (1.6, 6, 3.6), 2)
    S.petals([(V3((-.6 + 2.9 * u + .3 * math.sin(k), -.8 + .9 * math.sin(k * 2.1), 1.6 + 2.2 * u + .35 * math.cos(k * 1.7))), V3((1, 0, .5)), .8) for k in range(60) for u in (((k * .618) % 1),)], .10, '#ffffff', '#fffbe0', 3, .5)
    GRADE.update(vignette=.28, sat=1.12, bloom=.3)


@art
def way_garden():
    """Blood Thorns: the thorns of the seal have caught the rival's wolf; he pales, and what he loses runs red into the trap behind the flower."""
    stage(None, sky=.62); backdrop('#ffe2b4', '#4c78b8', '#bcd0d8')
    camera((-.2, -5.4, 1.1), (.1, 0, 1.62), lens=37, focus=(-.1, -.6, 1.6), f=6, roll=-4); W.frame(.05)
    m = W.coin('garden', (-.72, -.5, 1.55), .86, face=18, tilt=-3, spin=6); r = lambda x, y, z: W.on(m, x, y, z)
    actor('snaptrix', 'attack', .55, -.75, 1.0, .35, face=24, size=1.42, glow=1.5)
    h = actor('vargrim', 'attack', 1.0, 1.05, .15, 0, face=-38, size=1.12, glow=.5); P.turned(P.mats_of(h), '#a8a89c', (1.35, 0, .9), n=(1, 0, -.35), soft=.2, rough=.5, edge='#ff3040', power=1.6, light=1.25, line=.12)
    glasshouse(); bark, thorn = solid('#2c5c2c', .6), solid('#c08a5a', .5)
    W.bramble(W.smooth([r(.7, -.6, .1), (.25, -1.0, .75), (.95, -1.15, .95), (1.75, -.7, 1.25), (1.7, .5, 1.5), (.9, .6, 1.75), (.55, -.5, 1.5), (1.2, -1.0, 1.25), (1.9, -.6, .8)], 160), .085, bark, thorn, None, 1, 5, .3)
    W.bramble(W.smooth([r(-.9, -.75, 0), r(0, -1.25, .15), r(.9, -.9, .1), (.7, -1.0, .35), (1.5, -.9, .30), (2.1, -.2, .5)], 120), .075, bark, thorn, None, 2, 5, .3)
    sweep([(1.5, -.9, 1.0), (.8, -1.25, 1.55), (.05, -1.1, 2.15), (-.45, -.2, 2.75), (-.75, .7, 2.85)], [.10, .26, .32, .30, .16], '#ff2038', 2.4, '#ffb0a0', seed=3)
    tube(W.smooth([(1.5, -.9, 1.0), (.8, -1.25, 1.55), (.05, -1.1, 2.15), (-.45, -.2, 2.75), (-.75, .7, 2.85)], 80), [.012 + .03 * i / 79 for i in range(80)], shine('#ff2838', 4), 10)
    meadow(('#4a6c3c', '#345434'), -.02); F.blades(7000, (0, 1.6, -.02), 6, .2, solid('#4a7c38', .7), 4, .018); S.key((-3.4, -4.4, 3.6), '#fffbe0', 4, (-.3, -.3, 1.8), 1.8); S.key((3.8, -3.4, 2.8), '#dcecff', 5, (1.1, 0, 1.0), 1.6); lamp('SPOT', (1.5, 5, 5), '#eaffb0', 34, to=(.3, .3, 1.7), size=.4, angle=54); lamp('POINT', (-.5, -.2, 2.5), '#ff5048', .8, size=.3)
    GRADE.update(vignette=.32, sat=1.12)


@art
def sign_garden():
    """Crimson Harvest: the sunflower rears over the red field; from both sides, his and his rival's, everything ripe streams into her."""
    stage(None, sky=.7); backdrop('#ffd2a0', '#3c6ca8', '#e8a49c')
    camera((.2, -5.8, .9), (0, 0, 2.2), lens=33, focus=(0, -.4, 2.4), f=6, roll=3); W.frame(.05)
    F.disc((0, 20, 7.6), 4.8, '#fff0b8', .95); glasshouse(12, 11, col='#6a5080')
    h = actor('girasolde', 'idle', .4, 0, .3, -.05, face=0, size=1.62, glow=1.6)
    q = np.random.RandomState(5); heads, spots = [], []
    for i in range(60):
        x, y = q.uniform(-4.4, 4.4), q.uniform(-1.6, 6); heads.append((V3((x, y, .16 + q.uniform(0, .2))), V3((q.uniform(-.3, .3), -.6, 1)), q.uniform(.13, .22)))
    heads = [p for p in heads if abs(p[0].x) > 1.0 or p[0].y > 1.6]; S.roses(heads, '#d81830', 4, .08)
    l, r_ = actor('taraxleon', 'idle', .5, -1.75, .9, 0, face=30, size=.72, glow=.6), actor('cindermaw', 'idle', .5, 1.95, .5, 0, face=-38, size=.68, glow=.6)
    for k, path in enumerate(([(-2.2, .4, .5), (-1.7, -.6, 1.6), (-1.0, -.7, 2.7), (-.15, -.35, 3.15)], [(2.3, .4, .6), (1.8, -.6, 1.7), (1.1, -.7, 2.8), (.15, -.35, 3.15)])):
        sweep(path, [.5, .55, .4, .15], '#ff2038', 1.7, '#ffb090', seed=k + 2); w = S.curve(path, 60)
        for j in range(60): u = q.uniform(0, 1); i = int(u * 58); spots.append((V3(w[i]) + V3(q.normal(0, .26 * (1 - u) + .05, 3)), (V3(w[i + 1]) - V3(w[i])).normalized() + V3(q.normal(0, .4, 3)), q.uniform(.7, 1.4) * (1.1 - .4 * u)))
    S.petals(spots, .15, '#e01c34', '#ff4050', 2, .18); meadow(('#486c3a', '#345434'), -.05); F.blades(8000, (0, 1.6, -.04), 6, .2, solid('#4a7a38', .7), 4, .018)
    S.key((-3.2, -4.8, 4.2), '#fff4dc', 3.6, (0, 0, 2.4), 2); S.key((3.8, -3.6, 2.4), '#ffc0b0', 4, (0, 0, 1.8), 2); lamp('SPOT', (0, 6, 7), '#ffe0a0', 44, to=(0, .2, 2.6), size=.5, angle=56); lamp('POINT', (0, -.9, 3.1), '#ff6a5a', 1.0, size=.4).visible_glossy = False
    GRADE.update(vignette=.32, sat=1.1)


# ------------------------------------------------------------------ Cake
def cane(pts, r=.16):
    """A candy cane."""
    a, b = Geo(), Geo(); N_.place_of('candy').striped(a, b, pts, r, 30, r * 6.5); F.geo(a, solid('#e83a68', .16), True, 60); F.geo(b, solid('#fff4ee', .2), True, 60)


@art
def field_candy():
    """Sugar Palace: a cupcake squire lifts his lance on the icing, and the cloud above the palace is the wedding cake dragon himself."""
    stage(None, sky=.62); backdrop('#ffcdb4', '#3f56c0', '#f07ab0')
    camera((1.2, -5.5, .75), (-.05, 0, 2.05), lens=30, focus=(0, -.5, 1.1), f=8, roll=-3)
    c = actor('torteron', 'idle', .4, 1.0, 17, 3.6, face=-40, size=3.1, glow=1); F.shape(c, '#e878b0', '#fff2f8', eyes='#fffbe0', eye_power=3, p=1.5, power=.8, fade=(3.6, 6.4))
    F.puffs([(x, 16.6 + .4 * math.sin(x * 3), 4.6 + .5 * math.sin(x * 1.7), 1.0 + .4 * math.sin(x * 2.3)) for x in np.linspace(-6, 8, 15)], solid('#ffc4dc', .9, 0, '#ff9cc4', .22), 3)
    meadow(('#e89cb8', '#cc7ca0'), -.02); g, d = Geo(), Geo()
    for x, y, h, r in ((-3.6, 9, 3.2, .8), (-1.6, 11, 4.2, 1.0), (4.6, 10, 3.0, .9), (2.8, 12, 2.2, .8)): g.lathe([(r * 1.1, -.2), (r, .2), (r, h)], (x, y, 0), 28); d.lathe([(r * 1.2, h - .1), (r * 1.25, h + .2), (r * .9, h + .9), (r * .35, h + 1.6), (.02, h + 2.1)], (x, y, 0), 28)
    F.geo(g, solid('#f6b4cc', .7)); F.geo(d, solid('#e0568c', .25))
    cane([(2.1, 1.2, -.2), (2.1, 1.2, 1.4), (2.1, 1.2, 2.5), (1.85, 1.2, 3.05), (1.4, 1.2, 3.1), (1.15, 1.2, 2.65)], .16)
    actor('cupalier', 'idle', .2, .1, -.6, .02, face=-6, size=1.35, glow=1.0)
    lamp('SUN', (-5, -4, 8), '#fff0dc', 1.2, to=(0, 2, 0), size=.2); S.key((3.4, -4.4, 3.0), '#fff6ee', 2.6, (0, -.4, 1.2), 1.8); S.key((-3.4, -2.4, 2.2), '#a8b8ff', 3, (0, -.4, 1.0), 2)
    sparks(30, (-3, -2, .3), (3, 3, 4.5), '#ffffff', .012, 2.4, 1, (0, 0, -1), .4, 3); GRADE.update(vignette=.26, sat=1.1, bloom=.28)


@art
def way_candy():
    """Honeyed Chains: the bull has swung his axe at the seal; the honey holds the blade, the arm and the horns, and does not let go."""
    stage(None, sky=.5); backdrop('#f0a8b0', '#3c2c78', '#a85c9c')
    camera((-.1, -5.5, 1.1), (.05, 0, 1.75), lens=37, focus=(0, -.5, 1.8), f=6, roll=-5); W.frame(.05)
    m = W.coin('candy', (-.86, -.35, 1.85), .90, face=20, tilt=-3, spin=-6); r = lambda x, y, z: W.on(m, x, y, z)
    h = actor('asterax', 'attack', .9, 1.05, .25, -.1, face=-46, size=1.28, glow=.5); lo, hi = box_of(h); print('asterax', lo, hi, [b.name for b in h['rig'].pose.bones if not b.name.startswith('fx')])
    honey = W.amber('#f08a10', '#7a2e00', .20); g = np.random.RandomState(4); B = []
    for k in range(34): a, q = math.radians(g.uniform(15, 172)), g.uniform(.94, 1.12); B.append((r(q * math.cos(a), q * math.sin(a), .12), g.uniform(.12, .19)))
    for x, y, n, w in ((-.86, .52, 7, .13), (-.5, .82, 3, .12), (.62, .72, 5, .13), (.92, .40, 10, .15), (.05, .98, 2, .12), (-1.05, .05, 8, .10)): B += [(r(x, y - .11 * i, .15), w * (1 - .045 * i) + (.06 if i == n - 1 else 0)) for i in range(n)]
    W.syrup(B, honey, .04)
    spot = lambda n: S.joint(h, n); names = [b.name for b in h['rig'].pose.bones]; pick = lambda *k: next((n for w in k for n in names if w in n and not n.startswith('fx')), names[0])
    for n, a, sag, w in ((pick('axe', 'weapon', 'hand.R'), r(.95, .35, .2), .12, .11), (pick('head'), r(.6, .85, .2), .10, .10), (pick('chest', 'spine'), r(.95, -.35, .2), .18, .12), (pick('shin', 'leg', 'foot'), r(.4, -1.0, .2), .16, .10)):
        e = spot(n); W.thread(a, e + V3((-.05, -.28, 0)), sag, w * 1.5, honey, .3); W.syrup([(e + V3((g.uniform(-.14, .14), -.26, g.uniform(-.16, .12))), g.uniform(.10, .17)) for _ in range(8)], honey, .04)
    meadow(('#b87898', '#925c84'), -.1); S.key((-3.4, -4.4, 3.8), '#fff4e8', 3.0, (-.3, 0, 1.9), 1.8); S.key((3.8, -3.6, 3.2), '#ffe0f0', 2.6, (1.0, 0, 1.8), 1.8); lamp('SPOT', (1.2, 5, 5.4), '#ffe0a8', 24, to=(.2, .2, 1.9), size=.4, angle=54)
    GRADE.update(vignette=.30, sat=1.1)


@art
def sign_candy():
    """Melting Crown: the cake dragon pours hot glaze over the king of beasts, and the crown on his head runs down like wax."""
    stage(None, sky=.5); backdrop('#f4a8a8', '#30246c', '#a05898')
    camera((-.3, -5.6, 1.0), (.1, 0, 1.95), lens=34, focus=(-.4, -.6, 1.6), f=6, roll=4); W.frame(.05)
    d = actor('torteron', 'attack', 1.1, 2.45, 2.3, .62, face=-42, size=1.22, glow=1.4); g_ = Geo(); g_.box((2.6, 2.6, -.4), (4.4, 4.4, 1.0), .1, .12); F.geo(g_, solid('#e8a0c0', .5))
    h = actor('trileon', 'idle', .6, -.72, -.45, -.05, face=-20, size=1.0, glow=.4); F.nod(h, -16)
    e = S.joint(h, 'head'); lo, hi = box_of(h); top = V3((e.x - .05, e.y - .05, hi.z - .12)); gold = solid('#ffc040', .25, .8, '#ff9a10', .26); g = np.random.RandomState(6)
    tube([top + V3((math.cos(a) * .32, math.sin(a) * .32, .04 * math.sin(2 * a) + .03 * math.sin(5 * a))) for a in np.linspace(0, TAU, 60)], .075, gold, 14)
    for k in range(8):
        a = TAU * k / 8 + .2; o = V3((math.cos(a), math.sin(a), 0)); s_ = V3((-o.y, o.x, 0)); up = (.40, .30, .18, .42, .15, .30, .38, .18)[k]; lean = (.05, .3, .5, .1, .5, .3, .05, .5)[k]
        q = S.curve([top + o * .32, top + o * .37 + V3((0, 0, up * .6)), top + o * (.42 + lean * .25) + s_ * lean * .3 + V3((0, 0, up)), top + o * (.50 + lean * .4) + s_ * lean * .5 + V3((0, 0, up * (1 - lean)))], 24); tube(q, [.105 * (1 - u) ** .6 + .016 for u in np.linspace(0, 1, len(q))], gold, 14); orb(V3(q[-1]), .05, '#d8921c', 0); bpy.context.object.data.materials.clear(); bpy.context.object.data.materials.append(gold)
        if k % 2 or o.y < 0: L_ = g.uniform(.3, .7); W.syrup([(top + o * (.34 + .05 * u) + V3((0, 0, -L_ * u)), .10 - .03 * math.sin(math.pi * u) + (.03 if u > .95 else 0)) for u in np.linspace(0, 1, 9)], gold, .035)
    pink = solid('#ff5a9c', .08, 0, '#ff3a88', .22); m_ = S.joint(d, 'head') + V3((-.35, -.55, .02)); print('mouth', m_, top); W.syrup([(top + V3((g.uniform(-.26, .26), g.uniform(-.24, .24), g.uniform(-.04, .12))), g.uniform(.12, .18)) for _ in range(18)] + [(V3(p_), .13 + .05 * math.sin(i * .9)) for i, p_ in enumerate(S.curve([top + V3((0, 0, .1)), top + V3((.05, .08, .55)), top.lerp(m_, .45) + V3((0, 0, .55)), m_], 34))], pink, .04)
    meadow(('#b07094', '#8a5480'), -.08); S.key((-3.4, -4.6, 3.8), '#fff2ec', 3.0, (-.4, -.3, 1.7), 1.8); S.key((3.8, -3.4, 4.2), '#ffd8e8', 4, (.9, 1.8, 2.6), 2); lamp('SPOT', (-.5, 6, 6), '#ffdca0', 24, to=(0, .5, 2.2), size=.4, angle=56)
    sparks(24, (-1.6, -1.2, .6), (1, .6, 2.8), '#ffcf60', .014, 4, 1.4, (0, 0, -1), .3, 4); GRADE.update(vignette=.30, sat=1.1)


# ------------------------------------------------------------------ Greek
def temple_(g, x, y, z, w, h, n=6, d=5.0):
    """Steps and a row of columns, without a roof."""
    for i in range(3): g.box((x, y, z + i * .22), (w + 1.6 - i * .5, d + 1.6 - i * .5, .23), r=.04)
    for i in range(n):
        for yy in (y - d / 2, y + d / 2): X = x - w / 2 + .5 + i * (w - 1) / (n - 1); g.lathe([(.44, 0), (.44, .12), (.36, .2), (.30, h - .3), (.42, h - .12), (.46, h)], (X, yy, z + .66), 26, wave=lambda a, t: 1 + .04 * np.cos(a * 14))


@art
def field_myth():
    """Temple Steps, first light: the foal of the wind rears on the terrace, and the roof of the temple on the hill is a pair of marble wings."""
    stage(None, sky=.5); backdrop('#ffcf9c', '#184a9c', '#6a9cd8')
    camera((-1.3, -5.6, .75), (.15, 0, 2.15), lens=30, focus=(-.3, -.6, 1.3), f=8, roll=3)
    F.disc((2.9, 26, 7.6), 4.2, '#ffe0a0', .9); marble = stone('marble', '#d8ccc4', '#b8a8ac', .6, .5, .10, cracks=.1); g = Geo(); temple_(g, 2.0, 10, .9, 7.5, 1.9, 6, 3.6); g.box((2.0, 10, 3.44), (8.0, 4.4, .30), r=.04); F.geo(g, marble, True, 40)
    actor('stylodrax', 'idle', .5, 2.0, 10, 3.72, face=-20, size=1.62, glow=1.6)
    F.terrain(lambda X, Y: -.3 + 1.1 * np.clip((Y - 3) / 5, 0, 1) + .22 * F.bumps(X, Y, .4, 3), stone('hill', '#7c8c44', '#5c7438', .95, .5, .2, cracks=0), (-22, 22), (1.4, 18), 200)
    s = Geo(); [s.box((0, .2 + 3.5 - k * .0, -.24 * (k + 1) + .02), (30, 7 + k * .9, .24), r=.03) for k in range(4)]; F.geo(s, marble, True, 40)
    actor('aurippos', 'attack', .55, -.95, -.45, .02, face=-28, size=.92, glow=1.0)
    lamp('SUN', (4, 5, 5), '#ffd890', 1.1, to=(0, 0, 1), size=.15); S.key((-3.4, -4.4, 3.4), '#fff4e6', 1.8, (-.4, -.4, 1.4), 1.8); S.key((-4, 3, 7), '#fff0dc', 3, (1.5, 10, 5), 3); S.key((3.6, -3, 2.5), '#8898ff', 1.6, (0, 0, 1), 2)
    sparks(26, (-3, -2, .3), (3, 3, 4.5), '#ffe8a8', .010, 4, 1, (.3, 0, 1), .4, 3); GRADE.update(vignette=.28, sat=1.1, bloom=.3)


@art
def way_myth():
    """Unbroken Wall: fire breaks on the seal, over it and under it; behind it stands the tortoise with the temple on his back and does not move."""
    stage(None, sky=.42); backdrop('#e8a878', '#142c6c', '#4c5c9c')
    camera((-.5, -5.6, 1.0), (.15, 0, 1.75), lens=39, focus=(-.1, -.5, 1.6), f=6, roll=4); W.frame(.05)
    actor('tholodon', 'idle', .5, .78, .9, -.05, face=22, size=1.75, glow=1.0); c = W.coin('myth', (-.78, -.85, 1.30), .80, face=-24, tilt=-2); r = lambda x, y, z: W.on(c, x, y, z)
    for a, b, w, s_ in (([(-1.2, .2, 4.0), (-1.0, .5, 2.0), (-.85, 1.05, .8), (-.95, 1.9, .1), (-1.0, 3.0, -.4)], '#ff5a14', [.6, .8, .6, .6, .3], 1), ([(-1.1, .1, 3.2), (-.9, .6, 1.5), (-.6, 1.25, .4), (-.5, 2.2, -.3)], '#ffa040', [.22, .34, .26, .12], 6), ([(-1.2, -.2, 4.0), (-.9, -.4, 2.0), (-.35, -1.08, .55), (.55, -1.45, -.25), (1.7, -1.6, -1.4)], '#ff5a14', [.6, .8, .6, .6, .4], 2), ([(-1.0, -.1, 3.2), (-.8, -.55, 1.5), (-.1, -1.22, .25), (.9, -1.5, -.7)], '#ffa040', [.22, .34, .28, .16], 7)): sweep([r(*p) for p in a], w, b, 2.3, '#ffdc98', seed=s_)
    lamp('POINT', r(-.9, .9, 1.4), '#ff7a2a', 1.2, size=.4); lamp('POINT', r(-.9, -.9, 1.4), '#ff7a2a', .8, size=.4)
    S.key((3.8, -4.0, 4.0), '#dfe6ff', 2.0, (.8, .5, 1.8), 2); S.key((-.5, -5, 3.4), '#fff0d8', 1.8, (-.3, -.5, 1.5), 1.4); lamp('SPOT', (2.4, 5, 5.5), '#ffd8a0', 14, to=(.7, .5, 1.9), size=.4, angle=52)
    meadow(('#8a7470', '#665a70'), -.05); sparks(26, (-2, -2, .4), (2, 1, 3.4), '#ffa040', .010, 6, 5, (1, .2, .2), .4, 4); GRADE.update(vignette=.34, sat=1.08)


@art
def sign_myth():
    """The Seals of Dawn: the dragon that is a temple spreads both gables; over him four seals burn, and the fifth catches light."""
    stage(None, sky=.42); backdrop('#ffc08c', '#12306c', '#5a6cac')
    camera((0, -5.6, .9), (0, 0, 3.0), lens=29, focus=(0, -.2, 2.4), f=6)
    F.disc((0, 16, 5.6), 4.9, '#ffcc78', .8); h = actor('stylodrax', 'idle', .5, 0, .9, -.1, face=0, size=1.16, glow=1.6); F.nod(h, -22)
    g = Geo(); [g.lathe([(.62, 0), (.62, .2), (.50, .35), (.44, 7.4), (.6, 7.8), (.66, 8.2)], (x, 2.6, -.1), 40, wave=lambda a, t: 1 + .04 * np.cos(a * 16)) for x in (-3.5, 3.5)]; [g.box((0, 2.2, -.2 - k * .2), (12, 5 + k, .2), r=.03) for k in range(3)]; F.geo(g, stone('marble', '#c8b8b4', '#a4949c', .6, .5, .1, cracks=.1), True, 40)
    eye = bpy.context.scene.camera.location; Q = [S.at_view(x, y, 4.8) for x, y in ((.20, .33), (.31, .18), (.5, .105), (.69, .18), (.80, .33))]
    for i, p in enumerate(Q): S.seal(p, .66, eye, .5 if i < 4 else -.012, .2 * i)
    S.ribbon(S.curve([p + V3((0, .1, 0)) for p in Q], 60), .13, '#ffa030', '#fff4d0', 1.6, 1.5, .1, .12, .2); s = Q[4] + V3((-.18, -.14, .18)); orb(s, .035, '#ffe0a0', 8)
    S.key((-3.2, -4.6, 3.8), '#fff2de', 2.4, (0, .4, 2.4), 2); S.key((3.6, -3.8, 2.2), '#a0b0ff', 1.8, (0, .3, 2.0), 2); lamp('SPOT', (0, 6, 7), '#ffdc98', 15, to=(0, .8, 2.8), size=.6, angle=60); GRADE.update(vignette=.32, sat=1.08)


# ------------------------------------------------------------------ Pixel
def tiles(f, mats, x=(-9, 9), y=(-5, 11), u=.5):
    """Ground of cubes on one grid: f(x, y) gives the height of a step in whole cubes, mats are taken in turn."""
    sets = {}
    for i in range(int(x[0] / u), int(x[1] / u)):
        for j in range(int(y[0] / u), int(y[1] / u)):
            h = int(f(i * u, j * u)); sets.setdefault((i * 7 + j * 3 + h * 5) % 11 % len(mats), []).append((V3((i * u, j * u, h * u - u / 2)), u * .98, Matrix.Identity(3)))
            for k in range(max(0, h - 3), h): sets[(i * 7 + j * 3 + h * 5) % 11 % len(mats)].append((V3((i * u, j * u, k * u - u / 2)), u * .98, Matrix.Identity(3)))
    for k, v in sets.items(): W.cubes(v, mats[k], .06)


def picture_(rows, at, u, mats, deep=1):
    """A picture of cubes standing upright: letters choose the material."""
    n, m = len(rows), max(map(len, rows)); sets = {}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in mats: sets.setdefault(c, []).append((V3(at) + V3(((i - (m - 1) / 2) * u, 0, ((n - 1) / 2 - j) * u)), u * .96, Matrix.Identity(3)))
    for c, v in sets.items(): W.cubes(v, mats[c], .08)


CLOUD = ('....XXXX......', '..XXXXXXXX.XX.', '.XXXXXXXXXXXXX', 'XXXXXXXXXXXXXX')
HEART = ('..XX...XX..', '.XXXX.XXXX.', 'XXXXXXXXXXX', 'XXXXXXXXXXX', 'XXXXXXXXXXX', '.XXXXXXXXX.', '..XXXXXXX..', '...XXXXX...', '....XXX....', '.....X.....')


@art
def field_pixel():
    """Last Level: the runner leaps over the last gap, and behind the hills of blocks the first boss is already waiting before the square sun."""
    stage(None, sky=.55); backdrop('#ffd0a0', '#2038a8', '#50a0e8')
    camera((-1.4, -5.8, .95), (.1, 0, 2.1), lens=30, focus=(-.3, -.6, 1.4), f=9, roll=2)
    sun = [''.join('X' if math.hypot(i - 9.5, j - 9.5) < 10 else '.' for i in range(20)) for j in range(20)]; picture_(sun, (9.0, 21, 8.0), .52, {'X': shine('#ffd84a', 1.15)})
    for x, y, z, u in ((-6.2, 18, 9.6, .34), (8.6, 19, 11.2, .30), (-2.8, 20, 12.6, .26)): picture_(CLOUD, (x, y, z), u, {'X': solid('#f4fcff', .8, 0, '#d8f4ff', .35)})
    actor('draxelor', 'idle', .5, 7.4, 13, 1.9, face=-34, size=2.3, glow=1.6)
    M = [solid(c, .5) for c in ('#38c878', '#2fb46c', '#48d888')]; tiles(lambda X, Y: 0 if Y < 1.2 else min(5, 1 + (Y - 1.2) // 1.6 + (math.sin(X * .9) > .3) + (abs(X - 7) > 4)), M, (-10, 13), (1.5, 14), .5)
    meadow(('#1c3c8c', '#16307a'), -3); tiles(lambda X, Y: 0 if (X < .35 or X > 1.8) else -40, [solid(c, .5) for c in ('#1a9cc8', '#1788b4', '#22acd8')], (-5, 5), (-3.4, 1.2), .3)
    picture_(('.OOOO.', 'OOYYOO', 'OYYYYO', 'OYYYYO', 'OOYYOO', '.OOOO.'), (.72, -.2, 1.45), .08, {'O': solid('#ff9a1f', .3, .2, '#ff9a1f', .3), 'Y': solid('#ffe060', .3, .2, '#ffd23a', .6)})
    actor('lupixel', 'idle', .5, -1.25, -.5, .02, face=36, size=.66, glow=1.0)
    lamp('SUN', (-5, -5, 8), '#fff4dc', 1.0, to=(0, 2, 0), size=.08); S.key((-3, -4.6, 2.8), '#e8fbff', 1.6, (0, -.4, 1.0), 1.8); S.key((-3, 6, 8), '#ffe8c0', 5, (2.2, 13, 5), 3)
    GRADE.update(vignette=.26, sat=1.1, bloom=.3)


@art
def way_pixel():
    """Twice Risen: the heart that was broken is put together again; one half is grey and dead, the other alight, and the walking fortress behind it already stands again."""
    stage(None, sky=.36); backdrop('#ff9ac0', '#101850', '#3c4cb0')
    actor('cubolossus', 'idle', .5, .45, 1.15, -.05, face=-8, size=1.02, glow=1.0); mid = V3((-.42, -.75, 1.22)); base = link(bpy.data.objects.new('base', None)); base.location, base.rotation_euler = mid, Euler((math.radians(90), 0, math.radians(8))); bpy.context.view_layer.update()
    M, g, u = base.matrix_world, np.random.RandomState(5), .096; split = lambda j: (0, 1, 1, 0, -1, -1, 0, 1, 0, -1, 0, 1, 1, 0, -1, 0, 1, 0, 0)[j + 9]; lean = Matrix.Rotation(math.radians(9), 3, 'Z'); sets, seam = {}, []
    for i in range(-9, 10):
        for j in range(-9, 10):
            r = math.hypot(i, j)
            if r > 9.2: continue
            row, col = 5 - j, i + 5; on_ = 0 <= row < 10 and 0 <= col < 11 and HEART[row][col] == 'X'; kind = 'heart' if on_ else 'rim' if r > 7.7 else 'enamel'; dead = i < split(j) or (i == split(j) and j % 2 == 0); p, R = V3((i * u, j * u, {'heart': 1.1, 'rim': .9, 'enamel': 0}[kind] * u)), Matrix.Identity(3)
            if dead:
                p, R = lean @ (p + V3((0, .5, 0))) + V3((-.10, -.5, .05)), lean.copy(); q = max(0, (-i * .8 + j * .55) / 9 - .62)
                if q > 0 and not on_: p += V3((-q * g.uniform(.6, 2.4), q * g.uniform(.2, 1.6), g.uniform(0, 1.2) * q)); R = Euler(g.normal(0, .5, 3)).to_matrix()
            elif i in (split(j), split(j) + 1): seam.append(M @ V3((i * u - .55 * u, j * u, .02)))
            sets.setdefault((kind, dead), []).append((M @ p, u * .97, M.to_3x3() @ R))
    look = {'rim': ('#ffc040', .28, .6), 'enamel': ('#12a0d8', .3, 0, '#17a8d4', .12), 'heart': ('#ff5a86', .35, 0, '#ff3a70', .30)}; grey = {'rim': '#767b86', 'enamel': '#3c4350', 'heart': '#b0b5c0'}
    for (kind, dead), v in sets.items(): W.cubes(v, solid(grey[kind], .7) if dead else solid(*look[kind]))
    seam.sort(key=lambda p: p.z); tube(seam, .028, shine('#ffffff', 2.6), 8)
    camera((-.2, -5.6, 1.1), (.05, 0, 1.78), lens=38, focus=(0, -.3, 1.7), f=6, roll=-4); W.frame(.05); tiles(lambda X, Y: 0, [solid(c, .5) for c in ('#2a5cb8', '#244fa4', '#3068c8')], (-9, 9), (-4, 9), .5)
    S.key((-3.4, -4.6, 4.0), '#fff4ec', 2.4, (-.1, 0, 1.8), 1.8); S.key((3.8, -3.6, 3.0), '#a8ecff', 1.8, (.4, .4, 1.9), 1.8); lamp('SPOT', (1.6, 5, 5.6), '#8af0ff', 16, to=(.1, .6, 2.1), size=.4, angle=54); GRADE.update(vignette=.32, sat=1.1)


@art
def sign_pixel():
    """One More Life: the grey one is still down on the floor when the new one leaps out of him, block by block, bigger than before."""
    stage(None, sky=.36); backdrop('#7ce0f0', '#141c60', '#3458b8')
    camera((-.4, -5.4, .9), (.1, 0, 1.85), lens=33, focus=(.4, -.1, 2.0), f=6, roll=-5); W.frame(.05)
    a = actor('voxalier', 'idle', .3, -1.05, -.35, -.05, face=24, size=.80, glow=.03); S.dissolve(a, .9, 2.3, '#35d0f2', 3, sign=-1, scale=3); S.fade_to(a, '#6a7080', .9)
    b = actor('voxalier', 'idle', .5, .75, .6, .15, face=-22, size=1.24, glow=1.0); g = np.random.RandomState(4); sets = {0: [], 1: [], 2: []}
    for k in range(130): q = g.uniform(0, 1); p = np.array((-.85, -.5, .7)) * (1 - q) + np.array((.6, .3, 1.1)) * q + g.normal(0, .14 + .20 * math.sin(math.pi * q), 3) + np.array((0, 0, .55 * math.sin(math.pi * q))); sets[(0, 0, 1, 0, 2)[k % 5]].append((V3(np.round(p / .11) * .11), .10 * g.choice((.6, 1, 1)), Matrix.Identity(3)))
    for k, c in ((0, solid('#35c4ec', .3, 0, '#35d0f2', .4)), (1, solid('#f4fbff', .4, 0, '#d8f6ff', .3)), (2, solid('#ff5a86', .3, 0, '#ff3a70', .5))): W.cubes(sets[k], c)
    picture_(HEART, (-1.0, .9, 2.95), .10, {'X': solid('#ff4a7c', .3, 0, '#ff3a70', .55)}); picture_(('..X..', '..X..', 'XXXXX', '..X..', '..X..'), (-1.85, .9, 2.95), .085, {'X': solid('#ffffff', .4, 0, '#ffffff', .4)})
    sweep([(-1.3, -.4, .4), (-.6, -.3, 1.2), (.2, .1, 1.3), (.9, .4, 2.2), (1.0, .7, 3.4)], [.3, .5, .6, .6, .2], '#35d0f2', 1.3, '#e0fbff', 3)
    tiles(lambda X, Y: 0, [solid(c, .5) for c in ('#2a5cb8', '#244fa4', '#3068c8')], (-9, 9), (-4, 9), .5); S.key((-3.4, -4.4, 3.6), '#fff4ec', 2.2, (0, 0, 1.7), 1.8); S.key((3.6, -3.8, 3.2), '#d0f4ff', 2.0, (.7, .3, 2.1), 1.8); lamp('SPOT', (.6, 5, 5.6), '#8af0ff', 16, to=(.4, .5, 2.1), size=.4, angle=54); GRADE.update(vignette=.32, sat=1.1)

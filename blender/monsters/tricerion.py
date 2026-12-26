"""Tricerion, Sunfrill King: Triceratops horridus. A skull a third as long as the body, three horns, a solid frill with two false eyes, hips higher than the shoulders."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#4a130a', '#7c2812', '#a34422', '#cc8458')

m = Dino('tricerion', 'Tricerion, Sunfrill King', role='ace', attribute='FIRE', level=7, atk=2700, defense=2500, accent='#ffb238', range='melee', reach=4.3,
         lore='The herds set their calendar by the light that falls through his frill. On the one morning he slept late, the sun waited.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .90, 1.55), (0, .20, 1.50), 'root')
m.bone('chest', (0, .20, 1.50), (0, -.70, 1.46), 'hips')
m.bone('neck', (0, -.85, 1.52), (0, -1.30, 1.70), 'chest')
m.bone('head', (0, -1.30, 1.70), (0, -2.40, 1.30), 'neck')
m.bone('jaw', (0, -1.55, 1.36), (0, -2.45, 1.06), 'head')
TAIL = [(0, 1.30, 1.50), (0, 1.66, 1.36), (0, 2.04, 1.20), (0, 2.42, 1.08), (0, 2.80, 1.02), (0, 3.20, 1.04)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.38, .92, 1.42), (.54, .50, .95), (.54, .94, .46), (.54, .80, .15), [(.40, .54), (.37, .48), (.30, .36), .250, .230, .190, .170, .165, .155],
           [(.70, .56, 0), (.55, .50, 0), (.40, .55, 0)], .078, .075, k=.16, thigh_top=(.28, .96, 1.62), claw_r=1.0, pad=1.05, blunt=True)
fore = Leg(m, 'arm', 'chest', (.44, -.70, 1.30), (.66, -.42, .86), (.63, -.70, .38), (.63, -.80, .14), [(.31, .40), (.30, .36), (.245, .27), .215, .195, .170, .160, .155, .145],
           [(.77, -1.00, 0), (.64, -1.06, 0), (.50, -1.01, 0)], .070, .066, k=.16, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.36, -.72, 1.48), claw_r=1.0, pad=1.05, blunt=True)
eye = Eye(m, (.262, -1.855, 1.725), (.90, -.36, .12), .088, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.50, 1.76), (0, -1.12, 1.64), (0, -.62, 1.46), (0, .10, 1.42), (0, .82, 1.52), *TAIL],
             [(.35, .30, .32), (.44, .40, .44), (.66, .52, .66), (.88, .62, .74), (.72, .60, .60), (.42, .42, .40), (.32, .32), (.235, .23), (.16, .16), (.10, .10), .025], k=.2, bones=None)
shape = Limb(spine.path, spine.rad, k=.2, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.45, 1.76), (0, -1.82, 1.66), (0, -2.16, 1.50), (0, -2.44, 1.33), (0, -2.64, 1.14), (0, -2.70, 1.02)],
             [(.33, .28, .30), (.285, .26, .24), (.190, .225, .17), (.120, .180, .13), (.058, .105, .08), (.022, .05, .03)], k=.12, bones=['head'], up=(0, -.45, .9))
cheek = Limb([(.20, -1.75, 1.52), (.33, -1.58, 1.42), (.41, -1.50, 1.34)], [.13, .115, .075], k=.12, bones=['head'])
brow = Limb([(.16, -2.02, 1.86), (.275, -1.88, 1.875), (.30, -1.70, 1.87), (.26, -1.50, 1.88)], [.06, .085, .085, .07], k=.07, bones=['head'])
boss = Ell((.215, -1.74, 1.93), (.125, .145, .11), k=.10, bones=['head'])
nosb = Ell((0, -2.33, 1.58), (.075, .13, .07), rot=(28, 0, 0), k=.07, bones=['head'])
rim_ = Limb([(.115, -2.22, 1.50), (.135, -2.36, 1.46), (.110, -2.46, 1.38)], [.035, .045, .03], k=.05, bones=['head'])
nos = Ell((.142, -2.375, 1.405), (.05, .062, .040), rot=(28, 0, -8), k=.03, bones=['head'], cut=True)
gape = Limb([(0, -1.66, 1.375), (0, -2.05, 1.265), (0, -2.40, 1.125), (0, -2.62, 1.00)], [(.20, .035, .10), (.155, .035, .10), (.090, .03, .10), (.04, .02, .06)], k=.03, bones=['head'], cut=True, up=(0, -.35, .94))
trunk = [shape, upper, boss]
body = Body(shape, upper, nosb, *two(*hind.prims, *fore.prims, cheek, boss, brow, rim_, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.36, 1.7) - p) @ unit(V(0, 1, -.35))
parts = skin(body, .086, [(.034, (-.8, -3.2, .8), (.8, -1.05, 2.5), cut), (.050, (0, .3, -.05), (1.1, 1.25, .30)), (.050, (0, -1.3, -.05), (1.1, -.55, .28))], tau=.07,
             rigid=[('head', lambda p: smoothstep(cut(p), -.10, .16) * (p[:, 2] > .8))])
jaw = Limb([(0, -1.52, 1.40), (0, -1.90, 1.27), (0, -2.25, 1.13), (0, -2.50, 1.02), (0, -2.60, .985)], [(.20, .10, .16), (.155, .055, .13), (.095, .045, .10), (.045, .045, .06), (.02, .03, .03)], k=.05, bones=['jaw'], up=(0, -.3, .95))
jbody = Body(jaw, Limb([(0, -1.75, 1.36), (0, -2.35, 1.135)], [(.10, .04, .03), (.045, .02, .03)], k=.03, bones=['jaw'], cut=True, up=(0, -.3, .95)))
jparts = skin(jbody, .029, tau=.05)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]

# ---------------------------------------------------------------- the frill, one dished shield with a soft wavy rim
FC, FN = V(0, -1.32, 2.06), unit(V(0, -.60, .80))
WAVES = 17


def rim(a):
    q = (a + 90) % 360 - 90                             # -90 below, 90 on top
    R = 1.12 - .08 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .40 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260))
    w = abs(math.sin(math.radians((q + 8) / 196 * 180 * WAVES))) if -8 < q < 188 else 0
    return R * (1 + .075 * w ** .8)


frill = shield(FC, FN, rim, lambda r, a: -.30 * r ** 2 + .16 * r ** 3 + .05 * r ** 2 * math.cos(math.radians(2 * a)) - .0 * r, .085, 13, 160)


def frill_paint(t):
    r = np.hypot(t.x, t.y)
    a = np.degrees(np.arctan2(t.y, t.x))
    front = t.z > 0
    q = (a + 90) % 360 - 90
    lim = 1.12 - .08 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .40 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260))
    u = r / lim
    # stained glass that grew: panes of amber between dark ribs, brightest half way out
    n = 13
    w = q + 5 * np.sin(u * 5 + 1) + t.noise(.5, 7, 1) * 3
    pn = np.abs((w / 180 * n) % 1 - .5) * 2
    lead = smoothstep(pn, .86, .97) * smoothstep(u, .28, .40)
    heart = np.sin(np.pi * np.clip((u - .20) / .80, 0, 1)) ** .8 * (1 - .55 * pn ** 3)
    amber(t, heart, t.x, t.y, .75, 4, None, .8, PALE)
    t.paint(UMBER, lead * .92).raise_(.007, 1 - lead)
    for ring_ in (.60,):
        t.paint(UMBER, t.band(u + .02 * np.cos(np.radians(w) * n), ring_, .018, .006) * .85)
    for sg in (1, -1):                                  # one false eye on each wing of the frill, the same from before and behind
        eyespot(t, t.x, t.y, (.60 * sg, .33), .355)
    t.paint(BRICK, t.band(u, .905, .050, .006)).paint(UMBER, t.band(u, .950, .030, .006))
    k = (q + 8) / 196 * WAVES
    on = t.edge(u, .966, .006) * (q > -8) * (q < 188)
    t.paint(CREAM, on)
    t.shade(.6, on * (1 - smoothstep(np.minimum(k % 1, 1 - k % 1), .02, .14)), '#5a2414')
    t.raise_(.010, on * np.sin(np.pi * (k % 1)))


frill.brush(frill_paint)
m.add(frill.use('gem'), 'head')


def hide(t):
    h = Hide(t, spine, trunk, limbs, .16)
    h.base(line=.62)
    at = smoothstep(cut(t.w.astype(float)), -.05, .10) * (t.wz > .8)
    b = 1 - at
    h.pebbles(.075, b * (1 - smoothstep(h.b, .6, .8)) * .85, .004)
    h.bosses([(0, .30, .070), (20, .36, .085), (44, .40, .085), (70, .52, .060)], TAWNY, 2, .020, b * (h.s > .5) * (1 - smoothstep(h.s, 3.9, 4.6)), .7)
    h.belly(.15, 142, b)
    h.rings(spine, .24, .5, UMBER, .80, 1.0)
    h.light(.12)
    t.shade(.35, smoothstep(t.wz, .42, .08) * h.limb, '#4a1f10')
    # head
    t.paint(t.ramp(t.wz + (t.wy + 2) * .25, [(1.15, SAND), (1.32, TAWNY), (1.62, CHESTNUT), (1.92, BARK)]), at)
    h.pebbles(.055, at * (t.wy > -2.42) * .9, .003, 3)
    h.mask(eye.at, (.14, -2.36, 1.42), (.2, -1.30, 1.70), .062)
    k = t.edge(-t.wy + (1.3 - t.wz) * .55, 2.50, .010, .02, .1) * at
    t.paint(t.ramp(t.wz, [(1.0, HORN2), (1.12, '#7a573c'), (1.40, HORN)]), k).raise_(.008, k)
    t.light(.35, k * np.exp(-((t.wz - 1.30) / .05) ** 2), CREAM)
    x = np.stack([h.x, t.wy, t.wz], 1)
    inside = (t.n[:, 2] < -.25) * (h.x < .17) * (t.wy < -1.60) * (t.wz < 1.44 - (-t.wy - 1.6) * .33) * at
    t.paint(MOUTH, inside)
    t.shade(.9, 1 - smoothstep(np.linalg.norm((x - V(.142, -2.375, 1.405).astype(np.float32)) / V(.05, .062, .04).astype(np.float32), axis=1), .7, 1.12), '#120604')
    e = np.linalg.norm(x - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, 1.0, 1.22)) * at)
    for p, w in ((V(.215, -1.74, 1.93), .15), (V(0, -2.33, 1.60), .11)):      # a dark collar at the root of each horn
        t.shade(.6, (1 - smoothstep(np.linalg.norm(x - p.astype(np.float32), axis=1), w * .9, w * 1.4)) * at, '#3a140c')


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 2) * .3, [(1.02, CREAM), (1.22, SAND), (1.34, TAWNY)]))
    k = t.edge(-t.wy, 2.40, .010, .02, .1)
    t.paint(t.ramp(t.wz, [(.95, HORN), (1.08, '#7a573c')]), k)
    top = smoothstep(t.n[:, 2], .15, .4) * (np.abs(t.wx) < .12) * (t.wy > -2.42)
    t.paint(MOUTH, top).paint(TONGUE, top * t.soft(.055 - np.abs(t.wx), .008) * (t.wy > -2.3))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
hind.add()
fore.add()
BONEY = ('#4a3426', '#b08a5c', '#fff3d6')
m.add(claw([(.205, -1.70, 1.93), (.270, -1.86, 2.16), (.345, -2.18, 2.44), (.390, -2.56, 2.60), (.405, -2.90, 2.66)], [.125, .112, .082, .045, .006], BONEY, 24, 8), 'head', mirror=True)
m.add(claw([(.35, -1.55, 1.40), (.43, -1.48, 1.31), (.50, -1.42, 1.22)], [.085, .060, .006], BONEY, 14, 5), 'head', mirror=True)
m.add(claw([(0, -2.31, 1.56), (0, -2.40, 1.74), (0, -2.50, 1.88), (0, -2.60, 1.97)], [(.066, .095), (.058, .076), (.034, .042), .005], BONEY, 20, 6), 'head')

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (-8, 0, 0), **{b: (0, 0, z) for b, z in zip(tail, (3, 6, 8, 9, 9, 8))}}
for n in range(4):
    dust(m, f'fx_dust{n}', .7, 7)
sweep(m, 'fx_hit', (0, -3.3, 1.7), .75, 1.25, 25, 155, CREAM, .6, (20, 0, 0))
sweep(m, 'fx_hit', (0, -3.3, 1.7), .55, .72, 35, 145, OCHRE, .55, (20, 0, 0))
mo = Motion(m, base, LEGS, [(tail, 4.0, 2.4, .6)])
K0 = lambda: Keys(m, (0, .1, 1.4))


def idle(f):
    w = 2 * math.pi * f / 96
    return {'hips': dict(loc=(.020 * math.sin(w), 0, .014 * math.sin(2 * w)), rot=(0, .8 * math.sin(w), 0)), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck': (1.6 * math.sin(2 * w - 1), 0, 4 * math.sin(w - .3)),
            'head': (-1.6 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 6 * math.sin(w - .5)), 'jaw': (1.5 + 1.5 * math.sin(2 * w), 0, 0),
            **{b: (1.4 * math.sin(2 * w - .5 * i), 0, 6 * math.sin(w - .45 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((26, 0), (30, 1), (32, 1), (37, 0), (70, 0), (74, 1), (75, 1), (80, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 96, K, live=idle, loop=True)

# attack: he scrapes the ground, comes in two heavy bounds and throws the horns up
K, HIT = K0(), 38
K.body(8, 0, .10, .02, -3); K.body(14, 0, .22, -.06, 3); K.body(23, 0, .32, -.13, 5); K.body(28, 0, -.25, .06, -3); K.body(33, 0, -1.10, -.05, 5); K.body(HIT, 0, -1.78, -.12, 6); K.body(41, 0, -1.90, .02, -5); K.body(45, 0, -1.92, .10, -11); K.body(51, 0, -1.70, -.05, 2); K.body(60, 0, -.85, -.01, 1); K.body(70, 0, -.10, -.01, 0); K.body(76)
K.at(8, neck=(-8, 0, 0), head=(-10, 0, 0), jaw=(8, 0, 0)); K.at(16, neck=(10, 0, 4), head=(14, 4, 4), jaw=(0, 0, 0)); K.at(24, neck=(16, 0, 0), head=(20, 0, 0)); K.at(35, neck=(16, 0, 0), head=(16, 0, 0))
K.at(HIT, neck=(15, 0, 0), head=(17, 0, 0), jaw=(4, 0, 0)); K.at(40, neck=(-4, 0, 0), head=(-10, 0, 0), jaw=(14, 0, 0)); K.at(43, neck=(-17, 0, 0), head=(-26, 0, 0), jaw=(22, 0, 0)); K.at(47, neck=(-14, 0, 0), head=(-20, 5, 0), jaw=(16, 0, 0)); K.at(53, neck=(4, 0, 0), head=(4, -4, 0), jaw=(4, 0, 0)); K.at(60, neck=(0, 0, 0), head=(0, -3, 0), jaw=(2, 0, 0)); K.at(68, head=(0, 0, 0))
K.plant(6, 'FR'); K.plant(9, 'FR', -.12, .20, 0, 14, 16); K.plant(12, 'FR', -.12, .01); K.plant(16, 'FR', .26, .0, 0, 14, -14); K.plant(19, 'FR', -.05, .16, 0, 10, 14); K.plant(22, 'FR', .02)
K.step(23, 29, 'FR', .02, -1.10, .34, 26); K.step(24, 31, 'FL', 0, -1.25, .34, 26); K.step(31, 37, 'FR', -1.10, -1.95, .28, 26); K.step(32, HIT + 1, 'FL', -1.25, -2.05, .28, 26)
K.step(25, 32, 'L', 0, -1.05, .30, 30); K.step(27, 34, 'R', 0, -.95, .30, 30); K.step(34, 41, 'L', -1.05, -1.75, .22, 24); K.step(35, 42, 'R', -.95, -1.60, .22, 24)
for a, b, l, y0, y1 in ((47, 54, 'FR', -1.95, -1.0), (50, 57, 'L', -1.75, -.85), (53, 60, 'FL', -2.05, -.8), (56, 63, 'R', -1.60, -.4), (60, 66, 'FR', -1.0, 0), (62, 69, 'L', -.85, 0), (65, 72, 'FL', -.8, 0), (68, 75, 'R', -.4, 0)):
    K.step(a, b, l, y0, y1, .16, 12)
K.chain(8, tail, (-4, -3, 0, 2, 3, 3)); K.chain(23, tail, (9, 7, 5, 4, 2, 0)); K.chain(33, tail, (-8, -6, -3, 0, 3, 4)); K.chain(HIT + 3, tail, (10, 8, 4, 2, 0, 0)); K.chain(58, tail, 0)
for f, a in ((10, 0), (18, .35), (36, .4), (HIT, .7), (44, .5), (54, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 78, K, hit=HIT)
at_ = lambda W, b, p, f: W[f][b][0] @ (V(*p) - m.bones[b][0]) + W[f][b][1]
tip = at_(W, 'head', (0, -2.90, 2.66), HIT)
print('horns at the blow', np.round(tip, 2))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)
mo.clip('attack', 78, K, hit=HIT, fx=[dict(bone='fx_dust0', start=12, peak=17, hold=18, end=27, loc=foot(W, 'fing.R', 14)), dict(bone='fx_dust1', start=30, peak=35, hold=36, end=44, loc=foot(W, 'fing.L', 31)),
        dict(bone='fx_dust2', start=33, peak=38, hold=39, end=47, loc=foot(W, 'toe.R', 34)), dict(bone='fx_dust3', start=38, peak=43, hold=45, end=54, loc=foot(W, 'fing.L', 40)),
        dict(bone='fx_hit', start=HIT, peak=HIT + 4, hold=HIT + 5, end=HIT + 10, loc=tuple(tip + V(0, .1, .55) - V(0, -3.3, 1.7)), scale=1.1)])

# defend: he spreads the fore legs, drops the frill like a gate, and gives way by a hand's breadth
K = K0()
for f, y, z, p in ((6, .10, .03, -3), (13, -.02, -.20, 4), (26, -.02, -.21, 4), (30, .20, -.24, 3), (38, .02, -.20, 4), (50, -.02, -.20, 4), (59, 0, .02, -2), (67, 0, 0, 0)):
    K.body(f, 0, y, z, p)
K.at(6, neck=(-8, 0, 0), head=(-10, 0, 0), jaw=(10, 0, 0)); K.at(13, neck=(10, 0, 0), head=(26, 0, 0), jaw=(0, 0, 0)); K.at(27, neck=(10, 0, 0), head=(26, 0, 0)); K.at(30, neck=(4, 0, 0), head=(18, 0, 3)); K.at(38, neck=(11, 0, 0), head=(27, 0, 0)); K.at(50, neck=(10, 0, 0), head=(26, 0, 0)); K.at(60, neck=(-5, 0, 0), head=(-7, 0, 0), jaw=(12, 0, 0)); K.at(68, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
for l, d in (('FL', 0), ('FR', 2)):
    K.step(3 + d, 10 + d, l, 0, -.20, .22, 16, 0, .13); K.plant(51 + d, l, -.20, 0, .13); K.step(52 + d, 61 + d, l, -.20, 0, .14, 12, .13)
for l, d in (('L', 0), ('R', 2)):
    K.step(5 + d, 12 + d, l, 0, .14, .14, 12, 0, .08); K.plant(54 + d, l, .14, 0, .08); K.step(55 + d, 63 + d, l, .14, 0, .12, 12, .08)
K.chain(13, tail, (-6, -4, 0, 3, 5, 5)); K.chain(30, tail, (6, 5, 3, 0, 0, 0)); K.chain(50, tail, (-6, -4, 0, 3, 5, 5))
for f, a in ((7, 0), (13, .3), (28, .3), (30, .9), (36, .3), (50, .3), (58, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 70, K, guard=(13, 49))
mo.clip('defend', 70, K, guard=(13, 49), fx=[dict(bone='fx_dust0', start=9, peak=14, hold=15, end=24, loc=foot(W, 'fing.L', 14)), dict(bone='fx_dust1', start=11, peak=16, hold=17, end=26, loc=foot(W, 'fing.R', 16)),
        dict(bone='fx_dust2', start=29, peak=34, hold=35, end=44, loc=foot(W, 'toe.L', 30)), dict(bone='fx_dust3', start=29, peak=34, hold=35, end=44, loc=foot(W, 'toe.R', 30))])

# summon: he bows so that both false eyes look at you, rears, lands, and shakes the frill
K, SL, DOWN = K0(), 66, 40
K.body(0, 0, .08, -.24, 6); K.body(16, 0, .06, -.24, 6); K.body(26, 0, .22, .18, -13); K.body(32, 0, .30, .34, -20); K.body(35, 0, .28, .32, -19); K.body(DOWN, 0, -.04, -.14, 5); K.body(47, 0, 0, -.08, 2); K.body(58, 0, 0, 0, 0)
K.at(0, neck=(12, 0, 0), head=(22, 0, 0), jaw=(0, 0, 0)); K.at(16, neck=(12, 0, 0), head=(22, 0, 0)); K.at(27, neck=(-4, 0, 0), head=(-4, 0, 0), jaw=(8, 0, 0)); K.at(33, neck=(-4, 0, 0), head=(-6, 4, 4), jaw=(24, 0, 0)); K.at(DOWN, neck=(10, 0, 0), head=(12, 0, 0), jaw=(4, 0, 0))
K.at(46, neck=(4, 0, 0), head=(4, 8, 5)); K.at(51, neck=(2, 0, 0), head=(2, -6, -4), jaw=(0, 0, 0)); K.at(59, neck=(0, 0, 0), head=(0, 0, 0))
for l, d in (('FL', 0), ('FR', 2)):
    K.plant(19 + d, l); K.plant(27 + d, l, -.22, .75, .02, 30, 30); K.plant(33, l, -.32, .95 - .06 * d, .02, 34, 34); K.plant(37, l, -.24, .45, .05, 14, 14); K.plant(DOWN, l, -.14, 0, .08); K.plant(49 + 2 * d, l, -.14, 0, .08); K.step(50 + 2 * d, 57 + 2 * d, l, -.14, 0, .12, 10, .08)
K.chain(0, tail, (-6, -4, 0, 3, 5, 5)); K.chain(16, tail, (-6, -4, 0, 3, 5, 5)); K.chain(32, tail, (10, 6, 0, -5, -8, -8)); K.chain(DOWN + 2, tail, (-8, -6, -2, 2, 3, 3)); K.chain(54, tail, 0)
for f, a in ((0, .8), (12, .8), (18, 0), (33, .4), (DOWN, .8), (48, .3), (56, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=DOWN - 1, peak=DOWN + 5, hold=DOWN + 6, end=DOWN + 16, loc=foot(W, 'fing.L', DOWN), scale=1.25), dict(bone='fx_dust1', start=DOWN - 1, peak=DOWN + 5, hold=DOWN + 6, end=DOWN + 16, loc=foot(W, 'fing.R', DOWN), scale=1.25)])

if __name__ == '__main__':
    dino.finish(m, clip='defend', frame=10, yaw=36, pitch=10, zoom=1.15)

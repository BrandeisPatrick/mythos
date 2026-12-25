"""Lyrhadon, Voice of the Valley: Parasaurolophus walkeri. The long crest is a hollow horn: the air runs up it and back again, and the herd hears it for miles.
A flat broad bill, slender fore legs, strong haunches, a tail as deep as a rudder."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *
from dino import _many

BARK, CHESTNUT, TAWNY = coat('#20260f', '#414b1f', '#6b763a', '#a6a062')

m = Dino('lyrhadon', 'Lyrhadon, Voice of the Valley', role='medium', attribute='WIND', level=6, atk=2400, defense=1600, accent='#e0a050', range='ranged',
         lore='His horn is hollow amber, and the dragonflies in it hum along when he calls. Everything behind him takes one step forward, and everything before him remembers another road.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .66, 1.62), (0, .15, 1.55), 'root')
m.bone('chest', (0, .15, 1.55), (0, -.62, 1.44), 'hips')
m.bone('neck', (0, -.74, 1.50), (0, -1.02, 1.86), 'chest')
m.bone('neck2', (0, -1.02, 1.86), (0, -1.22, 2.12), 'neck')
m.bone('head', (0, -1.24, 2.20), (0, -2.05, 1.98), 'neck2')
m.bone('jaw', (0, -1.36, 2.08), (0, -2.02, 1.88), 'head')
TAIL = [(0, 1.05, 1.60), (0, 1.45, 1.54), (0, 1.87, 1.47), (0, 2.30, 1.42), (0, 2.75, 1.40), (0, 3.25, 1.42)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.30, .68, 1.46), (.43, .26, .96), (.42, .72, .48), (.42, .58, .125), [(.31, .48), (.29, .42), (.205, .27), .170, .160, .118, .098, .104, .118],
           [(.55, .34, 0), (.42, .28, 0), (.29, .34, 0)], .066, .068, k=.15, thigh_top=(.22, .70, 1.66), blunt=True, pad=.95)
fore = Leg(m, 'arm', 'chest', (.29, -.52, 1.28), (.40, -.30, .88), (.37, -.52, .43), (.37, -.60, .10), [(.18, .26), (.165, .215), (.120, .140), .102, .092, .074, .064, .066, .074],
           [(.44, -.74, 0), (.37, -.77, 0), (.30, -.74, 0)], .042, .044, k=.10, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.23, -.54, 1.42), blunt=True)
eye = Eye(m, (.118, -1.505, 2.268), (.90, -.40, .10), .064, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.30, 2.20), (0, -1.16, 2.04), (0, -.98, 1.80), (0, -.74, 1.53), (0, -.30, 1.45), (0, .20, 1.52), (0, .66, 1.62), *TAIL],
             [(.145, .14, .15), (.150, .165, .165), (.185, .20, .21), (.27, .26, .34), (.38, .34, .48), (.43, .37, .52), (.38, .38, .42), (.255, .35, .36), (.175, .285, .29), (.122, .225, .22), (.084, .165, .16), (.054, .11, .11), .022], k=.14, bones=None)
shape = Limb(spine.path, spine.rad, k=.14, bones=['neck2', 'neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.28, 2.215), (0, -1.48, 2.225), (0, -1.70, 2.150), (0, -1.90, 2.055), (0, -2.04, 1.985), (0, -2.13, 1.945)], [(.145, .13, .125), (.135, .115, .125), (.092, .100, .085), (.088, .062, .050), (.112, .045, .038), (.085, .030, .030)], k=.08, bones=['head'], up=(0, -.35, .94))
cheek = Limb([(.090, -1.30, 2.15), (.098, -1.46, 2.12), (.066, -1.68, 2.075)], [.075, .066, .034], k=.06, bones=['head'])
brow = Limb([(.066, -1.70, 2.255), (.112, -1.56, 2.332), (.116, -1.42, 2.345)], [.024, .036, .032], k=.035, bones=['head'])
CREST = Limb([(0, -1.88, 2.120), (0, -1.68, 2.262), (0, -1.44, 2.405), (0, -1.12, 2.580), (0, -.78, 2.705), (0, -.46, 2.755), (0, -.36, 2.750)],
             [(.036, .040), (.052, .070), (.068, .092), (.074, .100), (.072, .096), (.070, .090), (.055, .070)], k=.075, bones=['head'], up=(0, .4, .9))
nos = Ell((.062, -1.925, 2.085), (.024, .060, .022), rot=(26, 0, -8), k=.026, bones=['head'], cut=True)
gape = Limb([(0, -1.42, 2.075), (0, -1.68, 2.030), (0, -1.94, 1.955), (0, -2.20, 1.880)], [(.090, .016, .06), (.070, .015, .06), (.085, .014, .06), (.085, .012, .05)], k=.018, bones=['head'], cut=True, up=(0, -.3, .95))
trunk = [shape, upper]
BASE = Limb([(0, -1.88, 2.120), (0, -1.68, 2.255), (0, -1.46, 2.375)], [(.034, .036), (.050, .060), (.060, .070)], k=.075, bones=['head'], up=(0, .4, .9))
body = Body(shape, upper, BASE, *two(*hind.prims, *fore.prims, cheek, brow, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.22, 2.10) - p) @ unit(V(0, 1, -.75))
crest_ = lambda p: np.maximum(cut(p), smoothstep(p[:, 2], 2.42, 2.50) - .5)
parts = skin(body, .070, [(.0235, (-.4, -2.4, 1.7), (.4, -1.0, 2.6), cut), (.034, (0, .15, -.05), (.8, .90, .66)), (.030, (0, -.9, -.05), (.7, -.12, .92))], tau=.055,
             rigid=[('head', lambda p: np.maximum(smoothstep(cut(p), -.05, .08), smoothstep(p[:, 2], 2.38, 2.46)))])
jaw = Limb([(0, -1.36, 2.080), (0, -1.60, 2.035), (0, -1.84, 1.965), (0, -2.02, 1.905), (0, -2.10, 1.885)], [(.105, .035, .070), (.086, .022, .052), (.068, .020, .036), (.092, .020, .026), (.060, .016, .018)], k=.03, bones=['jaw'], up=(0, -.25, .97))
jparts = skin(Body(jaw, Limb([(0, -1.50, 2.085), (0, -2.02, 1.930)], [(.056, .020, .018), (.052, .012, .014)], k=.016, bones=['jaw'], cut=True)), .021, tau=.05)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .11)
    h.base(line=.60)
    x = np.stack([h.x, t.wy, t.wz], 1)
    cs, ca, cd = _many(lambda q: (*CREST.coords(q)[:2], CREST(q)[0]), x.astype(float))
    crest = (1 - smoothstep(cd, .02, .05)) * smoothstep(cs, .16, .26)
    at = np.maximum(smoothstep(cut(t.w.astype(float)), -.05, .07), crest)
    b = 1 - at
    h.pebbles(.060, b * (1 - smoothstep(h.b, .6, .8)) * .85, .003)
    h.bosses([(0, .17, .042), (22, .34, .050), (50, .38, .056), (76, .36, .046)], TAWNY, 4, .012, b * (h.s > .5) * (1 - smoothstep(h.s, 4.1, 4.6)), .55)
    h.belly(.14, 142, b)
    # the okapi's mark: cream bars on dark haunches and upper arms
    for limb, lo, hi, a, z in ((hind.thigh, .02, .58, 1.92, .62), (fore.thigh, .02, .52, 1.48, .62)):
        s, _, d = _many(lambda q: (*limb.coords(q)[:2], limb(q)[0]), x.astype(float))
        out = smoothstep(t.n[:, 0] * np.sign(t.wx), .05, .45)
        on = (1 - smoothstep(d, .02, .07)) * h.limb * out * smoothstep(s, lo, lo + .12) * (1 - smoothstep(s, hi - .10, hi)) * b
        t.paint(UMBER, on * .82)
        every = .15 if limb is hind.thigh else .115
        u = (s * limb.L + t.noise(.25, 3, 1, 'w') * .035 + .25 * t.wy) / every
        bar = t.soft((.23 * (.65 + .35 * out) - np.abs(u % 1 - .5)) * every, .005)
        t.paint(CREAM, bar * on * .95).raise_(.003, bar * on)
    h.rings(spine, .20, .5, UMBER, .84, 1.0)
    h.light(.14)
    # head and crest
    t.paint(t.ramp(t.wz + (t.wy + 1.6) * .34, [(2.02, SAND), (2.10, TAWNY), (2.20, CHESTNUT), (2.32, BARK)]), at * (1 - crest))
    h.pebbles(.040, at * (1 - crest) * .75, .002, 3)
    t.paint(UMBER, crest)
    h.mask(eye.at, (.06, -1.98, 2.060), (.1, -1.04, 2.02), .056)
    k = t.edge(-t.wy + (1.98 - t.wz) * .3, 1.985, .008, .012, .08) * at
    t.paint(t.ramp(-t.wy, [(1.98, '#8a6242'), (2.14, HORN)]), k).raise_(.004, k)
    inside = smoothstep(-t.n[:, 2], .15, .35) * (t.wy < -1.42) * at * (t.wz < 2.085 + (t.wy + 1.42) * .23) * (h.x < .095)
    t.paint(MOUTH, inside)
    hinge_paint(t, x, h, at * (1 - crest), eye, (.062, -1.925, 2.085), (.024, .060, .022))


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 1.6) * .24, [(1.98, CREAM), (2.04, SAND), (2.09, TAWNY)]))
    t.paint(HORN, t.edge(-t.wy, 1.945, .008, .012, .08))
    top = smoothstep(t.n[:, 2], .2, .45) * (np.abs(t.wx) < .064) * (t.wy > -1.99)
    t.paint(MOUTH, top).paint(TONGUE, top * t.soft(.036 - np.abs(t.wx), .005) * (t.wy > -1.9))


m.hide(parts, hide)
m.hide(jparts, under)
horn_ = Body(Limb(CREST.path[1:], [(a * 1.06, b * 1.06) for a, b, _ in CREST.rad[1:]], k=.05, up=(0, .4, .9))).lay(.030, 10)


def resin(t):
    """The horn: a tube of amber that glows from within; two dragonflies fly up it on either side, and its open end is dark."""
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1).astype(float)
    s, a = _many(lambda q: CREST.coords(q)[:2], p)
    L, w = s * CREST.L, np.radians(np.abs(a) - 90) * .092
    bug = np.maximum(dragonfly(w + .006, L - .72, .235), dragonfly(w - .012, L - 1.18, .215))
    amber(t, (.42 + .58 * np.cos(np.clip(w / .15, -1, 1) * 1.5)) * smoothstep(s, .20, .42) * (1 - .8 * smoothstep(s, .88, .98)), w, L, .34, 5, cut_in(bug, .016), .7)
    for c in (.36, .935):
        t.paint(UMBER, t.band(L, c * CREST.L, .058, .006)).paint(CREAM, t.band(L, c * CREST.L + .048, .030, .006))
    t.paint(UMBER, 1 - smoothstep(s, .20, .30))


horn_.dense = 1.9
m.add(horn_.use('gem').surface('smooth').brush(resin), 'head')
eye.add()
hind.add()
fore.add()

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (-2, 0, 0), **{b: (0, 0, z) for b, z in zip(tail, (4, 7, 8, 8, 7, 6))}}
for n in range(3):
    dust(m, f'fx_dust{n}', .62, 7)
CALL = V(0, -1.5, 2.3)
for n in range(4):                                                       # the call: rings of air, each a soft band
    m.bone(f'fx_call{n}', CALL, CALL + V(0, 0, .3), 'root')
    m.add(hoop(.62, .17, SAND, CREAM, .62, 48).rot(90, 0, 0).move(*CALL), f'fx_call{n}')
mo = Motion(m, base, LEGS, [(tail, 4.4, 2.8, .6)])
K0 = lambda: Keys(m, (0, .3, 1.5))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 96
    return {'hips': dict(loc=(.018 * math.sin(w), 0, .012 * math.sin(2 * w)), rot=(0, .8 * math.sin(w), 0)), 'chest': (.9 * math.sin(2 * w - .5), 0, 0), 'neck': (1.6 * math.sin(2 * w - 1), 0, 4 * math.sin(w - .3)), 'neck2': (1.2 * math.sin(2 * w - 1.2), 0, 4 * math.sin(w - .5)),
            'head': (-2.4 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 8 * math.sin(w - .6)), 'jaw': (2 + 2 * math.sin(4 * w), 0, 0), **{b: (1.2 * math.sin(2 * w - .5 * i), 0, 5 * math.sin(w - .45 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((26, 0), (30, 1), (31, 1), (36, 0), (72, 0), (76, 1), (77, 1), (82, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 96, K, live=idle, loop=True)

# attack: he draws breath, rises on his hind legs, and the horn speaks in four slow waves
K, HIT = K0(), 42
K.body(10, 0, .08, -.10, 5); K.body(17, 0, .10, -.08, 4); K.body(26, 0, .20, .16, -26); K.body(31, 0, .18, .18, -28); K.body(50, 0, .16, .14, -25); K.body(60, 0, -.03, -.10, 4); K.body(66, 0, 0, -.06, 2); K.body(76)
K.at(12, neck=(16, 0, 0), neck2=(10, 0, 0), head=(14, 0, 0), jaw=(0, 0, 0), chest=(2, 0, 0)); K.at(25, neck=(6, 0, 0), neck2=(0, 0, 0), head=(16, 0, 0), chest=(-4, 0, 0), jaw=(4, 0, 0)); K.at(30, neck=(10, 0, 0), neck2=(6, 0, 0), head=(14, 0, 0), jaw=(22, 0, 0), chest=(2, 0, 0))
K.at(40, neck=(12, 0, 0), neck2=(7, 0, 0), head=(10, 0, 0), jaw=(26, 0, 0)); K.at(50, neck=(10, 0, 0), neck2=(5, 0, 0), head=(12, 0, 0), jaw=(18, 0, 0)); K.at(60, neck=(8, 0, 0), neck2=(4, 0, 0), head=(6, 0, 0), jaw=(2, 0, 0), chest=(2, 0, 0)); K.at(72, neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0), chest=(0, 0, 0))
for l, d in (('FL', 0), ('FR', 2)):
    K.plant(16 + d, l); K.plant(25 + d, l, -.18, .95, -.02, 34, 44); K.plant(38, l, -.20, 1.02 - .05 * d, -.03, 36, 46); K.plant(50, l, -.18, .95, -.02, 34, 40); K.plant(56, l, -.12, .40, .02, 14, 14); K.plant(60, l, -.10, 0, .04); K.plant(65 + 2 * d, l, -.10, 0, .04); K.step(65 + 2 * d, 71 + 2 * d, l, -.10, 0, .10, 10, .04)
K.chain(12, tail, (6, 4, 2, 0, 0, 0)); K.chain(30, tail, (16, 9, 3, -3, -6, -6)); K.chain(50, tail, (15, 9, 3, -2, -5, -5)); K.chain(61, tail, (-7, -5, -2, 0, 2, 2)); K.chain(72, tail, 0)
for f, a in ((14, 0), (22, .4), (30, .6), (50, .6), (60, .2), (68, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 78, K, hit=HIT)
M0 = W[34]['head'][0] @ (V(0, -2.10, 1.98) - m.bones['head'][0]) + W[34]['head'][1]
print('mouth while he calls', np.round(M0, 2))


def wave(i):
    a, go = 28 + 4 * i, 15
    k = lambda f: float(np.clip((f - a) / go, 0, 1.15))
    return dict(bone=f'fx_call{i}', start=a, peak=a + 4, hold=a + go - 5, end=a + go + 3, loc=lambda f: tuple(M0 + (V(0, -6.6, 1.5) - M0) * k(f) - CALL), scale=lambda f: .38 + 1.25 * k(f))


mo.clip('attack', 78, K, hit=HIT, fx=[wave(i) for i in range(4)] + [dict(bone='fx_dust0', start=59, peak=65, hold=66, end=75, loc=foot(W, 'fing.L', 61)), dict(bone='fx_dust1', start=59, peak=65, hold=66, end=75, loc=foot(W, 'fing.R', 61))])

# defend: he turns the haunch with its bars to the enemy, and a bar is hard to aim at
K = K0()
S = (-58, 0, .10, .02)
for f, (yw, x, y, _), z, r_ in ((14, S, -.10, -3), (28, S, -.11, -3), (32, (-60, 0, .22, 0), -.15, 4), (41, S, -.09, -4), (52, S, -.10, -3), (68, (0, 0, 0, 0), 0, 0)):
    K.body(f, x, y, z, 0, r_, yw)
for a, b, l in ((3, 9, 'FR'), (5, 11, 'L'), (7, 13, 'FL'), (9, 15, 'R')):
    K.wheel(a, b, l, (0, 0, 0, 0), S, .14); K.turned(52 + a - 3, l, *S[:3], wide=S[3]); K.wheel(52 + a - 3, 52 + b, l, S, (0, 0, 0, 0), .14)
for f in (14, 52):
    K.at(f, neck=(18, 0, 14), neck2=(8, 0, 14), head=(4, 0, 22)); K.chain(f, tail, (3, 2, 0, 0, 0, 0), (12, 10, 8, 6, 4, 2))
K.at(32, neck=(22, 0, 8), neck2=(12, 0, 10), head=(12, 0, 16), jaw=(4, 0, 0)); K.at(40, neck=(18, 0, 14), head=(4, 0, 22), jaw=(0, 0, 0)); K.at(68, neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0)); K.chain(68, tail, 0, 0)
for f, a in ((8, 0), (14, .3), (30, .3), (32, 1), (39, .3), (52, .3), (62, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 72, K, guard=(14, 51))
mo.clip('defend', 72, K, guard=(14, 51), fx=[dict(bone='fx_dust0', start=12, peak=17, hold=18, end=27, loc=foot(W, 'toe.R', 15)), dict(bone='fx_dust1', start=31, peak=36, hold=37, end=46, loc=foot(W, 'toe.L', 33)), dict(bone='fx_dust2', start=31, peak=36, hold=37, end=46, loc=foot(W, 'fing.R', 33))])

# summon: he drinks, lifts the head, listens to one side and the other, and answers with one low call
K, SL = K0(), 64
K.body(0, 0, -.02, -.10, 8); K.body(12, 0, -.02, -.10, 8); K.body(26, 0, 0, .03, -4); K.body(40, 0, 0, .0, -2); K.body(56)
K.at(0, neck=(34, 0, 0), neck2=(16, 0, 0), head=(22, 0, 0), jaw=(4, 0, 0)); K.at(6, jaw=(0, 0, 0)); K.at(12, neck=(34, 0, 0), neck2=(16, 0, 0), head=(22, 0, 0)); K.at(25, neck=(-10, 0, 0), neck2=(-4, 0, 8), head=(4, 0, 18)); K.at(32, neck2=(-4, 0, -8), head=(4, 0, -18)); K.at(39, neck=(2, 0, 0), neck2=(2, 0, 0), head=(8, 0, 0), jaw=(0, 0, 0)); K.at(43, jaw=(20, 0, 0), head=(4, 0, 0)); K.at(50, jaw=(16, 0, 0), head=(4, 0, 0)); K.at(59, neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (6, 4, 2, 0, 0, 0)); K.chain(26, tail, (-4, -3, 0, 2, 4, 4), 0); K.chain(40, tail, (4, 3, 0, 0, 0, 0)); K.chain(56, tail, 0)
for f, a in ((0, .5), (12, .5), (18, 0), (42, .5), (52, .5), (58, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
M1 = W[45]['head'][0] @ (V(0, -2.10, 1.98) - m.bones['head'][0]) + W[45]['head'][1]
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_call0', start=42, peak=46, hold=50, end=57, loc=lambda f: tuple(M1 + V(0, -.10, 0) * (f - 42) - CALL), scale=lambda f: .35 + .06 * (f - 42)),
        dict(bone='fx_call1', start=46, peak=50, hold=53, end=60, loc=lambda f: tuple(M1 + V(0, -.10, 0) * (f - 46) - CALL), scale=lambda f: .35 + .06 * (f - 46))])

if __name__ == '__main__':
    dino.finish(m, clip='attack', frame=36, yaw=48, pitch=4, zoom=1.2)

"""Nymphaedra, Lotus Warden: a white water lily (Nymphaea alba). She has no feet: her stalk stands in a floating pad, round, slit to the middle, violet and ribbed below.
Her head is the flower: rows of pointed petals that grow narrower towards the middle and turn into yellow stamens; one more pad is her shield, a closed bud her spear."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nymphaedra', 'Nymphaedra, Lotus Warden', deck='Garden', role='small', attribute='WATER', type='Plant', level=3, atk=1000, defense=2100, accent='#8fe9ff',
            range='melee', reach=3.2, lore='The pond has had no owner since the monastery drowned, yet every spring its lilies are counted. Those who come to take one hear the water close behind them.')
P0, P1, P2 = '#a81e5c', '#f7a6c6', '#fff4f8'
VIO, VIO2 = '#5a2450', '#a8487a'
m.bone('root', (0, 0, 0), (0, 0, .15))
m.bone('pad', (0, 0, .12), (0, 0, .30), 'root')
m.bone('hips', (0, 0, .34), (0, 0, .60), 'root')
m.bone('chest', (0, 0, .72), (0, 0, 1.00), 'hips')
m.bone('neck', (0, 0, 1.18), (0, 0, 1.30), 'chest')
m.bone('head', (0, 0, 1.30), (0, 0, 1.66), 'neck')
m.bone('arm1.L', (.18, 0, 1.10), (.42, .03, .90), 'chest')
m.bone('arm2.L', (.42, .03, .90), (.60, -.06, .70), 'arm1.L')
m.bone('hand.L', (.60, -.06, .70), (.68, -.08, .68), 'arm2.L')
m.mirror_bones()
A = Actor(m, legs=())


# ---- pads
def pad_outline(R, slit=.10):
    def f(a):
        b = pi - np.abs(a)                                                  # 0 in the slit, which lies behind the stalk
        w = smoothstep(b, slit * .35, slit * 2.2)
        return R * (.10 + .90 * w) * (1 + .015 * np.sin(np.abs(a) * 9))
    return f


def padart(R, n=19):
    """Upper side waxed green with pale forking veins and a bronze rim, under side violet with thick ribs."""
    def fn(t):
        r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
        q = r / R
        up = t.soft(t.y, .05)
        t.paint(t.ramp(q, [(0, G3), (.12, G2), (.45, G1), (.80, '#2a7a32'), (1, '#4d8f38')]))
        u = a * n / (2 * pi)
        d1 = np.abs(((u + .5) % 1) - .5) * 2 * pi / n * r
        fork = smoothstep(q, .42, .92) * .25                                # every vein forks half way out
        d2 = np.abs(np.abs(((u + .5) % 1) - .5) - fork) * 2 * pi / n * r
        w = .010 * np.clip(1.25 - q, .25, 1) * (R / .5) ** .5
        v = np.maximum(t.soft(w - d1, .002) * (q < .45), t.soft(w * .8 - d2, .002) * (q >= .42))
        d = np.minimum(np.where(q < .45, d1, 9), np.where(q >= .42, d2, 9))
        t.shade(.38, np.exp(-(d / (.030 * R / .5)) ** 2) * up, G0).light(.14, smoothstep(d, .02, .06) * up * smoothstep(q, .1, .4), '#dff59a')
        t.paint(PALE2, v * up * .85).raise_(.004, v)
        t.paint(t.ramp(q, [(0, '#c86a94'), (.5, VIO2), (1, VIO)]), (1 - up))
        t.paint('#e59abb', (1 - up) * np.maximum(v, t.soft(w * 1.5 - d, .003))).raise_(.012, (1 - up) * t.soft(w * 1.6 - d, .008))
        t.paint('#8c4a5c', t.soft(q - .955, .012) * .9)
        s, k = t.spots(.13, .012, 8, on=(t.x, t.z, t.z * 0), vary=.8)
        drop = s * up * (q > .2) * (q < .9) * (k > .45)
        t.paint('#dffaff', drop * .75).raise_(.006, drop)                   # drops of water stand on the wax
    return fn


def pad(R, at, nrm, tip, bone, cup=.35, seg=64, thick=.03, wave=None):
    """A round pad about `at`; tip: the way its midrib points."""
    n, d = unit(nrm), unit(tip)
    o = pad_outline(R)
    ly = Lay([A_(*at), A_(*at) + d * R], n, cup=cup, wave=wave, W=R * 2)
    g = disc(o, ly, n, 7, seg, thick)
    m.add(g.brush(padart(R)), bone)
    return g


pad(.74, (0, 0, .13), UP, (0, -1, 0), 'pad', cup=.20, thick=.045, wave=(.010, .7))

# ---- the body: a stalk with a waist, green sepals as a coat
parts = [tube([(0, 0, .12), (0, 0, .24), (0, 0, .44), (0, 0, .62), (0, 0, .80), (0, 0, 1.00), (0, 0, 1.12), (0, 0, 1.22), (0, 0, 1.32)], [.16, .105, .120, .155, .115, (.180, .145), (.150, .125), .072, .09], 20, 5)]
for q in (1, -1):
    parts += [tube([(q * .09, 0, 1.08), (q * .18, 0, 1.10), (q * .30, .02, 1.01), (q * .42, .03, .90), (q * .51, -.02, .80), (q * .60, -.06, .70)], [.075, .090, .064, .054, .066, .046], 14, 4)]


def bodyart(t):
    a = np.arctan2(t.wx, -t.wy)
    t.paint(t.ramp(t.wz, [(.1, VIO), (.45, K0), (.9, K1), (1.3, K2)])).shade(.6, smoothstep(t.hollow, .3, .95), VOID)
    r, rim, n, rib = leafscales(t, a * 14 / (2 * pi), t.wz / .115)
    on = smoothstep(-np.abs(t.wx), -.26, -.20) * smoothstep(t.wz, .30, .42)
    t.shade(.7, rim * on, VOID).light(.22, smoothstep(r, .55, .95) * on, '#d8f08a').raise_(.007, r * on)


m.add(fuse(parts, voxel=.018, smooth=5, tris=5000).paint('#ffffff').use('cloth').surface('smooth').brush(bodyart), bones=['pad', 'hips', 'chest', 'neck', 'head', 'arm1.L', 'arm2.L', 'hand.L', 'arm1.R', 'arm2.R', 'hand.R'], power=5)
HS = .070
hands(m, (.60, -.06, .70), (.95, -.3, 0), HS, back=(.3, .95, 0), cols=(K0, K1, K2), cuff=TRIM)
OFF = {n: (unit((q * .95, -.3, 0)) * 1.32 - unit((q * .3, .95, 0)) * .42) * HS for q, n in ((1, 'L'), (-1, 'R'))}

LILY = petalart(.5, .2, (P0, P1, P2, P2), streak='#f3a5c4', lines=7, amount=.45, base=.12, under='#ffeaf1')
SEP = leafart(.5, .25, 'parallel', (G0, G1, G2), under='#ffe3ec', pairs=4, vw=.007, rim=None, mid=.012)
PCOL = ('#7a1444', '#d84a86', '#f7a6c6', '#fff4f8')
# the skirt: long keen petals with a gold line, over them five of green
for ring_, (n_, W_, L_, r1, cols) in enumerate(((8, .37, .66, .50, PCOL), (6, .33, .46, .40, (K0, K1, K2, K3)))):
    for i in range(n_):
        a_ = 2 * pi * (i + .5 * ring_) / n_
        r_ = A_(math.sin(a_), -math.cos(a_), 0)
        o = r_ * .11 + UP * (.76 + .04 * ring_)
        b_ = m.bone(f'sk{ring_}_{i}', o, o + r_ * .2 - UP * .1, 'hips')
        A.hinge[b_] = (tuple(np.cross(r_, UP)), -38, 'sk', 6)
        m.add(armour([o, o + r_ * .13 - UP * .02, o + r_ * (r1 - .22) - UP * L_ * .50, o + r_ * (r1 - .10) - UP * L_], r_ + UP * .4, W_, cup=-2.2, thick=.020, cols=cols, wide=.012, ribs=3, n=10, k=9), b_)
# breast, shoulders and forearms: petals as plate
m.add(armour([(0, -.10, 1.18), (0, -.185, 1.08), (0, -.185, .92), (0, -.135, .74)], (0, -1, .1), .36, cup=-3., thick=.03, cols=PCOL, wide=.014), 'chest')
gem(m, (0, -.225, 1.05), (0, -1, .15), .052, 'chest')
for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    for k, (dz, L, W_, cols) in enumerate(((0, 1., .40, PCOL), (.055, .80, .32, PCOL))):
        m.add(armour([s_(.08, .02, 1.15 + dz), s_(.24, .02, 1.24 + dz), s_(.24 + .20 * L, .03, 1.19 + dz), s_(.24 + .40 * L, .05, 1.10 + dz * 2)], s_(.35, 0, 1), W_, cup=-2.6, thick=.022, cols=cols, wide=.013, n=11, k=9), 'arm1' + n)
    m.add(armour([s_(.60, -.10, .74), s_(.53, -.08, .84), s_(.46, .00, .95), s_(.40, .10, 1.08)], s_(.5, -.6, .4), .19, cup=-5, thick=.018, wide=.010, n=9, k=7), 'arm2' + n)

# ---- the head: a closed helm of petals, a slit of light, the open lily behind it like a crown
HC = A_(0, -.03, 1.46)
FX = unit(A_(0, -.55, 1))
face_ = lathe([(0, -.20), (.07, -.175), (.118, -.10), (.134, .0), (.122, .10), (.080, .19), (0, .235)], 28, 4, 180).scale(1, 1.12, 1).move(*HC)
EX, EZ, EW, EH = .056, 1.462, .092, .030


def faceart(t):
    f = smoothstep(-(t.wy - HC[1]), -.02, .05)
    t.paint(t.ramp(t.wz, [(1.26, PCOL[1]), (1.46, PCOL[2]), (1.66, PCOL[3])]))
    s = np.abs(t.wx) - .012 - .30 * np.maximum(t.wz - 1.50, 0)               # two petals meet over the brow
    t.shade(.6, t.soft(.010 - np.abs(s), .004) * f * (t.wz > 1.49), PCOL[0])
    V = [(-.125, 1.515), (-.05, 1.480), (0, 1.462), (.05, 1.480), (.125, 1.515), (.125, 1.450), (.05, 1.428), (0, 1.408), (-.05, 1.428), (-.125, 1.450)]
    r_, v = t.shape(V, soft=.003, res=3, grow=.011) * f, t.shape(V, soft=.003, res=3) * f
    t.paint(TRIM, r_).raise_(.007, r_).paint(VOID, v).raise_(-.012, v)
    lo_ = t.shape([(-.11, 1.41), (0, 1.375), (.11, 1.41), (.075, 1.30), (0, 1.24), (-.075, 1.30)], soft=.004, res=3) * f
    t.paint(t.ramp(t.wz, [(1.25, K0), (1.40, K2)]), lo_).raise_(.008, lo_)
    t.shade(.5, smoothstep(t.hollow, .35, 1), PCOL[0])


m.add(face_.paint('#ffffff').use('cloth').surface('smooth').brush(faceart), 'head')
eyes(m, Skin(face_), EX, EZ, EW, EH, slant=16, lift=.006, col='#8fe9ff')
m.add(blade([HC + A_(0, -.135, .10), HC + A_(0, -.10, .24), HC + A_(0, .04, .40), HC + A_(0, .26, .56)], .050, .030, up=(0, -1, .6), art=RIND, prof=(.7, 1., .8, 0)), 'head')
LB = lambda b: bladeart(b, PCOL, TRIM, wide=.010)
SCN = HC + A_(0, .09, .02)
NX = unit(A_(0, -1, .40)); ex, ey = A_(1, 0, 0), np.cross(NX, (1, 0, 0)); ey = ey if ey[2] > 0 else -ey
for ring_, (n_, L_, W_, tl) in enumerate(((11, .52, .090, -.10), (10, .37, .076, .14))):
    for i in range(n_):
        a_ = 2 * pi * (i + .5 * ring_) / n_
        d = ex * sin(a_) + ey * cos(a_)
        if d[2] < -.45:
            continue
        l_ = L_ * (1 + .22 * cos(a_))
        o = SCN + d * .10
        P = [o, o + d * l_ * .35 + NX * tl * .2, o + d * l_ * .75 + NX * tl * .55, o + d * l_ + NX * tl * .8]
        b_ = m.bone(f'pet{ring_}_{i}', o, P[1], 'head')
        A.hinge[b_] = (tuple(np.cross(d, NX)), 62 if ring_ else 74, 'pet', 6)
        m.add(blade(P, W_, .022, up=tuple(NX), art=LB, prof=(.55, 1., .82, 0), res=4, sides=8), b_)

# ---- shield on the left forearm, spear in the right hand
fw, fe = A_(.60, -.06, .70), A_(.42, .03, .90)
fd = unit(fw - fe)
SN = unit(np.cross(A_(0, 1, 0), fd)) * 1
SN = SN if SN[0] > 0 else -SN
SC = fe + (fw - fe) * .75 + SN * .09
m.bone('shield', SC, SC + SN * .15, 'arm2.L')
pad(.46, SC, SN, -fd + A_(0, -.0, 0), 'shield', cup=-.55, seg=52, thick=.03)
m.add(tube([SC - SN * .09, SC - SN * .01], [.030, .045], 10, 3).paint(G1).use('skin'), 'shield')
bloom(m, A, SC + SN * .015, SN, 7, 28, .19, .10, LILY, 'sh', 'shield', 'lotus', cup=5, bend=22, r0=.03, shut=52, lag=10, dn=7, dk=5)
m.add(ball((.036, .036, .03), 12, 8).aim(SC + SN * .04, SN).paint('#ffc22a').use('cloth').surface('smooth'), 'shield')
W0 = A_(-.60, -.06, .70) + OFF['R']
m.bone('spear', W0, W0 + UP * .4, 'hand.R')


def spearart(t):
    z = t.wz - W0[2]
    t.paint(t.ramp(z, [(-.6, VIO2), (-.1, G1), (.9, G2)]))
    s, _ = t.spots(.05, .009, 3)
    t.paint(VIO2, s * (z < .3) * .8).light(.25, smoothstep(t.n[:, 1] * -.6 - t.n[:, 0] * .4, .4, .9))
    for k in (-.07, .07):
        t.paint(PALE2, t.band(z, k, .02, .003))


m.add(tube([W0 - UP * .62, W0, W0 + UP * .5, W0 + UP * 1.02], [.020, .026, .024, .030], 12, 5).paint('#ffffff').surface('smooth').brush(spearart), 'spear')
TB = W0 + UP * 1.0


def budart(t):
    z = (t.wz - TB[2]) / .40
    a = np.arctan2(t.wx - TB[0], -(t.wy - TB[1]))
    t.paint(t.ramp(z, [(0, P0), (.4, P1), (1, P2)]))
    s = np.abs(((a * 5 / (2 * pi) + z * .8) % 1) - .5) * 2
    t.shade(.45, smoothstep(s, .84, 1), P0).raise_(.006, 1 - smoothstep(s, .7, 1))
    g_ = t.soft((.62 - z - .42 * np.abs(((a * 4 / (2 * pi)) % 1) - .5) * 2 * 1.2) * .3, .004)
    t.paint(t.ramp(z, [(0, G0), (.3, G1), (.6, G2)]), g_).raise_(.008, g_)


m.add(lathe([(.028, 0), (.075, .05), (.088, .12), (.065, .24), (.022, .37), (0, .42)], 24, 4, 180).move(*TB).paint('#ffffff').use('bone').surface('smooth').brush(budart), 'spear')

# ---- effects: rings on the water, a wave, drops
fxbone(m, 'fx_w0', (0, 0, .03)); m.add(fxring(1.05, .16, '#dffaff', '#5fd0ea', .75).move(0, 0, .03), 'fx_w0')
fxbone(m, 'fx_w1', (0, 0, .035)); m.add(fxring(1.35, .10, '#dffaff', '#5fd0ea', .6).move(0, 0, .035), 'fx_w1')
HITP = A_(0, -2.6, .85)
fxbone(m, 'fx_hit', HITP); m.add(fxring(.70, .13, '#dffaff', '#5fd0ea', .8).rot(90, 0, 0).move(*HITP), 'fx_hit')
DROP = []
for i in range(10):
    b = fxbone(m, f'fx_drop{i}', HITP)
    a = 2 * pi * i / 10
    m.add(ball(.045 + .02 * (i % 3), 10, 7).move(*HITP).paint('#c8f6ff').use('glow:#8fe9ff'), b)
    DROP.append((b, A_(cos(a), .3 * sin(2 * a), .7 * sin(a) + .5)))
PET = petals_fx(m, 'pet', HITP, 8, .20, .09, LILY, 'lotus')
PADS = []
for i in range(6):                                                          # small pads that surface round her for the guard
    a = 2 * pi * (i + .5) / 6
    p = A_(sin(a), -cos(a), 0) * 1.02 + UP * .02
    b = fxbone(m, f'fx_pad{i}', p)
    R_ = .24 + .04 * (i % 2)
    ly = Lay([p, p + A_(sin(a), -cos(a), 0) * R_], UP, cup=.6)
    m.add(disc(pad_outline(R_), ly, UP, 4, 28, .02).brush(padart(R_, 11)), b)
    PADS.append(b)


def spear(R, tip, palm=(-1, 0, -.1)):
    return {'hand.R': tuple(R), 'tip.R': tuple(unit(tip)), 'palm.R': palm}


A.grip = {'R': ((0, 0, 1), tuple(unit((-.3, .95, 0)))), 'L': ((0, 0, 1), tuple(unit((.3, .95, 0))))}
A.ready = {'@root': (0, 0, .05), '@hips': (0, 0, 0), 'hips': (6, 0, -16), 'chest': (4, 0, -12), 'neck': (0, 0, 10), 'head': (-4, 0, 14), 'hand.L': (.46, -.44, .92), 'pole.L': (1, .3, -.5), 'pole.R': (-.9, .6, -.3)} | spear((-.46, -.22, .84), (-.10, -.16, 1))
A.play('idle', 96, {24: {'@root': (0, 0, .075), 'root': (1.5, 1, 0)}, 48: {'@root': (0, 0, .06), 'hips': (1, 0, -8), 'chest': (-2, 0, -6), 'head': (-2, 2, 6), 'hand.L': (.47, -.44, .95), '%pet': (-.06, 0, 0)}, 72: {'@root': (0, 0, .035), 'root': (-1.5, -1, 0)}}, loop=True, blink=(30, 76), step=4)
HIT = 26
back = {'@root': (0, .30, .10), 'root': (-9, 0, 0), 'hips': (-6, 0, -36), 'chest': (-8, 0, -26), 'neck': (0, 0, 24), 'head': (6, 0, 34), 'hand.L': (.44, -.46, 1.04), '%pet': (.55, 0, 0)} | spear((-.40, .28, 1.02), (.12, -1, .06), (-1, -.1, 0))
stab = {'@root': (0, -1.15, .10), 'root': (10, 0, 0), 'hips': (14, 0, 28), 'chest': (14, 0, 26), 'neck': (0, 0, -22), 'head': (-14, 0, -30), 'hand.L': (.58, .10, .86), '%pet': (-.10, 0, 0)} | spear((-.12, -.66, .98), (.04, -1, -.03), (-1, 0, 0))
K = {}
show(K, 'fx_w0', (10, .3, (0, .3, 0)), (17, 1.0, (0, .1, 0)), (24, 1.1, (0, -.7, 0)), (30, .02, (0, -1.1, 0)))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.35), (HIT + 17, .02))
for i, (b, d) in enumerate(DROP):
    show(K, b, (HIT, .3), (HIT + 6, 1.1, d * .55), (HIT + 13, 1.0, d * .85 - UP * .1), (HIT + 21, .02, d * 1.0 - UP * .75))
fly(K, PET, HIT + 1, HIT + 26, far=.9, fall=.7)
A.play('attack', 62, {11: back, 16: back, HIT - 1: stab, 36: stab, 50: {'@root': (0, -.25, .03), 'root': (-4, 0, 0)}}, hit=HIT, fxkeys=K)
g_ = {'@root': (0, .08, .02), 'hips': (6, 0, 0), 'chest': (10, 0, 10), 'head': (12, 0, -8), 'hand.L': (.02, -.50, .92), 'pole.L': (1, -.3, -.2), '%pet': (1, 0, 0), '%sh': (-.2, 0, 0)} | spear((-.42, -.16, .86), (.10, -.10, 1))
K = {}
show(K, 'fx_w0', (8, .4), (16, 1.0), (28, 1.12), (42, 1.0), (50, .02))
show(K, 'fx_w1', (12, .5), (24, 1.0), (36, .9), (46, 1.05), (54, .02))
for i, b in enumerate(PADS):
    show(K, b, (6 + i % 3, .1), (15 + i % 3, 1.15), (20 + i % 3, 1.05), (42 + i % 3, 1.05), (51 + i % 3, .02))
A.play('defend', 62, {12: g_, 20: g_ | {'@root': (0, .18, .0)}, 42: g_}, guard=(12, 43), fxkeys=K)
K = {}
show(K, 'fx_w0', (0, .4), (12, 1.0), (24, 1.25), (32, .02))
show(K, 'fx_w1', (18, .4), (30, 1.0), (40, 1.2), (46, .02))
for i, b in enumerate(PADS):
    show(K, b, (i % 3, .1), (11 + i % 3, 1.1), (36 + i % 3, 1.0), (46 + i % 3, .02))
fly(K, PET, 34, 62, at=A_(0, 0, 1.75) - HITP, far=.75, fall=.9)
A.ready |= {'*hips': (1, 1, 1)}
bud = {'*root': 1.0, '@root': (0, 0, -.02), '*hips': .34, 'root': (0, 0, -120), 'hips': (0, 0, 0), 'chest': (0, 0, 0), 'head': (4, 0, 0), 'hand.L': (.16, -.34, .95), '%pet': (1.12, 0, 0), '%sh': (1, 0, 0)} | spear((-.18, -.30, .95), (0, -.02, 1))
A.play('summon', 64, {0: bud, 8: bud | {'*hips': .42, 'root': (0, 0, -100)}, 26: bud | {'*hips': 1.05, 'root': (0, 0, 0), '@root': (0, 0, .07)}, 38: {'*root': 1., '@root': (0, 0, .09), 'hips': (-4, 0, 0), 'chest': (-8, 0, 0), 'head': (-10, 0, 0), 'hand.L': (.56, -.22, 1.12), '%pet': (-.12, 0, 0)} | spear((-.44, -.24, 1.12), (-.02, -.06, 1)), 50: {'*root': 1., 'chest': (-4, 0, 0), 'head': (-4, 0, 0)}, 64: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=28, pitch=-8, zoom=1.22, fov=38), ao_tint='#0c2a24', ao=.5)

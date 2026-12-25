"""Nymphaedra, Lotus Warden: a white water lily (Nymphaea alba). She has no feet: her stalk stands in a floating pad, round, slit to the middle, violet and ribbed below.
Her head is the flower: rows of pointed petals that grow narrower towards the middle and turn into yellow stamens; one more pad is her shield, a closed bud her spear."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nymphaedra', 'Nymphaedra, Lotus Warden', deck='Garden', role='small', attribute='WATER', type='Plant', level=3, atk=1000, defense=2100, accent='#8fe9ff',
            range='melee', reach=3.2, lore='The pond has had no owner since the monastery drowned, yet every spring its lilies are counted. Those who come to take one hear the water close behind them.')
P0, P1, P2 = '#e0609a', '#ffd9e6', '#ffffff'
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
    stemart((G0, G1, G2), .1, 1.2, .05)(t)
    chestleaf(t, 1.02, .66, .24, k=.6)
    sign(t, np.arctan2(t.wx, -t.wy), 1.20 - t.wz, .25, ((np.abs(t.wx) < .27) & (t.wz > .9)) * 1.)
    t.paint(VIO2, smoothstep(-t.wz, -.34, -.14) * .8)
    s, _ = t.spots(.055, .008, 3)
    t.paint(VIO2, s * smoothstep(-t.wz, -.60, -.3) * .7)


m.add(fuse(parts, voxel=.016, smooth=5, tris=7000).paint('#ffffff').surface('smooth').brush(bodyart), bones=['pad', 'hips', 'chest', 'neck', 'head', 'arm1.L', 'arm2.L', 'hand.L', 'arm1.R', 'arm2.R', 'hand.R'], power=5)
HS = .070
hands(m, (.60, -.06, .70), (.95, -.3, 0), HS, back=(.3, .95, 0))
OFF = {n: (unit((q * .95, -.3, 0)) * 1.32 - unit((q * .3, .95, 0)) * .42) * HS for q, n in ((1, 'L'), (-1, 'R'))}

LILY = petalart(.5, .2, (P0, P1, P2, P2), streak='#f3a5c4', lines=7, amount=.45, base=.12, under='#ffeaf1')
SEP = leafart(.5, .25, 'parallel', (G0, G1, G2), under='#ffe3ec', pairs=4, vw=.007, rim=None, mid=.012)
bloom(m, A, (0, 0, .70), (0, 0, 1), 7, -58, .46, .27, petalart(.46, .27, (P2, P2, P1, P0), streak='#f3a5c4', lines=7, amount=.4, base=.0, under='#ffd3e2'), 'skb', 'hips', 'lotus', cup=2.4, bend=26, r0=.10, shut=-30, lag=8, dn=9, dk=7)
bloom(m, A, (0, 0, .735), (0, 0, 1), 5, -50, .36, .24, SEP, 'ska', 'hips', 'lotus', cup=2.4, bend=20, r0=.095, shut=-34, lag=8, dn=9, dk=7, phase=.5, thick=.018)

# ---- the head: a green-white bud as a face, the flower open behind it, stamens on top
HC = A_(0, -.02, 1.46)
FX = unit(A_(0, .30, 1))                                                    # the flower looks up and lies back a little, so that it frames the face
face_ = lathe([(0, -.19), (.075, -.165), (.125, -.09), (.142, .0), (.125, .10), (.085, .18), (0, .215)], 28, 4, 180).move(*HC)
EX, EZ, EW, EH = .060, 1.455, .092, .036


def faceart(t):
    q = (t.wz - 1.27) / .40
    t.paint(t.ramp(q, [(0, G1), (.25, G2), (.5, '#e4efc0'), (1, '#fff6ee')]))
    a = np.arctan2(t.wx, -t.wy)
    # three petals closed over one another: the seams run from the crown to the brow
    s = np.abs(np.abs(a) - .10 - .9 * (1.67 - t.wz)) * .14
    t.shade(.5, t.soft(.006 - s, .003) * (t.wz > 1.49), P0)
    t.paint(P0, smoothstep(t.wz, 1.58, 1.68) * .5)
    m_ = t.shape([(-.13, 1.40), (0, 1.375), (.13, 1.40), (.09, 1.30), (0, 1.25), (-.09, 1.30)], soft=.004, res=4)
    t.paint(t.ramp(t.wz, [(1.26, G0), (1.40, G1)]), m_).raise_(.008, m_)
    t.paint(PALE2, t.line([(-.13, 1.40), (0, 1.375), (.13, 1.40)], .010))
    eyeseat(t, EX, EZ, EW, EH, 15)


m.add(face_.paint('#ffffff').use('bone').surface('smooth').brush(faceart), 'head')
eyes(m, Skin(face_), EX, EZ, EW, EH, slant=15, lift=.006)
B_ = HC + A_(0, .055, -.03)
bloom(m, A, B_, FX, 9, 6, .47, .20, LILY, 'pa', 'head', 'lotus', cup=2.6, bend=26, r0=.075, shut=66, lag=12, dn=10, dk=7, phase=.0)
bloom(m, A, B_ + FX * .02, FX, 9, 30, .40, .165, LILY, 'pb', 'head', 'lotus', cup=3, bend=26, r0=.07, shut=42, lag=10, dn=9, dk=7, phase=.5, skip=(4, 5))
g = None
for i in range(16):                                                         # the stamens: flat yellow ribbons in two rows behind the brow
    a = 2 * pi * i / 16
    r_ = .105 + .030 * (i % 2)
    x_ = unit(np.cross(FX, (1, 0, 0)))
    o = A_(1, 0, 0) * sin(a) * r_ + x_ * cos(a) * r_
    if o[1] < -.02:
        continue
    s_ = tube([B_ + o * .7 + FX * .08, B_ + o + FX * .19, B_ + o * .85 + FX * (.29 + .02 * (i % 2))], [.012, .017, .010], 8, 4)
    g = s_ if g is None else g + s_
m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(lambda t: t.paint(t.ramp((t.wz - 1.52) / .20, [(0, '#e8890c'), (.6, '#ffc22a'), (1, '#fff09a')]))), 'head')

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
A.ready = {'@root': (0, 0, .05), '@hips': (0, 0, 0), 'hips': (3, 0, -10), 'chest': (0, 0, -8), 'neck': (0, 0, 8), 'head': (2, 0, 10), 'hand.L': (.46, -.44, .92), 'pole.L': (1, .3, -.5), 'pole.R': (-.9, .6, -.3)} | spear((-.46, -.22, .84), (-.10, -.16, 1))
A.play('idle', 96, {24: {'@root': (0, 0, .075), 'root': (1.5, 1, 0)}, 48: {'@root': (0, 0, .06), 'hips': (1, 0, -8), 'chest': (-2, 0, -6), 'head': (-2, 2, 6), 'hand.L': (.47, -.44, .95), '%pa': (-.06, 0, 0), '%skb': (-.10, 0, 0)}, 72: {'@root': (0, 0, .035), 'root': (-1.5, -1, 0)}}, loop=True, blink=(30, 76), step=4)
HIT = 26
back = {'@root': (0, .30, .10), 'root': (-9, 0, 0), 'hips': (-6, 0, -36), 'chest': (-8, 0, -26), 'neck': (0, 0, 24), 'head': (6, 0, 34), 'hand.L': (.44, -.46, 1.04), '%pa': (.55, 0, 0), '%pb': (.5, 0, 0)} | spear((-.40, .28, 1.02), (.12, -1, .06), (-1, -.1, 0))
stab = {'@root': (0, -1.15, .10), 'root': (10, 0, 0), 'hips': (14, 0, 28), 'chest': (14, 0, 26), 'neck': (0, 0, -22), 'head': (-14, 0, -30), 'hand.L': (.58, .10, .86), '%pa': (-.10, 0, 0), '%pb': (-.1, 0, 0), '%ska': (.5, 0, 0), '%skb': (.5, 0, 0)} | spear((-.12, -.66, .98), (.04, -1, -.03), (-1, 0, 0))
K = {}
show(K, 'fx_w0', (10, .3, (0, .3, 0)), (17, 1.0, (0, .1, 0)), (24, 1.1, (0, -.7, 0)), (30, .02, (0, -1.1, 0)))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.35), (HIT + 17, .02))
for i, (b, d) in enumerate(DROP):
    show(K, b, (HIT, .3), (HIT + 6, 1.1, d * .55), (HIT + 13, 1.0, d * .85 - UP * .1), (HIT + 21, .02, d * 1.0 - UP * .75))
fly(K, PET, HIT + 1, HIT + 26, far=.9, fall=.7)
A.play('attack', 62, {11: back, 16: back, HIT - 1: stab, 36: stab, 50: {'@root': (0, -.25, .03), 'root': (-4, 0, 0)}}, hit=HIT, fxkeys=K)
g_ = {'@root': (0, .08, .02), 'hips': (6, 0, 0), 'chest': (10, 0, 10), 'head': (12, 0, -8), 'hand.L': (.02, -.50, .92), 'pole.L': (1, -.3, -.2), '%pa': (1, 0, 0), '%pb': (1, 0, 0), '%skb': (-.4, 0, 0), '%ska': (-.4, 0, 0), '%sh': (-.2, 0, 0)} | spear((-.42, -.16, .86), (.10, -.10, 1))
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
bud = {'*root': 1.0, '@root': (0, 0, -.02), '*hips': .34, 'root': (0, 0, -120), 'hips': (0, 0, 0), 'chest': (0, 0, 0), 'head': (4, 0, 0), 'hand.L': (.16, -.34, .95), '%pa': (1.12, 0, 0), '%pb': (1.1, 0, 0), '%skb': (1.6, 0, 0), '%ska': (1.6, 0, 0), '%sh': (1, 0, 0)} | spear((-.18, -.30, .95), (0, -.02, 1))
A.play('summon', 64, {0: bud, 8: bud | {'*hips': .42, 'root': (0, 0, -100)}, 26: bud | {'*hips': 1.05, 'root': (0, 0, 0), '@root': (0, 0, .07)}, 38: {'*root': 1., '@root': (0, 0, .09), 'hips': (-4, 0, 0), 'chest': (-8, 0, 0), 'head': (-10, 0, 0), 'hand.L': (.56, -.22, 1.12), '%pa': (-.12, 0, 0), '%pb': (-.1, 0, 0), '%skb': (-.15, 0, 0)} | spear((-.44, -.24, 1.12), (-.02, -.06, 1)), 50: {'*root': 1., 'chest': (-4, 0, 0), 'head': (-4, 0, 0)}, 64: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=48, yaw=26, pitch=8, zoom=1.15), ao_tint='#3a4a4a', ao=.4)

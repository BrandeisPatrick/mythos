"""Girasolde, Watcher of the Long Day: a sunflower (Helianthus annuus). The head is the flower: a disc of small florets in the two families of spirals the real
one has, a double ring of golden rays, green pointed bracts behind. Heart-shaped leaves with toothed rims are her sleeves and her coat."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('girasolde', 'Girasolde, Watcher of the Long Day', deck='Garden', role='medium', attribute='LIGHT', type='Plant', level=5, atk=2200, defense=1700, accent='#ffc42e',
            range='ranged', reach=6.0, lore='She has stood at the edge of the field since the first morning and never once looked away from the sun. In the evening she turns round and looks for whoever put it out.')
Y0, Y1, Y2 = '#c9620a', '#ffb514', '#ffe25a'
HZ = 2.08                                                                  # the middle of the flower
A = rig(m, hip=1.08, waist=1.22, chest=1.50, neck=1.70, head=1.86, top=2.3, sh=.24, armz=1.59, elbow=(.50, .03, 1.31), hand=(.68, -.06, 1.05), fist=(.76, -.09, .92), leg=.15, knee=.60, ankle=.11, foot=.2)
FD = unit(A_(0, -1, .98))                                                  # the way the flower looks: at the sun, and at the camera
FC = A_(0, -.12, HZ)

# ---- the body: one strong stem
parts = [tube([(0, 0, .98), (0, 0, 1.12), (0, -.01, 1.30), (0, -.015, 1.50), (0, .0, 1.64), (0, .02, 1.78), (0, .03, 1.94), (0, -.04, HZ)], [(.13, .12), (.150, .135), (.140, .125), (.205, .165), (.165, .135), .085, .080, .10], 20, 5)]
for q in (1, -1):
    parts += [tube([(q * .12, 0, 1.58), (q * .25, 0, 1.60), (q * .38, .02, 1.45), (q * .50, .03, 1.31), (q * .60, -.02, 1.17), (q * .68, -.06, 1.05)], [.085, .100, .074, .066, .062, .054], 12, 4)]
    parts += [tube([(q * .12, 0, 1.10), (q * .155, -.01, .86), (q * .15, -.02, .61), (q * .16, .012, .38), (q * .15, 0, .12)], [.120, .105, .090, .078, .060], 12, 4)]
    parts += rootfoot(q, .15, 0, .11, .25, .062, toes=(-22, 12, 50))


def bodyart(t):
    stemart((G0, G1, G2), .0, 1.5, .05)(t)
    ax = np.abs(t.wx)
    neck = np.hypot(t.wx, t.wy - .01)
    trunk = (ax < .34) & (t.wz > 1.38)
    slope = 1.70 - t.wz                                                    # from the throat down over chest, back and shoulders
    sign(t, np.arctan2(t.wx, -t.wy), slope, .25, trunk * 1., wide=.46)
    t.paint('#7a4e2a', smoothstep(-t.wz, -.17, -.03) * .75)                # roots
    for z in (.86, .61, .24, 1.30):
        t.shade(.45, t.band(t.wz, z - .022, .024, .008), G0).paint(G3, t.band(t.wz, z, .022, .003) * .8).raise_(.012, t.band(t.wz, z, .05, .015))


budhands(m, (.68, -.06, 1.05), (.5, -.2, -.85), .115)
body = fuse(parts, voxel=.018, smooth=5, tris=8000).paint('#ffffff').surface('smooth')
m.add(body.brush(bodyart), bones=CORE, power=5)

# ---- the disc
R = .30
z_ = FD
x_ = unit(np.cross(UP, FD)) * -1
y_ = np.cross(z_, x_)
prof = [(0, .055), (.08, .060), (.16, .070), (.23, .066), (R - .02, .036), (R + .01, -.01), (R - .02, -.05), (.20, -.10), (.09, -.16), (0, -.18)]
dome = lathe(prof[::-1], 48, 3, 180)


def discart(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    back = t.soft(-.02 - t.z, .004)
    # florets on Vogel's spiral: the nearest of the points r = c sqrt(n), a = n * 137.5 degrees
    c = R / math.sqrt(420)
    n0 = (r / c) ** 2
    best, idn, bd = np.full(len(r), 9., np.float32), np.zeros(len(r)), 0
    base = np.floor(n0)
    for k in range(-46, 47):
        n = np.maximum(base + k, 0)
        pr, pa = c * np.sqrt(n + .5), n * 2.399963
        d = np.sqrt(np.maximum(r * r + pr * pr - 2 * r * pr * np.cos(a - pa), 0))
        on = d < best
        best, idn = np.where(on, d, best), np.where(on, n, idn)
    q = r / R
    t.paint(t.ramp(q, [(0, '#5d7a1e'), (.22, '#6b4a14'), (.45, '#3a1c0c'), (.70, '#53270b'), (.84, '#b8650c'), (1, '#ffb921')]))
    dome_ = 1 - smoothstep(best / c, .35, .95)
    t.shade(.65, 1 - dome_, '#230d08').light(.42, smoothstep(dome_, .75, 1) * (.35 + .65 * smoothstep(q, .1, .9)), '#ffd978').raise_(.011, dome_ * (1 - back))
    eyeseat(t, .105, HZ + .07, .135, .052, 14, '#1c0b08', on=1 - back)
    t.paint(t.ramp(r, [(0, G2), (.16, G1), (.30, G2)]), back)
    v = np.abs((a / (2 * pi) * 13) % 1 - .5)
    t.shade(.4, smoothstep(v, .3, .5) * back, G0)


m.bone('face', FC, FC + FD * .2, 'head')
g = dome.copy().aim(FC, FD, UP).paint('#ffffff').use('skin').surface('smooth')
sk = Skin(g)
m.add(g.brush(discart), 'face')
eyes(m, sk, .105, HZ + .07, .135, .052, bone='face', slant=14)

# ---- the rays: two rings; the bracts behind them
ray = petalart(.40, .18, (Y0, Y1, Y2), streak='#e07a08', lines=7, amount=.55, eye='#a63c08', base=.16, under='#e8a21a')
bloom(m, A, FC - FD * .012, FD, 13, 6, .33, .165, ray, 'pa', 'face', 'ray', dn=8, dk=5, cup=1.6, bend=-14, r0=R - .035, shut=118, lag=16)
bloom(m, A, FC - FD * .035, FD, 11, -26, .46, .205, ray, 'pb', 'face', 'ray', dn=8, dk=5, cup=1.4, bend=-34, r0=R - .045, shut=142, lag=16, phase=.5)
br = leafart(.30, .16, 'parallel', (G0, G1, G3), pairs=2, rim=None, vw=.01, mid=.014)
bloom(m, A, FC - FD * .085, FD, 9, -16, .30, .19, br, 'pc', 'face', 'blade', cup=2, bend=-26, r0=.17, shut=112, lag=10, dn=8, phase=.25, thick=.016)

# ---- the leaves: a coat of four hearts, a sleeve on each arm
def heartleaf(L, W, path, nrm, bones, cup=.8, wave=(.012, .26), seg=44, rings=6, fold=.12):
    o = heart(L, W)
    g = disc(o, path, nrm, rings, seg, .016, cup, wave, fold)
    edge = lambda x, z: o(np.arctan2(x, z)) - np.hypot(x, z)
    m.add(g.brush(leafart(L, W, 'pinnate', pairs=5, slope=.8, edge=edge, speck=.5, vw=.015, mid=.034)), bones=bones, power=3)


COAT = []
for i, (an, L, W) in enumerate(((62, .52, .34), (-50, .60, .38), (-118, .56, .36), (128, .46, .30))):
    r_ = A_(sin(math.radians(an)), -cos(math.radians(an)), 0)
    p = A_(0, 0, 1.20) + r_ * .14
    P = [p, p + r_ * .12 + UP * .01, p + r_ * .24 - UP * L * .42, p + r_ * .30 - UP * L * .86]
    c = m.chain(f'coat{i}_', [P[0], (np.array(P[1]) + P[2]) / 2, P[3]], 'hips')
    COAT.append(c)
    heartleaf(L, W, P, UP * .5 + r_, c)
# the one great leaf: a cape from the left shoulder down the back
P = [A_(.05, .20, 1.66), A_(.12, .31, 1.42), A_(.18, .41, 1.02), A_(.16, .52, .40)]
CP = m.chain('cape', [P[0], (P[1] + P[2]) / 2, P[3]], 'chest')
heartleaf(1.40, 1.05, P, (.18, .95, .2), CP, cup=-.75, wave=(.03, .5), fold=0, seg=52)
A.follow(CP, .5, 3, 2.5, 'x')
for q, n, L in ((1, '.L', .40), (-1, '.R', .52)):                           # a leaf wrapped round each forearm, its tip to the elbow
    p = A_(q * .665, -.065, 1.08)
    d = unit(A_(.50, .03, 1.31) * [q, 1, 1] - p)
    o_ = unit(np.cross(d, (0, 1, 0))) * q
    o_ = o_ if o_[0] * q > 0 else -o_
    heartleaf(L, .30, [p + o_ * .07, p + d * L * .4 + o_ * .10, p + d * L * .9 + o_ * .15], o_, ['arm2' + n], cup=-4.5, wave=None, fold=0, seg=36, rings=4)

# ---- effects: seeds of light on the spiral, a warm ring, petals
SEED = []
AIM = A_(0, -6.2, 1.35)
for i in range(9):
    a = i * 2.39996
    o = FC + FD * .1 + (x_ * cos(a) + y_ * sin(a)) * (.07 + .022 * i)
    d = unit(AIM - o)
    b = fxbone(m, f'fx_seed{i}', o, d)
    m.add(tube([o - d * .10, o, o + d * .09, o + d * .16], [(.012, .010), (.045, .03), (.034, .024), 0], 10, 4).paint('#ffd45a').use('glow:#ffb52a'), b)
    tr = tube([o - d * .95, o - d * .4, o - d * .05], [0, .018, .034], 8, 3).paint('#ffcf4a').use('fx')
    tr.col[:, 3] = .55 * smoothstep((tr.v - o) @ d, -.95, -.05)
    m.add(tr, b)
    SEED.append((b, o, d))
fxbone(m, 'fx_sun', FC + FD * .15, FD)
m.add(fxring(.80, .16, '#fff0b0', '#ffb52a', .8).aim(FC + FD * .15, FD, UP), 'fx_sun')
fxbone(m, 'fx_hit', AIM)
m.add(fxring(.75, .14, '#fff0b0', '#ffb52a', .8).aim(AIM, (0, 1, .35), UP), 'fx_hit')
GOLD = petals_fx(m, 'gold', AIM, 10, .22, .10, petalart(.22, .10, (Y0, Y1, Y2), lines=5), 'ray')
RING = leafring_fx(m, 6, .8, .5, .24)

# ---- moves
A.grip = {}
R0_ = {'@hips': (0, .02, -.055), 'hips': (2, 0, -10), 'chest': (4, 0, -6), 'neck': (0, 0, 6), 'head': (-3, 0, 8),
       'hand.L': (.50, -.34, 1.17), 'hand.R': (-.56, -.20, 1.10), 'pole.L': (.8, .6, -.3), 'pole.R': (-.8, .6, -.3),
       'foot.L': (.25, -.17, .11), 'foot.R': (-.27, .16, .11), 'sole.L': (0, 0, 14), 'sole.R': (0, 0, -30), 'knee.L': (.4, -1, 0), 'knee.R': (-.6, -1, 0)}
A.ready = R0_
for i, c in enumerate(COAT):
    A.follow(c, .45, 2.5, 2.5, 'x', phase=i)
A.play('idle', 96, {48: {'@hips': (.012, .02, -.072), 'chest': (1, 0, -4), 'head': (-7, 3, 2), 'hand.L': (.52, -.34, 1.20), 'hand.R': (-.58, -.21, 1.13), '%pa': (-.05, 0, 0), '%pb': (.04, 0, 0)}}, loop=True, blink=(30, 74), step=4)

HIT = 34
gather = {'@hips': (0, .14, -.13), 'hips': (-8, 0, -14), 'chest': (-14, 0, -8), 'head': (-14, 0, 14), 'hand.L': (.56, .10, 1.66), 'hand.R': (-.58, .16, 1.60), 'pole.L': (.9, .5, -.6), 'pole.R': (-.9, .5, -.6), '%pa': (.62, 0, 0), '%pb': (.58, 0, 0), '%pc': (.3, 0, 0)}
burst = {'@hips': (0, -.16, -.13), 'hips': (10, 0, 4), 'chest': (12, 0, 2), 'head': (12, 0, -4), 'hand.L': (.62, -.16, 1.20), 'hand.R': (-.64, -.12, 1.16), '%pa': (-.10, 0, 0), '%pb': (-.06, 0, 0)}
K = {}
show(K, 'fx_sun', (12, .35, (0, .22, .12), (-28, 0, 6)), (22, .8, (0, .22, .12), (-28, 0, 6)), (27, .45, (0, 0, .05), (-8, 0, 0)), (31, .05, (0, 0, 0), (0, 0, 0)))
for i, (b, o, d) in enumerate(SEED):
    f0 = 23 + i // 2
    D_ = np.linalg.norm(AIM - o)
    show(K, b, (f0, .3), (f0 + 3, .9), (f0 + 5, 1.1, d * .5), (f0 + 11 - (i % 2), 1.2, d * (D_ - .15)), (f0 + 13 - (i % 2), .02, d * D_))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.1), (HIT + 13, 1.35), (HIT + 17, .02))
fly(K, GOLD, HIT, HIT + 26, far=1.0, fall=.7)
A.play('attack', 72, {14: gather, 21: gather, 26: burst, 42: burst | {'@hips': (0, -.12, -.10)}, 58: {'%pa': (.05, 0, 0)}}, hit=HIT, fxkeys=K)

shut = {'@hips': (0, .10, -.20), 'hips': (6, 0, 0), 'chest': (16, 0, 0), 'neck': (6, 0, 0), 'head': (20, 0, 0), 'hand.L': (.13, -.36, 1.46), 'hand.R': (-.13, -.38, 1.36), 'pole.L': (1, -.1, -.6), 'pole.R': (-1, -.1, -.6), '%pa': (.86, 0, 0), '%pb': (.80, 0, 0), '%pc': (.55, 0, 0)}
K = {}
ring_up(K, RING, 5, 15, 52, 1.25)
A.play('defend', 62, {12: shut, 20: shut | {'@hips': (0, .16, -.22)}, 42: shut, 52: {'%pa': (-.06, 0, 0)}}, guard=(12, 43), fxkeys=K)

K = {}
ring_up(K, RING, 0, 10, 40, 1.35, 40)
fly(K, GOLD, 30, 60, at=FC + FD * .2 - AIM, far=.9, fall=.9, size=.9)
bud = {'*root': .5, 'root': (0, 0, -110), '@hips': (0, 0, -.30), 'chest': (22, 0, 0), 'head': (30, 0, 0), 'hand.L': (.10, -.26, 1.30), 'hand.R': (-.10, -.28, 1.22), 'pole.L': (1, 0, -.6), 'pole.R': (-1, 0, -.6), '%pa': (1, 0, 0), '%pb': (.95, 0, 0), '%pc': (.9, 0, 0)}
A.play('summon', 64, {0: bud, 7: bud | {'*root': .56}, 24: bud | {'*root': 1.0, 'root': (0, 0, -12), '@hips': (0, 0, -.08), 'chest': (6, 0, 0), 'head': (12, 0, 0), '%pa': (.9, 0, 0), '%pb': (.8, 0, 0), '%pc': (.3, 0, 0)},
                      36: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, -.02), 'chest': (-12, 0, 0), 'head': (-16, 0, 0), 'hand.L': (.68, -.02, 1.62), 'hand.R': (-.68, -.02, 1.62), '%pa': (-.12, 0, 0), '%pb': (-.08, 0, 0)},
                      46: {'*root': 1.0, 'chest': (-8, 0, 0), 'head': (-12, 0, 0), 'hand.L': (.66, -.06, 1.52), 'hand.R': (-.66, -.06, 1.52)}, 64: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=48, yaw=24, pitch=14, zoom=1.08), ao_tint='#1d4a2a', ao=.45)

"""Girasolde, Watcher of the Long Day: a sunflower (Helianthus annuus). The stem has coiled up like a cobra, and the flower is
her hood: a disc of small florets in the two families of spirals the real one has, a double ring of golden rays, green pointed bracts behind. She spits seeds."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('girasolde', 'Girasolde, Watcher of the Long Day', deck='Garden', role='medium', attribute='LIGHT', type='Plant', level=5, atk=2200, defense=1700, accent='#ffc42e',
            range='ranged', reach=6.0, lore='She has stood at the edge of the field since the first morning and never once looked away from the sun. In the evening she turns round and looks for whoever put it out.')
Y0, Y1, Y2 = '#c9620a', '#ffb514', '#ffe25a'
HZ = 2.08                                                                  # the middle of the flower
HZ = 2.10
FD = unit(A_(0, -1, .98))                                                  # the way the flower looks: at the sun, and at the camera
FC = A_(0, -.16, HZ)

# ---- the body: one stem, wound on the ground, then rising in an S
def coil():
    P = []
    for k in np.linspace(0, 1, 15):                                         # a turn and a half, from the root tip inwards and up
        w = math.radians(-150 + 560 * k)
        R = .80 - .34 * k
        P.append((R * math.sin(w), .10 + R * math.cos(w), .13 + .19 * k + .10 * k ** 3))
    return P


CO = coil()
RI = [(.10, .42, .62), (-.03, .30, .94), (0, .06, 1.22), (0, -.04, 1.50), (0, .10, 1.80), (0, .04, 2.04), (0, -.10, HZ)]
PATH = np.array(CO + RI)
RAD = [.035, .075, .105, .125, .140, .150, .155, .160, .160, .160, .160, .160, .158, .156, .152] + [.150, .148, .140, .125, .098, .088, .10]
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .10, .12), (0, .10, .40), 'root')
SP = m.chain('sp', [(.14, .42, .56), (-.03, .30, .94), (0, .06, 1.22), (0, -.04, 1.50), (0, .10, 1.80), (0, .02, 2.06)], 'hips')
m.bone('head', (0, .02, 2.06), (0, -.20, 2.20), SP[-1])
A = Actor(m, arms=(), legs=())
stem = tube(PATH, RAD, 22, 6)
LS = Lay(PATH, (0, 0, 1)).L


def bodyart(t):
    q = t.z / LS
    a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(q, [(0, '#6e4a2c'), (.05, '#7a6a34'), (.12, G0), (.45, G1), (.85, G2), (1, '#7cc04a')]))
    k = np.abs(((a * 11 / (2 * pi)) % 1) - .5) * 2                          # the ribs of the stem
    t.shade(.30, smoothstep(k, .6, 1), G0).light(.12, 1 - smoothstep(k, 0, .4), '#e6f59a').raise_(.005, 1 - smoothstep(k, .3, 1))
    s, kk = t.spots(.13, .020, 3, on=None, vary=.95)                        # wine-red flecks, as on a real stem
    t.shade(.55, s * smoothstep(-q, -.95, -.6), '#6a1c30')
    # the pale throat of a cobra: scars of old leaves, one above the other
    fr = smoothstep(-t.n[:, 1], .30, .55) * smoothstep(t.wz, .95, 1.10) * smoothstep(-t.wz, -1.72, -1.60) * (t.wy < .16)
    z = np.abs((t.wz / .115) % 1 - .5) * 2
    t.paint(t.ramp(z, [(0, PALE), (.7, '#d9e8a6'), (1, G2)]), fr * .95).raise_(.010, (1 - smoothstep(z, .5, 1)) * fr)
    sign(t, np.arctan2(t.wx, -(t.wy - .07)), 1.93 - t.wz, .26, ((t.wz > 1.5) & (t.wz < 1.95)) * 1., wide=.62)
    t.shade(.5, smoothstep(t.hollow, .25, .9), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f2ffb8')


m.add(stem.paint('#ffffff').surface('smooth').brush(bodyart), bones=['hips'] + SP + ['head'], power=6)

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

# ---- the leaves: two broad ones as arms, two small ones at the foot of the stem
def heartleaf(L, W, path, nrm, bones, cup=.8, wave=(.012, .26), seg=44, rings=6, fold=.12):
    o = heart(L, W)
    g = disc(o, path, nrm, rings, seg, .016, cup, wave, fold)
    edge = lambda x, z: o(np.arctan2(x, z)) - np.hypot(x, z)
    m.add(g.brush(leafart(L, W, 'pinnate', pairs=5, slope=.8, edge=edge, speck=.5, vw=.015, mid=.034)), bones=bones, power=3)


for q, n in ((1, 'L'), (-1, 'R')):
    p = A_(q * .10, .02, 1.36)
    P = [p, p + A_(q * .28, .04, .16), p + A_(q * .66, -.02, .12), p + A_(q * 1.00, -.12, -.20)]
    c = [m.bone(f'arm{n}1', P[0], P[1], SP[2]), m.bone(f'arm{n}2', P[1], P[2], f'arm{n}1'), m.bone(f'arm{n}3', P[2], P[3], f'arm{n}2')]
    m.add(tube([p - A_(q * .08, 0, 0), P[1] * .5 + p * .5 + UP * .02, P[1]], [.045, .034, .030], 10, 4).paint('#ffffff').surface('smooth').brush(stemart((G0, G1, G2), 1.2, 1.6)), c[0])
    heartleaf(.84, .74, [P[1] - A_(q * .04, 0, .01), P[2], P[3]], UP + A_(0, -.55, 0), c[1:], cup=-.7, wave=(.018, .4), fold=0, seg=48)
    A.follow(c[1:], .4, 2.5, 3, 'y', phase=q)
for i, (w, L) in enumerate(((150, .62), (-95, .54))):
    r_ = A_(sin(math.radians(w)), -cos(math.radians(w)), 0)
    p = A_(0, .10, .30) + r_ * .52
    b = m.bone(f'low{i}', p, p + r_ * .3, 'hips')
    heartleaf(L, L * .72, [p, p + r_ * .22 + UP * .16, p + r_ * .46 + UP * .12, p + r_ * L * .95 - UP * .10], UP, [b], cup=-.5, wave=None, fold=0, seg=40, rings=5)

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
RING = leafring_fx(m, 7, 1.75, .62, .28)

# ---- moves: a snake's; she sways, rears back, strikes
def lift(a, b=0., n=0.):
    """Both leaf arms: a up, b forward, n the outer part bent."""
    return {'armL1': (0, -a, -b), 'armR1': (0, a, b), 'armL2': (0, -n, 0), 'armR2': (0, n, 0)}


A.ready = {'sp1': (0, 0, 0), 'sp2': (0, 0, 0), 'sp3': (0, 0, -4), 'sp4': (0, 0, -3), 'sp5': (0, 0, 2), 'head': (0, 0, 8)} | lift(0)
A.play('idle', 104, {26: {'sp2': (0, 3, 0), 'sp3': (0, 3, -2), 'sp4': (0, -3, 0), 'head': (-2, -3, 6)} | lift(4), 52: {'sp2': (2, 0, 0), 'sp4': (-3, 0, -2), 'head': (2, 0, 0), '%pa': (-.05, 0, 0), '%pb': (.05, 0, 0)} | lift(7, 2), 78: {'sp2': (0, -3, 0), 'sp3': (0, -3, -4), 'sp4': (0, 3, -4), 'head': (-2, 3, 4)} | lift(3)}, loop=True, blink=(34, 82), step=4)
HIT = 34
rear = {'sp1': (-8, 0, 0), 'sp2': (-14, 0, 0), 'sp3': (-14, 0, -4), 'sp4': (-6, 0, 0), 'sp5': (14, 0, 0), 'head': (22, 0, 4), '%pa': (.50, 0, 0), '%pb': (.42, 0, 0), '%pc': (.2, 0, 0)} | lift(34, 10, 10)
strike = {'sp1': (16, 0, 0), 'sp2': (22, 0, 0), 'sp3': (16, 0, 0), 'sp4': (4, 0, 0), 'sp5': (-10, 0, 0), 'head': (-14, 0, 0), '%pa': (-.12, 0, 0), '%pb': (-.08, 0, 0)} | lift(14, -34, -8)
K = {}
show(K, 'fx_sun', (12, .3, (0, .34, .02), (-14, 0, 0)), (21, .75, (0, .36, .02), (-14, 0, 0)), (27, .4, (0, -.1, 0)), (31, .05, (0, -.3, -.1)))
OFF = A_(0, -.55, -.22)                                                     # where the flower is when she spits
for i, (b, o, d) in enumerate(SEED):
    f0 = 24 + i // 2
    D_ = np.linalg.norm(AIM - o)
    show(K, b, (f0, .3, OFF), (f0 + 3, .9, OFF + d * .3), (f0 + 9 - (i % 2), 1.2, d * (D_ - .15)), (f0 + 11 - (i % 2), .02, d * D_))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.1), (HIT + 13, 1.35), (HIT + 17, .02))
fly(K, GOLD, HIT, HIT + 26, far=1.0, fall=.7)
A.play('attack', 72, {14: rear, 20: rear, 26: strike, 40: strike | {'head': (-8, 0, 0)}, 58: {'%pa': (.05, 0, 0)} | lift(-4)}, hit=HIT, fxkeys=K)
shut = {'sp1': (6, 0, 0), 'sp2': (16, 0, 0), 'sp3': (22, 0, 0), 'sp4': (16, 0, 0), 'sp5': (10, 0, 0), 'head': (8, 0, 0), '%pa': (.86, 0, 0), '%pb': (.86, 0, 0), '%pc': (.55, 0, 0)} | lift(10, -62, -6)
K = {}
ring_up(K, RING, 5, 15, 52, 1.2)
A.play('defend', 62, {12: shut, 20: shut | {'sp1': (2, 0, 0)}, 42: shut, 52: {'%pa': (-.06, 0, 0)}}, guard=(12, 43), fxkeys=K)
K = {}
ring_up(K, RING, 0, 10, 42, 1.25, 40)
fly(K, GOLD, 32, 62, at=FC + FD * .2 - AIM, far=.9, fall=.9, size=.9)
bud = {'*root': .46, 'root': (0, 0, -150), 'sp1': (20, 0, 0), 'sp2': (34, 0, 0), 'sp3': (40, 0, 0), 'sp4': (30, 0, 0), 'sp5': (14, 0, 0), 'head': (10, 0, 0), '%pa': (1, 0, 0), '%pb': (1, 0, 0), '%pc': (.8, 0, 0)} | lift(16, -66, -6)
A.play('summon', 66, {0: bud, 8: bud | {'*root': .52, 'root': (0, 0, -120)}, 27: {'*root': 1.03, 'root': (0, 0, 0), 'sp2': (8, 0, 0), 'sp3': (10, 0, 0), 'sp4': (6, 0, 0), '%pa': (.92, 0, 0), '%pb': (.90, 0, 0), '%pc': (.4, 0, 0)} | lift(6, -40),
                      39: {'*root': 1., 'root': (0, 0, 0), 'sp2': (-8, 0, 0), 'sp3': (-10, 0, 0), 'sp4': (-4, 0, 0), 'head': (4, 0, 0), '%pa': (-.12, 0, 0), '%pb': (-.10, 0, 0)} | lift(30, 6, 8), 50: {'*root': 1., 'sp2': (-6, 0, 0), 'sp3': (-6, 0, 0)} | lift(24, 4, 6), 66: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=26, yaw=24, pitch=10, zoom=1.2), ao_tint='#1d4a2a', ao=.45)

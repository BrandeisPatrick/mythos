"""Hrimgard, Father of Glaciers: a frost giant. Real proportions of a heavy man, seen from below: small helmet, vast shoulders, and on them the one great form of the deck,
a glacier that has grown out of his back. Beard of ice, breastplate whose whole face is one interlace with light in its grooves, a kilt of fur, and a whole tree trunk bound in iron.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Folk('hrimgard', 'Hrimgard, Father of Glaciers', H=3.25, build=dict(mix=1.18, wide=1.40, legs=.93, jaw=1.0, heads=8.0, arm=1.14), deck='Norse', attribute='WATER', type='Giant', role='ace', accent='#8fdcff',
         level=8, atk=3100, defense=2400, range='melee', reach=4.8,
         lore='He sat down once, to think. That was before the valleys. When he had finished the thought and stood up again, the maps of the North had to be drawn anew, and nobody has dared to ask him what it was.')
m.budget, m.aim = 70000, 52000
U, P, HC = m.U, m.P, m.HC
m.hands(left=200, right=200)
yT = P['chest'][1]
zcm = lambda z: float(m.M(A(0, 0, z / 100))[2])
SK = ('#3c5a72', '#6d90a8', '#a9c6d6')                                    # sleeves and hose: heavy ice-blue wool


def wool(t):
    t.paint(t.ramp(t.wz, [(0, IR0), (.6, '#22394c'), (1.4, SK[0]), (2.6, SK[1])])).shade(.45, t.hollow, NIGHT)
    t.light(.22, smoothstep(t.n[:, 2], .3, .9), ICE4)


m.shell(lambda c: lo(c.headless, 141 - c.z, (1.0 - c.fo) * 24, c.z - 9.5), .020, mat='cloth', brush=wool, relax=6, share=.40)
m.shell(lambda c: hi(c.hand, lo((c.fo - .88) * 24, c.arm)), .016, mat='skin', brush=lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, LE0), (1, LE1)])), t.shade(.5, t.hollow, NIGHT)), relax=1, share=.40)


# ---- the breastplate: one form, one great interlace
def cuirass(t):
    z = t.wz
    a = np.arctan2(t.wx, -(t.wy - yT))
    s = a * .40
    iron(t, z, zcm(98), zcm(134), (IR0, IR1, IR3), .86, .12)
    z0, half = zcm(114.5), .235
    k = plait(t, s, z - z0, half - .035, 3, count=(10 / 3, 2 * pi * .40), w=.046)
    on = t.soft(half - np.abs(z - z0))
    lay(t, k, (PALE1, PALE), IR0, on, .020)
    t.paint(LIGHT, k.line * on * .85).paint(LIGHT1, k.line ** 2 * on * .5)      # light in the grooves
    band_(t, z, z0, half - .013, .026, PALE, .014)
    t.shade(.4, t.hollow, NIGHT)


m.shell(lambda c: lo(c.z - 99.5, 134.0 - c.z - .09 * np.maximum(c.ax - 8, 0) ** 1.4, c.trunk + .5), .085, mat='metal', brush=cuirass, dens=1.35, relax=14, share=.7)
S = Skin(Geo(m.V, m.F[(m.C.arm[m.F] < 0).all(1)]), far=1.5)


def limb_iron(up, lo_, top, R_, w0, half, n):
    d = unit(P[up] - P[lo_]); s1 = unit(np.cross(d, FRONT)); s2 = np.cross(d, s1)

    def fn(t):
        p = np.stack([np.abs(t.wx), t.wy, t.wz], 1) - P[lo_]
        v = p @ d; a = np.arctan2(p @ s1, p @ s2)
        iron(t, v, 0, top, (IR0, IR1, IR3), .85)
        belt(t, a * R_, v - w0, half, 3, count=(n, 2 * pi * R_), line=.026, deep=.016)
        t.shade(.5, t.hollow, NIGHT)
    return fn


m.shell(lambda c: lo((c.fo - .22) * 24, (1.0 - c.fo) * 24, c.arm), .085, mat='metal', brush=limb_iron('elbow', 'wrist', .42, .175, .22, .105, 3), dens=1.2, relax=4, share=.7, lift=lambda c: .05 * smoothstep(c.fo, .6, .2))
m.shell(lambda c: lo((c.sh - .02) * 37 + 2.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.96 - c.sh) * 37, c.leg), .075, mat='metal', brush=limb_iron('knee', 'ankle', .72, .19, .42, .095, 3), dens=1.0, relax=5, share=.6)
boots(m, lambda t: (iron(t, t.wz, 0, .30, (IR0, IR1, IR3), .7), band_(t, t.wz, .215, .006, .026), t.shade(.5, t.hollow, NIGHT)), 1.12)

# ---------------------------------------------------------------- the kilt of fur: a skirt that is painted as a coat, its hem in sculpted locks
n0 = len(m.parts)
m.skirt(100, 1.72, .60, pleats=7, deep=.05, off=.09, col=(ICE1, ICE2), trim=None, nb=12, seg=84, thick=.05)
KL = m.parts[n0]
z0_, z1_ = float(KL.v[:, 2].min()), float(KL.v[:, 2].max())


def kilt(t):
    q = (t.wz - z0_) / (z1_ - z0_)
    r = np.arctan2(t.wx, -(t.wy - P['hips'][1])) * .62
    t.paint(t.ramp(q, [(0, ICE0), (.35, ICE1), (.8, ICE2), (1, ICE1)]))
    coat(t, r, t.wz, .20, 2.4, .9)
    t.shade(.65, t.hollow, NIGHT)


m.mark(n0, kilt)
KL.grain = 16
kd = KDTree(len(KL.v))
for i, v in enumerate(KL.v):
    kd.insert(v, i)
kd.balance()


def hang(g):
    """The weights of the nearest places of the kilt."""
    J = np.array([kd.find(v)[1] for v in g.v])
    g.w = ('map', {b: np.broadcast_to(x, len(KL.v))[J] for b, x in KL.w[1].items()}, 0)
    return g


rnd = np.random.default_rng(8)
FK = fur('#2b3d4b', ICE2, ICE4, strands=3, sheen=.5)
FB = fur(BR0, BR2, '#e2bd8a', strands=3, sheen=.5)
for j, (q, n, l) in enumerate(((.20, 14, .58), (.60, 13, .56))):
    L = []
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        z = z0_ + q * (z1_ - z0_)
        d0 = A(sin(a), -cos(a), 0)
        near = KL.v[(np.abs(KL.v[:, 2] - z) < .09)]
        c = near[np.argmax(near @ d0 - np.abs(np.cross(near, d0)[:, 2]) * 3)]
        L.append(dict(p=c - d0 * .02, n=unit(d0 + UP * .1), d=unit(-UP + d0 * .22), l=l * rnd.uniform(.9, 1.1), w=.37, th=.085, lift=.12, curl=.16, side=rnd.uniform(-.06, .06)))
    m.add(dens(hang(locks(L).brush(FK)), .8))
an = np.linspace(0, 2 * pi, 28, endpoint=False)
bl = strap(S, [A(0, yT, zcm(100.5))] * 28, [A(sin(x), -cos(x), 0) for x in an], .235, .085, .060, True, 3)


def belt_(t):
    iron(t, t.n[:, 2], -1, 1); belt(t, t.z, t.x, .115, 3, count=(9, bl.long), line=.026, deep=.016)


m.add(dens(bl.use('metal').brush(belt_), 1.2), bones=['hips', 'spine'], power=3)
R = .205
p, n, _ = m.spot(0, 99.5)
m.add(dens(brooch(R).brush(sign(R)).aim(p + n * .215, unit(n * [1, 1, .4]), UP), 1.6), 'hips')

# ---------------------------------------------------------------- helm with two stems of ships, beard of ice
zH = HC[2]


def dome(t):
    x, y, z = t.wx, t.wy - HC[1], t.wz - zH
    iron(t, z, -.18, .26, (IR0, IR1, IR3), shoulder=.64, wide=.14)
    belt(t, np.arctan2(y, z) * .25, x, .058, 2, line=.016, area=smoothstep(z, .03, .07), deep=.013)
    belt(t, np.arctan2(x, -y) * .24, z - .050, .050, 2, line=.015, deep=.013, count=(10, 2 * pi * .24))


def face(t):
    x, z = t.wx, t.wz - zH
    iron(t, z, -.26, .08, (IR1, IR2, IR3))
    k = t.band(z, -.080 + .22 * np.abs(x), .018)
    t.paint(PALE, k).raise_(.007, k)


F = helm_(m, dome, face, slant=.34)
hn = spline(np.array([(.150, .0, .12), (.30, .02, .16), (.46, .0, .26), (.53, -.06, .46), (.48, -.12, .62), (.37, -.13, .63), (.34, -.11, .54)]), 6)
hs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(hn, axis=0), axis=1))])


def horn(t):
    s, a = t.z, np.arctan2(t.x, t.y)
    t.paint(t.ramp(s / hs[-1], [(0, IR1), (.3, ICE0), (.65, ICE2), (1, ICE4)]))
    belt(t, a * .075, s - .27, .070, 2, count=(2, 2 * pi * .075), line=.020, deep=.012)
    v = t.stripes(s, .13, .14) * smoothstep(s, .42, .5)
    t.shade(.5, v, NIGHT).raise_(-.007, v)


for q in (1, -1):
    g = tube(hn * [q, 1, 1], np.interp(hs / hs[-1], [0, .15, .7, 1], [.105, .092, .056, .026]), 14, 1, sharp=180).paint('#ffffff').use('bone').brush(horn)
    m.add(dens(g.move(*HC), 1.2), 'head')
B0 = [m.bone('beard1', HC + A(0, -.40, -.36) * U, HC + A(0, -.56, -1.05) * U, 'chest'), m.bone('beard2', HC + A(0, -.56, -1.05) * U, HC + A(0, -.62, -1.9) * U, 'beard1')]
m.soft.append(dict(bones=B0, w=.38, gain=.6, amp=1.2, phase=.4, most=18))


def icicle(t):
    i, q, u = strandwise(t)
    r = np.abs(np.sin(i * 12.9898) * 43758.5) % 1
    t.paint(t.ramp(np.clip(q + (r - .5) * .2, 0, 1), [(0, '#3f7ea6'), (.35, '#7fb8d6'), (.75, '#cfeaf6'), (1, '#f6fdff')]))
    e = smoothstep(np.abs(u), .25, .10)
    t.light(.6, e * smoothstep(q, .05, .3), '#ffffff').raise_(.010, e)
    t.shade(.5, smoothstep(np.abs(u), .72, 1.) * (1 - q), '#1f4f80')


for j, (n, l, dz, dy, w) in enumerate(((9, 1.75, -.32, -.33, .37), (7, 1.35, -.24, -.41, .36))):
    L = []
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2)
        o = HC + A(.42 * sin(x * 1.4), dy * cos(x * 1.2), dz + .14 * abs(x) ** 2) * U
        L.append(dict(p=o, n=unit(A(sin(x * 1.2), -cos(x), .15)), d=unit(A(.10 * x, -.34 - .05 * j, -1)), l=l * U * (1 - .42 * abs(x) ** 1.5) * (1.12 if i % 2 else .88), w=w * U, th=.085 * U, lift=.14, curl=.26, side=-.08 * x))
    g = locks(L, .40, 8, .50)
    d_ = HC[2] - g.v[:, 2]
    h = smoothstep(d_, .30 * U, .65 * U); k = smoothstep(d_, .6 * U, 1.3 * U)
    g.w = ('map', {'head': 1 - h, 'beard1': h * (1 - k), 'beard2': h * k}, 0)
    m.add(dens(g.use('gem').tile('crystal', plain=True).brush(icicle), .9))


# ---------------------------------------------------------------- the glacier: one mass of ice on each shoulder and one down the back
def ice_(t):
    q = t.y                                                              # own coordinate: 0 at the root .. 1 at the points
    d, rim, k = t.cells(.30, 3, on='w', jitter=.9, stretch=(1, 1, 1.8))
    t.paint(t.ramp(np.clip(q + (k - .5) * .22, 0, 1), [(0, '#24597f'), (.30, '#5d9dc2'), (.65, '#a9d7ea'), (1, '#f4fcff')]))
    e = smoothstep(rim, .10, .02)
    t.light(.75, e, '#ffffff').raise_(.010, e)
    t.paint(ICE4, smoothstep(t.n[:, 2], .55, .9) * smoothstep(q, .55, .2) * .9)      # snow lies on it
    t.shade(.5, t.hollow, '#1b3f78')


def blade(o, d, l, r, seed):
    g = shard(l, r, seed).aim(o, d, FRONT)
    return g


def glacier(blades, base, vox, tris):
    g = fuse([blade(*b) for b in blades] + base, vox, 1, tris, sharp=40)
    o = np.array([b[0] for b in blades]); e = np.array([b[0] + unit(b[1]) * b[2] for b in blades])
    q = np.zeros(len(g.v))
    for a, b in zip(o, e):
        x = np.clip(((g.v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        q = np.maximum(q, np.where(np.linalg.norm(g.v - (a + np.outer(x, b - a)), axis=1) < .24, x, 0))
    g.p0 = np.stack([g.v[:, 0], q, g.v[:, 2]], 1)
    return g.paint('#ffffff').use('gem').tile('crystal', plain=True).brush(ice_)


for q, n in ((1, '.L'), (-1, '.R')):
    c = P['shoulder'] * [q, 1, 1]
    B = [(c + A(q * .02, .10, .05), A(q * .62, .20, 1), .98, .20, 1), (c + A(q * .20, .02, -.02), A(q * 1.0, .02, .72), .82, .19, 2), (c + A(-q * .16, .12, .10), A(q * .22, .34, 1), .74, .17, 3), (c + A(q * .16, -.16, -.02), A(q * .80, -.45, .62), .52, .15, 4), (c + A(q * .20, .20, -.06), A(q * .85, .62, .42), .56, .15, 5)]
    m.add(dens(glacier(B, [ball((.34, .36, .25), 16, 10).move(*(c + A(q * .06, .02, .02)))], .036, 2600), 1.0), 'upper' + n, power=4)
bk = m.torso(np.array([pi]), 124, np.array([.10]))[0]
B = [(bk + A(0, .02, .05), A(0, .62, 1), 1.12, .24, 6), (bk + A(.24, .0, .02), A(.42, .66, .85), .80, .20, 7), (bk + A(-.24, .0, .02), A(-.42, .66, .85), .80, .20, 8), (bk + A(.10, .06, -.22), A(.20, 1, .35), .60, .18, 9), (bk + A(-.10, .06, -.22), A(-.20, 1, .35), .60, .18, 10), (bk + A(0, .06, -.44), A(0, 1, .05), .42, .16, 11)]
m.add(dens(glacier(B, [ball((.38, .20, .42), 16, 10).move(*(bk + A(0, .0, -.12)))], .038, 3200), .9), 'chest')
L = []
for i in range(17):                                                      # fur between ice and iron: one collar
    a = 2 * pi * i / 17
    a_ = ((a + pi) % (2 * pi)) - pi
    if abs(a_) < .42:
        continue
    o = A(sin(a) * .74 * 1.35 * U, P['neck'][1] - .74 * .85 * cos(a) * U, P['shoulder'][2] + (.30 - .12 * abs(sin(a))) * U)
    out = unit(A(sin(a) * 1.1, -cos(a), 0))
    L.append(dict(p=o, n=unit(out * .7 + UP), d=unit(out - UP * (.35 + .2 * abs(sin(a)))), l=.44, w=.27, th=.075, lift=.10, curl=.32))
m.add(dens(locks(L).brush(FB), .8), bones=['chest', 'neck'], power=3)

# ---------------------------------------------------------------- the tree
g_, ax, pn = m.grip[-1]
ax = unit(ax); side = unit(np.cross(ax, pn)); pn = np.cross(side, ax)
M3 = np.array([side, pn, ax])
place_ = lambda g: (setattr(g, 'v', g_ + g.v @ M3), g)[1]
LO, HI_ = -.95, 2.15
m.bone('tree', g_, g_ + ax * 1.2, 'hand.R')
zz = np.array([LO, LO + .05, -.3, .4, .95, 1.35, 1.8, HI_ - .06, HI_])
rr = np.array([.055, .072, .075, .085, .135, .190, .215, .205, .165])
trunk_ = tube([(.015 * sin(z * 3), .015 * cos(z * 2.3), z) for z in zz], rr, 22, 5, sharp=60)
trunk_.p0 = trunk_.v.copy()
stub = tube([(.10, 0, 1.22), (.24, .02, 1.36), (.33, .02, 1.40)], [.075, .055, .045], 10, 3, sharp=60); stub.p0 = stub.v.copy()
stub2 = tube([(-.08, .06, .82), (-.17, .10, .92)], [.050, .036], 10, 3, sharp=60); stub2.p0 = stub2.v.copy()


def tree(t):
    z, a = t.z, np.arctan2(t.x, t.y)
    r = np.interp(z, zz, rr)
    g = np.cos(a * 9 + 2.2 * np.sin(z * 2.6) + 1.3 * np.sin(z * 6.1 + a * 2))
    t.paint(t.ramp(np.clip(g * .5 + .5, 0, 1), [(0, OAK0), (.5, OAK1), (1, OAK2)])).raise_(.012, g)
    c = np.hypot(t.x, t.y)
    end = (z > HI_ - .02) & (c < .17)
    t.paint(OAK2, end * 1.); t.shade(.5, end * t.stripes(c, .045, .4), BR0)
    for z0, h, n in ((1.78, .135, 6), (1.08, .085, 5)):                   # two bands of iron
        on = t.soft(h - np.abs(z - z0)) * (c > .06)
        belt(t, a * np.interp(z0, zz, rr), z - z0, h, 3, count=(n * .8 if 0 else n, 2 * pi * float(np.interp(z0, zz, rr))), line=.026, deep=.018, area=(c > .06) * 1.)
    k = np.maximum(t.band(z, .0, .34), t.band(z, -.52, .34)) * 1.
    t.paint(LE1, k).shade(.6, t.stripes(z + a * .02, .055, .25) * k, LE0)
    P_ = Pad(t, a * .12, z, (np.abs(z - .66) < .2) * 1.)
    for x in (-.24, 0, .24):
        shine(t, mark(t, P_, 0 if x else 3, x, .64, .27, 0, .030), mark(t, P_, 0 if x else 3, x, .64, .27, 0, .066))
    t.shade(.5, t.hollow, BR0)


tk = trunk_ + stub + stub2
m.add(dens(place_(tk.paint('#ffffff').use('stone').surface('smooth').brush(tree)), 1.1), 'tree')

# ---------------------------------------------------------------- posture and moves
X = effects(m, hit=(0, -4.7, .5), ward=(0, -2.1, 1.7), R=1.7, big=1.5, ice=7, flakes=7, mouth=HC + A(0, -.5, -.2) * U, L=1.1)
ROW = []
for i in range(3):                                                       # a furrow of ice that runs from the blow to the rival
    p = A((-.16, .20, -.10)[i], -5.4 - .62 * i, 0)
    ROW.append(fx_bone(m, f'fx_row{i}', p)); m.add(shard(1.25 - .15 * i, .24, 20 + i, (0, -.32)).move(*p), ROW[-1])
LEFT = m.two(-1, -.52, -pn, (.7, .4, -.8))


def arms(p, at, along, palm=(.2, -.3, -1), pole=(-.9, .5, -.4)):
    m.hold(p, -1, at, along, palm, pole)
    m.place(p, 'arm.L', A(*at) - unit(along) * .52 + A(.08, 0, 0), (.8, .3, -.8))
    return p


Y = lambda k: k / U
READY = arms(m.fight(1, .10, .78, 16, 6), (-.52, -.66, 1.52), (-.72, -.18, .62), (.1, -1, -.2))
m.stance(READY)
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.play(n, 10, {0: READY}, {}, LEFT, **e)
else:
    BR = arms(m.fight(1, .07, .78, 18, 4), (-.53, -.66, 1.56), (-.71, -.16, .65), (.1, -1, -.2)); BR['head'] = (-3, 0, 12)
    K = m.blink({}, 40, 88)
    show(m, K, 'fx_breath0', (50, (.25, .10, .25), (0, 0, 0)), (56, (.8, .75, .8), (0, -.04, 0)), (64, (.9, .9, .9), (0, -.25, 0)), (72, (.2, .3, .2), (0, -.5, 0)))
    m.play('idle', 110, {0: READY, 55: BR}, K, LEFT, loop=True, step=3)

    ATT, HIT = 86, 42                                                    # slow and whole: he winds up behind the shoulder, takes one stride and lets the tree fall
    WIND = arms(m.fight(1, .30, .85, 40, -8, (0, Y(.20))), (-.62, .10, 2.35), (-.30, .72, .62), (-1, 0, 0), (-1, .1, .3))
    HIGH = arms(m.fight(1, .12, .90, 12, -10, (0, Y(-.70))), (-.22, -.95, 3.05), (0, .60, .80), (-1, 0, 0), (-1, .2, .2))
    m.place(HIGH, 'leg.L', (.30, -1.55, .55), (.25, -1, .2), quat((-14, 0, 0)))
    DOWN = arms(m.fight(1, .62, 1.10, 2, 24, (0, Y(-1.45))), (-.10, -2.50, 1.13), (0, -.91, -.41), (-1, 0, 0), (-.9, .3, .4))
    STAY = arms(m.fight(1, .58, 1.10, 2, 21, (0, Y(-1.45))), (-.10, -2.48, 1.16), (0, -.915, -.39), (-1, 0, 0), (-.9, .3, .4))
    LIFT = arms(m.fight(1, .28, .85, 12, 8, (0, Y(-.80))), (-.42, -1.45, 1.55), (-.50, -.65, .35), (-.4, -.8, 0))
    K = m.blink({}, 68)
    blow(m, K, HIT, stay=20)
    for i, n in enumerate(ROW):
        t = HIT + 3 + 3 * i
        show(m, K, n, (t, (.6, .6, .05)), (t + 4, (1.05, 1.1, 1.05)), (t + 7, 1.), (t + 20, 1.), (t + 27, (.7, .05, .7)))
    whirl(m, K, 8, 38, 1.2, (0, -.3, 0))
    m.play('attack', ATT, {15: WIND, 22: WIND, 33: HIGH, HIT: DOWN, 56: STAY, 71: LIFT}, K, LEFT, hit=HIT)

    DEF, GA, GB = 72, 17, 52
    GRD = arms(m.fight(-1, .45, .90, 24, 12, (0, Y(.12))), (-.58, -.98, 1.85), (-.95, .06, .25), (0, -1, -.2), (-1, .3, .1))
    KNK = arms(m.fight(-1, .55, .92, 24, 17, (0, Y(.38))), (-.58, -.80, 1.76), (-.95, .06, .25), (0, -1, -.2), (-1, .3, .1))
    K = m.blink({}, 33, shut=.3)
    guard_(m, K, GA, GB, 30)
    m.play('defend', DEF, {14: GRD, 28: GRD, 34: KNK, 42: GRD, GB: GRD}, K, LEFT, guard=(GA, GB))

    SUM = 84                                                             # a hill of ice: he kneels in it, bowed; the ice breaks, he stands up, higher and higher
    def kneel(k):
        p = m.fight(1, .95, .85, 10, 34 - 10 * k)
        p['head'] = (22, 0, 4)
        return arms(p, (-.30, -.95, .95 + .1 * k), (-.12, -.55, -.80) if 0 else (-.75, -.30, .30), (.1, -1, -.2))
    ROAR = arms(m.fight(1, .02, .90, 10, -8), (-.86, -.42, 1.75), (-.62, .10, .78), (.1, -1, -.2)); ROAR['head'] = (-16, 0, 4)
    K = {}
    for f_, v in ((0, .05), (22, .05), (32, 1.2), (56, 1.1), (SUM, 1)):
        K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
    for i, n in enumerate(X.ice):
        a = 2 * pi * (i + .5) / 7
        at = tuple(A(1.25 * sin(a), -1.25 * cos(a), 0) - m.bones[n][0])
        show(m, K, n, (0, 1.15, at), (20, 1.15, at), (32 + i % 3, (.9, .03, .9), at))
    whirl(m, K, 16, 58, 1.5)
    show(m, K, 'fx_ring', (24, .3), (36, 1.5), (42, 1.9), (45, .02))
    m.play('summon', SUM, {0: kneel(0), 20: kneel(0), 30: kneel(1), 52: ROAR, 66: ROAR, SUM: READY}, K, LEFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-2, zoom=1.12), ao_tint=NIGHT)

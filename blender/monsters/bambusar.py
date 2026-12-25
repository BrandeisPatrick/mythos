"""Bambusar, Lance of the Whispering Grove: a moso bamboo (Phyllostachys edulis). Every limb is a culm: hollow joints with the double line of the node and the white
bloom beneath it. The helmet is a culm cut on the slant, as they are set out at the new year; the husks of the young shoot are his armour; fans of narrow leaves his banner."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('bambusar', 'Bambusar, Lance of the Whispering Grove', deck='Garden', role='medium', attribute='WIND', type='Plant', level=6, atk=2400, defense=1700, accent='#d9e87a',
            range='melee', reach=4.0, lore='He grew a hand every night and listened to the wind every day. When the storm had broken all the old trees of the valley he was still bowing, and then he stood up.')
H0, H1, H2, H3 = '#5a3350', '#a8784e', '#e6cd96', '#f7ecc4'                 # the husk: violet root, straw, cream
A = rig(m, hip=1.14, waist=1.28, chest=1.62, neck=1.88, head=2.02, top=2.5, sh=.34, armz=1.76, elbow=(.62, .04, 1.44), hand=(.82, -.06, 1.12), fist=(.89, -.09, 1.0), leg=.17, knee=.64, ankle=.12, foot=.22)


def culm(path, r, nodes, res=9, sides=20, cap='flat', flare=1.13):
    """Joints of bamboo along a path; nodes: shares of the length where a node sits. Returns the part and its nodes in metres."""
    P = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = d[-1]
    z = set(np.linspace(0, L, 14))
    for n in nodes:
        z |= {n * L + o for o in (-.034, -.018, -.007, .0, .012, .024, .040) if 0 < n * L + o < L}
    z = np.array(sorted(z))
    rr = np.interp(z, np.linspace(0, L, len(np.atleast_1d(r))), r) if not np.isscalar(r) else np.full(len(z), r)
    k = np.ones(len(z))
    for n in nodes:
        e = z - n * L
        k *= 1 + (flare - 1) * np.exp(-(e / .016) ** 2) + .05 * np.exp(-((e - .024) / .012) ** 2)
    g = tube(np.stack([np.interp(z, d, P[:, i]) for i in range(3)], 1), rr * k, sides, 1, cap=cap, sharp=50)
    return g, [n * L for n in nodes]


def culmart(nodes, stripe=0., dark=0., cut=None, extra=None):
    def fn(t):
        a = np.arctan2(t.y, t.x)
        t.paint(G2)
        ns = [-9] + list(nodes) + [99]
        for lo_, hi_ in zip(ns[:-1], ns[1:]):                                # each joint runs from yellow green above its node to deep green
            on = (t.z >= lo_) & (t.z < hi_)
            q = (t.z - max(lo_, 0)) / max(min(hi_, t.z.max()) - max(lo_, 0), .05)
            t.paint(t.ramp(q, [(0, '#8cc54a'), (.25, G2), (.75, '#388f35'), (1, G1)]), on * 1.)
        f = np.abs((a * 22 / (2 * pi)) % 1 - .5) * 2
        t.shade(.14, smoothstep(f, .4, 1), G0)
        fl = t.noise(.05, 7, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 9))
        t.shade(.24, smoothstep(fl, .3, .9), G0)
        s = np.abs(np.angle(np.exp(1j * (a - .6))))                          # the pale groove above every branch
        t.paint('#d9dc6a', t.soft(.17 - s, .03) * .85).shade(.5, t.band(s, .19, .035, .01), G0).raise_(-.006, t.soft(.17 - s, .05))
        for n in nodes:
            e = t.z - n
            t.paint('#eef5df', smoothstep(e, -.085, -.018) * (e < -.004) * .85)          # the white bloom below the node
            t.paint('#5b3a2a', t.band(e, -.001, .013, .003)).paint('#c9d873', t.band(e, .024, .016, .004) * .8)
            t.shade(.4, t.band(e, .010, .009, .003), G0)
        t.shade(.5, smoothstep(t.hollow, .3, .95), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f4ffc0')
        if extra:
            extra(t)
    return fn


def put(path, r, nodes, bones, **k):
    ex = k.pop('extra', None)
    g, n = culm(path, r, nodes, **k)
    g = g.paint('#ffffff').use('bone').surface('smooth')
    m.add(g.brush(culmart(n, extra=ex)), **({'bone': bones} if isinstance(bones, str) else {'bones': bones, 'power': 8}))
    return g


# ---- the trunk: one great culm, two that brace it, the yoke of the shoulders
def breast(t):
    sign(t, np.arctan2(t.wx, -t.wy), 1.93 - t.wz, .34, (t.wz > 1.4) * 1.)


put([(0, 0, 1.04), (0, 0, 1.30), (0, 0, 1.62), (0, 0, 1.94)], [.165, .175, .235, .215], (.22, .52), ['hips', 'chest'], sides=28, extra=breast)
for q in (1, -1):
    put([(q * .15, .02, 1.22), (q * .20, .01, 1.50), (q * .27, .01, 1.80)], [.075, .095, .105], (.35, .72), 'chest' if 0 else ['hips', 'chest'], cap='round')
    n = '.L' if q > 0 else '.R'
    put([(q * .20, 0, 1.79), (q * .34, 0, 1.76), (q * .48, .02, 1.60), (q * .62, .04, 1.44)], [.105, .100, .088, .082], (.42,), 'arm1' + n, cap='round')
    put([(q * .62, .04, 1.44), (q * .72, -.01, 1.28), (q * .82, -.06, 1.12)], [.085, .100, .070], (.10, .62), 'arm2' + n, cap='round')
    put([(q * .15, 0, 1.16), (q * .17, -.01, .90), (q * .17, -.02, .64)], [.115, .118, .092], (.55,), 'leg1' + n, cap='round')
    put([(q * .17, -.02, .64), (q * .17, 0, .38), (q * .17, 0, .10)], [.094, .108, .070], (.10, .62), 'leg2' + n, cap='round')

    def rootart(t):
        s = np.abs((t.wz / .035) % 1 - .5) * 2
        t.paint(t.ramp(t.wz, [(0, '#8a6a3a'), (.08, '#cdb878'), (.18, '#9fbf56')])).shade(.4, smoothstep(s, .6, 1), BARK1).shade(.4, smoothstep(t.hollow, .3, 1), BARK0)
    m.add(fuse(rootfoot(q, .17, 0, .12, .28, .068, toes=(-24, 10, 46)), voxel=.018, smooth=4, tris=1000).paint('#ffffff').surface('smooth').brush(rootart), 'foot' + n)
HS_ = .088
hands(m, (.82, -.06, 1.12), (.95, -.3, 0), HS_, back=(.3, .95, 0), cuff=H2)               # palm to the front, thumb up

# ---- the head: a joint of bamboo cut on the slant
P = [(0, 0, 1.90), (0, -.01, 2.05), (0, -.02, 2.26), (0, -.02, 2.52)]
g, nd = culm(P, [.13, .165, .185, .180], (.24,), sides=36)
top0 = g.v[:, 2].max()


def cutplane(v):
    """Everything above a slanting plane is pressed onto it: low in front, high behind."""
    z = 2.44 + (v[:, 1] + .02) * 1.15
    v[:, 2] = np.where(v[:, 2] > 2.20, 2.20 + (v[:, 2] - 2.20) * (z - 2.20) / (top0 - 2.20), v[:, 2])
    return v


g.warp(cutplane)
EX, EZ, EW, EH = .080, 2.235, .122, .044


def headart(t):
    culmart(nd)(t)
    c = t.wz - (2.44 + (t.wy + .02) * 1.15)
    lid = t.soft(c + .004, .003) * t.soft(t.n[:, 2] - .3, .1)
    r = np.hypot(t.wx, t.wy + .02)
    t.paint(t.ramp(r, [(0, '#3a3320'), (.120, '#6a5a30'), (.128, '#f3ecc4'), (.17, '#fff9e0')]), lid)
    s, _ = t.spots(.026, .005, 2)
    t.paint('#c9b070', s * lid * (r > .13))
    eyeseat(t, EX, EZ, EW, EH, 15)
    mk = t.shape([(-.15, 2.20), (0, 2.165), (.15, 2.20), (.12, 2.06), (0, 2.02), (-.12, 2.06)], soft=.004, res=4)
    t.paint(t.ramp(t.wz, [(2.02, H1), (2.10, H2), (2.2, H3)]), mk).shade(.35, mk * smoothstep(np.abs((np.abs(t.wx) / .030) % 1 - .5) * 2, .6, 1), H0).raise_(.010, mk)


m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(headart), bones=['neck', 'head'], power=8)
eyes(m, Skin(g), EX, EZ, EW, EH, slant=15, lift=.006)

# ---- the husks: broad sheaths of the young shoot, straw with violet freckles
def husk(L, W):
    base = leafart(L, W, 'parallel', (H0, H1, H2), vein=H3, under=H3, pairs=6, vw=.008, rim=None, mid=.0, quilt=.30)

    def fn(t):
        base(t)
        q = t.z / L
        s, _ = t.spots(.055, .012, 5, on=(t.x, t.z, t.z * 0), vary=.8)
        t.paint(H0, s * smoothstep(-q, -.75, -.1) * (t.y > 0) * .75)
        t.paint(H0, smoothstep(-q, -.12, 0) * .8).paint(G2, smoothstep(q, .82, .95) * .9)       # the green blade at its tip
    return fn


HS = lambda t: (.72 + .28 * np.sin(pi * np.clip(t, 0, 1) ** .7)) * np.maximum(1 - (np.maximum(t - .52, 0) / .48) ** 1.7, 0) ** .8
for q, n in ((1, '.L'), (-1, '.R')):
    for k, (L, W, o, dz, y) in enumerate(((.62, .46, .60, 0, .02), (.50, .42, .52, .055, 0))):
        p = A_(q * .17, y, 1.89 + dz)
        m.add(strip([p, p + A_(q * .17, 0, .06), p + A_(q * .36, 0, -.05), p + A_(q * (.36 + L * .20), 0, -.05 - L * .42)], UP + A_(q * .3, 0, 0), W, HS, cup=-2.4, thick=.02, n=14, k=11).brush(husk(L, W)), 'arm1' + n)
    p = A_(q * .60, .05, 1.50)
TAS = []
for i, (a_, L, W) in enumerate(((0, .52, .30), (62, .56, .34), (-62, .56, .34), (125, .60, .36), (-125, .60, .36), (180, .72, .36))):
    r_ = A_(sin(math.radians(a_)), -cos(math.radians(a_)), 0)
    p = A_(0, 0, 1.30) + r_ * .15
    b = m.bone(f'tas{i}', p + r_ * .05, p + r_ * .18 - UP * L * .8, 'hips')
    m.add(strip([p, p + r_ * .08 - UP * .04, p + r_ * .15 - UP * L * .5, p + r_ * .21 - UP * L], r_ + UP * .3, W, HS, cup=-2.6, thick=.018, n=12, k=9).brush(husk(L, W)), b)
    A.follow([b], .5, 2.5, 2.2, 'x', phase=i)

# ---- leaves: a banner behind the shoulders, a tuft behind the cut, a tuft on the lance
BL = lambda L, W: leafart(L, W, 'parallel', (G0, G1, G3), vein=PALE2, pairs=3, vw=.007, rim=None, mid=.016, stripe=None)


def fan(p, z, y, specs, W, bone, prefix, bend=.30, lag=0):
    """Narrow leaves from one point; z the way of the middle one, y its upper side."""
    z, y = unit(z), unit(y)
    x = np.cross(y, z)
    for i, (a, L) in enumerate(specs):
        d = z * cos(math.radians(a)) + x * sin(math.radians(a))
        g_ = -UP * bend * L * .5
        P = [p, p + d * L * .33 + y * .03, p + d * L * .70 + g_ * .45, p + d * L + g_ * 1.3]
        c = m.chain(f'{prefix}{i}_', [P[0], (np.array(P[1]) + P[2]) / 2, P[3]], bone)
        A.follow(c, .35, 2.5, 3.5, 'y', phase=i * .9 + lag)
        m.add(strip(P, y, W * L, 'blade', cup=1.2, thick=.012, n=11, k=7).brush(BL(L, W * L)), bones=c, power=3)


fan(A_(0, .19, 1.84), (0, .10, 1), (0, 1, -.1), ((-74, .82), (-36, 1.0), (0, 1.12), (36, 1.0), (74, .82)), .19, 'chest', 'ban', .30)
fan(A_(0, .10, 2.44), (0, 1, .35), (0, -.3, 1), ((-30, .46), (0, .56), (30, .46)), .22, 'head', 'tuf', .8, 2)

# ---- the lance: a thin culm cut on the slant
A.grip = {'R': ((0, 0, 1), (0, 1, 0)), 'L': ((0, 0, 1), (0, 1, 0))}
OFF = {n: (unit((q * .95, -.3, 0)) * 1.32 - unit((q * .3, .95, 0)) * .42) * HS_ for q, n in ((1, 'L'), (-1, 'R'))}      # from the wrist to the middle of the closed hand
W0 = A_(-.82, -.06, 1.12) + OFF['R']                                         # the middle of the right fist at rest
LA, LB = -.95, 1.65
m.bone('lance', W0, W0 + UP * .5, 'hand.R')
g, nd2 = culm([W0 + UP * LA, W0, W0 + UP * .8, W0 + UP * LB], [.040, .042, .040, .034], (.09, .24, .52, .70, .86), sides=14)
g.warp(lambda v: np.where((v[:, 2] > W0[2] + LB - .10)[:, None], v + np.stack([0 * v[:, 0], 0 * v[:, 0], (v[:, 0] - W0[0]) * 7], 1), v))


def lanceart(t):
    culmart(nd2)(t)
    e = t.wz - (W0[2] + LB)
    t.paint('#fff6d6', smoothstep(e, -.34, -.18)).paint('#d9b25a', t.band(e, -.36, .03, .004))
    t.paint(H1, t.band(t.wz - W0[2], .0, .30, .004) * .9).shade(.5, t.band(t.wz - W0[2], .0, .30, .004) * smoothstep(np.abs(((t.wz + .01 * np.arctan2(t.y, t.x)) / .03) % 1 - .5) * 2, .6, 1), H0)


m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(lanceart), 'lance')
fan(W0 + UP * (LB - .62) + A_(.02, 0, 0), (-1, .15, .25), (0, .2, 1), ((-28, .34), (22, .38)), .24, 'lance', 'lan', .6, 1)

# ---- effects: the arc of the sweep, leaves in the wind
AC = A_(0, -.9, 1.25)
fxbone(m, 'fx_arc', AC)
a0 = arc(1.45, 2.10, 200, 72, 40).rot(90, 0, 0)                            # flat, in front
a0.col[:, :3] = mix('#f6ffd0', '#9fd85a', 1 - a0.col[:, 3])
a0.col[:, 3] *= .8
m.add(a0.move(*AC), 'fx_arc')
HITP = A_(0, -3.0, 1.2)
LEAVES = petals_fx(m, 'lf', HITP, 12, .30, .075, BL(.30, .075), 'blade')
fxbone(m, 'fx_hit', HITP); m.add(fxring(.8, .13, '#f6ffd0', '#9fd85a', .8).rot(90, 0, 0).move(*HITP), 'fx_hit')
RING = []                                                                    # shoots that break out of the ground
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    p = A_(sin(a), -cos(a), 0) * 1.12
    b = fxbone(m, f'fx_shoot{i}', p)
    h = .95 + .25 * (i % 3)
    g, nn = culm([p, p + UP * h * .5, p + UP * h], [.075, .062, .012], (.22, .45, .68), sides=12, cap='round')
    m.add(g.paint('#ffffff').use('bone').brush(culmart(nn, extra=lambda t, h=h: t.paint(t.ramp(t.z / h, [(.5, H1), (1, H0)]), smoothstep(t.z / h, .5, .62)))), b)
    RING.append(b)


# ---- moves: the lance runs through the right hand, the left takes it further up
def lance(R, tip, left=None, palm=(-1, 0, -.1), pl=(1, 0, -.1), turned=1, **k):
    """The right wrist at R, the lance along tip; left: how far up the shaft the left hand holds it, turned=-1: its thumb points back."""
    d = unit(tip)
    y0 = {n: tuple(unit((q * .3, .95, 0))) for q, n in ((1, 'L'), (-1, 'R'))}
    A.grip = {n: ((0, 0, 1), y0[n]) for n in 'LR'}
    wr = lambda n, z, y: np.array(frame(z, y) @ frame((0, 0, 1), y0[n]).transposed() @ V(OFF[n]))
    p = {'hand.R': tuple(R), 'tip.R': tuple(d), 'palm.R': palm}
    if left is not None:
        c = A_(*R) + wr('R', d, palm) + d * left
        p |= {'hand.L': tuple(c - wr('L', d * turned, pl)), 'tip.L': tuple(d * turned), 'palm.L': pl}
    return p | k


A.ready = {'@hips': (0, .02, -.08), 'hips': (2, 0, -16), 'chest': (4, 0, -12), 'neck': (0, 0, 12), 'head': (2, 0, 14), 'foot.L': (.27, -.26, .12), 'foot.R': (-.30, .22, .12), 'sole.L': (0, 0, 10), 'sole.R': (0, 0, -40), 'knee.L': (.4, -1, 0), 'knee.R': (-.8, -.9, 0),
           'pole.L': (.8, .7, -.4), 'pole.R': (-.9, .6, -.2), 'hand.L': (.50, -.42, 1.22), 'tip.L': (-.25, .1, 1), 'palm.L': (1, .3, .2)} | lance((-.58, -.30, 1.22), (-.12, -.30, 1))
A.play('idle', 96, {48: {'@hips': (0, .02, -.10), 'chest': (1, 0, -10), 'head': (-1, 0, 10), 'hand.L': (.51, -.42, 1.25)} | lance((-.59, -.30, 1.245), (-.10, -.28, 1))}, loop=True, blink=(30, 74), step=4)
HIT = 27
wind = {'@hips': (0, .20, -.16), 'hips': (0, 0, -44), 'chest': (-4, 0, -36), 'neck': (0, 0, 34), 'head': (0, 0, 40), 'foot.R': (-.34, .36, .12)} | lance((-.60, .22, 1.50), (-.62, .62, .48), .40, palm=(-.4, .4, 1), pl=(.3, .5, 1))
mid = {'@hips': (0, -.55, -.10), 'hips': (6, 0, 0), 'chest': (8, 0, 6), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'foot.L': (.28, -.95, .16), 'foot.R': (-.30, .02, .12)} | lance((-.46, -.66, 1.36), (-.86, -.50, .10), .40, palm=(-.4, 0, 1), pl=(.3, -.3, 1))
hitp = {'@hips': (0, -.92, -.22), 'hips': (10, 0, 30), 'chest': (12, 0, 26), 'neck': (0, 0, -24), 'head': (0, 0, -28), 'foot.L': (.34, -1.30, .12), 'foot.R': (-.34, -.26, .12), 'sole.R': (12, 0, -50)} | lance((-.34, -1.02, 1.26), (.10, -1, -.02), .42)
thru = hitp | {'hips': (10, 0, 44), 'chest': (12, 0, 38), 'neck': (0, 0, -34), 'head': (0, 0, -40)} | lance((-.16, -1.20, 1.22), (.50, -.86, -.04), .40)
K = {}
show(K, 'fx_arc', (HIT - 4, .6, (0, 0, 0), (0, 0, -40)), (HIT, 1.0, (0, -.3, 0), (0, 0, 0)), (HIT + 5, 1.06, (0, -.4, 0), (0, 0, 22)), (HIT + 9, .02, (0, -.4, 0), (0, 0, 30)))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.3), (HIT + 17, .02))
fly(K, LEAVES, HIT, HIT + 28, far=1.4, fall=.8, size=1.1)
A.play('attack', 68, {11: wind, 16: wind, 22: mid, HIT: hitp, 32: thru, 40: thru, 54: {'@hips': (0, -.40, -.02), 'foot.L': (.27, -.60, .24), 'foot.R': (-.30, .0, .12)} | lance((-.50, -.60, 1.30), (.10, -.55, .85))}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .10, -.20), 'hips': (4, 0, 0), 'chest': (8, 0, 0), 'neck': (0, 0, 0), 'head': (8, 0, 0)} | lance((-.36, -.60, 1.60), (1, 0, .10), .66, palm=(0, -1, .3), pl=(0, -1, .3), turned=-1) | {'pole.L': (.8, .3, -.8), 'pole.R': (-.8, .3, -.8)}
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (5 + q, .05), (13 + q, 1.15), (17 + q, 1.05), (46 + q, 1.05), (54 + q, .02, (0, 0, -.1)))
A.play('defend', 64, {12: g_, 20: g_ | {'@hips': (0, .20, -.23)}, 44: g_}, guard=(12, 45), fxkeys=K)
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (q, .05), (11 + q, 1.2), (30 + q, 1.1), (42 + q, .02, (0, 0, -.1)))
fly(K, LEAVES, 30, 60, at=A_(0, 0, 1.9) - HITP, far=1.1, fall=1.1)
bud = {'*root': .46, 'root': (0, 0, -60), '@hips': (0, 0, -.55), 'hips': (6, 0, 0), 'chest': (22, 0, 0), 'neck': (6, 0, 0), 'head': (18, 0, 0), 'hand.L': (.20, -.52, 1.10), 'foot.L': (.24, -.22, .12)} | lance((-.32, -.50, 1.05), (.05, -.05, 1))
A.play('summon', 66, {0: bud, 8: bud | {'*root': .52}, 25: bud | {'*root': 1.03, 'root': (0, 0, 4), '@hips': (0, 0, -.42)}, 38: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, -.01), 'hips': (0, 0, 0), 'chest': (-6, 0, 0), 'neck': (0, 0, 0), 'head': (-8, 0, 0), 'hand.L': (.66, -.20, 1.62), 'tip.L': (0, .2, 1)} | lance((-.52, -.30, 1.98), (.18, -.08, 1)),
                      48: {'*root': 1.0, '@hips': (0, 0, -.03), 'chest': (-3, 0, 0), 'head': (-4, 0, 0), 'hand.L': (.62, -.24, 1.55), 'tip.L': (0, .2, 1)} | lance((-.54, -.30, 1.86), (.12, -.10, 1)), 66: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='attack', frame=26, yaw=38, pitch=2, zoom=1.45), ao_tint='#1d4a2a', ao=.45)

"""Skaldvegg, the Wall that Sleeps on the Beach: a walrus whose back is a shield wall. Three great round shields lie on his shoulders and five small ones overlap behind them like scales; two great tusks with iron rings, a beard of
stiff bristles, flippers like oars. He does not move much. He does not need to.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('skaldvegg', 'Skaldvegg, the Wall that Sleeps', deck='Norse', attribute='WATER', type='Beast', level=3, role='small', atk=1000, defense=2100, accent='#8fdcff', range='melee', reach=3.0,
          lore='Eight crews tried to take the beach. Each of them left one shield behind, and in the morning he had it on. He is waiting for a ninth. There is a gap at the back that lets in the wind.')
m.aim = 27000
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
bb('root', (0, 0, 0), (0, 0, .3)); bb('body', (0, .20, .52), (0, -.20, .70), 'root'); bb('chest', (0, -.20, .70), (0, -.46, 1.02), 'body')
bb('neck', (0, -.46, 1.02), (0, -.56, 1.26), 'chest'); bb('head', (0, -.56, 1.26), (0, -.90, 1.28), 'neck'); bb('jaw', (0, -.66, 1.14), (0, -.86, 1.08), 'head')
RB = np.array([(0, .22, .50), (0, .66, .38), (0, 1.06, .24), (0, 1.36, .14)])
REAR = m.chain('rear', RB, 'body')
FP = (A(.40, -.38, .62), A(.60, -.44, .30), A(.62, -.44, .10)); SOLE = A(.64, -.50, 0)
for q, n in SIDES:
    s = A(q, 1, 1)
    bb('fa' + n, FP[0] * s, FP[1] * s, 'chest'); bb('fb' + n, FP[1] * s, FP[2] * s, 'fa' + n); bb('fc' + n, FP[2] * s, (SOLE + A(.10, -.20, .04)) * s, 'fb' + n)
    m.leg('f' + n, ('fa' + n, 'fb' + n, 'fc' + n), SOLE * s, FP[2] * s, (q * 1, .9, .2))
    bb('fin' + n, (q * .10, 1.30, .14), (q * .34, 1.62, .08), REAR[-1])
# ================================================================ body: one great slope
trunk = fuse([tr([(0, -.62, 1.22), (0, -.50, 1.02), (0, -.24, .74), (0, .16, .56), (0, .62, .455), (0, 1.02, .325), (0, 1.34, .17)], [(.24, .25), (.38, .37), (.52, .52), (.56, .52), (.53, .44), (.40, .30), (.17, .13)]),
              ball((.44, .34, .36), 20, 14).move(0, -.40, .66)] + [ball((.16, .20, .24), 14, 10).move(q * .36, -.40, .62) for q in (1, -1)], .030, 12, 7000)


def hide(t):
    up, z = t.n[:, 2], t.wz
    t.paint(t.ramp(z + .25 * up, [(-.1, ICE4), (.18, ICE3), (.45, ICE2), (.80, ICE1), (1.25, ICE0)]))
    t.paint('#c98f86', smoothstep(-t.n[:, 1], .55, .9) * smoothstep(z, 1.05, .55) * smoothstep(np.abs(t.wx), .34, .22) * .40)      # a warm breath on the breast
    a = np.arctan2(t.wx, z - .3)
    for i in range(6):                                                   # heavy folds of the neck
        c = -.60 + .115 * i
        w = t.wy + .62 * (z - .85) * -.55 + .03 * np.sin(a * 5 + i)
        f = t.band(w, c + .12, .026) * smoothstep(z, .45, .70) * smoothstep(t.wy, .0, -.15)
        t.shade(.60, f, NIGHT).raise_(-.016, f)
        t.light(.30, t.band(w, c + .152, .035, .015) * smoothstep(z, .45, .7) * smoothstep(t.wy, 0, -.15), ICE4)
    for c, w in ((.80, .030), (1.06, .024)):                              # two soft folds of blubber over the rump
        q = t.wy + .22 * t.wx ** 2 + .10 * (z - .5)
        f = t.band(q, c, w, w) * smoothstep(up, -.15, .35)
        t.shade(.22, f, NIGHT).raise_(-.010, f).light(.16, t.band(q, c + 1.9 * w, w, w) * smoothstep(up, -.15, .35), ICE4)
    s, _ = t.spots(.30, .040, 4, vary=.6, jitter=.9)
    t.paint(ICE0, s * smoothstep(up, -.1, .4) * .30)
    t.shade(.6, t.hollow, NIGHT)


BN = ['body', 'chest', 'neck'] + REAR
m.add(trunk.paint('#ffffff').use('skin').tile('fur', plain=True).brush(hide), bones=BN, power=5)
S = Skin(trunk, far=1.4)


def flip(t):
    hide(t)
    r = t.stripes(np.arctan2(np.abs(t.wx) - .40, -(t.wy + .30)) * .5, .115, .20, soft=.012) * smoothstep(t.wz, .16, .10)
    t.shade(.5, r, NIGHT).raise_(-.008, r)
    t.paint(IR1, smoothstep(np.hypot(np.abs(t.wx) - .50, t.wy + .30), .40, .46) * (t.wz < .10) * .8)


pa = [tr([FP[0], (FP[0] + FP[1]) / 2, FP[1], FP[2] + A(0, .02, .02)], [(.17, .21), (.145, .18), (.115, .14), (.10, .12)], 18), tr([(.60, -.34, .065), (.68, -.56, .055), (.78, -.80, .035)], [(.13, .075), (.185, .056), (.120, .030)], 20)]
g = fuse(pa, .020, 4, 1500); g.v[:, 2] = np.maximum(g.v[:, 2], .003)
m.add(g.paint('#ffffff').use('skin').tile('hide').brush(flip), bones=['fa.L', 'fb.L', 'fc.L'], power=6, mirror=True)


def fin_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, ICE3), (.3, ICE1), (1, ICE0)]))
    r = t.stripes(np.arctan2(np.abs(t.wx) - .06, t.wy - 1.18) * .4, .07, .22, soft=.01) * smoothstep(t.wy, 1.38, 1.46)
    t.shade(.5, r, NIGHT).raise_(-.007, r)


g = fuse([tr([(.05, 1.26, .13), (.18, 1.42, .10), (.34, 1.62, .07), (.40, 1.76, .06)], [(.085, .07), (.115, .048), (.140, .036), (.06, .020)], 18)], .017, 3, 700); g.v[:, 2] = np.maximum(g.v[:, 2], .01)
m.add(g.paint('#ffffff').use('skin').tile('hide').brush(fin_), 'fin.L', mirror=True)

# ================================================================ head: broad pads, tusks, bristles
hp = [ball((.215, .24, .20), 24, 16).move(0, -.66, 1.29), ball((.125, .11, .10), 16, 12).move(0, -.93, 1.245)]
for q, _ in SIDES:
    hp += [ball((.135, .135, .125), 20, 14).move(q * .098, -.90, 1.170), ball((.060, .09, .035), 12, 8).rot(0, 0, q * 14).move(q * .125, -.80, 1.405)]
skull = fuse(hp, .0165, 4, 3200)
HS = Skin(skull, far=.6)


def face(t):
    x, y, z, up = np.abs(t.wx), t.wy, t.wz, t.n[:, 2]
    t.paint(t.ramp(z + .10 * up, [(1.0, ICE4), (1.15, ICE3), (1.30, ICE2), (1.50, ICE1)]))
    pad = smoothstep(np.hypot((x - .105) / .150, (z - 1.170) / .135), 1.08, .95) * smoothstep(y, -.86, -.92)
    t.paint(ICE4, pad)
    b, k = t.spots(.060, .010, 2, vary=.4, jitter=.55, on=(t.wx, 0 * y, z))
    t.paint(ICE0, b * pad).raise_(-.005, b * pad)
    k = np.hypot((y + .805) / .070, (z - 1.345) / .036)
    t.paint(IR0, smoothstep(k, 1.4, 1.0) * (x > .06))
    ns = np.hypot((x - .040) / .022, (z - 1.275) / .014)
    t.paint(IR0, smoothstep(ns, 1.2, .8) * (y < -.98))
    c = t.soft(.007 - x) * (y < -.95) * (z < 1.21)
    t.shade(.7, c, NIGHT).raise_(-.008, c).shade(.65, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('skin').tile('hide').brush(face), 1.6), 'head')
m.add(tr([(0, -.70, 1.085), (0, -.84, 1.065), (0, -.93, 1.075)], [(.125, .055), (.090, .045), (.045, .03)], 16).paint(ICE3).use('skin'), 'jaw')
TK = spline(np.array([(.088, -.945, 1.13), (.112, -.985, .95), (.125, -.985, .74), (.112, -.945, .55)]), 6)


def tusk(t):
    q = t.z / .60
    t.paint(t.ramp(q, [(0, '#a98f6a'), (.3, '#efe6cf'), (1, '#fffdf4')]))
    a = np.arctan2(t.x, t.y)
    belt(t, a * .045, t.z - .185, .048, 2, line=.013, deep=.008, count=(2, 2 * pi * .045))
    v = t.stripes(t.z, .10, .10) * smoothstep(q, .55, .65)
    t.shade(.3, v, BR1)


for q, n in SIDES:
    m.add(dens(tube(TK * [q, 1, 1], np.interp(np.linspace(0, 1, len(TK)), [0, .3, .8, 1], [.058, .052, .034, .012]), 14, 1, sharp=180).paint('#ffffff').use('bone').tile('lacquer', plain=True).brush(tusk), 1.5), 'head')
    p, nn = HS.ray((q * .05, -.815, 1.345), (q, -.62, .20))
    bb('eye' + n, p, p + nn * .06, 'head')
    m.add(eye_(p + nn * .004, nn, (q * .3, 1, .40), .050, .020), 'eye' + n)
L = [dict(p=A(q * (.045 + .042 * i), -1.015 + .030 * i, 1.135 - .008 * i), n=(q * .3, -1, .2), d=(q * (.10 + .16 * i), -.40, -1), l=.24 - .012 * i, w=.062, th=.014, lift=.10, curl=.10) for q in (-1, 1) for i in (range(4) if q > 0 else range(3, -1, -1))]
m.add(locks(L, .5, 6, .35, 1.8).brush(fur(BR1, BR3, '#fff1d6', strands=2)), 'head')      # the beard

# ================================================================ the shield wall
def calm(t, x, z, R, tint):
    """A quiet shield: stained boards, a plain iron rim, the sign on the boss."""
    r = np.hypot(x, z)
    oak(t, x, z, R * .42, joint=R * .022)
    if tint:                                                               # painted in quarters, as the crews carried them
        q = np.minimum(np.abs(x), np.abs(z))
        t.paint(tint, smoothstep(r, R * .30, R * .33) * smoothstep(x * z / R, -.010, .010) * .86)
        t.shade(.45, t.soft(q - R * .012) * (r > R * .3), NIGHT)
    t.shade(.35, t.band(r, R * .84, R * .05, R * .03), NIGHT)
    e = t.soft(r - R * .86)
    t.paint(IR2, e).paint(PALE, t.band(r, R * .875, R * .03)).raise_(.008, e)
    knot(t, x, z, R * .34, deep=.012)


def lay(x, y, a, R_, c, up, bow, b, face):
    p, nn = S.ray((x, y, .42), (sin(a), .10 if b != 'body' else 0, cos(a)))
    g = round_shield(R_, .15 if R_ > .3 else .19, 34 if R_ > .3 else 24)
    g.v[:, 2] -= (g.v[:, 0] ** 2 + g.v[:, 1] ** 2) / (2 * bow)            # bent round his back, so that no edge stands off
    m.add(dens(g.brush(lambda t: face(t, t.x, t.y, R_, c)).aim(p + nn * up, unit(nn + A(0, .06, 0)), A(0, -1, .3)), 1.3), b)


for x, y, R_, c, up, bow in ((1, .00, .37, ICE4, .036, .90), (-1, .00, .37, ICE4, .036, .90), (0, -.06, .43, ICE1, .105, .78)):      # one on either flank, and the great one over both
    lay(0, y, x * 1.22, R_, c, up, bow, 'body', calm)
for i, (y, R_, xs) in enumerate(((.44, .235, (-.62, 0, .62)), (.76, .200, (-.48, .48)))):      # behind them his own side of the table sees the small ones, row under row like scales
    for j, a in enumerate(xs):
        lay(0, y, a, R_, (ICE4, None, ICE1)[(i + j) % 3], .052 - .012 * i + .016 * (a == 0), .55, REAR[i], shield)
p, nn = S.ray((0, -.40, .84), (0, -1, .25))
R = .135
m.add(dens(brooch(R).brush(sign(R)).aim(p + nn * .035, unit(nn), UP), 1.6), 'chest')

# ================================================================ moves
X = effects(m, hit=(0, -2.75, .4), ward=(0, -1.65, .95), R=1.0, big=.85, ice=6, flakes=5, mouth=(0, -1.0, 1.10), L=1.0)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, rear=0, fin=0):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'neck': neck, 'head': head, 'jaw': (jaw, 0, 0)}
    for i, b in enumerate(REAR):
        k[b] = (rear * (.5, .8, 1)[i], 0, 0)
    for q, n in SIDES:
        k['fin' + n] = (fin, 0, q * fin * .5)
    return k


m.stance({})
STILL = ps()
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 110
    K = merge({0: STILL, 28: ps(at=(0, 0, .012), chest=(-2, 0, 0), neck=(-2, 0, 6), head=(0, 0, 8), rear=1, fin=6), 55: ps(at=(0, 0, -.010), chest=(1.5, 0, 0), neck=(3, 0, 0), head=(3, 0, 0), jaw=4), 80: ps(at=(0, 0, .012), chest=(-2, 0, 0), neck=(-1, 0, -7), head=(0, 0, -9), rear=1, fin=8), IDLE: STILL}, eyelids((0, 1), (50, 1), (56, .08), (63, 1), (IDLE, 1)))
    m.move('idle', IDLE, K, loop=True, step=3)

    ATT, HIT = 82, 38                                                    # he heaves himself up, throws himself on his belly and comes sliding like a sled; the tusks jerk up under the other one
    YAW = track({0: (0,), 37: (0,), 40: (7,), 44: (24,), 48: (40,), 51: (46,), 55: (42,), 62: (20,), 70: (4,), 75: (0,), ATT: (0,)})                 # the slide runs out in a turn
    GO = track({0: (0, 0), 6: (.05, 0), 13: (.10, 0), 17: (-.12, 0), 21: (-.45, 0), 30: (-.80, 0), HIT: (-1.05, 0), 44: (-1.30, .05), 50: (-1.36, .08), 60: (-.85, .05), 70: (-.20, 0), 76: (0, 0), ATT: (0, 0)})      # how far he is: y, x
    UP_ = track({0: (0,), 6: (-.05,), 13: (.62,), 16: (.50,), 20: (-.15,), 21: (-.12,), 23: (-.15,), 34: (-.15,), HIT: (-.08,), 42: (-.12,), 50: (-.13,), 58: (-.02,), 64: (.05,), 71: (0,), ATT: (0,)})
    ALONG = {f: dict(at=(GO(f)[1], GO(f)[0], UP_(f)[0])) for f in range(ATT + 1)}
    LEAN = track({0: (0, 0, 0, 0, 0, 0, 0), 6: (4, 6, 8, 4, 0, -4, 0), 13: (-26, -13, -14, -16, 14, 16, 16), 16: (-20, -9, -10, -10, 18, 18, 14), 20: (7, 10, 4, -6, 10, -8, -14), 23: (7, 8, -4, -12, 8, 2, 12), 28: (7, 9, -5, -13, 8, -2, -8), 33: (8, 14, 14, 8, 10, -4, 10), 35: (8, 15, 18, 13, 8, -5, 8),
                  HIT: (-2, -8, -20, -28, 20, 4, -12), 41: (-4, -11, -25, -33, 16, 7, -16), 45: (3, 0, -12, -18, 8, 2, 10), 50: (7, 6, -4, -8, 3, -3, -6), 58: (0, 0, 2, 0, 0, 0, 4), 66: (-3, -2, -2, 0, 0, 2, 0), 74: (0, 0, 0, 0, 0, 0, 0), ATT: (0, 0, 0, 0, 0, 0, 0)})
    ROLL = track({0: (0,), 20: (0,), 24: (3,), 29: (-3,), 34: (0,), 44: (-7,), 50: (-4,), 60: (3,), 66: (-3,), 72: (0,), ATT: (0,)})
    K = {}
    for f in range(ATT + 1):
        b, c, n, h, j, r, fin = LEAN(f)
        K[f] = ps(body=(b, float(ROLL(f)[0]), float(YAW(f)[0])), chest=(c, 0, 0), neck=(n, 0, 0), head=(h, 0, 0), jaw=j, rear=r, fin=fin, **ALONG[f])
    ST, HOLD = {}, A(0, .20, 0)                                          # the flippers: pushed off, spread like the runners of a sled, set down one after the other
    for l, q, i in (('f.L', 1, 1), ('f.R', -1, 0)):
        own = track({0: (0, 0, 0, 0), 4: (0, 0, 0, 0), 13: (.04, -.10, .50, 24), 17: (.10, -.18, .42, 0), 20: (.16, .10, .10, -16), 26: (.20, .34, .10, -20), 34: (.18, .30, .10, -20), HIT: (.12, .06, .10, -10), 44: (.18, .16, .09, -14), 50 + 2 * i: (.10, .10, .07, -8), 54 + 2 * i: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})
        plant = {52 + 0 * i: 0.}

        def step(f, l=l, q=q, own=own, i=i):
            o, fo = own(f), m.legs[l]['foot']
            y, x = GO(f)
            if f > 55:                                                   # two steps home, one flipper at a time
                a = 56 + 5 * i
                k = sum(float(smoothstep(np.array(f), s_, s_ + 5.)) for s_ in (a, a + 10)) / 2
                lift = sum(max(0., sin(pi * (f - s_) / 5)) if s_ < f < s_ + 5 else 0. for s_ in (a, a + 10))
                y0, x0 = GO(55); yaw = float(YAW(55)[0]) * (1 - k); y, x = y0 * (1 - k), x0 * (1 - k)
                o = A(0, 0, .13 * lift, 14 * lift)
            else:
                yaw = float(YAW(f)[0])
            t = math.radians(yaw); p = fo + A(q * o[0], o[1], 0) - HOLD
            r = A(p[0] * cos(t) - p[1] * sin(t), p[0] * sin(t) + p[1] * cos(t), 0) + HOLD
            return A(r[0] - fo[0] + x, r[1] - fo[1] + y, o[2], o[3])
        ST[l] = step
    K = merge(K, eyelids((0, 1), (13, 1.2), (34, .7), (HIT, .4), (46, .5), (54, 1), (ATT, 1)))
    MF = m.track(ATT, K, ST)
    for i, q in ((0, 1), (1, -1)):                                       # the snow he ploughs up, left and right of his breast
        o = lambda f, q=q: tuple(np.asarray(MF(f, 'chest', (q * .40, -.52, .10))) - X.mouth)
        big = track({19: (.10,), 22: (.62,), 27: (.85,), 34: (.95,), HIT: (.90,), 43: (.75,), 49: (.40,), 53: (.05,)})
        show(m, K, f'fx_breath{i}', *[(f, tuple(1.25 * float(big(f)[0]) * A(1.5, 1.0 + .10 * sin(f * 1.1 + i * 2), .60)), o(f), (-10, 0, q * 128 + float(YAW(f)[0]) + 5 * sin(f * .9 + i))) for f in range(19, 54)])
    spray(m, K, HIT, MF(HIT, 'head', (0, -1.15, .80)), (0, -.45, 1), .55, 1.35)
    m.move('attack', ATT, K, ST, hit=HIT, step=1)

    DEF, GA, GB = 66, 14, 46                                             # he puts his head down, and there is only wall
    DUCK = lambda k=0: ps(body=(8 + 2 * k, 0, 0), at=(0, .10 + .06 * k, -.06), chest=(20, 0, 0), neck=(26 + 3 * k, 0, 0), head=(20, 0, 0), rear=-6)
    K = merge({0: STILL, 6: ps(body=(-5, 0, 0), at=(0, 0, .05), chest=(-5, 0, 0), neck=(-6, 0, 0)), 13: DUCK(), 25: DUCK(), 30: DUCK(1), 37: DUCK(), GB: DUCK(), 57: ps(at=(0, .02, 0), chest=(2, 0, 0), neck=(3, 0, 0)), DEF: STILL}, eyelids((0, 1), (13, .7), (30, .2), (40, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 27)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 72                                                             # he slides up onto the beach on his belly and stops where he likes
    UPS = {l: track({0: (.10, 2.6, .10, -20), 26 + i: (.10, .10, .10, -20), 36 + i: (0, 0, 0, 0), SUM: (0, 0, 0, 0)}) for l, i in (('f.L', 2), ('f.R', 0))}
    K = merge({0: ps(body=(8, 0, 0), at=(0, 2.6, -.14), chest=(10, 0, 0), neck=(-8, 0, 0), head=(-10, 0, 0), rear=-4, fin=10), 14: ps(body=(8, 0, 5), at=(0, 1.0, -.14), chest=(10, 0, 0), neck=(-8, 0, -4), head=(-10, 0, 0), rear=-4, fin=-10), 28: ps(body=(8, 0, 0), at=(0, .06, -.14), chest=(10, 0, 0), neck=(-6, 0, 0), head=(-8, 0, 0), rear=-4, fin=8),
               42: ps(body=(-8, 0, 0), at=(0, 0, .06), chest=(-8, 0, 0), neck=(-10, 0, 0), head=(-14, 0, 0), jaw=20, rear=6, fin=10), 54: ps(body=(-8, 0, 0), at=(0, 0, .06), chest=(-8, 0, 0), neck=(-10, 0, 0), head=(-14, 0, 0), jaw=18, rear=6), SUM: STILL}, eyelids((0, .9), (42, 1.1), (SUM, 1)))
    MF = m.track(SUM, K, UPS)
    whirl(m, K, 1, 36, 1.2, (0, .5, 0))
    frost(m, K, 43, lambda f: MF(f, 'head', X.mouth), (-24, 0, 0), 2, .8)
    m.move('summon', SUM, K, UPS)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=28, yaw=52, pitch=26, zoom=1.0, shift=(0, -.04)), ao_tint=NIGHT)

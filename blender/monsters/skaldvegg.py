"""Skaldvegg, the Wall that Sleeps on the Beach: a walrus whose back is a shield wall. Nine round shields overlap on him like scales; two great tusks with iron rings, a beard of
stiff bristles, flippers like oars. He does not move much. He does not need to.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('skaldvegg', 'Skaldvegg, the Wall that Sleeps', deck='Norse', attribute='WATER', type='Beast', level=3, role='small', atk=1000, defense=2100, accent='#8fdcff', range='melee', reach=3.0,
          lore='Nine crews tried to take the beach. Each of them left one shield behind, and in the morning he had it on. He is waiting for a tenth. There is a gap on the left side that lets in the wind.')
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
trunk = fuse([tr([(0, -.62, 1.22), (0, -.50, 1.02), (0, -.24, .74), (0, .16, .56), (0, .62, .40), (0, 1.04, .25), (0, 1.38, .14)], [(.24, .25), (.38, .37), (.52, .52), (.55, .50), (.43, .37), (.26, .22), (.13, .10)]),
              ball((.44, .34, .36), 20, 14).move(0, -.40, .66)] + [ball((.16, .20, .24), 14, 10).move(q * .36, -.40, .62) for q in (1, -1)], .034, 7, 4200)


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
    s, _ = t.spots(.30, .040, 4, vary=.6, jitter=.9)
    t.paint(ICE0, s * smoothstep(up, -.1, .4) * .30)
    t.shade(.6, t.hollow, NIGHT)


BN = ['body', 'chest', 'neck'] + REAR
m.add(trunk.paint('#ffffff').use('skin').tile('hide').brush(hide), bones=BN, power=5)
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
SH = []
RS = .330
for i, (y, xs) in enumerate(((-.22, (-.36, 0, .36)), (.17, (-.40, 0, .40)), (.56, (-.33, 0, .33)))):      # from the neck to the tail, each row under the one before
    for j, x in enumerate(xs):
        a = x * 2.05
        p, nn = S.ray((0, y, .42 + .22 * (i == 0)), (sin(a), -.18 * (i == 0) + .12 * i, cos(a)))
        SH.append((p, nn, i, j))
for p, nn, i, j in SH:
    R_ = RS * (1.0, 1.0, .86)[i] * (1.06 if j == 1 else .96)
    ax = unit(nn + A(0, .16, .10))
    c = (OAK2, ICE1, ICE4)[(i + j) % 3] if j != 1 else (ICE1, None, ICE4)[i]
    b = ('chest', 'body', REAR[0])[i]
    m.add(dens(round_shield(R_, .15, 26).brush(lambda t, c=c, R_=R_: shield(t, t.x, t.y, R_, c)).aim(p + nn * (.055 - .012 * i + .018 * (j == 1)), ax, A(0, -1, .3)), 1.3), b)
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

    ATT, HIT = 82, 38                                                    # he heaves himself up, throws the whole weight forward and brings the tusks down
    ST = {}
    for l, i in (('f.L', 1), ('f.R', 0)):
        ST[l] = track({0: (0, 0, 0, 0), 8: (0, 0, 0, 0), 14 + i: (0, .05, .40, 20), 22 + i: (0, -.30, .72, 10), 29 + i: (0, -.95, .50, -10), 34 + i: (0, -1.15, 0, 0), 50: (0, -1.15, 0, 0), 55 + 2 * i: (0, -.80, .14, 14), 60 + 2 * i: (0, -.55, 0, 0), 66 + 2 * i: (0, -.25, .12, 14), 72 + 2 * i: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})
    BACK_ = lambda y: dict(at=(0, y, 0))
    K = merge({0: STILL, 9: ps(body=(3, 0, 0), at=(0, .06, -.04), neck=(8, 0, 0), head=(6, 0, 0)), 20: ps(body=(-24, 0, 0), at=(0, -.10, .34), chest=(-14, 0, 0), neck=(-14, 0, 0), head=(-10, 0, 0), jaw=14, rear=20, fin=14), 26: ps(body=(-26, 0, 0), at=(0, -.35, .42), chest=(-14, 0, 0), neck=(-16, 0, 0), head=(-12, 0, 0), jaw=18, rear=22, fin=14),
               33: ps(body=(-4, 0, 0), at=(0, -.95, .22), chest=(4, 0, 0), neck=(8, 0, 0), head=(-6, 0, 0), jaw=20, rear=4), HIT: ps(body=(7, 0, 0), at=(0, -1.15, -.03), chest=(16, 0, 0), neck=(22, 0, 0), head=(14, 0, 0), jaw=6, rear=-6, fin=-10), 50: ps(body=(6, 0, 0), at=(0, -1.13, -.02), chest=(14, 0, 0), neck=(18, 0, 0), head=(12, 0, 0), jaw=4, rear=-5),
               61: ps(body=(-3, 0, 0), at=(0, -.62, .03), chest=(-2, 0, 0), neck=(2, 0, 0), rear=3), 74: ps(at=(0, -.06, .01), rear=1), ATT: STILL}, eyelids((0, 1), (20, 1.2), (HIT, .4), (54, 1), (ATT, 1)))
    blow(m, K, HIT, stay=14)
    whirl(m, K, 8, 32, .9)
    m.move('attack', ATT, K, ST, hit=HIT)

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

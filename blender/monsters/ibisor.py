"""Ibisor, the scribe: a tall robe, a long curved bill, a reed as long as a staff, and one written scroll that floats round the body."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Guardian('ibisor', 'Ibisor, Scribe of the Last Hour', H=2.38, heads=7.3, build='m', deck='Egypt', role='medium', attribute='LIGHT', type='Spellcaster', level=5, atk=2000, defense=2200,
             accent='#ffe08a', range='ranged',
             lore='Whatever he writes has happened. He is careful with his spelling, and he has never lent anybody the pen.')
m.hands(left=40, right=140, spread=.6)
U, P, HC, K_ = m.U, m.P, m.HC, m.k
m.body(lapis, under=(28, 92))


def vest(t):
    k = np.clip((t.wz / m.H - .55) / .28, 0, 1)
    a = np.arctan2(t.wx, -(t.wy - P['chest'][1])); u = a * .20 * K_
    t.paint(t.ramp(k, [(0, '#e4c795'), (1, LINEN)]))
    plumage(t, u, t.wz, .086 * K_, 1.4, rows=[((SAND0), '#f6e6c4', '#ffffff'), BLUES, (SAND0, '#f6e6c4', '#ffffff')])
    t.shade(.35, t.hollow, '#6a2a1a')


m.corselet(vest)
m.collar()
RL = 3.30


def robe(t):                                                                # lapis linen in long pleats, stars above, a deep golden hem with signs
    L = RL * U; low = L * (1 - t.q)
    t.paint(t.ramp(t.q, [(0, LAP2), (.45, LAP), (1, LAP0)]))
    u = t.a / (2 * np.pi) * 30 * .085
    x = u / .085; f = x - np.floor(x)
    t.shade(.40, smoothstep(f, .50, .98) * t.soft(low - .30), '#0a0a40'); t.raise_(.008, f * t.soft(low - .30))
    t.shade(.35, t.hollow, '#1a0a40')
    b = t.soft(.30 - low) * t.soft(low - .085); t.paint('#ffe9b8', b)
    n = 34; w = 2 * np.pi / n
    s_, sf = signs(t, t.a * 1.0 * .185 / w, low - .10, .185, 5)
    k = b * t.soft(low - .10) * t.soft(.285 - low); t.paint(LAP, s_ * k); t.raise_(-.006, sf * k)
    t.paint(LAP, t.soft(.07 - low))
    for e, wd_ in ((.30, .026), (.085, .020), (.018, .036)):
        ridge(t, low - e, wd_)


m.kilt(robe, RL, .62)
m.girdle()

# ---- the head: a dark smooth ibis, the long curved bill in gold and black
q_ = lambda x, y, z: HC + A(x, y - .02, z + .04) * U
sk = [ball((.30 * U, .38 * U, .33 * U), 30, 20).move(*q_(0, -.12, .08)), tube([q_(0, -.30, .04), q_(0, -.55, .0), q_(0, -.72, -.05)], [(.20 * U, .21 * U), (.13 * U, .15 * U), (.10 * U, .115 * U)], 24, 5),
      tube([q_(0, .02, -.9), q_(0, 0, -.45), q_(0, -.06, 0)], [.29 * U, .28 * U, .27 * U], 24, 4)]


def ibis(t):
    y, z = (t.wy - HC[1]) / U, (t.wz - HC[2]) / U
    solid(t, [(0, '#050a24'), (.6, '#101f5a'), (1, '#24489c')], np.clip(.6 + z * .8, 0, 1), .4, '#1a0a40')
    side = (0 * y, y, z)
    kohl(t, [(-.56, .10), (-.46, .175), (-.34, .175), (-.22, .10), (-.05, .06)], 'side', .040, side)
    kohl(t, [(-.56, .10), (-.44, .065), (-.32, .07), (-.22, .10)], 'side', .040, side)
    e = t.soft((-.60 - y) * U); gold(t, e); t.raise_(.006, e)
    b = t.soft((.030 - np.abs(t.wx / U)) * U) * (t.n[:, 2] > .2) * t.soft((-.18 - y) * U); gold(t, b)


m.add(beast(sk, .032 * U, 6, 4200).brush(ibis), 'head')
bp = [q_(0, -.62, -.02), q_(0, -.90, -.04), q_(0, -1.18, -.16), q_(0, -1.38, -.36), q_(0, -1.49, -.60), q_(0, -1.50, -.82)]
bill = tube(bp, [(.105 * U, .125 * U), (.085 * U, .10 * U), (.070 * U, .080 * U), (.056 * U, .064 * U), (.042 * U, .046 * U), (.012 * U, .012 * U)], 20, 7, sharp=180)
BL_ = bill.p0[:, 2].max()


def beak(t):
    k = t.z / BL_
    t.paint(t.ramp(k, [(0, GOLD1), (.22, GOLD2), (.45, '#3a5aa8'), (1, '#0a1440')]))
    l = t.soft(.0075 - np.abs(t.y + .010)) * (np.abs(t.x) > .012); t.paint(KOHL, l); t.raise_(-.006, l)
    for q in (.10, .15):
        ridge(t, (k - q) * BL_, .018, .006)


m.add(bill.paint('#ffffff').use('bone').surface('smooth').brush(beak), 'head')
for s_ in (1, -1):
    almond(m, q_(s_ * .245, -.40, .115), (s_ * .85, -.50, .08), (0, .05, 1), 'head', .23 * U)


def hair(t):
    t.paint(t.ramp(t.q, [(0, LAP2), (.35, LAP), (1, LAP0)]))
    nemes(t, t.a * .215, .0675, t.soft(t.q * U - .10 * U))
    bands(t, t.d, .085 * K_, 1, .030, .012)
    lo_ = t.band(t.q, .10, .05, .01); gold(t, np.maximum(lo_, t.soft(.022 - t.d))); t.raise_(.006, lo_)
    t.shade(.4, t.hollow, '#1a0a40')


m.wig(hair, high=1.02, wide=.93, y=.12, chin=1.08, inner=.22)

# ---- the moon he reckons by: a crescent that holds a small pale disc
a = np.radians(np.linspace(-198, 18, 41)); R = .50 * U
wd = .125 * U * sin(np.linspace(0, pi, 41)) ** .8 + .004
MC = A(0, HC[1] + .04 * U, m.H + .06 * U + R)
cr = sheet(np.stack([np.stack([MC[0] + (R - wd * .5 + wd * k) * cos(a), 0 * a + MC[1], MC[2] + (R - wd * .5 + wd * k) * sin(a)], 1) for k in (-.5, 0, .5, 1)], 1), np.stack([np.stack([a * R, wd * 0 + k], 1) for k in (-.5, 0, .5, 1)], 1), np.array([.02, .05, .05, .02])[None] * U, 'metal')
m.add(cr.brush(lambda t: gold(t, v=.5 + .4 * t.z)), 'head')
r2 = .27 * U
moon = lathe([(0, -.045 * U), (r2 * .86, -.045 * U), (r2 * .97, -.03 * U), (r2, 0), (r2 * .97, .03 * U), (r2 * .86, .045 * U), (0, .045 * U)], 36, 1, 180).rot(90, 0, 0)
m.add(moon.use('bone').surface('smooth').brush(lambda t: sun(t, np.hypot(t.x, t.y), r2, ('#8fb0dc', '#f2f6ff', '#ffffff'))).move(MC[0], MC[1], MC[2] - R + .10 * U + r2), 'head')

# ---- the reed
g_, ax_, pn_ = m.grip[-1]
RLN, RG = 1.75 * K_, .78 * K_
rd = lathe([(0, -RG), (.014, -RG + .01), (.020, -RG + .05), (.020, 0), (.022, .5), (.030, RLN - RG - .34), (.044, RLN - RG - .24), (.040, RLN - RG - .16), (.020, RLN - RG - .06), (0, RLN - RG)], 18, 5, 180)


def reed(t):
    z = t.z
    t.paint(t.ramp((z + RG) / RLN, [(0, GOLD0), (.3, SAND1), (.8, SAND2)]))
    for q in (-.45, .20, .52):
        bands(t, z, q * K_, 1, .026, .010)
    ridge(t, z - (RLN - RG - .30), .030, .009)
    i = t.soft(z - (RLN - RG - .15)); t.paint(LAP0, i)
    s_ = t.soft(.004 - np.abs(t.x)) * t.soft(z - (RLN - RG - .24)); t.shade(.7, s_)


m.add(rd.paint('#ffffff').use('bone').surface('smooth').brush(reed).aim(g_, ax_, pn_), 'hand.R')
TIP = g_ + ax_ * (RLN - RG)

# ---- the scroll: it starts before his left hand, passes behind his back and ends at his right
yc = P['hips'][1]
AS_ = np.radians(np.linspace(28, 302, 64)); SR = np.interp(np.linspace(0, 1, 64), [0, .5, 1], [.80, .66, .92]) * K_
zc = (1.42 + .10 * np.cos(np.linspace(0, 2 * pi, 64)) - .20 * np.linspace(0, 1, 64)) * K_
SH_ = .40 * K_
ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(SR * sin(AS_)), np.diff(SR * cos(AS_))))]); SLN = ln[-1]
hs = np.linspace(.5, -.5, 6)
sp = np.stack([np.stack([SR * sin(AS_), yc - SR * cos(AS_), zc + h * SH_], 1) for h in hs], 1)
suv = np.stack([np.stack([ln, np.full(64, h * SH_)], 1) for h in hs], 1)
C0_ = A(0, yc, 1.4 * K_)
m.bone('scroll', C0_, C0_ + A(0, 0, .3), 'hips')
mid = sp[32, 2]
for n, ids in (('scA', (32, 18, 6, 0)), ('scB', (32, 45, 57, 63))):
    m.chain(n, [sp[i, 2] + (A(0, .001, 0) if n == 'scB' and i == 32 else 0) for i in ids], 'scroll')


def scw(u):
    k = u / SLN
    f = lambda a_, b_: smoothstep(k, a_, b_)
    w = {}
    l1, l2, l3 = 1 - f(.36, .52), 1 - f(.14, .28), 1 - f(.02, .12)
    r1, r2_, r3 = f(.50, .66), f(.72, .86), f(.90, .98)
    w['scroll'] = (1 - l1) * (1 - r1)
    w['scA1'], w['scA2'], w['scA3'] = l1 * (1 - l2), l1 * l2 * (1 - l3), l1 * l2 * l3
    w['scB1'], w['scB2'], w['scB3'] = r1 * (1 - r2_), r1 * r2_ * (1 - r3), r1 * r2_ * r3
    return w


sc = sheet(sp, suv, .012, 'cloth')


def papyrus(t):
    u, v = t.x, t.z
    t.paint(t.ramp(v / SH_ + .5, [(0, '#dcb97c'), (.5, '#f6e2b4'), (1, '#fff0cc')]))
    t.shade(.10, t.stripes(v, .035, .4, soft=.006), '#b07830')
    f = (u / .52) % 1; c = np.floor(u / .52)                                # columns of signs, now and then a picture
    s_, sf = signs(t, u, v, .118 * K_, 9)
    inn = t.soft(SH_ / 2 - .055 - np.abs(v)) * t.soft(u - .10) * t.soft(SLN - .10 - u)
    pic = t.soft((.30 - np.abs(f - .5)) * -1 * .52 + .0) * 0
    t.paint(LAP, s_ * inn); 
    red = (np.floor(u / (.118 * K_)) % 5 == 0); t.paint(CARN, s_ * inn * red)
    ridge(t, SH_ / 2 - .040 - np.abs(v), .012, .004)
    t.paint(LAP, t.soft(np.abs(v) - SH_ / 2 + .030)); 
    for e in (.07, SLN - .07):
        ridge(t, u - e, .02, .005)


sc.w = ('map', scw(sc.p0[:, 0]), 0)
m.add(sc.brush(papyrus))
for i, b in ((0, 'scA3'), (63, 'scB3')):
    r_ = lathe([(0, -.31), (.022, -.31), (.034, -.29), (.022, -.265), (.030, -.235), (.052, -.215), (.052, .215), (.030, .235), (.022, .265), (.034, .29), (.022, .31), (0, .31)], 18, 2, 180).scale(K_)
    m.add(r_.use('bone').surface('smooth').brush(lambda t: (t.paint('#f0d8a4'), gold(t, t.soft(np.abs(t.z) - .222 * K_)), bands(t, t.z, 0, 1, .03, .010))).move(*(sp[i].mean(0))), b)

# ---------------------------------------------------------------- effects: signs of light
C0, C1 = '#fff2c0', '#f2ad3c'


def stroke(P_, r=.030):
    P_ = np.asarray([(x, 0, z) for x, z in P_], float)
    g = cord(P_, np.tile(FRONT, (len(P_), 1)), r, .3, False, None, C0, 4, 'fx'); g.col[:, 3] = .95; g.sharp = 180
    return g.move(0, 0, .5)


S = np.linspace(0, 1, 22)
SIGN = [[[(.40 * (2 * k - 1), .20 * sin(pi * k)) for k in S], [(.40 * (2 * k - 1), -.17 * sin(pi * k)) for k in S], [(.11 * cos(2 * pi * k), .02 + .11 * sin(2 * pi * k)) for k in S], [(.10, -.16), (.16, -.30), (.30, -.36)]],
        [[(.42 * (2 * k - 1), q + .07 * (abs((k * 4) % 1 - .5) * 4 - 1)) for k in np.linspace(0, 1, 17)] for q in (.20, 0, -.20)],
        [[(.20 * cos(2 * pi * k), .20 * sin(2 * pi * k)) for k in S]] + [[(.28 * cos(b), .28 * sin(b)), (.42 * cos(b), .42 * sin(b))] for b in np.arange(8) * pi / 4]]
for i, ss in enumerate(SIGN):
    fxbone(m, f'fx_sign{i}')
    for q in ss:
        m.add(stroke(q), f'fx_sign{i}')
fxbone(m, 'fx_ring'); m.add(sunring(.95, .18).move(0, 0, .5), 'fx_ring'); m.add(sunring(.68, .05, al=.75).move(0, 0, .5), 'fx_ring')
fxbone(m, 'fx_dust'); m.add(sandring(.85, .5, .24, 44, 3).move(0, 0, .5), 'fx_dust')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(.95, 1.3, 2.2, .16, 40, phase=pi * i).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .45, .032, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- posture
Z = P['shoulder'][2] / U
m.soft += [dict(bones=['scA1', 'scA2', 'scA3'], w=.4, gain=.35, amp=3.0, phase=0, axis=(0, 0, 1), most=30), dict(bones=['scB1', 'scB2', 'scB3'], w=.4, gain=.35, amp=3.0, phase=2, axis=(0, 0, 1), most=30)]


def float_(p, yaw=0, up=0.0, tilt=0):
    p['scroll'] = dict(rot=(tilt, 0, yaw), loc=(0, 0, up)); return p


def ready(b=0.0):
    p = m.lean((.03, 0, -.06 + .012 * b), (1, 0, 8), (0 - b, 0, -2), (-1 - b, 0, -3), (2, 0, -2), (7 + b, 0, -4))
    m.feet(p, (.40, -.30, 0, 16, 0), (-.36, .12, 0, -26, 0))
    m.hold(p, -1, A(-1.30, -1.15, Z - 1.00 + .02 * b) * U, (-.22, .06, .97), (.85, -.5, .2), (-.9, .5, -.6))
    m.place(p, 'arm.L', A(1.10, -1.30, Z - .55 + .03 * b) * U, (.9, .5, -.7), quat((-60, 30, 10)))
    return float_(p, 0, .03 * b)


READY = ready()
m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

ATT, HIT = 78, 46
W1 = m.lean((.0, .05, -.04), (-2, 0, 18), (-2, 0, 4), (-3, 0, 8), (0, 0, -8), (4, 0, -16))
W2 = m.lean((.0, -.10, -.10), (3, 0, -8), (2, 0, -2), (2, 0, -6), (0, 0, 4), (2, 0, 8))
W3 = m.lean((.0, -.35, -.26), (9, 0, -12), (5, 0, -3), (6, 0, -8), (-4, 0, 8), (-6, 0, 12))
m.feet(W1, (.40, -.30, 0, 16, 0), (-.36, .12, 0, -26, 0)); m.feet(W2, (.40, -.30, 0, 16, 0), (-.36, .12, 0, -26, 0)); m.feet(W3, (.40, -.30, 0, 14, 12), (-.36, -1.00, 0, -10, 0))
m.hold(W1, -1, A(-.35, -1.55, Z + .10) * U, (-.55, -.62, .55), (.8, -.4, .3), (-.9, .3, -.6)); m.hold(W2, -1, A(-1.25, -1.45, Z - .35) * U, (-.20, -.85, .25), (.85, -.2, .4), (-.9, .4, -.5)); m.hold(W3, -1, A(-.55, -2.10, Z - .30) * U, (.02, -.98, .12), (.9, 0, .4), (-.9, .2, -.6))
for p in (W1, W2):
    m.place(p, 'arm.L', A(1.10, -1.15, Z - .55) * U, (.9, .5, -.7), quat((-70, 30, 10)))
m.place(W3, 'arm.L', A(1.25, -.35, Z - 1.05) * U, (.9, .8, -.4), quat((-30, 40, 30)))
float_(W1, 24, .10); float_(W2, -10, .14); float_(W3, 60, .20)
K = {}
T_ = A(0, -6.2, 1.35)
for i in range(3):
    f0 = 12 + 7 * i; p0 = A((-.95, .0, .95)[i] - .10, -1.35, 1.75 + (.05, .22, .05)[i])
    show(K, f'fx_sign{i}', (f0, .1, to(p0)), (f0 + 5, 1.0, to(p0)), (36, 1.0, to(p0 + A(0, 0, .05))), (HIT - 1 + i, 1.7, to(T_ + A(0, .25 * i, 0)), (0, 40 * (i - 1), 0)), (HIT + 8 + i, 2.1, to(T_ + A(0, .2 * i, .1)), (0, 60 * (i - 1), 0)), (HIT + 15, .05, to(T_)))
show(K, 'fx_ring', (HIT, .4, to(T_)), (HIT + 6, 1.2, to(T_)), (HIT + 14, 1.6, to(T_)), (HIT + 18, .03, to(T_)))
show(K, 'fx_dust', (HIT, .5, to(T_ * [1, 1, 0])), (HIT + 5, 1.2, to(T_ * [1, 1, 0])), (HIT + 13, (1.7, 1.7, .5), to(T_ * [1, 1, 0])), (HIT + 17, (1.9, 1.9, .03), to(T_ * [1, 1, 0])))
for i in range(2):
    show(K, f'fx_grain{i}', (HIT, .3, to(T_)), (HIT + 7, 1.4, to(T_ + A(0, .1, .2))), (HIT + 16, 1.9, to(T_ - A(0, 0, .3))), (HIT + 20, .05, to(T_ - A(0, 0, .8))))
m.play('attack', ATT, {11: W1, 18: W2, 26: W1, 34: W1, 42: W3, 56: W3}, K, step=2, hit=HIT)

DEF, GA, GB = 64, 14, 48
G1 = m.lean((.0, .18, -.22), (4, 0, 0), (2, 0, 0), (2, 0, 0), (0, 0, 0), (-2, 0, 0))
G2 = m.lean((.0, .34, -.32), (7, 0, 0), (4, 0, 0), (4, 0, 0), (0, 0, 0), (-6, 0, 0))
for p, y in ((G1, 0), (G2, .12)):
    m.feet(p, (.44, -.42, 0, 14, 0), (-.44, .38, 0, -26, 0))
    m.hold(p, -1, A(-.70, -1.35 + y, Z - .55) * U, (.15, -.15, .97), (.8, .5, 0), (-.9, .2, -.6)); m.place(p, 'arm.L', A(.75, -1.45 + y, Z - .70) * U, (.9, .3, -.6), quat((-85, 0, 0)))
    float_(p, 172, .16, 0)
K = {}
RP = A(0, -1.25, 1.35)
show(K, 'fx_ring', (GA, .3, to(RP)), (GA + 6, 1.05, to(RP)), (GB - 2, 1.08, to(RP)), (GB + 6, 1.4, to(RP)), (GB + 7, .03, to(RP)))
show(K, 'fx_dust', (8, .4, to((0, 0, .02))), (14, 1.3, to((0, 0, .02))), (22, (1.8, 1.8, .5), to((0, 0, .02))), (26, (2, 2, .03), to((0, 0, .02))))
MID1, MID2 = dict(G1), dict(G1)
MID1 = {**G1, 'scroll': dict(rot=(0, 0, 90), loc=(0, 0, .10))}
m.play('defend', DEF, {8: MID1, GA + 1: G1, 28: G1, 31: G2, 39: G1, GB: G1, 56: MID1}, K, step=2, guard=(GA, GB))

SUM = 64
B0 = m.lean((.0, .10, -.12), (8, 0, 0), (8, 0, 0), (8, 0, 0), (14, 0, 0), (22, 0, 0))
m.feet(B0, (.26, -.20, 0, 12, 0), (-.26, .05, 0, -12, 0)); m.hold(B0, -1, A(-.28, -1.15, Z - .75) * U, (.55, -.20, .80), (.6, .8, 0), (-.9, .2, -.6)); m.place(B0, 'arm.L', A(.28, -1.15, Z - .95) * U, (.9, .2, -.6), quat((-60, 0, -40)))
O1 = m.lean((.0, .0, .0), (-3, 0, 0), (-4, 0, 0), (-5, 0, 0), (0, 0, 0), (0, 0, 0))
m.feet(O1, (.40, -.30, 0, 16, 0), (-.36, .12, 0, -26, 0)); m.hold(O1, -1, A(-1.75, -.55, Z + .15) * U, (-.35, -.15, .92), (.85, -.5, .2), (-.9, .5, -.6)); m.place(O1, 'arm.L', A(1.75, -.65, Z + .05) * U, (.8, .8, -.5), quat((-90, 30, 40)))
B0['scroll'] = dict(rot=(0, 0, -300), loc=(0, 0, -.9), scale=.30); O1['scroll'] = dict(rot=(0, 0, 0), loc=(0, 0, .12), scale=1.0)
B1 = {**B0, 'scroll': dict(rot=(0, 0, -300), loc=(0, 0, -.9), scale=.30)}
B2 = {**B0, 'scroll': dict(rot=(0, 0, -165), loc=(0, 0, -.4), scale=.7)}
K = {}
for i in range(2):
    show(K, f'fx_swirl{i}', (4 + 3 * i, (1, 1, .1), to((0, .1, 0))), (18 + 3 * i, (1.05, 1.05, .9), to((0, .1, 0)), (0, 0, 100)), (32, (1.25, 1.25, 1), to((0, .1, 0)), (0, 0, 200)), (44, (1.9, 1.9, .05), to((0, .1, 0)), (0, 0, 260)))
m.play('summon', SUM, {0: B0, 12: B1, 24: B2, 36: O1, 47: O1}, K, step=2)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=46, yaw=26, pitch=5, zoom=1.08), ao=0 if '--draft' in sys.argv else .5)

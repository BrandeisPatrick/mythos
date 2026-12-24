"""Driftara, Queen of the Hairpin: a driver sealed in lime and black car lacquer. A closed racing helmet with a violet stare and a long dark tail of
hair, shoulders like the wings of a car, a rear spoiler with its brake light across her back, tyres at her ankles that burn rubber, and a steering
wheel whose rim has grown blades. She drifts round the target, throws the wheel and catches it again.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *

human.Form.__init__.__defaults__ = (96, 54)
_line = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _line(s, P, N, W, closed, n, step or (.085 if isinstance(s, human.Form) else .13) * s.U)

m = Human('driftara', 'Driftara, Queen of the Hairpin', H=2.4, build='f', deck='Racer', type='Warrior', attribute='DARK', level=5, atk=2200, defense=1800,
          accent='#c6e61e', range='melee', reach=3.2,
          lore='No road has ever led her straight to anyone, and no one she circled has seen the end of the bend. '
               'The wheel leaves her hand, the wheel comes back; what it met on the way is no longer her concern.')
U = m.U
L0, L1, L2, L3 = '#3c5404', '#93b80a', '#c6e61e', '#f1ff9c'
K0, K1 = '#0a0c0e', '#262a31'
C0, C1, CH = '#77818c', '#f3f7fa', '#dfe6ec'
VIO, VI2, RED = '#a44dff', '#e3c4ff', '#ff3a1c'
LACQ = 'gem'
lime = lambda t: ramp([(0, L0), (.5, L1), (1, L2)], np.clip(t, 0, 1))
black = lambda t: ramp([(0, K0), (1, K1)], np.clip(t, 0, 1))


def chrome(g, axis=(0, 0, 1)):
    n = g.normals()
    return g.paint(C1).tint(C0, smoothstep(-(n @ np.asarray(axis, float)), -.3, .9) * .8).use('metal')


def glow(g, c):
    return g.paint(c).use('glow:' + c)


ringp = lambda R, r, seg=40, sides=8: ring(R, r, seg, sides, sharp=180)


def stripe(line, w, off, col=K0, back=False, mirror=True, mat=LACQ):
    """A flat raised stripe on the trunk through [(x, z), ...] in cm."""
    q = spline(np.array([(x, 0, z) for x, z in line], float), 6)
    for sx in ((1, -1) if mirror else (1,)):
        h = [a for a in (m.spot(sx * x, z, back) for x, _, z in q) if a is not None]
        P, N, W = (np.array([a[i] for a in h]) for i in range(3))
        P, N, W = m._smooth_line(P + N * off * U, N, W, False, 8, .09 * U)
        k = np.linspace(0, 1, len(P))
        g = sweep(P, N, w * U * np.minimum(1, .35 + 5 * np.minimum(k, 1 - k)), .012 * U, .0, 10).paint(col)
        (glow(g, col) if mat == 'glow' else g.use(mat))
        m._put(g, np.vstack([np.repeat(W, 10, 0), W[:1], W[-1:]]))


m.hands(left=100, right=135)
m.suit('#101216', lines=False)

# ================================================================ helmet: a closed racing shell, black visor band, two fins, a tail of hair
F = m.helm((L0, L1, L2), eye='#c98aff', trim=CH, slant=.52, slit=1.25, brow_=(K0, K1), visor=lambda c: black((c.z - 140) / 11), crest=False, holes=False, mat=LACQ, keel=.075, muzzle=.075, jaw=.20, brow=.03)
F.shell(lambda c: lo(1.5 - c.ax - .02 * (c.z - 150), hi(c.z - 157.0, (c.aa - 2.2) * 9), c.z - 146), .052, lambda c: black((c.z - 146) / 20), None, mat=LACQ, relax=1, hides=False)
F.shell(lambda c: lo(np.minimum(c.ax - 4.6, 8.4 - c.ax) * .8, 145.6 + .30 * c.ax - c.z, c.z - 142.2 - .30 * c.ax, -c.y), .072, lambda c: lime((c.z - 140) / 8), CH, trim_r=.007, mat=LACQ, relax=1, hides=False)
for q in (1, -1):                                                      # winglets on the temples, one over the other
    for k, (up1, L, wd, y0) in enumerate(((.36, .96, .15, .10), (.16, .70, .12, .14))):
        o = m.HC + A(q * (.385 + .02 * k), y0, .20 - .13 * k) * U
        d, nr = unit(A(-q * .02, 1, up1)), unit(A(q, -.10, .10))
        g = petal(o, d, nr, L * U, wd * U, -10, bud(12, .55, .62, .40), .040 * U, -.12, 14, 14)
        g.col[:, :3] = black(g.t) if not k else lime(1 - .9 * g.t); g.tint(CH, smoothstep(np.abs(g.u), .84, .94) * (g.t > .02))
        m.add(g.use(LACQ), 'head')
    a_ = m.HC + A(q * .432, -.05, .03) * U
    m.add(chrome(lathe([(0, -.02 * U), (.100 * U, -.02 * U), (.112 * U, .02 * U), (.095 * U, .045 * U), (.070 * U, .03 * U), (0, .03 * U)], 28, 2, 180), UP).aim(a_, (q, -.05, 0), UP), 'head')
    m.add(glow(lathe([(0, .050 * U), (.045 * U, .044 * U), (.064 * U, .030 * U)], 20, 1, 180), VIO).aim(a_, (q, -.05, 0), UP), 'head')
HAIR = ('#060409', '#150d20', '#54337e')
kn = m.HC + A(0, .40, .22) * U
kd = unit(A(0, .9, .45))
m.add(chrome(lathe([(.10 * U, -.05 * U), (.170 * U, -.06 * U), (.188 * U, .02 * U), (.165 * U, .10 * U), (.10 * U, .11 * U)], 30, 2, 180)).aim(kn, kd, UP), 'head')
m._tail('tail', [kn - kd * .02 * U, kn + A(0, .34, .16) * U, kn + A(-.22, .80, .06) * U, kn + A(-.78, 1.05, -.42) * U, kn + A(-1.35, 1.15, -1.18) * U, kn + A(-1.62, 1.30, -2.10) * U, kn + A(-2.30, 1.55, -2.80) * U], .25 * U, HAIR, 4, 10)
m.gorget((K0, K1), 2, CH, high=140.8, point=3.2, mat=LACQ)

# ================================================================ bodice: a bonnet over a black corset
bust = lambda c: 130.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 96, bust(c), c.trunk + 1), .020, lambda c: black((c.z - 95) / 34), CH, mat=LACQ, trim_r=.008)
front = lambda c: lo(bust(c) - 1.6, c.z - 110.5 + .55 * np.maximum(7 - c.ax, 0) ** 1.1, 14.5 - c.ax, -c.y + 1)
m.shell(front, .050, lambda c: lime((c.z - 106) / 22 - .25 * smoothstep(c.ax, 7, 14)), CH, mat=LACQ, double=True, relax=12)
backp = lambda c: lo(bust(c) - 1.4, c.z - 108 + .5 * np.maximum(6 - c.ax, 0), 14.5 - c.ax, c.y - 1)
m.shell(backp, .048, lambda c: lime((c.z - 104) / 26), CH, mat=LACQ, double=True, relax=8)
for q0 in (1,):                                                        # lime side pods that draw in the waist
    m.shell(lambda c: lo(c.ax - 5.6 - .14 * np.abs(c.z - 103), c.z - 97, 109.5 - c.z + .2 * c.ax, c.trunk + 1), .046, lambda c: lime(.35 + (c.z - 97) / 18), CH, mat=LACQ, trim_r=.009, relax=6)
for k in range(3):                                                     # belly: three chrome-edged bands
    m.shell(lambda c, k=k: lo(c.z - (97.2 + 3.9 * k) + .20 * np.maximum(6 - c.ax, 0), (101.8 + 3.9 * k) - c.z - .20 * np.maximum(6 - c.ax, 0), 6.4 - c.ax, -c.y), .036 + .006 * k, lambda c: black(.6), CH, mat=LACQ, trim_r=.007, relax=4)
stripe([(3.9, 127.6), (3.6, 122.5), (2.9, 117), (1.9, 111.5)], .046, .066)
stripe([(6.0, 127.2), (5.5, 122.5), (4.6, 117), (3.4, 112.6)], .014, .064)
stripe([(2.6, 127), (2.6, 120), (2.4, 113), (2.1, 108.5)], .075, .060, back=True)
stripe([(8.6, 113.5), (7.4, 107), (8.0, 101)], .020, .066, VIO, mat='glow')
p_, n_, w_ = m.spot(0, 121.0)


def badge(p, n, R, bone):
    """Her own badge: a chrome ring with a hairpin bend and a violet apex."""
    G = lambda g: m.add(g.aim(p, n, -UP), bone)
    G(lathe([(0, 0), (R, 0), (R * 1.06, R * .10), (R * .98, R * .20), (R * .84, R * .14), (0, R * .14)], 28, 2, 180).paint('#07090a').use('cloth'))
    G(chrome(ringp(R * .98, R * .09, 36, 8).move(0, 0, R * .14), UP))
    G(chrome(rod(np.array([(-.62, -.42, .2), (-.10, -.44, .24), (.42, -.24, .26), (.42, .24, .26), (-.10, .30, .24), (-.52, .52, .2)]) * R, np.array([.07, .10, .13, .10, .08, .05]) * R, 12, 5), UP))
    G(glow(ball((.13 * R, .13 * R, .09 * R), 14, 8).move(-.02 * R, -.06 * R, .22 * R), VIO))


badge(p_ + n_ * .100 * U, unit(n_ + A(0, 0, .15)), .135 * U, 'chest')

# ================================================================ arms and legs
m.shell(lambda c: lo((c.up - .36) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: lime(1.1 - c.up), CH, mat=LACQ, trim_r=.009)
m.shell(lambda c: lo((c.fo - .14) * 24, (1.02 - c.fo) * 24, c.arm), .036, lambda c: lime(1.1 - c.fo), CH, mat=LACQ, double=True, lift=lambda c: .055 * smoothstep(c.fo, .60, .16))
m.shell(lambda c: lo((c.fo - .64) * 24, (.84 - c.fo) * 24, c.arm), .058, lambda c: black(1 - c.fo), None, mat=LACQ, hides=False, sink=.02)
m.shell(lambda c: lo((c.th - .18) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.86 - c.th) * 40, c.leg + 3), .026, lambda c: black(1 - c.th), CH, mat=LACQ, trim_r=.008)
m.shell(lambda c: lo((c.th - .17) * 40 - 6 * (1 - cos(np.arctan2(c.x * c.q - 8.5, -c.y) - 1.15)), (.82 - c.th) * 40 - 2.5 * (1 - cos(np.arctan2(c.x * c.q - 8.5, -c.y) - .2)), c.leg + 3, 6.0 * (cos(np.arctan2(c.x * c.q - 8.5, -c.y) - .70) - .02) - 16 * np.abs(c.th - .5) ** 2), .046, lambda c: lime(1.15 - c.th), CH, mat=LACQ, double=True, relax=6)
m.shoes(K0, '#16181c', heel=.16, trim=CH, shaft=.10)
m.shell(lambda c: lo((c.sh - .10) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.92 - c.sh) * 37, c.leg), .044, lambda c: lime(1.05 - c.sh), CH, mat=LACQ, double=True)
AW = {}
for q in (1, -1):
    s_ = '.L' if q > 0 else '.R'
    for nm, t0, t1, of, a0 in (('thigh', .32, .74, .062, .75), ('shin', .20, .84, .064, .55)):       # one black stripe down the outside
        t = np.linspace(t0, t1, 12)
        Q = m.limb(nm + s_, t, np.full(12, a0), np.full(12, of * U))
        ax_ = m.P[m.LIMB[nm][0]] * [q, 1, 1] + np.outer(t, (m.P[m.LIMB[nm][1]] - m.P[m.LIMB[nm][0]]) * [q, 1, 1])
        k = np.linspace(0, 1, 12)
        m.add(sweep(Q, (Q - ax_).mean(0), .050 * U * np.minimum(1, .3 + 4 * np.minimum(k, 1 - k)), .010 * U, 0, 8, 0).paint(K0).use(LACQ), nm + s_)
    # knee: a pointed plate over a chrome one
    o = m.limb('shin' + s_, np.array([.10]), np.array([0.]), np.array([.060 * U]))[0]
    for k, (L, wd, c_) in enumerate(((.56, .30, None), (.42, .22, 1))):
        g = petal(o - UP * .20 * U - FRONT * .010 * U + FRONT * .030 * k * U, UP, FRONT, L * U, wd * U, -12, bud(12, .8, .5, .45), .024 * U, -.26, 14, 24, .010)
        (chrome(g, UP) if c_ is None else g.paint(L1).use(LACQ)); m.add(g, 'shin' + s_)
    # tyres at the ankles
    c = m.P['ankle'] * [q, 1, 1] + A(q * .215, .10, -.02) * U
    c[2] = .255 * U
    ax, R, w = A(q, 0, 0), .245 * U, .070 * U
    b = m.bone('tyre' + s_, c, c + ax * .15 * U, 'foot' + s_)
    AW[q] = ax
    G = lambda g, bb=b: m.add(g.aim(c, ax, UP), bb)
    G(lathe([(R * .55, -w), (R * .80, -w * 1.1), (R * .97, -w * .8), (R, 0), (R * .97, w * .8), (R * .80, w * 1.1), (R * .55, w)], 36, 1, 180).paint('#17191d').use('bone'))
    G(ringp(R * .78, .012 * U, 36, 6).move(0, 0, w * 1.08).paint(L2).use('bone'))
    G(lathe([(0, w * .5), (R * .60, w * .6), (R * .62, w * .2), (0, -w)], 30, 1, 180).paint('#101216').use('bone'))
    G(chrome(ringp(R * .60, .022 * U, 36, 8).move(0, 0, w * .95), UP))
    for i in range(5):
        a = 2 * pi * i / 5
        G(chrome(rod(np.array([(cos(a) * R * .10, sin(a) * R * .10, w * 1.05), (cos(a + .25) * R * .60, sin(a + .25) * R * .60, w * .95)]), .020 * U, 8, 1), UP))
    G(glow(ball((R * .16, R * .16, R * .11), 14, 8).move(0, 0, w * 1.15), VIO))
    m.add(chrome(rod(np.array([m.P['ankle'] * [q, 1, 1], c]), .045 * U, 12, 1)), 'foot' + s_)

# ================================================================ a long split driving coat from the hips, lime outside, violet-black inside
m.skirt(100.5, 3.75, 1.10, gap=2.15, pleats=6, line=False, col=(L0, L1), trim=CH, inside='#17111f', off=.075, deep=.06, nb=12, seg=104,
        hem=lambda a: (.70 + .30 * float(smoothstep(abs(a), 1.0, 1.9))) * (1 - .10 * abs(sin(abs(a) * 3.0))))
g = max((x for x in m.parts if x.mat == 'cloth'), key=lambda x: len(x.v))
out_ = g.normals()[:, 1] > -.3
an_ = np.abs(np.arctan2(g.v[:, 0], g.v[:, 1]))
g.tint(K0, smoothstep(np.abs(an_ - .34), .20, .14) * out_)                    # two stripes that open towards the hem
for i, (aa, L) in enumerate(((-.37, 1.02), (.37, 1.02), (-1.0, .92), (1.0, .92), (-1.65, 1.02), (1.65, 1.02))):
    o = m.torso(np.array([aa]), 101.0, np.array([(.16 if i < 2 else .13) * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}' if i > 1 else ('thigh.L' if aa > 0 else 'thigh.R')
    fl = .42 if i > 1 else .20
    e = petal(o - r_ * .012 * U, -UP + r_ * fl, r_, (L + .04) * U, .64 * U, 8, bud(11, .55, .80, .42), .026 * U, -.20, 12, 14)
    m.add(e.paint(CH).use('metal'), b)
    g = petal(o, -UP + r_ * fl, r_, L * U, .58 * U, 8, bud(11, .55, .80, .42), .034 * U, -.20, 16, 14)
    g.col[:, :3] = (lime(1 - .8 * g.t) if i > 1 else black(1 - g.t)); m.add(g.use(LACQ), b)
m.belt(101.4, .105, .062, K0, CH, tilt=1.5, thick=.035, mat=LACQ)
o = m.torso(np.zeros(1), 101.4, np.array([.205 * U]))[0]
badge(o, FRONT, .120 * U, 'hips')

# ================================================================ shoulders: the front wings of a car, with lamps
for q in (1, -1):
    s_ = '.L' if q > 0 else '.R'
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .05, 0, .10) * U
    for k, (y0, z0, L, wd, up1, out1) in enumerate(((-.46, -.02, 1.36, .66, .30, .34), (-.38, -.16, 1.12, .60, .12, .62), (-.28, -.32, .86, .52, -.06, .80))):
        o = c + A(q * (.10 + .10 * k), y0, z0 + .06) * U
        d, nr = unit(A(q * out1, 1, up1)), unit(A(q * (.55 + .3 * k), -.10, .85 - .25 * k))
        g = petal(o, d, nr, L * U, wd * U, 34 - 6 * k, bud(16, .62, .62, .34), .050 * U, -.34, 20, -26, .020)
        g.col[:, :3] = lime(1.0 - .75 * g.t) if k != 1 else black(1 - g.t)
        g.tint(CH, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .90, 1.0) * .97), .88, .95))
        m.add(g.use(LACQ), 'upper' + s_ if k else 'chest')
    o = c + A(q * .12, -.485, .075) * U                                # the lamp: a slanted eye of light in a chrome frame
    G = lambda g: m.add(g.aim(o, unit(A(q * .35, -1, .25)), UP), 'chest')
    G(chrome(ball((.185 * U, .085 * U, .070 * U), 22, 12).rot(0, 0, q * 16), UP))
    G(ball((.150 * U, .058 * U, .085 * U), 20, 12).rot(0, 0, q * 16).paint('#f4ecff').use('glow:#d9c2ff'))

# ================================================================ the rear wing across her back, with its brake light
p_, n_, w_ = m.spot(0, 125.0, back=True)
WO = p_ + A(0, .24, .60) * U
x = np.linspace(-1, 1, 25)
def plane_(span, dy, dz, chord, t, col, dip=.10):
    P = WO + np.stack([x * span, dy + .16 * np.abs(x) ** 2, dz + dip * np.abs(x) ** 1.6 - .06 * cos(x * pi)], 1) * U
    g = sweep(P, unit(A(0, .30, 1)), chord * U * (1 - .22 * np.abs(x) ** 2), t * U, .10, 16, 0, True, .9)
    g.col[:, :3] = col(g)
    return P, g


P, g = plane_(1.42, .30, .20, .235, .030, lambda g: lime(.95 - .45 * np.abs(g.t - .5) * 2))
g.tint(K0, smoothstep(np.abs(np.abs(g.v[:, 0]) / U - .24), .10, .06)); m.add(g.use(LACQ), 'chest')
m.add(cord(P + A(0, .225, -.06) * U * (1 - .22 * np.abs(x[:, None]) ** 2), np.tile(UP, (25, 1)), .020 * U, 1, False, None, CH, 6), 'chest')
P2, g = plane_(1.20, .02, .02, .150, .026, lambda g: black(.9 - np.abs(g.t - .5)))
m.add(g.use(LACQ), 'chest')
for q in (1, -1):                                                      # end plates and swan necks
    e = P[-1 if q > 0 else 0]
    g = petal(e + A(-q * .01, -.30, -.12) * U, unit(A(q * .04, 1, .42)), unit(A(q, 0, .1)), .92 * U, .34 * U, 4, bud(12, .35, .55, .55), .040 * U, -.08, 16)
    g.col[:, :3] = black(1 - g.t); g.tint(L2, smoothstep(np.abs(g.u), .82, .92)); m.add(g.use(LACQ), 'chest')
    s0 = m.spot(q * 4.2, 124.0, back=True)[0]
    m.add(chrome(rod(np.array([s0 - A(0, .05, 0) * U, s0 + A(0, .24, .30) * U, WO + A(q * .36, .16, .34) * U, WO + A(q * .36, .30, .22) * U]), .046 * U, 12, 4)), 'chest')
bl = sweep(P[5:20] + A(0, .235, -.035) * U, unit(A(0, 1, .1)), .040 * U, .020 * U, 0, 8)
m.add(glow(bl, RED), 'chest')
for q in (1, -1):                                                      # a little diffuser over the hips: three fins a side
    for k in range(2):
        a = pi - q * (.30 + .42 * k)
        o = m.torso(np.array([a]), 101.0, np.array([.12 * U]))[0]
        r_ = A(sin(a), -cos(a), 0)
        g = petal(o, unit(r_ * .8 - UP * .5), unit(np.cross(r_, UP) * q + UP * .3), .56 * U, .24 * U, 6, bud(10, .5, .7, .4), .030 * U, -.05, 12)
        g.col[:, :3] = black(1 - g.t); g.tint(L2, smoothstep(np.abs(g.u), .80, .92)); m.add(g.use(LACQ), 'hips')

# ================================================================ the wheel: a steering wheel whose rim has grown blades
g_, ax, pn = m.grip[-1]
fwd = unit(m.P['palm'] * [-1, 1, 1] - m.P['wrist'] * [-1, 1, 1])
sd = unit(fwd - ax * (fwd @ ax) - pn * (fwd @ pn))
RW = .92 * U
RC = g_ + sd * RW                                                      # the hand holds the rim at its top; the middle lies beyond the fist
RN = unit(np.cross(ax, sd))
m.bone('ring', RC, RC + RN * .3 * U, 'hand.R')
Wf = lambda x, y, z=0: RC + (ax * x + sd * y + RN * z)
G = lambda g: (setattr(g, 'v', RC + g.v @ np.array([ax, sd, RN])), m.add(g if np.dot(np.cross(ax, sd), RN) > 0 else g, 'ring'))
g = ringp(RW, .062 * U, 72, 14); a_ = np.arctan2(g.v[:, 1], g.v[:, 0])
g.paint('#15171b'); G(g.use('skin'))
for a0 in (-90, 30, 150):                                              # chrome clasps where the spokes meet the rim, lime grips between
    a = math.radians(a0)
    for s_ in (1, -1):
        t = np.linspace(a + s_ * .16, a + s_ * .30, 5)
        G(chrome(rod(np.stack([cos(t) * RW, sin(t) * RW, 0 * t], 1), .076 * U, 14, 1), UP))
    if a0 != -90:
        t = np.linspace(0, 1, 9)
        for s_ in (1, -1):
            P = np.stack([(.16 * U + (RW - .16 * U) * t) * cos(a) - s_ * .060 * U * sin(a) * sin(pi * t), (.16 * U + (RW - .16 * U) * t) * sin(a) + s_ * .060 * U * cos(a) * sin(pi * t), .05 * U * (1 - t)], 1)
            G(chrome(sweep(P, (0, 0, 1), .034 * U, .018 * U, 0, 10), UP))
P = np.array([(0, -.16 * U, .05 * U), (0, -.5 * RW, .03 * U), (0, -RW, 0)])
G(chrome(sweep(spline(P, 4), (0, 0, 1), np.linspace(.075, .050, 9) * U, .020 * U, 0, 12), UP))
G(lathe([(0, -.05 * U), (.19 * U, -.05 * U), (.215 * U, .02 * U), (.19 * U, .09 * U), (.12 * U, .10 * U), (0, .10 * U)], 36, 2, 180).paint(L1).use(LACQ))
G(chrome(ringp(.185 * U, .020 * U, 36, 8).move(0, 0, .085 * U), UP))
G(glow(lathe([(0, .125 * U), (.06 * U, .118 * U), (.105 * U, .098 * U)], 22, 2, 180), VIO))
G(chrome(ringp(.150 * U, .024 * U, 36, 8).move(0, 0, -.055 * U), UP))
G(glow(ball((.095 * U, .095 * U, .035 * U), 20, 10).move(0, 0, -.055 * U), VIO))
for i in range(6):                                                     # six swept blades with rounded points; the hand's own place stays free
    a = math.radians(-90 + 40 + 56 * i)
    d = A(cos(a), sin(a), 0); t_ = A(-sin(a), cos(a), 0)
    g = petal(d * RW * 1.02, unit(d * .62 + t_), unit(d - t_ * .62), .66 * U, .25 * U, 20, bud(14, .75, .85, .28), .040 * U, 0, 14, 0, 0)
    # a blade lies in the plane of the wheel: turn its flat side to the axis
    P = np.stack([np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, 2), [0, 1])] * 1, 0)[0]
    an = a + np.radians(8 + 40 * P)
    r = RW * 1.0 + .30 * U * sin(P * pi / 2) ** 1.2 + .06 * U
    Q = np.stack([cos(an) * r, sin(an) * r, 0 * P], 1)
    wd = .150 * U * np.maximum(1 - P ** 1.8, .05)
    g = sweep(Q, (0, 0, 1), wd, np.maximum(.034 * U * (1 - P ** 2), .006 * U), 0, 12, 0, True, .8)
    g.col[:, :3] = ramp([(0, '#6d7680'), (.4, '#dfe6ec'), (1, '#ffffff')], g.t); g.tint(L2, smoothstep(g.t, .30, .02))
    G(g.use('metal'))


# ================================================================ effects (without a parent: she moves, they stay)
def fxb(n, p, d=UP, L=.3, parent=None):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, parent)


TILT = unit((0, .87, .50)), (0, -.50, .87)
SMK = ('#17141e', '#857c94')


def puff(n, p, R, seed):
    rnd = np.random.default_rng(seed)
    gs = [ball((R, R, R * .8), 16, 10)] + [ball(R * rnd.uniform(.36, .60), 12, 7).move(*(unit(A(cos(a), sin(a), rnd.uniform(-.2, .8))) * R * rnd.uniform(.72, .95))) for a in np.linspace(0, 2 * pi, 7)[:-1] + seed]
    g = many(gs)
    g.col[:, :3] = ramp([(0, SMK[0]), (1, SMK[1])], smoothstep(g.v[:, 2], -R * 1.1, R * .8))
    fxb(n, p)
    m.add(g.move(*p).use('cloth'), n)


def band(P, N, w, c0, c1, al):
    """A ribbon of light along P (points), bright in the middle; al = opacity along it."""
    P = np.asarray(P, float); n = len(P)
    T = np.gradient(P, axis=0); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    w = np.broadcast_to(w, n)[:, None]; al = np.broadcast_to(al, n)
    v = np.vstack([P + S * w * j for j in (-1, -.4, .4, 1)])
    c = np.vstack([np.tile(rgb(x), (n, 1)) for x in (c0, c1, c1, c0)])
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    return Geo(v, f, np.column_stack([c, np.tile(al, 4)]), mat='fx', sharp=180)


TG = A(0, -3.2, 1.15)
WAY = np.array([(0, .15), (.62, -.10), (1.30, -.62), (1.74, -1.42), (1.80, -2.30), (1.46, -2.98)])      # the bend round the target
way = lambda k: spline(WAY, 20)[int(round(np.clip(k, 0, 1) * 100))]
MARK = []
for i in range(8):                                                      # the tyre marks light up piece by piece
    k = np.linspace(i / 8, (i + 1.04) / 8, 9)
    C = np.array([way(q) for q in k]); T = np.array([way(min(q + .02, 1)) - way(max(q - .02, 0)) for q in k]); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = fxb(f'fx_mark{i}', (*C.mean(0), .02))
    for s_ in (.13, -.13):
        P = np.column_stack([C + np.stack([-T[:, 1], T[:, 0]], 1) * s_, np.full(9, .02)])
        m.add(band(P, UP, .052 * np.clip(np.minimum(k * 6 + .1, (1.02 - k) * 8 + .1), 0, 1), VIO, '#ffffff', .95), n)
    MARK.append(n)
PUFF = []
for i in range(7):
    q = way(.10 + .14 * i); t = way(min(.12 + .14 * i, 1)) - way(.08 + .14 * i); o = unit(A(t[1], -t[0], 0)); o = o if (A(*q, 0) - TG * [1, 1, 0]) @ o > 0 else -o
    p = A(q[0], q[1], .20) + o * (.34 + .05 * (i % 2))
    puff(f'fx_smoke{i}', p, .27 + .03 * (i % 3), i); PUFF.append((p, o))
fxb('fx_cut', TG); fxb('fx_star', TG); fxb('fx_halo', TG); fxb('fx_halo2', TG)
for a0, R in ((0, 1.10), (180, 1.10)):
    m.add(crescent(R, -75, 80, .42, ('#ffffff', '#e2ff6a', '#8fc400')).rot(0, 0, a0).aim(TG, *TILT), 'fx_cut')
m.add(star(1.35, 6, .30, '#ffffff', VI2).aim(TG, *TILT), 'fx_star')
m.add(disc_ring(.95, .17, 56, '#ffffff', VIO, 1, 0).aim(TG, *TILT), 'fx_halo')
m.add(disc_ring(1.25, .07, 56, L2, L3, 1, .2).aim(TG, *TILT), 'fx_halo2')
SPARK = []
for i in range(8):
    n = fxb(f'fx_spark{i}', TG); a = 2 * pi * i / 8 + .3
    d = unit(A(cos(a), .2 * sin(3 * a), sin(a) * .8 + .2)); SPARK.append(d)
    m.add(rod(np.array([TG - d * .17, TG, TG + d * .11]), np.array([.003, .026, .008]), 6, 2).paint('#f1ff9c').use('glow:' + L2), n)
TRAIL = fxb('fx_trail', RC, RN, .3, 'ring')                             # a wheel of light round the flying wheel
g = disc_ring(RW * 1.62, RW * .55, 48, L2, '#ffffff', .85, .0); g.v = RC + g.v @ np.array([ax, sd, RN]); m.add(g, TRAIL)
GP, GC = [], A(0, .05, 0)
for i in range(9):                                                      # the guard: a wall of smoke, taller in the middle
    a = math.radians(-84 + 21 * i)
    for j in range(2 if abs(i - 4) < 4 else 1):
        p = GC + A(sin(a) * (1.35 - .10 * j), -cos(a) * (1.35 - .10 * j), .28 + .46 * j)
        n = f'fx_wall{len(GP)}'
        puff(n, p, .34 - .04 * j + .03 * (i % 2), 30 + i + 9 * j); GP.append((n, p, a, j))
for k, (z0, R, c0) in enumerate(((.03, 1.05, VIO), (.55, 1.22, L2), (1.02, 1.16, VIO), (1.48, 1.04, L2), (1.92, .86, VIO))):      # whirling light
    n = fxb(f'fx_whirl{k}', GC + A(0, 0, z0))
    for b0 in (0, pi):
        a = np.linspace(b0, b0 + 2.5, 34); e = np.linspace(0, 1, 34)
        P = GC + np.stack([cos(a) * R, sin(a) * R, z0 + .16 * e], 1)
        m.add(band(P, UP if not k else A(0, 0, 1), .075 * sin(pi * e) ** .6 + .004, c0, '#ffffff', .95), n)


# ================================================================ posture and moves
def pose(p, hand, along, palm, left, pole=(-.8, .6, -.4), lpole=(.9, .5, -.4), wl=None):
    m.hold(p, -1, hand, along, palm, pole)
    m.place(p, 'arm.L', left, lpole, wl)
    return p


def ride(p, yaw, x=0.0, y=0.0, tilt=0.0):
    """Carry a whole pose: turn it by yaw degrees, lean it, and set it down at x, y (metres)."""
    q = quat((0, tilt, yaw)); o = Vector((x, y, 0))
    out = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    out['root'] = dict(rot=(0, tilt, yaw), loc=(x, y, 0))
    r_ = Vector(m.bones['root'][0])
    out['_ik'] = {l: (tuple(q @ (Vector(t) - r_) + r_ + o), tuple(q @ Vector(po))) for l, (t, po) in p['_ik'].items()}
    return out


HIP = m.M(A(.200, -.035, .965)) + A(.045, 0, 0) * U
READY = pose(m.stand(-1, 0, 1.55, 8, arms=.62), (-.60, -.30, 1.16), (1, -.30, .05), (.25, 1, 0), HIP, (-.9, .5, -.2), (1, .75, -.1))
m.stance(READY)
BREATH = pose(m.stand(-1, 2, 1.55, -5, arms=.62), (-.605, -.31, 1.185), (1, -.30, .05), (.25, 1, 0), HIP + A(0, 0, .02), (-.9, .5, -.2), (1, .75, -.1))
BREATH['hips']['loc'] = (-.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.5, -5, -6); BREATH['head'] = (-4, 2, -6)
turn_ = lambda a, w: [a._set('tyre' + n, Quaternion(Vector((1, 0, 0)), math.radians(w))) for n in ('.L', '.R')]
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 70), loop=True, step=3)

ATT, HIT = 78, 38
CAST, CATCH = 33, 50
LOW = pose(m.fight(1, .62, 1.12, 30, 12), (-.62, .10, 1.02), (.2, -.75, .65), (.6, .3, 0), (.62, -.62, 1.28), (-.8, .6, -.2), (.9, .3, -.6))
WIND = pose(m.fight(1, .58, 1.18, 48, 6), (-.66, .36, 1.42), (.1, -.5, .9), (.75, .5, .1), (.40, -.86, 1.42), (-.9, .5, .1), (.9, .2, -.6))
THROW = pose(m.fight(1, .66, 1.22, -18, 18), (.16, -.98, 1.42), (-.35, .25, .9), (.2, -1, .1), (.70, .10, 1.16), (-.8, .1, -.5), (.8, .8, -.2))
AFTER = pose(m.fight(1, .55, 1.15, -8, 12), (.02, -.92, 1.46), (-.30, .25, .9), (.2, -1, .1), (.68, .06, 1.14), (-.8, .2, -.5), (.8, .8, -.2))
face = lambda q: math.degrees(math.atan2(TG[0] - q[0], -(TG[1] - q[1])))
P = {}
for f, k in ((6, 0), (9, .06), (12, .20), (15, .40), (18, .60), (21, .77), (24, .90), (27, .97)):
    q = way(k)
    P[f] = ride(LOW, face(q) * min(1, k * 2.2) + 26 * sin(pi * k), *q, tilt=-13 * sin(pi * min(1, k * 1.05)))
q1 = way(1.0); y1 = face(q1)
P[31] = ride(WIND, y1, *q1); P[34] = ride(THROW, y1, *q1); P[42] = ride(AFTER, y1, *q1); P[CATCH] = ride(AFTER, y1, *q1)
for f, k in ((56, .90), (60, .66), (64, .38), (68, .12), (71, 0)):
    q = way(k)
    P[f] = ride(LOW, face(q) * min(1, k * 2.2) - 20 * sin(pi * k), *q, tilt=9 * sin(pi * k))
K = m.blink({}, 47)
for i, n in enumerate(MARK):
    s0 = 8 + 2 * i
    show(K, n, (s0, .1), (s0 + 2, 1.0), (40, 1.0), (47 + i, (1, 1, 1)), (51 + i, 0))
for i, (p, o) in enumerate(PUFF):
    s0 = 9 + int(2.6 * i)
    show(K, f'fx_smoke{i}', (s0, .15, tuple(-o * .25)), (s0 + 5, 1.0, (0, 0, 0), (0, 0, 20)), (s0 + 14, 1.12, tuple(o * .16 + A(0, 0, .10)), (0, 0, 50)), (s0 + 25, 0, tuple(o * .36 + A(0, 0, .36)), (0, 0, 95)))
show(K, 'fx_trail', (CAST, .3), (HIT - 2, 1.0), (HIT + 4, 1.1), (CATCH - 4, .9), (CATCH, 0))
show(K, 'fx_cut', (HIT - 2, .2, (0, 0, 0), (0, 0, 0)), (HIT + 2, 1.05, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.15), (HIT + 10, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 6, .85), (HIT + 11, 0))
show(K, 'fx_halo', (HIT, .2), (HIT + 6, 1.2), (HIT + 10, 1.45), (HIT + 13, 0))
show(K, 'fx_halo2', (HIT + 1, .15), (HIT + 8, 1.2), (HIT + 12, 1.4), (HIT + 15, 0))
for i, d in enumerate(SPARK):
    e = .9 + .3 * (i % 3)
    show(K, f'fx_spark{i}', (HIT, .3, (0, 0, 0)), (HIT + 6, 1.2, tuple(d * 1.2 * e)), (HIT + 12, .9, tuple(d * 1.7 * e - A(0, 0, .15))), (HIT + 17, 0, tuple(d * 2.0 * e - A(0, 0, .5))))
cv = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))
FLAT = Vector(RN).rotation_difference(Vector(unit(A(0, -.42, .90))))


def fly(a, f):
    turn_(a, cv(f, {0: 0, 6: 0, 27: 900, 40: 980, 52: 980, 71: 1440, ATT: 1440}))
    w = cv(f, {0: 0, CAST: 0, CAST + 2: 1, CATCH - 2: 1, CATCH: 0, ATT: 0})
    if w > 1e-3:
        h0, q0 = a.at('ring', RC), a.d('ring').to_quaternion()
        h = Vector([cv(f, {CAST: h0[i], HIT: TG[i], HIT + 5: (TG + A(-.75, -.10, .05))[i], CATCH: h0[i]}) for i in range(3)]) if False else None
        s0 = Vector((*q1, 0)); t = Vector(TG)
        k = cv(f, {CAST: 0, HIT: 1, HIT + 5: 1.32, CATCH: 0})
        d = t - h0
        side_ = Vector((-d.y, d.x, 0)).normalized()
        pos = h0 + d * k + side_ * (.55 * math.sin(pi * min(1, max(0, (f - HIT) / (CATCH - HIT)))) if f > HIT else 0)
        spin_ = Quaternion(Vector(unit(A(0, -.42, .90))), math.radians(cv(f, {CAST: 0, CATCH: 1500}))) @ FLAT
        a.put('ring', h0.lerp(pos, w), q0.slerp(spin_, w))


m.play('attack', ATT, P, K, fly, hit=HIT)

DEF, GA, GB = 68, 14, 48
SPIN = pose(m.fight(1, .50, .85, 20, 4), (-.60, -.36, 1.34), (.35, -.75, .55), (.6, .55, 0), (.58, -.42, 1.36), (-.9, .5, -.3), (.9, .4, -.5))
ang = lambda f: 720 * float(smoothstep(f, 5, 52)) if False else cv(f, {0: 0, 5: -14, 14: 130, 44: 640, 54: 724, DEF: 720})
P = {}
for f in range(6, 58, 2):
    P[f] = ride(SPIN, ang(f), 0, .05 + .16 * math.exp(-((f - 31) / 4) ** 2))
P[60] = ride(SPIN, 720, 0, .03)
READY2 = ride(READY, 720)
P[DEF] = READY2
K = m.blink({}, 30)
for n, p, a, j in GP:
    i = abs(math.degrees(a)) / 21
    s0 = int(6 + i * .8 + 3 * j)
    o = A(sin(a), -cos(a), 0)
    show(K, n, (s0, .15, tuple(-o * .7 - A(0, 0, .15 + .3 * j))), (s0 + 7, 1.0, (0, 0, 0), (0, 0, 35)), (30, 1.08, (0, 0, .03), (0, 0, 60)), (33, .95, tuple(-o * .10), (0, 0, 66)), (GB, 1.0, (0, 0, .06), (0, 0, 95)), (GB + 8 + int(i), 0, tuple(o * .35 + A(0, 0, .35)), (0, 0, 130)))
for k in range(5):
    show(K, f'fx_whirl{k}', (6 + k, .3, (0, 0, 0), (0, 0, 0)), (12 + k, 1.0, (0, 0, 0), (0, 0, 130)), (28, 1.0, (0, 0, 0), (0, 0, 420)), (32, 1.10, (0, 0, 0), (0, 0, 500)), (GB, 1.0, (0, 0, 0), (0, 0, 800)), (GB + 7, .2, (0, 0, .1), (0, 0, 920)), (GB + 8, 0))
m.play('defend', DEF, P, K, lambda a, f: turn_(a, cv(f, {0: 0, 5: 0, 14: 360, GB: 1700, 58: 1800, DEF: 1800})), guard=(GA, GB))

# ---- summon: she slides in through a full turn on burning tyres while the wheel circles her; it comes to her hand and she stands
SUM, GRAB = 62, 40
REACH = pose(m.stand(-1, 0, 1.55, 14, arms=.62), (-.52, -.62, 1.92), (.25, -.30, .92), (.35, -1, 0), (.52, -.02, 1.02), (-.9, .4, -.3), (1, .5, -.2))
REACH['chest'] = (-6, -4, -10); REACH['head'] = (-8, 3, -14)
P = {}
for f in range(0, 31, 3):
    k = float(smoothstep(f, -6, 31)); r_ = 1.0 - k
    P[f] = ride(LOW, -400 * r_, .95 * sin(2.6 * r_) * r_ ** .4, .70 * r_, tilt=-10 * sin(pi * min(1, r_ * 1.05)))
P[35] = LOW; P[GRAB] = REACH; P[GRAB + 5] = REACH; P[SUM] = READY
K = m.blink({}, 54)
for f_, v in ((0, .06), (18, .06), (25, 1.25), (36, 1.0)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for i, (n, p, a, j) in enumerate(GP):
    if j:
        continue
    b = 2 * pi * i / len(GP) * 1.0; e = A(sin(b), -cos(b), 0); o = e * 1.05 + A(0, 0, .16) - p; s0 = 2 + int(1.1 * i)
    show(K, n, (s0, .1, tuple(o - e * .45)), (s0 + 8, .72, tuple(o), (0, 0, 40)), (s0 + 18, .78, tuple(o + e * .18 + A(0, 0, .08)), (0, 0, 80)), (s0 + 29, 0, tuple(o + e * .4 + A(0, 0, .35)), (0, 0, 120)))
for k in range(5):
    show(K, f'fx_whirl{k}', (8 + 2 * k, .2, (0, 0, 0), (0, 0, -300)), (18 + 2 * k, .95, (0, 0, 0), (0, 0, -60)), (28 + k, .85, (0, 0, 0), (0, 0, 180)), (36 + k, .15, (0, 0, .1), (0, 0, 330)), (37 + k, 0))
o = A(-.52, -.70, 1.75) - TG
show(K, 'fx_star', (GRAB - 2, .1, tuple(o)), (GRAB + 1, .55, tuple(o)), (GRAB + 7, 0, tuple(o)))
show(K, 'fx_halo', (GRAB - 1, .1, tuple(o)), (GRAB + 6, .85, tuple(o)), (GRAB + 11, 0, tuple(o)))
show(K, 'fx_trail', (2, .4), (8, 1.0), (GRAB - 5, 1.0), (GRAB, 0))


def orbit(a, f):
    turn_(a, cv(f, {0: 0, 30: 1300, 38: 1440, SUM: 1440}))
    w = cv(f, {0: 1, GRAB - 7: 1, GRAB: 0, SUM: 0})
    if w > 1e-3:
        h, q0 = a.at('ring', RC), a.d('ring').to_quaternion()
        t = math.radians(cv(f, {0: 0, 14: 260, GRAB: 700}) - 100)
        R = cv(f, {0: .5, 12: 1.25, GRAB - 8: 1.15, GRAB: .8})
        a.put('ring', h.lerp(Vector((cos(t) * R, sin(t) * R, cv(f, {0: .55, 16: 1.15, GRAB: 1.75}))), w), q0.slerp(Quaternion(Vector(unit(A(0, -.42, .90))), math.radians(cv(f, {0: 0, GRAB: 1300}))) @ FLAT, w))


m.play('summon', SUM, P, K, orbit)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', -150, 25), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=15, pitch=-8, zoom=1.04), ao=.35)

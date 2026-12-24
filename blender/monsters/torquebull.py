"""Torquebull, Redline King: a mountain of a man sealed in lime car lacquer with two black racing stripes and chrome trim. A bull's helmet with chrome
horns and a grille for a mouth, tyres on chrome rims for shoulders, a supercharger with intakes on his back whose exhausts sweep out like a mane, a rev
counter that climbs into the red, and a crankshaft for a hammer.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *

human.Form.__init__.__defaults__ = (84, 48)                               # a coarser helmet surface leaves triangles for the engine
_line = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _line(s, P, N, W, closed, n, step or (.085 if isinstance(s, human.Form) else .16) * s.U)

m = Human('torquebull', 'Torquebull, Redline King', H=3.5, build=dict(mix=1.22, wide=1.40, legs=.93, jaw=1.0, heads=7.3, arm=1.12), deck='Racer', type='Machine', attribute='WIND', level=8, atk=3100, defense=1900,
          accent='#c6e61e', range='melee', reach=3.75,
          lore='He won the crown of the long road in a single race and has never lifted his foot since. '
               'Those who hear eight cylinders in the dark step aside; the others are remembered as a mark on the asphalt.')
U = m.U
L0, L1, L2, L3 = '#3c5404', '#93b80a', '#c6e61e', '#f1ff9c'              # racing lime
K0, K1 = '#0a0c0e', '#23272d'                                          # black lacquer, tyre rubber
C0, C1, CH = '#77818c', '#f3f7fa', '#dfe6ec'                            # chrome
RED, AMB = '#ff3a1c', '#ffb02e'
LACQ = 'gem'                                                           # car paint: a clear coat that mirrors the light

m.hands(left=150, right=150)
m.suit('#121518', lines=False)
lime = lambda t: ramp([(0, L0), (.5, L1), (1, L2)], np.clip(t, 0, 1))
black = lambda t: ramp([(0, K0), (1, K1)], np.clip(t, 0, 1))


def chrome(g, axis=(0, 0, 1)):
    n = g.normals()
    return g.paint(C1).tint(C0, smoothstep(-(n @ np.asarray(axis, float)), -.3, .9) * .8).use('metal')


def ringp(R, r, seg=40, sides=8):
    return ring(R, r, min(seg, 40), min(sides, 8), sharp=180)


def stripe(line, w, off, col=K0, back=False, mirror=True, mat=LACQ):
    """A flat raised stripe on the trunk through [(x, z), ...] in cm: clean edges, whatever the mesh below."""
    q = spline(np.array([(x, 0, z) for x, z in line], float), 6)
    for sx in ((1, -1) if mirror else (1,)):
        h = [m.spot(sx * x, z, back) for x, _, z in q]
        h = [a for a in h if a is not None]
        P, N, W = (np.array([a[i] for a in h]) for i in range(3))
        P, N, W = m._smooth_line(P + N * off * U, N, W, False, 8, .09 * U)
        k = np.linspace(0, 1, len(P))
        g = sweep(P, N, w * U * np.minimum(1, .45 + 5 * np.minimum(k, 1 - k)), .012 * U, .0, 12)
        g.paint(col).use(mat)
        m._put(g, np.vstack([np.repeat(W, 12, 0), W[:1], W[-1:]]))


def glow(g, c):
    return g.paint(c).use('glow:' + c)


# ================================================================ helmet: a bull with a chrome grille and two swept horns
F = m.helm((L0, L1, L2), eye=RED, trim=CH, slant=.50, slit=1.05, brow_=(C0, C1), crest=False, holes=False, mat=LACQ, keel=.03, muzzle=.13, jaw=.10, brow=.05)
F.shell(lambda c: lo(1.05 - np.abs(c.ax - 1.95), hi(c.z - 156.6 - .2 * c.ax, (c.aa - 2.2) * 9), c.z - 143), .050, lambda c: black((c.z - 144) / 20), None, mat=LACQ, relax=1, hides=False)
for i in range(7):                                                     # the grille: upright chrome bars in a dark mouth
    x = (i - 3) * 1.18
    P = [F.spot(x, z) for z in (142.9 + .18 * abs(x), 145.6, 148.4 - .10 * abs(x))]
    p, n = spline(np.array([a[0] for a in P]), 4), np.tile(unit(sum(a[1] for a in P)), (9, 1))
    m.add(cord(p + n * .078 * U, n, np.array([.5, .9, 1, 1, 1, 1, 1, .9, .5]) * .017 * U, .9, False, None, C1, 8), 'head')
F.shell(lambda c: (1 - np.sqrt((c.x / 4.9) ** 2 + ((c.z - 145.6) / 3.9) ** 2)) * 4, .062, K0, CH, trim_r=.016, mat='bone', relax=1, hides=False)
q_ = F.spot(0, 143.0)
m.add(chrome(ringp(.135 * U, .026 * U, 36, 10).scale(1, 1, 1).rot(78, 0, 0).move(*(q_[0] + A(0, -.105, -.10) * U))), 'head')
for q in (1, -1):
    base = m.HC + A(q * .36, -.02, .20) * U
    P = np.array([base, base + A(q * .34, -.02, .06) * U, base + A(q * .74, -.12, .20) * U, base + A(q * .96, -.42, .46) * U, base + A(q * .90, -.78, .72) * U, base + A(q * .78, -.96, .88) * U])
    m.add(chrome(rod(P, np.array([.170, .165, .145, .108, .062, .030]) * U, 22, 5)), 'head')
    d = unit(P[1] - P[0])
    m.add(lathe([(.17 * U, -.05 * U), (.225 * U, -.04 * U), (.235 * U, .03 * U), (.205 * U, .10 * U), (.16 * U, .11 * U)], 32, 2, 180).aim(base + d * .10 * U, d, UP).paint(K1).use(LACQ), 'head')
    for k in (.30, .44):
        S_ = spline(P, 10)
        j = int(k * (len(S_) - 1)); t = unit(S_[j + 1] - S_[j - 1])
        rr = np.interp(k, np.linspace(0, 1, 6), [.170, .165, .145, .108, .062, .030]) * U
        m.add(ringp(rr * 1.02, .016 * U, 24, 6).aim(S_[j], t, UP).paint(L1).use(LACQ), 'head')
m.gorget((K0, K1), 2, CH, high=140.0, wide=1.16, mat=LACQ, point=3.0)

# ================================================================ breastplate: a car's bonnet with two stripes
bust = lambda c: 131.5 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.35
hood_ = lambda c: lo(bust(c) - 1.6, c.z - 111.5 + .16 * np.maximum(11 - c.ax, 0) ** 1.15, 18.5 - c.ax, -c.y + 1)
m.shell(hood_, .060, lambda c: lime((c.z - 108) / 22 - .35 * smoothstep(c.ax, 8, 17)), CH, mat=LACQ, double=True, relax=10,
        lift=lambda c: .050 * smoothstep(c.ax, 5.6, 3.6) * smoothstep(c.z, 109, 116) + .03 * smoothstep(np.abs(c.ax - 9), 5, 1) * smoothstep(c.z, 112, 118))
m.shell(lambda c: lo(c.z - 107.6 + .16 * np.maximum(11 - c.ax, 0) ** 1.15, 116.5 - c.z - .16 * np.maximum(11 - c.ax, 0) ** 1.15, 19 - c.ax, 1 - c.y), .042, lambda c: black((c.z - 104) / 12), CH, mat=LACQ, trim_r=.010, relax=8)
stripe([(3.6, 128.5), (3.6, 122), (3.5, 116), (3.3, 111.5)], .115, .102)
tail_ = lambda c: lo(bust(c) - 1.6, c.z - 104, 19 - c.ax, c.y - 1)
m.shell(tail_, .060, lambda c: lime(.15 + (c.z - 104) / 28), CH, mat=LACQ, double=True, relax=8)
stripe([(4.0, 128.5), (4.0, 120), (3.6, 112), (3.4, 105.5)], .125, .072, back=True)
for k in range(3):                                                     # belly: overlapping bands like a radiator
    f_ = lambda c, k=k: lo(c.z - (96.5 + 4.6 * k) + .16 * np.maximum(9 - c.ax, 0), (102.6 + 4.6 * k) - c.z - .16 * np.maximum(9 - c.ax, 0), c.trunk + 2, 1 - c.y)
    m.shell(f_, .040 + .008 * k, (lambda c: black(.5 - c.y / 30)) if k != 1 else (lambda c: lime(.62 - c.y / 60 - .4 * smoothstep(c.ax, 6, 14))), CH, mat=LACQ, trim_r=.008, relax=6)
for q in (1, -1):                                                      # side scoops on the chest: three louvres each
    for k in range(3):
        L_ = [(q * (9.4 + .5 * k), 121.4 - 3.0 * k), (q * 12.0, 121.8 - 3.0 * k), (q * (14.6 - .4 * k), 122.9 - 3.0 * k)]
        stripe(L_, .046, .092, K0, mirror=False, mat='bone')
        m.draw([(x, z + .75) for x, z in L_], off=.098, r=.014, col=CH)


def horns(p, n, R, bone, up=UP):
    """The badge of the king: a chrome ring, two horns and a red line under them."""
    G = lambda g: m.add(g.aim(p, n, -np.asarray(up, float)), bone)
    G(lathe([(0, 0), (R, 0), (R * 1.06, R * .10), (R * .98, R * .20), (R * .84, R * .14), (0, R * .14)], 32, 2, 180).paint('#07090a').use('cloth'))
    G(chrome(ringp(R * .98, R * .085, 44, 10).move(0, 0, R * .14), UP))
    for q in (1, -1):
        G(chrome(rod(np.array([(0, -.30, .20), (q * .26, -.20, .24), (q * .56, .02, .24), (q * .56, .34, .22), (q * .40, .56, .20)]) * R, np.array([.15, .15, .125, .085, .03]) * R, 14, 5), UP))
    G(glow(rod(np.array([(-.34, -.56, .20), (0, -.60, .22), (.34, -.56, .20)]) * R, .05 * R, 10, 4), RED))


p_, n_, w_ = m.spot(0, 121.5)
horns(p_ + n_ * .135 * U, unit(n_ + A(0, 0, .15)), .30 * U, 'chest')

# ================================================================ arms and legs
m.shell(lambda c: lo((c.up - .30) * 29, (.90 - c.up) * 29, c.arm + 1.5), .040, lambda c: lime(1 - c.up), CH, mat=LACQ)
m.shell(lambda c: lo((c.fo - .10) * 24, (1.02 - c.fo) * 24, c.arm), .058, lambda c: lime(1.05 - c.fo), CH, mat=LACQ, double=True, lift=lambda c: .085 * smoothstep(c.fo, .70, .16))
m.shell(lambda c: lo((c.fo - .56) * 24, (.80 - c.fo) * 24, c.arm), .078, lambda c: black(1 - c.fo), None, mat=LACQ, hides=False, sink=.02)
m.shell(lambda c: lo((c.fo - 1.03) * 24, (1.36 - c.fo) * 24, c.arm), .034, lambda c: black(1.5 - c.fo), CH, mat=LACQ, trim_r=.008)
m.shell(lambda c: lo((c.th - .12) * 40, (.86 - c.th) * 40, c.leg + 3), .034, lambda c: black(1 - c.th), CH, mat=LACQ, trim_r=.009)
m.shell(lambda c: lo((c.th - .22) * 40, (.78 - c.th) * 40, c.leg + 3, 6.5 * (cos(np.arctan2(c.x * c.q - 8.5, -c.y) - .55) - .05) - 14 * np.abs(c.th - .5) ** 2), .066, lambda c: lime(1.15 - c.th - .3 * smoothstep(c.y, -3, 6)), CH, mat=LACQ, double=True, relax=6)
m.shoes(K0, '#1a1d21', heel=.12, toe=L1, trim=CH, shaft=.25)
m.shell(lambda c: lo((c.sh - .10) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.94 - c.sh) * 37, c.leg), .062, lambda c: lime(1.05 - c.sh), CH, mat=LACQ, double=True, lift=lambda c: .035 * smoothstep(c.sh, .5, .9))
for q in (1, -1):
    s_ = '.L' if q > 0 else '.R'
    for a_ in (-.34, .34):                                              # twin stripes run on down thigh and shin
        for nm, t0, t1, of in (('thigh', .30, .72, .084), ('shin', .22, .90, .080)):
            t = np.linspace(t0, t1, 14)
            Q = m.limb(nm + s_, t, np.full(14, a_ * (.62 if nm == 'thigh' else .8) + (.38 if nm == 'thigh' else 0)), np.full(14, of * U))
            ax_ = (m.P[m.LIMB[nm][0]] * [q, 1, 1] + np.outer(t, (m.P[m.LIMB[nm][1]] - m.P[m.LIMB[nm][0]]) * [q, 1, 1]))
            m.add(sweep(Q, (Q - ax_).mean(0), .066 * U, .014 * U, 0, 8, 0).paint(K0).use(LACQ), nm + s_)
    # a heavy round toe and an instep plate over the boot
    an_, to_ = m.P['ankle'] * [q, 1, 1], m.P['toe'] * [q, 1, 1]
    fd = unit((to_ - an_) * [1, 1, 0]); L_ = np.linalg.norm((to_ - an_)[:2])
    G_ = lambda a_, z_: an_ * [1, 1, 0] + fd * a_ * L_ + UP * z_ * U
    t_ = ball((.200 * U, .330 * U, .150 * U), 24, 12); t_.v[:, 2] = np.maximum(t_.v[:, 2], -.075 * U)
    t_.col[:, :3] = black(.3 + t_.v[:, 2] / (.15 * U))
    m.add(t_.rot(0, 0, math.degrees(math.atan2(fd[0], -fd[1]))).move(*G_(.90, .115)).use(LACQ), 'foot' + s_)
    for k_, (a0, z0, a1, z1, w_) in enumerate(((.06, .37, .74, .235, .44), (-.10, .47, .34, .345, .38))):
        d_ = G_(a1, z1) - G_(a0, z0); u_ = unit(np.cross(np.cross(fd, UP), fd) + fd * .4)
        g = petal(G_(a0, z0), d_, u_, np.linalg.norm(d_) * 1.1, w_ * U, 8, bud(11, .1, .8, .5), .034 * U, -.55, 16, 12)
        g.paint(K1 if k_ else L1); m.add(g.use(LACQ), 'foot' + s_)
    # headlamps for knees
    o = m.limb('shin' + s_, np.array([.06]), np.array([0.]), np.array([.070 * U]))[0]
    G = lambda g, b='shin' + s_: m.add(g.aim(o, unit(FRONT + UP * .10), UP), b)
    G(lathe([(0, -.14 * U), (.24 * U, -.12 * U), (.275 * U, .0), (.260 * U, .085 * U), (.215 * U, .10 * U), (.200 * U, .05 * U), (0, .03 * U)], 40, 2, 180).paint(L1).use(LACQ))
    G(chrome(ringp(.222 * U, .030 * U, 44, 10).move(0, 0, .095 * U), UP))
    G(lathe([(0, .125 * U), (.10 * U, .112 * U), (.17 * U, .080 * U), (.195 * U, .05 * U)], 32, 2, 180).paint('#ffc23a').use('glow:#ffc23a'))
    G(lathe([(0, .146 * U), (.055 * U, .138 * U), (.085 * U, .118 * U)], 18, 1, 180).paint('#fffbe6').use('glow:#ffffff'))
    G(chrome(rod(np.array([(-.20 * U, 0, .125 * U), (0, 0, .150 * U), (.20 * U, 0, .125 * U)]), .022 * U, 10, 3), UP))
    # chrome side pipes on the forearms
    for k in range(3):
        t = np.linspace(.20, .74, 9)
        Q = m.limb('fore' + s_, t, np.full(9, q * 1.15 + .36 * (k - 1) + (0 if q > 0 else pi * 0)), np.full(9, .0))
        Q = Q + (Q - (m.P['elbow'] * [q, 1, 1] + np.outer(t, (m.P['wrist'] - m.P['elbow']) * [q, 1, 1]))) * .30 + A(q * .05, 0, 0) * U
        m.add(chrome(rod(Q, .044 * U, 10, 1)), 'fore' + s_)

# ================================================================ hips: belt, rev counter, side panels and a short coat tail
m.skirt(100, 3.25, .95, gap=2.5, pleats=5, line=False, col=(L0, L1), trim=CH, inside=K0, off=.10, deep=.05, nb=12, seg=98, mat='cloth',
        hem=lambda a: 1 - .16 * abs(sin(abs(a) * 2.5)))
g = max((x for x in m.parts if x.mat == 'cloth'), key=lambda x: len(x.v))     # the two stripes run on down the coat tail
out_ = g.normals()[:, 1] > -.2
g.tint(K0, smoothstep(np.abs(np.abs(g.v[:, 0]) / U - .27 - .10 * smoothstep(g.v[:, 2], 2.0, .6)), .17, .13) * (g.v[:, 1] > 0) * out_)
m.belt(101.0, .15, .080, K0, CH, thick=.045, mat=LACQ)
for i, aa in enumerate((-.62, .62, -1.25, 1.25)):
    o = m.torso(np.array([aa]), 100.0, np.array([.17 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    L = (.92, .92, 1.12, 1.12)[i]
    g = petal(o, -UP + r_ * .30, r_, L * U, .62 * U, 8, bud(11, .15, .86, .45), .036 * U, -.16, 18, 10, 0)
    g.col[:, :3] = lime(.95 - .7 * g.t); g.tint(K0, smoothstep(np.abs(np.abs(g.u) - .26), .13, .09) * g.top)
    m.add(g.use(LACQ), b)
    e = petal(o - r_ * .012 * U, -UP + r_ * .30, r_, (L + .035) * U, .68 * U, 8, bud(11, .15, .86, .45), .030 * U, -.16, 12, 10, 0)
    m.add(e.paint(CH).use('metal'), b)


def dial(p, n, R, bone, needle=None, up=UP):
    """A rev counter: black face, lime ticks, a red zone, a needle on its own bone. Returns the axis of the needle."""
    n = unit(n)
    Y = unit(up - n * (np.asarray(up) @ n)); X = np.cross(Y, n)
    G = lambda g, b=bone: m.add(g.aim(p, n, -np.asarray(up, float)), b)
    G(lathe([(0, -.10 * R), (R * 1.10, -.10 * R), (R * 1.16, .06 * R), (R * 1.08, .20 * R), (R * .96, .20 * R), (R * .92, .08 * R), (0, .08 * R)], 48, 2, 180).paint(CH).use('metal'))
    G(lathe([(0, .100 * R), (.92 * R, .095 * R)], 48).paint(K0).use('bone'))
    at = lambda k: math.radians(225 - 270 * k)
    for i in range(9):
        a = at(i / 8)
        d = A(cos(a), sin(a), 0)
        g = tube(np.array([d * R * .66, d * R * .84]) + A(0, 0, .13 * R), (.040 if i % 2 else .055) * R, 6, 1, 'flat', sharp=180)
        G(glow(g, RED if i >= 6 else '#d8ff3a'))
    a = np.linspace(at(.74), at(1.0), 12)
    G(glow(rod(np.stack([cos(a) * R * .50, sin(a) * R * .50, 0 * a + .13 * R], 1), .045 * R, 8, 1), RED))
    b = bone
    if needle:
        c = p + n * .16 * R
        m.bone(needle, c, c + Y * R * .8, bone); b = needle
    a = at(.18)
    G(glow(rod(np.array([(-cos(a) * R * .16, -sin(a) * R * .16, .19 * R), (cos(a) * R * .74, sin(a) * R * .74, .19 * R)]), np.array([.055, .022]) * R, 10, 1), '#ffffff'), b)
    G(chrome(ball((.12 * R, .12 * R, .08 * R), 18, 10).move(0, 0, .20 * R), UP), b)
    return -n


o = m.torso(np.zeros(1), 101.0, np.array([.150 * U]))[0]
dial(o, FRONT, .200 * U, 'hips')

# ================================================================ the engine on his back
p_, n_, w_ = m.spot(0, 127.0, back=True)
EY = unit(A(0, 1, .55)); EZ = unit(np.cross(A(1, 0, 0), EY)); EZ = EZ if EZ[2] > 0 else -EZ
EO = p_ + A(0, .27, .16) * U
E_ = lambda x, y, z: EO + (A(1, 0, 0) * x + EY * y + EZ * z) * 1.16 * U
EM = lambda g: (setattr(g, 'v', EO + g.v @ np.array([A(1, 0, 0), EY, EZ]) * 1.16 * U), g)[1]
m.add(EM(block((1.18, .50, .92), (.92, .92), .10, 3).move(0, 0, 0)).paint(K1).use('metal'), 'chest')
for k in range(5):                                                     # cooling ribs round the block
    m.add(EM(chrome(block((1.26, .56 - .012 * k, .055), 1, .024, 1).move(0, .0, -.36 + .18 * k), UP)), 'chest')
for q in (1, -1):                                                      # rocker covers
    m.add(EM(block((.30, .30, .98), (.8, .8), .09, 3).rot(0, 0, -q * 20).move(q * .62, .16, 0)).paint(L1).use(LACQ), 'chest')
    for k in range(3):
        m.add(EM(chrome(ball((.040, .040, .040), 8, 5).move(q * .67, .325, -.30 + .30 * k), UP)), 'chest')
INT = []
for q in (1, -1):                                                      # six intake trumpets, wide open to the sky
    for k in range(3):
        c = E_(q * .235, .24, -.29 + .29 * k); d = unit(EY + EZ * .10 + A(q * .16, 0, 0))
        m.add(chrome(lathe([(.075 * U, 0), (.075 * U, .20 * U), (.088 * U, .28 * U), (.135 * U, .35 * U), (.150 * U, .355 * U), (.140 * U, .335 * U), (.085 * U, .26 * U), (.062 * U, .18 * U), (0, .17 * U)], 20, 1, 180)).aim(c, d, UP), 'chest')
        m.add(lathe([(0, .185 * U), (.060 * U, .185 * U), (.050 * U, .20 * U), (0, .205 * U)], 20, 1, 180).paint(RED).use('glow:' + RED).aim(c, d, UP), 'chest')
        INT.append((c + d * .36 * U, d))
PIPE = []
for q in (1, -1):                                                      # four exhausts a side, swept back like a mane
    for k, (dx, dy, dz, rr) in enumerate(((1.02, 1.30, 1.18, .100), (1.52, 1.36, .66, .104), (1.66, 1.34, .02, .100), (1.42, 1.24, -.58, .092))):
        s0 = E_(q * .60, .06, .33 - .22 * k); e0 = EO + A(q * dx, dy, dz) * U
        c0, c1 = s0 + A(q * (dx - .60) * .95, .04, .10 * dz) * U, s0 + A(q * (dx - .62) * 1.25, dy * .42, dz * .55) * U
        t_ = np.linspace(0, 1, 9)[:, None]
        P = (1 - t_) ** 3 * s0 + 3 * t_ * (1 - t_) ** 2 * c0 + 3 * t_ ** 2 * (1 - t_) * c1 + t_ ** 3 * e0
        g = rod(P, rr * U, 12, 2)
        chrome(g)
        h_ = smoothstep(np.linalg.norm(g.v - P[-1], axis=1), .62 * U, .02 * U)
        g.tint('#c98a3a', smoothstep(h_, .1, .45) * .8); g.tint('#5a55c8', smoothstep(h_, .5, .95) * .8)
        m.add(g, 'chest')
        d = unit(P[-1] - P[-2])
        m.add(chrome(lathe([(rr * U, -.10 * U), (rr * 1.30 * U, .0), (rr * 1.36 * U, .10 * U), (rr * 1.20 * U, .10 * U), (rr * .95 * U, -.02 * U), (0, -.03 * U)], 18, 1, 180)).aim(P[-1], d, UP), 'chest')
        m.add(lathe([(0, -.015 * U), (rr * .92 * U, -.015 * U), (0, .01 * U)], 18).paint(AMB).use('glow:' + AMB).aim(P[-1], d, UP), 'chest')
        PIPE.append((P[-1] + d * .10 * U, d))
p_, n_, w_ = m.spot(0, 111.0, back=True)
NAX = dial(p_ + n_ * .16 * U, unit(n_ + UP * .45), .43 * U, 'chest', 'needle')

# ================================================================ shoulders: a tyre on a chrome rim under a lime wing
WH = {}


def wheel(q):
    n = '.L' if q > 0 else '.R'
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .30, .02, .26) * U
    ax = unit(A(q * .86, -.16, .52))
    R, w = .80 * U, .21 * U
    b = m.bone('wheel' + n, c, c + ax * .4 * U, 'chest')
    WH[q] = ax
    G = lambda g, bb=b: m.add(g.aim(c, ax, UP), bb)
    pf = [(R * .60, -w), (R * .72, -w * 1.12), (R * .90, -w * 1.02), (R * .985, -w * .74), (R, -w * .4), (R, w * .4), (R * .985, w * .74), (R * .90, w * 1.02), (R * .72, w * 1.12), (R * .60, w)]
    G(lathe(pf, 48, 1, 180).paint('#1b1e22').use('bone'))
    for i in range(20):                                                # tread: two rows of round-edged blocks, set like arrows
        for s_ in (1, -1):
            t = block((.155 * U, .036 * U, .150 * U), (.9, .9), .012 * U, 1).decimate(30).rot(0, s_ * 24, 0).move(0, 0, s_ * w * .46)
            a = 360 * (i + (0 if s_ > 0 else .5)) / 20
            t.v = t.v + A(0, -R * 1.005, 0)
            G(t.rot(0, 0, a).paint('#2b2f35').use('bone'))
    G(ringp(R * .80, .018 * U, 64, 6).scale(1, 1, .6).move(0, 0, w * 1.10).paint(L2).use('bone'))      # a lime line on the wall of the tyre
    G(chrome(lathe([(R * .50, w * .30), (R * .57, w * .95), (R * .635, w * 1.10), (R * .65, w * .98), (R * .61, w * .5), (R * .61, -w * .9)], 44, 1, 180), UP))
    G(lathe([(0, w * .30), (R * .50, w * .34), (R * .60, w * .62), (R * .615, w * .4), (0, -w * .8)], 40, 1, 180).paint('#121417').use('bone'))
    for i in range(5):                                                 # five twin spokes
        for s_ in (1, -1):
            a = 2 * pi * i / 5
            d0, d1 = a + s_ * .30, a + s_ * .16
            P = np.array([(cos(d0) * R * .16, sin(d0) * R * .16, w * 1.08), (cos(d1) * R * .38, sin(d1) * R * .38, w * 1.02), (cos(d1) * R * .59, sin(d1) * R * .59, w * .92)])
            g = sweep(spline(P, 2), UP, np.linspace(.060, .046, 5) * U, .036 * U, 0, 10)
            G(chrome(g, UP))
    G(chrome(lathe([(R * .24, w * .5), (R * .25, w * .95), (R * .20, w * 1.20), (0, w * 1.22)], 28, 2, 180), UP))
    G(lathe([(R * .125, w * 1.16), (R * .10, w * 1.32), (0, w * 1.38)], 20, 2, 180).paint(RED).use('glow:' + RED))
    # the wing above it, fixed to the chest: a band of car body with a rolled lip
    f = np.linspace(0, 1, 30)
    Z = unit(UP - ax * ax[2]); Xw = np.cross(Z, ax)
    an = np.radians(np.linspace(-78, 78, 30))
    Rf = R * 1.17
    P = c - ax * w * .15 + np.outer(cos(an) * Rf, Z) + np.outer(sin(an) * Rf, Xw)
    N = np.outer(cos(an), Z) + np.outer(sin(an), Xw)
    wd = w * 1.30 * (.80 + .20 * sin(pi * f))
    g = sweep(P, N, wd, .030 * U, -.10, 18, 0, True, .8)
    g.col[:, :3] = lime(.45 + .55 * sin(pi * g.t))
    m.add(g.use(LACQ), 'chest')
    S = np.cross(np.gradient(P, axis=0) / np.linalg.norm(np.gradient(P, axis=0), axis=1)[:, None], N)
    for s_ in (1, -1):
        m.add(cord(P + S * (wd * s_)[:, None] - N * (.045 * wd)[:, None], N, .024 * U, 1, False, None, CH, 6), 'chest')
    for s_ in (1, -1):
        t_ = slice(1, 29)
        m.add(sweep(P[t_] + S[t_] * (wd[t_] * s_ * .36)[:, None] + N[t_] * .030 * U, N[t_], .052 * U, .010 * U, 0, 8).paint(K0).use(LACQ), 'chest')
    g = rod(np.array([c - ax * w * 2.2, c + ax * w * .1]), .14 * U, 18, 2)
    m.add(g.paint(K1).use('metal'), 'chest')


for q in (1, -1):
    wheel(q)

# ================================================================ the hammer: a crankshaft on a long chrome haft
g_, ax, pn = m.grip[-1]
side = unit(np.cross(ax, pn))
B = lambda x, y, z: g_ + (side * x + pn * y + ax * z) * U
Fm = lambda *q: np.array([B(*x) for x in q])
HZ = 2.50                                                              # from the fist to the middle of the head
m.bone('hammer', B(0, 0, .2), B(0, 0, HZ), 'hand.R')
H = lambda g, b='hand.R': m.add(g, b)
H(chrome(rod(Fm((0, 0, -.62), (0, 0, HZ - .10)), .062 * U, 18, 6)))
H(rod(Fm((0, 0, -.42), (0, 0, 1.36)), .078 * U, 18, 6).paint('#16181b').use('skin'))
for z0, z1 in ((-.40, .38), (.64, 1.34)):                              # wound grip, lime cord
    h = np.linspace(0, 1, 44)
    H(cord(g_ + (np.outer(.080 * cos(h * 34), side) + np.outer(.080 * sin(h * 34), pn) + np.outer(z0 + (z1 - z0) * h, ax)) * U, np.outer(cos(h * 34), side) + np.outer(sin(h * 34), pn), .012 * U, 1, False, None, L1, 4, 'skin'))
for z in (-.46, .50, 1.42, 2.0):
    H(chrome(lathe([(.06 * U, -.06 * U), (.115 * U, -.045 * U), (.125 * U, 0), (.115 * U, .045 * U), (.06 * U, .06 * U)], 20, 1, 180)).aim(B(0, 0, z), ax, pn))
H(chrome(ball((.13 * U, .13 * U, .15 * U), 24, 14)).aim(B(0, 0, -.68), ax, pn))
# the head lies across the haft, along `pn` (the way the fist strikes)
HA = pn
HC_ = B(0, 0, HZ)
BG = 1.22
J = lambda t, a, r: HC_ + (HA * t + (side * sin(a) + ax * cos(a)) * r) * BG * U
for t0, t1, a, r in ((-1.02, -.74, 0, 0), (-.56, -.28, 0, .24), (-.14, .14, 0, 0), (.28, .56, pi, .24), (.74, 1.02, 0, 0)):      # journals and pins
    H(chrome(rod(np.array([J(t0 - .06, a, r), J(t1 + .06, a, r)]), (.165) * U, 20, 1)))
for t, a in ((-.65, pi), (-.21, pi), (.21, 0), (.65, 0)):              # webs: big round counterweights, lime with a black stripe
    k = np.linspace(0, 2 * pi, 32, endpoint=False)
    R_ = .30 + .30 * smoothstep(cos(k - a), -.5, .8) - .02 * cos(2 * (k - a))
    o_ = [np.stack([R_ * s2 * sin(k), R_ * s2 * cos(k)], 1) for s2 in (.90, 1.0, 1.0, .90)]
    rows = [HC_ + (np.outer(np.full(32, t + dt), HA) + np.outer(o[:, 0], side) + np.outer(o[:, 1], ax)) * BG * U for o, dt in zip(o_, (-.085, -.055, .055, .085))]
    g = rings(rows, True)
    g.col[:, :3] = ramp([(0, '#2c3138'), (1, '#77818d')], np.clip(.5 + (g.normals() @ ax) * .5, 0, 1))
    H(g.use('metal'))
    H(cord(rows[1] * .5 + rows[2] * .5 + (rows[1] - rows[1].mean(0)) * .012, rows[1] - rows[1].mean(0), .030 * U, 1, True, None, CH, 6))
for s_ in (1, -1):                                                     # striking faces: a flange with six bolts and a red heart
    c_, d_ = J(s_ * 1.02, 0, 0), HA * s_
    H(lathe([(.17 * U, -.12 * U), (.42 * U, -.06 * U), (.52 * U, .02 * U), (.53 * U, .16 * U), (.48 * U, .235 * U), (.34 * U, .25 * U), (.30 * U, .20 * U), (0, .19 * U)], 44, 2, 180).paint(K1).use(LACQ).aim(c_, d_, ax))
    H(chrome(ringp(.505 * U, .036 * U, 40, 8).move(0, 0, .09 * U), UP).aim(c_, d_, ax))
    for i in range(6):
        a = 2 * pi * i / 6
        H(chrome(ball((.044 * U, .044 * U, .032 * U), 8, 5).move(.41 * U * cos(a), .41 * U * sin(a), .24 * U), UP).aim(c_, d_, ax))
    H(lathe([(0, .245 * U), (.10 * U, .238 * U), (.165 * U, .195 * U)], 22, 2, 180).paint(RED).use('glow:' + RED).aim(c_, d_, ax))
    H(ringp(.235 * U, .036 * U, 36, 8).move(0, 0, .215 * U).paint(L2).use(LACQ).aim(c_, d_, ax))

# ================================================================ effects
def fxb(n, p, d=UP, L=.4, parent='root'):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, parent)


TILT = unit((0, .87, .50)), (0, -.50, .87)                              # flat lights lie back, so both battle cameras see their face
SMK = ('#23282a', '#8f9a8c')


def puff(n, p, R, seed):
    """A round cloud of tyre smoke: a few smooth balls melted by colour, darker below."""
    rnd = np.random.default_rng(seed)
    gs = [ball((R, R, R * .8), 12, 8)] + [ball(R * rnd.uniform(.36, .60), 9, 5).move(*(unit(A(cos(a), sin(a), rnd.uniform(-.2, .8))) * R * rnd.uniform(.72, .95))) for a in np.linspace(0, 2 * pi, 7)[:-1] + seed]
    g = many(gs)
    g.col[:, :3] = ramp([(0, SMK[0]), (1, SMK[1])], smoothstep(g.v[:, 2], -R * 1.1, R * .8))
    fxb(n, p)
    m.add(g.move(*p).use('cloth'), n)


PUFF = []
for q in (1, -1):                                                      # from the burning tyres: back and out
    for i in range(5):
        p = A(q * (.95 + .16 * i), .55 + .42 * i, .34 + .10 * (i % 2))
        puff(f'fx_smoke{len(PUFF)}', p, .44 - .03 * i, i + 7 * (q > 0)); PUFF.append((p, q, i))
END = A(0, -3.75, 1.55)
fxb('fx_streak', A(0, 1.6, 1.5), (0, -1, 0), 1.0)                       # the streak he shoots along: bands of light, the two stripes and a red core
def band_(x, z, w, y0, y1, c0, c1, al, n=26):
    k = np.linspace(0, 1, n)
    y = y0 + (y1 - y0) * k
    ww = w * sin(pi * np.clip(k * .52 + .02, 0, 1)) ** .8
    v = np.vstack([np.stack([x + ww * j, y, z + 0 * k], 1) for j in (-1, 0, 1)])
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in (0, 1) for i in range(n - 1)]
    a = al * smoothstep(k, 0, .55)
    c = np.vstack([np.tile(rgb(c), (n, 1)) for c in (c0, c1, c0)])
    return Geo(v, f, np.column_stack([c, np.concatenate([a, a, a])]), mat='fx', sharp=180)


for x, z, w, y0, c0, c1, al in ((0, 1.05, .62, 1.9, '#a8d80a', L3, .75), (.62, 1.45, .13, 1.4, L2, '#ffffff', .95), (-.62, 1.45, .13, 1.4, L2, '#ffffff', .95), (1.05, 1.9, .07, .9, RED, '#ffd0a0', .95), (-1.05, 1.9, .07, .9, RED, '#ffd0a0', .95),
                                (1.35, 1.2, .05, 1.2, L2, '#ffffff', .9), (-1.35, 1.2, .05, 1.2, L2, '#ffffff', .9)):
    m.add(band_(x, z, w, y0, -3.3, c0, c1, al), 'fx_streak')
fxb('fx_marks', A(0, .2, .02), (0, -1, 0), 1.0)                         # two burning tyre marks on the ground
for x in (.52, -.52):
    m.add(band_(x, .02, .17, 1.2, -2.5, '#ff5a1c', '#ffd06a', .95), 'fx_marks')
fxb('fx_star', END); fxb('fx_star2', END); fxb('fx_ring', END); fxb('fx_ring2', END)
m.add(star(1.9, 8, .30, '#ffffff', L2).aim(END, *TILT), 'fx_star')
m.add(star(1.25, 6, .36, '#fff4d0', RED).aim(END + A(0, -.03, .03), *TILT), 'fx_star2')
m.add(disc_ring(1.35, .26, 64, '#ffffff', L2, 1, 0).aim(END, *TILT), 'fx_ring')
m.add(disc_ring(1.75, .10, 64, RED, AMB, 1, .1).aim(END, *TILT), 'fx_ring2')
SPARK = []
for i in range(12):                                                     # round sparks that fly on past the target
    n = fxb(f'fx_spark{i}', END)
    a = 2 * pi * i / 12 + .2
    d = unit(A(cos(a), -.55, sin(a) * .8 + .25)); SPARK.append(d)
    m.add(rod(np.array([END - d * .24, END, END + d * .16]), np.array([.004, .040, .012]), 6, 2).paint('#fff0b0').use('glow:' + AMB), n)
for i, (p, d) in enumerate(PIPE):                                       # flames from the exhausts
    n = fxb(f'fx_flame{i}', p, d, .4, 'chest')
    for L_, w, c0, c1 in ((.95, .150, '#ff4a12', '#ffb02e'), (.58, .092, '#ffd84a', '#ffffff')):
        g = lathe([(w * .55 * U * 2, 0), (w * 2 * U, L_ * .22 * U), (w * 1.5 * U, L_ * .55 * U), (w * .6 * U, L_ * .85 * U), (0, L_ * U)], 18, 1, 180)
        g.col[:, :3] = ramp([(0, c1), (1, c0)], g.v[:, 2] / (L_ * U)); g.col[:, 3] = 1 - .55 * smoothstep(g.v[:, 2], .3 * L_ * U, L_ * U)
        m.add(g.use('fx').aim(p, d, UP), n)
# the guard: a curved wall of speed lines that races past, with a chequered band
GC = A(0, -.15, 0)
WALL = []
for i in range(9):
    z0 = .34 + .36 * i
    n = fxb(f'fx_line{i}', GC + A(0, 0, z0))
    R, half, h_ = 2.55 - .05 * i, math.radians(62 - 4 * abs(i - 4)), (.075, .13, .06)[i % 3]
    k = np.linspace(-1, 1, 44)
    a = k * half + math.radians(6 * (-1) ** i)
    prof = np.sqrt(np.maximum(1 - np.abs(k) ** 3, 0))
    row = lambda j: np.stack([sin(a) * R, -cos(a) * R + .25 * z0, z0 + j * h_ * prof], 1) + GC
    c0, c1 = ((L1, L2), (L2, '#ffffff'), (RED, AMB))[i % 3]
    v = np.vstack([row(j) for j in (-1, -.35, .35, 1)])
    c = np.vstack([np.tile(rgb(x), (44, 1)) for x in (c0, c1, c1, c0)])
    al = np.tile(np.minimum(1, (1 - np.abs(k)) * 6), 4) * .92
    f = [(j * 44 + t, j * 44 + t + 1, (j + 1) * 44 + t + 1, (j + 1) * 44 + t) for j in range(3) for t in range(43)]
    m.add(Geo(v, f, np.column_stack([c, al]), mat='fx', sharp=180), n)
    WALL.append((n, i))
GP = []
for i in range(9):                                                      # smoke along the foot of the wall
    a = math.radians(-68 + 17 * i)
    p = A(sin(a) * 2.35, -cos(a) * 2.35, .30 + .10 * (i % 2)) + GC
    puff(f'fx_wall{i}', p, .40 + .07 * ((i * 2) % 3), 20 + i); GP.append((p, a))

# ================================================================ posture and moves
def pose(p, ham, along, palm, left, pole=(-.9, .5, -.5), lpole=(.9, .5, -.6)):
    m.hold(p, -1, ham, along, palm, pole)
    if isinstance(left, (int, float)):                                 # the left fist closes round the haft, so many heads up from the right one
        al = unit(along)
        m.hold(p, 1, np.asarray(ham, float) + al * left * U, al, -np.asarray(palm, float), lpole)
    else:
        m.place(p, 'arm.L', left, lpole)
    return p


m.stance(pose(m.stand(1, 0, 1.55, -8, arms=1.0), (-1.30, -.72, 1.42), (-.10, -.26, -1), (.55, -.8, 0), (1.12, -.62, 1.60)))
READY = m.pose0
BREATH = pose(m.stand(1, 2, 1.55, 5, arms=1.0), (-1.30, -.73, 1.45), (-.11, -.27, -1), (.55, -.8, 0), (1.14, -.64, 1.64))
BREATH['hips']['loc'] = (.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.5, 5, 6); BREATH['head'] = (-4, -2, 6)


def spin(a, f, tab, needle):
    """Wheels turn forwards by tab degrees, the needle climbs from idle (0) into the red (1)."""
    x = sorted(tab); w = float(pchip(x, [tab[k] for k in x], float(f)))
    for q, n in ((1, '.L'), (-1, '.R')):
        a._set('wheel' + n, Quaternion(Vector(WH[q]), math.radians(w * q)))
    x = sorted(needle); k = float(pchip(x, [needle[j] for j in x], float(f)))
    a._set('needle', Quaternion(Vector(NAX), math.radians(222 * k)))


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 76), lambda a, f: spin(a, f, {0: 0, 90: 0}, {0: 0, 14: .30, 24: .05, 34: .36, 46: .05, 90: 0}), loop=True, step=3)

ATT, HIT = 70, 33
REV = pose(m.fight(-1, .42, 1.30, 16, -2, (0, .25)), (-1.22, -.42, 2.02), (-.62, .28, .80), (.35, -.9, .3), (1.02, -1.00, 1.86), lpole=(1, .3, -.7))
REV['head'] = (2, 4, 10); REV['neck'] = (6, 0, 6)
CROUCH = m.fight(1, .95, 1.25, 8, 52, (0, .55)); CROUCH['neck'] = (-10, 0, 0); CROUCH['head'] = (-22, 0, 0)
pose(CROUCH, (-1.35, 1.05, 1.55), (-.15, .75, .55), (.6, 0, .8), (.62, -1.18, .20), (-.9, .6, .4), (.9, -.2, .3))
CROUCH2 = m.fight(1, 1.02, 1.25, 8, 56, (0, .70)); CROUCH2['neck'] = (-10, 0, 0); CROUCH2['head'] = (-20, 0, 0)
pose(CROUCH2, (-1.38, 1.15, 1.50), (-.15, .75, .60), (.6, 0, .8), (.62, -1.14, .20), (-.9, .6, .4), (.9, -.2, .3))
RUSH = m.fight(-1, .62, 1.75, 6, 50, (0, -4.0)); RUSH['neck'] = (-8, 0, 0); RUSH['head'] = (-16, 0, 0)
pose(RUSH, (-1.30, -.72, 1.30), (-.10, .95, .15), (.5, 0, .85), (1.20, -.92, 1.35), (-.9, .6, .4), (.9, .5, .1))
TOSS = m.fight(-1, .50, 1.55, 4, 14, (0, -4.7)); TOSS['neck'] = (-16, 0, 0); TOSS['head'] = (-26, 0, 0)
pose(TOSS, (-1.45, -1.37, 1.60), (-.35, .85, .35), (.5, 0, .85), (1.40, -1.67, 1.90), (-.9, .6, .2), (.9, .5, -.3))
STAY = m.fight(-1, .45, 1.50, 6, 8, (0, -4.6)); STAY['neck'] = (-10, 0, 0); STAY['head'] = (-12, 0, 0)
pose(STAY, (-1.42, -1.37, 1.62), (-.35, .80, .45), (.5, 0, .85), (1.36, -1.67, 1.86), (-.9, .6, .1), (.9, .5, -.3))
BACK = pose(m.fight(-1, .25, 1.0, 10, 4, (0, -1.8)), (-1.35, -1.17, 1.55), (-.25, -.55, -.75), (.55, -.8, 0), (1.18, -1.27, 1.70))
K = m.blink({}, 58)
for (p, q, i), n in zip(PUFF, range(len(PUFF))):
    s0 = 10 + 2 * i
    show(K, f'fx_smoke{n}', (s0, .15, (-q * .4, -.5, -.1), (0, 0, 0)), (s0 + 7, .95, (0, 0, 0), (0, 0, 25 * q)), (28, 1.12, (q * .15, .15, .10), (0, 0, 45 * q)), (38, .95, (q * .45, .55, .28), (0, 0, 70 * q)), (47 + i, 0, (q * .7, .9, .55), (0, 0, 95 * q)))
show(K, 'fx_marks', (HIT - 7, (1, .15, 1)), (HIT - 1, (1, 1, 1)), (HIT + 9, (1, 1, 1)), (HIT + 17, (.05, 1, 1)))
show(K, 'fx_streak', (HIT - 7, (.6, .10, .6)), (HIT - 1, (1, 1, 1)), (HIT + 4, (1, 1, 1)), (HIT + 10, (.12, 1, .9)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.12), (HIT + 6, .85), (HIT + 11, 0))
show(K, 'fx_star2', (HIT, .2), (HIT + 4, 1.15), (HIT + 12, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 7, 1.25), (HIT + 11, 1.55), (HIT + 14, 0))
show(K, 'fx_ring2', (HIT + 1, .15), (HIT + 9, 1.25), (HIT + 13, 1.45), (HIT + 16, 0))
for i, d in enumerate(SPARK):
    e = 1.0 + .35 * (i % 3)
    show(K, f'fx_spark{i}', (HIT, .3, (0, 0, 0)), (HIT + 6, 1.2, tuple(d * 1.5 * e)), (HIT + 13, .9, tuple(d * 2.2 * e - A(0, 0, .2))), (HIT + 19, 0, tuple(d * 2.6 * e - A(0, 0, .7))))
for i in range(len(PIPE)):
    show(K, f'fx_flame{i}', (4 + i % 3, .2), (8 + i % 3, 1.15), (13 + i % 3, .45), (23, 1.05), (26, .7), (HIT - 2, 1.45), (HIT + 3, 1.2), (HIT + 9, 0))
m.play('attack', ATT, {8: REV, 19: CROUCH, 26: CROUCH2, HIT - 1: RUSH, HIT + 4: TOSS, HIT + 12: STAY, 57: BACK}, K,
       lambda a, f: spin(a, f, {0: 0, 8: 0, 20: 330, 28: 640, 38: 940, 52: 1070, 62: 1080, ATT: 1080}, {0: 0, 5: .45, 9: .10, 20: .82, 26: 1.0, 40: .95, 56: .2, ATT: 0}), hit=HIT)

DEF, GA, GB = 66, 15, 47
SKID = pose(m.fight(1, .72, 1.45, 62, 6, (0, .30)), (-.62, -.62, 1.35), (.42, -.12, .90), (0, -1, 0), 1.05, (-.8, .5, -.7), (.8, .1, -.8))
BRACE = pose(m.fight(1, .80, 1.48, 64, 9, (0, .62)), (-.62, -.42, 1.28), (.42, -.10, .90), (0, -1, 0), 1.05, (-.8, .5, -.7), (.8, .1, -.8))
K = m.blink({}, 29, 58, shut=.4)
for n, i in WALL:
    w = (-1) ** i
    s0 = 7 + (i * 4) % 9 // 2
    show(K, n, (s0, (.2, .2, 1), (0, 0, 0), (0, 0, 70 * w)), (GA, 1.0, (0, 0, 0), (0, 0, 14 * w)), (28, 1.0, (0, 0, 0), (0, 0, -5 * w)), (31, .90, (0, .15, 0), (0, 0, -6 * w)), (36, 1.03, (0, 0, 0), (0, 0, -9 * w)), (GB, 1.0, (0, 0, 0), (0, 0, -16 * w)), (GB + 7, (.3, .3, 1), (0, 0, 0), (0, 0, -80 * w)), (GB + 9, 0))
for i, (p, a) in enumerate(GP):
    s0 = 6 + abs(i - 4) // 2
    show(K, f'fx_wall{i}', (s0, .15, tuple(-p * [.5, .5, .3]), (0, 0, 0)), (GA, 1.0, (0, 0, 0), (0, 0, 30)), (30, 1.10, (0, 0, .05), (0, 0, 55)), (GB, 1.0, (0, 0, .08), (0, 0, 85)), (GB + 8 + i % 3, 0, tuple(A(sin(a), -cos(a), .8) * .4), (0, 0, 115)))
for i in range(len(PIPE)):
    show(K, f'fx_flame{i}', (6, .2), (9, .9), (14, 0))
m.play('defend', DEF, {12: SKID, 26: SKID, 30: BRACE, 38: SKID, GB: SKID}, K, lambda a, f: spin(a, f, {0: 0, 5: 0, 14: -300, 28: -520, GB: -700, 60: -720, DEF: -720}, {0: 0, 9: .85, 20: .55, 30: .95, 44: .5, DEF: 0}), guard=(GA, GB))

# ---- summon: on one fist in his own tyre smoke, wheels screaming; the engine fires, he rears up and drives the hammer into the ground
SUM, SLAM = 62, 37
CR0 = m.fight(1, 1.00, 1.25, 8, 54, (0, .10)); CR0['neck'] = (-4, 0, 0); CR0['head'] = (-4, 0, 0)
pose(CR0, (-1.35, .60, 1.55), (-.15, .75, .55), (.6, 0, .8), (.62, -1.63, .20), (-.9, .6, .4), (.9, -.2, .3))
CR1 = dict(CR0); CR1['head'] = (-24, 0, 0); CR1['neck'] = (-10, 0, 0)
REAR = pose(m.stand(1, 0, 1.55, -8, arms=1.0), (-1.18, -.55, 2.72), (-.42, .30, .86), (.35, -.9, .3), (1.40, -.70, 2.20), lpole=(1, .3, -.7))
REAR['chest'] = (-8, 5, 6); REAR['head'] = (6, -4, -6)
HITG = pose(m.stand(1, 0, 1.55, -8, arms=1.0), (-1.28, -.92, 1.22), (-.10, -.26, -1), (.55, -.8, 0), (1.15, -.50, 1.42))
HITG['hips'] = dict(HITG['hips']); HITG['hips']['loc'] = (.11 * U, -.02 * U, -.22 * U); HITG['chest'] = (12, 5, 2); HITG['head'] = (-14, -4, -6)
K = m.blink({}, 52)
for f_, v in ((0, .06), (13, .06), (18, 1.25), (28, 1.0)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for n, (p, q, i) in enumerate(PUFF):
    s0 = 2 + 2 * i
    show(K, f'fx_smoke{n}', (s0, .15, (-q * .4, -.5, -.1), (0, 0, 0)), (s0 + 7, .95, (0, 0, 0), (0, 0, 25 * q)), (24, 1.10, (q * .15, .15, .10), (0, 0, 45 * q)), (34, .9, (q * .45, .55, .28), (0, 0, 70 * q)), (42 + i, 0, (q * .7, .9, .55), (0, 0, 95 * q)))
for i in range(len(PIPE)):
    show(K, f'fx_flame{i}', (14 + i % 3, .2), (18 + i % 3, 1.3), (22 + i % 3, .6), (29, 1.35), (35, 1.1), (43, 0))
HG = A(-.98, -.88, .16)                                               # where the hammer lands
show(K, 'fx_ring', (SLAM - 1, .1, tuple(HG - END)), (SLAM + 6, .72, tuple(HG - END)), (SLAM + 11, .92, tuple(HG - END)), (SLAM + 14, 0, tuple(HG - END)))
show(K, 'fx_star2', (SLAM - 1, .1, tuple(HG - END)), (SLAM + 2, .75, tuple(HG - END)), (SLAM + 8, 0, tuple(HG - END)))
for i, d in enumerate(SPARK):
    d = unit(d * [1, 1, 0] + A(0, .5, .75)); o = HG - END
    show(K, f'fx_spark{i}', (SLAM - 1, .3, tuple(o)), (SLAM + 5, 1.0, tuple(o + d * .8)), (SLAM + 11, .8, tuple(o + d * 1.15)), (SLAM + 17, 0, tuple(o + d * 1.3 - A(0, 0, .5))))
for i in range(6):                                                      # dust jumps up round the hammer
    a = 2 * pi * i / 6 + .4; o = HG + A(cos(a) * .55, sin(a) * .55, .08) - GP[i][0]; e = A(cos(a), sin(a), .5)
    show(K, f'fx_wall{i}', (SLAM - 1, .1, tuple(o - e * .3)), (SLAM + 5, .55, tuple(o)), (SLAM + 12, .50, tuple(o + e * .2)), (SLAM + 20, 0, tuple(o + e * .45)))
m.play('summon', SUM, {0: CR0, 11: CR0, 17: CR1, 29: REAR, SLAM: HITG, SLAM + 6: HITG, SUM: READY}, K,
       lambda a, f: spin(a, f, {0: 0, 20: 1000, 34: 1420, SUM: 1440}, {0: 0, 8: .15, 14: .55, 17: .35, 27: 1.0, 40: .7, SUM: 0}))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', -150, 25), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=8, yaw=27, pitch=-7, zoom=1.24, shift=(-.02, 0)), ao=.35)

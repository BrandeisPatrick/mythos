"""Violynx, String Duellist: a slender swordsman whose own back is a violin, with four strings, a bridge and two sound holes. A closed helm with the
tufted ears of a lynx, a long tail of pale gold hair, a magenta tailcoat. The violin sits on the left arm as a buckler, the bow is his rapier.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('violynx', 'Violynx, String Duellist', H=2.4, build='m', deck='Band', attribute='LIGHT', type='Warrior', level=5, atk=2100, defense=2100,
          accent='#ffe08a', range='melee', reach=3.2,
          lore='He gives every rival the choice of the tune. None has yet asked for a long one, and he has been too polite to say that it makes no difference.')
U = m.U
M0, M1, M2, M3 = '#5a0a36', '#a5105a', '#df2080', '#ff86c0'              # hot magenta
K0, K1, K2 = '#0e0b12', '#1f1826', '#40354c'
CH, CH1, CH2 = '#dfe2ec', '#8d93a6', '#ffffff'
IV, IV2 = '#fff6e4', '#d8c6a6'
SUN, SUN2 = '#ffd86a', '#fff3c4'                                          # the light in his strings
HAIR = ('#7a5420', '#e2b352', '#fff0b4')

m.hands(left=120, right=135)
m.suit(K0, K1)


def chrome(g):
    n = g.normals()
    return g.use('metal').surface('smooth').paint(CH).tint(CH1, smoothstep(-n[:, 2], -.5, .8) * .75)


def black(g):
    n = g.normals()
    return g.use('bone').surface('smooth').paint(K1).tint(K2, smoothstep(n[:, 2], .2, 1) * .7)


def lacquer(g):
    n = g.normals()
    return g.use('bone').surface('smooth').paint(M1).tint(M2, smoothstep(n[:, 2], -.2, .8)).tint(M0, smoothstep(-n[:, 2], 0, .9) * .8)


def neon(g, c=SUN):
    return g.paint(c).use('glow:' + c)


def pillow(outline, t=.08, roll=.09, step=.07, res=4):
    """A smooth, softly domed body of any outline (concave too) in the XZ plane, front towards -Y: an even net of triangles whose height grows with
    the distance from the edge, so that lacquer shines without pleats. t = half the thickness, roll = width of the rounded edge."""
    from mathutils.geometry import delaunay_2d_cdt
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    n = len(o)
    a, b = o, np.roll(o, -1, 0)

    def inside(q):
        x, z = q
        c = (a[:, 1] > z) != (b[:, 1] > z)
        return (np.sum(x < (b[c, 0] - a[c, 0]) * (z - a[c, 1]) / (b[c, 1] - a[c, 1]) + a[c, 0]) % 2) == 1

    def dist(q):
        d = b - a
        u = np.clip(((q - a) * d).sum(1) / ((d * d).sum(1) + 1e-12), 0, 1)
        return np.sqrt(((q - a - d * u[:, None]) ** 2).sum(1)).min()
    lo_, hi_ = o.min(0), o.max(0)
    pts = []
    for i, z in enumerate(np.arange(lo_[1], hi_[1], step * .87)):
        for x in np.arange(lo_[0] + (i % 2) * step / 2, hi_[0], step):
            q = A(x, z)
            if inside(q) and dist(q) > step * .5:
                pts.append(q)
    nrm = np.roll(o, -1, 0) - np.roll(o, 1, 0)
    nrm = np.stack([-nrm[:, 1], nrm[:, 0]], 1) / (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
    if not inside(o[0] + nrm[0] * 1e-3):
        nrm = -nrm
    edge = [o[i] + nrm[i] * roll * .30 for i in range(n) if dist(o[i] + nrm[i] * roll * .30) > roll * .22]
    pts = [q for q in pts if min(np.linalg.norm(q - e) for e in edge) > step * .35]
    P = [Vector(q) for q in np.vstack([o, edge, pts])]
    V, _, F, *_r = delaunay_2d_cdt(P, [], [list(range(n))], 1, 1e-6)
    V = np.array([[*v] for v in V])
    h = np.array([t * math.sqrt(max(0, 1 - max(0, 1 - dist(v) / roll) ** 2)) for v in V])
    k = len(V)
    v = np.vstack([np.column_stack([V[:, 0], -h, V[:, 1]]), np.column_stack([V[:, 0], h, V[:, 1]])])
    f = [tuple(x) for x in F] + [tuple(i + k for i in x[::-1]) for x in F]
    on = h < 1e-6                                                       # both halves share the rim
    f = [tuple(i - k if i >= k and on[i - k] else i for i in x) for x in f]
    g = Geo(v, f, sharp=180)
    q = f[0]
    if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])[1] > 0:
        g.f = [x[::-1] for x in g.f]
    return g



def fhole(s=1.0, n=26):
    """The sound hole of a violin as a line: two small curls joined by a slope (x, z), height about 2."""
    t = np.linspace(-1, 1, n)
    x = .30 * np.tanh(2.4 * t) + .30 * np.sign(t) * np.maximum(np.abs(t) - .72, 0) ** 1.2 * -4.2
    z = t * 1.0 - .55 * np.sign(t) * np.maximum(np.abs(t) - .80, 0) * 1.9
    return np.column_stack([x, z]) * s


# ================================================================ the helm: a lynx in lacquer and ivory
F = m.helm((M0, M1, M2), eye='#ffe890', trim=CH, gem=SUN, slant=.60, slit=1.0, brow_=(IV2, IV), visor=lambda c: ramp([(0, K0), (.55, K1), (1, K2)], (c.z - 139) / 12), muzzle=.10, keel=.045, holes=False)
for q in (1, -1):
    # tall ears with a dark hollow, a chrome rim and a black tuft
    o = m.HC + A(q * .285, .05, .30) * U
    d = unit(A(q * .66, .30, 1))
    nr = unit(A(q * .30, -1, .10))
    g = petal(o, d, nr, .82 * U, .56 * U, -10, bud(15, .85, .92, .24), .050 * U, .36, 20, 8)
    m.add(tone(g, [(0, M0), (.5, M1), (1, M2)]).use('bone'), 'head')
    g = petal(o + nr * .030 * U + d * .05 * U, d, nr, .62 * U, .38 * U, -10, bud(13, .85, .92, .24), .016 * U, .32, 14, 8)
    m.add(tone(g, [(0, K0), (.6, K1), (1, M0)]).use('cloth'), 'head')
    e = o + d * .77 * U - nr * .02 * U
    for k, a_ in enumerate((-.16, .0, .16)):
        P = np.array([e, e + (d + A(q * a_, .10, 0)) * .16 * U, e + (d + A(q * a_ * 1.6, .34, .02)) * .46 * U])
        m.add(lock(spline(P, 5), nr, .11 * U, .045 * U, (K0, K1, K2), 3, k + 7, .3, .4, .6), 'head')
    m.add(chrome(ring(.060 * U, .014 * U, 22, 8).aim(o + d * .46 * U + A(q * .19, 0, -.08) * U, unit(A(q, .3, .2)), UP)), 'head')
    # cheek ruff: three swept plates
    for k, (z_, L, up1) in enumerate(((-.04, .66, .30), (-.18, .58, -.10), (-.31, .46, -.46))):
        o2 = m.HC + A(q * .395, -.06 + .05 * k, z_) * U
        g = petal(o2, unit(A(q * .52, .86, up1)), unit(A(q, -.15, .1)), L * U, .25 * U, -16, bud(12, .75, .55, .40), .026 * U, -.22, 14, 20, .012)
        m.add(tone(g, [(0, IV2), (.5, IV), (1, IV)] if k == 1 else [(0, M0), (.6, M1), (1, M2)], None, CH, .12).use('bone'), 'head')
    F.scroll(q * 6.0, 158.2, 1.5, 200 if q > 0 else -20, 1.2, q, off=.054, r=.0075, col=CH)
    # whisker lines on the visor
    for k in range(3):
        P = [F.spot(q * x, 146.8 - 1.25 * k + (.22 - .08 * k) * (x - 2.2)) for x in np.linspace(2.2, 6.6 - .5 * k, 9)]
        p_, n_ = np.array([a[0] for a in P]), np.array([a[1] for a in P])
        m.add(cord(p_ + n_ * .062 * U, n_, np.linspace(1, .35, 9) * .012 * U, .7, False, None, CH, 6), 'head')
a = F.spot(0, 147.6)
m.add(chrome(ball((.050 * U, .034 * U, .036 * U), 18, 12)).move(*(a[0] + a[1] * .066 * U)), 'head')
F.scroll(3.2, 152.5, 2.2, 200, 1.3, 1, mirror=True, off=.054, r=.010, col=CH, back=True)
F.seam(lambda c: c.z - 147.2, lambda c: c.y, .052, CH, .010)
# the tail of gold hair, tied high with a chrome ring
kn = m.HC + A(0, .36, .40) * U
kd = unit(A(0, .85, .62))
m.add(chrome(lathe([(.10 * U, -.04 * U), (.155 * U, -.05 * U), (.172 * U, .02 * U), (.150 * U, .10 * U), (.10 * U, .11 * U)], 28, 2, 180).aim(kn, kd, UP)), 'head')
m._tail('tail', [kn - kd * .02 * U, kn + A(0, .32, .14) * U, kn + A(.14, .68, -.20) * U, kn + A(.46, .80, -.90) * U, kn + A(.66, .84, -1.65) * U, kn + A(.92, 1.02, -2.30) * U, kn + A(1.02, 1.36, -2.80) * U], .21 * U, HAIR, 4, 8)

# ================================================================ neck: a black collar and a fall of ivory lace
m.gorget((K0, K2), 2, CH, high=141.2, point=2.4)
jp = lambda z, o: m.torso(np.zeros(1), z, np.array([o * U]))[0]
for k, (z_, w_, L_) in enumerate(((121.5, .66, .50), (126, .58, .46), (130, .46, .40))):
    for q, a_ in ((-1, -.42), (1, .42), (0, 0)):
        o = jp(z_, .10 + .030 * k + .02 * (q == 0)) + A(q * .09 * U, 0, .10 * U)
        g = petal(o, unit(A(sin(a_), -.42, -cos(a_))), unit(A(q * .3, -1, .35)), L_ * U, w_ * U * .62, 26, bud(12, .15, .45, .62), .020 * U, -.36, 16, 26)
        m.add(tone(g, [(0, IV2), (.35, IV), (1, '#ffffff')], IV2, CH, .10).use('cloth'), 'chest')
o = jp(134.0, .12)
m.jewel((o, unit(A(0, -1, .25)), None), .075, SUN, CH, 10, 1.2, 'chest')

# ================================================================ waistcoat and tailcoat; the back is a violin
m.shell(lambda c: lo(c.z - 99.5, 132 - c.z, c.trunk + 1), .020, lambda c: ramp([(0, K0), (1, K2)], .5 - c.y / 30), CH, mat='bone')
wa = lambda c: 5.0 + .42 * np.maximum(c.z - 108, 0) ** .92                  # the coat opens towards the shoulders
coat = lambda c: ramp([(0, M0), (.5, M1), (1, M2)], .52 + (c.z - 116) / 55 - c.y / 60)
m.shell(lambda c: lo(c.z - 97.5 - .20 * np.maximum(c.ax - 5, 0) * (c.y < 0), 134 - c.z, hi(c.trunk, c.arm) + 1, hi(c.ax - wa(c) + 60 * (c.y > .5), c.arm), (.62 - c.fo) * 24), .048, coat, CH, mat='bone', relax=6)
m.shell(lambda c: lo(c.z - 106, 132.5 - c.z, c.ax - wa(c) + .1, 4.0 + .05 * (c.z - 106) - (c.ax - wa(c)), c.trunk, 1 - c.y), .076, (IV2, IV), CH, mat='bone', relax=6)      # ivory lapels
for i in range(4):                                                      # two rows of buttons joined by bars
    z_ = 101.5 + 5.2 * i
    for q in (1, -1):
        s_ = m.spot(q * 3.6, z_)
        m.stick(chrome(lathe([(0, -.02 * U), (.044 * U, -.02 * U), (.048 * U, .006 * U), (.034 * U, .022 * U), (0, .026 * U)], 18, 2, 180)), (s_[0] + s_[1] * .036 * U, s_[1], s_[2]))
    m.draw([(-2.8, z_), (0, z_ - .5), (2.8, z_)], off=.036, r=.008, col=CH)
# ---- the violin of the back: a lighter belly in a black purfling, f-holes, bridge and strings
vb = lambda c: 12.4 - 5.2 * np.exp(-((c.z - 113.5) / 4.6) ** 2) + 1.2 * np.exp(-((c.z - 102) / 5) ** 2)
m.shell(lambda c: lo(c.y - 2, vb(c) - c.ax, c.z - 98.5 - .010 * c.ax ** 2.2, 131.5 - c.z - .012 * c.ax ** 2.2), .080, lambda c: ramp([(0, '#c65a1c'), (.6, '#f0973a'), (1, '#ffc768')], 1 - c.ax / 13), K0, mat='bone', double=True, relax=10, trim_r=.016)
for q in (1, -1):
    f_ = fhole(5.4)
    m.draw([(q * (5.0 - .35 * x), 113.5 + z) for x, z in f_ if True], back=True, off=.096, r=.021, col=K0, mat='bone', taper=True)
    for e_ in (0, -1):
        x, z = f_[e_]
        s_ = m.spot(q * (5.0 - .35 * x), 113.5 + z, True)
        m.stick(ball((.036 * U, .036 * U, .012 * U), 14, 8).paint(K0).use('bone'), (s_[0] + s_[1] * .094 * U, s_[1], s_[2]))
for i in range(4):
    x_ = (i - 1.5) * 1.30
    P = [m.spot(x_ * k, z_, True) for z_, k in ((131, .75), (126, .85), (120, .95), (113.5, 1.05), (108, .9), (103, .75))]
    p_, n_, w_ = (np.array([a[j] for a in P]) for j in range(3))
    h_ = np.array([.105, .118, .135, .165, .135, .110])[:, None]
    m._put(*(lambda g: (g, g.cordw))(cord(spline(p_ + n_ * h_ * U, 5), spline(n_, 5), .0095 * U, 1, False, np.clip(spline(w_, 5), 0, 1), SUN, 6, 'glow:' + SUN)))
P = [m.spot(x, 113.5, True) for x in np.linspace(-3.2, 3.2, 9)]              # the bridge
p_, n_, w_ = (np.array([a[j] for a in P]) for j in range(3))
g = cord(p_ + n_ * (.115 + .035 * cos(np.linspace(-1.3, 1.3, 9)))[:, None] * U, n_, .026 * U, 1.3, False, w_, IV, 8, 'bone')
m._put(g, g.cordw)
P = [m.spot(x, 103, True) for x in np.linspace(-2.0, 2.0, 7)]                # the tailpiece
p_, n_, w_ = (np.array([a[j] for a in P]) for j in range(3))
g = cord(p_ + n_ * .108 * U, n_, .052 * U, .6, False, w_, K1, 8, 'bone'); m._put(g, g.cordw)

# ================================================================ sleeves, gloves, legs
m.shell(lambda c: lo((c.fo - .34) * 24, (1.02 - c.fo) * 24, c.arm), .062, lambda c: ramp([(0, K2), (1, K0)], (c.fo - .3) / .7), CH, mat='bone', double=True, lift=lambda c: .050 * smoothstep(c.fo, .66, .34))
for q, n in ((1, '.L'), (-1, '.R')):                                     # ivory frill above the gauntlet
    for k in range(9):
        a_ = 2 * pi * k / 9
        o = m.limb('fore' + n, np.array([.36]), np.array([a_]), np.array([.085 * U]))[0]
        c_ = m.P['elbow'] * [q, 1, 1] * .64 + m.P['wrist'] * [q, 1, 1] * .36
        ax_ = unit((m.P['elbow'] - m.P['wrist']) * [q, 1, 1])
        r_ = unit(o - c_)
        m.add(tone(petal(o, ax_ + r_ * .75, r_, .26 * U, .20 * U, 0, bud(9, .1, .5, .65), .014 * U, -.30, 10, 20), [(0, IV2), (1, IV)]).use('cloth'), 'fore' + n)
m.shell(lambda c: lo((c.th - .16) * 40 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 5, (.84 - c.th) * 40, c.leg + 3), .032, lambda c: ramp([(0, M2), (1, M0)], c.th), CH, mat='bone', double=True)
m.shell(lambda c: lo((c.th - .24) * 40, (.78 - c.th) * 40, c.leg + 3, c.x * c.q - 11.0 - 2.5 * (.5 - c.th)), .060, (K0, K2), CH, mat='bone', trim_r=.009, relax=8)      # a black stripe down the outside
m.shoes(K1, K0, heel=.12, trim=CH)
m.shell(lambda c: lo((c.sh - .20) * 37 + 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.94 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, M1), (.35, K1), (1, K0)], c.sh), CH, mat='bone', double=True)
for q, n in ((1, '.L'), (-1, '.R')):
    o = m.limb('shin' + n, np.array([.12]), np.array([0.]), np.array([.060 * U]))[0]
    kn_ = m.P['knee'] * [q, 1, 1] + A(0, -.205, .0) * U                  # a round ivory knee cap in a chrome rim
    kd_ = unit(A(0, -1, .10))
    cap = lathe([(0, -.06 * U), (.175 * U, -.06 * U), (.185 * U, .0), (.165 * U, .050 * U), (.10 * U, .085 * U), (0, .098 * U)], 30, 2, 180).scale(1, 1.28, 1)
    m.add(cap.aim(kn_, kd_, UP).use('bone').grad(IV2, IV, 'z'), 'shin' + n)
    m.add(chrome(ring(.186 * U, .020 * U, 36, 8).scale(1, 1.28, 1).aim(kn_, kd_, UP)), 'shin' + n)
    m.jewel((kn_ + kd_ * .092 * U, kd_, None), .046, SUN, CH, bone='shin' + n)
# ---- swallow tails: cut away in front, two long points behind, ivory within
sw = lambda a: .30 + .74 * float(np.exp(-((abs(a) - (pi - .62)) / .55) ** 2)) - .20 * float(np.exp(-((abs(a) - pi) / .22) ** 2))
m.skirt(101.5, 3.95, .95, gap=2.15, pleats=5, col=(M0, M2), trim=CH, inside=IV, off=.075, deep=.050, nb=12, seg=92, hem=sw, mat='bone')
m.panel(.62, 100, 1.35, .50, (M0, M2), trim=CH, off=.10, inside=IV2, tip=.9, flare=.16)
m.panel(-.62, 100, 1.35, .50, (M0, M2), trim=CH, off=.10, inside=IV2, tip=.9, flare=.16)
m.belt(101.5, .10, .078, K0, CH, thick=.030, mat='bone')
o = m.torso(np.zeros(1), 101.5, np.array([.125 * U]))[0]
m.jewel((o, FRONT, None), .080, SUN, CH, 8, 1.0, 'hips')

# ================================================================ shoulders: three lames under a carved volute, a fringe of chrome drops
for q, n in ((1, '.L'), (-1, '.R')):
    m.pauldron(q, .52, (M0, M2), 3, CH, None, flat=.72)
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .10, -.02, .40) * U
    a_ = np.linspace(0, 2 * pi * 1.55, 40)
    r_ = (.050 + .23 * (a_ / a_[-1]) ** 1.15) * U
    ex, ey = A(0, -1, 0), UP
    P = c + np.outer(-r_ * cos(a_ + .5), ex) * 1 + np.outer(r_ * sin(a_ + .5), ey) + np.outer(.05 * U * (1 - a_ / a_[-1]), A(q, 0, 0))
    g = tube(P, np.linspace(.026, .052, 40) * U, 10, 1, sharp=180)
    m.add(chrome(g), 'upper' + n)
    m.add(chrome(ball((.062 * U,) * 3, 16, 10).move(*(c + A(q * .06, 0, 0) * U))), 'upper' + n)

# ================================================================ the violin buckler on the left forearm
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0))); SN = SN if SN[0] > 0 else -SN          # out from the arm
SC = fe + (fw - fe) * .52 + SN * .30 * U
m.bone('violin', SC, SC + SN * .3 * U, 'fore.L')
VS = 1.04 * U                                                            # half the length of its body
vh = [(0, 1.0), (.30, .97), (.52, .80), (.55, .58), (.44, .38), (.34, .18), (.33, .02), (.42, -.16), (.62, -.36), (.70, -.62), (.56, -.88), (.28, -1.0), (0, -1.02)]
vout = np.array(vh + [(-x, z) for x, z in vh[::-1][1:-1]]) * VS
S_ = lambda g: m.add(g.aim(SC, fd, SN), 'violin')
S_(pillow(vout, .16 * U, .20 * U, .17 * U, 3).use('bone').grad('#8f0d4c', '#e8258a', 'z', -VS, VS))
rim = spline(np.vstack([vout, vout[:1]]), 4)[:-1]
nr_ = np.column_stack([rim[:, 0], 0 * rim[:, 0], rim[:, 1]])
S_(cord(nr_ * .995, nr_, .030 * U, 1.6, True, None, CH, 8))
S_(cord(nr_ * .86 + A(0, -.150 * U, 0), np.tile(A(0, -1, 0), (len(rim), 1)), .011 * U, 1, True, None, SUN, 6, 'metal'))
for q in (1, -1):
    f_ = fhole(.30 * VS)
    P = np.column_stack([q * (.36 * VS - .8 * f_[:, 0] * .6), np.full(len(f_), -.163 * U), f_[:, 1] - .16 * VS])
    t_ = np.linspace(-1, 1, len(f_))
    S_(cord(P, np.tile(A(0, -1, 0), (len(P), 1)), (.012 + .016 * (1 - t_ ** 2)) * U, .5, False, None, K0, 8, 'bone'))
    for e_ in (0, -1):
        S_(ball((.030 * U, .012 * U, .030 * U), 12, 8).move(*(P[e_])).paint(K0).use('bone'))
S_(ball((.20 * VS, .05 * U, .30 * VS), 24, 12).move(0, -.15 * U, -.74 * VS).use('bone').paint(K1))                         # tailpiece
S_(block((.46 * VS, .16 * U, .055 * U), (.62, .5), .016 * U, 2).move(0, -.215 * U, -.18 * VS).use('bone').paint(IV))        # bridge
nk = _stitch([np.array([(w * x, y * U, z) for x, y in ((-1, -.20), (1, -.20), (1.05, -.14), (.6, -.03), (-.6, -.03), (-1.05, -.14))]) for z, w in ((.25 * VS, .125 * VS), (1.0 * VS, .110 * VS), (1.62 * VS, .092 * VS))], True, 50)
S_(black(nk))
a_ = np.linspace(0, 2 * pi * 1.6, 30)                                     # the scroll at the end of the neck
r_ = (.24 - .19 * a_ / a_[-1]) * VS
P = np.column_stack([0 * a_, -.12 * U - .24 * VS + r_ * cos(a_), 1.66 * VS + .08 * VS + r_ * sin(a_)])
S_(tube(P, np.linspace(.085, .045, 30) * VS, 12, 1, sharp=180).scale(1, 1, 1).use('bone').paint(IV))
S_(chrome(ball((.17 * VS, .055 * VS, .055 * VS), 18, 10).move(0, -.12 * U - .24 * VS, 1.74 * VS)))
for q in (1, -1):
    for k in range(2):
        S_(black(ball((.085 * VS, .035 * VS, .045 * VS), 12, 8).move(q * .17 * VS, -.10 * U, (1.40 + .15 * k) * VS)))
for i in range(4):
    x_ = (i - 1.5) * .052 * VS
    P = np.array([(x_ * .9, -.205 * U, -.66 * VS), (x_ * 1.7, -.300 * U, -.18 * VS), (x_ * 1.2, -.228 * U, .8 * VS), (x_, -.214 * U, 1.60 * VS)])
    S_(neon(cord(spline(P, 4) if i < 0 else np.vstack([P[0], P[1], P[2], P[3]]), np.tile(A(0, -1, 0), (4, 1)), .0085 * U, 1, False, None, SUN, 6)))

# ================================================================ the bow: a rapier with a ribbon of light for hair
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bs = lambda *q: np.array([B(*x) for x in q])
m.bone('bow', B(0, 0, .18), B(0, 0, 3.6), 'hand.R')
m.add(black(rod(Bs((0, 0, -.26), (0, 0, .20)), .040 * U)), 'hand.R')
for k in range(4):
    m.add(chrome(ring(.045 * U, .009 * U, 18, 6).aim(B(0, 0, -.18 + .10 * k), ax, side)), 'hand.R')
m.add(chrome(ball((.075 * U, .075 * U, .060 * U), 20, 14).aim(B(0, 0, -.31), ax, side)), 'hand.R')
z = np.linspace(0, 1, 22)
BL = 3.85
st_ = np.array([B(.13 - .15 * sin(pi * q) * .9 + .05 * q, 0, .18 + BL * q) for q in z])       # the stick bends towards the hair, as a bow does
g = tube(st_, np.interp(z, [0, .08, .9, 1], [.050, .040, .026, .030]) * U, 12, 1, sharp=180)
m.add(g.use('bone').grad(M1, K1, ax), 'bow')
m.add(chrome(tube(Bs((.18, 0, .18 + BL), (.12, 0, .30 + BL), (-.02, 0, .36 + BL), (-.10, 0, .28 + BL)), np.array([.034, .040, .036, .022]) * U, 12, 5, sharp=180)), 'bow')
hr = sweep(np.array([B(-.10, 0, .30 + (BL - .02) * q) for q in z]), side, .050 * U, .012 * U, 0, 10)
m.add(neon(hr, SUN2), 'bow')
m.add(black(block((.26 * U, .10 * U, .30 * U), 1, .030 * U, 3).aim(B(-.03, 0, .30), ax, pn)), 'hand.R')                    # the frog
m.jewel((B(-.03, .055, .30), pn, None), .045, SUN, CH, bone='hand.R')
m.add(chrome(lathe([(.05 * U, .0), (.24 * U, -.02 * U), (.30 * U, .035 * U), (.27 * U, .055 * U), (.05 * U, .035 * U)], 32, 2, 180).aim(B(0, 0, .15), ax, side)), 'hand.R')
for k in range(3):                                                      # a swept guard
    b0 = 2 * pi * k / 3 + .4
    P = Bs(*[(.27 * sin(pi * (.12 + .88 * q)) ** .7 * cos(b0 + 1.3 * q), .27 * sin(pi * (.12 + .88 * q)) ** .7 * sin(b0 + 1.3 * q), .17 - .46 * q) for q in np.linspace(0, 1, 12)])
    m.add(chrome(rod(P, .017 * U, 8, 2)), 'hand.R')

# ---------------------------------------------------------------- effects: light in the shape of music
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def flatfx(outline, c, al=1.0):
    """A flat shape in the XZ plane, coloured from its middle to its rim."""
    o = np.asarray(outline, float)
    k = len(o); cen = o.mean(0)
    P = lambda q: np.column_stack([cen[0] + (o[:, 0] - cen[0]) * q, 0 * o[:, 0], cen[1] + (o[:, 1] - cen[1]) * q])
    v = np.vstack([P(1), P(.72), [[cen[0], 0, cen[1]]]])
    f = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)]
    col = np.ones((2 * k + 1, 4)); col[:k, :3] = rgb(c[0]); col[k:, :3] = rgb(c[1]); col[:, 3] = al
    return Geo(v, f, col, mat='fx', sharp=180)


O = A(-.06, -1.35, 1.52)                                                 # where the thrust begins, and where it lands
END = A(-.06, -3.25, 1.38)
AX = unit(END - O)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
LINE = ('#ffc23a', '#fff6cf')


def note(size=1.0, two=False):
    """A note of our own cut, in the XZ plane, from simple round and square solids that stay clean when they are rounded."""
    hd = lambda x, z: lathe([(0, -.035), (.10, -.035), (.118, 0), (.10, .035), (0, .035)], 14, 1, 180).scale(1.18, .84, 1).rot(90, 0, 0).rot(0, -18, 0).move(x, 0, z)
    bar = lambda x, z, w, h, r=0: block((w, .055, h), 1, 0).rot(0, r, 0).move(x, 0, z)
    if two:
        g = many([hd(0, 0), hd(.36, .06), bar(.105, .23, .042, .46), bar(.465, .29, .042, .46), bar(.285, .475, .40, .095, -9.5)])
    else:
        g = many([hd(0, 0), bar(.105, .22, .042, .44), bar(.175, .365, .19, .085, 38)])
    return g.scale(size)


q_ = np.linspace(0, 1, 44)
n = fxb('fx_ribbon', O - AX * .9, AX, 1.0)                               # five lines that wind round the thrust like a ribbon
L_ = np.linalg.norm(END - O) + .9
tw = 2 * pi * 1.15 * q_ + .4
for k in range(5):
    h_ = (k - 2) * .115 * (.35 + .65 * np.minimum(1, q_ * 2.2)) * (1 - .55 * smoothstep(q_, .72, 1))
    R = .30 * sin(pi * np.minimum(q_ * 1.02, 1)) ** .8
    P = O - AX * .9 + np.outer(q_ * L_, AX) + np.outer(R * cos(tw) - h_ * sin(tw), ex) + np.outer(R * sin(tw) + h_ * cos(tw), ey)
    g = tube(P, (.018 * (1 - .4 * q_)), 6, 1, sharp=180)
    m.add(fxg(g, tuple(mix(LINE[0], LINE[1], .25 + .5 * (k == 2))), .97), n)
rows = []
for h in (-.24, 0, .24):
    hh = h * (.35 + .65 * np.minimum(1, q_ * 2.2)) * (1 - .55 * smoothstep(q_, .72, 1))
    rows.append(O - AX * .9 + np.outer(q_ * L_, AX) + np.outer(R * cos(tw) - hh * sin(tw), ex) + np.outer(R * sin(tw) + hh * cos(tw), ey))
g = loft([list(r) for r in rows], 1, 1, 0, sharp=180)
m.add(fxg(g, '#ff3f9f', .42), n)
for k, i in enumerate((14, 21, 28, 35)):                                 # black notes sit on it
    c_ = rows[1][i]
    out_ = unit(ex * cos(tw[i]) + ey * sin(tw[i]))
    m.add(note(.52, k % 2 == 1).paint(K0 if k % 2 else M0).use('bone').aim(c_ + out_ * .05, unit(-ex * sin(tw[i]) + ey * cos(tw[i])), out_), n)
fxb('fx_line', O, AX, 1.0)
m.add(Geo(np.array([O + ex * .09, O + AX * 2.15, O - ex * .09, O - AX * .4]), [(0, 1, 3), (3, 1, 2)], np.array([[1, 1, 1, .95], [1, 1, .9, 0], [1, 1, 1, .95], [1, 1, 1, 0]], float), mat='fx', sharp=180), 'fx_line')
UPB = unit(A(0, -.62, .78))                                              # what must be seen from both sides leans back
fxb('fx_star', END, UPB)
m.add(star(1.35, 4, .11, '#ffffff', '#ffe08a').aim(END, UPB, UP).move(0, 0, .06), 'fx_star')
m.add(star(.85, 4, .11, '#ffffff', '#ff8ac8').rot(0, 0, 45).aim(END, UPB, UP).move(0, 0, .08), 'fx_star')
for k in range(3):                                                       # a cut in the shape of rings: the note that lands
    fxb(f'fx_wave{k}', END, UPB)
    for R, w, c, c1, al in ((.62 + .26 * k, .085, '#ffffff', ('#ffd45a', '#ff4fae', '#ffd45a')[k], .95),):
        m.add(disc_ring(R, w, 60, c, c1, al, .25).aim(END, UPB, UP), f'fx_wave{k}')
FLY = []
for i in range(10):
    a_ = 2 * pi * i / 10 + .3
    n = fxb(f'fx_note{i}', END)
    c_ = (SUN, '#ff4fae', SUN2)[i % 3]
    m.add(neon(note(.66, i % 2 == 0), c_).rot(0, 0, 45 * i).move(*END), n)
    FLY.append((n, unit(A(cos(a_), sin(a_) * .8, .55 + .5 * (i % 2)))))
# the long note: two hoops that leave the violin
for k in range(2):
    p_ = A(.05, -.75, 1.65)
    fxb(f'fx_tone{k}', p_, UPB)
    m.add(disc_ring(.62, .07, 48, '#ffffff', '#ffd45a', .95, .25).aim(p_, UPB, UP), f'fx_tone{k}')
# ---- defence: a staff drawn in the air all round him, with its notes
CX = A(0, -.15, 0)
RB = 1.42
for k in range(5):
    n = fxb(f'fx_staff{k}', CX + UP * (.62 + .24 * k))
    a_ = np.linspace(0, 2 * pi, 72, endpoint=False)
    P = CX + np.stack([RB * cos(a_), RB * sin(a_), .62 + .24 * k + .10 * sin(3 * a_)], 1)
    g = cord(P, np.stack([cos(a_), sin(a_), 0 * a_], 1), .026, 1, True, None, '#ffffff', 6)
    m.add(fxg(g, tuple(mix('#ffbe30', '#fff3c4', k / 5)), .97), n)
n = fxb('fx_veil', CX + UP * .62)
a_ = np.linspace(0, 2 * pi, 73)
g = loft([[tuple(CX + A(RB * cos(t), RB * sin(t), z_ + .10 * sin(3 * t))) for t in a_] for z_ in (.62, 1.10, 1.58)], 1, 1, 0, sharp=180)
m.add(fxg(g, '#ff4fae', .20), n)
ORB = []
for i in range(9):
    n = fxb(f'fx_orb{i}', CX)
    t = 2 * pi * i / 9
    z_ = .74 + .12 * ((i * 5) % 7)
    d_ = A(cos(t), sin(t), 0)
    m.add((neon(note(.68, i % 3 == 0), SUN) if i % 3 == 0 else lacquer(note(.68))).aim(CX + d_ * (RB + .05) + UP * (z_ + .10 * sin(3 * t)), UP, d_), n)
    ORB.append(n)
fxb('fx_floor', CX + UP * .03)
m.add(disc_ring(RB + .10, .09, 72, '#ffffff', '#ffc23a', .95, .3).move(*(CX + UP * .03)), 'fx_floor')
m.add(disc_ring(RB - .16, .05, 72, '#ffb0da', '#ff4fae', .9, .3).move(*(CX + UP * .03)), 'fx_floor')
fxb('fx_clash', A(0, -1.62, 1.35), UPB)
m.add(disc_ring(.62, .12, 48, '#ffffff', '#ffd45a', .95, .2).aim(A(0, -1.66, 1.35), UPB, UP), 'fx_clash')
m.add(star(.95, 4, .10, '#ffffff', '#ff8ac8').aim(A(0, -1.70, 1.35), UPB, UP), 'fx_clash')


# ---------------------------------------------------------------- posture and moves
def arms(p, tip, sword, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7), face=None):
    """The bow hand at `sword` with the bow along `tip`; the violin arm at `left`."""
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


# he plays as he waits: the violin before his chest, the bow across its strings
VL, LP, RP = A(.02, -.60, 1.55), (1, .1, -.55), (-1, .5, -.35)
draw_ = lambda p, x, z=0.0, tip=(.80, .10, .42): arms(p, tip, A(-.50 + x * .80, -.66 + x * .10, 1.36 + x * .42 + z), (.2, -.6, -.7), VL + A(0, 0, z), LP, RP)
READY = draw_(m.stand(1, -4, 1.1, 10), 0)
m.stance(READY)
BR1 = draw_(m.stand(1, -2, 1.1, 4), -.22, .010)
BR1['hips']['loc'] = (.11 * U, 0, -.018 * U); BR1['chest'] = (-1.5, 5, 6)
BR2 = draw_(m.stand(1, -5, 1.1, 14), .12, -.006)
K = m.blink({}, 34, 80)
m.play('idle', 96, {0: READY, 30: BR1, 62: BR2}, K, loop=True, step=3)

ATT, HIT = 64, 33
NOTE0 = draw_(m.stand(1, -8, 1.2, 14), .30, .06)
NOTE1 = draw_(m.stand(1, 4, 1.2, -4), -.42, .03)
COIL = arms(m.fight(-1, .42, .95, 34, 4, (0, .70)), (.04, -1, .06), A(-.50, .32, 1.62), (.3, 0, -1), A(.32, -.45, 1.55), (.8, .3, -.8), (-1, .6, .1))
STEP = arms(m.fight(-1, .24, .60, 44, 10, (0, -.60)), (.03, -1, .02), A(-.42, -.45, 1.58), (.2, 0, -1), A(.52, -.12, 1.55), (.8, .5, -.4), (-1, .6, -.2))
LUNGE = arms(m.fight(-1, 1.0, 1.50, 60, 13, (0, -1.50)), (0, -1, -.02), A(-.06, -1.70, 1.38), (.2, 0, -1), A(.70, .30, 1.62), (.4, .4, .9), (-.7, .2, -.7))
HOLD = arms(m.fight(-1, .95, 1.50, 64, 14, (0, -1.56)), (.02, -1, .03), A(-.05, -1.77, 1.40), (.2, 0, -1), A(.74, .36, 1.60), (.4, .4, .9), (-.7, .2, -.7))
FLICK = arms(m.fight(-1, .35, .80, 26, 2, (0, -.50)), (-.55, -.45, .85), A(-.62, -.62, 1.50), (.8, -.2, -.4), A(.42, -.45, 1.45), LP)
K = m.blink({}, 52)
for k, f0 in enumerate((4, 9)):
    show(K, f'fx_tone{k}', (f0, .25, (0, 0, 0), (0, 0, 0)), (f0 + 4, 1.0, (0, -.18, .12), (0, 0, 0)), (f0 + 8, 1.7, (0, -.34, .25), (0, 0, 0)), (f0 + 10, 0, (0, -.4, .3), (0, 0, 0)))
show(K, 'fx_ribbon', (HIT - 7, (.4, .05, .4), (0, 0, 0), (0, 0, 0)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 10, (1.18, 1, 1.18), (0, 0, 0), (0, 70, 0)), (HIT + 16, (.05, 1.0, .05), (0, 0, 0), (0, 110, 0)))
show(K, 'fx_line', (HIT - 5, .3), (HIT - 1, 1.1), (HIT + 5, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 8, 0))
for k in range(3):
    show(K, f'fx_wave{k}', (HIT + 2 * k, .2), (HIT + 6 + 2 * k, 1.25), (HIT + 11 + 2 * k, 1.6), (HIT + 14 + 2 * k, 0))
for i, (n, d) in enumerate(FLY):
    s_ = .95 + .35 * (i % 3)
    show(K, n, (HIT, .3, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.15, tuple(d * .85 * s_), (0, 0, 40)), (HIT + 15, 1.0, tuple(d * 1.30 * s_), (0, 0, 100)), (HIT + 23, 0, tuple(d * 1.5 * s_), (0, 0, 150)))
m.play('attack', ATT, {4: NOTE0, 13: NOTE1, 20: COIL, 23: COIL, 27: STEP, HIT - 1: LUNGE, HIT + 9: HOLD, 52: FLICK}, K, hit=HIT)

DEF, GA, GB = 66, 14, 47
SWEEP0 = arms(m.fight(1, .30, 1.0, 20, 4, (0, .10)), (-.9, -.2, .35), A(-.70, -.30, 1.30), (0, -.5, -.8), A(.16, -.70, 1.62), LP)
SWEEP1 = arms(m.fight(1, .45, 1.05, 30, 8, (0, .15)), (.35, -.55, .75), A(-.42, -.62, 1.62), (.3, 0, -1), A(.10, -.80, 1.58), LP, (-1, .3, .1))
WAIT = arms(m.fight(1, .52, 1.08, 32, 9, (0, .18)), (-.50, .30, .82), A(-.66, -.10, 1.62), (.3, -.7, -.3), A(.06, -.84, 1.55), LP, (-1, .3, .2))
JOLT = arms(m.fight(1, .66, 1.12, 34, 13, (0, .34)), (-.52, .34, .78), A(-.66, .06, 1.52), (.3, -.7, -.3), A(.06, -.72, 1.50), LP, (-1, .3, .2))
K = m.blink({}, 27, shut=.35)
for k in range(5):
    show(K, f'fx_staff{k}', (5 + k, (.2, 1, .2), (0, 0, 0), (0, 0, 0)), (12 + k, (1.06, 1, 1.06), (0, 0, 0), (0, 0, 100)), (16 + k, (1, 1, 1), (0, 0, 0), (0, 0, 130)), (26, 1.0), (30, (1.10 - .02 * abs(k - 2), 1, 1.10 - .02 * abs(k - 2))), (35, 1.0), (GB, 1.0, (0, 0, 0), (0, 0, 330)), (GB + 6 + k, (.1, 1, .1), (0, 0, 0), (0, 0, 420)))
show(K, 'fx_veil', (10, (.4, .1, .4), (0, 0, 0), (0, 0, 0)), (16, (1, 1, 1), (0, 0, 0), (0, 0, 30)), (30, (1.08, 1, 1.08)), (35, 1.0), (GB, (1, 1, 1), (0, 0, 0), (0, 0, 230)), (GB + 6, (.6, .05, .6), (0, 0, 0), (0, 0, 280)))
for i, n in enumerate(ORB):
    s0 = 9 + i % 5
    show(K, n, (s0, .2, (0, 0, 0), (0, 0, -40)), (s0 + 6, 1.0, (0, 0, 0), (0, 0, 40)), (30, 1.10, (0, 0, 0), (0, 0, 115)), (GB, 1.0, (0, 0, 0), (0, 0, 215)), (GB + 8, 0, (0, 0, .3), (0, 0, 270)))
show(K, 'fx_floor', (4, .1), (12, 1.05), (16, 1.0), (30, 1.10), (35, 1.0), (GB, 1.0), (GB + 7, 0))
show(K, 'fx_clash', (25, .2), (29, 1.15), (35, 0))
m.play('defend', DEF, {6: SWEEP0, 13: SWEEP1, 19: WAIT, 25: WAIT, 29: JOLT, 35: WAIT, GB: WAIT}, K, guard=(GA, GB))

# ---- summon: a duellist's greeting. He stands bowed; five lines of music rise round him; he salutes with the bow, cuts the air, and begins to play
SUM = 58
low = m.stand(1, 6, 1.35, -6)
low['spine'], low['chest'], low['neck'], low['head'] = (20, 4, 3), (22, 5, 5), (10, 0, 0), (14, -3, -4)
BOWED = arms(low, (-.92, .10, -.30), A(-.86, -.06, 1.02), (0, -.6, -.7), A(.16, -.62, 1.22), LP, (-1, .5, -.3))
low2 = {k_: (dict(v) if isinstance(v, dict) else v) for k_, v in m.stand(1, 6, 1.35, -6).items()}
low2['spine'], low2['chest'], low2['neck'], low2['head'] = (22, 4, 3), (25, 5, 5), (11, 0, 0), (16, -3, -4)
BOWED2 = arms(low2, (-.90, .16, -.24), A(-.88, .02, 1.02), (0, -.6, -.7), A(.15, -.60, 1.17), LP, (-1, .5, -.3))
SALUTE = arms(m.stand(1, 2, 1.15, 0), (.02, -.10, 1), A(-.17, -.52, 1.56), (.7, .6, 0), A(.46, -.34, 1.22), (.9, .4, -.6), (-1, .2, -.6))
SAL2 = arms(m.stand(1, 0, 1.15, 0), (.02, -.04, 1), A(-.17, -.50, 1.62), (.7, .6, 0), A(.48, -.32, 1.22), (.9, .4, -.6), (-1, .2, -.6))
CUT = arms(m.fight(-1, .22, .75, 24, 4, (0, -.10)), (-.62, -.60, -.42), A(-.74, -.52, 1.10), (.3, -.3, -1), A(.44, -.34, 1.34), LP, (-1, .5, -.3))
K = {}
for f, s_ in ((0, .10), (22, .10), (27, 1.2), (32, 1)):
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, s_, 1))
for k in range(5):
    show(K, f'fx_staff{k}', (6 + k, (.30, 1, .30), (0, 0, -.50), (0, 0, 0)), (16 + k, (.82, 1, .82), (0, 0, -.10), (0, 0, 90)), (30, (.80, 1, .80), (0, 0, .10), (0, 0, 190)), (39 + k // 2, (1.12, 1, 1.12), (0, 0, .10), (0, 0, 270)), (44 + k // 2, (1.35, 1, 1.35), (0, 0, .10), (0, 0, 300)), (47 + k // 2, 0, (0, 0, .10), (0, 0, 310)))
for i, n in enumerate(ORB):
    s0 = 12 + i % 5
    show(K, n, (s0, .2, (0, 0, -.4), (0, 0, -40)), (s0 + 7, .85, (0, 0, 0), (0, 0, 50)), (36, .95, (0, 0, .10), (0, 0, 150)), (45, 0, (0, 0, .5), (0, 0, 220)))
show(K, 'fx_floor', (4, .1), (14, .95), (34, .95), (42, 1.25), (46, 0))
m.play('summon', SUM, {0: BOWED, 12: BOWED2, 18: BOWED2, 28: SALUTE, 34: SAL2, 40: CUT, 44: CUT, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if fr:
            m.preview(sys.argv[1], [((A(0, -.6 if clip == 'attack' else 0, 1.2), 4.6), 45, 25)] * len(fr), clip, [int(x) for x in fr], size=420)
        else:
            m.preview(sys.argv[1], (('body', 20, 3), ('body', 160, 8), ('head', 24, 3), ('body', 45, 58), ('body', -135, 58)), size=700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=0, zoom=1.2), ao=0 if '--draft' in sys.argv else .5)

"""Dravenna, Dragonscale Lancer: a tall knight sealed in crimson dragon plate. Her helmet is a dragon's brow with swept horns and a crest of
scales, a black braid hangs from it; her cape is a real wing with ribs and claws; her lance grows out of an open dragon jaw.

* `scale_` makes every scale: sleeves, thighs, tassets, crest. `jaw_` builds the dragon head of the lance along any axis.
* The wing hangs on seven ribs of four bones. `wrap` lays the ribs round her when she kneels.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human
from forge import _stitch

m = Human('dravenna', 'Dravenna, Dragonscale Lancer', H=2.5, build='f', deck='Dragon', attribute='FIRE', type='Dragon', level=6, atk=2400,
          defense=1700, accent='#ff7a3a', range='melee', reach=3.4,
          lore='She took the scales one by one from the wyrm that burned her city, and it was still alive when she asked for the last. '
               'The horns were a gift, she says, and does not say whose.')
U = m.U
D0, D1, D2, D3 = '#3d0711', '#8e1420', '#cf2f2c', '#ff7a5a'               # crimson, dark to light
K0, K1, K2 = '#120d14', '#2b2430', '#5b5064'                              # black horn and steel
BONE0, BONE1 = '#8a6a4a', '#fff0d2'
EYE, GEM_ = '#ffc23a', '#ff5200'
BRAID = ('#0b080d', '#2a2230', '#7d6f8c')
INK = '#17111a'

human.Form.__init__.__defaults__ = (68, 40)                              # a slightly lighter helmet net than usual: there are many scales to pay for
m.hands(left=62, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK)


def add(g, bone, mirror=False):
    m.add(g, bone)
    if mirror:
        h = g.mirrored()
        h.u, h.t, h.top = (getattr(g, k, None) for k in ('u', 't', 'top'))
        m.add(h, bone.replace('.L', '.R') if bone.endswith('.L') else bone)


def scale_(o, d, n, L, W, bend=8, cols=(D0, D1, D2), edge=GOLD, thick=.018, cup=-.20, shape=(9, .55, .62, .50), sides=10, curl=14, crest=.008):
    """One dragon scale: dark at the root, bright at the free end, a gold rim."""
    g = petal(o, d, n, L, W, bend, bud(*shape), thick, cup, sides, curl, crest)
    return tone(g, [(0, cols[0]), (.45, cols[1]), (1, cols[2])], cols[0], edge, .10, None).use('bone')


def band(at, d, r0, h=.05, seg=20, face=UP):
    """A rolled gold ring of inner radius r0 (heads) round the axis d."""
    return lathe([(r0 * U * .75, -h * U), (r0 * U * 1.12, -h * .9 * U), (r0 * U * 1.24, 0), (r0 * U * 1.12, h * .9 * U), (r0 * U * .75, h * U)], seg, 1, 180).aim(at, d, face).paint(GOLD).use('metal')


def stud(o, n, r0, bone):
    """A small ember in a rolled setting, for the joints."""
    n = unit(n)
    f = UP if abs(n[2]) < .9 else FRONT
    add(lathe([(0, -.3 * r0 * U), (1.25 * r0 * U, -.25 * r0 * U), (1.32 * r0 * U, .10 * r0 * U), (1.0 * r0 * U, .22 * r0 * U)], 16, 2, 180).aim(o, n, f).paint(GOLD).use('metal'), bone)
    g = lathe([(1.0 * r0 * U, .10 * r0 * U), (.72 * r0 * U, .50 * r0 * U), (0, .66 * r0 * U)], 14, 2, 180).grad('#8a2000', GEM_, 'y')
    add(g.aim(o, n, f).use('gem'), bone)


def ember(o, n, r0, tall=1.0, rays=8):
    """A large oval ember in a rolled gold setting with claws -> [setting, stone]."""
    n = unit(n); up = unit(UP - n * (UP @ n)); sd = np.cross(up, n); R = r0 * U
    q = lambda g: g.scale((1, tall, 1)) if False else g
    def oval_(g):
        h = (g.v - o); k = h @ up
        g.v = g.v + np.outer(k * (tall - 1), up)
        return g
    a = lathe([(0, -.4 * R), (1.30 * R, -.35 * R), (1.42 * R, 0), (1.30 * R, .24 * R), (1.10 * R, .26 * R), (.98 * R, .12 * R)], 28, 2, 180).aim(o, n, up).paint(GOLD).use('metal')
    b = lathe([(1.03 * R, .05 * R), (.90 * R, .40 * R), (.55 * R, .66 * R), (0, .76 * R)], 24, 2, 180).aim(o, n, up)
    k = (b.v - o) @ up / R; e = np.hypot(k, (b.v - o) @ sd / R)
    b.col[:, :3] = ramp([(0, '#7a1400'), (.45, '#e83c00'), (1, '#ffa53a')], np.clip(.62 - .5 * k, 0, 1))
    out = [oval_(a), oval_(b.use('gem'))]
    for i in range(rays):
        t = 2 * pi * (i + .5) / rays
        d = up * cos(t) * tall + sd * sin(t)
        out.append(petal(o + d * 1.25 * R, unit(d), n, (.95 if i % 2 else .62) * R, .42 * R, 12, bud(6, .9, .4, .5), .10 * R, -.3, 6, 0).paint(GOLD).use('metal'))
    return out


# ---------------------------------------------------------------- the helmet
F = m.helm((D0, D1, D2), eye=EYE, gem=None, slant=.52, slit=1.05, brow_=(K0, K1), visor=(K0, K1), crest=False,
           holes=False, keel=.075, muzzle=.115, jaw=.24, brow=.03)
hc = lambda x, y, z: m.HC + A(x, y, z) * U
# the dragon's brow: one long plate from the crown to a rounded beak above the eyes
g = petal(hc(0, .06, .545), (0, -1, .10), (0, .1, 1), .98 * U, .56 * U, 62, bud(20, .72, .52, .55), .055 * U, -.46, 22, 6, .040 * U)
add(tone(g, [(0, D1), (.6, D2), (1, D2)], D0, GOLD, .085, None).use('bone'), 'head')
k_ = np.where(g.top & (np.abs(g.u) < .30) & (g.t > .06) & (g.t < .97))[0]    # a dark ridge set in gold along its middle
k_ = k_[np.argsort(g.t[k_])]
P_ = np.array([g.v[k_[np.abs(g.t[k_] - t) < 1e-6]].mean(0) for t in np.unique(g.t[k_])])
nr = unit(np.cross(np.gradient(P_, axis=0), A(1, 0, 0))); nr = nr * np.sign((nr @ A(0, -.4, 1)))[:, None]
w_ = sin(np.linspace(.12, pi - .04, len(P_))) ** .7
add(cord(P_ + nr * .002 * U, nr, .062 * U * w_, .30, False, None, GOLD, 10, 'metal'), 'head')
add(cord(P_ + nr * .010 * U, nr, .046 * U * w_, .75, False, None, K1, 10, 'bone'), 'head')
for q_ in (1, -1):                                                       # nostrils of the beak
    add(ball((.020 * U, .034 * U, .014 * U), 14, 8).rot(24, 0, q_ * 24).move(*hc(q_ * .070, -.690, .150)).paint(K0).use('bone'), 'head')
for k in range(7):                                                       # a crest of scales from the crown to the nape
    a_ = .10 + .30 * k
    n_ = A(0, sin(a_), cos(a_)); t_ = A(0, cos(a_), -sin(a_))
    o = hc(0, .02, .02) + n_ * A(0, .50, .555) * U
    w_ = (.30, .36, .38, .37, .34, .30, .25)[k]
    add(scale_(o - t_ * .05 * U, unit(t_ + n_ * .42), n_, .36 * U, w_ * U, 4, edge=GOLD, thick=.030 * U, shape=(12, .7, .55, .55), sides=16, curl=-6, crest=.016 * U), 'head')
for q_ in (1,):                                                          # great horns with gold rings, smaller ones under them
    P = np.array([hc(.300, -.02, .30), hc(.44, .10, .47), hc(.60, .42, .60), hc(.66, .82, .60), hc(.60, 1.16, .76), hc(.50, 1.36, 1.02)])
    f_ = spline(P, 8)
    q = np.linspace(0, 1, len(f_))
    ridge = 1 + .050 * np.clip(cos(q * 62), -.2, 1) * smoothstep(q, .10, .2) * smoothstep(q, .86, .6)
    g = tube(f_, U * (.112 * (1 - q ** 1.5) + .016) * ridge, 14, 1, sharp=180)
    k_ = np.append(np.repeat(np.linspace(0, 1, (len(g.v) - 2) // 14), 14), [0, 1])
    g.col[:, :3] = ramp([(0, K0), (.45, K1), (.8, '#8f4a3a'), (1, '#ffb07a')], k_)
    add(g.use('bone'), 'head', True)
    for t0, r0 in ((2, .125), (14, .098)):
        T_ = unit(f_[t0 + 1] - f_[t0])
        add(band(f_[t0], T_, r0), 'head', True)
    for (y0, z0), (dx, dy, dz), L, r0 in (((.10, .02), (.42, .90, .10), .62, .062), ((.10, -.18), (.36, .90, -.22), .46, .052)):
        d = unit(A(dx, dy, dz)); o = hc(.40, y0, z0)
        P = spline(np.array([o - d * .06 * U, o + d * L * .4 * U + A(.05, 0, -.02) * U, o + d * L * .8 * U + A(.03, 0, .04) * U, o + d * L * U + A(-.02, 0, .13) * U]), 7)
        g = tube(P, U * (r0 * (1 - np.linspace(0, 1, len(P)) ** 1.6) + .010), 16, 1, sharp=180)
        g.col[:, :3] = ramp([(0, K0), (.6, K1), (1, '#c86a4a')], np.append(np.repeat(np.linspace(0, 1, len(P) ), 16), [0, 1])[:len(g.v)] if len(g.v) == len(P) * 16 + 2 else np.linspace(0, 1, len(g.v)))
        add(g.use('bone'), 'head', True)
    # cheek guard: a scale that hides the hinge, with a stone
    g = scale_(hc(.425, .16, -.02), unit(A(-.12, -.62, -.72)), A(1, -.12, .05), .58 * U, .34 * U, 6, thick=.036 * U, cup=-.30, shape=(14, .55, .45, .55), sides=18, curl=-10, crest=.018 * U)
    add(g, 'head', True)
for q_ in (1, -1):
    stud(hc(q_ * .485, .06, .02), A(q_, -.2, .1), .070, 'head')
zt = lambda x: 147.9 + .30 * abs(x) - .02 * x * x                          # a closed maw: a gold gum line and teeth that lock into each other
P_ = [F.spot(x, zt(x)) for x in np.linspace(-6.6, 6.6, 30)]
Q_, N_ = np.array([q[0] for q in P_]), np.array([q[1] for q in P_])
add(cord(Q_ + N_ * .066 * U, N_, .030 * U * np.sqrt(np.maximum(1 - np.linspace(-1, 1, 30) ** 4, .04)), .9, False, None, K1, 8, 'bone'), 'head')
add(cord(Q_ + N_ * .070 * U + UP * .032 * U, N_, .011 * U, .9, False, None, GOLD, 6, 'metal'), 'head')
for k in range(13):
    x = -5.7 + .95 * k
    long_ = (.150 if k in (3, 9) else .092 if k % 2 else .078) * (1 - .045 * abs(x))
    t_ = [F.spot(x * (1 - .04 * h / 3), zt(x) - long_ * 22.16 * h / 3) for h in range(4)]
    P_ = np.array([q[0] + q[1] * l * U for q, l in zip(t_, (.058, .066, .064, .054))])
    add(rod(P_, np.array([.026, .026, .019, .006]) * U * (1.3 if k in (3, 9) else 1), 7, 2).grad(BONE0, BONE1, 'z').use('bone'), 'head')
m.braidroot = hc(0, .47, .02)
p = np.array([hc(0, .44, .06), hc(0, .64, -.10), hc(.02, .74, -.62), hc(.06, .84, -1.30), hc(.02, .98, -2.0), hc(.05, 1.10, -2.75)])
C_ = m.chain('tail', [p[0], *(spline(p, 8)[[13, 26]]), p[-1]], 'head')
m.soft.append(dict(bones=C_, w=.42, amp=2.2, phase=1))
for g in braid(p, A(0, 1, .1), .150 * U, BRAID, 4, None, 3, .12):
    m._hang(g, C_, p)
fine = spline(p, 12)
for t0 in (2, 30, 52):                                                   # gold rings in the braid
    T_ = unit(fine[t0 + 1] - fine[t0]); r0 = (.150, .135, .112)[(2, 30, 52).index(t0)]
    g = band(fine[t0], T_, r0 * .92, .05, 18, A(0, 1, 0))
    m._hang(g, C_, p)

# ---------------------------------------------------------------- neck, breastplate, belly
def collar():
    """One flared collar that lies on the collar bones and runs to a point over the breast."""
    a = np.linspace(0, 2 * pi, 44, endpoint=False)
    zw = lambda z: m.M(np.stack([0 * z, 0 * z, z / 100], -1))[..., 2]
    fr = np.maximum(cos(a), 0) ** 4
    rows = []
    for q, o in ((0, -.02), (0, .014), (.10, .030), (.38, .016), (.66, .016), (.93, .030), (1, .014), (1, -.02)):
        rad = .270 + .265 * q ** 1.9 + o
        rows.append(np.stack([rad * 1.18 * sin(a) * U, m.P['neck'][1] + .02 * U - (rad * .90 + .07 * q * fr) * cos(a) * U, zw(141.7 + .8 * cos(a + pi) - (8.0 + 5.4 * fr - 1.0 * np.abs(sin(a))) * q)], 1))
    g = _stitch(rows, False, 180)
    g.col[:, :3] = ramp([(0, D0), (.6, D1), (1, D2)], np.repeat([0, 0, .1, .35, .7, 1, 1, .6], 44))
    q_ = np.repeat([0, 0, .1, .38, .66, .93, 1, 1], 44)
    w = .15 + .85 * smoothstep(q_, 0, .8)
    g.w = ('map', {'chest': w, 'neck': 1 - w}, 0)
    m.add(g.use('bone'))
    for k, rr in ((1, .012), (6, .015), (5, .006)):
        c = cord(rows[k], np.stack([sin(a), -cos(a), 0 * a + .2], 1), rr * U, 1, True, None, GOLD)
        w = .15 if k == 1 else 1.0
        c.w = ('map', {'chest': np.full(len(c.v), w), 'neck': np.full(len(c.v), 1 - w)}, 0)
        m.add(c)


    # gold inlay on both sides of the point, and dark neck lames that close the gap under the jaw
    R_ = np.array(rows[1:7]); Q = [0, .1, .38, .66, .93, 1]
    def cs(ang, q):
        i = np.asarray(ang) / (2 * pi) * 44 % 44; i0 = i.astype(int) % 44; f = (i - np.floor(i))[:, None]
        pts = R_[:, i0] * (1 - f) + R_[:, (i0 + 1) % 44] * f
        return np.array([[np.interp(q[j], Q, pts[:, j, k]) for k in range(3)] for j in range(len(q))])
    for sx in (1, -1):
        for a0, q0, sz, turn, fl in ((.62, .52, .24, 200, 1), (1.45, .55, .20, 20, -1)):
            k = np.linspace(0, 1, 34)
            b = math.radians(turn) + fl * 2 * pi * 1.25 * (k - 1); R = sz * (.12 + .88 * k ** 1.2)
            aa, qq_ = a0 + R * cos(b) * 1.0, q0 + R * sin(b) * 1.05
            e = np.linspace(.1, 1.5, 10); d = np.array([-sin(b[-1]), cos(b[-1])]) * fl
            aa, qq_ = np.append(aa, aa[-1] + d[0] * sz * e), np.append(qq_, qq_[-1] + d[1] * sz * e * .6 + sz * .3 * e * e * cos(b[-1]))
            Pp = cs(sx * aa, np.clip(qq_, .12, .90)); h = .002
            N = np.array([sin(sx * aa), -cos(aa), 0 * aa + .7]).T
            c = cord(Pp + unit(N) * .006 * U, N, .0095 * U * (1.2 - .8 * np.linspace(0, 1, len(aa)) ** 2), .9, False, None, GOLD, 6, 'metal')
            c.w = ('map', {'chest': np.full(len(c.v), .8), 'neck': np.full(len(c.v), .2)}, 0)
            m.add(c)
    for j in range(3):
        z0 = zw(138.6 + 2.1 * j); r0 = (.262 - .006 * j) * U
        g = lathe([(r0 * .8, -.02 * U), (r0 * 1.06, -.01 * U), (r0 * 1.04, .05 * U), (r0 * .97, .105 * U), (r0 * .8, .11 * U)], 32, 2, 180).grad(K0, K1, 'z').move(0, m.P['neck'][1] - .02 * U, z0)
        g.w = ('map', {'neck': np.ones(len(g.v))}, 0)
        m.add(g.use('bone'))


collar()
bust = lambda c: 131.0 - c.z - .15 * np.maximum(c.ax - 8.5, 0) ** 1.35
low_ = lambda c: c.z - 108.5 + .55 * np.maximum(10 - c.ax, 0) * (c.y < 0)
m.shell(lambda c: lo(c.z - 95.0, 113 - c.z, c.trunk + 1), .016, (K0, K1), None, mat='bone')
m.shell(lambda c: lo(low_(c), bust(c) - .4, c.trunk + 1), .042, lambda c: ramp([(0, D0), (.5, D1), (1, D2)], (c.z - 103) / 27), GOLD, mat='bone', relax=16, trim_r=.012)
for k in range(5):                                                       # a keel of dark scales from the breast stone to the belly
    p_, n_, w_ = m.spot(0, 107.6 + 3.7 * k)
    g = scale_(p_ + n_ * .058 * U, unit(-UP + n_ * .20), n_, .40 * U, (.24 + .085 * k) * U, 5, (K0, K1, K2), edge=None, thick=.026 * U, shape=(12, .8, .42, .55), sides=18, curl=0, crest=.022 * U)
    g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .86, 1.0)), .86, .97))
    m._put(g, np.tile(w_, (len(g.v), 1)))
for j in range(4):                                                       # four lames round the waist, one under the other, each with a gold edge
    aa = np.linspace(0, 2 * pi, 40, endpoint=False)
    dip = -1.5 * np.maximum(cos(aa), 0) ** 3
    z_ = 99.6 + 3.1 * j
    row = lambda h, o: np.concatenate([m.torso(np.array([a_]), z_ + h + d_, np.array([o * U])) for a_, d_ in zip(aa, dip)])
    rows = [row(h, o) for h, o in ((4.4, .018), (2.6, .046), (1.0, .070), (0, .078), (-.1, .040))]
    g = _stitch(rows, False, 180)
    k_ = np.repeat(np.arange(5), 40)
    g.col[:, :3] = ramp([(0, D0), (1.6, D1), (3, D2), (4, D0)], k_.astype(float))
    w = float(smoothstep(z_, 98, 111))
    W_ = lambda n: ('map', {'hips': np.full(n, .7 * (1 - w)), 'spine': np.full(n, .3 + .3 * w), 'chest': np.full(n, .4 * w)}, 0)
    g.w = W_(len(g.v))
    m.add(g.use('bone'))
    c = cord(rows[3], np.stack([sin(aa), -cos(aa), 0 * aa], 1), .011 * U, 1, True, None, GOLD)
    c.w = W_(len(c.v))
    m.add(c)


def curl_(x, z, size, turn, flip=1, coils=1.35, tail=1.7, off=.052, r=.0085, back=False, mirror=True):
    """A finely stepped scroll on the breastplate, with a bud at its heart."""
    k = np.linspace(0, 1, 38)
    R = size * (.10 + .90 * k ** 1.25)
    b = math.radians(turn) + flip * 2 * pi * coils * (k - 1)
    P = [(x + R[i] * cos(b[i]), z + R[i] * sin(b[i])) for i in range(38)]
    e = np.array(P[-1]); d = np.array([-sin(b[-1]), cos(b[-1])]) * flip; o = np.array([cos(b[-1]), sin(b[-1])])
    P += [tuple(e + d * size * q + o * size * .30 * q * q) for q in np.linspace(.12, tail, 10)]
    for sx in (1, -1) if mirror else (1,):
        h = [q for q in (m.spot(sx * a_, b_, back) for a_, b_ in P) if q is not None]
        Q, N, W = (np.array([q[i] for q in h]) for i in range(3))
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + Q[2:] + 2 * Q[1:-1]) / 4; N[1:-1] = (N[:-2] + N[2:] + 2 * N[1:-1]) / 4
        t = np.linspace(0, 1, len(Q))
        g = cord(Q + N * off * U, N, r * U * (1.25 - .9 * t ** 2), .9, False, W, GOLD, 6, 'metal')
        m._put(g, g.cordw)
        g = ball(r * 2.3 * U, 12, 8).move(*(Q[0] + N[0] * off * U)).paint(GOLD).use('metal')
        m._put(g, np.tile(W[0], (len(g.v), 1)))


curl_(8.6, 121.0, 2.7, -70, 1)
curl_(9.2, 113.2, 1.9, 110, -1, 1.2, 1.3)
p_, n_, w_ = m.spot(0, 121.8)
for g in ember(p_ + n_ * .115 * U + UP * .05 * U, n_ + A(0, 0, .12), .088, 1.35, 10):
    m._put(g, np.tile(w_, (len(g.v), 1)))
# a spine of scales down the back
for k in range(6):
    z = 130 - 5.4 * k
    p_, n_, w_ = m.spot(0, z, True)
    g = scale_(p_ + n_ * .045 * U, unit(-UP + n_ * .30), n_, .27 * U, (.40 - .03 * k) * U, 6, thick=.024 * U, shape=(11, .6, .5, .55), sides=14, curl=8, crest=.012 * U)
    m._put(g, np.tile(w_, (len(g.v), 1)))


# ---------------------------------------------------------------- scale mail on the limbs, plates over it
def mail(name, t0, t1, rows, n, L, W, off, span=pi, cols=(D0, D1, D2)):
    """Even rows of scales round a limb, from the lowest row up, like roof tiles."""
    for q_ in (1, -1):
        nm = name + ('.L' if q_ > 0 else '.R')
        for j in range(rows):
            t = t1 + (t0 - t1) * j / (rows - 1)
            k = n if span >= pi else n + 1 - j % 2
            for i in range(k):
                a = (2 * pi * (i + .5 * (j % 2)) / n) if span >= pi else (i - (k - 1) / 2) * 2 * span / n
                p = m.limb(nm, np.array([t, t + .06]), np.array([a, a]), np.array([off, off]) * U)
                c = m.limb(nm, np.array([t]), np.array([a + pi]), np.array([0.]))[0]
                nr = unit(p[0] - c); d = unit(p[1] - p[0])
                m.add(scale_(p[0], unit(d + nr * .16), nr, L * U, W * U, 5, cols, thick=.013 * U, shape=(7, .5, .95, .55), sides=8, curl=0, crest=.006 * U), nm)


mail('upper', .50, .82, 3, 8, .32, .25, .020)
mail('thigh', .40, .76, 4, 6, .36, .31, .022, 2.0)
# elbow and forearm
m.shell(lambda c: lo((c.fo - .22) * 24, (1.02 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, D2), (1, D0)], (c.fo - .2) / .8), GOLD, mat='bone', lift=lambda c: .045 * smoothstep(c.fo, .60, .22))
for q_ in (1, -1):
    nm = 'fore' + ('.L' if q_ > 0 else '.R')
    f = A(q_, 1, 1)
    for k, (t, L, W) in enumerate(((.86, .40, .30), (.62, .44, .33), (.36, .50, .36))):      # three plates along the outer arm, rising to a fin
        o = m.limb(nm, np.array([t]), np.array([pi * .62]), np.array([.050 * U]))[0]
        e = m.limb(nm, np.array([t - .22]), np.array([pi * .62]), np.array([.060 * U]))[0]
        nr = unit(o - (m.P['wrist'] * f * t + m.P['elbow'] * f * (1 - t)))
        m.add(scale_(o, unit(unit(e - o) + nr * .42), nr, L * U, W * U, 6, thick=.026 * U, shape=(12, .75, .50, .52), sides=14, curl=16, crest=.014 * U), nm)
    for k in range(2):                                                   # a dark keel down the front of the forearm
        o, e = (m.limb(nm, np.array([t]), np.array([-.2 * q_]), np.array([.062 * U]))[0] for t in (.34 + .25 * k, .60 + .25 * k))
        nr = unit(o - (m.P['wrist'] * f * .5 + m.P['elbow'] * f * .5)); nr = unit(nr - unit(e - o) * (nr @ unit(e - o)))
        g = scale_(o, unit(unit(e - o) + nr * .14), nr, .40 * U, (.24 - .03 * k) * U, 4, (K0, K1, K2), None, .024 * U, shape=(11, .85, .5, .5), sides=16, curl=0, crest=.02 * U)
        g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .88, 1.0)), .82, .95))
        m.add(g, nm)
    el = m.P['elbow'] * f
    o = el + A(q_ * .02, .11, 0) * U
    m.add(lathe([(0, .10 * U), (.07 * U, .085 * U), (.115 * U, .03 * U), (.125 * U, -.03 * U), (.10 * U, -.05 * U)], 20, 2, 180).aim(o, A(q_ * .35, 1, -.05), UP).grad(D1, D2, 'z').use('bone'), nm)
    stud(o + unit(A(q_ * .35, 1, -.05)) * .095 * U, A(q_ * .35, 1, -.05), .036, nm)
# legs: knee, greave, sabaton
n_ = len(m.parts)
m.shoes(D1, K0, shaft=.24, trim=GOLD)
for g in m.parts[n_:]:
    if g.w[0] == 'skin':
        g.decimate(2000)
m.shell(lambda c: lo((c.sh - .02) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.95 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, D2), (.6, D1), (1, D0)], c.sh), GOLD, mat='bone')
for q_ in (1, -1):
    nm = 'shin' + ('.L' if q_ > 0 else '.R')
    o = m.limb(nm, np.array([.10]), np.array([0.]), np.array([.060 * U]))[0]
    for k, (aa, L, W, y) in enumerate(((0, .62, .40, .0), (0, .44, .36, .030), (0, .27, .30, .056))):
        m.add(scale_(o + A(0, .02, -.16 + .06 * k) * U + FRONT * y * U, unit(UP + FRONT * .20), FRONT, L * U, W * U, -8, thick=.030 * U, shape=(13, .75, .5, .52), sides=16, curl=22, crest=.016 * U), nm)
    stud(o + FRONT * .145 * U - UP * .06 * U, FRONT + UP * .1, .046, nm)
    for k in range(3):                                                   # keel of the greave
        o2 = m.limb(nm, np.array([.40 + .18 * k]), np.array([0.]), np.array([.050 * U]))[0]
        m.add(scale_(o2, unit(-UP + FRONT * .16), FRONT, .34 * U, (.24 - .02 * k) * U, 4, thick=.020 * U, shape=(9, .75, .45, .55), sides=12, curl=0, crest=.014 * U), nm)
    fo = 'foot' + ('.L' if q_ > 0 else '.R')
    an, to = m.P['ankle'] * [q_, 1, 1], m.P['toe'] * [q_, 1, 1]
    fd = unit((to - an) * [1, 1, 0])
    for k in range(4):
        o2 = an * [1, 1, 0] + fd * (.10 + .15 * k) * U + UP * (.285 - .050 * k) * U
        m.add(scale_(o2, unit(fd - UP * (.42 - .02 * k)), unit(UP + fd * .4), .26 * U, (.29 - .015 * k) * U, 14, thick=.022 * U, cup=-.42, shape=(9, .5, .5, .62), sides=14, curl=0, crest=.010 * U), fo)

# ---------------------------------------------------------------- split coat, scale tassets, belt
wing_hem = lambda a: .70 + .30 * float(smoothstep(abs(a), .8, 2.2)) - .09 * abs(sin(abs(a) * 3.2)) ** .7
m.skirt(100.5, 3.35, .92, gap=1.5, pleats=8, col=(D0, D1), inside='#e8923e', off=.06, deep=.050, nb=12, seg=84, line=False, hem=wing_hem)
m.panel(0, 99, 2.45, .58, (K0, K1), inside='#e8923e', off=.12, tip=.8)
for i, (aa, L, W) in enumerate(((-.78, .92, .46), (.78, .92, .46), (-1.45, 1.06, .50), (1.45, 1.06, .50), (-2.2, .98, .50), (2.2, .98, .50), (pi, .90, .44))):
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    for k in range(3):                                                   # each tasset: three scales, one over the other
        o = m.torso(np.array([aa]), 100.8, np.array([(.075 + .032 * (2 - k)) * U]))[0] - UP * (.20 * k) * U + r_ * (.095 * k) * U
        m.add(scale_(o, unit(-UP + r_ * .44), r_, (L * .56) * U, (W - .03 * k) * U, 8, thick=.026 * U, shape=(12, .55, .55, .60), sides=12, curl=10, crest=.014 * U), b)
m.belt(101.0, .105, .085, K1, tilt=0, thick=.034)


for k in range(3):                                                       # long dark scales down the tabard
    o = m.torso(np.zeros(1), 100.2, np.array([.17 * U]))[0] + (-UP * .40 * (2 - k) + FRONT * (.05 + .055 * k + .05 * (2 - k))) * U
    g = scale_(o, unit(-UP + FRONT * .20), FRONT, (.72 - .05 * k) * U, (.40 + .03 * k) * U, 6, (K0, K1, K2), edge=None, thick=.026 * U, shape=(13, .85, .42, .5), sides=18, curl=6, crest=.026 * U)
    g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .88, 1.0)), .84, .96))
    m.add(g, 'sk0')


# ---------------------------------------------------------------- the dragon jaw: made along an axis, used for the lance and the buckle
def jaw_(B, s, bone, open_=24, teeth=True, low=True, tris=3000):
    """A dragon head looking along B's third axis; B(x, y, z) -> point, y is up; s its size."""
    V_ = lambda x, y, z: B(x * s, y * s, z * s)
    ax = lambda x, y, z: unit(V_(x, y, z) - V_(0, 0, 0))
    ca, sa = cos(math.radians(open_)), sin(math.radians(open_))
    up = lambda x, y, z: V_(x, .10 + y * ca + z * sa, z * ca - y * sa)             # frame of the upper jaw
    dn = lambda x, y, z: V_(x, -.10 + y * ca - z * sa, z * ca + y * sa)            # and the lower one
    T = lambda f, pts, r, **k: tube(np.array([f(*p) for p in pts]), np.asarray(r) * s, k.pop('sides', 16), k.pop('res', 4), up=ax(0, 1, 0), sharp=180, **k)
    put = lambda g: add(g, bone)
    g = fuse([T(up, [(0, .10, -.30), (0, .16, -.05), (0, .17, .18), (0, .12, .45), (0, .09, .72), (0, .06, .92)], [(.24, .18), (.27, .20), (.24, .17), (.18, .11), (.15, .085), (.09, .055)])]
             + [T(up, [(q * .10, .30, .30), (q * .19, .31, .10), (q * .23, .26, -.14)], [.04, .062, .03]) for q in (1, -1)]
             + [ball(.046 * s, 16, 10).move(*up(q * .075, .140, .80)) for q in (1, -1)], .020 * s, 7, tris).paint(D2)
    k = (g.v - V_(0, 0, 0)) @ ax(0, 0, 1) / s
    g.col[:, :3] = ramp([(0, D0), (.4, D1), (1, D2)], (k + .3) / 1.0)
    put(g.use('bone').surface('smooth'))
    if low:
        g = T(dn, [(0, -.05, -.24), (0, -.10, .0), (0, -.10, .3), (0, -.07, .58), (0, -.04, .78)], [(.21, .09), (.20, .085), (.15, .065), (.12, .052), (.06, .035)])
        g.col[:, :3] = ramp([(0, D0), (1, D1)], np.linspace(0, 1, len(g.v)))
        put(g.use('bone'))
    for q in (1, -1):
        lip = [(q * .235, .02, -.02), (q * .215, .015, .20), (q * .165, .010, .46), (q * .130, .010, .72), (q * .05, .015, .925)]
        put(T(up, lip, [.012, .020, .020, .018, .012], sides=7).paint(GOLD).use('metal'))
        if low:
            lip = [(q * .19, -.035, .02), (q * .145, -.045, .30), (q * .112, -.030, .58), (q * .035, -.015, .785)]
            put(T(dn, lip, [.010, .016, .015, .010], sides=7).paint(GOLD).use('metal'))
        if teeth:
            for x, z, L in ((.150, .34, .10), (.140, .52, .12), (.118, .70, .16), (.060, .86, .10)):
                put(T(up, [(q * x, .03, z), (q * x * .97, -.045 * L / .1, z + .012), (q * x * .92, -L, z + .035)], [.034, .026, .007], sides=7, res=3).paint(BONE1).use('bone'))
            for x, z, L in ((.118, .36, .09), (.102, .54, .13), (.045, .70, .09)) if low else ():
                put(T(dn, [(q * x, -.03, z), (q * x, .03, z + .010), (q * x * .95, L, z + .03)], [.030, .022, .007], sides=7, res=3).paint(BONE1).use('bone'))
        o = up(q * .205, .235, .165)
        nr = unit(ax(q * .9, .42, .30))
        put(ball((.056 * s, .050 * s, .036 * s), 16, 10).aim(o, nr, ax(0, 1, 0)).paint(EYE).use('glow:' + EYE))
        put(ball((.016 * s, .048 * s, .020 * s), 12, 8).aim(o + nr * .030 * s, nr, ax(0, 1, 0)).paint(K0).use('bone'))
        w0, w1 = up(q * .150, .270, .40), up(q * .215, .345, -.02)               # a heavy black brow over the eye
        g = petal(w1, unit(w0 - w1), unit(ax(q * .55, .8, .05)), .52 * s, .20 * s, 16, bud(11, .8, .7, .5), .050 * s, -.35, 12, 10, .02 * s)
        put(tone(g, [(0, K0), (1, K1)], K0, GOLD, .08, None).use('bone'))
        for (x, y, z), (dx, dy, dz), L, r in (((.17, .30, -.08), (.36, .42, -.86), .92, .078), ((.24, .13, -.14), (.52, .05, -.86), .58, .060), ((.21, -.05, -.16), (.50, -.30, -.82), .42, .050)):
            d = np.array([q * dx, dy, dz]); p0 = np.array([q * x, y, z])
            c = [p0 - d * .06, p0 + d * L * .38 + [q * .04, .04, 0], p0 + d * L * .76 + [q * .02, .10, 0], p0 + d * L + [-q * .03, .22 * L, 0]]
            g = T(up, [tuple(v) for v in c], [r, r * .85, r * .5, .012], sides=11)
            g.col[:, :3] = ramp([(0, K0), (.6, K1), (1, '#e08a5a')], np.linspace(0, 1, len(g.v)))
            put(g.use('bone'))
    for i in range(4):                                                    # scales down the middle of the snout
        z = .46 - .21 * i
        put(scale_(up(0, .225 + .045 * i - .015 * i * i, z), unit(up(0, .10, z - 1) - up(0, 0, z)), unit(up(0, 1, 0) - up(0, 0, 0)), .30 * s, (.17 + .035 * i) * s, 4, thick=.030 * s, shape=(10, .7, .5, .55), sides=12, curl=10, crest=.016 * s))


f_ = m.torso(np.zeros(1), 100.9, np.array([.150 * U]))[0]                  # the buckle: an ember between two gold wings
for g in ember(f_, FRONT, .105, 1.0, 0):
    m.add(g, 'hips')
for q_ in (1, -1):
    for k in range(3):
        d = unit(A(q_, .10, .62 - .55 * k))
        m.add(petal(f_ + d * .08 * U, d, FRONT, (.34 - .05 * k) * U, .12 * U, 10, bud(9, .9, .35, .5), .024 * U, -.3, 8, 30, .010 * U).paint(GOLD).use('metal'), 'hips')

# ---------------------------------------------------------------- shoulders: domes, flaring scales, a horn
for q_ in (1, -1):
    nm = 'upper' + ('.L' if q_ > 0 else '.R')
    e_ = unit(A(q_ * .70, 0, .72))
    for k, (R, dx, dz) in enumerate(((.475, .035, -.12), (.42, .15, -.31))):  # two domes, one under the other
        v_ = np.linspace(0, 1.22, 8)
        pf = [(R * U * sin(v), R * U * .78 * cos(v)) for v in v_] + [((R - .03) * U * sin(v), (R - .03) * U * .78 * cos(v)) for v in v_[::-3]]
        g = lathe(pf, 28, 1, 180)
        g.col[:, :3] = ramp([(0, D0), (1, D2)], smoothstep(g.v[:, 2], .2 * U, R * U * .78) if k == 0 else smoothstep(g.v[:, 2], R * U * .74, .3 * U))
        o = m.P['shoulder'] * [q_, 1, 1] + A(q_ * dx, 0, dz) * U
        ed = unit(A(q_ * (.62 + .30 * k), 0, .80 - .42 * k))
        add(g.aim(o, ed, FRONT).use('bone'), nm)
        t = np.linspace(0, 2 * pi, 32, endpoint=False)
        Pd = np.stack([R * U * sin(1.22) * cos(t), R * U * sin(1.22) * sin(t), np.full(32, R * U * .78 * cos(1.22))], 1)
        add(cord(Pd, np.stack([cos(t), sin(t), 0 * t + .5], 1), .014 * U, 1, True, None, GOLD).aim(o, ed, FRONT), nm)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .04, 0, .06) * U
    big = 1.18 if q_ > 0 else 1.0
    for k, (ang, L, W, up_, lift) in enumerate(((-52, .62, .46, -.02, .17), (52, .62, .46, -.02, .17), (-26, .80, .50, .10, .19), (26, .80, .50, .10, .19), (0, 1.0, .56, .30, .28))):
        r = math.radians(ang)
        d = unit(A(q_ * cos(r), sin(r), up_))
        o = c + UP * lift * U - d * .10 * U
        g = scale_(o, d, UP, L * big * U, W * big * U, 34, thick=.036 * U, cup=-.30, shape=(13, .72, .50, .50), sides=14, curl=62, crest=.022 * U)
        g.w = ('map', {'chest': np.full(len(g.v), .68), nm: np.full(len(g.v), .32)}, 0)      # they ride between chest and arm
        m.add(g)
    o = c + A(q_ * -.02, .0, .33) * U
    for g in ember(o + A(q_ * .04, -.08, .045) * U, A(q_ * .2, -.45, .9), .085, 1.0, 0):
        m.add(g, 'chest')

# ---------------------------------------------------------------- the great lance
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('lance', B(0, 0, .2), B(0, 0, 4.5), 'hand.R')
P = lambda *q: np.array([B(*v) for v in q])
add(rod(P((0, 0, -2.25), (0, 0, .75)), .050 * U, 18, 3).paint(K1).use('bone'), 'lance')
for z0 in (-.34, .34, -1.1, -1.9):
    add(band(B(0, 0, z0), ax, .066, .05, 18, side), 'lance')
h = np.linspace(0, 1, 70)
add(cord(g_ + np.outer(.054 * U * cos(h * 50), side) + np.outer(.054 * U * sin(h * 50), pn) + np.outer((-.30 + .60 * h) * U, ax), np.outer(cos(h * 50), side) + np.outer(sin(h * 50), pn), .010 * U, 1, False, None, D1), 'lance')
for k in range(4):                                                       # the butt: four claws round an ember
    b0 = pi / 2 * k
    d = side * cos(b0) + pn * sin(b0)
    q = [B(0, 0, z) + d * r * U for z, r in ((-2.12, .05), (-2.28, .13), (-2.46, .12), (-2.60, .03))]
    add(rod(np.array(q), [.036 * U, .034 * U, .024 * U, .009 * U], 8, 3).grad(K1, GOLD, 'z').use('bone'), 'lance')
add(ball(.072 * U, 18, 12).move(*B(0, 0, -2.38)).paint(GEM_).use('glow:' + GEM_), 'lance')
LS = 1.22 * U                                                            # the open jaw is the guard
jaw_(lambda x, y, z: B(0, 0, .92) + side * x - pn * y + ax * z, LS, 'lance', 25)
for k in range(8):                                                       # a collar of scales that shields the hand
    b0 = 2 * pi * k / 8
    d = side * cos(b0) + pn * sin(b0)
    add(scale_(B(0, 0, .74) + d * .10 * U, unit(-ax * .72 + d * .80), unit(d + ax * .6), .46 * U, .32 * U, 26, thick=.026 * U, shape=(12, .7, .5, .55), sides=10, curl=-10, crest=.014 * U), 'lance')
z = np.linspace(0, 1, 28)                                                # the shaft: fluted steel, twisted, thick as an arm at the root
n6 = 36
th = np.linspace(0, 2 * pi, n6, endpoint=False)
rows, cc = [], []
for q in z:
    r = U * (.150 * (1 - q) ** .82 + .016) * (1 + .115 * np.abs(cos(3 * th)) ** .8 * (1 - .6 * q))
    tw = th + q * 5.2
    rows.append(B(0, 0, 1.02 + 4.35 * q) + np.outer(r * cos(tw), side) + np.outer(r * sin(tw), pn))
    f = np.abs(cos(3 * th)) ** .8
    c0 = ramp([(0, D0), (.34, D1), (.50, '#b9a6a4'), (.72, '#e9dfd8'), (1, '#fffaf4')], f)
    cc.append(c0 * (1 - .0 * q))
g = _stitch(rows, True, 180)
g.col[:, :3] = np.vstack([*cc, cc[0][:1], cc[-1][:1]])
add(g.use('bone'), 'lance')
add(ball((.020 * U, .020 * U, .030 * U), 12, 8).aim(B(0, 0, 5.37), ax, side).paint('#fff6ee').use('metal'), 'lance')
for z0, r0 in ((.235, .118), (.52, .080), (.76, .048)):
    add(band(B(0, 0, 1.02 + 4.35 * z0), ax, r0 * 1.12, .045, 22, side), 'lance')

# ---------------------------------------------------------------- the wing cape
RIBS, NB = 7, 4
ur = np.linspace(-1, 1, RIBS)
CLEN = 4.95
z1 = m.M(A(0, 0, 1.33))[2]
yb = m.torso(pi, 126)[1] + .20 * U


def cpt(u, q, o=0.0, hem=True):
    """The wing at rest: u across (-1 her right, 1 her left), q down, o out of the cloth."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    f = (np.clip(u, -1, 1) + 1) / 2 * (RIBS - 1) % 1
    sag = sin(pi * f)
    L = CLEN * (1 - .150 * sag ** .75 * smoothstep(q, .35, 1) * hem) * (1 - .10 * np.abs(u) ** 2)
    w = (.90 + 1.75 * q ** .9) * U
    y = yb + (.12 * q ** .5 + .80 * q ** 1.5) * U - .50 * U * np.abs(u) ** 2.4 * (1 - .55 * q) - .13 * U * sag * q ** .5
    return np.stack([u * w, y + o, z1 - q * L * U - .08 * U * np.abs(u) ** 1.6 * (1 - q)], -1)


for i, u in enumerate(ur):
    m.chain(f'rib{i}x', [cpt(u, v) for v in np.linspace(.02, 1, NB + 1)], 'chest')
    m.soft.append(dict(bones=[f'rib{i}x1', f'rib{i}x2'], w=.46, gain=.75, amp=2.0, phase=u * 1.4, most=28))
    m.soft.append(dict(bones=[f'rib{i}x3', f'rib{i}x4'], w=.40, gain=.5, amp=2.0, phase=u * 1.4 - 1.4, most=10))


def cweights(u, q):
    f = np.clip((u + 1) / 2 * (RIBS - 1), 0, RIBS - 1); i0 = np.minimum(f.astype(int), RIBS - 2); r = f - i0
    t = np.clip((q - .02) / .98, 0, 1) * NB
    w = {'chest': 1 - smoothstep(t, 0, .45)}
    for i in range(RIBS):
        a = (i0 == i) * (1 - r) + (i0 + 1 == i) * r
        for k in range(NB):
            on = smoothstep(t, 0, .45) if k == 0 else smoothstep(t, k - .45, k + .45)
            of = smoothstep(t, k + .55, k + 1.45) if k < NB - 1 else 0
            w[f'rib{i}x{k + 1}'] = a * on * (1 - of)
    s = sum(w.values())
    return {b: v / s for b, v in w.items()}


uu, qq = np.linspace(-1, 1, 6 * 10 + 1), np.linspace(0, 1, 20)
rows, cu, cq, out = [], [], [], []
for q in qq:
    a, b = cpt(uu, q, .010 * U), cpt(uu, q, -.010 * U)
    e = lambda s: cpt(np.array([s]), q) + A(s * .012 * U, 0, 0)
    rows.append(np.vstack([a, e(1), b[::-1], e(-1)]))
    cu.append(np.concatenate([uu, [1], uu[::-1], [-1]])); cq.append(np.full(len(rows[-1]), q)); out.append(np.concatenate([np.ones(62, bool), np.zeros(62, bool)]))
g = _stitch(rows, True, 180)
cu, cq, out = np.concatenate([*cu, [0, 0]]), np.concatenate([*cq, [0, 1]]), np.concatenate([*out, [True, True]])
sg = sin(pi * ((cu + 1) / 2 * (RIBS - 1) % 1))
g.col[:, :3] = ramp([(0, D2), (.35, D1), (1, D0)], np.clip(.15 + .55 * sg + .25 * (1 - cq), 0, 1))
g.col[~out, :3] = ramp([(0, '#5a1a10'), (.6, '#c8602a'), (1, '#ffb45a')], np.clip(.15 + .85 * cq - .30 * (1 - sg), 0, 1))[~out]
g.w = ('map', cweights(cu, cq), 0)
m.add(g.use('cloth'))
hem = cpt(uu, 1.0)
c = cord(hem, np.tile(A(0, 1, .1), (len(uu), 1)), .013 * U, 1, False, None, GOLD)
c.w = ('map', cweights(np.concatenate([np.repeat(uu, 6), [-1, 1]]), np.ones(len(c.v))), 0)
m.add(c)
for i, u in enumerate(ur):                                               # ribs: black horn, a knuckle, a claw at the end
    q = np.linspace(0, 1.045, 22)
    P_ = cpt(np.full(22, u), np.minimum(q, 1), .020 * U)
    P_[-2:] += np.outer([.03, .10], A(u * .3, .5, -1)) * U
    r = U * (.046 * (1 - np.clip(q, 0, 1)) ** .7 + .020 + .024 * np.exp(-((q - .02) / .05) ** 2) + .022 * np.exp(-((q - .40) / .028) ** 2))
    r[-1] = .006 * U
    g = tube(P_, r, 9, 1, sharp=180)
    k_ = np.append(np.repeat(np.linspace(0, 1, (len(g.v) - 2) // 9), 9), [0, 1])
    g.col[:, :3] = ramp([(0, K1), (.6, D0), (.9, K1), (1, '#e08a5a')], k_)
    g.w = ('map', cweights(np.full(len(g.v), u), np.clip(k_ * 1.045, 0, 1)), 0)
    m.add(g.use('bone'))
    for q0 in (.40,):
        p0 = cpt(np.array(u), q0, .020 * U)
        d = unit(cpt(np.array(u), q0 + .02) - cpt(np.array(u), q0 - .02))
        g = band(p0, d, .062, .04, 14, A(0, 1, 0))
        g.w = ('map', cweights(np.full(len(g.v), u), np.full(len(g.v), q0)), 0)
        m.add(g)
for q_ in (1, -1):                                                       # the wing's thumbs: horns that rise behind the shoulders
    o = cpt(np.array(q_ * 1.0), 0) + A(0, .02, -.02) * U
    P_ = np.array([o - UP * .10 * U, o + A(q_ * .06, .10, .16) * U, o + A(q_ * .22, .22, .46) * U, o + A(q_ * .30, .16, .82) * U])
    g = rod(P_, [.085 * U, .080 * U, .052 * U, .012 * U], 11, 6)
    g.col[:, :3] = ramp([(0, K0), (.6, K1), (1, '#e08a5a')], np.linspace(0, 1, len(g.v)))
    add(g.use('bone'), 'chest')
    add(band(P_[1], unit(P_[2] - P_[0]), .090, .05, 18, FRONT), 'chest')


# ---------------------------------------------------------------- posture
def hands_(p, at, along, palm=(1, -.2, 0), left=None, lpole=(1, .6, -.1), pole=(-.9, .5, -.6), lw=None):
    m.hold(p, -1, A(*at), along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', A(*left), lpole, lw)
    return p


def proud(dz=0, tilt=0):
    """Feet apart, the weight on the left leg, the right foot thrown forward, shoulders turned against the hips, chin down."""
    p = m.fight(-1, .06, .74, 24, -3)
    p['hips'] = dict(rot=(-1, -5, 20), loc=(.13 * U, .06 * U, (-.13 + dz) * U))
    p['spine'] = (-3, 3, -8); p['chest'] = (-3 + tilt, 6, -16); p['neck'] = (5, -2, 2); p['head'] = (5 - tilt, -4, -4)
    m.place(p, 'leg.L', (.60 * U, .34 * U, m.P['ankle'][2]), (.8, -1, 0), 42)
    m.place(p, 'leg.R', (-.42 * U, -.66 * U, m.P['ankle'][2]), (-.35, -1, .1), -12)
    return p


READY = hands_(proud(), (-.70, -.44, 1.20), (-.46, -.22, .86), (.95, -.3, .2), (.37, -.10, 1.33), (1, .35, .05))
for i, u in enumerate(ur):                                               # the wing stands a little open
    READY[f'rib{i}x1'] = (6, -9 * u, 0); READY[f'rib{i}x3'] = (7, -5 * u, 0)
READY['hand.L'] = (0, 55, 0)
m.stance(READY)

if '--stat' in sys.argv:
    import inspect
    m._dress()
    from collections import Counter
    c_ = Counter()
    for g in m.parts:
        c_[g.mat.split(':')[0], g.w[1][0] if g.w[0] == 'rigid' else 'body'] += sum(len(f) - 2 for f in g.f)
    for k, v in c_.most_common(24):
        print(k, v)
    sys.exit()

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def flame(L, W, lean=.35, seed=0):
    """A tongue of fire standing on the origin: white-gold at the foot, crimson and clear at the tip."""
    q = np.linspace(0, 1, 11)
    P_ = np.stack([W * 1.15 * sin(q * 5.2 + seed) * q, lean * L * q ** 1.8, L * q], 1)
    r = W * np.maximum(sin(pi * np.minimum(q ** .48, 1)), .02) ** 1.1 * (1 - .30 * q) + .002
    g = tube(P_, r, 8, 1, sharp=180)
    k = np.append(np.repeat(q, 8), [0, 1])[:len(g.v)] if len(g.v) == 90 else np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp([(0, '#fff0b8'), (.30, '#ffc23a'), (.62, '#ff6a1c'), (1, '#c8201c')], k)
    g.col[:, 3] = np.clip(1.25 - 1.15 * k ** 1.5, 0, 1) * smoothstep(k, -.05, .10)
    return g.use('fx')


TOP, TIP = A(-.10, -1.55, 2.95), A(-.10, -3.40, .62)                     # the line of the plunge and the place it strikes
AX = unit(TIP - TOP); LEN = np.linalg.norm(TIP - TOP)
ex = A(1, 0, 0); ey = np.cross(AX, ex)
for k in range(3):                                                      # three ribbons of fire that wind round the falling lance
    n = fxb(f'fx_spiral{k}', TIP, -AX, 1.0)
    q = np.linspace(0, 1, 44)
    a_ = 2 * pi * (1.55 * q ** .85 + k / 3)
    R = .10 + .62 * q ** .9
    w = .20 * sin(pi * q ** .7) ** .8 * (1 + .22 * sin(q * 34 + 2 * k)) + .004
    C = TIP - np.outer(q * LEN * 1.05, AX)
    o_ = np.outer(cos(a_), ex) + np.outer(sin(a_), ey)
    rows = [C + o_ * R[:, None] - np.outer(w * s_, AX) + o_ * (w * .35 * (1 - s_ * s_))[:, None] for s_ in (-1, -.35, .35, 1)]
    v = np.stack(rows, 1).reshape(-1, 3)
    f = [(4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j) for i in range(43) for j in range(3)]
    c = np.zeros((len(v), 4))
    for j, cs_ in enumerate((((0, '#fffbe0'), (.4, '#ffe08a'), (1, '#ff9a2a')), ((0, '#ffe9a0'), (.4, '#ffb52e'), (1, '#ff5a1a')), ((0, '#ffc23a'), (.4, '#ff6a1c'), (1, '#c8201c')), ((0, '#ff8a2a'), (.4, '#d8301c'), (1, '#8e1420')))):
        c[j::4, :3] = ramp(cs_, q)
        c[j::4, 3] = np.minimum(1, 6 * q) * smoothstep(q, 1.0, .55) * (1, 1, .95, .75)[j]
    m.add(Geo(v, f, c, mat='fx', sharp=180), n)
fxb('fx_star', TIP)
m.add(star(1.7, 8, .10, '#ffffff', '#ffd27a').aim(TIP, (0, 1, .55), UP).move(0, .25, .15), 'fx_star')
fxb('fx_ring', TIP)
m.add(disc_ring(1.0, .16, 64, '#ffffff', '#ff8a2a', 1, 0).aim(TIP, (0, 1, .5), UP), 'fx_ring')
GR = A(0, 0, .045)
fxb('fx_ground', GR)                                                     # a ring of fire on the floor
m.add(disc_ring(1.0, .22, 72, '#ffe08a', '#e8401a', 1, 0).aim(GR, UP, FRONT), 'fx_ground')
NF = 12
FL = []
for i in range(NF):                                                      # tongues of flame: a crown where the lance strikes, a ring round the wing
    a_ = 2 * pi * (i + .5) / NF
    d = A(sin(a_), -cos(a_), 0)
    o = d * 1.05
    n = fxb(f'fx_flame{i}', o)
    m.add(flame((1.0, .66, .82)[i % 3], (.125, .095, .11)[i % 3], -.12, i * 1.7).rot(0, 0, math.degrees(a_) + 180).move(*o), n)
    FL.append((d, o))
SP = []
rnd = np.random.default_rng(8)
for i in range(12):
    n = fxb(f'fx_spark{i}', TIP)
    d = unit(A(cos(2.4 * i), rnd.uniform(-.5, .5), abs(sin(2.4 * i)) + .35))
    SP.append(d)
    m.add(ball((.020, .020, .060), 8, 6).aim(TIP, d).paint('#ffd27a').use('glow:#ffb52e'), n)


# ---------------------------------------------------------------- the moves
def air(y, z, pitch, bend, legs, turn=0, head=0):
    """A body in the air: hips moved by (y, z) metres and pitched forward; legs: ankle offsets (x, y, z) from rest in heads, left and right."""
    p = dict(hips=dict(rot=(pitch, 0, turn), loc=(0, y, z)), spine=(bend * .5, 0, 0), chest=(bend * .5, 0, 0), neck=(head * .4, 0, 0), head=(head * .6, 0, 0))
    Dh = m._D(p, 'hips'); Qh = Dh.to_quaternion()
    for n, q, o in (('.L', 1, legs[0]), ('.R', -1, legs[1])):
        p['foot' + n] = (48, 0, 0)
        m.place(p, 'leg' + n, Dh @ Vector(m.P['ankle'] * [q, 1, 1] + A(*o) * U), Qh @ Vector((q * .25, -1, 0)))
    p['shout'] = dict(scale=.001)
    return p


def lance_(p, along, at, *a, **k):
    return hands_(p, at, along, *a, **k)


def wings(p, back, open_, tail=0):
    """Lay the ribs: swung back, opened to the sides, the ends curled."""
    for i, u in enumerate(ur):
        p[f'rib{i}x1'] = (back, -open_ * u, 0)
        p[f'rib{i}x2'] = (tail, -open_ * .25 * u, 0); p[f'rib{i}x3'] = (tail, -open_ * .15 * u, 0)
    return p


BREATH = hands_(proud(-.035, -2.5), (-.71, -.43, 1.215), (-.44, -.21, .87), (.95, -.3, .2), (.375, -.10, 1.345), (1, .35, .05))
BREATH['hand.L'] = (0, 55, 0)
wings(BREATH, 9, 12, 2)
for i, u in enumerate(ur):
    READY[f'rib{i}x2'] = (0, 0, 0); BREATH[f'rib{i}x3'] = (5, -7 * u, 0)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 70), loop=True, step=3)

ATT, HIT = 74, 34
DN = tuple(AX)
COIL = wings(lance_(m.fight(-1, .95, 1.0, 30, 26, (0, .45)), (-.12, -.95, .28), (-.42, .12, 1.10), (.6, 0, -.8), (.55, .45, .95), (.8, .5, -.2), (-1, .7, .3)), 4, 4, 6)
LEAP = wings(lance_(air(-.45, .95, -6, -14, ((.05, .10, .10), (0, -.75, 1.05)), 0, 0), (-.10, -.15, .98), (-.42, -.62, 3.02), (.5, -.8, 0), (.62, -.30, 2.45), (1, .5, -.3), (-1, .3, .2)), 26, 26, 8)
APEX = wings(lance_(air(-.80, 1.55, 22, 10, ((.05, .75, .95), (0, .15, .55)), 0, -14), (-.04, -.72, -.50), (-.32, -1.30, 3.35), (.5, 0, -.8), (.36, -1.62, 2.95), (1, .3, .4), (-1, .5, .6)), 34, 40, 6)
DIVE = wings(lance_(air(-1.05, 1.25, 62, 10, ((.05, .30, .35), (0, .05, .0)), 0, -34), DN, (-.14, -1.86, 2.55), (.6, 0, -.6), (.30, -1.60, 2.42), (1, .2, .4), (-1, .5, .6)), 14, 30, 4)
STRIKE = wings(lance_(air(-1.42, .80, 70, 12, ((.05, .35, .45), (0, .05, .05)), 0, -40), DN, tuple(TIP - AX * 5.37 * U + A(0, 0, .02)), (.6, 0, -.6), (.32, -2.0, 2.0), (1, .2, .4), (-1, .5, .6)), 8, 34, 4)
Y1 = -1.68 / U
G1 = unit(A(0, -.66, -.75))
LAND = wings(lance_(m.fight(-1, .95, 1.10, 25, 26, (0, Y1)), tuple(G1), tuple(A(-.10, -3.38, .06) - G1 * 5.37 * U), (.6, 0, -.6), (.34, -2.05, 1.16), (1, .2, -.4), (-1, .5, .4)), 38, 30, 6)
HOLD = wings(lance_(m.fight(-1, .85, 1.10, 25, 20, (0, Y1)), tuple(G1), tuple(A(-.10, -3.38, .06) - G1 * 5.37 * U + A(0, 0, .02)), (.6, 0, -.6), (.40, -2.0, 1.22), (1, .2, -.4), (-1, .5, .4)), 12, 14, 2)
HOP = wings(lance_(air(-.95, .30, 8, 6, ((.12, -.35, .35), (-.10, .10, .25)), 5, -4), (-.40, -.55, .85), (-.52, -1.30, 1.55), (.9, -.3, .1), (.52, -1.20, 1.60), (1, .2, -.4)), 22, 24, 6)
K = m.blink({}, 58)
for k in range(3):
    show(K, f'fx_spiral{k}', (24, (.25, .25, .25), (0, -.1, .75)), (HIT - 5, (.9, .85, .9), (0, 0, .25), (0, 0, 0)), (HIT, (1.0, 1.0, 1.0), (0, 0, 0), (0, 0, 0)), (HIT + 5, (1.35, .75, 1.35)), (HIT + 9, (1.6, .1, 1.6)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.35), (HIT + 10, 1.7), (HIT + 12, 0))
FO = A(TIP[0], TIP[1], 0)
show(K, 'fx_ground', (HIT, .1, tuple(FO)), (HIT + 6, 1.0, tuple(FO)), (HIT + 14, 1.25, tuple(FO)), (HIT + 20, 0, tuple(FO)))
for i, (d, o) in enumerate(FL):
    at_ = lambda r: tuple(FO + d * r - o)
    j = i % 3
    show(K, f'fx_flame{i}', (HIT, .1, at_(.15)), (HIT + 4 + j, (1.25, 1.55, 1.25), at_(.55)), (HIT + 11 + j, (1.1, 1.2, 1.1), at_(.95)), (HIT + 18 + j, (.5, .1, .5), at_(1.15)))
for i, d in enumerate(SP):
    r = 1.0 + .35 * (i % 3)
    show(K, f'fx_spark{i}', (HIT + 1, .6, (0, 0, 0)), (HIT + 7, 1.3, tuple(d * r)), (HIT + 14, 1.0, tuple(d * 1.5 * r - A(0, 0, .15))), (HIT + 21, 0, tuple(d * 1.7 * r - A(0, 0, .5))))
m.play('attack', ATT, {9: COIL, 13: COIL, 19: LEAP, 25: APEX, HIT - 3: DIVE, HIT: STRIKE, HIT + 6: LAND, 53: HOLD, 62: HOP}, K, hit=HIT)

DEF, GA, GB = 66, 15, 46


def kneel(dz=0, lean=8, head=12, back=0):
    """Down on the right knee, the left foot forward, the lance upright before her like a standard."""
    kz = m.P['knee'][2] - m.P['ankle'][2]
    hz = m.bones['thigh.R'][0][2] - np.linalg.norm(np.subtract(m.bones['shin.R'][0], m.bones['thigh.R'][0]))      # so far down until the knee meets the floor
    p = dict(hips=dict(rot=(lean, 0, -8), loc=(0, .10 + back, -(hz - .11) + dz)), spine=(lean * .5, 0, 3), chest=(lean * .5, 0, 5), neck=(head * .4, 0, 0), head=(head * .6, 0, 0))
    m.place(p, 'leg.L', (.17, -.42 + back, m.P['ankle'][2]), (.25, -1, .2), 8)
    p['foot.R'] = (40, 0, 0)
    m.place(p, 'leg.R', (-.17, .10 + back + kz * .97, .13), (-.15, -1, -1.2))
    lance_(p, (.02, .02, 1), (-.17, -.50 + back, .97 + dz * .5), (.9, -.3, 0), (-.12, -.48 + back, 1.14 + dz * .5), (1, -.1, -.5), (-1, .2, -.5))
    p['shout'] = dict(scale=.001)
    return p


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


WRAP = None                                                              # how far the wing is closed, by frame


def wrap(a, f):
    """The wing folds round her: every rib swings forward and down until the seven stand like the staves of a barrel."""
    w = curve(f, WRAP)
    if w < 1e-3:
        return
    sq = 1 + .10 * curve(f, SQUEEZE)
    c = a.at('chest', Vector(m.bones['chest'][0])); c = A(c.x, c.y - .16, 0)
    for i, u in enumerate(ur):
        s_ = 1 if u >= 0 else -1
        lag = np.clip(w * 1.25 - .25 * (1 - abs(u)), 0, 1)
        J = np.array(a.at(f'rib{i}x1', a.h[f'rib{i}x1']))
        for k, (g_k, R_, z_) in enumerate(((.62, .60, 1.30), (.90, .84, 1.00), (1.0, .90, .58), (1.0, .86, .08))):
            b = f'rib{i}x{k + 1}'
            ph = s_ * math.radians(180 - 166 * abs(u) * g_k)
            out_ = A(sin(ph), -cos(ph), 0)
            T_ = c + out_ * R_ * sq + UP * z_
            h0, h1 = np.array(a.h[b]), np.array(a.tl[b])
            L_ = np.linalg.norm(h1 - h0)
            e = unit(T_ - J); J = J + e * L_
            M0, M1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in
                      ((unit(h1 - h0), unit(UP * 0 + A(0, 1, 0) - unit(h1 - h0) * (A(0, 1, 0) @ unit(h1 - h0)))), (e, unit(out_ - e * (out_ @ e) + 1e-6 * UP))))
            a.turn(b, a.d(b).to_quaternion().slerp((M1 @ M0.transposed()).to_quaternion(), float(lag)))


WRAP, SQUEEZE = {0: 0, 5: 0, GA + 1: 1, GB: 1, GB + 13: 0, DEF: 0}, {0: 0, 24: 0, 27: -1, 31: .4, 36: 0, DEF: 0}
KN, KN2 = kneel(), kneel(-.03, 14, 18, .07)
K = m.blink({}, 27, 56, shut=.35)
show(K, 'fx_ground', (GA - 4, .3), (GA + 4, 1.12), (26, 1.05), (31, 1.35), (GB, 1.1), (GB + 8, 0))
IM = tuple(A(0, -1.10, .95) - TIP)
show(K, 'fx_star', (26, .2, IM), (29, .75, IM), (35, 0, IM))
for i, (d, o) in enumerate(FL):
    j = i % 3
    show(K, f'fx_flame{i}', (GA - 4 + j, .1), (GA + 4 + j, (1, 1.15, 1), tuple(d * .08)), (22 + j, (1, .85, 1), tuple(d * .05)), (29, (1.2, 1.7, 1.2), tuple(d * .22)), (37 + j, (1, .9, 1), tuple(d * .06)), (GB, (1, 1.1, 1), tuple(d * .08)), (GB + 8 + j, 0, tuple(d * .2)))
m.play('defend', DEF, {12: KN, 24: KN, 28: KN2, 34: KN, GB: KN}, K, wrap, guard=(GA, GB))

# summon: she kneels inside the closed wing in a ring of fire; the wing bursts open, she rises and thrusts the lance at the sky
SUM = 60
WRAP, SQUEEZE = {0: 1, 15: 1, 26: 0, SUM: 0}, {0: 0, 10: 0, 15: -1, 20: 1, SUM: 0}
RISE = wings(lance_(m.fight(-1, .30, .85, 24, 4), (-.10, -.12, .98), (-.36, -.42, 1.62), (.6, -.8, 0), (.62, -.12, 1.30), (1, .4, -.3), (-1, .2, -.2)), 30, 40, 8)
HAIL = proud(.05, -9)
HAIL['head'] = (-6, -4, 2)
HAIL = wings(lance_(HAIL, (-.20, -.10, .97), (-.40, -.30, 2.18), (.5, -.85, 0), (.72, -.10, 1.40), (1, .4, -.3), (-1, .3, .1)), 26, 46, 6)
HAIL2 = proud(.055, -10)
HAIL2['head'] = (-8, -4, 0)
HAIL2 = wings(lance_(HAIL2, (-.22, -.12, .97), (-.40, -.30, 2.20), (.5, -.85, 0), (.73, -.08, 1.42), (1, .4, -.3), (-1, .3, .1)), 18, 38, 4)
K = m.blink({}, 6)
show(K, 'fx_ground', (4, .3), (12, 1.05), (17, .95), (24, 1.7), (30, 2.1), (33, 0))
SKY = tuple(A(-.40, -.30, 2.18) + unit(A(-.20, -.10, .97)) * 5.37 * U - TIP)
show(K, 'fx_star', (29, .2, SKY), (33, .85, SKY), (39, 0, SKY))
for i, (d, o) in enumerate(FL):
    j = i % 3
    show(K, f'fx_flame{i}', (4 + j, .1), (11 + j, (1, 1.05, 1), tuple(d * .06)), (16, (1, .8, 1), tuple(d * -.05)), (22 + j, (1.35, 1.9, 1.35), tuple(d * .55)), (28 + j, (1.0, 1.2, 1.0), tuple(d * .95)), (34 + j, (.4, .1, .4), tuple(d * 1.2)))
m.play('summon', SUM, {0: KN, 15: kneel(-.03, 12, 16), 24: RISE, 31: HAIL, 41: HAIL2, SUM: READY}, K, wrap)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [a for a in sys.argv[2:] if a[:2] != '--'] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 28, 4), ('chest', 18, 4)) if '--near' not in sys.argv else (((A(.45, 0, 1.85), .8), 40, 6), ((A(-.45, 0, 1.85), .8), -30, 6), ((A(0, 0, 1.5), .9), 10, 6), ((A(.4, 0, 1.3), .9), 50, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=4, zoom=1.12), ao_tint='#4a1a14', ao=0 if '--draft' in sys.argv else .5)

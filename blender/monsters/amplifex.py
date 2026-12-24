"""Amplifex, Lord of the Encore: a giant of the stage behind a horned chrome mask, a lion's mane of magenta locks pouring out behind it. A long
lacquer coat with a hem of piano keys, speaker cones for shoulders, boots like flight cases, and a guitar with two necks that is a battle axe.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
import human

m = Human('amplifex', 'Amplifex, Lord of the Encore', H=3.6, build='big', deck='Band', role='ace', attribute='DARK', type='Fiend', level=8,
          atk=2900, defense=2200, accent='#ff4fae', range='ranged',
          lore='He was asked to play one more song. That was in the reign of the old king, and the hall has not yet been allowed to go home.')
U = m.U
M0, M1, M2, M3 = '#5c0a34', '#a81058', '#e0207c', '#ff7ab8'              # hot magenta, dark to light
K0, K1, K2 = '#0d0a10', '#1d1722', '#3a3042'                              # stage black
CH, CH1, CH2 = '#d5d9e4', '#7f8698', '#f6f8ff'                            # chrome
HAIR = ('#4a0526', '#c4126a', '#ff62ae')
HOT, NEON = '#ff3fa6', 'glow:#ff3fa6'

m.hands(left=100, right=78)
m.suit(K0, K1)
_line = m._smooth_line
m._smooth_line = lambda P, N, W, closed, n=10, step=None: _line(P, N, W, closed, n, step or .15 * U)      # rims with fewer, longer pieces


few = lambda P, N, *a, **k: cord(np.asarray(P)[::2], np.asarray(N)[::2], *a, **k)      # half the points where a rim is long and calm


def chrome(g, dark=.35):
    n = g.normals()
    return g.use('metal').surface('smooth').paint(CH).tint(CH1, smoothstep(-n[:, 2], -.5, .8) * (.4 + dark))


def black(g):
    n = g.normals()
    return g.use('bone').surface('smooth').paint(K1).tint(K2, smoothstep(n[:, 2], .2, 1) * .7)


def lacquer(g, lo_=0, hi_=1):
    n = g.normals()
    return g.use('bone').surface('smooth').paint(M1).tint(M2, smoothstep(n[:, 2], -.2, .8)).tint(M0, smoothstep(-n[:, 2], .0, .9) * .8)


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


def neon(g, c=HOT):
    return g.paint(c).use('glow:' + c)


# ================================================================ the mask: black and chrome, a grille for a mouth, two horns
flame = lambda c: smoothstep(1.15 - np.abs(c.z - (151.6 + .62 * (c.ax - 4.4)) - .9 * sin(c.ax * .9)) - .16 * np.maximum(c.ax - 6, 0), 0, .5) * (c.ax > 1.3) * 0
F = m.mask((K1, K2), eye='#ff4fae', trim=CH, slant=.52, side=1.28, holes=1.65, mat='bone', keel=.065, muzzle=.055)
ez = lambda c: 151.6 + .50 * (c.ax - 4.4)
# chrome brow that rises into the horns, a nose guard, cheek blades, a jaw
F.shell(lambda c: lo(c.z - ez(c) - 2.35, ez(c) + 5.4 + .10 * c.ax - c.z, (1.24 - c.aa) * 9, c.ax - .0 + 2), .062, lambda c: ramp([(0, CH1), (.5, CH), (1, CH2)], (c.z - 150) / 12), CH2, mat='metal', trim_r=.009)
F.shell(lambda c: lo(1.25 - .045 * np.maximum(155 - c.z, 0) - c.ax, c.z - 148.6, 160.5 - c.z), .088, (CH1, CH2), CH2, mat='metal', trim_r=.008)
F.shell(lambda c: lo(ez(c) - 2.6 - c.z, c.ax - 3.3 + .34 * (c.z - 148), (1.30 - c.aa) * 9, c.z - 143.2 - .15 * c.ax), .060, lambda c: ramp([(0, M0), (.5, M1), (1, M2)], (c.z - 143) / 8), CH, mat='bone', trim_r=.010)
F.shell(lambda c: lo(143.4 - c.z + .05 * c.ax ** 1.5, c.z - 138.9 - .10 * c.ax ** 1.3, (1.18 - c.aa) * 9), .074, (CH1, CH), CH2, mat='metal', trim_r=.009)
for i in range(5):                                                      # the grille
    z_ = 147.0 - .82 * i
    w_ = 3.0 - .18 * abs(i - 1)
    P = [F.spot(x, z_ - .04 * x * x) for x in np.linspace(-w_, w_, 11)]
    p_, n_ = np.array([a[0] for a in P]), np.array([a[1] for a in P])
    m.add(cord(p_ + n_ * .052 * U, n_, np.minimum(1, .4 + 3 * np.minimum(np.linspace(0, 1, 11), np.linspace(1, 0, 11))) * .015 * U, .8, False, None, CH, 8, 'metal'), 'head')
g = F.spot(0, 158.4)
m.jewel((g[0] + g[1] * .115 * U, g[1], None), .060, HOT, CH, 0, 1.5, 'head')
for q in (1, -1):                                                        # horns: chrome over a magenta root, in one strong curve
    c0 = m.HC + A(q * .27, -.27, .33) * U
    P = [c0, c0 + A(q * .30, -.06, .14) * U, c0 + A(q * .66, -.04, .38) * U, c0 + A(q * .86, -.08, .82) * U, c0 + A(q * .74, -.26, 1.30) * U]
    h = tube(P, np.array([.170, .162, .130, .085, .034]) * U, 20, 4, sharp=180)
    m.add(chrome(h, .2).grad(CH1, CH2, 'z'), 'head')
    f_ = spline(np.array(P), 10)
    for k, rr in ((5, .180), (10, .172), (15, .157)):
        d_ = unit(f_[k + 1] - f_[k - 1])
        m.add(lacquer(ring(rr * U, .020 * U, 18, 6).aim(f_[k], d_)), 'head')

# ================================================================ the mane: three coats of big locks that spring up and fall back
rnd = np.random.default_rng(11)
back_ = [m.HC + A(0, .30, .10) * U, m.HC + A(0, .85, -.10) * U, m.HC + A(0, 1.15, -.75) * U, m.HC + A(0, 1.25, -1.50) * U]
sideP = lambda q: [m.HC + A(q * .34, .15, .05) * U, m.HC + A(q * .72, .45, .10) * U, m.HC + A(q * .95, .75, -.30) * U, m.HC + A(q * .95, .95, -.85) * U]
CB = m.chain('maneB', back_, 'head')
CL, CR = m.chain('maneL', sideP(1), 'head'), m.chain('maneR', sideP(-1), 'head')
for k, C in enumerate((CB, CL, CR)):
    m.soft.append(dict(bones=C, w=.40, gain=.8, amp=2.4, phase=1.3 * k, most=34))


def mane(az, el, L, rise, W, seed, out=.0, thick=.085, curl=.0):
    """One big lock from the scalp: it leaves along the skull, rises, then falls."""
    s0 = m.skull(np.array([az]), np.array([el]), .02 * U)[0]
    d = unit(s0 - m.HC)
    hz = unit(A(sin(az) * .80, -cos(az) * .45 + .80, 0))
    t = np.linspace(0, 1, 12)[:, None]
    P = s0 - d * .05 * U + (d * .60 * t ** .7 * rise + hz * (.80 * t ** .85 + out * t) + A(0, 0, 1) * (.55 * rise * t ** .8 - 1.15 * t ** 2.1)) * L * U
    sd = np.cross(hz, UP)
    P = P + np.outer(sin(t[:, 0] * 5 + seed) * .055 * t[:, 0] * L * U, sd) + np.outer(curl * t[:, 0] ** 3 * U, hz)
    T = np.gradient(P, axis=0)
    N = np.cross(sd, T); N *= 1 if N[0] @ d + N[3] @ UP > 0 else -1        # the outside of the bend: a lock never folds over itself
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    g = lock(P, N, W * U, thick * U, HAIR, 4, seed, .30, .52, .50, -.22)
    s_ = sin(az)
    if abs(s_) < .55 and cos(az) < 0:
        m._hang(g, CB, back_)
    else:
        q = 1 if s_ > 0 else -1
        m._hang(g, CL if q > 0 else CR, sideP(q))


for j, (el, n, L, rise, W) in enumerate(((-.42, 10, 1.55, .10, .50), (-.02, 13, 1.50, .30, .54), (.42, 13, 1.36, .62, .56), (.86, 9, 1.18, .95, .56))):
    for i in range(n):
        x_ = (i + (.5 if j % 2 else 0) * (i < n - 1)) / (n - 1) * 2 - 1
        az = pi + x_ * (1.72 - .06 * j)
        mane(az, el, L * (1 - .30 * abs(x_) ** 2) * rnd.uniform(.86, 1.12), rise * rnd.uniform(.8, 1.25), W, 100 * j + i, .06 * (j < 2))
for i in range(5):                                                      # the crest thrown back between the horns
    mane(pi + (i - 2) * 1.02, 1.12 + .10 * (i % 2), 1.02 + .10 * (i % 2), 1.25, .50, 500 + i, .10)

# ================================================================ body: leather, a black breastplate, bars of light, the coat
m.shell(lambda c: lo(c.z - 88, 132 - c.z, c.trunk + 1), .018, (K0, K1), None, mat='skin')
m.shell(lambda c: lo(129.5 - c.z - .14 * np.maximum(c.ax - 8, 0) ** 1.3, c.z - 112.5 + .10 * np.maximum(9 - c.ax, 0) ** 1.3, 15 - c.ax, -c.y + 1), .050,
        lambda c: ramp([(0, K0), (1, K2)], (c.z - 111) / 18), CH, mat='bone', double=True, relax=12)
for i in range(4):                                                      # an equaliser on the belly
    z_ = 109.6 - 3.7 * i
    m.shell(lambda c, z_=z_: lo(c.z - z_ + 1.55 + .06 * c.ax, z_ + 1.55 - .06 * c.ax - c.z, 11.0 - .4 * i - c.ax, -c.y + 1), .040 - .003 * i, (K1, K2), CH, mat='bone', trim_r=.007, relax=6)
    w_ = (7.6, 5.4, 6.6, 3.8)[i]
    m.draw([(-w_, z_), (0, z_ - .1), (w_, z_)], off=.058, r=.016, col=HOT, mat='glow:' + HOT, taper=True)
p, nn, w = m.spot(0, 121.5)
m.jewel((p + nn * .055 * U, nn, w), .085, HOT, CH, 12, 1.3)
m.scroll(7.6, 121.5, 2.6, 200, 1.2, 1, mirror=True, off=.066, r=.010, col=CH)
m.scroll(6.6, 115.6, 1.7, 60, 1.1, -1, mirror=True, off=.066, r=.008, col=CH)
opening = lambda c: c.ax - 7.2 - .17 * np.abs(c.z - 112) ** .9 + 60 * (c.y > .5)
coat = lambda c: ramp([(0, M0), (.5, M1), (1, M2)], .5 + .35 * cos(np.arctan2(c.x, -c.y) * 5) * smoothstep(c.trunk, 0, 4) + (c.z - 118) / 60)
m.shell(lambda c: lo(c.z - 97, 134.5 - c.z, hi(c.trunk, c.arm) + 1, hi(opening(c), c.arm), (.80 - c.fo) * 24), .062, coat, CH, mat='bone', double=False, relax=6, trim_r=.012)
m.shell(lambda c: lo(c.z - 101, 133 - c.z, opening(c) + .1, 4.2 + .10 * (c.z - 101) - opening(c), c.trunk, 1 - c.y), .092, (K0, K2), CH, mat='bone', trim_r=.011, relax=6)      # lapels
for i in range(5):                                                      # studs down the lapels
    z_ = 105 + 5.4 * i
    x_ = 7.2 + .17 * abs(z_ - 112) ** .9 + 2.2 + .05 * (z_ - 101)
    for q in (1, -1):
        s_ = m.spot(q * x_, z_)
        if s_:
            m.stick(chrome(ball((.036 * U, .036 * U, .030 * U), 14, 9)), (s_[0] + s_[1] * .108 * U, s_[1], s_[2]))
human.cord = few
m.gorget((K0, K2), 2, CH, high=139.6, wide=1.04, point=3.0)
human.cord = cord
# ---- the back: a black field with a chrome ring and a wave of light, seen below the mane
m.shell(lambda c: lo(c.y - 3, 11.5 - c.ax - .05 * np.abs(c.z - 112), c.z - 98.5 - .3 * np.maximum(6 - c.ax, 0) * 0, 128 - c.z), .086, (K0, K1), CH, mat='bone', relax=8)
bars = (2.6, 4.6, 7.0, 5.0, 8.4, 5.0, 7.0, 4.6, 2.6)
for i, h_ in enumerate(bars):
    x_ = (i - 4) * 2.15
    m.draw([(x_, 111 - h_ * .42), (x_, 111), (x_, 111 + h_ * .42)], back=True, off=.106, r=.021, col=HOT if i % 2 == 0 else M3, mat='glow:' + HOT, taper=False)

# ================================================================ sleeves, cuffs, gloves
m.shell(lambda c: lo((c.fo - .46) * 24, (.90 - c.fo) * 24, c.arm), .088, lambda c: ramp([(0, K2), (1, K0)], (c.fo - .4) / .5), CH, mat='bone', lift=lambda c: .055 * smoothstep(c.fo, .75, .45))
m.shell(lambda c: lo((c.up - .52) * 29, (.80 - c.up) * 29, c.arm), .078, (K0, K2), CH, mat='bone', trim_r=.009)
for q, n in ((1, '.L'), (-1, '.R')):
    for k in range(7):
        a_ = 2 * pi * k / 7
        o = m.limb('fore' + n, np.array([.64]), np.array([a_]), np.array([.120 * U]))[0]
        c_ = m.P['elbow'] * [q, 1, 1] * .36 + m.P['wrist'] * [q, 1, 1] * .64
        m.add(chrome(ball((.040 * U,) * 3, 10, 6).move(*o)), 'fore' + n)

# ================================================================ legs: lacquer plates, boots like flight cases
m.shell(lambda c: lo((c.th - .22) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.80 - c.th) * 40, c.leg + 3), .034, lambda c: ramp([(0, M2), (1, M0)], c.th), CH, mat='bone')
_add = m.add
m.add = lambda g, *a, **k: _add(g.decimate(1900) if sum(len(f) - 2 for f in g.f) > 3000 else g, *a, **k)
m.shoes(K1, K0, heel=.12, toe=CH, trim=CH)
m.add = _add
m.shell(lambda c: lo((c.sh - .10) * 37, (.90 - c.sh) * 37, c.leg), .062, lambda c: ramp([(0, K2), (1, K0)], c.sh), CH, mat='bone')
for q, n in ((1, '.L'), (-1, '.R')):
    for t_ in (.17, .82):                                               # corner caps of the case
        for a_ in (-.95, .95, 2.35, -2.35):
            o = m.limb('shin' + n, np.array([t_]), np.array([a_]), np.array([.070 * U]))[0]
            m.add(chrome(ball((.062 * U, .062 * U, .072 * U), 12, 8).move(*o)), 'shin' + n)
    for t_ in (.36, .58):                                               # latches with a light
        o = m.limb('shin' + n, np.array([t_]), np.array([0.]), np.array([.072 * U]))[0]
        m.add(chrome(block((.20 * U, .040 * U, .11 * U), 1, .014 * U, 3).move(*o)), 'shin' + n)
        m.add(neon(block((.10 * U, .030 * U, .035 * U), 1, .008 * U, 2).move(*(o + FRONT * .020 * U))), 'shin' + n)
    o = m.P['knee'] * [q, 1, 1] + FRONT * .20 * U                       # knee: a turned dial
    d_ = unit(FRONT + UP * .10)
    m.add(chrome(lathe([(0, -.05 * U), (.17 * U, -.05 * U), (.185 * U, .0), (.165 * U, .035 * U), (.12 * U, .040 * U), (.10 * U, .075 * U), (0, .085 * U)], 32, 2, 180).aim(o, d_, UP)), 'shin' + n)
    m.add(neon(ring(.145 * U, .010 * U, 24, 6).move(0, 0, .045 * U).aim(o, d_, UP)), 'shin' + n)


# ================================================================ the coat's tails, with real piano keys for a hem
Z0, LEN, FLARE, GAP, PL, DEEP, OFF = 101.0, 3.75, 1.02, 1.75, 6, .060, .085
hem = lambda a: .80 + .20 * float(smoothstep(abs(a), .8, 2.2))
SEG = 68
m.skirt(Z0, LEN, FLARE, gap=GAP, pleats=PL, col=(M0, M2), trim=CH, inside=K1, off=OFF, deep=DEEP, nb=12, seg=SEG, hem=hem, line=False, mat='bone')


def tail_at(a, k, o):
    """The same surface as skirt(): angle, 0..1 down, metres outwards (in heads)."""
    top = m.torso(np.array([a]), Z0, np.array([OFF * U]))[0]
    h = hem(a if a <= pi else a - 2 * pi)
    r = A(sin(a), -cos(a), 0)
    wv = cos((a - GAP / 2) / (2 * pi - GAP) * 2 * pi * PL)
    wv = np.sign(wv) * abs(wv) ** .8
    e = FLARE * (1 - (1 - np.clip(k * h, 0, 1.3) / 1.3) ** 1.7) * 1.06 + DEEP * wv * float(smoothstep(k, 0, .5)) * (.5 + .5 * k) + o
    return top - UP * k * h * LEN * U + r * e * U, r


def tail_w(a, k, n):
    f = (a / (2 * pi) * 12) % 12
    j, r = int(f), f % 1
    u, u2 = float(smoothstep(k, .02, .40)), float(smoothstep(k, .40, .72))
    w = {'hips': np.full(n, 1 - u)}
    for i, h in ((j % 12, 1 - r), ((j + 1) % 12, r)):
        w[f'sk{i}'] = np.full(n, u * (1 - u2) * h); w[f'sk{i}b'] = np.full(n, u * u2 * h)
    return w


NK = 46
keysW, keysB = [], []
for i in range(NK):                                                     # white keys all round, black ones in twos and threes
    a0, a1 = (GAP / 2 + (2 * pi - GAP) * (i + e) / NK for e in (.06, .94))
    am = (a0 + a1) / 2
    def slab(a0, a1, k0, k1, o0, o1):
        c = [tail_at(a, k, o)[0] for o in (o0, o1) for k in (k0, k1) for a in (a0, a1)]
        g = Geo(np.array(c), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], sharp=40)
        cen = g.v.mean(0)
        g.f = [f if np.cross(g.v[f[1]] - g.v[f[0]], g.v[f[2]] - g.v[f[0]]) @ (g.v[list(f)].mean(0) - cen) > 0 else f[::-1] for f in g.f]
        return g.bevel(.010, 1)
    g = slab(a0, a1, .800, .985, .012, .050).paint('#f7f2f4').use('bone')
    g.w = ('map', tail_w(am, .90, len(g.v)), 0); m.add(g)
    if i % 7 not in (2, 6) and i < NK - 1:
        b0, b1 = (GAP / 2 + (2 * pi - GAP) * (i + e) / NK for e in (.72, 1.28))
        g = slab(b0, b1, .800, .905, .045, .092).paint(K0).use('bone')
        g.w = ('map', tail_w((b0 + b1) / 2, .86, len(g.v)), 0); m.add(g)
for k_, r_ in ((.792, .014), (.60, .007)):                               # a chrome rail over the keys
    aa = np.linspace(GAP / 2, 2 * pi - GAP / 2, 80)
    P = np.array([tail_at(a, k_, .016 if k_ < .7 else .035)[0] for a in aa])
    g = cord(P, np.stack([sin(aa), -cos(aa), .2 + 0 * aa], 1), r_ * U, 1, False, None, CH)
    ww = [tail_w(a, k_, 6) for a in aa] + [tail_w(aa[0], k_, 1), tail_w(aa[-1], k_, 1)]
    names = sorted({b for x in ww for b in x})
    g.w = ('map', {b: np.concatenate([x.get(b, np.zeros(len(x['hips']))) for x in ww]) for b in names}, 0)
    m.add(g)
# a pointed black tabard in front
eq = lambda u, q: smoothstep(np.abs(((u * 3.5) % 1) - .5), .34, .26) * (np.abs(u) < .93) * (q > .30) * (q < .78) * smoothstep(np.abs(q - .56), .06 + .16 * np.abs(sin(np.floor(u * 3.5) * 2.1 + 1)), .05 + .16 * np.abs(sin(np.floor(u * 3.5) * 2.1 + 1)))
m.panel(0, 99, 2.1, .74, (K0, K2), trim=CH, off=.12, inside=K0, tip=.85)
# down the back: a black stole with a wave of light, the first thing the player sees
m.panel(pi, 99.5, 3.05, 1.02, (K0, K1), trim=CH, off=.17, flare=.93, tip=.55, inside=K0, prefix='bk')
bo = m.torso(np.array([pi]), 99.5, np.array([.17 * U]))[0]
bp = lambda x, q, o: bo + A(x * U, (.93 * (1 - (1 - q) ** 1.7) + o + .10 * (x / .5) ** 2 * .3) * U, -q * 3.05 * U)
for i in range(9):
    x_, h_ = (i - 4) * .098, (.05, .09, .14, .10, .18, .10, .14, .09, .05)[i]
    P = np.array([bp(x_, .60 + h_ * k, .030) for k in np.linspace(-1, 1, 6)])
    m.add(cord(P, A(0, 1, .4), .031 * U, .6, False, None, HOT if i % 2 == 0 else M3, 8, 'glow:' + HOT), 'bk0b')
for q_, w_ in ((.34, .36), (.86, .27)):
    P = np.array([bp(x, q_ + .10 * (abs(x) / .4) ** 2 * (1 if q_ < .5 else -1), .030) for x in np.linspace(-w_, w_, 11)])
    m.add(cord(P, A(0, 1, .4), .012 * U, 1, False, None, CH), 'bk0' if q_ < .4 else 'bk0b')
human.cord = few
bf = m.belt(101, .15, .095, K0, CH, tilt=0, thick=.045, mat='bone')
human.cord = cord
for k in range(16):
    a_ = 2 * pi * (k + .5) / 16
    o = m.torso(np.array([a_]), 101, np.array([.150 * U]))[0]
    m.fit(chrome(ball((.036 * U,) * 3, 8, 5).move(*o)))
o = m.torso(np.zeros(1), 101, np.array([.155 * U]))[0]                    # the buckle: a volume dial
m.add(chrome(lathe([(0, -.05 * U), (.20 * U, -.05 * U), (.215 * U, 0), (.195 * U, .035 * U), (.14 * U, .035 * U), (.13 * U, .075 * U), (.10 * U, .085 * U), (0, .085 * U)], 36, 2, 180).aim(o, FRONT, UP)), 'hips')
m.add(neon(ring(.168 * U, .012 * U, 36, 8).move(0, 0, .042 * U).aim(o, FRONT, UP)), 'hips')
m.add(neon(block((.022 * U, .10 * U, .02 * U), 1, .006 * U, 2).move(0, .05 * U, .09 * U).aim(o, FRONT, UP)), 'hips')

# ================================================================ the high collar
for q in (1, -1):
    t = np.linspace(0, 1, 14)
    rows = []
    for v in np.linspace(0, 1, 9):                                      # from the neck seam to the rim
        a_ = np.linspace(.62, pi, 14)
        r_ = (.44 + .34 * v ** 1.2 * (1 - .25 * smoothstep(a_, 2.0, pi))) * U
        z_ = m.P['neck'][2] - .06 * U + v * (.50 + .42 * sin((a_ - .62) / (pi - .62) * pi) ** .8 * (a_ < 9)) * U * (.65 + .35 * smoothstep(a_, .62, 1.3))
        rows.append(np.stack([q * r_ * sin(a_) * 1.12, m.P['neck'][1] + .02 * U - r_ * cos(a_), z_], 1))
    R = np.array(rows)
    g = loft([list(x) for x in R], 1, 1, .035 * U, sharp=180)
    c_ = A(0, m.P['neck'][1], 0)
    n_ = g.normals()
    ins = smoothstep(-(n_ * unit(1)[None] if False else (n_[:, :2] * (g.v[:, :2] - c_[:2])).sum(1)), -.02, .02)
    m.add(g.use('bone').paint(M1).tint(M2, smoothstep(g.v[:, 2], R[:, :, 2].min(), R[:, :, 2].max()) * .8).tint(K1, ins), 'chest')
    P = np.vstack([R[:, 0], R[-1, 1:]])
    m.add(cord(P, P - c_ - A(0, 0, 1) * P[:, 2:3], .016 * U, 1, False, None, CH), 'chest')

# ================================================================ shoulders: speakers
SPK = {}
for q, n in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .46, -.12, .40) * U
    d = unit(A(q * .62, -.66, .50))
    b = m.bone('spk' + n, c, c + d * .4 * U, 'chest')
    R = .66 * U
    # the cabinet: a round lacquer shell with a chrome rim
    m.add(lacquer(lathe([(0, -.62 * R), (.42 * R, -.60 * R), (.78 * R, -.42 * R), (.98 * R, -.08 * R), (1.04 * R, .10 * R), (.96 * R, .16 * R), (.86 * R, .12 * R), (.84 * R, .0), (0, -.02 * R)], 34, 2, 180).aim(c, d, UP)), b)
    m.add(chrome(ring(1.0 * R, .070 * R, 44, 10).move(0, 0, .13 * R).aim(c, d, UP)), b)
    for k in range(10):
        a_ = 2 * pi * k / 10
        m.add(black(ball((.036 * R, .036 * R, .030 * R), 8, 5).move(1.0 * R * cos(a_), 1.0 * R * sin(a_), .205 * R).aim(c, d, UP)), b)
    cb = m.bone('cone' + n, c - d * .10 * R, c + d * .3 * U, b)            # the membrane pumps on its own bone
    cone = lathe([(.86 * R, .10 * R), (.80 * R, .17 * R), (.72 * R, .16 * R), (.66 * R, .08 * R), (.30 * R, -.20 * R), (0, -.22 * R)], 34, 2, 180)
    rr = np.hypot(cone.v[:, 0], cone.v[:, 1])
    m.add(cone.use('bone').paint(K1).tint(K2, smoothstep(np.abs(rr / R - .75), .10, .02)).aim(c, d, UP), cb)
    m.add(neon(ring(.665 * R, .018 * R, 48, 8).move(0, 0, .105 * R).aim(c, d, UP)), cb)
    dome_ = lathe([(.30 * R, -.20 * R), (.29 * R, -.08 * R), (.20 * R, .02 * R), (0, .06 * R)], 36, 3, 180)
    m.add(chrome(dome_.aim(c, d, UP), 0), cb)
    # a tweeter behind it and three lames below
    c2 = c + A(q * -.02, .56, .20) * U
    d2 = unit(A(q * .45, .35, .85))
    m.add(lacquer(lathe([(0, -.40 * U), (.20 * U, -.36 * U), (.29 * U, -.10 * U), (.30 * U, .03 * U), (.25 * U, .05 * U), (.23 * U, .0), (0, -.06 * U)], 36, 2, 180).aim(c2, d2, FRONT)), b)
    m.add(chrome(ring(.275 * U, .026 * U, 40, 10).move(0, 0, .035 * U).aim(c2, d2, FRONT)), b)
    m.add(neon(lathe([(.10 * U, -.05 * U), (.08 * U, .02 * U), (0, .04 * U)], 28, 2, 180).aim(c2, d2, FRONT)), b)
    for i in range(3):
        m.shell(lambda c_, i=i, q=q: lo((c_.up - .10 - .13 * i) * 29, (.27 + .13 * i - c_.up) * 29, c_.arm, c_.x * q), .150 - .022 * i, lambda c_: ramp([(0, M2), (1, M0)], c_.up * 1.6), CH, mat='bone', trim_r=.010, relax=5, hides=False)
    SPK[n] = (c, d)

# ================================================================ the axe: a guitar with two necks
GO, GN, GF = A(-.16, -.92, 2.03), unit(A(.86, -.06, .52)), A(0, -1, .22)
GF = unit(GF - GN * (GF @ GN)); GX = np.cross(-GF, GN)
m.bone('guitar', GO, GO + GN * .8, 'chest')
G = lambda g: m.add(g.aim(GO, GN, GF), 'guitar')
gp = lambda x, y, z: GO + GX * x - GF * y + GN * z                         # local point: x across, y backwards, z along the necks
half = [(.0, .60), (.15, .58), (.24, .42), (.40, .36), (.60, .50), (.80, .70), (.94, .42), (.98, .05), (.92, -.32), (.76, -.64), (.58, -.46), (.38, -.34), (.24, -.42), (.16, -.62), (.0, -.70)]
sm = lambda o, r: spline(np.vstack([o, o[:1]]), r)[:-1]
out = np.array(half + [(-x * .90, z * .94) for x, z in half[::-1][1:-1]])
G(pillow(out, .088, .11, .085).use('bone').grad(M1, M2, 'z', -.9, .5))
rim = sm(out, 5)
for y in (-.075, .075):
    G(cord(np.column_stack([rim[:, 0] * .985, np.full(len(rim), y), rim[:, 1] * .985]), np.column_stack([rim[:, 0], 0 * rim[:, 0], rim[:, 1]]), .017, 1, True, None, CH, 6))
for sx, k in ((1, 1.0), (-1, .90)):                                      # the two bits of the axe: chrome crescents with a rolled edge
    e_ = np.array([(.80, .74), (.97, .44), (1.03, .05), (.96, -.36), (.77, -.70)])
    i_ = np.array([(.74, .50), (.80, .30), (.83, .03), (.79, -.24), (.71, -.46)])
    e_, i_ = spline(e_, 7), spline(i_, 7)
    c_ = (e_ + i_) / 2
    rows = []
    for a_, b_ in zip(e_, i_):
        at_ = lambda q, y: (a_[0] * (1 - q) + b_[0] * q, y, a_[1] * (1 - q) + b_[1] * q)
        rows.append([at_(0, 0), at_(.05, -.040), at_(.35, -.098), at_(.75, -.122), at_(1, -.110), at_(1, .110), at_(.75, .122), at_(.35, .098), at_(.05, .040)])
    g = _stitch([np.array(r) * [sx * k, 1, .97 if sx < 0 else 1] for r in rows], True, 50)
    G(chrome(g, .1))
    for y in (-.112,):
        P = np.column_stack([i_[:, 0] * sx * k, np.full(len(i_), y), i_[:, 1] * (.97 if sx < 0 else 1)])
        G(neon(cord(P, np.tile(A(0, -1, 0), (len(P), 1)), .012, 1, False, None, HOT, 8)))
G(black(plate([(-.27, .40), (.27, .40), (.33, .05), (.22, -.44), (0, -.55), (-.22, -.44), (-.33, .05)], .03, .012, 4, 3).move(0, -.095, 0)))
for z_ in (.20, -.02):
    G(chrome(block((.46, .035, .085), 1, .014, 3).move(0, -.115, z_)))
    for x_ in np.linspace(-.18, .18, 8):
        G(black(ball((.013, .010, .013), 6, 4).move(x_, -.135, z_)))
G(chrome(block((.44, .045, .10), 1, .018, 3).move(0, -.115, -.28)))
for x_, z_ in ((.36, -.12), (.42, .02), (-.36, -.12), (-.40, .02)):
    G(chrome(lathe([(0, 0), (.045, 0), (.042, .028), (.030, .034), (0, .036)], 20, 1, 60).rot(90, 0, 0).move(x_, -.088, z_)))
for q in (1, -1):                                                        # inlaid scrolls on the blades
    a_ = np.linspace(0, 2 * pi * 1.25, 26)
    r_ = .012 + .10 * (a_ / a_[-1]) ** 1.2
    P = np.column_stack([q * (.60 + r_ * cos(a_)), np.full(26, -.089), .06 + r_ * sin(a_)])
    G(cord(P, np.tile(A(0, -1, 0), (26, 1)), .011, .8, False, None, CH, 6))
NX = .155
for q in (1, -1):
    z = np.linspace(.36, 2.02, 12)
    x = q * (NX + .05 * (z - .36))
    g = _stitch([np.array([(x[i] + (.066 - .010 * i / 11) * sx, y, z[i]) for sx, y in ((-1, -.055), (1, -.055), (1.05, -.02), (.75, .045), (0, .068), (-.75, .045), (-1.05, -.02))]) for i in range(12)], True, 50)
    G(black(g))
    for i in range(15):
        z_ = .62 + 1.36 * (1 - .93 ** i) / (1 - .93 ** 14)
        G(chrome(block((.116, .016, .014), 1, 0).move(q * (NX + .05 * (z_ - .36)), -.060, z_)))
    for z_ in (.92, 1.22, 1.50, 1.76):
        G(neon(ball((.020, .008, .020), 12, 8).move(q * (NX + .05 * (z_ - .36)), -.060, z_)))
    for s_ in range(4):
        dx = (s_ - 1.5) * .026
        P = np.array([(q * NX * .8 + dx * 1.15, -.150, -.28), (q * (NX) + dx * 1.1, -.122, .36), (q * (NX + .05 * 1.66) + dx, -.076, 2.02), (q * (NX + .09) + dx, -.066, 2.10)])
        G(cord(spline(P, 3), np.tile(A(0, -1, 0), (10, 1)), .0050, 1, False, None, CH2, 5))
    hx = q * (NX + .085)                                                # headstocks: two curved horns that lean apart
    h_ = np.array([(-.075, 2.00), (.075, 2.00), (.105, 2.16), (.17, 2.34), (.30, 2.50), (.25, 2.56), (.10, 2.50), (-.02, 2.38), (-.085, 2.20)]) * [q, 1] + [hx, 0]
    G(pillow(h_, .042, .05, .05).use('bone').grad(M2, M1, 'z'))
    r_ = sm(h_, 5)
    G(cord(np.column_stack([r_[:, 0], np.full(len(r_), -.036), r_[:, 1]]), np.tile(A(0, -1, 0), (len(r_), 1)), .010, 1, True, None, CH, 6))
    for k in range(4):
        a_ = A(hx + q * (.09 + .035 * k), 0, 2.10 + .085 * k)
        G(chrome(ball((.030, .018, .024), 8, 5).move(a_[0] + q * .035, 0, a_[2])))
        G(chrome(ball((.013, .020, .013), 6, 4).move(hx + q * (-.01 + .03 * k), -.050, a_[2])))
# the strap
P = np.array([gp(-.10, .05, -.66), A(-.62, -.30, 2.30), A(-.50, .10, 2.92), A(-.10, .36, 2.86), A(.42, .22, 2.72), A(.62, -.36, 2.55), gp(.30, .04, .42)])
f_ = spline(P, 8)
nr = f_ - A(0, .05, 2.4); nr[:, 2] *= .2
g = sweep(f_, nr, .075, .014, 0, 10)
m.add(g.use('bone').paint(K1), 'chest')

# ================================================================ posture
def gt(p, x, y, z):
    """A point of the guitar in a pose."""
    return np.array(m._D(p, 'guitar') @ Vector(gp(x, y, z)))


def gd(p, d):
    return np.array(m._D(p, 'guitar').to_3x3() @ Vector(GX * d[0] - GF * d[1] + GN * d[2]))


def play_(p, fret=1.28, strum=None, neck=1):
    """Left hand round a neck, right hand over the strings (or wherever `strum` says)."""
    x = -(NX + .05 * (fret - .36))
    m.hold(p, 1, gt(p, x, .035, fret), gd(p, (0, 0, 1)), gd(p, (.25, -1, 0)), (.9, .3, -.8))
    if strum is None:
        strum = gt(p, .02, -.20, .08)
    m.hold(p, -1, strum, gd(p, (.55, 0, .75)), gd(p, (0, 1, 0)), (-1, .35, .15))
    return p


READY = play_(m.stand(-1, 6, 1.75, -8))
READY['head'] = (4, 3, -4)
m.stance(READY)


# ================================================================ effects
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


def note(size=1.0, two=False):
    """A note of our own cut, in the XZ plane, from simple round and square solids that stay clean when they are rounded."""
    hd = lambda x, z: lathe([(0, -.035), (.10, -.035), (.118, 0), (.10, .035), (0, .035)], 14, 1, 180).scale(1.18, .84, 1).rot(90, 0, 0).rot(0, -18, 0).move(x, 0, z)
    bar = lambda x, z, w, h, r=0: block((w, .055, h), 1, 0).rot(0, r, 0).move(x, 0, z)
    if two:
        g = many([hd(0, 0), hd(.36, .06), bar(.105, .23, .042, .46), bar(.465, .29, .042, .46), bar(.285, .475, .40, .095, -9.5)])
    else:
        g = many([hd(0, 0), bar(.105, .22, .042, .44), bar(.175, .365, .19, .085, 38)])
    return g.scale(size)


START, GOAL = A(-.10, -1.55, 2.05), A(0, -6.35, 1.45)
RD = unit(A(0, -.62, .78))                                               # rings lean far back: both cameras see them open
WAVE = ('#ff1f92', '#ffc2e2')
for k in range(3):
    n = fxb(f'fx_ring{k}', START, RD)
    for R, r, c in ((.86, .060, '#ff2f9a'), (.86, .030, '#fff0f8'), (.60, .026, '#ff7ac0')):
        g = ring(R, r, 40, 5, sharp=180)
        m.add(fxg(g, c, .96).aim(START - RD * (.02 if r > .05 else -.05), RD, UP), n)
    m.add(disc_ring(.84, .34, 56, '#ff2f9a', '#ff2f9a', .55, .0).aim(START, RD, UP), n)
    for i in range(22):                                                  # the wave form round the ring
        a_ = 2 * pi * i / 22
        h_ = .10 + .20 * abs(sin(i * 1.7 + k))
        q_ = np.array([(-.030, .95), (.030, .95), (.030, .95 + h_ * .8), (0, .95 + h_), (-.030, .95 + h_ * .8)])
        m.add(flatfx(q_ @ np.array([[cos(a_), sin(a_)], [-sin(a_), cos(a_)]]), WAVE).rot(90, 0, 0).aim(START, RD, UP), n)
for n, k in (('.L', 0), ('.R', 1)):                                      # the beat leaves the speakers
    c, d = SPK[n]
    m.bone('fx_beat' + str(k), c + d * .10, c + d * .5, 'spk' + n)
    m.add(disc_ring(.52, .13, 40, '#ffffff', '#ff3fa6', .95, .1).aim(c + d * .16, d, UP), 'fx_beat' + str(k))
    m.add(disc_ring(.30, .09, 40, '#ffd0ea', '#ff3fa6', .9, .1).aim(c + d * .24, d, UP), 'fx_beat' + str(k))
SP = gp(.02, -.26, .05)
m.bone('fx_strum', SP, SP + GF * .3, 'guitar')
m.add(star(.62, 4, .10, '#ffffff', '#ff8ac8').aim(SP, GF, GX), 'fx_strum')
m.add(star(.40, 4, .09, '#ffffff', '#ffb8dd').rot(0, 0, 45).aim(SP + GF * .02, GF, GX), 'fx_strum')
# the last ring breaks: a crown of curling waves, a floor of bars, a ring on the stones
FL = A(0, -6.35, .05)
fxb('fx_crown', FL); fxb('fx_crown2', FL)
for b_, r0, hgt, over, wob, nw in (('fx_crown', 1.02, 1.18, .62, .13, 9), ('fx_crown2', .40, .74, .42, .10, 7)):      # a wave that rises in a ring and breaks outwards
    q_ = np.linspace(0, 1, 15)
    ang = np.radians(np.interp(q_, [0, .35, .6, .8, 1], [38, 68, 100, 165, 235]))        # the way the water runs: out, up, over, down, in
    st_ = np.stack([-cos(ang) * -1, sin(ang)], 1)
    pr = np.vstack([[0, 0], np.cumsum((st_[1:] + st_[:-1]) / 2, 0)])
    pr[:, 0] = np.interp(q_, [0, .35, .6, .8, 1], [0, .28, .52, .86, 1.0]) * over; pr[:, 1] = np.interp(q_, [0, .35, .6, .8, 1], [0, .62, .98, .96, .70]) * hgt
    pr = spline(pr[::2], 2)
    n_ = 56
    t_ = np.linspace(0, 2 * pi, n_, endpoint=False)
    v, c = [], []
    for k, (x, z) in enumerate(pr):
        f = k / (len(pr) - 1)
        w_ = 1 + wob * cos(nw * t_ + .8 * f) * f
        r_ = r0 + x * w_
        v.append(np.stack([r_ * cos(t_), r_ * sin(t_), z * w_], 1) + FL)
        c.append(np.tile(np.append(ramp([(0, '#7a0842'), (.45, '#ee1a82'), (.74, '#ff7abf'), (.90, '#ffe3f2'), (1, '#ffffff')], np.array([f]))[0], .97), (n_, 1)))
    m_ = len(pr)
    f_ = [(k * n_ + a, k * n_ + (a + 1) % n_, (k + 1) * n_ + (a + 1) % n_, (k + 1) * n_ + a) for k in range(m_ - 1) for a in range(n_)]
    m.add(Geo(np.vstack(v), f_, np.vstack(c), mat='fx', sharp=180), b_)
m.add(star(.95, 6, .12, '#ffffff', '#ff9ed2').aim(FL + UP * .10, UP, FRONT), 'fx_crown2')
fxb('fx_floor', FL)
m.add(disc_ring(1.06, .68, 56, '#8a0a4c', '#ff2f9a', .95, .90).move(*(FL + UP * .02)), 'fx_crown')
m.add(disc_ring(1.95, .20, 72, '#ffffff', '#ff3fa6', .95, .2).move(*FL), 'fx_floor')
m.add(disc_ring(1.55, .10, 72, '#ff9ed2', '#ff3fa6', .9, .2).move(*FL), 'fx_floor')
for i in range(32):
    a_ = 2 * pi * i / 32
    h_ = .22 + .42 * abs(sin(i * 2.3))
    g = Geo(np.array([(-.055, 0, 0), (.055, 0, 0), (.055, h_, 0), (-.055, h_, 0)]), [(0, 1, 2, 3)], sharp=180)
    m.add(fxg(g, ('#ff2f9a', '#ff9ed2')[i % 2], .95).move(0, 2.02, .004).rot(0, 0, math.degrees(a_)).move(*FL), 'fx_floor')
NOTES = []
for i in range(9):                                                       # notes of our own cut: a drop with a hooked stem
    a_ = 2 * pi * i / 9 + .2
    n = fxb(f'fx_note{i}', GOAL)
    m.add(neon(note(1.05), HOT if i % 2 else '#ffb0d8').rot(0, 0, 40 * i).move(*GOAL), n)
    NOTES.append((n, A(cos(a_), sin(a_) * .9, 0), 1 + .35 * (i % 3)))

# ---- the wall: speaker cabinets, real ones, that rise from the ground and lock
CABS = []
WY = -2.25
for r_, cnt in enumerate((4, 3, 2)):
    for i in range(cnt):
        n = f'fx_cab{len(CABS)}'
        c = A((i - (cnt - 1) / 2) * 1.02, WY + .10 * r_, .43 + .84 * r_)
        m.bone(n, c, c + UP * .3, 'root')
        T_ = lambda g: m.add(g.move(*c), n)
        T_(black(block((.98, .56, .80), 1, .045, 1)))
        for y_, f_ in ((-.285, 1), (.285, -1)):                          # a frame on both sides, for both players
            fr_ = np.array([(-.43, -.34), (.43, -.34), (.43, .34), (-.43, .34)])
            T_(chrome(cord(np.column_stack([sm(fr_, 1)[:, 0], np.full(4, y_), sm(fr_, 1)[:, 1]]), np.tile(A(0, -f_, 0), (4, 1)), .016, 1, True, None, CH, 6)))
        T_(lacquer(lathe([(.35, .0), (.345, .035), (.30, .045), (.285, .01), (.12, -.05), (0, -.05)], 28, 1, 180).aim((0, -.285, 0), FRONT, UP)))
        T_(neon(ring(.318, .014, 20, 4).aim((0, -.330, 0), FRONT, UP)))
        T_(chrome(lathe([(.12, -.05), (.10, .0), (0, .02)], 20, 1, 180).aim((0, -.285, 0), FRONT, UP)))
        T_(neon(block((.52, .02, .055), 1, .008, 1).move(0, .288, .16)))
        T_(neon(block((.52, .02, .055), 1, .008, 1).move(0, .288, -.02), M3))
        T_(lacquer(block((.80, .36, .03), 1, .010, 1).move(0, 0, .402)))
        for sx in (1, -1):
            for sy in (1, -1):
                T_(chrome(ball((.066, .066, .066), 6, 4).move(sx * .455, sy * .245, .365)))
        CABS.append((n, r_, i - (cnt - 1) / 2))
BARS = []
for i in range(15):                                                      # an equaliser of light in front of it
    x_ = (i - 7) * .34
    p_ = A(x_, -2.95 + .012 * (i - 7) ** 2, .04)
    n = fxb(f'fx_bar{i}', p_, UP, 1.0)
    for k in range(9):
        g = block((.26, .10, .150), 1, 0)
        m.add(fxg(g, tuple(mix('#ff1684', '#ffd9ee', k / 8)), .92).move(*(p_ + UP * (.09 + .205 * k))), n)
    BARS.append(n)
fxb('fx_line', A(0, -2.95, .04))
m.add(disc_ring(3.0, .10, 80, '#ffffff', '#ff3fa6', .9, .2).scale(1, .32, 1).move(0, -2.75, .03), 'fx_line')

# ================================================================ the moves
def beat(K, frames, big=1.0):
    """Speakers pump on these frames."""
    for f in frames:
        for q, n in ((1, '.L'), (-1, '.R')):
            d = SPK[n][1]
            for g_, a_ in ((f - 2, -.05), (f, .13 * big), (f + 3, -.03), (f + 6, 0)):
                K.setdefault(max(g_, 0), {})['cone' + n] = dict(loc=tuple(d * a_))
            for g_, a_ in ((f - 2, 1), (f, 1 + .07 * big), (f + 4, 1)):
                K.setdefault(max(g_, 0), {})['spk' + n] = dict(scale=a_)
    return K


BR = play_(m.stand(-1, 9, 1.75, 6), 1.34)
BR['hips']['loc'] = (BR['hips']['loc'][0] * 1.15, 0, -.040 * U); BR['chest'] = (-2, -4, -3); BR['head'] = (8, -2, 6)
K = beat(m.blink({}, 40, 74), (12, 34, 56, 78), .8)
m.play('idle', 88, {0: READY, 22: {**BR, 'head': (10, 0, 2)}, 44: BR, 66: {**READY, 'head': (9, 3, -4)}}, K, loop=True, step=2)


def mill(p, deg_, r=1.0, out=0.0):
    """The striking hand on its great circle at his right side: 0 = up, 90 = forward over the strings."""
    S = np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [-1, 1, 1]))
    a_ = math.radians(deg_)
    L = (np.linalg.norm(m.P['elbow'] - m.P['shoulder']) + np.linalg.norm(m.P['wrist'] - m.P['elbow'])) * .96 * r
    t = S + A(-.42 - out, -sin(a_) * .80, cos(a_)) / np.linalg.norm(A(.42 + out, .80 * sin(a_), cos(a_))) * L
    m.place(p, 'arm.R', t, (-1, .5, .1), Quaternion((0, 0, 1), 0))
    return p


def rock(lean, turn, deep=.18, hd=(0, 0, 0), at=(0, 0), wide=1.25):
    p = m.fight(1, deep, wide, turn, lean, at)
    p['head'] = tuple(np.array(p['head']) + hd)
    return p


ATT, HIT = 74, 42
LEAN = play_(rock(-12, 24, .10, (-10, 0, 0), (0, .18)), 1.40)
W0_ = mill(play_(rock(-15, 22, .08, (-12, 0, 0), (0, .22)), 1.40), 0)
W1_ = mill(play_(rock(-10, 26, .10, (-8, 0, 0), (0, .20)), 1.40), -95)
W2_ = mill(play_(rock(-6, 28, .12, (-4, 0, 0), (0, .12)), 1.40), 178, .96)
W3_ = mill(play_(rock(-10, 26, .12, (-8, 0, 0), (0, .12)), 1.40), 80, .96)
W4_ = mill(play_(rock(-14, 22, .08, (-12, 0, 0), (0, .12)), 1.42), -8)
STR = play_(rock(14, 32, .42, (6, 0, 0), (0, -.25), 1.4), 1.18, None)
STR['_x'] = 0; del STR['_x']


def strum(p, z, y=-.20):
    m.hold(p, -1, gt(p, z, y, .02), gd(p, (.55, 0, .75)), gd(p, (0, 1, 0)), (-1, .35, .15))
    return p


S1 = strum(play_(rock(14, 32, .42, (8, 0, 0), (0, -.25), 1.4), 1.18), -.22)
S2 = strum(play_(rock(8, 30, .36, (-4, 0, 0), (0, -.22), 1.4), 1.02), .26, -.34)
S3 = strum(play_(rock(16, 34, .46, (8, 0, 0), (0, -.28), 1.4), .92), -.24)
S4 = strum(play_(rock(4, 30, .34, (-6, 0, 0), (0, -.24), 1.4), .92), .28, -.40)
S5 = strum(play_(rock(19, 36, .55, (4, 0, 0), (0, -.36), 1.45), .80), -.28)
OUT_ = strum(play_(rock(12, 34, .46, (0, 0, 0), (0, -.32), 1.45), .80), -.26)
K = beat(m.blink({}, 60), (25, 31, 37), 1.6)
for k, f0 in enumerate((25, 31, 37)):
    f1 = (35, 40, HIT)[k]
    P_ = lambda t: tuple((GOAL - START) * t)
    show(K, f'fx_ring{k}', (f0, .35, P_(0), (0, 0, 0)), (f0 + 2, .75, P_(.12), (0, 0, 0)), (f1 - 1, 1.35 + .10 * k, P_(.92), (0, 0, 0)), (f1 + 1, 1.7, P_(1.0), (0, 0, 0)), (f1 + 4, 0, P_(1.02), (0, 0, 0)))
    for q in '01':
        show(K, 'fx_beat' + q, (f0 - 1, .3), (f0 + 2, 1.15), (f0 + 5, 0))
    show(K, 'fx_strum', (f0 - 1, .3), (f0 + 1, 1.2), (f0 + 4, 0))
show(K, 'fx_crown', (HIT - 1, (.3, .1, .3)), (HIT + 4, (1, 1.1, 1)), (HIT + 10, (1.12, 1, 1.12)), (HIT + 17, (1.35, 0, 1.35)))
show(K, 'fx_crown2', (HIT + 1, (.3, .1, .3), (0, 0, 0), (0, 0, 0)), (HIT + 6, (1, 1.15, 1)), (HIT + 12, 1.0), (HIT + 18, (1.2, 0, 1.2), (0, 0, 0), (0, 0, 40)))
show(K, 'fx_floor', (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.0), (HIT + 14, 1.12, (0, 0, 0), (0, 0, 30)), (HIT + 20, 0, (0, 0, 0), (0, 0, 45)))
for i, (n, d, s_) in enumerate(NOTES):
    show(K, n, (HIT + 1, .3, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.1, tuple(d * .95 * s_ + UP * .55 * s_), (0, 0, 40)), (HIT + 14, 1.0, tuple(d * 1.45 * s_ + UP * (.95 * s_)), (0, 0, 110)), (HIT + 21, 0, tuple(d * 1.7 * s_ + UP * 1.2 * s_), (0, 0, 160)))
m.play('attack', ATT, {7: LEAN, 11: W0_, 14: W1_, 17: W2_, 19: W3_, 21: W4_, 25: S1, 28: S2, 31: S3, 34: S4, 37: S5, 50: OUT_, 62: play_(m.stand(-1, 4, 1.75, -2), 1.20)}, K, hit=HIT)

DEF, GA, GB = 68, 15, 50


def fist(p, at_, along=(0, 0, 1)):
    m.hold(p, -1, at_, along, (.3, -1, 0), (-1, .1, -.5))
    return p


UPF = fist(play_(rock(-6, 16, .22, (-4, 0, 0), (0, .45), 1.35), 1.30), A(-1.15, -.25, 3.62))
DWN = fist(play_(rock(6, 20, .38, (6, 0, 0), (0, .50), 1.40), 1.30), A(-1.20, -.75, 2.55), (.2, -.4, 1))
JOLT = fist(play_(rock(-2, 22, .42, (8, 0, 0), (0, .66), 1.40), 1.30), A(-1.20, -.55, 2.50), (.2, -.4, 1))
K = beat(m.blink({}, 29, shut=.3), (9, 20, 31, 42), 1.1)
for n, r_, x_ in CABS:
    s0 = 5 + 3 * r_ + int(abs(x_) * 1.2)
    e0 = GB + 1 + 2 * (2 - r_)
    show(K, n, (s0, .30, (0, 0, -.55), (0, 0, 0)), (s0 + 4, 1.0, (0, 0, .16), (0, 0, 0)), (s0 + 7, 1.0, (0, 0, 0), (0, 0, 0)), (27, 1.0, (0, 0, 0), (0, 0, 0)), (30, .97, (0, .10 + .05 * r_, 0), (-2 - 2 * r_, 0, 0)),
         (35, 1.0, (0, 0, 0), (0, 0, 0)), (e0, 1.0, (0, 0, 0), (0, 0, 0)), (e0 + 6, 0, (0, 0, -.6), (0, 0, 0)))
for i, n in enumerate(BARS):
    kk = [(10 + abs(i - 7) // 2, (1, .05, 1))]
    for f in range(16, GB + 1, 5):
        kk.append((f, (1, .28 + .66 * abs(sin(i * 1.1 + f * .55)) * (1.15 if 28 <= f <= 33 else .9), 1)))
    show(K, n, *kk, (GB + 7, (1, 0, 1)))
show(K, 'fx_line', (9, .4), (15, 1.0), (30, 1.12), (35, 1.0), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {7: UPF, 13: DWN, 26: DWN, 30: JOLT, 36: DWN, GB: DWN, 59: play_(m.stand(-1, 4, 1.75, 0), 1.25)}, K, guard=(GA, GB))

# ---- summon: he kneels between two towers of speakers, head down; they pump, he rises, throws his arm round once and strikes the first chord
SUM, CH_ = 62, 40


def low_(lean, hd, deep=.92, at=(0, .10)):
    p = m.fight(1, deep, 1.02, 18, lean, at)
    p['head'] = (hd, 0, -4)
    return p


KNEEL = strum(play_(low_(20, 30), 1.30), .02)
KNEEL2 = strum(play_(low_(16, 22, .86), 1.30), .02)
RISE = mill(play_(rock(-4, 18, .30, (6, 0, 0), (0, .10)), 1.36), 60, .95)
HIGH = mill(play_(rock(-15, 14, .08, (-14, 0, 0), (0, .14)), 1.40), 2)
CHORD = strum(play_(rock(11, 24, .36, (-2, 0, 0), (0, -.06), 1.35), 1.10), -.22)
RING = strum(play_(rock(-6, 18, .22, (-10, 0, 0), (0, .02), 1.30), 1.15), .24, -.34)
K = beat(m.blink({}, 52), (12, 20, CH_), 1.5)
for f, s_ in ((0, .10), (17, .10), (22, 1.25), (28, 1)):                 # his eyes light up on the second beat
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, s_, 1))
TOWER = {0: (1, 0), 4: (1, 1), 7: (1, 2), 3: (-1, 0), 6: (-1, 1), 8: (-1, 2)}
for i, (side_, up_) in TOWER.items():
    n = CABS[i][0]
    d = A(side_ * 1.72, .75, .43 + .84 * up_) - np.asarray(m.bones[n][0])
    dn, yw = d - A(0, 0, .55), (0, 0, -side_ * 14)
    s0 = 2 + 3 * up_
    show(K, n, (s0, .3, tuple(dn), yw), (s0 + 5, 1.0, tuple(d + A(0, 0, .12)), yw), (s0 + 8, 1.0, tuple(d), yw), (12 + 8 * (up_ > 0), 1.0, tuple(d), yw), (14 + 8 * (up_ > 0), 1.05, tuple(d), yw), (18 + 8 * (up_ > 0), 1.0, tuple(d), yw),
         (CH_, 1.0, tuple(d), yw), (CH_ + 2, 1.08, tuple(d), yw), (CH_ + 6, 1.0, tuple(d), yw), (48 + 2 * (2 - up_), 1.0, tuple(d), yw), (55 + 2 * (2 - up_), 0, tuple(dn), yw))
for f0 in (12, 20, CH_):
    for q in '01':
        show(K, 'fx_beat' + q, (f0 - 1, .3), (f0 + 2, 1.15), (f0 + 5, 0))
show(K, 'fx_strum', (CH_ - 1, .3), (CH_ + 1, 1.4), (CH_ + 5, 0))
G0 = tuple(-FL + A(0, 0, .04))
show(K, 'fx_floor', (CH_, .2, G0, (0, 0, 0)), (CH_ + 6, 1.0, G0, (0, 0, 15)), (CH_ + 12, 1.10, G0, (0, 0, 30)), (CH_ + 17, 0, G0, (0, 0, 40)))
m.play('summon', SUM, {0: KNEEL, 10: KNEEL, 17: KNEEL2, 27: RISE, 34: HIGH, CH_: CHORD, 47: RING, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if fr:
            m.preview(sys.argv[1], [((A(0, -1.6 if clip == 'attack' else -.9, 1.8), 9.0 if clip == 'attack' else 6.2), 45, 40)] * len(fr), clip, [int(x) for x in fr], size=420)
        else:
            m.preview(sys.argv[1], (('body', 22, 4), ('body', 155, 10), ('head', 22, 3), ('body', -135, 58), ('body', 45, 58)), size=680)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=-3, zoom=1.20, shift=(-.02, .01)), ao=0 if '--draft' in sys.argv else .5)

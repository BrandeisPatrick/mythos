"""Nymphaedra, Lotus Warden: a guard of the ponds in smooth green plate, her helmet a closed lotus bud with a gold visor, a skirt of lotus petals.
On her left arm the leaf of a giant water lily, ribbed with rose below, as tall as her shoulders; in her right hand a stem that ends in a bud of light.
She stands on a second leaf that floats, and it carries her into the thrust.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _h

m = Human('nymphaedra', 'Nymphaedra, Lotus Warden', H=1.70, heads=7.5, build='f', attribute='WATER', type='Plant Knight', deck='Garden', role='small', level=3, atk=1000, defense=2100,
          range='melee', reach=3.2, accent='#8fe9ff',
          lore='The pond has had no owner since the monastery drowned, yet every spring its lilies are counted. Those who come to take one hear the water close behind them.')
U = m.U
m.budget = 120000
G0, G1, G2, G3 = '#125236', '#2a8f45', '#6cc350', '#d9f6a2'
IV0, IV1, IV2 = '#8fc46a', '#e9f6d2', '#fffdf4'                          # the white-green of the petals
RO0, RO1, RO2 = '#b8466e', '#ef8fae', '#ffd9e2'                          # the blush of lotus tips and of the leaf's under side
AQ, AQ2 = '#7fe4ff', '#e2fbff'
SUIT = '#2f6e58'
LF = [(0, G0), (.5, G1), (1, G2)]
PT = [(0, IV0), (.30, IV1), (.72, IV2), (1, RO1)]                         # a lotus petal from base to tip
SIDES = ((1, '.L'), (-1, '.R'))
PZ = .13                                                                   # the top of the floating leaf


# ---------------------------------------------------------------- shapes
def thin(g, share):
    """Fewer triangles; the weights are taken over from the nearest old points."""
    old, w = g.v.copy(), g.w
    g.decimate(max(24, int(sum(len(q) - 2 for q in g.f) * share)))
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        w = ('map', {b: (np.asarray(a)[J] * D).sum(1) for b, a in w[1].items()}, 0)
    g.w = w
    return g


def strip(P, N, w, col, h=.0007, W=None, mat='bone'):
    """An inlaid line: one open band that lies on a surface, a little higher in its middle. w = half width, one or one a point."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T, S, N = frame_along(P, N)
    n = len(P)
    w = np.broadcast_to(np.asarray(w, float), n)
    v = np.stack([P - S * w[:, None] - N * h, P + N * h * 1.5, P + S * w[:, None] - N * h], 1).reshape(-1, 3)
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in range(2)]
    g = Geo(v, f, mat=mat, sharp=180).paint(col)
    if np.cross(v[1] - v[0], v[3] - v[0]) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    g.cordw = None if W is None else np.repeat(W, 3, 0)
    return g


def lotus(o, face, up, R, rows=((8, 12, 1.0), (6, 40, .74), (4, 64, .50)), stops=PT, n=9, sides=9, w=.52, mat='bone', thick=.05):
    """An open lotus of round, pointed petals round the direction `face`."""
    face = unit(face); up = unit(up - face * (np.dot(up, face))); sd = np.cross(up, face)
    out = []
    for j, (cnt, tilt, L) in enumerate(rows):
        for i in range(cnt):
            a = 2 * pi * (i + .5 * (j % 2)) / cnt
            r = sd * sin(a) + up * cos(a)
            e = math.radians(tilt)
            g = petal(np.asarray(o) + r * R * .10, r * cos(e) + face * sin(e), r * -sin(e) + face * cos(e), R * L, R * w * (1.0 if cnt > 5 else 1.2), -16, bud(n, .62, .42, .52), R * thick, -.30, sides)
            g.col[:, :3] = ramp(stops, g.t)
            out.append(g)
    return many(out).use(mat)


def leafpad(R, dome=.10, lip=.075, notch=.17, depth=.62, na=72, nr=13, th=.016, veins=14, under=True, edge=.011, back=None):
    """The leaf of a giant water lily in the XZ plane, its upper side towards -Y: slightly domed, the rim turned up, one deep notch at the top.
    -> list of parts. Lines on it are open bands, the ribs of its under side round rods."""
    s = np.linspace(0, 1, na + 1)
    ro = np.linspace(0, 1, nr) ** .85

    def pt(t, r, o=0.0):
        """t 0..1 round the leaf from one lip of the notch to the other, r 0..1 outwards, o above the upper side."""
        t, r = np.asarray(t, float), np.asarray(r, float)
        half = notch * smoothstep(r, 1 - depth, 1.0) ** 1.1 + .0002
        a = half + (2 * pi - 2 * half) * t
        corner = np.exp(-(np.minimum(t, 1 - t) / .022) ** 2)                # round lips
        rr = R * r * (1 - .075 * corner * r ** 3 + .006 * cos(7 * a) * r ** 3)
        h = R * (dome * (1 - r ** 2) + lip * smoothstep(r, .86, 1.0)) + R * .02 * r ** 2 * cos(3 * a + .6)
        return np.stack([rr * sin(a), -h - o, rr * cos(a)], -1)
    top = np.array([pt(s, np.full(na + 1, r)) for r in ro])
    bot = np.array([pt(s, np.full(na + 1, r), -th * (1 - .55 * r)) for r in ro])
    k = na + 1
    v = np.vstack([top.reshape(-1, 3), bot.reshape(-1, 3)])
    n = nr * k
    f = []
    for i in range(nr - 1):
        for j in range(na):
            q = (i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j)
            f += [q, tuple(x + n for x in q[::-1])]
    e = (nr - 1) * k
    f += [(e + j, e + j + 1, e + j + 1 + n, e + j + n) for j in range(na)]
    for i in range(nr - 1):                                                # the two sides of the notch
        for j, fl in ((0, 0), (na, 1)):
            q = (i * k + j, i * k + k + j, i * k + k + j + n, i * k + j + n)
            f.append(q if fl else q[::-1])
    g = Geo(v, f, mat='bone', sharp=180)
    if np.cross(v[f[2 * na * 6][1]] - v[f[2 * na * 6][0]], v[f[2 * na * 6][2]] - v[f[2 * na * 6][0]])[1] > 0:
        g.f = [q[::-1] for q in g.f]
    rr = np.repeat(ro, k)
    tt = np.tile(s, nr)
    ray = np.abs(((tt * veins) % 1) - .5) * 2                               # 1 on a vein, 0 between two
    c = ramp([(0, G2), (.28, G1), (.80, '#1f7a40'), (.93, G2), (1, G2)], rr)
    c = c * (1 - .28 * (1 - ray)[:, None] * smoothstep(rr, .15, .6)[:, None])
    b = ramp([(0, RO2), (.45, RO1), (1, RO1)], rr) if back is None else ramp(back, rr)
    g.col[:, :3] = np.vstack([c, b])
    parts = [g]
    eps = 1e-3

    def nrm(t, r, side=1):
        a, b_ = pt(t + eps, r) - pt(t - eps, r), pt(t, r + eps) - pt(t, r - eps)
        x = np.cross(a, b_); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-12
        return x * np.where(x[:, 1:2] < 0, 1, -1) * side
    for i in range(veins):
        t0 = (i + .5) / veins
        r = np.linspace(.12, .90, 10)
        t = np.full(10, t0)
        parts.append(strip(pt(t, r, R * .0016 + .0008), nrm(t, r), R * np.linspace(.018, .005, 10), G3))
        for sg in ((1, -1) if R > .3 else ()):                             # each vein forks twice, like the real leaf
            r = np.linspace(.46, .92, 7)
            t = t0 + sg * .30 / veins * ((r - .46) / .46) ** .8
            parts.append(strip(pt(t, r, R * .0014 + .0008), nrm(t, r), R * np.linspace(.010, .0035, 7), G3))
        if under:
            r = np.linspace(.08, .93, 9)
            t = np.full(9, t0)
            parts.append(rod(pt(t, r, -th * 1.15), R * np.array([.020, .026, .025, .023, .020, .017, .014, .011, .008]), 6, 1).paint(RO2).use('bone'))
    if under:
        for q in (.40, .66):
            t = np.linspace(.03, .97, 44)
            parts.append(tube(pt(t, np.full(44, q), -th * .85), R * .012, 5, 1, sharp=180).paint(RO2).use('bone'))
    r = np.linspace(.04, 1 - depth * .84, 8)                                # a vein runs from the notch to the heart and covers the seam
    parts.append(strip((pt(0 * r, r, .002) + pt(0 * r + 1, r, .002)) / 2, A(0, -1, 0), R * np.linspace(.018, .024, 8), G3))
    # a rolled gold edge, round the leaf and into the notch
    t = np.linspace(0, 1, na + 1); ri = np.linspace(1 - depth * .92, 1, 9)
    P = np.vstack([pt(np.zeros(9), ri)[:-1], pt(t, np.ones(na + 1)), pt(np.ones(9), ri)[::-1][1:]]) + A(0, th * .3, 0)
    parts.append(cord(P, A(0, -1, 0), edge, 1, False, None, GOLD, 7))
    return parts, pt, nrm


def placed(parts, o, face, up, bone):
    """Put parts that were built in the XZ plane (front -Y, top +Z) somewhere: their front to `face`, their top to `up`."""
    for g in parts:
        m.add(g.aim(o, up, face), bone)


# ---------------------------------------------------------------- body
m.hands(left=232, right=232)
for q_ in (1, -1):                                                         # what a hand holds runs through the middle of its closed fingers
    g_, a_, p_ = m.grip[q_]
    c_ = m.V[list(set().union(*[m.sets[i] for f in _h._FING[q_][1:] for i in f]))].mean(0)
    m.grip[q_] = (g_ + (c_ - g_) - a_ * ((c_ - g_) @ a_), a_, p_)
m.suit(SUIT, lines=False)
bust = lambda c: 131.0 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 97, bust(c), c.trunk + 1), .038, lambda c: ramp(LF, (c.z - 94) / 36), GOLD, mat='bone', relax=16, trim_r=.014)
m.shell(lambda c: lo((c.up - .30) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp(LF, 1.1 - c.up), GOLD, mat='bone', relax=6)
m.shell(lambda c: lo((c.fo - .08) * 24, (1.0 - c.fo) * 24, c.arm), .040, lambda c: ramp(LF, 1.1 - c.fo), GOLD, mat='bone', relax=8, trim_r=.014, lift=lambda c: .060 * smoothstep(c.fo, .60, .10))
m.shell(lambda c: lo((c.th - .28) * 40, (.86 - c.th) * 40, c.leg + 3), .034, lambda c: ramp(LF, 1.1 - c.th), GOLD, mat='bone', relax=8)
m.shoes(G1, '#174a33', shaft=None, trim=GOLD)
m.shell(lambda c: lo((c.sh + .02) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 3, (1.0 - c.sh) * 37, c.leg), .050, lambda c: ramp(LF, 1.1 - c.sh), GOLD, mat='bone', relax=8, trim_r=.014)


def vein(pts, r=.012, col=G3, back=False, off=.045, mirror=True):
    """A light line laid on the breastplate, points in cm."""
    q = spline(np.array(pts, float), 5)
    for sx in ((1, -1) if mirror else (1,)):
        h = [x for x in (m.spot(sx * x, z, back) for x, z in q) if x is not None]
        P, N, W = (np.array([x[i] for x in h]) for i in range(3))
        P, N, W = m._smooth_line(P + N * off * U, N, W, False, 4, .10 * U)
        k = np.linspace(0, 1, len(P))
        g = strip(P, N, r * U * np.minimum(1, .3 + 3 * (1 - k)), col, .003 * U, W)
        m._put(g, g.cordw)


for x0, z0, x1, z1, x2, z2 in ((1.2, 99.5, 6.6, 108, 9.4, 116), (.7, 101.5, 4.6, 110, 5.6, 116.5)):
    vein([(x0, z0), (x1, z1), (x2, z2)])
for x0, z0, x1, z1, x2, z2 in ((1.6, 99.5, 6.6, 108, 10.6, 118), (.9, 101.5, 4.6, 112, 6.8, 124)):
    vein([(x0, z0), (x1, z1), (x2, z2)], back=True)


def crest(z, back, R, gem=.36):
    """A lotus in relief on the breastplate, with a drop of water in its heart."""
    p, n, w = m.spot(0, z, back)
    o = p + n * .050 * U
    g = lotus(o, n, UP, R * U, ((7, 8, 1.0), (5, 26, .70)), n=8, sides=8)
    m._put(g, np.tile(w, (len(g.v), 1)))
    c = lathe([(0, -.02), (.30, -.02), (.42, .02), (.36, .10), (0, .10)], 20, 2, 180).scale(R * U, R * U, R * U)
    c.aim(o + n * R * U * .25, n, UP).paint(GOLD).use('metal'); m._put(c, np.tile(w, (len(c.v), 1)))
    d = ball((R * U * gem, R * U * gem, R * U * gem * .75), 16, 10).grad('#2fa6d8', AQ2, 'y').aim(o + n * R * U * .33, n, UP).use('gem')
    m._put(d, np.tile(w, (len(d.v), 1)))


crest(116.0, False, .46, .30)
crest(117.5, True, .60, .30)

# ---- knees, shoulders: small lily leaves; under each shoulder leaf two petals
for q_, n_ in SIDES:
    o = m.limb('shin' + n_, np.array([.02]), np.array([0.]), np.array([.085 * U]))[0]
    placed(leafpad(.32 * U, .30, .04, .20, .55, 36, 9, .006, 9, False, .013 * U)[0], o, FRONT + UP * .1, UP, 'shin' + n_)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .19, .0, .10) * U
    f_ = unit(A(q_ * .72, -.10, .70))
    placed(leafpad(.54 * U, .42, .05, .16, .50, 48, 13, .008, 12, False, .015 * U)[0], c - f_ * .02 * U, f_, unit(A(q_ * -.6, .75, .5)), 'upper' + n_)
    for a0 in (-.62, .62, 0):
        d = unit(A(q_ * cos(a0), sin(a0), -.72))
        g = petal(c - UP * .02 * U + d * .22 * U, d, unit(UP + A(q_ * .8, 0, 0)), .62 * U, .52 * U, 30, bud(11, .55, .6, .45), .03 * U, -.30, 12)
        g.col[:, :3] = ramp(PT, g.t)
        m.add(g.use('bone'), 'upper' + n_)

# ---- a collar of petals
m.gorget((G1, G2), 1, high=140.4, point=0)
nk = A(0, m.P['neck'][1], 0)
zc = m.M(A(0, 0, 1.352))[2]
for i in range(9):
    a = 2 * pi * i / 9
    r = A(sin(a), -cos(a) * .88, 0)
    e = math.radians(-32)
    d = r * cos(e) + UP * sin(e)
    g = petal(nk + UP * (zc + .05 * U) + r * .27 * U, d, UP * cos(e) - r * sin(e), .54 * U, .46 * U, 10, bud(11, .55, .6, .48), .030 * U, -.26, 12)
    g.col[:, :3] = ramp(PT, g.t)
    m.add(g.use('bone'), 'chest')
    P = g.v[:11 * 12].reshape(11, 12, 3)[1:9, 3] + (UP * cos(e) - r * sin(e)) * .001
    m.add(strip(P, UP * cos(e) - r * sin(e), .011 * U * np.linspace(1, .3, 8), IV0), 'chest')

# ---------------------------------------------------------------- the helmet: a closed lotus bud
HC = m.HC
HB, HT = HC[2] - .56 * U, HC[2] + 1.10 * U                                 # its base and its tip


def egg(az, h):
    az, h = np.broadcast_arrays(np.asarray(az, float), np.asarray(h, float))
    r = pchip([0, .10, .24, .38, .54, .70, .84, .94, 1.0], [.27, .395, .480, .500, .455, .335, .185, .080, .006], np.clip(h, 0, 1).ravel()).reshape(h.shape) * U
    y = np.where(cos(az) > 0, 1.06, 1.08)
    return np.stack([HC[0] + sin(az) * r * .96, HC[1] + .02 * U - cos(az) * r * y + .10 * U * smoothstep(h, .6, 1.0), HB + (HT - HB) * h], -1)


def eggn(az, h):
    e = 1e-3
    n = np.cross(egg(az + e, h) - egg(az - e, h), egg(az, np.minimum(h + e, .999)) - egg(az, h - e))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    out = egg(az, h) - np.stack([np.full(np.shape(h), HC[0]), np.full(np.shape(h), HC[1]), egg(az, h)[..., 2]], -1)
    return n * np.where((n * out).sum(-1, keepdims=True) < 0, -1, 1)


def wrap(az0, h, half, off=.03, bulge=.05, stops=PT, rim=GOLD, nu=15, th=.02, mat='bone', r=.010, keel=.02):
    """A petal that lies on the bud: h = heights from base to tip, half = (left, right) half widths in radians at these heights."""
    L_, R_ = half
    u = np.linspace(-1, 1, nu)
    P, Nn = [], []
    for i, hh in enumerate(h):
        az = az0 + np.where(u < 0, u * L_[i], u * R_[i])
        hv = np.full(nu, hh)
        P.append(egg(az, hv)); Nn.append(eggn(az, hv))
    P, Nn = np.array(P), np.array(Nn)
    up_ = (off + bulge * (1 - u ** 2)[None, :, None] * np.ones((len(h), 1, 1)) + keel * np.exp(-(u / .16) ** 2)[None, :, None]) * U
    up_ = up_ * (1 - .88 * smoothstep(np.asarray(h), .80, 1.0))[:, None, None]        # thin where all tips meet
    top, low = P + Nn * up_, P + Nn * (off * .1) * U
    rows = [np.vstack([top[i], low[i][::-1]]) for i in range(len(h))]
    g = rings(rows, True)
    t = np.concatenate([np.repeat(np.linspace(0, 1, len(h)), 2 * nu), [0, 1]])[:len(g.v)]
    hq = np.concatenate([np.repeat(np.asarray(h), 2 * nu), [h[0], h[-1]]])[:len(g.v)]
    g.col[:, :3] = ramp(stops, hq)
    m.add(g.use(mat), 'head')
    if rim:
        Q = np.vstack([top[:, 0], top[::-1, -1]]); NQ = np.vstack([Nn[:, 0], Nn[::-1, -1]])
        k = np.linspace(0, 1, len(Q))
        m.add(cord(Q, NQ, r * U * np.minimum(1, .4 + 8 * np.minimum(k, 1 - k)), 1, False, None, rim, 6), 'head')


BUD = [(0, G1), (.12, IV0), (.30, IV1), (.58, IV2), (.80, RO2), (1, RO1)]
g = rings([egg(np.linspace(-pi, pi, 40, endpoint=False), np.full(40, h)) for h in np.linspace(0, 1, 16)], True)
g.col[:, :3] = ramp(BUD, np.concatenate([np.repeat(np.linspace(0, 1, 16), 40), [0, 1]])[:len(g.v)])
m.add(g.use('bone'), 'head')
H_ = 1 - (1 - np.linspace(0, 1, 18)) ** 1.25
tab = lambda x, y: pchip(x, y, H_)
wrap(pi, H_, (tab([0, .3, .6, .85, 1], [.6, .82, .80, .5, .06]),) * 2, .035, .05, BUD)                            # behind
for q_ in (1, -1):
    w = tab([0, .3, .6, .85, 1], [.7, .95, .95, .7, .1])
    wrap(q_ * 2.15, H_, (w, w), .055, .045, BUD)
    inner = tab([0, .12, .32, .46, .60, .72, 1], [1.00, .72, .60, .92, 1.36, 1.46, 1.30])                       # leaves the visor free
    outer = tab([0, .3, .6, .85, 1], [.8, 1.0, 1.0, .9, .6])
    wrap(q_ * 1.42, H_, (inner, outer) if q_ > 0 else (outer, inner), .085 + .012 * (q_ > 0), .045, BUD)
for q_ in (1, -1):                                                       # shorter outer petals: the bud is built in layers
    hs = np.linspace(0, .66, 15)
    k = 1 - (hs / .665) ** 2.6
    wrap(q_ * 1.72, hs, ((.12 + .70 * np.sqrt(np.maximum(k, 0))) * np.where(hs > .60, .75, 1) - .11,) * 2, .135, .050, [(0, G1), (.16, G2), (.36, IV1), (.56, IV2), (.66, RO1)])
hs = np.linspace(0, .60, 15)
wrap(pi, hs, (.02 + .72 * np.sqrt(np.maximum(1 - (hs / .605) ** 2.4, 0)),) * 2, .150, .050, [(0, G1), (.16, G2), (.34, IV1), (.50, IV2), (.60, RO1)])
F_ = np.linspace(0, .285, 15)                                             # the short petal over mouth and chin
wrap(0, F_, (1.02 * np.maximum(1 - (F_ / .29) ** 1.7, 0) ** .85 + .02,) * 2, .130, .035, [(0, G0), (.12, G1), (.22, G2), (.285, G3)], keel=.035)
V_ = np.linspace(.06, .66, 14)                                            # the gold visor in the opening
hv = .95 * np.sin(pi * np.clip((V_ - .02) / .70, 0, 1)) ** .7
wrap(0, V_, (hv, hv), .022, .055, [(0, '#b9801f'), (.34, GOLD), (.7, '#ffe39a')], None, 21, mat='metal', keel=.035)


def on_visor(az, h, off):
    az, h = np.asarray(az, float), np.asarray(h, float)
    half = np.interp(h, V_, hv)
    u = az / np.maximum(half, .05)
    return egg(az, h) + eggn(az, h) * ((.022 + .055 * (1 - u ** 2) + .035 * np.exp(-(u / .16) ** 2) + off) * U)[..., None]


SL = lambda x: .318 + .100 * np.abs(x) ** 1.15                              # the slit rises outwards
x = np.linspace(-.56, .56, 25)
hw = .022 * (1 - np.abs(x / .56) ** 3) + .003
rows = [on_visor(x, SL(x) + k * hw, .010 - .008 * k * k) for k in (-1, -.5, 0, .5, 1)]
g = loft(rows, sharp=180); g.paint('#06140f').use('skin'); m.add(g, 'head')
for s_ in (1, -1):
    P = on_visor(x, SL(x) + s_ * hw, .010)
    m.add(cord(P, eggn(x, SL(x)), .010 * U, 1, False, None, '#ffe9a8', 6), 'head')
for q_, n_ in SIDES:
    x = q_ * np.linspace(.12, .46, 11)
    e = .0165 * np.sin(pi * np.linspace(.04, .96, 11)) ** .7
    c_ = on_visor(np.array(q_ * .28), np.array(SL(.28)), .02)
    b = m.bone('eye' + n_, c_, c_ + A(0, 0, .12 * U), 'head')
    g = loft([on_visor(x, SL(x) + k * e, .024 - .008 * k * k) for k in (-1, -.5, 0, .5, 1)], sharp=180)
    if q_ < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(g.paint('#c4f4ff').use('glow:#7fe4ff'), b)

# ---------------------------------------------------------------- the skirt: two rows of lotus petals, each on its own bones
NS = 8
zs = 100.0
SKB = []
for i in range(NS):
    a = 2 * pi * (i + .5) / NS
    r = A(sin(a), -cos(a), 0)
    p0 = m.torso(np.array([a]), zs, np.array([.05 * U]))[0]
    p1, p2 = p0 + (r * .42 - UP * 1.05) * U, p0 + (r * .92 - UP * 2.05) * U
    m.bone(f'sk{i}', p0, p1, 'hips'); m.bone(f'sk{i}b', p1, p2, f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.60, gain=.35, amp=1.4, phase=-a, axis=(cos(a), sin(a), 0), most=22))
    SKB.append(a)
m._sk.append(('sk', SKB, 14))


def skw(a, k):
    f = ((a - pi / NS) / (2 * pi) * NS) % NS
    j, r = int(f) % NS, f % 1
    u, u2 = smoothstep(k, .02, .30), smoothstep(k, .38, .66)
    w = {'hips': 1 - u}
    for i, h in ((j, 1 - r), ((j + 1) % NS, r)):
        if h > .01:
            w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return w


for cnt, L, W, sh, off, op, stops, rim in ((NS, 2.35, 1.18, 0.0, .06, .30, [(0, G0), (.5, G1), (1, G2)], GOLD), (NS, 2.10, 1.20, .5, .12, .42, PT, None), (NS, 1.22, .86, 0.0, .20, .62, PT, None)):
    for i in range(cnt):
        a = 2 * pi * (i + sh) / cnt
        r = A(sin(a), -cos(a), 0)
        p0 = m.torso(np.array([a]), zs + .6, np.array([off * U]))[0]
        n_ = unit(r + UP * op)
        g = petal(p0, unit(-UP + r * op), n_, L * U, W * U, -10, bud(16, .52, .48, .60), .034 * U, -.30, 16, -14, .02 * U)
        g.col[:, :3] = ramp(stops, g.t)
        g.w = ('map', skw(a, g.t), 0)
        m.add(g.use('bone'))
        k = 16
        R_ = g.v[:16 * k].reshape(16, k, 3)
        if rim:
            P = np.vstack([R_[:, 0], R_[-1:].mean(1), R_[::-1, k // 2]])
            c = cord(P, np.tile(n_, (len(P), 1)), .012 * U, 1, False, None, rim, 6)
            tt = np.concatenate([g.t[:16 * k:k], [1], g.t[:16 * k:k][::-1]])
            c.w = ('map', skw(a, np.concatenate([np.repeat(tt, 6), [0, 0]])), 0)
            m.add(c)
        # a midrib and two fine lines on every petal
        for j0, r_ in ((4, .014), (2, .007), (6, .007)):
            P = R_[1:14, j0] + n_ * .002 * U
            s_ = strip(P, np.tile(n_, (13, 1)), r_ * U * np.linspace(1, .3, 13), G3 if rim else IV0, .003 * U)
            s_.w = ('map', skw(a, np.repeat(g.t[:16 * k:k][1:14], 3)), 0)
            m.add(s_)
m.belt(101.2, .15, .085, G1, tilt=0, thick=.034, mat='bone')
f_ = m.torso(np.zeros(1), 101.0, np.array([.16 * U]))[0]
m.add(lathe([(0, -.03), (.20, -.03), (.24, .01), (.20, .05), (0, .06)], 24, 2, 180).scale(U, U, U).aim(f_, FRONT, UP).paint(GOLD).use('metal'), 'hips')
m.add(ball((.14 * U, .14 * U, .10 * U), 16, 10).grad('#2fa6d8', AQ2, 'y').aim(f_ + FRONT * .05 * U, FRONT, UP).use('gem'), 'hips')

# ---------------------------------------------------------------- shield: a leaf nearly as large as she is, held by a grip in its middle
g_, a_, p_ = m.grip[1]
fw = unit(np.cross(a_, p_)); fw = fw if fw @ (m.P['palm'] - m.P['wrist']) > 0 else -fw
RS = .67
SO = g_ + fw * .115
m.bone('shield', SO, SO + a_ * .3, 'hand.L')
parts, pt, _ = leafpad(RS, .13, .070, .16, .60, 84, 14, .018, 16, True, .012)
tilt_ = unit(a_ * cos(.7) + np.cross(fw, a_) * sin(.7))                     # the notch sits high and to one side
placed(parts, SO, fw, tilt_, 'shield')
m.add(lotus(SO + fw * RS * .125, fw, a_, .245, ((8, 7, 1.0), (8, 24, .78), (5, 48, .52)), n=10, sides=10), 'shield')
m.add(lathe([(0, -.01), (.050, -.01), (.060, .008), (.050, .024), (0, .026)], 24, 2, 180).aim(SO + fw * (RS * .125 + .034), fw, a_).paint(GOLD).use('metal'), 'shield')
m.add(ball((.040, .040, .032), 18, 10).grad('#2fa6d8', AQ2, 'y').aim(SO + fw * (RS * .125 + .058), fw, a_).use('gem'), 'shield')
m.add(rod([SO - fw * .0 - a_ * .16, g_ - a_ * .10, g_, g_ + a_ * .10, SO + a_ * .16], .014, 10, 5).paint(GOLD).use('metal'), 'shield')
sd_ = np.cross(fw, a_)
for x, z, r in ((.43, .13, .030), (-.42, .20, .024), (.44, -.22, .026), (-.22, -.46, .032), (.10, .52, .018), (-.50, -.12, .016), (.20, -.52, .018)):      # dew
    rr = math.hypot(x, z) / RS
    o = SO + sd_ * x + a_ * z + fw * RS * (.13 * (1 - rr ** 2))
    m.add(ball((r, r, r * .55), 12, 8).grad('#3db4e6', '#c9f4ff', 'z').aim(o + fw * .006, fw, a_).use('gem'), 'shield')

# ---------------------------------------------------------------- the spear: a stem with a bud of light
g_, a_r, p_ = m.grip[-1]
sr = np.cross(a_r, p_)
S_ = lambda x, y, z: g_ + sr * x + p_ * y + a_r * z
m.bone('spear', S_(0, 0, .3), S_(0, 0, 1.2), 'hand.R')
LO, HI = -.84, .98
z = np.linspace(LO, HI, 15)
g = tube(np.array([S_(0, 0, q) for q in z]), .0165 + .0035 * np.cos((z - LO) / (HI - LO) * 2 * pi * 3) , 12, 3, sharp=180)
g.col[:, :3] = ramp([(0, G0), (.5, G1), (1, G2)], ((g.v - S_(0, 0, LO)) @ a_r) / (HI - LO))
m.add(g.use('bone'), 'spear')
m.add(rod([S_(0, 0, -.13), S_(0, 0, .13)], .0215, 12, 2).paint('#e6d3a0').use('skin'), 'spear')
for q in (-.145, .145, HI - .02):
    m.add(ring(.021, .0075, 20, 8).aim(S_(0, 0, q), a_r, p_).paint(GOLD).use('metal'), 'spear')
m.add(lathe([(0, -.12), (.012, -.10), (.024, -.05), (.026, -.01), (.018, .02), (0, .025)], 16, 3, 180).aim(S_(0, 0, LO), a_r, p_).paint(GOLD).use('metal'), 'spear')
BO = S_(0, 0, HI + .01)
m.bone('light', BO, BO + a_r * .1, 'spear')
g = lathe([(0, .0), (.030, .03), (.044, .10), (.040, .22), (.022, .36), (0, .47)], 18, 4, 180)
g.col[:, :3] = ramp([(0, '#7fe4ff'), (.5, '#d8f8ff'), (1, '#ffffff')], g.v[:, 2] / .47)
m.add(g.aim(BO, a_r, p_).use('glow:#7fe4ff'), 'light')
PET = []
for j, (cnt, L, W, r0) in enumerate(((5, .34, .100, .012), (5, .26, .098, .018))):
    for i in range(cnt):
        b0 = 2 * pi * (i + .5 * j) / cnt
        r = sr * cos(b0) + p_ * sin(b0)
        o = BO + r * r0
        b = m.bone(f'bud{j}{i}', o, o + a_r * .2, 'spear')
        PET.append((b, r, j))
        t = np.linspace(0, 1, 13)                                          # closed: a slim bud round the light
        P = o + np.outer(t * L, a_r) + np.outer((.043 + .006 * j) * sin(pi * np.minimum(t * 1.02, 1)) ** .85 * (1 - .15 * t), r)
        bt, bw = bud(13, .75, .45, .42)
        g = sweep(P, r, W / 2 * np.interp(t, bt, bw), .005, -.42 * np.minimum(1, t * 4 + .3), 12)
        g.col[:, :3] = ramp(PT if j == 0 else [(0, G1), (.6, G2), (1, IV1)], g.t)
        m.add(g.use('bone'), b)

# ---------------------------------------------------------------- the floating leaf under her feet
RP = .66
PO = A(0, 0, PZ - .004)
m.bone('pad', PO * [1, 1, 0] + UP * .02, PO + UP * .3, 'root')
parts, _, _ = leafpad(RP, -.035, .135, .15, .55, 72, 12, .020, 14, True, .011)
placed(parts, PO - UP * RP * .035, UP, unit(A(-.45, 1, 0)), 'pad')
for x, y, r in ((.44, .22, .026), (-.46, .10, .020), (.36, -.38, .018)):
    m.add(ball((r, r, r * .55), 12, 8).grad('#3db4e6', '#c9f4ff', 'z').move(x, y, PZ + .004).use('gem'), 'pad')


# ---------------------------------------------------------------- moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def shift(p, dx=0.0, dy=0.0, dz=PZ):
    """The whole figure moves, feet and hands too: she rides on the leaf."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    h = q['hips']
    h = dict(h) if isinstance(h, dict) else dict(rot=h)
    h['loc'] = tuple(np.array(h.get('loc', (0, 0, 0)), float) + [dx, dy, dz])
    q['hips'] = h
    q['_ik'] = {k: (tuple(np.array(a) + [dx, dy, dz]), b) for k, (a, b) in p['_ik'].items()}
    return q


def shield(p, at, face, up=(0, 0, 1), pole=(.9, .4, -.7)):
    """The left fist at a point, the leaf looking towards `face`."""
    f = unit(face); u = np.asarray(up, float); u = unit(u - f * (u @ f))
    s_ = np.sign(np.dot(np.cross(a_L, fw), p_L)) or 1
    m.hold(p, 1, at, u, np.cross(u, f) * s_, pole)
    return p


_, a_L, p_L = m.grip[1]


def ready(t=0.0):
    p = m.stand(-1, 4, 1.05, 6, .5)
    shield(p, A(.47, -.13, .86 + .012 * t), (.95, -.42, .16), (-.05, .10, 1))
    m.hold(p, -1, A(-.37, -.24, 1.02 + .012 * t), (-.07, -.05, 1), (.55, -.6, 0), (-.9, .6, -.5))
    p['chest'] = (p['chest'][0] - 1.6 * t, *p['chest'][1:])
    p['head'] = (p['head'][0] + 1.5 * t, p['head'][1], p['head'][2] + 5 * t)
    return shift(p, dz=PZ + .022 * t)


READY = ready()
m.stance(READY)


def common(a, f, L, open_=0.0):
    """The bud of the spear: 0 closed, 1 wide open."""
    for b, r, j in PET:
        a._set(b, Quaternion(Vector(tuple(np.cross(a_r, r))), math.radians(open_ * (62 if j == 0 else 88))))


# ---------------------------------------------------------------- effects: every part of them is of see-through stuff, so that it hides
def fxb(n, p=(0, 0, 1.0), d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def lit(g, al=.95):
    g.col[:, 3] = al
    return g.use('fx')


O0 = A(0, 0, 1.0)
fxb('fx_water', (0, 0, 0))                                                # the water under the leaf: always there
m.add(disc_ring(.92, .34, 64, '#b9f0ff', '#2fb0e0', .60, .0, .012), 'fx_water')
m.add(disc_ring(1.12, .05, 64, '#e8fcff', '#8fe4ff', .6, .0, .010), 'fx_water')
for k in range(2):
    m.add(disc_ring(1.0, .10, 64, '#ffffff', '#8fe4ff', .85, .0, .014), fxb(f'fx_ripple{k}', (0, 0, 0)))
TIP = 1.42                                                                 # from her right fist to the point of the light
END = A(-.10, -3.66, 1.34)
fxb('fx_lotus')
g = lotus(O0, A(0, 1, .55), UP, .78, ((8, 10, 1.0), (7, 36, .82), (5, 60, .58)), [(0, '#7fe4ff'), (.4, '#e9fbff'), (.8, '#ffffff'), (1, '#ffb9cf')], 9, 9, mat='fx')
m.add(lit(g, .96), 'fx_lotus')
fxb('fx_star'); m.add(star(1.35, 8, .13, '#ffffff', '#9feaff').aim(O0, (0, 1, .4), UP), 'fx_star')
fxb('fx_ring'); m.add(disc_ring(.95, .17, 56, '#ffffff', '#7fe4ff', 1, 0).aim(O0, (0, 1, .35), UP), 'fx_ring')
for k in range(2):                                                         # water that winds round the spear as it goes in
    q = np.linspace(0, 1, 34)
    an = 2 * pi * 1.6 * q + pi * k
    R_ = .05 + .20 * (1 - q) * sin(pi * np.minimum(q * 1.4, 1)) ** .7
    P = O0 + np.outer((q - .25) * 1.7, FRONT) + np.stack([R_ * cos(an), 0 * an, R_ * sin(an)], 1)
    g = tube(P, .036 * sin(pi * np.clip(q * .94 + .03, 0, 1)) ** .7 + .002, 7, 1, sharp=180)
    m.add(lit(g.paint('#c9f5ff' if k else '#6fd6fa'), .85), fxb(f'fx_coil{k}'))
for q_, n in ((1, 'L'), (-1, 'R')):                                        # two bow waves beside the gliding leaf
    b = fxb(f'fx_wave{n}', (0, 0, 0))
    t = np.linspace(0, 1, 16)
    base = np.stack([q_ * (.30 + .62 * t ** .8), -.78 + 1.75 * t, 0 * t], 1)
    hh = .30 * sin(pi * np.clip(t * .92 + .06, 0, 1)) ** .8
    out = A(q_, .25, 0)
    rows = [base + np.outer(hh * k * .45, out * 1.0) + np.outer(hh * z_, UP) for k, z_ in ((0, 0), (.35, .55), (.95, .95), (1.75, .92), (2.05, .66))]
    g = loft(rows, sharp=180)
    kk = np.repeat(np.linspace(0, 1, 5), 16)
    g.col[:, :3] = ramp([(0, '#2f9fd6'), (.6, '#9feaff'), (1, '#ffffff')], kk)
    g.col[:, 3] = .25 + .65 * kk
    m.add(g.use('fx'), b)
DROP = []
rnd = np.random.default_rng(3)
for i in range(9):
    b = fxb(f'fx_drop{i}')
    g = lathe([(0, -.050), (.030, -.036), (.042, -.006), (.030, .030), (.010, .066), (0, .085)], 8, 2, 180)
    m.add(lit(g.grad('#4fc0ee', '#ecfcff', 'z').move(*O0), .92), b)
    DROP.append((2 * pi * (i + .35) / 9, rnd.uniform(.35, .95), rnd.uniform(0, 7)))
fxb('fx_dome', (0, 0, .1))                                                 # a curtain of water in front of the shield
aa, hh = np.linspace(-1.35, 1.35, 30), np.linspace(0, 1, 9)
rows = [np.stack([1.18 * sin(aa) * cos(h * 1.54), -1.18 * cos(aa) * cos(h * 1.54) - .05, np.full(30, .06 + 1.95 * sin(h * 1.54))], 1) for h in hh]
g = loft(rows, sharp=180)
e = np.maximum(np.abs(np.tile(aa, 9)) / 1.35, 0)
g.col[:, :3] = ramp([(0, '#4fc0ee'), (.7, '#8fe4ff'), (1, '#ffffff')], e)
g.col[:, 3] = .10 + .70 * smoothstep(e, .80, 1.0)
m.add(g.use('fx'), 'fx_dome')
for k in range(2):
    m.add(disc_ring(.55, .09, 48, '#ffffff', '#8fe4ff', .95, 0).aim(O0, FRONT, UP), fxb(f'fx_hit{k}'))
for i in range(6):                                                         # life that rises: small leaves of light
    b = fxb(f'fx_life{i}')
    g = many([petal(O0 - A(0, 0, .07), UP, n_, .15, .075, 0, bud(7, .9, .3, .45), .010, 0, 8) for n_ in (FRONT, A(1, 0, 0))])
    m.add(lit(g.grad('#9cf06a', '#f2ffd2', 'z'), .95), b)


# ---------------------------------------------------------------- the clips
def base(K, L, ride=None, tilt=None):
    """The leaf and the water under it: ride = {frame: (y, z)}, the same frames as the poses."""
    ride = {0: (0, 0), L: (0, 0), **(ride or {})}
    for f, (y, z_) in ride.items():
        d = K.setdefault(f, {})
        d['pad'] = dict(loc=(0, y, z_), rot=((tilt or {}).get(f, 0), 0, 0))
        d['fx_water'] = dict(loc=(0, y, 0), scale=1)
    return K


IDLE = 90
KI = base(m.blink({}, 30, 71), IDLE, {45: (0, .022)})
show(KI, 'fx_ripple0', (4, .72), (40, 1.38), (46, 0))
show(KI, 'fx_ripple1', (49, .72), (84, 1.38), (89, 0))
m.play('idle', IDLE, {0: READY, 45: ready(1)}, KI, lambda a, f: common(a, f, IDLE, .06 + .06 * sin(pi * f / IDLE) ** 2), loop=True, step=3)

ATT, HIT = 62, 27
W_ = .62


def spear(p, at, along, palm=(.25, 0, -1), pole=(-1, .6, .0)):
    m.hold(p, -1, at, along, palm, pole)
    return p


COIL = shift(spear(shield(m.fight(1, .34, W_, 62, 2), A(.40, -.42, 1.06), (.35, -1, .05)), A(-.30, .34, 1.13), (.16, -1, .02)), dy=.22)
GLIDE = shift(spear(shield(m.fight(1, .40, W_, 50, 9), A(.42, -.40, 1.02), (.45, -1, .05)), A(-.32, .18, 1.12), (.14, -1, .03)), dy=-.52, dz=PZ + .05)
THRUST = shift(spear(shield(m.fight(1, .46, W_, -22, 14), A(.52, -.02, 1.00), (.95, -.30, .10), pole=(.6, .8, -.5)), A(-.12, -.80, 1.14), (.01, -1, .03)), dy=-1.46, dz=PZ + .02)
HOLD = shift(spear(shield(m.fight(1, .43, W_, -24, 13), A(.53, 0, 1.00), (.95, -.28, .10), pole=(.6, .8, -.5)), A(-.12, -.83, 1.16), (.01, -1, .05)), dy=-1.52)
BACK = shift(spear(shield(m.fight(1, .16, W_, 18, 5), A(.46, -.22, .96), (.75, -.65, .1)), A(-.40, -.34, 1.10), (-.05, -.55, .8), (.6, -.4, -.4)), dy=-.62)
K = base(m.blink({}, 47), ATT, {11: (.22, 0), 18: (-.52, .05), HIT - 1: (-1.46, .02), HIT + 9: (-1.52, 0), 48: (-.62, 0)}, {11: 3, 18: -5, HIT - 1: 4, HIT + 9: 0})
for n in 'LR':
    show(K, f'fx_wave{n}', (13, (.4, .2, .4), (0, .1, 0)), (19, (1, 1.1, 1), (0, -.55, 0)), (HIT, (1.25, 1.3, 1.25), (0, -1.40, 0)), (HIT + 8, (1.6, .5, 1.6), (0, -1.45, 0)), (HIT + 12, (1.7, .02, 1.7), (0, -1.45, 0)))
P0_ = lambda y, z_=1.31: tuple(A(-.10, y, z_) - O0)
for k in range(2):
    show(K, f'fx_coil{k}', (19, .3, P0_(-1.2), (0, 0, 0)), (HIT, 1.0, P0_(-2.75), (0, 150, 0)), (HIT + 6, (1.3, 1.3, 1.3), P0_(-3.0), (0, 230, 0)), (HIT + 10, 0, P0_(-3.1), (0, 280, 0)))
E_ = tuple(END - O0)
show(K, 'fx_lotus', (HIT - 2, .05, E_, (0, 0, 0)), (HIT + 4, 1.12, E_, (0, 20, 0)), (HIT + 13, 1.0, E_, (0, 34, 0)), (HIT + 20, 0, E_, (0, 60, 0)))
show(K, 'fx_star', (HIT - 2, .3, E_), (HIT + 1, 1.15, E_), (HIT + 7, 0, E_))
show(K, 'fx_ring', (HIT - 1, .25, E_), (HIT + 5, 1.3, E_), (HIT + 10, 1.65, E_), (HIT + 12, 0, E_))
for i, (b0, v_, ph) in enumerate(DROP):
    d = A(cos(b0) * v_, .25 - .4 * v_, sin(b0) * .8 * v_ + .45)
    show(K, f'fx_drop{i}', (HIT, .2, E_, (0, 0, 0)), (HIT + 6, 1.2, tuple(E_ + d * .8), (0, 0, 0)), (HIT + 13, 1.1, tuple(E_ + d * 1.15 - A(0, 0, .25)), (0, 0, 0)), (HIT + 21, .3, tuple(E_ + d * 1.3 - A(0, 0, 1.15)), (0, 0, 0)), (HIT + 22, 0, tuple(E_ + d * 1.3 - A(0, 0, 1.15))))
m.play('attack', ATT, {11: COIL, 18: GLIDE, HIT - 1: THRUST, HIT + 9: HOLD, 48: BACK}, K,
       lambda a, f: common(a, f, ATT, curve(f, {0: .06, 11: .0, 20: .12, HIT + 1: 1.08, HIT + 5: 1, 42: .9, 54: .06, ATT: .06})), step=2, hit=HIT)

# ---- defend: the leaf goes up in front of her; water runs off its face and stands round it as a curtain
DEF, GA, GB = 64, 14, 46


def ward(dy=0.0, deep=.62):
    p = shield(m.fight(1, deep, W_, 34, 9), A(.05, -.50, .86), (.0, -1, .06), pole=(1, .1, -.6))
    return shift(spear(p, A(-.44, -.02, .92), (-.22, -.12, 1), (.7, -.6, 0), (-1, .5, -.5)), dy=dy)


WARD, BRACE = ward(), ward(.10, .74)
K = base(m.blink({}, 27, shut=.35), DEF, {GA - 2: (0, 0), 25: (0, 0), 29: (.10, -.015), 36: (0, 0), GB: (0, 0)}, {29: -4})
show(K, 'fx_ripple0', (6, .7), (16, 1.6), (20, 0)); show(K, 'fx_ripple1', (27, .7), (36, 1.75), (40, 0))
show(K, 'fx_dome', (6, (.75, .04, .75)), (GA + 1, (1.03, 1.05, 1.03)), (24, 1), (29, (1.08, .97, 1.08)), (36, 1), (GB, 1), (GB + 8, (1.12, .02, 1.12)))
FC = A(.05, -.72, .98)
for k in range(2):
    c_ = tuple(FC - A(0, .10, 0) - O0)
    show(K, f'fx_hit{k}', (27 + 4 * k, .15, c_), (33 + 4 * k, 1.1, c_), (38 + 4 * k, 1.5, c_), (40 + 4 * k, 0, c_))
for i, (b0, v_, ph) in enumerate(DROP):                                    # drops run down the leaf and fall from its rim
    x_ = -.52 + .13 * i
    z0 = .55 * math.sqrt(max(1 - (x_ / .62) ** 2, 0)) * (.35 + .6 * v_)
    f0 = int(9 + ph * 2.2)
    a0, a1, a2 = (tuple(FC + A(x_, y, z_) - O0) for y, z_ in ((-.10, z0), (-.12, -.45), (-.26, -.92)))
    show(K, f'fx_drop{i}', (f0, .1, a0), (f0 + 4, .85, a0), (f0 + 14, 1.0, a1), (f0 + 19, .8, a2), (f0 + 20, 0, a2))
m.play('defend', DEF, {GA - 2: WARD, 25: WARD, 29: BRACE, 36: WARD, GB: WARD}, K,
       lambda a, f: (common(a, f, DEF, .06), a._set('shield', sc=1 + .22 * curve(f, {0: 0, 5: 0, GA: 1.1, GA + 4: 1, GB: 1, GB + 12: 0, DEF: 0}))), guard=(GA, GB))

# ---- summon: one great leaf lies on the water; it lifts, the water runs off, and the warden stands up from under it
SUM = 62


def under(lift=0.0, bow_=1.0, face=(0, -.10, 1), at=(.08, -.02, 1.10)):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(6, 0, -4), loc=(0, .10, -(1.86 - lift) * U))
    p['spine'] = (8 * bow_, 0, 2); p['chest'] = (8 * bow_, 0, 3); p['neck'] = (12 * bow_, 0, 0); p['head'] = (14 * bow_, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.10, -.13, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.10, .30, an + .06), (-.15, -1, -.8), quat((58, 0, -6)))
    shield(p, A(*at), face, (-.2, 1, .1), (1, -.2, -.4))
    return spear(p, A(-.36, -.10, .46), (-.10, -1, .16), (.3, 0, -1), (-1, .6, .2))


U0 = shift(under())
U1 = shift(under(.35, .7, (.15, -.75, .8), (.24, -.22, 1.14)))
RISE = m.stand(-1, 4, 1.05, 0, .5)
shield(RISE, A(.48, -.16, 1.00), (.80, -.55, .20)); m.hold(RISE, -1, A(-.36, -.30, 1.30), (-.05, -.12, 1), (.6, -.6, 0), (-.9, .5, -.6))
RISE['head'] = (-9, 2, RISE['head'][2]); RISE['chest'] = (-5, *RISE['chest'][1:])
RISE = shift(RISE, dz=PZ + .05)
K = base({}, SUM, {13: (0, 0), 21: (0, 0), 34: (0, .05), 42: (0, .05)})
for f_, v in ((1, .06), (20, .06), (27, 1.3), (38, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_ripple0', (2, .7), (16, 1.5), (20, 0)); show(K, 'fx_ripple1', (15, .7), (30, 1.9), (36, 0))
for i, (b0, v_, ph) in enumerate(DROP):
    a = 2 * pi * i / 9 - .5
    e = A(sin(a) * .70, -cos(a) * .62, 1.27)
    f0 = 9 + (i * 5) % 8
    show(K, f'fx_drop{i}', (f0, .1, tuple(e - O0)), (f0 + 4, .9, tuple(e - O0)), (f0 + 10, 1.0, tuple(e * [1.08, 1.08, .55] - O0)), (f0 + 14, .8, tuple(e * [1.12, 1.12, .08] - O0)), (f0 + 15, 0, tuple(e * [1.12, 1.12, .08] - O0)))
TOP = A(-.44, -.45, 2.72)
show(K, 'fx_star', (31, .1, tuple(TOP - O0)), (36, .62, tuple(TOP - O0)), (45, 0, tuple(TOP - O0)))
show(K, 'fx_ring', (33, .15, tuple(TOP - O0)), (40, .55, tuple(TOP - O0)), (45, .7, tuple(TOP - O0)), (46, 0, tuple(TOP - O0)))
for i in range(6):
    a = 2 * pi * i / 6
    q = lambda t, z_, r_=.62: tuple(A(r_ * cos(a + t), r_ * sin(a + t), z_) - O0)
    show(K, f'fx_life{i}', (22 + 2 * i, .2, q(0, .25), (0, 0, 0)), (30 + 2 * i, 1.1, q(.8, .95), (0, 0, 90)), (38 + 2 * i, 1.0, q(1.6, 1.7), (0, 0, 180)), (44 + 2 * i, 0, q(2.1, 2.2, .45), (0, 0, 240)))
m.play('summon', SUM, {0: U0, 13: U0, 21: U1, 34: RISE, 42: RISE, SUM: READY}, K,
       lambda a, f: common(a, f, SUM, curve(f, {0: 0, 26: 0, 36: 1.05, 42: 1, 55: .06, SUM: .06})))


def cost():
    n = {}
    for g in m.parts:
        w = g.w[1]
        k = (max(w, key=lambda b: float(np.sum(w[b]))) if isinstance(w, dict) else w[0]).split('.')[0].rstrip('0123456789_') + ' ' + g.mat.split(':')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print(sorted(n.items(), key=lambda q: -q[1])[:30])


if __name__ == '__main__':
    m._dress()
    for p in m.parts:                                                      # the tailor's meshes are finer than smooth forms need
        n_ = sum(len(q) - 2 for q in p.f)
        if n_ > 700 and p.w[0] in ('map', 'skin') and p.mat in ('bone', 'skin', 'metal'):
            thin(p, max(.42, 700 / n_) if p.mat != 'metal' else .6)
    cost()
    yw, pt_, zm, sx, sy = (float(x) for x in next((q[7:] for q in sys.argv if q.startswith('--card=')), '4,2,1.07,-.030,-.006').split(','))
    m.finish(card=dict(clip=next((q[7:].split('@')[0] for q in sys.argv if q.startswith('--shot=')), 'summon'), frame=int(next((q.split('@')[1] for q in sys.argv if q.startswith('--shot=')), 37)), yaw=yw, pitch=pt_, zoom=zm, shift=(sx, sy)), ao_tint='#2f5a44', ao=0 if '--draft' in sys.argv else .4, soft=1)

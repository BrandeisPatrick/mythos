"""Grandslam, Captain of Champions: the champion of every sport at once. A horned helmet with a face guard and a crown of small golden cups; layered pads
of orange lacquer, navy leather and white piping with stitched seams and laurels; a champion's belt; a laced boxing glove on the right, a catcher's
mitt with a burning ball on the left. The player sees him from behind: there hangs the long navy cape with its rows of pennants and the great 1,
inside the sign of the fused, a ring of gold broken into two halves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape
from forge import _stitch, _flip

m = Human('grandslam', 'Grandslam, Captain of Champions', H=3.55, build=dict(mix=1.16, wide=1.25, legs=1.0, jaw=1.0, heads=7.5, arm=1.08), deck='Sports', role='fusion',
          attribute='THUNDER', type='Fused Warrior', level=8, atk=3100, defense=2000, accent='#9fe4ff', range='melee', reach=4.6,
          lore='Two captains swore that neither would ever kneel to the other, and so the light took both of them and gave back one. '
               'The bell that ends the game has not been rung since, for no one dares to stand beside it.')
m.budget = 120000
U, P_ = m.U, m.P
O0, O1, O2, O3 = '#a33c08', '#e8670f', '#fb8f2a', '#ffc98c'              # the team orange, dark to light
W0, W1 = '#cfccda', '#fffaf2'
N0, N1, N2, N3 = '#151a36', '#252e5a', '#3f4b86', '#6a78b8'              # navy leather
A0, A1, A2, A3 = '#935c14', '#e6a62e', '#ffd362', '#fff1ba'              # gold
L0, L1, L2 = '#4a2412', '#8f4c22', '#c98244'                              # the mitt
IV0, IV1 = '#b39a78', '#fff4dc'
RD, RD0 = '#d8262e', '#7d0c18'
AIR, FIRE = '#9fe4ff', ('#fffbe0', '#ffc23a', '#ff6a12')
V = lambda x, y, z: A(x, y, z) * U
SIDES = ((1, '.L'), (-1, '.R'))
def _axis(c, k):
    """Middle of the leg at the height of c, in cm: k 0 across, 1 front to back."""
    return np.interp(c.z, [m.J['ankle'][2] * 100, m.J['knee'][2] * 100, m.J['thigh'][2] * 100], [m.J[n][k] * 100 for n in ('ankle', 'knee', 'thigh')])


seen = lambda c: np.arctan2(c.x * c.q - _axis(c, 0), -(c.y - _axis(c, 1)))   # round the leg: 0 = front, + = outside
ang_ = lambda c: np.arctan2(c.x, -c.y)
_ring, _cord = ring, cord


def ring(R, r, seg=32, sides=6):
    g = _ring(R, r, seg, sides); g.sharp = 180
    return g


def cube(s, col, mat='bone', b=.3):
    s = (s,) * 3 if np.isscalar(s) else s
    return block(s, bevel=min(s) * b, seg=2, sharp=180).paint(col).use(mat)


def turned(pf, cols, seg=36):
    """A lathe whose profile points each carry a colour: [(r, z), ...] in heads."""
    g = lathe([(r * U, z * U) for r, z in pf], seg, 1, 180)
    c = []
    for (r, _), col in zip(pf, cols):
        c += [rgb(col)] * (1 if r * U < 1e-5 else seg)
    g.col[:len(c), :3] = np.array(c)[:len(g.v)]
    return g


def facing(g, n):
    """Turn an open sheet so that it looks along n (one direction, or one a point)."""
    if (g.normals() * n).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def strip(P, N, w, col, mat='bone', lift=.004, weights=None):
    """A flat open band along P on a surface with normals N: piping, stitches, engraving, without hidden faces."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = np.gradient(P, axis=0); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]
    n = len(P)
    g = Geo(np.vstack([P - S * w + N * lift, P + N * lift * 2, P + S * w + N * lift]), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)], mat=mat, sharp=180).paint(col)
    return facing(g, np.vstack([N] * 3))


def stitches(P, N, bone=None, W=None, col=W1, gap=.105, L=.055, w=.0085):
    """Sewing thread along a line: short raised stitches at even steps (in heads)."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / U
    n = max(2, int(d[-1] / gap))
    at = lambda X, t: np.array([np.interp(t, d, X[:, c]) for c in range(X.shape[1])])
    out = []
    for i in range(n):
        t = (i + .5) * d[-1] / n
        p = np.array([at(P, t + q * L / 2) for q in (-1, 0, 1)]); nn = np.array([unit(at(N, t))] * 3)
        g = strip(p, nn, np.array([.55, 1, .55]) * w * U, col, 'cloth', .008 * U)
        if W is not None:
            g.w = ('map', {b: np.full(len(g.v), float(np.interp(t, d, W[:, k]))) for k, b in enumerate(BODY_) if W[:, k].max() > .01}, 0)
        out.append(g)
    if bone:
        m.add(many(out), bone)
    else:
        for g in out:
            m.add(g)


from human import BODY as BODY_


def sew(pts, off, back=False, mirror=False, **k):
    """Stitches on the body through (x, z) in cm."""
    q = spline(np.array([(x, 0, z) for x, z in pts], float), 6)
    for sx in ((1, -1) if mirror else (1,)):
        h = [m.spot(sx * x + .01, z, back) for x, _, z in q]
        h = [x for x in h if x is not None]
        if len(h) > 3:
            P, N, W = (np.array([x[i] for x in h]) for i in range(3))
            stitches(P + N * off * U, N, W=W, **k)


def pod(r, e=.55, seg=26, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    sq = lambda v, p: np.sign(v) * np.abs(v) ** p
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq(cos(a), e), r[1] * c * sq(sin(a), e), np.full(seg, r[2] * sq(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def star5(r, k=.50, n=5):
    a = np.arange(2 * n) * pi / n + pi / 2
    o = np.array([((r if i % 2 == 0 else r * k) * cos(x), (r if i % 2 == 0 else r * k) * sin(x)) for i, x in enumerate(a)])
    c = np.roll(o, 1, 0); d = np.roll(o, -1, 0)
    return np.vstack([[o[i] * .82 + c[i] * .18, o[i] * .94 + (c[i] + d[i]) * .03, o[i] * .82 + d[i] * .18] if i % 2 == 0 else [o[i]] for i in range(2 * n)])


def star_at(o, n, r, bone, up=UP, cols=(A3, A1), bulge=.16):
    g = plate(star5(r * U, .52), .05 * r * U, bulge * r * U, 2, 1, 180)
    g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.linalg.norm(g.v[:, [0, 2]], axis=1) / (r * U))
    m.add(g.rot(-90, 0, 180).aim(o, n, up).use('metal'), bone)


m.hands(left=60, right=60)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, (1.02 - c.fo) * 24 + 40 * (c.arm < 0)), .006, N1, None, mat='skin', relax=1)

# ---------------------------------------------------------------- the helmet: a broad lacquered shell, a face guard, horns, a crown of little cups
shape = _helm_shape(m, keel=.035, muzzle=.075, wide=1.14, brow=.030, top=.60, jaw=.10)
F = Form(m, shape, 128, 72)
gate = lambda c: np.minimum(156.4 + .05 * c.ax - c.z, 9.3 - c.ax) * (c.y < 0) - 30 * (c.y >= 0) - np.maximum(141.0 - c.z, 0) * 0      # the opening of the face
F.shell(lambda c: lo(hi(-gate(c), 0 * c.z - 5), c.z - 140.2 - 1.6 * (c.aa > 1.2) * smoothstep(c.aa, 1.2, 1.8)), .050, lambda c: ramp([(0, O0), (.40, O1), (.85, O2), (1, O3)], (c.z - 141) / 25), W1, mat='bone', trim_r=.020, trim_mat='bone', relax=3)
F.shell(lambda c: lo(2.0 - c.ax, hi(c.z - 157.6, c.y - 1), c.z - 147), .068, (W0, W1), None, mat='bone', relax=2)
for q in (1, -1):
    F.shell(lambda c, q=q: lo(1.05 - np.abs(c.x * q - 3.7), hi(c.z - 157.8, c.y - 1), c.z - 147), .064, (N0, N2), None, mat='bone', relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 16)], True)
m.add(g.paint('#0c0f20').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(AIR, x=.185, z=-.025, w=.135, h=.046, slant=.36, lift=.055)
for q, n in SIDES:                                                       # hard brows of navy leather over the lights
    x = np.linspace(.03, .34, 9)
    P = np.array([m.on_face(q * a, .055 + .20 * a) for a in x]) + V(0, -.050, 0)
    m.add(sweep(P, FRONT, U * (.040 + .022 * sin(np.linspace(0, pi, 9))), .030 * U, 0, 12, 0, True, .8).paint(N1).use('bone'), 'head')
HC = m.HC


def guard_(el, az0=1.18, off=.17, dz=0.0, r=.026, n=23, col=(W0, W1)):
    """One bar of the face guard, round the front at the height el (heads from the middle)."""
    az = np.linspace(-az0, az0, n)
    R = .60 + off * cos(az * 1.15)
    P = np.stack([sin(az) * .54 * U, HC[1] - cos(az) * R * U, HC[2] + (el + dz * cos(az)) * U], 1)
    m.add(rod(P[::2], r * U, 8, 2).grad(*col).use('metal'), 'head')
    return P


B1_, B2_, B3_ = guard_(-.135, dz=-.02), guard_(-.285, dz=-.03), guard_(-.430, 1.10, dz=-.02, off=.13)
for q in (0, 5, -5):
    i = 11 + q
    m.add(rod(np.array([B1_[i], B2_[i] + V(0, -.012, 0), B3_[i]]), .023 * U, 9, 3).grad(W0, W1).use('metal'), 'head')
g = pod((.17 * U, .10 * U, .085 * U), .7, 20, 8)                           # chin cup
m.add(g.move(*(B3_[11] + V(0, .085, -.02))).grad(N0, N2).use('bone'), 'head')
for q, n in SIDES:                                                       # ear discs with a star, where the guard is bolted on
    o, e = HC + V(q * .505, .02, -.12), unit(A(q, -.05, .02))
    m.add(turned([(0, 0), (.200, 0), (.215, .030), (.190, .058), (.150, .050), (.140, .036), (0, .040)], [W0, W1, W1, W1, W0, N1, N1], 34).aim(o, e, UP).use('bone'), 'head')
    star_at(o + e * .045 * U, e, .115, 'head')
    # the great horns: out, forward and up; gold bands and growth rings at the root
    hp_ = np.array([HC + V(q * x, y, z) for x, y, z in ((.44, .05, .22), (.72, .02, .27), (.98, -.10, .46), (1.06, -.26, .80), (.92, -.38, 1.10))])
    rr = np.array([.150, .138, .108, .066, .014]) * U
    g = rod(hp_, rr, 15, 5)
    f = spline(hp_, 14); tr = np.array([np.argmin(((f - v) ** 2).sum(1)) for v in g.v]) / (len(f) - 1)
    g.col[:, :3] = ramp([(0, '#6e5236'), (.22, IV0), (.55, IV1), (1, '#ffffff')], tr)
    m.add(g.use('bone'), 'head')
    fr = np.gradient(f, axis=0); rf = np.interp(np.linspace(0, 1, len(f)), np.linspace(0, 1, 5), rr)
    for t, w_, col, mt in ((.035, .034, A2, 'metal'), (.105, .024, A1, 'metal'), (.20, .013, IV0, 'bone'), (.27, .012, IV0, 'bone'), (.34, .011, IV0, 'bone')):
        i = int(t * (len(f) - 1))
        m.add(ring(rf[i] + .004 * U, w_ * U, 26, 6).aim(f[i], fr[i]).paint(col).use(mt), 'head')
# the crown: a band of gold with stones, and on it seven little cups with their two handles
az = np.linspace(-pi, pi, 72, endpoint=False)
elv = .62 + .05 * cos(az)
R = []
for dz, o in ((-.055, .050), (-.060, .085), (-.040, .100), (-.030, .086), (.030, .086), (.040, .100), (.060, .085), (.055, .050)):
    q = shape(az, elv + dz * 1.5); n_ = q - HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True); R.append(q + n_ * o * U)
g = rings(R); g.col[:, :3] = np.repeat([rgb(c) for c in (A0, A1, A3, A1, A1, A3, A1, A0)], 72, axis=0)
m.add(g.use('metal'), 'head')


def cup(o, d, s, bone, face):
    """A trophy: foot, stem, bowl with a rolled lip, two ear-shaped handles."""
    d = unit(d); face = unit(np.asarray(face, float) - d * (np.asarray(face, float) @ d)); x = np.cross(face, d)
    g = turned([(0, 0), (.42 * s, 0), (.44 * s, .10 * s), (.20 * s, .20 * s), (.11 * s, .42 * s), (.15 * s, .55 * s), (.40 * s, .80 * s), (.52 * s, 1.20 * s), (.56 * s, 1.62 * s), (.60 * s, 1.68 * s), (.50 * s, 1.68 * s), (.40 * s, 1.20 * s), (0, .95 * s)],
               [A0, A1, A3, A1, A0, A1, A1, A2, A2, A3, A3, A0, A0], 12)
    m.add(g.aim(o, d, face).use('metal'), bone)
    for q in (1, -1):
        P = np.array([o + (x * q * a + d * b) * s * U for a, b in ((.50, 1.46), (.92, 1.56), (1.06, 1.18), (.78, .84), (.34, .76))])
        m.add(rod(P, .078 * s * U, 6, 3).paint(A2).use('metal'), bone)


for i, a_ in enumerate((0, .80, -.80, 1.62, -1.62, 2.50, -2.50)):
    q = shape(np.array([a_]), np.array([.66 + .05 * cos(a_)]))[0]
    e = unit(q - HC)
    cup(q + e * .080 * U, unit(e * .55 + UP * 1.0), (.215, .175, .175, .165, .165, .175, .175)[i], 'head', A(sin(a_), -cos(a_), 0))
for a_ in (.40, -.40, 1.21, -1.21, 2.06, -2.06, pi):
    q = shape(np.array([a_]), np.array([.62 + .05 * cos(a_)]))[0]; e = unit(q - HC)
    m.add(ball((.044 * U, .044 * U, .030 * U), 14, 8).aim(q + e * .092 * U, e, UP).grad('#0c5f9c', '#c9f3ff', 'y').use('gem'), 'head')

# ---------------------------------------------------------------- trunk: navy leather, then lacquer over lacquer, all edged in white and gold
vee = lambda c: np.maximum(11 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 95, 119 - c.z, c.trunk + 1), .040, lambda c: ramp([(0, N0), (.5, N1), (1, N2)], .45 + .4 * cos(ang_(c) * 7)), None, mat='skin', relax=10, lift=lambda c: .022 * np.abs(cos(ang_(c) * 7)) ** .6 + .016 * np.abs(sin((c.z - 95) * pi / 7.5)) ** .6)       # quilted
lac = lambda z0, z1: (lambda c: ramp([(0, O0), (.42, O1), (.85, O2), (1, O3)], (c.z - z0) / (z1 - z0) + .10 * cos(ang_(c) * 2)))
rib = lambda c: c.z - 106.0 - .20 * vee(c)
m.shell(lambda c: lo(rib(c), 128 - c.z, c.trunk + 1.6), .105, lac(100, 126), W1, mat='bone', trim_r=.020, trim_mat='bone', relax=26)                    # lower plate
pec = lambda c: c.z - 115.2 - .16 * vee(c)
m.shell(lambda c: lo(pec(c) + 1.7, 136.5 - c.z, c.trunk + 1.8), .165, (N1, N2), A2, mat='skin', trim_r=.013, relax=22)                                      # leather between
m.shell(lambda c: lo(pec(c) - .3, 137 - c.z, c.trunk + 1.8, c.ax - 1.5 + 60 * (c.y > 0)), .215, lac(110, 136), W1, mat='bone', trim_r=.022, trim_mat='bone', relax=24, lift=lambda c: .050 * np.exp(-((c.ax - 9) / 6.5) ** 2 - ((c.z - 123) / 6) ** 2) * (c.y < 0))      # two breast pads
sew([(1.5, 111.8), (6, 112.8), (12, 114.4)], .185, mirror=True, col=A2)
sew([(3.2, 119.6), (3.4, 125), (3.4, 130)], .270, mirror=True)
sew([(4.4, 118.2), (9, 118.8), (14, 121.0)], .262, mirror=True)
sew([(2, 105.8), (7, 104.8), (13, 104.6)], .135, mirror=True)


def laurel(pts, n, L, off, bone=None, back=False, mirror=True, cols=((0, A1), (1, A3))):
    """An embossed branch: a stem and pairs of leaves that shrink towards the tip."""
    q = spline(np.array([(x, 0, z) for x, z in pts], float), 8)
    for sx in ((1, -1) if mirror else (1,)):
        h = [m.spot(sx * x + .01, z, back) for x, _, z in q]
        P, N, W = (np.array([x[i] for x in h]) for i in range(3))
        P = P + N * off * U
        g = _cord(P, N, .011 * U, .8, False, W, A2, 5); m._put(g, g.cordw)
        for k in range(n):
            i = int((k + .35) / n * (len(P) - 2)); t = unit(P[i + 1] - P[i]); s_ = np.cross(N[i], t)
            for sg in (1, -1):
                l = L * (1 - .45 * k / n) * U
                g = tone(petal(P[i] + N[i] * .006 * U, t * .85 + s_ * sg * .75, N[i], l, l * .42, 8, bud(6, .8, .45, .45), .020 * U, -.4, 6), list(cols))
                m._put(g.use('metal'), np.tile(W[i], (len(g.v), 1)))


laurel([(8.5, 118.6), (13.6, 121.6), (14.8, 126.0), (12.0, 129.8)], 6, .20, .275)
# the collar of the pads
a = np.linspace(0, 2 * pi, 64, endpoint=False)
nk = m.P['neck']
rows = []
for r0, z0 in ((.46, -.02), (.50, .10), (.57, .16), (.64, .12), (.66, -.02), (.72, -.14), (.60, -.20)):
    rows.append(np.stack([nk[0] + r0 * 1.16 * sin(a) * U, nk[1] + .03 * U - r0 * cos(a) * U, nk[2] + (z0 - .24 * np.maximum(cos(a), 0) ** 3) * U], 1))
g = rings(rows); g.col[:, :3] = np.repeat([rgb(c) for c in (N0, N1, N3, N2, N1, N1, N0)], 64, axis=0)
m.add(g.use('skin'), 'chest')
P = rows[2] + V(0, 0, .005); stitches(np.vstack([P, P[:1]]), np.tile(UP, (65, 1)), 'chest', col=A2, gap=.13)

# ---- three medals on ribbons, which swing
for i, (x, L, r, ca, cb, mt) in enumerate(((-.17, .66, .135, N2, W1, ('#8f96a8', '#dfe6f2', '#ffffff')), (.18, .60, .130, RD, W1, ('#7c4720', '#cf8345', '#ffd0a0')), (0, .80, .185, O2, N1, (A0, A2, A3)))):
    top = m.spot(x * 22, 129.5)
    o = top[0] + top[1] * (.285 + .03 * i) * U
    e = o + V(-x * .55, 0, -L)
    zc = 129.5 - L * U / m.S * 100
    sp_ = m.spot(e[0] / U * 22 + .01, zc)
    e[1] = min(e[1], sp_[0][1] - (.36 + .06 * i) * U) - .02 * U; o[1] = min(o[1], e[1] + .06 * U)
    C = m.chain(f'medal{i}x', [o, (o + e) / 2 + V(0, -.02, 0), e + V(0, 0, -r)], 'chest')
    m.soft.append(dict(bones=C, w=.34, z=.12, gain=1.1, amp=3.0, phase=i * 1.3, cycles=2, axis=(1, 0, 0), most=40))
    m.soft.append(dict(bones=C, w=.30, z=.12, gain=.2, amp=3.5, phase=i, cycles=1, axis=(0, 1, 0), most=30))
    for q in (1, -1):                                                    # the V of the ribbon
        P = np.array([o + V(q * .20, .05, .10), o + V(q * .13, .0, -.02), (o + e) / 2 + V(q * .055, -.03, 0), e + V(0, -.02, .05)])
        g = sweep(spline(P, 5), FRONT, .062 * U, .010 * U, 0, 10)
        g.paint(ca); g.tint(cb, smoothstep(np.abs(g.u), .42, .30))
        k = np.clip((o[2] - g.v[:, 2]) / (o[2] - e[2]), 0, 1)
        g.w = ('map', {'chest': 1 - smoothstep(k, 0, .15), C[0]: smoothstep(k, 0, .15) * (1 - smoothstep(k, .4, .6)), C[1]: smoothstep(k, .4, .6)}, 0); m.add(g.use('cloth'))
    c = e + V(0, -.03, -r * .85)
    m.add(turned([(0, -.02), (r, -.02), (r * 1.06, .0), (r * .98, .022), (r * .86, .026), (r * .82, .014), (0, .016)], [mt[0], mt[1], mt[2], mt[2], mt[1], mt[0], mt[1]], 34).aim(c, FRONT, UP).use('metal'), C[1])
    star_at(c + V(0, -.014, 0), FRONT, r * .62, C[1], UP, (mt[2], mt[1]))
    m.add(ring(.040 * U, .011 * U, 16, 6).aim(c + V(0, 0, r * 1.10), A(1, 0, 0)).paint(mt[1]).use('metal'), C[1])

# ---------------------------------------------------------------- shoulders: built like football pads, four layers each, half on the chest, half on the arm
def dome(r, col, c, e, W, trim=None, tr=.02, v1=1.32, mat='bone', flat_=.72, wide=1.14, seg=34, tmat='bone'):
    v = np.linspace(0, v1, 8)
    R = r * U
    pf = [(R * sin(x), R * flat_ * cos(x)) for x in v] + [((R - .07 * U) * sin(x), (R - .07 * U) * flat_ * cos(x)) for x in v[::-1]]
    g = lathe(pf, seg, 1, 180); g.col[:, :3] = ramp(col, np.clip(g.v[:, 2] / (R * flat_), 0, 1)); g.scale(1, wide, 1)
    g = g.aim(c, e, FRONT).use(mat); g.w = ('map', {k: np.full(len(g.v), x) for k, x in W.items()}, 0); m.add(g)
    t = np.linspace(0, 2 * pi, seg, endpoint=False)
    line = lambda vv, k=1.0: np.stack([R * k * sin(vv) * cos(t), R * k * sin(vv) * wide * sin(t), np.full(seg, R * k * flat_ * cos(vv))], 1)
    f = Geo(np.vstack([line(v1), line(v1 - .17, 1.0)]), [(0, 1, 2)]).aim(c, e, FRONT).v
    if trim:
        g = _cord(f[:seg], f[:seg] - c, tr * U, 1, True, None, trim, 6, tmat); g.w = ('map', {k: np.full(len(g.v), x) for k, x in W.items()}, 0); m.add(g)
    return f[seg:], c


for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    W = {'chest': .55, 'upper' + n: .45}
    e = unit(A(q * .62, .02, .80))
    c = S + V(q * .10, .02, -.02)
    dome(.86, [(0, N0), (.5, N1), (1, N2)], c - e * .10 * U, e, W, A2, .018, 1.36, 'skin', tmat='metal')
    f, _ = dome(.80, [(0, O0), (.35, O1), (.8, O2), (1, O3)], c, e, W, W1, .026)
    N_ = f - c; N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
    g_ = [f[i] + N_[i] * .004 for i in range(34)]
    d_ = np.vstack([g_, g_[:1]]); nn_ = np.vstack([N_, N_[:1]])
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(d_, axis=0), axis=1))])
    out = []
    for i in range(26):
        t = (i + .5) * L_[-1] / 26
        p = np.array([[np.interp(t + z * .032 * U, L_, d_[:, k]) for k in range(3)] for z in (-1, 0, 1)]); nx = unit(np.array([np.interp(t, L_, nn_[:, k]) for k in range(3)]))
        out.append(strip(p, nx, np.array([.5, 1, .5]) * .010 * U, W1, 'cloth', .008 * U))
    g = many(out); g.w = ('map', {k: np.full(len(g.v), x) for k, x in W.items()}, 0); m.add(g)
    dome(.56, [(0, W0), (.6, W1), (1, W1)], c + e * .315 * U, e, W, A2, .018, 1.20, tmat='metal')
    dome(.40, [(0, N0), (.6, N1), (1, N2)], c + e * .520 * U, e, W, A1, .014, 1.16, tmat='metal', seg=30)
    b = m.bone('cap' + n, c, c + e * .5 * U, 'chest')
    m._stance[b] = {}
    g0 = len(m.parts); star_at(c + e * .815 * U, e, .25, 'chest', FRONT)
    m.parts[-1].w = ('map', {k: np.full(len(m.parts[-1].v), x) for k, x in W.items()}, 0)
    # three plates down the arm, each under the one above
    for k, (t, W_, L, cols, tc) in enumerate(((.80, .60, .46, ((0, W0), (1, W1)), O1), (.62, .70, .50, ((0, N0), (1, N2)), A2), (.42, .80, .54, ((0, O0), (.5, O1), (1, O2)), W1))):
        s0 = S + (m.P['elbow'] * [q, 1, 1] - S) * t; ad = unit(m.P['elbow'] * [q, 1, 1] - S)
        nr = unit(unit(A(q, 0, .4)) - ad * (unit(A(q, 0, .4)) @ ad))
        a_ = np.linspace(-1.75, 1.75, 17); r_ = (.335 + .040 * k) * U; sd = np.cross(ad, nr)
        row = lambda z, o: np.array([s0 + ad * (z - .10 * abs(x) ** 1.6) * U + (nr * cos(x) + sd * sin(x)) * (r_ + o * U) for x in a_])
        R = [row(-.20, 0), row(-.18, .035), row(.02, .050), row(.17, .042), row(.20, .016), row(.17, -.012), row(-.1, -.012)]
        G = np.array(R).transpose(1, 0, 2); g = rings(list(G), True)
        cc = np.tile(ramp(cols, np.array([0, .3, .7, 1, .9, .1, 0])), (17, 1)); g.col[:len(cc), :3] = cc; g.col[len(cc):, :3] = rgb(cols[0][1])
        m.add(g.use('bone' if k != 1 else 'skin'), 'upper' + n)
        m.add(_cord(np.array(R[4]), nr, .015 * U, 1, False, None, tc, 6, 'bone' if k != 1 else 'metal'), 'upper' + n)

# ---------------------------------------------------------------- the champion's belt
m.belt(101.0, .40, .115, N1, None, thick=.050)
for dz in (-.155, .155):
    a = np.linspace(-pi, pi, 61)
    P = m.torso(a, 101.0 + dz * U / m.S * 100, .178 * U); N = np.stack([sin(a), -cos(a), 0 * a], 1)
    g = _cord(P[:-1], N[:-1], .014 * U, 1, True, None, A2); m.fit(g)
    out = []
    for i in range(1, 60, 2):
        out.append(strip(np.array([P[i - 1] * .5 + P[i] * .5, P[i], P[i] * .5 + P[(i + 1) % 61] * .5]) - UP * np.sign(dz) * .045 * U, N[i], .009 * U, W1, 'cloth', .006 * U))
    m.fit(many(out))
f0 = m.torso(np.zeros(1), 101.6, np.array([.245 * U]))[0]


def worked(o, n, r, sy, bone, big=True):
    """A belt plate: stepped oval of gold, a beaded rim, a navy field."""
    m.add(turned([(0, 0), (r, 0), (r * 1.03, .022), (r * .98, .045), (r * .90, .050), (r * .86, .036), (r * .72, .036), (r * .69, .056), (r * .64, .058), (r * .61, .040), (0, .042)], [A0, A1, A3, A3, A1, A0, A1, A3, A3, N0, N1], 48 if big else 30).scale(1, sy, 1).aim(o, n, UP).use('metal'), bone)
    k = 24 if big else 10
    x = unit(np.cross(UP, n))
    m.add(many([ball(.026 * U * (1 if big else .8), 6, 4).move(*(o + (x * cos(t) * .79 * r + UP * sin(t) * .79 * r * sy) * U + n * .042 * U)).paint(A3) for t in np.linspace(0, 2 * pi, k, endpoint=False)]).use('metal'), bone)


worked(f0, FRONT, .52, .74, 'hips')
for q in (1, -1):                                                        # wings of laurel on the plate
    for k in range(5):
        t = rad_ = math.radians(-58 + 32 * k)
        o = f0 + V(q * .235 * cos(t) * 1.08, -.050, .185 * sin(t))
        d = A(-q * sin(t), 0, cos(t)) * 1.0 + A(q * cos(t), 0, sin(t)) * .5
        m.add(tone(petal(o, d, FRONT, .125 * U, .058 * U, 5, bud(6, .8, .45, .45), .022 * U, -.35, 8), [(0, A1), (1, A3)]).use('metal'), 'hips')
star_at(f0 + V(0, -.055, .012), FRONT, .165, 'hips', UP, (W1, O1))
m.add(ball((.050 * U, .050 * U, .034 * U), 16, 9).aim(f0 + V(0, -.095, .012), FRONT, UP).grad('#0c5f9c', '#d9f8ff', 'y').use('gem'), 'hips')
cup(f0 + V(0, -.02, .335), UP, .13, 'hips', FRONT)
for aa in (.98, -.98, 1.75, -1.75):
    o = m.torso(np.array([aa]), 101.0, np.array([.172 * U]))[0]; r_ = A(sin(aa), -cos(aa), 0)
    b_ = 'hips'
    worked(o, r_, .205, 1.0, b_, False); star_at(o + r_ * .045 * U, r_, .10, b_)

# ---------------------------------------------------------------- hip pads, trousers, knees, shin guards
NB_ = 12
m.skirt(97.5, 1.45, .46, pleats=12, col=(N0, N2), inside=O1, trim=W1, line=False, off=.10, deep=.045, nb=NB_, seg=64, thick=.03)
for i in range(NB_):
    aa = 2 * pi * i / NB_; aa = aa if aa <= pi else aa - 2 * pi
    if abs(aa) > 2.7:
        continue
    fr_ = i % 2 == 0
    o = m.torso(np.array([aa]), 95.2, np.array([(.205 if fr_ else .240) * U]))[0]; r_ = A(sin(aa), -cos(aa), 0)
    L, W_ = ((1.30, .56) if fr_ else (.98, .60)) if abs(aa) > .2 else (1.42, .60)
    cols = [(0, W0), (.5, W1), (1, W1)] if fr_ else [(0, O0), (.4, O1), (1, O2)]
    g = petal(o, -UP + r_ * .34, r_, L * U, W_ * U, 6, bud(12, .16, .78, .74), .055 * U, -.24, 16, 0, .02 * U)
    m.add(tone(g, cols, cols[0][1], A2 if fr_ else W1, .11).use('bone'), f'sk{i}')
    f = petal(o + r_ * .050 * U - UP * .10 * U, -UP + r_ * .34, r_, L * .76 * U, W_ * .74 * U, 6, bud(9, .16, .78, .74), .004 * U, -.24, 16)
    G = f.v[:9 * 16].reshape(9, 16, 3)
    lp = np.vstack([G[:, 0], G[::-1, 8]]); stitches(lp, np.tile(r_, (len(lp), 1)), f'sk{i}', col=O1 if fr_ else W1, gap=.12)
    if fr_ and abs(aa) < 2.2:
        star_at(o + r_ * .325 * U - UP * .66 * U, unit(r_ + UP * .22), .115, f'sk{i}')
side = lambda c: np.abs(seen(c) - pi / 2)
m.shell(lambda c: lo((c.th - .02) * 40, (.10 - c.sh) * 37, c.leg + 4), .040, lambda c: ramp([(0, W0), (1, W1)], .55 + .45 * cos(seen(c) * 3)), None, mat='cloth', relax=6, lift=lambda c: .045 * sin(np.clip(c.th, 0, 1) * pi) ** .8 + .010 * sin(c.th * 32 + seen(c) * 2) * smoothstep(c.th, .7, .9))
m.shell(lambda c: lo((c.th - .05) * 40, (.06 - c.sh) * 37, c.leg + 3, (.42 - side(c)) * 9), .066, lambda c: ramp([(0, O1), (1, O2)], c.th), N1, mat='cloth', trim_r=.016, trim_mat='bone', relax=4, lift=lambda c: .045 * sin(np.clip(c.th, 0, 1) * pi) ** .8)
m.shell(lambda c: lo((c.sh - .12) * 37, (.98 - c.sh) * 37, c.leg), .045, (N1, N2), None, mat='cloth', relax=5)
m.shell(lambda c: lo((c.sh - .14) * 37, (.94 - c.sh) * 37, c.leg, (1.45 - np.abs(seen(c))) * 6), .100, lambda c: ramp([(0, O2), (.5, O1), (1, O0)], c.sh), W1, mat='bone', trim_r=.022, trim_mat='bone', relax=16)
m.shell(lambda c: lo((c.sh - .22) * 37, (.86 - c.sh) * 37, c.leg, (.72 - np.abs(seen(c))) * 6), .150, lambda c: ramp([(0, W1), (1, W0)], c.sh), A2, mat='bone', trim_r=.014, relax=10)
for t in (.36, .74):                                                     # straps round the calf
    m.shell(lambda c, t=t: lo((c.sh - t) * 37, (t + .085 - c.sh) * 37, c.leg, (np.abs(seen(c)) - 1.30) * 6), .085, (N0, N1), None, mat='skin', relax=2)
for q, n in SIDES:
    o = m.limb('shin' + n, np.array([.50]), np.array([0.]), np.array([.165 * U]))[0]
    star_at(o + FRONT * .02 * U, unit(FRONT + UP * .05), .135, 'shin' + n, UP, (O2, O1))
    o = m.limb('shin' + n, np.array([.02]), np.array([0.]), np.array([.05 * U]))[0]; e = unit(FRONT + UP * .10)
    for r, z, cols, tc, mt in ((.31, 0, [(0, N0), (1, N2)], A2, 'skin'), (.255, .065, [(0, O0), (.5, O1), (1, O2)], W1, 'bone')):
        v = np.linspace(0, 1.45, 9)
        g = lathe([(r * U * sin(x), r * .48 * U * cos(x)) for x in v], 30, 1, 180); g.col[:, :3] = ramp(cols, g.v[:, 2] / (r * .48 * U)); g.scale(1, 1.18, 1)
        m.add(g.aim(o + e * (z - .04) * U, e, UP).use(mt), 'shin' + n)
        t = np.linspace(0, 2 * pi, 30, endpoint=False)
        Pk = Geo(np.stack([r * cos(t), r * 1.18 * sin(t), 0 * t + .03], 1) * U, [(0, 1, 2)]).aim(o + e * (z - .04) * U, e, UP).v
        m.add(_cord(Pk, Pk - o, .018 * U, 1, True, None, tc, 6, 'metal' if tc == A2 else 'bone'), 'shin' + n)
    star_at(o + e * .165 * U, e, .13, 'shin' + n)

# ---------------------------------------------------------------- boots: real ones, with a tongue, laces, a cap, side bars, a sole and studs
an, to = m.P['ankle'], m.P['toe']
fw_ = unit((to - an) * [1, 1, 0]); sd_ = np.cross(UP, fw_); Lf = np.linalg.norm((to - an)[:2])
BG = lambda a_, b_, c_: an * [1, 1, 0] + fw_ * a_ * Lf + sd_ * b_ * U + UP * c_ * U
upp = fuse([tube([an + UP * .26 * U, an + UP * .02 * U, BG(.02, 0, .24)], [.215 * U, .210 * U, .215 * U], 28, 5),
            tube([BG(-.34, 0, .225), BG(.10, 0, .250), BG(.50, 0, .225), BG(.95, 0, .190), BG(1.28, .0, .172), BG(1.50, 0, .160)],
                 [(.165 * U, .15 * U), (.190 * U, .185 * U), (.200 * U, .165 * U), (.225 * U, .128 * U), (.195 * U, .104 * U), (.115 * U, .070 * U)], 28, 5)], .032 * U, 6, 1150)
upp.v[:, 2] = np.maximum(upp.v[:, 2], .115 * U)
upp.col[:, :3] = ramp([(0, W0), (.5, W1), (1, W1)], (upp.v[:, 2] / U - .1) / .4)
m.add(upp.use('skin'), bones=['shin.L', 'foot.L'], power=6, mirror=True)
a = np.linspace(0, 2 * pi, 40, endpoint=False)
ox = .57 + 1.02 * cos(a); wy = .228 * (1 - .20 * np.exp(-((ox - .35) / .25) ** 2)) * np.abs(sin(a)) ** .72 * np.sign(sin(a)) * np.where(ox < .1, .88, 1)
lay = lambda k, z: np.array([BG(.57 + (x - .57) * k, y * k, z + .035 * max(x - 1.05, 0)) for x, y in zip(ox, wy)])
g = _stitch([lay(.92, .058), lay(1.0, .070), lay(1.03, .100), lay(1.0, .104), lay(1.03, .112), lay(1.035, .165), lay(1.0, .190), lay(.93, .192)], True, 180)
g.col[:, :3] = rgb(O1); g.col[:40 * 4, :3] = rgb(N1)
m.add(g.use('skin'), 'foot.L', mirror=True)
for x, y in ((-.22, .10), (-.22, -.10), (.38, .11), (.38, -.11), (.92, .15), (.92, -.15), (1.32, .09), (1.32, -.09)):       # studs
    m.add(turned([(0, 0), (.030, .0), (.042, .062), (.046, .085)], [A1, A3, A2, A0], 10).move(*BG(x, y, .004)).use('metal'), 'foot.L', mirror=True)
tc = rings([np.array([BG(a_, rx * k * cos(x), cz + rz * k * np.maximum(sin(x), -.5)) for x in np.linspace(0, 2 * pi, 26, endpoint=False)])
            for a_, rx, rz, cz, k in ((.96, .225, .130, .192, .92), (.955, .225, .130, .192, 1.06), (1.04, .220, .124, .188, 1.08), (1.18, .206, .114, .180, 1.08), (1.33, .176, .098, .172, 1.08), (1.46, .128, .076, .164, 1.07), (1.545, .072, .046, .158, 1.0), (1.57, .012, .012, .155, 1.0))])
m.add(tc.grad(O0, O2).use('bone'), 'foot.L', mirror=True)                  # toe cap
top_ = lambda x: .245 + .175 * smoothstep(x, .95, .12) + .10 * smoothstep(x, .20, -.02)
tg = sweep(np.array([BG(x, 0, top_(x) + .025) for x in np.linspace(.92, .02, 10)]), unit(UP + fw_ * .5), .085 * U, .020 * U, -.3, 12)
m.add(tg.paint(N1).use('skin'), 'foot.L', mirror=True)
for i in range(5):                                                       # laces, crossed
    x = .82 - .165 * i
    for sg in (1, -1):
        P = np.array([BG(x + .05, sg * .115, top_(x + .05) - .020), BG(x, 0, top_(x) + .060), BG(x - .07, -sg * .115, top_(x - .07) - .010)])
        m.add(rod(P, .015 * U, 6, 3).paint(O1).use('cloth'), 'foot.L', mirror=True)
for i in range(3):                                                       # three bars on the outside
    x = .18 + .22 * i
    for sg in (1, -1):
        P = np.array([BG(x + .16 * t, sg * (.205 - .075 * t ** 2), .195 + .170 * t) for t in np.linspace(0, 1, 6)])
        g = sweep(P, sd_ * sg + UP * .4, .032 * U, .012 * U, 0, 8, 0, True, .6)
        m.add(g.paint(N1).use('skin'), 'foot.L', mirror=True)
m.shell(lambda c: lo((c.sh - .88) * 37, c.leg, (.985 - c.sh) * 37), .085, (O1, O2), W1, mat='skin', trim_r=.020, trim_mat='bone', relax=2)

# ---------------------------------------------------------------- hands
def hand_frame(q):
    g_, ax, pn = m.grip[q]
    w0 = m.P['wrist'] * [q, 1, 1]
    fd = unit(w0 - m.P['elbow'] * [q, 1, 1]); kd = unit(-pn - fd * (-pn @ fd))
    return w0, fd, kd, np.cross(fd, kd)


m.shell(lambda c: lo((c.up - .70) * 29, (.40 - c.fo) * 24, c.arm + 1), .035, (N0, N2), None, mat='cloth', relax=2, lift=lambda c: .012 * np.abs(sin(c.fo * 22)))
# the glove on the right: a great fist of stitched leather, thumb laid over it, white cuff, laces on the inside
w0, fd, kd, sd = hand_frame(-1)
GG = lambda a, b, c: w0 + (fd * a + kd * b + sd * c) * U
seg_ = lambda P, r: tube([GG(*p) for p in P], [tuple(np.array(x) * U) for x in r], 24, 5, up=kd)
gl = fuse([seg_([(-.02, 0, 0), (.30, .06, 0), (.62, .07, 0), (.90, .02, 0)], [(.30, .28), (.42, .38), (.50, .44), (.40, .36)]),
           ball((.46 * U, .40 * U, .34 * U), 24, 16).aim(GG(.78, -.20, 0), fd, kd),
           seg_([(.24, -.06, -.34), (.50, -.10, -.47), (.76, -.17, -.42), (.90, -.24, -.24)], [(.16, .16), (.185, .18), (.175, .17), (.12, .12)])], .040 * U, 7, 2000)
nz = gl.normals()
gl.col[:, :3] = ramp([(0, RD0), (.45, '#c43a10'), (.8, O1), (1, O2)], np.clip(.55 + .45 * (nz @ kd), 0, 1))
m.add(gl.use('skin'), 'hand.R')
from mathutils.bvhtree import BVHTree
GB = BVHTree.FromPolygons([tuple(v) for v in gl.v], gl.f)


def on_glove(p, d):
    """The surface of the glove, seen from outside along -d."""
    h, n, _, _ = GB.ray_cast(Vector(np.asarray(p) + unit(d) * 1.5 * U), Vector(-unit(d)))
    n = np.array(n); return np.array(h), n if n @ d > 0 else -n


def glove_line(pts, dirs, bone='hand.R', w=.013, col=W1, thread=True):
    S = [on_glove(GG(*p), fd * d[0] + kd * d[1] + sd * d[2]) for p, d in zip(pts, dirs)]
    P, N = np.array([s[0] for s in S]), np.array([s[1] for s in S])
    m.add(strip(P, N, w * U, col, 'cloth', .008 * U), bone)
    if thread:
        T = np.gradient(P, axis=0); X = np.cross(T, N); X /= np.linalg.norm(X, axis=1, keepdims=True)
        for s_ in (1, -1):
            stitches(P + X * s_ * .040 * U, N, bone, col=A2, gap=.085, L=.045, w=.007)


t = np.linspace(-1, 1, 15)
glove_line([(.62, 0, .52 * x) for x in t], [(.15, 1, .9 * x) for x in t])          # seams: over the knuckles, along the back
glove_line([(.12 + .46 * (x + 1) / 2, 0, .20) for x in t], [(0, 1, .20) for _ in t])
glove_line([(.12 + .46 * (x + 1) / 2, 0, -.20) for x in t], [(0, 1, -.20) for _ in t])
h_, n_ = on_glove(GG(.36, 0, 0), kd)
star_at(h_ + n_ * .012 * U, n_, .150, 'hand.R', fd)
cf = [(-.62, .300), (-.64, .345), (-.60, .372), (-.52, .352), (-.30, .340), (-.10, .350), (-.03, .372), (.02, .352), (.03, .300)]
a = np.linspace(0, 2 * pi, 34, endpoint=False)
g = rings([np.array([GG(z, r * .96 * cos(x), r * 1.04 * sin(x)) for x in a]) for z, r in cf])
g.col[:, :3] = np.repeat([rgb(c) for c in (A0, A2, A3, W0, W1, W1, A3, A2, A0)], 34, axis=0)
m.add(g.use('skin'), 'fore.R')
for i in range(5):                                                       # laces on the inner side
    z = -.52 + .105 * i
    for sg in (1, -1):
        P = np.array([GG(z, -.33, sg * .115), GG(z + .045, -.385, 0), GG(z + .09, -.33, -sg * .115)])
        m.add(rod(P, .017 * U, 6, 3).paint(O1).use('cloth'), 'fore.R')
b_ = GG(-.31, .35, 0)
m.add(cube((.42 * U, .035 * U, .30 * U), N1, 'skin', .4).aim(b_, fd, kd), 'fore.R'); star_at(b_ + kd * .022 * U, kd, .105, 'fore.R', fd)

# the mitt on the left: a round padded bowl of brown leather, a broad thumb, a laced web
w1, fd, kd, sd = hand_frame(1)
MM = lambda a, b, c: w1 + (fd * a + kd * b + sd * c) * U
mc, mn = MM(.60, -.10, 0), -kd                                            # its middle; the pocket looks where the palm looks
prof = [(0, -.24), (.30, -.235), (.52, -.17), (.655, -.03), (.690, .10), (.650, .195), (.560, .205), (.500, .150), (.440, .050), (.320, -.050), (.160, -.090), (0, -.098)]
colm = [L1, L1, L1, L2, L2, L2, L1, L1, L0, L0, L0, L0]
g = turned(prof, colm, 48)
ga = np.arctan2(g.v[:, 1], g.v[:, 0]); gr = np.hypot(g.v[:, 0], g.v[:, 1]) / U
g.v[:, :2] *= (1 + .055 * np.abs(cos(ga * 5)) ** .7 * smoothstep(gr, .4, .65))[:, None]      # the padded fingers
g.v[:, 2] += -.10 * U * smoothstep(gr, .3, .7) * np.exp(-((np.abs(ga) - pi) / .45) ** 2)
m.add(g.aim(mc, mn, -fd).use('skin'), 'hand.L')
MX = np.cross(unit(fd - mn * (fd @ mn)), mn); MY = unit(fd - mn * (fd @ mn))
MP = lambda r, t, z: mc + (MX * r * cos(t) + MY * r * sin(t) + mn * z) * U
for i in range(5):                                                       # grooves between the fingers, laced
    t = pi * (.12 + .19 * i)
    P = np.array([MP(r, t, z) for r, z in ((.34, -.265), (.50, -.215), (.66, -.06), (.735, .10), (.68, .215))])
    m.add(rod(P, .022 * U, 7, 4).paint(L0).use('skin'), 'hand.L')
t = np.linspace(0, 2 * pi, 57)
P = np.array([MP(.625, x, .222) for x in t]); stitches(P, np.tile(mn, (57, 1)), 'hand.L', col=IV1, gap=.10, L=.055, w=.010)
P = np.array([MP(.36, x, -.020) for x in t]); m.add(strip(P, unit(mn), .012 * U, L2, 'skin', .012 * U), 'hand.L')
for k in range(4):                                                       # the web between thumb and first finger
    z = .06 + .075 * k
    P = np.array([MP(.60 + .055 * k, x, .15 + .05 * k) for x in np.linspace(-.42, .30, 7)])
    m.add(rod(P[::2], .024 * U, 7, 4).paint(L2 if k % 2 else L1).use('skin'), 'hand.L')
P = np.array([MP(r, x, z) for r, x, z in ((.34, -1.0, -.20), (.62, -.82, -.05), (.82, -.66, .10), (.90, -.56, .26))])
m.add(tube(P, [(.17 * U, .15 * U), (.19 * U, .16 * U), (.17 * U, .14 * U), (.10 * U, .09 * U)], 16, 5, sharp=180).grad(L1, L2, tuple(mn)).use('skin'), 'hand.L')
cf = [(-.62, .275), (-.64, .315), (-.60, .345), (-.52, .325), (-.20, .310), (.02, .325), (.10, .350), (.14, .325), (.12, .26)]
a = np.linspace(0, 2 * pi, 32, endpoint=False)
g = rings([np.array([MM(z, r * cos(x), r * sin(x)) for x in a]) for z, r in cf]); g.col[:, :3] = np.repeat([rgb(c) for c in (A0, A2, A3, N0, N1, N1, A3, A2, A0)], 32, axis=0)
m.add(g.use('skin'), 'fore.L')
b_ = MM(-.25, .32, 0); m.add(cube((.42 * U, .035 * U, .30 * U), O1, 'skin', .4).aim(b_, fd, kd), 'fore.L'); star_at(b_ + kd * .022 * U, kd, .105, 'fore.L', fd)

# the ball in it: white leather with red stitches, in a crown of fire
BR = .345
BC = mc + mn * .30 * U
m.bone('ball', BC, BC + mn * .3 * U, 'hand.L')
m.bone('fx_blaze', BC, BC + UP * .3 * U, 'ball')
m.add(ball(BR * U, 26, 15).move(*BC).grad('#ffe7b8', '#ffffff').use('bone'), 'ball')


def seam_(n=52, a=.44):
    """The curve on a baseball."""
    t = np.linspace(0, 2 * pi, n, endpoint=False)
    p = np.stack([cos(t) + a * cos(3 * t), sin(t) - a * sin(3 * t), 2 * math.sqrt(a) * sin(2 * t)], 1)
    return p / np.linalg.norm(p, axis=1, keepdims=True)


sp = seam_(); sp2 = np.vstack([sp, sp[:1]])
m.add(strip(BC + sp2 * BR * U, sp2, .010 * U, RD, 'cloth', .006 * U), 'ball')
T = np.gradient(sp2, axis=0); X = np.cross(T, sp2); X /= np.linalg.norm(X, axis=1, keepdims=True)
m.add(many([strip(BC + BR * U * np.array([unit(sp2[i] + X[i] * z * .16 + T[i] * abs(z) * 2.0) for z in (-1, 0, 1)]), np.array([sp2[i]] * 3), .009 * U, RD, 'cloth', .008 * U) for i in range(0, 52, 2)]), 'ball')


def tongue(L, W, cols, sway=.12, seed=0, n=12, al=.92):
    """One flame along +Z: two crossed blades, clear at the edges."""
    c0, c1, c2 = cols
    t = np.linspace(0, 1, n)
    x = sway * L * sin(t * 4 + seed) * t
    w = W * sin(pi * np.clip(.14 + .78 * t, 0, 1)) * (1 - t) ** .5
    gs = []
    for turn in (0, 90):
        v, c = [], []
        for q in (-1, -.45, .45, 1):
            v.append(np.stack([x + w * q, 0 * t, t * L], 1))
            col = ramp([(0, c0), (.40, c1), (1, c2)], np.clip(t * .75 + abs(q) * .42, 0, 1))
            c.append(np.column_stack([col, np.clip((1 - t) * 1.7, 0, 1) * np.clip(t * 6 + .25, 0, 1) * (al if abs(q) < .9 else .06)]))
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
        gs.append(Geo(np.vstack(v), f, np.vstack(c), 'fx', 180).rot(0, 0, turn))
    return gs[0] + gs[1]


for i in range(13):
    a = 2 * pi * i / 13; k = i % 3
    d = unit(A(cos(a) * (.95, .60, .25)[k], sin(a) * (.95, .60, .25)[k], (.35, .9, 1.2)[k]))
    m.add(tongue((.62, .80, 1.0)[k] * U, (.115, .13, .15)[k] * U, FIRE, seed=i * 1.7, n=10).aim(BC + d * BR * .82 * U, unit(d + UP * 1.0), FRONT), 'fx_blaze')

# ---------------------------------------------------------------- the cape: navy outside, orange within, the best side of him
CL, CW, CF, FOL, CO_ = 5.35, 1.62, 1.18, 4, .40
z1_ = m.M(A(0, 0, 1.345))[2]
yb_ = m.torso(pi, 126)[1] + CO_ * U


def cpt(u, q, o=0.0):
    """Point of the cape: u -1..1 across, q 0..1 down, o metres outwards."""
    u, q, o = np.broadcast_arrays(*(np.asarray(v, float) for v in (u, q, o)))
    q = np.maximum(q, 0)
    w = (CW * .70 + CF * q ** .9) * U
    y = yb_ + (.10 * q ** .5 + .60 * q ** 1.4) * U - .62 * U * np.abs(u) ** 2.8 * (1 - .55 * np.minimum(q, 1)) + .075 * U * q ** .7 * cos(u * FOL * pi)
    return np.stack([u * w + .5 * o * u, y + o, z1_ - q * CL * U - .06 * U * np.abs(u) ** 2 * (1 - np.minimum(q, 1))], -1)


CH = {}
for nm, x in (('capeL', .8), ('capeM', 0), ('capeR', -.8)):
    CH[nm] = m.chain(nm, [cpt(x, v) for v in np.linspace(.04, 1, 5)], 'chest')
    m.soft.append(dict(bones=CH[nm], w=.34, gain=.85, amp=1.8, phase=x, most=42))


def cweights(uu, qq):
    f = np.clip((qq - .04) / .96, 0, 1) * 4
    L = {'capeL': np.clip(uu / .8, 0, 1), 'capeR': np.clip(-uu / .8, 0, 1)}; L['capeM'] = 1 - L['capeL'] - L['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm, C in CH.items():
        for i, b in enumerate(C):
            w[b] = (smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)) * (1 - (smoothstep(f, i + .5, i + 1.5) if i < 3 else 0)) * L[nm]
    t = sum(w.values())
    return {b: v / t for b, v in w.items()}


uu = np.linspace(-1, 1, 45); th = .020 * U
hem_ = lambda u: .97 + .03 * cos(u * pi * 2) - .06 * np.abs(u) ** 6
rows, cs, wu, wq = [], [], [], []
for q in np.linspace(0, 1, 17):
    rows.append(np.vstack([cpt(uu, q * hem_(uu), th), cpt(uu[::-1], q * hem_(uu), -th)]))
    k = .5 + .5 * cos(uu * FOL * pi)
    cs += [ramp([(0, N0), (.55, N1), (1, N2)], np.clip(.30 + .45 * k + .1 * q, 0, 1)), ramp([(0, O0), (.6, O1), (1, O2)], np.clip(.25 + .5 * (1 - k[::-1]) + .2 * q, 0, 1))]
    wu += [uu, uu[::-1]]; wq += [q * hem_(uu)] * 2
g = rings(rows, True); cs = np.vstack(cs); g.col[:len(cs), :3] = cs; g.col[len(cs):, :3] = rgb(N1)
wu, wq = np.concatenate(wu + [np.zeros(len(g.v) - len(cs))]), np.concatenate(wq + [np.linspace(0, 1, len(g.v) - len(cs))])
g.w = ('map', cweights(wu, wq), 0)
if (g.normals()[:45 * 2 * 17].reshape(17, 90, 3)[:, :45, 1]).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(g.use('cloth'))


def sheet(u, q, o, col, mat='cloth'):
    """An open patch on the cape: grids u, q (rows x columns), o above it."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float)); r, c = u.shape
    P = cpt(u, q, o).reshape(-1, 3)
    g = facing(Geo(P, [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)], mat=mat, sharp=180), A(0, 1, .2))
    if callable(col):
        g.col[:, :3] = col(u.ravel(), q.ravel())
    else:
        g.paint(col)
    g.w = ('map', cweights(u.ravel(), q.ravel()), 0)
    return m.add(g)


hw = lambda q: (CW * .70 + CF * np.maximum(q, 0) ** .9)                                    # half width of the cape in heads at q


def cline(x, y, w, col, o=.030, mat='cloth'):
    """A band on the cape along x (heads from the middle), y (heads down), half width w."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    T = np.stack([np.gradient(x), np.gradient(y)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    w = np.broadcast_to(np.asarray(w, float), len(x))
    X = np.stack([x - T[:, 1] * w * s for s in (-1, 0, 1)]); Y = np.stack([y + T[:, 0] * w * s for s in (-1, 0, 1)])
    return sheet(X / hw(Y / CL), Y / CL, o * U, col, mat)


def poly(quads, col, o, n=6, mat='cloth'):
    """Four-cornered patches on the cape, corners (x, y) in heads: top left, top right, bottom right, bottom left."""
    for a_, b_, c_, d_ in quads:
        s, t = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, n))
        f = lambda k: (a_[k] * (1 - s) + b_[k] * s) * (1 - t) + (d_[k] * (1 - s) + c_[k] * s) * t
        X, Y = f(0), f(1)
        sheet(X / hw(Y / CL), Y / CL, o * U, col, mat)


def one(grow, col, o):
    """The number, widened by grow all round (its flag points to his left, so that it reads right from behind)."""
    g_ = grow; s = -1                                                     # seen from behind, right is -x
    poly([((s * (-.13 - g_), .50 - g_), (s * (.15 + g_), .50 - g_), (s * (.15 + g_), 1.60), (s * (-.13 - g_), 1.60))], col, o, 9)
    poly([((s * (-.36 - g_), 1.58 - g_), (s * (.38 + g_), 1.58 - g_), (s * (.38 + g_), 1.80 + g_), (s * (-.36 - g_), 1.80 + g_))], col, o, 4)
    poly([((s * (-.12), .50 - g_), (s * (-.12), .82 + g_ * .6), (s * (-.42 - g_), 1.00 + g_ * .9), (s * (-.42 - g_), .72 - g_ * .5))], col, o, 5)


one(.10, A2, .034); one(.060, O1, .050); one(0, W1, .066)
t = np.linspace(.20, pi - .20, 27)                                        # the ring of the fused, broken into two halves, with rays
for s in (1, -1):
    for r, w, col, o in ((.93, .052, A2, .036), (.93, .020, A3, .050), (.80, .014, A1, .040)):
        cline(s * r * sin(t), 1.15 - r * cos(t), w * (.35 + .65 * sin(t) ** .5), col, o, 'metal')
    for a_ in (.62, 1.10, 1.57, 2.04, 2.52):
        k = np.linspace(0, 1, 4)
        cline(s * (1.01 + .19 * k) * sin(a_), 1.15 - (1.01 + .19 * k) * cos(a_), .050 * (1 - k) + .006, A2, .040, 'metal')
# rows of pennants, each row on its own cord
PCOL = ((O1, W1), (W1, O1), (A2, N1), (RD, W1), ('#2f8fd0', W1))
for j, (y0, n, L, W_) in enumerate(((2.52, 9, .56, .40), (3.20, 11, .60, .40), (3.92, 13, .62, .38), (4.50, 15, .46, .36))):
    H = hw(y0 / CL) * .965
    x = np.linspace(-H, H, 41); sag = lambda x_: .10 * (1 - (x_ / H) ** 2) + .012 * cos(x_ * 9)
    for i in range(n):
        xc = (i - (n - 1) / 2) * 2 * H / n; ca, cb = PCOL[(i + 2 * j) % 5]
        wd = min(W_, 2 * H / n * .92)
        T, S_ = np.meshgrid(np.linspace(0, 1, 6), np.array([-1, -.62, 0, .62, 1]), indexing='ij')
        X, Y = xc + S_ * wd / 2 * (1 - T ** 1.1) + .0001 * S_, y0 + sag(xc) + T * L
        sheet(X / hw(Y / CL), Y / CL, (.040 + .030 * T + .005 * (i % 2)) * U, ca)
        k = np.linspace(.10, .62, 4)                                     # a stripe, or a star of two bars, on it
        if i % 3 == 0:
            sheet((xc + np.outer(1 - k, np.array([-1, 0, 1])) * wd * .17) / hw((y0 + sag(xc) + k * L)[:, None] / CL), np.repeat(((y0 + sag(xc) + k * L) / CL)[:, None], 3, 1), (.060 + .030 * k)[:, None] * U, cb)
        else:
            for k0 in ((.10, .20), (.30, .38)):
                kk = np.array(k0)
                sheet((xc + np.outer(1 - kk ** 1.1, np.linspace(-1, 1, 4)) * wd * .5) / hw((y0 + sag(xc) + kk * L)[:, None] / CL), np.repeat(((y0 + sag(xc) + kk * L) / CL)[:, None], 4, 1), (.054 + .030 * kk)[:, None] * U, cb)
    cline(x, y0 + sag(x), .030, A2, .062, 'metal')
for y_, w, col in ((5.16 - .10, .052, A2), (5.16 - .22, .016, W1)):        # borders
    x = np.linspace(-1, 1, 49); yy = hem_(x) * CL - (5.16 - y_)
    cline(x * hw(yy / CL) * .995, yy, w, col, .036)
for s in (1, -1):
    q = np.linspace(.0, .985, 26); yy = q * CL * hem_(1.0)
    cline(s * hw(yy / CL) * .965, yy, .045, A2, .036); cline(s * hw(yy / CL) * .895, yy, .012, W1, .036)
P = cpt(uu, hem_(uu))
c = _cord(P, A(0, 1, .1), .024 * U, 1, False, None, A2); c.w = ('map', cweights(np.concatenate([np.repeat(uu, 6), uu[:1], uu[-1:]]), np.concatenate([np.repeat(hem_(uu), 6), hem_(uu[:1]), hem_(uu[-1:])])), 0); m.add(c)
# the roll of white fleece it hangs from, two great clasps
x = np.linspace(-1.0, 1.0, 33)
P = cpt(x, .005, .06 * U) + V(0, 0, .05)
g = tube(P, [(.155 * U * (1 - .25 * abs(k) ** 3), .135 * U * (1 - .25 * abs(k) ** 3)) for k in x], 14, 1, sharp=180)
g.v += (g.normals() * (.018 * U * sin(g.v[:, [0]] / U * 24) * cos(g.v[:, [2]] / U * 26)))
g.grad(W0, W1); m.add(g.use('cloth'), 'chest')
for s in (1, -1):
    p, n, _ = m.spot(s * 13.6, 129.5)
    o = p + n * .33 * U
    m.add(turned([(0, -.05), (.165, -.05), (.180, 0), (.160, .035), (.130, .040), (.120, .022), (0, .024)], [A0, A1, A3, A3, A1, N0, N1], 30).aim(o, n, UP).use('metal'), 'chest'); star_at(o + n * .030 * U, n, .095, 'chest')

# ---------------------------------------------------------------- fewer triangles where nobody sees them
m._dress()
for f_ in m._forms:
    f_._dress()


def lighten(g, k, floor=420):
    n = sum(len(q) - 2 for q in g.f)
    if n < floor or g.w is None:
        return
    v0, w0 = g.v.copy(), g.w
    g.decimate(int(n * k))
    if w0[0] == 'map':
        kd_ = KDTree(len(v0))
        for i, p in enumerate(v0):
            kd_.insert(p, i)
        kd_.balance()
        near = [kd_.find(p)[1] for p in g.v]
        g.w = ('map', {b: np.broadcast_to(np.asarray(v, float), len(v0))[near] for b, v in w0[1].items()}, 0)


_count = {}
for g in m.parts:
    n = sum(len(q) - 2 for q in g.f)
    cape_ = g.w and g.w[0] == 'map' and any('cape' in b or 'sk0' in b for b in g.w[1])
    if g.w and g.w[0] == 'map' and not cape_ and n > 260:
        lighten(g, .22 if n > 9000 else dict(skin=.32, bone=.50 if 'chest' in g.w[1] or 'spine' in g.w[1] else .36, metal=.29, cloth=.42).get(g.mat, 1), 260)
    _count[g.mat.split(':')[0]] = _count.get(g.mat.split(':')[0], 0) + sum(len(q) - 2 for q in g.f)
print('triangles', _count)
print(sorted(((sum(len(q) - 2 for q in g.f), g.mat[:6], list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])[:22])

for g in m.parts:
    if not np.isfinite(g.v).all() or not np.isfinite(g.col).all():
        raise SystemExit(f'not a number in a part of {g.mat} on {list(g.w[1])[:3]}: {len(g.v)} points, {np.isnan(g.v).any(1).sum()} bad, colours {np.isnan(g.col).any(1).sum()}')
for b, (h_, t_, _) in m.bones.items():
    if not np.isfinite([*h_, *t_]).all():
        raise SystemExit(f'not a number in the bone {b}')

# ---------------------------------------------------------------- light of the moves
HITP = A(0, -4.35, 1.05)


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def fsheet(v, f, col, al):
    v = np.asarray(v, float)
    c = np.array([rgb(x) for x in col]) if not isinstance(col, str) else np.tile(rgb(col), (len(v), 1))
    return Geo(v, f, np.column_stack([c, np.broadcast_to(np.asarray(al, float), len(v))]), 'fx', 180)


def fband(P, N, w, col, al):
    """An fx band along P, half width w, lying square to N."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); S = np.cross(T, np.broadcast_to(N, P.shape)); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    n = len(P); w = np.broadcast_to(w, n)[:, None]
    return fsheet(np.vstack([P - S * w, P + S * w]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col, np.tile(np.broadcast_to(al, n), 2))


# the ball of light in its four shapes
BR2 = .30
circ = lambda ax, a0=0, a1=2 * pi, n=25, h=0.0: (lambda x, y, t: math.sqrt(1 - h * h) * (np.outer(cos(t), x) + np.outer(sin(t), y)) + np.outer(0 * t + h, unit(ax)))(unit(np.cross(ax, A(.3, .5, .81))), np.cross(unit(ax), unit(np.cross(ax, A(.3, .5, .81)))), np.linspace(a0, a1, n))
AP = A(0, 0, 3.9)
KIND = []
for i, (c0, c1, line_, L, sc) in enumerate((('#fff8ea', '#9fdcff', '#2f6fd0', [circ(A(1, 0, 0), h=h) for h in (-.35, .35)] + [circ(A(0, 1, 0), h=h) for h in (-.4, .4)], (1, 1, 1)),
                                            ('#ffd9a8', '#c4622a', '#ffffff', [circ(A(0, 0, 1), h=h) for h in (-.72, .72)] + [circ(A(1, 0, 0), 0, pi, 13)], (.74, .74, 1.30)),
                                            ('#f4ffc0', '#a8e02a', '#ffffff', [seam_(41, .44)], (.82, .82, .82)),
                                            ('#ffe6a0', '#ff8a1e', '#7a2a08', [circ(A(1, 0, 0)), circ(A(0, 0, 1)), circ(A(0, 1, 0), h=.62), circ(A(0, 1, 0), h=-.62)], (1.12, 1.12, 1.12)))):
    b = fxb(f'fx_ball{i}', AP); KIND.append(b)
    g = ball(1.0, 18, 11); g.grad(c1, c0, 'z'); g.col[:, 3] = .97; g.use('fx')
    gs = [g] + [fband(l * 1.015, l, .045, line_, .98) for l in L]
    for g in gs:
        if g.v.shape[0] and g is not gs[0]:                              # lines lie on the ball, not across it
            n_ = len(g.v) // 2; P = L[gs.index(g) - 1]; T = np.gradient(P, axis=0); X = np.cross(T, P); X /= np.linalg.norm(X, axis=1, keepdims=True); g.v = np.vstack([P * 1.02 - X * .045, P * 1.02 + X * .045])
        g.v = g.v * np.array(sc) * BR2 + AP
        m.add(g, b)
    m.add(disc_ring(BR2 * 1.75, BR2 * .30, 40, '#ffffff', c1, .8, 0).aim(AP, A(0, 1, .25), UP), b)
    for j in range(7):
        a = 2 * pi * j / 7; d = A(cos(a), 0, sin(a))
        m.add(tongue(.34, .055, FIRE, seed=j, n=8, al=.8).aim(AP + d * BR2 * .95, unit(d + UP * .5), FRONT), b)
b = fxb('fx_flash', AP)
m.add(star(.95, 6, .13, '#ffffff', '#ffd86a').aim(AP + A(0, .2, 0), A(0, 1, .2), UP), b); m.add(star(.7, 4, .12, '#ffffff', AIR).aim(AP, A(0, .2, 1), FRONT), b)
# its fall: a comet's tail that hangs between the glove and the ground
TOP = A(0, -2.35, 3.30)
cd = unit(HITP - TOP); cl = np.linalg.norm(HITP - TOP)
b = fxb('fx_comet', TOP, cd, 1.0)
for turn, w, c0, c1, al in ((0, .34, '#fff0b8', '#ff8a1e', .85), (90, .34, '#fff0b8', '#ff8a1e', .85), (45, .17, '#ffffff', AIR, .9), (135, .17, '#ffffff', AIR, .9)):
    x = unit(np.cross(cd, UP)); y = np.cross(cd, x); s_ = x * cos(math.radians(turn)) + y * sin(math.radians(turn))
    t = np.linspace(0, 1, 12); wd = w * t ** .8 + .01
    P = TOP + np.outer(t * cl, cd)
    v = np.vstack([P + np.outer(wd * q, s_) for q in (-1, -.4, .4, 1)])
    m.add(fsheet(v, [(j * 12 + i, j * 12 + i + 1, (j + 1) * 12 + i + 1, (j + 1) * 12 + i) for j in range(3) for i in range(11)], np.repeat([c1, c0, c0, c1], 12), np.concatenate([t ** 1.2 * al * k for k in (0, 1, 1, 0)])), b)
# the golden star that breaks: ten thick pieces, a ring, a flash
STAR = []
so, sn = HITP + A(0, .15, .25), unit(A(0, 1, .55))
sx = unit(np.cross(UP, sn)); sy = np.cross(sn, sx)
for i in range(10):
    a0, a1 = pi / 2 + i * pi / 5, pi / 2 + (i + 1) * pi / 5
    r0, r1 = (1.25, .55) if i % 2 == 0 else (.55, 1.25)
    p = [so, so + (sx * cos(a0) + sy * sin(a0)) * r0, so + (sx * cos(a1) + sy * sin(a1)) * r1]
    c = np.mean(p, 0); d = unit(c - so); n = fxb(f'fx_star{i}', c, d); STAR.append((n, d))
    q = [c + (x - c) * .93 for x in p]
    v = [q[0] + sn * .20, q[1] + sn * .02, q[2] + sn * .02, q[0] - sn * .20, q[1] - sn * .02, q[2] - sn * .02]
    lt = ('#fff3b8', '#ffc83a') if i % 2 else ('#ffd95e', '#f2a01c')
    m.add(fsheet(v, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], ['#ffffff', lt[0], lt[1], '#ffffff', lt[0], lt[1]], .97), n)
b = fxb('fx_burst', HITP); m.add(star(2.1, 10, .10, '#ffffff', '#ffd86a').aim(so + sn * .3, sn, UP), b); m.add(star(1.5, 6, .10, '#ffffff', AIR).aim(so + sn * .1, UP, FRONT), b)
b = fxb('fx_ring', HITP); m.add(disc_ring(1.35, .22, 60, '#fff6d0', '#ffb030', .95, 0).aim(so, sn, UP), b)
b = fxb('fx_wave', (0, -4.35, .03)); m.add(disc_ring(1.5, .26, 60, '#fff2c0', '#ff9a28', .9, 0, .03).move(0, -4.35, 0), b); m.add(disc_ring(1.15, .07, 60, '#ffffff', AIR, .9, 0, .035).move(0, -4.35, 0), b)
SPK = []
for i in range(12):
    d = unit(A(cos(2.4 * i), .35 + .4 * sin(1.7 * i), .4 + .8 * ((i * 5) % 7) / 7)); n = fxb(f'fx_spark{i}', HITP); SPK.append((n, d))
    if i % 2:
        g = star(.17, 5, .45, '#ffffff', '#ffd04a'); g.col[:, 3] = .97; m.add(g.aim(HITP, sn, UP), n)
    else:
        m.add(tongue(.20, .045, FIRE, seed=i, n=7).move(*HITP), n)
# the stadium: three low arcs of stands, rows of lights, four beams that cross above
arc_ = lambda r, z, a0=-1.42, a1=1.42, n=37: np.array([A(r * sin(a), -r * cos(a), z) for a in np.linspace(a0, a1, n)])
TIER = []
for j, (r, z0, z1) in enumerate(((1.78, .0, .42), (2.12, .42, .84), (2.46, .84, 1.30))):
    b = fxb(f'fx_tier{j}', (0, 0, 0)); TIER.append(b); n = 37
    a_, b_, c_ = arc_(r, z0), arc_(r, z1), arc_(r + .34, z1)
    al = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / 4 + .05)
    m.add(fsheet(np.vstack([a_, b_]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], ['#2b63b8'] * n + ['#8fd8ff'] * n, np.concatenate([al * .16, al * .42])), b)
    m.add(fsheet(np.vstack([b_, c_]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], ['#8fd8ff'] * n + ['#2b63b8'] * n, np.concatenate([al * .34, al * .10])), b)
    m.add(fband(b_, A(0, 0, 1), .018, '#ffffff', al * .95), b)
    up_ = b_ - A(0, 0, .030); m.add(fsheet(np.vstack([up_, b_]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], '#d8f4ff', np.tile(al * .9, 2)), b)
    for k, z in enumerate(np.linspace(z0 + .11, z1 - .10, 2)):            # the crowd: small lights in two rows
        for i in range(22):
            a = -1.32 + 2.64 * (i + .5 * k) / 22; c = A(r * sin(a), -r * cos(a), z); x = A(cos(a), sin(a), 0); s_ = .030
            m.add(fsheet([c - x * s_, c - UP * s_, c + x * s_, c + UP * s_], [(0, 1, 2, 3)], ('#ffd86a', '#ffffff', '#ff9a3a', '#9fe4ff')[(i * 3 + k + j) % 4], .92), b)
BEAM = []
for i, (p, q) in enumerate(((A(-2.5, -1.3, 1.45), A(1.5, -.5, 5.2)), (A(2.5, -1.3, 1.45), A(-1.5, -.5, 5.2)), (A(-1.35, -2.4, 1.40), A(1.0, -.9, 5.0)), (A(1.35, -2.4, 1.40), A(-1.0, -.9, 5.0)))):
    b = fxb(f'fx_beam{i}', p, q - p); BEAM.append(b); d = unit(q - p)
    for s_ in (unit(np.cross(d, A(0, 1, 0))), unit(np.cross(d, A(1, 0, 0)))):
        t = np.linspace(0, 1, 7); w = .06 + .34 * t; P = p + np.outer(t, q - p)
        v = np.vstack([P + np.outer(w * k, s_) for k in (-1, 0, 1)])
        m.add(fsheet(v, [(j * 7 + i_, j * 7 + i_ + 1, (j + 1) * 7 + i_ + 1, (j + 1) * 7 + i_) for j in range(2) for i_ in range(6)], '#eafaff', np.concatenate([0 * t, .42 * (1 - t) ** 1.1, 0 * t])), b)
    m.add(disc_ring(.17, .10, 24, '#ffffff', '#ffe9a0', .95, .7).aim(p + d * .02, d), b); g = star(.36, 4, .16, '#ffffff', '#ffe9a0'); m.add(g.aim(p + d * .04, d), b)
fxb('fx_shock', (0, -1.9, 1.7)); m.add(star(1.0, 6, .14, '#ffffff', '#ffd86a').aim(A(0, -1.95, 1.8), FRONT, UP), 'fx_shock'); m.add(disc_ring(.95, .16, 48, '#ffffff', AIR, .95, 0).aim(A(0, -1.95, 1.8), FRONT, UP), 'fx_shock')
# floodlights of the entrance: cones from high above, and flags that fall through them
SPOT = []
for i, (x, y) in enumerate(((-1.15, .95), (1.15, .75), (-.95, -.55), (.35, -.35))):
    b = fxb(f'fx_spot{i}', (x, y, 0)); SPOT.append(b)
    t = np.linspace(0, 1, 9)
    for turn in (20, 80, 140):
        s_ = A(cos(math.radians(turn)), sin(math.radians(turn)), 0)
        P = np.array([A(x * (1 + .25 * k), y + .3 * k, 5.6 * k) for k in t]); w = .85 * (1 - t) + .10
        v = np.vstack([P + np.outer(w * q, s_) for q in (-1, 0, 1)])
        m.add(fsheet(v, [(j * 9 + i_, j * 9 + i_ + 1, (j + 1) * 9 + i_ + 1, (j + 1) * 9 + i_) for j in range(2) for i_ in range(8)], '#f2fbff', np.concatenate([0 * t, .05 + .32 * t, 0 * t])), b)
    m.add(disc_ring(.86, .55, 40, '#ffffff', '#cfefff', .55, .12, .025).move(x, y, 0), b)
FLAG = []
for i in range(14):
    p = A(-1.7 + 3.4 * ((i * .618) % 1), -1.35 + 2.5 * ((i * .382) % 1), 0); n = fxb(f'fx_flag{i}', p); FLAG.append((n, p))
    c = ('#ff8a1e', '#ffffff', '#ffd362', '#d8262e', '#2f8fd0')[i % 5]
    m.add(fsheet([(-.15, 0, .17), (.15, 0, .17), (0, .02, -.19), (0, -.03, .10)], [(0, 3, 2), (3, 1, 2), (0, 1, 3)], [c, c, '#ffffff', c], .97).move(*p), n)

# ---------------------------------------------------------------- posture
def fists(p, L, R, lp=(.8, .4, -.8), rp=(-.8, .4, -.8), Ld=(0, -1, .15), Rd=(0, -1, .15), Lk=(1, 0, .4), Rk=(-1, 0, .4)):
    """Wrists at L and R (heads); d = where the hand points, k = where its back looks. The palm of the mitt looks along -k."""
    for q, n, at, d, k, po in ((1, '.L', L, Ld, Lk, lp), (-1, '.R', R, Rd, Rk, rp)):
        w0, fd, kd, sd = hand_frame(q)
        d = unit(d); k = unit(np.asarray(k, float) - d * (np.asarray(k, float) @ d))
        W = Matrix([list(d), list(k), list(np.cross(d, k))]).transposed() @ Matrix([list(fd), list(kd), list(sd)])
        m.place(p, 'arm' + n, A(*at) * U, po, W.to_quaternion())
    return p


def broad(sink=.12, turn=-10, sway=0.0, breath=0.0, wide=1.0, y=0.0):
    """A boss's stand: feet far apart, weight on the right leg, chest out, shoulders tilted against the hips."""
    p = m.stand(-1, turn, 1.5 * wide, 0, .9, (0, y))
    p['hips'] = dict(rot=(1, 4 - 1.5 * sway, turn + 5), loc=((-.10 + .08 * sway) * U, (.02 + y) * U, -sink * U))
    p['spine'] = (-4 - breath, -3 + sway, -3); p['chest'] = (-3 - 1.5 * breath, -4 + sway, -5)
    p['neck'] = (6, 2, 4); p['head'] = (2, 2, 6)
    an_ = m.P['ankle'][2]
    m.place(p, 'leg.R', (-.62 * wide * U, (.10 + y) * U, an_), (-.35, -1, 0), -20 + turn * .5)
    m.place(p, 'leg.L', (.78 * wide * U, (-.32 + y) * U, an_), (.55, -1, 0), 30 + turn * .5)
    return p


SHO = m.P['shoulder'][2] / U
READY = fists(broad(), (1.88, -1.22, SHO - 1.02), (-1.62, -.80, SHO - 1.80), (.9, .5, -.7), (-1, .5, -.3), (.22, -.72, .62), (.32, -.86, -.32), (.12, .62, -.76), (-.62, -.12, .76))
m.stance(READY)
BREATH = fists(broad(.17, -10, 1.0, 1.0), (1.91, -1.24, SHO - .93), (-1.66, -.78, SHO - 1.76), (.9, .5, -.7), (-1, .5, -.3), (.22, -.70, .66), (.32, -.86, -.30), (.12, .64, -.72), (-.62, -.12, .76))
BREATH['head'] = (3, 0, -2)


def fire_(a, f):
    """The flames always stand upright on the ball and lick."""
    if max(a.P.get('ball', (0, 0, (1, 1, 1)))[2]) > .05:
        a.turn('fx_blaze', Euler((.05 * sin(f * .9), .06 * sin(f * .7 + 1), f * .21)).to_quaternion())
        k = 1 + .10 * sin(f * 1.1) + .06 * sin(f * 1.9)
        a._set('fx_blaze', None, None, (1 - .04 * sin(f * 1.1), k, 1))
    else:
        a._set('fx_blaze', None, None, HIDDEN)


w_ = 2 * pi / 90


def fire_idle(a, f):
    a.turn('fx_blaze', Euler((.05 * sin(w_ * 6 * f), .06 * sin(w_ * 5 * f + 1), w_ * 2 * f)).to_quaternion())
    a._set('fx_blaze', None, None, (1 - .04 * sin(w_ * 14 * f), 1 + .10 * sin(w_ * 14 * f) + .06 * sin(w_ * 25 * f), 1))


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 71), fire_idle, loop=True, step=3)

# ---- attack: the toss, four balls in one, the leap, the smash
ATT, HIT = 78, 38


def air(rise, y, turn, lean, lf, rf, L, R, head=(0, 0, 0), **k):
    """Off the ground: hips `rise` heads up, feet (x, y, z, toe) in heads."""
    p = m.fight(1, .1, 1.0, turn, lean, (0, y))
    p['hips'] = dict(rot=(lean * .6, 0, -turn), loc=(0, y * U, rise * U)); p['head'] = head
    an_ = m.P['ankle'][2]
    for n, (x, fy, z, toe) in (('.L', lf), ('.R', rf)):
        m.place(p, 'leg' + n, (x * U, (fy + y) * U, an_ + z * U), (x * .8, -1, .1), quat((toe, 0, -10 if n == '.R' else 10)))
    return fists(p, L, R, **k)


DIP = fists(m.fight(1, .42, 1.15, 12, 12, (0, .1)), (1.10, -1.55, SHO - 2.30), (-1.70, .10, SHO - 1.75), (1, .5, -.4), (-1, .6, -.3), (.05, -.95, .10), (-.1, -.9, -.3), (.1, .1, -1), (-.8, 0, .6))
TOSS = fists(m.fight(1, .06, 1.10, 6, -8, (0, .05)), (.72, -1.50, SHO + .95), (-1.75, .30, SHO - 1.45), (1, .1, -.5), (-1, .6, -.3), (-.05, -.30, .95), (-.1, -.8, -.5), (.1, .95, .25), (-.8, 0, .6))
TOSS['head'] = (-24, 0, 0)
COIL = fists(m.fight(1, .62, 1.20, 34, 14, (0, -.25)), (.95, -1.60, SHO - .55), (-1.75, .85, SHO - 1.55), (1, .3, -.4), (-1, .5, .2), (0, -.8, .6), (-.4, .2, -.9), (.6, .6, -.4), (-.7, .6, 0))
COIL['head'] = (-34, 0, 14)
LEAP = air(1.55, -2.0, 40, -10, (.40, -.75, 1.25, 25), (-.45, 1.00, .70, 62), (.75, -3.35, SHO + 1.30), (-1.15, -1.35, SHO + 3.25), (-16, 0, 16), lp=(1, .1, -.4), rp=(-1, .5, .4), Ld=(0, -.8, .5), Rd=(-.05, .30, .95), Lk=(.7, .3, .5), Rk=(-.5, .6, -.2))
TOPP = air(1.75, -2.5, 46, -14, (.40, -.80, 1.55, 25), (-.45, 1.10, .85, 66), (.85, -3.75, SHO + 1.35), (-1.05, -1.60, SHO + 3.50), (-8, 0, 18), lp=(1, .1, -.4), rp=(-1, .6, .4), Ld=(0, -.8, .4), Rd=(-.05, .45, .90), Lk=(.7, .3, .5), Rk=(-.5, .6, -.2))
SMASH = air(1.35, -3.05, -24, 26, (.45, .15, 1.10, 48), (-.45, .55, 1.25, 60), (1.45, -2.30, SHO + .30), (-.25, -4.70, SHO + 1.85), (4, 0, -8), lp=(1, .6, -.2), rp=(-1, .1, .5), Ld=(.5, .2, -.4), Rd=(.05, -.78, -.62), Lk=(.4, .6, .5), Rk=(-.1, -.60, .78))
DOWN = fists(m.fight(-1, .92, 1.25, 30, 26, (0, -3.35)), (1.75, -2.55, SHO - 1.30), (-.25, -5.10, SHO - 2.85), (1, .6, .2), (-1, .1, .3), (.6, .3, -.5), (.05, -.80, -.60), (.3, .3, .8), (-.1, -.55, .80))
DOWN['head'] = (-20, 0, -8)
PROUD = fists(m.fight(-1, .70, 1.22, 26, 14, (0, -3.25)), (1.70, -3.20, SHO - 1.05), (-.75, -4.90, SHO - 2.05), (1, .6, .1), (-1, .2, .2), (.4, -.5, -.3), (.05, -.95, -.20), (.5, .2, .8), (-.2, -.3, .9))
STEP = fists(m.fight(1, .20, .95, 6, 4, (0, -1.45)), (1.55, -2.70, SHO - .95), (-1.60, -2.20, SHO - 1.70), (.9, .5, -.6), (-1, .5, -.2), (.2, -.8, .4), (.2, -.9, -.2), (.1, .5, -.8), (-.6, -.1, .8))
STEP['_ik'] = dict(STEP['_ik'])
CONT = np.array(m._D(SMASH, 'hand.R') @ Vector(GG(1.18, .05, 0))) if False else None
w0, fd, kd, sd = hand_frame(-1)
CONT = np.array(m._D(SMASH, 'hand.R') @ Vector(w0 + fd * 1.28 * U))
REL, SWAP = 14, (17, 20, 23, 26)
START = np.array(m._D(TOSS, 'hand.L') @ Vector(BC))
APEX = A(-.15, -1.75, 5.15)


def flight(f):
    """Where the ball is between the toss and the strike."""
    if f <= 26:
        t = (f - REL) / (26 - REL); return START * (1 - t) + APEX * t + UP * .55 * sin(pi * t) * (1 - t)
    if f <= 34:
        t = (f - 26) / 8; return APEX * (1 - t * t) + CONT * t * t
    t = min(1, (f - 34) / (HIT - 34)); return CONT * (1 - t) + HITP * t


def hold_ball(a, f):
    if f < REL:
        pass
    elif f < SWAP[0]:
        a.put('ball', flight(f), Euler((-.5 * (f - REL), 0, 0)).to_quaternion(), 1)
    elif f < 66:
        a._set('ball', None, None, .001)
    else:
        a._set('ball', None, None, float(pchip([66, 71, 74, ATT], [.05, 1.15, 1, 1], float(f))))
    fire_(a, f)


K = m.blink({}, 60)
for i, b in enumerate(KIND):
    f0 = SWAP[i]; f1 = SWAP[i + 1] if i < 3 else HIT
    ks = [(f0, .75, tuple(flight(f0) - AP), (0, 0, 0))]
    for f in range(f0 + 1, f1 + 1):
        ks.append((f, 1.15 if f == f0 + 1 else 1.0, tuple(flight(f) - AP), (-22 * (f - f0), 14 * (f - f0) if i == 1 else 0, 0)))
    show(K, b, *ks)
for i, f0 in enumerate(SWAP):
    pass
ks = []
for f0 in SWAP:
    ks += [(f0 - 1, .15, tuple(flight(f0) - AP), (0, 0, 0)), (f0, 1.0, tuple(flight(f0) - AP), (0, 25, 0)), (f0 + 2, .10, tuple(flight(f0 + 1) - AP), (0, 50, 0))]
ks += [(33, .15, tuple(CONT - AP), (0, 0, 0)), (34, 1.5, tuple(CONT - AP), (0, 0, 0)), (37, .05, tuple(CONT - AP), (0, 40, 0))]
show(K, 'fx_flash', *ks)
cq = cd
show(K, 'fx_comet', (34, (.6, .10, .6), tuple(CONT - TOP)), (HIT, (1, 1, 1), tuple((CONT - TOP) * .5)), (HIT + 4, (.7, 1, .7), tuple((CONT - TOP) * .5)), (HIT + 9, (.04, 1, .04), tuple((CONT - TOP) * .5)))
for i, (n, d) in enumerate(STAR):
    show(K, n, (HIT - 1, .15, tuple(-d * .5), (0, 0, 0)), (HIT + 2, 1.10, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 10, .92, tuple(d * .55 + sn * .1), (30, 40 * (-1) ** i, 20 * i)), (HIT + 17, .70, tuple(d * 1.15 + sn * .15 - A(0, 0, .12)), (80, 110 * (-1) ** i, 40 * i)), (HIT + 23, .03, tuple(d * 1.5 - A(0, 0, .5)), (120, 170 * (-1) ** i, 50 * i)))
show(K, 'fx_burst', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 9, .04))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.25), (HIT + 11, 1.6), (HIT + 13, .02))
show(K, 'fx_wave', (HIT, .2), (HIT + 7, 1.2), (HIT + 13, 1.75), (HIT + 15, .02))
for i, (n, d) in enumerate(SPK):
    show(K, n, (HIT, .4), (HIT + 6, 1.5, tuple(d * 1.1), (0, 40 * i, 0)), (HIT + 14, 1.1, tuple(d * 1.7), (0, 90 * i, 0)), (HIT + 22, .04, tuple(d * 2.0 - A(0, 0, .3)), (0, 120 * i, 0)))
m.play('attack', ATT, {8: DIP, REL: TOSS, 17: TOSS, 23: COIL, 29: LEAP, 32: TOPP, 35: SMASH, HIT + 2: DOWN, HIT + 9: DOWN, HIT + 16: PROUD, 65: STEP}, K, hold_ball, step=1, hit=HIT)

# ---- defend: arms crossed behind the glove, the stadium lights up round him
DEF, GA, GB = 68, 13, 48


def crossed(sink, lean, y=0.0, back=0.0):
    p = broad(sink, 0, .8, 0, 1.05)
    p['hips']['loc'] = (0, (.10 + back) * U, -sink * U); p['spine'] = (lean, 0, 0); p['chest'] = (lean, 0, 4); p['neck'] = (4, 0, 0); p['head'] = (4, 0, -4)
    return fists(p, (-.10, -1.42 + back, SHO - 1.62), (.42, -1.86 + back, SHO - .86), (1, -.3, -.7), (-1, -.4, -.5), (-.92, -.30, .10), (.94, -.22, .26), (.10, .95, -.20), (.05, -.95, .30))


CROSS, PUSH = crossed(.30, 3), crossed(.42, -1, 0, .16)
OPENW = fists(broad(.10, 0, .5, 1.5), (2.35, -.85, SHO - .20), (-2.35, -.85, SHO - .20), (.8, .8, -.5), (-.8, .8, -.5), (.75, -.5, .3), (-.75, -.5, .3), (.2, .8, -.5), (-.3, .3, .8))
K = m.blink({}, 29, 58, shut=.35)
for j, b in enumerate(TIER):
    show(K, b, (GA - 5 + 3 * j, (1, .03, 1)), (GA + 3 * j, (1, 1.10, 1)), (GA + 3 + 3 * j, 1), (27, 1), (30, (1, 1.08, 1)), (34, 1), (GB + 2 * (2 - j), 1), (GB + 7 + 2 * (2 - j), (1, .03, 1)))
for i, b in enumerate(BEAM):
    f0 = GA - 1 + 3 * i
    sw = 7 * (-1) ** i
    show(K, b, (f0, (.2, .2, .2)), (f0 + 2, 1.05, (0, 0, 0), (0, 0, 0)), (28, 1.0, (0, 0, 0), (0, sw, 0)), (31, 1.12, (0, 0, 0), (0, sw, 0)), (GB, 1.0, (0, 0, 0), (0, -sw, 0)), (GB + 5 + i, (.05, 1, .05), (0, 0, 0), (0, -sw, 0)))
show(K, 'fx_shock', (26, .25), (29, 1.1), (34, 1.4), (37, .03))
for i, (n, d) in enumerate(SPK):
    o = A(0, -1.95, 1.8) - HITP; d2 = d * A(1, -.7, 1)
    show(K, n, (27, .4, tuple(o)), (33, 1.3, tuple(o + d2 * .9), (0, 60 * i, 0)), (43, .04, tuple(o + d2 * 1.5), (0, 120 * i, 0)))
m.play('defend', DEF, {6: OPENW, GA: CROSS, 26: CROSS, 29: PUSH, 36: CROSS, GB: CROSS, DEF: READY}, K, fire_, guard=(GA, GB))

# ---- summon: the floodlights go on one by one, flags fall, two steps out of the light, the mitt goes up
SUM = 68


def walk(y, lf, rf, lz, rz, nod, L, R, sway):
    p = m.stand(1 if sway > 0 else -1, 0, 1.2, 0, .9, (0, y))
    p['hips'] = dict(rot=(4, -3 * sway, 9 * sway), loc=(.07 * sway * U, y * U, -.13 * U)); p['spine'] = (1, 2 * sway, -6 * sway); p['chest'] = (0, 3 * sway, -9 * sway)
    p['neck'] = (nod * .4, 0, 3 * sway); p['head'] = (nod * .6, 0, 3 * sway)
    an_ = m.P['ankle'][2]
    m.place(p, 'leg.L', (.50 * U, lf * U, an_ + lz * U), (.35, -1, 0), quat((lz * 60, 0, 14)))
    m.place(p, 'leg.R', (-.50 * U, rf * U, an_ + rz * U), (-.35, -1, 0), quat((rz * 60, 0, -14)))
    return fists(p, L, R, (.9, .6, -.5), (-.9, .6, -.5), (.1, -.5, -.7), (-.1, -.5, -.7), (.8, .3, -.2), (-.8, -.2, .3))


arm_ = lambda y, s: ((1.75, y - .55 - .35 * s, SHO - 2.35), (-1.75, y - .55 + .35 * s, SHO - 2.30))
W0_ = walk(2.0, 1.75, 2.30, 0, 0, 34, *arm_(2.0, 0), .3)
W1_ = walk(1.65, 1.75, 1.45, 0, .42, 16, *arm_(1.65, .6), 1)
W2_ = walk(1.05, 1.75, .30, 0, 0, 4, *arm_(1.05, 1), 0)
W3_ = walk(.65, .55, .30, .42, 0, 0, *arm_(.65, -.2), -1)
W4_ = walk(.10, -.35, .30, 0, 0, -2, *arm_(.10, -1), 0)
LIFT = fists(broad(.06, -8, .3, 2.0), (1.15, -1.05, SHO + 1.75), (-1.75, -.60, SHO - 1.75), (1, .2, -.2), (-1, .5, -.3), (.06, -.25, .97), (.30, -.88, -.30), (.15, .97, -.10), (-.62, -.12, .76))
LIFT['head'] = (-12, 0, 8); LIFT['neck'] = (-4, 0, 4)
K = {}
for f_, v in ((0, .05), (22, .05), (27, 1.25), (34, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for i, b in enumerate(SPOT):
    f0 = 1 + 6 * i
    show(K, b, (f0, (.6, 1, .6)), (f0 + 1, (1.08, 1, 1.08)), (f0 + 2, (.5, 1, .5)), (f0 + 4, 1), (44, 1), (54 + i, (.04, 1, .04)))
for i, (n, p) in enumerate(FLAG):
    f0 = 8 + (i * 5) % 18; t = 30 + i % 6
    pts = [(f0 + t * q, .6 + .5 * (q > .1), (.20 * sin(6 * q + i), .16 * cos(5 * q + i), 4.7 - 4.55 * q), (60 * sin(7 * q + i), 50 * cos(6 * q + 2 * i), 260 * q * (-1) ** i)) for q in np.linspace(0, 1, 6)]
    pts = [(int(round(a)), b_, c, d) for a, b_, c, d in pts]
    show(K, n, *pts, (pts[-1][0] + 4, .04, (pts[-1][2][0], pts[-1][2][1], .10), pts[-1][3]))
show(K, 'fx_flash', (42, .1, tuple(np.array(m._D(LIFT, 'hand.L') @ Vector(BC)) - AP)), (45, 1.35, tuple(np.array(m._D(LIFT, 'hand.L') @ Vector(BC)) - AP)), (51, .03, tuple(np.array(m._D(LIFT, 'hand.L') @ Vector(BC)) - AP), (0, 40, 0)))


def ignite(a, f):
    """The ball catches fire only when the mitt goes up."""
    fire_(a, f)
    if f < 43:
        a._set('fx_blaze', None, None, HIDDEN)
    elif f < 48:
        a._set('fx_blaze', None, None, .2 + .3 * (f - 42))


m.play('summon', SUM, {0: W0_, 6: W0_, 12: W1_, 19: W2_, 26: W3_, 33: W4_, 38: broad(.16, -6, .6, 0) and fists(broad(.16, -6, .6, 0), (1.7, -.9, SHO - 1.9), (-1.7, -.7, SHO - 1.95), (.9, .6, -.5), (-.9, .6, -.5), (.1, -.6, -.6), (.2, -.8, -.4), (.6, .4, -.5), (-.7, -.2, .5)), 44: LIFT, 55: LIFT, SUM: READY}, K, ignite, step=1)

if __name__ == '__main__':
    m.finish(soft=1, card=dict(clip='idle', frame=0, yaw=-14, pitch=-4, zoom=1.12), ao_tint='#2a1a3a', ao=0 if '--draft' in sys.argv else .5)

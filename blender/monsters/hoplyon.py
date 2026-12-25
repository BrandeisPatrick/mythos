"""Hoplyon, Shield of the Temple: the wall of the temple. A broad, low guardian of honey marble behind a bronze tower shield as tall as his shoulder, painted like an old vase; a closed helm with a
full mane that is all the cloak he has, sculpted in one piece; a lion's skin knotted at the hips; a short broad blade.
The shield is a bone of its own that is laid by hand in every frame (see SHIELD); his left hand is brought to its grip afterwards.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
import myth as Y
from myth import *
from human import _helm_shape
from forge import _stitch

m = Statue('hoplyon', 'Hoplyon, Shield of the Temple', tris=26000, H=1.90, build=dict(mix=1.0, wide=1.34, legs=.88, jaw=.4, heads=6.5, arm=1.02), attribute='LIGHT', type='Warrior',
          role='small', accent='#ffe08a',
          lore='The temple gave him a shield and asked whether he wanted a spear as well. He looked at the door, which was exactly as wide as the shield, and said that it would not be needed.',
          level=4, atk=1700, defense=1700, range='melee', reach=2.9)
U, P = m.U, m.P
HC = m.HC
m.bone('walk', (0, 0, 0), (0, 0, .3), 'root')                             # carries him; shield and light hang on the root and stay
m.bones['hips'] = (*m.bones['hips'][:2], 'walk')
D0, D1, D2 = '#36200f', '#5f3c1f', '#8c5a2e'                             # dark bronze
G0, G1, G2 = '#9a5a22', '#dd9a48', '#ffd69a'                             # bright bronze: rims and relief
L0, L1 = '#2c1a12', '#523222'                                            # leather
H0, H1, H2 = '#9c7444', '#cfa468', '#f0d6a4'                             # honey: mane and skin
M0, M1 = '#d9a75e', '#f7dda6'                                            # honey marble
GL, GL1 = '#ffa02a', '#ffe6a8'
IVORY = '#f3e6cc'
V = lambda x, y, z: A(x, y, z) * U
deg_ = math.radians


def sq_(v, p):
    return np.sign(v) * np.abs(v) ** p


def pod(r, e=.55, seg=28, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq_(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq_(cos(a), e), r[1] * c * sq_(sin(a), e), np.full(seg, r[2] * sq_(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def turn_(prof, seg=32, res=2):
    return lathe([(r * U, z * U) for r, z in prof], seg, res, 180)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=6, section=None, sharp=180):
    return _ring(R, r, min(seg, 36), min(sides, 6), section, sharp)


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        Q, c_ = m.limb(limb + q_, np.full(n, t), a, off * U), m.limb(limb + q_, np.full(n, t), a, 0)
        mid = np.median(c_, 0)
        d_ = np.linalg.norm(Q - mid, axis=1)                             # a ray may meet the other leg: keep the ring on its own
        Q = mid + (Q - mid) * np.minimum(1, 1.15 * np.median(d_) / d_)[:, None]
        for _ in range(3):
            Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, flat_, True, None, col, 8, mat), limb + q_)




def strip(Q, N, w, col, mat='metal', bone=None, W=None, t=.018, sides=8, cup=0.0):
    """An open band along points Q on a surface with normals N; w = half width in heads."""
    n = len(Q); k = np.linspace(0, 1, n)
    hw = np.broadcast_to(np.asarray(w, float), n) * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .10, .05, 1))
    g = sweep(Q, N, hw, t * U, cup, sides)
    if isinstance(col, (tuple, list)):
        g.col[:, :3] = ramp([(i / (len(col) - 1), c) for i, c in enumerate(col)], g.t)
    else:
        g.paint(col)
    g.sharp = 181
    if bone:
        return m.add(g.use(mat), bone)
    return m._put(g.use(mat), np.vstack([np.repeat(W, sides, 0), W[:1], W[-1:]]))


ZW = lambda z: m.M(A(0, 0, z / 100))[2]
SHO = {q: P['shoulder'] * [q, 1, 1] for q in (1, -1)}


def stone_(t):
    Y.marble(t, .05, 1.75, 41, 1.1)
    Y.cracks(t, .42, 43, .017, .55)


def breast(t):
    Y.bronze(t, ZW(94), ZW(136))
    turn, v, r = Y.about(t, (0, P['chest'][1], ZW(94)), (0, P['chest'][1], ZW(134)), (0, -1, 0))
    g_ = 2 * pi * .235
    Y.frieze(t, 0, v, ZW(104) - ZW(94), .085, 'key', (turn, g_))
    for z in (97.5, 113.2):
        Y.gold(t, t.soft(.0065 - np.abs(t.wz - ZW(z))), .006)
    x, z = np.abs(t.wx), t.wz - ZW(121)
    fr = Y.sst(-t.n[:, 1], .0, .3)
    d = t._way(x, z, np.array([(.0, -.075), (.07, -.085), (.15, -.045), (.185, .03)]), False, 6)[0]      # the edge of the breast muscles, chased into the bronze
    t.shade(.6, t.soft(.010 - d, .010) * fr, D0).raise_(-.010, t.soft(.010 - d, .012) * fr)
    Y.gold(t, t.soft(.005 - np.abs(d - .020)) * fr, .005)


# ---------------------------------------------------------------- body: dark leather, over it plates of bronze that lie one on the other
m.hands(left=62, right=232, spread=.1)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
front = lambda c: smoothstep(-c.y, -4, 6)
Y.swell(m, .45)
m.shell(lambda c: lo(hi(c.headless, c.neck), 143 - c.z), .004, M1, None, mat='bone', relax=0, brush=stone_, keep=1.1)
top_ = lambda c: 134.4 - c.z - .09 * np.maximum(c.ax - 8, 0) ** 1.35
m.shell(lambda c: lo(c.z - 94.5, top_(c), c.trunk + .5), .110, D2, G1, mat='metal', trim_r=.020, relax=14, brush=breast)



# ---- helm: dark bronze, closed, two warm slits; a broad nose guard like the bridge of a lion's nose
HS = _helm_shape(m, keel=.100, muzzle=.120, wide=1.0, brow=.045, top=.525, jaw=.27)
F = Form(m, HS, 88, 50)
sl = lambda c: 150.3 + .34 * c.ax
hw = lambda c: 1.40 * smoothstep(c.aa, 1.10, .74)
F.shell(lambda c: hw(c) + 1.2 - np.abs(c.z - sl(c)), .018, ('#1d0f08', '#1d0f08'), None, mat='bone', relax=1)
F.shell(lambda c: lo(c.z - sl(c) - hw(c), c.z - 140.8), .066, lambda c: ramp([(0, D1), (.5, D2), (1, D2)], (c.z - 149) / 14), G1, mat='metal', trim_r=.014, relax=3)
F.shell(lambda c: lo(sl(c) - hw(c) - c.z, c.z - 139.8 + .10 * c.ax, c.ax - .22 * np.maximum(146.5 - c.z, 0) * 0 - .35 * smoothstep(c.z, 147, 144)), .070, lambda c: ramp([(0, D0), (1, D2)], (c.z - 140) / 11), G1, mat='metal', trim_r=.012, relax=3)
F.shell(lambda c: lo(.62 + .55 * smoothstep(c.z, 151, 155) + .25 * smoothstep(c.z, 151, 147) - 1.25 * smoothstep(c.z, 149.0, 145.2) - c.ax, hi(c.z - 144.8, (c.aa - 2.4) * 9)), .100, lambda c: ramp([(0, G0), (.5, G1), (1, G1)], (c.z - 145) / 14), G2, mat='metal', trim_r=.010, relax=3, hides=False, sink=.06)


def on_helm(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        o_ = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            o_[i] = h[0] + h[1] * lift * U
        return o_
    return f


for q, n in ((1, '.L'), (-1, '.R')):
    ez, ex = m.H - U + (151.75 - 142) / 22.16 * U, q * .200 * U
    c = on_helm(.03)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    e1, e2 = cos(t) * .150, np.where(sin(t) > 0, .55, 1.0) * sin(t) * .044
    g = flat(np.stack([ex + q * e1 * U, ez + (e2 + .34 * e1) * U], 1), .008 * U, .006 * U, 5)
    k = np.hypot((g.v[:, 0] - ex) / (.150 * U), (g.v[:, 2] - ez - .34 * q * (g.v[:, 0] - ex)) / (.040 * U))
    g.col[:, :3] = mix('#ffc45a', '#ff8a12', smoothstep(k, .1, .9))
    gx, gz = np.meshgrid(np.linspace(-.15, .15, 5), np.linspace(-.05, .05, 4)); gx, gz = gx.ravel(), gz.ravel()      # one smooth lens over the slit
    sp = on_helm(0.0)(ex + gx * U, ez + gz * U)[:, 1]; B_ = lambda x, z: np.stack([1 + 0 * x, x, z, x * x], -1); co = np.linalg.lstsq(B_(gx, gz), sp, rcond=None)[0]
    lens_ = lambda x, z: np.stack([np.asarray(x, float), B_((np.asarray(x, float) - ex) / U, (np.asarray(z, float) - ez) / U) @ co - .100 * U, np.asarray(z, float)], -1)
    m.add(onto(g, lens_, 0).use('glow:' + GL), 'eye' + n)
    Q = [F.spot(q * (1.15 + 6.2 * k_), 152.3 + 3.1 * k_ ** .9 - .5 * k_ ** 3) for k_ in np.linspace(0, 1, 11)]; Q = [a for a in Q if a is not None]      # a heavy brow, low towards the nose
    strip(np.array([a[0] + a[1] * .100 * U for a in Q]), np.array([a[1] for a in Q]), .042, (G1, G0), 'metal', 'head', t=.050, sides=10)

# ---------------------------------------------------------------- the mane: five chains of bones, five layers of locks
AZ = [pi, 2.30, -2.30, 1.30, -1.30]
ZB = {0: (-.70, -1.55, -2.45, -3.45), 1: (-.70, -1.50, -2.30, -3.10), 2: (-.70, -1.50, -2.30, -3.10), 3: (-.70, -1.15, -1.70, -2.25), 4: (-.70, -1.15, -1.70, -2.25)}


def drape(a, z, lift=0.0):
    """Where the hair lies at azimuth a (0 = face, + = his left) and z heads under the middle of the head."""
    zz = [-3.6, -2.6, -1.75, -1.15, -.80, -.40, 0, .3]
    rx = np.interp(z, zz, [1.02, 1.18, 1.36, 1.26, .92, .66, .60, .50])
    rb = np.interp(z, zz, [.92, .98, .96, .88, .76, .66, .60, .50])
    rf = np.interp(z, zz, [.80, .86, .88, .78, .62, .50, .44, .34])
    ry = np.where(cos(a) > 0, rf, rb)
    r = 1 / np.sqrt((sin(a) / rx) ** 2 + (cos(a) / ry) ** 2) + lift
    return HC + np.stack([r * sin(a), -r * cos(a) + .04, z + 0 * a], -1) * U


C_ = []
for k, a in enumerate(AZ):
    C_.append(m.chain(f'mane{k}', [drape(np.array(a), np.array(z)) for z in ZB[k]], 'chest'))
    m.soft.append(dict(bones=C_[k], w=.40, gain=.8, amp=1.8, phase=k * 1.1, most=24))


def mane_w(v):
    """Weights of points of the mane: head above, chains below, each azimuth between two chains."""
    q = (v - HC) / U
    a = np.arctan2(q[:, 0], -q[:, 1]); d = np.abs((a[:, None] - np.array(AZ) + pi) % (2 * pi) - pi)
    h = np.clip(1 - d / 1.0, 0, 1) + 1e-4; h /= h.sum(1, keepdims=True)
    top = 1 - smoothstep(-q[:, 2], .20, .95)
    w = {'head': top}
    for k in range(5):
        zb = np.array(ZB[k]); f = np.interp(-q[:, 2], -zb, np.arange(4.0))
        for i in range(3):
            lo_ = 1 if i == 0 else smoothstep(f, i - .35, i + .35)
            hi_ = smoothstep(f, i + .65, i + 1.35) if i < 2 else 0
            w[C_[k][i]] = (1 - top) * h[:, k] * lo_ * (1 - hi_)
    s = sum(w.values())
    return {b: x / s for b, x in w.items()}


rnd = np.random.default_rng(4)


def low(a):
    """How far down the hair reaches at azimuth a: to the breast in front, to the small of the back behind."""
    return np.interp(abs(a), [.6, 1.0, 1.5, 2.1, 2.6, pi], [-1.35, -1.60, -2.05, -2.70, -3.20, -3.50])


MS = Stone()
MS.egg(HC + A(0, .10, .02) * U, A(.47, .43, .53) * U, k=.05, tag='cap')
LKS = []


def add_lock(Q, N, W, th):
    """One heavy lock of the mane along the points Q, flat on the side that looks along N."""
    i = np.linspace(0, len(Q) - 1, 5); j = np.arange(len(Q))
    Q = np.stack([np.interp(i, j, np.asarray(Q)[:, c]) for c in range(3)], 1); N = np.asarray(N)[len(N) // 2]
    n_ = f'lock{len(LKS)}'; LKS.append(n_)
    MS.limb(Q, W * U * np.array([.40, .54, .52, .36, .02]), k=.006, tag=n_, squash=(unit(N), .72), res=4)


# (first elevation, number, lift, how far down, width)
for lay, (el, n, lift, far, W) in enumerate(((-12, 13, .00, 1.0, .40), (18, 11, .10, .80, .42), (44, 9, .19, .56, .42), (68, 6, .24, .34, .42))):
    a0 = (1.35, 1.45, 1.60, 1.75)[lay]
    for i in range(n):
        a = a0 + (2 * pi - 2 * a0) * (i + .5 * (lay % 2)) / (n - 1 + .5 * (lay % 2)); a = (a + pi) % (2 * pi) - pi
        e = deg_(el)
        p0 = A(.43 * sin(a) * cos(e), -.43 * cos(a) * cos(e) + .02, .47 * sin(e))
        z1 = low(a) * far + .12 * (-1) ** i
        k = np.linspace(0, 1, 13)
        ph = i * 2.4 + lay
        z = p0[2] + (z1 - p0[2]) * k ** 1.15
        D = (drape(a + .07 * sin(5.5 * k + ph) * smoothstep(k, .15, .8), z, lift + .05 * sin(4.5 * k + ph + 1) + .10 * smoothstep(k, .80, 1.0)) - HC) / U
        up = np.outer(1 - smoothstep(k, .0, .42), p0 * 1.10) + D * smoothstep(k, .0, .42)[:, None]
        up[:, 2] = z + .10 * sin(pi * np.clip(k / .3, 0, 1)) * (el > 20)
        add_lock(HC + up * U, D * [1, 1, 0], W, .1)
for lay, (n, r0, L, y0, back, W) in enumerate(((13, .46, .98, .06, .62, .46), (14, .44, .66, -.10, .34, .36))):      # the ruff: two rings of flames round the face, like the rays of a sun
    for i in range(n):
        f_ = 2 * pi * (i + .5 * lay) / n
        d = A(sin(f_), 0, cos(f_))
        dn = max(0, -cos(f_))
        s_ = 1.0 + .30 * dn ** 2
        p0 = HC + (d * r0 * [.96, 1, 1.04] + A(0, y0 - .06 * dn, -.04)) * U
        k = np.linspace(0, 1, 11)[:, None]
        side = np.cross(d, FRONT) * (.16 * (-1) ** (i + lay))
        Q = p0 + (d * L * s_ * k * (1 - .10 * k) + A(0, back * (1 - .95 * dn), 0) * L * k ** 1.5 + side * k ** 2) * U
        add_lock(Q, np.tile(unit(FRONT * .8 + d * .5), (11, 1)), W, .1)
for i in range(7):                                                       # over the crown: long locks swept back from the brow
    e = (i - 3) / 3; x = .36 * e
    q = spline(np.array([(x * .8, -.16 + .14 * e ** 2, .50 - .10 * e ** 2), (x * 1.25, .22, .70 - .16 * e ** 2), (x * 1.75, .62, .42 - .10 * e ** 2), (x * 2.0, .86 - .1 * e ** 2, -.25), (x * 2.2, .98 - .12 * e ** 2, -.95 - .25 * (i % 3))]), 3)
    add_lock(HC + q * U + A(0, .04, .10) * U, q - A(0, .1, -.1), .42, .1)


def mane_(t):
    t.paint(D1)
    Y.hairline(t, MS, LKS, ('#5a2a0c', '#a8621e', '#d9973a', '#f6c868'), .040, .008)


mg = MS.mesh(.0110, 11000, mane_)
mg.w = ('map', mane_w(mg.v), 0)
m.add(mg.use('bone')).keep = 0

# ---------------------------------------------------------------- the lion's skin: over the hips behind, its paws knotted in front, hind legs and tail hanging
def paw(p, d, n, r, bone):
    """A great paw at p, toes towards d, its back towards n: one form, its claws are painted."""
    d, n = unit(d), unit(n - unit(d) * (n @ unit(d))); s = np.cross(d, n)
    B = Stone()
    B.egg(p, (r * U * .95,) * 3, k=.02)
    for i in (-1.5, -.5, .5, 1.5):
        B.limb([p + (d * .5 + s * i * .40) * r * U, p + (d * (1.15 - .10 * abs(i)) + s * i * .46) * r * U], [r * U * .34, r * U * .30], k=.012)

    def fn(t):
        q = t.w - p
        t.paint(t.ramp((q @ n) / (r * U), [(-.6, H0), (.5, H2)]))
        for i in (-1.5, -.5, .5, 1.5):
            e = (t.w - (p + (d * (1.42 - .10 * abs(i)) + s * i * .47 + n * .05) * r * U)) / (r * U)
            c = t.soft((.15 - np.sqrt((e @ s) ** 2 * 1.6 + (e @ d) ** 2 * .35 + (e @ n) ** 2)) * r * U, .003)
            t.paint(D0, c)
    g = B.mesh(.0085, 420, fn, 'skin', H1)
    m.add(g, bone).keep = 0


m.belt(98.2, .17, .125, L0, None, thick=.05, mat='skin')
PB = m.chain('pelt', [m.torso(np.array([pi]), 97.0, np.array([.16 * U]))[0] + V(0, y, z) for y, z in ((0, 0), (.16, -.85), (.26, -1.75))], 'hips')
m.soft.append(dict(bones=PB, w=.45, gain=.6, amp=1.2, phase=.5, most=20))


def pelt_pt(a, q, o=0.0):
    """a: angle from the middle of the back, q: 0 belt .. 1 hem."""
    b0 = pi + np.asarray(a)
    B = m.torso(np.broadcast_to(b0, np.shape(q)).ravel(), 99.0, np.full(np.size(q), .15 * U)).reshape(np.shape(q) + (3,))
    r = np.stack([sin(b0) + 0 * q, -cos(b0) + 0 * q, 0 * q], -1)
    return B + r * ((.10 + .30 * q + .035 * cos(np.asarray(a) * 9) * q + o) * U)[..., None] - UP * (q * U)[..., None]


def pelt_w(v):
    z0 = PB and m.bones[PB[0]][0][2]
    f = np.clip((z0 - v[:, 2]) / (.88 * U), -.5, 2)
    w0 = 1 - smoothstep(f, -.2, .35); w2 = smoothstep(f, .7, 1.4)
    return {'hips': w0, PB[0]: (1 - w0) * (1 - w2), PB[1]: (1 - w0) * w2}


a_ = np.linspace(-1.50, 1.50, 41); q_ = np.linspace(0, 1, 11)
hem = .98 + .62 * np.exp(-((np.abs(a_) - .78) / .20) ** 2) + .22 * np.exp(-(a_ / .22) ** 2) - .30 * np.maximum(np.abs(a_) - 1.05, 0)
AA, QQ = np.meshgrid(a_, q_, indexing='ij'); QH = QQ * hem[:, None]
top, bot = pelt_pt(AA, QH, .035), pelt_pt(AA, QH, -.010)
n1 = AA.size; ix = np.arange(n1).reshape(AA.shape); f = []
for i in range(40):
    for j in range(10):
        f += [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]), (n1 + ix[i, j], n1 + ix[i, j + 1], n1 + ix[i + 1, j + 1], n1 + ix[i + 1, j])]
bord = [ix[i, 0] for i in range(41)] + [ix[40, j] for j in range(1, 11)] + [ix[i, 10] for i in range(39, -1, -1)] + [ix[0, j] for j in range(9, 0, -1)]
f += [(bord[(i + 1) % len(bord)], bord[i], n1 + bord[i], n1 + bord[(i + 1) % len(bord)]) for i in range(len(bord))]
g = Geo(np.vstack([top.reshape(-1, 3), bot.reshape(-1, 3)]), f, None, 'skin', 181)
if (g.normals()[ix[20, 5]] @ A(0, 1, 0)) < 0:
    g.f = [x[::-1] for x in g.f]
g.col[:, :3] = np.vstack([ramp([(0, H0), (.4, '#b98d54'), (1, H1)], np.clip(.35 + .5 * QQ.ravel() + .12 * cos(AA.ravel() * 9), 0, 1)), np.tile(rgb(L1), (n1, 1))])


def fur_(t):
    """The lion's coat, drawn in short tufts that lie downwards, longer towards the hem; a dark line along the spine."""
    q = np.clip((PZ - t.wz) / (1.5 * U), 0, 1.2)
    x = np.arctan2(t.wx, t.wy - P['hips'][1]) * .42
    t.paint(t.ramp(q + .12 * t.noise(.16, 3, 2, 'w'), [(0, H0), (.35, '#c39355'), (.8, H1), (1.2, H2)]))
    s_, sh, k_ = t.scales(x + .01 * t.noise(.08, 9, 1, 'w'), t.wz, .050, 4.2, 7)
    t.shade(.10, k_).shade(.42, sh, '#7a4413').light(.16, Y.sst(s_, .6, .95)).raise_(.006, s_)
    t.shade(.55, np.exp(-(x / .045) ** 2), '#7a3c10')
    t.shade(.5, Y.sst(t.hollow, .2, .7), '#7a3c10')
    t.paint(L1, Y.sst(-t.n[:, 1], .1, .4) * (t.wy > P['hips'][1] + .02))


PZ = m.bones[PB[0]][0][2]
g.w = ('map', pelt_w(g.v), 0); m.add(g.brush(fur_)).keep = 1
for q in (1, -1):                                                        # hind paws at the two points of the hem
    c = pelt_pt(np.array([q * .78]), np.array([1.62]), .03)[0]
    paw(c + UP * .02 * U, A(0, .15, -1), A(0, 1, .1), .20, PB[1])
Q = spline(np.array([pelt_pt(np.array([0.]), np.array([k]), o)[0] + V(x, 0, 0) for k, o, x in ((.85, .06, 0), (1.35, .14, .05), (1.85, .16, -.08), (2.30, .22, .06), (2.62, .36, .16))]), 5)
k = np.linspace(0, 1, len(Q)); g = tube(Q, U * (.075 - .030 * k), 10, 1, sharp=181); g.col[:, :3] = rgb(H1); g.w = ('map', pelt_w(g.v), 0); m.add(g.use('skin'))
g = tube([Q[-1] + A(0, 0, .10) * U, Q[-1] - A(0, -.02, .10) * U, Q[-1] - A(0, -.05, .34) * U, Q[-1] - A(0, -.05, .66) * U], np.array([.05, .13, .12, .004]) * U, 14, 4, sharp=181)
g.paint('#8a4a16').tint(D0, .7 * smoothstep(np.sin(np.arctan2(g.v[:, 1] - Q[-1][1], g.v[:, 0] - Q[-1][0]) * 6), .3, 1)); m.add(g.use('skin').tile('fur'), PB[1])
for q in (1, -1):                                                        # the fore legs come round the hips and cross in a knot
    aa = np.linspace(1.62, .10, 16)
    Pq = m.torso(q * aa, 98.0, np.full(16, .195 * U)); Pq[:, 2] += (.10 * sin(np.linspace(0, pi, 16)) * -1 - (.05 if q > 0 else .0)) * U
    e = m.torso(np.array([0.]), 97.0, np.array([.26 * U]))[0]
    Q = np.vstack([Pq, spline(np.array([Pq[-1], e + V(-q * .08, -.02, .02), e + V(-q * .20, -.05, -.22), e + V(-q * .27, -.02, -.56)]), 5)[1:]])
    k = np.linspace(0, 1, len(Q)); C0 = Q * [0, 0, 1] + [0, m.J['hips'][1], 0]
    g = sweep(Q, Q - C0, U * (.135 - .045 * k), U * (.075 - .015 * k), 0, 14)
    g.col[:, :3] = mix(H0, H1, .55 + .45 * g.top); g.tint(H2, .5 * smoothstep(np.abs(g.u), .5, .1) * g.top); g.sharp = 181
    m.add(g.use('skin'), 'hips')
    paw(Q[-1] - UP * .10 * U, A(-q * .10, -.05, -1), FRONT, .135, 'hips')
g = turn_([(0, -.10), (.10, -.10), (.150, -.04), (.155, .03), (.11, .10), (0, .11)], 20).aim(e + V(0, -.05, .01), FRONT, UP).scale(1); g.paint(H1); m.add(g.use('skin'), 'hips')

n0 = len(m.parts)
m.skirt(97, 1.22, .30, hem=lambda a: 1 + .05 * cos(a * 16), pleats=16, deep=.010, off=.075, col=(D0, D2), trim=None, inside=D0, line=False, nb=8, thick=.045, seg=96, mat='skin')
z0 = m.torso(0., 97)[2]


def kilt(t, z0=z0):
    turn, v, r = Y.about(t, (0, P['hips'][1], z0), (0, P['hips'][1], z0 - 1), (0, -1, 0))
    Y.straps(t, turn, v, 2 * pi * .30, 16, 0, 1.22 * U)
    Y.frieze(t, 0, v, 1.22 * U - .050, .080, 'wave', (turn, 2 * pi * .34), 1.)


m.painted(n0, kilt)

# ---------------------------------------------------------------- shoulders, arms, legs
PKr = .60 * U
for q in (1, -1):
    o_ = SHO[q] + A(q * .06, 0, -.02) * U; ax = unit(A(q * .72, -.10, .70))
    g = lathe([(0, .80 * PKr), (.36 * PKr, .74 * PKr), (.72 * PKr, .53 * PKr), (.94 * PKr, .22 * PKr), (1.0 * PKr, -.06 * PKr), (.955 * PKr, -.06 * PKr), (.88 * PKr, .20 * PKr), (.62 * PKr, .50 * PKr), (0, .70 * PKr)], 40, 2, 180)

    def dome(t, c=o_ + ax * .78 * PKr, ax=ax):
        Y.bronze(t, t.wz.min(), t.wz.max())
        r = np.hypot(t.x, t.y); a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
        Y.frieze(t, 0, t.z, .08 * PKr, .058, 'key', (a, 2 * pi * .96 * PKr), (r > .8 * PKr) * 1.)
        Y.sign(t, c, ax, .095, depth=.12)
    m.add(g.aim(o_, ax, FRONT).paint(D2).use('metal').surface('smooth').brush(dome), 'upper.L' if q > 0 else 'upper.R').keep = .7


def guard_(t):
    Y.bronze(t, t.wz.min(), t.wz.max())
    for q in (1, -1):
        e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
        turn, v, r = Y.about(t, e, w_, (0, -1, 0))
        Y.frieze(t, 0, v, np.linalg.norm(w_ - e) * .58, .080, 'laurel', (turn, .42), (t.wx * q > 0) * 1.)


m.shell(lambda c: lo((c.fo - .20) * 24, (.96 - c.fo) * 24, c.arm), .085, D2, G1, mat='metal', trim_r=.020, relax=10, lift=lambda c: .045 * smoothstep(c.fo, .60, .15), brush=guard_)


def greave(t):
    Y.bronze(t, ZW(6), ZW(46))
    for q in (1, -1):
        k, a = P['knee'] * [q, 1, 1], P['ankle'] * [q, 1, 1]
        on = (t.wx * q > 0) * 1.
        turn, v, r = Y.about(t, k, a, (0, -1, 0))
        L = np.linalg.norm(a - k)
        Y.frieze(t, 0, v, L * .84, .070, 'key', (turn, .46), on)
        x = ((turn + .5) % 1 - .5) * .46
        d = t._way(np.abs(x), v - L * .46, np.array([(0, -.13), (.035, -.09), (.060, -.02), (.045, .07), (0, .12)]), False, 5)[0]
        Y.gold(t, np.maximum(t.soft(.0075 - d), t.soft(.0075 - meander_square(x, v - L * .44, .036, t.px))) * on * (np.abs(x) < .12), .006)


m.shell(lambda c: lo((c.sh + .06) * 37 + 3.0 * leg_out(c), (.95 - c.sh) * 37, c.leg), .070, D2, G1, mat='metal', trim_r=.020, relax=10, lift=lambda c: .030 * smoothstep(c.sh, .6, .1), brush=greave)

# ---------------------------------------------------------------- the blade: short, broad, leaf-shaped, of pale bronze
g_, ax_, pn_ = m.grip[-1]
side = np.cross(ax_, pn_)                                                # the flat of the blade looks along `side`; its edges along pn_
Bt = lambda x, y, z: g_ + side * x * U + pn_ * y * U + ax_ * z * U
m.add(rod(np.array([Bt(0, 0, -.34), Bt(0, 0, .30)]), .062 * U, 14).paint(L0).use('skin'), 'hand.R')
m.add(turn_([(0, -.17), (.08, -.15), (.125, -.07), (.115, .02), (.06, .05)], 20).aim(Bt(0, 0, -.40), ax_, side).paint(G1).use('metal'), 'hand.R')
g = sweep(np.array([Bt(0, y, .36 + .07 * (abs(y) / .30) ** 2) for y in np.linspace(-.30, .30, 13)]), ax_, .085 * U, .070 * U * (1 - .35 * np.abs(np.linspace(-1, 1, 13))), 0, 12); g.paint(G1); g.sharp = 181
m.add(g.use('metal'), 'hand.R')
BL = 2.75
z = np.linspace(0, 1, 26); bw = np.interp(z, [0, .10, .30, .52, .70, .84, .94, 1], [.150, .135, .150, .205, .225, .185, .100, .012])
rows = []
for q, w_ in zip(z, bw):
    zz = .42 + BL * q; th = .038 * (1 - .55 * q); fl = .5 * (q < .80)
    x_ = [(-w_, 0), (-w_ * .72, th * .62), (-w_ * .22, th), (0, th * (1 - .55 * fl)), (w_ * .22, th), (w_ * .72, th * .62), (w_, 0), (w_ * .72, -th * .62), (w_ * .22, -th), (0, -th * (1 - .55 * fl)), (-w_ * .22, -th), (-w_ * .72, -th * .62)]
    rows.append(np.array([Bt(b, a, zz) for a, b in x_]))
g = _stitch(rows, True, 34)
e_ = np.tile([1, .8, .1, .0, .1, .8, 1, .8, .1, .0, .1, .8], 26)
g.col[:26 * 12, :3] = ramp([(0, '#8d5a2c'), (.15, '#c99a63'), (.8, '#f4dcb0'), (1, '#fff8e6')], e_); g.col[26 * 12:, :3] = rgb('#f4dcb0')
g.sharp = 181


def edge_(t, z=z.copy(), bw=bw.copy()):
    k = ((t.w - Bt(0, 0, 0)) @ ax_) / U; b = np.abs((t.w - Bt(0, 0, 0)) @ pn_) / U
    w_ = np.interp((k - .42) / BL, z, bw)
    t.paint(t.ramp(b / w_, [(0, '#8d5a2c'), (.28, '#b98547'), (.62, '#e8c388'), (.80, '#f6dcae'), (1, '#fff3d6')]))
    Y.gold(t, t.soft((.020 - np.abs(b - .055)) * U) * (k > .62) * (k < 2.3), .004)


m.add(g.use('metal').surface('smooth').brush(edge_), 'hand.R')
TIP = Bt(0, 0, .42 + BL)

# ---------------------------------------------------------------- SHIELD: metres, its own bone at the middle of its lower edge, modelled apart
HT, WD, CU = 1.42, .455, .46
SO = A(0, 4.0, 0)
m.bone('shield', SO, SO + A(0, 0, .5), 'root')


def face_(x, z, o=0.0):
    """Points and normals on the front of the shield: x across, z up from its lower edge, o metres outwards."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    n = np.stack([2 * CU * x, -np.ones_like(x), 0 * x], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return SO + np.stack([x, CU * x ** 2, z + 0 * x], -1) + n * np.asarray(o)[..., None], n


def outline(k=0.0, n=15):
    """The edge of the shield, k metres further in: a tall rectangle with round corners and a gently arched top."""
    w, h0, h1, r = WD - k, k, HT - k, .085 - .5 * k
    a = np.linspace(0, pi / 2, 7)
    x = np.linspace(-w + r, w - r, n); z = np.linspace(h0 + r, h1 - r - .05, 11)
    top = lambda x: h1 - .055 * (x / w) ** 2
    q = [np.stack([x, 0 * x + h0], 1), np.stack([w - r + r * sin(a), h0 + r - r * cos(a)], 1)[1:-1], np.stack([0 * z + w, z], 1),
         np.stack([w - r + r * cos(a), top(w) - r + .004 + r * sin(a)], 1)[1:-1], np.stack([x[::-1], top(x[::-1])], 1),
         np.stack([-w + r - r * sin(a), top(w) - r + .004 + r * cos(a)], 1)[1:-1], np.stack([0 * z - w, z[::-1]], 1), np.stack([-w + r - r * cos(a), h0 + r - r * sin(a)], 1)[1:-1]]
    return np.concatenate(q)


def relief(O, h, col, base=0.0, mat='metal', levels=(1, .97, .86, .66, .36), power=2.0, c=None, bone='shield'):
    """A swelling form on the face of the shield with outline O [(x, z), ...], h metres high, laid on `base`."""
    O = np.asarray(O, float); O = spline(np.vstack([O, O[:1]]), 3)[:-1] if 5 < len(O) < 8 and h > .0115 else O; c = O.mean(0) if c is None else np.asarray(c, float); n = len(O)
    V_, K = [], []
    for i, l in enumerate(levels):
        q = c + (O - c) * l
        o = -.004 if i == 0 else h * (1 - l ** power) ** .5
        V_.append(face_(q[:, 0], q[:, 1], np.full(n, base + o))[0]); K += [i / len(levels)] * n
    V_.append(face_(c[:1], c[1:], np.array([base + h]))[0]); K.append(1)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(levels) - 1) for j in range(n)]
    k = (len(levels) - 1) * n; f += [(k + j, k + (j + 1) % n, k + n) for j in range(n)]
    g = Geo(np.vstack(V_), f, None, mat, 181)
    if g.normals()[-1] @ FRONT < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = ramp([(i / (len(col) - 1), q) for i, q in enumerate(col)], np.array(K)) if isinstance(col, (tuple, list)) else rgb(col)
    if bone:
        m.add(g, bone)
    return g


def line(pts, r, col=G1, o=.004, closed=False, res=1, mat='metal', taper=False, bone='shield', flat_=.8):
    q = np.asarray(pts, float)
    if res > 1:
        q = spline(q, res)
    p, n = face_(q[:, 0], q[:, 1], np.full(len(q), o))
    k = np.linspace(0, 1, len(q))
    g = cord(p, n, r * (np.sqrt(np.clip(1 - (2 * k - 1) ** 2, .02, 1)) if taper else 1), flat_, closed, None, col, 5, mat); g.sharp = 181
    m.add(g, bone)


def slab(k, o0, o1, col0, col1, mat):
    """The plate itself: a grid that fills the outline, front and back."""
    O = outline(k); n = len(O); c = np.array([0, HT / 2])
    lv = np.linspace(1, 0.05, 8); V_, C = [], []
    for sd_, o, col in ((1, o0, col0), (-1, o1, col1)):
        for l in lv:
            q = c + (O - c) * l; V_.append(face_(q[:, 0], q[:, 1], np.full(n, o))[0])
            C.append(np.array([mix(col[0], col[1], x) for x in np.clip(q[:, 1] / HT, 0, 1)]))
    f = []
    for b in (0, 8):
        for i in range(7):
            for j in range(n):
                x = ((b + i) * n + j, (b + i) * n + (j + 1) % n, (b + i + 1) * n + (j + 1) % n, (b + i + 1) * n + j); f.append(x if b == 0 else x[::-1])
    f += [tuple(range(7 * n, 8 * n)), tuple(range(15 * n, 16 * n))[::-1]] + [((j + 1) % n, j, 8 * n + j, 8 * n + (j + 1) % n) for j in range(n)]
    g = Geo(np.vstack(V_), f, None, mat, 181); g.col[:, :3] = np.vstack(C)
    if g.normals()[4 * n] @ FRONT < 0:
        g.f = [x[::-1] for x in g.f]
    m.add(g, 'shield')


O = outline(0.); p, n = face_(O[:, 0], O[:, 1], np.full(len(O), -.012)); g = cord(p, n, .026, 1.0, True, None, G1, 10); g.sharp = 181; m.add(g, 'shield').keep = 0
ZC, FW = .83, .285
t = np.linspace(0, pi, 21)
FIELD = np.vstack([[(-FW, .50)], [(FW, .50)], np.stack([FW * cos(t), .88 + FW * sin(t)], 1)])
fld = lambda k: np.vstack([[(-FW + k, .50 + k)], [(FW - k, .50 + k)], np.stack([(FW - k) * cos(t), .88 + (FW - k) * sin(t)], 1)])
FL = np.vstack([fld(0), fld(0)[:1]])
LS, LC = .98, np.array([-.030, .865])
lp = lambda q: LC + np.asarray(q, float) * LS
HEAD = lp([(.035, .172), (-.025, .172), (-.085, .150), (-.118, .118), (-.132, .092), (-.165, .070), (-.205, .047), (-.236, .036), (-.250, .018), (-.248, -.006), (-.238, -.022), (-.240, -.044), (-.232, -.066),
           (-.222, -.090), (-.200, -.116), (-.165, -.126), (-.120, -.116), (-.070, -.112), (-.015, -.108), (.045, -.080), (.080, -.020), (.090, .060), (.075, .130)])
HEAD = spline(np.vstack([HEAD, HEAD[:1]]), 3)[:-1]




def face_paint(t):
    """The front of the shield as an old vase painter would do it: dark figures on honey marble, lines of gold, a band of marching men."""
    x, z = t.wx - SO[0], t.wz
    fr = Y.sst(-t.n[:, 1], .1, .4)
    Y.bronze(t, -.2, 1.6)
    t.paint(t.ramp(z / HT + .06 * t.noise(.3, 5, 2, 'w'), [(0, D0), (1, '#4a2a14')]), fr)
    ed = np.minimum(WD - np.abs(x), np.minimum(z, HT - .055 * (x / WD) ** 2 - z))
    Y.gold(t, np.maximum(t.soft(.0065 - np.abs(ed - .052)), t.soft(.0045 - np.abs(ed - .070))) * fr, .006)
    u = x + .374
    inside = t.soft(.372 - np.abs(x)) * fr
    Y.frieze(t, u, z, 1.268, .115, 'key', None, inside, ink=None)
    Y.frieze(t, u, z, .455, .055, 'plain', None, inside)
    # laurel up both sides
    for q in (1, -1):
        Y.frieze(t, z, x * q, .340, .070, 'laurel', None, fr * t.soft(z - .50) * t.soft(1.195 - z), ground=(D0, '#4a2a14'), rim=False)
    # the field: honey marble under a round arch
    d = np.where(z > .88, FW - np.hypot(x, z - .88), np.minimum(FW - np.abs(x), z - .50))
    on = t.soft(d) * fr
    keep_ = t.col.copy()
    Y.marble(t, .30, 1.35, 5, .8); t.col = keep_ * (1 - on[:, None]) + t.col * on[:, None]
    t.shade(.5, on * Y.sst(d, .05, .0), '#a8570f')
    Y.gold(t, np.maximum(t.soft(.010 - np.abs(d)), t.soft(.004 - np.abs(d - .024))) * fr, .009)
    # the lion: mane first, lock by lock from the outside in, then the head over it
    c = lp((.0, .02))
    k_ = np.nonzero(on > 0)[0]
    sub = Tex.__new__(Tex); sub.px = t.px
    X, Z = x[k_], z[k_]
    for lay, (r0, L, n, a0, a1, w) in enumerate(((.130, .165, 13, 2.02, -1.95, .034), (.098, .150, 11, 1.92, -1.75, .032), (.066, .125, 9, 1.80, -1.45, .030))):
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1); an = a - (.95 + .2 * (i % 2)) * np.linspace(0, 1, 7)
            q = np.vstack([[0, 0], np.cumsum(np.stack([cos(an), sin(an)], 1)[:-1] * L / 6, 0)]) + c + r0 * np.array([cos(a), sin(a)])
            dd, kk = sub._way(X, Z, q, False, 3)
            e = w * np.sqrt(np.clip(1 - kk ** 2.2, .002, 1)) * (.7 + .3 * sin(pi * np.minimum(kk * 1.5, 1) * .5)) - dd
            m_ = np.zeros(len(x), np.float32); m_[k_] = t.soft(e)
            rim_ = np.zeros(len(x), np.float32); rim_[k_] = t.soft(.0045 - np.abs(e - .0055))
            kz = np.zeros(len(x), np.float32); kz[k_] = kk
            m_ *= on; rim_ *= on * m_
            t.paint(t.ramp(kz, [(0, '#8a4a16'), (.5, '#c07a2c'), (1, '#e8b050')]), m_); t.paint(D0, rim_ * .85)
            t.h = t.h * (1 - m_) + (.004 + .003 * lay) * m_
    ins = np.zeros(len(k_), bool); hq = np.vstack([HEAD, HEAD[:1]])
    for (x0, y0), (x1, y1) in zip(hq[:-1], hq[1:]):
        hit = (y0 > Z) != (y1 > Z); ins ^= hit & (X < (x1 - x0) * (Z - y0) / ((y1 - y0) or 1e-9) + x0)
    dh = sub._way(X, Z, HEAD, True, 1)[0]; dh = np.where(ins, dh, -dh)
    f_ = lambda v: (lambda o_: (o_.__setitem__(k_, v), o_)[1])(np.zeros(len(x), np.float32))
    hm = f_(t.soft(dh)) * on
    t.paint(t.ramp((z - LC[1]) * 3 + .4 - (x - LC[0]) * .8, [(0, D1), (.5, '#7a4720'), (1.1, '#a86a30')]), hm)
    t.h = t.h * (1 - hm) + .012 * hm * f_(Y.sst(dh, 0, .03))
    Y.gold(t, f_(t.soft(.0050 - np.abs(dh))) * on, .013)
    wl = lambda pts, w, res=6: f_(sub._way(X, Z, lp(pts), False, res)[0] * -1 + w)
    for pts, w in (([(-.238, -.056), (-.205, -.064), (-.165, -.074), (-.128, -.086)], .0045), ([(-.205, .062), (-.160, .088), (-.120, .104), (-.080, .100), (-.052, .084)], .0060), ([(-.030, -.085), (.030, -.030), (.040, .050), (.010, .100)], .0045),
                   ([(-.250, .010), (-.228, .024), (-.205, .012), (-.214, -.008)], .0050), ([(-.196, -.006), (-.150, -.012), (-.130, -.046)], .0040), ([(.018, .112), (.010, .160), (.040, .195), (.074, .170), (.066, .118)], .0050)):
        Y.gold(t, t.soft(wl(pts, w)) * on, .004)
    e = np.hypot((X - lp((-.102, .070))[0]), (Z - lp((-.102, .070))[1]) * 1.6)
    t.paint(D0, f_(t.soft(.022 - e)) * on).paint('#ffc04a', f_(t.soft(.013 - e)) * on)
    for i in range(8):                                                           # they march out, shield on arm, spear on shoulder
        cx = -.312 + .0892 * i; st = .013 * (-1) ** i
        man = np.zeros(len(x), np.float32); X2, Z2 = x - cx, z - .300
        near = np.nonzero((np.abs(X2) < .07) * (np.abs(Z2) < .16) * (fr > 0))[0]
        if not len(near):
            continue
        a, b = X2[near], Z2[near]
        cap_ = lambda p, q, r0, r1: (lambda D, K: r0 + (r1 - r0) * K - D)(*sub._way(a, b, np.array([p, q]), False, 1))
        v = np.maximum.reduce([cap_((.004, -.02), (.018 + st, -.105), .013, .008), cap_((-.004, -.02), (-.020 - st, -.105), .013, .008), cap_((0, -.01), (0, .045), .015, .019), .0145 - np.hypot(a + .003, b - .078), cap_((.012, .096), (-.022, .104), .007, .003)])
        man[near] = np.maximum(t.soft(v), t.soft(.0045 - sub._way(a, b, np.array([(.036, -.10), (-.018, .125)]), False, 1)[0]))
        Y.gold(t, man * fr, .006)
        sh_ = np.zeros(len(x), np.float32); sh_[near] = t.soft(.027 - np.hypot(a + .014, b - .018))
        rr = np.zeros(len(x), np.float32); rr[near] = np.hypot(a + .014, b - .018)
        t.paint(M1, sh_ * fr).paint(D0, t.soft(.0035 - np.abs(rr - .019)) * sh_ * fr).paint(D0, t.soft(.006 - rr) * sh_ * fr)
    Y.frieze(t, u, z, .145, .055, 'wave', None, inside)
    # behind: boards of leather with straps
    bk_ = 1 - fr
    t.paint(t.ramp(z / HT, [(0, L0), (1, L1)]), bk_)
    for zz in (.30, .72, 1.12):
        t.paint(t.ramp(t.n[:, 2] * 0 + np.abs(z - zz) / .034, [(0, '#8c5a2e'), (1, D1)]), bk_ * t.soft(.034 - np.abs(z - zz)))
        Y.gold(t, bk_ * t.soft(.014 - np.hypot(((x / .12 + .5) % 1 - .5) * .12, z - zz)), .006)


slab(.004, 0, -.030, (D0, D1), (L0, L1), 'bone')
m.parts[-1].surface('smooth').brush(face_paint); m.parts[-1].keep = 0

# ---- behind: leather boards, straps with rivets, the grip
bk = lambda x, z, o: face_(np.array([x]), np.array([z]), np.array([-.030 - o]))[0][0]
GRIP = A(0, .155, .985)                                                  # where his fist closes, from the foot of the shield
Q = spline(np.array([bk(0, GRIP[2] - .17, .0), SO + GRIP - UP * .13, SO + GRIP - UP * .05, SO + GRIP + UP * .05, SO + GRIP + UP * .13, bk(0, GRIP[2] + .17, .0)]), 5)
g = tube(Q, .017, 12, 1, sharp=181); g.paint(L0); g.tint(G1, np.abs(g.v[:, 2] - GRIP[2]) > .085); m.add(g.use('metal'), 'shield')

# ---- light that runs up its relief: the same lines once more, in five bands
RUN = []
for i in range(5):
    m.bone(f'fx_run{i}', SO + A(0, 0, .28 * i), SO + A(0, 0, .28 * i + .2), 'shield'); RUN.append(f'fx_run{i}')


def run_line(q, r, o):
    q = np.asarray(q, float)
    for i in range(5):
        z0, z1 = .284 * i - (1 if i == 0 else 0), .284 * (i + 1) + (1 if i == 4 else 0)
        on = (q[:, 1] >= z0 - .02) & (q[:, 1] <= z1 + .02); j = 0
        while j < len(q):
            if on[j]:
                e = j
                while e + 1 < len(q) and on[e + 1]:
                    e += 1
                if e - j > 1:
                    p, n = face_(q[j:e + 1, 0], q[j:e + 1, 1], np.full(e + 1 - j, o)); g = cord(p, n, r, .4, False, None, GL1, 3, 'fx')
                    g.col[:, 3] = .95; g.sharp = 181; m.add(g, RUN[i])
                j = e
            j += 1


O = outline(.062); run_line(np.vstack([O, O[:1]]), .0095, .010)
O = np.concatenate([np.linspace(FL[i], FL[i + 1], 12 if i in (0, 1, len(FL) - 2) else 3)[:-1] for i in range(len(FL) - 1)]); run_line(np.vstack([O, O[:1]]), .0090, .016)
run_line(np.vstack([HEAD, HEAD[:1]]), .0060, .046)
for q in (1, -1):
    run_line(np.stack([np.full(24, q * .352), np.linspace(.47, 1.22, 24)], 1), .0085, .012)
for z in (.435, .168, 1.215):
    run_line([(x, z) for x in np.linspace(-.352, .352, 15)], .0085, .010)

# ---------------------------------------------------------------- light, in thin sheets
C0, C1, C2 = '#ffe9b0', '#f6c452', '#c8761e'
REST = A(0, 0, .5)
to = lambda p: tuple(np.asarray(p, float) - REST)


def fxb(n, d=UP, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def grid(P3, col, al):
    """An open sheet: points (n, k, 3), colours (n, k, 3), alpha (n, k)."""
    n, k = P3.shape[:2]
    return Geo(P3.reshape(-1, 3), [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], np.column_stack([np.asarray(col).reshape(-1, 3), np.asarray(al).ravel()]), 'fx', 181)


WALL = []                                                                # a shield of light: a clear plate, bright at its edge, with the arch and the lion's line
for i in range(4):
    n = fxb(f'fx_wall{i}')
    lv = np.linspace(1, 0, 5); O = outline(0.0, 7); c = np.array([0, HT / 2]); V_, C, Al = [], [], []
    for l in lv:
        q = c + (O - c) * l; V_.append(face_(q[:, 0], q[:, 1], np.zeros(len(q)))[0]); C.append(np.tile(mix(C2, C1, l ** 2), (len(q), 1))); Al.append(np.full(len(q), .20 + .55 * l ** 5) * (.65 + .35 * q[:, 1] / HT))
    k = len(O); f = [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for a in range(4) for j in range(k)]
    m.add(Geo(np.vstack(V_) - SO + REST, f, np.column_stack([np.vstack(C), np.concatenate(Al)]), 'fx', 181), n)
    c0 = lp((0, .02)); LN = [(outline(0.0, 7), .013, .004, True), (outline(.060, 5), .005, .006, True), (FIELD[[0, 1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]], .008, .006, True), (HEAD[::2], .0055, .010, True)]
    for a in np.linspace(1.95, -1.80, 11):                              # and his mane in eleven strokes
        LN.append((np.array([c0 + np.array([cos(a - .8 * q), sin(a - .8 * q)]) * (.125 + .125 * q) for q in (0, .33, .67, 1)]), .0050, .008, False))
    for O, r, o, cl in LN:
        p, nn = face_(O[:, 0], O[:, 1], np.full(len(O), o)); g = cord(p - SO + REST, nn, r, .5, cl, None, C0, 3, 'fx'); g.col[:, 3] = .95; g.sharp = 181; m.add(g, n)
    WALL.append(n)
CRACK = []                                                               # a crack of light in the floor, in six lengths, with a low sheet of light standing on it
rc = np.random.default_rng(8)
zig = [np.array([0., 0.])]
for i in range(24):
    zig.append(zig[-1] + np.array([rc.uniform(.015, .045) * (-1) ** i, -.105]))
zig = np.array(zig); zig[:, 0] -= np.linspace(0, zig[-1, 0], 25)
for i in range(6):
    n = fxb(f'fx_crack{i}'); q = zig[4 * i:4 * i + 5]
    wd = .040 * (1 - np.linspace(i / 6, (i + 1) / 6, 5) ** 2) + .004
    m.add(grid(np.stack([np.stack([q[:, 0] + s * wd, q[:, 1], np.full(5, .0)], 1) for s in (-1.9, -.6, 0, .6, 1.9)], 1) + REST, np.tile(np.array([rgb(C2), rgb(C1), rgb(C0), rgb(C1), rgb(C2)]), (5, 1, 1)), np.tile([0, .9, 1, .9, 0], (5, 1))), n)
    h = np.array([.30, .46, .26, .42, .30]) * (1 - .10 * i)
    m.add(grid(np.stack([np.stack([q[:, 0] + .05 * v * np.array([1, -1, 1, -1, 1]), q[:, 1], h * v], 1) for v in (0, .3, .65, 1)], 1) + REST, np.tile(np.array([rgb(C0), rgb(C1), rgb(C1), rgb(C2)]), (5, 1, 1)), np.tile([.85, .50, .20, 0], (5, 1))), n)
    for s in (1, -1):                                                    # short side cracks
        b = q[1 if s > 0 else 3]; e = b + np.array([s * .24, -.12]) * (1 - .1 * i)
        ln = np.linspace(b, e, 4) + np.array([[0, 0], [0, .03], [0, -.02], [0, 0]]); w_ = .016 * np.array([1, .8, .5, .05])
        m.add(grid(np.stack([np.stack([ln[:, 0], ln[:, 1] + k * w_, np.full(4, .002)], 1) for k in (-1, 0, 1)], 1) + REST, np.tile(np.array([rgb(C2), rgb(C0), rgb(C2)]), (4, 1, 1)), np.tile([.1, .95, .1], (4, 1))), n)
    CRACK.append(n)
fxb('fx_foot')                                                           # a low skirt of light that jumps up along the lower edge when the shield strikes
x = np.linspace(-1, 1, 41); hh = (.22 + .16 * np.abs(sin(x * 9)) + .07 * sin(x * 23)) * np.sqrt(np.clip(1 - x ** 2, 0, 1))
for q in (1, -1):
    m.add(grid(np.stack([np.stack([.70 * x, .10 * (x ** 2) - q * (.05 + .22 * v), hh * v ** .8], 1) for v in (0, .3, .65, 1)], 1) + REST, np.tile(np.array([rgb(C0), rgb(C1), rgb(C1), rgb(C2)]), (41, 1, 1)), np.tile([.80, .5, .22, 0], (41, 1))), 'fx_foot')
fxb('fx_cut', FRONT)                                                     # the cut from below: a thin curved sheet
for R_, w_, cs, al in ((1.22, .32, (C0, C1, C2), .90), (1.25, .07, (C0, C0, C1), .98)):
    m.add(crescent(R_, -78, 66, w_, cs, 40, al).aim(REST, unit(A(1, .10, .42)), A(0, 1, 0)), 'fx_cut')
fxb('fx_star', FRONT)
m.add(star(.80, 6, .10, C0, C1).aim(REST, unit(A(.2, 1, .3)), UP), 'fx_star'); m.add(star(.55, 4, .10, C0, C1).aim(REST, unit(A(1, .2, .1)), UP), 'fx_star')
SPARK = []
for i in range(12):
    n = fxb(f'fx_sp{i}'); b0 = 2 * pi * i / 12; d = unit(A(cos(b0), -.35, sin(b0)))
    g = petal(REST - d * .10, d, FRONT, .22, .022, 0, bud(6, 1, .1, .4), .008, 0, 6); g.col[:, :3] = rgb(C0 if i % 2 else C1); g.col[:, 3] = .95; g.mat = 'fx'; g.sharp = 181; m.add(g, n); SPARK.append((n, d))
fxb('fx_beam')                                                           # a curtain of light behind the shield, out of which he comes
for s in (.42, .30):
    a = np.linspace(0, 2 * pi, 33)
    m.add(grid(np.stack([np.stack([s * 1.2 * sin(a), s * cos(a), 0 * a + z], 1) for z in (0, .35, 1.0, 1.9)], 1) + REST, np.tile(np.array([rgb(C0), rgb(C1), rgb(C1), rgb(C2)]), (33, 1, 1)), np.tile([.75, .45, .20, 0], (33, 1)) * (.55 + .45 * np.abs(sin(a * 6)))[:, None]), 'fx_beam')


# ---------------------------------------------------------------- posture. Lengths in heads of his own; the shield in metres
SH = P['shoulder'][2] / U


def curve(f, t):
    x = sorted(t); y = np.array([np.atleast_1d(np.asarray(t[k], float)) for k in x])
    v = np.array([float(pchip(x, list(y[:, i]), float(f))) for i in range(y.shape[1])])
    return float(v[0]) if len(v) == 1 else v


def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    return dict(hips=dict(loc=tuple(A(*hips) * U), rot=rot), spine=spine, chest=chest, neck=neck, head=head)


def feet(p, L, R):
    for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, 0, 0)); w = deg_(yaw)
        m.place(p, n, A(x * U, y * U, P['ankle'][2] + z * U), k[0] if k else (sin(w), -cos(w), .25), W)
    return p


def blade(p, at, tip, palm=(1, -.3, 0), pole=(-.8, .6, -.6)):
    m.place(p, 'arm.L', A(1.3, -.6, SH - 1.6) * U, (.8, .6, -.6))        # brought to the shield afterwards, see grip_
    return m.hold(p, -1, A(*at) * U, tip, palm, pole)


def grip_(a, pos, W, pole=(.9, .45, -.5)):
    """His left hand on the grip of the shield, wherever that is."""
    g, ax, pn = m.grip[1]
    al, pm = np.array(W @ Vector((0, 0, 1))), np.array(W @ Vector((0, -1, 0)))
    F0, F1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in ((unit(ax), unit(pn - ax * (pn @ ax))), (unit(al), unit(pm - unit(al) * (pm @ unit(al))))))
    Wh = (F1 @ F0.transposed()).to_quaternion()
    at = Vector(pos) + W @ Vector(GRIP)
    a.reach('upper.L', 'fore.L', 'hand.L', at - Wh @ (Vector(g) - Vector(m.bones['hand.L'][0])), pole, Wh)


STAND = (.50, -.33, 0, 20, -3)                                           # x, y, z, yaw, tilt (minus = the top leans back to him)


def laid(track, walk=None, hold=None, scale=None):
    """live(): walk moves him, track lays the shield, hold(f) 0..1 says whether his hand is on it."""
    def run(a, f):
        if walk:
            a._set('walk', None, Vector(walk(f)), (scale(f),) * 3 if scale else None)
        s = curve(f, track) if isinstance(track, dict) else np.array(track, float)
        W = quat((s[4], 0, s[3]))
        a.put('shield', s[:3], W)
        if hold is None or hold(f):
            grip_(a, s[:3], W)
    return run


def ready(b=0.0):
    p = body((-.04, .06, -.40 + .015 * b), (4, 0, -10), (3 - b, 0, 3), (2 - 1.6 * b, 0, 4), (-2, 0, 2), (-5 + 1.2 * b, 0, 3))
    feet(p, (.72, -.28, 0, 24, 0), (-.80, .22, 0, -34, 0))
    return blade(p, (-1.50, -.52, SH - 2.18 + .03 * b), (-.22, -.80, -.42), (.95, -.2, -.2), (-.9, .7, -.2))


READY = ready()
m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74, shut=.10), laid(STAND), loop=True, step=3)

# ---- attack: the edge comes down, light runs out from it; he steps past the shield and cuts once from below
ATT, HIT = 64, 31
WY = -1.00
walk_ = lambda f: (0, curve(f, {0: 0, 14: 0, 25: WY, 40: WY, 54: 0, ATT: 0}), 0)
LIFT = body((.05, .25, -.12), (-6, 0, -14), (-6, 0, 0), (-8, 0, 2), (4, 0, 4), (8, 0, 6))
feet(LIFT, (.66, -.45, .12, 18, 6), (-.72, .50, 0, -34, 0)); blade(LIFT, (-1.55, .10, SH - 1.95), (-.35, -.30, -.85), (.9, -.4, 0), (-.9, .7, -.2))
SLAM = body((.05, -.45, -1.02), (26, 0, -8), (8, 0, 0), (8, 0, 0), (-10, 0, 4), (-20, 0, 6))
feet(SLAM, (.70, -1.25, 0, 14, 0), (-.80, .75, 0, -36, 20)); blade(SLAM, (-1.60, .15, SH - 2.95), (-.45, .55, -.45), (.9, .3, 0), (-.8, .9, .1))
COIL = body((-.10, -.35, -1.05), (20, 0, -34), (6, 0, -8), (4, 0, -12), (-6, 0, 16), (-14, 0, 24))
feet(COIL, (.60, .20, .06, 24, 34), (-.40, -1.40, .04, -14, 0)); blade(COIL, (-1.55, .55, SH - 3.05), (-.25, .72, -.52), (.8, .5, 0), (-.7, 1, .1))
STRIKE = body((.0, -.95, -.78), (16, 0, 14), (4, 0, 8), (0, 0, 14), (-6, 0, -12), (-10, 0, -16))
feet(STRIKE, (.72, .80, .08, 30, 42), (-.45, -1.75, 0, -10, 0)); blade(STRIKE, (-.62, -2.35, SH - 1.75), (.06, -.92, .32), (.9, .1, -.4), (-.9, .2, -.6))
HIGH = body((.08, -1.00, -.45), (4, 0, 34), (-4, 0, 10), (-8, 0, 16), (0, 0, -20), (4, 0, -24))
feet(HIGH, (.72, .82, .10, 34, 46), (-.45, -1.75, 0, -10, 0)); blade(HIGH, (.10, -1.75, SH + .85), (.42, -.10, .92), (.5, .8, 0), (-1, -.3, .1))
BACK = body((-.02, .05, -.72), (12, 0, 2), (4, 0, 2), (2, 0, 4), (-4, 0, -2), (-8, 0, -2))
feet(BACK, (.72, .10, .18, 26, 14), (-.70, -.45, .16, -30, 10)); blade(BACK, (-1.45, -.75, SH - 1.75), (-.30, -.75, .20), (.95, -.2, -.2), (-.9, .6, -.3))
AS = {0: STAND, 3: STAND, 8: (.30, -.38, .40, 6, -16), 10: (.26, -.52, .42, 2, -10), 13: (.22, -.80, 0, 0, 5), 17: (.22, -.80, 0, 0, 3), 23: (.62, -1.30, .06, 40, -4), HIT: (.90, -1.30, .10, 66, -8), 38: (.93, -1.26, .10, 68, -8),
      49: (.64, -.70, .12, 34, -6), 57: STAND, ATT: STAND}
K = m.blink({}, 52)
F0 = A(.22, -.84, .012)
show(K, 'fx_foot', (13, (.7, .7, .15), to(F0)), (15, (1.0, 1.0, 1.25), to(F0)), (20, (1.12, 1.6, .7), to(F0)), (24, (1.15, 1.9, .03), to(F0)))
for i, n in enumerate(CRACK):
    f0 = 13 + i
    show(K, n, (f0, (.5, 1, .1), to(F0)), (f0 + 2, (1.1, 1, 1.25), to(F0)), (f0 + 6, (1, 1, .8), to(F0)), (32 + i, (1, 1, .45), to(F0)), (38 + i, (.05, 1, .02), to(F0)))
for i, n in enumerate(RUN):
    show(K, n, (12 + i, 1), (17 + i, 1), (20 + i, (1, 1, .9)))
CP = A(-.02, WY - .55, 1.02)
show(K, 'fx_cut', (HIT - 3, .55, to(CP), (-52, 0, 0)), (HIT - 1, .92, to(CP), (-18, 0, 0)), (HIT + 1, 1.0, to(CP), (8, 0, 0)), (HIT + 6, 1.06, to(CP), (20, 0, 0)), (HIT + 10, (1.08, 1.08, .06), to(CP), (24, 0, 0)))
HP = A(0, WY - 1.62, 1.15)
show(K, 'fx_star', (HIT - 1, .2, to(HP)), (HIT + 1, 1.15, to(HP)), (HIT + 6, .04, to(HP)))
for i, (n, d) in enumerate(SPARK):
    show(K, n, (HIT, .5, to(HP)), (HIT + 5, 1.2, to(HP + d * .55)), (HIT + 11, .9, to(HP + d * .85 - UP * .12)), (HIT + 15, .05, to(HP + d * .95 - UP * .25)))
m.play('attack', ATT, {8: LIFT, 13: SLAM, 17: SLAM, 25: COIL, HIT: STRIKE, 36: HIGH, 41: HIGH, 51: BACK}, K, laid(AS, walk_), step=1, hit=HIT)

# ---- defend: on one knee behind it; to left and right shields of light close to a short straight wall
DEF, GA, GB, KN = 68, 15, 49, 30
KNEEL = body((-.02, .55, -1.34), (14, 0, -4), (6, 0, 0), (4, 0, 0), (-6, 0, 2), (-10, 0, 2))
feet(KNEEL, (.52, -.55, 0, 12, 0), (-.50, 1.75, .12, -16, 58, (-.15, -1, -.5))); blade(KNEEL, (-1.55, .45, SH - 2.75), (-.55, .10, .72), (.7, .6, 0), (-.8, .8, -.1))
BRACE = body((-.02, .72, -1.44), (19, 0, -4), (8, 0, 0), (6, 0, 0), (-8, 0, 2), (-14, 0, 2))
feet(BRACE, (.52, -.55, 0, 12, 0), (-.50, 1.75, .12, -16, 58, (-.15, -1, -.5))); blade(BRACE, (-1.58, .60, SH - 2.85), (-.55, .10, .72), (.7, .6, 0), (-.8, .8, -.1))
DY = -.50
DS = {0: STAND, 5: (.24, -.44, .20, 6, -8), 10: (0, DY, 0, 0, -3), KN - 1: (0, DY, 0, 0, -3), KN + 1: (0, DY + .05, 0, 0, -9), KN + 7: (0, DY, 0, 0, -3), GB: (0, DY, 0, 0, -3), 56: (.28, -.42, .10, 10, -6), 62: STAND, DEF: STAND}
K = m.blink({}, 60)
D0_ = A(0, DY, .012)
show(K, 'fx_foot', (10, (.7, .7, .15), to(D0_)), (12, (1.0, 1.0, 1.1), to(D0_)), (17, (1.12, 1.5, .6), to(D0_)), (21, (1.15, 1.8, .03), to(D0_)))
for i, n in enumerate(RUN):
    show(K, n, (10 + i, 1), (16 + i, 1), (GB, 1), (GB + 4, (1, 1, .9)))
for i, n in enumerate(WALL):
    q = (1, -1, 1, -1)[i]; j = 1 + i // 2; w_ = 2 * WD + .012
    p = lambda k, dz=0.0, dy=0.0: to(A(q * j * w_ * k, DY + .015 * j + dy, dz))
    f0 = 11 + 3 * (j - 1); back = (j - 1) / j
    show(K, n, (f0, (.10, 1, .9), p(back + .12 / j)), (f0 + 4, (1.0, 1, .98), p(1)), (f0 + 5, .98, p(1)), (KN - 1, .98, p(1)), (KN + 1, (.98, 1, 1.03), p(1, 0, .05)), (KN + 7, .98, p(1)), (GB + 1, .98, p(1)), (GB + 5, (.98, 1, .55), p(1)), (GB + 8, (.98, 1, .02), p(1)))
GP = A(.0, DY - .10, .95)
show(K, 'fx_star', (KN - 1, .2, to(GP)), (KN + 1, 1.0, to(GP)), (KN + 6, .04, to(GP)))
for i, (n, d) in enumerate(SPARK):
    show(K, n, (KN, .5, to(GP)), (KN + 5, 1.1, to(GP + d * .45)), (KN + 11, .9, to(GP + d * .70 - UP * .12)), (KN + 15, .05, to(GP + d * .80 - UP * .28)))
m.play('defend', DEF, {6: SLAM, 12: KNEEL, KN - 1: KNEEL, KN + 1: BRACE, KN + 7: KNEEL, GB: KNEEL, 57: BACK}, K, laid(DS), step=2, guard=(GA, GB))

# ---- summon: the shield comes first
SUML = 64
SS = {0: (0, -.40, 2.6, 0, 0), 2: (0, -.40, 2.2, 0, 0), 7: (0, -.40, 0, 0, 0), 9: (0, -.40, 0, 0, 3), 12: (0, -.40, 0, 0, 0), 42: (0, -.40, 0, 0, 0), 47: (.12, -.44, .22, 4, -10), 53: (.44, -.42, .16, 16, -8), 57: STAND, SUML: STAND}
HIDE_ = body((0, .30, -2.05), (24, 0, 0), (14, 0, 0), (14, 0, 0), (10, 0, 0), (16, 0, 0))
feet(HIDE_, (.42, -.05, 0, 14, 0), (-.42, 1.05, .10, -14, 50, (-.1, -1, -.4))); blade(HIDE_, (-.80, .70, SH - 3.95), (-.20, .70, .10), (.9, .3, 0), (-.8, .9, -.1))
RISE = body((0, .10, -.10), (-3, 0, 0), (-5, 0, 0), (-7, 0, 0), (0, 0, 0), (3, 0, 0))
feet(RISE, (.62, -.10, 0, 20, 0), (-.70, .22, 0, -30, 0)); blade(RISE, (-1.50, -.05, SH - 2.05), (-.30, -.35, -.85), (.9, -.4, 0), (-.9, .7, -.2))
SHOW = body((-.05, .0, -.30), (-2, 0, -16), (-4, 0, -2), (-6, 0, -4), (0, 0, 8), (0, 0, 10))
feet(SHOW, (.72, -.28, 0, 24, 0), (-.80, .22, 0, -34, 0)); blade(SHOW, (-1.85, -.75, SH - .55), (-.55, -.35, .80), (.8, -.6, 0), (-.9, .5, -.4))
K = {}
for f_, v in ((0, .06), (26, .06), (34, 1.3), (42, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
S0_ = A(0, -.40, .012)
show(K, 'fx_foot', (7, (.7, .7, .15), to(S0_)), (9, (1.05, 1.0, 1.3), to(S0_)), (13, (1.12, 1.4, .6), to(S0_)), (17, (1.16, 1.7, .03), to(S0_)))
for i, n in enumerate(CRACK[:3]):
    show(K, n, (8 + i, (.5, .6, .1), to(S0_ + A(0, -.02, 0))), (10 + i, (1.1, .6, 1.0), to(S0_ + A(0, -.02, 0))), (24, (1, .6, .5), to(S0_ + A(0, -.02, 0))), (30, (.05, .6, .02), to(S0_ + A(0, -.02, 0))))
for i, n in enumerate(RUN):
    show(K, n, (12 + 3 * i, 1), (34 + i, 1), (38 + i, (1, 1, .9)))
BP = A(0, .50, .0)
show(K, 'fx_beam', (19, (.5, .5, .05), to(BP)), (24, (1.15, 1.15, 1.0), to(BP)), (30, (1.25, 1.25, 1.1), to(BP)), (37, (1.5, 1.5, .7), to(BP)), (43, (1.8, 1.8, .02), to(BP)))
for i, (n, d) in enumerate(SPARK):
    b0 = 2 * pi * i / 12; o = S0_ + A(.45 * cos(b0), .12 * sin(b0), .05); v = A(cos(b0) * .5, sin(b0) * .35, .75 + .25 * (i % 3))
    show(K, n, (7, .4, to(o)), (12, 1.1, to(o + v * .6)), (18, .9, to(o + v * .85)), (23, .05, to(o + v * .9 - UP * .15)))
big = lambda f: max(.001, float(smoothstep(f, 20, 25)))
m.play('summon', SUML, {0: HIDE_, 25: HIDE_, 37: RISE, 42: RISE, 51: SHOW, 55: SHOW, SUML: READY}, K, laid(SS, lambda f: (0, curve(f, {0: .52, 30: .52, 40: .30, 50: 0, SUML: 0}), 0), lambda f: f >= 42, big), step=1)


CARD = dict(clip='attack', frame=32, yaw=30, pitch=6, zoom=1.14, shift=(.03, 0))

if __name__ == '__main__':
    m.finish(card=CARD, ao_tint='#8a3a10')

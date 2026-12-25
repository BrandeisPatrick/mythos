"""Hoplyon, Shield of the Temple: the wall of the temple. A broad, low guardian behind a bronze tower shield as tall as his shoulder, worked in relief; a closed helm with a
full mane of bronze and honey that is all the cloak he has; a lion's skin knotted at the hips; a short broad blade.
The shield is a bone of its own that is laid by hand in every frame (see SHIELD); his left hand is brought to its grip afterwards.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('hoplyon', 'Hoplyon, Shield of the Temple', H=1.90, build=dict(mix=1.0, wide=1.34, legs=.88, jaw=.4, heads=6.5, arm=1.02), attribute='LIGHT', type='Warrior', deck='Myth',
          role='small', accent='#ffe08a',
          lore='The temple gave him a shield and asked whether he wanted a spear as well. He looked at the door, which was exactly as wide as the shield, and said that it would not be needed.',
          level=4, atk=1700, defense=1700, range='melee', reach=2.9)
m.budget = 120000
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




def strip(Q, N, w, col, mat='bone', bone=None, W=None, t=.018, sides=8, cup=0.0):
    """An open band of enamel or gold along points Q on a surface with normals N; w = half width in heads."""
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


def marble(g, seed=0):
    """Honey marble: a warm cloudy ground with paler and darker veins."""
    v = g.v
    a = sin(v[:, 0] * 31 + 3 * sin(v[:, 2] * 17 + seed)) * .5 + .5
    b = np.abs(sin(v[:, 2] * 23 + v[:, 0] * 14 + 2.2 * sin(v[:, 0] * 26 + seed)))
    g.col[:, :3] = mix(M0, M1, np.clip(.25 + .7 * a, 0, 1))
    g.tint('#a86a2c', smoothstep(b, .14, .02) * .7)
    return g


def cabochon(p, n, r, bone, tall=1.0, up=UP):
    """A round of marble in a bronze ring."""
    n = unit(n); up = up - n * (up @ n)
    m.add(turn_([(0, -.2 * r), (1.15 * r, -.2 * r), (1.34 * r, .05 * r), (1.20 * r, .30 * r), (1.0 * r, .26 * r), (.96 * r, .1 * r)], 24).scale(1, tall, 1).aim(p, n, up).paint(G1).use('metal'), bone)
    g = turn_([(0, .06 * r), (.98 * r, .08 * r), (.80 * r, .30 * r), (.42 * r, .42 * r), (0, .45 * r)], 20).scale(1, tall, 1)
    m.add(marble(g).aim(p, n, up).use('gem'), bone)


def rivet(p, n, r, bone):
    m.add(turn_([(r, 0), (r * .9, r * .45), (r * .5, r * .72), (0, r * .8)], 7, 1).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(G2).use('metal'), bone)


# ---------------------------------------------------------------- body: dark leather, over it plates of bronze that lie one on the other
m.hands(left=62, right=232, spread=.1)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
front = lambda c: smoothstep(-c.y, -4, 6)
m.shell(lambda c: lo(c.headless, 139.8 - c.z), .014, (L0, L1), None, mat='skin', relax=2)
top_ = lambda c: 134.4 - c.z - .09 * np.maximum(c.ax - 8, 0) ** 1.35
for i, z in enumerate((96.0, 102.4)):                              # three hoops round the belly, the lowest under the next
    m.shell(lambda c, z=z: lo(c.z - z + 1.4 * front(c) * np.exp(-(c.ax / 7) ** 2), z + 8.6 - c.z, c.trunk + .5), .085 + .022 * i, (D0, D2), G1, mat='metal', trim_r=.012, relax=10)
m.shell(lambda c: lo(c.z - 109.5 + 2.6 * front(c) * np.exp(-(c.ax / 6.5) ** 2), top_(c), c.trunk + .5), .160, lambda c: ramp([(0, D0), (.5, D1), (1, D2)], (c.z - 107) / 26), G1, mat='metal', trim_r=.018, relax=16)
yk = lambda c: 122.2 + .42 * np.maximum(c.ax - 1.5, 0) - 2.2 * np.exp(-(c.ax / 3.2) ** 2)
m.shell(lambda c: lo(c.z - yk(c), top_(c) + .3, c.trunk + .5, -c.y + 2), .200, (G0, G1), G2, mat='metal', trim_r=.013, relax=8, hides=False, sink=.05)


def wire(pts, r=.020, col=G1, off=.175, mirror=True, taper=.35):
    q = spline(np.array([(x, 0, z) for x, z in pts], float), 7)
    for sx in ((1, -1) if mirror else (1,)):
        h = [m.spot(sx * x, z) for x, _, z in q]; h = [x for x in h if x is not None]
        Q, N, W = (np.array([x[i] for x in h]) for i in range(3))
        k = np.linspace(0, 1, len(Q))
        g = cord(Q + N * off * U, N, r * U * (taper + (1 - taper) * sin(pi * np.clip(k, .02, .98)) ** .6), .7, False, W, col, 8)
        g.sharp = 181
        m._put(g, g.cordw)


p, nn, w = m.spot(0, 119.0)
cabochon(p + nn * .185 * U, nn, .150, 'chest', 1.0)
wire([(1.8, 119.0), (5.0, 120.2), (8.6, 118.8), (11.2, 120.4)], .024)     # a branch of laurel to each side of the stone
for x, z, up_ in ((3.4, 119.7, 1), (4.6, 120.0, -1), (5.8, 120.0, 1), (7.0, 119.5, -1), (8.2, 119.0, 1), (9.4, 119.2, -1)):
    for sx in (1, -1):
        h = m.spot(sx * x, z)
        g = petal(h[0] + h[1] * .175 * U, A(sx * .8, 0, up_ * .75), h[1], .20 * U, .085 * U, 0, bud(7, .9, .3, .45), .030 * U, 0, 8)
        g.col[:, :3] = ramp([(0, G0), (1, G2)], g.t); g.sharp = 181
        m._put(g.use('metal'), np.tile(h[2], (len(g.v), 1)))
m.gorget((D1, D2), 1, high=140.0, point=2.0, trim=G1)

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
    for i in range(3):                                                   # engraved whisker lines on the cheeks
        Q = [F.spot(q * (3.0 + 3.6 * k_), 146.0 - 1.25 * i + (1.6 - .5 * i) * k_ ** 1.5) for k_ in np.linspace(0, 1, 8)]
        Q = [a for a in Q if a is not None]
        if len(Q) > 3:
            strip(np.array([a[0] + a[1] * .076 * U for a in Q]), np.array([a[1] for a in Q]), .015, G1, 'metal', 'head', t=.012, sides=6)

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


TONES = [('#4a220a', '#a85c1e', '#f0ae4c'), ('#60300c', '#c98032', '#ffd080'), ('#552a0b', '#b56c22', '#f8bd5c'), ('#3a1a08', '#84481a', '#d08a3a')]
FUR = [('#7d5a32', '#bd9156', '#e8c88e'), ('#8a6638', '#cfa468', '#f0d6a4'), ('#6f4e2a', '#ac8148', '#dcb878'), ('#2c1306', '#6e3710', '#b9742c')]
rnd = np.random.default_rng(4)


def low(a):
    """How far down the hair reaches at azimuth a: to the breast in front, to the small of the back behind."""
    return np.interp(abs(a), [.6, 1.0, 1.5, 2.1, 2.6, pi], [-1.35, -1.60, -2.05, -2.70, -3.20, -3.50])


def add_lock(Q, N, W, th, cols, seed, strands=2):
    i = np.linspace(0, len(Q) - 1, 9); j = np.arange(len(Q)); Q, N = (np.stack([np.interp(i, j, M[:, c]) for c in range(3)], 1) for M in (np.asarray(Q), np.asarray(N)))
    g = lock(Q, N, W * U, th * U, cols, strands, seed, .30, .42, .55, -.18)
    g.tint(cols[1], (~g.top) * .65)
    g.sharp = 181
    g.w = ('map', mane_w(g.v), 0)
    m.add(g)


# (first elevation, number, lift, how far down, width)
for lay, (el, n, lift, far, W) in enumerate(((-12, 30, .00, 1.0, .40), (14, 27, .07, .86, .38), (36, 23, .14, .68, .37), (56, 17, .20, .50, .36), (74, 11, .24, .30, .34))):
    a0 = (1.25, 1.22, 1.30, 1.40, 1.45)[lay]
    for i in range(n):
        a = a0 + (2 * pi - 2 * a0) * (i + .5 * (lay % 2) + rnd.uniform(-.18, .18)) / (n - 1 + .5 * (lay % 2)); a = (a + pi) % (2 * pi) - pi
        e = deg_(el + rnd.uniform(-5, 5))
        p0 = A(.43 * sin(a) * cos(e), -.43 * cos(a) * cos(e) + .02, .47 * sin(e))
        z1 = low(a) * far + rnd.uniform(-.14, .14)
        k = np.linspace(0, 1, 13)
        ph, am = rnd.uniform(0, 6), rnd.uniform(.03, .075)
        z = p0[2] + (z1 - p0[2]) * k ** 1.15
        D = (drape(a + am * sin(5.5 * k + ph) * smoothstep(k, .15, .8), z, lift + .05 * sin(4.5 * k + ph + 1) + .10 * smoothstep(k, .80, 1.0)) - HC) / U
        up = np.outer(1 - smoothstep(k, .0, .42), p0 * 1.10) + D * smoothstep(k, .0, .42)[:, None]
        up[:, 2] = z + .10 * sin(pi * np.clip(k / .3, 0, 1)) * (el > 20)
        N = D * [1, 1, 0]; N /= np.linalg.norm(N, axis=1, keepdims=True); N[:, 2] = np.where(k < .3, .8 * (1 - k / .3) * (el > 0), .1)
        add_lock(HC + up * U, N, W * rnd.uniform(.85, 1.15), .075, TONES[rnd.integers(0, 4)], 100 * lay + i)
for lay, (n, r0, L, back, y0) in enumerate(((20, .46, .74, .80, .02), (22, .47, .66, .48, -.08), (18, .42, .40, .06, -.20))):      # the ruff: locks that stand out round the face like a sun of fur, longer under the chin
    for i in range(n):
        f_ = 2 * pi * (i + .5 * lay) / n
        d = A(sin(f_), 0, cos(f_))
        s = 1.0 + .55 * max(0, -cos(f_)) ** 2
        p0 = HC + (d * r0 * [.96, 1, 1.04] + A(0, y0, -.04)) * U
        k = np.linspace(0, 1, 11)[:, None]
        side = np.cross(d, FRONT) * (.16 * math.sin(i * 2.4 + lay))
        Q = p0 + (d * L * s * k * (1 - .15 * k) + A(0, back, 0) * L * k ** 1.6 + side * k ** 2 - UP * (.34 * L * k ** 2) * (1 - .8 * max(0, -cos(f_)))) * U
        add_lock(Q, np.tile(unit(FRONT * (.22, .35, .9)[lay] + d), (11, 1)), (.36, .33, .25)[lay], .080, TONES[(i * 5 + lay) % 4 if lay < 2 else 1 + i % 2], 900 + 50 * lay + i)

for i in range(17):                                                      # over the crown: long locks swept back from the brow, that close the mane behind the ruff
    e = (i - 8) / 8; x = .40 * e
    q = spline(np.array([(x * .8, -.16 + .14 * e ** 2, .50 - .10 * e ** 2), (x * 1.25, .22, .68 - .16 * e ** 2), (x * 1.75, .62, .38 - .10 * e ** 2), (x * 2.0, .84 - .1 * e ** 2, -.25), (x * 2.2, .96 - .12 * e ** 2, -.95 - .25 * (i % 3))]), 3)
    add_lock(HC + q * U, q - A(0, .1, -.1), .34, .080, TONES[(i * 3) % 4], 1200 + i)

# ---------------------------------------------------------------- the lion's skin: over the hips behind, its paws knotted in front, hind legs and tail hanging
def paw(p, d, n, r, bone):
    """A great paw at p, toes towards d, its back towards n."""
    d, n = unit(d), unit(n - unit(d) * (n @ unit(d))); s = np.cross(d, n)
    g = ball((r * U, r * 1.15 * U, r * .62 * U), 14, 8).aim(p, n, d); g.col[:, :3] = mix(H1, H2, smoothstep((g.v - p) @ n, -r * U * .4, r * U * .6)); m.add(g.use('skin'), bone)
    for i in (-1.5, -.5, .5, 1.5):
        q = p + (d * (.98 - .10 * abs(i)) + s * i * .46) * r * U
        g = ball((r * .29 * U, r * .42 * U, r * .34 * U), 8, 5).aim(q, n, d); g.col[:, :3] = rgb(H2); m.add(g.use('skin'), bone)
        g = petal(q + d * r * .34 * U, d - n * .35, n, r * .42 * U, r * .16 * U, 30, bud(6, 1, .7, .2), r * .12 * U, 0, 6).paint(IVORY); g.sharp = 181; m.add(g.use('bone'), bone)


m.belt(98.2, .17, .125, L0, G1, thick=.05, mat='skin')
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
g.w = ('map', pelt_w(g.v), 0); m.add(g)
for i in range(66):                                                      # fur: short locks, thick along the hem and down the spine
    if i < 40:
        a = -1.46 + 2.92 * i / 39; h = float(np.interp(a, a_, hem)); q0, L = h - .16, .34
    else:
        k = i - 40; a = (-.12, .12, 0)[k % 3] + rnd.uniform(-.03, .03); q0, L = .06 + .85 * k / 26, .36
    q = np.linspace(q0, q0 + L, 7)
    Q = pelt_pt(np.full(7, a) + rnd.uniform(-.10, .10) * np.linspace(0, 1, 7), q, .045 + .05 * np.linspace(0, 1, 7))
    N = Q - (pelt_pt(np.full(7, a), q, -.5))
    g = lock(Q, N, .20 * U, .05 * U, FUR[(i * 3) % 4 % 3], 2, i, .3, .4, .6, -.1); g.sharp = 181
    g.w = ('map', pelt_w(g.v), 0); m.add(g)
for q in (1, -1):                                                        # hind paws at the two points of the hem
    c = pelt_pt(np.array([q * .78]), np.array([1.62]), .03)[0]
    paw(c - UP * .10 * U, A(0, .15, -1), A(0, 1, .1), .135, PB[1])
Q = spline(np.array([pelt_pt(np.array([0.]), np.array([k]), o)[0] + V(x, 0, 0) for k, o, x in ((.85, .06, 0), (1.35, .14, .05), (1.85, .16, -.08), (2.30, .22, .06), (2.62, .36, .16))]), 5)
k = np.linspace(0, 1, len(Q)); g = tube(Q, U * (.075 - .030 * k), 10, 1, sharp=181); g.col[:, :3] = rgb(H1); g.w = ('map', pelt_w(g.v), 0); m.add(g.use('skin'))
for i in range(9):
    b0 = 2 * pi * i / 9; d = A(cos(b0) * .5, sin(b0) * .5, -1)
    g = lock(np.array([Q[-3] + d * [t * (1 - .6 * t), t * (1 - .6 * t), t] * .55 * U for t in np.linspace(0, 1, 8)]), A(cos(b0), sin(b0), 0), .17 * U, .06 * U, TONES[3], 2, i); g.sharp = 181
    m.add(g, PB[1])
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
strip(np.array([e + V(x, -.155 + .05 * abs(x) * 6, .01) for x in np.linspace(-.10, .10, 7)]), np.tile(FRONT, (7, 1)), .05, H0, 'skin', 'hips', t=.03)

m.shell(lambda c: lo((c.th - .34) * 38 if hasattr(c, 'th') else 73 - c.z, c.z - 50.5, c.leg), .085, lambda c: ramp([(0, D0), (1, D2)], (c.z - 50) / 24), G1, mat='metal', trim_r=.016, relax=10)
# ---- tassets: straps of leather with plates of bronze, short, down to the middle of the thigh
for q in (1, -1):
    n = 'thigh.L' if q > 0 else 'thigh.R'
    for a_, L in ((.50, 1.02), (.98, 1.10), (1.46, 1.06)):
        o = m.torso(np.array([q * a_]), 95.4, np.array([.125 * U]))[0]
        r_ = unit(A(q * sin(a_), -cos(a_), 0)); d = -UP + r_ * .24
        sq = (np.linspace(0, 1, 9), np.array([.94, 1, 1, 1, 1, 1, .98, .90, .55]))
        g = petal(o, d, r_, L * U, .47 * U, 8, sq, .055 * U, -.18, 14, 0); g.col[:, :3] = ramp([(0, L0), (1, L1)], g.t); g.tint(G1, smoothstep(np.abs(g.u), .86, .92)); g.sharp = 181
        m.add(g.use('skin'), n)
        for k in range(3):
            c = o + unit(d) * (.10 + .29 * k) * U + r_ * (.055 + .012 * k) * U
            g = petal(c, d, r_, .31 * U, .37 * U, 6, (np.linspace(0, 1, 7), np.array([.9, 1, 1, 1, .96, .82, .45])), .040 * U, -.2, 12, 0, .012 * U)
            g.col[:, :3] = ramp([(0, D0), (.6, D2), (1, G1)], g.t); g.sharp = 181
            m.add(g.use('metal'), n)

# ---------------------------------------------------------------- shoulders, arms, legs
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    m.pauldron(q, .60, (D0, D2), 3, G1, mat='metal', flat=.78)
    c = P['shoulder'] * [q, 1, 1]; e = unit(A(q * .62, -.55, .62))
    E_, W_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_)
    for i, (t, r) in enumerate(((.02, .215), (.0, .150))):               # elbow: two discs
        o_ = unit(A(q * .75, .65, 0) - d * (A(q * .75, .65, 0) @ d))
        if i == 0:
            m.add(turn_([(0, 0), (r, -.02), (r * 1.06, .03), (r * .8, .10), (0, .13)], 26).aim(E_ + o_ * .10 * U, o_, UP).paint(D2).use('metal'), 'fore' + n)
        else:
            cabochon(E_ + o_ * .215 * U, o_, .075, 'fore' + n)
m.shell(lambda c: lo((c.fo - .20) * 24, (.96 - c.fo) * 24, c.arm), .115, lambda c: ramp([(0, D2), (1, D0)], c.fo), G1, mat='metal', trim_r=.017, relax=10, lift=lambda c: .055 * smoothstep(c.fo, .60, .15))
m.shell(lambda c: lo((c.up - .70) * 29, (.22 - c.fo) * 24 + 40 * (c.up < .9), c.arm), .080, (L0, L1), G1, mat='skin', trim_r=.012, relax=5)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    for aa in (-.9, -.1):                                                # two ridges along the guard
        t_ = np.linspace(.30, .90, 12); Q = m.limb('fore' + n, t_, np.full(12, aa), (.160 - .03 * t_) * U); C0 = m.limb('fore' + n, t_, np.full(12, aa), 0)
        strip(Q, Q - C0, .040, (G0, G1), 'metal', 'fore' + n, t=.030)
m.shell(lambda c: lo((c.sh - .12) * 37 + 4.0 * leg_out(c), (.96 - c.sh) * 37, c.leg), .095, lambda c: ramp([(0, D2), (.5, D1), (1, D0)], c.sh), G1, mat='metal', trim_r=.018, relax=10, lift=lambda c: .040 * smoothstep(c.sh, .6, .1))
m.shoes(D1, L0, shaft=.50, trim=G1)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    kc = m.limb('shin' + n, np.array([.02]), np.array([0.]), np.array([.03 * U]))[0]
    m.add(turn_([(0, .12), (.10, .115), (.20, .075), (.265, .01), (.27, -.05), (.24, -.06)], 32).scale(1, 1.15, 1).aim(kc, FRONT + UP * .1, UP).paint(D2).use('metal'), 'shin' + n)
    m.add(ring(.262 * U, .020 * U, 34, 6).scale(1, 1.15, 1).aim(kc - FRONT * .02 * U, FRONT + UP * .1, UP).paint(G1).use('metal'), 'shin' + n)
    cabochon(kc + FRONT * .115 * U, FRONT + UP * .1, .095, 'shin' + n)
    dn = unit(P['ankle'] - P['knee']) * [q, 1, 1]
    t_ = np.linspace(.26, .88, 14); Q = m.limb('shin' + n, t_, np.zeros(14), (.128 - .02 * t_) * U); C0 = m.limb('shin' + n, t_, np.zeros(14), 0)
    Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
    g = strip(Q, Q - C0, .062, M1, 'gem', 'shin' + n, t=.035, sides=12)
    for aa in (.34, -.34):
        Q = m.limb('shin' + n, t_, aa * (1 - .3 * t_), (.121 - .02 * t_) * U); Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
        strip(Q, Q - C0, .017, G1, 'metal', 'shin' + n, t=.018, sides=6)

# ---------------------------------------------------------------- the blade: short, broad, leaf-shaped, of pale bronze
g_, ax_, pn_ = m.grip[-1]
side = np.cross(ax_, pn_)                                                # the flat of the blade looks along `side`; its edges along pn_
Bt = lambda x, y, z: g_ + side * x * U + pn_ * y * U + ax_ * z * U
m.add(rod(np.array([Bt(0, 0, -.34), Bt(0, 0, .30)]), .062 * U, 14).paint(L0).use('skin'), 'hand.R')
for z in np.linspace(-.28, .22, 6):
    m.add(ring(.064 * U, .010 * U, 18, 5).aim(Bt(0, 0, z), ax_, side).paint(G1).use('metal'), 'hand.R')
m.add(turn_([(0, -.17), (.08, -.15), (.125, -.07), (.115, .02), (.06, .05)], 20).aim(Bt(0, 0, -.40), ax_, side).paint(G1).use('metal'), 'hand.R')
g = sweep(np.array([Bt(0, y, .36 + .07 * (abs(y) / .30) ** 2) for y in np.linspace(-.30, .30, 13)]), ax_, .085 * U, .070 * U * (1 - .35 * np.abs(np.linspace(-1, 1, 13))), 0, 12); g.paint(G1); g.sharp = 181
m.add(g.use('metal'), 'hand.R')
cabochon(Bt(.075, 0, .36), side, .055, 'hand.R'); cabochon(Bt(-.075, 0, .36), -side, .055, 'hand.R')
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
m.add(g.use('metal'), 'hand.R')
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


slab(.004, 0, -.030, (D0, D1), (L0, L1), 'metal')
for k, r, col in ((.0, .024, G1), (.062, .0075, G2), (.098, .0045, G1)):   # the rim and two lines inside it
    O = outline(k); p, n = face_(O[:, 0], O[:, 1], np.full(len(O), -.010 if k == 0 else .002))
    g = cord(p, n, r, 1.0, True, None, col, 10 if k == 0 else 6); g.sharp = 181; m.add(g, 'shield')
O = outline(.034)
for i in range(0, len(O), 3):
    p, n = face_(O[i:i + 1, 0], O[i:i + 1, 1], np.array([.003])); rivet(p[0], n[0], .042, 'shield')
# the field of the lion: honey marble under a round arch
ZC, FW = .83, .285
t = np.linspace(0, pi, 21)
FIELD = np.vstack([[(-FW, .50)], [(FW, .50)], np.stack([FW * cos(t), .88 + FW * sin(t)], 1)])
fld = lambda k: np.vstack([[(-FW + k, .50 + k)], [(FW - k, .50 + k)], np.stack([(FW - k) * cos(t), .88 + (FW - k) * sin(t)], 1)])
xg, zg = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(0, 1, 26), indexing='ij')
zt = .88 + np.sqrt(np.maximum(FW ** 2 - (xg * FW) ** 2, 0)); p, n = face_(xg * FW, .50 + (zt - .50) * zg, np.full(xg.shape, .003))
g = Geo(p.reshape(-1, 3), [(i * 26 + j, (i + 1) * 26 + j, (i + 1) * 26 + j + 1, i * 26 + j + 1) for i in range(16) for j in range(25)], None, 'gem', 181)
if g.normals()[8 * 26 + 12] @ FRONT < 0:
    g.f = [q[::-1] for q in g.f]
m.add(marble(g, 2), 'shield')
FL = np.vstack([fld(0), fld(0)[:1]])
for k, r in ((-.004, .0125), (.024, .0045)):
    O = fld(k); O = np.concatenate([np.linspace(O[i], O[(i + 1) % len(O)], 6 if i < 2 or i == len(O) - 1 else 2)[:-1] for i in range(len(O))])
    p, n = face_(O[:, 0], O[:, 1], np.full(len(O), .004)); g = cord(p, n, r, .9, True, None, G1 if k < 0 else G0, 8 if k < 0 else 6); g.sharp = 181; m.add(g, 'shield')

# ---- the lion, in profile, calm, looking out towards his master's sword
LS, LC = .98, np.array([-.030, .865])
lp = lambda q: LC + np.asarray(q, float) * LS
HEAD = lp([(.035, .172), (-.025, .172), (-.085, .150), (-.118, .118), (-.132, .092), (-.165, .070), (-.205, .047), (-.236, .036), (-.250, .018), (-.248, -.006), (-.238, -.022), (-.240, -.044), (-.232, -.066),
           (-.222, -.090), (-.200, -.116), (-.165, -.126), (-.120, -.116), (-.070, -.112), (-.015, -.108), (.045, -.080), (.080, -.020), (.090, .060), (.075, .130)])
HEAD = spline(np.vstack([HEAD, HEAD[:1]]), 3)[:-1]


def mlock(r0, a, L, w, bend, lift, tone_):
    """A lock of the lion's mane in relief: from the edge of the head outwards, curling down."""
    c = lp((.000, .020)); p0 = c + r0 * np.array([cos(a), sin(a)])
    k = np.linspace(0, 1, 8); an = a - bend * k
    q = np.vstack([[0, 0], np.cumsum(np.stack([cos(an), sin(an)], 1)[:-1] * L / 7, 0)]) + p0
    q[:, 0] = np.clip(q[:, 0], -WD + .07, WD - .07)
    p, n = face_(q[:, 0], q[:, 1], np.full(8, lift))
    g = sweep(p, n, w * np.sqrt(np.clip(1 - k ** 2.4, .003, 1)) * (.65 + .35 * sin(pi * np.minimum(k * 1.6, 1) * .5)), .016 * (1 - .5 * k), 0, 6)
    g.col[:, :3] = ramp([(0, D1), (.35, tone_), (1, G2)], g.t); g.tint(D1, (~g.top) * .8); g.sharp = 181
    m.add(g.use('metal'), 'shield')


for lay, (r0, L, n, a0, a1, w) in enumerate(((.150, .185, 17, 2.02, -1.95, .029), (.115, .165, 15, 1.92, -1.75, .028), (.082, .130, 12, 1.80, -1.45, .026))):
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        mlock(r0 * LS, a, L * LS * (1 + .16 * math.sin(i * 2.3 + lay)), w, .75 + .25 * math.sin(i * 1.7), .008 + .010 * lay, G1 if (i + lay) % 2 else '#c07a34')
relief(HEAD, .046, (D2, G0, G1, G1, G2), .010, c=lp((-.075, .020)), levels=(1, .965, .90, .78, .60, .34), power=2.4)
relief(lp([(-.040, -.030), (-.005, .040), (.045, .055), (.075, .010), (.055, -.055), (.005, -.075)]), .014, (G0, G1, G2), .045)      # cheek
relief(lp([(-.250, .022), (-.225, .038), (-.196, .030), (-.205, .004), (-.232, -.006), (-.250, .000)]), .016, (D0, D0, D1), .022)      # nose
relief(lp([(-.236, -.030), (-.196, -.006), (-.150, -.012), (-.130, -.046), (-.165, -.066), (-.215, -.060)]), .016, (G0, G1, G2), .030)      # muzzle
line(lp([(-.238, -.056), (-.205, -.064), (-.165, -.074), (-.128, -.086)]), .0042, D0, .050, res=4, taper=True)      # the closed mouth
line(lp([(-.205, .062), (-.160, .088), (-.120, .104), (-.080, .100), (-.052, .084)]), .0105, G2, .044, res=4, taper=True)      # brow
line(lp([(-.215, .040), (-.170, .058), (-.135, .064)]), .0060, G1, .046, res=4, taper=True)
relief(lp([(-.138, .072), (-.112, .088), (-.080, .080), (-.062, .064), (-.092, .058), (-.120, .060)]), .010, (D0, D0, D0), .048)      # the eye
relief(lp([(-.122, .072), (-.108, .081), (-.090, .074), (-.106, .064)]), .010, (GL, GL1), .055, mat='glow:' + GL)
relief(lp([(.018, .112), (.010, .165), (.040, .205), (.078, .185), (.078, .130), (.050, .102)]), .022, (G0, G1, G2), .040)      # ear
relief(lp([(.030, .124), (.026, .160), (.044, .182), (.062, .168), (.060, .134)]), .004, (D0, D1), .060)
for i, (x, z) in enumerate(((-.205, -.030), (-.188, -.038), (-.170, -.030), (-.196, -.048))):
    p, n = face_(np.array([lp((x, z))[0]]), np.array([lp((x, z))[1]]), np.array([.046])); m.add(ball(.0038, 6, 4).move(*p[0]).paint(D0).use('metal'), 'shield')

# ---- laurel up both sides, a line of keys on top, a band of small warriors below
for q in (1, -1):
    st = np.stack([q * (.352 + .010 * sin(np.linspace(0, 6, 20))), np.linspace(.47, 1.22, 20)], 1); line(st, .0052, G1, .004)
    for i in range(11):
        z = .50 + .064 * i
        for s_ in (1, -1):
            d = np.array([s_ * .62, .80]); d /= np.hypot(*d); e = np.array([-d[1], d[0]]); c = np.array([q * .352 + s_ * .003, z + (.02 if s_ > 0 else 0)])
            relief([c + d * a * .066 + e * b * .0125 for a, b in ((0, .2), (.3, .9), (.6, .9), (1, 0), (.6, -.9), (.3, -.9), (0, -.2))], .010, (G0, G1, G2), .002, levels=(1, .7), power=1.4)
key = []
for i in range(9):
    x = -.324 + .072 * i; key += [(x, 1.232), (x, 1.292), (x + .054, 1.292), (x + .054, 1.252), (x + .028, 1.252), (x + .028, 1.270)] if i % 2 == 0 else [(x, 1.232), (x, 1.292), (x + .054, 1.292), (x + .054, 1.252), (x + .028, 1.252), (x + .028, 1.270)]
for i in range(9):
    q = np.array(key[i * 6:i * 6 + 6]); line(np.concatenate([np.linspace(q[j], q[j + 1], 3)[:-1] for j in range(5)] + [q[-1:]]), .0055, G1, .003)
for z in (1.215, 1.312, .435, .168):
    line([(x, z) for x in np.linspace(-.352, .352, 17)], .0060, G1, .003)
ell = lambda x, z, a, b, r=0.0, n=9: [(x + a * cos(t) * cos(r) - b * sin(t) * sin(r), z + a * cos(t) * sin(r) + b * sin(t) * cos(r)) for t in np.linspace(0, 2 * pi, n, endpoint=False)]
for i in range(8):                                                       # they march out, shield on arm, spear on shoulder
    x = -.300 + .0865 * i; st = .012 * (-1) ** i
    for O, h, c in ((ell(x + .016 + st, .222, .0085, .040, .30 + st * 4), .008, (G0, G1)), (ell(x - .012 - st, .222, .0085, .040, -.28 - st * 4), .008, (G0, G1)), (ell(x, .294, .021, .046), .011, (G0, G1, G2)),
                    (ell(x - .004, .362, .0155, .0185), .012, (G0, G1, G2)), (ell(x + .008, .384, .024, .0075, .35), .012, (D2, G1)), (ell(x - .016, .298, .028, .030, 0, 12), .020, (G0, G1, G2))):
        relief(O, h, c, .002, levels=(1, .7), power=1.6)
    line([(x + .030, .195), (x - .012, .422)], .0028, G2, .012)

# ---- behind: leather boards, straps with rivets, the grip
bk = lambda x, z, o: face_(np.array([x]), np.array([z]), np.array([-.030 - o]))[0][0]
for z in (.30, .72, 1.12):
    Q = np.array([bk(x, z, .012) for x in np.linspace(-.40, .40, 13)]); g = sweep(Q, A(0, 1, 0), .034, .012, 0, 10); g.paint(D2); g.sharp = 181; m.add(g.use('metal'), 'shield')
    for x in np.linspace(-.36, .36, 7):
        rivet(bk(x, z, .022), A(0, 1, 0), .05, 'shield')
for x in (-.22, .22):
    Q = np.array([bk(x, z, .006) for z in np.linspace(.10, 1.30, 13)]); g = sweep(Q, A(0, 1, 0), .026, .008, 0, 8); g.paint(L1); g.sharp = 181; m.add(g.use('skin'), 'shield')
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
C0, C1, C2 = '#fffaf0', '#ffdf8a', '#e8922c'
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


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if not g.fx and list(g.w[1])[0][:2] != 'fx' and k > 560 and g.sharp != 181:
            slim(g, int(k * dict(metal=(.09 if list(g.w[1])[0][:5] == 'upper' else .22), skin=.20).get(g.mat, .36 if k > 1650 else .42)))
    return _obj(name, parts)


m._make_object = _lean

CARD = dict(clip='attack', frame=32, yaw=30, pitch=6, zoom=1.14, shift=(.03, 0))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [(((0, 0, 3.4 * U), 9 * U), y_, p_) for y_, p_ in ((-135, 58), (45, 58), (180, 12), (90, 5))], 'idle', 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.preview(sys.argv[1], (((A(0, 0, 3.4 * U), 8.4 * U), 15, 4), ((A(0, 0, 3.4 * U), 8.4 * U), 180, 14), ((HC, 3.4 * U), 20, 0), ((A(.45, 0, .75), 1.7), 25, 4)), 'idle', 0, size=700)
    else:
        m.finish(card=CARD, soft=1, ao_tint='#3a1a0a', ao=0 if '--draft' in sys.argv else .5)

"""Candelorn, Keeper of the Last Candle: a tall mage in a heavy violet coat. A cape of poured wax lies over the shoulders and runs down in long smooth
drops, small candles still burn on it, and in the high collar there is no face, only a calm candle flame. The staff is a candelabrum of five arms.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk
from mathutils.bvhtree import BVHTree as _BVH

DRAFT = '--draft' in sys.argv


class Keeper(Human):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Keeper('candelorn', 'Candelorn, Keeper of the Last Candle', H=1.84, heads=7.7, build='m', attribute='FIRE', type='Spellcaster', level=4, atk=1700, defense=1500,
           range='ranged', deck='Magician', role='small', accent='#ffb75a',
           lore='When the great archive went dark he was asked to guard one candle until morning. '
                'Morning has not been declared, and he has long since run out of everything but patience.')
m.budget = 120000
U, P_ = m.U, m.P
V0, V1, V2, V3 = '#241052', '#472391', '#6f42c0', '#a886ea'              # violet, dark to light
W0, W1, W2, W3 = '#cf9570', '#f0c795', '#fde7bd', '#fff7e0'              # poured wax, shade to light
G0, G1, G2 = '#a8761c', '#f2c14e', '#ffe39a'
INK, SEAL = '#1b1036', '#b3322c'
F0, F1, F2, F3 = '#5a3cc8', '#ff7a1e', '#ffc04a', '#fff6cf'              # a flame: blue foot, orange, yellow, white
GF = 'glow:#ffb648'

m.hands(left=20, right=222, spread=.25)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .195 * U, _a, _p)

# ================================================================ helpers
arcp = lambda cx, cy, r, a0, a1, n=12, ry=None: [(cx + r * cos(math.radians(a)), cy + (ry or r) * sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
astro = lambda r, n=32, e=2.4: np.array([(r * np.sign(cos(x)) * abs(cos(x)) ** e, r * np.sign(sin(x)) * abs(sin(x)) ** e) for x in np.linspace(0, 2 * pi, n, endpoint=False)])
_flat0 = flat


def flat(*a, **kw):
    g = _flat0(*a, **kw)
    g.sharp = 180
    return g


def gem(p, n, r, col, bone, up=None, tall=1.0, rim=True):
    """A round stone in a rolled gold ring."""
    R = r * U
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    if rim:
        m.add(ring(R * 1.12, R * .24, 28, 8, sharp=180).scale(1, tall, 1).aim(p + n * R * .06, n, up).paint(G1).use('metal'), bone)
    g = ball((R, R * tall, R * .62), 22, 11).grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .5)), 'y')
    m.add(g.aim(p, n, up).use('bone'), bone)


def line(S, pts, off=.03, r=.009, col=G1, back=False, mirror=False, ends=.25, n=None, mat='metal', bone=None):
    """Fine raised line work on the body or a head cover, thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 1.7, 14, 60))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [S.spot(sx * x + .017, z + .011, back) for x, _, z in Q]
        h = [x for x in h if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), .8, False, Wt, col, 6, mat)
        m.add(g, bone) if bone else m._put(g, g.cordw)


def cloth_(g):
    """A garment that can be embroidered: its surface, its weights, its nearest points."""
    t = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        t.insert(v, i)
    t.balance()
    return _BVH.FromPolygons([tuple(v) for v in g.v], g.f), {k: np.broadcast_to(v, len(g.v)) for k, v in g.w[1].items()}, t


def stitch(on, a0, z0, pts, r, off=.008, closed=False, col=G1, sides=4, mat='metal', solid=False):
    """Embroidery on hanging cloth: pts (across, up) in heads round the angle a0 at the height z0 (heads above the ground)."""
    P, N, I = [], [], []
    sb, sw, st = on
    r_, t_ = A(sin(a0), -cos(a0), 0), A(cos(a0), sin(a0), 0)
    for x, y in pts:
        o = A(0, P_['hips'][1], (z0 + y) * U) + t_ * x * U
        h_, n_, _, _ = sb.ray_cast(Vector(o + r_ * 2.6 * U), Vector(-r_))
        if h_ is None or (np.array(h_) - o) @ r_ < .15 * U:
            continue
        n_ = np.array(n_); n_ = n_ if n_ @ r_ > 0 else -n_
        P.append(np.array(h_)); N.append(n_); I.append(st.find(h_)[1])
    if len(P) < 5:
        print('  a line misses the cloth', a0, z0); return
    P, N, I = np.array(P), np.array(N), np.array(I)
    for _ in range(3):
        N[1:-1] = (N[:-2] + N[1:-1] + N[2:]) / 3
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    k_ = np.linspace(0, 1, len(P))
    if solid:                                                            # a filled shape: a thin pillow
        c0 = P.mean(0); n0 = unit(N.mean(0)); k = len(P)
        R = [P - N * .004 * U, P + N * off * U, c0 + (P - c0) * .55 + n0 * (off + .012) * U]
        g = _hk._stitch(R, True, 180); J = np.concatenate([np.tile(I, 3), [st.find(c0)[1]] * 2])
        g.paint(col).use(mat)
    else:
        g = cord(P + N * off * U, N, r * U * (1 if closed else np.minimum(1, .35 + 5 * np.minimum(k_, 1 - k_))), .8, closed, None, col, sides, mat)
        J = np.repeat(I, sides)
        J = J if closed else np.concatenate([J, I[[0, -1]]])
    g.w = ('map', {k: v[J] for k, v in sw.items()}, 0)
    m.add(g)


def tendril(cx, cy, R0, tn, fl, coils=1.2, tail=1.5, n=16):
    b_ = np.linspace(0, 2 * pi * coils, n); rr_ = R0 * (.10 + .90 * (b_ / b_[-1]) ** 1.2); an = math.radians(tn) + fl * (b_ - b_[-1])
    P = [(cx + r * cos(w), cy + r * sin(w)) for r, w in zip(rr_, an)]
    e, d, o = np.array(P[-1]), np.array([-sin(an[-1]), cos(an[-1])]) * fl, np.array([cos(an[-1]), sin(an[-1])])
    return P + [tuple(e + d * R0 * k + o * R0 * .4 * k * k) for k in np.linspace(.3, tail, 5)]


def flame(L, R, seg=16, n=13, lean=.10):
    """A calm candle flame standing on the origin: a drop that swells low and ends in a long soft point. L high, R its radius."""
    t = np.linspace(0, 1, n)
    r = R * pchip((0, .10, .30, .55, .80, 1), (.30, .72, 1.0, .72, .28, .0), t)
    rows = [np.array([[lean * L * .3, 0, L]]) if i == n - 1 else np.stack([r[i] * cos(a) + lean * L * .3 * t[i] ** 2, r[i] * sin(a), np.full(seg, L * t[i])], 1) for i in range(n) for a in [np.linspace(0, 2 * pi, seg, endpoint=False)]]
    g = _hk._stitch(rows, True, 180)
    z = np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp([(0, F0), (.10, '#c85a50'), (.22, F2), (.42, F3), (.66, F2), (1, F1)], z)
    return g


def waxstick(r, h, seed=0, drips=5, seg=26):
    seg = int(seg * 1.4)
    """A candle: a column of wax with a melted rim and a few drops that ran down. Stands on the origin, h high."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    at_ = 2 * pi * (np.arange(drips) + rnd.uniform(-.25, .25, drips)) / drips
    ln = rnd.uniform(.35, .85, drips)
    rows = []
    for q in (0, .15, .30, .45, .60, .74, .86, .95, 1.0):
        d = np.zeros(seg)
        for c, l in zip(at_, ln):
            w = np.exp(-(((a - c + pi) % (2 * pi) - pi) / .30) ** 2)
            d += w * smoothstep(q, 1 - l - .10, 1 - l + .04) * (1 + .5 * np.exp(-((q - (1 - l + .06)) / .07) ** 2))
        rr = r * (1 + .17 * d + .06 * smoothstep(q, .86, 1))
        rows.append(np.stack([rr * cos(a), rr * sin(a), np.full(seg, h * q)], 1))
    rows.append(np.stack([.80 * r * cos(a), .80 * r * sin(a), np.full(seg, h * 1.0 + r * .05)], 1))
    rows.append(np.stack([.55 * r * cos(a), .55 * r * sin(a), np.full(seg, h - r * .10)], 1))
    g = _hk._stitch(rows, True, 180)
    z = np.clip(g.v[:, 2] / h, 0, 1)
    g.col[:, :3] = ramp([(0, W1), (.55, W2), (.9, W3), (1, '#ffe3a6')], z)
    return g.use('bone')


wick = lambda r, h: tube([(0, 0, 0), (0, 0, h * .6), (h * .18, 0, h)], r, 6, 2, sharp=180).paint('#2a1712').use('skin')


def seal(R, seed=1):
    """A stamped wax seal looking along +Z: a soft uneven rim, a flame in the middle."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, 30, endpoint=False)
    k = 1 + .07 * sin(a * 3 + rnd.uniform(0, 6)) + .05 * sin(a * 5 + rnd.uniform(0, 6))
    rows = [np.stack([R * q * (1 + (k - 1) * q) * cos(a), R * q * (1 + (k - 1) * q) * sin(a), np.full(30, R * z)], 1) for q, z in ((.96, -.06), (1.0, .06), (.93, .20), (.80, .22), (.72, .13), (.35, .13))]
    g = _hk._stitch(rows, True, 180).paint(SEAL)
    g.tint('#e0604a', smoothstep(np.hypot(g.v[:, 0], g.v[:, 1]) / R, .74, .90) * .55)
    o = np.array([(0, .52), (.17, .16), (.21, -.10), (.13, -.34), (0, -.42), (-.13, -.34), (-.21, -.10), (-.12, .14)])
    o = spline(np.vstack([o, o[:1]]), 3)[:-1] * R
    f = flat(o, .10 * R, .10 * R, 2).rot(-90, 0, 0).move(0, 0, R * .10).paint('#f08a62')
    return g.use('bone'), f.use('bone')


# ================================================================ coat: one heavy form, boots under it
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 134), .006, INK, None, mat='skin', relax=1)
m.shoes(V0, INK)
for p in m.parts:
    if sum(len(x) - 2 for x in p.f) > 2500:
        p.decimate(1500)
m.shell(lambda c: lo((c.th - .55) * 40, (1.02 - c.sh) * 37, c.leg), .030, lambda c: ramp([(0, V1), (1, V0)], c.sh), None, mat='skin', relax=6)
coat = lambda c: lo(c.z - 96, 139 - c.z, hi(c.trunk, c.arm) + 2, (.86 - c.fo) * 24 + 30 * (c.arm < -2))
m.shell(coat, .050, lambda c: ramp([(0, V0), (.55, V1), (1, V2)], np.where(c.arm > 0, 1 - .75 * c.ar, (c.z - 92) / 44)), None, mat='cloth', relax=12, lift=lambda c: .04 * smoothstep(c.fo, -.2, .7) * (c.arm > -2))
m.shell(lambda c: lo((c.fo - .55) * 24, (.98 - c.fo) * 24, c.arm), .085, lambda c: ramp([(0, V3), (1, V1)], (c.fo - .5) / .5), G1, mat='cloth', relax=6, trim_r=.013, lift=lambda c: .07 * smoothstep(c.fo, .92, .58))
m.shell(lambda c: lo(c.hand, (c.fo - .92) * 24), .014, lambda c: ramp([(0, V0), (1, '#5a3a9c')], 1.9 - c.fo), None, mat='skin', relax=1)
for i, z in enumerate((104.5, 108.5, 112.5, 116.5)):                      # braid across the breast, a button at each end
    line(m, [(.6, z + .3), (3.4, z - .5), (6.8 + .5 * i, z + .9)], off=.092, r=.0125, mirror=True)
    for x in (.0, 7.4 + .5 * i, -7.4 - .5 * i):
        p, n, w = m.spot(x + .01, z + (.2 if x == 0 else 1.1))
        m.stick(ball((.036 * U, .036 * U, .022 * U), 14, 8).paint(G2).use('metal'), (p + n * .085 * U, n, w))
for k_ in (.10, .20):
    m.seam(lambda c, k_=k_: (c.fo - k_) * 24, lambda c: c.arm + 1, .098, G1, .009)
HEM = lambda a: 1.0 + .05 * float(smoothstep(abs(a), .6, 2.6))
m.skirt(101, 4.02, 1.18, gap=.62, pleats=7, col=(V0, V2), inside=V0, off=.060, deep=.070, nb=12, seg=85, hem=HEM)
_skirt = next(p for p in m.parts[::-1] if p.mat == 'cloth' and p.w[0] == 'map' and 'sk0' in p.w[1])
over = cloth_(_skirt)
for a0 in (.62, -.62, 1.36, -1.36, 2.10, -2.10, 2.84, -2.84):              # a row of flames above the hem
    o = np.array([(0, .34), (.085, .10), (.115, -.06), (.07, -.20), (0, -.25), (-.07, -.20), (-.115, -.06), (-.06, .09)])
    stitch(over, a0, 1.34, spline(np.vstack([o, o[:1]]), 2)[:-1] * 1.0, .01, off=.012, solid=True, col=G2)
    stitch(over, a0, 1.34, [(-.27, .30), (-.20, .02), (-.10, -.26), (.0, -.36), (.10, -.26), (.20, .02), (.27, .30)], .013)
    stitch(over, a0, 1.34, tendril(.0, .62, .075, -90, 1, tail=1.0, n=12), .010)
stitch(over, pi, 2.45, arcp(0, 0, .50, 0, 358, 36), .017); stitch(over, pi, 2.45, arcp(0, 0, .42, 0, 358, 32), .010)      # his sign on the back
o = np.array([(0, .36), (.10, .12), (.15, -.06), (.10, -.22), (0, -.28), (-.10, -.22), (-.15, -.06), (-.08, .10)])
stitch(over, pi, 2.45, spline(np.vstack([o, o[:1]]), 3)[:-1], .01, off=.014, solid=True, col=G2)
for q in (1, -1):
    stitch(over, pi, 2.45, tendril(q * .30, -.72, .12, 100, -q, tail=1.8), .012); stitch(over, pi, 2.45, tendril(q * .26, .70, .09, -90, q, tail=1.4), .011)
    for a0 in (1.36, 2.10):                                              # long lines that follow the folds
        stitch(over, q * a0, 2.75, [(0, y) for y in np.linspace(-.62, .75, 14)], .010)
m.panel(0, 100.6, 3.55, .58, (V1, V2), inside=V0, off=.12, flare=1.05, tip=.35)
_front = cloth_(next(p for p in m.parts[::-1] if p.mat == 'cloth'))
m.belt(101.4, .19, .080, INK, tilt=0, thick=.036)
fb = m.torso(np.zeros(1), 101.4, np.array([.215 * U]))[0]
for g in seal(.155 * U, 3):
    m.add(g.aim(fb, FRONT, UP), 'hips')
m.add(ring(.185 * U, .024 * U, 32, 8, sharp=180).aim(fb - FRONT * .01 * U, FRONT, UP).paint(G1).use('metal'), 'hips')
for z in (3.85, 3.25, 2.65):                                             # three seals down the coat
    b = _front[0].ray_cast(Vector((0, -2, z * U)), Vector((0, 1, 0)))
    if b[0] is None:
        print('  a line misses the cloth: seal', z); continue
    J = _front[2].find(b[0])[1]; n = np.array(b[1]); n = n if n[1] < 0 else -n
    for g in seal(.115 * U, int(z * 10)):
        g = g.aim(np.array(b[0]) + n * .012 * U, n, UP)
        g.w = ('map', {k: np.full(len(g.v), v[J]) for k, v in _front[1].items()}, 0)
        m.add(g)
# the snuffer on its chain at the left hip
hp = m.torso(np.array([.98]), 100.6, np.array([.16 * U]))[0]
sd = unit(A(sin(.98), -cos(.98), 0) * .62 - UP)                          # it lies on the slope of the coat
m.bone('snuff', hp, hp + sd * .5 * U, 'hips')
m.soft.append(dict(bones=['snuff'], w=.35, gain=.8, amp=3.0, phase=.7, most=30))
for i in range(5):
    m.add(ring(.040 * U, .011 * U, 12, 5, sharp=180).scale(1, 1.4, 1).aim(hp + sd * (.05 + .095 * i) * U, (1, 0, 0) if i % 2 else (0, 1, 0), UP).paint(G1).use('metal'), 'snuff')
q0 = hp + sd * .56 * U
m.add(lathe([(.02 * U, 0), (.045 * U, -.03 * U), (.05 * U, -.10 * U), (.10 * U, -.24 * U), (.155 * U, -.36 * U), (.172 * U, -.37 * U), (.165 * U, -.40 * U), (.145 * U, -.39 * U), (.09 * U, -.25 * U), (0, -.12 * U)], 26, 2, 180).aim(q0, -sd, FRONT).grad(G0, G2).use('metal'), 'snuff')

# ================================================================ the cape of wax: poured over the shoulders, a rim of long drops
zc_ = lambda z: m.M(A(0, 0, z / 100))[2]
NK = P_['neck']
rnd = np.random.default_rng(11)
ND = 17
DA = 2 * pi * (np.arange(ND) + rnd.uniform(-.20, .20, ND)) / ND           # where the drops hang
DL = np.array([.30, .62, .20, .75, .42, .95, .35, .70, 1.05, .45, .85, .30, .80, .50, .22, .66, .40])
adiff = lambda a, b: (a - b + pi) % (2 * pi) - pi


def drops(a, w=.125):
    """How much of a drop there is at the angle a, and how long it is."""
    d = np.array([np.exp(-np.abs(adiff(a, c) / w) ** 3.6) for c in DA])
    return d.max(0), (d * DL.reshape((-1,) + (1,) * np.ndim(a))).max(0)


def waxpt(a, q, o=0.0):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    s_, c_ = sin(a), cos(a)
    m_, l_ = drops(a)
    side = np.abs(s_) ** 1.5; back = np.maximum(-c_, 0) ** 1.2
    L = (.42 + .62 * side + 1.35 * back + l_ * (.55 + .45 * back)) * U
    over = smoothstep(q, 0, .30); down = np.maximum(q - .20, 0) / .80
    rx = .36 + .86 * over ** .8 + .30 * down * side
    ry = .36 + np.where(c_ > 0, .42, .40) * over ** .8 + np.where(c_ > 0, .24, .52) * down
    ridge = .040 * m_ * smoothstep(q, .30, .62) + .030 * sin(a * 6 + .8) * smoothstep(q, .1, .5)
    x = s_ * (rx + ridge) * U + s_ * o
    y = NK[1] - .02 * U - c_ * (ry + ridge) * U - c_ * o
    z = zc_(139.4) - .26 * U * over ** 1.3 * (1 - .10 * np.abs(s_)) - down ** 1.05 * L + o * .3 * (q < .3)
    return np.stack([x, y, z], -1)


def waxn(a, q):
    e = 2e-3
    n = np.cross(waxpt(a + e, q) - waxpt(a - e, q), waxpt(a, np.minimum(q + e, 1)) - waxpt(a, np.maximum(q - e, 0)))
    n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
    out_ = np.stack([sin(a), -cos(a), 0 * a + .6], -1)
    return n * np.sign((n * out_).sum(-1, keepdims=True))


CN = 8
CB = np.array([2 * pi * i / CN for i in range(CN)])
for i, a_ in enumerate(CB):
    p_ = [waxpt(a_, q) for q in (.30, .62, 1.0)]
    m.bone(f'wx{i}', p_[0], p_[1], 'chest'); m.bone(f'wx{i}b', p_[1], p_[2], f'wx{i}')
    m.soft.append(dict(bones=[f'wx{i}', f'wx{i}b'], w=.50, gain=.30, amp=.8, phase=-a_, axis=(cos(a_), sin(a_), 0), most=18))


def waxw(a, q):
    f = (np.asarray(a) / (2 * pi) * CN) % CN
    j, r = f.astype(int) % CN, smoothstep(f % 1)
    u, u2 = smoothstep(q, .16, .42), smoothstep(q, .45, .78)
    w = {'chest': 1 - u}
    for i in range(CN):
        h = (j == i) * (1 - r) + ((j + 1) % CN == i) * r
        w[f'wx{i}'] = u * (1 - u2) * h; w[f'wx{i}b'] = u * u2 * h
    return w


na = 170
ca = np.linspace(0, 2 * pi, na, endpoint=False)
oq = np.concatenate([np.linspace(0, .30, 6)[:-1], np.linspace(.30, .80, 7), [.86, .90, .935, .965, .985, 1.0]])
iq = np.array([.97, .80, .55, .30, .10])
dm = drops(ca)[0]


def waxth(q):
    """Half the thickness: thin on the shoulder, a round bead at the end of every drop."""
    b = np.exp(-((q - .93) / .060) ** 2)
    k = math.sqrt(max(1 - max(q - .935, 0) ** 2 / .0655 ** 2, .03))
    return U * (.028 + (.016 + .070 * dm) * b) * k


rows = [waxpt(ca, np.full(na, q)) + waxn(ca, np.full(na, q)) * waxth(q)[:, None] for q in oq]
rows += [waxpt(ca, np.full(na, q)) - waxn(ca, np.full(na, q)) * np.minimum(waxth(q), .045 * U)[:, None] for q in iq]
g = _hk._stitch(rows, False, 180)
qq = np.repeat(np.concatenate([oq, iq]), na); aa = np.tile(ca, len(oq) + len(iq)); outer = np.arange(len(g.v)) < len(oq) * na
dd = np.tile(dm, len(oq) + len(iq))
g.col[:, :3] = ramp([(0, W0), (.35, W1), (.70, W2), (1, W3)], np.clip(.52 + .30 * dd * smoothstep(qq, .25, .6) - .30 * (1 - dd) * smoothstep(qq, .35, .9) + .34 * smoothstep(qq, .30, .0) + .12 * sin(aa * 6 + .8) + .25 * dd * np.exp(-((qq - .94) / .05) ** 2), 0, 1))
g.col[~outer, :3] = rgb(W1)
g.w = ('map', waxw(aa, qq), 0)
m.add(g.use('bone'))
# a second pour round the neck, shorter and rounder
D2 = 2 * pi * (np.arange(9) + rnd.uniform(-.2, .2, 9)) / 9; L2 = np.array([.30, .12, .40, .20, .36, .14, .42, .18, .26])
ca2 = np.linspace(0, 2 * pi, 80, endpoint=False)
d2 = np.array([np.exp(-np.abs(adiff(ca2, c) / .17) ** 2.4) for c in D2]); m2, l2 = d2.max(0), (d2 * L2[:, None]).max(0)
rows = []
for q, th in ((0, .02), (.20, .05), (.45, .055), (.70, .055), (.88, .075), (.97, .065), (1.0, .02), (.90, -.02), (.55, -.03)):
    qw = .30 * q * (.62 + 1.0 * l2) + .02
    rows.append(waxpt(ca2, qw) + waxn(ca2, qw) * ((.026 + max(th, 0) * (1 + .5 * m2 * q)) * U if th > 0 else th * U * np.ones(80))[:, None])
g = _hk._stitch(rows, False, 180)
qr = np.repeat(np.linspace(0, 1, 9), 80)
g.col[:, :3] = ramp([(0, '#ffe9c0'), (.5, W3), (1, W2)], qr)
m.add(g.use('bone'), 'chest')
# small candles that burn on the shoulders
SF = []
for i, (a0, q0, r, h) in enumerate(((1.35, .20, .092, .46), (1.95, .235, .075, .30), (-1.45, .205, .085, .34), (-2.05, .24, .100, .54), (.88, .24, .066, .22))):
    p, n = waxpt(a0, q0), waxn(np.array([a0]), np.array([q0]))[0]
    ax = unit(n * .25 + UP)
    o = p - ax * .03 * U
    m.add(waxstick(r * U, h * U, 20 + i, 4, 18).aim(o, ax, FRONT), 'chest')
    m.add(lathe([(r * 1.55 * U, -.01 * U), (r * 1.45 * U, .04 * U), (r * 1.10 * U, .075 * U), (r * .9 * U, .10 * U)], 18, 2, 180).aim(p, ax, FRONT).paint(W2).use('bone'), 'chest')
    t = o + ax * h * U
    m.add(wick(.010 * U, .07 * U).aim(t - ax * .01 * U, ax, FRONT), 'chest')
    b = m.bone(f'sf{i}', t + ax * .02 * U, t + ax * .2 * U, 'chest')
    L_ = (.26 + .10 * h) * U
    m.add(flame(L_, L_ * .27, 14, 12).aim(t + ax * .03 * U, ax, FRONT).use(GF), b)
    SF.append(b)

# ================================================================ the high collar, the candle in it, and the flame
CA, HC = np.linspace(0, 2 * pi, 65)[:-1], m.HC


def collar(a, k, o=0.0):
    """k 0 at the neck .. 1 at the edge; low and open in front, high behind, two soft points at the sides."""
    b = .5 - .5 * cos(a)
    h = (.34 + .82 * b ** .8 + .30 * np.exp(-((np.abs(adiff(a, 0)) - 2.05) / .34) ** 2)) * U
    r = (.33 + (.22 + .26 * b) * k ** 1.25) * U + o
    return np.stack([sin(a) * r * 1.12, NK[1] - .02 * U - cos(a) * r * (.95 + .10 * b), zc_(139.0) + h * k - .10 * U], -1)


ks = np.linspace(0, 1, 9)
rows = [collar(CA, k, .022 * U) for k in ks] + [collar(CA, 1.02, 0)] + [collar(CA, k, -.022 * U) for k in ks[::-1]]
g = _hk._stitch(rows, False, 180)
kk = np.repeat(np.concatenate([ks, [1], ks[::-1]]), 64); out_ = np.arange(len(g.v)) < 9 * 64
g.col[:, :3] = np.where(out_[:, None], ramp([(0, V0), (.6, V1), (1, V2)], kk), ramp([(0, '#ff9a4e'), (.35, '#c0568a'), (.75, V2), (1, V3)], kk))      # the flame lights it from inside
m.add(g.use('cloth'), 'chest')
E_ = collar(CA, 1.02, 0)
m.add(cord(E_, np.stack([sin(CA), -cos(CA), 0 * CA + .5], 1), .020 * U, 1, True, None, G1, 7), 'chest')
for q in (1, -1):                                                        # a line of gold that follows the collar outside
    a = q * np.linspace(.75, 2.95, 26)
    m.add(cord(collar(a, .70, .030 * U), np.stack([sin(a), -cos(a), 0 * a], 1), .011 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 26), 1 - np.linspace(0, 1, 26))), .8, False, None, G1, 6), 'chest')
CZ = zc_(139.0) - .10 * U
CB_ = A(0, NK[1] - .02 * U, CZ)
CH = .62 * U
m.add(waxstick(.225 * U, CH, 5, 7, 32).move(*CB_), 'neck')
FT = CB_ + UP * CH                                                       # where the wick stands
m.add(wick(.022 * U, .16 * U).move(*(FT - UP * .03 * U)), 'neck')
FL, FR = 1.30 * U, .285 * U
m.bone('fla', FT, FT + UP * FL * .45, 'neck'); m.bone('flb', FT + UP * FL * .45, FT + UP * FL, 'fla')
g = flame(FL, FR, 36, 26, .10).move(*(FT + UP * .03 * U))
u = smoothstep(g.v[:, 2], FT[2] + FL * .25, FT[2] + FL * .65)
g.w = ('map', {'fla': 1 - u, 'flb': u}, 0)
m.add(g.use(GF))
m.soft.append(dict(bones=['fla', 'flb'], w=.38, gain=1.0, amp=2.4, phase=0, axis=(0, 1, 0), most=20))
# the clasp: a great seal with two ribbons
p, n, w = m.spot(.02, 121.0)
cp = waxpt(0., .80) + A(0, -.27, .0) * U
for q in (1, -1):
    P = np.array([cp + A(q * .03, .03, 0) * U, cp + A(q * .10, -.01, -.30) * U, cp + A(q * .18, .06, -.78) * U])
    g = sweep(spline(P, 5), FRONT, np.linspace(.055, .080, 11) * U, .010 * U, 0, 10)
    g.col[:, :3] = ramp([(0, V2), (1, V3)], g.t); g.tint(G1, smoothstep(np.abs(g.u), .74, .86))
    m.add(g.use('cloth'), 'chest')
for g in seal(.21 * U, 7):
    m.add(g.aim(cp, unit(A(0, -1, .12)), UP), 'chest')

# ================================================================ the staff: a candelabrum of five arms
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x + pn * y + ax * z
DOWN, TOP = 1.02, .52                                                    # metres below and above the hand
m.bone('staff', B(0, 0, .10), B(0, 0, TOP + .4), 'hand.R')
S = lambda g: g.aim(g_, ax, -pn)                                         # parts built round the origin: +Z along the staff
R_ = .030 * U / .24
m.add(S(tube([(0, 0, -DOWN + .10), (0, 0, -.4), (0, 0, .1), (0, 0, TOP)], [.0165, .0175, .0175, .0165], 16, 3, sharp=180).grad(V0, V1)).use('bone'), 'staff')
for z, r in ((-DOWN + .10, .024), (-.55, .022), (-.17, .023), (.17, .023), (.36, .022)):
    m.add(S(lathe([(.012, -.022), (r * .8, -.018), (r, -.006), (r * .82, .004), (r, .013), (r * .7, .022), (.012, .024)], 20, 2, 180).move(0, 0, z)).paint(G1).use('metal'), 'staff')
m.add(S(lathe([(0, 0), (.007, .006), (.013, .05), (.021, .085), (.017, .105)], 18, 2, 180).move(0, 0, -DOWN)).paint(G1).use('metal'), 'staff')
m.add(S(tube([(0, 0, -.13), (0, 0, .13)], .0205, 14, 1, sharp=180).paint('#2f1a5e')).use('skin'), 'staff')
m.add(S(lathe([(.014, -.06), (.030, -.045), (.050, -.010), (.054, .012), (.040, .040), (.022, .055), (.018, .075)], 28, 3, 180).move(0, 0, TOP)).grad(G0, G2, tuple(ax)).use('metal'), 'staff')
CF, CPOS = [], []
for i in range(5):
    if i == 0:
        b0 = A(0, 0, TOP + .07); e = A(0, 0, TOP + .20); h, r = .125, .026
        m.add(S(tube([b0, e], .015, 12, 2, sharp=180)).paint(G1).use('metal'), 'staff')
    else:
        an = pi / 2 * (i - 1) + pi / 4
        d = A(cos(an), sin(an), 0)
        e = d * .215 + UP * (TOP + .095); h, r = .10, .023
        m.add(S(tube([UP * (TOP - .005) + d * .02, UP * (TOP - .050) + d * .10, UP * (TOP - .035) + d * .185, e - UP * .035, e], [.013, .0125, .012, .0115, .011], 10, 6, up=(0, 0, 1), sharp=180)).paint(G1).use('metal'), 'staff')
        a = np.linspace(0, 2 * pi * 1.05, 18); rr = .034 * (.15 + .85 * (a / a[-1]))
        c0 = UP * (TOP + .030) + d * .095                                # a scroll in the bend of the arm
        P = c0 + np.outer(rr * cos(a - 1.2), d) + np.outer(rr * sin(a - 1.2), UP)
        m.add(S(tube(P, .0062, 7, 1, sharp=180)).paint(G2).use('metal'), 'staff')
    m.add(S(lathe([(.010, -.022), (.018, -.014), (.040, .002), (.047, .014), (.045, .020), (.030, .012), (.0, .010)], 24, 2, 180).move(*e)).paint(G1).use('metal'), 'staff')
    m.add(S(waxstick(r, h, 40 + i, 5, 18).move(*(e + UP * .006))), 'staff')
    t = e + UP * (h + .006)
    m.add(S(wick(.0028, .022).move(*(t - UP * .003))), 'staff')
    w_ = B(0, 0, 0) + 0
    tw = S(Geo(np.array([t + UP * .006, t + UP * .1]), [])).v
    b = m.bone(f'cf{i}', tw[0], tw[1], 'staff')
    L_ = .155 if i == 0 else .125
    m.add(S(flame(L_, L_ * .27, 18, 15).move(*(t + UP * .008))).use(GF), b)
    CF.append(b); CPOS.append(tw[0])


_sk0 = m._skirts


def skirts(D):
    """The coat gives way to the legs, the wax to both arms."""
    out = _sk0(D)
    C_ = D('chest').to_3x3().inverted()
    an_ = np.zeros((CN, 2))
    for q, n_ in ((1, '.L'), (-1, '.R')):
        s0, e0, w0 = (Vector(m.bones[b + n_][0]) for b in ('upper', 'fore', 'hand'))
        E = D('upper' + n_) @ e0
        v = [C_ @ (E - D('upper' + n_) @ s0), C_ @ (D('fore' + n_) @ w0 - E)]
        for i, a_ in enumerate(CB):
            if q * sin(a_) < -.05:
                continue
            r_ = Vector((sin(a_), -cos(a_), 0))
            for k, x in enumerate(v):
                an_[i, k] = max(an_[i, k], math.degrees(math.atan2(x.dot(r_), max(-x.z, .12 * x.length))) - 24)
    an_ = np.stack([46 * np.tanh(an_[:, 0] / 46), 40 * np.tanh(an_[:, 1] / 60)], 1)
    an_ = .5 * an_ + .25 * np.roll(an_, 1, 0) + .25 * np.roll(an_, -1, 0)
    for i, a_ in enumerate(CB):
        ax_ = Vector((-cos(a_), -sin(a_), 0))
        out[f'wx{i}'] = deg(Quaternion(ax_, math.radians(an_[i, 0])))
        out[f'wx{i}b'] = deg(Quaternion(ax_, math.radians((an_[i, 1] - an_[i, 0]) * .6)))
    return out


m._skirts = skirts

# ================================================================ effects (see-through material throughout: nothing of them shows while they are hidden)
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


WHT, YEL, ORA, RED, VIO = '#ffffff', '#ffe08a', '#ff9a34', '#e0482c', '#8a4dff'


def fxflame(L, R, al=1.0, seg=12, n=11, cols=None):
    g = flame(L, R, seg, n)
    z = np.clip(g.v[:, 2] / L, 0, 1)
    if cols:
        g.col[:, :3] = ramp(cols, z)
    g.col[:, 3] = al
    return g.use('fx')


def rays(o, n, L, W, cols, alt=.6, al=(1, .9, .3)):
    """A burst of soft flames in the XZ plane round o."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), 0, sin(a))
        g = petal(o + d * .10 * L, d, FRONT, L * (1 if i % 2 == 0 else alt), W, 0, bud(8, .75, .30, .42), .05 * W, 0, 8)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        out.append(g.use('fx'))
    return out


fxb('fx_aura', FT)                                                       # the light round his flame: always there
for y_ in (-.012, .012):
    m.add(disc_ring(.27, .27, 40, ORA, '#fff0b0', 0, .42).aim(FT + A(0, y_, FL * .36), FRONT, UP), 'fx_aura')
END = A(0, -5.9, 1.30)
fxb('fx_far', END)
FLY = []
for i in range(5):                                                       # the flames that leave the staff: a comet with a burning head
    n = fxb(f'fx_fl{i}', END)
    k = 1.35 if i == 0 else 1.0
    g = fxflame(.78 * k, .125 * k, .50, 12, 10, [(0, ORA), (.3, ORA), (.7, RED), (1, VIO)]); g.rot(-90, 0, 0).move(0, -.12 * k, 0)
    h = fxflame(.50 * k, .080 * k, 1.0, 12, 10, [(0, YEL), (.25, WHT), (.5, YEL), (1, ORA)]); h.rot(-90, 0, 0).move(0, -.09 * k, 0)
    m.add(g.move(*END), n); m.add(h.move(*END), n)
    FLY.append(n)
for i in range(4):
    fxb(f'fx_pop{i}', END)
    for tn in (35, -55):
        for g in rays((0, 0, 0), 6, .62, .19, (WHT, YEL, ORA), .7, (1, .95, .2)):
            m.add(g.rot(0, 0, tn).move(*END), f'fx_pop{i}')
fxb('fx_boom', END)
for g in rays(END, 14, 1.55, .27, (WHT, ORA, RED), .6):
    m.add(g, 'fx_boom')
fxb('fx_pillar', END - UP * 1.28)                                        # one great flame stands where the last one struck
g = fxflame(2.7, .62, .60, 20, 14, [(0, VIO), (.12, RED), (.4, ORA), (1, RED)])
m.add(g.move(*(END - UP * 1.28)), 'fx_pillar')
g = fxflame(1.95, .40, .95, 18, 13, [(0, ORA), (.2, YEL), (.45, WHT), (.75, YEL), (1, ORA)])
m.add(g.move(*(END - UP * 1.28)), 'fx_pillar')
for i, (R, w, c) in enumerate(((1.0, .16, ORA), (1.25, .05, VIO))):
    fxb(f'fx_ring{i}', END)
    m.add(disc_ring(R, w, 56, WHT, c, 1, .05).aim(END, FRONT, UP), f'fx_ring{i}')
fxb('fx_floor', END * [1, 1, 0] + UP * .03)
m.add(disc_ring(1.05, .13, 56, WHT, ORA, 1, .1).move(*(END * [1, 1, 0] + UP * .03)), 'fx_floor')
SP = []
for i in range(8):                                                       # sparks: small drops of fire
    n = fxb(f'fx_sp{i}', END)
    m.add(fxflame(.20, .05, 1.0, 8, 8, [(0, YEL), (.4, WHT), (1, ORA)]).move(*END), n)
# the bell: he closes himself into one great candle
BR, BH = .94, 2.16
fxb('fx_bell', (0, 0, 0))
a = np.linspace(0, 2 * pi, 96, endpoint=False)
r2 = np.random.default_rng(5)
bc = 2 * pi * (np.arange(13) + r2.uniform(-.25, .25, 13)) / 13; bl = r2.uniform(.25, .80, 13)
rows = []
for z, r in ((0, 1.06), (.02, 1.09), (.05, 1.02), (.11, .95), (.22, .905), (.34, .88), (.46, .865), (.58, .85), (.69, .835), (.78, .81), (.86, .765), (.92, .70), (.965, .60), (.99, .46), (1.0, .30), (.985, .18)):
    d = np.zeros(96)
    for c, l in zip(bc, bl):
        w = np.exp(-np.abs(adiff(a, c) / .155) ** 2.8)
        d += w * float(smoothstep(z, 1 - l - .07, 1 - l + .03)) * (1 + .7 * math.exp(-((z - (1 - l + .035)) / .045) ** 2)) * float(smoothstep(1.02 - z, 0, .10))
    rr = BR * (r + .060 * d)
    rows.append(np.stack([rr * cos(a), rr * sin(a), np.full(96, BH * z)], 1))
g = _hk._stitch(rows, True, 180)
z = g.v[:, 2] / BH
rad = np.hypot(g.v[:, 0], g.v[:, 1])
base = np.interp(z, np.linspace(0, 1, 16), np.linspace(0, 1, 16))
g.col[:, :3] = ramp([(0, W1), (.35, W2), (.8, W3), (.95, '#ffe6ac'), (1, '#ffc870')], z)
m.add(g.use('bone'), 'fx_bell')
for z_, rr in ((.115, .985), ):
    P = np.stack([BR * rr * cos(a[::2]), BR * rr * sin(a[::2]), np.full(48, BH * z_)], 1)
for aa_ in (0, pi):                                                      # his sign stands in the wax, before and behind
    o = np.array([(0, .36), (.10, .12), (.15, -.06), (.10, -.22), (0, -.28), (-.10, -.22), (-.15, -.06), (-.08, .10)]) * 1.25
    o = spline(np.vstack([o, o[:1]]), 3)[:-1]
    sg = -1 if aa_ == 0 else 1
    fn = lambda x, z_, r0: np.stack([x, sg * np.sqrt(np.maximum((BR * r0) ** 2 - x ** 2, 0)), z_ + 1.10], -1)
    L_ = [fn(o[:, 0] * k_, o[:, 1] * k_, r0) for k_, r0 in ((1.0, .84), (1.0, .945), (.80, .965), (.3, .975))]
    g = _hk._stitch(L_, True, 180)
    g.col[:, :3] = ramp([(0, RED), (.4, ORA), (1, YEL)], np.clip((g.v[:, 2] - .65) / .75, 0, 1))
    m.add(g.use('fx'), 'fx_bell')
    t_ = np.linspace(.35, 2 * pi - .02, 40)
    P = fn(.54 * cos(t_ + pi / 2), .54 * sin(t_ + pi / 2), .935)
    m.add(cord(P, A(0, sg, 0), .016, .8, False, None, G1, 6), 'fx_bell')
BT = A(0, 0, BH * .985)
fxb('fx_bflame', BT)
m.add(tube([BT, BT + UP * .09], .012, 6, 1, sharp=180).paint('#3a1c14', alpha=1).use('fx'), 'fx_bflame')
m.add(fxflame(.52, .125, .55, 14, 11, [(0, VIO), (.2, ORA), (.6, ORA), (1, RED)]).move(*(BT + UP * .03)), 'fx_bflame')
m.add(fxflame(.40, .085, 1.0, 14, 11, [(0, '#7a4ad0'), (.14, ORA), (.35, WHT), (.65, YEL), (1, ORA)]).move(*(BT + UP * .05)), 'fx_bflame')
fxb('fx_pool', (0, 0, .02))                                              # the wax on the ground
rows = [np.stack([R_p * (1 + .07 * sin(a * 5 + .6) + .05 * sin(a * 8 + 2)) * cos(a), R_p * (1 + .07 * sin(a * 5 + .6) + .05 * sin(a * 8 + 2)) * sin(a), np.full(96, z)], 1) for R_p, z in ((1.02, .0), (1.05, .018), (1.0, .036), (.8, .040), (.4, .040))]
g = _hk._stitch(rows, True, 180)
g.col[:, :3] = ramp([(0, W3), (.7, W2), (1, W1)], np.hypot(g.v[:, 0], g.v[:, 1]) / 1.1)
m.add(g.use('bone'), 'fx_pool')
SHF = A(0, -BR - .05, 1.15)
fxb('fx_hit', SHF)
m.add(disc_ring(.95, .13, 56, WHT, ORA, 1, 0).aim(SHF, FRONT, UP), 'fx_hit')
for g in rays(SHF, 10, .60, .13, (WHT, YEL, ORA)):
    m.add(g, 'fx_hit')

# ================================================================ posture and moves
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def arms(p, at, along, palm, left, lpole=(.8, .6, -.5), pole=(-.8, .5, -.7), lw=None):
    """The staff hand at `at`, the staff along `along`; the free hand at `left` = (place, thumb, palm)."""
    m.hold(p, -1, at, along, palm, pole)
    m.hold(p, 1, *left, lpole)
    return p


def alive(size=None, stf=None, extra=None):
    """live(): every flame breathes; size(f) = his own flame, stf(i, f) = the five on the staff."""
    def live(a, f):
        w = 2 * pi * f / a.L
        n = max(1, round(a.L / 30))
        k0 = size(f) if size else 1.0
        br = 1 + .045 * sin(w * n) + .025 * sin(w * n * 3 + 1)
        a._set('fla', None, None, (k0 * (1 + .03 * sin(w * n * 2)), k0 * br, k0))
        for i, b in enumerate(CF):
            k = stf(i, f) if stf else 1.0
            a._set(b, Quaternion(Vector((0, 1, 0)), .10 * math.sin(w * n * 2 + i * 1.3)), None, (max(k, 1e-5), max(k * (1 + .10 * math.sin(w * n * (2 + i % 2) + i * 2.1)), 1e-5), max(k, 1e-5)))
        for i, b in enumerate(SF):
            a._set(b, Quaternion(Vector((0, 1, 0)), .12 * math.sin(w * n * 2 + i * 1.9)), None, (1, 1 + .12 * math.sin(w * n * (2 + i % 2) + i * 2.6), 1))
        a.put('fx_aura', a.at('neck', FT), None, max(k0, 1e-5) * (1 + .05 * math.sin(w * n)))
        if extra:
            extra(a, f)
    return live


GZ = DOWN                                                                # the height of the hand when the staff stands on the ground
READY = arms(m.stand(1, -8, .85, 0), A(-.50, -.36, GZ), (0, 0, 1), (.85, -.5, 0), (A(.44, -.40, 1.16), (.72, -.10, .22), (-.15, -.10, 1)))
m.stance(READY)
BREATH = arms(m.stand(1, -6, .85, 0), A(-.50, -.36, GZ), (0, 0, 1), (.85, -.5, 0), (A(.455, -.41, 1.185), (.72, -.10, .22), (-.15, -.10, 1)))
BREATH['chest'] = (-1.5, *BREATH['chest'][1:])
m.play('idle', 120, {0: READY, 60: BREATH}, {}, alive(), loop=True, step=2)

# ---- attack: the staff comes up, dips towards the rival, and the five flames leave it one after the other
ATT, HIT = 92, 50
GO = {1: 22, 2: 26, 3: 30, 4: 34, 0: 40}                                 # the four outer ones first, the great one last
GETS = {1: 32, 2: 36, 3: 40, 4: 44, 0: HIT}
AIM_ = {1: A(-.42, 0, .30), 2: A(.42, 0, .18), 3: A(.30, 0, -.36), 4: A(-.34, 0, -.30), 0: A(0, 0, 0)}
LFT = lambda x, y, z: (A(x, y, z), (0, -.3, 1), (.2, -.95, 0))
PLANT = arms(m.stand(1, -4, .9, 0), A(-.48, -.32, 1.00), (.05, .10, 1), (.85, -.5, 0), (A(.40, -.46, 1.30), (-.3, -.2, .9), (-.2, -.9, 0)))
RAISE = arms(m.stand(1, 6, .95, 0), A(-.46, -.20, 1.46), (-.05, .30, 1), (.9, -.4, 0), LFT(.40, -.52, 1.42), pole=(-1, .3, -.3))
RAISE['chest'] = (-7, *RAISE['chest'][1:]); RAISE['spine'] = (-5, *RAISE['spine'][1:])
POINT = lambda k: arms(m.fight(-1, .14, .85, 22, 6 + 2 * k, (0, -.30)), A(-.34, -.66 - .06 * k, 1.36), (.04, -.86, .52 - .05 * k), (.9, .1, .1), LFT(.52, -.10, 1.18), pole=(-.9, .3, -.6))
JERK = lambda k: arms(m.fight(-1, .10, .85, 18, 2, (0, -.22)), A(-.36, -.52, 1.42), (.02, -.66, .75), (.9, .1, .1), LFT(.52, -.06, 1.20), pole=(-.9, .3, -.6))
LAST = arms(m.fight(-1, .26, 1.0, 26, 11, (0, -.62)), A(-.24, -.92, 1.34), (.04, -.95, .36), (.9, .1, .1), LFT(.56, .16, 1.18), pole=(-.9, .3, -.6))
EASE = arms(m.stand(1, -4, .9, 0), A(-.48, -.40, 1.10), (.02, -.12, 1), (.85, -.5, 0), (A(.44, -.38, 1.10), (.72, -.10, .22), (-.15, -.10, 1)))


def staffsize(i, f):
    if f < GO[i]:
        return 1 + .55 * float(smoothstep(f, 12, 20))
    return float(smoothstep(f, 66 + 2.5 * i, 74 + 2.5 * i)) * (1 + .5 * math.exp(-((f - 73 - 2.5 * i) / 2.2) ** 2))


def fire(a, f):
    for i, n in enumerate(FLY):
        g0, g1 = GO[i], GETS[i]
        if not g0 <= f <= g1:
            continue
        s0 = np.array(FROM[i])
        e = END + AIM_[i]
        an = pi / 4 + pi / 2 * (i - 1)
        bow = A(0, 0, .35) if i == 0 else A(cos(an) * .75, 0, abs(sin(an)) * .55 + .15)

        def pos(t):
            q = t ** 1.25
            return s0 * (1 - q) + e * q + bow * math.sin(pi * min(1, t)) * (1 - .25 * t)
        t = (f - g0) / (g1 - g0)
        d = Vector(pos(min(t + .03, 1.03)) - pos(t))
        a.put(n, pos(t), Vector((0, -1, 0)).rotation_difference(d), (.55 + .75 * min(1, t * 2.5)) * (1.15 if i == 0 else 1))


FROM = {}


def note(a, f):
    for i in range(5):
        if f == GO[i]:
            FROM[i] = tuple(a.at(CF[i], CPOS[i]))
    fire(a, f)


K = {}
z0 = (0, 0, 0)
o_ = lambda v: tuple(np.asarray(v, float))
for j, i in enumerate((1, 2, 3, 4)):
    h = GETS[i]
    show(K, f'fx_pop{j}', (h - 1, .3, o_(AIM_[i]), z0), (h + 2, 1.05, o_(AIM_[i]), (0, 20, 0)), (h + 7, .8, o_(AIM_[i]), (0, 40, 0)), (h + 10, 0, o_(AIM_[i]), (0, 50, 0)))
show(K, 'fx_boom', (HIT - 1, .2, z0, z0), (HIT + 3, 1.0, z0, (0, 12, 0)), (HIT + 8, 1.15, z0, (0, 26, 0)), (HIT + 13, .6, z0, (0, 36, 0)), (HIT + 16, 0, z0, (0, 42, 0)))
show(K, 'fx_pillar', (HIT, (.5, .1, .5)), (HIT + 5, (1.1, 1.08, 1.1)), (HIT + 10, (.95, .96, .95)), (HIT + 15, (1.02, 1.04, 1.02)), (HIT + 21, (.6, .8, .6)), (HIT + 26, (.02, .3, .02)))
show(K, 'fx_ring0', (HIT, .2), (HIT + 7, 1.3), (HIT + 12, 1.6), (HIT + 15, 0)); show(K, 'fx_ring1', (HIT + 3, .2), (HIT + 11, 1.4), (HIT + 17, 1.7), (HIT + 20, 0))
show(K, 'fx_floor', (HIT + 1, .2), (HIT + 8, 1.2), (HIT + 15, 1.55), (HIT + 19, 0))
for i in range(8):
    a = 2 * pi * i / 8 + .25
    d = A(cos(a), .35 * (-1) ** i, sin(a) * .7 + .45)
    show(K, f'fx_sp{i}', (HIT + 1, .4, z0, z0), (HIT + 8, 1.2, tuple(d * 1.0), z0), (HIT + 17, 1.0, tuple(d * 1.35 + A(0, 0, .10)), z0), (HIT + 25, 0, tuple(d * 1.5 + A(0, 0, .35)), z0))
own = lambda f: curve(f, {0: 1, 12: 1, 20: 1.28, 38: 1.12, 41: 1.4, 50: 1.05, 64: .82, 76: 1.12, ATT: 1})
PO = {}
for k, i in enumerate((1, 2, 3, 4)):
    PO[GO[i]] = POINT(k); PO[GO[i] + 2] = JERK(k)
m.play('attack', ATT, {6: PLANT, 14: RAISE, 18: RAISE, **PO, 37: JERK(4), 41: LAST, 53: LAST, 70: EASE}, K, alive(own, staffsize, note), hit=HIT)

# ---- defend: wax rises from the ground and closes over him: one great candle, only its flame looks out
DEF, GA, GB = 74, 17, 49
CLOSE = arms(m.stand(1, 0, .5, 0), A(-.30, -.28, GZ), (.05, .10, 1), (.9, -.4, 0), (A(.20, -.40, 1.14), (-.5, -.2, .8), (-.4, .9, 0)))
CLOSE['chest'] = (6, *CLOSE['chest'][1:]); CLOSE['neck'] = (4, 0, 0)
CALL = arms(m.stand(1, 0, .8, 0), A(-.48, -.40, GZ + .10), (0, -.04, 1), (.85, -.5, 0), (A(.52, -.52, 1.36), (.75, .15, .45), (-.1, -.3, 1)))
K = {}
show(K, 'fx_pool', (3, (.35, 1, .35)), (9, (1.05, 1, 1.05)), (GB + 8, (1.12, 1, 1.12)), (GB + 16, (.8, .6, .8)), (GB + 20, (.05, .1, .05)))
show(K, 'fx_bell', (7, (1.10, .03, 1.10)), (GA - 1, (1.0, 1.03, 1.0)), (GA + 3, (1, 1, 1)), (26, (1, 1, 1)), (29, (1.05, .955, 1.05), (0, .05, 0)), (34, (.985, 1.015, .985)), (39, (1, 1, 1)), (GB, (1, 1, 1)), (GB + 10, (1.12, .05, 1.12)), (GB + 11, (1.12, .001, 1.12)))
show(K, 'fx_bflame', (GA - 2, .2), (GA + 3, 1.25), (GA + 7, 1.0), (26, 1.0), (28, (1.1, .55, 1.1), (0, .05, -.09)), (33, (.95, 1.5, .95), (0, 0, .03)), (39, 1.0), (GB, 1.0), (GB + 3, .1, (0, 0, -.3)))
show(K, 'fx_hit', (26, .35, z0, z0), (30, 1.0, z0, (0, 14, 0)), (35, 1.25, z0, (0, 24, 0)), (38, 0, z0, (0, 30, 0)))
for i in range(5):
    a = 2 * pi * i / 5 + .5
    d = A(cos(a), -.4, sin(a) * .8 + .3)
    show(K, f'fx_sp{i}', (27, .3, o_(SHF - END), z0), (33, 1.0, o_(SHF - END + d * .6), z0), (43, 0, o_(SHF - END + d * .95 + A(0, 0, .2)), z0))
inside = lambda f: curve(f, {0: 1, 9: 1.1, GA - 3: .75, GB + 3: .70, GB + 12: 1.12, DEF: 1})
m.play('defend', DEF, {7: CALL, GA - 3: CLOSE, GB + 2: CLOSE, GB + 14: CALL}, K, alive(inside, lambda i, f: inside(f)), guard=(GA, GB))

# ---- summon: a single candle stands on the card; it melts down, and in it he has been waiting on one knee
SUM = 66


def kneel(lift=0.0, bow=1.0):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(7, 0, -6), loc=(0, .08, -(1.80 - lift) * U))
    p['spine'] = (8 * bow, 0, 2); p['chest'] = (8 * bow, 0, 2); p['neck'] = (14 * bow, 0, 0); p['head'] = (10 * bow, 0, 0)
    an = P_['ankle'][2]
    m.place(p, 'leg.L', (.16, -.20, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.13, .44, an + .12), (-.15, -1, -.8), quat((55, 0, -6)))
    return arms(p, A(-.30, -.30, .92), (.03, .06, 1), (.9, -.4, 0), (A(.22, -.40, .74), (-.6, -.2, .5), (0, -.3, -1)))


KN = kneel()
OPEN = arms(m.stand(1, -4, .95, 0), A(-.60, -.40, 1.26), (-.10, -.06, 1), (.85, -.5, 0), (A(.66, -.36, 1.42), (.75, .2, .5), (-.1, -.4, 1)), pole=(-1, .4, -.4))
OPEN['chest'] = (-7, *OPEN['chest'][1:])
K = {}
show(K, 'fx_bell', (0, (1.06, .80, 1.06)), (10, (1.06, .80, 1.06)), (15, (1.08, .74, 1.08)), (28, (1.20, .04, 1.20)), (29, (1.20, .001, 1.20)))
K[0]['fx_bell'] = dict(scale=(1.06, .80, 1.06)); K.pop(-1, None)
show(K, 'fx_bflame', (0, 1.0, (0, 0, -.43)), (10, 1.25, (0, 0, -.43)), (15, 1.0, (0, 0, -.56)), (20, .5, (0, 0, -1.1)), (22, 0, (0, 0, -1.2)))
K.pop(-1, None); K[0]['fx_bflame'] = dict(scale=(1, 1, 1), loc=(0, 0, -.43))
show(K, 'fx_pool', (8, (.8, 1, .8)), (28, (1.35, 1, 1.35)), (44, (1.2, .8, 1.2)), (54, (.1, .1, .1)))
show(K, 'fx_ring0', (36, .2, o_(A(0, 0, 1.75) - END)), (42, .75, o_(A(0, 0, 1.75) - END)), (47, .95, o_(A(0, 0, 1.75) - END)), (50, 0, o_(A(0, 0, 1.75) - END)))
for i in range(8):
    a = 2 * pi * i / 8
    b0 = A(.75 * cos(a), .75 * sin(a), .2) - END
    show(K, f'fx_sp{i}', (20 + i % 4, .3, o_(b0), z0), (30 + i % 4, 1.0, o_(b0 + A(.1 * cos(a), .1 * sin(a), .7)), z0), (42 + i % 4, .8, o_(b0 + A(.2 * cos(a), .2 * sin(a), 1.4)), z0), (50 + i % 3, 0, o_(b0 + A(.2 * cos(a), .2 * sin(a), 1.8)), z0))
born = lambda f: curve(f, {0: .02, 16: .02, 24: .5, 37: 1.45, 48: 1.0, SUM: 1})
lit = lambda i, f: float(smoothstep(f, 34 + 2.5 * i, 40 + 2.5 * i)) * (1 + .55 * math.exp(-((f - 40 - 2.5 * i) / 2.4) ** 2))
m.play('summon', SUM, {0: KN, 18: KN, 25: kneel(.25, .6), 38: OPEN, 46: OPEN, SUM: READY}, K, alive(born, lit))


def card():
    """The staff lifted, all lights burning, the free hand open under the flame."""
    p = arms(m.stand(1, -12, .95, 0), A(-.56, -.44, 1.16), (-.16, -.12, 1), (.85, -.5, 0), (A(.60, -.34, 1.20), (.6, .35, .35), (-.1, -.15, 1)), pole=(-1, .4, -.4))
    m.play('card', 8, {0: p, 4: p, 8: p}, {}, alive(lambda f: 1.08, lambda i, f: 1.15), soft=[])


m.card_pose = card
CARD = dict(clip='card', frame=4, yaw=20, pitch=-4, zoom=1.17, shift=(-.035, .012))

if '--count' in sys.argv:
    m._dress(); C_ = {}
    for p_ in m.parts:
        k_ = ('fx ' if str(list(p_.w[1])[0]).startswith('fx') else '') + ('map ' if p_.w[0] == 'map' else str(p_.w[1][0]) + ' ') + p_.mat
        C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
    print(sum(C_.values()), sorted(C_.items(), key=lambda x: -x[1])[:26]); sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.stance(m.stand(1))
        m.preview(sys.argv[1], (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4)), None, 0, size=800)
    else:
        m.finish(card=CARD, ao_tint='#3a2050', ao=0 if DRAFT else .5, soft=1)

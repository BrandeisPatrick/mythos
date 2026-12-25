"""Licorath, Ribbon Rake: a lean duellist wound in ribbons of pink sugar and black liquorice. One ribbon coils into the wide hat and runs off its brim behind him,
others form sleeves, sash, coat tails and high boots. A closed mask with a black band and two lights, laces of liquorice for hair, a whip-blade of twisted liquorice.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('licorath', 'Licorath, Ribbon Rake', H=1.74, build=dict(BUILD['m'], wide=.93, legs=1.11), skin='#ffe3d2', deck='Candy', role='small', attribute='DARK', type='Warrior',
          level=4, atk=1700, defense=1300, accent='#ff8fc8', range='melee', reach=3.5,
          lore='He owes a dance to every widow in the kingdom, and he is the reason for most of them. No one has ever found the end of his ribbon; several have felt it.')
U = m.U
m.budget = 120000
P0, P1, P2, P3 = '#d84f8f', '#ff8cc0', '#ffb8d7', '#ffe4ef'            # pink sugar, deep to light
K0, K1, K2 = '#2f1a29', '#4a2c41', '#8a6180'                            # liquorice: black with a shine of plum
C0, C1, C2 = '#ecc3d2', '#fff3f0', '#ffffff'
EYE = '#ff7cc0'
SIDES = ((1, '.L'), (-1, '.R'))
glz = lambda t: ramp([(0, P0), (.42, P1), (1, P2)], t)


# ---------------------------------------------------------------- ribbons
def lighter(n0, share, least=60):
    """Thin the parts added since n0; weights are taken over from the nearest old points."""
    for g in m.parts[n0:]:
        old, w, n = g.v.copy(), g.w, sum(len(q) - 2 for q in g.f)
        g.decimate(max(least, int(n * share)))
        if w[0] == 'map' and len(g.v) != len(old):
            kd = KDTree(len(old))
            for i, p in enumerate(old):
                kd.insert(p, i)
            kd.balance()
            I = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.asarray(v)[I] for b, v in w[1].items()}, 0)


def band(P, N, w, th=.030, pink=True, sides=12, cup=.10, W=None, edge=True):
    """A flat ribbon along P, outer side towards N: pink with a deeper border, or black with a border of pink. w = half width in heads.
    The border is painted, so that nothing thin lies on the surface."""
    P = np.asarray(P, float)
    w = np.broadcast_to(np.asarray(w, float), len(P)) * U
    g = sweep(P, N, w, np.minimum(th * U / 2, w * .5), -cup, sides, 0, True, .72)
    s_ = .5 + .5 * cos(g.u * pi)                                         # a soft sheen along the middle
    a, b, c = ((P0, P1, P2) if pink else (K0, K1, K2))
    g.col[:, :3] = ramp([(0, a), (.40, b), (1, c)], (.36 if pink else .22) + .60 * s_)
    if edge:
        g.tint(P0 if pink else P1, smoothstep(np.abs(g.u), .84, .90) * (1 if pink else .9))
    if W is not None:
        k = len(P)
        W_ = np.vstack([np.repeat(W, sides, 0), W[:1], W[-1:]])
        g.w = ('map', {b_: W_[:, i] for i, b_ in enumerate(BODY) if W_[:, i].max() > .004}, 0)
    return g.use('gem')


def wind(name, t0, t1, turns, w, off, pink=False, start=0.0, n=None, grow=None, hand=1, cup=.10):
    """A ribbon wound round a limb from t0 to t1. The way out from the bone is searched, so the other leg is never met."""
    q = 1 if name[-1] == 'L' else -1
    part = 'leg' if name[:2] in ('th', 'sh') else 'arm'
    x, y = [m.J[k] * [q, 1, 1] for k in m.LIMB[name[:-2]]]
    d = unit(y - x); f_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f_) * q
    n = n or int(16 * abs(turns)) + 4
    P, N, W_ = [], [], []
    for i in range(n):
        k = i / (n - 1)
        b = start + 2 * pi * turns * k * hand
        r_ = f_ * cos(b) + sd * sin(b)
        c_ = x + (y - x) * (t0 + (t1 - t0) * k)
        h = m._ray(c_, r_, part) if part == 'leg' else m._ray(c_ + r_ * .10, -r_, part)
        h = h or m._ray(c_, r_, 'all')
        P.append(h[0] + r_ * (off + (grow(k) if grow else 0)) * U); N.append(r_); W_.append(h[2])
    P, N, W_ = np.array(P), np.array(N), np.array(W_)
    for _ in range(2):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    e = np.minimum(1, .30 + 5 * np.minimum(np.linspace(0, 1, n), 1 - np.linspace(0, 1, n)))
    m.add(band(P, N, w * e, .034, pink, 10, cup, W_))


def twist(P, R, turns, k=12, starts=3, amp=.16, cols=(K0, K1, P1), up=UP, hand=1, light=2):
    """Twisted liquorice along P. Every `light`-th strand is pink."""
    P = np.asarray(P, float); T, S, N = frame_along(P, up)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    R = np.broadcast_to(np.asarray(R, float), len(P))
    a = np.arange(k) * 2 * pi / k
    w = np.abs(sin(starts * a / 2)) ** .7
    rows = []
    for i in range(len(P)):
        b = a - hand * 2 * pi * turns * d[i]
        q = (1 - amp + amp * w) * R[i]
        rows.append(P[i] + np.outer(q * cos(b), S[i]) + np.outer(q * sin(b), N[i]))
    g = rings(rows, True)
    st = np.floor(starts * a / (2 * pi) + 1e-6).astype(int) % starts
    c = np.where((st == 0)[:, None], ramp([(0, P0), (1, P2)], w), ramp([(0, K0), (1, K2)], w * .8))
    g.col[:, :3] = np.vstack([np.tile(c, (len(P), 1)), c[:2]])
    g.t = np.concatenate([np.repeat(d, k), [0, 1]])
    return g.use('gem')


# ---------------------------------------------------------------- the man
m.hands(left=62, right=232, spread=.25)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit('#4a2a40', lines=False)

# ---- the mask: smooth and pale, a black band across the eyes, two lights behind it
SL = .52
F = m.mask(('#f2bfd4', '#fff4f7'), eye=EYE, slant=SL, lower=138.6, upper=159.5, side=1.50, holes=1.20, jaw=.40, keel=.085, muzzle=.045, trim=None)
for g in m.parts:
    g.sharp = 180
    b = next(iter(g.w[1])) if g.w[0] == 'map' else g.w[1][0]
    if b[:4] == 'eye.':
        c = m.on_face(.20 if b[-1] == 'L' else -.20, -.064)
        g.v = c + (g.v - c) * [1.10, 1, 1.55] + FRONT * .036 * U
ez = lambda c: 151.6 + SL * (c.ax - 4.4)
hole = lambda c: (np.sqrt(((c.ax - 4.4) / 2.85) ** 2 + ((c.z - ez(c)) / 1.62) ** 2) - 1) * 1.6
F.shell(lambda c: lo(hole(c), 154.0 + .56 * c.ax - c.z, c.z - 147.5 - .30 * c.ax + .9 * np.exp(-(c.ax / 1.4) ** 2), (1.62 - c.aa) * 9), .066, lambda c: ramp([(0, K1), (1, K2)], (c.z - 148) / 10), None, mat='gem', relax=2)
P = [F.spot(0, z) for z in np.linspace(147.8, 141.8, 9)]                 # the ridge of the nose runs down into one slim line of liquorice
P, N = np.array([a[0] for a in P]), np.array([a[1] for a in P])
g = sweep(P + N * .040 * U, N, .034 * U * np.array([1, .95, .8, .66, .55, .45, .36, .25, .08]), .014 * U, 0, 8)
m.add(g.paint(K1).use('gem'), 'head')
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, .034 * U) for e in np.linspace(-1.05, 1.5, 12)], True)
g.v = np.where((g.v[:, 1] > m.HC[1] - .05 * U)[:, None], g.v, m.HC + (g.v - m.HC) * .90)
m.add(g.paint(K1).use('gem'), 'head')                                    # the back of the head

# ---- the hat: one pair of ribbons, coiled from the crown to the brim
HP = spline(np.array([(0, .62), (.20, .605), (.345, .50), (.405, .30), (.425, .12), (.50, .035), (.72, .0), (.98, .0), (1.20, .03), (1.36, .075)]), 8)      # radius, height
HS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(HP, axis=0), axis=1))]); HL = HS[-1]
HN = np.gradient(HP, axis=0); HN = np.stack([-HN[:, 1], HN[:, 0]], 1); HN /= np.linalg.norm(HN, axis=1, keepdims=True)
TILT = np.array(quat((0, -10, 0)).to_matrix())
H0 = m.HC + A(0, .055, .265) * U


def brim(v):
    """From the plain round hat to the worn one: the sides swing up, the front bends down over the eyes."""
    v = np.array(v, float); r = np.hypot(v[..., 0], v[..., 1]) + 1e-9
    b = smoothstep(r, .50, 1.36)
    v[..., 2] += b * (.30 * (v[..., 0] / r) ** 2 - .05 * np.maximum(-v[..., 1] / r, 0) ** 2 + .02)
    return H0 + (v @ TILT.T) * U


def hat_at(s, a, off=0.0):
    s = np.clip(s, 0, HL)
    r, z = np.interp(s, HS, HP[:, 0]), np.interp(s, HS, HP[:, 1])
    nr, nz = np.interp(s, HS, HN[:, 0]), np.interp(s, HS, HN[:, 1])
    r, z = r + nr * off, z + nz * off
    return brim(np.stack([r * sin(a), -r * cos(a), z], -1))


PITCH, WP, WK = .37, .118, .058                                          # one turn of both ribbons, half widths of the pink and the black one
for w, s0, pink, off in ((WP, .0, True, .012), (WK, .5 * PITCH + .012, False, .020)):
    n = int(HL / PITCH * 34)
    a = np.linspace(.0, 2 * pi * (HL - .02 - s0) / PITCH, n)
    s = s0 + PITCH * a / (2 * pi)
    k = np.interp(s, [0, .14, .30], [.25, .8, 1]) * np.minimum(1, .25 + 9 * (1 - np.linspace(0, 1, n)))
    P = hat_at(s, a + 2.6, off)
    N = hat_at(s, a + 2.6, off + .1) - P
    m.add(band(P, N, w * k, .058 if pink else .066, pink, 10, .06, None, pink), 'head')
a = np.linspace(0, 2 * pi, 48, endpoint=False)                           # the body of the hat below the ribbons, with a pink lining
top = [hat_at(np.full(48, s), a, -.006) for s in np.linspace(.03, HL, 16)]
low = [hat_at(np.full(48, s), a, -.055) for s in np.linspace(HL, HL * .42, 8)]
g = rings(top + low)
i_ = np.repeat(np.arange(24), 48)
g.col[:, :3] = np.where((i_ < 16)[:, None], rgb(P1), rgb('#ff9cc7'))
m.add(g.use('gem'), 'head')
P = hat_at(np.full(49, HL), np.linspace(0, 2 * pi, 49) + .4, -.02)       # its rolled edge, an open strip whose ends overlap
m.add(tube(P, .046 * U, 8, 1, sharp=180).paint(K1).use('gem'), 'head')
o = hat_at(np.array(.02), np.array(0.), .03)
m.add(lathe([(0, -.05), (.17, -.04), (.20, .03), (.15, .09), (0, .12)], 24, 2, 180).scale(U).aim(o, TILT @ UP, FRONT).grad(P0, P3, 'z').use('gem'), 'head')
# the ribbon runs off the brim and streams behind him
e0 = hat_at(np.array(HL - .10), np.array(2.55), .01); e1 = hat_at(np.array(HL + 0), np.array(2.85), .01)
p = np.array([e0, e1 + A(.02, .10, -.02) * U, e1 + A(.18, .55, -.10) * U, e1 + A(.10, 1.10, -.50) * U, e1 + A(.34, 1.45, -1.10) * U, e1 + A(.14, 1.90, -1.62) * U, e1 + A(.40, 2.45, -2.00) * U])
f = spline(p, 6)
C = m.chain('stream', [f[0], f[len(f) // 4], f[len(f) // 2], f[len(f) * 3 // 4], f[-1]], 'head')
m.soft.append(dict(bones=C, w=.34, gain=.9, amp=5.0, phase=.6, lag=.9, most=30))
t = np.linspace(0, 1, len(f))
side = unit(A(1, .15, .25))
N = np.cross(np.gradient(f, axis=0), side); N = N * np.sign(N[:, 2:3] + 1e-9)
g = band(f, N + np.outer(sin(t * 7) * .02, side), .17 * np.minimum(1, .5 + 3 * t) * np.minimum(1, .30 + 6 * (1 - t)), .036, True, 12, .12)
m._hang(g, C, p)

# ---- laces of liquorice for hair
RNG = np.random.default_rng(3)
f0 = m.HC + A(0, .40, -.10) * U
p = np.array([f0, f0 + A(0, .10, -.45) * U, f0 + A(0, .13, -.95) * U, f0 + A(0, .24, -1.45) * U])
C = m.chain('lace', p, 'head')
m.soft.append(dict(bones=C, w=.46, amp=1.8, phase=2, most=30))
for i, x in enumerate(np.linspace(-1.15, 1.15, 8)):
    o = m.HC + A(.40 * sin(x), .36 * cos(x) + .02, -.06) * U
    L = 1.15 + .35 * cos(x) + RNG.uniform(-.12, .12)
    q = spline(np.array([o, o + A(.10 * sin(x), .12, -.30 * L) * U, o + A(.16 * sin(x) + RNG.uniform(-.05, .05), .10, -.66 * L) * U, o + A(.22 * sin(x), .22 + .05 * cos(x), -L) * U]), 5)
    t = np.linspace(0, 1, len(q))
    m._hang(twist(q, .062 * U * np.minimum(1, .7 + t * 2) * np.minimum(1, .25 + 4 * (1 - t)), 2.6, 9, 3, .22, up=A(1, 0, 0)), C, p)

# ---- a ribbon wound high round the throat
a = pi + np.linspace(0, 2 * pi * 3.0, 76)
k = np.linspace(0, 1, 76)
r = .27 + .15 * (1 - k) + .012
P = m.P['neck'] * [0, 1, 0] + A(0, 0, m.M(A(0, 0, 1.352))[2]) + np.stack([1.08 * r * sin(a), .02 - r * cos(a), .36 * k + .03 * cos(a)], 1) * U
g = band(P, np.stack([sin(a), -cos(a), 0 * a + .25], 1), .115 * np.minimum(1, .4 + 9 * np.minimum(k, 1 - k)), .05, True, 12, .20)
w = np.concatenate([np.repeat(np.clip(1.1 - 1.1 * k, 0, 1), 12), [1, 0]])
g.w = ('map', {'chest': w, 'neck': 1 - w}, 0)
m.add(g)

# ---- jacket: pink, close and smooth; a black ribbon crosses it twice, a wide sash of black coils at the waist
bust = lambda c: 136.0 - c.z - .14 * np.maximum(c.ax - 12, 0) ** 1.3
m.shell(lambda c: lo(c.z - 88, bust(c), hi(c.trunk, 97 - c.z) + 2.5), .038, lambda c: ramp([(0, P0), (.55, P1), (.72, P1), (.86, K2), (1, K1)], np.clip((c.z - 90) / 38, 0, 1)), None, mat='bone', relax=12)


def girdle(a, z, w, pink, off, th=.040, cup=.12, sides=12):
    """A ribbon round the trunk: angles a, heights z in cm."""
    P = m.torso(a, z, off * U)
    for _ in range(3):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    N = np.stack([sin(a), -cos(a), 0 * a + .05], 1)
    g = band(P, N, w, th, pink, sides, cup)
    kd = KDTree(len(m.V))
    for i, v in enumerate(m.V):
        kd.insert(v, i)
    kd.balance()
    W_ = np.array([np.mean([m.W[k_] for _, k_, _ in kd.find_n(p_, 6)], axis=0) for p_ in P])
    W_ = np.vstack([np.repeat(W_, sides, 0), W_[:1], W_[-1:]])
    arm = [i for i, b in enumerate(BODY) if b[:4] in ('uppe', 'fore', 'hand')]
    W_[:, arm] = 0; W_ /= W_.sum(1, keepdims=True)
    g.w = ('map', {b: W_[:, i] for i, b in enumerate(BODY) if W_[:, i].max() > .004}, 0)
    m.add(g)


k = np.linspace(0, 1, 150)                                               # one long ribbon wound from the sash up to the breast, every turn over the last
girdle(pi + 2 * pi * 4 * k, 105.0 + 18.6 * k - 1.8 * cos(2 * pi * 4 * k + .5), .142 * np.minimum(1, .4 + 16 * np.minimum(k, 1 - k)), True, .062, .042, .16, 10)
k = np.linspace(0, 1, 56)                                                # a black one over it, from his right shoulder across the breast and round the back
girdle(1.30 - 2 * pi * k, 131.5 - 17.0 * sin(pi * k) ** .75, .165, True, .098)        # a pink one from his left shoulder, the black one crosses it
girdle(-1.30 + 2 * pi * k, 131.5 - 23.5 * sin(pi * k) ** .8, .150, False, .140)
for j in range(3):                                                       # the sash
    k = np.linspace(0, 1, 44)
    girdle(-1.5 + .35 * j + 2 * pi * 1.04 * k, 106.4 - 3.9 * j + 1.5 * sin(2 * pi * k + .6), .135, j == 1, .105 + .012 * (j == 1), .05, .25)
o = m.torso(np.array([.55]), 101.5, np.array([.21 * U]))[0]              # its knot, two short loops
nr = unit(A(sin(.55), -cos(.55), .1))
for s_, L, sp in ((1, .42, .35), (-1, .34, .5)):
    x = np.linspace(0, 2 * pi, 22)[1:-1]
    d = unit(np.cross(UP, nr) * s_ + UP * sp)
    P = o + np.outer((.5 - .5 * cos(x)) * L * U, d) + np.outer(sin(x) * .10 * U, nr)
    m.add(band(P, np.cross(np.gradient(P, axis=0), np.cross(d, nr)), .13 * (.45 + .55 * sin(x / 2)), .034, s_ > 0, 10, 0), 'hips')
m.add(ball((.10 * U, .085 * U, .11 * U), 18, 12).move(*(o + nr * .03 * U)).grad(P0, P2).use('gem'), 'hips')

# ---- sleeves and legs: pink under, black wound over it; the boots the other way round
m.shell(lambda c: lo((c.up - .02) * 29, (1.03 - c.up) * 29, c.arm + 3), .034, lambda c: glz(1 - .7 * c.up), None, mat='gem', relax=5)
m.shell(lambda c: lo((c.fo + .03) * 24, (1.0 - c.fo) * 24, c.arm), .034, lambda c: glz(.4 + .5 * c.fo), None, mat='gem', relax=5)
m.shell(lambda c: lo(95 - c.z, (.99 - c.th) * 40, -c.arm - 1), .024, lambda c: ramp([(0, '#8a3c68'), (1, '#6a2c50')], np.clip(c.th, 0, 1)), None, mat='gem', relax=5)
n0 = len(m.parts); m.shoes(K1, K0, shaft=None, trim=None); lighter(n0, .62)
m.shell(lambda c: lo((c.th - .62) * 40, (1.0 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, K2), (.4, K1), (1, K0)], (c.th - .6) / 1.2), None, mat='gem', relax=8)
for q_, n_ in SIDES:
    wind('upper' + n_, .30, .98, 1.7, .075, .060, False, .5)
    wind('fore' + n_, .05, .62, 1.6, .070, .060, False, 1.2)
    wind('fore' + n_, .60, 1.02, 1.55, .125, .085, True, 0, None, lambda k: .085 * (1 - k) ** 1.4, 1, .24)      # the cuff: one coil, wide at its mouth
    wind('thigh' + n_, .16, .62, 2.1, .125, .050, True, .8)
    wind('shin' + n_, .14, .96, 2.6, .085, .072, True, .3)
    wind('thigh' + n_, .66, .56, 1.25, .150, .085, True, 1.0, None, lambda k: .075 * k, 1, .22)                # the turned-over top of the boot

# ---- shoulders: loops of ribbon like the bow on a gift, large on his left
for q_, n_ in SIDES:
    n0 = len(m.parts)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .06, .0, .10) * U
    big = 1.22 if q_ > 0 else 1.02
    for i, (an, up_, L, w, pink) in enumerate(((-58, -.05, .62, .20, True), (52, -.05, .62, .20, True), (-24, .12, .78, .21, False), (20, .16, .80, .21, True), (-2, .52, .62, .19, True))):
        d = unit(A(q_ * cos(math.radians(an)), sin(math.radians(an)), up_))
        nr = unit(np.cross(np.cross(d, UP), d))
        x = np.linspace(0, 2 * pi, 24)[1:-1]
        P = c + np.outer((.5 - .5 * cos(x)) * L * big * U, d) + np.outer(sin(x) * .135 * big * U, nr) - np.outer((.5 - .5 * cos(x)) ** 2 * .10 * U, UP)
        m.add(band(P, np.cross(np.gradient(P, axis=0), np.cross(nr, d)), w * big * (.42 + .58 * sin(x / 2)), .040, pink, 10, 0), 'upper' + n_)
    m.add(ball((.13 * U, .13 * U, .11 * U), 18, 12).move(*(c + UP * .06 * U)).grad(K0, K2).use('gem'), 'upper' + n_)
    for g in m.parts[n0:]:
        g.w = ('map', {'chest': np.full(len(g.v), .93), 'upper' + n_: np.full(len(g.v), .07)}, 0)

# ---------------------------------------------------------------- the coat: long ribbons that hang from the sash, pink over black
def strip(a0, z0, L, w, pink, off, flare, curl, name):
    """One hanging ribbon on its own two bones; its end rolls outwards."""
    o = m.torso(np.array([a0]), z0, np.array([off * U]))[0]
    r = A(sin(a0), -cos(a0), 0)
    q = np.concatenate([np.linspace(0, .84, 11), [.89, .93, .965, .985, 1]])
    P = o + np.outer(-q * L * U, UP) + np.outer(flare * U * (.55 * (1 - (1 - q) ** 1.7) + .45 * q ** 2), r)
    th = np.maximum(q - .84, 0) / .16
    P += np.outer(curl * U * th ** 1.6, r) + np.outer(.09 * U * th ** 2, UP)
    g = band(P, np.cross(np.gradient(P, axis=0), A(cos(a0), sin(a0), 0)) * -1, w * (.72 + .28 * smoothstep(q, 0, .6)) * np.maximum(np.sqrt(np.maximum(1 - (1 - np.minimum(1, (1 - q) * L / w / 1.1)) ** 2, 0)), .10), .036, pink, 12, .14)
    m.bone(f'{name}0', P[0], P[7], 'hips'); m.bone(f'{name}0b', P[7], P[-1], f'{name}0')
    m._sk.append((name, [a0 % (2 * pi)], 4))
    m.soft.append(dict(bones=[f'{name}0', f'{name}0b'], w=.50, gain=.55, amp=1.6, phase=a0 * 2, axis=(cos(a0), sin(a0), 0), most=28))
    u, u2 = smoothstep(g.t, .02, .22), smoothstep(g.t, .34, .64)
    g.w = ('map', {'hips': 1 - u, f'{name}0': u * (1 - u2), f'{name}0b': u * u2}, 0)
    m.add(g)


for i, (a0, L, w, pink) in enumerate(((.62, 2.15, .150, False), (.40, 1.80, .165, True), (-.10, 1.30, .150, True), (-.46, 1.62, .150, False))):      # the ends of the sash
    strip(a0, 98.8, L, w, pink, (.175, .20, .15, .13)[i], .62, .12, f'fr{i}x')
NB = 8
for i in range(NB):                                                      # the upper row
    a0 = math.radians(52 + 256 * i / (NB - 1))
    strip(a0, 98.5, 2.55 + .45 * sin(math.radians(180 * i / (NB - 1))) + .12 * (i % 2), .245, True, .135, .92, .16, f'pk{i}x')
for i in range(NB - 1):                                                  # the lower one shows between them
    a0 = math.radians(52 + 256 * (i + .5) / (NB - 1))
    strip(a0, 98.0, 2.95 + .40 * sin(math.radians(180 * (i + .5) / (NB - 1))), .215, False, .085, .84, .13, f'bk{i}x')

# ---------------------------------------------------------------- the whip-blade
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
m.add(twist(np.array([B(0, 0, z) for z in np.linspace(-.42, .30, 10)]), .058 * U, 1.6, 12, 3, .12, up=pn), 'hand.R')
m.add(ball((.085 * U,) * 3, 16, 10).move(*B(0, 0, -.46)).grad(P0, P2).use('gem'), 'hand.R')
x = np.linspace(0, 2 * pi * 1.15, 30)                                    # guard: one loop of ribbon round the fist
P = np.array([B(.27 * sin(v) * (1 - .15 * v / 7), .27 * cos(v) * .9, .30 - .72 * (v / x[-1]) ** 1.4) for v in x])
m.add(band(P, np.array([sd_ * sin(v) + pn * cos(v) for v in x]), .070 * np.minimum(1, .4 + 6 * np.minimum(np.linspace(0, 1, 30), 1 - np.linspace(0, 1, 30))), .040, True, 10, .1), 'hand.R')
m.add(lathe([(0, -.05), (.12, -.04), (.17, .02), (.14, .07), (.08, .10), (0, .10)], 28, 2, 180).scale(U).aim(B(0, 0, .30), ax, pn).grad(P0, P2, tuple(ax)).use('gem'), 'hand.R')
NW, SEG, W0_ = 18, .134, .36                                             # joints of the whip, the length of one in metres, where it leaves the hilt
WB = []
for i in range(NW):
    a_, b_ = g_ + ax * (W0_ * U + SEG * i), g_ + ax * (W0_ * U + SEG * (i + 1))
    WB.append(m.bone(f'whip{i}', a_, b_, 'hand.R' if i == 0 else f'whip{i - 1}'))
LW = SEG * NW
nr_ = 4 * NW + 1
z = np.linspace(0, 1, nr_)
R = U * np.interp(z, [0, .05, .5, .86, .90, 1], [.088, .082, .070, .054, .056, .03])
g = twist(np.array([g_ + ax * (W0_ * U + LW * .90 * v) for v in z]), R, 9, 12, 3, .20, up=pn)
v = np.linspace(0, 1, 16)                                                # and its end: a long leaf of hard sugar
P = np.array([g_ + ax * (W0_ * U + LW * (.86 + .16 * x_)) for x_ in v])
lf = sweep(P, pn, U * (np.interp(v, [0, .30, .55, 1], [.03, .150, .13, .004])), U * np.interp(v, [0, .4, 1], [.03, .030, .004]), 0, 12, .012 * U, True, .85)
lf.col[:, :3] = ramp([(0, P1), (.45, P3), (1, C2)], lf.t); lf.tint(P0, .8 * smoothstep(np.abs(lf.u), .30, .12) * smoothstep(lf.t, .9, .4))
for part in (g, lf.use('gem')):
    s = np.clip(((part.v - g_) @ ax - W0_ * U) / SEG, 0, NW - 1e-6)
    w = {}
    for i in range(NW):
        w[f'whip{i}'] = np.clip(1.5 - np.abs(s - (i + .5)) * 1.0, 0, 1) ** 2 * (np.abs(s - (i + .5)) < 1.0)
    tot = sum(w.values())
    part.w = ('map', {k_: v_ / tot for k_, v_ in w.items()}, 0)
    m.add(part)


# ---------------------------------------------------------------- posture
def pose(p, r, tip, rp, l, lt, lp, rpole=(-.8, .5, -.7), lpole=(.9, .4, -.6)):
    """Hilt at r pointing along tip, palm to rp; the left hand at l, thumb along lt, palm to lp."""
    m.hold(p, -1, r, tip, rp, rpole)
    m.hold(p, 1, l, lt, lp, lpole)
    return p


def stand(d=0.0, head=0):
    p = m.stand(1, -10, 1.15, 10 + head)
    p['hips']['loc'] = tuple(A(*p['hips']['loc']) - A(0, 0, .5 * d))
    p['chest'] = tuple(A(*p['chest']) + A(-3 - 60 * d, 0, 0)); p['head'] = tuple(A(*p['head']) + A(5, 4, 0))
    return p


READY = pose(stand(), (-.50, -.26, .98), (-.62, -.62, -.42), (.5, -.6, -.6), (.375, -.170, 1.690), (-.45, -.30, .80), (-.80, .20, -.45))
BREATH = pose(stand(.016, -4), (-.51, -.27, 1.00), (-.62, -.60, -.44), (.5, -.6, -.6), (.375, -.176, 1.682), (-.45, -.30, .80), (-.80, .20, -.45))


def curve(t, f):
    k = sorted(t)
    return np.array([float(pchip(k, [np.atleast_1d(t[q])[i] for q in k], float(f))) for i in range(len(np.atleast_1d(t[k[0]])))])


def rest_dir(s, f, L):
    """How the whip hangs when he is at ease: out and down to the ground, along it, and up again in a curl. s 0..1 along it."""
    w = 2 * pi * f / L
    a = np.interp(s, [0, .08, .36, .43, .49, .80, .89, 1], [-46, -68, -70, -40, -4, 0, 44, 78]) + 4 * sin(w - 4 * s) * (s > .75)
    h = np.interp(s, [0, .36, .45, .82, 1], [-52, -50, -30, 330, 400]) + 6 * sin(w - 3 * s) * (s > .75)
    a, h = math.radians(a), math.radians(h)
    return A(sin(h) * cos(a), -cos(h) * cos(a), sin(a))


def whip(lead=None, own=None, lag=9.0, stretch=None):
    """Lays the whip on every frame. own: weight of the lash (0 = at rest). lead(t) = where the hilt sends it at time t; each joint does the same a little later."""
    def live(a, f):
        k = 0.0 if own is None else float(curve(own, f)[0])
        st = 1.0 if stretch is None else float(curve(stretch, f)[0])
        p = np.array(a.at('hand.R', m.bones['whip0'][0]))
        q0 = a.d('hand.R').to_quaternion()
        d0 = unit(np.array(q0 @ Vector(ax)))
        q, prev = q0, Vector(d0)
        for i in range(NW):
            s = (i + .5) / NW
            d = rest_dir(s, f, a.L) * (1 - k)
            if k:
                d = d + unit(lead(f - lag * s)) * k
            d = unit(unit(d) * min(1, .25 + 1.1 * i) + d0 * max(0, .75 - 1.1 * i))
            z = p[2] + d[2] * SEG * st                                   # never through the floor
            if z < .035:
                d[2] = (.035 - p[2]) / (SEG * st); h = np.hypot(d[0], d[1]); d[:2] *= math.sqrt(max(1 - d[2] ** 2, .02)) / (h + 1e-9)
            v = Vector(d).normalized()
            q = prev.rotation_difference(v) @ q; prev = v
            a.put(f'whip{i}', p, q, (1, st, 1))
            p = p + d * SEG * st
    return live


m.stance(READY)


def turned(p, ang, x=0.0, y=0.0, z=0.0):
    """The whole pose turned about his own axis by ang degrees and carried to x, y, z (metres). Hands and feet go with it."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    M_ = np.array(Matrix.Rotation(math.radians(ang), 3, 'Z'))
    q['root'] = dict(rot=(0, 0, ang), loc=(x, y, z))
    q['_ik'] = {k: (tuple(M_ @ A(*t) + A(x, y, z)), tuple(M_ @ A(*po))) for k, (t, po) in p['_ik'].items()}
    return q


# ---------------------------------------------------------------- effects: they stand in the world and do not turn with him
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def light(P, N, w, c0, c1, al=1.0):
    """A band of light along P, bright in the middle."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T, S, _ = frame_along(P, N)
    w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]; n = len(P)
    V = np.vstack([P - S * w, P - S * w * .35, P + S * w * .35, P + S * w])
    c = np.vstack([np.tile([*rgb(x), a_], (n, 1)) for x, a_ in ((c1, 0), (c0, al), (c0, al), (c1, 0))])
    return Geo(V, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(3) for i in range(n - 1)], c, mat='fx', sharp=180)


ECY = -2.15
t = np.linspace(0, 2 * pi, 97)
E8 = np.stack([1.12 * sin(t), ECY + .16 * cos(t), 1.22 + .56 * sin(2 * t)], 1)      # the lying eight that the ribbon cuts into the air
E8N = np.tile(FRONT, (97, 1))
N8 = 12
for i in range(N8):
    a, b = int(96 * i / N8), min(97, int(96 * (i + 1) / N8) + 2)
    n = fxb(f'fx_eight{i}', E8[(a + b) // 2])
    m.add(light(E8[a:b], E8N[a:b], .215, '#ff7fba', '#c93f84', .72), n)
    m.add(light(E8[a:b] + A(0, .012, 0), E8N[a:b], .085, '#ffffff', '#ffd3e6', 1.0), n)
END = A(-.10, -3.60, 1.28)
O_ = A(-.18, -1.55, 1.36)
AX = unit(END - O_)
ex = unit(np.cross(AX, UP)); ey = np.cross(ex, AX)
for k in range(2):                                                      # two ribbons that wind round the last thrust
    n = fxb(f'fx_coil{k}', O_, AX, 1.0)
    q = np.linspace(0, 1, 46)
    r = .05 + .24 * sin(pi * q ** .8) ** .9
    an = 2 * pi * 2.3 * q + pi * k
    P = O_ + np.outer(q * np.linalg.norm(END - O_), AX) + np.outer(r * cos(an), ex) + np.outer(r * sin(an), ey)
    m.add(band(P, np.outer(cos(an), ex) + np.outer(sin(an), ey), .20 * np.minimum(1, .2 + 4 * np.minimum(q, 1 - q)), .045, k == 0, 8, .1), n)
fxb('fx_line', O_, AX, 1.0)
m.add(light(np.array([O_ + AX * x for x in np.linspace(-.1, 2.35, 8)]), UP, .12 * np.array([.2, .7, 1, 1, .9, .7, .45, .05]), '#ffffff', '#ff9fc8', 1.0), 'fx_line')
fxb('fx_star', END)
m.add(star(1.15, 6, .11, '#ffffff', '#ff9fc8').aim(END, (0, .8, .6), UP).move(0, .12, .08), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.85, .13, 60, '#ffffff', '#ff7db8', 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
CURL = []
for i in range(9):                                                      # snippets of ribbon, rolled up
    n = fxb(f'fx_curl{i}', END)
    a_ = 2 * pi * i / 9 + .3
    CURL.append(A(cos(a_) * (.75 + .22 * (i % 3)), .10 - .25 * (i % 3), sin(a_) * .75 + .35))
    x = np.linspace(0, 2 * pi * 1.25, 18)
    r = .105 - .009 * x
    P = END + np.stack([0 * x + .045 * (x / 4 - 1), r * cos(x), r * sin(x)], 1)
    m.add(band(P, np.stack([0 * x, cos(x), sin(x)], 1), .13 * np.minimum(1, .35 + 5 * np.minimum(np.linspace(0, 1, 18), 1 - np.linspace(0, 1, 18))), .05, i % 3 != 0, 8, .0), n)

COC = []                                                                # the cocoon: seven wide ribbons, one turn each, with one gap for the eyes
for i, (zc, r0, w, pink) in enumerate(((.17, .50, .60, True), (.42, .60, .62, False), (.70, .655, .68, True), (1.00, .665, .68, True), (1.28, .62, .60, False), (1.50, .555, .44, True), (1.86, .41, .60, True), (2.10, .20, .50, False))):
    n = fxb(f'fx_coc{i}', (0, -.03, zc), UP, .3)
    q = np.linspace(0, 1, 50)
    an = 2 * pi * 1.10 * q + 1.1 * i + pi
    lean = .055 * sin(an + 1.7 * i)
    r = r0 * (1 + .035 * (q - .5) * 2)
    P = np.stack([r * sin(an), -.03 - r * cos(an), zc + lean + .05 * (q - .5)], 1)
    up_ = {0: -.35, 1: -.18, 4: .22, 5: .42, 6: .95, 7: 2.2}.get(i, 0.0)
    m.add(band(P, np.stack([sin(an), -cos(an), 0 * an + up_], 1), w * np.minimum(1, .30 + 9 * np.minimum(q, 1 - q)), .075, pink, 12, .10), n)
    COC.append(n)
fxb('fx_floor', (0, 0, .04))
m.add(disc_ring(1.02, .15, 72, '#ffffff', '#ff8fc2', .95, 0).move(0, 0, .04), 'fx_floor')

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 32, 74), whip(), loop=True, step=3)


def arm(p, r, tip, l=None, rp=(.5, -.6, -.6), lt=(.2, -.5, .8), lp=(-.8, -.5, 0), rpole=(-.8, .4, -.6), lpole=(.9, .5, -.5)):
    return pose(p, r, tip, rp, l, lt, lp, rpole, lpole)


fg = lambda deep, wide, turn, lean, y=0.0, z=0.0: m.fight(-1, deep, wide, turn, lean, (0, y / U))
ATT, HIT = 74, 34
LAG = 8.0


def lead(t):
    """Where the hilt sends the ribbon: back over the shoulder, one and a quarter lying eights, then straight out."""
    ph = lambda x: 2 * pi * 1.25 * (x - 8) / 15
    if t < 0:
        return rest_dir(0, 0, ATT)
    K_ = {0: (-.62, -.62, -.42), 5: (-.35, .55, .75)}
    for x in range(8, 24):
        K_[x] = (1.05 * sin(ph(x)), -.80, .12 + .62 * sin(2 * ph(x)))
    K_[26] = (.02, -1, .02); K_[44] = (.03, -1, -.02); K_[56] = (-.45, -.80, -.30)
    return curve(K_, min(t, 56))


hatl = (.375, -.170, 1.690)
BACK_ = arm(fg(.35, .80, 30, -8, .08), (-.62, .10, 1.62), (-.25, .55, .8), (.42, -.42, 1.36), (.8, -.2, -.5))
SW1 = arm(fg(.40, .95, 34, 4, -.15), (.10, -.72, 1.42), (.80, -.60, .1), (.50, -.30, 1.22), (.1, .4, -.9))
SW2 = arm(fg(.42, 1.0, 26, 5, -.32), (-.66, -.72, 1.34), (-.80, -.60, .1), (.56, -.22, 1.26), (.3, -.3, -.9))
SW3 = arm(fg(.38, 1.0, 36, 3, -.46), (.06, -1.02, 1.46), (.80, -.55, .2), (.54, -.26, 1.34), (.1, .4, -.9))
CRACK = arm(fg(1.0, 1.35, 46, 14, -.98), (-.17, -1.62, 1.34), (.02, -1, .02), (.56, -.42, 1.56), (.5, -.3, -.8), (.5, .4, .75), (-.5, .2, .8), (-.7, .2, -.7), (.8, .6, .1))
HOLD = arm(fg(1.0, 1.35, 48, 15, -1.02), (-.17, -1.66, 1.33), (.03, -1, -.01), (.57, -.44, 1.58), (.5, -.3, -.8), (.5, .4, .75), (-.5, .2, .8), (-.7, .2, -.7), (.8, .6, .1))
HOME = arm(fg(.25, .85, 22, 2, -.35), (-.55, -.62, 1.08), (-.45, -.80, -.30), (.42, -.50, 1.60), (.5, -.6, -.6), (-.3, -.4, .8), (-.8, .3, -.4))
K = m.blink({}, 60)
for i in range(N8):
    f = 12 + int(round(1.35 * i))
    show(K, f'fx_eight{i}', (f, .4), (f + 2, 1.0), (f + 11, 1.0), (f + 14, .15))
for k in range(2):
    show(K, f'fx_coil{k}', (HIT - 5, (.4, .05, .4)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 9, (1.2, 1, 1.2)), (HIT + 14, (.08, 1, .08)))
show(K, 'fx_line', (HIT - 3, (1, .1, 1)), (HIT, (1.2, 1, 1.2)), (HIT + 5, (.3, 1.05, .3)), (HIT + 7, 0))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.15), (HIT + 6, .7), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.3), (HIT + 9, 1.55), (HIT + 11, 0))
for i, d in enumerate(CURL):
    show(K, f'fx_curl{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.25, tuple(d), (90, 50 * i, 40)), (HIT + 14, 1.1, tuple(d * [1.35, 1.35, 1] - A(0, 0, .25)), (190, 80 * i, 90)), (HIT + 23, 0, tuple(d * [1.6, 1.6, 1] - A(0, 0, .95)), (290, 100 * i, 130)))
m.play('attack', ATT, {7: BACK_, 12: SW1, 17: SW2, 23: SW3, HIT - 2: CRACK, HIT + 11: HOLD, 58: HOME}, K,
       whip(lead, {0: 0, 5: 1, 50: 1, 66: 0, ATT: 0}, LAG, {0: 1, 26: 1, HIT: 1.12, HIT + 8: 1.05, 52: 1, ATT: 1}), hit=HIT)

DEF, GA, GB = 68, 16, 49
BOW = arm(fg(.75, .70, 24, 10, .06), (-.24, -.34, 1.02), (.55, -.45, .55), (.20, -.36, 1.12), (.5, .2, -.8), (-.6, .1, .6), (0, .9, 0))
BOW2 = arm(fg(.92, .72, 26, 14, .16), (-.24, -.27, .94), (.55, -.45, .55), (.20, -.29, 1.04), (.5, .2, -.8), (-.6, .1, .6), (0, .9, 0))


def coilup(t):
    """While he guards, the whip runs round him with the other ribbons."""
    x = .42 * t
    return A(sin(x), -cos(x), .10)


K = m.blink({}, 30, 60, shut=.4)
for i, n in enumerate(COC):
    f = 3 + i
    dz = -(.17, .42, .70, 1.0, 1.28, 1.5, 1.86, 2.10)[i]
    show(K, n, (f, (1.9, .25, 1.9), (0, 0, dz * .8), (0, 0, -300)), (f + 5, (1.35, .8, 1.35), (0, 0, dz * .25), (0, 0, -120)), (max(GA, f + 9), 1.0, (0, 0, 0), (0, 0, 0)), (28, 1.0, (0, 0, 0), (0, 0, 6)), (31, (.95, 1.03, .95), (0, 0, 0), (0, 0, 12)), (37, 1.0, (0, 0, 0), (0, 0, 14)),
         (GB + (7 - i) // 2, 1.0, (0, 0, 0), (0, 0, 20)), (GB + 6 + (7 - i) // 2, (1.45, .8, 1.45), (0, 0, dz * .3), (0, 0, 150)), (GB + 10 + (7 - i) // 2, (1.9, .08, 1.9), (0, 0, dz * .9), (0, 0, 280)))
show(K, 'fx_floor', (6, .3), (GA, 1.0), (28, .98), (32, 1.28), (38, 1.0), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: BOW, 28: BOW, 32: BOW2, 38: BOW, GB: BOW}, K, whip(coilup, {0: 0, 8: .9, GB: .9, 62: 0, DEF: 0}, 26.0), guard=(GA, GB))

# summon: a cocoon of ribbons that turns, opens and flies off him; he spins once out of it, the whip draws a circle, and he touches his hat
SUM = 62
CROUCH = arm(fg(1.55, .62, 10, 24, .06), (-.22, -.32, .74), (.55, -.45, .55), (.18, -.34, .84), (.5, .2, -.8), (-.6, .1, .6), (0, .9, 0))
CROUCH['head'] = (22, 0, 0); CROUCH['neck'] = (12, 0, 0)
SPIN = arm(m.fight(-1, .22, .40, 0, 2), (-.70, -.20, 1.50), (-.90, -.20, .30), (.62, .06, 1.12), (0, 0, -1), (.4, .3, -.8), (-.5, .2, -.6), (-.6, .4, -.8), (.6, .5, -.6))
BOLD = arm(m.stand(1, -14, 1.15, 14), (-.72, -.18, 1.42), (-.80, -.30, .52), hatl, (.4, -.5, -.7), (-.45, -.30, .80), (-.80, .20, -.45), (-.8, .4, -.5))
BOLD['chest'] = tuple(A(*BOLD['chest']) + A(-7, 0, 0))


def circle(t):
    x = 2 * pi * (t - 18) / 16
    return A(-cos(x), sin(x) * 1.0, .34 + .12 * sin(x)) if t > 18 else A(-1, -.2, .30)


W = {0: CROUCH, 9: CROUCH}
for f, an, z in ((17, -20, 0), (20, 45, .03), (22, 110, .05), (24, 180, .06), (26, 250, .04), (28, 310, .01)):
    W[f] = turned(SPIN, an, 0, 0, z)
W[35] = turned(BOLD, 360); W[45] = turned(BOLD, 360); W[SUM] = turned(READY, 360)
K = {}
for f_, v in ((0, .06), (10, .06), (18, 1.3), (32, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for i, n in enumerate(COC):
    dz = -(.17, .42, .70, 1.0, 1.28, 1.5, 1.86, 2.10)[i]
    f = 12 + (7 - i)
    show(K, n, (0, (1.0, .74, 1.0), (0, 0, dz * .22), (0, 0, -60)), (f, (1.0, .80, 1.0), (0, 0, dz * .20), (0, 0, 60)), (f + 6, (1.45, .85, 1.45), (0, 0, dz * .05), (0, 0, 230)), (f + 12, (2.1, .55, 2.1), (0, 0, dz * .3), (0, 0, 400)), (f + 16, (2.4, .05, 2.4), (0, 0, dz * .7), (0, 0, 470)))
show(K, 'fx_floor', (14, .3), (24, 1.1), (32, 1.6), (35, 0))
o_ = A(.20, -.30, 1.86) - END
show(K, 'fx_star', (37, .10, tuple(o_)), (41, .42, tuple(o_)), (47, .2, tuple(o_)), (49, 0, tuple(o_)))
for i, d in enumerate(CURL):
    o_ = A(0, 0, 1.2) - END
    show(K, f'fx_curl{i}', (22, .3, tuple(o_), (0, 0, 0)), (30, 1.0, tuple(o_ + d * 1.05), (90, 50 * i, 40)), (42, .9, tuple(o_ + d * 1.25 - A(0, 0, .35)), (190, 80 * i, 90)), (54, 0, tuple(o_ + d * 1.4 - A(0, 0, 1.0)), (290, 100 * i, 130)))
m.play('summon', SUM, W, K, whip(circle, {0: 0, 12: 0, 18: 1, 40: 1, 56: 0, SUM: 0}, 7.0))


def cost():
    import collections
    a = collections.Counter()
    for q in m.parts:
        a[(q.mat[:5], '/'.join(sorted(q.w[1]))[:26], q.sharp < 180)] += sum(len(f) - 2 for f in q.f)
    print(a.most_common(16))


def dress():
    """Cut the garments now and thin what the tailor made finer than such smooth forms need."""
    for f in [m, *m._forms]:
        n0 = len(m.parts); f._dress()
        for g in m.parts[n0:]:
            if f is not m and g.mat == 'bone':                           # the brim keeps the face in shadow all day: the mask carries a faint light of its own, shaded by hand
                n_, z = g.normals(), (g.v[:, 2] - m.HC[2]) / U
                t = np.clip(.52 + .30 * n_[:, 0] * -.7 - .30 * n_[:, 1] * .8 + .26 * n_[:, 2], 0, 1) * (1 - .30 * smoothstep(z, .12, .36))
                g.col[:, :3] = ramp([(0, '#9c4f75'), (.45, '#e58fb4'), (.80, '#ffd3e3'), (1, '#fff1f6')], t)
                g.use('glow:#ffc4da')
        for k in range(n0, len(m.parts)):
            if sum(len(q) - 2 for q in m.parts[k].f) > 700:
                one, rest = m.parts[k], m.parts
                m.parts = [one]; lighter(0, .55); m.parts = rest


if __name__ == '__main__':
    dress()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        if os.environ.get('VIEWS'):                                      # close looks: x,y,z,width,yaw,pitch;...
            v = [((q[:3], q[3]), q[4], q[5]) for q in (tuple(map(float, x.split(','))) for x in os.environ['VIEWS'].split(';'))]
        cost()
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=3, zoom=1.20, shift=(.005, 0)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5, soft=1)

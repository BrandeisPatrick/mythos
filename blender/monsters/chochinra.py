"""Chochinra, Lantern Wraith: a tall paper lantern that woke. Ribbed indigo paper between two lacquer rings, a torn mouth with the light behind it,
one narrow painted eye; below, cloth that thins out into smoke, and four small lanterns that circle it. The body folds flat like a real lantern.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

_ring = ring


class Wraith(Monster):
    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .80
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Wraith('chochinra', 'Chochinra, Lantern Wraith', attribute='FIRE', type='Zombie', level=3, atk=1100, defense=1900, range='ranged', reach=6.2,
           deck='Shadow', role='small', accent='#ffb066',
           lore='It hung before the inn for a hundred years and was never once blown out. '
                'The night the last guest left, it unhooked itself and went to look for him.')
N0, N1, N2, N3 = '#211e54', '#38347f', '#5d58b5', '#a5a3ea'             # midnight indigo, dark to light
SIL, SIL2, PALE, PAPER = '#e2e6f6', '#a9b0d4', '#f6f6ff', '#f7e9d2'
LAC, RED, RED2 = '#171436', '#d8392f', '#84161c'
F0, F1, F2, F3 = '#fff6cf', '#ffc65a', '#ff8427', '#d9350f'             # the fire

# ---------------------------------------------------------------- the paper body: angle a (0 = front, + = its left), height u 0..1
Z0, H, NR = .70, .66, 10
UM = .385                                                               # where the mouth splits it
Rs = lambda u: .128 + .092 * np.sin(np.pi * np.clip(np.asarray(u, float), 0, 1) ** .92) ** .62
R_ = lambda u: Rs(u) + .015 * np.abs(sin(pi * NR * np.asarray(u, float))) ** .75


def S(a, u, off=0.0, ribs=True):
    a, u, off = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, u, off)))
    r = (R_(u) if ribs else Rs(u) + .012) + off
    return np.stack([r * sin(a), -r * cos(a), Z0 + H * u], -1)


AM = 1.16                                                               # half the width of the mouth, radians


def tear(a, u):
    """How far a point lies from the torn mouth, in metres; positive on the paper."""
    s = np.clip(np.asarray(a, float) / AM, -1.4, 1.4)
    e = np.maximum(1 - np.abs(s) ** 2.2, 0)
    w = s + .05 * sin(5.3 * s + .8)
    fang = lambda x, k: np.maximum(1 - np.abs(2 * ((x * k) % 1) - 1) * 1.12, 0) ** 1.25
    tu = fang(w + .5, 3.0) * (.78 + .34 * sin(9 * s + 1.2)) * .165 * e ** .5                            # torn fangs: long above, short below
    tl = fang(w + .5 + 1 / 6, 3.0) * (.80 + .30 * sin(6 * s)) * .115 * e ** .5
    mid = UM + .075 * s ** 2 - .03
    up_, lo_ = mid + .200 * e ** .60 - tu, mid - .125 * e ** .60 + tl
    f = np.maximum(u - up_, lo_ - u) * H
    return np.where(np.abs(s) < 1, f, np.maximum(f, (np.abs(s) - 1) * AM * .25))


def grid_cut(nu, nv, field, off=0.0):
    """The body surface where field(a, u) > 0, cut cleanly along its border -> points (a, u), triangles, border loops."""
    t = np.linspace(-pi, pi, nu, endpoint=False)
    a, u = np.meshgrid(t - .62 * sin(t), np.linspace(0, 1, nv))                # denser in front, where the tears are
    P = np.stack([a.ravel(), u.ravel()], 1)
    i = np.arange(nu * nv).reshape(nv, nu); j = np.roll(i, -1, 1)
    F = np.vstack([np.stack([i[:-1].ravel(), j[:-1].ravel(), j[1:].ravel()], 1), np.stack([i[:-1].ravel(), j[1:].ravel(), i[1:].ravel()], 1)])
    ph = field(P[:, 0], P[:, 1])
    ph = np.where(np.abs(ph) < 1e-7, 1e-7, ph)
    E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    X = E[ph[E[:, 0]] * ph[E[:, 1]] < 0]
    best = {}
    for p, q in np.vstack([X, X[:, ::-1]]):                              # slide points that nearly lie on the border onto it
        t = ph[p] / (ph[p] - ph[q])
        if t < .3 and (p not in best or t < best[p][1]):
            best[p] = (q, t)
    P0 = P.copy()
    for p, (q, t) in best.items():
        P[p] = P0[p] + (P0[q] - P0[p]) * t; ph[p] = 0
    P, new, out = list(P), {}, []

    def mid(p, q):
        k = (min(p, q), max(p, q))
        if k not in new:
            t = ph[k[0]] / (ph[k[0]] - ph[k[1]])
            new[k] = len(P); P.append(P[k[0]] * (1 - t) + P[k[1]] * t)
        return new[k]
    for f in F:
        h = ph[f]
        if h.max() <= 0:
            continue
        if h.min() >= 0:
            out.append(tuple(f)); continue
        poly = []
        for k in range(3):
            p, q = f[k], f[(k + 1) % 3]
            if ph[p] >= 0:
                poly.append(p)
            if ph[p] * ph[q] < 0:
                poly.append(mid(p, q))
        out += [(poly[0], poly[k], poly[k + 1]) for k in range(1, len(poly) - 1)]
    P, out = np.array(P), np.array(out)
    use, inv = np.unique(out, return_inverse=True)
    P, out = P[use], inv.reshape(-1, 3)
    nxt, d = {}, {(q[k], q[(k + 1) % 3]) for q in out for k in range(3)}
    for p, q in d:
        if (q, p) not in d:
            nxt[p] = q
    loops = []
    while nxt:
        p = next(iter(nxt)); L = [p]
        while L[-1] in nxt:
            L.append(nxt.pop(L[-1]))
        loops.append(np.array(L[:-1]))
    return P, out, loops


# ---------------------------------------------------------------- bones: the lower half and the upper half have their own row
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('core', (0, 0, Z0), (0, 0, Z0 + .2), 'root')
UL, UU = np.array([0, .15, .30, .46]), np.array([.31, .46, .60, .80, 1.0])
for i, u in enumerate(UL):
    m.bone(f'lo{i}', (0, 0, Z0 + H * u), (0, 0, Z0 + H * u + .1), 'core')
for i, u in enumerate(UU):
    m.bone(f'up{i}', (0, 0, Z0 + H * u), (0, 0, Z0 + H * u + .1), 'core')
m.bone('cap', (0, 0, Z0 + H), (0, 0, Z0 + H + .2), 'core')
m.bone('lightL', (0, 0, Z0 + H * .15), (0, 0, Z0 + H * .15 + .1), 'core')
m.bone('lightU', (0, 0, Z0 + H * .60), (0, 0, Z0 + H * .60 + .1), 'core')
m.bone('lightT', (0, 0, Z0 + H + .05), (0, 0, Z0 + H + .15), 'core')
m.bone('flame', (0, -.02, Z0 + H * .16), (0, -.02, Z0 + H * .5), 'core')


def bw(a, u, front=None):
    """Weights: below the mouth the lower row, above it the upper row; at the back the paper stretches between them."""
    a, u = np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float))
    back = smoothstep(np.abs(a), AM * .92, 2.5)
    top = np.where(back < .02, (u > UM + .055 * (a / AM) ** 2 - .02) * 1.0, smoothstep((u - UM - .03) / (.16 * back + 1e-3), -1, 1))
    if front is not None:                                                # a hoop stays whole: it belongs to one jaw
        top = np.full(top.shape, float(front))
    w = {}
    for nm, K, sh in (('lo', UL, 1 - top), ('up', UU, top)):
        x = np.clip(np.interp(u, K, np.arange(len(K))), 0, len(K) - 1)
        for i in range(len(K)):
            w[f'{nm}{i}'] = np.maximum(1 - np.abs(x - i), 0) * sh
    return ('map', w, 0)


# ---------------------------------------------------------------- paper
P, T, loops = grid_cut(88, NR * 7 + 1, tear)
P0_ = P.copy()
f = tear(P[:, 0], P[:, 1])
d_ = np.where(np.abs(P[:, 0]) < AM * 1.25, f, .2)
g = Geo(S(P[:, 0], P[:, 1], .014 * np.exp(-(d_ / .016))), T, mat='skin', sharp=180)
if (g.normals() * (g.v - [0, 0, Z0 + H / 2]) * [1, 1, 0]).sum() < 0:
    g.f = [q[::-1] for q in g.f]
u, a = P[:, 1], P[:, 0]
rib = np.abs(sin(pi * NR * u))
g.col[:, :3] = ramp([(0, N0), (.30, N1), (.62, N2), (1, N1)], u * .9 + .06 * cos(a))
g.tint(N0, (1 - smoothstep(rib, .0, .55)) * .75)
g.tint(N3, smoothstep(rib, .75, 1) * .16)
g.tint('#b5476e', np.exp(-(d_ / .085)) * .55)                            # the light shines through the paper round the mouth
g.tint(F2, np.exp(-(d_ / .040)) * .75)
g.tint(F1, np.exp(-(d_ / .014)) * .80)
bk = np.exp(-((np.abs(a) - pi) / 1.05) ** 2 - ((u - .55) / .34) ** 2)      # the light falls through the paper on the back as well
g.tint('#c85a86', bk * .60); g.tint('#ff8f45', bk ** 2 * .75 * (.60 + .40 * rib)); g.tint(F1, bk ** 5 * .5)
g.w = bw(a, u)
m.add(g)
for L in loops:                                                          # the torn edge: a soft pale lip
    if len(L) < 12 or np.ptp(P[L, 1]) < .02:
        continue
    q = S(P[L, 0], P[L, 1], .014)
    A_, U_ = P[L, 0].copy(), P[L, 1].copy()
    for _ in range(1):
        q = q + ((np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2 - q) * .5
    c = cord(q, q * [1, 1, 0] - [0, 0, 0], .0030, .9, True, None, PAPER, 6, 'bone')
    c.w = bw(np.repeat(A_, 6), np.repeat(U_, 6))
    m.add(c)
for k in range(NR + 1):                                                  # the hoops: pale fine rims on the paper, dark bars across the mouth
    u_ = k / NR
    a_ = np.linspace(-pi, pi, 44, endpoint=False)
    ins = tear(a_, np.full(44, u_)) < -.004
    if ins.sum() and k not in (3, 4):
        continue
    q = S(a_, np.full(44, u_), -.002)
    c = cord(q, q * [1, 1, 0], .0062, 1, True, None, N0, 6, 'bone')
    s_ = np.repeat(ins, 6)
    c.paint(N2); c.tint('#5a1f12', s_ * 1.0)
    c.w = bw(np.repeat(a_, 6), np.full(44 * 6, u_), 0 if ins.any() else None)
    m.add(c)

# painted bands in pale ink: waves at the foot, a clean double line under the cap
for u0, n, am, r in ((.095, 9, .018, .0046), (.945, 0, 0, .0046)):
    a_ = np.linspace(-pi, pi, 108 if n else 60, endpoint=False)
    q = S(a_, u0 + am * cos(n * a_), .004, False)
    c = cord(q, q * [1, 1, 0], r, .6, True, None, SIL, 6, 'bone')
    c.w = bw(np.repeat(a_, 6), np.full(len(a_) * 6, u0))
    m.add(c)


def ink(pts, w, col=LAC, back=False, off=.013, mat='bone', n=30):
    """A brush stroke on the paper through (x, u) points, x in metres from the middle; w = half widths along it."""
    Q = spline(np.array(pts, float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q * [1, H], axis=0), axis=1))])
    t = np.linspace(0, d[-1], n)
    x, u = np.interp(t, d, Q[:, 0]), np.interp(t, d, Q[:, 1])
    a = x / Rs(u) + (pi if back else 0)
    q = S(a, u, off, False)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    g = sweep(q, S(a, u, 1.0, False) - S(a, u, 0, False), w, .0045, -.05, 10)
    g.paint(col).use(mat)
    g.w = bw(np.concatenate([np.repeat((a + pi) % (2 * pi) - pi, 10), [(a[0] + pi) % (2 * pi) - pi, (a[-1] + pi) % (2 * pi) - pi]]), np.concatenate([np.repeat(u, 10), [u[0], u[-1]]]))
    m.add(g)
    return q


# ---------------------------------------------------------------- the eye: one narrow painted eye that glows
UE = .770
eye_at = S(0., UE, .0, False)
m.bone('eye', eye_at, eye_at + A(0, 0, .08), 'core')
TI = -.16                                                                # it leans: never friendly
onf = lambda x, z: S(np.asarray(x) / Rs(UE), UE + (np.asarray(z) + TI * np.asarray(x)) / H, 0, False)


def almond(w, h0, h1, n=40, cx=0.0):
    t = np.linspace(0, 2 * pi, n, endpoint=False)
    x = cos(t); y = np.where(sin(t) > 0, h1, h0) * np.sign(sin(t)) * np.abs(sin(t)) ** 1.35
    return np.stack([cx + w * x, y], 1)


m.add(onto(flat(almond(.166, .034, .031), .005, .003), onf, .010).paint(LAC).use('bone'), 'eye')
g = onto(flat(almond(.140, .0215, .0135, 48), .005, .003, 7), onf, .0145)
x_ = g.v[:, 0]; g.col[:, :3] = ramp([(0, F0), (.16, F1), (.50, F2), (1, '#a81a08')], np.clip(np.hypot(x_ / .140, 0), 0, 1))
m.add(g.use('glow:#ff8a2a'), 'eye')
m.add(onto(flat(almond(.0085, .024, .016, 24)[:, ::1], .004, .003), onf, .0185).paint('#12030a').use('bone'), 'eye')
# brush strokes: the heavy lid, a brow that breaks upwards, tails at the corners
ink([(-.200, UE + .128), (-.12, UE + .120), (0, UE + .066), (.11, UE + .040), (.205, UE + .062)], [.002, .013, .019, .013, .002])
ink([(-.170, UE - .030), (-.05, UE - .060), (.11, UE - .092)], [.0015, .008, .0015])
for q in (1, -1):
    ink([(q * .140, UE - .035 * q), (q * .188, UE - .040 * q - .02), (q * .205, UE - .040 * q - .085), (q * .196, UE - .04 * q - .14)], [.008, .009, .005, .001])
# the back: a second face that sleeps. Light shows in the slits of its lids and leaks out along the folds of the paper
UB = .60
for q in (1, -1):
    ink([(q * .030, UB + .020), (q * .085, UB - .052), (q * .150, UB - .030), (q * .200, UB + .050)], [.002, .013, .013, .002], LAC, True, .012)
    ink([(q * .044, UB + .010), (q * .090, UB - .036), (q * .142, UB - .018), (q * .182, UB + .036)], [.001, .0085, .0085, .001], F1, True, .0175, 'glow:#ffc060')
    ink([(q * .024, UB + .110), (q * .090, UB + .165), (q * .185, UB + .130)], [.002, .012, .001], LAC, True, .012)
    for i in range(3):                                                   # lashes
        x = .085 + .040 * i
        ink([(q * x, UB - .058 + .012 * i), (q * (x + .012), UB - .110 + .016 * i)], [.0060, .001], LAC, True, .012, n=8)
ink([(-.075, .318), (-.024, .340), (.024, .340), (.075, .318)], [.001, .010, .010, .001], RED, True, .012)
ink([(-.050, .330), (0, .338), (.050, .330)], [.001, .0045, .001], F1, True, .0175, 'glow:#ffc060')
ink([(0, .845), (.026, .800), (0, .735), (-.026, .800), (0, .845)], [.004, .008, .008, .008, .004], RED, True, .012)
for k in range(2, NR):
    x = np.linspace(-1, 1, 17); w = 1.15 - .28 * abs(k / NR - .5)
    a_ = pi + w * x
    q = S(a_, k / NR, .0085)
    g = sweep(q, q * [1, 1, 0], .0062 * (1 - x ** 2) ** .7 + .0008, .0035, 0, 4)
    g.paint(F2).tint(F1, np.concatenate([np.repeat(1 - np.abs(x), 4), [0, 0]]))
    g.w = bw(np.concatenate([np.repeat((a_ + pi) % (2 * pi) - pi, 4), [a_[0], a_[-1] - 2 * pi]]), np.full(len(g.v), k / NR))
    m.add(g.use('glow:#ff9a3c'))

# ---------------------------------------------------------------- the light inside
for nm, u0, u1 in (('lightL', .03, UM + .02), ('lightU', UM - .02, .97)):
    a_ = np.linspace(1.30, 2 * pi - 1.30, 34)
    us = np.linspace(u0, u1, 9)
    G = [S(a_, x, -.024, False) for x in us]
    g = Geo(np.vstack(G), [(i * 34 + j + 34, i * 34 + j + 35, i * 34 + j + 1, i * 34 + j) for i in range(8) for j in range(33)], sharp=180)
    dd = np.hypot((np.repeat(us, 34) - UM) / .42, (np.tile(a_, 9) - pi) / 1.9)
    g.col[:, :3] = ramp([(0, F1), (.30, F2), (.62, '#c8320c'), (1, '#4a0c12')], np.clip(dd, 0, 1))
    m.add(g.use('glow:#ff7a24'), nm)
for r, h, c, mt, y in ((.082, .30, F1, 'glow:#ffb040', .03), (.050, .21, F0, 'glow:#ffe9a8', -.035)):      # the flame itself
    k = np.linspace(0, 1, 14)
    Q = np.stack([.018 * sin(k * 5) * k, y + 0 * k, Z0 + H * .17 + h * k], 1)
    m.add(tube(Q, r * np.maximum(sin(pi * (k * .93 + .07) ** .62) ** .9, .02), 18, 1, sharp=180).paint(c).use(mt), 'flame')

# ---------------------------------------------------------------- lacquer rings, bail, cords, a paper charm
rim = lambda prof, seg=56: lathe(prof, seg, 3, 180)
r1 = float(Rs(1.0)); r0 = float(Rs(0.0))
z1 = Z0 + H
BR = .226                                                               # a lacquer brim shades the eye; its sides sweep up
sweep_ = lambda a: .034 * np.abs(sin(a)) ** 3 - .004 * np.maximum(cos(a), 0) ** 2
pf = spline([(r1 - .034, .000), (r1 + .030, -.004), (BR - .018, -.024), (BR, -.024), (BR - .003, -.012), (r1 + .048, .020), (r1 + .018, .062), (r1 - .010, .094), (r1 - .032, .098), (r1 - .040, .080), (r1 - .034, .000)], 4)
a_ = np.linspace(-pi, pi, 72, endpoint=False)
br = lambda rr, zz: np.stack([rr * sin(a_), -rr * cos(a_), z1 + zz + sweep_(a_) * smoothstep(rr, r1 + .02, BR)], 1)
cap = rings([br(x, z) for x, z in pf])
cap.grad(N0, N1, 'z')
k = np.repeat(pf[:, 0], 72)
cap.tint(N2, smoothstep(np.abs(k - .188), .016, .003) * .55 * np.repeat(np.arange(len(pf)) > 14, 72))
m.add(cap.use('bone'), 'cap')
q = br(BR + .001, -.019)
m.add(cord(q, q * [1, 1, 0], .0070, 1, True, None, SIL, 8), 'cap')
for r, z, w in ((r1 - .020, z1 + .098, .0060),):
    m.add(_ring(r, w, 56, 8).move(0, 0, z).paint(SIL).use('metal'), 'cap')
m.add(_ring(r1 + .032, .0085, 56, 8).move(0, 0, z1 + .049).paint(RED).use('cloth'), 'cap')
g = lathe([(r1 - .030, z1 + .052), (.05, z1 + .060), (0, z1 + .062)], 32, 3, 180)                      # the open top: light behind a grille
g.col[:, :3] = ramp([(0, F0), (.5, F1), (1, F2)], np.linalg.norm(g.v[:, :2], axis=1) / r1)
m.add(g.use('glow:#ffa33a'), 'lightT')
m.add(lathe([(r1 - .032, z1 + .040), (.05, z1 + .034), (0, z1 + .032)], 28, 2, 180).paint(LAC).use('bone'), 'cap')      # dark when the light is out
for k in range(3):
    b0 = pi * k / 3 + .3
    q = np.array([(x * cos(b0), x * sin(b0), z1 + .078 + .012 * (1 - (x / r1) ** 2)) for x in np.linspace(-r1 + .036, r1 - .036, 9)])
    m.add(rod(q, .0085, 10, 2).paint(N1).use('bone'), 'cap')
m.add(ball((.026, .026, .018), 18, 10).move(0, 0, z1 + .092).paint(SIL).use('metal'), 'cap')
t = np.linspace(0, pi, 25)                                               # the bail: a crescent of dark horn with a silver spine
q = np.stack([(r1 + .040) * cos(t), 0 * t + .0, z1 + .040 + .185 * sin(t) ** .9], 1)
k_ = sin(t)
g = sweep(q, A(0, -1, 0), .008 + .020 * k_, .009 + .006 * k_, 0, 16)
g.paint(N1).tint(SIL, smoothstep(g.u, .35, .75) * .0 + smoothstep(np.abs(g.u), .30, .16) * .9)
m.add(g.use('bone'), 'cap')
for q in (1, -1):
    m.add(ball(.020, 18, 12).move(q * (r1 + .042), 0, z1 + .040).paint(SIL).use('metal'), 'cap')
hk = A(0, 0, z1 + .040 + .185)
m.add(_ring(.024, .0075, 24, 10).aim(hk + A(0, 0, .022), A(0, 1, 0), UP).paint(SIL).use('metal'), 'cap')
SOFT = []
for i, (q, L_) in enumerate(((1, .26), (-1, .20))):                      # two cords with tassels from the ends of the bail
    o = A(q * (BR - .010), -.030, z1 + .018)
    ch = m.chain('cordL' if q > 0 else 'cordR', [o, o + A(q * .035, -.01, -L_ * .45), o + A(q * .045, -.01, -L_ - .10)], 'cap')
    SOFT.append(dict(bones=ch, w=.6, gain=.5, amp=4, phase=i * 2, most=28))
    e = o + A(q * .045, -.01, -L_)
    m.add(rod([o, o + A(q * .035, -.01, -L_ * .45), e], .0070, 8, 6).paint(RED).use('cloth'), bones=ch)
    m.add(ball(.017, 14, 10).move(*e).paint(SIL).use('metal'), ch[1])
    m.add(lathe([(.006, 0), (.019, -.012), (.026, -.070), (.022, -.115), (0, -.112)], 16, 3, 180).move(*(e - UP * .012)).grad(RED2, RED, 'z').use('cloth'), ch[1])
foot = rim([(r0 - .035, Z0 + .012), (r0 + .024, Z0 + .012), (r0 + .040, Z0 - .006), (r0 + .034, Z0 - .034), (r0 + .012, Z0 - .052), (r0 - .030, Z0 - .054)])
foot.f = [q for q in foot.f if max(np.linalg.norm(foot.v[list(q)][:, :2], axis=1).min(), 0) > .01]
m.add(foot.grad(N1, N0, 'z').use('bone'), 'core')
for r, z, w in ((r0 + .0405, Z0 - .008, .0065),):
    m.add(_ring(r, w, 56, 8).move(0, 0, z).paint(SIL).use('metal'), 'core')
m.add(_ring(r0 + .030, .010, 56, 8).move(0, 0, Z0 - .040).paint(RED).use('cloth'), 'core')

# ---------------------------------------------------------------- cloth that turns to smoke
FL = unit(A(.30, 1, 0))                                                  # the draught that pulls the smoke
spine_ = lambda t: A(0, .01, Z0 - .03) + np.multiply.outer(np.asarray(t, float), A(0, 0, -.56)) + np.multiply.outer(np.asarray(t, float) ** 1.9 * .34, FL) + np.multiply.outer(.030 * sin(np.asarray(t, float) * 5), A(1, 0, 0))
TB = m.chain('tail', [spine_(np.array(x)) for x in (0, .33, .66, 1.0)], 'core')
SOFT.append(dict(bones=TB, w=.42, gain=.8, amp=3, phase=1, most=30))


def tw(t, names, root='core'):
    """Weights along a hanging chain."""
    f = np.asarray(t, float) * len(names)
    w = {root: 1 - smoothstep(f, 0, .5)}
    for i, b in enumerate(names):
        a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
        w[b] = a * (1 - (smoothstep(f, i + .5, i + 1.5) if i < len(names) - 1 else 0))
    return ('map', w, 0)


n_, ts = 72, np.linspace(0, 1, 20)
a_ = np.linspace(-pi, pi, n_, endpoint=False)
rows = []
for t in ts:
    r = np.interp(t, [0, .10, .30, .55, .80, 1.0], [.122, .150, .158, .122, .066, .010])
    fo = 1 + (.10 * cos(7 * a_ + 2.4 * t) + .05 * cos(3 * a_ + 5 * t)) * smoothstep(t, .02, .35)
    rows.append(spine_(np.array(t)) + np.stack([r * fo * sin(a_), -r * fo * cos(a_), 0 * a_], 1))
g = rings(rows)
g.col[:, :3] = ramp([(0, N0), (.35, N1), (.7, N2), (1, N3)], np.repeat(ts, n_))
g.tint(N0, np.repeat(smoothstep(ts, 0, .3), n_) * (.5 - .5 * np.concatenate([cos(7 * a_ + 2.4 * t) for t in ts])) * .55)
g.w = tw(np.repeat(ts, n_), TB)
m.add(g.use('cloth'))


def strip(nm, Q, nr, wd, cols, root='core', nb=4, trim=SIL, cup=-.22, sides=12, **soft):
    """A strip of old cloth with a pale edge on its own chain."""
    g = sweep(Q, nr, wd, .0055, cup, sides)
    g.col[:, :3] = ramp(cols, g.t)
    g.tint(N0, (~g.top) * .45)
    if trim:
        g.tint(trim, smoothstep(np.abs(g.u), .84, .92) * .85 * (g.t < .9))
    ch = m.chain(nm, [Q[int(x)] for x in np.linspace(0, len(Q) - 1, nb + 1)], root)
    g.w = tw(g.t, ch, root)
    m.add(g.use('cloth'))
    SOFT.append(dict(dict(bones=ch, w=.50, gain=.65, amp=4, lag=.9, most=30), **soft))


SMOKE = [(0, N0), (.28, N1), (.60, N2), (.86, N3), (1, PALE)]
rn = np.random.default_rng(8)
for i in range(12):                                                      # torn cloth, layer over layer; the draught thins it out to smoke
    b0 = 2 * pi * (i + .5) / 12 + rn.uniform(-.08, .08)
    b0 = (b0 + pi) % (2 * pi) - pi
    back = .5 - .5 * cos(b0)
    L_, w_ = .40 + .26 * back + (.10 if i % 2 else -.02) + rn.uniform(-.03, .03), .128 if i % 2 else .150
    t = np.linspace(0, 1, 22)
    r_ = A(sin(b0), -cos(b0), 0); sd = A(cos(b0), sin(b0), 0)
    ph = rn.uniform(0, 6)
    Q = A(0, 0, Z0 - .030) + r_ * (.128 + .010 * (i % 2)) + np.outer(.045 * sin(pi * np.minimum(t * 1.15, 1)) + .020 * t, r_) + np.outer(-L_ * t, UP) \
        + np.outer((.16 + .26 * back) * t ** 2.0, FL) + np.outer(.030 * sin(t * 6 + ph) * t, sd)
    lo_z = np.minimum(Q[:, 2], .14); Q[:, 2] = np.where(Q[:, 2] < .14, .14 - .10 * (1 - np.exp(-(.14 - lo_z) / .10)), Q[:, 2])
    nr = np.outer(np.ones(22), r_) + np.outer(.6 * sin(t * 3 + ph) * t, sd) + np.outer(.5 * t * back, UP)
    wd = w_ / 2 * (.80 + .25 * sin(pi * np.minimum(t * 1.8, 1))) * (1 - smoothstep(t, .30, 1.0) ** 1.05) + .0025
    strip(f'wisp{i}', Q, nr, wd, SMOKE, nb=3, phase=i * 1.3, axis=tuple(sd))
VEIL = [(0, N0), (.35, N1), (.68, N2), (.90, N3), (1, PALE)]
for q in (1, -1):                                                        # the shroud: long veils from the brim down its back, open in the middle
    n_ = 'L' if q > 0 else 'R'
    for k, (dx, L_, w_, dy) in enumerate(((.035, 1.0, .185, -.010), (.105, .74, .135, -.055), (-.022, .84, .100, .015))):
        Q = spline(np.array([(.160 + dx * .2, .010 + dy, -.022), (.235 + dx * .4, .025 + dy, -.050), (.305 + dx * .6, .035 + dy, -.26), (.325 + dx * .8, .080 + dy, -.56), (.365 + dx * 1.0, .220 + dy, -.84), (.430 + dx * 1.2, .440 + dy, -1.06)]) * [q, 1, 1], 5)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]) / 1.0
        x = np.linspace(0, d[-1] * L_, 26)
        Q = np.stack([np.interp(x, d, Q[:, c]) for c in range(3)], 1) + [0, 0, z1]
        t = np.linspace(0, 1, 26)
        Q[:, 0] += q * .022 * sin(t * 7 + k * 2 + q) * t
        nr = np.stack([q * (.75 - .25 * sin(t * 6 + k)), .75 + 0 * t, .15 + .5 * t ** 2], 1)
        wd = w_ / 2 * (.42 + .58 * smoothstep(t, 0, .22)) * (1 - smoothstep(t, .50, 1.0) ** 1.1) + .0025
        strip(f'veil{n_}{k}', Q, nr, wd, VEIL, 'cap', 4, cup=-.30, sides=14, phase=k * 1.4 + q, axis=(1, 0, 0), w=.38, most=34)

# ---------------------------------------------------------------- four small lanterns
LAN = []
for i in range(4):                                                      # all alike; size, height and distance belong to the place on the round trip
    sc, c = 1.0, A(0, 0, .85)
    b = m.bone(f'lan{i}', c, c + UP * .1, 'root')
    LAN.append((b, pi / 2 * i + .5))
    v = np.linspace(0, 1, 29)
    pf = [((.034 + .022 * sin(pi * x) ** .7 + .0050 * abs(sin(pi * 6 * x))) * sc, (-.072 + .144 * x) * sc) for x in v]
    g = lathe(pf, 28, 1, 180)
    zz = g.v[:, 2] / (.072 * sc)
    g.col[:, :3] = ramp([(0, F0), (.35, F1), (.8, F2), (1, F3)], np.abs(zz + .15))
    g.tint(F3, (1 - smoothstep(np.abs(sin(pi * 6 * np.clip((zz + 1) / 2, 0, 1))), 0, .5)) * .6)
    m.add(g.move(*c).use('glow:#ff9a3c'), b)
    for s_ in (1, -1):
        k = lathe([(0, .066 * s_), (.038, .066 * s_), (.044, .074 * s_), (.038, .088 * s_), (.018, .094 * s_), (0, .095 * s_)], 24, 2, 180).scale(sc)
        m.add(k.move(*c).paint(N1).use('bone'), b)
        m.add(_ring(.0435 * sc, .0045 * sc, 24, 8).move(*(c + UP * .075 * s_ * sc)).paint(SIL).use('metal'), b)
    m.add(_ring(.018 * sc, .0052 * sc, 18, 8).aim(c + UP * .110 * sc, A(0, 1, 0), UP).paint(SIL).use('metal'), b)
    m.add(rod([c - UP * .09 * sc, c - UP * .125 * sc], .0050 * sc, 8, 2).paint(RED).use('cloth'), b)
    m.add(lathe([(.004, 0), (.014, -.008), (.018, -.045), (.015, -.075), (0, -.073)], 14, 3, 180).scale(sc).move(*(c - UP * .122 * sc)).grad(RED2, RED, 'z').use('cloth'), b)


# ---------------------------------------------------------------- the living body: a few numbers for every frame place all its bones
BASE = dict(x=0, y=0, z=0, lean=-5, yaw=0, roll=0, bend=15, sway=0, fold=0, open=5, wide=1.0, light=1.0, eye=1.0, fire=1.0, spin=0.0, orbit=1.0, lift=0.0, small=1.0, grow=1.0)
V = lambda *x: Vector([float(v) for v in x])


def frame(p, u, upper):
    """Where the slice at height u goes, seen from the lower ring."""
    an, h = math.radians(p['bend']) * u + 1e-6, H * u * (1 - .88 * p['fold'])
    y, z = -(h / an) * (1 - math.cos(an)), (h / an) * math.sin(an)
    ro = math.radians(p['sway']) * u
    M = Matrix.Translation(V(h * math.sin(ro / 2), y, Z0 + z)) @ Matrix.Rotation(an, 4, 'X') @ Matrix.Rotation(ro, 4, 'Y') @ Matrix.Translation(V(0, 0, -Z0 - H * u))
    if upper:
        J = frame(p, UM + .03, False)
        c = J @ V(0, float(Rs(UM)) * .96, Z0 + H * (UM + .03))
        X = J.to_3x3() @ V(1, 0, 0)
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-p['open']), 4, X) @ Matrix.Translation(-c) @ M
    return M


MOUTHFX = []


def body(tr, L, loop=False):
    """live() for Act: tr = {number: {frame: value}}."""
    tab = {}
    for k, b in BASE.items():
        ks = dict(tr.get(k, {}))
        ks.setdefault(0, b); ks.setdefault(L, b if k != 'spin' else ks[max(ks)])
        x = sorted(ks)
        tab[k] = pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: float(v[f]) for k, v in tab.items()}
        w = 2 * pi * f / L
        if loop:
            p['z'] += .022 * math.sin(w); p['sway'] += 3.0 * math.sin(w + 1); p['roll'] += 1.5 * math.sin(w + .4); p['bend'] += 2.5 * math.sin(w + 2.2)
        p['fire'] *= 1 + .06 * math.sin(f * 2 * pi * 5 / 90) + .05 * math.sin(f * 2 * pi * 8 / 90 + 1)
        a._set('core', quat((p['lean'], p['roll'], p['yaw'])), V(p['x'], p['y'], p['z']), (p['grow'],) * 3)
        C = a.d('core').copy(); Cq = C.to_quaternion()
        sc = (p['wide'] * (1 + .10 * p['fold']), 1 - .88 * p['fold'], p['wide'] * (1 + .10 * p['fold']))

        def seat(b, u, up, s=None):
            M = C @ frame(p, u, up)
            a.put(b, M @ a.h[b], M.to_quaternion(), s)
        for i, u in enumerate(UL):
            seat(f'lo{i}', u, False, sc if i else (1 + .10 * p['fold'], sc[1], 1 + .10 * p['fold']))
        for i, u in enumerate(UU):
            seat(f'up{i}', u, True, sc if i < 4 else (1 + .10 * p['fold'], sc[1], 1 + .10 * p['fold']))
        seat('cap', 1.0, True)
        seat('eye', UE, True, (1, max(p['eye'], .03) * (1 - .8 * p['fold']), 1))
        li = max(p['light'], .001)
        for b, u, up in (('lightL', .15, False), ('lightU', .60, True), ('lightT', 1.0, True)):
            seat(b, u, up, (li, li * (sc[1] if u < 1 else 1), li))
        fi = max(p['fire'] * p['light'], .001)
        seat('flame', .16, False, (fi, fi * sc[1], fi))
        M = C @ frame(p, UM, False)
        at_ = M @ V(0, -float(Rs(UM)) * .30, Z0 + H * (UM + .02 + p['open'] * .0022))
        for b in MOUTHFX:
            if b in a.P and max(a.P[b][2]) > 1e-4:
                a._set(b, None, a.P[b][1] + at_ - a.h[b])
        for b, ph in LAN:
            t = ph + math.radians(p['spin'])
            hz = .90 - .36 * math.cos(t) + .06 * math.sin(2 * t) + p['lift']
            r = (.60 + .05 * math.cos(2 * t)) * p['orbit']; p_s = p['small'] * (.92 + .14 * math.cos(t))
            if p_s < .03:
                a.put(b, V(0, 0, Z0 + p['z']), None, .001); continue         # out: it waits inside the body
            a.put(b, V(p['x'] * .6 + r * math.sin(t), p['y'] * .6 - r * math.cos(t), hz), quat((7 * math.cos(t), 7 * math.sin(t), math.degrees(t))), max(p_s, .001))
    return live


def play(name, L, tr, keys=None, loop=False, step=2, **ev):
    m.clip(name, L, Act(m, L, keys or {}, body(tr, L, loop), SOFT, loop, step).done(), loop=loop, **ev)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def fire(Q, nr, wd, th, cols, al, sides=10, cup=0.0):
    """A closed tongue of fire along Q; al = (start, end) of its opacity."""
    g = sweep(Q, nr, wd, th, cup, sides)
    g.col = np.concatenate([ramp(cols, g.t), (al[0] + (al[1] - al[0]) * g.t)[:, None]], 1)
    return g.use('fx')


MO = S(0., UM, 0.) * [1, 1, 1]
END = A(0, -6.1, 1.20)
AX = unit(END - MO)
LEN = np.linalg.norm(END - MO)
ex, ez = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))


def path(t):
    """The long tongue: it swings from side to side and rears up at its end."""
    t = np.asarray(t, float)
    return MO + np.multiply.outer(t * LEN, AX) + np.multiply.outer(.34 * sin(t * 6.8) * t ** .8, ex) + np.multiply.outer(.26 * sin(t * pi * 1.5) * t + .30 * smoothstep(t, .82, 1.06), ez)


t = np.linspace(0, 1, 46)
Q = path(t)
for k, (w, c, al, up_, tm) in enumerate(((.36, [(0, F2), (.5, F3), (1, '#a81a0a')], (.90, .75), .0, 1.0), (.235, [(0, F1), (.5, F2), (1, F3)], (.95, .90), .02, .965), (.125, [(0, '#ffffff'), (.4, F0), (1, F1)], (1.0, .95), .04, .90))):
    n = fxb(f'fx_tongue{k}', MO, AX, 1.0)
    q = path(t * tm)
    wd = w * (.26 + .74 * smoothstep(t, 0, .40)) * (1 - smoothstep(t, .70, 1.0) ** 1.4) + .006
    wd = wd * (1 + .10 * sin(t * 26 + k))
    g = fire(q + np.outer(np.full(46, up_), UP), ez * .9 + ex * .1, wd, wd * .46, c, al, 14, .12)
    g.col[:, 3] *= smoothstep(g.t, .01, .09)                             # its root melts into the flame inside
    m.add(g, n)
    MOUTHFX.append(n)
rn = np.random.default_rng(3)
for i in range(2):                                                       # flames that lick off its edges, in two groups that flicker
    n = fxb(f'fx_lick{i}', MO, AX, 1.0); MOUTHFX.append(n)
    for k in range(9):
        t0 = .12 + .088 * k + .04 * i
        side_ = 1 if (k + i) % 2 else -1
        o = path(t0); tg = unit(path(t0 + .02) - path(t0 - .02))
        out = unit(ex * side_ * rn.uniform(.5, 1) + ez * rn.uniform(.35, 1.0))
        L_ = rn.uniform(.42, .72) * (.6 + .6 * t0)
        x = np.linspace(0, 1, 10)
        q = o + np.outer(x * L_, tg * .75) + np.outer(.16 * x + .34 * L_ * x ** 1.8, out)
        wd = .085 * sin(pi * (x * .92 + .08) ** .7) * (.6 + .6 * t0) + .003
        m.add(fire(q, np.cross(tg, out), wd, wd * .5, [(0, F1), (.45, F2), (1, F3)], (.95, .55), 8), n)
fxb('fx_star', END); fxb('fx_ring', END); fxb('fx_burn', END * [1, 1, 0] + UP * .04)
m.add(star(1.25, 6, .13, '#ffffff', F1).aim(END + A(0, .10, .05), unit(A(0, 1, .55)), UP), 'fx_star')
m.add(disc_ring(1.0, .20, 60, F0, F2, .95, 0).aim(END, unit(A(0, 1, .35)), UP), 'fx_ring')
m.add(disc_ring(1.15, .42, 60, F1, F3, .95, 0).move(*(END * [1, 1, 0] + UP * .04)), 'fx_burn')
BURST = []
for i in range(3):                                                       # the blow: flames that open like a flower
    n = fxb(f'fx_burst{i}', END - UP * .35); BURST.append(n)
    for k in range(6):
        b0 = 2 * pi * (k + i / 3) / 6
        d = unit(A(cos(b0), .25, sin(b0) * .9 + .45))
        x = np.linspace(0, 1, 12)
        L_ = (1.05, .82, .62)[i] * (1 + .15 * sin(k * 2.3))
        sd = unit(np.cross(d, A(0, 1, 0)))
        q = END - UP * .10 + np.outer(x * L_, d) + np.outer(.24 * L_ * sin(x * 3.6) * x, sd) + np.outer(.30 * x ** 2 * L_, UP)
        wd = .17 * L_ * sin(pi * (x * .93 + .07) ** .75) + .004
        m.add(fire(q, A(0, 1, 0), wd, wd * .5, ([(0, F1), (.5, F2), (1, F3)], [(0, F0), (.5, F1), (1, F2)], [(0, '#ffffff'), (.6, F0), (1, F1)])[i], (.98, .70), 8), n)
EMB = []
for i in range(10):
    n = fxb(f'fx_ember{i}', END)
    b0 = 2 * pi * i / 10
    EMB.append((n, A(cos(b0), .25 * sin(3 * b0), sin(b0) * .8 + .5)))
    x = np.linspace(0, 1, 8)
    m.add(sweep(END + np.stack([.03 * sin(x * 4), 0 * x, -.10 + .20 * x], 1), A(0, 1, 0), .036 * sin(pi * (x * .9 + .1) ** .7) + .002, .018 * sin(pi * (x * .9 + .1) ** .7) + .002, 0, 8).paint(F1 if i % 2 else F2).use('glow:#ffb040'), n)
fxb('fx_breath', MO, AX)                                                 # a ring of heat at the mouth
m.add(disc_ring(.40, .10, 48, F0, F2, .95, 0).aim(MO + AX * .12, AX, UP), 'fx_breath'); MOUTHFX.append('fx_breath')
# the defence: the whole lantern lights up, its face burns on the paper, two calm rings of light stand before it
n = m.bone('fx_glow', (0, 0, Z0), (0, 0, Z0 + .3), 'core')
P, T, _l = grid_cut(48, NR * 4 + 1, lambda a, u: tear(a, u) - .004)
g = Geo(S(P[:, 0], P[:, 1], .006), T, mat='fx', sharp=180)
if (g.normals() * (g.v - [0, 0, Z0 + H / 2]) * [1, 1, 0]).sum() < 0:
    g.f = [q[::-1] for q in g.f]
rb = np.abs(sin(pi * NR * P[:, 1]))
hot = np.clip(1 - np.abs(P[:, 1] - .48) * 1.5, 0, 1) * (.45 + .55 * rb)
g.col = np.concatenate([ramp([(0, '#c22a10'), (.45, F2), (1, F1)], hot), (.50 + .32 * hot)[:, None]], 1)
m.add(g, n)
n = m.bone('fx_face', (0, 0, Z0), (0, 0, Z0 + .3), 'core')


def burn(pts, w, c0=F0, c1=F1, off=.022, n_=26, al=1.0):
    """A line of fire on the front of the paper through (x, u) points."""
    Q = spline(np.array(pts, float), 8)
    t = np.linspace(0, len(Q) - 1, n_)
    x, u = np.interp(t, np.arange(len(Q)), Q[:, 0]), np.interp(t, np.arange(len(Q)), Q[:, 1])
    a = x / Rs(np.clip(u, 0, 1))
    q = S(a, np.clip(u, 0, 1), off, False) + UP * (np.maximum(u - 1, 0) * H)[:, None]
    g = sweep(q, S(a, .5, 1.0, False) - S(a, .5, 0, False), np.interp(np.linspace(0, 1, n_), np.linspace(0, 1, len(w)), w), .004, 0, 6)
    g.col = np.concatenate([ramp([(0, c1), (.5, c0), (1, c1)], g.t), np.full(len(g.v), al)[:, None]], 1)
    m.add(g.use('fx'), n)


burn([(-.185, UE + .062), (-.07, UE + .050), (.05, UE - .008), (.185, UE - .040)], [.003, .017, .017, .003])              # the eye, open and white-hot
burn([(-.180, UE + .052), (-.05, UE - .012), (.07, UE - .058), (.185, UE - .044)], [.003, .013, .013, .003])
burn([(-.215, UE + .175), (-.11, UE + .150), (.02, UE + .080), (.20, UE + .085)], [.002, .022, .020, .002], F1, F2)
for q in (1, -1):                                                        # flames stream up from the corners of eye and mouth
    burn([(q * .200, UE - .03 * q), (q * .235, UE + .04), (q * .215, UE + .14), (q * .245, UE + .24)], [.012, .015, .009, .001], F1, F2)
    burn([(q * .235, .40), (q * .275, .47), (q * .262, .56), (q * .300, .66)], [.014, .018, .011, .001], F1, F2)
for L in loops:                                                          # and the torn mouth is rimmed with fire
    if len(L) < 12 or np.ptp(P0_[L, 1]) < .02:
        continue
    q = S(P0_[L, 0], P0_[L, 1], .024)[::2]
    g = cord(q, q * [1, 1, 0], .0105, .6, True, None, F0, 6, 'fx')
    m.add(g, n)
for i, (R, w, y_, cc) in enumerate(((.98, .070, -.92, (F0, F2)), (.74, .045, -1.20, ('#ffffff', F1)))):
    n = fxb(f'fx_halo{i}', A(0, y_, 1.02), FRONT)
    m.add(disc_ring(R, w, 88, cc[0], cc[1], 1.0, .15).aim(A(0, y_, 1.02), FRONT, UP), n)
    m.add(disc_ring(R + .075, .075, 88, cc[1], cc[1], 0, .42).aim(A(0, y_, 1.02), FRONT, UP), n)
    for k in range(8 if i == 0 else 6):                                  # small still flames sit on the ring
        b = 2 * pi * k / (8 if i == 0 else 6)
        d = A(cos(b), 0, sin(b)); x = np.linspace(0, 1, 8)
        q = A(0, y_, 1.02) + np.outer(R + .01 + (.15 if i == 0 else .10) * x, d)
        m.add(fire(q, FRONT, .030 * sin(pi * (x * .92 + .06) ** .6) + .001, .006, [(0, F0), (.5, F1), (1, F2)], (1, .75), 6), n)
fxb('fx_ward2', (0, 0, .035))
m.add(disc_ring(1.05, .20, 72, F0, F2, .95, 0).move(0, 0, .035), 'fx_ward2')
fxb('fx_flash', (0, -.05, .95))
m.add(star(.95, 8, .16, '#ffffff', F1, .9).aim(A(0, -.42, .98), FRONT, UP), 'fx_flash')


# ---------------------------------------------------------------- moves
play('idle', 90, {'eye': {40: 1, 43: .08, 46: 1}, 'open': {22: 10, 58: 4}, 'spin': {0: 0, 30: 30, 60: 60, 90: 90}}, loop=True, step=3)

ATT, HIT = 66, 33
K = {}
for k in range(3):
    n = f'fx_tongue{k}'
    show(K, n, (21, (.5, .03, .5), (0, 0, 0)), (26, (.85, .40, .85), (0, 0, 0)), (HIT - 1, (1, 1.0, 1), (0, 0, 0)), (37, (1.12, 1.02, 1.10), (0, 0, 0)), (42, (.95, 1.0, .95), (0, 0, 0)), (47, (.12, 1.02, .12), (0, 0, 0)))
for i in range(2):
    show(K, f'fx_lick{i}', (22, (.5, .05, .5), (0, 0, 0)), (27, (.9, .45, .9), (0, 0, 0)), (HIT - 1, (1, 1, 1), (0, 0, 0)), (35 + i, (1.35, 1.0, 1.35), (0, 0, 0)), (38 + i, (.75, 1.01, .75), (0, 0, 0)), (42 + i, (1.25, 1.02, 1.25), (0, 0, 0)), (47, (.05, 1.02, .05), (0, 0, 0)))
show(K, 'fx_breath', (21, .3), (25, 1.0), (29, 1.5), (31, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .25), (HIT + 6, 1.35), (HIT + 10, 1.6), (HIT + 12, 0))
show(K, 'fx_burn', (HIT, .3), (HIT + 6, 1.05), (HIT + 15, 1.1), (HIT + 20, 0))
for i, n in enumerate(BURST):
    show(K, n, (HIT - 1 + i, .15, (0, 0, 0), (0, 0, 0)), (HIT + 4 + i, 1.15, (0, 0, 0), (0, 14, 0)), (HIT + 9 + i, .95, (0, 0, .10), (0, 24, 0)), (HIT + 15 + i, 0, (0, 0, .35), (0, 40, 0)))
for i, (n, d) in enumerate(EMB):
    show(K, n, (HIT + 1, .4, (0, 0, 0)), (HIT + 8, 1.4, tuple(d * .95)), (HIT + 16, 1.0, tuple(d * 1.3 + A(0, 0, .15))), (HIT + 22 + i % 4, 0, tuple(d * 1.45 + A(0, 0, .45))))
play('attack', ATT, dict(lean={9: -14, 17: -19, 22: 10, 30: 14, 43: 11, 55: -7}, bend={9: 6, 17: 0, 22: 20, 43: 20, 55: 14}, y={9: .05, 17: .11, 22: -.10, 43: -.07, 56: 0}, z={9: .03, 17: .07, 22: .0, 43: .02},
                         open={9: 2, 17: 0, 22: 44, 30: 50, 43: 46, 51: 3}, wide={9: 1.02, 17: 1.10, 21: .96, 25: 1.0, 43: 1.0}, eye={9: .7, 17: .45, 22: 1.55, 43: 1.45, 54: 1}, fire={9: .8, 17: .5, 22: 1.35, 43: 1.3, 54: 1},
                         sway={22: 3, 27: -3, 32: 3, 37: -3, 43: 0}, orbit={12: .78, 18: .70, 24: 1.22, 43: 1.18, 58: 1}, spin={0: 0, 17: 30, 24: 95, 43: 135, ATT: 180}, small={17: .75, 23: 1.25, 43: 1.15, 56: 1}), K, hit=HIT)

DEF, GA, GB = 66, 13, 46
K = {}
W_ = lambda w: (w, 1.0, w)
show(K, 'fx_glow', (4, W_(.98)), (12, W_(1.185)), (16, W_(1.145)), (GB, W_(1.145)), (GB + 7, W_(1.03)), (GB + 10, W_(.97)))
show(K, 'fx_face', (8, W_(.98)), (12, W_(1.19)), (16, W_(1.15)), (27, W_(1.15)), (31, W_(1.20)), (37, W_(1.15)), (GB, W_(1.15)), (GB + 5, W_(1.03)), (GB + 7, W_(.90)))
for i in range(2):
    s_ = 1 if i == 0 else -1
    show(K, f'fx_halo{i}', (GA - 6 + 2 * i, .15, (0, .5, 0), (0, 0, 0)), (GA + 1 + 2 * i, 1.0, (0, 0, 0), (0, 14 * s_, 0)), (27, 1.0, (0, 0, 0), (0, 30 * s_, 0)), (31, 1.10, (0, .14, 0), (0, 34 * s_, 0)), (37, 1.0, (0, 0, 0), (0, 41 * s_, 0)),
         (GB, 1.0, (0, 0, 0), (0, 52 * s_, 0)), (GB + 7, .2, (0, .6, 0), (0, 62 * s_, 0)))
show(K, 'fx_ward2', (6, .2), (GA + 2, .92), (27, .90), (31, 1.05), (37, .92), (GB, .92), (GB + 6, 0))
play('defend', DEF, dict(grow={4: .93, 12: 1.40, 16: 1.34, 27: 1.34, 31: 1.30, 37: 1.34, GB: 1.34, GB + 9: .97, GB + 14: 1}, wide={4: .95, 12: 1.16, 16: 1.12, GB: 1.12, GB + 9: 1}, z={4: -.03, 12: -.12, GB: -.12, GB + 9: 0},
                         y={12: 0, 27: 0, 31: .10, 37: 0, GB: 0}, lean={4: 4, 12: 0, 27: 0, 31: -4, 37: 0, GB: 0}, bend={4: 18, 11: 0, GB: 0, GB + 9: 12}, open={4: 0, 11: 0, GB: 0}, eye={4: .5, 12: 1.5, GB: 1.5, GB + 10: 1}, fire={4: .8, 12: 1.45, 31: 1.6, GB: 1.4},
                         spin={0: 0, 13: 50, GB: 110, DEF: 180}, orbit={12: 1.35, GB: 1.35, GB + 12: 1}, small={12: 1.15, GB: 1.15}), K, guard=(GA, GB))

SUM = 62
K = {}
show(K, 'fx_ward2', (3, .2), (12, .75), (22, .65), (31, 1.2), (36, 0))
show(K, 'fx_flash', (28, .2), (32, 1.2), (38, 0))
show(K, 'fx_breath', (37, .3), (42, 1.2), (47, 1.8), (49, 0))
play('summon', SUM, dict(fold={0: 1.0, 20: 1.0, 24: .9, 31: -.09, 35: .03, 39: 0}, z={0: -.52, 6: -.52, 20: -.12, 25: -.08, 32: .07, 42: 0}, light={0: 0, 26: 0, 30: 1.0}, fire={0: .2, 26: .3, 31: 1.4, 46: 1.4, 54: 1}, eye={0: .04, 33: .04, 38: 1.6, 50: 1.2},
                         open={0: 0, 34: 0, 41: 40, 47: 36, 55: 5}, lean={0: 0, 24: 4, 32: -12, 41: 8, 48: 5}, bend={0: 0, 24: 4, 32: 8, 41: 18}, spin={0: -270, 14: -170, 30: -60, SUM: 0}, orbit={0: .5, 14: .9, 30: .8, 41: 1.2, 52: 1},
                         small={0: 0, 4: 0, 14: 1.1, 24: .9, 32: 1.2, 46: 1}, sway={36: 0, 40: 3, 44: -3, 48: 2}), K)

if '--parts' in sys.argv:
    T_ = {}
    for p_ in m.parts:
        k = (p_.mat, list(p_.w[1])[0][:5], len(p_.f)); T_[k] = T_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(T_.items(), key=lambda x: -x[1])[:30]:
        print(v, k)
if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=50, yaw=20, pitch=-7, zoom=1.36), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)

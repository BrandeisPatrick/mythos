"""Inkit, Paper Cat: a great cat that somebody painted and never finished. Its body is wet black-blue ink laid on in brush strokes that lift off and drip;
before its face it wears a white lacquered mask with vermilion lines, round its neck a rope with paper charms. Its two tails are brushes, one dipped in
black, one in vermilion. In the attack it becomes the stroke itself; in defence it is an ink circle that stands in the air, with the mask in the middle.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

_ring0 = ring


def torus(*a, **k):
    g = _ring0(*a, **k); g.sharp = 180
    return g


_lock = lock


def lock(P, nrm, W, thick, cols, strands=5, *a, rows=8, **k):
    """The kit's lock with fewer rows and strands: there are some two hundred of them here."""
    P, nrm = np.asarray(P, float), np.asarray(nrm, float)
    if len(P) > rows:
        i, j = np.linspace(0, len(P) - 1, rows), np.arange(len(P))
        if nrm.ndim == 2:
            nrm = np.stack([np.interp(i, j, nrm[:, c]) for c in range(3)], 1)
        P = np.stack([np.interp(i, j, P[:, c]) for c in range(3)], 1)
    return _lock(P, nrm, W, thick, cols, min(strands, 4), *a, **k)


class Cat(Monster):
    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat not in ('metal', 'gem') and geo.sharp < 180:
            geo.sharp = 180
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .80
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Cat('inkit', 'Inkit, Paper Cat', deck='Shadow', role='small', attribute='DARK', type='Beast', level=3, atk=1400, defense=1300, accent='#ff5a3c', range='melee', reach=3.4,
        lore='A calligrapher left one stroke unfinished, and by morning it had walked off the page. It still wears the paper, '
             'so that people will know which side of it to be afraid of.')
I0, I1, I2, I3 = '#17153f', '#2f2c78', '#5450ab', '#9a97e6'             # wet ink, dark to light
INKC = ('#1c1a4c', '#3d3994', '#9592e4')
PALE, SIL, SIL2 = '#fbf8f4', '#e4e6f6', '#a9aed2'
RED, RED2, GO, GO2 = '#db3a2a', '#8c1a1a', '#e9b851', '#8d6420'
STRAW, STRAW2 = '#efe2c4', '#b79f74'

# ---------------------------------------------------------------- bones. The head hangs on nothing: every frame it is put at the end of the neck, so it can stay when the body melts
SP = [(0, .70, 1.28), (0, .32, 1.31), (0, -.10, 1.30), (0, -.52, 1.33)]
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', (0, 0, 0), (0, 0, .2), 'root')
m.bone('hips', SP[0], SP[1], 'body'); m.bone('sp1', SP[1], SP[2], 'hips'); m.bone('sp2', SP[2], SP[3], 'sp1')
m.bone('chest', SP[3], (0, -.76, 1.44), 'sp2')
m.bone('neck1', (0, -.76, 1.44), (0, -.93, 1.54), 'chest'); m.bone('neck2', (0, -.93, 1.54), (0, -1.06, 1.62), 'neck1')
HC = A(0, -1.15, 1.66)
m.bone('head', HC, HC + UP * .2, 'root')
FJ = [A(.185, -.58, 1.18), A(.215, -.47, .84), A(.215, -.58, .40), A(.215, -.64, .05)]
BJ = [A(.165, .60, 1.18), A(.225, .38, .82), A(.215, .86, .43), A(.215, .74, .10)]
m.bone('fu.L', FJ[0], FJ[1], 'chest'); m.bone('ff.L', FJ[1], FJ[2], 'fu.L'); m.bone('fp.L', FJ[2], FJ[3], 'ff.L')
m.bone('hu.L', BJ[0], BJ[1], 'hips'); m.bone('hf.L', BJ[1], BJ[2], 'hu.L'); m.bone('hm.L', BJ[2], BJ[3], 'hf.L'); m.bone('hp.L', BJ[3], BJ[3] + A(0, -.14, -.04), 'hm.L')
m.mirror_bones()
CORE = ['hips', 'sp1', 'sp2', 'chest', 'neck1', 'neck2']
ALL = CORE + [b + q for b in ('fu', 'ff', 'fp', 'hu', 'hf', 'hm') for q in ('.L', '.R')]
SOFT = []

# ---------------------------------------------------------------- the body: long, lean and heavy in the shoulder, melted into one form
mir = lambda P: [np.array(p) * [-1, 1, 1] for p in P]
parts = [tube([(0, .96, 1.24), (0, .72, 1.27), (0, .36, 1.27), (0, .02, 1.24), (0, -.32, 1.20), (0, -.60, 1.22), (0, -.80, 1.34)],
              [(.10, .11), (.185, .205), (.170, .190), (.205, .245), (.235, .305), (.215, .300), (.150, .205)], 28, 6),
         tube([(0, -.56, 1.30), (0, -.78, 1.45), (0, -.96, 1.56), (0, -1.10, 1.63)], [(.200, .255), (.185, .215), (.160, .175), (.125, .130)], 24, 6)]
for S_ in (1, -1):
    k = np.array([S_, 1, 1])
    parts += [ball((.105, .20, .27), 20, 14).rot(-14).move(*(A(.150, -.55, 1.20) * k)), ball((.115, .235, .275), 20, 14).rot(16).move(*(A(.135, .60, 1.12) * k)),
              tube([p * k for p in (A(.165, -.60, 1.20), FJ[1] + A(-.005, .01, .06), FJ[1] + A(0, -.03, -.14), FJ[2] + A(0, 0, .06), FJ[2] + A(0, -.02, -.12), FJ[3] + A(0, 0, .08))],
                   [(.115, .165), (.094, .124), (.092, .106), (.066, .074), (.062, .068), (.072, .078)], 20, 5, up=(0, 1, 0)),
              tube([p * k for p in (A(.140, .62, 1.16), BJ[1] + A(-.02, .05, .10), BJ[1] + A(-.005, .10, -.06), BJ[2] + A(0, -.05, .10), BJ[2] + A(0, 0, .0), BJ[2] + A(0, -.05, -.17), BJ[3] + A(0, 0, .03))],
                   [(.130, .215), (.112, .172), (.094, .126), (.055, .074), (.055, .067), (.053, .057), (.064, .070)], 20, 5, up=(0, 1, 0))]
body = fuse(parts, .024, 7, 8000)
n = body.normals()
z, y = body.v[:, 2], body.v[:, 1]
body.col[:, :3] = ramp([(0, I0), (.45, I1), (1, I2)], np.clip(.18 + .46 * smoothstep(n[:, 2], -.6, .9) + .30 * smoothstep(z, .7, 1.5), 0, 1))
body.tint(I0, smoothstep(z, .62, .20) * .8)                              # the legs run out into dark, wet ink
bv = BVHTree.FromPolygons([tuple(v) for v in body.v], body.f)
m.add(body.use('skin'), bones=ALL, power=6)


def hit(o, d):
    h, n, _, _ = bv.ray_cast(Vector(o), Vector(d))
    return (np.array(h), np.array(n) * (1 if np.dot(n, d) < 0 else -1)) if h is not None else None


rn = np.random.default_rng(7)


def stroke(P, N, W, cols=INKC, strands=5, seed=0, thick=.016, lift=.05, bones=ALL, dry=.0, sheen=.3, cup=-.10, root=.62, taper=.52, off=.006):
    """One brush stroke on the body: it lies close at first and lifts off at its end."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    k = np.linspace(0, 1, len(P))
    for _ in range(3):
        P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .5
    g = lock(P + N * (off + lift * k ** 2.2)[:, None], N, W, thick, cols, strands, seed, sheen, taper, root, cup)
    if dry:
        g.tint(SIL, smoothstep(g.t, .55, 1) * dry)
    return m.add(g, bones=bones, power=6)


# ---- few long strokes: one sheaf over the shoulder, one over the haunch, two along the flank. Between them the ink stays calm and wet
seed = 0
SHEAF = []
for i in range(7):                                                       # shoulder: from the withers down and back
    t = i / 6
    SHEAF.append(((-.70 + .10 * t, 1.46 - .52 * t), (.50 - .06 * t, -.26 - .10 * t), .135 - .02 * t, .075))
for i in range(5):
    t = i / 4
    SHEAF.append(((-.50 + .06 * t, 1.36 - .40 * t), (.44, -.22 - .12 * t), .115, .10))
for i in range(7):                                                       # haunch
    t = i / 6
    SHEAF.append(((.28 + .10 * t, 1.40 - .62 * t), (.56 - .16 * t, -.24 - .08 * t), .135 - .025 * t, .080))
for i in range(4):
    t = i / 3
    SHEAF.append(((.44 + .06 * t, 1.26 - .36 * t), (.46, -.24 - .10 * t), .110, .11))
SHEAF += [((-.34, 1.36), (.74, -.02), .105, .02), ((-.22, 1.24), (.62, -.05), .080, .02), ((-.10, 1.13), (.44, -.07), .060, .02)]
for S_ in (1, -1):
    for i, ((y0, z0), (dy, dz), W, lift) in enumerate(SHEAF):
        P, N = [], []
        for t in np.linspace(0, 1, 13):
            h = hit((S_ * .9, y0 + dy * t, z0 + dz * t ** 1.35), (-S_, 0, 0))
            if h is None or h[0][0] * S_ < .02:
                if P:
                    P.append(P[-1] + A(0, dy / 12, dz / 12 * 1.2)); N.append(N[-1])
                continue
            P.append(h[0]); N.append(h[1])
        if len(P) < 8:
            continue
        seed += 1
        c = INKC if i % 3 else (I1, '#4a46a4', '#aba8ee')
        stroke(P, N, W * rn.uniform(.92, 1.08), c, 6, seed, .013, lift, dry=.16 + .22 * (i % 4 == 1), taper=.34, root=.16, sheen=.26, off=.001)
# ---- along the spine a crest that leans back like a wet ridge
for i, y0 in enumerate(np.linspace(-.66, .60, 8)):
    for S_ in (1, -1):
        P, N = [], []
        for t in np.linspace(0, 1, 11):
            h = hit((S_ * (.022 + .035 * t), y0 + .46 * t, 2.2), (0, 0, -1))
            if h:
                P.append(h[0]); N.append(h[1])
        if len(P) > 6:
            stroke(P, N, .092, INKC, 4, 400 + i * 2 + (S_ > 0), .018, .125 - .06 * abs(i - 2.5) / 5, taper=.36, root=.75)
# ---- fringes that hang and drip: behind the forelegs, under the belly, behind thighs and hocks
DRIP = []
for S_ in (1, -1):
    q = '.L' if S_ > 0 else '.R'
    k = np.array([S_, 1, 1])
    F_ = []
    for i in range(4):                                                   # behind the foreleg
        t = i / 3
        F_.append((FJ[1] * (1 - t) + FJ[2] * t + A(0, .075 - .02 * t, .02), A(0, .75, -.70), .24 - .06 * t, .085 - .02 * t, ['fu' + q, 'ff' + q, 'fp' + q]))
    for i in range(6):                                                   # behind thigh and shank
        t = i / 5
        o = A(.18, .80, 1.10) * (1 - t) + (BJ[2] + A(0, .045, .02)) * t + A(.01, .04 * sin(pi * t), 0)
        F_.append((o, A(.05, .80, -.62), .30 - .10 * t, .110 - .035 * t, ['hu' + q, 'hf' + q, 'hm' + q]))
    for i in range(7):                                                   # the belly
        t = i / 6
        h = hit((S_ * .085, -.50 + .92 * t, .5), (0, 0, 1))
        F_.append(((h[0] if h is not None else A(.08, 0, 1)) * [S_, 1, 1] + A(0, 0, .02), A(.10, .62, -.78), .27 + .06 * sin(pi * t) - .05 * t, .105, CORE[:4]))
    for i, (o, d, L, W, b) in enumerate(F_):
        t = np.linspace(0, 1, 9)
        d = unit(d)
        P = (o + np.outer(t * L, d) + np.outer(.05 * L / .3 * t ** 2, A(0, .3, -1))) * k
        g = lock(P, A(S_ * 1.0, .25, .30), W, .020, INKC, 4, 700 + i + (50 if S_ > 0 else 0), .25, .42, .70, -.1)
        g.tint(I0, smoothstep(g.t, .5, 1) * .5)
        m.add(g, bones=b, power=6)
        if i % 4 == 1:                                                   # a drop hangs from every fourth
            e = P[-1]
            DRIP.append((e, b))
            m.add(tube([e + A(0, 0, .030), e + A(0, 0, .004), e - A(0, 0, .030), e - A(0, 0, .052)], [.0035, .0085, .0165, .0085], 12, 4, sharp=180).paint(I1).tint(I3, lambda v, n: smoothstep(n[:, 2], .1, .9) * .5).use('gem'), bones=b, power=6)

# ---------------------------------------------------------------- paws and claws of ink
for S_ in (1, -1):
    q = '.L' if S_ > 0 else '.R'
    for (c, bn) in ((FJ[3] * [S_, 1, 1], 'fp'), (BJ[3] * [S_, 1, 1], 'hp')):
        c = c * [1, 1, 0]
        P = [ball((.096, .125, .066), 20, 12).move(*(c + A(0, -.015, .062)))]
        for i, x in enumerate((-.070, -.025, .025, .070)):
            P.append(ball((.035, .062, .042), 14, 9).move(*(c + A(x, -.128 + abs(x) * .55, .046))))
        g = fuse(P, .015, 4, 1000)
        g.grad(I0, I1, 'z')
        m.add(g.use('skin'), bn + q)
        for i, x in enumerate((-.072, -.026, .026, .072)):
            o = c + A(x, -.172 + abs(x) * .55, .058)
            C = spline([o, o + A(x * .12, -.040, .010), o + A(x * .22, -.076, -.014), o + A(x * .26, -.092, -.046)], 3)
            t = np.linspace(0, 1, len(C))
            m.add(tone(sweep(C, UP, .0155 * (1 - t ** 1.6) + .0025, .0190 * (1 - t ** 1.6) + .0025, 0, 8), [(0, I0), (.45, I2), (1, PALE)]).use('gem').surface('smooth'), bn + q)
        for i in range(3):                                               # a few short strokes run over the wrist onto the paw
            x = (i - 1) * .040
            h0 = c + A(x, .045, .235)
            t = np.linspace(0, 1, 8)
            P = h0 + np.outer(t, A(x * .35, -.095, -.135)) + np.outer(.045 * sin(pi * t), A(0, -1, 0))
            m.add(lock(P, A(x * 3, -1, .35), .058, .012, INKC, 3, 900 + i, .3, .5, .7), bn + q if bn == 'fp' else 'hm' + q)

# ---------------------------------------------------------------- the head: darkness and two lights, before it the mask
m.bone('jaw', HC + A(0, .02, -.085), HC + A(0, -.25, -.14), 'head')
MR = (.205, .200, .218)


def face(az, el, off=0.0):
    """The mask: a fox in white lacquer. az: 0 = nose, + its left; el up."""
    az, el, off = np.broadcast_arrays(*(np.asarray(x, float) for x in (az, el, off)))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    aa = np.abs(az)
    r = np.stack([x * MR[0], y * MR[1], z * MR[2]], -1)
    sn = np.exp(-(aa / .46) ** 2.6 - ((el + .27) / .34) ** 2)
    r[..., 1] -= .190 * sn + .030 * np.exp(-(aa / .22) ** 2 - ((el - .15) / .5) ** 2)                      # muzzle and the bridge of the nose
    r[..., 0] *= 1 - .26 * sn
    r[..., 2] -= .030 * sn
    r[..., 1] -= .026 * np.exp(-((el - .33 - .22 * aa) / .11) ** 2) * np.exp(-((aa - .55) / .42) ** 2)       # brow
    r[..., 1] += .030 * np.exp(-((aa - .60) / .26) ** 2 - ((el - .08 - .15 * aa) / .15) ** 2)                # sockets
    ck = np.exp(-((aa - 1.20) / .34) ** 2 - ((el + .20) / .26) ** 2)                                         # cheeks end in a point
    r[..., 0] += np.sign(az) * .046 * ck; r[..., 1] += .015 * ck
    nn = r / (np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9)
    return HC + r + nn * off[..., None]


EA, EE = .60, .115
eyeh = lambda a, e: (np.sqrt(((np.abs(a) - EA) / .245) ** 2 + ((e - EE - .42 * (np.abs(a) - EA)) / np.where(e > EE + .42 * (np.abs(a) - EA), .075, .100)) ** 2) - 1) * .09
edge_ = lambda a, e: np.minimum.reduce([(1.42 - .55 * np.abs(e + .16) - np.abs(a)) * .7, e + .56 + .13 * np.abs(a) ** 1.5 - .07 * np.exp(-(a / .20) ** 2), .98 - e - .10 * np.abs(a) + .10 * np.exp(-(a / .16) ** 2)])
mask_f = lambda a, e: np.minimum(edge_(a, e), eyeh(a, e))


def grid_cut(a, u, field):
    """A patch of the (a, u) plane where the field is positive, cut cleanly along its border -> points, triangles, border loops."""
    na, nu = len(a), len(u)
    a, u = np.meshgrid(a, u)
    P = np.stack([a.ravel(), u.ravel()], 1)
    i = np.arange(na * nu).reshape(nu, na)
    F = np.vstack([np.stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel()], 1), np.stack([i[:-1, :-1].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], 1)])
    ph = field(P[:, 0], P[:, 1]); ph = np.where(np.abs(ph) < 1e-7, 1e-7, ph)
    E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    X = E[ph[E[:, 0]] * ph[E[:, 1]] < 0]
    best = {}
    for p, q in np.vstack([X, X[:, ::-1]]):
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
        if len(L) > 8:
            loops.append(np.array(L[:-1]))
    return P, out, loops


m.add(ball((.176, .190, .180), 26, 16).move(*(HC + A(0, .02, .0))).paint('#0b0a20').use('cloth'), 'head')
P, T, loops = grid_cut(np.linspace(-1.5, 1.5, 57), np.linspace(-.85, 1.1, 40), mask_f)
for s_ in (1, -1):                                                       # white outside, dark inside: two skins
    g = Geo(face(P[:, 0], P[:, 1], .016 if s_ > 0 else .002), T, sharp=180)
    if ((g.normals() * (g.v - HC)).sum() > 0) != (s_ > 0):
        g.f = [q[::-1] for q in g.f]
    if s_ > 0:
        g.col[:, :3] = ramp([(0, '#d9d3dc'), (.5, PALE), (1, '#ffffff')], np.clip((P[:, 1] + .7) / 1.4, 0, 1))
        g.tint(RED, smoothstep(eyeh(P[:, 0], P[:, 1]), .030, .012) * .95)                                    # the eyes are rimmed in vermilion
        g.tint('#e7b9b0', np.exp(-((np.abs(P[:, 0]) - 1.05) / .22) ** 2 - ((P[:, 1] + .22) / .18) ** 2) * .5)
        g.use('bone')
    else:
        g.paint(I1).use('cloth').decimate(900)
    m.add(g, 'head')
for L in loops:
    q = face(P[L, 0], P[L, 1], .010)
    for _ in range(3):
        q = q + ((np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2 - q) * .5
    big = len(L) > 60
    m.add(cord(q, q - HC, .0100 if big else .0055, 1, True, None, GO if big else I0, 8, 'metal' if big else 'bone'), 'head')


def paint(pts, w, col=RED, off=.0195, n=16, mirror=True, mat='bone'):
    """A painted line on the mask through (az, el) points; w: half widths."""
    for s_ in ((1, -1) if mirror else (1,)):
        Q = spline(np.array(pts, float) * [s_, 1], 8)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        x = np.linspace(0, d[-1], n)
        a, e = np.interp(x, d, Q[:, 0]), np.interp(x, d, Q[:, 1])
        q = face(a, e, off)
        g = sweep(q, q - HC, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w), .0032, -.05, 6)
        m.add(g.paint(col).use(mat), 'head')


paint([(.30, .02), (.20, -.04), (.13, -.16)], [.001, .009, .002])                                            # tear line towards the nose
paint([(.90, .26), (1.05, .40), (1.10, .58)], [.010, .009, .001])                                            # the corner of the eye sweeps up
paint([(.34, .42), (.50, .60), (.78, .72)], [.002, .013, .001])                                              # brows
for j, (e0, w) in enumerate(((-.06, .009), (-.20, .010), (-.34, .008))):                                     # three whisker strokes
    paint([(.62 + .06 * j, e0 - .02), (.88 + .03 * j, e0), (1.14 - .02 * j, e0 + .07)], [.002, w, .001])
paint([(0, .20), (.055, .40), (.02, .64), (0, .80)], [.002, .012, .009, .001])                                # the flame on the brow
paint([(0, .26), (0, .44), (0, .56)], [.001, .010, .001], GO, .022, 16, False, 'metal')
paint([(0, .10), (0, -.02), (0, -.12)], [.001, .006, .001], RED, .0195, 14, False)
paint([(.02, -.40), (.16, -.475), (.40, -.47), (.66, -.40), (.86, -.27)], [.003, .005, .006, .005, .001], I0)     # the shut mouth
q = face(0., -.215, .012)
m.add(ball((.021, .010, .012), 16, 10).move(*(q + A(0, -.004, .004))).paint(I0).use('gem').surface('smooth'), 'head')
for S_, n_ in ((1, '.L'), (-1, '.R')):                                   # two narrow lights
    c = face(S_ * EA, EE, .004)
    m.bone('eye' + n_, c, c + UP * .06, 'head')
    nr = unit(A(S_ * .52, -.85, .05))
    for r, cc, mt, o in (((.060, .0110, .0235), '#ff7a2a', 'glow:#ff6a2a', 0), ((.036, .0110, .0165), '#ffd070', 'glow:#ffc060', .005)):
        g = ball(r, 18, 10)
        g.v[:, 2] += S_ * g.v[:, 0] * .36
        m.add(g.aim(c + nr * o, UP - nr * nr[2], nr).paint(cc).use(mt), 'eye' + n_)
    m.add(ball((.0048, .006, .0165), 10, 8).move(*(c + nr * .0165)).paint('#170713').use('bone'), 'eye' + n_)
    # ears: tall, ink outside, vermilion within, with a tuft
    o = face(S_ * .80, .86, -.01) + A(0, .035, -.02)
    b = m.bone('ear' + n_, o, o + A(S_ * .06, .02, .18), 'head')
    d = unit(A(S_ * .34, .10, 1)); nr = unit(A(S_ * .30, -1, .10))
    shp = (np.linspace(0, 1, 13), np.array([.86, .95, 1.0, .99, .95, .88, .79, .68, .56, .43, .29, .15, .03]))
    m.add(tone(petal(o, d, -nr, .335, .170, -6, shp, .020, -.42, 16), [(0, I0), (.6, I1), (1, I2)], I0).use('skin'), b)
    m.add(tone(petal(o + nr * .012 + d * .02, d, nr, .270, .118, 6, shp, .008, .40, 14), [(0, RED2), (.5, RED), (1, '#f39a86')]).use('skin'), b)
    for i in range(3):
        t = np.linspace(0, 1, 8)
        P = o + nr * .018 + np.outer(t * (.17 - .03 * i), unit(d + A(-S_ * (.18 + .16 * i), -.10, 0))) + np.outer(.02 * t ** 2, nr)
        m.add(lock(P, nr, .030, .008, (SIL2, SIL, PALE), 3, 60 + i, .3, .4, .6), b)
    for i in range(3):                                                   # the vermilion cord that ties the mask, and its tassel
        pass
    o = face(S_ * 1.20, .20, .012)
    m.add(torus(.018, .0055, 18, 8).aim(o, unit(o - HC)).paint(GO).use('metal'), 'head')
    P = spline([o, o + A(S_ * .012, .05, .02), HC + A(S_ * .150, .16, .10), HC + A(S_ * .05, .215, .13)], 6)
    m.add(cord(P, P - HC, .0085, 1, False, None, RED, 8, 'cloth'), 'head')
    ch = m.chain('tas' + ('L' if S_ > 0 else 'R'), [o, o + A(S_ * .02, .015, -.11), o + A(S_ * .025, .02, -.27)], 'head')
    SOFT.append(dict(bones=ch, w=.55, gain=.5, amp=3, phase=S_, most=15))
    e = o + A(S_ * .022, .017, -.145)
    m.add(rod([o, o + A(S_ * .02, .015, -.09), e], .0065, 8, 4).paint(RED).use('cloth'), bones=ch)
    m.add(ball(.0135, 14, 9).move(*e).paint(GO).use('metal'), ch[1])
    m.add(lathe([(.005, 0), (.015, -.010), (.021, -.062), (.018, -.108), (0, -.105)], 16, 3, 180).move(*(e - UP * .008)).grad(RED2, RED, 'z').use('cloth'), ch[1])
for j, (nn, e0, L, W) in enumerate(((11, .62, .40, .100), (10, .30, .34, .095))):    # wet strokes from behind the mask over the skull and past the cheeks
    for i in range(nn):
        b = -1.95 + 3.9 * (i + .5 * (j % 2)) / (nn - .5)
        r_ = A(sin(b), 0, cos(b))
        t = np.linspace(0, 1, 11)
        o = HC + r_ * A(.186, 0, .192) + A(0, -.035 + .055 * j, .0)
        P = o + np.outer(t * L, A(0, 1, -.16)) + np.outer(.050 * sin(pi * np.minimum(t * 1.2, 1)) + .05 * t ** 2, r_) - np.outer(.10 * t ** 2 * (cos(b) < .2), UP)
        m.add(lock(P, r_ + A(0, -.15, .1), W, .017, INKC, 5, 3000 + 20 * j + i, .22, .42, .72, -.2), 'head')
# the jaw behind the mask: ink, with white teeth that show when it opens
P = spline([HC + A(0, .05, -.10), HC + A(0, -.10, -.135), HC + A(0, -.25, -.150), HC + A(0, -.345, -.128)], 6)
t = np.linspace(0, 1, len(P))
g = sweep(P, -UP, .105 * (1 - .58 * t), .030 * (1 - .35 * t), .25, 18)
m.add(tone(g, [(0, I0), (1, I1)]).use('skin'), 'jaw')
for S_ in (1, -1):
    for i, (y, L, w) in enumerate(((-.315, .058, .0115), (-.262, .030, .009), (-.215, .026, .009), (-.165, .024, .009), (-.115, .022, .009))):
        x = .032 + (.315 + y) * .22
        o = HC + A(S_ * x, y, -.122 + (.315 + y) * .06)
        m.add(tone(sweep(np.array([o - UP * .012, o + UP * L * .4, o + UP * L * .8 + A(0, .006, 0), o + UP * L + A(0, .012, 0)]), FRONT, w * A(1, .95, .55, .12), w * A(1, .95, .55, .12), 0, 8), [(0, '#cfc6b4'), (1, '#ffffff')]).use('bone'), 'jaw')
for i, (x, y, L) in enumerate(((.036, -.345, .062), (.060, -.275, .034), (.078, -.215, .030))):              # the upper teeth hide behind the mask's edge
    for S_ in (1, -1):
        o = HC + A(S_ * x, y + .035, -.080)
        m.add(tone(sweep(np.array([o, o - UP * L * .45, o - UP * L * .85, o - UP * L + A(0, .010, 0)]), FRONT, .0115 * A(1, .9, .5, .12), .0115 * A(1, .9, .5, .12), 0, 8), [(0, '#cfc6b4'), (1, '#ffffff')]).use('bone'), 'head')
for i in range(3):                                                       # a beard of three wet strokes
    t = np.linspace(0, 1, 9)
    P = HC + A((i - 1) * .030, -.24, -.165) + np.outer(t * (.17 + .06 * (i == 1)), A((i - 1) * .10, .25, -1)) + np.outer(.03 * t ** 2, A(0, 1, 0))
    m.add(lock(P, A((i - 1) * .4, -1, .1), .052, .012, INKC, 4, 80 + i, .3, .4, .7), 'jaw')

# ---------------------------------------------------------------- the mane: wet strokes that stream back from behind the mask, in three layers
MB = {}
for nm, x, dn in (('mnT', 0, .10), ('mnL', .20, -.04), ('mnR', -.20, -.04)):
    o = A(x * .7, -.97, 1.61 + dn)
    MB[nm] = m.chain(nm, [o, o + A(x * .55, .20, .02 + dn * .3), o + A(x * .95, .44, -.05 + dn * .5), o + A(x * 1.1, .70, -.16 + dn)], 'neck2')
    SOFT.append(dict(bones=MB[nm], w=.40, gain=.85, amp=3.0, phase=x * 6, lag=.8, most=32))
for j, (nn, r0, L, W, out_) in enumerate(((14, .155, .82, .135, .085), (14, .165, .66, .130, .140), (12, .170, .48, .120, .185))):
    for i in range(nn):
        b = 2 * pi * (i + .5 * (j % 2)) / nn + rn.uniform(-.06, .06)
        top = .5 + .5 * cos(b)                                            # 1 above, 0 below
        o = A(0, -.985 + .015 * j, 1.575) + A(sin(b) * r0, 0, cos(b) * r0 * 1.05)
        r_ = A(sin(b), 0, cos(b))
        ln = L * (.62 + .42 * top) * rn.uniform(.92, 1.08)
        t = np.linspace(0, 1, 13)
        P = o + np.outer(t * ln, A(0, 1, -.30 + .06 * top)) + np.outer(out_ * (1 - (1 - t) ** 2.2) + .05 * sin(t * 5 + i) * t, r_) + np.outer(.075 * t ** 2.4, UP * (.4 + top)) - np.outer(.14 * t ** 1.6 * (1 - top), UP)
        g = lock(P, r_ + A(0, -.05, .15), W * rn.uniform(.9, 1.12), .020, INKC, 5, 1000 + 40 * j + i, .20, .46, .60, -.18)
        g.tint(SIL, smoothstep(g.t, .70, 1.0) * (.20 + .25 * (j == 0)))
        if (i + j) % 7 == 3:
            g.tint(RED, smoothstep(np.abs(g.u), .72, .5) * smoothstep(g.t, .05, .3) * .0 + smoothstep(g.t, .60, .95) * .9)      # here and there the other ink
        s_ = np.clip(sin(b) * 1.5, -1, 1)
        f = np.clip(g.t * ln / .74 * 3, 0, 2.999)
        w = {'neck2': 1 - smoothstep(f, 0, .6)}
        for nm, h in (('mnL', max(s_, 0)), ('mnT', 1 - abs(s_)), ('mnR', max(-s_, 0))):
            for c, bn in enumerate(MB[nm]):
                up = smoothstep(f, 0, .6) if c == 0 else smoothstep(f, c - .4, c + .4)
                w[bn] = up * (1 - (smoothstep(f, c + .6, c + 1.4) if c < 2 else 0)) * h
        g.w = ('map', {bn: v for bn, v in w.items() if np.max(v) > 0}, 0)
        m.add(g)

# ---------------------------------------------------------------- the rope with its paper charms
RC, RN = A(0, -.725, 1.36), unit(A(0, -.80, .42))                        # middle and axis of the collar
rx, ry = unit(np.cross(RN, A(1, 0, 0))), A(1, 0, 0)
a = np.linspace(0, 2 * pi, 67)[:-1]
base = lambda a, o=0.0: RC + np.multiply.outer((.262 + o) * cos(a), rx) + np.multiply.outer((.222 + o) * sin(a), ry)
for i in range(3):
    ph = 11 * a + 2 * pi * i / 3
    n_ = unit(rx)
    C = base(a); O = C - RC; O /= np.linalg.norm(O, axis=1, keepdims=True)
    P = C + O * (.024 * cos(ph))[:, None] + np.outer(.024 * sin(ph), RN)
    m.add(cord(P, O, .0265, 1, True, None, (STRAW, '#e3d2ac', STRAW)[i], 8, 'cloth').tint(STRAW2, lambda v, n: smoothstep(n @ -unit(A(0, -.3, 1)), .0, .9) * .5), bones=['chest', 'neck1'], power=5)
a2 = np.linspace(0, 2 * pi, 60, endpoint=False)
P = base(a2, .012) + RN * .058
m.add(cord(P, P - RC, .0095, 1, True, None, RED, 8, 'cloth'), bones=['chest', 'neck1'], power=5)
sgn = -1 if rx[2] > 0 else 1                                             # which way along rx is down
for i, (b, L, W) in enumerate(((0, .33, .130), (.62, .29, .115), (-.62, .29, .115), (1.28, .25, .105), (-1.28, .25, .105))):       # charms: paper with a red seal and brush signs
    c = base(np.array(b if sgn > 0 else pi - b), .045) + RN * .012
    out_ = unit((c - RC) * [1, 1, .15] + A(0, -.05, 0))
    fr = unit(out_ * [1, 1, 0] + A(0, -.12, 0))
    ch = m.chain(f'charm{i}_', [c, c - UP * L * .5, c - UP * L], 'chest')
    SOFT.append(dict(bones=ch, w=.55, gain=.75, amp=5, phase=i * 1.4, most=34, axis=tuple(np.cross(fr, UP))))
    t = np.linspace(0, 1, 12)
    Q = c + np.outer(-t * L, UP) + np.outer(.030 * sin(t * 4 + i) * t + .018, fr)
    sq = np.where(t < .04, .82, 1.0) * np.where(t > .97, .90, 1.0)
    g = sweep(Q, fr, W / 2 * sq, .0045, -.06, 14, 0, True, .7)
    g.paint(PALE); g.tint(RED, ((np.abs(g.u) > .86)) * (g.t > .05) * .0)
    w1 = smoothstep(g.t, .30, .70)
    put = lambda g, k: (setattr(g, 'w', ('map', {ch[0]: 1 - k, ch[1]: k}, 0)), m.add(g))
    put(g.use('bone'), w1)
    at = lambda t_, x: (np.array([np.interp(t_, t, Q[:, k]) for k in range(3)]) + unit(np.cross(UP, fr)) * x * W / 2 + fr * .0065)
    for pts, w_, cc in (([(.10, -.62), (.10, .62)], .0055, RED), ([(.27, -.46), (.24, .10), (.28, .50)], .0085, I0), ([(.22, .02), (.45, -.06), (.62, .04)], .0085, I0), ([(.40, -.50), (.50, .06), (.44, .52)], .0075, I0),
                        ([(.93, -.62), (.93, .62)], .0055, RED)):
        q = spline(np.array(pts, float), 6) if len(pts) > 2 else np.linspace(pts[0], pts[1], 7)
        q3 = np.array([at(*p) for p in q])
        s_ = np.linspace(0, 1, len(q))
        g = sweep(q3, fr, w_ * (.35 + .65 * sin(pi * (s_ * .86 + .10)) ** .7), .0022, 0, 6).paint(cc).use('bone')
        put(g, np.concatenate([np.repeat(smoothstep(q[:, 0], .3, .7), 6), [0, 1 if pts[0][0] > .5 else 0]]) if pts[0][0] < .3 or pts[0][0] > .5 else np.full(len(g.v), float(smoothstep(.45, .3, .7))))
    g = lathe([(0, 0), (.021, 0), (.023, .003), (.019, .006), (0, .006)], 20, 1, 180).aim(at(.77, 0), fr, UP).paint(RED).use('bone')
    put(g, np.ones(len(g.v)))
    m.add(torus(.017, .0055, 16, 8).aim(c + fr * .012, unit(np.cross(fr, UP))).paint(GO).use('metal'), 'chest')
bl = base(np.array(0. if sgn > 0 else pi), .050) + RN * .085 - UP * .02                                       # a bell on the front of the rope
bb = m.chain('bell', [bl, bl - UP * .11], 'chest'); SOFT.append(dict(bones=bb, w=.6, gain=.6, amp=5, phase=.5, most=30))
m.add(ball((.043, .043, .046), 22, 14).move(*(bl - UP * .055)).paint(GO).tint(GO2, lambda v, n: smoothstep(n[:, 2], .0, -.9) * .6).use('metal'), bb[0])
m.add(torus(.0435, .0055, 26, 8).move(*(bl - UP * .058)).paint(GO2).use('metal'), bb[0])

# ---------------------------------------------------------------- two tails, two brushes: black ink and vermilion
TAIL = {}
for S_, n_, cols in ((1, 'L', (('#0f0d2c', '#26236a', '#8a87df'))), (-1, 'R', ('#7c1016', '#d22f22', '#ff9a7e'))):
    C = spline(np.array([(.03 * S_, .90, 1.30), (.12 * S_, 1.16, 1.34), (.26 * S_, 1.42, 1.56), (.32 * S_, 1.50, 1.90), (.26 * S_, 1.40, 2.20), (.27 * S_, 1.48, 2.48), (.36 * S_, 1.72, 2.62)]) + A(0, .10 * (S_ < 0), -.10 * (S_ < 0)) * np.linspace(0, 1, 7)[:, None], 9)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); d /= d[-1]
    at = lambda s: np.stack([np.interp(s, d, C[:, k]) for k in range(3)], -1)
    ch = m.chain('tail' + n_, [at(x) for x in np.linspace(0, 1, 8)], 'hips')
    TAIL[S_] = ch
    SOFT.append(dict(bones=ch[1:], w=.42, gain=.75, amp=3.6, phase=S_ * 1.2, lag=.75, most=30, axis=(1, .25 * S_, 0)))

    def tw(s):
        f = np.clip(np.asarray(s, float), 0, 1) * 7
        w = {'hips': 1 - smoothstep(f, 0, .5)}
        for i, b in enumerate(ch):
            up = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
            w[b] = up * (1 - (smoothstep(f, i + .5, i + 1.5) if i < 6 else 0))
        return ('map', w, 0)
    s_ = np.linspace(0, .64, 26)
    P = at(s_)
    r = .062 - .020 * s_ / .64 + .012 * np.exp(-(s_ / .06) ** 2)
    g = sweep(P, A(1, 0, 0), r, r, 0, 16)
    g.col[:, :3] = ramp([(0, I1), (.5, I1), (1, I0)], g.t); g.w = tw(np.append(np.repeat(s_, 16), [0, .64])); m.add(g.use('skin'))
    T_, SS, NN = frame_along(P, A(1, 0, 0))
    for i in range(14):                                                  # strokes along the stem
        k0 = .01 + .42 * (i / 13); b = i * 2.4
        t = np.linspace(0, 1, 10); s2 = np.clip(k0 + .22 * t, 0, .62)
        c = at(s2); idx = np.clip(np.searchsorted(s_, s2), 0, 25)
        dr = SS[idx] * math.cos(b) + NN[idx] * math.sin(b)
        g = lock(c + dr * (np.interp(s2, s_, r) - .002 + .012 * t ** 3)[:, None], dr, .060, .011, INKC, 4, 2000 + i, .25, .36, .75, -.3)
        g.w = tw(np.minimum(k0 + .22 * g.t, .62)); m.add(g)
    for s0, R, w_, cc in ((.625, .050, .011, GO), (.665, .053, .009, RED if S_ > 0 else I1), (.700, .051, .011, GO)):
        c = at(s0); dr = unit(at(s0 + .01) - at(s0 - .01))
        m.add(torus(R, w_, 28, 10).aim(c, dr).paint(cc).use('metal' if cc == GO else 'cloth'), ch[int(s0 * 7)])
    c0, c1 = at(.625), at(.705)
    m.add(tube([c0, (c0 + c1) / 2, c1], .049, 22, 4, sharp=180).paint(STRAW2 if S_ > 0 else STRAW2).use('skin'), ch[4])
    s3 = np.linspace(.70, 1.0, 15); B = at(s3)                           # the brush: a full belly of hair that ends in one point
    T_, SS, NN = frame_along(B, A(1, 0, 0))
    k = np.linspace(0, 1, 15)
    R = .048 + .058 * sin(pi * np.minimum(k * 1.25, 1) ** .9) * (k < .8) + .058 * math.sin(pi) * 0
    R = np.interp(k, [0, .12, .30, .50, .72, .90, 1.0], [.046, .078, .104, .102, .066, .024, .004])
    core = sweep(B, A(1, 0, 0), R * .86, R * .86, 0, 16); core.paint(cols[0]); core.w = tw(np.append(np.repeat(s3, 16), [.7, 1.0])); m.add(core.use('hair').surface('hair'))
    for i in range(13):
        b = 2 * pi * i / 13 + .5 * k * S_
        dr = SS * cos(b)[:, None] + NN * sin(b)[:, None]
        e = rn.uniform(.86, 1.0)
        f = np.linspace(0, e, 15)
        Q = np.stack([np.interp(f, k, (B + dr * (R * .92)[:, None])[:, c]) for c in range(3)], 1)
        g = lock(Q, dr, .066, .017, cols, 5, 2100 + i + 40 * (S_ > 0), .30, .52, .62, -.30)
        g.tint(STRAW, smoothstep(g.t, .34, .10) * .75)                    # dry at the root, wet at the point
        g.w = tw(.70 + .30 * g.t * e); m.add(g)
    e = at(1.0)
    m.add(tube([e + A(0, 0, .02), e - A(0, 0, .01), e - A(0, 0, .055), e - A(0, 0, .085)], [.004, .010, .021, .010], 12, 4, sharp=180).paint(cols[1]).use('gem').surface('smooth'), ch[6])


# ---------------------------------------------------------------- how it moves: a few numbers a frame, true places for the paws
REST = dict(pos=(0, 0, -.075), lean=3, yaw=0, roll=0, arch=0, twist=0, neck=20, nyaw=0, hp=-6, hy=0, hr=0, jaw=0, size=1.0, flat=1.0, free=0.0, fpos=(0, -.55, 1.30), fsize=1.0, ear=0, brow=1.0, tail=0,
            fl=(.205, -.90, 0), fr=(-.205, -.50, 0), hl=(.215, .52, 0), hr_=(-.215, .98, 0), flp=0, frp=0, hlp=0, hrp=0)


def prowl(tr, L, loop=False):
    tab = {}
    for k, b in REST.items():
        v = np.size(b) > 1
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks)
        tab[k] = np.stack([pchip(x, [ks[i][c] for i in x], np.arange(L + 1)) for c in range(3)], 1) if v else pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: (v[f] if v.ndim > 1 else float(v[f])) for k, v in tab.items()}
        w = 2 * pi * f / L
        br = math.sin(w) if loop else 0
        sz = max(p['size'], .001)
        a._set('body', None, V3(p['pos'] + A(0, 0, .010 * br)) if sz > .5 else V3(p['pos']), (sz, sz, sz))
        a._set('hips', quat((p['lean'] - p['arch'] * .5, p['roll'], p['yaw'] - p['twist'] * .5)))
        a._set('sp1', quat((p['arch'] * .5, 0, p['twist'] * .35))); a._set('sp2', quat((p['arch'] * .55 + 1.0 * br, 0, p['twist'] * .35))); a._set('chest', quat((p['arch'] * .10 - .8 * br, 0, p['twist'] * .30)))
        a._set('neck1', quat((p['neck'] * .5 + 1.2 * br, 0, p['nyaw'] * .5))); a._set('neck2', quat((p['neck'] * .5, 0, p['nyaw'] * .5)))
        sc = a.d('body').to_scale()[0]
        for q, S_ in (('.L', 1), ('.R', -1)):
            if sc > .3:
                g = V3(p['fl' if S_ > 0 else 'fr']); an = p['flp' if S_ > 0 else 'frp']
                W = quat((an, 0, 0)); fp = a.h['fp' + q]
                a.reach('fu' + q, 'ff' + q, 'fp' + q, g + W @ (fp - V3((fp[0], FJ[3][1], 0))), (S_ * .15, 1, -.1), W)
                g = V3(p['hl' if S_ > 0 else 'hr_']); an = p['hlp' if S_ > 0 else 'hrp']
                an2 = an * 1.0 + 0
                W = quat((an2, 0, 0)); hm = a.h['hm' + q]
                a.reach('hu' + q, 'hf' + q, 'hm' + q, g + W @ (hm - V3((hm[0], BJ[3][1], 0))), (S_ * .25, -1, .1), W)
                a.turn('hp' + q, quat((an * .45, 0, 0)))
        N2 = a.d('neck2')
        end = N2 @ (V3((0, -1.06, 1.62)))
        Hq = quat((p['hp'] + 1.5 * (math.sin(w + 1) if loop else 0), p['hr'], p['hy'] + p['nyaw'] * .6))
        at_ = end + Hq @ (V3(HC) - V3((0, -1.06, 1.62)))
        k = p['free']
        a.put('head', at_.lerp(V3(p['fpos']), k) if k < 1 else V3(p['fpos']), Hq, p['fsize'])
        a._set('jaw', quat((p['jaw'], 0, 0)))
        for q, S_ in (('.L', 1), ('.R', -1)):
            a._set('ear' + q, quat((p['ear'], 0, 0)))
            a._set('eye' + q, None, None, (1, max(p['brow'], .05), 1))
            a._set('tail' + q[1] + '1', quat((p['tail'], S_ * p['tail'] * .3, 0)))
    return live


V3 = lambda v: Vector([float(x) for x in v])


def play(name, L, tr, keys=None, loop=False, step=2, **ev):
    m.clip(name, L, Act(m, L, keys or {}, prowl(tr, L, loop), SOFT, loop, step).done(), loop=loop, **ev)


# ---------------------------------------------------------------- effects: ink, always with bristles in it
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


FI = [(0, '#8f8bea'), (.12, '#4d49ae'), (.5, '#26236a'), (.85, '#3a3690'), (1, '#9a97ee')]


def bristle(Q, nr, wd, cols=FI, al=(1, 1), sides=4, th=.012, fade=(.02, .12)):
    g = sweep(Q, nr, wd, th, 0, sides)
    a_ = (al[0] + (al[1] - al[0]) * g.t) * smoothstep(g.t, 0, fade[0]) * smoothstep(1 - g.t, 0, fade[1])
    g.col = np.concatenate([ramp(cols, g.t), a_[:, None]], 1)
    return g.use('fx')


END = A(0, -3.40, 1.10)
SA = A(0, -1.55, 1.25)                                                   # where the cat turns into the stroke
SX = unit(A(0, -1, 0))


def spath(t):
    t = np.asarray(t, float)
    return SA + np.multiply.outer(t * 4.0, SX) + np.multiply.outer(.62 * sin(t * 5.4) * (1 - .25 * t), A(1, 0, 0)) + np.multiply.outer(.34 * sin(t * 4.2 + .6) - .20 - .15 * t, UP)


snr = unit(A(.35, 0, .94))
for k, (w0, nb) in enumerate(((.46, 11), (.30, 6))):                     # body of the stroke, and a second lighter pass over it
    n = fxb(f'fx_stroke{k}', SA, SX, 1.0)
    for i in range(nb):
        u_ = (i / (nb - 1) * 2 - 1)
        e = (1.0 - .26 * abs(math.sin(i * 2.3 + k))) if k == 0 else (.86 - .30 * abs(math.sin(i * 1.7)))
        t = np.linspace(.02 * abs(u_), e, 34)
        C = spath(t); T_, S2, N2 = frame_along(C, snr)
        lens = .30 + .70 * sin(pi * np.clip(t * .82 + .10, 0, 1)) ** .7
        Q = C + S2 * (u_ * w0 * lens)[:, None] + N2 * (.020 + .030 * k + .02 * math.sin(i * 1.3))
        wd = (w0 * 1.25 / nb) * lens * (1 - smoothstep(t, .62 * e, e) ** 1.3 * .85)
        cols = FI if k == 0 else [(0, '#5d59c4'), (.5, '#6f6bd2'), (1, '#c9c7ff')]
        if k == 0 and i in (0,):
            cols = [(0, '#ff9a7e'), (.5, '#e4402c'), (1, '#ff8a6a')]     # one edge is vermilion
        m.add(bristle(Q, N2, wd, cols, (1, .95) if k == 0 else (.75, .55)), n)
fxb('fx_cut', END)                                                       # the cut itself: a red hairline and its white core
for k, (L, w, c) in enumerate(((2.3, .115, '#ff4a2e'), (2.5, .038, '#fff2e6'))):
    m.add(Geo(np.array([(-L, 0, .42 * L), (0, 0, w), (L, 0, -.42 * L), (0, 0, -w)]) + END + A(0, .06 + .02 * k, 0), [(0, 1, 3), (1, 2, 3)], np.array([[*rgb(c), 0], [*rgb(c), 1], [*rgb(c), 0], [*rgb(c), 1]]), mat='fx', sharp=180), 'fx_cut')
SPLAT = []
rn = np.random.default_rng(33)


def bead(o, L, w, c):
    x = np.linspace(0, 1, 7)
    g = sweep(np.stack([o[0] + 0 * x, o[1] + 0 * x, o[2] + L * (x - .5)], 1), FRONT, w * np.array([.05, .75, 1, .72, .40, .18, .03]), w * np.array([.05, .75, 1, .72, .40, .18, .03]), 0, 5)
    g.col = np.concatenate([ramp([(0, mix(c, '#ffffff', .45)), (.35, c), (1, c)], g.t), np.full(len(g.v), .96)[:, None]], 1)
    return g.use('fx')


for i in range(3):                                                       # splashes thrown out by the cut
    n = fxb(f'fx_splat{i}', END); SPLAT.append(n)
    for k in range(12):
        b = rn.uniform(0, 2 * pi)
        d = unit(A(cos(b), rn.uniform(-.2, .5), sin(b) * .8 + .25))
        far, L = rn.uniform(.20, 1.10), rn.uniform(.14, .50)
        x = np.linspace(0, 1, 8)
        q = END + np.outer(far + x * L, d) - np.outer(.24 * (far + x * L) ** 2, UP)
        wd = rn.uniform(.018, .052) * sin(pi * (x * .9 + .08) ** 1.7) + .002
        c = '#e4402c' if k % 4 == 0 else '#37338c'
        g = sweep(q, A(0, 1, 0), wd, wd * .8, 0, 6)
        g.col = np.concatenate([ramp([(0, c), (.6, c), (1, mix(c, '#ffffff', .45))], g.t), (.30 + .68 * g.t)[:, None]], 1)
        m.add(g.use('fx'), n)
RAIN = []
for i in range(5):                                                       # then the ink falls as rain
    n = fxb(f'fx_rain{i}', END + UP * .8, UP, .3); RAIN.append(n)
    for k in range(9):
        b, r_ = rn.uniform(0, 2 * pi), 1.75 * math.sqrt(rn.uniform(.02, 1))
        m.add(bead(END + A(r_ * cos(b), r_ * sin(b) * .9, .8 + rn.uniform(-.45, .45)), rn.uniform(.16, .30), rn.uniform(.018, .032), '#e4402c' if (k + i) % 6 == 0 else '#3b3794'), n)


def blot(c, R, seed, col='#2b2878', n=40):
    """A pool of ink with a soft lobed edge and a light rim."""
    r0 = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    k = 1 + sum(r0.uniform(.03, .10) * cos(f * a + r0.uniform(0, 6)) for f in (3, 5, 8))
    V_ = [np.array([[0, 0, 0]])] + [np.stack([R * t * k * cos(a), R * t * k * sin(a), 0 * a], 1) for t in (.86, .93, 1.0)]
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + (i + 1) % n, 1 + q * n + (i + 1) % n) for q in range(2) for i in range(n)]
    cc = np.vstack([[*rgb(col), .96]] + [np.tile([*rgb(x), al], (n, 1)) for x, al in ((col, .96), ('#7f7be0', .95), ('#7f7be0', 0))])
    return Geo(np.vstack(V_) + np.asarray(c, float), f, cc, mat='fx', sharp=180)


BLOT = []
for i in range(3):                                                       # and leaves its marks
    n = fxb(f'fx_blot{i}', END * [1, 1, 0] + UP * .012); BLOT.append(n)
    for k in range(4):
        b, r_ = 2 * pi * (k + i / 3) / 4 + rn.uniform(-.3, .3), rn.uniform(.35, 1.55)
        m.add(blot(END * [1, 1, 0] + A(r_ * cos(b), r_ * sin(b) * .9, .012 + .003 * k + .001 * i), rn.uniform(.10, .26), 10 * i + k, '#c02c20' if (k + 2 * i) % 6 == 0 else '#2b2878', 26), n)
fxb('fx_pool', (0, 0, .014)); fxb('fx_wave', (0, 0, .02))
m.add(blot((0, -.05, .014), 1.0, 5, '#26236a', 64), 'fx_pool')
m.add(disc_ring(1.15, .16, 64, '#d8d6ff', '#6d69d6', .95, 0).move(0, 0, .02), 'fx_wave')
CROWN = []
for i in range(2):                                                       # ink leaps up where the cat comes out of its pool
    n = fxb(f'fx_crown{i}', (0, -.05, 0)); CROWN.append(n)
    for k in range(9):
        b = 2 * pi * (k + i / 2) / 9
        d = A(cos(b), sin(b), 0)
        x = np.linspace(0, 1, 12)
        q = A(0, -.05, .02) + np.outer(.42 + .16 * i + .55 * x, d) + np.outer((1.25 - .35 * i) * (1 + .25 * math.sin(k * 2.1)) * sin(x * 2.5), UP)
        wd = .085 * (1 - x) ** .6 * (.6 + .4 * sin(x * 9)) + .004
        m.add(bristle(q, d, wd, [(0, '#26236a'), (.6, '#3f3b9c'), (1, '#b5b2ff')], (1, .9), 4, .05), n)
EC = A(0, -.72, 1.26)                                                    # the ink circle
n = fxb('fx_enso', EC, FRONT, .3)
for i in range(13):                                                      # one stroke of the brush: wet and wide at first, dry where it ends
    u_ = i / 12 * 2 - 1
    a0 = math.radians(-118 - 5 * abs(u_)); a1 = a0 + math.radians(342 - 70 * abs(math.sin(i * 1.9)) - 12 * abs(u_))
    a = np.linspace(a0, a1, 48); t = np.linspace(0, 1, 48)
    w = .195 * (1 - .52 * smoothstep(t, .25, 1.0)) * (.55 + .45 * smoothstep(t, 0, .05))
    R = 1.02 + .03 * sin(a * 2 + 1) + u_ * w
    q = EC + np.stack([-R * sin(a), np.full(48, .012 * math.sin(i * 1.7)), R * cos(a)], 1)
    wd = w * 1.45 / 13 * 1.25 * (1 - .75 * smoothstep(t, .66, 1.0))
    m.add(bristle(q, FRONT, wd, FI if i != 12 else [(0, '#ff9a7e'), (.5, '#e4402c'), (1, '#ff8a6a')], (1, .92), 4, .010, (.01, .20)), n)
fxb('fx_seal', EC)                                                       # the painter's seal lights up when the blow is caught
m.add(disc_ring(1.36, .10, 72, '#ffb39c', '#e4402c', .95, 0).aim(EC + A(0, -.02, 0), FRONT, UP), 'fx_seal')
m.add(disc_ring(.72, .05, 60, '#d8d6ff', '#6d69d6', .9, 0).aim(EC + A(0, -.02, 0), FRONT, UP), 'fx_seal')

# ---------------------------------------------------------------- moves
play('idle', 96, dict(hy={30: 7, 66: -5}, hp={40: -9, 70: -3}, brow={50: 1, 53: .06, 56: 1}, ear={20: 0, 23: -14, 27: 0, 74: 0, 77: 12, 82: 0}, twist={30: 3, 66: -3}), loop=True, step=3)

ATT, HIT = 78, 33
K = {}
for k in range(2):
    n = f'fx_stroke{k}'
    show(K, n, (20 + k, (.35, .04, .35), (0, 0, 0)), (26 + k, (.95, .62, .95), (0, 0, 0)), (HIT - 2 + k, (1, 1, 1), (0, 0, 0)), (HIT + 6, (1.05, 1.0, 1.05), (0, 0, 0)), (HIT + 13, (.80, 1.02, .55), (0, 0, -.06)), (HIT + 19, (.02, 1.03, .02), (0, 0, -.30)))
show(K, 'fx_cut', (HIT - 1, (.05, 1, .8)), (HIT + 2, (1, 1, 1.15)), (HIT + 7, (1.15, 1, .5)), (HIT + 11, 0))
for i, n in enumerate(SPLAT):
    show(K, n, (HIT + i, .15, (0, 0, 0)), (HIT + 5 + i, 1.05, (0, 0, 0)), (HIT + 11 + i, 1.10, (0, 0, -.20)), (HIT + 17 + i, 0, (0, 0, -.75)))
for i, n in enumerate(RAIN):
    f0 = HIT + 6 + 3 * i
    show(K, n, (f0, (.4, .3, .4), (0, 0, 1.0)), (f0 + 3, (1, 1, 1), (0, 0, .55)), (f0 + 11, (1, 1.25, 1), (0, 0, -1.55)), (f0 + 13, 0, (0, 0, -1.8)))
for i, n in enumerate(BLOT):
    f0 = HIT + 16 + 4 * i
    show(K, n, (f0, .1), (f0 + 4, 1.0), (f0 + 14, 1.05), (f0 + 20, 0))
show(K, 'fx_pool', (HIT + 10, .1), (HIT + 17, 1.05), (HIT + 26, 1.0), (HIT + 34, 0))
show(K, 'fx_wave', (HIT + 18, .3), (HIT + 25, 1.15), (HIT + 28, 0))
for i, n in enumerate(CROWN):
    show(K, n, (HIT + 15 + i, (.6, .1, .6), (0, 0, 0), (0, 0, 0)), (HIT + 20 + i, (1, 1, 1), (0, 0, 0), (0, 0, 14)), (HIT + 26 + i, (1.15, .25, 1.15), (0, 0, 0), (0, 0, 26)), (HIT + 28 + i, 0, (0, 0, 0), (0, 0, 30)))
B_ = HIT + 17
play('attack', ATT, dict(
    pos={7: (0, .16, -.30), 12: (0, -.32, .06), 16: (0, -.86, -.10), 20: (0, -1.40, .30), 23: (0, -1.75, 1.05), 24: (.30, -2.10, 1.12), 44: (.30, -2.10, 1.12), B_ - 1: (0, 0, .03), B_ + 5: (0, 0, .02), B_ + 13: (0, .03, -.16)},
    size={20: 1, 23: .001, B_: .001, B_ + 5: 1.04, B_ + 9: 1}, fsize={20: 1, 23: .001, B_: .001, B_ + 5: 1.05, B_ + 9: 1},
    arch={7: 14, 12: -16, 16: 26, 20: -18, 23: -18, 24: 10, B_ + 5: 12, B_ + 12: 4}, lean={7: 5, 12: -8, 16: 6, 20: -10, 24: 0, B_ + 5: -4}, neck={7: 34, 12: 6, 16: 26, 20: 4, B_ + 5: 0, B_ + 12: 24}, hp={7: -14, 12: -4, 16: -8, 20: 4, B_ + 5: 6},
    jaw={12: 6, 20: 30, 24: 0, B_ + 5: 16, B_ + 12: 0}, brow={7: .6, 14: 1.3, 20: 1.4, B_ + 5: 1.4, B_ + 14: 1}, ear={7: 30, 20: 38, B_ + 5: 10}, tail={7: -14, 12: 24, 16: -10, 20: 26, 24: 0, B_ + 5: -14},
    fl={7: (.205, -.90, 0), 9: (.205, -.90, 0), 12: (.20, -1.62, .34), 16: (.20, -1.62, 0), 20: (.18, -2.55, .95), 24: (.205, -.80, 0), B_ + 5: (.215, -.80, 0), B_ + 12: (.205, -.90, 0)},
    fr={7: (-.205, -.50, 0), 9: (-.205, -.70, .10), 12: (-.20, -1.48, .26), 16: (-.20, -1.40, 0), 20: (-.18, -2.42, .84), 24: (-.205, -.60, 0), B_ + 5: (-.215, -.66, 0)},
    hl={7: (.215, .52, 0), 11: (.215, .52, 0), 13: (.21, .10, .30), 16: (.21, -.60, .04), 18: (.21, -.60, 0), 20: (.20, -.42, .20), 24: (.215, .56, 0), B_ + 5: (.225, .60, 0)},
    hr_={7: (-.215, .92, 0), 12: (-.215, .92, 0), 14: (-.21, .10, .34), 16: (-.21, -.42, .06), 18: (-.21, -.40, 0), 20: (-.20, -.25, .16), 24: (-.215, .80, 0), B_ + 5: (-.225, .84, 0)},
    flp={12: -40, 16: 0, 20: -50, 24: 0}, frp={12: -40, 16: 0, 20: -50, 24: 0}, hlp={12: 40, 14: 50, 16: 0, 20: 60, 24: 0}, hrp={12: 40, 14: 50, 16: 0, 20: 60, 24: 0}), K, hit=HIT)

DEF, GA, GB = 68, 13, 46
K = {}
show(K, 'fx_enso', (7, (.30, 1, .30), (0, 0, 0), (0, -170, 0)), (GA, (1, 1, 1), (0, 0, 0), (0, -20, 0)), (27, (.97, 1, .97), (0, 0, 0), (0, 8, 0)), (31, (1.10, 1, 1.10), (0, .10, 0), (0, 14, 0)), (37, (.98, 1, .98), (0, 0, 0), (0, 22, 0)), (GB, (1, 1, 1), (0, 0, 0), (0, 34, 0)), (GB + 7, (.25, 1, .25), (0, .1, -.2), (0, 150, 0)))
show(K, 'fx_seal', (28, .6), (31, 1.05), (37, 1.18), (39, 0))
show(K, 'fx_pool', (4, .2), (10, .95), (30, .85), (GB, .95), (GB + 6, 1.1), (GB + 13, 0))
show(K, 'fx_wave', (8, .3), (14, 1.1), (17, 0))
for i, n in enumerate(CROWN):
    show(K, n, (5 + i, (.6, .1, .6), (0, 0, 0), (0, 0, 0)), (9 + i, (.8, .9, .8), (0, 0, 0), (0, 0, 20)), (13 + i, 0, (0, 0, 0), (0, 0, 40)), (GB + 3 + i, (.6, .1, .6), (0, 0, 0), (0, 0, 40)), (GB + 8 + i, (1, .95, 1), (0, 0, 0), (0, 0, 54)), (GB + 14 + i, 0, (0, 0, 0), (0, 0, 66)))
C1 = GB + 3
play('defend', DEF, dict(pos={4: (0, .10, -.10), 9: (0, -.25, 1.05), 10: (0, -.80, 1.24), C1 - 1: (0, -.80, 1.24), C1 + 1: (0, 0, .03), C1 + 6: (0, .04, .02), C1 + 12: (0, .05, -.14)}, size={4: 1, 9: .001, C1 + 1: .001, C1 + 6: 1.04, C1 + 10: 1},
                         free={4: 0, 10: 1, GB: 1, C1 + 6: 0}, fpos={4: (0, -1.2, 1.5), 11: (0, -.86, 1.24), 27: (0, -.86, 1.26), 31: (0, -.74, 1.26), 37: (0, -.86, 1.25), GB: (0, -.86, 1.26)}, fsize={4: 1, 13: 1.30, 27: 1.30, 31: 1.42, 37: 1.30, GB: 1.30, C1 + 7: 1},
                         neck={4: 4, 9: 0, C1 + 5: 2}, hp={4: 4, 11: 8, GB: 8, C1 + 5: 2}, hr={11: 0, 20: 7, 31: -5, 42: 6, GB: 0}, brow={11: 1.35, 27: 1.2, 31: 1.6, GB: 1.3}, jaw={4: 12, 10: 0, 29: 0, 31: 14, 37: 0}, arch={4: -8, C1 + 5: 10}, tail={4: 20, C1 + 5: -10}, ear={4: 24, 11: 0, 31: 26, 37: 0}), K, guard=(GA, GB))

# Summon: only the mask, turning in the air. A drop falls, a pool opens, and out of the ink the rest of the cat comes up and shakes itself.
SUM, UP_ = 64, 25
K = {}
show(K, 'fx_pool', (3, .08), (16, .80), (UP_, 1.15), (UP_ + 14, 1.0), (UP_ + 24, 0))
show(K, 'fx_wave', (UP_ - 1, .3), (UP_ + 7, 1.35), (UP_ + 10, 0))
for i, n in enumerate(CROWN):
    show(K, n, (UP_ - 4 + 2 * i, (.5, .1, .5), (0, 0, 0), (0, 0, 0)), (UP_ + 2 + 2 * i, (1.05, 1.25, 1.05), (0, 0, 0), (0, 0, 22)), (UP_ + 9 + 2 * i, (1.3, .3, 1.3), (0, 0, 0), (0, 0, 40)), (UP_ + 12 + 2 * i, 0, (0, 0, 0), (0, 0, 46)))
show(K, 'fx_enso', (8, (.35, 1, .35), (0, .30, .30), (0, -240, 0)), (16, (.62, 1, .62), (0, .30, .20), (0, -60, 0)), (UP_ - 3, (.55, 1, .55), (0, .34, -.10), (0, 60, 0)), (UP_ + 2, (.08, 1, .08), (0, .4, -.6), (0, 160, 0)))
play('summon', SUM, dict(size={0: .001, UP_ + 1: .001, UP_ + 6: 1.06, UP_ + 11: 1}, pos={0: (0, -.45, 1.95), 12: (0, -.45, 1.55), UP_ - 4: (0, -.47, 1.38), UP_ - 1: (0, -.5, 1.42), UP_ + 1: (0, 0, .03), UP_ + 6: (0, 0, .04), 41: (0, .02, -.02), 50: (0, 0, -.10)}, free={0: 1, UP_: 1, UP_ + 7: 0}, fsize={0: 1.05, UP_: 1.05},
                         fpos={0: (0, -.50, 1.95), 12: (0, -.50, 1.55), UP_ - 4: (0, -.52, 1.38), UP_: (0, -.60, 1.45)}, hy={0: -200, 12: -40, 18: 0, 36: 0, 39: 16, 42: -16, 45: 12, 48: 0}, hp={0: 10, 18: 6, UP_ + 6: 2, 33: 14, 36: 16, 46: 0}, hr={0: 16, 12: -8, 20: 0, 38: 0, 40: 16, 43: -16, 46: 8, 49: 0},
                         brow={0: .05, 17: .05, 21: 1.5, 46: 1.4}, jaw={0: 0, 31: 0, 35: 32, 44: 30, 50: 0}, neck={0: 20, UP_ + 6: -6, 36: -14, 46: 4}, arch={UP_ + 6: 14, 36: -8, 46: 0}, lean={UP_ + 6: -4, 36: -6}, twist={36: 0, 39: 8, 42: -8, 45: 6, 48: 0}, tail={UP_ + 6: -20, 36: 22, 46: 6}, ear={31: 0, 36: 32, 46: 14}), K)

if '--parts' in sys.argv:
    import re
    sys.argv.remove('--parts')
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:30]:
        print(v, k)
    print('total', sum(G_.values()))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=38, yaw=42, pitch=-6, zoom=1.27, shift=(.02, .03)), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)

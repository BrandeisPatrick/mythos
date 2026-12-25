"""Tricoryx, Mire Hydra: a low, broad swamp hydra with three necks and three different heads.

The bull in the middle, the cobra on its left, the beak on its right. Lily leaves lie in ordered rows on the back, a lotus
holds the gem on the chest. Heads are built in their own space (facing -Y, the neck joins at the origin) and then set in place.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('tricoryx', 'Tricoryx, Mire Hydra', deck='Dragon', role='ace', attribute='DARK', type='Dragon', level=8,
            atk=3000, defense=2500, accent='#ffd23c', range='ranged',
            lore='One head remembers, one head listens, and the third has never agreed with either. '
                 'The old road ends at the edge of its marsh, and so does every map that was drawn by a truthful hand.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

RED, DEEP, FLAME = '#a01a18', '#4c0818', '#c4342a'      # crimson leads
MOSS, SPROUT = '#2c7a44', '#86cc48'                    # green only as a small accent
PLUM, PLUM2, ROSE = '#4a1240', '#260820', '#b8408c'
LIME, CREAM = '#ecd25a', '#f6e6b4'
ACID, ACID2 = '#d2ee10', '#86b800'
HORN, HORN2 = '#f4ecc8', '#7c5a4a'


# ================================================================ kit: smooth skins and what is laid on them

def cubic(x, y):
    """Natural cubic spline through the points (curvature never jumps, so reflections flow)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    y = y[:, None] if y.ndim == 1 else y
    n, h = len(x), np.diff(x)
    A, b = np.eye(n), np.zeros_like(y)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, b)

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, n - 2)
        a, c, hh = (x[i + 1] - q)[..., None], (q - x[i])[..., None], h[i][..., None]
        return (M[i] * a ** 3 + M[i + 1] * c ** 3) / (6 * hh) + (y[i] / hh - M[i] * hh / 6) * a \
            + (y[i + 1] / hh - M[i + 1] * hh / 6) * c
    return f


class Skin:
    """key: value of v at each point; path: centre points; r: (side, top, bottom) or (side, top) radii.
    up: where u = 0 points; u = 90 is `side`. pw: 2 = ellipse, more = squarer."""

    def __init__(s, key, path, r, up=(0, 0, 1), side=(1, 0, 0), pw=2.0, ribs=None):
        r = [(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r]
        s.key, s.c, s.r = np.asarray(key, float), cubic(key, path), cubic(key, r)
        s.up, s.sd, s.pw, s.ribs = unit(up), unit(side), pw, ribs
        q = np.linspace(s.key[0], s.key[-1], 60)
        s.kv = np.linalg.norm(np.diff(s.c(q), axis=0), axis=1).sum() / (q[-1] - q[0])
        s.ku = math.radians(1) * float(s.r(q).mean())

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        e = (s.key[-1] - s.key[0]) * 1e-3
        t = s.c(v + e) - s.c(v - e)
        t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-12
        U = s.up - t * (t @ s.up)[..., None]
        U /= np.linalg.norm(U, axis=-1, keepdims=True)
        S = np.cross(U, t)
        S *= np.where((S @ s.sd) < 0, -1, 1)[..., None]
        a, R = np.radians(u), np.maximum(s.r(v), 1e-4)
        c, k = np.cos(a), np.sin(a)
        c, k = np.sign(c) * np.abs(c) ** (2 / s.pw), np.sign(k) * np.abs(k) ** (2 / s.pw)
        up = c * np.where(c > 0, R[..., 1], R[..., 2])
        return s.c(v) + U * up[..., None] + S * (k * R[..., 0])[..., None]

    def at(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, b = .5, (s.key[-1] - s.key[0]) * 4e-3
        P = s.raw(u, v)
        n = np.cross(s.raw(u + a, v) - s.raw(u - a, v), s.raw(u, v + b) - s.raw(u, v - b))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n *= np.where(((P - s.c(v)) * n).sum(-1) < 0, -1, 1)[..., None]
        return P + n * np.asarray(h, float)[..., None]

    def frame(s, seg=40, n=40, lo=None, hi=None, h=0.0):
        """The skin itself as a closed part."""
        a = np.linspace(0, 360, seg, endpoint=False)
        vs = np.linspace(s.key[0] if lo is None else lo, s.key[-1] if hi is None else hi, n)
        rings = [s.at(a, np.full(seg, v), np.full(seg, h + (s.ribs(v) if s.ribs else 0))) for v in vs]
        return _close(rings)


def _close(rings, caps=True):
    k, n = len(rings[0]), len(rings)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    v = np.vstack(rings)
    if caps:
        v = np.vstack([v, rings[0].mean(0), rings[-1].mean(0)])
        f += [((j + 1) % k, j, n * k) for j in range(k)] + [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, n * k + 1) for j in range(k)]
    return outward(Geo(v, f, sharp=180))


def outward(g):
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def rounded(pts, r, step=.02):
    """A closed outline (metres) with rounded corners, evenly sampled. r: one radius or one for each corner."""
    p = np.asarray(pts, float)
    n, out = len(p), []
    rs = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        q = min(rs[i], la * .48, lc * .48)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        for t in np.linspace(0, 1, 5):
            out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    out = np.array(out)
    full = []
    for i in range(len(out)):
        a, b = out[i], out[(i + 1) % len(out)]
        d = np.linalg.norm(b - a)
        full += [a + (b - a) * t for t in np.linspace(0, 1, max(1, int(math.ceil(d / step))), endpoint=False)]
    full = np.array(full)
    return full[np.linalg.norm(full - np.roll(full, 1, 0), axis=1) > 1e-6]


def shell(S, outline, t=.024, r=.035, base=-.012, crown=0.0, centre=None, inner=4, step=.030, edge=.012):
    """A smooth panel with a rolled edge. outline: [(u, v), ...], star-shaped about its centre."""
    k = np.array([S.ku, S.kv])
    o = rounded(np.asarray(outline, float) * k, r, step)
    c = o.mean(0) if centre is None else np.asarray(centre, float) * k
    d = np.linalg.norm(o - c, axis=1, keepdims=True)
    rows, n = [], len(o)
    for ins, h in ((0, base), (0, t * .45), (edge * .28, t * .8), (edge, t)):
        q = c + (o - c) * np.maximum(1 - ins / d, .1)
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], np.full(n, h)))
    for w in np.linspace(1, 0, inner + 1)[1:-1]:
        q = c + (o - c) * np.maximum(1 - edge / d, .1) * w
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], np.full(n, t + crown * (1 - w * w))))
    mid = S.at(c[0] / k[0], c[1] / k[1], t + crown)
    v = np.vstack(rows + [mid[None]])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    f += [((len(rows) - 1) * n + j, (len(rows) - 1) * n + (j + 1) % n, len(v) - 1) for j in range(n)]
    g = Geo(v, f, sharp=180)
    nr = np.cross(v[f[-1][1]] - v[f[-1][0]], mid - v[f[-1][0]])
    if nr @ (mid - S.at(c[0] / k[0], c[1] / k[1], -.05)) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def strip(S, path, w=.045, h=.014, base=-.004, step=.03, taper=(1, 1)):
    """A raised rounded line along [(u, v), ...] on a skin."""
    k = np.array([S.ku, S.kv])
    p = np.asarray(path, float) * k
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(3, int(d[-1] / step))
    q = np.linspace(0, d[-1], n)
    c = np.stack([np.interp(q, d, p[:, j]) for j in (0, 1)], 1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nn = np.stack([-t[:, 1], t[:, 0]], 1)
    prof = [(-.5, base), (-.5, h * .4), (-.34, h * .92), (0, h * 1.1), (.34, h * .92), (.5, h * .4), (.5, base)]
    rings = []
    for i in range(n):
        ww = w * np.interp(i / (n - 1), [0, .12, .88, 1], [taper[0], 1, 1, taper[1]])
        # u is converted with the local radius, so that the line keeps its width
        z = c[i] + nn[i] * np.array([a for a, _ in prof])[:, None] * ww
        loc = np.linalg.norm(S.raw(c[i, 0] / k[0] + 1, c[i, 1] / k[1]) - S.raw(c[i, 0] / k[0] - 1, c[i, 1] / k[1])) / 2
        uu = c[i, 0] / k[0] + (z[:, 0] - c[i, 0]) / max(loc, 1e-4)
        rings.append(S.at(uu, z[:, 1] / k[1], np.array([b for _, b in prof])))
    g = _close(rings)
    g.sharp = 60
    return g


class On:
    """Lay outlines on any mesh, seen along a direction: u to the side and v upwards, both in centimetres."""
    ku = kv = .01
    key = (0, 25)

    def __init__(s, g, c, n, up=(0, 0, 1), far=.6):
        s.t = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
        s.c, s.n, s.far = V(*c), unit(n), far
        s.y = unit(V(*up) - s.n * (V(*up) @ s.n))
        s.x = np.cross(s.y, s.n)
        if abs(s.x[0]) > .3 and s.x[0] < 0:
            s.x = -s.x

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        P = s.c + (u[..., None] * s.x + v[..., None] * s.y) * .01
        out = np.empty_like(P)
        for i in np.ndindex(u.shape):
            h = s.t.ray_cast(Vector(P[i] + s.n * s.far), Vector(-s.n), s.far * 1.6)[0]
            out[i] = h if h is not None else s.t.find_nearest(Vector(P[i]))[0]
        return out

    def at(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, P = .8, s.raw(u, v)
        n = np.cross(s.raw(u + a, v) - s.raw(u - a, v), s.raw(u, v + a) - s.raw(u, v - a))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n *= np.where((n @ s.n) < 0, -1, 1)[..., None]
        return P + n * np.asarray(h, float)[..., None]


# ---- finishes
def hide(g, top=RED, low=DEEP, plum=.55):
    """Crimson above, plum in the shade below."""
    n = g.normals()
    g.use('skin').surface('smooth', 1, .1)
    return g.paint(top).tint(low, smoothstep(-n[:, 2], -.75, .35)).tint(PLUM, smoothstep(-n[:, 2], .1, .95) * plum)


def plum(g, a=PLUM, b=PLUM2):
    n = g.normals()
    return g.use('skin').surface('smooth', 1, .1).paint(a).tint(b, smoothstep(-n[:, 2], -.5, .7))


def horn(g, axis, lo=None, hi=None, tip=HORN, root=HORN2):
    return g.use('bone').surface('smooth', 1, .1).grad(root, tip, axis, lo, hi)


def lit(g, a=ACID, b='#f4ff7a', k=.7):
    c = g.v.mean(0)
    d = np.linalg.norm(g.v - c, axis=1)
    return g.use('glow:' + ACID).paint(a).tint(b, smoothstep(-d / d.max(), -.8, 0) * k)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


def pair(bone, *gs):
    for g in gs:
        m.add(g, bone, mirror=True)


def circ(u, v, r, n=20, r2=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(u + r * math.cos(t), v + (r2 or r) * math.sin(t)) for t in a]


def lily(R, n=28, dome=.10, thick=.035, notch=.30, green=FLAME, rim=PLUM, stretch=1.12, base=RED):
    """A water-lily leaf in the XZ plane, its face towards -Y, the notch at -Z. Even veins, a rolled plum rim."""
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, n, endpoint=False)
    off = np.abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)
    r = 1 - (1 - notch) * np.clip(1 - off / .30, 0, 1) ** 1.1
    o = np.stack([np.cos(a) * r, np.sin(a) * r * stretch], 1) * R
    rows = [(1.0, 0.), (1.02, -.45), (.97, -1.), (.90, -.95), (.62, None), (.30, None)]
    v, cols = [], []
    veins = .5 + .5 * np.cos(a * 9)
    for q, h in rows:
        y = np.full(n, h * thick) if h is not None else np.full(n, -thick * .95 - dome * R * (1 - (q / .9) ** 2))
        if h is None:
            y -= veins * .012 * R * 2 * q
        v.append(np.column_stack([o[:, 0] * q, y, o[:, 1] * q]))
        for k in range(n):
            cols.append(rgb(rim) if q > .92 else mix(base, green, .25 + .75 * veins[k] * (1 if q > .3 else .8)) if q < .88 else mix(rim, green, .55))
    v.append(np.array([[0, -thick * .95 - dome * R, 0]]))
    cols.append(rgb(green))
    v.append(np.array([[0, 0, 0]]))
    cols.append(rgb(PLUM2))
    k = len(rows)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    f += [((k - 1) * n + j, (k - 1) * n + (j + 1) % n, k * n) for j in range(n)] + [((j + 1) % n, j, k * n + 1) for j in range(n)]
    c = np.ones((len(cols), 4))
    c[:, :3] = cols
    return outward(Geo(np.vstack(v), f, c, 'skin', 60)).surface('smooth', 1, .1)


def petal(ln, w, cup=.25, a=PLUM, b=ROSE, thick=.02, n=8, tip=.55, curl=0.0):
    """A lotus petal: grows along +Z, its hollow side towards -Y, pointed at the end."""
    v, cols, m_ = [], [], 5
    for s_ in (0, 1):
        for i, t in enumerate(np.linspace(0, 1, n + 1)):
            wi = w / 2 * (math.sin(math.pi / 2 * min(t / tip, 1)) * .75 + .25 if t < tip else math.cos(math.pi / 2 * (t - tip) / (1 - tip)) ** .75)
            for j, x in enumerate(np.linspace(-1, 1, m_)):
                y = -cup * w * x * x * (wi / (w / 2)) - curl * ln * t * t + (thick * (1 - .7 * x * x) * (1 - .6 * t) if s_ else 0)
                v.append((x * wi, y, t * ln))
                cols.append(mix(a, b, smoothstep(t + .12 * abs(x), .25, 1.0)))
    k = (n + 1) * m_
    q = lambda s_, i, j: s_ * k + i * m_ + j
    f = []
    for i in range(n):
        for j in range(m_ - 1):
            f += [(q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j)), (q(1, i, j + 1), q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1))]
        f += [(q(1, i, 0), q(0, i, 0), q(0, i + 1, 0), q(1, i + 1, 0)), (q(0, i, m_ - 1), q(1, i, m_ - 1), q(1, i + 1, m_ - 1), q(0, i + 1, m_ - 1))]
    f += [(q(0, 0, j + 1), q(0, 0, j), q(1, 0, j), q(1, 0, j + 1)) for j in range(m_ - 1)]
    c = np.ones((len(cols), 4))
    c[:, :3] = cols
    return outward(Geo(v, f, c, 'skin', 60)).surface('smooth', 1, .1)


# ================================================================ skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 1.15, 1.02), (0, .55, 1.08), 'root')
m.bone('spine', (0, .55, 1.08), (0, .0, 1.10), 'hips')
m.bone('chest', (0, .0, 1.10), (0, -.65, 1.14), 'spine')
NECK = dict(c=[(0, -.50, 1.25), (0, -.92, 1.58), (0, -1.05, 2.0), (0, -.95, 2.42), (0, -.86, 2.80), (0, -.98, 3.08)],
            l=[(.40, -.52, 1.20), (.84, -.90, 1.42), (1.18, -1.05, 1.74), (1.34, -1.00, 2.12), (1.38, -.96, 2.47), (1.40, -1.12, 2.74)],
            r=[(-.40, -.52, 1.18), (-.86, -.98, 1.34), (-1.26, -1.30, 1.58), (-1.50, -1.44, 1.92), (-1.60, -1.46, 2.24), (-1.64, -1.62, 2.48)])
HEAD = dict(c=V(0, -1.10, 3.14), l=V(1.40, -1.24, 2.78), r=V(-1.64, -1.75, 2.52))
necks = {k: m.chain(k + 'n', p, 'chest') for k, p in NECK.items()}
for k, o in HEAD.items():
    m.bone(k + 'head', o, o + (0, -.45, 0), necks[k][-1])
    m.bone(k + 'jaw', o + (0, -.06, -.12), o + (0, -.80, -.20), k + 'head')
A0, A1, A2 = (.70, -.42, 1.05), (1.24, -.26, .95), (1.30, -.62, .22)
L0, L1, L2 = (.66, 1.15, .98), (1.24, .84, .96), (1.30, 1.24, .24)
m.chain('arm', [A0, A1, A2], 'chest', '.L')
m.bone('hand.L', A2, (1.34, -.95, .08), 'arm2.L')
m.chain('leg', [L0, L1, L2], 'hips', '.L')
m.bone('foot.L', L2, (1.36, .92, .08), 'leg2.L')
TAIL = [(0, 1.70, .96), (.10, 2.20, .80), (.42, 2.62, .62), (.90, 2.90, .50), (1.42, 2.94, .46), (1.90, 2.80, .47)]
tail = m.chain('tail', TAIL, 'hips')
m.bone('paddle', TAIL[-1], (2.85, 2.30, .52), tail[-1])
m.mirror_bones()

# ================================================================ body
torso = Skin([-.98, -.62, 0, .6, 1.2, 1.7, 2.05],
             [(0, -.98, 1.10), (0, -.62, 1.13), (0, 0, 1.12), (0, .6, 1.10), (0, 1.2, 1.04), (0, 1.7, .97), (0, 2.05, .88)],
             [(.38, .28, .34), (.84, .47, .50), (1.10, .57, .56), (1.16, .60, .56), (.98, .52, .50), (.58, .37, .38), (.34, .25, .26)], pw=2.15)
NR = dict(c=[.36, .285, .245, .215, .19, .17], l=[.33, .26, .215, .185, .165, .15], r=[.33, .26, .215, .185, .16, .145])
nk = {k: Skin(np.arange(6.), p, [(q, q) for q in NR[k]], up=(0, .8, .6)) for k, p in NECK.items()}
soft = [torso.frame(48, 60)]
for k in 'clr':
    soft.append(tube([nk[k].c(np.array(t)) for t in (.0, .35, .7, 1.0)], [NR[k][0] * 1.10, NR[k][0] * 1.02, NR[k][1] * 1.12, NR[k][1] * .98], 24))
for q in (1, -1):
    s = lambda p: (p[0] * q, p[1], p[2])
    soft += [tube([s((.45, -.30, 1.08)), s(A0), s((1.02, -.32, 1.04)), s(A1)], [.36, .33, .25, .19], 24),
             tube([s(A1), s((1.29, -.44, .60)), s(A2)], [.19, .175, .135], 24),
             tube([s((.45, 1.10, 1.0)), s(L0), s((1.0, .98, 1.02)), s(L1)], [.40, .40, .30, .21], 24),
             tube([s(L1), s((1.31, 1.05, .62)), s(L2)], [.21, .19, .145], 24)]
soft.append(tube(TAIL[:4], [.32, .243, .165, .10], 24))
body = fuse(soft, voxel=.036, smooth=8, tris=6000)
BB = ['hips', 'spine', 'chest', 'tail1', 'tail2', 'tail3', 'cn1', 'ln1', 'rn1'] + [f'{b}.{q}' for b in ('arm1', 'arm2', 'leg1', 'leg2') for q in 'LR']
m.add(hide(body), bones=BB, power=6)


def foot(bone, c, turn, s=1.0):
    """Broad webbed foot: four smooth toes with a plum web and ivory claws."""
    c, ca, sa = V(*c), math.cos(math.radians(turn)), math.sin(math.radians(turn))
    f = lambda x, y, z: c + (x * ca - y * sa, x * sa + y * ca, z)
    parts = [tube([f(0, .10, .14), f(0, -.05, .07), f(0, -.18, .03)], [(.14 * s, .14), (.17 * s, .11), (.17 * s, .07)], 24)]
    tips = []
    for i in range(4):
        d = i - 1.5
        a, b = f(d * .075 * s, -.12, .035), f(d * .165 * s, -.42 + .035 * d * d, .005)
        parts.append(tube([a, (a + b) / 2 + (0, 0, .03), b], [.068, .062, .050], 14, 4))
        tips.append((b, unit(b - a)))
    g = hide(fuse(parts, voxel=.021, smooth=4, tris=1000), plum=.2)
    web = [f(x * s, y, z) for x, y, z in ((-.20, -.36, .0), (-.08, -.37, .005), (.08, -.37, .005), (.20, -.36, .0), (.10, -.12, .03), (-.10, -.12, .03))]
    wv = [p + (0, 0, h) for h in (.012, -.012) for p in web]
    w = Geo(wv, [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4), (11, 7, 6), (11, 10, 8, 7), (10, 9, 8)] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)])
    pair(bone, g, plum(w, ROSE, PLUM))
    for b, e in tips:
        pair(bone, horn(tube([b + (0, 0, .012), b + e * .07 + (0, 0, .012), b + e * .15 + (0, 0, -.035)], [(.040, .042), (.032, .034), (0, 0)], 10, 3), e))


foot('hand.L', (1.31, -.72, .055), 6)
foot('foot.L', (1.32, 1.16, .055), 8, 1.06)

# ---------------------------------------------------------------- lily leaves: one middle row, two rows on each flank
def lay(S, u, v, R, tilt=16, bone=None, bones=None, lift=.0, back=1, **kw):
    """A leaf on a skin; its notch looks back along the skin and its back edge lifts over the next leaf."""
    p, n = S.at(np.array(float(u)), np.array(float(v)), lift), None
    n = unit(S.at(np.array(float(u)), np.array(float(v)), .1) - p)
    e = (S.key[-1] - S.key[0]) * .01
    t = unit(S.c(np.array(v + e)) - S.c(np.array(v - e))) * back
    t = unit(t - n * (t @ n))
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    g = lily(R, **kw).aim(p, -(t * c + n * s_), n * c - t * s_)
    one(bone, g)


near_bone = lambda y: 'hips' if y > .85 else 'spine' if y > .28 else 'chest'
GOLDEN = dict(green='#d4522a', base='#a01f16')          # the middle row is lighter: one bright path from neck to tail
COOL = dict(green='#8c1a30', base='#540c22')
POND = dict(green=SPROUT, base=MOSS)
for v, R in ((1.80, .32), (1.42, .41), (.98, .50), (.48, .57), (-.06, .52), (-.52, .36)):
    lay(torso, 0, v, R, 13, near_bone(v), lift=.018, **GOLDEN)
for v, R in ((1.58, .29), (1.16, .36), (.70, .41), (.22, .40), (-.24, .33)):
    for q in (1, -1):
        lay(torso, 37 * q, v, R, 13, near_bone(v), lift=.0)
for v, R in ((1.34, .27), (.92, .32), (.46, .34), (.02, .31)):
    for q in (1, -1):
        lay(torso, 69 * q, v, R, 13, near_bone(v), lift=-.005, **COOL)

# ================================================================ necks: smooth skin, pale throat bands, small leaves behind
for k in 'clr':
    S = nk[k]
    b = necks[k]
    g = S.frame(24, 40)
    m.add(hide(g, plum=.25), bones=['chest'] + b + [k + 'head'], power=6)
    N = 13
    for i in range(N):
        v = .55 + (4.72 - .55) * i / (N - 1)
        h = (4.72 - .55) / (N - 1) * .62
        g = shell(S, [(180 - 52, v - h * .75), (180 - 40, v + h * .55), (180, v + h * .95), (180 + 40, v + h * .55), (180 + 52, v - h * .75), (180, v - h * .45)],
                  .026, [.02, .05, .08, .05, .02, .08], inner=1, edge=.012, step=.10, crown=.006)
        t = i / (N - 1)
        g.use('skin').surface('smooth', 1, .1).paint(mix(LIME, CREAM, 1 - t))
        g.tint(ACID, smoothstep(t, .35, 1) * .9 * np.ones(len(g.v)))
        m.add(g, bones=['chest'] + b + [k + 'head'], power=6)
    M_ = 8
    for i in range(M_):
        v = 4.55 - (4.55 - .75) * i / (M_ - 1)
        lay(S, 0, v, .125 + .115 * i / (M_ - 1), 24, b[min(int(v), 4)], lift=.0, back=-1, n=20, **(COOL if i % 2 else {}))

# lotus on the chest
LC = V(0, -1.00, 1.02)
LN = unit((0, -1, -.05))
LU = unit(V(0, 0, 1) - LN * LN[2])
LX = np.cross(LU, LN)
for cnt, ln, w, open_, off in ((9, .36, .20, 72, 0), (9, .28, .17, 48, 20), (6, .20, .14, 24, 0)):
    for i in range(cnt):
        a = math.radians(360 * i / cnt + off)
        d = LU * math.cos(a) + LX * math.sin(a)
        o_ = math.radians(open_)
        one('chest', petal(ln, w, .22, n=5, a=PLUM if open_ > 30 else '#a83a92').aim(LC + d * .05 + LN * .10, d * math.sin(o_) + LN * math.cos(o_), LN * math.sin(o_) - d * math.cos(o_)))
one('chest', lit(ball((.085, .085, .10), 24, 14).aim(LC + LN * .19, LN)), plum(ring(.085, .016, 28, 10).aim(LC + LN * .17, LN), ROSE, PLUM))

# ================================================================ tail and paddle
tl = Skin(np.arange(6.), TAIL, [(r, r) for r in (.30, .235, .19, .165, .145, .125)], up=(0, 0, 1), side=(-1, 1, 0))      # the tail turns through more than a right angle: this side never flips
m.add(hide(tl.frame(22, 34, .2, 5)), bones=['hips'] + tail + ['paddle'], power=6)
for i in range(9):
    v = 4.7 - 4.1 * i / 8
    lay(tl, 0, v, .125 + .13 * i / 8, 20, tail[min(int(v), 4)], back=1, n=20, **GOLDEN)
E0, E1 = V(*TAIL[-1]), V(2.95, 2.22, .54)
pd = unit(E1 - E0)
pad = Skin([0, .15, .35, .58, .78, .92, 1], [E0 + pd * q + (0, 0, .05 * q) for q in (-.05, .16, .40, .72, .98, 1.16, 1.27)],
           [(.12, .12), (.26, .10), (.48, .08), (.55, .065), (.44, .055), (.24, .045), (.02, .015)], up=(0, 0, 1), side=(-.5, -.8, 0))
g = pad.frame(36, 22)
r_ = np.abs((g.v - E0) @ unit(np.cross(pd, (0, 0, 1))))
one('paddle', hide(g).tint(PLUM, smoothstep(r_, .20, .46)).tint(ROSE, smoothstep(r_, .46, .55) * .6))
for u in (-1, 1):
    for i in range(4):
        v0 = .22 + .155 * i
        one('paddle', plum(strip(pad, [(180 - 8 * u, v0), (180 - 50 * u, v0 + .08), (180 - 76 * u, v0 + .15)], .026, .012, taper=(1, .3)), FLAME, RED))      # ribs on both faces: he shows it standing
        one('paddle', plum(strip(pad, [(8 * u, v0), (50 * u, v0 + .08), (76 * u, v0 + .15)], .026, .012, taper=(1, .3)), FLAME, RED))
for u in (0, 180):
    one('paddle', plum(strip(pad, [(u, .05), (u, .95)], .05, .022, taper=(1, .3)), FLAME, RED))

# ================================================================ heads
BIG = 1.28          # heads a size larger than life, to carry from above


def crown(k, *gs, jaw=False, mirror=False):
    """Set parts that were made in head space on their head (or jaw); mirror adds the twin on the other side of the face."""
    for g in gs:
        for h in ((g, g.mirrored()) if mirror else (g,)):
            m.add(h.copy().scale(BIG).move(*HEAD[k]), k + ('jaw' if jaw else 'head'))


def eye(k, skin, c, n, o, slit=.9, lid=None, up=(0, 0, 1)):
    S = On(skin, c, n, up, far=.35)
    o = np.asarray(o, float) * 1.32
    rr = .02
    crown(k, plum(shell(S, o * 1.22, .014, rr * 1.2, inner=1, edge=.008, step=.034), PLUM2, '#160620'), mirror=True)
    ball_ = shell(S, o, .020, rr, crown=.018, inner=3, edge=.007, step=.034)
    top = On(ball_, c, n, up, far=.35)
    h, w = np.ptp(o[:, 1]) * .47, np.ptp(o[:, 0]) * .10 * slit
    mid = o.mean(0)
    crown(k, lit(ball_, '#9ab800', '#e6fa3c', .9), plum(shell(top, [(mid[0], mid[1] - h), (mid[0] + w, mid[1]), (mid[0], mid[1] + h), (mid[0] - w, mid[1])], .005,
          [.003, .03, .003, .03], base=-.004, inner=2, edge=.002, step=.008), '#160620', '#160620'), mirror=True)
    if lid is not None:
        crown(k, hide(strip(S, np.asarray(lid, float) * 1.26 + (0, .5), .030, .040, step=.02, taper=(.4, .3)), FLAME, RED, 0), mirror=True)


def teeth(k, pts, ln, r, down=True, jaw=False):
    for i, p in enumerate(pts):
        l_ = ln[i] if hasattr(ln, '__len__') else ln
        z = -1 if down else 1
        crown(k, horn(tube([V(*p) - (0, 0, z * .03), V(*p) + (0, -.006, z * l_ * .5), V(*p) + (0, .008, z * l_)], [(r, r), (r * .8, r * .8), (0, 0)], 8, 3), 'z',
                      root=HORN, tip=HORN), jaw=jaw, mirror=True)


# ---- the bull: broad skull, square muzzle, great horns
B_ = [ball((.27, .31, .215), 32, 22).move(0, -.10, .05),
      tube([(0, -.20, .03), (0, -.48, .0), (0, -.72, -.02), (0, -.84, -.02)], [(.245, .185), (.19, .14), (.185, .125), (.16, .10)], 28)]
for q in (1, -1):
    B_ += [tube([(q * .05, -.52, .125), (q * .15, -.40, .195), (q * .25, -.22, .215), (q * .30, -.02, .16)], [.045, .062, .062, .03], 16),
           ball((.13, .20, .13), 24, 16).move(q * .19, -.10, -.03), ball((.085, .10, .085), 20, 14).move(q * .115, -.80, .02)]
bull = fuse(B_, voxel=.0165, smooth=7, tris=4800)
crown('c', hide(bull, plum=.2))
bj = fuse([tube([(0, .02, -.13), (0, -.30, -.185), (0, -.62, -.185), (0, -.80, -.165)], [(.20, .075), (.17, .07), (.15, .062), (.12, .05)], 28)], voxel=.017, smooth=3, tris=1300)
crown('c', hide(bj, LIME, RED, 0), jaw=True)
mouth = lambda w, y0, y1, z, t=.012: ball((w, (y0 - y1) / 2, t), 20, 6).move(0, (y0 + y1) / 2, z)
crown('c', plum(mouth(.155, -.10, -.80, -.108), '#8a1f5a', PLUM2))
crown('c', lit(mouth(.09, -.12, -.70, -.128, .016), '#93b000', ACID), jaw=True)
teeth('c', [(.140, -.80, -.09), (.155, -.68, -.09), (.158, -.56, -.09), (.165, -.44, -.09), (.18, -.32, -.09)], [.10, .065, .06, .055, .05], .022)
crown('c', horn(tube([(.135, -.70, -.16), (.185, -.735, -.10), (.195, -.755, .02), (.165, -.775, .11)], [.036, .034, .024, 0], 14, 5), 'z'), jaw=True, mirror=True)
eye('c', bull, (.185, -.40, .095), (.85, -.55, .28), [(-6.5, -2.2), (-3.5, 2.0), (1.5, 3.6), (6.5, 3.0), (5.0, -1.6), (0, -3.4)], lid=[(-8.2, -1.6), (-4.2, 3.6), (1.5, 5.4), (8.2, 4.4)])
bn = On(bull, (.09, -.80, .05), (.35, -1, .25), far=.35)
crown('c', plum(shell(bn, [(-2.6, -1.2), (.6, 2.2), (3.0, .6), (1.0, -2.0)], .006, .01, inner=2, edge=.005, step=.012), PLUM2, '#160620'), mirror=True)
hb = [(.17, -.04, .17), (.36, .02, .235), (.58, .0, .30), (.74, -.12, .46), (.76, -.27, .64), (.70, -.38, .80)]
crown('c', horn(tube(hb, [.105, .10, .083, .062, .036, 0], 20, 4), (1, -.2, 1.2)), mirror=True)
for i, r_ in ((1, .098), (2, .081)):
    d_ = unit(V(*hb[i + 1]) - V(*hb[i - 1]))
    crown('c', plum(ring(r_ * 1.03, .017, 28, 10).aim(hb[i], d_), ROSE, PLUM), mirror=True)
ear_ = petal(.34, .17, .3, MOSS, SPROUT, .02)
crown('c', ear_.aim((.24, .04, .06), (.9, .35, -.12), (.1, -.8, .6)), mirror=True)
for i, (y, z, r_) in enumerate(((.13, .20, .15), (-.04, .262, .135), (-.20, .262, .105))):   # a cap of three leaves
    crown('c', lily(r_, 22).aim((0, y, z), unit((0, -.95, .12 - .25 * (i == 0) * 0)), unit((0, .10 + .1 * i, 1))))
ch = On(bull, (0, -.62, .12), (0, -.25, 1), up=(0, -1, 0), far=.35)
crown('c', lit(shell(ch, [(-2.4, 3), (0, 10), (2.4, 3), (0, -6)], .012, [.01, .003, .01, .003], crown=.012, inner=3, edge=.006, step=.02)))

# ---- the cobra: long flat head, two fangs, a wide hood
C_ = [ball((.205, .27, .135), 32, 20).move(0, -.10, .03),
      tube([(0, -.18, .02), (0, -.42, -.0), (0, -.62, -.015), (0, -.70, -.02)], [(.195, .125), (.155, .10), (.115, .080), (.075, .055)], 28)]
for q in (1, -1):
    C_ += [tube([(q * .07, -.50, .085), (q * .135, -.36, .125), (q * .18, -.18, .125), (q * .17, .0, .09)], [.026, .036, .036, .02], 14),
           ball((.10, .16, .09), 20, 14).move(q * .14, -.10, -.03)]
cobra = fuse(C_, voxel=.0145, smooth=7, tris=3900)
crown('l', hide(cobra, FLAME, RED, .1))
cj = fuse([tube([(0, .02, -.095), (0, -.28, -.13), (0, -.54, -.125), (0, -.65, -.115)], [(.165, .05), (.135, .046), (.10, .040), (.06, .03)], 26)], voxel=.015, smooth=3, tris=1000)
crown('l', hide(cj, LIME, RED, 0), jaw=True)
crown('l', plum(mouth(.125, -.08, -.64, -.073), '#8a1f5a', PLUM2))
crown('l', lit(mouth(.075, -.10, -.56, -.092, .014), '#93b000', ACID), jaw=True)
crown('l', horn(tube([(.075, -.595, -.05), (.078, -.62, -.13), (.074, -.60, -.22), (.070, -.565, -.285)], [.026, .024, .016, 0], 12, 4), 'z', root=HORN, tip=HORN), mirror=True)
eye('l', cobra, (.14, -.36, .055), (.85, -.5, .32), [(-6, -1.6), (-3, 2.0), (1.5, 3.2), (6, 2.4), (4.5, -1.6), (0, -3.0)], lid=[(-7.6, -1.0), (-3.6, 3.4), (1.5, 4.8), (7.4, 3.6)])
cn_ = On(cobra, (.045, -.64, .02), (.4, -1, .5), far=.35)
crown('l', plum(shell(cn_, circ(0, 0, 1.3, 12, .8), .004, .001, inner=1, edge=.003), PLUM2, '#160620'), mirror=True)
top_ = On(cobra, (0, -.25, .12), (0, -.05, 1), up=(0, -1, 0), far=.35)
crown('l', plum(shell(top_, [(-4.5, -8), (-6, 2), (0, 16), (6, 2), (4.5, -8), (0, -4)], .022, [.02, .03, .006, .03, .02, .02], crown=.006, inner=3, edge=.008), PLUM, PLUM2))
crown('l', lit(shell(top_, [(-1.7, -1), (0, 7.5), (1.7, -1), (0, -3.5)], .036, [.01, .003, .01, .003], crown=.006, inner=2, edge=.005, step=.016)))

# the hood is a wide, flat skin round the upper neck; its edges bend forward
Sl = nk['l']
hv = [2.55, 3.0, 3.6, 4.2, 4.65, 4.95]
hood = Skin(hv, [Sl.c(np.array(v)) + V(0, .02, 0) for v in hv], [(.19, .185), (.44, .17), (.74, .135), (.80, .125), (.54, .13), (.20, .15)], up=(0, .9, .3), side=(1, 0, 0), pw=2.0)
hx = float(Sl.c(np.array(3.9))[0])


def bend(g):
    g.v[:, 1] -= .42 * np.maximum(np.abs(g.v[:, 0] - hx) - .14, 0) ** 1.6
    return g


hg = hood.frame(44, 20)
r_ = np.abs(hg.v[:, 0] - hx)
HB = ['ln3', 'ln4', 'ln5']
m.add(bend(hide(hg, RED, DEEP, .2).tint(PLUM, smoothstep(r_, .38, .64)).tint(ROSE, smoothstep(r_, .66, .78) * .8)), bones=HB, power=6)
for i in range(4):          # chevrons on the back, ribs of light on the front
    v = 3.05 + .43 * i
    w = (52, 62, 62, 52)[i]
    m.add(bend(plum(strip(hood, [(-w, v + .22), (-22, v + .10), (0, v - .08), (22, v + .10), (w, v + .22)], .058, .016, taper=(.25, .25)), FLAME, RED)), bones=HB, power=6)
for i in range(5):
    v = 2.95 + .36 * i
    for q in (1, -1):
        m.add(bend(lit(strip(hood, [(180 - 46 * q, v), (180 - 64 * q, v + .07), (180 - 78 * q, v + .16)], .036, .012, taper=(.6, .3)), ACID2, ACID)), bones=HB, power=6)
for i in range(7):
    v = 2.78 + .31 * i
    g = shell(hood, [(180 - 34, v - .12), (180 - 28, v + .10), (180, v + .17), (180 + 28, v + .10), (180 + 34, v - .12), (180, v - .06)], .022, .03, inner=1, edge=.010, step=.10, crown=.004)
    m.add(bend(g.use('skin').surface('smooth', 1, .1).paint(mix(LIME, ACID, i / 7))), bones=HB, power=6)

# ---- the beak: a round skull, a great hooked bill, a crest of five blades
R_ = [ball((.215, .26, .20), 32, 22).move(0, -.10, .06), tube([(0, -.2, .04), (0, -.36, .02)], [(.18, .15), (.135, .11)], 24)]
for q in (1, -1):
    R_ += [tube([(q * .06, -.34, .13), (q * .14, -.26, .185), (q * .205, -.10, .18), (q * .19, .04, .13)], [.03, .046, .046, .02], 14),
           ball((.10, .15, .11), 20, 14).move(q * .14, -.06, -.02)]
bird = fuse(R_, voxel=.015, smooth=7, tris=3900)
crown('r', hide(bird, '#8e1a2a', DEEP, .5))
bill = Skin([0, .3, .6, .82, 1], [(0, -.24, .045), (0, -.46, .055), (0, -.68, .02), (0, -.81, -.07), (0, -.835, -.21)],
            [(.165, .115, .10), (.125, .105, .075), (.085, .085, .055), (.05, .055, .04), (.004, .004, .004)], up=(0, -.1, 1), pw=1.9)
crown('r', horn(bill.frame(26, 24), (0, -1, 0), .3, .8, tip=HORN2, root='#f0c84a'))
low = Skin([0, .5, 1], [(0, -.16, -.085), (0, -.42, -.095), (0, -.66, -.075)], [(.140, .05, .055), (.098, .04, .05), (.012, .012, .012)], up=(0, 0, 1), pw=1.9)
crown('r', horn(low.frame(22, 12), (0, -1, 0), .2, .66, tip=HORN2, root='#e0b03c'), jaw=True)
crown('r', lit(mouth(.07, -.12, -.52, -.058, .012), '#93b000', ACID), jaw=True)
crown('r', plum(strip(bill, [(-108, .10), (-60, .06), (0, .04), (60, .06), (108, .10)], .045, .016), ROSE, PLUM))
bh = On(bill.frame(32, 34), (.07, -.38, .11), (.7, -.1, .8), far=.35)
crown('r', plum(shell(bh, circ(0, 0, 1.0, 12, 2.0), .004, .001, inner=1, edge=.003), PLUM2, '#160620'), mirror=True)
eye('r', bird, (.17, -.22, .10), (.95, -.42, .15), circ(0, 0, 4.4, 18, 3.9), slit=1.2, lid=[(-6.4, .4), (-3.4, 4.2), (1.0, 5.4), (6.8, 4.0)])
for i, (a, ln, w) in enumerate(((0, .62, .17), (30, .54, .15), (56, .42, .13))):
    d = V(math.sin(math.radians(a)) * .75, .80, .62 * math.cos(math.radians(a * 1.1)))
    p0 = V(math.sin(math.radians(a)) * .13, .0, .14 + .09 * math.cos(math.radians(a * 1.3)))
    g = petal(ln, w, .16, PLUM, ROSE, .024, curl=-.12).tint(ACID, lambda v, n: smoothstep(v[:, 2], ln * .86, ln) * .9)
    crown('r', g.aim(p0, d, unit(V(math.sin(math.radians(a)), -.35, 1))), mirror=a > 0)
for i, (y, z, r_) in enumerate(((.12, .185, .12), (-.04, .245, .11))):
    crown('r', lily(r_, 22).aim((0, y, z), (0, -1, .05), unit((0, .15, 1))))
for i, a in enumerate((100, 124, 148)):   # cheek frill
    d = V(math.sin(math.radians(a)) * .8, .62, math.cos(math.radians(a)) * .8)
    crown('r', petal(.26, .13, .2, MOSS, SPROUT, .02).aim((.14, -.02, .02 - .05 * i), d, unit((.6, -.8, .3))), mirror=True)

# ================================================================ stance: necks are aimed by where the head should be
LEGS = {f'{b}.{q}': (f'{l}1.{q}', f'{l}2.{q}', f'{b}.{q}') for b, l in (('hand', 'arm'), ('foot', 'leg')) for q in 'LR'}


def mat3(rot):
    return np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix())


def eul(R_):
    return tuple(math.degrees(a) for a in Matrix(R_).to_euler('XYZ'))


def world(pose, b):
    """Where a bone's rest space goes in a pose: (rotation, shift), so that x -> rotation @ x + shift."""
    h, _, par = m.bones[b]
    k = pose.get(b, {})
    k = k if isinstance(k, dict) else {'rot': k}
    st_ = m._stance.get(b, {})
    A = mat3(k.get('rot', (0, 0, 0))) @ mat3(st_.get('rot', (0, 0, 0)))
    t = h + V(*k.get('loc', (0, 0, 0))) + V(*st_.get('loc', (0, 0, 0))) - A @ h
    if par is None:
        return A, t
    P, q = world(pose, par)
    return P @ A, P @ t + q


def reach(pose, k, target, look, jaw=None):
    """Bend a neck in one even curve until its head stands at `target` (world), and turn the head to face `look`."""
    base = {b: v for b, v in pose.items() if b not in necks[k]}
    P, t0 = world(base, 'chest')
    bones = necks[k]
    pts = [m.bones[b][0] for b in bones] + [HEAD[k]]
    st_ = [mat3(m._stance.get(b, {}).get('rot', (0, 0, 0))) for b in bones]
    tgt = P.T @ (V(*target) - t0)

    def end(x):
        A, p = np.eye(3), pts[0].copy()
        for i in range(5):
            A = A @ mat3(x[3 * i:3 * i + 3]) @ st_[i]
            p = p + A @ (pts[i + 1] - pts[i])
        return p, A
    x, W = np.zeros(15), .0035
    D = np.zeros((12, 15))
    for i in range(12):
        D[i, i], D[i, i + 3] = -1, 1
    reg = np.vstack([np.eye(15) * W, D * W * 1.4])
    reg[:, 2::3] *= 2.2                      # twist last
    for _ in range(14):
        p, _A = end(x)
        J = np.stack([(end(x + np.eye(15)[i])[0] - p) for i in range(15)], 1)
        A_ = np.vstack([J, reg * .35])
        r = np.concatenate([tgt - p, -reg * .35 @ x])
        x = x + np.linalg.lstsq(A_, r, rcond=None)[0].clip(-25, 25)
    out = dict(base)
    for i, b in enumerate(bones):
        out[b] = dict(rot=tuple(x[3 * i:3 * i + 3]))
    A = P @ end(x)[1]
    y = -unit(look)
    side_ = unit(np.cross(y, (0, 0, 1)))
    R = np.stack([side_, y, np.cross(side_, y)], 1)
    S0 = mat3(m._stance.get(k + 'head', {}).get('rot', (0, 0, 0)))
    out[k + 'head'] = dict(rot=eul(A.T @ R @ S0.T))
    if jaw is not None:
        out[k + 'jaw'] = (jaw, 0, 0)
    return out


def gaze(yaw, pitch):
    """yaw to its left, pitch down, in degrees."""
    a, b = math.radians(yaw), math.radians(pitch)
    return V(math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), -math.sin(b))


# At rest he stands on one card: chest up, feet drawn in, the necks steep and close, three heads on three floors, the tail arched over the back.
LOW = {'hips': dict(loc=(0, 0, -.13), rot=(-10, 0, 0))}
HOME = dict(c=(V(.02, -.40, 3.36), gaze(0, 16), 10), l=(V(.74, -.28, 2.14), gaze(17, 8), 14), r=(V(-.78, -.24, 2.70), gaze(-19, 22), 12))
WIDE = dict(c=V(0, -1.42, 2.88), l=V(1.72, -1.42, 2.36), r=V(-1.55, -1.95, 2.02))      # where the heads work from in a fight: the clips below are measured from here
D_ = {k: WIDE[k] - HOME[k][0] for k in 'clr'}
far = lambda d: {k: (v[0] + D_[k], *v[1:]) for k, v in d.items()}
st = dict(LOW)


def plant(st, up, lo, end):
    """Fold a leg so that its foot stands flat, a little nearer to the middle than it was modelled."""
    P0, K0, E0_ = (m.bones[b][0] for b in (up, lo, end))
    G_ = E0_ * V(.88, 1, 1) + V(0, .26 if up.startswith('arm') else -.20, 0)
    A, t = world(st, m.bones[up][2])
    P = A @ P0 + t
    a, b, d = np.linalg.norm(K0 - P0), np.linalg.norm(E0_ - K0), G_ - P
    D = min(np.linalg.norm(d), (a + b) * .999)
    u = d / np.linalg.norm(d)
    pole = (K0 - P0) - u * ((K0 - P0) @ u)
    x = (a * a + D * D - b * b) / (2 * D)
    K_ = P + u * x + unit(pole) * math.sqrt(max(a * a - x * x, 0))
    turn = lambda p, q: np.array(Vector(p).rotation_difference(Vector(q)).to_matrix())
    R0, R1 = turn(K0 - P0, K_ - P), turn(E0_ - K0, P + u * D - K_)
    st[up], st[lo], st[end] = dict(rot=eul(A.T @ R0)), dict(rot=eul(R0.T @ R1)), dict(rot=eul(R1.T))


def arch(st):
    """The tail rises behind him and comes over the back, the leaf stands up behind his heads like a banner; it turns about itself on the way, so that its scales stay outside."""
    par = world(st, 'hips')[0]
    for b, d, tw in zip(tail + ['paddle'], ((-.10, .12, .98), (-.24, .08, .96), (-.42, -.52, .74), (-.42, -.76, .50), (-.28, -.55, .79), (-.14, -.12, .98)), (50, 105, 150, 180, 180, 180)):
        h, t, _ = m.bones[b]
        fr = lambda x, n: np.stack([unit(x), unit(n - unit(x) * (n @ unit(x))), np.cross(unit(x), unit(n - unit(x) * (n @ unit(x))))], 1)
        d = unit(V(*d))
        n = np.cross(d, unit(np.cross(V(0, 1, .05), V(0, 0, 1.))))                       # towards the head, where the scales would point by themselves
        n = n if n @ V(0, -1, .6) > 0 else -n
        n = np.array(Quaternion(Vector(d), math.radians(tw)).to_matrix()) @ unit(n - d * (n @ d))
        W = fr(d, n) @ fr(t - h, V(0, 0, 1.)).T
        st[b] = dict(rot=eul(par.T @ W))
        par = W


for b in LEGS.values():
    plant(st, *b)
arch(st)
for k in 'clr':
    st = reach(st, k, *HOME[k])
m.stance(st)
for k_, b in LEGS.items():
    m.ik(k_, b)


def pose(hips=(0, 0, 0), rot=(0, 0, 0), chest=(0, 0, 0), **heads):
    """One frame: the body, and for each head (move from home, look, jaw)."""
    p = {'hips': dict(loc=hips, rot=rot), 'chest': dict(rot=chest)}
    for k, (d, look, jaw) in heads.items():
        p = reach(p, k, HOME[k][0] + V(*d), look, jaw - HOME[k][2])
    return p


# ================================================================ effects
def fxgeo(v, f, col, al):
    c = np.ones((len(v), 4))
    c[:, :3] = rgb(col) if isinstance(col, str) else np.asarray(col)
    c[:, 3] = al
    return Geo(v, f, c, mat='fx')


# Three breaths, no two alike: c, the horned head: a heavy green-black fog; l, the hooded one: a jet of shining venom; r, the beaked one: a swarm
# of violet sparks. All of it is thin sheets that are clear at their edges, layer over layer; nothing is a solid body.
RF = np.random.RandomState(12)


def sheet(P, side, w, cols, al, rows=5):
    """A ribbon along P, `side` across it, half width w: colours from its middle to its edge, alpha al (one number a point) fades to 0 at the edge."""
    P, n = np.asarray(P, float), len(P)
    side = np.broadcast_to(np.asarray(side, float), (n, 3))
    w, al = np.broadcast_to(w, n), np.broadcast_to(al, n)
    v, c = [], []
    for x in np.linspace(-1, 1, rows):
        v.append(P + side * (w * x)[:, None])
        c.append(np.column_stack([np.tile(mix(cols[0], cols[1], abs(x) ** 1.3), (n, 1)), al * (1 - abs(x)) ** .7]))
    f = [(q * n + i, q * n + i + 1, (q + 1) * n + i + 1, (q + 1) * n + i) for q in range(rows - 1) for i in range(n - 1)]
    g = Geo(np.vstack(v), f, mat='fx', sharp=180)
    g.col[:] = np.vstack(c)
    return g


def around(P):
    """Two directions across a path, at every point."""
    t = np.gradient(np.asarray(P, float), axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    a = np.cross(t, (0, 0, 1.))
    a /= np.linalg.norm(a, axis=1)[:, None]
    return t, a, np.cross(a, t)


def spark(p, d, ln, w, c0='#fbeaff', c1='#8a3cff', al=1.0):
    """A splinter of light: two crossed slivers, white-hot in the middle."""
    d = unit(d)
    a = unit(np.cross(d, unit(RF.normal(size=3))))
    out = []
    for q in (a, np.cross(d, a)):
        v = [p - d * ln * .6, p + q * w, p + d * ln * .4, p - q * w, p]
        g = Geo(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat='fx', sharp=180)
        g.col[:] = [(*rgb(c1), 0), (*rgb(c1), al * .8), (*rgb(c1), al * .3), (*rgb(c1), al * .8), (*rgb(c0), al)]
        out.append(g)
    return out[0] + out[1]


def breath(k, P, R, bone):
    """The breath of one head along the path P; R: its thickness at each point."""
    P, n = np.asarray(P, float), len(P)
    R = np.broadcast_to(R, n)
    t, a, b = around(P)
    q = np.linspace(0, 1, n)
    ends = smoothstep(q, 0, .10) * smoothstep(q, 1.0, .88)
    if k == 'c':                                            # fog: wide slow sheets that roll over each other, torn into banks
        for i in range(6):
            f = 2 * math.pi * i / 6 + 3.2 * q
            o = a * np.cos(f)[:, None] + b * np.sin(f)[:, None]
            side = a * np.cos(f + 1.3)[:, None] + b * np.sin(f + 1.3)[:, None]
            bank = .5 + .5 * np.sin(q * (9 + 2 * i) + i * 2.1)
            m.add(sheet(P + o * (R * .50)[:, None], side, R * (1.05 + .55 * bank), (('#07130c', '#24401a'), ('#12281a', '#4d7022'), ('#0b1d12', '#35581c'))[i % 3], ends * (.34 + .40 * bank)), bone)
        for i in range(3):                                  # a sick gleam on its folds
            f = 2.1 * i + 5 * q
            o = a * np.cos(f)[:, None] + b * np.sin(f)[:, None]
            m.add(sheet(P + o * (R * .95)[:, None], o, R * .16, ('#a8d838', '#3d6a1c'), ends * (.5 + .5 * np.sin(q * 11 + i * 2)) * .55, 3), bone)
    elif k == 'l':                                          # venom: a hard bright jet in a glowing coat, threads that whip round it
        for i in range(3):
            f = math.pi * i / 3
            side = a * math.cos(f) + b * math.sin(f)
            m.add(sheet(P, side, R * 1.25 * (1 + .18 * np.sin(q * 26 + i * 2)), ('#c4f02a', '#4f9a12'), ends * .60), bone)
            m.add(sheet(P, side, R * .40, ('#ffffe0', '#e6ff5a'), ends, 3), bone)
        for i in range(3):
            f = 2 * math.pi * i / 3 + 13 * q
            o = a * np.cos(f)[:, None] + b * np.sin(f)[:, None]
            m.add(sheet(P + o * (R * (.85 + .25 * np.sin(q * 9 + i)))[:, None], np.cross(t, o), R * .15, ('#f4ff9a', '#8fd01a'), ends * .9, 3), bone)
        for i in range(max(6, n // 3)):                     # drops torn off, drawn out by their flight
            j = RF.randint(1, n - 1)
            o = unit(a[j] * RF.normal() + b[j] * RF.normal())
            m.add(spark(P[j] + o * R[j] * RF.uniform(1.0, 1.7), t[j] + o * .35, .16, .017, '#fbffc8', '#a6dc1c'), bone)
    else:                                                   # sparks: a swarm round thin trails
        for i in range(4):
            f = 2 * math.pi * i / 4 + 7 * q * (1 if i % 2 else -1)
            o = a * np.cos(f)[:, None] + b * np.sin(f)[:, None]
            m.add(sheet(P + o * (R * (.55 + .3 * np.sin(q * 7 + i * 1.7)))[:, None], np.cross(t, o), R * .13, ('#e2b8ff', '#5b22d6'), ends * (.45 + .45 * np.sin(q * 15 + 2 * i)), 3), bone)
        m.add(sheet(P, a, R * 1.3, ('#5a22c8', '#2a0f7a'), ends * .34), bone)
        m.add(sheet(P, b, R * 1.3, ('#5a22c8', '#2a0f7a'), ends * .34), bone)
        for i in range(int(n * 1.9)):
            j = RF.randint(1, n - 1)
            o = unit(a[j] * RF.normal() + b[j] * RF.normal())
            m.add(spark(P[j] + o * R[j] * RF.uniform(.1, 1.7) + t[j] * RF.uniform(-.06, .06), t[j] + o * RF.uniform(-.5, .5), RF.uniform(.09, .24), RF.uniform(.010, .022), c1=('#8a3cff', '#b45cff', '#5a34ff')[i % 3]), bone)


def tongue(o, d, out, ln, w, cols, a0, a1, bend=.35):
    """A thin flame of vapour from o along d, bending towards out; clear at its tip and edges."""
    q = np.linspace(0, 1, 7)
    P = np.asarray(o) + np.outer(q * ln, unit(d)) + np.outer(q ** 2 * ln * bend, unit(out))
    side = unit(np.cross(unit(d), unit(out)))
    return sheet(P, side, w * np.sin(np.pi * np.clip(q * .86 + .12, 0, 1)) ** .8, cols, a0 + (a1 - a0) * q)


COL = dict(c=('#12281a', '#4d7022'), l=('#f4ff9a', '#7cc018'), r=('#d9a8ff', '#5b22d6'))
FIRE = far(dict(c=(V(0, -.62, -.42), None, 40), l=(V(-.62, -.52, -.28), None, 42), r=(V(.40, -.30, -.12), None, 38)))
KNOT, GOAL = V(0, -4.15, 1.80), V(0, -6.55, 1.25)
aim_ = {k: unit(KNOT - (HOME[k][0] + FIRE[k][0])) for k in 'clr'}
shot = pose((0, -.10, -.05), (3, 0, 0), (3, 0, 0), **{k: (FIRE[k][0], aim_[k], FIRE[k][2]) for k in 'clr'})
MOUTH = {}
for k in 'clr':
    A, t = world(shot, k + 'head')
    MOUTH[k] = A @ (HEAD[k] + V(0, -.62, -.12) * BIG) + t
ax = unit(GOAL - KNOT)
e1 = unit(np.cross(ax, (0, 0, 1)))
e2 = np.cross(e1, ax)
for i, k in enumerate('clr'):
    a, b = MOUTH[k], KNOT
    n = 'fx_jet_' + k
    m.bone(n, a, a + unit(b - a) * .3, 'root')
    ln = np.linalg.norm(b - a)
    sag = V(0, 0, -.34) if k == 'c' else V(.12 if k == 'l' else -.12, 0, .06)
    q_ = np.linspace(0, 1, 22)
    path = a + np.outer(q_, b - a) + np.outer(np.sin(math.pi * q_), sag)
    breath(k, path, np.interp(q_, [0, .12, .5, 1], [.07, .15, .19, .20]) * dict(c=1.5, l=.72, r=1.2)[k], n)
    sp = 'fx_spit_' + k
    m.bone(sp, a, a + unit(b - a) * .3, 'root')
    for j in range(9):                                      # it bursts from the jaws in torn sheets
        d = unit(b - a)
        u = unit(np.cross(d, (0, 0, 1)))
        w_ = np.cross(d, u)
        r_ = u * math.cos(2 * math.pi * j / 9) + w_ * math.sin(2 * math.pi * j / 9)
        m.add(tongue(a + d * .04, d * .9 + r_ * .7, r_, .42 + .16 * (j % 3), .075, COL[k], .85 if k != 'c' else .7, .0), sp)
        if k == 'r':
            m.add(spark(a + d * RF.uniform(.1, .5) + r_ * RF.uniform(.1, .4), d + r_, .2, .02), sp)
    # its strand of the braid
    path, rad = [], []
    for t in np.linspace(0, 1, 34):
        th = 2 * math.pi * (1.75 * t + i / 3)
        R = .27 * math.sin(math.pi * min(t * 1.02, 1)) ** .55
        path.append(KNOT + (GOAL - KNOT) * t + (e1 * math.cos(th) + e2 * math.sin(th)) * R)
        rad.append(.125 + .055 * math.sin(math.pi * t))
    if i == 0:
        m.bone('fx_braid', KNOT, KNOT + ax * .3, 'root')
    breath(k, path, np.array(rad) * dict(c=1.75, l=.80, r=1.35)[k], 'fx_braid')
m.bone('fx_knot', KNOT, KNOT + V(0, 0, .3), 'root')
for i, k in enumerate('clrclrclr'):                        # where they meet: a whirl of the three, no ball
    th = np.linspace(0, 1, 16)
    an, R = np.radians(40 * i + 210 * th), .06 + (.42 + .06 * (i % 3)) * th
    path = KNOT + np.stack([np.cos(an) * R, .16 * np.sin(th * 5 + i), np.sin(an) * R], 1)
    o = np.stack([np.cos(an), 0 * an, np.sin(an)], 1)
    m.add(sheet(path, o, (.13 if k == 'c' else .075) * np.sin(math.pi * (th * .9 + .06)) ** .7, COL[k], smoothstep(th, 1, .6) * (.75 if k == 'c' else .95)), 'fx_knot')
for i in range(14):
    d = unit(RF.normal(size=3))
    m.add(spark(KNOT + d * RF.uniform(.12, .48), np.cross(d, (0, 1, 0)), .18, .02, *(('#fbeaff', '#8a3cff') if i % 2 else ('#fbffc8', '#a6dc1c'))), 'fx_knot')

# where it lands: a lotus of venom, a pool, drops
FOOT = V(GOAL[0], GOAL[1] - .1, .04)
for n, h in (('fx_bloom', GOAL - V(0, 0, .80)), ('fx_pool', FOOT), ('fx_wave', FOOT)):
    m.bone(n, h, h + V(0, 0, .3), 'root')
for cnt, ln, w, open_, k, a0 in ((9, 1.55, .52, 62, 'c', .92), (7, 1.15, .24, 44, 'l', .75), (7, 1.50, .46, 26, 'c', .88), (6, 1.45, .15, 16, 'r', .80), (6, 1.0, .40, 80, 'c', .85)):
    for i in range(cnt):                                    # a dark flower of vapour, lit from inside
        a = 2 * math.pi * (i + .5 * (k == 'l')) / cnt + open_
        d, o_ = V(math.cos(a), math.sin(a), 0), math.radians(open_)
        m.add(tongue(GOAL - V(0, 0, .85) + d * .08, d * math.sin(o_) + V(0, 0, math.cos(o_)), V(0, 0, 1) if open_ > 50 else d, ln * RF.uniform(.70, 1.18), w * RF.uniform(.8, 1.2), COL[k] if k != 'r' else ('#a66bff', '#3a18a8'), a0, 0, RF.uniform(.15, .55)), 'fx_bloom')
for i in range(20):
    d = unit(V(RF.normal(), RF.normal(), abs(RF.normal()) + .3))
    m.add(spark(GOAL - V(0, 0, .5) + d * RF.uniform(.35, 1.25), d, RF.uniform(.12, .30), .022), 'fx_bloom')


def disc(r0, r1, cols, al, n=48, wob=0.0, z=0.0):
    """A flat ring on the ground, colours from the inner to the outer edge."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = len(cols)
    rr = [r0 + (r1 - r0) * i / (k - 1) for i in range(k)]
    v = np.vstack([np.column_stack([np.cos(a) * r * (1 + wob * np.cos(7 * a)), np.sin(a) * r * (1 + wob * np.cos(7 * a)), np.full(n, z)]) for r in rr])
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
    return fxgeo(v, f, np.repeat([rgb(c) for c in cols], n, 0), al)


POOL = disc(.02, 1.60, ('#0a1a10', '#0e2414', '#1d3a18', '#6f9a1e', '#1d3a18'), 1.0, wob=.075)
POOL.col[:, 3] = np.repeat([.90, .88, .78, .62, 0], 48)
m.add(POOL.move(*FOOT), 'fx_pool')
for i in range(7):                                          # veins of venom that shine through it, fog that creeps out over the ground
    a = 2 * math.pi * i / 7 + .3
    q_ = np.linspace(0, 1, 14)
    an = a + .55 * np.sin(q_ * 4 + i)
    ln_ = (1.2, .7, 1.0, .55, 1.15, .8, .6)[i]
    path = FOOT + np.stack([np.cos(an) * (.3 + ln_ * q_), np.sin(an) * (.3 + ln_ * q_), .012 + 0 * q_], 1)
    m.add(sheet(path, np.stack([-np.sin(an), np.cos(an), 0 * an], 1), .05 * (1 - .7 * q_), ('#d4ee5a', '#5d9a16'), .75 * smoothstep(q_, 1, .4) * smoothstep(q_, 0, .3), 3), 'fx_pool')
    d = V(math.cos(a + .4), math.sin(a + .4), 0)
    m.add(tongue(FOOT + d * .9 + V(0, 0, .05), d + V(0, 0, .22), V(0, 0, 1), 1.0, .34, COL['c'], .60, 0, .12), 'fx_pool')
m.add(disc(1.78, 1.92, ('#4d7022', '#d8f06a', '#4d7022'), .85).move(*FOOT), 'fx_wave')
drops = []
for i in range(10):
    a = 2 * math.pi * (i + .35) / 10
    k = 'clr'[i % 3]
    n = f'fx_drop{i}'
    o = GOAL + V(math.cos(a) * .25, math.sin(a) * .25, .1)
    m.bone(n, o, o + V(0, 0, .1), 'root')
    for q in range(3):
        d = unit(V(math.cos(a), math.sin(a), .8) + RF.normal(size=3) * .3)
        m.add(spark(o + d * .08 * q, d, .24 + .08 * (i % 2), .034, *dict(c=('#c8e860', '#35581c'), l=('#fbffc8', '#a6dc1c'), r=('#fbeaff', '#8a3cff'))[k]), n)
    drops.append((n, V(math.cos(a), math.sin(a), 0) * (1.05 + .3 * (i % 2)), .75 + .35 * ((i * 3) % 4) / 3))

# the lotus shield is solid: real petals on hidden bones, so that it has light, shade and a shadow
LO = V(0, -2.75, .04)
shield = []
for row, (cnt, ln, w, open_, r0, a_, b_) in enumerate(((11, 1.75, .74, 60, .42, '#7a0c22', '#dc3a30'), (9, 2.05, .76, 34, .30, '#9a1424', '#f0663a'), (7, 1.80, .66, 13, .18, '#c8302c', '#ffc65a'))):
    for i in range(cnt):
        a = 2 * math.pi * (i + (.5 if row == 1 else 0)) / cnt - math.pi / 2
        d, o_ = V(math.cos(a), math.sin(a), 0), math.radians(open_)
        n = f'fx_lotus{row}_{i}'
        h = LO + d * r0
        g = petal(ln, w, .26, a_, b_, .035, n=7, tip=.52, curl=.10 if row else -.04).tint(ACID, lambda v, n: smoothstep(v[:, 2], ln * .90, ln) * .85)
        g.tint(b_, lambda v, n: smoothstep(-np.abs(v[:, 0]), -.05, -.005) * smoothstep(-v[:, 2], -ln * .7, 0) * .8)
        m.bone(n, h, h + V(0, 0, .3), 'root')
        m.add(g.aim(h, d * math.sin(o_) + V(0, 0, math.cos(o_)), V(0, 0, math.sin(o_)) - d * math.cos(o_)), n)
        shield.append((n, row, i, abs(((a + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)))
m.bone('fx_heart', LO + V(0, 0, .5), LO + V(0, 0, .8), 'root')
m.add(lit(ball((.30, .30, .38), 20, 12).move(*(LO + V(0, 0, .62)))), 'fx_heart')
pads = []
for i in range(9):
    a = math.radians(-180 + 22.5 * i)
    R = 2.15 if i % 2 == 0 else 1.75
    c = LO + V(math.cos(a) * R, math.sin(a) * R * .72 + .1, .0)
    n = f'fx_pad{i}'
    m.bone(n, c, c + V(0, 0, .2), 'root')
    m.add(lily(.44 if i % 2 == 0 else .34, 22, **POND).aim(c, -V(math.cos(a), math.sin(a), 0), (0, 0, 1)), n)
    pads.append((n, i))
for n in ('fx_rip1', 'fx_rip2'):
    m.bone(n, LO, LO + V(0, 0, .3), 'root')
    m.add(disc(1.55, 1.68, ('#9ab800', '#f4ff8a', '#9ab800'), .95).move(*LO), n)

def clip(name, length, keys, inside, fx=(), **kw):
    """m.clip, with every free effect parked inside the body while it is off, so that not even a speck of it shows."""
    keys = {f: dict(q) for f, q in keys.items()}
    for n, (h, _, parent) in m.bones.items():
        if not n.startswith('fx') or parent != 'root':
            continue
        mine = [e for e in fx if e['bone'] == n]
        own = sorted(f for f in keys if n in keys[f] and not isinstance(keys[f][n], tuple))
        for e in mine if own else ():  # on its own beats an effect stays on the path that is keyed for it
            for f in (e['start'], e['peak'], e.get('hold', e['peak']), e['end']):
                if n not in keys.get(f, {}):
                    keys.setdefault(f, {})[n] = {w: tuple(float(np.interp(f, own, [keys[o][n].get(w, (0, 0, 0))[j] for o in own])) for j in range(3)) for w in ('loc', 'rot')}
        fr = {0, length}
        for e in mine:
            fr |= {max(e['start'] - 1, 0), min(e['end'] + 1, length)}
        for f in fr:
            keys.setdefault(f, {})[n] = dict(loc=tuple(V(*inside(f)) - h))
        for f, k in keys.items():   # a key that only moves an effect must not hide it
            if n in k and 'scale' not in k[n] and mine:
                k[n]['scale'] = max(max(float(np.interp(f, [e['start'], e['peak'], e.get('hold', e['peak']) + 1e-3, e['end']], [0, 1, 1, 0])) * e.get('scale', 1) for e in mine), 1e-6)
    m.clip(name, length, keys, fx=fx, **kw)



# ================================================================ idle: three minds, three rhythms
HB_ = [dict(bones=tail[1:] + ['paddle'], axis='z', amp=5, cycles=1, lag=.10)]
keys = {}
for f in range(10, 90, 10):
    a = 2 * math.pi * f / 90
    p = pose((0, 0, -.022 * (1 - math.cos(a)) / 2), (0, 0, 0), (1.2 * math.sin(a), 0, 0),
             c=(V(.07 * math.sin(a), .03 * math.sin(2 * a), -.05 * (1 - math.cos(a)) / 2), gaze(9 * math.sin(a), 14 + 3 * math.sin(a)), 10 + 3 * math.sin(a)),
             l=(V(.13 * math.sin(a + 2) - .13 * math.sin(2), .05 * math.sin(a), .06 * math.sin(a)), gaze(14 + 12 * math.sin(a), 12 - 5 * math.sin(a)), 14 + 7 * (1 - math.cos(2 * a)) / 2),
             r=(V(.08 * math.sin(a), -.10 * math.sin(a), .10 * math.sin(2 * a)), gaze(-20 - 14 * math.sin(2 * a), 10 + 6 * math.sin(a)), 12 + 6 * math.sin(a) ** 2))
    keys[f] = p
clip('idle', 90, keys, lambda f: (0, .3, 1.0), wave=HB_, loop=True)

# ================================================================ attack: rear, rear, rear, and three streams become one
UP = far(dict(c=(V(0, .72, .40), gaze(0, -34), 4), l=(V(.0, .62, .62), gaze(10, -32), 4), r=(V(.05, .85, .80), gaze(-12, -34), 4)))
AT = {k: (FIRE[k][0], aim_[k], FIRE[k][2]) for k in 'clr'}
NOW = {k: (V(0, 0, 0), HOME[k][1], HOME[k][2]) for k in 'clr'}
half = lambda a, b, t=.5: (a[0] * (1 - t) + b[0] * t, unit(a[1] * (1 - t) + b[1] * t), a[2] * (1 - t) + b[2] * t)
body_ = {0: ((0, 0, 0), (0, 0, 0), (0, 0, 0)), 1: ((0, .16, -.06), (-3, 0, 0), (-3, 0, 0)), 2: ((0, -.10, -.05), (3, 0, 0), (3, 0, 0)), 3: ((0, .04, -.03), (0, 0, 0), (0, 0, 0))}
K = {}
K[10] = pose(*body_[1], r=UP['r'], l=half(NOW['l'], UP['l'], .35), c=NOW['c'])
K[15] = pose(*body_[1], r=(UP['r'][0] + (0, .06, .05), UP['r'][1], 6), l=half(NOW['l'], UP['l'], .9), c=half(NOW['c'], UP['c'], .4))
K[19] = pose((0, .08, -.06), (-1, 0, 0), (-1, 0, 0), r=AT['r'], l=(UP['l'][0] + (0, .05, .04), UP['l'][1], 6), c=half(NOW['c'], UP['c'], .85))
K[24] = pose((0, .04, -.06), (0, 0, 0), (0, 0, 0), r=AT['r'], l=AT['l'], c=(UP['c'][0] + (0, .04, .02), UP['c'][1], 6))
K[29] = pose(*body_[2], **AT)
for f in (34, 40, 52):
    K[f] = pose(*body_[2], **AT)
K[60] = pose(*body_[3], **{k: half(AT[k], NOW[k], .75 + .1 * i) for i, k in enumerate('clr')})
K[70] = pose((0, .01, -.02), (0, 0, 0), (0, 0, 0), **{k: (V(0, .03, -.03), HOME[k][1], HOME[k][2] - 4) for k in 'clr'})
ax_turn = lambda d: eul(np.array(Quaternion(Vector(ax), math.radians(d)).to_matrix()))
fx = []
for k, s0 in (('r', 19), ('l', 24), ('c', 29)):
    fx += [dict(bone='fx_jet_' + k, start=s0, peak=s0 + 4, hold=50, end=54), dict(bone='fx_spit_' + k, start=s0 - 1, peak=s0 + 2, hold=49, end=53)]
fx += [dict(bone='fx_knot', start=22, peak=33, hold=48, end=54), dict(bone='fx_braid', start=33, peak=37, hold=49, end=54),
       dict(bone='fx_bloom', start=36, peak=40, hold=52, end=58), dict(bone='fx_pool', start=36, peak=42, hold=56, end=66), dict(bone='fx_wave', start=37, peak=43, hold=44, end=48)]
for f, d in ((33, -120), (38, 0), (44, 130), (49, 250), (54, 330)):
    K.setdefault(f, {})['fx_braid'] = dict(rot=ax_turn(d))
for f, d in ((22, -300), (27, -200), (32, -80), (37, 60), (42, 190), (48, 320), (54, 420)):
    K.setdefault(f, {})['fx_knot'] = dict(rot=(0, d, 0))
for f, d in ((36, -30), (58, 35)):
    K.setdefault(f, {})['fx_bloom'] = dict(rot=(0, 0, d))
for i, (n, d, h) in enumerate(drops):
    for f, t in ((37, 0), (41, .4), (46, .8), (50, 1.)):
        K.setdefault(f, {})[n] = dict(loc=tuple(d * t + V(0, 0, h * 4 * t * (1 - t * 1.05) * 1.2)))
    fx.append(dict(bone=n, start=36, peak=39, hold=46, end=51))
TAIL0 = {b: (0, 0, 5 * math.sin(-2 * math.pi * .10 * i)) for i, b in enumerate(tail[1:] + ['paddle'])}      # the tail as idle begins
K[78] = TAIL0
clip('attack', 78, K, lambda f: (0, .3, 1.0), fx=fx, hit=37, wave=[dict(bones=tail[1:] + ['paddle'], axis='z', amp=8, cycles=1.5, lag=.10)],
     ik={'hand.L': {8: (0, 0, 0), 12: (.03, .02, .12), 17: (.06, -.08, 0), 62: (.06, -.08, 0), 67: (.03, -.04, .10), 72: (0, 0, 0)},
         'hand.R': {12: (0, 0, 0), 16: (-.03, .0, .12), 21: (-.06, -.12, 0), 64: (-.06, -.12, 0), 69: (-.03, -.06, .10), 74: (0, 0, 0)}})

# ================================================================ defend: the necks cross, the lotus rises
WALL = far(dict(c=(V(0, .62, .10), gaze(0, 24), 6), l=(V(-2.62, .02, .16), gaze(-22, 16), 30), r=(V(2.62, .55, .20), gaze(24, 12), 24)))
MID = dict(c=half(NOW['c'], WALL['c'], .8), l=(V(-1.15, -.25, .45) + D_['l'], gaze(4, 8), 8), r=(V(1.15, .55, .05) + D_['r'], gaze(-4, 8), 8))
HITP = {k: (v[0] + V(0, .14, -.05), v[1], v[2] + 6) for k, v in WALL.items()}
keys = {6: pose((0, .08, -.05), (-1, 0, 0), **MID), 13: pose((0, .14, -.07), (-2, 0, 0), **WALL), 26: pose((0, .14, -.07), (-2, 0, 0), **WALL),
        30: pose((0, .24, -.09), (-3, 0, 0), **HITP), 38: pose((0, .14, -.07), (-2, 0, 0), **WALL), 50: pose((0, .14, -.07), (-2, 0, 0), **WALL),
        58: pose((0, .05, -.04), (0, 0, 0), **MID)}
fx = [dict(bone='fx_heart', start=8, peak=15, hold=49, end=55), dict(bone='fx_rip1', start=5, peak=13, hold=14, end=19), dict(bone='fx_rip2', start=28, peak=35, hold=36, end=41, scale=1.25)]
for n, row, i, a in shield:                      # from the front to the back, row after row
    s0 = 4 + row * 2 + int(round(a * 1.1))
    for f, sc in ((28, 1), (30, .93), (34, 1.05), (39, 1)):
        keys.setdefault(f, {})[n] = dict(scale=sc)
    fx.append(dict(bone=n, start=s0, peak=s0 + 6, hold=48 + (2 - row), end=56 + (2 - row)))
for n, i in pads:
    s0 = 9 + abs(i - 4)
    fx.append(dict(bone=n, start=s0, peak=s0 + 5, hold=50 - abs(i - 4), end=57 - abs(i - 4)))
keys[68] = {**keys.get(68, {}), **TAIL0}
clip('defend', 68, keys, lambda f: (0, .3, 1.0), fx=fx, guard=(13, 50), wave=HB_)

# ================================================================ summon: three heads asleep on the water wake one after the other
SUM = 63
SLEEP = far(dict(c=(V(0, .10, -1.30), gaze(0, 14), 2), l=(V(.25, .25, -.75), gaze(18, 14), 2), r=(V(-.20, .20, -.95), gaze(-18, 14), 2)))
TALL = far(dict(c=(V(0, .30, .42), gaze(0, -26), 46), l=(V(.10, .10, .72), gaze(20, -24), 48), r=(V(-.05, .30, .78), gaze(-20, -24), 42)))
WAKE = {k: (V(0, .30, .30) + D_[k], gaze(dict(c=0, l=16, r=-16)[k], 6), 6) for k in 'clr'}
DOWN = -.40
more = lambda d, a: {k: (v[0] + V(*a), v[1], v[2] + d) for k, v in TALL.items()}
keys = {0: pose((0, 0, DOWN), **SLEEP), 9: pose((0, 0, DOWN), **SLEEP),
        17: pose((0, .02, DOWN * .85), r=WAKE['r'], l=half(SLEEP['l'], WAKE['l'], .25), c=SLEEP['c']),
        23: pose((0, .04, DOWN * .55), r=half(WAKE['r'], TALL['r'], .5), l=WAKE['l'], c=half(SLEEP['c'], WAKE['c'], .3)),
        29: pose((0, .08, DOWN * .20), (-2, 0, 0), (-2, 0, 0), r=half(WAKE['r'], TALL['r'], .8), l=half(WAKE['l'], TALL['l'], .6), c=WAKE['c']),
        36: pose((0, .10, .03), (-4, 0, 0), (-4, 0, 0), **TALL), 41: pose((0, .10, .02), (-4, 0, 0), (-4, 0, 0), **more(4, (.05, -.04, .03))),
        46: pose((0, .09, .02), (-3, 0, 0), (-4, 0, 0), **more(-2, (-.04, -.02, .0))),
        SUM: {b: (0, 0, 5 * math.sin(-2 * math.pi * .10 * i)) for i, b in enumerate(tail[1:] + ['paddle'])}}
fx = [dict(bone='fx_rip1', start=3, peak=13, hold=14, end=19, scale=1.35), dict(bone='fx_rip2', start=16, peak=26, hold=27, end=31, scale=1.6), dict(bone='fx_wave', start=33, peak=42, hold=43, end=47, scale=1.7)]
for n, d, f0, f1 in (('fx_rip1', (0, 2.75, 0), 3, 19), ('fx_rip2', (0, 2.75, 0), 16, 31), ('fx_wave', (0, .1 - GOAL[1], 0), 33, 47)):
    for f in (f0, f1):
        keys.setdefault(f, {})[n] = dict(loc=d)
for n, i in pads:                                # lily pads open round her on the water
    s0 = 5 + abs(i - 4)
    for f in (s0, 48 + abs(i - 4)):
        keys.setdefault(f, {})[n] = dict(loc=(0, 1.35, 0))
    fx.append(dict(bone=n, start=s0, peak=s0 + 6, hold=40 + abs(i - 4), end=48 + abs(i - 4)))
clip('summon', SUM, keys, lambda f: (0, .3, 1.0), fx=fx)

# ================================================================ a clean unwrap
class _Via:
    """Stands in for a module and replaces a few of its names."""

    def __init__(s, real, **own):
        s.__dict__.update(own, _real=real)

    def __getattr__(s, n):
        return getattr(s._real, n)


def unwrap(**kw):
    """The kit projects the fused body in one go, and an arm in front of the belly lands on the belly's own texture.
    Here every limb is projected by itself, then all the pieces are packed together."""
    import bmesh
    bm = bmesh.from_edit_mesh(bpy.context.edit_object.data)
    c = np.array([f.calc_center_median() for f in bm.faces])
    side = np.where(c[:, 0] > 0, 1, -1)
    q = np.abs(c * V(1, 0, 0)) + c * V(0, 1, 1)

    def near(a, b):
        t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1)
    d = np.stack([near(V(*a), V(*b)) for a, b in ((V(.98, -.3, 1.05), A1), (A1, A2), (V(1.0, .98, 1.0), L1), (L1, L2))], 1)
    region = np.where(d.min(1) < .30, (d.argmin(1) + 1) * side, 0)
    for r_, k in enumerate('clr'):             # every head and neck by itself
        o = np.min([np.linalg.norm(c - p, axis=1) for p in (*NECK[k][2:], HEAD[k], HEAD[k] - (0, .5, 0))], 0)
        region = np.where(o < .62, 10 + r_, region)
    for r in np.unique(region):
        for f, k in zip(bm.faces, region == r):
            f.select_set(bool(k))
        bmesh.update_edit_mesh(bpy.context.edit_object.data)
        bpy.ops.uv.smart_project(**{**kw, 'angle_limit': math.radians(35)})  # wider angles fold the leaves at their notch
        bm = bmesh.from_edit_mesh(bpy.context.edit_object.data)
        bm.faces.ensure_lookup_table()
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='ADD', margin=2.5 / 2048)


forge.bpy = _Via(bpy, ops=_Via(bpy.ops, uv=_Via(bpy.ops.uv, smart_project=unwrap)))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=20, yaw=22, pitch=8, zoom=1.17, shift=(-.095, -.045)))

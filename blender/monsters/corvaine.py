"""Corvaine, Raven Regent: a raven lord in a cloak of broad feathers, the ace of the Shadow deck.

Order: helpers, skeleton, gown, cloak, collar, limbs, head, war fan, effects, posing, clips.
Paper ravens, the crescent and the wall of feathers are solid parts on fx_ bones, so that they shade like the figure itself.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from forge import *
from forge import _stitch

NIGHT, NIGHT2 = '#1d1b46', '#2b2962'                       # feathers: root, middle, tip and rim
VIO, VIO2, LILAC = '#3a3782', '#5f5cb2', '#d9d8f6'
BLUE = '#36488e'
VERM, VERM2, VERM3 = '#ee4023', '#ff6a3c', '#bf2614'
PAPER, PAPER2 = '#fffaf0', '#ded6f4'
GOLD, GOLD2, GOLD3 = '#ffd45c', '#e8a02a', '#b8741a'
INK = '#1d1740'
V = lambda *a: np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a, b = unit(a), np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


Mq = lambda M: Matrix([list(r) for r in M]).to_quaternion()
quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()

# ================================================================ modelling helpers


def join(parts):
    out = parts[0].copy()
    for g in parts[1:]:
        out = out + g
    return out


def inside(p, o):
    x, y = p[:, 0][:, None], p[:, 1][:, None]
    a, b = o, np.roll(o, -1, 0)
    with np.errstate(divide='ignore', invalid='ignore'):
        c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0])
    return c.sum(1) % 2 == 1


def ccw(o):
    o = np.asarray(o, float)
    return o if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) > 0 else o[::-1]


def rounded(o, res=5):
    o = np.asarray(o, float)
    return spline(np.vstack([o[-1:], o, o[:2]]), res)[res:-res - 0 or None][:len(o) * res]


def grow(o, d):
    """Move every edge of a closed outline outwards by d."""
    o = ccw(o)
    a, b = o - np.roll(o, 1, 0), np.roll(o, -1, 0) - o
    n1 = np.stack([a[:, 1], -a[:, 0]], 1) / (np.linalg.norm(a, axis=1)[:, None] + 1e-12)
    n2 = np.stack([b[:, 1], -b[:, 0]], 1) / (np.linalg.norm(b, axis=1)[:, None] + 1e-12)
    n = n1 + n2
    n /= np.maximum((n * n1).sum(1), .5)[:, None]
    return o + n * d


def clip_to(o, c):
    """The part of outline o inside the convex outline c."""
    o, c = [tuple(p) for p in ccw(o)], ccw(c)
    for a, b in zip(c, np.roll(c, -1, 0)):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        out = []
        for p, q in zip(o, o[1:] + o[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        o = out
    q = [o[0]]
    for p in o[1:]:
        if math.dist(p, q[-1]) > 1e-4:
            q.append(p)
    return np.array(q)


def circle(r, c=(0, 0), n=20, ry=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([c[0] + r * np.cos(a), c[1] + (ry or r) * np.sin(a)], 1)


def dense(o, step):
    q = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        q += [a + (b - a) * j / k for j in range(k)]
    return np.array(q)


def patch(o, S, h=.005, step=.02, bev=.0025, col="#ffffff", mat='cloth', hole=None, dome=0.0):
    """A flat shape laid on a surface, with a soft rim that sinks into it. S(uv, h) -> points."""
    o = dense(ccw(o), step)
    k = len(o)
    inn = grow(o, -bev)
    E = [(j, (j + 1) % k) for j in range(k)]
    P = inn
    if hole is not None:
        ho = dense(ccw(hole), step)
        hin = grow(ho, bev)
        E += [(k + j, k + (j + 1) % len(ho)) for j in range(len(ho))]
        P = np.vstack([P, hin])
    lo, hi = o.min(0), o.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)), -1).reshape(-1, 2)
    if len(g):
        g = g[inside(g, inn)]
    if len(g) and hole is not None:
        g = g[~inside(g, hin)]
    if len(g):
        g = g[np.linalg.norm(g[:, None] - P[None], axis=2).min(1) > step * .45]
    P2 = np.vstack([P, g]) if len(g) else P
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(x) for x in P2], E, [], 1, 1e-7, True)
    v2 = np.array([tuple(x) for x in vo])
    if hole is not None:
        mid = np.array([v2[list(x)].mean(0) for x in fo])
        fo = [x for x, w in zip(fo, inside(mid, hin)) if not w]
    where = {j: q for q, i in enumerate(ids) for j in i}
    top = np.full(len(v2), h)
    if dome:
        c, R = o.mean(0), np.linalg.norm(o - o.mean(0), axis=1).max()
        top = h + dome * np.clip(1 - (np.linalg.norm(v2 - c, axis=1) / R) ** 2, 0, 1)
    v, f = [S(v2, top)], [tuple(x) for x in fo]
    n0 = len(v2)
    uv = [v2]
    for loop, first in ((o, 0),) + (((ho, k),) if hole is not None else ()):
        kk = len(loop)
        v += [S(loop, h * .45), S(loop, -.006)]
        uv += [loop, loop]
        for j in range(kk):
            j2 = (j + 1) % kk
            a, b = where[first + j], where[first + j2]
            q = [(a, n0 + j, n0 + j2, b), (n0 + j, n0 + kk + j, n0 + kk + j2, n0 + j2)]
            f += [x[::-1] for x in q] if first else q
        n0 += 2 * kk
    g = Geo(np.vstack(v), f, mat=mat, sharp=50)
    # Face outwards, whichever way S lays the plane.
    t = f[0]
    if np.dot(np.cross(g.v[t[1]] - g.v[t[0]], g.v[t[2]] - g.v[t[0]]), (S(v2[list(t)], .05) - S(v2[list(t)], 0)).mean(0)) < 0:
        g.f = [x[::-1] for x in g.f]
    uv = np.vstack(uv)
    g.p0 = np.stack([uv[:, 0], np.zeros(len(uv)), uv[:, 1]], 1)
    return g.paint(col).surface('smooth')


class Cast:
    """Drops points onto a mesh along a direction, and lifts them by h along its smooth normal."""

    def __init__(s, g):
        s.v, s.f, s.n = g.v.copy(), list(g.f), g.normals()
        s.t = BVHTree.FromPolygons([tuple(p) for p in s.v], s.f)

    def hit(s, p, d, far=3.0):
        p, d = np.asarray(p, float), unit(d)
        loc, no, i, _ = s.t.ray_cast(Vector(p - d * far * .5), Vector(d), far)
        if loc is None:
            loc, no, i, _ = s.t.find_nearest(Vector(p))
        q = list(s.f[i])
        w = 1 / (np.linalg.norm(s.v[q] - np.array(loc), axis=1) + 1e-5)
        return np.array(loc), unit((s.n[q] * w[:, None]).sum(0))

    def near(s, p, h=0.0):
        loc, no, i, _ = s.t.find_nearest(Vector(p))
        q = list(s.f[i])
        w = 1 / (np.linalg.norm(s.v[q] - np.array(loc), axis=1) + 1e-5)
        return np.array(loc) + unit((s.n[q] * w[:, None]).sum(0)) * h

    def plane(s, o, u, v, d):
        """S(uv, h) for a flat drawing at o with axes u and v, thrown along d."""
        o, u, v = (np.asarray(x, float) for x in (o, u, v))

        def S(uv, h=0.0):
            uv = np.atleast_2d(uv)
            h = np.broadcast_to(h, len(uv))
            out = []
            for (a, b), q in zip(uv, h):
                x, n = s.hit(o + u * a + v * b, d)
                out.append(x + n * q)
            return np.array(out)
        return S


def crisp(g, fn, c, soft=.0065):
    """Paint c where fn(v) > 0 with a clean border: vertices beside it slide onto the line, and the faces part there."""
    f = fn(g.v)
    e = 1e-4
    gr = np.stack([(fn(g.v + d) - fn(g.v - d)) / (2 * e) for d in np.eye(3) * e], 1)
    n = g.normals()
    gr -= n * (gr * n).sum(1)[:, None]
    st = f / np.maximum((gr ** 2).sum(1), .05)
    near = np.linalg.norm(gr * st[:, None], axis=1) < soft
    g.v[near] -= (gr * st[:, None])[near]
    f = np.where(near, 0, f)
    on = [f[list(q)].sum() > 0 for q in g.f]
    ids, extra = {}, []
    for k, q in enumerate(g.f):
        if on[k]:
            for i in q:
                if i not in ids:
                    ids[i] = len(g.v) + len(extra)
                    extra.append(i)
    base = {i for k, q in enumerate(g.f) if not on[k] for i in q}
    keep = np.array(sorted(base))
    p0 = g._p0()
    remap = {i: j for j, i in enumerate(keep)}
    ex = {i: len(keep) + j for j, i in enumerate(extra)}
    col = np.vstack([g.col[keep], np.tile([*rgb(c), 1], (len(extra), 1))])
    g.f = [tuple((ex if on[k] else remap)[i] for i in q) for k, q in enumerate(g.f)]
    g.p0 = np.vstack([p0[keep], p0[extra]])
    g.v = np.vstack([g.v[keep], g.v[extra]])
    g.col = col
    g.sharp = 180
    return g


def tidy(g):
    return g.surface('smooth')


def bead(path, r, col, res=3, sides=7, mat='cloth'):
    return tidy(tube(path, r, sides=sides, res=res, sharp=180).paint(col).use(mat))


def hoop(path, w, t, col, mat='cloth', res=1):
    """Closed band through the points, w wide (up) and t thick, with rounded edges."""
    p = rounded3(path, res)
    n = len(p)
    c = p.mean(0)
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False) + np.pi / 6
    sec = np.stack([np.sign(np.cos(a)) * abs(np.cos(a)) ** .6 * t, np.sign(np.sin(a)) * abs(np.sin(a)) ** .6 * w / 2], 1)
    tt = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    ax = unit(sum(np.cross(p[i] - c, p[(i + 1) % n] - c) for i in range(n)))
    v, f, k = [], [], len(sec)
    for i in range(n):
        o = unit(np.cross(unit(tt[i]), ax))
        v += [p[i] + o * x + ax * y for x, y in sec]
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k))
    g = Geo(np.array(v), f, sharp=60)
    vol = sum(np.dot(g.v[q[0]] - c, np.cross(g.v[q[1]] - c, g.v[q[2]] - c) + np.cross(g.v[q[2]] - c, g.v[q[3]] - c)) for q in f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return tidy(g.paint(col).use(mat))


def rounded3(o, res):
    o = np.asarray(o, float)
    n = len(o)
    return o if res < 2 else spline(np.vstack([o[-2:], o, o[:3]]), res)[2 * res:(2 + n) * res]


def lock(path, w, t, c0, c1, n=(0, 0, 1), mid=None, sides=8, res=3, prof=(.55, 1, .92, .6, 0), mat='skin'):
    """One sculpted tuft: a smooth lens-shaped lock along the path, sharp at the end. n: its upper side."""
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    sec = np.stack([np.cos(a), np.where(np.sin(a) > 0, 1.0, .7) * np.sin(a) * (1 - .25 * np.abs(np.cos(a)))], 1)
    g = tube(path, [(w / 2 * q, t / 2 * q) for q in pr], section=sec, res=res, up=n, sharp=180)
    s = np.array([np.argmin(np.linalg.norm(spline(path, 8) - p, axis=1)) for p in g.v]) / (8 * (len(path) - 1))
    if mid:
        g.col[:, :3] = np.where((s < .5)[:, None], mix(c0, mid, smoothstep(s, 0, .5)), mix(mid, c1, smoothstep(s, .5, 1)))
    else:
        g.col[:, :3] = mix(c0, c1, smoothstep(s, .05, .95))
    return tidy(g.use(mat, 180))


def curve(p, d, n, L, lift=0.0, side=0.0, k=5):
    """Points of a lock: from p along d, bending away along n by lift and sideways."""
    d, n = unit(d), unit(n)
    s = np.cross(d, n)
    t = np.linspace(0, 1, k)[:, None]
    return np.asarray(p, float) + d * L * t + n * lift * L * t ** 2 + s * side * L * t ** 2


def sweep(path, r, cols, cuts=(), n=22, sides=24, up=(0, 0, 1), section=None, mat='cloth', eps=.006, round_ends=True):
    """A smooth tube in even colour bands: cols[i] lies between cuts[i-1] and cuts[i] (0..1 along the length). A colour may be a pair
    (from, to). Two close rows stand at every border, so that it is crisp without a break in the shading."""
    path = np.asarray(path, float)
    rr = np.asarray(r, float)
    rr = np.stack([rr, rr], 1) if rr.ndim == 1 else rr
    P, R = spline(path, 24), np.maximum(spline(rr, 24), 0)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L, d = d[-1], d / d[-1]
    e = eps / L
    cuts = list(cuts)
    ts = [t for t in np.linspace(0, 1, n) if all(abs(t - c) > .35 / n for c in cuts)]
    ts = np.array(sorted(ts + [c + s * e for c in cuts for s in (-1, 1)]))
    at = lambda Q: np.stack([np.interp(ts, d, Q[:, j]) for j in range(Q.shape[1])], 1)
    p, q = at(P), at(R)
    q[q.max(1) < 1e-4] = 0
    g = tube(p, q, sides=sides, res=1, up=up, section=section, cap='round' if round_ends else 'flat', sharp=180 if round_ends else 50)
    k = sides if section is None else len(section)
    tip = q.max(1) < 1e-4
    row = []
    if round_ends and not tip[0]:
        row += [0] * (3 * k)
    for i in range(len(ts)):
        row += [i] * (1 if tip[i] else k)
    if round_ends and not tip[-1]:
        row += [len(ts) - 1] * (3 * k)
    row += [0] * (0 if tip[0] else 1) + [len(ts) - 1] * (0 if tip[-1] else 1)
    row = np.array(row)
    b = [0, *cuts, 1]
    c = []
    for t in ts:
        i = int(np.searchsorted(cuts, t))
        q_ = cols[i]
        c.append(rgb(q_) if isinstance(q_, str) else mix(q_[0], q_[1], np.clip((t - b[i]) / (b[i + 1] - b[i]), 0, 1)))
    g.col[:, :3] = np.array(c)[row]
    g.t = ts[row]                              # where along the length every vertex lies
    return tidy(g.use(mat))


def band(w, t, k=4):
    """Section of a ribbon: w wide, t thick, with round edges. (side, up) as tube() wants it."""
    a = np.linspace(-np.pi / 2, np.pi / 2, k)
    x = np.linspace(-1, 1, 5)[1:-1]
    r = np.stack([w / 2 - t / 2 + np.cos(a) * t / 2, np.sin(a) * t / 2], 1)
    return np.vstack([r, np.stack([-x * (w / 2 - t / 2), np.full(3, t / 2)], 1), -r, np.stack([x * (w / 2 - t / 2), np.full(3, -t / 2)], 1)])


def loop3(c, a, b, n=32):
    """Points of an ellipse round c with half axes a and b."""
    return np.array([np.asarray(c, float) + np.asarray(a, float) * math.cos(t) + np.asarray(b, float) * math.sin(t) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])


def girdle(C, c, a, b, w, t, col, n=44, lift=0.0, mat='cloth'):
    """A closed band that hugs a body: rays from outside towards c in the plane of a and b."""
    P = []
    for q in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = unit(a) * math.cos(q) + unit(b) * math.sin(q)
        x, _ = C.hit(np.asarray(c, float), -d, 2.4)
        P.append(x + d * lift)
    P = np.array(P)
    for _ in range(3):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    return hoop(P, w, t, col, mat=mat)


def cloud(balls, c0, c1, n=1500):
    """One round puff of smoke, melted from balls, light on top. Solid, so that it shades like the figure itself."""
    g = fuse([ball(r, 24, 16).move(*p) for p, r in balls], voxel=max(r for _, r in balls) * .13, smooth=3, tris=n)
    return tidy(g.grad(c0, c1, 'z').use('cloth'))


def slab(P, us, vs, t, col=None, mat='cloth', edge=.16, col2=None):
    """A soft plate over the surface P(u, v) -> point, thick in the middle, rounded to nothing at its rim. us and vs: grid lines in
    0..1. col(u, v) -> linear rgb; col2 for the other side. Good for cloth wings, collars, feathers and fan leaves."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    nu, nv = len(us), len(vs)
    X = np.array([[P(u, v) for v in vs] for u in us])
    e = 1e-3
    N = np.zeros_like(X)
    for i, u in enumerate(us):
        for j, v in enumerate(vs):
            a = np.asarray(P(min(u + e, 1), v)) - P(max(u - e, 0), v)
            b = np.asarray(P(u, min(v + e, 1))) - P(u, max(v - e, 0))
            N[i, j] = unit(np.cross(a, b))
    h = lambda q: np.clip(1 - (1 - np.clip(np.minimum(q, 1 - q) / edge, 0, 1)) ** 2, 0, 1) ** .5
    H = np.outer(h(us), h(vs))[..., None] * t / 2
    top, bot = X + N * H, X - N * H
    ij = lambda i, j: i * nv + j
    rim = [(i, j) for i in range(nu) for j in range(nv) if i in (0, nu - 1) or j in (0, nv - 1)]
    idx = {}
    v = list(top.reshape(-1, 3))
    for i in range(nu):
        for j in range(nv):
            if (i, j) in rim:
                idx[i, j] = ij(i, j)
            else:
                idx[i, j] = len(v)
                v.append(bot[i, j])
    f = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            f.append((ij(i, j), ij(i + 1, j), ij(i + 1, j + 1), ij(i, j + 1)))
            f.append((idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]))
    g = Geo(np.array(v), f, mat=mat, sharp=180)
    if col is not None:
        for i, u in enumerate(us):
            for j, w in enumerate(vs):
                g.col[idx[i, j], :3] = rgb((col2 or col)(u, w))
                g.col[ij(i, j), :3] = rgb(col(u, w))
    uv = np.zeros((len(v), 2))
    for i, u in enumerate(us):
        for j, w in enumerate(vs):
            uv[ij(i, j)] = uv[idx[i, j]] = (u, w)
    g.uv = uv                                  # where on the surface every vertex lies
    g.p0 = np.array([[a, 0, b] for a in us for b in vs] + [[0, 0, 0]] * (len(v) - nu * nv), float)
    return tidy(g)


def lines(n, cuts=(), e=.012):
    """n even grid lines in 0..1, and a close pair at every colour border."""
    q = [t for t in np.linspace(0, 1, n) if all(abs(t - c) > .4 / n for c in cuts)]
    return np.array(sorted(q + [c + s * e for c in cuts for s in (-1, 1)]))


def given(g, names, W):
    """Skin weights that are already known: one row for every bone."""
    g.w = ('given', list(names), np.asarray(W, float))
    return g


_old_weights = Monster._weights


def _weights(s, g):
    if g.w[0] != 'given':
        return _old_weights(s, g)
    W = g.w[2]
    return {n: W[i] for i, n in enumerate(g.w[1])}


Monster._weights = _weights


def along_chain(t, n):
    """Weights of n equal bones for points at t = 0..1 along a chain: each bone hands over softly to the next."""
    x = np.clip(np.asarray(t, float), 0, 1) * n - .5
    return np.array([np.clip(1 - np.abs(np.clip(x, 0, n - 1) - i), 0, 1) for i in range(n)])


def where_on(path, v, k=24):
    """Where along the curve (0..1 of its length) the points v lie."""
    P = spline(np.asarray(path, float), k)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / 1
    i = np.array([np.argmin(((P - q) ** 2).sum(1)) for q in v])
    return d[i] / d[-1]

m = Monster('corvaine', 'Corvaine, Raven Regent', deck='Shadow', role='ace', attribute='DARK', type='Winged Beast', level=7,
            atk=2600, defense=2300, accent='#b69cff', range='ranged',
            lore='He was asked to mind the throne for a single night, and that night has not yet ended. '
                 'Every letter of protest sent to him has come back folded in the shape of a raven.')

# ================================================================ skeleton

DROP = math.radians(14)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.33, -.05, 2.23)
UA, FA = .47, .46
W = UA + FA
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.17, 2.70)
hp = lambda x, y, z: HC + V(x, y, z)
LX = .22

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .03, 1.32), (0, .03, 1.52), 'root')
m.bone('waist', (0, .03, 1.52), (0, .02, 1.82), 'hips')
m.bone('chest', (0, .02, 1.82), (0, -.02, 2.30), 'waist')
m.bone('neck', (0, -.02, 2.30), (0, -.10, 2.52), 'chest')
m.bone('head', (0, -.10, 2.52), (0, -.10, 2.95), 'neck')
m.bone('collar', (0, .16, 2.36), (0, .34, 2.86), 'chest')
m.bone('clav.L', (.08, -.03, 2.26), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(W)), 'arm1.L')
m.bone('hand.L', tuple(ap(W)), tuple(ap(W + .10)), 'arm2.L')
m.bone('fing.L', tuple(ap(W + .10)), tuple(ap(W + .26)), 'hand.L')
m.bone('leg1.L', (.17, .03, 1.32), (LX, -.05, .74), 'hips')
m.bone('leg2.L', (LX, -.05, .74), (LX, .08, .20), 'leg1.L')
m.bone('foot.L', (LX, .08, .20), (LX, -.20, .06), 'leg2.L')
m.mirror_bones()
CR = m.chain('crest', [hp(0, .10, .16), hp(0, .34, .20), hp(0, .58, .14)], 'head')
TABP = [(0, -.31, 1.44), (0, -.46, 1.08), (0, -.54, .74), (0, -.58, .42)]
TAB = m.chain('tab', TABP, 'hips')

# The cloak is one surface: angle a in degrees round the body (0 at the back), s from the neck (0) to the hem (1).
_s = V(0, .10, .25, .50, .75, 1)
_rx, _ry, _z = V(.25, .50, .60, .68, .80, .96), V(.19, .34, .42, .52, .68, .92), V(2.45, 2.37, 2.04, 1.46, .90, .34)
_pr = spline(np.stack([_s, _rx, _ry, _z], 1), 12)


def cloak(a, s, h=0.0):
    """A point of the cloak, h outside it. It is longer behind, and its folds deepen towards the hem."""
    rx, ry, z = (np.interp(s, _pr[:, 0], _pr[:, k]) for k in (1, 2, 3))
    if s > 1:
        rx, ry, z = rx + (s - 1) * .5, ry + (s - 1) * .7, z - (s - 1) * 1.6
    t = math.radians(a)
    b = max(math.cos(t), 0) ** 2 * max(s - .55, 0) ** 1.5
    f = .035 * math.cos(math.radians(a) * 7) * max(s - .2, 0)
    return V(math.sin(t) * (rx + f + h), math.cos(t) * (ry + f + h + b * 1.15), max(z - b * .22, .05) + h * .3)


ANG = [-114, -76, -38, 0, 38, 76, 114]
SEG = [.10, .33, .56, .79, 1.03]
CLK = [m.chain(f'cl{i}_', [tuple(cloak(a, s)) for s in SEG], 'chest') for i, a in enumerate(ANG)]
CN = ['chest'] + [b for c in CLK for b in c]


def cloaked(g, a, s):
    """Skin weights on the cloak from each vertex's own angle and height."""
    a, s = np.asarray(a, float), np.asarray(s, float)
    x = np.clip((a - ANG[0]) / 38, 0, 6)
    W_ = [np.clip(1 - s / .14, 0, 1)]
    L_ = along_chain((s - SEG[0]) / (SEG[-1] - SEG[0]), 4) * (1 - W_[0])
    for i in range(7):
        k = np.clip(1 - np.abs(x - i), 0, 1)
        W_ += [k * L_[j] for j in range(4)]
    W_ = np.array(W_)
    return given(g, CN, W_ / W_.sum(0))


# The war fan lies in the right hand: its middle runs along the fingers, its face is the back of the hand.
NL, STEP_ = 11, 13.5
HR = V(-1, 1, 1)
FO, FX_, FN = ap(W + .115, 0, -.02) * HR, AD * HR, AN * HR     # rivet, middle line, face
FY_ = np.cross(FN, FX_)
FAN = []
for i in range(NL):
    a = math.radians((i - 5) * STEP_)
    d = FX_ * math.cos(a) + FY_ * math.sin(a)
    m.bone(f'leaf{i}', tuple(FO), tuple(FO + d * .5), 'hand.R')
    FAN.append((f'leaf{i}', d, np.cross(FN, d)))

HOME = V(0, 0, 1.4)
FXP = {}


def fxbone(n):
    """Effects are modelled far from the body and from each other, or they would bake shadow on it. The stance brings their bones home."""
    i = len(FXP)
    FXP[n] = V((i % 9 - 4) * 5, 12 + 5 * (i // 9), 1.0)
    m.bone(n, tuple(FXP[n]), tuple(FXP[n] + (0, -1, 0)), 'root')
    return n


RV = [fxbone(f'fx_r{i}') for i in range(12)]
WALL = [fxbone(f'fx_w{i}') for i in range(14)]
for n in ('fx_moon', 'fx_mrim', 'fx_mtail', 'fx_sweep', 'fx_gust', 'fx_star', 'fx_shock', 'fx_plumeA', 'fx_plumeB', 'fx_halo', 'fx_halo2', 'fx_flare', 'fx_disc'):
    fxbone(n)

# ================================================================ feathers

TILE = lambda v: .66 + .34 * math.sin(min(v / .55, 1) * math.pi / 2)
BLADE = lambda v: (.45 + .55 * math.sin(min(v / .60, 1) * math.pi / 2)) * (1 - .22 * max((v - .60) / .40, 0) ** 2)


def tip(u, v, k):
    """Each line along a feather ends on one round curve, so tips and their light rims are true arcs. k: how long the round part is."""
    return v * (1 - k * (1 - math.sqrt(max(1 - abs(2 * u - 1) ** 2.6, 0))))


def fcol(root, mid, tip, rim=LILAC, shaft=LILAC, re=.80, tipband=.915, sh=.055, sv=.86):
    """Colours of one feather: a smooth run from root to tip, a clean light rim and shaft."""
    def c(u, v):
        x = abs(2 * u - 1)
        if x > re or v > tipband:
            return rgb(rim)
        if x < sh and v < sv and shaft:
            return rgb(shaft)
        k = mix(root, mid, V(smoothstep(v, 0, .5)))[0] if v < .5 else mix(mid, tip, V(smoothstep(v, .5, tipband)))[0]
        return k
    return c


FU = np.array([0, .030, .088, .116, .280, .455, .480, .520, .545, .720, .884, .912, .970, 1])
FV = np.array([0, .28, .60, .85, .905, .925, 1])
FULOW = np.array([0, .035, .088, .116, .5, .884, .912, .965, 1])
FVLOW = np.array([0, .35, .75, .905, .925, 1])


def plume(P0, d, n, L, w, col, col2=None, bend=.0, curl=.0, shape=BLADE, t=.022, k=.34, us=None, vs=None, bulge=.10, mat='skin', ridge=0.0):
    """One free feather from P0 along d, its face towards n; bend lifts the tip towards n, curl bends it sideways."""
    d, n = unit(d), np.asarray(n, float)
    n = unit(n - d * (n @ d))
    s = np.cross(d, n)

    def P(u, v):
        x, v = 2 * u - 1, tip(u, v, k)
        ww = w / 2 * shape(v)
        return P0 + d * v * L + s * (x * ww + curl * L * v * v) + n * (bend * L * v * v + bulge * ww * (1 - x * x))
    return slab(P, FU if us is None else us, FV if vs is None else vs, t, col, mat, .12, col2)


# ================================================================ gown

GB = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R']
parts = [tube([(0, .05, .40), (0, .04, .70), (0, .035, 1.02), (0, .03, 1.32), (0, .03, 1.52), (0, .02, 1.78), (0, -.02, 2.06), (0, -.04, 2.24), (0, -.05, 2.38), (0, -.06, 2.46)],
              [(.47, .43), (.42, .38), (.36, .32), (.295, .25), (.235, .195), (.27, .21), (.335, .24), (.30, .21), (.17, .15), (.13, .125)], sides=46, res=5, cap='flat')]
for q in (1, -1):
    parts.append(tube([V(q * .12, -.05, 2.23), V(q, 1, 1) * SH, V(q, 1, 1) * ap(.16)], [.13, .145, .125], sides=28, res=5))
gown = fuse(parts, voxel=.026, smooth=6, tris=4800).use('cloth')
gown.grad(NIGHT, VIO, 'z', .5, 2.3)
m.add(tidy(gown), bones=GB, power=4)
C = Cast(gown)
for z, w, t, c, l in ((.425, .060, .018, GOLD, .004), (.500, .022, .016, VERM, .004)):
    m.add(girdle(C, (0, .04, z), (1, 0, 0), (0, 1, 0), w, t, c, n=40, lift=l), bones=GB, power=4)
# Sash and clasp.
for z, w, t, c, l in ((1.53, .235, .020, VERM, .010), (1.53, .050, .016, GOLD, .028), (1.640, .026, .018, GOLD, .014), (1.420, .026, .018, GOLD, .014)):
    m.add(girdle(C, (0, .03, z), (1, 0, 0), (0, 1, 0), w, t, c, n=36, lift=l), bones=['hips', 'waist'], power=5)


def moon(r, a=0.0, k=9):
    """A plump crescent."""
    t = np.radians(np.linspace(-122, 122, 2 * k - 1))
    o = np.stack([np.cos(t), np.sin(t)], 1)
    c = np.stack([np.cos(t[::-1]) * .80 - .33, np.sin(t[::-1]) * .87], 1)[1:-1]
    p = np.vstack([o, c]) * r
    a = math.radians(a)
    return np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1)


def jewel(p, n, r, bone, up=(0, 0, 1)):
    """A round polished gem in a gold setting."""
    m.add(tidy(lathe([(0, -.02), (r * 1.30, -.02), (r * 1.38, .004), (r * 1.25, r * .30), (r * 1.02, r * .34), (r * .95, r * .18), (0, r * .18)], 32, 1, sharp=180).aim(p, n, up).paint(GOLD).use('metal')), bone)
    m.add(ball((r * .98, r * .98, r * .55), 26, 14).move(0, 0, r * .18).aim(p, n, up).grad(VERM3, VERM2, 'z').use('bone').surface('smooth'), bone)


fp, fn = C.hit((0, 0, 1.53), (0, 1, 0))
jewel(fp + fn * .045, fn, .075, 'waist')
# The crossed collar of the gown, with a paper lining.
for q, l0 in ((-1, 0), (1, .010)):
    for l, w, c, dx in ((.012, .085, PAPER, -.040), (.024, .080, VERM, 0)):
        Q = []
        for z in np.linspace(2.36, 1.66, 10):
            x = max(.30 * (z - 1.84), -.10) + dx * smoothstep(z, 1.9, 2.0)
            p, n = C.hit((q * x, 0, z), (0, 1, 0), 1.6)
            Q.append(p + n * (l + l0))
        m.add(sweep(Q, [1] * len(Q), [c], n=20, section=band(w, .022), up=(0, -1, .3), round_ends=False), bones=GB, power=4)
# A long panel hangs before the gown.
tp = spline(np.array(TABP), 8)


def panel(u, v):
    i = v * (len(tp) - 1)
    p = np.array([np.interp(i, range(len(tp)), tp[:, k]) for k in range(3)])
    w = .125 + .045 * v
    x = 2 * u - 1
    return p + V(x * w, .05 * x * x - .012, (.10 * (1 - abs(x)) * -1 if v > .98 else 0))


g = slab(panel, lines(9, (.09, .16, .84, .91), .010), lines(14, (.93, .965), .006), .026, lambda u, v: GOLD if .09 < u < .16 or .84 < u < .91 or .93 < v < .965 else (VERM3 if v < .1 else VERM), edge=.10)
m.add(given(g, ['hips'] + TAB, np.vstack([np.clip(1 - g.uv[:, 1] / .12, 0, 1), along_chain(g.uv[:, 1], 3) * (1 - np.clip(1 - g.uv[:, 1] / .12, 0, 1))])))
for v, r in ((.36, .072), (.58, .085), (.79, .072)):
    def Sp(uv, h=0.0, v=v):
        uv = np.atleast_2d(uv)
        h = np.broadcast_to(h, len(uv))
        return np.array([panel(.5 + x / (2 * (.125 + .045 * v)), min(max(v - y / 1.02, 0), .97)) + V(0, -.013 - k, 0) for (x, y), k in zip(uv, h)])
    k = ('tab1', 'tab2', 'tab3')[int(v * 3)]
    m.add(patch(moon(r, 90 if r > .08 else -90), Sp, .003, .03, .003, col=PAPER), k)

# ================================================================ legs

shin = sweep([(LX, -.03, .66), (LX, .02, .44), (LX, .07, .24), (LX, .06, .14)], [.10, .080, .062, .064], [NIGHT2, GOLD, NIGHT2, GOLD, GOLD2], (.32, .38, .56, .62), n=16, sides=22, up=(0, 1, 0), mat='bone')
m.add(shin, bones=['leg1.L', 'leg2.L'], power=6, mirror=True)
toes = [ball((.078, .085, .072)).move(LX, .05, .10)]
TOE = ((-.105, -.225), (0, -.285), (.110, -.225))
for x, y in TOE:
    toes.append(tube([(LX, .03, .09), (LX + x * .5, y * .45, .078), (LX + x, y, .052)], [.056, .048, .040], sides=18, res=5))
toes.append(tube([(LX, .06, .09), (LX, .16, .07), (LX, .22, .05)], [.052, .042, .036], sides=18, res=5))
foot = fuse(toes, voxel=.0155, smooth=4, tris=1700)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .004)
m.add(tidy(foot.grad(GOLD3, GOLD, 'z', .0, .13).use('bone')), 'foot.L', mirror=True)
for x, y in TOE + ((0, .225),):
    d = unit((x, y, 0))
    p = V(LX + x, y, .055)
    m.add(tidy(tube([p - d * .02, p + d * .045 + (0, 0, .012), p + d * .105 - (0, 0, .040)], [.036, .029, .004], sides=10, res=2, sharp=180).paint(INK).tint(VIO2, lambda v, n: smoothstep(n[:, 2], .3, 1) * .6).use('bone')), 'foot.L', mirror=True)

# ================================================================ cloak

NIN, NOUT = 27, 11
A0 = 126                                       # it stands open in front
us, vs = np.linspace(0, 1, NIN), np.linspace(0, 1, NOUT)
g = slab(lambda u, v: cloak((u - .5) * 2 * A0, v * 1.0), us, vs, .030, lambda u, v: mix(NIGHT, VIO, V(v))[0], 'cloth', .06, lambda u, v: mix(VERM3, VERM, V(smoothstep(v, 0, .7)))[0])
# Which side is which? The lining must look inwards.
i0 = NIN // 2 * NOUT + 4
if (g.v[i0] - V(0, 0, g.v[i0][2])) @ g.normals()[i0] < 0:
    g = slab(lambda u, v: cloak((.5 - u) * 2 * A0, v * 1.0), us, vs, .030, lambda u, v: mix(NIGHT, VIO, V(v))[0], 'cloth', .06, lambda u, v: mix(VERM3, VERM, V(smoothstep(v, 0, .7)))[0])
    g.uv[:, 0] = 1 - g.uv[:, 0]
m.add(cloaked(g, (g.uv[:, 0] - .5) * 2 * A0, g.uv[:, 1]))

ROWS = [                                       # top of the row, its length, feathers, colours; drawn from the hem upwards
    (.66, .40, 11, (NIGHT, NIGHT2, VIO)), (.47, .37, 10, (NIGHT, NIGHT2, BLUE)), (.29, .34, 9, (NIGHT, NIGHT2, VIO)), (.135, .30, 8, (NIGHT, NIGHT2, BLUE)), (.015, .235, 7, (NIGHT2, VIO, VIO2))]
for k, (s0, ds, n, cc) in enumerate(ROWS):
    span = 2 * A0 - 6
    da = span / n
    for i in range(n):
        a0 = -span / 2 + da * (i + .5)
        L = ds * (1 + (.16 * math.cos(math.radians(a0)) ** 2 if k == 0 else 0))
        lay = .024 + .017 * k + (.012 if i % 2 else 0)

        def P(u, v, a0=a0, s0=s0, L=L, da=da, lay=lay):
            x, v = 2 * u - 1, tip(u, v, .26)
            return cloak(a0 - x * da * .64 * TILE(v), s0 + v * L, lay + .030 * (1 - x * x) + .030 * v * v)
        c = fcol(*cc)
        g = slab(P, FU, FV, .026, c, 'skin', .12)
        ve = np.array([tip(u, v, .26) for u, v in g.uv])
        a = a0 - (2 * g.uv[:, 0] - 1) * da * .64 * np.array([TILE(v) for v in ve])
        m.add(cloaked(g, a, s0 + ve * L))
# Gold clasps at both ends of the neck, a chain of plates between them, and a gem.
for q in (1, -1):
    p = cloak(q * 118, .11, .06)
    jewel(p, unit(V(q * .45, -1, .35)), .062, 'chest')
Q = [V(-.36, -.24, 2.33), V(-.21, -.335, 2.20), V(0, -.375, 2.13), V(.21, -.335, 2.20), V(.36, -.24, 2.33)]
Qs = spline(np.array(Q), 8)
for i in range(1, len(Qs) - 1, 3):
    m.add(tidy(ball((.036, .020, .026), 14, 8).aim(Qs[i] + V(0, -.012, 0), (0, 0, 1), (0, -1, 0)).paint(GOLD).use('metal')), 'chest')
m.add(bead(Qs[::3], .010, GOLD2, 3, 8, 'metal'), 'chest')

# ================================================================ pauldrons: three gold plates a side, one over the other

for i in range(3):
    def P(u, v, i=i):
        x, y = 2 * u - 1, v
        r = .300 + .040 * i
        th = math.radians(8 + 62 * y)                              # from the top of the shoulder outwards and down
        ph = x * (.98 - .10 * i)
        c = V(.36, .005, 2.225 - .050 * i)
        w_ = math.sqrt(max(1 - max(y - .55, 0) ** 2 * 2.2, 0))
        return c + V(math.sin(th) * math.cos(ph * w_) * r * 1.18, math.sin(ph * w_) * r * 1.12, math.cos(th) * r * (1 - .20 * x * x) + .018)
    g = slab(P, lines(9, (.08, .92), .010), lines(7, (.86,), .012), .030, lambda u, v: GOLD if v > .86 or min(u, 1 - u) < .08 else mix(NIGHT2, VIO2, V(smoothstep(v, .1, .85)))[0], 'bone', .10)
    m.add(g, 'clav.L', mirror=True)
for q, b in ((1, 'clav.L'), (-1, 'clav.R')):
    jewel(V(q * .425, .005, 2.535), (q * .25, 0, 1), .050, b, (0, 1, 0))

# ================================================================ the high collar: a wheel of standing feathers

NC = 13
for lay in (0, 1):
    n = NC if lay == 0 else NC - 1
    for i in range(n):
        x = (i - (n - 1) / 2) / ((NC - 1) / 2)
        a = x * 112
        t = math.radians(a)
        p = V(math.sin(t) * .245, math.cos(t) * .195, 2.40 - .02 * abs(x))
        o = V(math.sin(t), math.cos(t) * .8, 0)
        d = unit(o * (.55 + .16 * lay) + V(0, .10, 1.0 - .28 * abs(x) ** 2))
        L = (.80, .62)[lay] * (1 - .30 * abs(x) ** 2.2)
        c = fcol(NIGHT2, VIO, VIO2, GOLD if lay == 0 else LILAC, GOLD if lay == 0 else LILAC)
        inn = fcol(VERM3, VERM, VERM2, GOLD, GOLD)
        g = plume(p + o * .03 * lay, d, o, L, .215, c, inn if lay == 0 else c, bend=-.10, shape=BLADE, t=.024, us=FULOW if lay else FU, vs=FV, bulge=-.10)
        m.add(g, bones=['chest', 'collar'], power=3)

# ================================================================ arms

sl = tube([ap(.02), ap(.22), ap(.44), ap(.62), ap(.77)], [(.128, .128), (.128, .125), (.130, .130), (.150, .170), (.165, .225)], sides=30, res=5, cap='none', sharp=180)
ax = (sl.v - SH) @ AD
sl.col[:, :3] = mix(NIGHT2, VIO2, smoothstep(ax, .1, .75))
slin = tube([ap(.40), ap(.62), ap(.768)], [(.110, .110), (.135, .155), (.152, .212)], sides=30, res=4, cap='none', sharp=180).paint(VERM)
slin.f = [q[::-1] for q in slin.f]
AB = ['arm1.L', 'arm2.L']
m.add(tidy(sl.use('cloth')), bones=AB, power=6, mirror=True)
m.add(tidy(slin.use('cloth')), bones=AB, power=6, mirror=True)
for x, r1, r2, w, c in ((.770, .162, .222, .044, GOLD), (.715, .160, .204, .016, LILAC)):
    m.add(hoop([ap(x) + V(0, 1, 0) * math.cos(a) * r1 + AN * math.sin(a) * r2 for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)], w, .014, c), 'arm2.L', mirror=True)
fore = sweep([ap(.58), ap(.72), ap(.84), ap(W + .01)], [.082, .078, .066, .060], [NIGHT, GOLD, NIGHT2, GOLD, NIGHT2], (.42, .50, .72, .80), n=12, sides=22, mat='bone')
m.add(fore, 'arm2.L', mirror=True)


def talon(curls, thumb):
    """A long dark hand with gold claws. curls: bend of each finger, thumb: bend of the thumb, in degrees."""
    h = [ball((.082, .070, .044), 24, 16)]
    h[0].v = np.array([ap(W + .060 + p[0], p[1], p[2]) for p in h[0].v])
    h.append(tube([ap(W - .03), ap(W + .05)], [.056, .052], sides=20))
    ends = []

    def finger(p, a, L, r, c):
        p, d = np.array(p, float), 0.0
        pts = [p.copy()]
        for i in range(3):
            d += math.radians(c) / 2.4
            p = p + V(math.cos(d) * math.cos(a), math.sin(a), -math.sin(d)) * L / 3
            pts.append(p.copy())
        h.append(tube([ap(*q) for q in pts], [r, r * 1.02, r * .92, r * .78], sides=16, res=5))
        e = [ap(*q) for q in pts]
        ends.append((e[-1], unit(e[-1] - e[-2]), r * .80))
    for (y, a, L), c in zip(((-.046, -.16, .175), (0, 0, .200), (.044, .16, .170)), curls):
        finger((W + .105, y, 0), a, L, .0265, c)
    finger((W + .040, -.060, -.008), -.95, .135, .027, thumb)
    g = fuse(h, voxel=.0118, smooth=4, tris=1600).paint(NIGHT2)
    g.tint(VIO2, lambda v, n: smoothstep(n @ AN, .1, .95) * .85)
    cl = [tidy(tube([p - d * .035, p + d * .012, p + d * .070 - AN * .014], [r * 1.10, r * 1.02, .003], sides=10, res=2, sharp=180).paint(GOLD).use('metal')) for p, d, r in ends]
    return [tidy(g)] + cl


for g in talon((14, 8, 26), 30):
    m.add(g, bones=['hand.L', 'fing.L'], power=5)
for g in talon((86, 88, 86), 70):
    m.add(g.mirrored(), 'hand.R')

# ================================================================ head

neck = tube([(0, -.04, 2.28), (0, -.07, 2.42), (0, -.12, 2.56), (0, -.15, 2.66)], [.125, .115, .125, .13], sides=26, res=5).grad(NIGHT2, VIO, 'z')
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
skull = fuse([ball((.172, .205, .165), 38, 24).move(*hp(0, .03, .03)), ball((.10, .13, .09), 24, 16).move(*hp(.065, -.05, -.035)), ball((.10, .13, .09), 24, 16).move(*hp(-.065, -.05, -.035)),
              tube([hp(0, -.08, .0), hp(0, -.18, -.015), hp(0, -.24, -.03)], [(.120, .105), (.090, .080), (.062, .058)], sides=26, res=5)], voxel=.0145, smooth=6, tris=4200)
skull.grad(NIGHT, VIO, 'z', HC[2] - .10, HC[2] + .18)
m.add(tidy(skull.use('skin')), 'head')
F = Cast(skull)
# The beak mask of gold: a brow shell that runs out into a long curved bill.
bk = tube([hp(0, -.10, .060), hp(0, -.20, .042), hp(0, -.32, .010), hp(0, -.46, -.045), hp(0, -.565, -.135), hp(0, -.595, -.205)],
          [(.118, .070), (.098, .066), (.074, .060), (.050, .046), (.024, .026), (.003, .003)], sides=30, res=7)
bk.v[:, 0] *= 1 + .10 * smoothstep(bk.v[:, 1], HC[1] - .25, HC[1] - .12)
bk.grad(GOLD2, GOLD, 'z', HC[2] - .12, HC[2] + .08)
lo = tube([hp(0, -.12, -.058), hp(0, -.24, -.058), hp(0, -.36, -.078), hp(0, -.455, -.120)], [(.078, .040), (.062, .034), (.040, .026), (.006, .005)], sides=24, res=6).grad(GOLD3, GOLD2, 'z')
m.add(tidy(bk.use('metal')), 'head')
m.add(tidy(lo.use('metal')), 'head')
BKC = Cast(bk)
Q = [BKC.hit(hp(0, y, .3), (0, 0, -1))[0] for y in np.linspace(-.13, -.545, 9)]
m.add(bead([p + V(0, 0, .002) for p in Q], [.012, .014, .014, .013, .012, .011, .009, .007, .004], VERM, 2, 8, 'bone'), 'head')     # a vermilion line down the bill
for q in (1, -1):
    m.add(tidy(ball((.008, .022, .010), 12, 8).move(*BKC.near(hp(q * .07, -.285, .045), .0)).paint(INK).use('skin')), 'head')

    def E(uv, h=0.0, q=q):                     # the side of the face, seen a little from the front
        uv = np.atleast_2d(uv)
        h = np.broadcast_to(h, len(uv))
        a, d = unit(V(-q * .45, -1, 0)), unit(V(-q, .45, -.10))
        out = []
        for (x, y), k in zip(uv, h):
            p, n = F.hit(HC + V(q * .12, -.070, .036) + a * x + V(0, 0, y), d)
            out.append(p + n * k)
        return np.array(out)
    # The mask spreads round the eye and sweeps back in two wings over the temple.
    rim = rounded([(.075, -.030), (.030, -.062), (-.030, -.058), (-.085, -.030), (-.170, .010), (-.255, .085), (-.150, .070), (-.215, .165), (-.100, .118), (-.020, .092), (.050, .070), (.085, .025)], 4)
    m.add(patch(rim, E, .012, .024, .006, col=GOLD, mat='metal'), 'head')
    eye = rounded([(.050, -.012), (.012, -.030), (-.035, -.022), (-.075, .018), (-.030, .030), (.020, .020)], 5)
    m.add(patch(grow(eye, .012), E, .017, .016, .003, col=INK, mat='skin'), 'head')
    m.add(patch(eye, E, .0215, .014, .002, col='#ffb226', mat='glow:#ffb226', dome=.005), 'head')
    m.add(patch(circle(.0165, (-.004, -.001), 16, .0225), E, .0285, .012, .002, col=INK, mat='bone'), 'head')
    P = E([(.078, .030), (.040, .042), (-.015, .054), (-.080, .066), (-.150, .108)], .020)
    m.add(lock(P, .042, .034, GOLD, GOLD, n=(q, -.6, .6), prof=(.4, 1, 1, .7, 0), mat='metal'), 'head')
# Crown: a gold band and a crescent moon that stands over the brow.
m.add(girdle(F, hp(0, .035, .105), (1, 0, 0), unit((0, 1, .30)), .040, .014, GOLD, n=36, lift=.006, mat='metal'), 'head')
def horned(u, v):
    a, w = math.radians(-128 + 256 * v), .062 * math.sin(math.pi * v) ** .8 + .002
    r = .175 - (u - .5) * 2 * w
    return hp(r * math.sin(a), -.108 + .16 * (1 - math.cos(a)) * .12, .392 - r * math.cos(a))


m.add(slab(horned, np.array([0, .12, .17, .5, .83, .88, 1]), np.sort(np.concatenate([np.linspace(0, 1, 27), [.012, .988]])), .050, lambda u, v: GOLD if abs(2 * u - 1) > .71 else PAPER, 'bone', .30), 'head')
m.add(tidy(tube([hp(0, -.150, .120), hp(0, -.140, .175), hp(0, -.122, .215)], [.030, .022, .030], sides=14, res=4, sharp=180).paint(GOLD).use('metal')), 'head')
p, n = F.hit(hp(0, -.4, .118), (0, 1, 0))
jewel(p + n * .012, unit(V(0, -1, .25)), .030, 'head')
# Crest: long sleek feathers swept back over the skull.
for x, z, y, L, w, c in ((0, .175, .02, .62, .17, 0), (.062, .150, .02, .56, .15, 1), (-.062, .150, .02, .56, .15, 1), (.115, .095, .03, .47, .14, 2), (-.115, .095, .03, .47, .14, 2)):
    g = plume(hp(x, y, z), V(x * 1.7, 1, .34 - c * .10), V(x * 3, -.2, 1), L, w, fcol(NIGHT2, VIO, VIO2), bend=-.16, shape=BLADE, t=.026, bulge=.22)
    m.add(g, bones=['head'] + CR, power=3)

# ================================================================ the war fan, as wide as he is tall

for i, (bn, d, s_) in enumerate(FAN):
    off = FN * (.011 * (i - 5))
    R0, R1 = .52, 1.60
    hw = lambda r: r * math.tan(math.radians(STEP_ / 2)) * 1.16

    def P(u, v, d=d, s_=s_, off=off):
        x = 2 * u - 1
        r = R0 + (R1 - R0) * v * (1 - .12 * v * v * (1 - math.sqrt(max(1 - abs(x) ** 2.6, 0))))
        return FO + off + d * (r - .05 * x * x * v) + s_ * x * hw(min(r, R1 * .93)) + FN * .016 * (1 - x * x)

    def col(u, v):
        x = abs(2 * u - 1)
        if v < .07 or .22 < v < .28:
            return rgb(GOLD)
        if v < .22:
            return rgb(VERM)
        if v > .936 or x > .86:
            return rgb(LILAC)
        return mix(NIGHT, VIO2, V(smoothstep(v, .28, .92)))[0]
    g = slab(P, np.array([0, .025, .055, .085, .28, .5, .72, .915, .945, .975, 1]), np.array([0, .064, .076, .214, .226, .274, .286, .60, .930, .942, 1]), .020, col, 'skin', .10)
    m.add(g, bn)
    rib = tube([FO + off - d * .10, FO + off + d * .10, FO + off + d * .60, FO + off + d * 1.18, FO + off + d * 1.50], [(.020, .016), (.024, .018), (.020, .024), (.014, .025), (.004, .018)], sides=8, res=2, up=FN, sharp=180)
    m.add(tidy(rib.paint(GOLD).use('metal')), bn)
    mm = moon(.082, 180, 7)
    for q in (1, -1):
        Sf = lambda uv, h=0.0, d=d, s_=s_, off=off, q=q: np.array([FO + off + d * (1.24 + x) + s_ * y + FN * q * (k + .022) for (x, y), k in zip(np.atleast_2d(uv), np.broadcast_to(h, len(np.atleast_2d(uv))))])
        m.add(patch(mm, Sf, .004, .06, .003, col=PAPER), bn)
for q in (1, -1):
    m.add(tidy(lathe([(0, 0), (.052, 0), (.050, .020), (.030, .032), (0, .036)], 24, 2, sharp=180).aim(FO + FN * q * .070, FN * q, FX_).paint(GOLD).use('metal')), 'hand.R')
m.add(tidy(tube([FO - FN * .075, FO + FN * .075], [.022, .022], sides=14, sharp=60).paint(GOLD2).use('metal')), 'hand.R')

# ================================================================ solid effects: paper ravens, the crescent, the wall, loose feathers


def paper_raven(n, white):
    """A folded raven that flies to -Y: body, tail, neck and two wings, each a clean plane of paper."""
    o = FXP[n]
    a, b, e = (PAPER2, PAPER, VERM) if white else (NIGHT2, VIO2, LILAC)

    def tri(p, q, r, t=.016, c0=a, c1=b):
        p, q, r = (np.asarray(x, float) for x in (p, q, r))
        P = lambda u, v: (p * (1 - u) + q * u) * (1 - v) + r * v
        return slab(P, np.array([0, .12, .5, .88, 1]), np.array([0, .10, .5, .90, .985]), t, lambda u, v: e if u < .12 or u > .88 or v < .10 else mix(c0, c1, V(v))[0], 'cloth', .1)
    for q in (1, -1):
        m.add(tri((q * .02, -.20, 0), (q * .02, .22, .0), (q * .74, .20, .16)).move(*o), n)
        m.add(tri((0, -.20, .02), (q * .075, .02, .03), (0, .06, -.10)).move(*o), n)
    m.add(tri((-.05, .12, .02), (.05, .12, .02), (0, .48, .06)).move(*o), n)
    m.add(tri((0, -.10, -.04), (0, -.12, .05), (0, -.44, .10), .040, a, VERM if white else GOLD).move(*o), n)


for i, n in enumerate(RV):
    paper_raven(n, i % 2 == 1)

o = FXP['fx_moon']
MR = 1.35


def crescent(R, t, c0, c1, mat='skin'):
    """A thick smooth crescent that lies flat; its round back leads towards -Y and its horns trail."""
    vs_ = np.sort(np.concatenate([np.linspace(0, 1, 31), [.01, .99]]))
    P = lambda u, v: (lambda th, w: V((R - (u - .5) * w * 2) * math.sin(th), -(R - (u - .5) * w * 2) * math.cos(th), 0))(math.radians(-118 + 236 * v), R * (.32 * math.sin(math.pi * v) ** .85 + .004))
    return slab(P, np.array([0, .10, .16, .40, .65, .85, 1]), vs_, t, lambda u, v: c1 if u < .13 else mix(NIGHT2, c0, V(smoothstep(u, .13, .7)))[0], mat, .35)


m.add(crescent(MR, .16, INK, LILAC).move(*o), 'fx_moon')

HW = 1.95
for i, n in enumerate(WALL):                   # standing feathers with an eye of light
    o = FXP[n]
    g = plume(o, (0, 0, 1), (0, -1, 0), HW, .56, fcol(NIGHT, NIGHT2, VIO, LILAC, LILAC, .84, .93), bend=.10, bulge=.16, t=.040, us=FU, vs=np.array([0, .25, .5, .75, .922, .938, 1]))

    def Sw(uv, h=0.0, o=o, s=1):
        uv = np.atleast_2d(uv)
        h = np.broadcast_to(h, len(uv))
        v = (uv[:, 1] + 1.40) / HW
        ww = .28 * np.array([BLADE(x) for x in v])
        x = uv[:, 0] / ww
        return o + np.stack([uv[:, 0], -(.10 * HW * v * v + .16 * ww * (1 - x * x)) - s * (.020 + h), v * HW], 1)
    m.add(g, n)
    for s in (1, -1):
        S_ = lambda uv, h=0.0, s=s: Sw(uv, h, s=s)
        lens = lambda r, k=1.0: rounded([(0, 1.35 * r), (.62 * r * k, .55 * r), (.72 * r * k, -.25 * r), (0, -1.05 * r), (-.72 * r * k, -.25 * r), (-.62 * r * k, .55 * r)], 2)
        m.add(patch(lens(.200), S_, .008, .12, .004, col=GOLD, mat='metal'), n)
        m.add(patch(lens(.160), S_, .012, .12, .004, col=INK, mat='skin'), n)
        m.add(patch(lens(.122), S_, .017, .12, .003, col='#e6d8ff', mat='glow:#c9b2ff'), n)
        m.add(patch(lens(.066, .72), S_, .022, .10, .003, col=VERM3, mat='bone'), n)
for j, (n, k) in enumerate((('fx_plumeA', 9), ('fx_plumeB', 8))):
    for i in range(k):
        a = 2 * math.pi * i / k + j * .4
        d = unit((math.cos(a), .5 * math.sin(a * 2 + j), math.sin(a)))
        t = unit((-math.sin(a), .35, math.cos(a)))
        g = plume(FXP[n] + d * (.80 + .2 * (i % 2)) - t * .2, t, d, .50, .23, fcol(NIGHT2, VIO, VIO2, (LILAC, GOLD)[i % 3 == 2]), bend=.18, shape=lambda v: BLADE(v) * (.16 + .84 * math.sin(min(v / .45, 1) * math.pi / 2)), us=FULOW, vs=FVLOW, t=.018, bulge=.03)
        m.add(g, n)

# ================================================================ light

HOT, LI, DEEP = '#fff6ff', '#c9b2ff', '#7a5cff'
fxadd = lambda g, b: m.add(g, b, fx=True)


def halo(n, R, r, col, alpha, seg=52, sides=6, flat=1.0, ground=False, y=0.0):
    g = ring(R, r, seg, sides, sharp=180).scale(1, 1, flat)
    g = (g if ground else g.rot(90, 0, 0)).paint(col, alpha=alpha).use('fx', 180)
    fxadd(g.move(*(FXP[n] + (0, y, 0))), n)


def tongue(n, path, w, cols=(HOT, LI, DEEP), a=(.95, .9, .1), sides=6, res=3, prof=(0, .8, 1, .62, 0), flat=1.0, up=(0, 0, 1)):
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof) * w
    g = tube(path, [(q, q * flat) for q in pr], sides=sides, res=res, cap='none', sharp=180, up=up)
    s = where_on(path, g.v, 8)
    g.col[:, :3] = np.where((s < .5)[:, None], mix(cols[0], cols[1], smoothstep(s, .05, .5)), mix(cols[1], cols[2], smoothstep(s, .5, .95)))
    g.col[:, 3] = np.interp(s, (0, .5, 1), a)
    fxadd(g.use('fx', 180).move(*FXP[n]), n)


pol = lambda r, a, y=0.: V(r * math.cos(a), y, r * math.sin(a))
# A bright edge round the back of the crescent, and three streaks behind it.
th = np.radians(np.linspace(-116, 116, 21))
tongue('fx_mrim', [V(math.sin(t), -math.cos(t), 0) * MR * (1.03 + .32 * math.sin(math.pi * (math.degrees(t) + 118) / 236) ** .85) for t in th], .050, (LI, HOT, LI), (.2, 1, .2), 8, 2, (0, .8, 1, .8, 0))
for x, L in ((-1.05, 1.5), (-.55, 1.0), (0, 1.25), (.55, 1.0), (1.05, 1.5)):
    tongue('fx_mtail', [(x, 0, 0), (x * .96, .3 * L, 0), (x * .9, .65 * L, .02), (x * .84, L, .04)], .060, (HOT, LI, DEEP), (.9, .75, 0), prof=(.5, 1, .6, 0), flat=.6)
# The sweep of the fan: flat blades of air on a great arc.
for k, (r, w, c, a0, a1) in enumerate(((2.45, .120, (DEEP, LI, HOT), -205, -20), (2.18, .070, (DEEP, DEEP, LI), -190, -30), (1.90, .075, (DEEP, LI, HOT), -200, -45))):
    tongue('fx_sweep', [V(math.cos(t) * r, math.sin(t) * r, .10 * k) for t in np.radians(np.linspace(a0, a1, 14))], w, c, (0, .75, .95), 8, 2, (0, .4, .8, 1, 0), .45)
for i in range(6):
    a = 2 * math.pi * i / 6
    tongue('fx_gust', [pol(.95 * (1 + .12 * t), a + t * 1.2, -.3 * t) for t in np.linspace(0, 1, 6)], .075, (HOT, LI, DEEP), (.1, .95, .9), prof=(0, .5, 1, .9, 0), flat=.6)
    tongue('fx_gust', [pol(.70 * (1 + .10 * t), a + .5 - t * 1.1, -.2 * t) for t in np.linspace(0, 1, 6)], .042, (HOT, VERM2, VERM), (.1, .95, .9), prof=(0, .5, 1, .9, 0), flat=.6)
for i in range(12):
    a = 2 * math.pi * i / 12
    tongue('fx_star', [pol(.04, a), pol(.45, a), pol((1.6, .95)[i % 2], a)], .095, (HOT, HOT, LI), (1, .95, .7), prof=(.3, 1, 0), res=2)
halo('fx_shock', 1.0, .035, LI, .9)
halo('fx_shock', 1.13, .016, HOT, .9)
halo('fx_halo', 1.52, .026, LI, .9, 72, 6, .5, True)
halo('fx_halo', 1.36, .013, HOT, .9, 72, 6, .5, True)
for i in range(14):                            # small moons of light between the two rings
    a = 2 * math.pi * i / 14
    q = moon(.075, math.degrees(a), 6)
    v = np.column_stack([q + V(math.cos(a), math.sin(a)) * 1.70, np.zeros(len(q))])
    k = len(q) // 2
    n_ = len(q)
    f = [(j, j + 1, n_ - 1 - j) for j in range(k)] + [(j + 1, n_ - 2 - j, n_ - 1 - j) for j in range(k - 1)]
    f = [t for t in f if len(set(t)) == 3]
    fxadd(Geo(v + FXP['fx_halo'], f, mat='fx', sharp=180).paint(LI if i % 2 else VERM2, alpha=.95), 'fx_halo')
halo('fx_halo2', 1.42, .020, LI, .85, 72, 6, .6, True)
for i in range(14):
    a = 2 * math.pi * i / 14
    tongue('fx_flare', [pol(.36, a), pol(.55, a), pol((1.0, .78)[i % 2], a)], .045, (HOT, HOT, LI), (1, .95, .8), prof=(.2, 1, 0), res=2)
halo('fx_flare', .32, .024, HOT, .95, 36)
t = np.linspace(0, 2 * np.pi, 72, endpoint=False)     # a vermilion moon behind the blow
g = Geo(np.vstack([np.stack([np.cos(t), t * 0, np.sin(t)], 1), [[0, 0, 0]]]), [(j, (j + 1) % 72, 72) for j in range(72)], mat='fx', sharp=180).paint(VERM2, alpha=.88)
g.col[:, :3] = mix(VERM, '#ff8a4c', smoothstep(g.v[:, 2], -1, 1))
fxadd(g.use('fx', 180).move(*FXP['fx_disc']), 'fx_disc')

# ================================================================ posing: joints from goals

HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
TAIL = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
FLIP = {'.L': V(1, 1, 1), '.R': V(-1, 1, 1)}
FXK = {}


def shrink(k):
    """Solid effects are stored small, so that they take little room in the texture; the clips scale them back."""
    for g in m.parts:
        b = g.w[1][0]
        if b in k:
            c = np.array(HEAD[b])
            g.v = c + (g.v - c) * k[b]
    FXK.update(k)


FXB = [b for b in m.bones if b.startswith('fx')]


class Body:
    """World turn R and place X of every bone, with its turn against its parent q, its shift l and its size s."""

    def __init__(s):
        s.R, s.X, s.q, s.l, s.s = {None: Quaternion()}, {None: Vector((0, 0, 0))}, {}, {}, {}
        s.over = 0.0

    def set(s, b, R, loc=(0, 0, 0)):
        p = PAR[b]
        s.R[b], s.q[b], s.l[b] = R, s.R[p].inverted() @ R, Vector(loc)
        s.X[b] = s.X[p] + s.R[p] @ (HEAD[b] - (HEAD[p] if p else Vector((0, 0, 0))) + s.l[b])

    def turn(s, b, q, loc=(0, 0, 0)):
        s.set(b, s.R[PAR[b]] @ q, loc)

    def at(s, b, p):
        """Where a point of the model goes when it rides on bone b."""
        return np.array(s.X[b] + s.R[b] @ (Vector(p) - HEAD[b]))

    def two(s, a, b, c, T, pole, rest):
        P, T = np.array(s.X[PAR[a]] + s.R[PAR[a]] @ (HEAD[a] - HEAD[PAR[a]])), np.asarray(T, float)
        la, lb = (HEAD[b] - HEAD[a]).length, (HEAD[c] - HEAD[b]).length
        d = T - P
        D = np.linalg.norm(d)
        s.over = max(s.over, D - (la + lb))
        u = d / D
        D = min(max(D, abs(la - lb) + .02), (la + lb) * .998)
        pole = unit(pole - u * (np.asarray(pole) @ u))
        x = (la * la + D * D - lb * lb) / (2 * D)
        K = P + u * x + pole * math.sqrt(max(la * la - x * x, 0))
        E = P + u * D
        ax = np.cross(u, pole)                 # one hinge axis for both bones, so the joint bends like a joint
        for n, d_, r_ in ((a, K - P, HEAD[b] - HEAD[a]), (b, E - K, HEAD[c] - HEAD[b])):
            rx = np.cross(unit(r_), rest)
            s.set(n, Mq(frame3(d_, ax) @ frame3(r_, rx).T))
        return E


def pchip(x, y, q):
    """Smooth keys without overshoot."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return y[0]
    h = np.diff(x)
    dl = np.diff(y, axis=0) / h[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (min(max(q, x[0]), x[-1]) - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + g[i + 1] * h[i] * t * t * (t - 1))



def key(d):
    fr = sorted(d)
    y = [np.atleast_1d(np.asarray(d[f], float)) for f in fr]
    return lambda f: (lambda r: float(r[0]) if len(r) == 1 else r)(pchip(fr, y, f))


def controls(keys, L, extra=None):
    tr = {}
    for n, b in BASE.items():
        t = {0: b, L: b}
        for f, k in keys.items():
            if n in k:
                t[f] = k[n]
        fr = sorted(t)
        tr[n] = (fr, [np.atleast_1d(np.asarray(t[f], float)) for f in fr])

    def fn(f):
        c = {n: pchip(a, b, f) for n, (a, b) in tr.items()}
        return (extra(f, c) or c) if extra else c
    return fn


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


def simulate(bodies, L, loop):
    """Tails, ears and cloth follow on springs. A bone's own pose is where its spring pulls to."""
    st = {}
    for B in bodies:
        B.q0 = {b: B.q[b].copy() for b in SPR}
    seq = (list(range(L)) * 3 if loop else [0] * 25 + list(range(L + 1)))
    for f in seq:
        B = bodies[f]
        e = 1.0 if loop else float(smoothstep(f, L, L - 14))
        for b in SPR:
            k, damp, lim = SPR[b]
            p = PAR[b]
            h = B.X[p] + B.R[p] @ (HEAD[b] - HEAD[p] + B.l[b])
            r = B.R[p] @ B.q0[b] @ (TAIL[b] - HEAD[b])
            ln = r.length
            tgt = h + r
            x, v = st.get(b, (tgt, Vector((0, 0, 0))))
            for _ in range(2):
                v = (v + (tgt - x) * k) * damp
                x = x + v
            d = (x - h).normalized()
            u_ = r / ln
            if d.dot(u_) < lim:                # never swings further than its limit
                side = (d - u_ * d.dot(u_)).normalized()
                d = u_ * lim + side * math.sqrt(1 - lim * lim)
            x = h + d * ln
            st[b] = (x, v)
            aim(B, b, (d * e + u_ * (1 - e)).normalized() if not loop and e < 1 else d)
    if loop:
        bodies[L] = bodies[0]
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ST = None


def make(name, L, keys, extra=None, loop=False, fx=None, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = simulate([solve(fn(f), f, name, L) for f in range(L + 1)], L, loop)
    over = max((b.over, i) for i, b in enumerate(bodies))
    if over[0] > .02:
        print(f'  {name}: a limb is {over[0]:.2f} m too short at frame {over[1]}')
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'} | {b: dict(loc=tuple(HOME - np.array(HEAD[b]))) for b in FXB})
    else:                                      # hand over to the idle clip without a jump
        for f in range(L + 1):
            w = max(0 if name == 'summon' else 1 - f / 4, 1 - (L - f) / 6, 0)
            if w > 0:                          # every bone starts and ends in the first pose of idle; an entrance only ends there
                w = float(smoothstep(w))
                for b in ST.q:
                    bodies[f].q[b] = bodies[f].q[b].slerp(ST.q[b], w)
                    bodies[f].l[b] = bodies[f].l[b].lerp(ST.l[b], w)
    keep = range(0, L + 1, 2 if loop else 1)
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'} for f in keep}
    for f in keep:
        for b, s in bodies[f].s.items():
            out[f][b]['scale'] = tuple(max(x, 1e-3) for x in s) if not np.isscalar(s) else max(s, 1e-3)
    for b, a0, a1, g in (fx(bodies) if fx else ()):
        for f in range(a0, min(a1, L - 1) + 1):
            p, r, s = g(f, (f - a0) / max(a1 - a0, 1))
            q = r if isinstance(r, Quaternion) else quat(r)
            s = np.asarray(s, float) / FXK.get(b, 1) if not np.isscalar(s) else s / FXK.get(b, 1)
            out[f][b] = dict(rot=_e(q), loc=tuple(np.asarray(p, float) - HOME), scale=tuple(max(x, HIDDEN) for x in s) if not np.isscalar(s) else max(s, HIDDEN))
        for f in (a0 - 1, a1 + 1):
            if 0 <= f <= L:
                out[f].setdefault(b, dict(rot=(0, 0, 0), scale=HIDDEN))
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


pop = lambda t, a=.25, b=.7: float(smoothstep(t, 0, a) * (1 - smoothstep(t, b, 1)))      # grow, hold, vanish

shrink({**{n: .6 for n in RV}, **{n: .4 for n in WALL}, 'fx_moon': .4, 'fx_plumeA': .5, 'fx_plumeB': .5})

# The ready pose: upright and unhurried, the open fan at his side.
BASE = dict(
    hp=(0, .03, 1.27), hr=(0, 0, -6), cr=(4, 0, -8), er=(-4, 0, 6),
    fl=(.27, -.06, .20, 14, 0, 0), fr=(-.26, .10, .20, -22, 0, 0), kl=(.3, -1, 0), kr=(-.4, -1, 0),
    al=(.33, -.58, 2.00), ar=(-.80, -.40, 1.95), pl=(1, .35, -.5), pr=(-.7, .7, -.6),
    dl=(-.40, -.55, .75), dr=(-.84, -.30, .36), nl=(.75, -.60, -.10), nr=(.36, -.10, .92), fg=(0,),
    fo=(1,), cl=(0,), bl=(0,), ta=(0,), co=(0,), cre=(0,))

SPR = {b: (.36, .60, .90) for c in CLK for b in c} | {b: (.34, .62, .80) for b in CR} | {b: (.36, .60, .85) for b in TAB}


def solve(c, f, clip, L):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp']) - V(0, .03, 1.32))
    ch = quat(c['cr'])
    B.set('waist', B.R['hips'].slerp(ch, .5))
    B.set('chest', ch)
    hd = quat(c['er'])
    B.set('neck', ch.slerp(hd, .5))
    B.set('head', hd)
    B.turn('collar', quat((float(c['co'][0]), 0, 0)))
    w = 2 * math.pi * f / 90
    for q in ('.L', '.R'):
        k, g = q[1].lower(), 1 if q == '.L' else -1
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
        T, pole = B.at('chest', c['a' + k]), np.array(ch @ Vector(c['p' + k]))
        ad, an = AD * FLIP[q], AN * FLIP[q]
        B.set('clav' + q, ch)
        d = unit(np.array(ch.inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .14))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        B.set('hand' + q, ch @ Mq(frame3(c['d' + k], c['n' + k]) @ frame3(ad, an).T))
        B.turn('fing' + q, Quaternion(Vector((0, 1, 0)), math.radians(float(c['fg'][0]) * g)) if g > 0 else Quaternion())
    for i, (b, d, s_) in enumerate(FAN):
        B.turn(b, Quaternion(Vector(FN), -math.radians((i - 5) * STEP_ * (1 - float(c['fo'][0])) * .97)))
    # The cloak hangs from the shoulders: it billows (bl), closes in front (cl) and sways.
    for i, a in enumerate(ANG):
        t = math.radians(a)
        out_, side = Vector((math.cos(t), -math.sin(t), 0)), Vector((-math.sin(t), -math.cos(t), 0))
        for j, b in enumerate(CLK[i]):
            sway = (1.0 + .8 * j) * math.sin(2 * w - j * .8 + i * .9)
            up_ = float(c['bl'][0]) * (.45, .30, .25, .25)[j] + sway
            sh = float(c['cl'][0]) * (a / 114) * (1.0, .25, 0, 0)[j]
            B.turn(b, (ch.inverted() @ Quaternion(Vector((1, 0, 0)), 0) if j == 0 else Quaternion()) @ Quaternion(out_, math.radians(up_)) @ Quaternion(side, math.radians(sh)))
    for i, b in enumerate(CR):
        B.turn(b, quat((float(c['cre'][0]) * .5 + 2 * math.sin(2 * w - i), 0, 0)))
    for i, b in enumerate(TAB):
        B.turn(b, quat((float(c['ta'][0]) * .4 + (1 + i) * math.sin(2 * w - i * .8), 0, 0)))
    return B


# ================================================================ idle: he looks about in short turns, as birds do

LOOK = key({0: (0, 0, 0), 14: (0, 0, 0), 18: (2, 6, -26), 38: (2, 6, -26), 42: (-3, -9, 20), 62: (-3, -9, 20), 66: (4, 3, 4), 78: (4, 3, 4), 82: (0, 0, 0), 90: (0, 0, 0)})


def breathe(f, c):
    w = 2 * math.pi * f / 90
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.012 * s, 0, -.012 * u_)
    c['cr'] = c['cr'] + V(-2.0 * u_, -.8 * s, 2 * s)
    c['er'] = c['er'] + LOOK(f)
    c['ar'] = c['ar'] + V(0, 0, .030 * u_)
    c['dr'] = c['dr'] + V(0, .06 * s, .16 * math.sin(2 * w - .6))
    c['nr'] = c['nr'] + V(.16 * math.sin(2 * w - .6), 0, 0)
    c['al'] = c['al'] + V(0, 0, .020 * u_)
    c['fg'] = c['fg'] + 16 * max(0, math.sin(2 * w - 1.2))
    c['bl'] = c['bl'] + 3 * u_
    c['co'] = c['co'] + 2 * u_


make('idle', 90, {}, breathe, loop=True)

# ================================================================ attack: one sweep, a flock, a black crescent

HIT = 42
MEET = V(0, -3.0, 1.55)
GOAL = V(0, -6.35, 1.25)
ATT = {
    7: dict(hp=(-.03, .08, 1.24), hr=(-2, 0, -20), cr=(2, 0, -34), er=(-2, 0, -4), ar=(-.88, -.10, 2.22), dr=(-.85, .15, .50), nr=(.5, .05, .85), al=(.42, -.60, 1.92), dl=(-.2, -.9, .3), nl=(.2, .3, .9), bl=(8,), co=(-4,)),
    14: dict(hp=(-.05, .13, 1.20), hr=(-4, 0, -30), cr=(-6, 4, -56), er=(0, 0, -6), ar=(-.84, .16, 2.44), dr=(-.70, .55, .50), nr=(.42, -.25, .88), al=(.36, -.66, 2.00), dl=(-.1, -1, .1), nl=(.2, .1, .9), pr=(-.6, .6, -.5), bl=(14,), co=(-8,), cre=(-8,)),
    18: dict(hp=(-.05, .14, 1.18), hr=(-4, 0, -32), cr=(-7, 4, -60), er=(0, 0, -6), ar=(-.82, .20, 2.46), dr=(-.66, .60, .48), nr=(.40, -.28, .88), al=(.36, -.66, 2.00), dl=(-.1, -1, .1), nl=(.2, .1, .9), bl=(16,), co=(-8,)),
    22: dict(hp=(.0, -.05, 1.19), hr=(4, 0, 2), cr=(10, 0, -8), er=(-4, 0, 0), ar=(-.70, -.58, 2.14), dr=(-.55, -.84, .10), nr=(.10, .05, 1), al=(.70, -.20, 2.0), dl=(.7, -.4, .2), nl=(.1, .2, 1), pr=(-.9, .3, -.3), bl=(10,), co=(6,)),
    26: dict(hp=(.04, -.12, 1.17), hr=(8, 0, 26), cr=(14, 0, 40), er=(-6, 0, 4), ar=(-.16, -.84, 2.02), dr=(.50, -.86, .04), nr=(.05, .05, 1), al=(.80, .16, 1.98), dl=(.6, .7, .1), nl=(.3, .1, .9), pr=(-1, .1, -.2), bl=(26,), co=(10,), ta=(-10,), fl=(.27, -.06, .20, 22, 0, 0)),
    32: dict(hp=(.04, -.12, 1.17), hr=(8, 0, 30), cr=(13, 0, 48), er=(-7, 0, 4), ar=(-.08, -.84, 2.06), dr=(.58, -.80, .12), nr=(-.02, .12, 1), al=(.82, .18, 2.00), dl=(.6, .7, .1), nl=(.3, .1, .9), pr=(-1, .1, -.2), bl=(20,), co=(4,), ta=(-4,), fl=(.27, -.06, .20, 22, 0, 0)),
    HIT: dict(hp=(.04, -.10, 1.18), hr=(7, 0, 28), cr=(11, 0, 45), er=(-9, 0, 2), ar=(-.10, -.82, 2.08), dr=(.56, -.80, .16), nr=(-.03, .15, 1), al=(.80, .12, 1.98), dl=(.6, .7, .1), nl=(.3, .1, .9), pr=(-1, .1, -.2), bl=(12,), fl=(.27, -.06, .20, 22, 0, 0)),
    50: dict(hp=(.03, -.06, 1.21), hr=(4, 0, 16), cr=(7, 0, 26), er=(-8, 0, 4), ar=(-.34, -.74, 2.10), dr=(.0, -.90, .40), nr=(.0, .4, .9), al=(.66, -.20, 1.98), dl=(.4, -.5, .4), nl=(.5, .0, .7), bl=(8,)),
    60: dict(hp=(0, .02, 1.25), hr=(0, 0, -2), cr=(4, 0, -2), er=(-5, 0, 6), ar=(-.76, -.46, 2.02), dr=(-.70, -.50, .45), nr=(.36, .05, .92), bl=(4,)),
}
RAMP = lambda f, *k: float(np.interp(f, [a for a, _ in k], [b for _, b in k]))


def raven_at(i, f):
    """Place and heading of one paper raven: off the fan's edge, once round the others, and in to its place in the crescent."""
    f0 = 21.5 + i * .38
    a0 = math.radians(-150 + 118 * i / 11)        # where the fan's rim was
    th = math.radians(-92 + 184 * i / 11)         # its place in the crescent
    goal = V(math.sin(th) * MR, -2.95 - math.cos(th) * MR * .95, MEET[2])
    p0 = V(math.cos(a0) * 2.2, math.sin(a0) * 2.2, 1.95)

    def at(q):
        t = min(max((q - f0) / (34 - f0), 0), 1.05)
        e = t * t * (3 - 2 * t)
        ph = i * 2 * math.pi / 12 * 5 + 5.2 * t
        r = 1.25 * math.sin(math.pi * min(t, 1)) ** 1.0
        return p0 * (1 - e) + goal * e + V(math.cos(ph) * r, 0, abs(math.sin(ph)) * r * .75 + .10)
    return f0, at


def attack_fx(B):
    out = []
    out.append(('fx_sweep', 21, 29, lambda f, t: ((0, -.10, 1.90), (6, 0, RAMP(f, (21, -70), (24, -10), (26, 22), (29, 34))), RAMP(f, (21, .75), (23, .98), (26, 1.03), (29, 1.02)) * V(1, 1, RAMP(f, (21, 1), (26, 1), (29, .1))) * (1 if f < 29 else .9))))
    for i, n in enumerate(RV):
        f0, at = raven_at(i, 0)
        a = int(math.ceil(f0))

        def fly(f, t, i=i, at=at, f0=f0):
            d = unit(at(f + .5) - at(f - .5) + V(0, -.02, 0))
            q = Vector((0, -1, 0)).rotation_difference(Vector(d))
            s = .95 * RAMP(f, (f0, .25), (f0 + 3, 1), (32, 1), (35, .2))
            return at(f), q, V(s, s, s * (1.2 + 1.0 * math.sin(f * 1.5 + i * 1.3)))
        out.append((n, a, 35, fly))
    y = key({31: -2.75, 35: -3.25, 38: -4.4, HIT: -6.35, 46: -7.3})
    pose_ = lambda f: (V(0, float(y(f)), float(np.interp(f, (31, 35, HIT), (MEET[2], 1.60, GOAL[2])))), (RAMP(f, (31, 16), (HIT, -4)), RAMP(f, (31, -40), (36, 14), (HIT, -8)), RAMP(f, (31, 50), (36, 0))))
    out.append(('fx_moon', 31, 45, lambda f, t: (*pose_(f), RAMP(f, (31, .2), (34, 1.0), (36, 1.1), (HIT, 1.15), (45, .15)) * V(1, 1, 1))))
    out.append(('fx_mrim', 32, 45, lambda f, t: (*pose_(f), RAMP(f, (32, .5), (34, 1.0), (36, 1.1), (HIT, 1.15), (45, .15)) * V(1, 1, 1))))
    out.append(('fx_mtail', 35, 43, lambda f, t: (*pose_(f), V(1.1, RAMP(f, (35, .2), (38, 1.1), (HIT, 1.2), (43, .3)), 1.1))))
    out.append(('fx_disc', HIT, HIT + 14, lambda f, t: (GOAL + V(0, -.55, .15), (0, 0, 0), RAMP(f, (HIT, .5), (HIT + 2, 1.22), (HIT + 8, 1.30), (HIT + 14, .02)))))
    out.append(('fx_star', HIT, HIT + 5, lambda f, t: (GOAL + V(0, .45, 0), (0, 13 * (f - HIT), 0), (1.0, 1.5, 1.4, 1.0, .6, .2)[f - HIT])))
    out.append(('fx_shock', HIT, HIT + 10, lambda f, t: (GOAL + V(0, .05, 0), (0, 0, 0), .5 + 1.5 * t ** .55 if t < 1 else 0)))
    out.append(('fx_gust', HIT + 1, HIT + 17, lambda f, t: (GOAL + V(0, .15, 0), (0, -210 * t ** .7, 0), RAMP(t, (0, .5), (.2, 1.45), (.6, 1.7), (.8, 1.2), (1, .02)))))
    out.append(('fx_plumeA', HIT, HIT + 25, lambda f, t: (GOAL + V(0, .2, .4 * t - .6 * t * t), (0, 120 * t ** .7, 30 * t), RAMP(t, (0, .3), (.2, 1.25), (.65, 1.75), (.85, 1.4), (1, .02)))))
    out.append(('fx_plumeB', HIT, HIT + 22, lambda f, t: (GOAL + V(0, .35, .5 * t - .4 * t * t), (0, -140 * t ** .7, -30 * t), RAMP(t, (0, .2), (.2, .80), (.65, 1.15), (.85, .95), (1, .02)))))
    return out


make('attack', 74, ATT, fx=attack_fx, hit=HIT)

# ================================================================ defend: the cloak closes, a round wall of eyes stands up

hold = dict(al=(.13, -.60, 2.06), ar=(-.20, -.56, 1.96), dl=(-.55, -.45, .70), dr=(.42, -.42, .80), nl=(.30, -.88, .10), nr=(-.25, -.90, -.10), pl=(1, .1, -.7), pr=(-1, .1, -.7), fo=(.02,))
DEF = {
    5: dict(hp=(0, .05, 1.23), cr=(8, 0, -4), er=(4, 0, 4), ar=(-.60, -.55, 2.05), dr=(-.35, -.60, .75), nr=(.1, -.8, .5), fo=(.5,), bl=(12,), cl=(-4,)),
    11: dict(hp=(0, .06, 1.17), hr=(4, 0, 0), cr=(12, 0, 0), er=(2, 0, 0), bl=(-1,), cl=(20,), co=(8,), **hold),
    28: dict(hp=(0, .07, 1.16), hr=(4, 0, 0), cr=(13, 0, 0), er=(-2, 0, 0), bl=(-1,), cl=(21,), co=(10,), **hold),
    31: dict(hp=(0, .12, 1.13), hr=(0, 0, 0), cr=(8, 0, 0), er=(6, 0, 0), bl=(3,), cl=(20,), co=(-4,), cre=(-14,), **hold),
    38: dict(hp=(0, .07, 1.17), hr=(4, 0, 0), cr=(12, 0, 0), er=(-4, 0, 0), bl=(-1,), cl=(20,), co=(8,), **hold),
    46: dict(hp=(0, .05, 1.19), hr=(3, 0, 0), cr=(10, 0, 0), er=(-4, 0, 2), bl=(0,), cl=(18,), co=(4,), **hold),
    54: dict(hp=(0, .02, 1.28), cr=(-2, 0, -10), er=(-8, 0, 4), ar=(-.74, -.48, 2.10), dr=(-.72, -.40, .55), nr=(.45, -.10, .85), fo=(1.0,), bl=(16,), cl=(-4,), co=(-6,)),
}
KNOCK = 28


def defend_fx(B):
    out = []
    R = 1.56
    for i, n in enumerate(WALL):
        a = 2 * math.pi * (i + .5) / 14
        d = V(math.sin(a), -math.cos(a), 0)            # i counts from the front to both sides
        k = min(i, 13 - i)
        up_, dn = 8 + k * .55, 45 + (6 - k) * .45
        front = max(0, -d[1])

        def stand(f, t, a=a, d=d, up_=up_, dn=dn, front=front, k=k):
            z = RAMP(f, (up_, .02), (up_ + 3.2, 1.10), (up_ + 5.2, .97), (up_ + 7, 1.0), (dn, 1.0), (dn + 4, .02))
            w_ = RAMP(f, (up_, .5), (up_ + 3, 1), (dn, 1), (dn + 4, .4))
            lean = -8 + 1.5 * math.sin(f * .22 + k) - (20 * front * math.exp(-(f - KNOCK) / 4.0) * math.cos((f - KNOCK) * .75) if f >= KNOCK else 0)
            q = Quaternion(Vector((0, 0, 1)), a) @ quat((lean, 0, 0))
            return d * R * (1 - .10 * front * (math.exp(-(f - KNOCK) / 4) if f >= KNOCK else 0)), q, V(w_, w_, z)
        out.append((n, int(up_) + 1, int(dn + 4), stand))
    size = lambda f, a, b: float(smoothstep(f, a, a + 6) * (1 - smoothstep(f, b, b + 6)))
    out.append(('fx_halo', 6, 52, lambda f, t: ((0, 0, .04), (0, 0, f * 2.4), size(f, 5, 45) * (1.12 + .10 * math.exp(-((f - KNOCK - 1) / 2.5) ** 2)))))
    out.append(('fx_halo2', 13, 47, lambda f, t: ((0, 0, .95 + .10 * math.sin(f * .3)), (0, 0, -f * 2), size(f, 12, 40) * 1.22)))
    out.append(('fx_flare', KNOCK - 1, KNOCK + 7, lambda f, t: ((0, -1.85, 1.25), (0, 12 * t, 0), .6 + 1.2 * t ** .5 if t < 1 else 0)))
    out.append(('fx_shock', KNOCK, KNOCK + 8, lambda f, t: ((0, -1.80, 1.25), (0, 0, 0), .4 + .75 * t ** .6 if t < 1 else 0)))
    out.append(('fx_plumeA', KNOCK, KNOCK + 20, lambda f, t: ((0, -1.6, 1.3 - .5 * t * t), (0, 100 * t ** .7, 20 * t), RAMP(t, (0, .2), (.25, .85), (.7, 1.15), (1, .02)))))
    return out


make('defend', 62, DEF, fx=defend_fx, guard=(14, 45))

# ================================================================ summon: the ravens come home, the cloak flies open, the fan snaps out

shut = {**hold, 'fo': (.0,)}
SUM = {
    0: dict(hp=(0, .10, 1.02), hr=(8, 0, 0), cr=(26, 0, 0), er=(34, 0, 0), bl=(0,), cl=(21,), co=(12,), cre=(8,), **shut),
    16: dict(hp=(0, .10, 1.01), hr=(8, 0, 0), cr=(28, 0, 0), er=(36, 0, 0), bl=(-1,), cl=(22,), co=(12,), cre=(8,), **shut),
    22: dict(hp=(0, .08, 1.10), hr=(4, 0, -8), cr=(14, 0, -14), er=(16, 0, 0), bl=(4,), cl=(16,), co=(4,), **shut),
    28: dict(hp=(0, .02, 1.31), hr=(-3, 0, -6), cr=(-9, 0, -10), er=(-12, 0, 4), ar=(-.80, -.30, 2.42), dr=(-.55, -.25, .80), nr=(.75, -.30, .55), al=(.80, -.34, 2.05), dl=(.75, -.50, .30), nl=(-.2, .2, .95),
             fo=(1,), bl=(34,), cl=(-8,), co=(-10,), cre=(-14,), ta=(-10,)),
    36: dict(hp=(0, .02, 1.30), hr=(-2, 0, -6), cr=(-6, 0, -10), er=(-12, 0, 4), ar=(-.80, -.32, 2.38), dr=(-.60, -.25, .75), nr=(.70, -.28, .60), al=(.78, -.36, 2.04), dl=(.75, -.50, .30), nl=(-.2, .2, .95),
             fo=(1,), bl=(20,), cl=(-4,), co=(-4,), cre=(-6,)),
    50: dict(hp=(0, .03, 1.265), cr=(5, 0, -8), er=(-4, 0, 5), bl=(4,), fo=(1,)),
}


def summon_fx(B):
    out = []
    for i, n in enumerate(RV):                 # they circle in and fold away into the cloak
        def fly(f, t, i=i):
            at = lambda q: (lambda k: V(math.cos(2 * math.pi * i / 12 + 4.6 * k) * (2.5 - 2.15 * k ** 1.5), math.sin(2 * math.pi * i / 12 + 4.6 * k) * (2.5 - 2.15 * k ** 1.5), .5 + (i % 3) * .55 + 1.0 * k))(max(q - .5, 0) / 24.5)
            d = unit(at(f + .5) - at(f - .4))
            s = .85 * RAMP(t, (0, .1), (.15, 1), (.8, 1), (1, .1))
            return at(f), Vector((0, -1, 0)).rotation_difference(Vector(d)), V(s, s, s * (1.2 + math.sin(f * 1.5 + i * 1.3)))
        out.append((n, 1, 25, fly))
    out.append(('fx_halo', 3, 50, lambda f, t: ((0, 0, .04), (0, 0, f * 3), RAMP(f, (3, .05), (12, .85), (23, .75), (30, 1.25), (42, 1.2), (50, .02)))))
    out.append(('fx_shock', 25, 35, lambda f, t: ((0, .30, 2.0), (0, 0, 0), .5 + 1.7 * t ** .6 if t < 1 else 0)))
    out.append(('fx_plumeA', 25, 50, lambda f, t: ((0, .1, 1.8 - .6 * t * t), (0, 100 * t ** .7, 50 * t), RAMP(t, (0, .4), (.2, 1.5), (.65, 1.9), (1, .02)))))
    out.append(('fx_plumeB', 26, 48, lambda f, t: ((0, .0, 1.7 - .4 * t * t), (0, -110 * t ** .7, 90), RAMP(t, (0, .4), (.2, 1.3), (.65, 1.7), (1, .02)))))
    return out


make('summon', 63, SUM, fx=summon_fx)

CARD = dict(clip='attack', frame=9, yaw=5, pitch=16, zoom=1.22, shift=(.0, .0))

if '--count' in sys.argv:
    from collections import Counter
    n = Counter()
    for g in m.parts:
        n[(g.w[1][0] if not g.w[1][0][:4] in ('leaf', 'fx_w', 'fx_r') else g.w[1][0][:4]) + ' ' + g.mat] += sum(len(q) - 2 for q in g.f)
    print(sum(n.values()), len(m.bones), n.most_common(40))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=CARD)

"""Yamorai, Thousand Kunai: an old chameleon master of the ninja arts, the medium ranged monster of the Shadow deck.

Order: helpers, skeleton, body, clothes, limbs, head, scroll, tail, log, effects, posing, clips.
Scroll sheet, knives, log and paper charms are solid parts on fx_ bones, so that they shade like the figure itself.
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

SK, SK2, SK3 = '#403e90', '#7480cc', '#2a2862'             # skin: main, light, deep
VIO, VIO2, VIO3 = '#6d9ce8', '#a8c8ff', '#4a74c4'          # the wandering bands
SUN, SUN2 = '#ffd24a', '#ff9a3c'
PALE = '#cfe0ff'                                             # thin bands between them
BELLY, BELLY2 = '#e6e9fc', '#b4bce8'
INDIGO, INDIGO2, INDIGO3 = '#312e6c', '#4b4896', '#242150'
VERM, VERM2, VERM3 = '#ee4023', '#ff6a3c', '#bf2614'
VEST, VEST2 = '#282558', '#3d3a80'
PAPER, PAPER2, PAPER3 = '#fffaf0', '#e4dff2', '#c9c0e4'
GOLD, GOLD2 = '#ffcf45', '#dc9420'
STEEL, STEEL2 = '#f2f6ff', '#9fb0d8'
INK = '#241b45'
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

m = Monster('gekkora', 'Yamorai, Thousand Kunai', deck='Shadow', role='medium', attribute='WIND', type='Reptile', level=6,
            atk=2300, defense=1900, accent='#5cf0c8', range='ranged',
            lore='No pupil of his has ever failed the final test, which is to find the master. '
                 'None has ever passed it either, and the scroll on his back grows longer by one name each spring.')

# ================================================================ skeleton

DROP = math.radians(12)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.345, .0, 1.565)
UA, FA = .37, .36
W = UA + FA
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.27, 1.99)
hp = lambda x, y, z: HC + V(x, y, z)
LX = .235

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .09, .96), (0, .10, 1.12), 'root')
m.bone('waist', (0, .10, 1.12), (0, .07, 1.36), 'hips')
m.bone('chest', (0, .07, 1.36), (0, -.02, 1.66), 'waist')
m.bone('neck', (0, -.02, 1.66), (0, -.15, 1.84), 'chest')
m.bone('head', (0, -.15, 1.84), (0, -.15, 2.24), 'neck')
m.bone('jaw', (0, -.20, 1.86), (0, -.50, 1.84), 'head')
m.bone('clav.L', (.08, -.01, 1.60), tuple(SH), 'chest')
m.bone('wing.L', (.10, .02, 1.72), (.52, .02, 1.78), 'clav.L')
m.bone('side.L', (.22, .08, 1.10), (.27, .03, 1.42), 'waist')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(W)), 'arm1.L')
m.bone('hand.L', tuple(ap(W)), tuple(ap(W + .10)), 'arm2.L')
m.bone('fing.L', tuple(ap(W + .10)), tuple(ap(W + .24)), 'hand.L')
m.bone('leg1.L', (.17, .08, .95), (LX, .02, .55), 'hips')
m.bone('leg2.L', (LX, .02, .55), (LX, .09, .15), 'leg1.L')
m.bone('foot.L', (LX, .09, .15), (LX, -.16, .06), 'leg2.L')
EYE = hp(.165, -.085, .045)
ED = unit((.80, -.52, .32))
m.bone('eye.L', tuple(EYE), tuple(EYE + ED * .2), 'head')
m.mirror_bones()
SC, SA = V(0, .43, 1.50), unit((1, 0, .62))    # the scroll: its middle and its axis, across the back
m.bone('scroll', tuple(SC), tuple(SC + SA * .5), 'chest')
SB = [m.chain(f'sash{i}_', q, 'hips') for i, q in enumerate(([(.20, -.10, 1.08), (.27, -.13, .90), (.30, -.11, .72), (.31, -.07, .55)], [(.23, -.05, 1.08), (.33, -.05, .92), (.38, -.02, .77), (.40, .03, .63)]))]

# The tail runs back and closes in a large flat coil.
CC, CT = V(-.20, .85, .62), math.radians(30)
ce1, ce2 = V(1, 0, 0), V(0, math.cos(CT), math.sin(CT))
TP = [V(0, .10, 1.00), V(.02, .29, .92), V(.10, .50, .76)]
for th in np.linspace(0, 2 * np.pi * 1.6, 18):
    r = .355 * (1 - th / (2 * np.pi * 1.6)) ** .85 + .080
    TP.append(CC + ce1 * r * math.cos(th) + ce2 * r * math.sin(th))
TP = np.array(TP)
NT = 13
_q = spline(TP, 24)
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))])
TB = np.stack([np.interp(np.linspace(0, _d[-1], NT + 1), _d, _q[:, j]) for j in range(3)], 1)
TAIL_ = m.chain('tail', [tuple(p) for p in TB], 'hips')

HOME = V(0, 0, 1.0)
FXP = {}


def fxbone(n):
    """Effects are modelled far from the body and from each other, or they would bake shadow on it. The stance brings their bones home."""
    i = len(FXP)
    FXP[n] = V((i % 8 - 3.5) * 4, 10 + 4 * (i // 8), 1.0)
    m.bone(n, tuple(FXP[n]), tuple(FXP[n] + (0, -1, 0)), 'root')
    return n


KN = [fxbone(f'fx_k{i}') for i in range(15)]
TR_ = [fxbone(f'fx_t{i}') for i in range(15)]
PUFF = [fxbone(f'fx_puff{i}') for i in range(6)]
for n in ('fx_sheet', 'fx_rollA', 'fx_rollB', 'fx_sign', 'fx_star', 'fx_wind', 'fx_wind2', 'fx_shock', 'fx_charmA', 'fx_charmB', 'fx_log', 'fx_ghost', 'fx_veil', 'fx_chip'):
    fxbone(n)

# ================================================================ trousers

LEGS = ['hips', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R']
parts = [tube([(0, .10, 1.16), (0, .10, 1.04), (0, .095, .92), (0, .09, .82)], [(.225, .19), (.27, .225), (.285, .235), (.20, .18)], sides=44, res=6, cap='flat')]
for q in (1, -1):
    parts.append(tube([(q * .14, .09, .98), (q * .185, .07, .80), (q * .225, .04, .60), (q * LX, .05, .44), (q * LX, .07, .34), (q * LX, .08, .29)], [.17, .195, .20, .185, .135, .085], sides=34, res=6))
pants = fuse(parts, voxel=.023, smooth=6, tris=5600).use('cloth')
pants.grad(INDIGO3, INDIGO2, 'z', .30, 1.05)
m.add(tidy(pants), bones=LEGS, power=5)
PC = Cast(pants)


def moon(r, a=0.0, k=.36):
    """A plump crescent."""
    t = np.radians(np.linspace(-118, 118, 17))
    o = np.stack([np.cos(t), np.sin(t)], 1)
    c = np.stack([np.cos(t[::-1]) * .80 - .36 + .0, np.sin(t[::-1]) * .885], 1)[1:-1]
    p = np.vstack([o, c]) * r
    a = math.radians(a)
    return np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1)


for q in (1, -1):                              # one crescent on each thigh, outside
    S = PC.plane((q * .22, .05, .66), (0, -q, 0), (0, 0, 1), (-q, 0, 0))
    m.add(patch(moon(.115, 40), S, .005, .025, .004, col=PAPER), bones=LEGS, power=5)

# ================================================================ body: skin, and a paper-white waistcoat

BODY = ['side.L', 'side.R', 'hips', 'waist', 'chest', 'neck', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R']
parts = [tube([(0, .10, 1.00), (0, .10, 1.12), (0, .085, 1.28), (0, .04, 1.46), (0, -.01, 1.60), (0, -.05, 1.71), (0, -.09, 1.79)],
              [(.21, .18), (.215, .18), (.245, .195), (.285, .215), (.255, .19), (.175, .15), (.13, .12)], sides=44, res=6, cap='flat')]
for q in (1, -1):
    parts.append(tube([V(q * .12, -.005, 1.60), V(q, 1, 1) * ap(-.02), V(q, 1, 1) * ap(.10), V(q, 1, 1) * ap(.20)], [.12, .135, .118, .098], sides=30, res=6))
body = fuse(parts, voxel=.0215, smooth=6, tris=6000)
body.paint(SK).grad(SK, SK2, 'z', 1.45, 1.75)
xarm = lambda v: np.abs(v[:, 0])
VE = lambda v: np.minimum(.335 + .10 * (1.60 - v[:, 2]) - xarm(v), np.where(v[:, 1] < .0, xarm(v) - .38 * np.clip(v[:, 2] - 1.36, 0, 1), 1))
crisp(body, VE, VEST, .0145)
on = np.abs(body.col[:, :3] - rgb(VEST)).sum(1) < 1e-3
body.col[on, :3] = mix(VEST, VEST2, smoothstep(body.v[on, 2], 1.1, 1.5))
sk = ~on & (body.v[:, 1] < -.05) & (np.abs(body.v[:, 0]) < .2)
body.col[sk, :3] = mix(SK2, BELLY, smoothstep(body.v[sk, 2], 1.72, 1.5))
m.add(tidy(body.use('cloth')), bones=BODY, power=5)
C = Cast(body)
for q in (1, -1):                              # collar: indigo with a vermilion lining, crossing at the sash
    for l, w, c, dx in ((.004, 1.0, VERM, -.022), (.012, 1.2, PAPER, 0)):
        Q = []
        for z in np.linspace(1.70, 1.22, 9):
            x = max(.38 * (z - 1.36), -.05 if q > 0 else -.02) + dx * (1 if z > 1.34 else 0)
            p, n = C.hit((q * x, 0, z), (0, 1, 0), 1.2)
            Q.append(p + n * l)
        Q = [V(q * .150, .03, 1.775), V(q * .155, -.06, 1.745)] + Q
        m.add(sweep(Q, [.050 * w] * len(Q), [c], n=26, section=band(1.35, .36), up=(0, -1, .3)), bones=BODY, power=5)
    P = [ap(.012) + V(0, 1, 0) * math.cos(a) * .148 + AN * math.sin(a) * .155 for a in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
    P = [C.near(p, .003) for p in P]
    m.add(hoop([p * (q, 1, 1) for p in P], .034, .012, PAPER), bones=BODY, power=5)


def wing(u, v):
    """The stiff shoulder wings of a court dress: u from the neck outwards, v from front to back."""
    w = .165 + .125 * u ** .8
    s = 2 * v - 1
    c = 1 - .22 * abs(s) ** 3 * u ** 3
    return V(.135 + .47 * u * c, .015 + s * w - .02 * u, 1.735 - .06 * math.sin(u * math.pi) * .4 + .085 * u ** 2 - .085 * s * s * (1 - .35 * u) - .02)


def wing_col(u, v):
    if u > .86 or abs(2 * v - 1) > .83:
        return PAPER
    return mix(VEST, INDIGO2, V(smoothstep(u, 0, .6)))[0]


g = slab(wing, lines(12, (.86,)), lines(12, (.085, .915)), .036, wing_col, edge=.10)
m.add(g, 'wing.L', mirror=True)
for s_ in (.30, .5, .70):                      # three pressed pleats
    Q = [wing(u, s_) + V(0, 0, .020) for u in np.linspace(.08, .80, 7)]
    m.add(bead(Q, [.004, .0075, .0085, .0085, .0085, .0075, .004], VERM if s_ == .5 else PAPER3, 2, 8), 'wing.L', mirror=True)

# ================================================================ sash

WB = ['hips', 'waist', 'side.L', 'side.R']
for z, w, t, c, l in ((1.135, .215, .016, VERM, .012), (1.135, .045, .013, GOLD, .026), (1.228, .022, .014, PAPER, .014), (1.045, .022, .014, PAPER, .010)):
    m.add(girdle(C if z > 1.1 else PC, (0, .10, z), (1, 0, 0), (0, 1, 0), w, t, c, lift=l), bones=WB, power=5)
kn = ball((.062, .045, .062), 22, 14).move(.215, -.105, 1.115).paint(VERM2).use('cloth')
m.add(tidy(kn), bones=WB, power=5)
for i, b in enumerate(SB):
    q = np.array([m.bones[n][0] for n in b] + [m.bones[b[-1]][1]])
    m.add(sweep(q, [(.62, 1), (.95, 1), (1.05, 1), (1.12, .9)], [VERM, GOLD, VERM, PAPER], (.70, .76, .92), n=16, section=band(.150, .032), up=(.9, -.4, .2), round_ends=False), bones=['hips'] + b, power=4)

# ================================================================ legs and feet

shin = sweep([(LX, .05, .46), (LX, .075, .34), (LX, .09, .22), (LX, .09, .12)], [.115, .105, .078, .075], [SK3, PAPER, INDIGO, PAPER, INDIGO, PAPER, SK], (.18, .33, .39, .53, .59, .74), n=20, sides=24, up=(0, 1, 0))
m.add(shin, bones=['leg1.L', 'leg2.L'], power=6, mirror=True)
for z, r, c in ((.302, .108, VERM),):
    m.add(hoop([(LX + math.cos(a) * r, .078 + math.sin(a) * r, z) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)], .034, .013, c), 'leg2.L', mirror=True)
foot = fuse([ball((.088, .105, .075)).move(LX, .07, .095), tube([(LX - .01, .02, .085), (LX - .055, -.11, .070), (LX - .070, -.22, .062), (LX - .068, -.275, .058)], [.078, .070, .062, .045], sides=22, res=5),
             tube([(LX + .01, .02, .085), (LX + .065, -.10, .070), (LX + .095, -.20, .062), (LX + .102, -.25, .058)], [.078, .070, .062, .045], sides=22, res=5),
             tube([(LX, .10, .085), (LX, .20, .062), (LX, .255, .055)], [.072, .060, .044], sides=20, res=5)], voxel=.0155, smooth=4, tris=1600)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .004)
foot.grad(SK3, SK, 'z', .0, .12).tint(SK2, lambda v, n: smoothstep(n[:, 2], .6, 1) * .5)
m.add(tidy(foot), 'foot.L', mirror=True)
for x, y, d in ((-.069, -.292, (-.02, -1, -.25)), (.104, -.268, (.05, -1, -.25)), (0, .272, (0, 1, -.25))):
    m.add(tidy(tube([V(LX + x, y, .068) - unit(d) * .03, V(LX + x, y, .066) + unit(d) * .015, V(LX + x, y, .055) + unit(d) * .062], [.030, .026, .006], sides=10, res=2, sharp=180).paint(PAPER).use('bone')), 'foot.L', mirror=True)

# ================================================================ arms: bands of colour wander along them

arm = sweep([ap(.06), ap(.20), ap(UA), ap(.50), ap(.66), ap(W + .01)], [.100, .098, .088, .096, .078, .066],
            [SK2, SK, VIO, SK, PALE, SK, VIO, SK, (SK, SK3)], (.22, .30, .385, .43, .455, .53, .60, .66), n=26, sides=28)
m.add(arm.use('skin'), bones=['arm1.L', 'arm2.L'], power=7, mirror=True)
for x, r, w, c in ((.600, .0905, .150, PAPER), (.532, .0975, .024, VERM), (.668, .083, .024, VERM), (.600, .0965, .020, INDIGO)):
    m.add(hoop([ap(x) + V(0, 1, 0) * math.cos(a) * r + AN * math.sin(a) * r for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)], w, .010, c), 'arm2.L', mirror=True)


def mitt(curl):
    """The hand of a climber: two fingers above, two grown together below. curl bends them."""
    def finger(y, sp, z, L, r, s):
        c = math.radians(curl) * s
        p, d = V(W + .085, y, z), 0.0
        out = [p.copy()]
        for i in range(3):
            d += c / 2.2
            p = p + V(math.cos(d), 0, -math.sin(d)) * L / 3 + V(0, sp / 3, 0)
            out.append(p.copy())
        return tube([ap(*q) for q in out], [r, r * 1.04, r * 1.02, r * .84], sides=20, res=5)
    h = [ball((.088, .078, .066), 26, 18)]
    h[0].v = np.array([ap(W + .055 + p[0], p[1], p[2]) for p in h[0].v])
    h += [tube([ap(W - .02), ap(W + .05)], [.064, .068], sides=22), finger(-.036, -.022, .018, .170, .040, 1), finger(.042, .024, .018, .160, .040, 1), finger(-.010, -.03, -.030, .135, .044, -.75 if curl < 60 else -.9)]
    g = fuse(h, voxel=.0125, smooth=4, tris=1500)
    g.paint(SK).tint(SK2, lambda v, n: smoothstep(n @ AN, .3, 1) * .7).tint(BELLY, lambda v, n: smoothstep(-(n @ AN), .55, .85) * .8)
    return tidy(g)


m.add(mitt(18), bones=['hand.L', 'fing.L'], power=5)
m.add(mitt(62).mirrored(), 'hand.R')


def knife(L=.34, w=.115, fine=True):
    """A throwing knife that points to -Y, its grip at the origin."""
    sec = [(1, 0), (0, .30), (-1, 0), (0, -.30)]
    b = tube([(0, -.085, 0), (0, -.13, 0), (0, -.20, 0), (0, -.085 - L * .6, 0), (0, -.085 - L, 0)], [w * .16, w * .36, w * .5, w * .34, 0], section=sec, res=3 if fine else 2, up=(0, 0, 1), cap='flat', sharp=30)
    b.grad(STEEL, STEEL2, 'y', -.085 - L, -.10).use('metal').surface('smooth')
    c = tidy(ball((.036, .022, .026), 16 if fine else 10, 10 if fine else 6).move(0, -.088, 0).paint(GOLD).use('metal'))
    h = sweep([(0, -.085, 0), (0, 0, 0), (0, .085, 0)], [.021, .024, .021], [VERM, PAPER, VERM, PAPER, VERM], (.26, .38, .62, .74), n=10 if fine else 4, sides=12 if fine else 7)
    r = tidy(ring(.032, .0105, 20 if fine else 12, 8 if fine else 5, sharp=180).move(0, .125, 0).paint(GOLD).use('metal'))
    return [b, c, h, r]


K0 = [g.copy() for g in knife(.40, .135)]
HR = V(-1, 1, 1)
for g in K0:                                   # one knife waits in the right hand, held across the palm
    g.rot(0, 0, 90)
    M = np.stack([V(0, 1, 0), -AD * HR, AN * HR], 1)
    v = g.v.copy()
    m.add(Geo(ap(W + .115, 0, -.022) * HR + np.stack([v[:, 0], v[:, 1], v[:, 2]], 1) @ np.array([V(0, -1, 0), AD * HR * 1.0, AN * HR]), g.f if np.linalg.det(np.array([V(0, -1, 0), AD * HR, AN * HR])) > 0 else [q[::-1] for q in g.f], g.col, g.mat, g.sharp).surface('smooth'), 'hand.R')

# ================================================================ head

neck = tube([(0, -.03, 1.62), (0, -.09, 1.76), (0, -.16, 1.88), (0, -.20, 1.96)], [(.135, .13), (.125, .13), (.135, .14), (.13, .13)], sides=28, res=5)
neck.grad(SK, SK2, 'z', 1.66, 1.9).tint(BELLY, lambda v, n: smoothstep(-n[:, 1], .15, .5))
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
skull = fuse([ball((.195, .235, .175), 40, 26).move(*hp(0, .02, .02)),
              tube([hp(0, -.05, -.005), hp(0, -.20, -.020), hp(0, -.33, -.040), hp(0, -.40, -.050)], [(.165, .135), (.140, .108), (.100, .078), (.060, .050)], sides=32, res=6),
              tube([hp(0, -.14, .10), hp(0, -.02, .20), hp(0, .14, .33), hp(0, .29, .42), hp(0, .39, .445)], [(.115, .10), (.115, .13), (.090, .135), (.058, .100), (.022, .040)], sides=30, res=7),
              ball((.13, .16, .10), 26, 16).move(*hp(.075, .10, -.05)), ball((.13, .16, .10), 26, 16).move(*hp(-.075, .10, -.05)),
              tube([hp(0, .16, -.02), hp(0, .02, -.11), hp(0, -.14, -.115), hp(0, -.27, -.095)], [(.12, .08), (.125, .085), (.098, .066), (.05, .036)], sides=26, res=6)],
             voxel=.0165, smooth=6, tris=6700)


def lip(y):
    """Height of the mouth line above HC: a long calm smile."""
    y = np.asarray(y, float)
    return -.078 + .030 * smoothstep(-y, .30, .42) * 0 + .075 * smoothstep(y, -.10, .13) - .012 * smoothstep(-y, .12, .30)


skull.grad(SK, SK2, 'z', HC[2] - .05, HC[2] + .40)
skull.tint(SK3, lambda v, n: smoothstep(v[:, 1] - HC[1], .10, .34) * smoothstep(v[:, 2], HC[2] + .12, HC[2] - .05) * .7)
crisp(skull, lambda v: np.minimum(lip(v[:, 1] - HC[1]) - (v[:, 2] - HC[2]), .16 - (v[:, 1] - HC[1]) + .3 * (v[:, 2] - HC[2])), BELLY, .0145)
m.add(tidy(skull), 'head')
F = Cast(skull)
FS = lambda q: F.plane(HC, (0, 1, 0), (0, 0, 1), (-q, 0, 0))
for q in (1, -1):
    ys = np.concatenate([np.linspace(-.385, -.10, 9), np.linspace(-.05, .135, 5)])
    Q = FS(q)([(y, float(lip(y))) for y in ys], .001)
    m.add(bead(np.vstack([Q, FS(q)([(.150, .035)], .001)]), [.007] + [.0095] * (len(ys) - 1) + [.004], '#7a1f4a', 2, 8, 'skin'), 'head')
    # Two bold bands sweep from the eye over the cheek and up the crest.
    S = FS(q)
    for pts, c, h in (([(.05, .01), (.09, .055), (.15, .075), (.205, .060), (.18, .018), (.13, -.005), (.08, -.015)], VIO, .004), ([(.00, .150), (.07, .20), (.17, .275), (.27, .335), (.285, .295), (.19, .215), (.10, .150), (.04, .120)], VIO, .004)):
        m.add(patch(rounded(pts, 5), S, h, .024, .005, col=c, mat='skin'), 'head')
    p, n = F.hit(hp(q * .038, -.36, .02), (0, .8, -.5))
    m.add(tidy(ball((.012, .012, .008), 12, 8).move(*(p + n * .001)).paint('#0f5a63').use('skin')), 'head')
Q = [F.hit(hp(x, -.6, float(lip(-.385))), (0, 1, 0))[0] for x in np.linspace(-.05, .05, 7)]
m.add(bead(Q, .0085, '#7a1f4a', 2, 8, 'skin'), 'head')
# The crest: a row of plump scales that grow and shrink evenly along the ridge.
RID = [F.hit(hp(0, y, z), d)[0] for y, z, d in ((-.20, .4, (0, .15, -1)), (-.13, .45, (0, .2, -1)), (-.05, .55, (0, .3, -1)), (.04, .6, (0, .4, -1)), (.13, .7, (0, .4, -1)), (.22, .75, (0, .4, -1)), (.31, .8, (0, .35, -1)))]
for i, p in enumerate(RID):
    s = (.55, .72, .88, 1, 1, .85, .65)[i]
    a = unit(np.asarray(RID[min(i + 1, 6)]) - RID[max(i - 1, 0)])
    up_ = unit(np.cross(np.cross(a, (0, 0, 1)), a))
    g = ball((.030 * s, .052 * s, .042 * s), 18, 12).grad(SUN2, SUN, 'z')
    m.add(tidy(g.aim(p + up_ * .008, up_, -a).use('skin')), 'head')
# Turret eyes, each on its own bone.
prof = [(.140, -.075), (.137, -.030), (.128, .012), (.118, .030), (.114, .044), (.104, .064), (.099, .076), (.086, .092), (.080, .102), (.066, .112), (.058, .110), (.050, .098), (0, .095)]
dome = lathe(prof, 36, 1, sharp=180)
r_ = np.hypot(dome.v[:, 0], dome.v[:, 1])
dome.col[:, :3] = mix(SUN, SK2, smoothstep(r_, .065, .12))
dome.tint(SK, smoothstep(r_, .118, .136))
m.add(tidy(dome.aim(EYE, ED, (0, 0, 1)).use('skin')), 'eye.L', mirror=True)
m.add(tidy(ring(.1235, .0085, 36, 8, sharp=180).move(0, 0, .022).aim(EYE, ED, (0, 0, 1)).paint(VIO).use('skin')), 'eye.L', mirror=True)
m.add(tidy(ring(.092, .0075, 32, 8, sharp=180).move(0, 0, .086).aim(EYE, ED, (0, 0, 1)).paint(VIO).use('skin')), 'eye.L', mirror=True)
m.add(ball((.058, .058, .040), 26, 14).move(0, 0, .092).aim(EYE, ED, (0, 0, 1)).paint('#ffb52a').use('glow:#ffb52a'), 'eye.L', mirror=True)
m.add(tidy(ball((.030, .030, .018), 20, 12).move(0, 0, .122).aim(EYE, ED, (0, 0, 1)).paint(INK).use('gem')), 'eye.L', mirror=True)
m.add(ball((.010, .010, .007), 12, 8).move(-.012, -.014, .139).aim(EYE, ED, (0, 0, -1)).paint('#ffffff').use('glow:#ffffff'), 'eye.L', mirror=True)

HK, HP = 1.27, V(0, -.13, 1.87)               # a big head reads better from above
for g in m.parts:
    if g.w[1][0] in ('head', 'eye.L', 'eye.R'):
        g.v = HP + (g.v - HP) * HK
for b in ('eye.L', 'eye.R'):
    h, t, p = m.bones[b]
    m.bones[b] = (HP + (h - HP) * HK, HP + (t - HP) * HK, p)

# ================================================================ the great scroll

SL, SR = .84, .185
Sax = lambda g: tidy(g.aim(SC, SA, (0, 1, 0)))


def roll(L, r, n=40, k_=21, s_=7):
    """A rolled scroll along Z: paper, brocade ends and turned gold knobs."""
    p = lathe([(0, -L * .74), (r, -L * .74), (r, -L * .3), (r, L * .3), (r, L * .74), (0, L * .74)], n, 1, sharp=50).paint(PAPER).use('cloth')
    out = [p]
    for s in (1, -1):
        b = lathe([(0, s * L * .56), (r * 1.03, s * L * .56), (r * 1.055, s * L * .575), (r * 1.055, s * L * .73), (r * 1.03, s * L * .745), (r * .40, s * L * .75), (0, s * L * .75)], n, 1, sharp=180).paint(INDIGO).use('cloth')
        k = lathe([(0, s * L * .74), (r * .42, s * L * .75), (r * .40, s * L * .80), (r * .30, s * L * .83), (r * .46, s * L * .88), (r * .52, s * L * .93), (r * .42, s * L * .98), (0, s * L)], k_, 2 if k_ > 20 else 1, sharp=180).paint(GOLD).use('metal')
        out += [b, k, ring(r * 1.06, r * .075, n, s_, sharp=180).move(0, 0, s * L * .56).paint(GOLD).use('metal'), ring(r * 1.03, r * .075, n, s_, sharp=180).move(0, 0, s * L * .74).paint(GOLD).use('metal')]
    return out


for g in roll(SL, SR):
    m.add(Sax(g), 'scroll')
sup = unit(V(0, 1, .75) - SA * (V(0, 1, .75) @ SA))    # the side of the scroll that faces up and back
ssd = np.cross(sup, SA)


def Ss(uv, h=0.0):
    """On the scroll: u along it, v round it, 0 at the side seen from above."""
    uv = np.atleast_2d(uv)
    a = uv[:, 1] / SR
    n = np.cos(a)[:, None] * sup + np.sin(a)[:, None] * ssd
    return SC + uv[:, :1] * SA + n * (SR + np.broadcast_to(h, len(uv)))[:, None]


def sign(S, c, r, col, h=.004, mat='cloth', st=.03, rim=True):
    """The painted sign of a thousand knives: a ring, a blade, a bar and a moon."""
    c = V(*c)
    out = []
    if rim:
        out.append(patch(circle(r, c, 36), S, h, st, .003, col=col, hole=circle(r * .84, c, 32), mat=mat))
    out.append(patch(np.array([(0, .66), (.17, .24), (.06, -.10), (-.06, -.10), (-.17, .24)]) * r + c, S, h, st, .003, col=col, mat=mat))
    out.append(patch(rounded([(-.36, -.20), (.36, -.20), (.36, -.32), (-.36, -.32)], 3) * r + c, S, h, st, .003, col=col, mat=mat))
    out.append(patch(circle(r * .13, c + (0, -.53 * r), 14), S, h, st, .003, col=col, mat=mat))
    return out


Sq = lambda uv, h=0.0: Ss(np.stack([-np.atleast_2d(uv)[:, 1] * 0 + np.atleast_2d(uv)[:, 0], np.atleast_2d(uv)[:, 1]], 1), h)
for g in sign(Sq, (0, 0), .185, VERM):
    m.add(g, 'scroll')
for x in (-.29, .29):                          # two cords hold it shut
    m.add(Sax(ring(SR + .008, .016, 44, 8, sharp=180).move(0, 0, x).paint(VERM).use('cloth')), 'scroll')
for q in (1, -1):                              # and a rope carries it over the shoulder and under the arm
    pass
m.add(girdle(C, (0, .02, 1.46), (1, 0, .62), (0, 1, .10), .050, .016, VERM, lift=.010), bones=BODY, power=5)
m.add(girdle(C, (0, .02, 1.46), (1, 0, .62), (0, 1, .10), .014, .020, GOLD, lift=.013), bones=BODY, power=5)

# ================================================================ tail

TR = np.interp(np.linspace(0, 1, len(TP)), [0, .08, .2, .5, .8, .96, 1], [.12, .150, .132, .108, .080, .054, .042])
cuts, cols = [], [(SK3, SK)]
for a, w_ in ((.16, .045), (.26, .018), (.32, .050), (.43, .018), (.49, .050), (.60, .018), (.655, .045), (.755, .018), (.81, .05)):
    cuts += [a, a + w_]
    cols += [PALE if w_ < .03 else VIO, SK if a < .8 else SK2]
tail = sweep(TP, TR, cols, cuts, n=60, sides=24, mat='skin', eps=.009)
m.add(given(tail, TAIL_, along_chain(tail.t, NT)))

SOLID = [g for g in m.parts if not g.w[1][0].startswith('fx') and (len(g.v) > 420 or g.w[1][0].startswith(('eye', 'hand')))]

# ================================================================ solid effects: sheet, knives, log, charms, smoke

shp = FXP['fx_sheet']
SW, SD = 3.1, .86                              # the open scroll: width and depth
wave = lambda x: .035 * math.sin(x * 4.2) + .02 * math.sin(x * 9 + 1)


def sheet(u, v):
    x = (u - .5) * SW
    return shp + V(x, (v - .5) * SD, wave(x))


def sheet_col(u, v):
    a = abs(2 * v - 1)
    return VERM if a > .90 else GOLD if a > .855 else PAPER


g = slab(sheet, np.linspace(0, 1, 26), lines(4, (.05, .0725, .9275, .95), .004), .022, sheet_col, edge=.03)
m.add(g, 'fx_sheet')
Sh = lambda uv, h=0.0: np.array([shp + V(x, -y, wave(x) + .011 + k) for (x, y), k in zip(np.atleast_2d(uv), np.broadcast_to(h, len(np.atleast_2d(uv))))])
SX = [(-1.18 + .59 * i) for i in range(5)]
for x in SX:
    for g in sign(Sh, (x, 0), .235, INK, .004, st=.12):
        m.add(g, 'fx_sheet')
for n in ('fx_rollA', 'fx_rollB'):
    for g in roll(.60, .085, 22, 14, 6):
        m.add(tidy(g.rot(90, 0, 0).move(*FXP[n])), n)
for n in KN:
    for g in knife(.52, .185, False):
        m.add(g.move(*FXP[n]), n)

lg = FXP['fx_log']
BARK, BARK2, WOOD, WOOD2 = '#a8683f', '#d99a62', '#ffe2ac', '#e5ab66'
rows = [(0, 0), (.33, 0), (.365, .02), (.36, .10), (.335, .35), (.325, .8), (.33, 1.3), (.345, 1.62), (.35, 1.70), (.335, 1.725), (.315, 1.722)]
lb = lathe(rows, 45, 2, sharp=180)
a = np.arctan2(lb.v[:, 1], lb.v[:, 0])
lb.v[:, :2] *= (1 + .022 * np.cos(a * 9) * smoothstep(np.hypot(lb.v[:, 0], lb.v[:, 1]), .30, .32) * (lb.v[:, 2] < 1.70))[:, None]
lb.col[:, :3] = mix(BARK, BARK2, .5 + .5 * np.cos(a * 9))
m.add(tidy(lb.move(*lg).use('bone')), 'fx_log')
tp_ = lathe([(.318, 1.716), (.30, 1.730), (.10, 1.734), (0, 1.735)], 48, 2, sharp=180).paint(WOOD)
m.add(tidy(tp_.move(*lg).use('bone')), 'fx_log')
for r in (.075, .145, .215, .280):             # even year rings
    m.add(tidy(ring(r, .010, 36, 5, sharp=180).scale(1, 1, .5).move(*(lg + (0, 0, 1.734))).paint(WOOD2).use('bone')), 'fx_log')
m.add(tidy(tube([lg + V(.25, .10, 1.12), lg + V(.42, .15, 1.24), lg + V(.49, .17, 1.34)], [.105, .085, .078], sides=22, res=5, cap='flat', sharp=50).paint(BARK2).use('bone')), 'fx_log')
m.add(tidy(ball((.068, .068, .012), 20, 8).aim(lg + V(.495, .172, 1.348), (.5, .15, .85)).paint(WOOD).use('bone')), 'fx_log')
P = loop3(lg + V(0, 0, 1.36), (.348, 0, 0), (0, .348, 0), 36)
m.add(hoop(P, .062, .030, PAPER, res=1), 'fx_log')
LC = Cast(Geo(lb.v.copy(), lb.f))


def charm(S, c, w, h, bone, lift=.012):
    """A paper charm with a vermilion border and the sign."""
    c = V(*c)
    m.add(patch(rounded([(-w, -h), (w, -h), (w, h), (-w, h)], 2) * .98 + c, S, lift, .05, .004, col=PAPER), bone)
    m.add(patch(np.array([(-w, -h), (w, -h), (w, h), (-w, h)]) * .84 + c, S, lift + .004, .05, .002, col=VERM, hole=np.array([(-w, -h), (w, -h), (w, h), (-w, h)]) * .70 + c), bone)
    for g in sign(S, c, w * .62, VERM, lift + .004, st=.03, rim=False):
        m.add(g, bone)


for q in (1, -1):                              # one in front and one behind
    charm(LC.plane(lg + V(0, 0, 1.06), (q, 0, 0), (0, 0, 1), (0, q, 0)), (0, 0), .145, .26, 'fx_log', .022)
SMOKE0, SMOKE1 = '#a99ddb', '#fbf8ff'


def smoke_sheet(n, P, nu, nv, a, loop=False):
    """One thin see-through sheet of smoke on bone n over P(u, v), light in the middle, fading to nothing at its free edges."""
    us, vs = np.linspace(0, 1, nu + 1)[:nu if loop else None], np.linspace(0, 1, nv + 1)
    k = nv + 1
    v = np.array([P(x, y) for x in us for y in vs])
    f = [(i * k + j, (i + 1) % len(us) * k + j, (i + 1) % len(us) * k + j + 1, i * k + j + 1) for i in range(nu) for j in range(nv)]
    g = Geo(v, f, mat='fx', sharp=180)
    e = np.array([(1 if loop else math.sin(math.pi * x) ** 1.3) * math.sin(math.pi * y) ** 1.35 for x in us for y in vs])
    g.col[:, :3] = mix(SMOKE0, SMOKE1, smoothstep(e, .15, .95))
    g.col[:, 3] = a * np.clip(e, 0, 1)
    m.add(g.move(*FXP[n]), n, fx=True)


def smoke_ring(n, R, r, ph=0.0, a=.46):
    """A loose ring that lies like a shallow dish and breaks up along its length, so that it never closes to a hard tyre."""
    def P(u, v):
        t = 2 * math.pi * u
        w = r * (1 + .30 * math.sin(3 * t + ph))
        x = R * (1 + .08 * math.sin(2 * t + ph)) + w * (2 * v - 1)
        return V(math.cos(t) * x, math.sin(t) * x, w * .55 * (2 * v - 1) ** 2 + .07 * math.sin(3 * t + ph))
    smoke_sheet(n, P, 36, 6, a, True)
    g = m.parts[-1]
    t = np.arctan2(*(g.v - FXP[n])[:, [1, 0]].T)
    g.col[:, 3] *= .55 + .45 * np.sin(2 * t + ph)


def smoke_curl(n, R, H, turn=0.0, ph=0.0, a=.80, z=0.0, w=.21):
    """A ribbon of smoke that winds outward and upward like a brush stroke, leaning away from the middle."""
    def P(u, v):
        t = math.radians(turn + 235 * u)
        x = R * (.50 + .85 * u ** .8) + w * (.75 + .5 * math.sin(math.pi * u)) * (2 * v - 1) * .88
        q = w * (.75 + .5 * math.sin(math.pi * u)) * (2 * v - 1) * .42
        return V(math.cos(t) * x, math.sin(t) * x, z + H * (u - .5) + q + .05 * math.sin(7 * u + ph))
    smoke_sheet(n, P, 26, 6, a)


# Six pieces make one puff: two rolled rings and four curls that stand round the middle.
smoke_ring(PUFF[0], .60, .26, 0)
smoke_ring(PUFF[1], .42, .22, 2)
for i in range(4):
    smoke_curl(PUFF[2 + i], .56, (.95, .75)[i % 2], 90 * i, i * 1.7, w=(.27, .22)[i % 2])


def puff(a0, L, at=(0, 0, 0), k=1.0, tall=1.0):
    """The puff over L frames from a0: it opens at once, then its sheets drift apart, turn and thin out."""
    out, at = [], np.asarray(at, float)
    grow = lambda t: 1 - (1 - t) ** 2.6
    for i in (0, 1):
        z = (.20, .92)[i] * tall
        out.append((PUFF[i], a0, a0 + L, lambda f, t, i=i, z=z: (at + V(0, 0, z + (.10, .45)[i] * t) * k, (4 * math.sin(3 * t), 0, (70, -90)[i] * t),
                                                               k * (.45 + (1.15, .95)[i] * grow(t)) * V(1, 1, 1) * V(1, 1, float(np.interp(t, (0, .55, 1), (1.1, .8, .04)))))))
    for i in range(4):
        a = math.radians(90 * i + 40)
        d = V(math.cos(a), math.sin(a), 0)
        z = (.62, .92)[i % 2] * tall
        out.append((PUFF[2 + i], a0, a0 + L, lambda f, t, d=d, i=i, z=z: (at + (d * (.02 + .34 * grow(t)) + V(0, 0, z + .38 * t)) * k, (0, 0, (75, -60)[i % 2] * t),
                                                                         k * float(np.interp(t, (0, .14, .6, 1), (.55, 1.05, 1.30, 1.55))) * V(1, 1, 1) * V(1, 1, float(np.interp(t, (0, .55, 1), (1, .9, .04)))) )))
    return out


for n, k in (('fx_charmA', 7), ('fx_charmB', 6)):
    for i in range(k):
        a = 2 * math.pi * i / k + (.4 if n[-1] == 'B' else 0)
        d = unit((math.cos(a), .35 * math.sin(a * 2), math.sin(a)))
        t = unit((-math.sin(a), .5, math.cos(a)))
        o = FXP[n] + d * (.85 + .25 * (i % 2))
        nn = unit(np.cross(t, d) + .5 * d)
        s_ = np.cross(t, nn)
        P_ = lambda u, v, o=o, t=t, s_=s_, nn=nn: o + s_ * (u - .5) * .19 + t * (v - .5) * .36 + nn * .05 * math.sin(v * math.pi)
        m.add(slab(P_, lines(3, (.13, .87), .02), lines(4, (.08, .92), .012), .016, lambda u, v: VERM if min(u, 1 - u) < .13 or min(v, 1 - v) < .08 else PAPER, edge=.1), n)
        for s in (1, -1):
            c_ = o + nn * (.05 + s * .012)
            m.add(patch(np.array([(0, .11), (.045, .02), (.016, -.10), (-.016, -.10), (-.045, .02)]), lambda uv, h=0.0, c_=c_, s_=s_, t=t, nn=nn, s=s: c_ + np.atleast_2d(uv)[:, :1] * s_ + np.atleast_2d(uv)[:, 1:2] * t + nn * s * np.broadcast_to(h, len(np.atleast_2d(uv)))[:, None] - nn * .05 * (np.atleast_2d(uv)[:, 1:2] / .18) ** 2, .004, .06, .002, col=VERM), n)

# ================================================================ light

HOT, MINT, LILA = '#f2fff6', '#5cf0c8', '#a07cff'
fxadd = lambda g, b: m.add(g, b, fx=True)


def halo(n, R, r, col, alpha, seg=52, sides=6, flat=1.0, ground=False, y=0.0):
    g = ring(R, r, seg, sides, sharp=180).scale(1, 1, flat)
    g = (g if ground else g.rot(90, 0, 0)).paint(col, alpha=alpha).use('fx', 180)
    fxadd(g.move(*(FXP[n] + (0, y, 0))), n)


def tongue(n, path, w, cols=(HOT, MINT, LILA), a=(.95, .9, .1), sides=6, res=3, prof=(0, .8, 1, .62, 0), flat=1.0, up=(0, 0, 1)):
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof) * w
    g = tube(path, [(q, q * flat) for q in pr], sides=sides, res=res, cap='none', sharp=180, up=up)
    s = where_on(path, g.v, 8)
    g.col[:, :3] = np.where((s < .5)[:, None], mix(cols[0], cols[1], smoothstep(s, .05, .5)), mix(cols[1], cols[2], smoothstep(s, .5, .95)))
    g.col[:, 3] = np.interp(s, (0, .5, 1), a)
    fxadd(g.use('fx', 180).move(*FXP[n]), n)


pol = lambda r, a, y=0.: V(r * math.cos(a), y, r * math.sin(a))
for n in TR_:                                  # a clean streak behind each knife, one metre long
    tongue(n, [(0, .05, 0), (0, .30, 0), (0, .65, 0), (0, 1.0, 0)], .040, (HOT, MINT, LILA), (.95, .8, 0), prof=(.7, 1, .6, 0), res=1)
for i, x in enumerate(SX):                     # the signs light up
    c = V(x, 0, wave(x) + .05)
    g = ring(.22, .022, 28, 5, sharp=180).paint(MINT, alpha=.95).use('fx', 180)
    fxadd(g.move(*(FXP['fx_sign'] + c)), 'fx_sign')
    g = ring(.13, .010, 24, 4, sharp=180).paint(HOT, alpha=.95).use('fx', 180)
    fxadd(g.move(*(FXP['fx_sign'] + c + (0, 0, .06))), 'fx_sign')
for i in range(12):
    a = 2 * math.pi * i / 12
    tongue('fx_star', [pol(.04, a), pol(.4, a), pol((1.35, .8)[i % 2], a)], .085, (HOT, HOT, MINT), (1, .95, .7), prof=(.3, 1, 0), res=2)
halo('fx_shock', 1.0, .035, MINT, .9)
halo('fx_shock', 1.13, .016, HOT, .9)
for n, k, s, R in (('fx_wind', 6, 1, 1.0), ('fx_wind2', 6, -1, .72)):     # crescents of wind wheel round the target
    for i in range(k):
        a = 2 * math.pi * i / k
        for w_, o, c in ((.085, 0, (HOT, MINT, '#2fb0b4')), (.036, .13, (HOT, LILA, VIO))):
            tongue(n, [pol((R - o) * (1 + .10 * t), a + s * t * 1.15, -.25 * t) for t in np.linspace(0, 1, 6)], w_, c, (.1, .95, .95), prof=(0, .5, 1, .9, 0), flat=.6)
for i in range(10):
    a = 2 * math.pi * i / 10
    tongue('fx_chip', [pol(.34, a), pol(.50, a), pol((.82, .66)[i % 2], a)], .040, (HOT, HOT, SUN), (1, .95, .8), prof=(.2, 1, 0), res=2)
halo('fx_chip', .30, .022, HOT, .95, 36)
halo('fx_veil', .80, .018, MINT, .9, 56, 6, .5, True)
halo('fx_veil', .66, .010, HOT, .9, 56, 6, .5, True)
for i in range(8):
    a = 2 * math.pi * i / 8
    c = V(math.cos(a), math.sin(a), 0) * .73
    g = ring(.045, .012, 10, 4, sharp=180).paint(LILA, alpha=.95).use('fx', 180)
    fxadd(g.move(*(FXP['fx_veil'] + c)), 'fx_veil')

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

shrink({'fx_sheet': .4, 'fx_rollA': .5, 'fx_rollB': .5, 'fx_log': .5, 'fx_charmA': .5, 'fx_charmB': .5, **{n: .7 for n in KN}})

# The ready pose: a deep, patient crouch, one hand open, the other with a knife held across the chest.
BASE = dict(
    hp=(0, .04, .815), hr=(4, 0, 8), cr=(15, 0, -4), er=(-7, 0, -2),
    fl=(.36, -.10, .15, 20, 0, 0), fr=(-.33, .22, .15, -34, 0, 0), kl=(.45, -1, 0), kr=(-.65, -1, 0),
    al=(.47, -.44, 1.27), ar=(-.30, -.42, 1.40), pl=(1, .3, -.6), pr=(-1, .1, -.5),
    dl=(-.10, -1, .22), dr=(.80, -.60, .10), nl=(.35, -.10, -1), nr=(-.35, -.55, .75), fg=(0, 0),
    ey=(0, 0, 0, 0), tk=(0, 0, 0), wg=(0,), sz=(1, 1, 1), ss=(1,))

SPR = {b: (.55, .50, .995) for b in TAIL_[:5]} | {b: (.32, .62, .5) for s in SB for b in s} | {b: (.48, .52, .96) for b in ('wing.L', 'wing.R')}


def solve(c, f, clip, L):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp']) - V(0, .09, .96) + V(0, .05, 0))
    ch = quat(c['cr'])
    B.set('waist', B.R['hips'].slerp(ch, .5))
    B.set('chest', ch)
    hd = quat(c['er'])
    B.set('neck', ch.slerp(hd, .5))
    B.set('head', hd)
    B.turn('jaw', Quaternion())
    B.turn('scroll', Quaternion())
    w = 2 * math.pi * f / 80
    for q in ('.L', '.R'):
        k, g = q[1].lower(), 1 if q == '.L' else -1
        x = c['f' + k]
        B.turn('side' + q, Quaternion())
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
        T, pole = B.at('chest', c['a' + k]), np.array(ch @ Vector(c['p' + k]))
        ad, an = AD * FLIP[q], AN * FLIP[q]
        B.set('clav' + q, ch)
        d = unit(np.array(ch.inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .15))
        B.turn('wing' + q, quat((0, -g * float(c['wg'][0]), 0)))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        B.set('hand' + q, ch @ Mq(frame3(c['d' + k], c['n' + k]) @ frame3(ad, an).T))
        B.turn('fing' + q, Quaternion(Vector((0, 1, 0)), math.radians(float(c['fg'][0 if g > 0 else 1]) * g)))
        e = c['ey'][:2] if g > 0 else c['ey'][2:]
        B.turn('eye' + q, quat((e[1], 0, e[0])))
    lift, sw, cu = c['tk']
    for i, b in enumerate(TAIL_):
        B.turn(b, quat((lift * (i < 3) + .8 * math.sin(w * 2 - i * .5), 0, sw * (i < 3) + cu + 1.6 * math.sin(w - i * .45))))
    for j, s in enumerate(SB):
        for i, b in enumerate(s):
            B.turn(b, quat(((3 + 2 * i) * math.sin(w * 2 - i * .8 + j), (2 + 2 * i) * math.sin(w * 2 - i * .8 + j * 1.3), 0)))
    if tuple(c['sz']) != (1, 1, 1):
        B.s['hips'] = tuple(c['sz'])
    if c['ss'][0] != 1:
        B.s['scroll'] = float(c['ss'][0])
    return B


# ================================================================ idle: he breathes, and his eyes watch everything

EL_ = key({0: (0, 0), 8: (0, 0), 13: (34, 16), 30: (34, 16), 35: (-28, -12), 52: (-28, -12), 58: (6, 22), 70: (6, 22), 76: (0, 0), 80: (0, 0)})
ER_ = key({0: (0, 0), 16: (0, 0), 21: (30, -14), 38: (30, -14), 44: (-34, 14), 62: (-34, 14), 68: (0, 0), 80: (0, 0)})


def breathe(f, c):
    w = 2 * math.pi * f / 80
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.016 * s, 0, -.016 * u_)
    c['hr'] = c['hr'] + V(0, 1.2 * s, 2 * s)
    c['cr'] = c['cr'] + V(-2.2 * u_, -1.2 * s, 3 * s)
    c['er'] = c['er'] + V(1.5 * u_, 3 * s, 6 * math.sin(w + .5))
    c['al'] = c['al'] + V(.01 * s, 0, .022 * u_)
    c['ar'] = c['ar'] + V(0, -.01 * s, .014 * u_)
    b = max(0, math.sin(2 * w - 1.0)) ** 2
    c['fg'] = c['fg'] + V(30 * b, 0)
    c['wg'] = c['wg'] + 3 * u_
    c['ey'] = np.concatenate([EL_(f), ER_(f)])


make('idle', 80, {}, breathe, loop=True)

# ================================================================ attack: the scroll opens, fifteen knives rise and fly

HIT = 43
MIDS = V(0, -1.35, .78)
open_ = key({9: .04, 11: .45, 15: 1.0, 17: 1.0, 52: 1.0, 58: .04})
two = lambda a, d, n, p=(1, .2, -.5): dict(al=a, ar=(-a[0], a[1], a[2]), dl=d, dr=(-d[0], d[1], d[2]), nl=n, nr=(-n[0], n[1], n[2]), pl=p, pr=(-p[0], p[1], p[2]))
ATT = {
    5: dict(hp=(0, .08, .74), hr=(8, 0, 20), cr=(24, 0, 26), er=(2, 0, -4), al=(.36, -.10, 1.90), dl=(-.3, .8, .5), nl=(.2, -.6, .8), pl=(1, -.3, .2), ey=(0, 0, 0, 0), wg=(8,)),
    7: dict(ss=(1,)),
    8: dict(ss=(1.12,)),
    9: dict(ss=(.001,)),
    10: dict(hp=(0, -.02, .80), hr=(4, 0, -4), cr=(12, 0, -10), er=(-6, 0, 0), wg=(-6,), **two((.30, -.52, 1.42), (.3, -1, 0), (0, .2, 1))),
    15: dict(hp=(0, .0, .77), hr=(4, 0, 0), cr=(14, 0, 0), er=(-2, 0, 0), wg=(6,), **two((.66, -.36, 1.40), (.8, -.6, 0), (.1, .1, 1))),
    20: dict(hp=(0, .02, .75), cr=(18, 0, 0), er=(4, 0, 0), ey=(-24, -20, 24, -20), **two((.56, -.42, 1.30), (.35, -.9, .1), (.2, -.1, -1))),
    30: dict(hp=(0, .06, .90), hr=(-2, 0, 0), cr=(0, 0, 0), er=(-10, 0, 0), ey=(10, 16, -10, 16), wg=(12,), tk=(4, 0, -.6), **two((.80, -.24, 1.62), (.6, -.35, .85), (.5, .2, -.8), (1, .3, -.8))),
    35: dict(hp=(0, .12, .84), hr=(-8, 0, 0), cr=(-10, 0, 0), er=(4, 0, 0), ey=(0, 0, 0, 0), wg=(16,), tk=(8, 0, -.6), **two((.56, .10, 1.86), (.2, .2, 1), (.1, 1, .2), (1, .4, -.4))),
    38: dict(hp=(0, -.10, .76), hr=(12, 0, 0), cr=(26, 0, 0), er=(-8, 0, 0), wg=(-8,), tk=(-5, 0, .6), fl=(.36, -.14, .15, 14, 0, 0), **two((.30, -.66, 1.55), (.1, -1, .15), (.1, .15, 1), (1, .2, -.3))),
    HIT: dict(hp=(0, -.10, .75), hr=(12, 0, 0), cr=(25, 0, 0), er=(-10, 0, 0), fl=(.36, -.14, .15, 14, 0, 0), ey=(0, 0, 0, 0), **two((.32, -.64, 1.55), (.2, -1, .3), (.1, .3, 1), (1, .2, -.3))),
    50: dict(hp=(0, -.03, .78), hr=(6, 0, 0), cr=(16, 0, 0), er=(-8, 0, 0), wg=(4,), fl=(.36, -.14, .15, 14, 0, 0), ey=(20, 10, 0, 0), **two((.62, -.40, 1.42), (.6, -.8, 0), (.1, .1, 1))),
    57: dict(hp=(0, .02, .80), cr=(14, 0, 0), er=(0, 0, 0), ey=(0, 0, 0, 0), fl=(.36, -.10, .15, 20, 0, 0), **two((.24, -.52, 1.36), (-.5, -.85, 0), (.2, -.3, .9))),
    62: dict(hp=(0, .06, .77), hr=(6, 0, 14), cr=(18, 0, 14), er=(-2, 0, -4), al=(.34, -.10, 1.86), dl=(-.3, .8, .5), nl=(.2, -.6, .8), pl=(1, -.3, .2), ss=(.001,)),
    64: dict(ss=(1.18,)),
    67: dict(ss=(.96,)),
    69: dict(ss=(1,)),
}


def knife_at(i, f):
    """Place, turn and size of one knife: out of its sign, up into a great fan, then straight at the target."""
    col = i % 5
    row = 0 if i < 4 else 1 if i < 9 else 2      # four, five and six: every blade shows in a gap of the row below
    j, k = (i, 4) if row == 0 else (i - 4, 5) if row == 1 else (i - 9, 6)
    a = math.radians((j / (k - 1) - .5) * (100, 122, 138)[row])
    f0 = 18 + abs(j - (k - 1) / 2) * .8 + row * 2.2      # leaves the paper
    f1 = f0 + 8                                   # in its place
    fly0 = 36.5 + row * .8                        # thrown
    base = MIDS + V(SX[col] * 1.0, 0, .05)
    R = 1.20 + .37 * row
    hover = V(R * math.sin(a) * 1.12, -.04 + .06 * row, 1.12 + R * math.cos(a))
    goal = V((j - (k - 1) / 2) * .40, -6.25 - .12 * row, .55 + .50 * row)
    up_ = quat((-90, 0, 0))
    out_ = quat((0, math.degrees(a), 0)) @ up_
    if f < f0:
        return None
    if f < fly0:
        t = float(smoothstep(f, f0, f1))
        p = base * (1 - t) + hover * t + V(0, 0, .03 * math.sin(f * .5 + i)) * t
        q = up_.slerp(out_, t)
        k = float(smoothstep(f, 33, 36.5))
        aimq = Vector((0, -1, 0)).rotation_difference(Vector(unit(goal - hover)))
        return p + V(0, .16, 0) * k, q.slerp(aimq, k), .35 + .65 * min((f - f0) / 4, 1)
    t = min((f - fly0) / (HIT - .2 - 36.5), 1)
    s = hover + V(0, .16, 0)
    aimq = Vector((0, -1, 0)).rotation_difference(Vector(unit(goal - s)))
    return s * (1 - t) + goal * t, aimq @ quat((0, 360 * t, 0)), 1.0


RAMP = lambda f, *k: float(np.interp(f, [a for a, _ in k], [b for _, b in k]))


def attack_fx(B):
    out = []
    o = lambda f: float(open_(min(max(f, 9), 58)))
    drop = lambda f: MIDS + V(0, .25, .35) * (1 - float(smoothstep(f, 9, 15))) + V(0, .30, .40) * float(smoothstep(f, 52, 58)) + V(0, 0, .02 * math.sin(f * .35))
    out.append(('fx_sheet', 9, 58, lambda f, t: (drop(f), (0, 0, 0), V(o(f), 1, 1))))
    for n, s in (('fx_rollA', 1), ('fx_rollB', -1)):
        out.append((n, 9, 58, lambda f, t, s=s: (drop(f) + V(s * (SW / 2 * o(f) + .05), 0, .03), (0, s * o(f) * 700, 0), (1.55 - .55 * o(f)) * RAMP(f, (9, .7), (10, 1), (57, 1), (58, .7)) * V(1, 1 / (1.55 - .55 * o(f)), 1))))
    out.append(('fx_sign', 16, 40, lambda f, t: (drop(f) + V(0, 0, RAMP(f, (16, -.14), (19, .03), (21, 0), (36, 0), (40, -.16))), (0, 0, 0), 1)))
    for i in range(15):
        a = next(f for f in range(10, 60) if knife_at(i, f))
        out.append((KN[i], a, HIT + 2, lambda f, t, i=i: (*knife_at(i, f)[:2], knife_at(i, f)[2] * RAMP(f, (HIT, 1), (HIT + 2, .3)))))
        b = 38 + (0 if i < 4 else 1 if i < 9 else 2)
        out.append((TR_[i], b, HIT + 1, lambda f, t, i=i, b=b: (*knife_at(i, f)[:2], V(1, RAMP(f, (b, .5), (b + 2, 1.7), (HIT, 1.8), (HIT + 1, .6)), 1))))
    G = V(0, -6.3, 1.05)
    out.append(('fx_star', HIT, HIT + 5, lambda f, t: (G + V(0, .35, 0), (0, 14 * (f - HIT), 0), (1.0, 1.5, 1.35, 1.0, .6, .2)[f - HIT])))
    out.append(('fx_shock', HIT, HIT + 10, lambda f, t: (G, (0, 0, 0), .4 + 1.25 * t ** .55 if t < 1 else 0)))
    out.append(('fx_wind', HIT, HIT + 17, lambda f, t: (G + V(0, .1, 0), (0, -200 * t ** .7, 0), RAMP(t, (0, .5), (.2, 1.25), (.6, 1.45), (.8, 1.1), (1, .02)))))
    out.append(('fx_wind2', HIT + 1, HIT + 15, lambda f, t: (G + V(0, .25, 0), (0, 220 * t ** .7, 0), RAMP(t, (0, .4), (.25, 1.2), (.6, 1.3), (.8, .9), (1, .02)))))
    out.append(('fx_charmA', HIT, HIT + 24, lambda f, t: (G + V(0, .15, .35 * t - .5 * t * t), (0, 110 * t ** .7, 30 * t), RAMP(t, (0, .3), (.2, 1.2), (.65, 1.6), (.85, 1.3), (1, .02)))))
    out.append(('fx_charmB', HIT, HIT + 21, lambda f, t: (G + V(0, .3, .5 * t - .4 * t * t), (0, -130 * t ** .7, -30 * t), RAMP(t, (0, .2), (.2, .75), (.65, 1.05), (.85, .85), (1, .02)))))
    return out


make('attack', 74, ATT, fx=attack_fx, hit=HIT)

# ================================================================ defend: a pane of glass where he stood, and a log

GONE, BACK_ = 10, 50
SIGN = dict(al=(.10, -.44, 1.52), ar=(-.10, -.44, 1.52), dl=(-.25, -.25, 1), dr=(.25, -.25, 1), nl=(1, -.2, .2), nr=(-1, -.2, .2), pl=(1, .1, -.6), pr=(-1, .1, -.6))
DEF = {
    5: dict(hp=(0, .06, .74), hr=(6, 0, 0), cr=(20, 0, 0), er=(6, 0, 0), sz=(1, 1, 1), ey=(-16, -12, 16, -12), wg=(-4,), **SIGN),
    GONE - 1: dict(hp=(0, .05, .78), hr=(4, 0, 0), cr=(14, 0, 0), er=(-6, 0, 0), sz=(1, 1, 1), ey=(0, 0, 0, 0), wg=(8,), **SIGN),
    GONE: dict(sz=(.001, .001, .001), hp=(0, .05, .78), cr=(14, 0, 0), er=(-6, 0, 0), hr=(4, 0, 0), wg=(8,), **SIGN),
    BACK_ - 1: dict(sz=(.001, .001, .001), hp=(0, .05, .78), cr=(14, 0, 0), er=(-6, 0, 0), hr=(4, 0, 0), wg=(8,), **SIGN),
    BACK_: dict(sz=(1, 1, 1), hp=(0, .05, .78), cr=(14, 0, 0), er=(-6, 0, 0), hr=(4, 0, 0), wg=(8,), **SIGN),
    BACK_ + 5: dict(sz=(1, 1, 1), hp=(0, .05, .84), cr=(10, 0, -4), er=(-9, 0, 2), ey=(20, 10, -10, 10)),
}
KNOCK = 28
ASIDE = V(1.05, .75, 0)


def defend_fx(B):
    out = []
    rock = lambda f: 0 if f < KNOCK else 14 * math.exp(-(f - KNOCK) / 5.5) * math.sin((f - KNOCK + 1) * 1.1)
    z = key({9: .5, 10: .65, 13: 1.06, 16: .97, 18: 1.0, 45: 1.0, 47: .95})
    out.append(('fx_log', 10, 47, lambda f, t: ((0, 0, .06 * max(0, 1 - abs(f - 14) / 3)), (-rock(f), rock(f) * .25, 0), V(RAMP(f, (10, .8), (13, 1.05), (16, 1), (45, 1), (47, .97)), RAMP(f, (10, .8), (13, 1.05), (16, 1), (45, 1), (47, .97)), z(f)))))
    side = key({GONE: 0, GONE + 1: .05, 18: 1, 43: 1, 49: 0})
    out.append(('fx_ghost', GONE, 49, lambda f, t: (ASIDE * float(side(f)) + V(0, 0, .015 * math.sin(f * .6)), (0, 0, 0), 1 + .008 * math.sin(f * 1.1))))
    out += puff(9, 15, (0, 0, 0), 1.25) + puff(45, 14, (0, 0, 0), 1.15)
    size = lambda f, a, b: float(smoothstep(f, a, a + 5) * (1 - smoothstep(f, b, b + 5)))
    out.append(('fx_veil', 13, 49, lambda f, t: (ASIDE * float(side(f)) + V(0, 0, .04), (0, 0, f * 4), size(f, 12, 44))))
    out.append(('fx_chip', KNOCK - 1, KNOCK + 6, lambda f, t: ((0, -.42, 1.10), (0, 12 * t, 0), .5 + 1.0 * t ** .5 if t < 1 else 0)))
    out.append(('fx_shock', KNOCK, KNOCK + 8, lambda f, t: ((0, -.40, 1.10), (0, 0, 0), .35 + .55 * t ** .6 if t < 1 else 0)))
    out.append(('fx_charmA', 11, 30, lambda f, t: ((0, 0, 1.2 - .3 * t), (0, 60 * t, 200 * t ** .7), RAMP(t, (0, .3), (.25, 1.0), (.7, 1.15), (1, .02)))))
    return out


bodies = make('defend', 64, DEF, fx=defend_fx, guard=(13, 45))


def ghost(B):
    """His own shape in the moment he vanishes, as one clean skin of glass: clear in the middle, bright at the rim."""
    gs = []
    for g in SOLID:
        W = m._weights(g)
        v = np.zeros_like(g.v)
        for b, w in W.items():
            R = np.array(B.R[b].to_matrix())
            v += w[:, None] * ((g.v - np.array(HEAD[b])) @ R.T + np.array(B.X[b]))
        q = Geo(v, g.f, mat='cloth')
        gs.append(q)
    g = fuse(gs, voxel=.034, smooth=5, tris=4300)
    n = g.normals()
    a = np.zeros(len(g.v))
    for yaw in (-135, 45):
        y, p = math.radians(yaw), math.radians(58)
        d = V(math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))
        a = np.maximum(a, (1 - np.abs(n @ d)) ** 3.2)
    ed = np.array([(i, j) for q in g.f for i, j in zip(q, q[1:] + q[:1])])
    deg = np.maximum(np.bincount(ed[:, 0], minlength=len(a)), 1)
    for _ in range(2):
        a = .5 * a + .5 * np.bincount(ed[:, 0], a[ed[:, 1]], len(a)) / deg
    z = g.v[:, 2]
    g.col[:, :3] = np.where((z < 1.1)[:, None], mix(LILA, MINT, smoothstep(z, .1, 1.1)), mix(MINT, '#c4ffec', smoothstep(z, 1.1, 2.1)))
    g.col[:, 3] = np.clip(.05 + 1.15 * a, 0, .92)
    g.v += FXP['fx_ghost']
    fxadd(g.use('fx', 180), 'fx_ghost')


ghost(bodies[GONE - 1])

# ================================================================ summon: he unfolds, and fifteen knives stand round him like a halo

low = dict(al=(.10, -.44, 1.50), ar=(-.13, -.42, 1.44), dl=(-.75, -.30, .55), dr=(.75, -.30, .55), nl=(.4, -.9, .1), nr=(-.4, -.9, .1), pl=(1, .1, -.6), pr=(-1, .1, -.6))
spread = two((.80, -.24, 1.62), (.6, -.35, .85), (.5, .2, -.8), (1, .3, -.8))
SUM = {
    0: dict(hp=(0, .10, .66), hr=(10, 0, 0), cr=(34, 0, 0), er=(30, 0, 0), wg=(-8,), tk=(-6, 0, .5), ey=(0, 18, 0, 18), **low),
    12: dict(hp=(0, .10, .655), hr=(10, 0, 0), cr=(35, 0, 0), er=(32, 0, 0), wg=(-8,), tk=(-6, 0, .5), ey=(0, 18, 0, 18), **low),
    18: dict(hp=(0, .08, .74), hr=(4, 0, 0), cr=(18, 0, 0), er=(12, 0, 0), ey=(0, 0, 0, 0), wg=(2,), **low),
    25: dict(hp=(0, .04, .91), hr=(-2, 0, 0), cr=(-4, 0, 0), er=(-12, 0, 0), wg=(14,), tk=(4, 0, -.6), ey=(0, 0, 0, 0), **spread),
    38: dict(hp=(0, .04, .90), hr=(-2, 0, 0), cr=(-2, 0, 0), er=(-10, 0, 0), wg=(11,), tk=(3, 0, -.5), ey=(0, 0, 0, 0), **spread),
    47: dict(hp=(0, .0, .80), hr=(5, 0, 6), cr=(17, 0, -2), er=(-6, 0, -2), wg=(-2,), al=(.40, -.52, 1.34), ar=(-.24, -.50, 1.44), ey=(0, 0, 0, 0)),
}


def summon_fx(B):
    out = []
    mid = V(0, .05, 1.25)
    for i in range(15):
        p, q, _ = knife_at(i, 33)
        d = .25 * abs(i - 7)
        a = 17 + int(d)

        def go(f, t, p=p, q=q, a=a, i=i):
            e = float(smoothstep(f, a, a + 7))
            return mid * (1 - e) + p * e + V(0, 0, .02 * math.sin(f * .45 + i)), q, RAMP(f, (a, .1), (a + 4, 1), (39, 1), (43, .02))
        out.append((KN[i], a, 43, go))
    out.append(('fx_veil', 4, 46, lambda f, t: ((0, 0, .04), (0, 0, f * 5), RAMP(f, (4, .05), (12, .95), (17, .85), (24, 1.35), (38, 1.3), (46, .02)))))
    out.append(('fx_shock', 18, 27, lambda f, t: ((0, .1, 1.35), (0, 0, 0), .4 + 1.3 * t ** .6 if t < 1 else 0)))
    out.append(('fx_charmB', 39, 57, lambda f, t: ((0, .05, 1.5 - .4 * t * t), (0, 120 * t ** .7, 40 * t), RAMP(t, (0, .5), (.2, 1.2), (.65, 1.45), (1, .02)))))
    return out


make('summon', 63, SUM, fx=summon_fx)

CARD = dict(clip='attack', frame=31, yaw=16, pitch=4, zoom=1.22, shift=(.012, .005))

if '--count' in sys.argv:
    from collections import Counter
    n = Counter()
    for g in m.parts:
        n[g.w[1][0] + ' ' + g.mat] += sum(len(q) - 2 for q in g.f)
    print(sum(n.values()), len(m.bones), n.most_common(40))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=CARD)

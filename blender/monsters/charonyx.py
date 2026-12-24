"""Charonyx, Ferryman of the Grey River: a hooded giant with a silver mask, standing in a slim boat of polished bone.

The boat is one smooth hull from a formula, the robe and its three mantles are rings of even folds, hood and mask are melted
implicit shapes (`cast`). The oar is posed freely and both hands follow it; coins, sleeves, lantern and hood trail on springs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Matrix, Vector
import forge
from forge import *

# ================================================================ kit: smooth surfaces
V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
_plain_bake = forge._bake_material


def _clean_bake(*a):
    """The bake's own crease shading streaks on wide round forms; the shading per vertex is enough."""
    out = _plain_bake(*a)
    for n in out[0].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION':
            n.inputs['Distance'].default_value = .001
    return out


forge._bake_material = _clean_bake


def ell(p, c, r, R=None):
    """Distance to an ellipsoid (R: rotation in degrees)."""
    q = p - np.asarray(c, float)
    if R is not None:
        q = q @ rotm(R)
    r = np.asarray(r, float) * np.ones(3)
    a, b = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / r ** 2, axis=1)
    return np.where(a < 1e-6, -r.min(), a * (a - 1) / np.maximum(b, 1e-9))


def cone(p, a, b, ra, rb, flat=None):
    """Distance to a bone with round ends. flat=(axis, k): squeezed along an axis."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    d = p - a - t[:, None] * (b - a)
    if flat is not None:
        ax = unit(flat[0])
        d = d + np.outer(d @ ax, ax) * (1 / flat[1] - 1)
    return np.linalg.norm(d, axis=1) - (ra + (rb - ra) * t)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k):
    return -smin(-a, -b, k)


def union(ds, k):
    d = ds[0]
    for e in ds[1:]:
        d = smin(d, e, k)
    return d


def cast(fn, lo, hi, h=.015, relax=10):
    """The surface fn = 0 as a mesh of even quads: surface nets, then sliding along the surface."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    lo = (lo + hi) / 2 - (n - 1) * h / 2
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    F = fn(G.reshape(-1, 3)).reshape(n)
    S = F < 0
    acc, cnt = np.zeros((*n, 3)), np.zeros(n)
    quads = []
    ids = np.arange(n.prod()).reshape(n)
    for k in range(3):
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[k], b[k] = slice(0, -1), slice(1, None)
        A, B = F[tuple(a)], F[tuple(b)]
        idx = np.argwhere((A < 0) != (B < 0))
        fa, fb = A[tuple(idx.T)], B[tuple(idx.T)]
        P = lo + idx * h
        P[:, k] += h * fa / (fa - fb)
        i, j = (k + 1) % 3, (k + 2) % 3
        cell = []
        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
            c = idx.copy()
            c[:, i] -= di
            c[:, j] -= dj
            np.add.at(acc, tuple(c.T), P)
            np.add.at(cnt, tuple(c.T), 1)
            cell.append(ids[tuple(c.T)])
        q = np.stack(cell, 1)
        q[fa > 0] = q[fa > 0][:, ::-1]
        quads.append(q)
    q = np.vstack(quads)[:, ::-1]
    use, inv = np.unique(q, return_inverse=True)
    v = acc.reshape(-1, 3)[use] / cnt.reshape(-1)[use][:, None]
    q = inv.reshape(q.shape)
    e = np.vstack([q[:, [i, (i + 1) % 4]] for i in range(4)])
    deg = np.bincount(e.ravel(), minlength=len(v))[:, None]

    def grad(x):
        s = h * .05
        return np.stack([(fn(x + d) - fn(x - d)) / (2 * s) for d in np.eye(3) * s], 1)
    for it in range(relax + 1):
        g = grad(v)
        g2 = np.maximum((g * g).sum(1), .05)[:, None]
        v = v - g * np.clip(fn(v), -h, h)[:, None] / g2
        if it < relax:
            s = np.zeros_like(v)
            np.add.at(s, e[:, 0], v[e[:, 1]])
            np.add.at(s, e[:, 1], v[e[:, 0]])
            d = s / deg - v
            nn = g / np.sqrt(g2)
            v = v + .6 * (d - nn * (d * nn).sum(1)[:, None])
    out = Geo(v, [tuple(x) for x in q], sharp=180)
    vol = np.einsum('ij,ij->i', v[q[:, 0]], np.cross(v[q[:, 1]], v[q[:, 2]])).sum() + np.einsum('ij,ij->i', v[q[:, 0]], np.cross(v[q[:, 2]], v[q[:, 3]])).sum()
    if vol < 0:
        out.f = [x[::-1] for x in out.f]
    return out


def crisp(g, fn, c, soft=.004):
    """Paint c where fn(v) > 0 with a clean border: points beside the line slide onto it, the faces it crosses are cut."""
    e = 1e-4
    f = fn(g.v)
    gr = np.stack([(fn(g.v + d) - fn(g.v - d)) / (2 * e) for d in np.eye(3) * e], 1)
    n = g.normals()
    gr -= n * (gr * n).sum(1)[:, None]
    g2 = (gr ** 2).sum(1)
    near = (np.abs(f) < soft * np.sqrt(g2)) & (g2 > .02)
    g.v[near] -= (gr * (f / np.maximum(g2, .02))[:, None])[near]
    f = np.where(near, 0, f)
    p0, col, v = g._p0(), g.col, g.v
    pt, side, new = {}, {0: [], 1: []}, []

    def at(k, a, b=None):
        q = (k, a) if b is None else (k, min(a, b), max(a, b))
        if q not in pt:
            pt[q] = len(new)
            t = 0 if b is None else f[a] / (f[a] - f[b])
            b = a if b is None else b
            new.append((v[a] + (v[b] - v[a]) * t, p0[a] + (p0[b] - p0[a]) * t, col[a] + (col[b] - col[a]) * t, k))
        return pt[q]
    for q in g.f:
        s = [f[i] for i in q]
        for k in ((0,) if max(s) <= 0 else (1,) if min(s) >= 0 else (0, 1)):
            w, out = (1 if k else -1), []
            for a, b in zip(q, q[1:] + q[:1]):
                if f[a] * w >= 0:
                    out.append(at(k, a))
                if f[a] * f[b] < 0:
                    out.append(at(k, a, b))
            if len(out) > 2:
                side[k].append(tuple(out))
    g.v, g.p0, g.col = (np.array([x[i] for x in new]) for i in range(3))
    on = np.array([x[3] for x in new], bool)
    g.col[on, :3] = rgb(c) if isinstance(c, str) else c(g.v[on])
    g.f, g.sharp = side[0] + side[1], 180
    return g


def cubic(x, y):
    """Natural cubic spline through the points."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    y = y[:, None] if y.ndim == 1 else y
    n, h = len(x), np.diff(x)
    A, b = np.eye(n), np.zeros_like(y)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, b)

    def f(q):
        q = np.asarray(q, float)
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, n - 2)
        hh, a, c = h[i][..., None], (x[i + 1] - q)[..., None], (q - x[i])[..., None]
        return (M[i] * a ** 3 + M[i + 1] * c ** 3) / (6 * hh) + (y[i] / hh - M[i] * hh / 6) * a + (y[i + 1] / hh - M[i + 1] * hh / 6) * c
    return f


def outward(g):
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def close(rings, caps=True):
    k, n = len(rings[0]), len(rings)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    v = np.vstack(rings)
    if caps:
        v = np.vstack([v, rings[0].mean(0), rings[-1].mean(0)])
        f += [((j + 1) % k, j, n * k) for j in range(k)] + [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, n * k + 1) for j in range(k)]
    return outward(Geo(v, f, sharp=180))


class Skin:
    """A smooth swept surface. key: values of v; path: centre points; r: (side, top, bottom) or (side, top) radii.
    up: where u = 0 points; u = 90 is `side`. pw: 2 = ellipse, more = squarer."""

    def __init__(s, key, path, r, up=(0, 0, 1), side=(1, 0, 0), pw=2.0):
        r = [(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r]
        s.key, s.c, s.r = np.asarray(key, float), cubic(key, path), cubic(key, r)
        s.up, s.sd, s.pw = unit(up), unit(side), pw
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
        return s.c(v) + U * (c * np.where(c > 0, R[..., 1], R[..., 2]))[..., None] + S * (k * R[..., 0])[..., None]

    def at(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        b = (s.key[-1] - s.key[0]) * 4e-3
        P = s.raw(u, v)
        n = np.cross(s.raw(u + .5, v) - s.raw(u - .5, v), s.raw(u, v + b) - s.raw(u, v - b))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n *= np.where(((P - s.c(v)) * n).sum(-1) < 0, -1, 1)[..., None]
        return P + n * np.asarray(h, float)[..., None]

    def body(s, seg=32, n=32, lo=None, hi=None, h=0.0):
        """The surface itself as a closed part; h(v) or a number lifts it."""
        a = np.linspace(0, 360, seg, endpoint=False)
        vs = np.linspace(s.key[0] if lo is None else lo, s.key[-1] if hi is None else hi, n)
        return close([s.at(a, np.full(seg, v), np.full(seg, h(v) if callable(h) else h)) for v in vs])


def rounded(pts, r, step=.02):
    """A closed outline (metres) with rounded corners, evenly sampled."""
    p = np.asarray(pts, float)
    n, out = len(p), []
    rs = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        q = min(rs[i], la * .48, lc * .48)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 5)]
    full = []
    for a, b in zip(out, out[1:] + out[:1]):
        full += [a + (b - a) * t for t in np.linspace(0, 1, max(1, int(math.ceil(np.linalg.norm(b - a) / step))), endpoint=False)]
    full = np.array(full)
    return full[np.linalg.norm(full - np.roll(full, 1, 0), axis=1) > 1e-6]


def shell(S, outline, t=.024, r=.035, base=-.012, crown=0.0, centre=None, inner=3, step=.030, edge=.012):
    """A smooth panel with a rolled edge, laid on a Skin. outline: [(u, v), ...], star-shaped about its centre."""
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


def ribbon(P, N, w=.045, h=.014, base=-.004, taper=(1, 1), ends=.12):
    """A raised, rounded band through the points P, standing up along the normals N."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.cross(t, N)
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    N = np.cross(s, t)
    prof = [(-.5, base), (-.5, h * .4), (-.36, h * .9), (0, h * 1.1), (.36, h * .9), (.5, h * .4), (.5, base)]
    n = len(P)
    return close([P[i] + np.array([s[i] * a * w * np.interp(i / (n - 1), [0, ends, 1 - ends, 1], [taper[0], 1, 1, taper[1]]) + N[i] * b for a, b in prof]) for i in range(n)])


def strip(S, path, w=.045, h=.014, base=-.004, step=.025, taper=(1, 1)):
    """A ribbon along [(u, v), ...] on a Skin."""
    k = np.array([S.ku, S.kv])
    p = np.asarray(path, float) * k
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(4, int(d[-1] / step))
    q = np.linspace(0, d[-1], n)
    c = np.stack([np.interp(q, d, p[:, j]) for j in (0, 1)], 1) / k
    a, b = S.at(c[:, 0], c[:, 1], 0), S.at(c[:, 0], c[:, 1], .01)
    return ribbon(a, b - a, w, h, base, taper)


def loop(path, sec, up=(0, 0, 1), centre=None):
    """A closed band: section [(outward, up), ...] in metres carried round a closed path."""
    p = np.asarray(path, float)
    n, c, up = len(p), np.asarray(p.mean(0) if centre is None else centre, float), unit(up)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    o = np.cross(t, up)
    o /= np.linalg.norm(o, axis=1, keepdims=True)
    o *= np.where(((p - c) * o).sum(1) < 0, -1, 1)[:, None]
    k = len(sec)
    v = np.vstack([p[i] + np.array([o[i] * a + up * b for a, b in sec]) for i in range(n)])
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)]
    return outward(Geo(v, f, sharp=180))


def oval(w, t, pw=3.0, n=12):
    """Section of a band with rounded edges: w high, t thick."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n
    c, s = np.cos(a), np.sin(a)
    return np.stack([np.sign(c) * np.abs(c) ** (2 / pw) * t / 2, np.sign(s) * np.abs(s) ** (2 / pw) * w / 2], 1)


def join(gs):
    out = gs[0].copy()
    for g in gs[1:]:
        out = out + g
    out.sharp = max(g.sharp for g in gs)
    return out


def turned(prof, seg=32, bev=.006, sharp=180):
    """A turned part with soft edges: every corner of the profile gets a small round."""
    p = [np.asarray(q, float) for q in prof]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        q = min(bev, la * .45, lc * .45)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        out += [s, (s + 2 * b + e) / 4, e]
    return lathe(out + [p[-1]], seg, sharp=sharp)


# ---------------------------------------------------------------- see-through parts
def fxgeo(v, f, col, al):
    c = np.ones((len(v), 4))
    c[:, :3], c[:, 3] = np.array([rgb(q) for q in col]) if not isinstance(col, str) else rgb(col), al
    return Geo(v, f, c, mat='fx')


def sheet(rows, cols, als, closed=False):
    """A surface through rows of points; one colour and one alpha (or an array) for each row."""
    n, k = len(rows), len(rows[0])
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    c = [q for q in cols for _ in range(k)]
    return fxgeo(np.vstack(rows), f, c, np.concatenate([np.broadcast_to(np.asarray(a, float), (k,)) for a in als]))


def halo(R, w, c0, c1, al=.9, n=64, z=0.0):
    """A soft ring lying flat about the origin."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    return sheet([d * r + (0, 0, z) for r in (R - w, R - w * .3, R - w * .12, R)], [c0, c0, c1, c0], [0, al * .55, al, al * .8], True)


# ================================================================ kit: motion
class Figure(Monster):
    """A monster whose card may have a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


def rotm(r):
    """Degrees about X, then Y, then Z -> matrix."""
    x, y, z = np.radians(r)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def angles(M):
    return tuple(math.degrees(a) for a in Matrix([list(r) for r in M]).to_euler('XYZ'))


def swing(a, b):
    """Smallest rotation that takes direction a to b."""
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


def basis(a, b):
    a = unit(a)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def pchip(f, fr, val):
    """Smooth through the keys without overshoot: holds hold, and passing keys do not stop."""
    x, y = np.asarray(fr, float), np.asarray(val, float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    if y.ndim == 1:
        return pchip(f, fr, y[:, None])[0]
    h, d = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = d[i - 1], d[i]
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        same = a * b > 0
        g[i] = np.where(same, (w1 + w2) / np.where(same, w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b), 1), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * g[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * g[i + 1])


OFF = 5e-4  # scale of a part that is put away


class Rig:
    """Poses the skeleton frame by frame. A clip is {frame: {channel: value}}; channels, added to the stance, are
      'bone'   rotation in degrees            'bone@'  shift in metres          'bone*'  scale (absolute)
      'end>'   shift of a limb's end point    'end~'   1 = held there, 0 = free  'bone+'  both sides, mirrored
    limbs: {end bone: dict(pole=direction of the knee, frame=bone the target moves with)}; the end keeps its own angle.
    springs: dict(bones, k, drag, grav) trail behind. props: {bone: place(f) where it is parked while switched off}."""

    def __init__(s, m, stance, limbs=None, springs=(), park=None):
        s.m, s.limbs, s.springs, s.park = m, limbs or {}, list(springs), park or {}
        s.st = s.split(stance)
        s.order, left = [], dict(m.bones)
        while left:
            for b in [b for b, (h, t, p) in left.items() if p is None or p in s.order]:
                s.order.append(b)
                del left[b]
        s.lim = {}
        for e, k in s.limbs.items():
            b2 = m.bones[e][2]
            s.lim[m.bones[b2][2]] = (m.bones[b2][2], b2, e, k)
        s.short = {}

    @staticmethod
    def split(pose):
        out = {}
        for c, v in pose.items():
            tail = c[-1] if c[-1] in '@*>~!' else ''
            n = c[:-1] if tail else c
            if n.endswith('+'):
                n = n[:-1]
                w = v if np.isscalar(v) or tail == '*' else (v[0], -v[1], -v[2]) if not tail else (-v[0], v[1], v[2])
                out[n + '.L' + tail], out[n + '.R' + tail] = v, w
            else:
                out[c] = v
        return out

    def fk(s, get):
        """get(channel, default) -> value. Returns ({bone: 4x4}, {bone: local rotation}, ...)."""
        D, loc = {}, {}
        for b in s.order:
            h, t, p = s.m.bones[b]
            P = D[p] if p else np.eye(4)
            R = rotm(get(b, (0, 0, 0))) @ rotm(s.st.get(b, (0, 0, 0)))
            l = np.asarray(get(b + '@', (0, 0, 0)), float) + s.st.get(b + '@', (0, 0, 0))
            sc = get(b + '*', s.st.get(b + '*', 1.0))
            q = get(b + '!', s.st.get(b + '!')) if b not in s.limbs else None
            if q is not None:  # aimed: what was up points along q[:3], what was in front along q[3:]
                R = basis(q[:3], q[3:]) @ basis((0, 0, 1), (0, -1, 0)).T @ R
            if b in loc:  # solved as part of a limb
                R = loc[b][0]
            M = np.eye(4)
            M[:3, :3] = R * np.asarray(sc, float) if np.isscalar(sc) or np.ndim(sc) == 0 else R @ np.diag(sc)
            M[:3, 3] = h + l - M[:3, :3] @ h
            D[b] = P @ M
            loc[b] = (R, l, sc)
            if b in s.lim:
                a1, a2, e, kw = s.lim[b]
                w = float(get(e + '~', 1.0))
                if w > 0:
                    s.reach(D, loc, get, a1, a2, e, kw, w)
                    M[:3, :3] = loc[b][0] * (sc if np.isscalar(sc) else 1)
                    M[:3, 3] = h + l - M[:3, :3] @ h
                    D[b] = P @ M
        return D, loc

    def reach(s, D, loc, get, a1, a2, e, kw, w):
        B = s.m.bones
        Pd = D[B[a1][2]]
        sc = np.linalg.norm(Pd[:3, 0])
        Pr = Pd[:3, :3] / sc
        h0, h1, h2 = B[a1][0], B[a2][0], B[e][0]
        F = D[kw.get('frame', 'root')]
        off = np.asarray(get(e + '>', (0, 0, 0)), float) + s.st.get(e + '>', (0, 0, 0))
        T = F[:3, :3] @ (h2 + off) + F[:3, 3]
        A = Pd[:3, :3] @ h0 + Pd[:3, 3]
        fr = F[:3, :3] / np.linalg.norm(F[:3, 0])
        Re = fr @ rotm(get(e, (0, 0, 0))) @ rotm(s.st.get(e, (0, 0, 0)))
        q = get(e + '!', s.st.get(e + '!'))
        if q is not None:  # what was up points along q[:3], what was in front along q[3:]
            Re = fr @ basis(q[:3], q[3:]) @ basis((0, 0, 1), (0, -1, 0)).T
        la, lb = np.linalg.norm(h1 - h0) * sc, np.linalg.norm(h2 - h1) * sc
        d = T - A
        L = np.linalg.norm(d)
        if L > (la + lb) * 1.01 and sc > .5:
            s.short[e] = max(s.short.get(e, 0), L - la - lb)
        L = min(max(L, abs(la - lb) + 1e-3), (la + lb) * .998)
        d = unit(d)
        pole = fr @ (np.asarray(get(e + '^', (0, 0, 0)), float) + kw['pole'])
        pole = unit(pole - d * (pole @ d))
        x = (la * la + L * L - lb * lb) / (2 * L)
        K = A + d * x + pole * math.sqrt(max(la * la - x * x, 0))
        E = A + d * L
        u, v = unit(K - A), unit(E - K)
        n0 = np.cross(h1 - h0, h2 - h1)
        if np.linalg.norm(n0) < 1e-6:
            n0 = np.cross(h1 - h0, -np.asarray(kw['pole'], float))
        n = np.cross(u, v)
        if np.linalg.norm(n) < 1e-6:
            n = np.cross(u, -pole)
        R1, R2 = basis(u, n) @ basis(h1 - h0, n0).T, basis(v, n) @ basis(h2 - h1, n0).T
        L1, L2, L3 = Pr.T @ R1, R1.T @ R2, R2.T @ Re
        if w < 1:
            for i, (b, q) in enumerate(((a1, L1), (a2, L2), (e, L3))):
                f = rotm(get(b, (0, 0, 0))) @ rotm(s.st.get(b, (0, 0, 0)))
                q = Matrix([list(r) for r in f]).to_quaternion().slerp(Matrix([list(r) for r in q]).to_quaternion(), w)
                q = np.array(q.to_matrix())
                L1, L2, L3 = (q if i == j else z for j, z in enumerate((L1, L2, L3)))
        for b, q in ((a1, L1), (a2, L2), (e, L3)):
            loc[b] = (q, loc.get(b, (0, np.zeros(3), 1))[1], 1.0)

    def clip(s, name, L, keys, tracks=None, wave=(), loop=False, **ev):
        T = {}
        for f, pose in keys.items():
            for c, v in s.split(pose).items():
                T.setdefault(c, {})[f] = v
        for c, t in (tracks or {}).items():
            for f, v in t.items():
                for c2, v2 in s.split({c: v}).items():
                    T.setdefault(c2, {})[f] = v2
        for c, t in T.items():
            zero = s.st.get(c) if c[-1] == '!' else 1.0 if c[-1] == '~' else s.st.get(c, 1.0) if c[-1] == '*' else (0, 0, 0)
            if c[-1] == '*' and c[:-1] in s.park:
                zero = OFF
            t.setdefault(0, zero)
            t.setdefault(L, zero)
            if c[-1] == '*' and any(np.ndim(v) for v in t.values()):
                for f, v in t.items():
                    t[f] = tuple(np.ones(3) * v)
        S = {c: (sorted(t), [t[q] for q in sorted(t)]) for c, t in T.items()}
        W = {}
        for w in wave:
            for i, b in enumerate(w['bones']):
                W.setdefault(b, []).append((w, i))

        def getter(f):
            def get(c, default):
                if c in S:
                    v = pchip(f, *S[c])
                elif c[-1] == '*' and c[:-1] in s.park:
                    v = OFF
                else:
                    v = default
                if c in W:
                    v = np.array(v, float)
                    for w, i in W[c]:
                        env = 1 if loop else math.sin(math.pi * f / L) ** .7
                        v['xyz'.index(w.get('axis', 'x'))] += env * w.get('amp', 8) * math.sin(2 * math.pi * (w.get('cycles', 1) * f / L - w.get('lag', .12) * i + w.get('phase', 0)))
                if c[-1] == '@' and c[:-1] in s.park and float(np.max(get(c[:-1] + '*', OFF))) <= OFF * 1.5:
                    b = c[:-1]
                    v = s.park[b](f) - s.m.bones[b][0]
                return v
            return get
        raw = [s.fk(getter(f)) for f in range(L + 1)]
        for b, (src, k) in getattr(s, 'follow', {}).items():   # a bone that takes part of another one's turn
            for D, loc in raw:
                q = Matrix([list(r) for r in loc[src][0]]).to_quaternion()
                loc[b] = (np.array(Matrix.Identity(3).to_quaternion().slerp(q, k).to_matrix()), loc[b][1], loc[b][2])
        for c in s.springs:
            s.trail(raw, c, L, loop)
        out = {}
        for b in s.order:
            rows = [(tuple(np.round(angles(l[b][0]), 3)), tuple(np.round(l[b][1], 5)), l[b][2] if np.ndim(l[b][2]) == 0 else tuple(l[b][2])) for _, l in raw]
            for f in range(L + 1):
                if 0 < f < L and rows[f] == rows[f - 1] == rows[f + 1]:
                    continue
                r, l, sc = rows[f]
                out.setdefault(f, {})[b] = dict(rot=r, loc=l, scale=float(sc) if np.ndim(sc) == 0 else tuple(map(float, sc)))
        s.m.clip(name, L, out, loop=loop, **ev)
        if s.short:
            print('  reach short in', name, {k: round(v, 3) for k, v in s.short.items() if v > .015})
            s.short = {}

    def trail(s, raw, c, L, loop):
        bones, k, drag, g = c['bones'], c.get('k', 60), c.get('drag', 9), c.get('grav', 0)
        B, par = s.m.bones, s.m.bones[c['bones'][0]][2]
        r = [B[b][0] for b in bones] + [B[bones[-1]][1]]

        def want(f):
            """Tips of the chain as the plain pose has them."""
            D = raw[f][0]
            P, loc = D[par], raw[f][1]
            pts, M = [], P
            for i, b in enumerate(bones):
                R, l, sc = loc[b]
                N = np.eye(4)
                N[:3, :3] = R
                N[:3, 3] = r[i] + l - R @ r[i]
                M = M @ N
                if i == 0:
                    pts.append(M[:3, :3] @ r[0] + M[:3, 3])
                pts.append(M[:3, :3] @ r[i + 1] + M[:3, 3])
            return np.array(pts)
        W = [want(f) for f in range(L + 1)]
        x, vel = W[0].copy(), np.zeros_like(W[0])
        still = None
        n, dt = 4, 1 / 120
        stiff = k * np.linspace(1.6, .7, len(x))[:, None]
        gv = V(0, 0, -g)

        def step(x, vel, q0, q1):
            for i in range(n):
                q = q0 + (q1 - q0) * (i + 1) / n
                ln = np.linalg.norm(np.diff(q, axis=0), axis=1)
                acc = (q - x) * stiff * 4 + gv - vel * drag
                vel = vel + acc * dt
                y = x + vel * dt
                y[0] = q[0]
                for j in range(1, len(y)):
                    a = y[j] - y[j - 1]
                    y[j] = y[j - 1] + a / (np.linalg.norm(a) + 1e-9) * ln[j - 1]
                vel = (y - x) / dt
                x = y
            return x, vel
        for _ in range(60):
            x, vel = step(x, vel * .9, W[0], W[0])
        vel *= 0
        still = x.copy()
        path = [still]
        for lap in range(2 if loop else 1):
            path = [x.copy()]
            for f in range(1, L + 1):
                x, vel = step(x, vel, W[f - 1], W[f])
                path.append(x.copy())
        for f in range(L + 1):
            a = float(smoothstep(L - f, 0, 12)) * (float(smoothstep(f, 0, 12)) if loop else 1)
            p = still + (path[f] - still) * a if a < 1 else path[f]
            D, loc = raw[f]
            P = D[par][:3, :3] / np.linalg.norm(D[par][:3, 0])
            Rp = P
            for i, b in enumerate(bones):
                R0 = Rp @ loc[b][0]
                u, w = unit(R0 @ (r[i + 1] - r[i])), unit(p[i + 1] - p[i])
                ang, top = math.acos(np.clip(u @ w, -1, 1)), math.radians(c.get('limit', 60))
                if ang > 1e-4:  # the swing eases off towards its limit
                    k_ = top * math.tanh(ang / top) / ang
                    w = unit(u * math.sin((1 - k_) * ang) + w * math.sin(k_ * ang)) if ang < 3.1 else u
                q = swing(u, w) @ R0
                loc[b] = (Rp.T @ q, loc[b][1], loc[b][2])
                Rp = q


def show(t0, t1, t2, t3, big=1.0):
    """Scale track of an effect: grows from t0 to t1, holds to t2, gone at t3."""
    return {t0: OFF, t1: big, t2: big, t3: OFF} if t2 > t1 else {t0: OFF, t1: big, t3: OFF}


# ================================================================ kit end

# the deck's colour is jade: armour, stone, cloth and fire; bone stays bone, bronze is the trim
BONE, SHADE = '#fff6df', '#c9c39c'
JADE, JADE2, JADE3 = '#5fae98', '#2c6a5b', '#93d6c0'
DEEP, DEEP2 = '#2f7363', '#163d36'
TEAL, PALE, INKY = '#2fcf9c', '#dcffec', '#12302c'
BRONZE, BRONZE2 = '#d08a35', '#7a3f1c'
SOIL, SOIL2 = '#5d8f80', '#2f564c'
GLOW = 'glow:#3fdca8'

SILVER, SILVER2 = '#cfe1ec', '#6a90a2'

m = Figure('charonyx', 'Charonyx, Ferryman of the Grey River', deck='Undead', attribute='DARK', type='Zombie', level=8, role='ace',
           atk=2700, defense=2700, accent='#4fe0b0', range='ranged',
           lore='He takes one coin for the crossing, and he has never once been asked for the way back. '
                'On nights without wind the river comes to him, and those who hear the oar have already paid.')


# ================================================================ finishes
def bone_(g):
    g.use('bone').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint(BONE).tint(SHADE, smoothstep(-n[:, 2], -.45, .95) * .85)


def bronze(g):
    g.use('metal').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint(BRONZE).tint(BRONZE2, smoothstep(-n[:, 2], -.4, .9) * .8)


def jade(g, a=JADE, b=JADE2, hi=JADE3):
    """Lacquered armour: dark below, light where it looks up."""
    g.use('bone').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint(a).tint(b, smoothstep(-n[:, 2], -.35, .95) * .85).tint(hi, smoothstep(n[:, 2], .35, 1) * .6)


def deep(g):
    return jade(g, DEEP, DEEP2, '#3f8f7b')


def stone_(g):
    g.use('stone', 180).surface('smooth', 1, .15)
    n = g.normals()
    return g.grad('#5f9484', '#aad2c4', 'z').tint('#e4f5ed', smoothstep(n[:, 2], .3, 1) * .5)


def cloth(g):
    g.use('cloth').surface('smooth', 1, .15)
    return g


def soil(g):
    g.use('skin').surface('smooth', 1, .15)
    return g.grad(SOIL2, SOIL, 'z')


def flame(g, axis='z', lo=None, hi=None):
    return g.grad(PALE, TEAL, axis, lo, hi).use(GLOW)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


def pair(bone, *gs):
    for g in gs:
        m.add(g, bone, mirror=True)


ax = lambda p: np.abs(p) * (1, 0, 0) + p * (0, 1, 1)


def silver(g):
    g.use('bone').surface('smooth', 1, .1)       # in the dark of the hood a mirror would only show black
    n = g.normals()
    return g.paint(SILVER).tint(SILVER2, smoothstep(-n[:, 2], -.5, .9) * .8)


# ================================================================ skeleton
PY = .32                                      # where he stands along the boat
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('boat', (0, 0, .30), (0, 0, .60), 'root')
m.bone('mist', (0, 0, .10), (0, 0, .35), 'boat')
m.bone('skirt', (0, PY, .45), (0, PY, 1.45), 'boat')
m.bone('hips', (0, PY, 1.50), (0, PY, 1.78), 'boat')
m.bone('waist', (0, PY, 1.78), (0, PY, 2.12), 'hips')
m.bone('chest', (0, PY, 2.12), (0, PY - .02, 2.66), 'waist')
m.bone('neck', (0, PY - .02, 2.72), (0, PY - .10, 2.94), 'chest')
HY = PY - .16                                 # the head hangs forward
m.bone('head', (0, HY + .04, 2.94), (0, HY + .04, 3.4), 'neck')
m.bone('eye.L', (.068, HY - .16, 3.115), (.068, HY - .26, 3.115), 'head')
HT = [(0, HY + .42, 3.43), (.10, HY + .68, 3.46), (.30, HY + .84, 3.28), (.44, HY + .86, 2.98)]
htail = m.chain('peak', HT, 'head')
m.bone('halo', (0, PY + .20, 2.70), (0, PY + .20, 3.4), 'chest')
SH, EL, WR = V(.47, PY, 2.52), V(.80, PY - .05, 2.06), V(.90, PY - .42, 1.68)
m.chain('arm', [SH, EL, WR], 'chest', '.L')
m.bone('hand.L', tuple(WR), tuple(WR + (0, -.02, -.12)), 'arm2.L')
m.bone('cape.L', tuple(SH), tuple(EL), 'chest')
m.bone('cuff.L', tuple(EL * .25 + WR * .75 + (0, .10, -.10)), tuple(EL * .25 + WR * .75 + (0, .16, -.52)), 'arm2.L')
m.mirror_bones()
OA = V(-3.0, -2.2, 2.6)                       # the oar is modelled away from the body: no shadow of it bakes in
m.bone('oar', tuple(OA), tuple(OA + (0, 0, .5)), 'root')
LN = OA + (0, -.40, 1.62)
m.bone('lantern', tuple(LN), tuple(LN - (0, 0, .5)), 'oar')
m.bone('lflame', tuple(LN - (0, 0, .42)), tuple(LN - (0, 0, .22)), 'lantern')
for n, s in (('obolL', 1), ('obolR', -1)):    # coins on chains at the belt
    m.chain(n, [(s * .17, PY - .33, 1.74), (s * .19, PY - .40, 1.52), (s * .20, PY - .43, 1.30)], 'hips')


# ================================================================ the boat: one smooth hull
Lh = 1.62
hy = lambda v: -Lh + 2 * Lh * np.asarray(v, float)
fw = cubic([0, .10, .28, .5, .72, .90, 1], [.050, .27, .52, .62, .54, .30, .050])
fk = cubic([0, .12, .32, .5, .68, .88, 1], [.86, .56, .32, .27, .32, .54, .80])
fg = cubic([0, .15, .35, .5, .65, .85, 1], [1.00, .90, .80, .775, .80, .88, .95])


def hull(v, a, h=0.0):
    """Point on the hull at v along it (bow to stern) and a degrees round it (-90 .. 90 = rim to rim), h outwards."""
    v, a = np.broadcast_arrays(np.asarray(v, float), np.asarray(a, float))

    def raw(v, a):
        w, k, g, r = fw(v)[..., 0], fk(v)[..., 0], fg(v)[..., 0], np.radians(a)
        c = np.maximum(np.cos(r), 0) ** .85
        return np.stack([w * np.sin(r), hy(v), g - (g - k) * c], -1)
    P = raw(v, a)
    b = np.clip(a, -84, 84)
    n = np.cross(raw(v, b + 1) - raw(v, b - 1), raw(v + .004, b) - raw(v - .004, b))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    n *= np.where(n[..., 2] * np.cos(np.radians(b)) - n[..., 0] * np.sin(np.radians(b)) > 0, -1, 1)[..., None]
    return P + n * np.asarray(h, float)[..., None]


a = np.linspace(-90, 90, 23)
rows = []
for v in np.linspace(0, 1, 34):
    t = .045 * min(1, float(fw(v)[0]) / .25)
    inn = hull(np.full(23, v), a[::-1]) * (V(1, 1, 1)) - 0
    c = V(0, hy(v), float(fg(v)[0]))
    inn = c + (inn - c) * (1 - t / np.maximum(np.linalg.norm(inn - c, axis=1), .05))[:, None]
    rows.append(np.vstack([hull(np.full(23, v), a), inn]))
g = bone_(close(rows))
one('boat', g)
# a jade strake under the rim, nine bone ribs a side in one even row, bronze rail
for s in (-1, 1):
    vs = np.linspace(.045, .955, 40)
    P, Q = hull(vs, np.full(40, 60. * s)), hull(vs, np.full(40, 60. * s), .01)
    one('boat', jade(ribbon(P, Q - P, .150, .020, taper=(.25, .25), ends=.22)))
    P, Q = hull(vs, np.full(40, 33. * s)), hull(vs, np.full(40, 33. * s), .01)
    one('boat', bronze(ribbon(P, Q - P, .030, .018, taper=(.4, .4))))
    for v in np.linspace(.14, .86, 9):
        aa = np.linspace(20, 86, 10) * s
        P, Q = hull(np.full(10, v), aa), hull(np.full(10, v), aa, .01)
        one('boat', bone_(ribbon(P, Q - P, .062, .040, taper=(.35, .9), ends=.25)))
    vs = np.linspace(.0, 1, 44)
    P = hull(vs, np.full(44, 90. * s))
    one('boat', bronze(Skin(vs, P - (0, 0, 0), [(.034, .030)] * 44, side=(1, 0, 0)).body(10, 44)))
# stems that rise and roll into a scroll
for s, k in ((-1, 1.0), (1, .84)):
    pts = [(1.50, .86), (1.74, .98), (1.96, 1.24), (2.06, 1.58), (1.96, 1.90), (1.70, 2.02), (1.47, 1.88), (1.44, 1.64), (1.60, 1.52), (1.73, 1.62)]
    p = [V(0, s * (1.50 + (y - 1.50) * k), .86 + (z - .86) * k) for y, z in pts]
    rr = [(.060, .085), (.088, .10), (.092, .10), (.088, .092), (.080, .084), (.072, .076), (.064, .068), (.056, .060), (.048, .052), (.038, .042)]
    key = np.concatenate([[0], np.cumsum([np.linalg.norm(q - w) for q, w in zip(p[1:], p)])])
    S = Skin(key, p, rr, up=(1, 0, 0), side=(0, 0, 1))
    one('boat', bone_(S.body(14, 44)))
    for t in (.16, .30, .44):                 # three bronze bands
        t *= key[-1]
        one('boat', bronze(S.body(18, 5, t - .028, t + .028, lambda v, t=t: .016 * math.cos((v - t) / .028 * 1.25) + .002)))
    e = p[-1] + V(0, -.012 * s, -.03)
    one('boat', bronze(turned([(0, -.060), (.052, -.060), (.074, -.05), (.080, 0), (.074, .05), (.052, .060), (0, .060)], 24).aim(e, (1, 0, 0))))
    for q in (-1, 1):
        one('boat', flame(ball((.044, .044, .022), 16, 10), 'z', -.03, .04).aim(e + V(q * .062, 0, 0), (q, 0, 0)))
one('boat', deep(Skin([0, .5, 1], [(0, -1.1, .52), (0, 0, .43), (0, 1.1, .52)], [(.24, .03), (.50, .03), (.26, .03)], pw=3).body(24, 16)))


def coin(R, t=.020, seg=28):
    """An obol: raised rim, a jade field and a small round boss, the same on both faces."""
    half = [(0, t * 1.0), (R * .28, t * 1.0), (R * .36, t * .66), (R * .68, t * .66), (R * .76, t * 1.0), (R * .93, t * 1.0), (R, t * .45)]
    return bronze(lathe(half + [(x, -z) for x, z in half[::-1]], max(16, int(seg * .75)), sharp=180))


HANG = []
for s in (-1, 1):                             # five obols a side, swinging under the rail
    for i, v in enumerate(np.linspace(.23, .77, 5)):
        p = hull(np.array(v), np.array(88. * s), .045)
        n = f'coin{i}.{"L" if s > 0 else "R"}'
        m.bone(n, tuple(p), tuple(p - (0, 0, .24)), 'boat')
        HANG.append(n)
        for j in range(2):
            one(n, bronze(ring(.022, .0085, 12, 6).scale(1, .75, 1).rot(90, 0, 90 if j else 0).move(*(p - (0, 0, .022 + .036 * j)))))
        one(n, coin(.082).rot(0, 90, 0).move(*(p - (0, 0, .160))))

# ================================================================ the pool of mist: soft clouds round the hull, still water under it
puffs = []
for i in range(16):                           # large and small in turn, with a smaller row tucked in between outside
    q = 2 * np.pi * (i + .5) / 16
    r = (.40, .27, .34, .24)[i % 4]
    puffs.append((V(.92 * math.sin(q), 1.92 * math.cos(q), .07), r))
    q += np.pi / 16
    r = (.17, .22, .15, .20)[i % 4]
    puffs.append((V(1.17 * math.sin(q), 2.18 * math.cos(q), .05), r))
cl = lambda p: smax(union([ell(p, c, (r * 1.12, r * 1.12, r * .92)) for c, r in puffs], .055), .015 - p[:, 2], .02)
g = cast(cl, (-1.50, -2.55, -.06), (1.50, 2.55, .52), .072, 8)
g.use('skin').surface('smooth', 1, .1)
n = g.normals()
g.paint('#7cc4ab').tint('#3f8f7a', smoothstep(-n[:, 2], -.70, .35)).tint('#b4e8d3', smoothstep(n[:, 2], .60, 1) * .8)
one('mist', g)
w = lathe([(0, .030), (.25, .030), (.5, .031), (.72, .030), (.90, .031), (1.0, .028), (1.0, 0), (0, 0)], 48, sharp=180)
r = np.hypot(w.v[:, 0], w.v[:, 1])
w.col[:, :3] = mix('#123f38', '#3c927c', smoothstep(r, .45, 1))
one('mist', w.use('bone').surface('smooth', 1, .05).scale(1.02, 2.02, 1))


# ================================================================ robe and mantles: rings of even folds
def rings(rows, folds, seg=96, col=('#2a6656', '#63b59d'), thick=.024, trim=None, scal=0.0, inner=True, phase=0.0):
    """rows: (z, rx, ry, cy, amp). A closed garment; trim: (from row fraction, colour) paints the hem; scal scallops it."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    k = np.linspace(0, 1, len(rows))
    f = cubic(k, np.array(rows, float))
    n = max(8, 3 * len(rows))
    fold = np.cos(folds * a + phase)
    out, inn, F, T = [], [], [], []
    for t in np.linspace(0, 1, n) if trim is None else np.sort(np.append(np.linspace(0, 1, n), [trim[0] - .004, trim[0] + .004])):
        z, rx, ry, cy, amp = f(t)
        e = 1 + amp / max(rx, .1) * fold
        dz = -scal * smoothstep(t, .35, 1) * fold
        P = np.stack([rx * e * np.sin(a), cy - ry * e * np.cos(a), z + dz], 1)
        out.append(P)
        q = P - V(0, cy, 0) * 1
        inn.append(np.stack([(rx * e - thick) * np.sin(a), cy - (ry * e - thick) * np.cos(a), z + dz + .004], 1))
        F.append(fold), T.append(np.full(seg, t))
    if inner:                                 # turned in at the hem, so that it has a real edge
        rr = out + inn[::-1][:max(3, n // 2)]
        F, T = F + F[:max(3, n // 2)], T + T[::-1][:max(3, n // 2)]
    else:
        rr = out
    g = close(rr, caps=not inner)
    F, T = np.concatenate(F), np.concatenate(T)
    if not inner:
        F, T = np.append(F, [0, 0]), np.append(T, [0, 1])
    g.use('cloth').surface('smooth', 1, .1)
    g.col[:, :3] = mix(col[0], col[1], (F * .5 + .5) * np.clip(np.interp(T, [0, .25, 1], [.7, .55, .9]), 0, 1))
    if trim:
        g.col[T > trim[0], :3] = rgb(trim[1])
    return g


C = PY
robe = rings([(2.92, .17, .17, C - .06, 0), (2.76, .36, .27, C - .02, 0), (2.50, .47, .33, C, .004), (2.10, .42, .32, C, .010), (1.76, .345, .28, C, .014),
              (1.40, .40, .34, C, .026), (.95, .455, .43, C, .038), (.47, .50, .52, C, .046)], 14, 84, inner=False, trim=(.93, '#a9dcc9'))
m.add(robe, bones=['skirt', 'hips', 'waist', 'chest'], power=5)
# belt with a great coin
ov = lambda z, rx, ry, cy=C, n=44: np.stack([rx * np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False)), cy - ry * np.cos(np.linspace(0, 2 * np.pi, n, endpoint=False)), np.full(n, z)], 1)
one('hips', deep(loop(ov(1.77, .375, .308), oval(.12, .05, 3, 10))))
for dz in (-.062, .062):
    one('hips', bronze(loop(ov(1.77 + dz, .388, .321), oval(.028, .05, 2.4, 8))))
one('hips', coin(.115, .030, 36).aim((0, C - .345, 1.77), (0, -1, .08)), flame(ball((.040, .040, .026), 18, 10), 'z', -.03, .04).aim((0, C - .380, 1.773), (0, -1, .08)))
for n, s in (('obolL', 1), ('obolR', -1)):
    p0, p1, p2 = (V(*m.bones[n + '1'][0]), V(*m.bones[n + '1'][1]), V(*m.bones[n + '2'][1]))
    for j in range(5):
        one(n + '1', bronze(ring(.026, .009, 12, 6).scale(.75, 1, 1).rot(90, 0, 90 if j % 2 else 0).move(*(p0 + (p1 - p0) * (j + .5) / 5))))
    one(n + '2', coin(.085).rot(90, 0, 0).move(*(p1 + (p2 - p1) * .40)))
    one(n + '2', coin(.062).rot(90, 0, 0).move(*(p1 + (p2 - p1) * 1.08)))

# three mantles, the lowest first
MB = ['chest', 'cape.L', 'cape.R']
for (zt, rt), rowsM, nf, sc in (((0, 0), [(2.70, .42, .30, C, 0), (2.62, .60, .42, C + .01, .004), (2.36, .74, .51, C + .02, .012), (2.02, .80, .57, C + .03, .022)], 14, .050),
                                ((0, 0), [(2.80, .34, .27, C, 0), (2.72, .56, .40, C + .01, .004), (2.52, .745, .525, C + .02, .010), (2.28, .840, .610, C + .03, .018)], 14, .044),
                                ((0, 0), [(2.90, .24, .22, C - .03, 0), (2.83, .46, .34, C, .003), (2.69, .670, .480, C + .01, .008), (2.52, .800, .580, C + .02, .014)], 14, .038)):
    g = rings(rowsM, nf, 84, trim=(.86, '#b7e6d3'), scal=sc, col=('#2f6f5e', '#6cc0a8'))
    m.add(g, bones=MB, power=3)
# the back: a great obol with a flame, where the mantles meet
bd = unit((0, 1, .42))
bc = V(0, C + .615, 2.60)
one('chest', coin(.215, .040, 48).aim(bc, bd))
fsk = Skin([0, .10, .38, .70, 1], [V(0, y, z) for y, z in ((0, -.10), (0, -.085), (.016, -.02), (.010, .065), (0, .135))], [(.012, .01), (.045, .03), (.074, .042), (.042, .028), (.004, .004)], up=(0, 1, 0))
fg_ = flame(fsk.body(18, 18), 'z', -.09, .12)
fg_.v = fg_.v @ np.stack([V(1, 0, 0), bd, np.cross(V(1, 0, 0), bd)])
one('chest', outward(fg_.move(*(bc + bd * .042))))

# ================================================================ hood and mask
hh = lambda y, z: V(0, HY + y, z)
openg = lambda p: ell(p, hh(-.33, 3.075), (.212, .36, .285))
hood = lambda p: smax(union([ell(p, hh(.06, 3.13), (.300, .335, .375)), cone(p, hh(.18, 3.30), hh(.46, 3.44), .20, .085), ell(p, hh(.10, 2.84), (.370, .345, .150))], .13), -openg(p), .045)
g = cast(hood, hh(-.36, 2.64) - (.44, 0, 0), hh(.62, 3.62) + (.44, 0, 0), .030, 10)
g.use('cloth').surface('smooth', 1, .1)
n = g.normals()
g.paint('#4f9d88').tint('#28604f', smoothstep(-n[:, 2], -.5, .7)).tint('#7accb4', smoothstep(n[:, 2], .3, 1) * .7)
g = crisp(g, lambda p: .062 - openg(p), '#b7e6d3')
g = crisp(g, lambda p: .010 - openg(p), INKY)
one('head', g)
pk = Skin([0, .6, 1.4, 2.2, 3], [hh(.36, 3.40), *[V(*q) for q in ((.04, HY + .57, 3.475), (.19, HY + .78, 3.40), (.38, HY + .87, 3.16), HT[3])]], [(.125, .125), (.092, .092), (.070, .070), (.050, .050), (.026, .026)], up=(0, 0, 1))
g = pk.body(18, 30)
g.use('cloth').surface('smooth', 1, .1).paint('#5aab95').tint('#28604f', lambda v, n: smoothstep(-n[:, 2], -.3, .8))
m.add(g, bones=['head'] + htail, power=4)
one('peak3', coin(.070).rot(0, 90, 40).move(.445, HY + .862, 2.885), bronze(ball((.036, .036, .030), 14, 8).move(.442, HY + .861, 2.985)))
eyeh = lambda p: ell(ax(p), hh(-.165, 3.112) + (.070, 0, 0), (.050, .060, .021), (0, -16, 0))


def mask(p):
    q = ax(p)
    d = ell(p, hh(-.02, 3.085), (.168, .140, .245))
    d = smin(d, ell(p, hh(-.075, 2.965), (.085, .085, .110)), .08)
    d = smin(d, cone(p, hh(-.150, 3.150), hh(-.178, 3.040), .014, .026), .045)
    d = smin(d, cone(q, hh(-.140, 3.158) + (.030, 0, 0), hh(-.085, 3.178) + (.128, 0, 0), .018, .012), .05)
    return smax(d, -eyeh(p), .012)


g = silver(cast(mask, hh(-.26, 2.80) - (.22, 0, 0), hh(.16, 3.36) + (.22, 0, 0), .0165))
one('head', crisp(g, lambda p: .005 - eyeh(p), INKY))
e = ball((.030, .018, .0135), 18, 10)
pair('eye.L', e.paint(PALE).use(GLOW).rot(0, -16, 0).move(*(hh(-.132, 3.112) + (.070, 0, 0))))
one('head', coin(.040, .012, 24).aim(hh(-.128, 3.245), (0, -1, .42)))
mk = lambda u: hh(0, 0) + u
for s in (-1, 1):                             # an inlaid tear under each eye
    zz = np.linspace(3.078, 2.965, 9)
    P = []
    for z in zz:
        x = s * (.074 - .10 * (3.078 - z))
        y = HY - .30
        for _ in range(40):                   # walk onto the mask
            y += float(mask(np.array([[x, y, z]]))[0]) * .7
        P.append((x, y, z))
    P = np.array(P)
    one('head', jade(ribbon(P, np.tile((0., -1, 0), (9, 1)), .017, .007, base=-.006, taper=(.9, .2), ends=.4)))

# the crest: a bronze arc behind him that carries seven obols
hc, hR = V(0, PY + .30, 2.86), .86
q = np.radians(np.linspace(-14, 194, 60))
P = hc + np.stack([hR * np.cos(q), 0 * q, hR * np.sin(q)], 1)
arc_ = Skin(np.linspace(0, 1, 60), P, [(.019, .019)] * 60, up=(0, 1, 0), side=(0, 0, 1))
one('halo', bronze(arc_.body(10, 48)))
for i, d in enumerate(np.linspace(6, 174, 7)):
    d = math.radians(d)
    R = .118 if i % 2 else .098
    R = .135 if i == 3 else R
    c = hc + V(math.cos(d), 0, math.sin(d)) * hR
    one('halo', coin(R, .034, 32).rot(90, 0, 0).move(*c))
    for s in (-1, 1):
        one('halo', flame(ball((.026, .014, .026), 12, 6), 'z', -.02, .03).move(*(c + (0, s * .034, 0))) if i % 2 == 0 else jade(ball((.026, .014, .026), 12, 6)).move(*(c + (0, s * .034, 0))))
for s in (-1, 1):
    c = hc + V(s * math.cos(math.radians(-14)), 0, math.sin(math.radians(-14))) * hR
    one('halo', bone_(ball((.062, .062, .062), 18, 12).move(*c)))

# ================================================================ sleeves and hands
d = WR - EL
Sl = Skin([0, .5, 1, 1.55, 2, 2.22], [SH + (-.06, .0, .03), (SH + EL) / 2 + (.02, 0, .02), EL, EL + d * .55 + (0, 0, -.02), EL + d * .84 + (0, -.0, -.06), EL + d * .97 + (0, 0, -.09)],
          [(.20, .19, .20), (.205, .17, .20), (.200, .15, .20), (.205, .13, .30), (.215, .125, .44), (.222, .125, .47)], up=(.2, -.55, .8), side=(1, 0, 0))
a = np.linspace(0, 360, 32, endpoint=False)
vv = np.concatenate([np.linspace(0, 2.08, 20), [2.10, 2.15, 2.22]])
rr = [Sl.at(a, np.full(32, v), np.full(32, .010 * math.cos(math.radians(0)) + .008 * np.cos(np.radians(a) * 8) * smoothstep(v, .6, 1.6))) for v in vv]
ri = [Sl.at(a, np.full(32, v), np.full(32, -.016)) for v in (2.21, 1.9, 1.6)]
g = close(rr + ri)
g.use('cloth').surface('smooth', 1, .1)
n = g.normals()
g.paint('#4f9d88').tint('#28604f', smoothstep(-n[:, 2], -.4, .8)).tint('#7accb4', smoothstep(n[:, 2], .3, 1) * .6)
k = np.append(np.concatenate([np.repeat(vv, 32), np.full(96, 9)]), [0, 9])
g.col[(k > 2.09) & (k < 5), :3] = rgb('#b7e6d3')
g.col[k > 5, :3] = rgb('#17403a')
m.add(g, bones=['arm1.L', 'arm2.L', 'cuff.L'], power=4, mirror=True)
for q_, bn in ((-1, 'hand.R'), (1, 'hand.L')):
    W = WR * (q_, 1, 1)
    F = W + V(0, -.03, -.10)                  # middle of the fist
    for i in range(4):
        one(bn, bone_(ring(.064 - .002 * abs(i - 1.2), .032, 20, 9).scale(1, 1.06, .96).move(*F + V(0, 0, .088 - .058 * i))))
    f = lambda p: smin(cone(p, W + (0, .10, .08), F + V(0, .055, .02), .050, .058), cone(p, F + V(q_ * .025, .06, .06), F + V(q_ * -.055, -.025, .105), .036, .029), .035)
    one(bn, bone_(cast(f, F - .20, F + .30, .030, 8)))
FIST = V(0, -.03, -.10)

# ================================================================ the oar, with the lantern at its crook
ox = lambda g: g.move(*OA)
sh = Skin([0, 1, 2], [(0, 0, -1.15), (0, 0, .2), (0, 0, 1.50)], [(.037, .037), (.036, .036), (.034, .034)], up=(0, -1, 0))
g = sh.body(14, 12)
one('oar', ox(bone_(g)))
ck = [(0, 0, 1.46), (0, .03, 1.66), (0, .0, 1.88), (0, -.14, 2.02), (0, -.31, 1.99), (0, -.395, 1.86), (0, -.36, 1.74), (0, -.28, 1.76)]
CK = Skin(np.arange(8.), ck, [(.036, .036), (.038, .038), (.038, .038), (.036, .036), (.033, .033), (.029, .029), (.024, .024), (.018, .018)], up=(1, 0, 0), side=(0, 0, 1))
one('oar', ox(bone_(CK.body(14, 34))), ox(bronze(ball((.036, .036, .036), 16, 10).move(0, -.27, 1.765))))
for z, w in ((-1.02, .10), (-.62, .05), (.0, .05), (.80, .05), (1.44, .08)):
    one('oar', ox(bronze(turned([(0, -w / 2), (.046, -w / 2), (.056, -w * .2), (.056, w * .2), (.046, w / 2), (0, w / 2)], 20, .008).move(0, 0, z))))
# blade: a long smooth leaf with a bronze rim line and a flame sign
bl = Skin([0, .18, .5, .85, 1], [(0, 0, -1.02), (0, 0, -1.18), (0, 0, -1.48), (0, 0, -1.88), (0, 0, -2.02)], [(.050, .040), (.120, .040), (.205, .034), (.170, .028), (.060, .018)], up=(0, -1, 0), pw=2.3)
one('oar', ox(jade(bl.body(28, 26))))
for s in (0, 180):
    one('oar', ox(bronze(strip(bl, [(s, .05), (s, .80)], .030, .014, taper=(1, .2)))))

ln = lambda g: g.move(*LN)
prof = [(0, -.135), (.030, -.135), (.045, -.155), (.115, -.215), (.165, -.235), (.170, -.262), (.120, -.268), (0, -.268)]
one('lantern', ln(bronze(ring(.036, .011, 18, 8).rot(90, 0, 90).move(0, 0, -.03))), ln(bronze(ring(.026, .010, 16, 8).rot(90, 0, 0).move(0, 0, -.088))), ln(bronze(turned(prof, 32))))
one('lantern', ln(bronze(turned([(0, -.60), (.05, -.60), (.075, -.575), (.150, -.560), (.158, -.530), (.115, -.515), (0, -.515)], 32))))
for i in range(6):
    q = 2 * np.pi * i / 6
    o_ = V(math.cos(q), math.sin(q), 0)
    one('lantern', ln(bone_(Skin([0, .5, 1], [o_ * .125 + (0, 0, -.255), o_ * .165 + (0, 0, -.395), o_ * .125 + (0, 0, -.535)], [(.014, .014), (.016, .016), (.014, .014)], up=o_, side=(-o_[1], o_[0], 0)).body(8, 10))))
fl = lambda p: union([ell(p, (0, 0, -.44), (.085, .085, .072)), cone(p, (0, 0, -.42), (.0, -.012, -.29), .070, .008)], .04)
one('lflame', ln(flame(cast(fl, (-.12, -.12, -.53), (.12, .12, -.26), .017), 'z', -.48, -.31)))

# ================================================================ effects
PARK = {}


def fx(n, p=(0, 0, 0), up=(0, 0, .2)):
    m.bone(n, tuple(p), tuple(V(*p) + up), 'root')
    PARK[n] = lambda f: V(0, .3, 1.6)


def spark(R, r, n=4, turn=0, al=1.0):
    """A flat star with curved sides and a bright heart, facing the sky."""
    a = np.radians(turn) + np.linspace(0, 2 * np.pi, n * 8, endpoint=False)
    k = np.abs(np.cos(n * (a - np.radians(turn)) / 2)) ** 5
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    q = (r + (R - r) * k)[:, None]
    return sheet([d * 1e-3, d * q * .45, d * q * .8, d * q], ['#f2fffb', PALE, TEAL, TEAL], [al, al, .9 * al, .8 * al], True)


# the river: one band that winds from the blade to the target; its nodes slide along the path as it grows and runs dry
RIV = cubic([0, .14, .34, .56, .78, 1], [(-.85, -1.75, .22), (-1.25, -2.55, .62), (-.55, -3.55, 1.02), (.75, -4.45, 1.22), (.62, -5.55, 1.28), (-.10, -6.45, 1.05)])
RW = cubic([0, .15, .5, .85, 1], [.10, .34, .56, .72, .62])
NS, KS = 10, 7


def river(s, u, h=0.0):
    """Point at s along the band and u (-1 .. 1) across it, h above."""
    s = np.asarray(s, float)
    p, t = RIV(s), RIV(s + .004) - RIV(s - .004)
    side = np.cross(t, (0, 0, 1))
    side /= np.linalg.norm(side, axis=-1, keepdims=True)
    w = RW(s)[..., 0] * (1 + .07 * np.sin(s * 34 + np.sign(u) * 1.2))
    return p + side * (u * w)[..., None] + np.array([0, 0, 1.]) * (h + .20 * w * (1 - u * u) + .035 * np.sin(s * 30 + u * 4))[..., None]


RIVER = []
US = [(-1, TEAL, .98), (-.93, PALE, 1), (-.84, TEAL, .92), (-.55, '#27b98b', .84), (-.47, PALE, .96), (-.39, '#27b98b', .84), (-.08, '#1d9c76', .80), (0, PALE, .96), (.08, '#1d9c76', .80),
      (.39, '#27b98b', .84), (.47, PALE, .96), (.55, '#27b98b', .84), (.84, TEAL, .92), (.93, PALE, 1), (1, TEAL, .98)]
for i in range(NS + 1):
    fx(f'fx_river{i}', RIV(i / NS))
    RIVER.append(f'fx_river{i}')
ss = np.linspace(0, 1, 61)
g = sheet([river(ss, np.full(61, u)) for u, _, _ in US], [c for _, c, _ in US], [a_ for _, _, a_ in US])
m.add(g, bones=RIVER, power=3)
GHOST = []
for i in range(6):                            # the passengers
    n = f'fx_ghost{i}'
    fx(n)
    s = Skin([0, .10, .30, .55, .8, 1], [(0, -.25, .0), (0, -.215, .0), (0, -.06, .02), (0, .20, .0), (.05, .48, .05), (-.02, .74, .0)], [(.02, .02), (.115, .125), (.180, .195), (.130, .130), (.065, .060), (.006, .006)])
    g = s.body(26, 20)
    n_ = g.normals()
    g.col[:, :3] = mix('#2ea583', '#f0fff8', smoothstep(n_[:, 2] - g.v[:, 1] * .6, -.7, .9))
    g.col[:, 3] = .96
    m.add(g.use('fx'), n)
    for q_ in (-1, 1):
        m.add(ball((.030, .022, .048), 12, 8).paint('#0f3a31', 1).use('fx').rot(-24, 0, 0).move(q_ * .066, -.225, .072), n)
    m.add(ball((.024, .020, .030), 12, 8).paint('#0f3a31', 1).use('fx').move(0, -.250, -.030), n)
    GHOST.append(n)
fx('fx_flood')                                # where the river breaks: a crown of waves
aa = np.linspace(0, 2 * np.pi, 72, endpoint=False)
for R0, H, k, ph, al in ((1.05, 1.45, 8, 0, .92), (.72, 1.85, 6, .4, .92)):
    rows, cs, als = [], [], []
    wv = .5 + .5 * np.cos(k * aa + ph)
    for t, c_, a_ in ((0, TEAL, .35), (.25, '#27b98b', .70), (.55, '#27b98b', .80), (.82, TEAL, .92), (.93, PALE, 1), (1.0, '#f4fff9', 1)):
        z = H * t * (.50 + .50 * wv)
        r_ = R0 * (.72 + .42 * t ** 1.6 + .16 * t * wv)
        rows.append(np.stack([r_ * np.cos(aa), r_ * np.sin(aa), z], 1)), cs.append(c_), als.append(a_)
    m.add(sheet(rows, cs, als, True), 'fx_flood')
fx('fx_ring')
m.add(halo(1.0, .20, TEAL, PALE, n=56), 'fx_ring')
fx('fx_ring2')
m.add(halo(1.0, .20, TEAL, PALE, n=56), 'fx_ring2')
fx('fx_dip')
m.add(halo(.62, .20, TEAL, PALE, n=44), 'fx_dip')
m.add(halo(.34, .10, TEAL, PALE, .8, 36).move(0, 0, .01), 'fx_dip')
fx('fx_hit')
m.add(spark(1.7, .26, 4, 45), 'fx_hit')
m.add(spark(1.0, .24, 4, 0).move(0, 0, .03), 'fx_hit')


def strap(P, w, c0=TEAL, c1=PALE, al=1.0, y=0.0):
    """A clear flat bar through points in the XZ plane, bright along its middle."""
    P = np.asarray(P, float)
    P = np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1)
    t = np.gradient(P, axis=0)
    s = np.cross(t, (0, 1, 0))
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    return sheet([P - s * w / 2 - (0, 0, 0), P - s * w * .22 - (0, .02, 0), P + s * w * .22 - (0, .02, 0), P + s * w / 2], [c0, c1, c1, c0], [.85 * al, al, al, .85 * al])


for sd, n in ((1, 'fx_gateL'), (-1, 'fx_gateR')):   # two leaves of mist: arched, barred, each with a scroll
    fx(n)
    top_ = cubic([0, .35, .7, 1], [3.15, 2.95, 2.45, 1.75])
    W_ = 1.85
    xs = np.linspace(0, 1, 17)
    ro = np.array([(.02, .03)] + [(.02, 3.15 * k) for k in (.33, .66)] + [(.02 + W_ * x, float(top_(x)[0])) for x in xs] + [(W_ + .02, .9), (W_ + .02, .03)])
    face = [np.stack([np.full(17, 0) + .02 + W_ * xs, np.full(17, .03), float(k) * top_(xs)[:, 0]], 1) for k in (0, .25, .5, .75, 1)]
    parts = [sheet(face, ['#1d9c76', '#27b98b', '#27b98b', TEAL, TEAL], [.62, .50, .42, .46, .60]), strap(spline(ro, 2), .13)]
    for x in (.22, .42, .62, .82):
        parts.append(strap([(W_ * x, .06), (W_ * x, .6), (W_ * x, 1.0)], .060, al=.95, y=-.01))
        parts.append(strap([(W_ * x, 1.18), (W_ * x, float(top_(x)[0]) * .6), (W_ * x, float(top_(x)[0]) - .08)], .060, al=.95, y=-.01))
    for z in (1.02, 1.16):
        parts.append(strap([(.05, z), (W_ * .5, z), (W_, z)], .055, al=.95, y=-.015))
    q = np.linspace(0, 1, 40)
    rr_ = .46 * (1 - q) ** .8 + .05
    an = np.pi * .5 + q * np.pi * 3.2
    parts.append(strap(np.stack([.62 + rr_ * np.cos(an), 1.92 + rr_ * np.sin(an)], 1), .085, c0='#e9fff6', c1='#f6fffb', y=-.05))
    for i, (x, r) in enumerate(((.12, .24), (.50, .32), (.92, .26), (1.34, .34), (1.72, .24))):
        g = ball((r * 1.15, r * .8, r * .85), 16, 10).move(x, -.05, r * .45)
        nn = g.normals()
        g.col[:, :3] = mix('#4fb596', '#f2fffa', smoothstep(nn[:, 2], -.5, .8))
        g.col[:, 3] = .97
        parts.append(g.use('fx'))
    for g in parts:
        g.v *= (sd, 1, 1)
        m.add(g, n)
fx('fx_seal')                                 # the sign that lights where the leaves meet
g = halo(.52, .14, TEAL, PALE, n=44)
g2 = spark(.40, .10, 4, 0)
for e in (g, g2):
    e.v = e.v[:, [0, 2, 1]] * (1, -1, 1)
    m.add(e, 'fx_seal')

aim_ = lambda up, front: tuple(up) + tuple(front)
OP, OD = V(.08, -.47, 2.08), V(-.50, .20, .86)   # the oar at rest: its middle, and which way its lantern end points
GR, GL = .30, -.20                            # grips along the shaft: right hand, left hand


def oar(p, d, f=(0, -1, 0)):
    return {'oar@': tuple(V(*p) - OP), 'oar!': aim_(unit(d), f)}


grip = lambda b, t: tuple(OA + (0, 0, t) - FIST - m.bones[b][0])
STANCE = {'oar@': tuple(OP - OA), 'oar!': aim_(unit(OD), (-.35, -1, 0)), 'hips': (2, 0, -4), 'waist': (5, 0, -2), 'chest': (6, 0, -2), 'neck': (3, 0, 4), 'head': (-8, 0, 6),
          'hand.R>': grip('hand.R', GR), 'hand.L>': grip('hand.L', GL), 'hand.R': (0, 0, 20), 'hand.L': (0, 0, -30)}
LIMBS = {'hand.L': dict(pole=(.9, .5, -.7), frame='oar'), 'hand.R': dict(pole=(-.9, .5, -.7), frame='oar')}
SPR = [dict(bones=htail, k=45, drag=8, limit=40), dict(bones=['lantern'], k=30, drag=4, limit=35), dict(bones=['cuff.L'], k=40, drag=7, limit=30), dict(bones=['cuff.R'], k=40, drag=7, limit=30),
       dict(bones=['obolL1', 'obolL2'], k=45, drag=5, limit=40), dict(bones=['obolR1', 'obolR2'], k=45, drag=5, limit=40)] + [dict(bones=[n], k=50, drag=4, limit=40) for n in HANG]
rig = Rig(m, STANCE, LIMBS, SPR, PARK)
rig.follow = {'cape.L': ('arm1.L', .30), 'cape.R': ('arm1.R', .30)}


def put(T, n, path, sc):
    T[n + '@'] = {f: tuple(V(*p) - m.bones[n][0]) for f, p in path.items()}
    T[n + '*'] = sc
    return T


flick = lambda L: {f: (1 + .05 * math.sin(2 * math.pi * f / 16), 1 + .10 * math.sin(2 * math.pi * f / 16 + 1), 1 + .05 * math.sin(2 * math.pi * f / 16)) for f in range(0, L + 1, 4)}

# ================================================================ idle: the boat rocks on the mist
bob = {f: (0, 0, .030 * math.sin(2 * math.pi * f / 80)) for f in range(0, 81, 10)}
rig.clip('idle', 80, {
    20: {'head': (1, 0, 4)}, 40: {'head': (2, 0, -10), 'waist': (1, 0, -1), 'chest': (2.5, 0, -1)}, 60: {'head': (0, 0, -6)},
}, {'boat@': bob, 'mist@': {f: (0, 0, -v[2]) for f, v in bob.items()}, 'boat': {0: (0, 0, 0), 20: (.8, 1.2, 0), 40: (0, 0, 0), 60: (-.8, -1.2, 0), 80: (0, 0, 0)}, 'lflame*': flick(80),
    'mist': {0: (0, 0, 0), 20: (-.8, -1.2, 0), 40: (0, 0, 0), 60: (.8, 1.2, 0), 80: (0, 0, 0)},
    'oar@': {0: (0, 0, 0), 40: (.02, .02, .035), 80: (0, 0, 0)}, 'oar!': {0: aim_(unit(OD), (-.35, -1, 0)), 40: aim_(unit(OD + (.03, .03, 0)), (-.35, -1, 0)), 80: aim_(unit(OD), (-.35, -1, 0))},
    'eye+*': {0: 1., 30: 1., 32: (1, 1, .1), 33: (1, 1, .1), 36: 1., 80: 1.}}, loop=True)

# ================================================================ attack: one stroke of the oar, and the river comes
K_ = {
    7: {**oar((.08, -.50, 2.24), (-.36, .52, .78), (-.3, -1, 0)), 'boat': (-1.5, 0, 0), 'chest': (-4, 0, 6), 'head': (2, 0, 0)},
    14: {**oar((-.02, -.56, 2.44), (.10, 1.0, .12), (0, -.1, 1)), 'boat': (-3, 0, 0), 'waist': (-6, 0, -8), 'chest': (-10, 0, -10), 'head': (6, 0, 10)},
    20: {**oar((-.18, -.46, 2.30), (.58, .66, .50), (.1, -.6, .8)), 'boat': (-3, -2, 0), 'waist': (-4, 0, -16), 'chest': (-6, 0, -16), 'head': (4, 0, 22)},
    26: {**oar((-.20, -.42, 1.98), (.40, .36, .84), (.2, -1, .3)), 'boat': (2, -4, 0), 'boat@': (0, .06, -.05), 'waist': (8, 0, -14), 'chest': (10, 0, -14), 'head': (-6, 0, 20)},
    31: {**oar((-.16, -.62, 2.04), (.50, .60, .66), (.1, -.8, .5)), 'boat': (4, -3, 0), 'boat@': (0, -.12, -.04), 'waist': (10, 0, -4), 'chest': (12, 0, -4), 'head': (-14, 0, 6)},
    36: {**oar((-.12, -.76, 2.24), (.66, .70, .36), (0, -.3, .95)), 'boat': (5, 0, 0), 'boat@': (0, -.26, .02), 'waist': (8, 0, 8), 'chest': (10, 0, 8), 'head': (-14, 0, -10)},
    52: {**oar((-.12, -.74, 2.26), (.64, .72, .33), (0, -.3, .95)), 'boat': (4, 0, 0), 'boat@': (0, -.24, .02), 'waist': (7, 0, 7), 'chest': (9, 0, 7), 'head': (-12, 0, -9)},
    62: {**oar((.04, -.50, 2.30), (-.18, .84, .50), (-.2, -.7, .6)), 'boat': (-1, 0, 0), 'boat@': (0, -.06, .03), 'waist': (0, 0, 0), 'chest': (-2, 0, 0), 'head': (2, 0, 0)},
    70: {**oar((.08, -.47, 2.09), (-.46, .26, .85), (-.35, -1, 0)), 'boat': (.6, 0, 0), 'boat@': (0, 0, -.01), 'chest': (1, 0, 0)},
}
T = {'lflame*': flick(76)}
DP = V(-.95, -1.55, .30)
put(T, 'fx_dip', {0: DP, 76: DP}, {23: OFF, 26: .9, 31: 1.25, 36: OFF})
for i, n in enumerate(RIVER):
    pts, sc, tn = {}, {24: OFF, 63: OFF}, {}
    si, d0 = i / NS, None
    ang = lambda s: math.atan2(*(RIV(min(s + .01, 1)) - RIV(max(s - .01, 0)))[:2])
    for f in range(25, 63):
        head = 1.06 * (float(np.clip((f - 25) / 18, 0, 1)) ** .85) + .01
        tail = 1.02 * float(np.clip((f - 47) / 14, 0, 1)) ** 1.3
        s = float(np.clip(si, tail, min(head, 1)))
        pts[f] = RIV(s) + (0, 0, .04 * math.sin(f * .5 - si * 9))
        # full width in the middle, a rounded point at both running ends
        k = float(smoothstep(head - s, 0, .16)) if head < 1.05 else 1.0
        k = min(k, float(smoothstep(s - tail, 0, .18))) if tail > 0 else k
        sc[f] = max(.03, k)
        t_ = ang(si) - ang(s)
        t_ = (t_ + math.pi) % (2 * math.pi) - math.pi
        tn[f] = (0, 0, math.degrees(t_))
    sc[25] = sc[62] = .02
    put(T, n, pts, sc)
    T[n] = tn
for i, n in enumerate(GHOST):
    t0 = 28 + 2 * i
    u = (-.45, .5, 0, -.5, .45, 0)[i]
    pts, aims = {}, {}
    for f in range(t0, t0 + 17, 2):
        s = min((f - t0) / 15, .985)
        p = river(np.array(s), np.array(float(u)), .24 + .07 * math.sin(s * 9 + i))
        d = RIV(min(s + .02, 1)) - RIV(max(s - .02, 0))
        pts[f], aims[f] = p, aim_((0, 0, 1), d)
    q = 2 * math.pi * i / 6
    E = RIV(1.)
    pts[t0 + 21] = E + V(.55 * math.cos(q), .45 * math.sin(q), 1.05)
    pts[t0 + 26] = E + V(.95 * math.cos(q), .75 * math.sin(q), 1.75)
    aims[t0 + 21] = aims[t0 + 26] = aim_(unit((-math.cos(q) * .5, .6, .8)), unit((math.cos(q), -.4 + math.sin(q) * .5, .7)))
    aims[0] = aims[t0]
    aims[76] = aims[t0 + 26]
    put(T, n, pts, {t0: OFF, t0 + 3: 1.1, t0 + 21: 1.0, t0 + 27: OFF})
    T[n + '!'] = aims
E = V(-.10, -6.45, .04)
put(T, 'fx_flood', {0: E, 76: E}, {40: OFF, 43: (1.0, 1.0, .75), 46: (1.12, 1.12, 1.1), 50: (1.2, 1.2, .95), 57: OFF})
T['fx_flood'] = {40: (0, 0, -20), 57: (0, 0, 30)}
put(T, 'fx_ring', {0: E, 76: E}, {42: OFF, 45: 1.3, 50: 2.2, 54: OFF})
put(T, 'fx_ring2', {0: E, 76: E}, {47: OFF, 50: 1.2, 56: 2.0, 60: OFF})
put(T, 'fx_hit', {0: E + (0, 0, 1.2), 76: E + (0, 0, 1.2)}, {41: OFF, 44: 1.1, 46: 1.0, 50: OFF})
rig.clip('attack', 76, K_, T, hit=44)

# ================================================================ defend: the boat turns side on, a gate of mist closes
YAW = 74
turned_ = {'boat': (0, 0, YAW), 'mist': (0, 0, -YAW * .0), 'hips': (0, 0, -30), 'waist': (2, 0, -16), 'chest': (2, 0, -12), 'neck': (0, 0, -8), 'head': (-2, 0, -10)}
hold = {**turned_, **oar((.08, -.50, 2.08), (-.40, .12, .90), (0, -1, 0))}
K_ = {
    4: {'boat': (0, 2, -8), 'waist': (0, 0, -4), 'head': (0, 0, 6), **oar((.10, -.47, 2.12), (-.50, .16, .85), (-.35, -1, 0))},
    13: hold, 26: hold,
    28: {**hold, 'boat': (0, -4, YAW), 'boat@': (0, .10, -.02), 'head': (-6, 0, -10)}, 33: {**hold, 'boat': (0, 2, YAW), 'boat@': (0, .03, 0)}, 38: hold, 46: hold,
    56: {'boat': (0, -1.5, -3), 'hips': (0, 0, 0), 'waist': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0), **oar((.08, -.47, 2.09), (-.48, .19, .86), (-.35, -1, 0))},
}
T = {'lflame*': flick(64)}
GY = -1.95
for n, s in (('fx_gateL', 1), ('fx_gateR', -1)):
    put(T, n, {6: (s * 1.7, GY + .3, .02), 14: (0, GY, .02), 28: (0, GY + .12, .02), 33: (0, GY, .02), 45: (0, GY, .02), 52: (s * 1.6, GY + .3, .02)},
        {5: OFF, 10: (1, 1, .9), 14: 1., 16: (1, 1, 1.05), 19: 1., 45: 1., 52: OFF})
    T[n] = {6: (0, 0, 62 * s), 14: (0, 0, 14 * s), 16: (0, 0, 10 * s), 28: (0, 0, 17 * s), 33: (0, 0, 12 * s), 45: (0, 0, 12 * s), 52: (0, 0, 62 * s)}
put(T, 'fx_seal', {0: (0, GY - .16, 1.80), 64: (0, GY - .16, 1.80)}, {14: OFF, 17: 1.15, 20: 1., 26: 1., 28: 1.6, 33: 1., 42: 1., 46: OFF})
put(T, 'fx_ring', {0: (0, GY, .05), 64: (0, GY, .05)}, {13: OFF, 16: .9, 20: 1.7, 23: OFF, 26: OFF, 29: 1.1, 34: 2.1, 38: OFF})
rig.clip('defend', 64, K_, T, guard=(14, 45))


# ================================================================ summon: the boat comes in with one slow stroke, and he lifts the lantern
K_ = {
    0: {**oar((.10, .60, 1.92), (-.42, .42, .80), (-.35, -1, 0)), 'boat@': (0, 1.05, -.12), 'boat': (3, 0, 10), 'waist': (8, 0, 4), 'chest': (9, 0, 5), 'neck': (8, 0, 0), 'head': (18, 0, -6)},
    14: {**oar((.10, .17, 2.02), (-.46, .02, .88), (-.35, -1, 0)), 'boat@': (0, .62, -.03), 'boat': (1, 2, 6), 'waist': (4, 0, -4), 'chest': (4, 0, -6), 'neck': (6, 0, 0), 'head': (14, 0, 2)},
    26: {**oar((.08, -.36, 2.12), (-.48, .10, .87), (-.35, -1, 0)), 'boat@': (0, .10, .04), 'boat': (-2.5, -1, 1), 'waist': (0, 0, 0), 'chest': (-3, 0, 0), 'neck': (0, 0, 0), 'head': (4, 0, 0)},
    36: {**oar((-.08, -.53, 2.32), (-.44, -.30, .85), (-.35, -1, 0)), 'boat@': (0, -.05, .02), 'boat': (1.5, 0, 0), 'waist': (-3, 0, -3), 'chest': (-7, 0, -4), 'neck': (-4, 0, 0), 'head': (-6, 0, 2)},
    46: {**oar((-.07, -.51, 2.31), (-.45, -.27, .85), (-.35, -1, 0)), 'boat@': (0, -.03, .01), 'boat': (-.6, 0, 0), 'waist': (-3, 0, -3), 'chest': (-6, 0, -4), 'neck': (-4, 0, 0), 'head': (-6, 0, 2)},
}
T = {'eye+*': {0: (1, 1, .06), 24: (1, 1, .06), 31: (1.2, 1, 1.5), 46: (1.2, 1, 1.4), 62: 1.}, 'lflame*': {0: .5, 24: .6, 34: (1.3, 1.5, 1.3), 46: (1.2, 1.35, 1.2), 62: 1.}}
put(T, 'fx_ring', {0: (0, 0, .05), 62: (0, 0, .05)}, {28: OFF, 32: 1.5, 40: 2.6, 45: OFF})
put(T, 'fx_ring2', {0: (0, 0, .06), 62: (0, 0, .06)}, {34: OFF, 38: 1.4, 46: 2.4, 51: OFF})
for i, n in enumerate(GHOST):                   # the passengers rise from the mist and circle him once
    pts, aims = {}, {}
    for f in range(12, 57, 4):
        q = 2 * math.pi * i / 6 + (f - 12) * .085
        z, r_ = .55 + (f - 12) * .062 + .12 * (i % 2), 1.45 - (f - 12) * .008
        pts[f] = V(r_ * math.cos(q), .1 + r_ * math.sin(q), z)
        aims[f] = aim_((0, 0, 1), unit((-math.sin(q), math.cos(q), .22)))
    pts[0], aims[0], pts[62], aims[62] = pts[12], aims[12], pts[56], aims[56]
    put(T, n, pts, {13 + 2 * i: OFF, 19 + 2 * i: 1., 44 + i: 1., 52 + i: OFF})
    T[n + '!'] = aims
rig.clip('summon', 62, K_, T)


def card():
    """The lantern held out over the bow, the river winding behind."""
    K_ = {5: {'boat': (-3, 3, 0), 'waist': (2, 0, 4), 'chest': (2, 0, 6), 'head': (-4, 0, 14)}}
    T = {}
    for i, n in enumerate(GHOST[:4]):
        p, d = [((1.62, .10, 1.30), (-.25, -1, .25)), ((-1.25, .75, 1.35), (-.7, -.7, .25)), ((1.30, 1.10, 2.15), (-.6, -1, .1)), ((-1.45, -.9, .85), (-.75, -.7, .1))][i]
        put(T, n, {0: p, 10: p}, {0: 1.25, 10: 1.25})
        T[n + '!'] = {0: aim_((0, 0, 1), d), 10: aim_((0, 0, 1), d)}
    rig.springs = []
    rig.clip('card', 10, K_, T)


m.card_pose = card

if __name__ == '__main__':
    if '--count' in sys.argv:
        t = {}
        for g in m.parts:
            t[g.w[1][0]] = t.get(g.w[1][0], 0) + sum(len(q) - 2 for q in g.f)
        print(sorted(t.items(), key=lambda q: -q[1])[:40])
    m.finish(ao=.34, ao_dist=.40, ao_tint='#3f7a6a', card=dict(clip='card', frame=5, yaw=34, pitch=7, zoom=1.2))

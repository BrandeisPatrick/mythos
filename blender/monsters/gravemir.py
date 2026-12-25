"""Gravemir, the Last Gravedigger: a broad skeleton knight with a gravestone for a shield and a spade for a halberd.

Armour is laid on smooth swept forms (`Skin`), bones and helmet are melted implicit shapes (`cast`). `Rig` poses the skeleton
frame by frame: feet and both hands are solved from targets, so weapon and shield go exactly where a clip puts them.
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

m = Figure('gravemir', 'Gravemir, the Last Gravedigger', deck='Undead', attribute='EARTH', type='Zombie', level=5, role='medium',
           atk=2100, defense=2300, accent='#4fe0b0', range='melee', reach=3.9,
           lore='He buried the whole village, one after another, and did it well. '
                'When the work ran out he began again at the first grave, with the same spade, in the other direction.')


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

# ================================================================ skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .02, 1.04), (0, .02, 1.16), 'root')
m.bone('waist', (0, .02, 1.16), (0, .02, 1.38), 'hips')
m.bone('chest', (0, .02, 1.38), (0, .02, 1.80), 'waist')
m.bone('belly', (0, -.02, 1.18), (0, -.02, 1.40), 'waist')
m.bone('neck', (0, .01, 1.84), (0, -.01, 1.96), 'chest')
m.bone('head', (0, -.01, 1.96), (0, -.01, 2.3), 'neck')
m.bone('jaw', (0, -.02, 2.05), (0, -.18, 1.98), 'head')
m.bone('eye.L', (.068, -.150, 2.135), (.068, -.25, 2.135), 'head')
PL = [(0, .02, 2.36), (0, .14, 2.54), (0, .32, 2.60), (0, .50, 2.52)]
plume = m.chain('plume', PL, 'head')
m.chain('arm', [(.47, .02, 1.70), (.72, .05, 1.32), (.76, -.08, .92)], 'chest', '.L')
m.bone('hand.L', (.76, -.08, .92), (.76, -.10, .80), 'arm2.L')
m.bone('pad.L', (.40, .02, 1.74), (.72, .02, 1.80), 'chest')
m.chain('leg', [(.21, .02, 1.02), (.28, -.05, .57), (.30, .03, .15)], 'hips', '.L')
m.bone('foot.L', (.30, .03, .15), (.30, -.20, .05), 'leg2.L')
HY = 1.10                                     # height of the belt
for n, (x, y) in dict(back=(0, .20), front=(0, -.19)).items():
    s = 1 if y > 0 else -1
    m.chain(n, [(x, y, HY - .02), (x, y + .07 * s, .84), (x, y + .11 * s, .58), (x, y + .13 * s, .34)][:4 if s > 0 else 3], 'hips')
m.chain('side', [(.25, .05, HY - .02), (.35, .07, .86), (.40, .08, .64)], 'hips', '.L')
m.mirror_bones()
HR, HL = V(*m.bones['hand.R'][0]) + (0, -.02, -.07), V(*m.bones['hand.L'][0]) + (0, -.02, -.07)   # middle of each fist
m.bone('halberd', tuple(HR), tuple(HR + (0, 0, .5)), 'hand.R')
m.bone('shield', tuple(HL), tuple(HL + (0, 0, .5)), 'hand.L')

# ================================================================ trunk: spine, ribs and fire under a short cuirass
for i, z in enumerate((1.17, 1.245, 1.32, 1.395)):
    f = lambda p: union([ell(p, (0, .10, z), (.062, .055, .036)), ell(ax(p), (.07, .11, z), (.036, .026, .022)), ell(p, (0, .165, z), (.018, .036, .026))], .03)
    one('hips' if i == 0 else 'waist' if i < 3 else 'chest', bone_(cast(f, (-.15, 0, z - .07), (.15, .24, z + .07), .0245, 6)))
t = np.linspace(0, 2 * np.pi, 36, endpoint=False)
for z, rx, ry in ((1.40, .235, .185), (1.315, .205, .165), (1.235, .165, .14)):
    one('waist', bone_(loop(np.stack([rx * np.sin(t), .0 - ry * np.cos(t), z + .035 * np.cos(t)], 1), oval(.046, .034, 2.4, 10))))
fl = lambda p: union([ell(p, (0, -.01, 1.24), (.105, .09, .08)), cone(p, (0, -.01, 1.26), (0, .0, 1.45), .085, .02)], .05)
one('belly', flame(cast(fl, (-.14, -.14, 1.12), (.14, .12, 1.50), .026), 'z', 1.18, 1.42))

cu = Skin([1.36, 1.44, 1.56, 1.70, 1.80, 1.865], [(0, .02, z) for z in (1.36, 1.44, 1.56, 1.70, 1.80, 1.865)],
          [(.275, .215, .20), (.330, .265, .235), (.395, .305, .270), (.400, .275, .265), (.310, .205, .215), (.170, .135, .145)], up=(0, -1, 0), pw=2.25)
one('chest', deep(cu.body(40, 15)))
# breastplates, side plates and the back, each a calm round shell with a clear gap
pair('chest', jade(shell(cu, [(5, 1.475), (5, 1.775), (44, 1.790), (72, 1.70), (74, 1.52), (40, 1.440)], .034, .06, crown=.012, step=.047)))
pair('chest', jade(shell(cu, [(176, 1.45), (178, 1.60), (146, 1.665), (146, 1.790), (118, 1.775), (104, 1.66), (104, 1.50), (138, 1.43)], .032, .05, centre=(136, 1.60), step=.047)))
for z, w, up_ in ((1.380, .056, 0), (1.853, .040, 0)):
    a = np.linspace(0, 360, 41)[:-1]
    P = cu.at(a, np.full(40, z), 0)
    one('chest', bronze(loop(P, oval(w, .040, 2.6, 10))))
one('chest', bronze(strip(cu, [(0, 1.42), (0, 1.80)], .050, .046, taper=(.6, .6))))
# front: a flame-shaped window of light on a bronze boss
fz = cu.at(0, 1.615, .035)
one('chest', bronze(turned([(0, .030), (.070, .030), (.082, .044), (.100, .040), (.108, .0), (0, 0)], 36).aim(fz, (0, -1, .12))))
one('chest', flame(ball((.058, .058, .030), 24, 12), 'z', -.03, .05).aim(fz + V(0, -.030, .004), (0, -1, .12)))
# back: the sign of the spade in a bronze ring
bz = cu.at(180, 1.70, .010)
bd = unit((0, 1, .30))
one('chest', bronze(turned([(.150, 0), (.150, .040), (.166, .056), (.190, .052), (.200, .030), (.200, 0)], 40).aim(bz - bd * .02, bd)))
one('chest', deep(turned([(0, .036), (.152, .030), (.152, 0), (0, 0)], 28).aim(bz - bd * .02, bd)))


def plate2(o, t, h=.011, mat=bronze, k=3):
    """A smooth raised sign from a mirrored outline [(x, z), ...]; front towards -Y."""
    o = np.array(o, float)
    o = np.vstack([o, (o * (-1, 1))[::-1]])
    o = rounded(o, .02, .027)
    c = o.mean(0)
    rows = []
    for w, y in ((1, .012), (1, -t * .5), (.94, -t * .9), (.82, -t), (.5, -t * 1.12), (.02, -t * 1.18)):
        q = c + (o - c) * w
        rows.append(np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], 1))
    return mat(close(rows))


SPADE = [(.026, .105), (.026, .040), (.078, .030), (.084, -.030), (.052, -.085), (.004, -.122)]
def face_to(g, c, d, up=(0, 0, 1)):
    """Turn a sign that looks to -Y so that it looks along d, at c."""
    d = unit(d)
    u = unit(np.asarray(up, float) - d * np.dot(up, d))
    g.v = g.v @ np.stack([np.cross(u, -d) * -1, -d, u]) if False else g.v @ np.stack([np.cross(-d, u), -d, u]) + c
    return g


sg = plate2(SPADE, .022, mat=lambda g: g.paint(TEAL).tint(PALE, lambda v, n: smoothstep(v[:, 2], -.09, .06)).use(GLOW))
one('chest', face_to(sg, bz + bd * .018, bd))

# ================================================================ belt, tassets, cloth
hp = lambda p: union([ell(p, (0, .03, 1.03), (.21, .15, .10)), ell(ax(p), (.17, .03, 1.02), (.10, .11, .10))], .07)
one('hips', bone_(cast(hp, (-.32, -.17, .88), (.32, .22, 1.18), .040, 6)))
oval_at = lambda z, rx, ry, n=40, cy=.02: np.stack([rx * np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False)), cy - ry * np.cos(np.linspace(0, 2 * np.pi, n, endpoint=False)), np.full(n, z)], 1)
one('hips', deep(loop(oval_at(HY + .005, .265, .215), oval(.105, .05, 3, 10))))
for dz in (-.052, .062):
    one('hips', bronze(loop(oval_at(HY + dz, .276, .226), oval(.026, .05, 2.4, 10))))
one('hips', bronze(turned([(0, .040), (.052, .040), (.066, .052), (.084, .046), (.092, 0), (0, 0)], 36).aim((0, -.212, HY + .005), (0, -1, .05))))
one('hips', flame(ball((.046, .046, .022), 20, 10), 'z', -.03, .04).aim((0, -.250, HY + .008), (0, -1, .05)))


def drape(path, w0, w1, folds, amp, side, face, n=9, k=33, scal=.05, thick=.020):
    """A hanging cloth in even folds with a scalloped hem: a closed sheet, wide along `side`."""
    P = cubic(np.linspace(0, 1, len(path)), path)
    side, face = unit(side), unit(face)
    s = np.linspace(-1, 1, k)
    front, back = [], []
    for v in np.linspace(0, 1, n):
        w = w0 + (w1 - w0) * v ** .8
        fold = np.cos(s * np.pi * folds)
        a = amp * smoothstep(v, 0, .6)
        q = P(v) + np.outer(s * w, side) + np.outer(fold * a + (1 - s ** 2) * .03, face)
        q[:, 2] -= scal * smoothstep(v, .55, 1) * fold
        front.append(q + face * thick / 2)
        back.append(q - face * thick / 2)
    rows = [np.vstack([a, b[::-1]]) for a, b in zip(front, back)]
    g = close(rows)
    g.sharp = 60
    v, u = np.repeat(np.linspace(0, 1, n), 2 * k), np.tile(np.concatenate([s, s[::-1]]), n)
    v, u = np.append(v, [0, 1]), np.append(u, [0, 0])
    f = np.cos(u * np.pi * folds) * .5 + .5
    g.col[:, :3] = mix('#24594d', '#4d9c86', f * .75 + .25 * (1 - v))
    g.col[:, :3] = g.col[:, :3] * (1 - (smoothstep(v, .84, .90)[:, None])) + rgb('#a9dcc9') * smoothstep(v, .84, .90)[:, None]
    return cloth(g)


bp = [m.bones['back1'][0], m.bones['back2'][0], m.bones['back3'][0], m.bones['back3'][1]]
m.add(drape([(0, .20, HY), *bp[1:]], .19, .34, 3, .026, (1, 0, 0), (0, 1, .2), n=13, k=37), bones=['back1', 'back2', 'back3'], power=4)
fp = [m.bones['front1'][0], m.bones['front2'][0], m.bones['front2'][1]]
m.add(drape([(0, -.19, HY), *fp[1:]], .105, .150, 2, .018, (1, 0, 0), (0, -1, .2), n=13, k=25), bones=['front1', 'front2'], power=4)
# tassets: two rounded plates on each hip, the lower under the upper
for z0, z1, h, w, a0 in ((1.12, .86, .040, .165, 74), (.965, .66, .012, .175, 78)):
    ts = Skin([0, .5, 1], [(.235, .03, z0), (.330, .035, (z0 + z1) / 2), (.375, .04, z1)], [(.19, .055), (.205, .06), (.17, .05)], up=(1, 0, .2), side=(0, 1, 0), pw=2.3)
    pair('side1.L' if z0 > 1 else 'side2.L', jade(shell(ts, [(-80, .03), (80, .03), (84, .55), (52, .90), (0, 1.0), (-52, .90), (-84, .55)], h + .012, .05, base=h - .022, crown=.012, step=.047)),
         bronze(strip(ts, [(-79, .50), (-52, .82), (0, .925), (52, .82), (79, .50)], .034, h + .026, base=h, taper=(.7, .7))))

# ================================================================ pauldrons: three lames, each with a rolled bronze edge
pc, pd = V(.455, .02, 1.70), unit((.74, 0, .67))


def lame(R, a0, a1, th=.026):
    a = np.radians(np.linspace(a0, a1, 6))
    out = [(R * math.sin(q), R * math.cos(q)) for q in a]
    inn = [((R - th) * math.sin(q), (R - th) * math.cos(q)) for q in a[::-1]]
    return lathe(out + inn if a0 > 0 else out + inn[:-1] + [(0, R - th)], 36, sharp=180)


for R, a0, a1 in ((.300, 0, 58), (.290, 50, 84), (.280, 76, 108)):
    R *= .98
    sq = lambda g: g.scale(1.02, 1.0, .92).aim(pc, pd, (0, -1, 0))
    pair('pad.L', sq(jade(lame(R, a0, a1))), sq(bronze(ring(R * math.sin(math.radians(a1)) - .002, .0155, 36, 7).move(0, 0, R * math.cos(math.radians(a1))))))
# the sign of the spade on each shoulder
pair('pad.L', face_to(plate2(np.array(SPADE) * 1.15, .030), pc + pd * .272 + V(.02, 0, .0), unit((.86, 0, .52))))


# ================================================================ limbs
def longbone(a, b, r, e0=1.45, e1=1.35, axis=(1, 0, 0), h=.026):
    a, b, axis = V(*a), V(*b), unit(axis)
    f = lambda p: union([cone(p, a, b, r, r * .92), ell(p, a + axis * r * .62, (r * e0 * .86,) * 3), ell(p, a - axis * r * .62, (r * e0 * .86,) * 3),
                         ell(p, b + axis * r * .55, (r * e1 * .86,) * 3), ell(p, b - axis * r * .55, (r * e1 * .86,) * 3)], r * .9)
    w = r * 2.6
    return bone_(cast(f, np.minimum(a, b) - w, np.maximum(a, b) + w, h, 8))


def limb(a, b, r0, rm, r1, face):
    """A plated sleeve round a limb."""
    a, b = V(*a), V(*b)
    return Skin([0, .35, .75, 1], [a, a + (b - a) * .35, a + (b - a) * .75, b], [(r0, r0), (rm, rm * 1.04), ((rm + r1) / 2,) * 2, (r1, r1)], up=face, side=(1, 0, 0))


S0, E0, W0 = (V(*m.bones[n][0]) for n in ('arm1.L', 'arm2.L', 'hand.L'))
pair('arm1.L', longbone(S0 * .8 + E0 * .2, E0, .044, axis=(.3, 1, 0)))
fa = limb(E0 * .80 + W0 * .20, E0 * .06 + W0 * .94, .078, .104, .090, (0, -1, 0))
pair('arm2.L', deep(fa.body(28, 14)), jade(shell(fa, [(90, .04), (150, .10), (165, .5), (150, .90), (90, .97), (30, .90), (15, .5), (30, .10)], .024, .04, centre=(90, .5), step=.046)),
     bronze(loop(fa.at(np.linspace(0, 360, 33)[:-1], np.full(32, .97), .004), oval(.034, .036, 2.4, 10), unit(W0 - E0))),
     bronze(loop(fa.at(np.linspace(0, 360, 33)[:-1], np.full(32, .02), .004), oval(.030, .032, 2.4, 10), unit(W0 - E0))))
elb = lambda g: g.aim(E0 + V(.0, .035, 0), unit((.62, .70, .1)))
pair('arm2.L', elb(jade(turned([(0, .115), (.050, .105), (.090, .070), (.105, .020), (.105, 0), (0, 0)], 32, .02))), elb(bronze(ring(.104, .0145, 32, 8).move(0, 0, .010))),
     elb(bronze(ball((.030, .030, .022), 16, 10).move(0, 0, .112))))

K0, A0, P0 = (V(*m.bones[n][0]) for n in ('leg2.L', 'foot.L', 'leg1.L'))
pair('leg1.L', longbone(P0 * .92 + K0 * .08, K0, .055))
th = limb(P0 * .78 + K0 * .22, P0 * .16 + K0 * .84, .112, .128, .098, (0, -1, 0))
pair('leg1.L', jade(shell(th, [(0, .02), (74, .06), (104, .30), (96, .72), (40, .98), (-40, .98), (-72, .72), (-76, .30), (-60, .06)], .030, .05, centre=(8, .5), step=.047)), deep(th.body(28, 12)),
     bronze(strip(th, [(-66, .80), (-34, .92), (6, .95), (46, .92), (88, .78)], .032, .044, base=.02, taper=(.7, .7))))
gr = limb(K0 * .84 + A0 * .16, K0 * .02 + A0 * .98, .094, .118, .088, (0, -1, 0))
pair('leg2.L', deep(gr.body(28, 14)), jade(shell(gr, [(0, .02), (80, .08), (128, .34), (118, .78), (60, .93), (0, .95), (-60, .93), (-118, .78), (-128, .34), (-80, .08)], .028, .04, centre=(0, .5), step=.047)),
     bronze(strip(gr, [(0, .10), (0, .90)], .034, .042, base=.02, taper=(.5, .5))),
     bronze(loop(gr.at(np.linspace(0, 360, 33)[:-1], np.full(32, .985), .006), oval(.036, .038, 2.4, 10), unit(K0 - A0))))
kn = lambda g: g.aim(K0 + V(0, -.050, 0), unit((.10, -1, .16)))
pair('leg2.L', kn(jade(turned([(0, .110), (.055, .100), (.098, .068), (.118, .018), (.118, 0), (0, 0)], 32, .02))), kn(bronze(ring(.117, .016, 32, 8).move(0, 0, .010))),
     kn(bronze(turned([(0, .036), (.026, .036), (.040, .020), (.044, 0), (0, 0)], 24).move(0, 0, .096))))
# sabatons: a round toe and three lames in a row
ft = Skin([0, .3, .65, 1], [(.30, .13, .085), (.30, .03, .095), (.31, -.13, .075), (.315, -.275, .055)], [(.080, .075, .080), (.108, .100, .09), (.122, .078, .07), (.055, .040, .05)], pw=2.4)
pair('foot.L', deep(ft.body(28, 18)))
for i, (a, b, h) in enumerate(((.66, .985, .012), (.43, .72, .020), (.18, .49, .028))):
    pair('foot.L', jade(shell(ft, [(-94, a + .02), (0, a), (94, a + .02), (88, b - .05), (0, b), (-88, b - .05)], h + .010, .03, base=h - .014, step=.046)))
    pair('foot.L', bronze(strip(ft, [(-88, b - .075), (-44, b - .040), (0, b - .030), (44, b - .040), (88, b - .075)], .022, h + .020, base=h, taper=(.7, .7))) if i else bronze(ball((.022, .014, .018), 14, 8).move(.315, -.285, .066)))

# ================================================================ fists: polished bone fingers closed round what they hold
for q, C in ((-1, HR), (1, HL)):
    b = 'hand.R' if q < 0 else 'hand.L'
    for i in range(4):
        R = .052 - .002 * abs(i - 1.2)
        one(b, bone_(ring(R, .0265, 20, 9).scale(1, 1.06, .96).move(*C + V(0, 0, .072 - .048 * i))))
    wrist = V(*m.bones['hand.L'][0]) * (q, 1, 1)
    f = lambda p: smin(cone(p, wrist + (0, .02, .03), C + V(.0, .045, .02), .046, .050), cone(p, C + V(q * .02, .05, .05), C + V(q * -.045, -.02, .085), .030, .024), .03)
    one(b, bone_(cast(f, C - .16, C + .22, .028, 8)))

# ================================================================ head: a smooth skull in an open round helmet
sock = lambda p: ell(ax(p), (.070, -.200, 2.128), (.056, .075, .058), (0, 0, 14))
nose = lambda p: ell(ax(p), (.012, -.225, 2.060), (.016, .045, .030), (0, 18, 0))


def skull(p):
    q = ax(p)
    d = ell(p, (0, -.005, 2.165), (.165, .185, .165))
    d = smin(d, ell(q, (.082, -.115, 2.075), (.058, .070, .052)), .06)
    d = smin(d, ell(p, (0, -.135, 2.030), (.078, .070, .055)), .06)
    d = smax(d, -sock(p), .018)
    return smax(d, -nose(p), .010)


g = bone_(cast(skull, (-.20, -.26, 1.94), (.20, .22, 2.36), .0180))
g = crisp(g, lambda p: .009 - sock(p), INKY)
g = crisp(g, lambda p: .005 - nose(p), INKY)
one('head', g)
e = ball((.036, .022, .038), 18, 12)
e.col[:, :3] = mix(TEAL, PALE, smoothstep(np.linalg.norm(e.v[:, [0, 2]] / (.036, .038), axis=1), .95, .4))
pair('eye.L', e.use(GLOW).move(.072, -.158, 2.126))
f = lambda p: smin(cone(ax(p), (.115, -.035, 2.055), (.070, -.135, 1.965), .028, .032), cone(ax(p), (.070, -.135, 1.965), (0, -.172, 1.955), .032, .036), .03)
one('jaw', bone_(cast(f, (-.17, -.24, 1.90), (.17, .02, 2.11), .0220)))
for i in range(6):   # an even row of teeth above and below
    q = math.radians((i - 2.5) * 17)
    x, y = .072 * math.sin(q), -.125 - .072 * math.cos(q)
    one('head', bone_(ball((.0145, .012, .022), 12, 8).move(x, y, 2.000)).paint('#fffdf2'))
    one('jaw', bone_(ball((.0140, .012, .018), 12, 8).move(x * .97, y + .004, 1.984)).paint('#fffdf2'))

opening = lambda p: smax(ell(p, (0, -.27, 2.04), (.150, .26, .205)), -(p[:, 2] - 1.80), .02)
hel = lambda p: smax(smin(ell(p, (0, .010, 2.165), (.232, .262, .235)), ell(p, (0, .12, 2.02), (.215, .180, .13)), .08), -opening(p), .024)
hel2 = lambda p: smax(hel(p), (1.925 - .25 * np.clip(p[:, 1], -.3, .3)) - p[:, 2], .014)
one('head', crisp(jade(cast(hel2, (-.30, -.30, 1.84), (.30, .36, 2.44), .0240)), lambda p: .034 - opening(p), lambda v: mix('#c07c30', '#f0b45a', smoothstep(v[:, 2], 1.95, 2.3))))
hs = Skin([0, .3, .6, 1], [(0, -.235, 2.24), (0, -.10, 2.375), (0, .10, 2.385), (0, .262, 2.19)], [(.034, .022), (.040, .030), (.040, .030), (.032, .020)], up=(0, 0, 1))
one('head', bronze(hs.body(14, 18)))
pair('head', bronze(turned([(0, .022), (.026, .022), (.036, .034), (.050, .028), (.056, -.01), (0, -.01)], 28).aim((.226, .01, 2.13), (1, 0, .05))))
neck = Skin([0, .5, 1], [(0, .02, 1.80), (0, .015, 1.90), (0, .02, 2.02)], [(.07, .07), (.06, .06), (.07, .07)], up=(0, -1, 0))
one('neck', bone_(neck.body(20, 8)))
one('chest', jade(loop(np.stack([.185 * np.sin(t), .02 - .165 * np.cos(t), 1.885 + 0 * t - .02 * np.cos(t)], 1), oval(.095, .036, 2.6))))

# plume: a double row of broad raven feathers that sweep back
RAV, RAV2 = '#10302d', '#2f7a69'
bed = cubic(np.linspace(0, 1, 5), [(0, -.12, 2.375), (0, -.02, 2.400), (0, .08, 2.395), (0, .17, 2.345), (0, .24, 2.27)])
for i in range(6):
    v = i / 5
    b = bed(v * .97)
    L = .36 + .27 * math.sin(math.pi * (v * .72 + .04))
    a = math.radians(72 - 82 * v)
    d, wd = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
    for q in (-1, 1):
        o = unit(d + V(q * .20, 0, 0))
        nn = unit(np.cross(wd, o))
        nn = nn if nn[0] * q > 0 else -nn
        drop = (V(0, .20, -.10) - o * .05) * L
        ks = (0, .14, .46, .78, .94, 1)
        fe = Skin(ks, [b + V(q * .012, 0, 0) + o * L * k + drop * k * k for k in ks], [(.022, .018), (.046, .019), (.080, .018), (.066, .015), (.032, .012), (.005, .004)], up=nn, side=wd)
        g = fe.body(10, 13)
        w = np.append(np.linspace(0, 1, 13).repeat(10), [0, 1])
        g.use('bone').surface('smooth', 1, .15).paint(RAV).tint(RAV2, smoothstep(w, .35, .9)).tint('#8fe0c2', smoothstep(w, .82, 1) * .9)
        m.add(g, bones=plume, power=4)

# ================================================================ halberd: spade blade at the tip, crescent below, spade grip at the butt
hx = lambda g: g.move(*HR)
sh = tube([(0, 0, -.72), (0, 0, .2), (0, 0, 1.02)], [.026, .029, .031], 14, 3, sharp=180)
one('halberd', hx(sh.use('bone').surface('smooth', 1, .15).paint('#24463f').tint('#3f7a6a', lambda v, n: smoothstep(-n[:, 1], -.2, 1) * .6)))
for z, w in ((-.36, .05), (.40, .05), (.62, .05), (.98, .12)):
    one('halberd', hx(bronze(turned([(0, -w / 2), (.038, -w / 2), (.046, -w * .2), (.046, w * .2), (.038, w / 2), (0, w / 2)], 18, .008).move(0, 0, z))))
gp = [(0, 0, -.70), (.075, 0, -.77), (.095, 0, -.86), (.080, 0, -.925), (-.080, 0, -.925), (-.095, 0, -.86), (-.075, 0, -.77)]
gp = np.array(spline(np.vstack([gp, gp[:1]]), 4))[:-1]
one('halberd', hx(bronze(loop(gp, oval(.034, .034, 2, 10), (0, 1, 0), (0, 0, -.84)))))
one('halberd', hx(bone_(Skin([0, .5, 1], [(-.062, 0, -.925), (0, 0, -.925), (.062, 0, -.925)], [(.024, .024), (.031, .031), (.024, .024)], side=(0, 1, 0)).body(18, 10))))


def bladed(out, c, th, edge=.045, dish=0.0, col=JADE3):
    """A smooth blade from an outline in the XZ plane: full in the middle, thin at the rim, a bright cutting edge."""
    o = rounded(out, .06, .058)
    c = np.asarray(c, float)
    rows = []
    d = np.linalg.norm(o - c, axis=1, keepdims=True)
    prof = [(0, .004), (edge, th * .55), (edge * 1.5, th * .72), (.5, None), (.05, None)]
    def ring_(ins, y, s):
        q = c + (o - c) * (np.maximum(1 - ins / d, .05) if ins < .4 else (1 - ins if ins < 1 else 0))
        r = np.linalg.norm((q - c) / np.ptp(o, axis=0) * 2, axis=1)
        return np.stack([q[:, 0], s * y - dish * (1 - r ** 2), q[:, 1]], 1)
    for s in (-1, 1):
        rr = [ring_(edge * k, th * y, s) for k, y in ((0, .06), (.5, .34), (1.0, .52), (1.25, .80), (2.0, .95))] + [ring_(.55, th, s), ring_(.95, th, s)]
        rows.append(rr)
    g = close(rows[0][::-1] + rows[1])
    n = len(o)
    k = np.concatenate([np.full(n, x) for x in (1, 1, 1, 1, .0, 0, 0)][::1])
    lit = np.concatenate([np.full(n, x) for x in (0, 0, 0, 0, 1, 1, 1)] + [np.full(n, x) for x in (1, 1, 1, 0, 0, 0, 0)] + [np.zeros(2)])
    g.use('metal').surface('smooth', 1, .15).paint('#5fae98').tint(JADE2, lambda v, nn: smoothstep(-v[:, 2], -v[:, 2].max(), -v[:, 2].min()) * .5).tint('#e8fff5', lit * .95)
    return g


sp = [(.05, 1.02), (.185, 1.06), (.225, 1.20), (.205, 1.42), (.120, 1.60), (0, 1.70), (-.120, 1.60), (-.205, 1.42), (-.225, 1.20), (-.185, 1.06), (-.05, 1.02)]
one('halberd', hx(bladed(sp, (0, 1.32), .026, dish=.045)))
one('halberd', hx(bronze(Skin([0, .4, 1], [(0, -.0, 1.0), (0, -.045, 1.18), (0, -.050, 1.44)], [(.045, .045), (.036, .030), (.008, .008)], up=(0, -1, 0)).body(18, 14))))
one('halberd', hx(bronze(Skin([0, .4, 1], [(0, .0, 1.0), (0, .02, 1.18), (0, -.012, 1.44)], [(.045, .045), (.036, .030), (.008, .008)], up=(0, 1, 0)).body(18, 14))))
ax_ = [(-.03, .70), (-.10, .73), (-.24, .62), (-.315, .70), (-.335, .82), (-.315, .94), (-.24, 1.02), (-.10, .91), (-.03, .94)]
one('halberd', hx(bladed(ax_, (-.17, .82), .024, edge=.035)))
bk = Skin([0, .5, 1], [(.02, 0, .82), (.12, 0, .83), (.235, 0, .775)], [(.052, .026), (.036, .022), (.005, .005)], up=(0, 1, 0), side=(0, 0, 1))
one('halberd', hx(bronze(bk.body(16, 14))))

# ================================================================ the gravestone
SC = HL + V(.02, -.13, .02)                   # middle of the stone, in front of the fist


def slab(p, w, h, t, r):
    x, z = np.abs(p[:, 0]), p[:, 2]
    flat = np.where(z > h, np.hypot(x, z - h) - w, x - w)
    q = np.stack([flat + r, np.abs(p[:, 1]) - t + r], 1)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


ZB = -.62                                     # its foot, from the middle
arch = lambda w, z0, zc, n=17: [(w, z0), (w, (z0 + zc) / 2)] + [(w * math.cos(q), zc + w * math.sin(q)) for q in np.linspace(0, np.pi, n)] + [(-w, (z0 + zc) / 2), (-w, z0)]
o = np.array(arch(.43, ZB, .26, 29))
o = rounded(o, .05, .02)
o = np.vstack([o, o[:1]])
d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])
o = np.stack([np.interp(np.linspace(0, d[-1], 57)[:-1], d, o[:, j]) for j in (0, 1)], 1)     # even steps: no thin faces
c = V(0, .22)                                 # hidden behind the window in front and the sign at the back
rows = []
for s in (1, -1):
    r = []
    for ins, k, y in ((0, 1, .030), (.006, 1, .050), (.020, 1, .065), (.040, 1, .070), (.040, .86, .070), (.040, .68, .070), (.040, .50, .070), (.040, .32, .070), (.040, .14, .070)):
        q = o - c
        q = c + q * np.maximum(1 - ins / np.linalg.norm(q, axis=1, keepdims=True), .02) * k
        r.append(np.stack([q[:, 0], np.full(len(q), s * y), q[:, 1]], 1))
    rows += r[::-1] if s > 0 else r
one('shield', stone_(close(rows)).move(*SC))
ft_ = lambda p: np.linalg.norm(np.maximum(np.abs(p - V(0, 0, ZB + .07)) - V(.47, .085, .060), 0), axis=1) - .030
one('shield', stone_(cast(ft_, (-.56, -.17, ZB - .06), (.56, .17, ZB + .20), .050, 6)).move(*SC))
for s in (-1, 1):
    P = spline([(x, s * .070, z) for x, z in arch(.365, -.42, .26, 21)], 1)
    one('shield', bronze(ribbon(P, np.tile((0., s, 0), (len(P), 1)), .046, .022)).move(*SC))
# front: a window with a flame in it, and three even lines of an epitaph
win = [(x, z) for x, z in arch(.165, .10, .27, 13)]
o = np.array([(x, z) for x, z in win])
P = spline([(x, -.072, z) for x, z in np.vstack([o, (0, .10), o[:1]])], 1)
one('shield', bronze(ribbon(P, np.tile((0., -1, 0), (len(P), 1)), .034, .024)).move(*SC))
g = plate(o, .02, .004, 3)
one('shield', g.move(0, -.066, 0).paint('#0f2a26').use('bone').surface('smooth', 1, .1).move(*SC))
fs = Skin([0, .10, .38, .70, 1], [(0, -.080, .125), (0, -.082, .140), (0, -.090, .205), (-.014, -.086, .295), (.012, -.078, .385)], [(.01, .008), (.040, .022), (.078, .034), (.046, .024), (.004, .004)], up=(0, -1, 0))
one('shield', flame(fs.body(20, 22), 'z', .15, .37).move(*SC))
for z, w in ((-.02, .25), (-.13, .21), (-.24, .25)):
    P = np.stack([np.linspace(-w, w, 15), np.full(15, -.070), np.full(15, z)], 1)
    one('shield', bronze(ribbon(P, np.tile((0., -1, 0), (15, 1)), .044, .016, taper=(.35, .35), ends=.08)).move(*SC))
# back: a grip and two straps
one('shield', bronze(tube([V(0, .06, -.16) + SC, V(0, .115, -.12) + SC, V(-.02, .13, 0) + SC, V(0, .115, .10) + SC, V(0, .06, .14) + SC], .020, 12, 4, sharp=180)))
sb = [(0, .070, z) for z in (.33, .27)]
bs = face_to(plate2(np.array(SPADE) * 1.35, .018, mat=bronze), V(0, .068, .33), (0, 1, 0))
one('shield', bs.move(*SC))

# ================================================================ effects
PARK = {}


def fx(n, up=(0, 0, .2)):
    m.bone(n, (0, 0, 0), up, 'root')
    PARK[n] = lambda f: V(0, 0, 1.2)


def spark(R, r, n=4, turn=0, al=1.0):
    """A flat star with curved sides and a bright heart, facing the sky."""
    a = np.radians(turn) + np.linspace(0, 2 * np.pi, n * 8, endpoint=False)
    k = np.abs(np.cos(n * (a - np.radians(turn)) / 2)) ** 5
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    q = (r + (R - r) * k)[:, None]
    return sheet([d * 1e-3, d * q * .45, d * q * .8, d * q], ['#f2fffb', PALE, TEAL, TEAL], [al, al, .9 * al, .8 * al], True)


# ghost hands: broad, soft fingers that reach out of the ground
FG = [(-.20, .10, -.30, .30, .058), (-.115, .44, -.17, .52, .062), (-.02, .48, -.03, .58, .064), (.085, .45, .12, .53, .060), (.165, .40, .26, .42, .052)]


def ghosthand():
    """Palm, wrist and five round fingers with soft joints."""
    gs = [Skin([0, .35, .7, .93, 1], [(0, 0, -.34), (0, 0, .02), (0, 0, .30), (0, -.01, .47), (0, -.01, .50)], [(.115, .095), (.112, .090), (.195, .088), (.165, .070), (.08, .02)], up=(0, -1, 0), pw=2.0).body(18, 13)]
    for i, (x, z, x2, L, r) in enumerate(FG):
        z0, l1, l2 = (.16, .24, .40) if i == 0 else (.42, .42, .72)
        a, b_ = V(x * .80, 0, z0), V(x * .5 + x2 * .75 - (.06 if i == 0 else 0), -.03, z0 + L * l1)
        c = V(x2 * 1.15 if i else -.35, -.17, z0 + L * l2 + (.06 if i else .16))
        gs.append(Skin([0, .22, .45, .55, .80, .93, 1], [a, a * .5 + b_ * .5, b_ * .92 + a * .08, b_ * .9 + c * .1, b_ * .35 + c * .65, b_ * .08 + c * .92, c],
                       [(r, r), (r * .90, r * .90), (r * 1.02, r * 1.02), (r * 1.02, r * 1.02), (r * .84, r * .84), (r * .60, r * .60), (r * .06, r * .06)], up=(0, -1, 0)).body(12, 15))
    return join(gs)


base = ghosthand()
n = base.normals()
base.col[:, :3] = mix('#0b6a50', '#c4ffe6', smoothstep(n[:, 2] * .75 + base.v[:, 2] * .75, -.35, 1.25))
base.col[:, 3] = .93 * smoothstep(base.v[:, 2], -.33, .02)
base.use('fx')
HANDS = [f'fx_hand{i}' for i in range(5)]
for h in HANDS:
    fx(h)
    m.add(base, h)
fx('fx_crack')
m.add(halo(1.05, .30, TEAL, PALE, n=52), 'fx_crack')
m.add(halo(.66, .16, TEAL, PALE, .8, 48).move(0, 0, .006), 'fx_crack')
fx('fx_ring')
m.add(halo(1.0, .22, TEAL, PALE), 'fx_ring')


def crescent(R, w, a0, a1, n=36, cone_=.10, c=(TEAL, TEAL, PALE, TEAL), al=1.0):
    """A slash: thin at both ends, brightest near the outer edge, lying about the origin."""
    v, f, cc, aa = [], [], [], []
    for i, t in enumerate(np.linspace(0, 1, n + 1)):
        a = math.radians(a0 + (a1 - a0) * t)
        k = math.sin(math.pi * min(t ** 1.3, .999)) ** .8
        for j, (q, alp) in enumerate(((0, 0), (.45, .60), (.84, 1), (1, .95))):
            r = R - w * k * (1 - q)
            v.append((r * math.cos(a), r * math.sin(a), cone_ * (1 - q) * k))
            cc.append(c[j]), aa.append(al * alp * min(1, .1 + 1.6 * t))
    f = [(i * 4 + j, i * 4 + j + 4, i * 4 + j + 5, i * 4 + j + 1) for i in range(n) for j in range(3)]
    return fxgeo(v, f, cc, aa)


fx('fx_sweep')
m.add(crescent(2.05, .70, 170, 385), 'fx_sweep')
m.add(crescent(1.55, .22, 185, 375, al=.9).move(0, 0, -.06), 'fx_sweep')
m.add(crescent(2.28, .16, 200, 380, al=.9).move(0, 0, .05), 'fx_sweep')
fx('fx_fall', (0, .2, 0))
g = crescent(1.95, .60, 100, -32)
g.v = g.v[:, [2, 0, 1]] * (1, -1, 1)          # an upright slash in the plane of the blow
m.add(g, 'fx_fall')
WISP = []
for i in range(6):
    nn = f'fx_wisp{i}'
    fx(nn)
    s = Skin([0, .08, .35, .68, 1], [(0, 0, -.10), (0, 0, -.078), (0, .014, .014), (0, -.027, .16), (0, .027, .30)], [(.008, .008), (.045, .045), (.088, .088), (.054, .054), (.005, .005)], up=(0, -1, 0))
    g = s.body(14, 16).grad(PALE, TEAL, 'z', -.03, .24).use('fx')
    g.col[:, 3] = .92
    m.add(g, nn)
    WISP.append(nn)


def ghoststone(w, h, z0):
    """A gravestone of light: a clear rim, a faint face, one flame."""
    out = []
    for s in (1, -1):
        o = np.array(arch(w, z0, h, 21))
        P = np.stack([o[:, 0], np.zeros(len(o)), o[:, 1]], 1)
        c = V(0, 0, (z0 + h) / 2 + .1)
        rows = [c + (P - c) * k + (0, s * y, 0) for k, y in ((1.03, 0), (1.0, .035), (.93, .040), (.90, .015), (.86, .012), (.05, .012))]
        out.append(sheet(rows, [TEAL, PALE, PALE, TEAL, TEAL, TEAL], [.85, .98, .98, .60, .42, .26]))
    return out


for i, (w, h) in enumerate(((.78, 1.30), (.52, .78), (.52, .78))):
    fx(f'fx_stone{i}')
    for g in ghoststone(w, h, .02):
        m.add(g, f'fx_stone{i}')
fx('fx_ward')
m.add(halo(1.45, .26, TEAL, PALE, n=52), 'fx_ward')
for i in range(8):
    m.add(spark(.13, .04, 4, 0).move(1.30, 0, .01).rot(0, 0, 45 * i), 'fx_ward')

CLOD = []
for i in range(8):                            # soft lumps of earth
    nn = f'clod{i}'
    q = V(2.5 + .5 * i, 5, .5)
    m.bone(nn, tuple(q), tuple(q + (0, 0, .2)), 'root')
    PARK[nn] = lambda f: V(0, 0, 1.2)
    r = .085 + .012 * (i % 3)
    one(nn, soil(ball((r, r * .92, r * .8), 10, 7)).move(*q))
    CLOD.append(nn)

# ================================================================ stance
A = lambda n: V(*m.bones[n][0])
aim_ = lambda up, front: tuple(up) + tuple(front)
SP0 = V(-.80, -.42, 1.10)                     # right wrist at rest
SL0 = V(.52, -.50, 1.06)                      # left wrist
STANCE = {'hips': (3, 0, -10), 'hips@': (0, .02, -.085), 'waist': (4, 0, 2), 'chest': (3, 0, -2), 'neck': (2, 0, 4), 'head': (-6, 0, 6), 'jaw': (6, 0, 0),
          'foot.L>': (.07, -.24, 0), 'foot.R>': (-.08, .18, 0), 'foot.L': (0, 0, 12), 'foot.R': (0, 0, -24),
          'hand.R>': tuple(SP0 - A('hand.R')), 'hand.L>': tuple(SL0 - A('hand.L')),
          'hand.R!': aim_((-.10, -.10, 1), (-.45, -1, 0)), 'hand.L!': aim_((0, .10, 1), (.28, -1, 0))}
LIMBS = {'foot.L': dict(pole=(.35, -1, 0)), 'foot.R': dict(pole=(-.45, -1, 0)), 'hand.L': dict(pole=(.8, .7, -.6)), 'hand.R': dict(pole=(-.8, .7, -.6))}
SPR = [dict(bones=plume[1:], k=90, drag=11, limit=24), dict(bones=['back1', 'back2', 'back3'], k=45, drag=8), dict(bones=['front1', 'front2'], k=55, drag=8),
       dict(bones=['side1.L', 'side2.L'], k=90, drag=12), dict(bones=['side1.R', 'side2.R'], k=90, drag=12)]
rig = Rig(m, STANCE, LIMBS, SPR, PARK)
RH = lambda *p: tuple(V(*p) - SP0)
LH = lambda *p: tuple(V(*p) - SL0)


def put(T, n, path, sc):
    T[n + '@'] = {f: tuple(V(*p) - m.bones[n][0]) for f, p in path.items()}
    T[n + '*'] = sc
    return T


def throw(T, n, f0, a, b, up, f1, r=1.0):
    pts = {f0 + (f1 - f0) * q: V(*a) * (1 - q) + V(*b) * q + (0, 0, 4 * up * q * (1 - q)) for q in (0, .25, .5, .75, 1)}
    return put(T, n, {int(round(f)): p for f, p in pts.items()}, {f0: OFF, f0 + 2: r, f1 - 2: r, f1: OFF})


#CLIPS
def flat(p, r=0):
    return tuple(p)


# ================================================================ idle
flick = {f: (1 + .05 * math.sin(2 * math.pi * f / 16), 1 + .10 * math.sin(2 * math.pi * f / 16 + 1), 1 + .05 * math.sin(2 * math.pi * f / 16)) for f in range(0, 81, 4)}
rig.clip('idle', 80, {
    20: {'head': (1, 0, 5)},
    40: {'hips@': (0, .006, -.022), 'waist': (1, 0, 1), 'chest': (3, 0, 2), 'head': (-2, 0, -10), 'pad+': (0, -4, 0),
         'hand.R>': (-.012, .01, -.012), 'hand.L>': (.01, .015, -.022), 'hand.R!': aim_((-.13, -.12, 1), (-.45, -1, 0)), 'hand.L!': aim_((0, .13, 1), (.26, -1, 0))},
    60: {'head': (-1, 0, -8)},
}, {'belly*': flick, 'eye+*': {0: 1., 24: 1., 26: (1, 1, .1), 27: (1, 1, .1), 30: 1., 80: 1.}}, loop=True,
    wave=[dict(bones=['back1', 'back2', 'back3'], axis='x', amp=3, cycles=1, lag=.15), dict(bones=plume, axis='x', amp=2.5, cycles=2, lag=.12)])

# ================================================================ attack: a wide scoop, then the flat of the spade
IM = V(0, -3.45, 0)
K_ = {
    8: {'hips': (4, 0, -26), 'hips@': (0, .10, -.10), 'waist': (4, 0, -12), 'chest': (4, 0, -16), 'head': (0, 0, 40), 'jaw': (0, 0, 0),
        'hand.R>': RH(-.98, .42, .92), 'hand.R!': aim_((-.55, .75, -.22), (.1, -.25, -1)), 'hand.L>': LH(.22, -.72, 1.14), 'hand.L!': aim_((0, .12, 1), (0, -1, .1))},
    13: {'hips': (6, 0, -34), 'hips@': (0, .13, -.16), 'waist': (4, 0, -16), 'chest': (6, 0, -20), 'head': (0, 0, 54),
         'hand.R>': RH(-.92, .60, .86), 'hand.R!': aim_((-.42, .95, -.24), (.1, -.25, -1)), 'hand.L>': LH(.16, -.74, 1.16), 'hand.L!': aim_((0, .12, 1), (-.1, -1, .1))},
    18: {'hips': (10, 0, 4), 'hips@': (0, -.42, -.18), 'waist': (6, 0, 4), 'chest': (10, 0, 8), 'head': (-10, 0, -4), 'jaw': (12, 0, 0),
         'hand.R>': RH(-.48, -1.14, .78), 'hand.R!': aim_((-.62, -1, -.10), (.0, .1, -1)), 'hand.L>': LH(.68, -.86, 1.08), 'hand.L!': aim_((0, .1, 1), (.6, -1, 0))},
    22: {'hips': (6, 0, 28), 'hips@': (0, -.58, -.12), 'waist': (2, 0, 12), 'chest': (4, 0, 18), 'head': (-6, 0, -40), 'jaw': (12, 0, 0),
         'hand.R>': RH(.16, -1.38, 1.10), 'hand.R!': aim_((.95, -.62, .16), (.1, .1, -1)), 'hand.L>': LH(.86, -.62, 1.16), 'hand.L!': aim_((.1, .1, 1), (1, -.5, 0))},
    29: {'hips': (-6, 0, 2), 'hips@': (0, -.62, -.06), 'waist': (-6, 0, 0), 'chest': (-10, 0, -8), 'head': (4, 0, 4), 'jaw': (0, 0, 0), 'pad.R': (0, 40, 0),
         'hand.R>': RH(-.42, -.92, 2.08), 'hand.R!': aim_((.18, .38, .9), (.1, -1, .4)), 'hand.L>': LH(.72, -1.10, 1.18), 'hand.L!': aim_((0, .1, 1), (.5, -1, 0))},
    33: {'hips': (-8, 0, -4), 'hips@': (0, -.78, .10), 'waist': (-6, 0, 0), 'chest': (-14, 0, -10), 'head': (2, 0, 8), 'jaw': (14, 0, 0), 'pad.R': (0, 44, 0),
         'hand.R>': RH(-.42, -.86, 2.28), 'hand.R!': aim_((.02, .80, .55), (0, -.55, .8)), 'hand.L>': LH(.74, -1.20, 1.36), 'hand.L!': aim_((0, .1, 1), (.5, -1, 0))},
    38: {'hips': (18, 0, 8), 'hips@': (0, -1.22, -.34), 'waist': (14, 0, 4), 'chest': (16, 0, 10), 'neck': (-8, 0, 0), 'head': (-28, 0, -10), 'jaw': (16, 0, 0), 'pad.R': (0, 0, 0),
         'hand.R>': RH(-.26, -2.16, .66), 'hand.R!': aim_((.10, -1, -.27), (0, .27, -1)), 'hand.L>': LH(.92, -1.10, .98), 'hand.L!': aim_((.15, -.1, 1), (1, -.5, 0))},
    41: {'hips': (17, 0, 8), 'hips@': (0, -1.20, -.31), 'waist': (13, 0, 4), 'chest': (15, 0, 10), 'neck': (-8, 0, 0), 'head': (-28, 0, -10), 'jaw': (4, 0, 0),
         'hand.R>': RH(-.26, -2.14, .69), 'hand.R!': aim_((.10, -1, -.26), (0, .26, -1)), 'hand.L>': LH(.92, -1.08, 1.0), 'hand.L!': aim_((.15, -.1, 1), (1, -.5, 0))},
    51: {'hips': (17, 0, 8), 'hips@': (0, -1.20, -.32), 'waist': (13, 0, 4), 'chest': (15, 0, 10), 'neck': (-8, 0, 0), 'head': (-28, 0, -10), 'jaw': (0, 0, 0),
         'hand.R>': RH(-.26, -2.14, .69), 'hand.R!': aim_((.10, -1, -.26), (0, .26, -1)), 'hand.L>': LH(.92, -1.08, 1.0), 'hand.L!': aim_((.15, -.1, 1), (1, -.5, 0))},
    59: {'hips': (6, 0, 2), 'hips@': (0, -.66, -.14), 'waist': (4, 0, 0), 'chest': (4, 0, 2), 'neck': (0, 0, 0), 'head': (-6, 0, 0),
         'hand.R>': RH(-.70, -1.26, 1.04), 'hand.R!': aim_((-.2, -.8, .62), (-.2, -.6, -.7)), 'hand.L>': LH(.68, -1.10, 1.08), 'hand.L!': aim_((0, .1, 1), (.5, -1, 0))},
    67: {'hips': (0, 0, 0), 'hips@': (0, -.10, -.03), 'waist': (0, 0, 0), 'chest': (1, 0, 0), 'head': (0, 0, 0),
         'hand.R>': RH(-.82, -.56, 1.12), 'hand.R!': aim_((-.12, -.2, 1), (-.45, -1, 0)), 'hand.L>': LH(.54, -.60, 1.08), 'hand.L!': aim_((0, .1, 1), (.3, -1, 0))},
}
T = {'foot.L>': {12: (0, 0, 0), 15: (0, -.34, .15), 18: (0, -.66, 0), 30: (0, -.66, 0), 34: (0, -.98, .20), 38: (0, -1.32, 0), 53: (0, -1.32, 0), 57: (0, -.86, .14), 61: (0, -.40, 0), 65: (0, -.40, 0), 68: (0, -.16, .08), 71: (0, 0, 0)},
     'foot.R>': {17: (0, 0, 0), 21: (0, -.32, .12), 25: (0, -.62, 0), 29: (0, -.62, 0), 33: (0, -.78, .20), 37: (0, -.94, 0), 57: (0, -.94, 0), 61: (0, -.45, .13), 65: (0, 0, 0)},
     'foot.R': {29: (0, 0, 0), 33: (24, 0, 0), 37: (14, 0, 0), 57: (14, 0, 0), 61: (10, 0, 0), 65: (0, 0, 0)}, 'foot.L': {30: (0, 0, 0), 34: (-14, 0, 0), 38: (0, 0, 0)}}
C1 = V(-.10, -.75, .92)
put(T, 'fx_sweep', {15: C1, 28: C1}, show(15, 18, 21, 26))
T['fx_sweep'] = {15: (0, -6, -70), 18: (0, -6, -25), 21: (0, -6, 6), 26: (0, -6, 30)}
C2 = V(-.12, -1.50, 1.05)
put(T, 'fx_fall', {33: C2, 44: C2}, show(34, 37, 39, 43))
T['fx_fall'] = {34: (-50, 0, 0), 37: (-8, 0, 0), 43: (6, 0, 0)}
put(T, 'fx_crack', {0: IM + (0, 0, .035), 74: IM + (0, 0, .035)}, {36: OFF, 39: 1.05, 42: 1.2, 51: 1.2, 56: OFF})
put(T, 'fx_ring', {0: IM + (0, 0, .06), 74: IM + (0, 0, .06)}, {37: OFF, 40: 1.0, 44: 1.9, 48: OFF})
for i, (x, y, z, k, t0) in enumerate(((0, -.80, 0, 1.80, 38), (1.0, -.25, 28, 1.25, 40), (-1.0, -.25, -28, 1.25, 40), (.85, .62, 48, .95, 42), (-.85, .62, -48, .95, 42))):
    n = HANDS[i]
    g0 = IM + (x, y, 0)
    # the light at the wrist has faded where it meets the ground
    put(T, n, {t0: g0 + (0, 0, -.25 * k), t0 + 5: g0 + (0, 0, .28 * k), 51: g0 + (0, 0, .26 * k), 57: g0 + (0, 0, -.30 * k)}, {t0: OFF, t0 + 4: k * 1.06, t0 + 7: k, 51: k, 57: OFF})
    T[n] = {t0: (-24, 0, z), t0 + 5: (8, 0, z), t0 + 8: (-2, 0, z + 5), 51: (4, 0, z - 5), 57: (30, 0, z)}
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 8 + .3
    throw(T, n, 37, IM + (.30 * math.cos(q), .30 * math.sin(q), .08), IM + (1.45 * math.cos(q), 1.35 * math.sin(q), .07), .75 + .14 * (i % 3), 51)
PARK_AT = lambda f: V(0, 0 if f < 16 or f > 64 else -.9, 1.2)
for n in PARK:
    PARK[n] = PARK_AT
rig.clip('attack', 74, K_, T, hit=38)

# ================================================================ defend: the stone is planted
PL_ = {'hips': (9, 0, 8), 'hips@': (0, .10, -.27), 'waist': (6, 0, 4), 'chest': (6, 0, 4), 'head': (-8, 0, -14), 'jaw': (-4, 0, 0),
       'hand.L>': LH(.04, -.72, .80), 'hand.L!': aim_((0, .05, 1), (0, -1, .05)), 'hand.R>': RH(-.80, -.26, 1.06), 'hand.R!': aim_((.30, -.42, .9), (-.45, -1, 0))}
hit_ = {**PL_, 'hips@': (0, .19, -.30), 'hips': (12, 0, 8), 'hand.L>': LH(.04, -.65, .81), 'hand.L!': aim_((0, .13, 1), (0, -1, .13))}
K_ = {
    5: {'hips': (-2, 0, 0), 'hips@': (0, .04, .02), 'waist': (-3, 0, 0), 'chest': (-6, 0, 0), 'head': (4, 0, 0),
        'hand.L>': LH(.12, -.74, 1.42), 'hand.L!': aim_((0, .12, 1), (.05, -1, 0)), 'hand.R>': RH(-.86, -.28, 1.12), 'hand.R!': aim_((.0, -.2, 1), (-.45, -1, 0))},
    10: PL_, 26: PL_, 28: hit_, 32: {**PL_, 'hips@': (0, .13, -.28)}, 36: PL_, 46: PL_,
    53: {'hips': (0, 0, 0), 'hips@': (0, .02, -.02), 'waist': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'hand.L>': LH(.38, -.66, 1.12), 'hand.L!': aim_((0, .1, 1), (.2, -1, 0))},
}
T = {'foot.R>': {2: (0, 0, 0), 5: (-.02, .06, .08), 9: (-.05, .14, 0), 50: (-.05, .14, 0), 54: (-.02, .06, .07), 58: (0, 0, 0)}}
for i, (x, y, z, t0) in enumerate(((0, -1.22, 0, 10), (1.12, -.98, 32, 13), (-1.12, -.98, -32, 13))):
    n = f'fx_stone{i}'
    put(T, n, {0: (x, y, .02), 62: (x, y, .02)}, {t0: OFF, t0 + 4: (1.04, 1, 1.08), t0 + 7: 1., 27: 1., 29: (1.05, 1, 1.07), 33: 1., 42: 1., 48: OFF})
    T[n] = {0: (0, 0, z), 62: (0, 0, z)}
put(T, 'fx_ward', {0: (0, -.25, .03), 62: (0, -.25, .03)}, {9: OFF, 14: 1.04, 17: 1., 42: 1., 48: OFF})
T['fx_ward'] = {9: (0, 0, -50), 48: (0, 0, 40)}
put(T, 'fx_ring', {0: (0, -1.0, .05), 62: (0, -1.0, .05)}, {8: OFF, 11: .8, 15: 1.5, 18: OFF, 26: OFF, 29: .9, 33: 1.7, 37: OFF})
for i, n in enumerate(WISP):
    x = (i - 2.5) * .52
    p = V(x, -1.62 + .10 * x * x, .34)
    put(T, n, {f: p + (0, 0, .05 * math.sin(f * .4 + i * 1.3)) for f in range(12, 50, 4)}, {12 + i // 2: OFF, 16 + i // 2: 1.1, 27: 1.1, 29: 1.4, 33: 1.1, 42: 1.1, 47: OFF})
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 8 + .3
    throw(T, n, 9, V(.30 * math.cos(q), -.95 + .15 * math.sin(q), .05), V(.95 * math.cos(q), -1.0 + .75 * math.sin(q), .06), .32 + .1 * (i % 3), 20)
PARK_AT = lambda f: V(0, .1, 1.0)
for n in PARK:
    PARK[n] = PARK_AT
rig.clip('defend', 62, K_, T, guard=(10, 45))

# ================================================================ summon: he kneels at his own stone, looks up, and rises
kneel = {'hips': (10, 0, 6), 'hips@': (0, .02, -.44), 'waist': (8, 0, 4), 'chest': (8, 0, 4), 'neck': (8, 0, 0), 'head': (24, 0, -8), 'jaw': (-4, 0, 0),
         'hand.L>': LH(.06, -.72, .80), 'hand.L!': aim_((0, .05, 1), (0, -1, .05)), 'hand.R>': RH(-.66, -.46, 1.02), 'hand.R!': aim_((-.02, -.06, 1), (-.45, -1, 0))}
K_ = {0: kneel, 14: kneel, 21: {**kneel, 'neck': (-4, 0, 0), 'head': (-14, 0, -6), 'jaw': (8, 0, 0)},
      32: {'hips': (-2, 0, 0), 'hips@': (0, .02, .03), 'waist': (-3, 0, 0), 'chest': (-8, 0, -4), 'neck': (0, 0, 0), 'head': (-4, 0, 2), 'jaw': (16, 0, 0), 'pad.R': (0, 34, 0),
           'hand.L>': LH(.52, -.60, 1.26), 'hand.L!': aim_((0, .08, 1), (.3, -1, 0)), 'hand.R>': RH(-.80, -.34, 1.80), 'hand.R!': aim_((-.10, .06, 1), (-.45, -1, 0))},
      36: {'hips': (-2, 0, 0), 'hips@': (0, .02, .035), 'chest': (-9, 0, -4), 'head': (-4, 0, 2), 'pad.R': (0, 36, 0),
           'hand.L>': LH(.53, -.60, 1.28), 'hand.L!': aim_((0, .08, 1), (.3, -1, 0)), 'hand.R>': RH(-.80, -.32, 1.84), 'hand.R!': aim_((-.10, .08, 1), (-.45, -1, 0))},
      41: {'hips': (4, 0, 0), 'hips@': (0, 0, -.09), 'waist': (3, 0, 0), 'chest': (7, 0, 2), 'head': (-8, 0, 0), 'jaw': (0, 0, 0), 'pad.R': (0, 0, 0),
           'hand.L>': LH(.52, -.52, 1.00), 'hand.L!': aim_((0, .10, 1), (.28, -1, 0)), 'hand.R>': RH(-.80, -.46, 1.03), 'hand.R!': aim_((-.06, -.08, 1), (-.45, -1, 0))},
      48: {'hips': (1, 0, 0), 'hips@': (0, 0, -.02), 'chest': (1, 0, 0), 'head': (-2, 0, 0), 'hand.R>': RH(-.80, -.43, 1.06)}}
T = {'foot.R>': {0: (.02, .30, .10), 21: (.02, .30, .10), 27: (0, .16, .10), 32: (0, 0, 0)}, 'foot.R': {0: (48, 0, 0), 21: (48, 0, 0), 32: (0, 0, 0)},
     'foot.L>': {0: (0, -.10, 0), 32: (0, -.10, 0), 44: (0, -.10, 0), 48: (0, -.05, .06), 52: (0, 0, 0)},
     'eye+*': {0: (1, 1, .06), 14: (1, 1, .06), 21: 1.15, 30: 1., 58: 1.}, 'belly*': {0: .55, 14: .6, 30: 1.2, 44: 1.1, 58: 1.}}
put(T, 'fx_ward', {0: (0, -.05, .03), 58: (0, -.05, .03)}, {4: OFF, 14: .9, 30: 1.02, 41: 1.12, 49: OFF})
T['fx_ward'] = {0: (0, 0, -60), 58: (0, 0, 40)}
put(T, 'fx_ring', {0: (-.55, -.45, .05), 58: (-.55, -.45, .05)}, {39: OFF, 42: .8, 48: 1.9, 52: OFF})
for i, n in enumerate(HANDS[1:5]):              # the dead lift him to his feet
    x, y, z, k = ((.95, .35, 24, .95), (-.95, .40, -24, .95), (.62, 1.0, 40, .75), (-.62, 1.05, -40, .75))[i]
    put(T, n, {0: (x, y, -.2 * k), 8 + i: (x, y, -.2 * k), 18 + i: (x, y, .30 * k), 31: (x, y, .34 * k), 39: (x, y, -.25 * k), 58: (x, y, -.25 * k)}, {8 + i: OFF, 16 + i: k, 31: k * 1.08, 40: OFF})
    T[n] = {0: (10, 0, z), 31: (-6, 0, z), 58: (24, 0, z)}
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 8 + .3
    a_ = V(-.55, -.45, 0)
    throw(T, n, 40, a_ + V(.12 * math.cos(q), .12 * math.sin(q), .05), a_ + V(.80 * math.cos(q), .75 * math.sin(q), .06), .30 + .08 * (i % 3), 51)
    T[n + '@'][58] = T[n + '@'][51]
PARK_AT = lambda f: V(0, .05, .9)
for n in PARK:
    PARK[n] = PARK_AT
rig.clip('summon', 58, K_, T)


def card():
    """The stone in front, the spade drawn back, the dead behind him."""
    K_ = {5: {'hips': (6, 0, -8), 'hips@': (0, -.12, -.14), 'waist': (4, 0, -8), 'chest': (4, 6, -10), 'head': (-8, 4, 22), 'jaw': (14, 0, 0), 'pad.R': (0, 26, 0),
              'hand.R>': RH(-.98, -.30, 1.66), 'hand.R!': aim_((-.30, -.42, .86), (.10, -1, -.45)), 'hand.L>': LH(.98, -.62, 1.16), 'hand.L!': aim_((.10, .10, 1), (.62, -1, .06)),
              'back1': (24, 0, 0), 'back2': (14, 0, 0), 'back3': (10, 0, 0)}}
    T = {'foot.L>': {5: (.08, -.22, 0)}, 'foot.R>': {5: (-.16, .16, 0)}}
    for n, x, y, z, k in ((HANDS[1], .66, 1.0, 10, 1.35), (HANDS[2], -.98, .80, -16, 1.15)):
        put(T, n, {0: (x, y, .33 * k), 10: (x, y, .33 * k)}, {0: k, 10: k})
        T[n] = {0: (0, 0, z), 10: (0, 0, z)}
    put(T, 'fx_ward', {0: (0, .1, .03), 10: (0, .1, .03)}, {0: 1., 10: 1.})
    rig.springs = []
    rig.clip('card', 10, K_, T)


m.card_pose = card

if __name__ == '__main__':
    if '--count' in sys.argv:
        t = {}
        for g in m.parts:
            t[g.w[1][0]] = t.get(g.w[1][0], 0) + sum(len(q) - 2 for q in g.f)
        print(sorted(t.items(), key=lambda q: -q[1])[:40])
    m.finish(ao=.34, ao_dist=.35, ao_tint='#3f7a6a', card=dict(clip='card', frame=5, yaw=16, pitch=5, zoom=1.10, shift=(.03, -.02)))

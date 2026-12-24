"""Skullip, Lantern Pup: what was once a pup is a gaunt hound of polished bone, long in the leg, its ribcage a lantern of ghost fire.

Bones are smooth implicit shapes melted together (`cast`), jade plates and guards are swept forms (`Skin`). `Rig` poses the skeleton
frame by frame: planted feet are solved, ears, tail and key trail on springs, loose things are parked while unused.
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

# the deck's colour is jade: fire, cloth, trim, ears and paws; bone stays bone
BONE, SHADE = '#fff6df', '#c9c39c'
JADE, JADE2, JADE3 = '#5fae98', '#2f6f60', '#8fd6bd'
TEAL, PALE, INKY = '#2fcf9c', '#dcffec', '#12302c'
BRONZE, BRONZE2 = '#d08a35', '#7a3f1c'
SOIL, SOIL2 = '#5d8f80', '#2f564c'
GLOW = 'glow:#3fdca8'

m = Figure('skullip', 'Skullip, Lantern Pup', deck='Undead', attribute='DARK', type='Zombie', level=3, role='small',
            atk=1300, defense=1100, accent='#4fe0b0', range='melee', reach=4.4,
            lore='It was buried with a lit lantern so that it would not fear the dark, and it has carried the flame ever since. '
                 'The key at its collar opens a house that fell down four hundred years ago; it still waits at the door.')


# ================================================================ finishes
def bone_(g, lo=None, hi=None):
    g.use('bone').surface('smooth', 1, .15)
    n = g.normals()
    g.paint(BONE).tint(SHADE, smoothstep(-n[:, 2], -.45, .95) * .85)
    return g


def bronze(g):
    g.use('metal').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint(BRONZE).tint(BRONZE2, smoothstep(-n[:, 2], -.4, .9) * .8)


def cloth(g):
    g.use('cloth').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint('#3f8f7b').tint('#1f5247', smoothstep(-n[:, 2], -.4, .9) * .8)


def patina(g):
    """Old bronze, turned an even green."""
    g.use('metal').surface('smooth', 1, .15)
    n = g.normals()
    return g.paint('#6fc0a8').tint(JADE2, smoothstep(-n[:, 2], -.4, .9) * .8)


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


# ================================================================ skeleton: a gaunt hound, long in the leg and deep in the chest
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .42, 1.02), (0, .14, 1.05), 'root')
m.bone('chest', (0, .14, 1.05), (0, -.34, 1.06), 'hips')
m.bone('flame', (0, -.10, .68), (0, -.10, .98), 'chest')
NK = [(0, -.34, 1.06), (0, -.47, 1.19), (0, -.62, 1.36)]
m.bone('neck', NK[0], NK[1], 'chest')
m.bone('neck2', NK[1], NK[2], 'neck')
m.bone('head', NK[2], (0, -1.0, 1.38), 'neck2')
m.bone('jaw', (0, -.70, 1.335), (0, -1.06, 1.26), 'head')
m.bone('key', (0, -.505, 1.085), (0, -.52, .87), 'neck')
m.bone('eye.L', (.080, -.835, 1.415), (.080, -.935, 1.415), 'head')
EAR = [(.080, -.60, 1.500), (.135, -.51, 1.61), (.185, -.39, 1.70), (.215, -.24, 1.76)]
m.chain('ear', EAR, 'head', '.L')
FL = [(.135, -.27, .85), (.165, -.10, .55), (.165, -.20, .165)]
m.chain('arm', FL, 'chest', '.L')
m.bone('paw.L', FL[2], (.165, -.32, .05), 'arm2.L')
HL_ = [(.095, .43, .96), (.150, .20, .63), (.150, .55, .345)]
m.chain('leg', HL_, 'hips', '.L')
m.bone('foot.L', HL_[2], (.150, .42, .06), 'leg2.L')
m.mirror_bones()
TAIL = [(0, .50, 1.03), (0, .66, 1.01), (0, .82, .94), (0, .98, .88), (0, 1.14, .89), (0, 1.28, .97)]
tail = m.chain('tail', TAIL, 'hips')
m.bone('wisp', TAIL[-1], (0, 1.42, 1.14), tail[-1])
for i, (h, t, p) in enumerate((((0, -.58, 1.50), (0, -.40, 1.72), 'head'), ((0, -.46, 1.24), (0, -.28, 1.44), 'neck'), ((0, -.16, 1.13), (0, .02, 1.32), 'chest'))):
    m.bone(f'tuft{i}', h, t, p)
AWAY = V(0, 7, 0)                             # loose things are modelled here, clear of the body's shading
for i, n in enumerate(('grave', 'hole1', 'hole2', 'bump0', 'bump1', 'bump2', 'bump3', 'bump4')):
    m.bone(n, tuple(AWAY + (0, 2 * i, 0)), tuple(AWAY + (0, 2 * i, .3)), 'root')
ax = lambda p: np.abs(p) * (1, 0, 0) + p * (0, 1, 1)

# ================================================================ skull: long, narrow, with a heavy brow
sock = lambda p: ell(ax(p), (.090, -.835, 1.412), (.052, .070, .037), (0, -22, 20))
hole = lambda p: ell(ax(p), (.017, -1.185, 1.350), (.013, .040, .019), (0, 20, 0))


def skull(p):
    q = ax(p)
    d = ell(p, (0, -.655, 1.430), (.122, .185, .112))
    d = smin(d, ell(q, (.092, -.735, 1.372), (.050, .125, .044)), .07)                                   # cheek bones
    d = smin(d, cone(p, (0, -.76, 1.385), (0, -1.10, 1.345), .088, .054, ((1, 0, 0), .92)), .08)          # the long muzzle
    d = smin(d, ell(p, (0, -1.135, 1.345), (.050, .055, .043)), .05)
    d = smin(d, ell(q, (.070, -.800, 1.462), (.062, .075, .026), (0, -20, 12)), .035)                     # brows that hang over the eyes
    d = smin(d, ell(p, (0, -.590, 1.535), (.016, .165, .048), (-8, 0, 0)), .05)                           # the ridge along the crown
    d = smin(d, ell(q, (.034, -.98, 1.392), (.014, .150, .012)), .035)                                    # two ridges along the nose
    d = smax(d, -sock(p), .020)
    d = smax(d, -hole(p), .010)
    return smax(d, 1.300 + .05 * np.clip(-.86 - p[:, 1], -.2, 0) - p[:, 2], .035)


g = bone_(cast(skull, (-.20, -1.26, 1.22), (.20, -.38, 1.64), .0125))
g.tint(JADE, lambda v, n: smoothstep(v[:, 2] - .12 * (v[:, 1] + .8), 1.47, 1.545) * .95)                  # jade runs along crown and ridge
g = crisp(g, lambda p: .010 - sock(p), INKY, .003)
g = crisp(g, lambda p: .004 - hole(p), INKY, .002)
one('head', g)
eye = ball((.040, .024, .0165), 18, 10)
eye.col[:, :3] = mix(TEAL, PALE, smoothstep(np.linalg.norm(eye.v[:, [0, 2]] / (.040, .0165), axis=1), .95, .45))
pair('eye.L', eye.use(GLOW).rot(0, -24, 0).rot(0, 0, 32).move(.086, -.845, 1.412))


def fang(bone, a, b_, r, curve=0.0, mirror=True):
    """A polished tooth with a soft point, slightly curved."""
    a, b_ = V(*a), V(*b_)
    mid = (a + b_) / 2 + V(0, -curve, 0)
    t = Skin([0, .3, .65, .92, 1], [a, a * .7 + mid * .3, mid * .7 + b_ * .3, mid * .16 + b_ * .84, b_], [(r, r), (r * .96, r * 1.05), (r * .66, r * .74), (r * .30, r * .34), (r * .08, r * .08)], up=(0, -1, 0)).body(12, 11)
    t = bone_(t).paint('#fffdf2')
    (pair if mirror else one)(bone, t)


fang('head', (.040, -1.105, 1.318), (.043, -1.120, 1.185), .0185, .016)
fang('head', (.014, -1.165, 1.315), (.014, -1.172, 1.268), .0105)
for y, l, x in ((-1.030, .042, .047), (-.975, .050, .053), (-.918, .062, .061), (-.858, .052, .069), (-.802, .040, .076)):
    fang('head', (x, y, 1.318), (x + .002, y + .006, 1.318 - l), .0145)


def jaw(p):
    q = ax(p)
    d = cone(q, (.098, -.69, 1.352), (.078, -.80, 1.262), .026, .029)
    d = smin(d, cone(q, (.078, -.80, 1.262), (.032, -1.075, 1.247), .029, .024), .03)
    return smin(d, ell(p, (0, -1.095, 1.247), (.036, .036, .025)), .03)


one('jaw', bone_(cast(jaw, (-.15, -1.16, 1.19), (.15, -.63, 1.41), .0125)))
fang('jaw', (.027, -1.085, 1.262), (.030, -1.100, 1.350), .0150, .010)
for y, l, x in ((-1.020, .034, .040), (-.965, .038, .047), (-.905, .044, .055), (-.848, .038, .063)):
    fang('jaw', (x, y, 1.268), (x, y + .004, 1.268 + l), .0125)
# ears: tall blades laid back, their edges torn in soft notches
kv = np.array([0, .08, .20, .33, .42, .455, .50, .60, .68, .715, .77, .87, .95, 1])
wide = np.array([.055, .085, .112, .118, .112, .070, .096, .090, .080, .042, .062, .046, .022, .002])      # front edge to back edge: two deep tears in the back edge
full = np.interp(kv, [0, .08, .20, .33, .60, .87, 1], [.055, .085, .112, .118, .096, .048, .002])
ck, wk, fk_ = cubic(np.arange(4.) / 3, EAR), unit((.30, .72, -.62)), np.linspace(0, 1, 34)
nk = unit(np.cross(wk, V(*EAR[3]) - V(*EAR[0])))
rows, sc_ = [], np.linspace(0, 2 * np.pi, 16, endpoint=False)
for v in fk_:                                 # every row runs straight from the smooth front edge to the torn back edge
    f_, w_ = np.interp(v, kv, full), np.interp(v, kv, wide)
    w_ = float(np.mean([np.interp(np.clip(v + e, 0, 1), kv, wide) for e in (-.012, 0, .012)]))
    p = ck(v) - wk * f_ / 2 + nk * (.020 * math.sin(v * np.pi))
    rows.append(p + np.outer(w_ * (.5 - .5 * np.cos(sc_)), wk) + np.outer((.003 + .13 * w_) * np.sin(sc_) + .22 * w_ * (.5 - .5 * np.cos(sc_)) ** 2, nk))
g = bone_(close(rows)).tint(JADE, lambda v, n: smoothstep(v[:, 2], 1.56, 1.70)).tint('#7fe3c0', lambda v, n: smoothstep(v[:, 2], 1.69, 1.77) * .8)
m.add(g, bones=['head', 'ear1.L', 'ear2.L', 'ear3.L'], power=5, mirror=True)


def lick(bone, p, d, L, w, back=.35):
    """One lock of the burning mane."""
    p, d = V(*p), unit(d)
    s = Skin([0, .10, .34, .68, 1], [p, p + d * L * .10, p + d * L * .36, p + d * L * .70 + V(0, back * L * .28, .02 * L), p + d * L + V(0, back * L * .85, .10 * L)],
             [(w * .35, w * .4), (w * .72, w * .9), (w, w * 1.25), (w * .55, w * .8), (.004, .004)], up=(0, -1, .2))
    z0, z1 = p[2], p[2] + L * 1.0
    one(bone, s.body(12, 15).grad('#c4ffe6', '#17b07d', 'z', z0, z1).use(GLOW))


for p, d, L, w in (((0, -.62, 1.515), (0, .30, 1), .33, .050), ((.038, -.55, 1.50), (.26, .55, .9), .30, .045), ((-.038, -.55, 1.50), (-.26, .55, .9), .30, .045), ((0, -.48, 1.475), (0, .85, .8), .31, .048)):
    lick('tuft0', p, d, L, w)
for p, d, L, w in (((0, -.545, 1.355), (0, .8, .75), .30, .048), ((.030, -.475, 1.275), (.25, .8, .8), .28, .045), ((-.030, -.475, 1.275), (-.25, .8, .8), .28, .045), ((0, -.40, 1.205), (0, .75, .85), .30, .048)):
    lick('tuft1', p, d, L, w)
for y, L in ((-.310, .28), (-.215, .25), (-.120, .22), (-.025, .185), (.07, .15)):
    lick('tuft2', (0, y, 1.115), (0, .7, 1), L, .042)

# ================================================================ ribcage: seven deep hoops round a body of ghost fire
RY = [-.330, -.248, -.166, -.084, -.002, .080, .158]
RX, ZB = [.108, .146, .166, .168, .154, .128, .096], [.735, .625, .580, .590, .645, .725, .810]
for y, rx, zb in zip(RY, RX, ZB):
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    zc, rz = (1.035 + zb) / 2, (1.035 - zb) / 2
    p = np.stack([rx * np.sin(a) * (1 + .10 * np.cos(a)), y + .085 * (1 - np.cos(a)) * .5, zc + rz * np.cos(a)], 1)
    one('chest', bone_(loop(p, oval(.034, .027, 2.4, 8), (0, 1, 0), (0, y, zc))))
st = Skin([0, .5, 1], [(0, -.29, .715), (0, -.09, .572), (0, .14, .690)], [(.024, .018), (.032, .020), (.018, .014)])
one('chest', bone_(st.body(14, 14)))
fl = lambda p: union([ell(p, (0, -.10, .78), (.112, .20, .125)), cone(p, (0, -.17, .86), (0, -.12, 1.02), .070, .012), cone(p, (0, -.02, .84), (0, .06, 1.00), .062, .010), cone(p, (0, .08, .82), (0, .24, .97), .050, .008)], .06)
one('flame', flame(cast(fl, (-.16, -.36, .60), (.16, .30, 1.08), .0205), 'z', .68, .99))
# spine: one row of beads whose spines grow over the shoulders and shrink again
for i, y in enumerate(np.linspace(-.325, .400, 10)):
    z = 1.050 + .012 * math.sin(i / 9 * math.pi)
    h_ = (.062, .088, .098, .090, .076, .062, .052, .046, .042, .038)[i]
    vert = lambda p: union([ell(p, (0, y, z), (.034, .034, .032)), cone(p, (0, y + .006, z + .02), (0, y + .012 + h_ * .55, z + h_), .0165, .0100, ((1, 0, 0), .80)), ell(ax(p), (.040, y, z - .004), (.026, .018, .015))], .022)
    g = bone_(cast(vert, (-.09, y - .05, z - .05), (.09, y + .12, z + .13), .0160, 6))
    one('chest' if y < .13 else 'hips', g.tint(JADE, lambda v, n: smoothstep(v[:, 2], z + .005, z + h_ * .70)))
pel = lambda p: union([ell(ax(p), (.085, .43, 1.01), (.032, .105, .070), (24, -16, 0)), ell(ax(p), (.095, .435, .955), (.036, .044, .044)), ell(p, (0, .46, 1.015), (.075, .045, .032))], .04)
one('hips', bone_(cast(pel, (-.17, .28, .86), (.17, .60, 1.13), .0185)))

# neck beads and a jade collar with the key
for i, t in enumerate((.12, .40, .68, .94)):
    c = V(*NK[0]) * (1 - t) ** 2 + 2 * V(*NK[1]) * t * (1 - t) + V(*NK[2]) * t * t
    f = lambda p: union([ell(p, c, (.050, .050, .044)), ell(ax(p), c + (.050, 0, 0), (.030, .026, .021)), cone(p, c + (0, .02, .02), c + (0, .085, .070), .018, .010)], .025)
    one('neck' if t < .5 else 'neck2', bone_(cast(f, c - .11, c + .14, .0185, 6)))
nd = unit((0, -.68, .72))
a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
sd = np.cross(nd, (1, 0, 0))
cc = V(0, -.435, 1.150)
ring_ = lambda r: cc + r * (np.sin(a)[:, None] * V(1, 0, 0) + np.cos(a)[:, None] * sd)
one('neck', cloth(loop(ring_(.088), oval(.060, .026, 3.2, 10), nd)))
for s in (-1, 1):
    one('neck', bronze(loop(ring_(.090) + nd * .033 * s, oval(.013, .034, 2.2, 8), nd)))
for i in range(9):                            # round studs with a soft point
    q = 2 * np.pi * i / 9 + np.pi / 9
    d = math.sin(q) * V(1, 0, 0) + math.cos(q) * sd
    one('neck', bronze(lathe([(0, .040), (.006, .036), (.014, .014), (.018, 0), (0, 0)], 14, 1, 180).aim(cc + d * .098, d)))
kt = V(0, -.505, 1.090)
tor = lambda p, c, R, r: np.hypot(np.hypot(p[:, 0] - c[0], p[:, 2] - c[2]) - R, p[:, 1] - c[1]) - r
key = lambda p: union([tor(p, kt - (0, 0, .034), .020, .0080), tor(ax(p), kt + (.023, 0, -.067), .019, .0080), cone(p, kt - (0, 0, .085), kt - (0, 0, .190), .0105, .0105),
                       cone(p, kt - (0, 0, .148), kt - (-.038, 0, .148), .0098, .0098), cone(p, kt - (0, 0, .180), kt - (-.038, 0, .180), .0098, .0098)], .009)
one('key', bronze(cast(key, kt + (-.07, -.03, -.22), kt + (.07, .03, .02), .0085, 6)))


# ================================================================ legs
def longbone(a, b, r, e0=1.45, e1=1.35, ax=(1, 0, 0), h=.0165):
    """A slim shaft with two round knuckles at each end."""
    a, b, ax = V(*a), V(*b), unit(ax)
    f = lambda p: union([cone(p, a, b, r, r * .88), ell(p, a + ax * r * .62, (r * e0 * .86,) * 3), ell(p, a - ax * r * .62, (r * e0 * .86,) * 3),
                         ell(p, b + ax * r * .55, (r * e1 * .86,) * 3), ell(p, b - ax * r * .55, (r * e1 * .86,) * 3)], r * .9)
    w = r * 2.6
    return bone_(cast(f, np.minimum(a, b) - w, np.maximum(a, b) + w, h, 8))


def guard(bone, a, b, r0, r1, face=(0, -1, 0)):
    """A jade sleeve with rolled bronze rims."""
    a, b = V(*a), V(*b)
    S = Skin([0, .5, 1], [a, (a + b) / 2, b], [(r0, r0), ((r0 + r1) / 2 * 1.04,) * 2, (r1, r1)], up=face)
    pair(bone, patina(S.body(20, 9)))
    q = np.linspace(0, 360, 25)[:-1]
    for v in (.02, .98):
        pair(bone, bronze(loop(S.at(q, np.full(24, v), .002), oval(.018, .018, 2.2, 8), unit(b - a))))


def foot(bone, a, x, y, s=1.0):
    """A long bony foot: slim shanks that fan into four toes with round-tipped claws."""
    a = V(*a)
    c = V(x, y, .058)
    f = lambda p: smax(union([cone(p, a, c + (0, .02, .02), .029, .032)] + [union([cone(p, c + (d * .020 * s, .01, .0), c + (d * .036 * s, -.070 * s, .012), .021, .020), cone(p, c + (d * .036 * s, -.070 * s, .012), c + (d * .041 * s, -.118 * s, -.030), .021, .017)], .012) for d in (-1.5, -.5, .5, 1.5)], .018), .004 - p[:, 2], .012)
    pair(bone, bone_(cast(f, np.minimum(a, c) - (.10, .20, .08), np.maximum(a, c) + (.10, .07, .06), .0155, 8)).tint(JADE, lambda v, n: smoothstep(-v[:, 2], -.13, -.05)))
    for d in (-1.5, -.5, .5, 1.5):
        t = c + V(d * .041 * s, -.128 * s, -.026)
        k = Skin([0, .5, 1], [t, t + (d * .003, -.036, .004), t + (d * .005, -.066, -.022)], [(.0125, .014), (.0095, .011), (.0035, .0035)]).body(10, 7)
        pair(bone, k.use('bone').surface('smooth', 1, .1).paint('#1f5247').tint('#5fae98', lambda v, n: smoothstep(n[:, 2], 0, 1)))


pair('arm1.L', longbone(FL[0], FL[1], .032))
pair('arm2.L', longbone(FL[1], FL[2], .027))
guard('arm2.L', (.165, -.128, .44), (.165, -.176, .265), .050, .041)
foot('paw.L', FL[2], .165, -.235, 1.08)
pair('leg1.L', longbone(HL_[0], HL_[1], .036))
pair('leg2.L', longbone(HL_[1], HL_[2], .028))
foot('foot.L', HL_[2], .150, .450, 1.0)
guard('foot.L', (.150, .528, .285), (.150, .490, .165), .044, .038)
# shoulder blades: broad jade plates with a bronze rim and a ridge
SB = Skin([0, .3, .72, 1], [(.125, -.215, 1.105), (.158, -.232, 1.02), (.170, -.258, .90), (.160, -.272, .815)], [(.040, .018), (.104, .026), (.084, .032), (.036, .024)], up=(1, 0, .12), side=(0, 1, 0))
pair('arm1.L', patina(SB.body(22, 20)), bronze(strip(SB, [(0, .10), (0, .92)], .018, .020, taper=(.4, .4))))
P = np.array([SB.at(90. if s > 0 else -90., v, .001) for s, vs in ((1, np.linspace(.06, .95, 12)), (-1, np.linspace(.95, .06, 12))) for v in vs])
pair('arm1.L', bronze(Skin(np.arange(25.), np.vstack([P, P[:1]]), [(.0085, .0085)] * 25, up=(1, 0, 0), side=(0, 0, 1)).body(8, 48)))

# tail: a long whip of beads, fire at its end
for i, b in enumerate(tail):
    p0, p1 = V(*TAIL[i]), V(*TAIL[i + 1])
    r = .031 - .0036 * i
    one(b, bone_(cast(lambda p: union([cone(p, p0 * .82 + p1 * .18, p0 * .18 + p1 * .82, r * .72, r * .66), ell(p, p0 * .78 + p1 * .22, (r,) * 3), ell(p, p0 * .22 + p1 * .78, (r * .94,) * 3)], r * .8),
                      np.minimum(p0, p1) - .05, np.maximum(p0, p1) + .05, .0135, 6)))
s = Skin([0, .3, .65, 1], [(0, 1.265, .955), (0, 1.33, 1.02), (0, 1.36, 1.13), (0, 1.47, 1.22)], [(.022, .022), (.044, .046), (.030, .032), (.004, .004)], up=(0, -1, .4))
one('wisp', flame(s.body(16, 16), 'z', .96, 1.20))

# ================================================================ earth and stone
at = {n: m.bones[n][0] for n in m.bones}


def mound(R, r, wide=1.25, squash=1.0, seg=72, k=9):
    """A ring of soft earth in even swells."""
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    s = r * (1 + .16 * np.cos(k * t))
    rows = []
    for q in np.linspace(-.12, np.pi + .12, 11):
        d = R + wide * s * math.cos(q)
        rows.append(np.stack([d * np.cos(t), d * np.sin(t) * squash, s * math.sin(q)], 1))
    return soil(close(rows, False))


def burrow(n):
    """A ring of soft earth round a pool of ghost light."""
    one(n, mound(.42, .098).move(*at[n]))
    d = lathe([(0, .020), (.12, .020), (.22, .020), (.29, .022), (.36, .024), (.36, 0), (0, 0)], 48, sharp=180)
    r = np.hypot(d.v[:, 0], d.v[:, 1])
    d.col[:, :3] = mix('#0d3b32', TEAL, smoothstep(r, .12, .34))
    one(n, d.use(GLOW).move(*at[n]))


burrow('hole1')
burrow('hole2')
for i in range(5):
    k = .8 + .06 * i

    t, rows = np.linspace(0, 2 * np.pi, 48, endpoint=False), []
    for q in np.linspace(-.1, np.pi / 2 - .06, 9):
        r = k * (.27 + .022 * np.cos(6 * t) * math.cos(q)) * math.cos(q)
        rows.append(np.stack([r * np.cos(t), r * np.sin(t), np.full(48, .17 * k * math.sin(q))], 1))
    one(f'bump{i}', soil(close(rows)).move(*at[f'bump{i}']))
    one(f'bump{i}', ring(.285 * k, .012, 36, 6).move(0, 0, .012).paint(TEAL).use(GLOW).move(*at[f'bump{i}']))

# the little gravestone
gx = at['grave']


def slab(p, w, h, t, r):
    """A round-topped stone: half width w, straight up to h, half thickness t, edge radius r."""
    x, z = np.abs(p[:, 0]), p[:, 2]
    flat = np.where(z > h, np.hypot(x, z - h) - w, x - w)
    q = np.stack([flat + r, np.abs(p[:, 1]) - t + r], 1)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def stone_(g):
    g.use('stone', 180).surface('smooth', 1, .15)
    n = g.normals()
    return g.grad('#5a8a7d', '#a9cfc0', 'z').tint('#e6f6ee', smoothstep(n[:, 2], .3, 1) * .6)


one('grave', stone_(cast(lambda p: smax(slab(p, .285, .42, .095, .035), .02 - p[:, 2], .02), (-.36, -.16, -.02), (.36, .16, .78), .036)).move(*gx))
one('grave', stone_(cast(lambda p: smax(slab(p, .36, .0, .15, .05), -slab(p, .1, -.9, .1, .02), .02), (-.42, -.22, -.06), (.42, .22, .42), .036).scale(1, 1.15, .26)).move(*gx + (0, 0, .03)))
for s in (-1, 1):  # inlaid on both faces: a rim, and a bone under a flame
    arcp = [(x * .225, .15 + 0 * x) for x in (1,)] + [(.225, .42)] + [(.225 * math.cos(q), .42 + .225 * math.sin(q)) for q in np.linspace(0, np.pi, 17)[1:-1]] + [(-.225, .42), (-.225, .15)]
    P = spline([(x, s * .095, z) for x, z in arcp], 2)
    one('grave', bronze(ribbon(P, np.tile((0, s, 0), (len(P), 1)), .030, .012)).move(*gx))
    bn = lambda p: union([cone(p, (-.08, s * .095, .27), (.08, s * .095, .27), .026, .026)] + [ell(p, (a * .095, s * .095, .27 + b * .026), (.033,) * 3) for a in (1, -1) for b in (1, -1)], .02)
    one('grave', bone_(cast(bn, (-.16, s * .095 - .05, .19), (.16, s * .095 + .05, .35), .0145, 6)).move(*gx))
    fs = Skin([0, .3, .65, 1], [(0, s * .09, .365), (0, s * .10, .435), (-.012, s * .098, .52), (.012, s * .09, .59)], [(.030, .018), (.056, .030), (.036, .022), (.004, .004)], up=(0, s, 0))
    one('grave', flame(fs.body(20, 18), 'z', .37, .58).move(*gx))
one('grave', mound(.44, .078, 1.3, .76).move(*gx),
    soil(lathe([(0, .034), (.24, .034), (.43, .030), (.43, 0), (0, 0)], 40, sharp=180)).scale(1, .76, 1).move(*gx))

# ================================================================ effects
PARK = {}


def fx(n, p, up=(0, 0, .2), park=(0, .1, .5)):
    """A bone for an effect, modelled round p; while it is off it waits inside the body at `park`."""
    m.bone(n, tuple(p), tuple(V(*p) + up), 'root')
    PARK[n] = park if callable(park) else (lambda f, q=V(*park): q)
    return V(*p)


FAR = V(0, 0, 0)
JP = V(0, -.70, 1.335)                         # the pup's own jaw hinge
# where the body is while it is under the ground, so that nothing unused is seen
away = lambda f: V(0, -.10, .80) if f < 21 or f > 58 else V(0, -3.0, .60)
# the ghost of its own skull, more than twice as large
K = 2.45
g = cast(lambda p: skull(p / K) * K, V(-.20, -1.26, 1.22) * K, V(.20, -.38, 1.64) * K, .042, 8)
g.v = (g.v / K - JP) * K
n = g.normals()
g.col[:, :3] = mix('#0f7f63', '#7df0c4', smoothstep(n[:, 2] - .25 * n[:, 1], -.35, 1.05))
y = g.v[:, 1] + .10 * np.cos(np.arctan2(g.v[:, 0], g.v[:, 2] - .2) * 7)      # the back of the skull dissolves in soft tongues
g.col[:, 3] = .86 * smoothstep(-y, -.22, .20)
g = crisp(g, lambda p: (.010 - sock(p / K + JP)) * K, '#0b332b', .012)
g = crisp(g, lambda p: (.004 - hole(p / K + JP)) * K, '#0b332b', .008)
keep = [q for q in g.f if g.col[list(q), 3].max() > .02]
g.f = keep
fx('fx_skull', (0, 0, 0), park=away)
m.add(g.use('fx'), 'fx_skull')
for s in (-1, 1):
    e = ball((.105, .06, .044), 20, 12).rot(0, -24 * s, 0).rot(0, 0, 32 * s).move(*((V(.086 * s, -.850, 1.412) - JP) * K))
    q = np.linalg.norm((e.v - e.v.mean(0)) / (.105, .105, .060), axis=1)
    e.col[:, :3] = mix('#38d9a6', '#f4fff9', smoothstep(q, .95, .45))
    m.add(e.use('fx'), 'fx_skull')
    for x, y, r, l in ((.014, -1.165, .012, .052), (.041, -1.108, .021, .150), (.048, -1.030, .016, .052), (.054, -.972, .016, .062), (.062, -.912, .017, .076), (.070, -.850, .016, .062)):
        t = tube([(V(x * s, y, 1.318) - JP) * K, (V(x * s, y - .008, 1.318 - l * .5) - JP) * K, (V(x * s, y, 1.318 - l) - JP) * K], [r * K, r * K * .72, r * K * .16], 12, 3, sharp=180)
        m.add(t.paint('#f2fffb', .96).use('fx'), 'fx_skull')
g = cast(lambda p: jaw(p / K) * K, V(-.15, -1.16, 1.19) * K, V(.15, -.63, 1.41) * K, .042, 8)
g.v = (g.v / K - JP) * K
g.col[:, :3] = mix('#0f7f63', '#7df0c4', smoothstep(g.normals()[:, 2], -.35, 1.05))
g.col[:, 3] = .86 * smoothstep(-g.v[:, 1], -.02, .25)
fx('fx_jaw', (0, 0, 0), park=away)
m.add(g.use('fx'), 'fx_jaw')
for s in (-1, 1):
    for x, y, r, l in ((.028, -1.088, .017, .110), (.040, -1.020, .014, .045), (.047, -.962, .014, .050), (.055, -.902, .014, .056)):
        t = tube([(V(x * s, y, 1.262) - JP) * K, (V(x * s, y, 1.262 + l * .5) - JP) * K, (V(x * s, y, 1.262 + l) - JP) * K], [r * K, r * K * .70, r * K * .16], 12, 3, sharp=180)
        m.add(t.paint('#f2fffb', .96).use('fx'), 'fx_jaw')


def spark(R, r, n=4, turn=0, al=1.0):
    """A flat star with curved sides and a bright heart, facing the sky."""
    a = np.radians(turn) + np.linspace(0, 2 * np.pi, n * 12, endpoint=False)
    k = np.abs(np.cos(n * (a - np.radians(turn)) / 2)) ** 5
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    q = (r + (R - r) * k)[:, None]
    return sheet([d * 1e-3, d * q * .45, d * q * .8, d * q], ['#f2fffb', PALE, TEAL, TEAL], [al, al, .9 * al, .8 * al], True)


fx('fx_hit', (0, 0, 0), park=away)
m.add(spark(1.15, .22, 4, 45), 'fx_hit')
m.add(spark(.70, .20, 4, 0).move(0, 0, .03), 'fx_hit')
fx('fx_ring', (0, 0, 0), park=away)
m.add(halo(1.0, .26, TEAL, PALE), 'fx_ring')
WISP = []
for i in range(6):
    n = f'fx_wisp{i}'
    fx(n, (0, 0, 0), park=away)
    s = Skin([0, .08, .35, .68, 1], [(0, 0, -.075), (0, 0, -.058), (0, .01, .01), (0, -.02, .12), (0, .02, .22)], [(.006, .006), (.034, .034), (.066, .066), (.040, .040), (.004, .004)], up=(0, -1, 0))
    g = s.body(16, 18).grad(PALE, TEAL, 'z', -.02, .18).use('fx')
    g.col[:, 3] = .92
    m.add(g, n)
    WISP.append(n)
# the ward round the gravestone: a ring of light with six signs
fx('fx_ward', (0, 0, .03))
m.add(halo(.98, .20, TEAL, PALE, n=56).move(0, 0, .03), 'fx_ward')
m.add(halo(.74, .07, TEAL, PALE, .7).move(0, 0, .034), 'fx_ward')
for i in range(6):
    m.add(spark(.105, .035, 4, 0).move(.86, 0, .04).rot(0, 0, 60 * i), 'fx_ward')
fx('fx_pulse', (0, 0, .05))
m.add(halo(1.0, .30, TEAL, PALE).move(0, 0, .05), 'fx_pulse')
CLOD = []
for i in range(7):
    n = f'clod{i}'
    m.bone(n, tuple(AWAY + (2, 2 * i, 0)), tuple(AWAY + (2, 2 * i, .2)), 'root')
    PARK[n] = away
    r = .062 + .007 * (i % 3)
    one(n, soil(ball((r, r * .92, r * .8), 14, 10)).move(*(AWAY + (2, 2 * i, 0))))
    CLOD.append(n)

# he stalks: head low, one foreleg reaching, the back higher than the skull
STANCE = {'hips': (3, 0, 0), 'hips@': (0, .02, -.10), 'chest': (5, 0, 0), 'neck': (24, 0, -4), 'neck2': (8, 0, -4), 'head': (-22, 5, -6), 'jaw': (9, 0, 0),
          'paw.L>': (.05, -.20, 0), 'paw.R>': (-.03, .08, 0), 'foot.L>': (.03, .10, 0), 'foot.R>': (-.05, -.14, 0), 'paw.L': (0, 0, 6), 'paw.R': (0, 0, -8), 'foot.L': (0, 0, 8), 'foot.R': (0, 0, -8)}
LIMBS = {'paw.L': dict(pole=(.18, 1, 0)), 'paw.R': dict(pole=(-.18, 1, 0)), 'foot.L': dict(pole=(.25, -1, 0)), 'foot.R': dict(pole=(-.25, -1, 0))}
SPR = [dict(bones=[f'ear{i}.{s}' for i in (2, 3)], k=90, drag=9, limit=26) for s in 'LR'] + [dict(bones=['key'], k=60, drag=5, limit=50), dict(bones=tail[1:] + ['wisp'], k=60, drag=8, limit=45)]
for n in ('grave', 'hole1', 'hole2', 'bump0', 'bump1', 'bump2', 'bump3', 'bump4'):
    PARK[n] = away
rig = Rig(m, STANCE, LIMBS, SPR, PARK)
RUN = 'paw.L', 'paw.R', 'foot.L', 'foot.R'


def put(T, n, path, sc):
    """Track for a loose thing: path {frame: point in the world}, sc its scale track."""
    T[n + '@'] = {f: tuple(V(*p) - m.bones[n][0]) for f, p in path.items()}
    T[n + '*'] = sc
    return T


def throw(T, n, f0, a, b, up, f1, r=1.0):
    """A thing flung from a to b along an arc."""
    pts = {f0 + (f1 - f0) * q: V(*a) * (1 - q) + V(*b) * q + (0, 0, 4 * up * q * (1 - q)) for q in (0, .25, .5, .75, 1)}
    path, sc = {int(round(f)): p for f, p in pts.items()}, {f0: OFF, f0 + 2: r, f1 - 2: r, f1: OFF}
    if n + '@' in T:
        T[n + '@'].update({f: tuple(p - m.bones[n][0]) for f, p in path.items()})
        T[n + '*'].update(sc)
        return T
    return put(T, n, path, sc)


def around(T, f0, f1, c, r, z0, up, big=1.2, f2=None, turn=.09):
    """Six lights that circle a point and climb."""
    for i, n in enumerate(WISP):
        pth = {f: V(*c) + (r * math.cos(2 * math.pi * i / 6 + (f - f0) * turn), r * math.sin(2 * math.pi * i / 6 + (f - f0) * turn), z0 + (f - f0) * up) for f in range(f0, f1 + 1, 3)}
        put(T, n, pth, {f0 + i // 2: OFF, f0 + 6 + i // 2: big, f1 - 5: big * .95, f1: OFF})


tuck = {'arm1+': (-58, 0, 0), 'arm2+': (-40, 0, 0), 'paw+': (30, 0, 0), 'leg1+': (30, 0, 0), 'leg2+': (-6, 0, 0), 'foot+': (24, 0, 0)}
fly = {'arm1+': (-84, 0, -8), 'arm2+': (-14, 0, 0), 'paw+': (-10, 0, 0), 'leg1+': (46, 0, 0), 'leg2+': (-26, 0, 0), 'foot+': (34, 0, 0)}
flat_ = {'chest': (0, 0, 0), 'neck': (-14, 0, 0), 'neck2': (-6, 0, 0), 'head': (22, 0, 0)}

# ================================================================ idle: breath, a slow look, a growl
flick = {f: (1 + .06 * math.sin(2 * math.pi * f / 16), 1 + .12 * math.sin(2 * math.pi * f / 16 + 1), 1 + .06 * math.sin(2 * math.pi * f / 16)) for f in range(0, 81, 4)}
T = {'flame*': flick, 'wisp*': {f: flick[(f + 8) % 80] for f in flick}, 'eye+*': {0: 1., 58: 1., 60: (1, 1, .1), 61: (1, 1, .1), 64: 1., 80: 1.}}
for i in range(3):
    T[f'tuft{i}*'] = {f: flick[(f + 4 * i + 4) % 80] for f in flick}
rig.clip('idle', 80, {
    18: {'neck': (2, 0, 6), 'head': (0, -4, 8)}, 34: {'neck': (4, 0, 8), 'head': (-2, -8, 10), 'jaw': (0, 0, 0), 'ear1+': (0, 0, 0)}, 42: {'jaw': (12, 0, 0), 'ear1+': (-10, 0, 0)}, 50: {'neck': (4, 0, 7), 'head': (-2, -7, 9), 'jaw': (11, 0, 0), 'ear1+': (-10, 0, 0)},
    58: {'jaw': (0, 0, 0), 'ear1+': (0, 0, 0)}, 40: {'hips@': (0, .01, -.022), 'chest': (2, 0, 0)}, 68: {'neck': (0, 0, 0), 'head': (0, 0, 0)},
}, T, wave=[dict(bones=tail[:4], axis='z', amp=6, cycles=1, lag=.14)], loop=True)

# ================================================================ attack: tears the ground open, runs beneath it, bursts out with a jaw of fire
H1, H2 = V(0, -.95, 0), V(0, -2.70, 0)
low = {'hips': (10, 0, 0), 'hips@': (0, .10, -.14), 'chest': (12, 0, 0), 'neck': (10, 0, 0), 'neck2': (4, 0, 0), 'head': (-6, 0, 0)}
K_ = {
    5: {**low, 'jaw': (0, 0, 0), 'ear1+': (-14, 0, 0)}, 8: {**low, 'chest': (14, 0, 8), 'head': (0, 0, 8)}, 11: {**low, 'chest': (14, 0, -8), 'head': (0, 0, -8)}, 14: {**low, 'chest': (15, 0, 6), 'head': (0, 0, 4)},
    18: {'hips': (-14, 0, 0), 'hips@': (0, -.10, .16), 'chest': (-4, 0, 0), 'neck': (-10, 0, 0), 'neck2': (0, 0, 0), 'head': (18, 0, 0), 'jaw': (18, 0, 0), 'ear1+': (-20, 0, 0), **tuck},
    22: {'hips': (72, 0, 0), 'hips@': (0, -1.16, .26), **flat_, 'jaw': (0, 0, 0), 'ear1+': (-24, 0, 0), **fly},
    25: {'hips': (84, 0, 0), 'hips@': (0, -1.34, -.78), **flat_}, 28: {'hips': (0, 0, 0), 'hips@': (0, -3.12, -.88)},
    32: {'hips': (-64, 0, 0), 'hips@': (0, -3.12, -.84), **flat_, 'jaw': (0, 0, 0)},
    36: {'hips': (-54, 0, 0), 'hips@': (0, -3.06, .06), 'chest': (-8, 0, 0), 'neck': (-6, 0, 0), 'neck2': (0, 0, 0), 'head': (12, 0, 0), 'jaw': (26, 0, 0), 'ear1+': (-10, 0, 0), **tuck},
    39: {'hips': (-26, 0, 0), 'hips@': (0, -3.06, .30), 'chest': (-10, 0, 0), 'neck': (-14, 0, 0), 'neck2': (-6, 0, 0), 'head': (-2, 0, 0), 'jaw': (36, 0, 0), 'ear1+': (-14, 0, 0), **fly},
    42: {'hips': (8, 0, 0), 'hips@': (0, -3.22, .16), 'chest': (8, 0, 0), 'neck': (-6, 0, 0), 'neck2': (0, 0, 0), 'head': (12, 0, 0), 'jaw': (-7, 0, 0), 'ear1+': (-26, 0, 0), **fly},
    48: {'hips': (12, 0, 0), 'hips@': (0, -3.22, .06), 'chest': (8, 0, 0), 'neck': (-4, 0, 0), 'neck2': (0, 0, 0), 'head': (10, 0, 5), 'jaw': (-7, 0, 0), 'ear1+': (-14, 0, 0), **fly},
    53: {'hips': (72, 0, 0), 'hips@': (0, -2.95, .10), **flat_, **fly}, 56: {'hips': (84, 0, 0), 'hips@': (0, -3.10, -.80), **flat_},
    59: {'hips': (0, 0, 0), 'hips@': (0, -.30, -.86)}, 61: {'hips': (-40, 0, 0), 'hips@': (0, -.26, -.80), **flat_},
    66: {'hips': (-16, 0, 0), 'hips@': (0, -.06, .16), 'chest': (0, 0, 0), 'neck': (-10, 0, 0), 'neck2': (0, 0, 0), 'head': (4, 0, 0), 'jaw': (16, 0, 0), 'ear1+': (0, 0, 0), **tuck},
    71: {'hips': (6, 0, 0), 'hips@': (0, .02, -.12), 'chest': (6, 0, 0), 'neck': (6, 0, 0), 'neck2': (0, 0, 0), 'head': (-4, 0, 0), 'jaw': (0, 0, 0)},
}
T = {'hips*': {0: 1., 22: 1., 23: .9, 25: OFF, 32: OFF, 35: 1., 53: 1., 54: .9, 56: OFF, 61: OFF, 64: 1.}}
for e in RUN:
    T[e + '~'] = {0: 1., 15: 1., 17: 0., 67: 0., 70: 1.}
for e, a in (('paw.L', 0), ('paw.R', 3)):      # two tearing strokes of each forepaw
    T[e + '>'] = {5: (0, 0, 0), **{q + a: v for q, v in ((6, (0, -.20, .20)), (8, (0, -.02, 0)), (12, (0, -.20, .20)), (14, (0, -.02, 0)))}}
    T[e] = {5: (0, 0, 0), **{q + a: v for q, v in ((6, (-26, 0, 0)), (8, (26, 0, 0)), (12, (-26, 0, 0)), (14, (26, 0, 0)))}}
put(T, 'hole1', {0: H1, 28: H1, 29: H1 * 0 + (0, -.05, 0), 79: H1 * 0 + (0, -.05, 0)}, {9: OFF, 17: 1.1, 25: 1.15, 29: OFF, 57: OFF, 61: 1.15, 66: 1.1, 73: OFF})
put(T, 'hole2', {0: H2, 79: H2}, {27: OFF, 32: 1.3, 36: 1.15, 56: 1.15, 61: OFF})
for i in range(5):
    y, f0 = -1.30 - .26 * i, 22 + 2 * i
    put(T, f'bump{i}', {0: (0, y, -.01), 79: (0, y, -.01)}, {f0: OFF, f0 + 3: 1.15, f0 + 5: 1., f0 + 10: OFF})
for i, n in enumerate(CLOD):
    s = (-1) ** i
    throw(T, n, 7 + i, (.12 * s, -.85, .06), (.55 * s + .1 * (i % 3 - 1), .55 + .14 * (i % 3), .05), .75 + .1 * (i % 3), 18 + i)
    q = 2 * math.pi * i / 7
    T[n + '@'][29] = T[n + '@'][30] = tuple(H2 + (.2 * math.cos(q), .2 * math.sin(q), .02) - m.bones[n][0])
    throw(T, n, 32, H2 + (.35 * math.cos(q), .35 * math.sin(q), .05), H2 + (1.15 * math.cos(q), 1.15 * math.sin(q), .05), .85 + .12 * (i % 3), 45)
SK = V(0, -3.42, 1.22)
pth = {34: SK + (0, .35, -.35), 38: SK + (0, .05, .12), 42: SK + (0, -.18, -.04), 49: SK + (0, -.18, -.06)}
put(T, 'fx_skull', pth, show(34, 38, 47, 52))
put(T, 'fx_jaw', dict(pth), show(34, 38, 47, 52))
T['fx_skull'] = {34: (-8, 0, 0), 38: (-32, 0, 0), 39: (-34, 0, 0), 42: (10, 0, 0), 44: (5, 0, 0), 49: (7, 0, 0)}
T['fx_jaw'] = {34: (8, 0, 0), 38: (30, 0, 0), 39: (32, 0, 0), 42: (-3, 0, 0), 44: (2, 0, 0), 49: (0, 0, 0)}
HIT = V(0, -4.62, .55)
put(T, 'fx_hit', {40: HIT, 50: HIT}, show(40, 43, 44, 49, 1.15))
put(T, 'fx_ring', {40: HIT + (0, 0, .05), 52: HIT + (0, 0, .05)}, {40: OFF, 43: .9, 46: 1.4, 50: OFF})
for i, n in enumerate(WISP):
    q = 2 * math.pi * i / 6 + .5
    d = V(math.cos(q), .8 * math.sin(q), .3 + .2 * (i % 2))
    put(T, n, {41: HIT + d * .3, 46: HIT + d * 1.0, 52: HIT + d * 1.3 + (0, 0, .25)}, show(41, 44, 47, 52, 1.3))
T['eye+*'] = {0: 1., 5: (1, 1, .5), 14: (1, 1, .5), 17: (1.15, 1, 1.4), 50: (1.1, 1, 1.3), 79: 1.}
for i in range(3):
    T[f'tuft{i}*'] = {0: 1., 16: 1., 34: 1., 38: (1.25, 1.55, 1.25), 48: (1.15, 1.3, 1.15), 79: 1.}
rig.clip('attack', 79, K_, T, hit=42, wave=[dict(bones=tail[:4], axis='z', amp=8, cycles=3, lag=.10)])

# ================================================================ defend: he goes to ground; only the stone is left
K_ = {
    3: {'hips@': (0, .06, -.10), 'chest': (6, 0, 0), 'neck': (-8, 0, 0), 'head': (4, 0, 0), 'jaw': (20, 0, 0), 'ear1+': (-16, 0, 0)},
    7: {'hips': (6, 0, 0), 'hips@': (0, .02, .16), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (18, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (-24, 0, 0), **tuck},
    11: {'hips': (74, 0, 0), 'hips@': (0, -.28, .16), **flat_, **fly}, 14: {'hips': (84, 0, 0), 'hips@': (0, -.42, -.84), **flat_}, 49: {'hips': (-30, 0, 0), 'hips@': (0, -.34, -.84), **flat_},
    55: {'hips': (-14, 0, 0), 'hips@': (0, -.06, .14), 'chest': (0, 0, 0), 'neck': (-12, 0, 0), 'neck2': (0, 0, 0), 'head': (2, 0, 0), 'jaw': (22, 0, 0), 'ear1+': (-8, 0, 0), **tuck},
    60: {'hips': (5, 0, 0), 'hips@': (0, .02, -.11), 'chest': (5, 0, 0), 'neck': (4, 0, 0), 'head': (-4, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, 0, 0)},
}
T = {'hips*': {0: 1., 11: 1., 12: .9, 14: OFF, 48: OFF, 52: 1.}}
for e in RUN:
    T[e + '~'] = {0: 1., 4: 1., 6: 0., 57: 0., 59: 1.}
G0, gk = V(0, -.02, 0), 1.35
put(T, 'grave', {0: G0, 67: G0}, {9: OFF, 13: 1.16 * gk, 16: .95 * gk, 18: 1.03 * gk, 20: gk, 27: gk, 29: 1.06 * gk, 32: .98 * gk, 35: gk, 46: gk, 48: 1.05 * gk, 52: OFF})
T['grave'] = {27: (0, 0, 0), 29: (9, 0, 0), 32: (-6, 0, 0), 35: (3, 0, 0), 38: (0, 0, 0)}
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 7 + .3
    d = V(math.cos(q), math.sin(q), 0)
    throw(T, n, 10, d * .45 + (0, 0, .05), d * (1.08 + .1 * (i % 3)) + (0, 0, .05), .55 + .1 * (i % 3), 22)
    T[n + '@'][45] = T[n + '@'][47] = tuple(d * .2 - m.bones[n][0])
    throw(T, n, 48, d * .35 + (0, 0, .05), d * (1.0 + .1 * (i % 3)) + (0, 0, .05), .5 + .1 * (i % 3), 59)
put(T, 'fx_ward', {0: (0, 0, .03), 67: (0, 0, .03)}, {11: OFF, 16: 1.32, 19: 1.25, 28: 1.25, 30: 1.40, 34: 1.25, 43: 1.25, 48: OFF})
T['fx_ward'] = {11: (0, 0, -40), 48: (0, 0, 50)}
put(T, 'fx_pulse', {0: (0, 0, .05), 67: (0, 0, .05)}, {27: OFF, 30: 1., 34: 1.9, 38: OFF})
for i, n in enumerate(WISP):
    pth = {}
    for f in range(12, 50, 3):
        q = 2 * math.pi * i / 6 + (f - 12) * .075
        pth[f] = V(.90 * math.cos(q), .90 * math.sin(q), .46 + .08 * math.sin(f * .35 + i * 2))
    put(T, n, pth, {12 + i // 2: OFF, 17 + i // 2: 1.4, 29: 1.4, 31: 1.75, 35: 1.4, 43: 1.4, 48: OFF})
for n in PARK:
    PARK[n] = lambda f: V(0, -.05, .36) if 13 < f < 50 else V(0, -.10, .75)
rig.clip('defend', 67, K_, T, guard=(13, 46), wave=[dict(bones=tail[:4], axis='z', amp=8, cycles=2, lag=.10)])

# ================================================================ summon: he drags himself out of the grave, stalks, and howls
for n in PARK:
    PARK[n] = lambda f: V(0, -.05, .55)
crawl = {'hips': (12, 0, 0), 'hips@': (0, .16, -.42), 'chest': (4, 0, 0), 'neck': (-12, 0, 0), 'neck2': (-4, 0, 0), 'head': (12, 0, 0), 'jaw': (-6, 0, 0), 'ear1+': (-26, 0, 0)}
howl = {'hips': (-9, 0, 0), 'hips@': (0, .10, -.02), 'chest': (-12, 0, 0), 'neck': (-42, 0, 4), 'neck2': (-22, 0, 4), 'head': (-14, -5, 6), 'jaw': (28, 0, 0), 'ear1+': (-14, 0, 0)}
K_ = {0: crawl, 9: {**crawl, 'chest': (5, 0, 9), 'head': (10, 0, 10)}, 17: {**crawl, 'hips@': (0, .10, -.30), 'chest': (4, 0, -9), 'head': (8, 0, -10), 'jaw': (0, 0, 0)},
      25: {'hips': (8, 0, 0), 'hips@': (0, .12, -.20), 'chest': (7, 0, 0), 'neck': (2, 0, 0), 'neck2': (2, 0, 0), 'head': (6, 0, 0), 'jaw': (-6, 0, 0), 'ear1+': (-10, 0, 0)}, 32: howl, 44: {**howl, 'jaw': (32, 0, 0), 'neck': (-44, 0, 4)},
      53: {'hips': (3, 0, 0), 'hips@': (0, 0, -.03), 'chest': (3, 0, 0), 'neck': (3, 0, 0), 'neck2': (0, 0, 0), 'head': (3, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, 0, 0)}}
T = {'eye+*': {0: (1, 1, .2), 12: (1, 1, .2), 18: 1., 30: (1.2, 1, 1.6), 45: (1.2, 1, 1.5), 60: 1.},
     'paw.L>': {0: (0, .22, 0), 4: (0, .10, .16), 9: (0, -.04, 0), 60: (0, 0, 0)}, 'paw.R>': {0: (0, -.10, 0), 9: (0, -.10, 0), 13: (0, -.20, .16), 17: (0, -.24, 0), 46: (0, -.24, 0), 50: (0, -.10, .09), 54: (0, 0, 0)}}
for i in range(3):
    T[f'tuft{i}*'] = {0: (.6, .45, .6), 24: (.8, .7, .8), 32: (1.35, 1.75, 1.35), 45: (1.25, 1.5, 1.25), 60: 1.}
T['flame*'] = {0: .55, 24: .8, 32: (1.12, 1.22, 1.12), 45: 1.1, 60: 1.}
T['wisp*'] = {0: (.6, .5, .6), 32: (1.4, 1.7, 1.4), 45: 1.25, 60: 1.}
P0 = V(0, .05, 0)
put(T, 'hole1', {0: P0, 60: P0}, {0: 1.55, 34: 1.55, 48: OFF})
put(T, 'fx_ward', {0: (0, 0, .05), 60: (0, 0, .05)}, {25: OFF, 32: 1.35, 44: 1.45, 51: OFF})
put(T, 'fx_pulse', {0: (0, 0, .06), 60: (0, 0, .06)}, {29: OFF, 33: 1.1, 41: 2.2, 45: OFF})
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 7
    throw(T, n, 2 + 2 * i, P0 + (.55 * math.cos(q), .55 * math.sin(q), .05), P0 + (1.15 * math.cos(q), 1.15 * math.sin(q), .05), .50 + .1 * (i % 3), 15 + 2 * i)
    T[n + '@'][60] = T[n + '@'][15 + 2 * i]
around(T, 27, 51, (0, 0, 0), .95, .30, .040, 1.45)
rig.clip('summon', 60, K_, T, wave=[dict(bones=tail[:4], axis='z', amp=6, cycles=1.5, lag=.12)])


def card():
    """Low, turning on the one who looks at him, the fire up."""
    K_ = {4: {'hips': (4, 0, 8), 'hips@': (0, .02, -.02), 'chest': (4, 0, 10), 'neck': (-10, 0, 14), 'neck2': (-4, 0, 12), 'head': (6, 8, 16), 'jaw': (17, 0, 0), 'ear1+': (-10, 0, 0), 'tail1': (24, 0, -10), 'tail2': (16, 0, -14), 'tail3': (10, 0, -12), 'key': (-10, 6, 0)}}
    T = {'paw.R>': {4: (-.03, -.20, .13)}, 'paw.R': {4: (34, 0, 0)}, 'eye+*': {4: 1.}, 'flame*': {4: 1.05}}
    for i in range(3):
        T[f'tuft{i}*'] = {4: (1.15, 1.25, 1.15)}
    T['wisp*'] = {4: (1.2, 1.3, 1.2)}
    put(T, 'fx_ward', {0: (0, .05, .02), 10: (0, .05, .02)}, {0: 1.15, 10: 1.15})
    for i, n in enumerate(WISP[:3]):
        p = [(.62, .75, 1.32), (-.70, .30, .78), (.70, -.10, .55)][i]
        put(T, n, {0: p, 10: p}, {0: 1.1, 10: 1.1})
    rig.springs = []
    rig.clip('card', 10, K_, T)


m.card_pose = card

if __name__ == '__main__':
    if '--count' in sys.argv:
        t = {}
        for g in m.parts:
            t[g.w[1][0]] = t.get(g.w[1][0], 0) + sum(len(q) - 2 for q in g.f)
        print(sorted(t.items(), key=lambda q: -q[1])[:40])
    m.finish(ao=.34, ao_dist=.28, ao_tint='#3f7a6a', card=dict(clip='card', frame=4, yaw=40, pitch=2, zoom=1.27, shift=(.01, -.045)))

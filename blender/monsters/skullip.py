"""Skullip, Lantern Pup: a skeleton puppy whose ribcage is a lantern.

Bones are smooth implicit shapes melted together (`cast`), everything rides rigidly on its bone except the ears. `Rig` poses the
skeleton frame by frame: planted paws are solved, ears, tail and key trail on springs, loose things are parked while unused.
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
            atk=1300, defense=1100, accent='#4fe0b0', range='melee', reach=4.1,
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


# ================================================================ skeleton
CZ = .52                                      # height of the ribcage
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .26, CZ + .08), (0, .06, CZ + .08), 'root')
m.bone('chest', (0, .06, CZ + .08), (0, -.20, CZ + .10), 'hips')
m.bone('flame', (0, .04, CZ - .10), (0, .04, CZ + .1), 'chest')
m.bone('bail', (0, .04, CZ + .04), (0, .25, CZ + .25), 'chest')
m.bone('neck', (0, -.20, CZ + .12), (0, -.28, CZ + .27), 'chest')
m.bone('key', (0, -.355, CZ + .115), (0, -.375, CZ - .05), 'neck')
m.bone('head', (0, -.28, CZ + .27), (0, -.60, CZ + .40), 'neck')
m.bone('jaw', (0, -.44, .765), (0, -.80, .70), 'head')
m.bone('eye.L', (.150, -.655, .965), (.150, -.755, .965), 'head')
EAR = [(.19, -.30, 1.14), (.30, -.315, 1.155), (.385, -.345, 1.02), (.405, -.37, .85), (.385, -.385, .67)]
m.chain('ear', EAR, 'head', '.L')
m.chain('arm', [(.155, -.165, CZ + .03), (.185, -.085, .30), (.185, -.155, .10)], 'chest', '.L')
m.bone('paw.L', (.185, -.155, .10), (.185, -.27, .05), 'arm2.L')
m.chain('leg', [(.125, .30, CZ + .02), (.180, .20, .31), (.180, .345, .11)], 'hips', '.L')
m.bone('foot.L', (.180, .345, .11), (.180, .23, .05), 'leg2.L')
m.mirror_bones()
TAIL = [(0, .34, CZ + .09), (0, .43, CZ + .14), (0, .505, CZ + .22), (0, .55, CZ + .32), (0, .565, CZ + .42), (0, .55, CZ + .52)]
tail = m.chain('tail', TAIL, 'hips')
m.bone('wisp', TAIL[-1], (0, .52, CZ + .72), tail[-1])
for i, (x, y) in enumerate(((0, -.33), (.075, -.27), (-.075, -.27))):
    m.bone(f'tuft{i}', (x, y, 1.20), (x * 1.5, y + .08, 1.42), 'head')
AWAY = V(0, 7, 0)                             # loose things are modelled here, clear of the body's shading
for i, n in enumerate(('grave', 'hole1', 'hole2', 'bump0', 'bump1', 'bump2', 'bump3', 'bump4')):
    m.bone(n, tuple(AWAY + (0, 2 * i, 0)), tuple(AWAY + (0, 2 * i, .3)), 'root')

# ================================================================ skull
sock = lambda p: ell(np.abs(p) * (1, -1, 1), (.150, -.700, .955), (.122, .13, .130), (0, 0, 22))
hole = lambda p: ell(np.abs(p) * (1, -1, 1), (.030, -.955, .870), (.026, .055, .040), (0, 24, 0))


def skull(p):
    q = np.abs(p) * (1, -1, 1)
    q[:, 1] = p[:, 1]
    d = ell(q, (0, -.37, .965), (.300, .315, .265))
    d = smin(d, ell(q, (.185, -.56, .865), (.115, .14, .105)), .09)
    d = smin(d, cone(q, (0, -.62, .845), (0, -.83, .815), .150, .105, ((0, 0, 1), .86)), .11)
    d = smin(d, ell(q, (.060, -.855, .785), (.082, .080, .068)), .05)
    d = smin(d, ell(q, (.140, -.60, 1.045), (.100, .085, .065)), .12)      # soft brows
    d = smax(d, -sock(p), .030)
    d = smax(d, -hole(p), .016)
    return smax(d, .738 - p[:, 2] - .10 * np.clip(-.62 - p[:, 1], -1, 0), .05)


g = bone_(cast(skull, (-.38, -1.02, .62), (.38, .02, 1.32), .0146))
spot = lambda p: ell(p, (-.165, -.60, .985), (.185, .22, .215), (0, 18, -10))
g = crisp(g, lambda p: -spot(p), lambda v: mix(JADE3, JADE, smoothstep(v[:, 2], .85, 1.12)))
g = crisp(g, lambda p: .017 - sock(p), INKY)
g = crisp(g, lambda p: .007 - hole(p), INKY)
one('head', g)
# eyes: round ghost lights, pale in the middle
eye = ball((.082, .034, .040), 20, 12)
eye.col[:, :3] = mix(TEAL, PALE, smoothstep(np.linalg.norm(eye.v[:, [0, 2]] / (.082, .040), axis=1), .95, .45))
pair('eye.L', eye.use(GLOW).rot(0, -24, 0).rot(0, 0, 20).move(.150, -.690, .955))       # burning slits that rise outwards
# teeth: an even row of rounded pegs, one longer pair
for x, y, r, l in ((.024, -.900, .021, .020), (.068, -.886, .023, .024), (.108, -.850, .028, .050), (.128, -.792, .023, .022), (.138, -.738, .022, .020)):
    pair('head', bone_(cast(lambda p: cone(p, (x, y, .745), (x, y, .745 - l), r, r * .62), (x - .04, y - .04, .62), (x + .04, y + .04, .79), .0119, 6)).paint('#fffdf2'))


def jaw(p):
    q = p * (1, 1, 1.0)
    q[:, 0] = np.abs(p[:, 0])
    d = cone(q, (.165, -.47, .775), (.120, -.62, .690), .044, .042)
    d = smin(d, cone(q, (.120, -.62, .690), (.050, -.80, .672), .042, .046), .04)
    d = smin(d, cone(q, (.05, -.80, .672), (0, -.815, .672), .046, .046), .04)
    return smin(d, ell(q, (0, -.72, .655), (.085, .10, .026)), .05)


one('jaw', bone_(cast(jaw, (-.24, -.90, .58), (.24, -.38, .85), .0165)))
for x, y in ((.022, -.822), (.062, -.805), (.096, -.745)):
    pair('jaw', bone_(cast(lambda p: cone(p, (x, y, .69), (x, y, .716), .020, .014), (x - .03, y - .03, .66), (x + .03, y + .03, .76), .0106, 6)).paint('#fffdf2'))

# ears: broad, soft, hanging; the tips turn to ghost light
ear = Skin([0, .22, .5, .74, .92, 1], [(.15, -.295, 1.115), (.295, -.315, 1.168), (.388, -.345, 1.02), (.408, -.370, .85), (.390, -.385, .69), (.384, -.388, .645)],
           [(.060, .040), (.104, .040), (.142, .038), (.140, .035), (.088, .028), (.010, .009)], up=(.6, 0, .8), side=(0, 1, 0), pw=2.0)
g = bone_(ear.body(28, 32)).tint(JADE, lambda v, n: smoothstep(-v[:, 2], -1.10, -.80)).tint('#7fe3c0', lambda v, n: smoothstep(-v[:, 2], -.80, -.65) * .8)
m.add(g, bones=['ear1.L', 'ear2.L', 'ear3.L', 'ear4.L'], power=4, mirror=True)
for a, b in ((.585, .635), (.675, .72)):       # two bronze rings on one ear only
    one('ear3.L', bronze(ear.body(28, 7, a, b, lambda v, a=a, b=b: .011 * math.sin(math.pi * np.clip((v - a) / (b - a), .12, .88)) + .001)))

# tuft of ghost fire
for i, (x, y, L, w) in enumerate(((0, -.33, .25, .055), (.075, -.27, .17, .042), (-.075, -.27, .17, .042))):
    s = Skin([0, .25, .6, 1], [(x, y, 1.19), (x * 1.3, y - .02, 1.19 + L * .3), (x * 1.6, y + .05, 1.19 + L * .7), (x * 1.5, y + .10, 1.19 + L)],
             [(w * .7, w * .8), (w, w * 1.05), (w * .62, w * .7), (.004, .004)], up=(0, -1, 0))
    one(f'tuft{i}', flame(s.body(22, 22), 'z', 1.19, 1.19 + L * .95))

# ================================================================ lantern body
RY = [-.165, -.065, .035, .135, .230]
RX, RZ = [.165, .200, .212, .200, .168], [.150, .178, .186, .174, .146]
top = cubic([-.30] + RY + [.38], [CZ + .125] + [CZ + q for q in RZ] + [CZ + .10])
for y, rx, rz in zip(RY, RX, RZ):
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    p = np.stack([rx * np.sin(a), y + .045 * (1 - np.cos(a)) * .5 + .0 * a, CZ + rz * np.cos(a)], 1)
    one('chest' if y < .1 else 'hips', bone_(loop(p, oval(.046, .034, 2.4, 10), (0, 1, 0), (0, y, CZ))))
# spine: one even row of rounded beads, each with a soft fin
ys = np.linspace(-.215, .325, 8)
for i, y in enumerate(ys):
    z, k = float(top(np.array(y))[0]) + .014, 1 - .12 * abs(i - 3) / 3
    vert = lambda p: union([ell(p, (0, y, z), (.046 * k, .036, .040 * k)), ell(p, (0, y + .010, z + .036 * k), (.018, .032, .040 * k)),
                            ell(np.abs(p) * (1, 0, 0) + p * (0, 1, 1), (.045 * k, y, z), (.030, .022, .020))], .028)
    one('chest' if y < .1 else 'hips', bone_(cast(vert, (-.11, y - .06, z - .07), (.11, y + .07, z + .11), .0178, 6)))
# breastbone
st = Skin([0, .5, 1], [(0, -.17, CZ - .150), (0, .06, CZ - .188), (0, .27, CZ - .146)], [(.034, .02), (.040, .022), (.030, .02)])
m.add(bone_(st.body(20, 16)), bones=['chest', 'hips'])
# bronze lantern caps
cap = [(0, .040), (.030, .040), (.042, .026), (.088, .024), (.096, .036), (.128, .036), (.140, .022), (.140, -.012), (0, -.012)]
one('chest', patina(turned(cap, 40).aim((0, -.205, CZ), (0, -1, .10))))
one('hips', patina(turned(cap, 40).scale(.92).aim((0, .300, CZ), (0, 1, .10))))
for i in range(8):
    a = 2 * np.pi * i / 8 + np.pi / 8
    one('hips', flame(ball((.013, .008, .013), 14, 8).move(.057 * math.sin(a), .327 + .006 * math.cos(a), CZ + .057 * math.cos(a)), 'z', 5, 6))
# lantern handle, folded back over the rump
a = np.linspace(-90, 90, 40)
hp = np.stack([.232 * np.sin(np.radians(a)), 0 * a, .285 * np.cos(np.radians(a)) ** .9], 1) @ rotm((-34, 0, 0)).T + (0, .04, CZ + .04)
hn = hp - (0, .04, CZ + .04)
m.add(bronze(tube(hp, .0125, 14, 1, sharp=180)), 'bail')
one('bail', bone_(Skin([0, .5, 1], hp[[15, 19, 24]] * (1, 1, 1), [(.022, .022), (.027, .027), (.022, .022)], up=(0, 1, 0), side=(0, 0, 1)).body(20, 14)))
pair('chest', bronze(turned([(0, .030), (.018, .030), (.026, .020), (.030, 0), (0, 0)], 24).aim((.214, .04, CZ + .04), (1, 0, 0))))
# the flame inside
fl = lambda p: union([ell(p, (0, .04, CZ - .045), (.090, .105, .080)), cone(p, (0, .04, CZ - .02), (.015, .05, CZ + .105), .075, .008),
                      cone(p, (.02, -.05, CZ - .04), (.04, -.075, CZ + .05), .045, .006), cone(p, (-.02, .12, CZ - .04), (-.04, .16, CZ + .055), .048, .006)], .05)
one('flame', flame(cast(fl, (-.13, -.13, CZ - .16), (.13, .22, CZ + .15), .017), 'z', CZ - .10, CZ + .09))

# neck and collar
for i, t in enumerate((.18, .62)):
    c = V(0, -.20, CZ + .12) * (1 - t) + V(0, -.28, CZ + .27) * t
    one('neck', bone_(cast(lambda p: union([ell(p, c, (.052, .046, .036)), ell(np.abs(p) * (1, 0, 0) + p * (0, 1, 1), c + (.05, 0, 0), (.030, .024, .020))], .03),
                           c - .11, c + .11, .0132, 6)))
nd = unit((0, -.62, .78))
a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
sd = np.cross(nd, (1, 0, 0))
cc = V(0, -.235, CZ + .165)
ring_ = lambda r: cc + r * (np.sin(a)[:, None] * V(1, 0, 0) + np.cos(a)[:, None] * sd)
one('neck', cloth(loop(ring_(.118), oval(.062, .030, 3.2), nd)))
for s in (-1, 1):
    one('neck', bronze(loop(ring_(.120) + nd * .034 * s, oval(.014, .040, 2.2, 10), nd)))
for i in range(10):
    q = 2 * np.pi * i / 10 + np.pi / 10
    d = math.sin(q) * V(1, 0, 0) + math.cos(q) * sd
    one('neck', bronze(ball((.015, .015, .010), 16, 8).aim(cc + d * .132, d)))
# key, hanging from the front of the collar
kt = V(0, -.355, CZ + .100)
tor = lambda p, c, R, r: np.hypot(np.hypot(p[:, 0] - c[0], p[:, 2] - c[2]) - R, p[:, 1] - c[1]) - r
key = lambda p: union([tor(p, kt - (0, 0, .040), .024, .0095), tor(np.abs(p) * (1, 0, 0) + p * (0, 1, 1), kt + (.028, 0, -.080), .023, .0095),
                       cone(p, kt - (0, 0, .10), kt - (0, 0, .225), .0125, .0125), cone(p, kt - (0, 0, .175), kt - (-.045, 0, .175), .0115, .0115),
                       cone(p, kt - (0, 0, .213), kt - (-.045, 0, .213), .0115, .0115)], .010)
one('key', bronze(cast(key, kt + (-.08, -.03, -.26), kt + (.08, .03, .02), .0090, 6)))


# ================================================================ legs: polished bones with round ends
def longbone(a, b, r, e0=1.45, e1=1.35, ax=(1, 0, 0), h=.0162):
    """A shaft with two round knuckles at each end, side by side along ax."""
    a, b, ax = V(*a), V(*b), unit(ax)
    f = lambda p: union([cone(p, a, b, r, r * .92), ell(p, a + ax * r * .62, (r * e0 * .86,) * 3), ell(p, a - ax * r * .62, (r * e0 * .86,) * 3),
                         ell(p, b + ax * r * .55, (r * e1 * .86,) * 3), ell(p, b - ax * r * .55, (r * e1 * .86,) * 3)], r * .9)
    w = r * 2.6
    return bone_(cast(f, np.minimum(a, b) - w, np.maximum(a, b) + w, h, 8))


def paw(bone, x, y, s=1.0):
    """A big round puppy paw: three plump toes."""
    f = lambda p: smax(smin(union([ell(p, (x, y - .050 * s, .058), (.070 * s, .085 * s, .056)), ell(p, (x, y + .01, .085), (.050 * s, .055 * s, .050))], .05),
                            np.min([ell(p, (x + d * .050 * s, y - (.120 - .012 * abs(d)) * s, .045), (.033 * s, .052 * s, .044)) for d in (-1, 0, 1)], axis=0), .012), .004 - p[:, 2], .02)
    pair(bone, bone_(cast(f, (x - .12, y - .22, -.03), (x + .12, y + .10, .18), .0160, 8)).tint(JADE, lambda v, n: smoothstep(-v[:, 2], -.135, -.07)))


pair('arm1.L', longbone((.165, -.165, CZ + .0), (.185, -.085, .30), .034))
pair('arm2.L', longbone((.185, -.085, .30), (.185, -.150, .125), .031))
blade = lambda p: smin(ell(p, (.182, -.120, CZ + .075), (.026, .072, .105), (-22, -16, 0)), ell(p, (.186, -.150, CZ + .02), (.040, .046, .046)), .04)
pair('arm1.L', bone_(cast(blade, (.10, -.25, CZ - .08), (.27, .02, CZ + .24), .0139)))
pair('leg1.L', longbone((.140, .295, CZ + .0), (.180, .20, .31), .038))
pair('leg2.L', longbone((.180, .20, .31), (.180, .335, .135), .031))
paw('paw.L', .185, -.155, 1.12)
paw('foot.L', .180, .345, 1.05)
pel = lambda p: union([ell(np.abs(p) * (1, 0, 0) + p * (0, 1, 1), (.105, .290, CZ + .085), (.042, .090, .075), (20, -18, 0)), ell(np.abs(p) * (1, 0, 0) + p * (0, 1, 1), (.140, .300, CZ + .01), (.042, .050, .050)),
                      ell(p, (0, .315, CZ + .10), (.09, .045, .035))], .04)
one('hips', bone_(cast(pel, (-.23, .15, CZ - .09), (.23, .43, CZ + .22), .0152)))

# tail: beads that shrink evenly, a wisp of fire at the end
for i, b in enumerate(tail):
    p0, p1 = V(*TAIL[i]), V(*TAIL[i + 1])
    r = .040 - .0042 * i
    one(b, bone_(cast(lambda p: union([cone(p, p0 * .82 + p1 * .18, p0 * .18 + p1 * .82, r * .72, r * .66), ell(p, p0 * .78 + p1 * .22, (r,) * 3), ell(p, p0 * .22 + p1 * .78, (r * .94,) * 3)], r * .8),
                      np.minimum(p0, p1) - .06, np.maximum(p0, p1) + .06, .0116, 6)))
s = Skin([0, .3, .65, 1], [(0, .555, CZ + .50), (0, .560, CZ + .575), (0, .515, CZ + .66), (0, .53, CZ + .76)], [(.028, .028), (.052, .056), (.034, .038), (.004, .004)], up=(0, -1, 0))
one('wisp', flame(s.body(22, 22), 'z', CZ + .50, CZ + .74))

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
JP = V(0, -.44, .765)                         # the pup's own jaw hinge
# where the body is while it is under the ground, so that nothing unused is seen
away = lambda f: V(0, .05, .5) if f < 19 or f > 55 else V(0, -2.7, .30)
# the ghost of its own skull, more than twice as large
K = 2.3
g = cast(lambda p: skull(p / K) * K, V(-.38, -1.02, .60) * K, V(.38, .02, 1.32) * K, .054, 8)
g.v = (g.v / K - JP) * K
n = g.normals()
g.col[:, :3] = mix('#0f7f63', '#7df0c4', smoothstep(n[:, 2] - .25 * n[:, 1], -.35, 1.05))
y = g.v[:, 1] + .10 * np.cos(np.arctan2(g.v[:, 0], g.v[:, 2] - .35) * 7)     # the back of the skull dissolves in soft tongues
g.col[:, 3] = .84 * smoothstep(-y, -.12, .30)
g = crisp(g, lambda p: (.012 - sock(p / K + JP)) * K, '#0b332b', .016)
g = crisp(g, lambda p: (.008 - hole(p / K + JP)) * K, '#0b332b', .016)
keep = [q for q in g.f if g.col[list(q), 3].max() > .02]
g.f = keep
fx('fx_skull', (0, 0, 0), park=away)
m.add(g.use('fx'), 'fx_skull')
for s in (-1, 1):
    e = ball((.22, .11, .115), 24, 16).rot(0, -24 * s, 0).rot(0, 0, 20 * s).move(*((V(.152 * s, -.690, .962) - JP) * K))
    q = np.linalg.norm((e.v - e.v.mean(0)) / (.22, .30, .20), axis=1)
    e.col[:, :3] = mix('#38d9a6', '#f4fff9', smoothstep(q, .95, .45))
    m.add(e.use('fx'), 'fx_skull')
    for x, y, r, l in ((.024, -.900, .024, .050), (.074, -.886, .027, .060), (.118, -.845, .034, .105), (.138, -.775, .027, .060), (.146, -.705, .026, .055)):
        t = tube([(V(x * s, y, .745) - JP) * K, (V(x * s, y, .745 - l) - JP) * K], [r * K, r * K * .45], 14, 3, sharp=180)
        m.add(t.paint('#f2fffb', .96).use('fx'), 'fx_skull')
g = cast(lambda p: jaw(p / K) * K, V(-.24, -.92, .57) * K, V(.24, -.36, .87) * K, .055, 8)
g.v = (g.v / K - JP) * K
g.col[:, :3] = mix('#0f7f63', '#7df0c4', smoothstep(g.normals()[:, 2], -.35, 1.05))
g.col[:, 3] = .84 * smoothstep(-g.v[:, 1], -.02, .30)
fx('fx_jaw', (0, 0, 0), park=away)
m.add(g.use('fx'), 'fx_jaw')
for s in (-1, 1):
    for x, y, l in ((.028, -.822, .055), (.074, -.800, .085), (.106, -.735, .055)):
        t = tube([(V(x * s, y, .69) - JP) * K, (V(x * s, y, .69 + l) - JP) * K], [.026 * K, .011 * K], 14, 3, sharp=180)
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

STANCE = {'hips': (4, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (-6, 7, -8), 'jaw': (4, 0, 0),
          'paw.L>': (.025, -.06, 0), 'paw.R>': (-.025, .02, 0), 'foot.L>': (.03, -.03, 0), 'foot.R>': (-.03, .05, 0), 'paw.L': (0, 0, 8), 'paw.R': (0, 0, -8), 'foot.L': (0, 0, 10), 'foot.R': (0, 0, -10)}
LIMBS = {'paw.L': dict(pole=(.12, 1, 0)), 'paw.R': dict(pole=(-.12, 1, 0)), 'foot.L': dict(pole=(.3, -1, 0)), 'foot.R': dict(pole=(-.3, -1, 0))}
ears = [[f'ear{i}.{s}' for i in (2, 3, 4)] for s in 'LR']
SPR = [dict(bones=e, k=70, drag=8, grav=0) for e in ears] + [dict(bones=['key'], k=60, drag=5, grav=0), dict(bones=tail[2:] + ['wisp'], k=90, drag=10, grav=0)]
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


# ================================================================ idle
flick = {f: (1 + .05 * math.sin(2 * math.pi * f / 16), 1 + .11 * math.sin(2 * math.pi * f / 16 + 1), 1 + .05 * math.sin(2 * math.pi * f / 16)) for f in range(0, 81, 4)}
T = {'flame*': flick, 'wisp*': {(f + 6) % 80 if f < 80 else 80: v for f, v in flick.items()}}
T['wisp*'] = {f: flick[(f + 8) % 80] for f in flick}
for i in range(3):
    T[f'tuft{i}*'] = {f: flick[(f + 4 * i + 4) % 80] for f in flick}
T['eye+*'] = {0: 1., 52: 1., 54: (1, 1, .08), 55: (1, 1, .08), 58: 1., 80: 1.}
rig.clip('idle', 80, {
    20: {'head': (0, 0, 0), 'neck': (2, 0, 3)},
    34: {'head': (2, -16, 14), 'neck': (0, 0, 5), 'ear1+': (0, -4, 0)},
    50: {'head': (2, -16, 14), 'neck': (0, 0, 5), 'ear1+': (0, 0, 0)},
    64: {'head': (0, 2, 0), 'neck': (0, 0, 0)},
    40: {'hips@': (0, 0, -.018), 'chest': (2.5, 0, 0), 'jaw': (5, 0, 0)},
}, T, wave=[dict(bones=tail[:3], axis='z', amp=17, cycles=4, lag=.07)], loop=True)

# ================================================================ attack: dig, run underground, leap out, bite
H1, H2 = V(0, -.42, 0), V(0, -2.55, 0)
free = lambda f0, f1, f2, f3: {f0: 1., f1: 0., f2: 0., f3: 1.}
low = {'hips': (16, 0, 0), 'hips@': (0, .07, -.05), 'chest': (10, 0, 0), 'neck': (14, 0, 0), 'head': (4, 0, 0)}
K_ = {
    5: {**low, 'hips@': (0, .10, -.07), 'head': (-14, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, 8, 0)},
    8: {**low, 'chest': (12, 0, 10), 'head': (6, 0, 8)}, 11: {**low, 'chest': (12, 0, -10), 'head': (6, 0, -8)}, 14: {**low, 'chest': (14, 0, 8), 'head': (8, 0, 6)},
    17: {'hips': (-14, 0, 0), 'hips@': (0, -.10, .22), 'chest': (10, 0, 0), 'neck': (20, 0, 0), 'head': (22, 0, 0), 'ear1+': (0, -30, 0)},
    21: {'hips': (78, 0, 0), 'hips@': (0, -.50, .06), 'chest': (0, 0, 0), 'neck': (10, 0, 0), 'head': (10, 0, 0), 'ear1+': (0, -40, 0)},
    23: {'hips': (84, 0, 0), 'hips@': (0, -.66, -.42)},
    26: {'hips': (0, 0, 0), 'hips@': (0, -2.81, -.42)},
    30: {'hips': (-58, 0, 0), 'hips@': (0, -2.81, -.40), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, 20, 0)},
    34: {'hips': (-46, 0, 0), 'hips@': (0, -2.78, .34), 'chest': (-8, 0, 0), 'neck': (-10, 0, 0), 'head': (0, 0, 0), 'jaw': (34, 0, 0), 'ear1+': (0, 26, 0),
         'arm1+': (-50, 0, 0), 'arm2+': (-30, 0, 0), 'leg1+': (30, 0, 0), 'leg2+': (-20, 0, 0), 'foot+': (40, 0, 0)},
    37: {'hips': (-22, 0, 0), 'hips@': (0, -2.90, .44), 'chest': (-4, 0, 0), 'neck': (-12, 0, 0), 'head': (-14, 0, 0), 'jaw': (40, 0, 0), 'ear1+': (0, -20, 0),
         'arm1+': (-80, 0, -10), 'arm2+': (-10, 0, 0), 'leg1+': (40, 0, 0), 'leg2+': (-10, 0, 0), 'foot+': (50, 0, 0)},
    40: {'hips': (12, 0, 0), 'hips@': (0, -3.02, .34), 'chest': (10, 0, 0), 'neck': (14, 0, 0), 'head': (4, 0, 0), 'jaw': (-3, 0, 0), 'ear1+': (0, -46, 0),
         'arm1+': (-34, 0, 0), 'arm2+': (-30, 0, 0), 'leg1+': (54, 0, 0), 'leg2+': (-20, 0, 0), 'foot+': (50, 0, 0)},
    46: {'hips': (18, 0, 0), 'hips@': (0, -3.00, .22), 'chest': (8, 0, 0), 'neck': (10, 0, 0), 'head': (0, 0, 0), 'jaw': (-3, 0, 0), 'ear1+': (0, -20, 0),
         'arm1+': (-20, 0, 0), 'arm2+': (-40, 0, 0), 'leg1+': (40, 0, 0), 'leg2+': (-20, 0, 0), 'foot+': (40, 0, 0)},
    51: {'hips': (70, 0, 0), 'hips@': (0, -2.86, -.12), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'ear1+': (0, -30, 0)},
    53: {'hips': (80, 0, 0), 'hips@': (0, -2.81, -.42)},
    56: {'hips': (0, 0, 0), 'hips@': (0, -.10, -.45)},
    58: {'hips': (-30, 0, 0), 'hips@': (0, -.08, -.40)},
    63: {'hips': (-12, 0, 0), 'hips@': (0, -.02, .26), 'head': (-8, 0, 0), 'ear1+': (0, 26, 0), 'jaw': (10, 0, 0)},
    67: {'hips': (6, 0, 0), 'hips@': (0, 0, -.05), 'head': (6, 0, 0), 'ear1+': (0, -18, 0), 'jaw': (0, 0, 0), 'chest': (4, 0, 0)},
    70: {'head': (0, 14, 0)}, 72: {'head': (0, -14, 0)}, 74: {'head': (0, 8, 0)},
}
T = {'hips*': {0: 1., 20: 1., 21: .9, 23: OFF, 30: OFF, 33: 1., 50: 1., 51: .9, 53: OFF, 58: OFF, 61: 1.}}
for i, e in enumerate(RUN):
    T[e + '~'] = {0: 1., 15: 1., 17: 0., 64: 0., 66: 1.}
    fl_ = {8: (0, 0, 0), 11: (0, 0, 0), 14: (0, 0, 0)}
for e, a in (('paw.L', 0), ('paw.R', 3)):      # scrape, scrape
    T[e + '>'] = {5: (0, 0, 0), **{q + a: v for q, v in ((6, (0, -.12, .12)), (8, (0, -.02, 0)), (12, (0, -.12, .12)), (14, (0, -.02, 0)))}}
    T[e] = {5: (0, 0, 0), **{q + a: v for q, v in ((6, (-24, 0, 0)), (8, (30, 0, 0)), (12, (-24, 0, 0)), (14, (30, 0, 0)))}}
    K_[17].update({'arm1+': (-70, 0, 0), 'arm2+': (-20, 0, 0), 'leg1+': (30, 0, 0), 'leg2+': (-10, 0, 0), 'foot+': (50, 0, 0)})
    K_[21].update({'arm1+': (-80, 0, 0), 'arm2+': (-10, 0, 0), 'leg1+': (40, 0, 0), 'leg2+': (-20, 0, 0), 'foot+': (60, 0, 0)})
    K_[63].update({'arm1+': (-50, 0, 0), 'arm2+': (-20, 0, 0), 'leg1+': (30, 0, 0), 'leg2+': (-10, 0, 0), 'foot+': (30, 0, 0)})
put(T, 'hole1', {0: H1, 26: H1, 27: H1 * 0, 75: H1 * 0}, {9: OFF, 17: .96, 23: 1., 27: OFF, 55: OFF, 59: .95, 64: .9, 69: OFF})
put(T, 'hole2', {0: H2, 75: H2}, {26: OFF, 30: 1.12, 33: 1., 53: 1., 58: OFF})
for i in range(5):
    y = -.86 - .33 * i
    f0 = 20 + 2 * i
    put(T, f'bump{i}', {0: (0, y, -.01), 75: (0, y, -.01)}, {f0: OFF, f0 + 3: 1.1, f0 + 5: .95, f0 + 10: OFF})
for i, n in enumerate(CLOD):
    s = (-1) ** i
    throw(T, n, 7 + i, (.10 * s, -.45, .06), (.45 * s + .1 * (i % 3 - 1), .55 + .12 * (i % 3), .05), .55 + .08 * (i % 3), 17 + i)
    q = 2 * math.pi * i / 7
    T[n + '@'][28] = T[n + '@'][29] = tuple(H2 + (.2 * math.cos(q), .2 * math.sin(q), .02) - m.bones[n][0])
    throw(T, n, 30, H2 + (.3 * math.cos(q), .3 * math.sin(q), .05), H2 + (.95 * math.cos(q), .95 * math.sin(q), .05), .62 + .1 * (i % 3), 42)
SK = V(0, -2.98, .92)
put(T, 'fx_skull', {32: SK + (0, .30, -.25), 36: SK + (0, 0, .10), 40: SK + (0, -.16, .02), 47: SK + (0, -.16, 0)}, show(34, 37, 45, 50))
put(T, 'fx_jaw', {32: SK + (0, .30, -.25), 36: SK + (0, 0, .10), 40: SK + (0, -.16, .02), 47: SK + (0, -.16, 0)}, show(34, 37, 45, 50))
T['fx_skull'] = {32: (-6, 0, 0), 36: (-34, 0, 0), 38: (-36, 0, 0), 40: (9, 0, 0), 42: (4, 0, 0), 47: (6, 0, 0)}
T['fx_jaw'] = {32: (6, 0, 0), 36: (30, 0, 0), 38: (32, 0, 0), 40: (-2, 0, 0), 42: (3, 0, 0), 47: (0, 0, 0)}
HIT = V(0, -4.12, .42)
put(T, 'fx_hit', {38: HIT, 48: HIT}, show(38, 41, 42, 47))
put(T, 'fx_ring', {38: HIT + (0, 0, .06), 50: HIT + (0, 0, .06)}, {38: OFF, 41: .8, 44: 1.25, 48: OFF})
for i, n in enumerate(WISP):
    q = 2 * math.pi * i / 6 + .5
    d = V(math.cos(q), .8 * math.sin(q), .25 + .2 * (i % 2))
    put(T, n, {39: HIT + d * .3, 44: HIT + d * .9, 50: HIT + d * 1.15 + (0, 0, .25)}, show(39, 42, 45, 50, 1.2))
T['eye+*'] = {0: 1., 5: (1, 1, .55), 14: (1, 1, .55), 17: 1., 75: 1.}
rig.clip('attack', 75, K_, T, hit=40, wave=[dict(bones=tail[:3], axis='z', amp=10, cycles=5, lag=.07)])

# ================================================================ defend: only a gravestone is left
K_ = {
    3: {'hips@': (0, .02, -.08), 'head': (-10, 0, 0), 'ear1+': (0, 16, 0)},
    6: {'hips@': (0, -.10, .20), 'hips': (10, 0, 0), 'neck': (16, 0, 0), 'head': (18, 0, 0), 'ear1+': (0, -34, 0), 'arm1+': (-60, 0, 0), 'leg1+': (30, 0, 0), 'foot+': (40, 0, 0)},
    10: {'hips': (70, 0, 0), 'hips@': (0, -.16, -.02), 'neck': (10, 0, 0), 'head': (10, 0, 0), 'arm1+': (-70, 0, 0), 'leg1+': (40, 0, 0), 'foot+': (50, 0, 0)},
    12: {'hips': (70, 0, 0), 'hips@': (0, -.26, -.45)}, 48: {'hips': (-20, 0, 0), 'hips@': (0, -.20, -.45)},
    54: {'hips': (-12, 0, 0), 'hips@': (0, -.04, .22), 'head': (-10, 0, 0), 'ear1+': (0, 30, 0), 'jaw': (12, 0, 0), 'arm1+': (-50, 0, 0), 'arm2+': (-20, 0, 0), 'leg1+': (30, 0, 0), 'foot+': (30, 0, 0)},
    58: {'hips': (5, 0, 0), 'hips@': (0, 0, -.05), 'head': (6, 0, 0), 'ear1+': (0, -18, 0), 'jaw': (0, 0, 0)},
    60: {'head': (0, 12, 0)}, 62: {'head': (0, -8, 0)},
}
T = {'hips*': {0: 1., 9: 1., 10: .85, 12: OFF, 47: OFF, 50: 1.}}
for e in RUN:
    T[e + '~'] = {0: 1., 4: 1., 6: 0., 55: 0., 57: 1.}
G0 = V(0, -.02, 0)
put(T, 'grave', {0: G0, 65: G0}, {8: OFF, 12: 1.16, 15: .95, 17: 1.03, 19: 1., 26: 1., 28: 1.06, 31: .98, 34: 1., 45: 1., 47: 1.05, 51: OFF})
T['grave'] = {26: (0, 0, 0), 28: (9, 0, 0), 31: (-6, 0, 0), 34: (3, 0, 0), 37: (0, 0, 0)}
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 7 + .3
    d = V(math.cos(q), math.sin(q), 0)
    throw(T, n, 9, d * .35 + (0, 0, .05), d * (.88 + .08 * (i % 3)) + (0, 0, .05), .42 + .08 * (i % 3), 20)
    T[n + '@'][44] = T[n + '@'][46] = tuple(d * .2 - m.bones[n][0])
    throw(T, n, 47, d * .30 + (0, 0, .05), d * (.80 + .08 * (i % 3)) + (0, 0, .05), .36 + .08 * (i % 3), 57)
put(T, 'fx_ward', {0: (0, 0, .03), 65: (0, 0, .03)}, {10: OFF, 15: 1.05, 18: 1., 27: 1., 29: 1.12, 33: 1., 42: 1., 47: OFF})
T['fx_ward'] = {10: (0, 0, -40), 47: (0, 0, 50)}
put(T, 'fx_pulse', {0: (0, 0, .05), 65: (0, 0, .05)}, {26: OFF, 29: .8, 33: 1.5, 37: OFF})
for i, n in enumerate(WISP):
    pth = {}
    for f in range(11, 49, 3):
        q = 2 * math.pi * i / 6 + (f - 11) * .075
        pth[f] = V(.70 * math.cos(q), .70 * math.sin(q), .36 + .07 * math.sin(f * .35 + i * 2))
    put(T, n, pth, {11 + i // 2: OFF, 16 + i // 2: 1.15, 28: 1.15, 30: 1.4, 34: 1.15, 42: 1.15, 47: OFF})
away = lambda f: V(0, -.05, .28)
for n in PARK:
    PARK[n] = away
rig.clip('defend', 65, K_, T, guard=(12, 45), wave=[dict(bones=tail[:3], axis='z', amp=10, cycles=4, lag=.07)])


# ================================================================ summon: he stalks up out of the glowing grave and howls
away = lambda f: V(0, .05, .45)
for n in PARK:
    PARK[n] = away
prowl = {'hips': (18, 0, 0), 'hips@': (0, .16, -.20), 'chest': (10, 0, 0), 'neck': (24, 0, 0), 'head': (26, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, 16, 0)}
howl = {'hips': (-6, 0, 0), 'hips@': (0, .05, -.015), 'chest': (-8, 0, 0), 'neck': (-26, 0, 0), 'head': (-34, 0, 0), 'jaw': (36, 0, 0), 'ear1+': (0, -20, 0)}
K_ = {0: prowl, 12: {**prowl, 'head': (22, 0, 7)}, 20: {'hips': (12, 0, 0), 'hips@': (0, .04, -.12), 'chest': (10, 0, 6), 'neck': (12, 0, 0), 'head': (4, 0, -10), 'jaw': (6, 0, 0), 'ear1+': (0, 8, 0)},
      25: {'hips': (14, 0, 0), 'hips@': (0, .10, -.15), 'chest': (12, 0, 0), 'neck': (18, 0, 0), 'head': (18, 0, 0), 'jaw': (0, 0, 0)}, 31: howl, 41: howl,
      49: {'hips': (3, 0, 0), 'hips@': (0, 0, -.03), 'chest': (3, 0, 0), 'neck': (2, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0), 'ear1+': (0, -8, 0)}}
T = {'eye+*': {0: (1, 1, .3), 18: (1, 1, .3), 23: 1., 29: (1.15, 1, 1.3), 42: (1.15, 1, 1.3), 56: 1.},
     'paw.R>': {12: (0, 0, 0), 15: (0, .04, .09), 19: (0, .10, 0), 25: (0, .10, 0), 45: (0, .10, 0), 49: (0, .04, .06), 53: (0, 0, 0)}}
for i in range(3):
    T[f'tuft{i}*'] = {0: (.6, .5, .6), 24: (.8, .7, .8), 31: (1.35, 1.8, 1.35), 42: (1.25, 1.55, 1.25), 56: 1.}
T['flame*'] = {0: .6, 24: .8, 31: (1.25, 1.35, 1.25), 42: 1.2, 56: 1.}
T['wisp*'] = {0: (.6, .5, .6), 31: (1.3, 1.6, 1.3), 42: 1.2, 56: 1.}
P0 = V(0, -.10, 0)
put(T, 'hole1', {0: P0, 56: P0}, {0: 1.15, 34: 1.15, 46: OFF})
put(T, 'fx_ward', {0: (0, -.05, .05), 56: (0, -.05, .05)}, {24: OFF, 31: 1.05, 41: 1.12, 48: OFF})
put(T, 'fx_pulse', {0: (0, -.05, .06), 56: (0, -.05, .06)}, {28: OFF, 32: .8, 39: 1.7, 43: OFF})
for i, n in enumerate(CLOD):
    q = 2 * math.pi * i / 7
    throw(T, n, 3 + i, P0 + (.35 * math.cos(q), .35 * math.sin(q), .05), P0 + (.85 * math.cos(q), .85 * math.sin(q), .05), .40 + .08 * (i % 3), 16 + i)
    T[n + '@'][56] = T[n + '@'][16 + i]
for i, n in enumerate(WISP):
    pth = {}
    for f in range(26, 50, 3):
        q = 2 * math.pi * i / 6 + (f - 26) * .09
        pth[f] = V(.72 * math.cos(q), -.05 + .72 * math.sin(q), .25 + (f - 26) * .035)
    pth[56] = pth[47]
    put(T, n, pth, {25 + i // 2: OFF, 31 + i // 2: 1.2, 41: 1.1, 47: OFF})
rig.clip('summon', 56, K_, T, wave=[dict(bones=tail[:3], axis='z', amp=8, cycles=2, lag=.07)])


def card():
    """Bounding out of the ground, ears flying."""
    K_ = {4: {'hips': (-24, 6, -16), 'hips@': (0, -.05, .34), 'chest': (-6, 4, -6), 'neck': (4, 0, -6), 'head': (16, 8, 26), 'jaw': (18, 0, 0),
              'ear1.L': (0, -30, 0), 'ear1.R': (0, 22, 0), 'ear2.L': (0, -24, 0), 'ear2.R': (0, 24, 0), 'key': (-30, 0, 0), 'bail': (-20, 0, 0),
              'arm1.L': (-88, 0, 10), 'arm2.L': (10, 0, 0), 'paw.L': (10, 0, 0), 'arm1.R': (-48, 0, -10), 'arm2.R': (-56, 0, 0), 'paw.R': (30, 0, 0),
              'leg1.L': (46, 0, 0), 'leg2.L': (-10, 0, 0), 'foot.L': (30, 0, 0), 'leg1.R': (6, 0, 0), 'leg2.R': (10, 0, 0), 'foot.R': (34, 0, 0)}}
    T = {e + '~': {0: 1., 2: 0., 8: 0., 10: 1.} for e in RUN}
    put(T, 'hole1', {0: (0, .06, 0), 10: (0, .06, 0)}, {0: 1.04, 10: 1.04})
    for i, n in enumerate(CLOD):
        q = 2 * math.pi * i / 7 + .2
        put(T, n, {0: (.62 * math.cos(q), .1 + .62 * math.sin(q), .22 + .16 * (i % 3)), 10: (0, 0, .5)}, {0: 1.1, 5: 1.1, 10: OFF})
        T[n + '@'][5] = T[n + '@'][0]
    for i, n in enumerate(WISP[:5]):
        p = [(.62, .10, .62), (-.62, .20, .50), (-.52, .1, 1.02), (.60, .30, 1.18), (.1, .7, .45)][i]
        put(T, n, {0: p, 10: p}, {0: 1.25, 10: 1.25})
    rig.springs = []
    rig.clip('card', 10, K_, T)


m.card_pose = card

if __name__ == '__main__':
    if '--count' in sys.argv:
        t = {}
        for g in m.parts:
            t[g.w[1][0]] = t.get(g.w[1][0], 0) + sum(len(q) - 2 for q in g.f)
        print(sorted(t.items(), key=lambda q: -q[1])[:40])
    m.finish(ao=.34, ao_dist=.28, ao_tint='#3f7a6a', card=dict(clip='card', frame=5, yaw=34, pitch=12, zoom=1.12))

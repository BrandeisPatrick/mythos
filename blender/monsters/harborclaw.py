"""Harbourclaw, Lighthouse Hermit: a deep blue hermit crab whose spiral shell has grown up into a striped lighthouse.

A crab is made of hard pieces, so every piece rides on one bone; only the feelers bend. `Shell` gives the smooth forms of the
crab, `patch` lays stripes on any surface (the whorls and the tower), and `Mech` writes the clips itself, one key a frame:
legs and claw arms are solved from where feet and wrists should be. (`Shell`, `Pose` and `Mech` come from ignis07.)
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
import forge
from forge import *

LIGHT = 'glow:#ffc93a'

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even paint, no pattern at all

# dark, middle, light, material, surface
PAL = {
    'W': ('#cdbfae', '#f8efdf', '#ffffff', 'bone', ('gloss', 1, .5)),   # white wall and shell
    'R': ('#123c8c', '#1f63c4', '#4c94f0', 'bone', ('gloss', 1, .5)),   # ocean blue stripes and roof
    'E': ('#7e1a16', '#cc3a2a', '#f07a5a', 'bone', ('gloss', 1, .5)),   # red accents: door and feelers
    'B': ('#0a2060', '#184aa6', '#4384ea', 'bone', ('gloss', 1, .5)),   # deep blue crab
    'N': ('#070f30', '#101f55', '#203a86', 'bone', ('gloss', 1, .5)),   # joints and the inside of the shell
    'A': ('#4f86c8', '#a5cdf0', '#eef9ff', 'bone', ('gloss', 1, .5)),   # pale blue edges and the anvil face
    'Y': ('#8a5512', '#d9982c', '#ffe08a', 'metal', ('gloss', 1, .5)),  # brass
    'K': ('#05060f', '#0b0d1c', '#1a1e38', 'gem', ('gloss', 1, .5)),    # pupils
    'T': ('#ff9d00', '#ffbe1e', '#ffe27a', LIGHT, None),
}
V = lambda *a: Vector(a)


def paint(g, key, axis=2, k=1.0, lo=None, hi=None):
    """Smooth dark-to-light gradient of a palette colour along an axis."""
    d, c, l, mat, surf = PAL[key]
    p = g.v[:, axis]
    lo, hi = p.min() if lo is None else lo, p.max() if hi is None else hi
    t = np.clip((p - lo) / (hi - lo), 0, 1) if abs(hi - lo) > 1e-5 else np.full(len(p), .6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(d, c, smoothstep(t, -.35, .5)), mix(c, l, smoothstep(t, .5, 1.15)))
    if not mat.startswith('glow'):
        g.col[:, :3] *= k
    g.mat = mat
    g.surf = None if surf is None else (surf[0], float(surf[1]), float(surf[2]))
    return g


# ---------------------------------------------------------------- flat shapes: [(x, z)...]

def ccw(p):
    p = np.asarray(p, float)
    a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return p[::-1] if a < 0 else p


def inset(p, d):
    e = np.roll(p, -1, 0) - p
    e = e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    n = np.stack([-e[:, 1], e[:, 0]], 1)
    n0 = np.roll(n, 1, 0)
    return p + (n0 + n) / np.maximum(1 + (n0 * n).sum(1), .3)[:, None] * d


def rect(w, h, r=0.0, x=0.0, z=0.0, seg=3):
    """Rectangle with round corners of radius r."""
    return soft([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)], r, seg)


def soft(p, r, seg=3):
    """Round the corners of a polygon."""
    p = ccw(p)
    if not r:
        return p
    o = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        half = math.acos(np.clip(u @ w, -1, 1)) / 2
        d = min(r / math.tan(half), .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b))
        rr = d * math.tan(half)
        m_ = b + (u + w) / np.linalg.norm(u + w) * rr / math.sin(half)
        a0, a1 = b + u * d - m_, b + w * d - m_
        for t in np.linspace(0, 1, seg + 1):
            q = a0 * (1 - t) + a1 * t
            o.append(m_ + q / np.linalg.norm(q) * rr)
    return np.array(o)


# ---------------------------------------------------------------- solids

def dense(p, step=.03):
    """Even points along an outline, so that the rounding for the pictures stays smooth."""
    o = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        o += [a + (b - a) * i / n for i in range(n)]
    return np.array(o)


def cap(q, base, y, flip=False):
    """Fill a flat outline with rings that shrink to its middle: no large many-sided face that could crease."""
    c, n, v, f = q.mean(0), len(q), [], []
    for i, t in enumerate((.93, .62, .30)):
        r = c + (q - c) * t
        v.append(np.column_stack([r[:, 0], np.full(n, y), r[:, 1]]))
        k0, k1 = (base[0] if i == 0 else base[1] + (i - 1) * n), base[1] + i * n
        f += [(k0 + j, k0 + (j + 1) % n, k1 + (j + 1) % n, k1 + j) for j in range(n)]
    v.append(np.array([[c[0], y, c[1]]]))
    m_ = base[1] + 3 * n
    f += [(m_ - n + j, m_ - n + (j + 1) % n, m_) for j in range(n)]
    return v, [t[::-1] for t in f] if flip else f


def pan(poly, prof, key='W', deep=.012, sharp=55, lo=None, hi=None):
    """A raised flat panel: rings [(inset, height)...] rising towards -Y from a buried foot, then a cap."""
    p = dense(ccw(poly))
    n, v = len(p), [np.column_stack([p[:, 0], np.full(len(p), deep), p[:, 1]])]
    for ins, h in prof:
        q = inset(p, ins) if ins else p
        v.append(np.column_stack([q[:, 0], np.full(n, -h), q[:, 1]]))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof)) for j in range(n)]
    cv, cf = cap(q, (len(prof) * n, (len(prof) + 1) * n), -prof[-1][1])
    v, f = v + cv, f + cf
    return paint(Geo(np.vstack(v), f, sharp=sharp), key, lo=lo, hi=hi)


def slab(poly, t, key='N', b=.008, sharp=55):
    """Free plate with both faces chamfered, centred on Y = 0."""
    p = dense(ccw(poly))
    n, b = len(p), min(b, t * .45)
    q = inset(p, b)
    v = [np.column_stack([r[:, 0], np.full(n, y), r[:, 1]]) for r, y in ((q, t / 2), (p, t / 2 - b), (p, b - t / 2), (q, -t / 2))]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)]
    c1, f1 = cap(q, (3 * n, 4 * n), -t / 2)
    c0, f0 = cap(q, (0, 7 * n + 1), t / 2, True)
    v, f = v + c1 + c0, f + f1 + f0
    return paint(Geo(np.vstack(v), f, sharp=sharp), key)


def box(sx, sy, sz, key='N', b=.012, r=0.0):
    return slab(rect(sx, sz, r), sy, key, b)


def lat(prof, seg=24, key='N', smooth=1):
    """Revolve [(radius, z)...] about Z, listed from the bottom up the outside and in over the top. Open ends stay open."""
    p = np.asarray(spline(prof, smooth) if smooth > 1 else prof, float)
    a, v, f, start = np.linspace(0, 2 * np.pi, seg, endpoint=False), [], [], []
    for r, z in p:
        start.append(len(v))
        v += [(0, 0, z)] if r < 1e-5 else [(r * math.cos(t), r * math.sin(t), z) for t in a]
    for (r0, _), (r1, _), i, k in zip(p[:-1], p[1:], start[:-1], start[1:]):
        for j in range(seg):
            j2 = (j + 1) % seg
            if r0 >= 1e-5 and r1 >= 1e-5:
                f.append((i + j, i + j2, k + j2, k + j))
            elif r0 >= 1e-5:
                f.append((i + j, i + j2, k))
            elif r1 >= 1e-5:
                f.append((i, k + j2, k + j))
    return paint(Geo(v, f, sharp=55), key)


def cyl(r, h, seg=16, key='N', b=.008):
    return lat([(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], seg, key)


def capsule(r, h, seg=16, key='W', k=.6):
    """Rounded bar along +Z from 0 to h."""
    a = np.radians([90, 60, 30, 0])
    lo = [(r * math.cos(t), r * k * (1 - math.sin(t))) for t in a]
    return lat(lo + [(q, h - z) for q, z in lo[::-1]], seg, key)


def out(g, x=0, z=0, h=0):
    """Turn something built along +Z so that it stands out of a panel, at height h."""
    return g.rot(90, 0, 0).move(x, -h, z)


def sideways(g, x=0, y=0, z=0):
    """Something built along +Z, laid along +X."""
    return g.rot(0, 90, 0).move(x, y, z)


def beam2(a, b, w, t, key='N', bev=.01, face=(0, -1, 0)):
    """Bar from a to b with round ends, w wide, t deep."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return slab(rect(w, L, w * .3, z=L / 2), t, key, bev).aim(a, b - a, face)


def rod(a, b, r, key='S', seg=12):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return paint(lathe([(0, 0), (r, 0), (r, L), (0, L)], seg, sharp=55), key).aim(a, b - a, (.3, -1, .2))


# ---------------------------------------------------------------- frames and bones

def frame4(X, Y, Z, o):
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = X, Y, Z, o
    return T


def at(o, z=(0, 0, 1), face=(0, -1, 0)):
    """Local +Z along z, local front (-Y) towards face."""
    z = np.asarray(z, float) / np.linalg.norm(z)
    y = -np.asarray(face, float)
    y = y - z * y.dot(z)
    y /= np.linalg.norm(y)
    return frame4(np.cross(y, z), y, z, o)


def limb(lo, hi, face=(0, -1, 0)):
    return at(lo, np.subtract(hi, lo), face)


def flat(o):
    if isinstance(o, Geo):
        yield o
    elif o is not None:
        for q in o:
            yield from flat(q)


def moved(o, T):
    r = []
    for g in flat(o):
        h = g.copy()
        h.v = h.v @ T[:3, :3].T + T[:3, 3]
        r.append(h)
    return r


BIN = {}


def put(bone, o, T=None, mirror=False):
    """Collect parts for a bone; parts with one material and surface become one mesh."""
    for g in flat(o):
        if T is not None:
            g = moved(g, T)[0]
        BIN.setdefault((bone, g.mat, g.surf, g.sharp), []).append(g)
        if mirror:
            BIN.setdefault((forge._flip(bone), g.mat, g.surf, g.sharp), []).append(g.mirrored())


def merged(gs):
    n = np.cumsum([0] + [len(g.v) for g in gs])
    r = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    r.p0, r.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return r


DIRS = np.array([d / np.linalg.norm(d) for d in np.random.RandomState(1).normal(size=(24, 3))])


def flush():
    """Join the parts of each bone, leaving out faces that the bone's own parts hide from every side."""
    bones, cut = {}, 0
    for key, gs in BIN.items():
        bones.setdefault(key[0], []).append(merged(gs))
    for bone, gs in bones.items():
        n = np.cumsum([0] + [len(g.v) for g in gs])
        co = np.vstack([g.v for g in gs])
        tree = BVHTree.FromPolygons([tuple(p) for p in co], [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f])
        for g in gs:
            keep = []
            for q in g.f:
                p = g.v[list(q)]
                c = p.mean(0)
                nn = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                L = np.linalg.norm(nn)
                nn = nn / L if L > 1e-12 else np.zeros(3)
                ring_ = p if len(q) <= 6 else p[::len(q) // 6]
                pts = [c] + [c * .15 + x * .85 for x in ring_] + ([c * .55 + x * .45 for x in ring_] if L > .004 else [])
                dd = np.where((DIRS @ nn)[:, None] > 0, DIRS, -DIRS)
                if any(tree.ray_cast(Vector(x + nn * .0015), Vector(d))[0] is None for x in pts for d in dd):
                    keep.append(q)
                else:
                    cut += len(q) - 2
            if not keep:
                continue
            used = np.unique(np.concatenate([np.array(q) for q in keep]))
            idx = np.zeros(len(g.v), int)
            idx[used] = np.arange(len(used))
            h = Geo(g.v[used], [tuple(idx[i] for i in q) for q in keep], g.col[used], g.mat, g.sharp)
            h.p0, h.surf = g._p0()[used], g.surf
            m.add(h, bone)
    print(f'  {cut} hidden triangles left out')


class Shell:
    """A smooth closed form through rounded cross-sections, skinned with curved panels.

    rows: (z, half-width, front y, back y, middle x = 0, squareness = 2.5; 2 is an ellipse, 5 nearly a box).
    Places on it are (u, k). u runs round it: 0 front, 2 = +x side, 4 back, -2 = -x side. k counts the rows, with
    smooth curves between them; -1..0 and n-1..n are the domed ends, `dome` high.
    """

    STEP = 12  # degrees a surface may turn between two edge loops

    def __init__(s, bone, rows, T=None, mirror=False, core='D', dome=(.03, .03), res=1, around=20, shade=None):
        s.bone, s.T, s.mirror = bone, np.eye(4) if T is None else T, mirror
        r = np.array([tuple(q) + (0, 2.5)[len(q) - 4:] for q in rows], float)
        s.n, s.dome, s.res = len(r) - 1, dome, 16
        s.tab = spline(r, s.res)
        rate = lambda a, b, h: h * max(0, 1 - (b[1] + b[3] - b[2]) / (a[1] + a[3] - a[2])) / abs(b[0] - a[0])
        s.t0 = [math.atan(rate(s.tab[i], s.tab[j], h)) for i, j, h in ((1, 0, dome[0]), (-2, -1, dome[1]))]  # the ends go on in the slope of the sides
        s.ax, s.lo, s.hi = shade or (2, r[:, 0].min() - dome[0], r[:, 0].max() + dome[1])  # axis, dark end, light end
        if core:
            k = np.concatenate([[-.94, -.5], np.linspace(0, s.n, s.n * res + 1), s.n + np.array([.5, .94])])
            u = np.linspace(0, 8, around, endpoint=False)
            P, N = s.point(*np.meshgrid(u, k), normal=True)
            g = forge._stitch(list(P - N * .003), True, 55)
            put(bone, paint(g, core, s.ax, lo=s.lo, hi=s.hi), s.T, mirror)

    def point(s, u, k, normal=False):
        u, k = np.broadcast_arrays(np.asarray(u, float), np.asarray(k, float))
        kk = np.clip(k, 0, s.n) * s.res
        z, w, f, b, x, e = (np.interp(kk, np.arange(len(s.tab)), s.tab[:, i]) for i in range(6))
        q = 1.0
        for t0, h, kk in zip(s.t0, (-s.dome[0], s.dome[1]), (-k, k - s.n)):
            t = t0 + (np.pi / 2 - t0) * np.clip(kk, 0, .995)
            q = q * np.cos(t) / math.cos(t0)
            z = z + h * (np.sin(t) - math.sin(t0)) / math.cos(t0)
        a = -np.pi / 2 + u * np.pi / 4
        c, d = np.cos(a), np.sin(a)
        X = np.sign(c) * np.abs(c) ** (2 / e) * w * q + x
        Y = np.sign(d) * np.abs(d) ** (2 / e) * (b - f) / 2 * q + (f + b) / 2
        P = np.stack([X, Y, z], -1)
        if not normal:
            return P
        h = .03
        n = np.cross(s.point(u + h, k) - s.point(u - h, k), s.point(u, k + h) - s.point(u, k - h))
        return P, n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)

    @staticmethod
    def _edge(q):
        """An edge of a panel: a number, or 2 or 3 values along it for a slanted or curved edge, or a function."""
        if callable(q):
            return q
        q = np.atleast_1d(np.asarray(q, float))
        if len(q) == 3:
            return lambda t: q[0] * (1 - t) * (1 - 2 * t) + q[1] * 4 * t * (1 - t) + q[2] * t * (2 * t - 1)
        return lambda t: q[0] + (q[-1] - q[0]) * t

    def panel(s, u0, u1, k0, k1, key='W', h=.018, gap=.014, b=.008, r=.028, step=None, deep=.005, sym=False, put_=True, tint=None):
        """A curved panel between two u edges and two k edges, `gap` apart from its neighbours, `h` high, corners rounded by r."""
        if sym:
            neg = lambda q: (lambda t, q=s._edge(q): -q(t))
            rev = lambda q: (lambda t, q=s._edge(q): q(1 - t))
            s.panel(neg(u1), neg(u0), rev(k0), rev(k1), key, h, gap, b, r, step, deep, tint=tint)
        step = step or s.STEP
        a0, a1, c0, c1 = map(s._edge, (u0, u1, k0, k1))
        A = lambda x, y: (a0(y) + (a1(y) - a0(y)) * x, c0(x) + (c1(x) - c0(x)) * y)
        D = np.linspace(0, 1, 49)

        def nodes(curves):
            """Even spacing by how much the surface turns, and the length."""
            best, size = None, 0
            for P in curves:
                e = np.diff(P, axis=0)
                L = np.linalg.norm(e, axis=1)
                size = max(size, L.sum())
                t = e / np.maximum(L, 1e-9)[:, None]
                turn = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)))
                q = np.concatenate([[0], np.cumsum(L / .30 + np.concatenate([[0], turn]) / step)])
                if best is None or q[-1] > best[-1]:
                    best = q
            n = max(1, math.ceil(best[-1] - .15))
            return np.interp(np.linspace(0, best[-1], n + 1), best, D), size
        mid = (.08, .5, .92)
        sn, Lu = nodes([s.point(*A(D, np.full(49, y))) for y in mid])
        tn, Lk = nodes([s.point(*A(np.full(49, x), D)) for x in mid])
        r = min(r, Lu * .4, Lk * .4)
        for L, name in ((Lu, 's'), (Lk, 't')):
            q = sn if name == 's' else tn
            if r > .004:
                e = r / L
                q = np.unique(np.concatenate([[0, e, 1 - e, 1], q[(q > e * 1.7) & (q < 1 - e * 1.7)]]))
            if name == 's':
                sn = q
            else:
                tn = q
        X, Y = np.meshgrid(sn, tn)
        if r > .004:
            x, y = X * Lu, Y * Lk
            qx = np.maximum(np.maximum(r - x, x - (Lu - r)), 0) / r
            qy = np.maximum(np.maximum(r - y, y - (Lk - r)), 0) / r
            c = np.maximum(qx, qy) / np.maximum(np.hypot(qx, qy), 1e-9)
            x = np.where((qx > 0) & (qy > 0), np.where(x < Lu / 2, r - r * qx * c, Lu - r + r * qx * c), x)
            y = np.where((qx > 0) & (qy > 0), np.where(y < Lk / 2, r - r * qy * c, Lk - r + r * qy * c), y)
            X, Y = x / Lu, y / Lk

        def grid(pad):
            """The panel's nodes, pulled in from its edges by pad metres."""
            Xp, Yp = X.copy(), Y.copy()
            for i in range(len(tn)):
                P = s.point(*A(D, np.full(49, tn[i])))
                q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
                p = min(pad, q[-1] * .45)
                a, b_ = np.interp([p, q[-1] - p], q, D)
                Xp[i] = a + (b_ - a) * X[i]
            for j in range(len(sn)):
                P = s.point(*A(np.full(49, sn[j]), D))
                q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
                p = min(pad, q[-1] * .45)
                a, b_ = np.interp([p, q[-1] - p], q, D)
                Yp[:, j] = a + (b_ - a) * Y[:, j]
            return s.point(*A(Xp, Yp), normal=True)
        nt, ns = X.shape
        P, N = grid(gap / 2 + b)
        E, M = grid(gap / 2)
        rim = [(0, j) for j in range(ns)] + [(i, ns - 1) for i in range(1, nt)] + [(nt - 1, j) for j in range(ns - 2, -1, -1)] + [(i, 0) for i in range(nt - 2, 0, -1)]
        ri, rj = np.array(rim).T
        v = [(P + N * h).reshape(-1, 3), E[ri, rj] + M[ri, rj] * (h - b * .8), E[ri, rj] - M[ri, rj] * deep]
        f = [(i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j) for i in range(nt - 1) for j in range(ns - 1)]
        n, o = len(rim), nt * ns
        for j in range(n):
            j2 = (j + 1) % n
            f.append((o + j, o + j2, ri[j2] * ns + rj[j2], ri[j] * ns + rj[j]))
            f.append((o + n + j, o + n + j2, o + j2, o + j))
        g = paint(Geo(np.vstack(v), f, sharp=55), key, s.ax, lo=s.lo, hi=s.hi)
        if tint is not None:
            g.col[:, :3] *= tint
        if put_:
            put(s.bone, g, s.T, s.mirror)
        return s if put_ else g

    def speed(s, u, k, along):
        h = .02
        a, b_ = ((u + h, k), (u - h, k)) if along == 'u' else ((u, k + h), (u, k - h))
        return np.linalg.norm(s.point(*a) - s.point(*b_), axis=-1) / (2 * h)

    def strip(s, w, u=None, k=None, key='T', h=.010, **kw):
        """An inlaid line w metres wide. strip(u=(from, to), k=place) runs round the form, strip(u=place, k=(from, to)) along it."""
        kw = dict(gap=0, b=.004, r=w * .45, step=s.STEP * 1.3, **kw)
        if np.ndim(u):
            q = s._edge(k)
            uu = lambda t: u[0] + (u[1] - u[0]) * t
            side = lambda sg: (lambda t: q(t) + sg * w / 2 / s.speed(uu(np.asarray(t, float)), q(t), 'k'))
            return s.panel(u[0], u[1], side(-1), side(1), key, h, **kw)
        q = s._edge(u)
        kk = lambda t: k[0] + (k[1] - k[0]) * t
        side = lambda sg: (lambda t: q(t) + sg * w / 2 / np.maximum(s.speed(q(t) + .12, kk(np.asarray(t, float)), 'u'), .02))
        return s.panel(side(-1), side(1), k[0], k[1], key, h, **kw)


    def spot(s, u, k):
        """Frame on the surface: x to the right, z along the form, -Y outwards, for a flat detail."""
        P, N = s.point(u, k, normal=True)
        d = s.point(u, k + .05) - s.point(u, k - .05)
        return s.T @ at(P, d, N)

    def on(s, u, k, o):
        put(s.bone, o, s.spot(u, k), s.mirror)
        return s


# ---------------------------------------------------------------- the clips: a pose for every frame

def pchip(f, keys):
    """Smooth through {frame: value} without overshoot, so holds hold."""
    fr = sorted(keys)
    x, y = np.asarray(fr, float), np.asarray([keys[q] for q in fr], float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h = np.diff(x)
    d = np.diff(y, axis=0) / (h if y.ndim == 1 else h[:, None])
    k = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        k[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * k[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * k[i + 1])


def ramp(f, a, b, lo=0.0, hi=1.0):
    return float(lo + (hi - lo) * smoothstep(f, a, b))


def spike(f, a, p, b):
    """0 before a, 1 at p, 0 after b."""
    return ramp(f, a, p) * (1 - ramp(f, p, b))


def jolt(f, t0, decay=4.0, period=6.0):
    return 0.0 if f < t0 else math.exp(-(f - t0) / decay) * math.cos(2 * math.pi * (f - t0) / period)


def rot3(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix()


def basis(a, b):
    a = Vector(a).normalized()
    b = Vector(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def bend(P, E, a, b, pole):
    """Middle and end of a two-part limb from P towards E."""
    d = E - P
    dist = d.length
    r = min(max(dist, abs(a - b) + 1e-3), (a + b) * .999)
    d.normalize()
    q = (pole - d * pole.dot(d)).normalized()
    x = (a * a + r * r - b * b) / (2 * r)
    return P + d * x + q * math.sqrt(max(a * a - x * x, 0)), P + d * r, dist - a - b


class Pose:
    """The body in one frame. D[bone] moves a point of the rest model to where it is now."""
    short = {}

    def __init__(s, mech):
        s.m, s.D, s.scale = mech, {}, {}

    def h(s, b):
        return V(*s.m.bones[b][0])

    def d(s, b):
        if b not in s.D:
            p = s.m.bones[b][2]
            s.D[b] = s.d(p).copy() if p else Matrix.Identity(4)
        return s.D[b]

    def par(s, b):
        return s.d(s.m.bones[b][2])

    def world(s, b, pos, R):
        s.D[b] = Matrix.Translation(pos) @ R.to_4x4() @ Matrix.Translation(-s.h(b))

    def fk(s, b, x=0, y=0, z=0, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ rot3(x, y, z).to_4x4() @ Matrix.Translation(-h)

    def hinge(s, b, axis, deg, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ Matrix.Rotation(math.radians(deg), 4, V(*axis)) @ Matrix.Translation(-h)

    def pt(s, b, p):
        return s.d(b) @ V(*p)

    def limb2(s, b1, b2, end0, E, pole):
        """Aim two bones so that the rest point end0 of the second lands on E."""
        P0, K0, E0 = s.h(b1), s.h(b2), V(*end0)
        u0, v0 = K0 - P0, E0 - K0
        P = s.par(b1) @ P0
        K, E2, over = bend(P, E, u0.length, v0.length, pole)
        if over > .01:
            s.short[b2] = max(s.short.get(b2, 0), over)
        n0 = u0.cross(v0)
        n = (K - P).cross(E2 - K)
        s.world(b1, P, basis(K - P, n) @ basis(u0, n0).transposed())
        s.world(b2, K, basis(E2 - K, n) @ basis(v0, n0).transposed())
        return E2

    def piston(s, a, b):
        """A cylinder and its rod keep pointing at each other."""
        A0, B0 = s.h(a), s.h(b)
        A, B = s.par(a) @ A0, s.par(b) @ B0
        for n, p, d0, d in ((a, A, B0 - A0, B - A), (b, B, A0 - B0, A - B)):
            R = s.par(n).to_3x3()
            s.world(n, p, (R @ d0).rotation_difference(d).to_matrix() @ R)


class Mech(Monster):
    poser = None  # fn(pose, clip name, frame, length)

    def _weights(s, g):
        if g.w[0] == 'lin':
            (a, b), t = g.w[1:]
            return {a: 1 - t, b: t}
        return super()._weights(g)

    def _make_actions(s):
        ad = s.arm.animation_data_create()
        B = {b: s.arm.data.bones[b].matrix_local.to_quaternion() for b in s.bones}
        heads = {b: V(*q[0]) for b, q in s.bones.items()}
        for name, c in s.clips.items():
            L, data = c['length'], {b: [] for b in s.bones}
            for f in range(L + 1):
                P = Pose(s)
                s.poser(P, name, f, L)
                for b, (_, _, p) in s.bones.items():
                    M = s.par_inv(P, p) @ P.d(b)
                    lo = B[b].inverted() @ (M @ heads[b] - heads[b])
                    q = B[b].inverted() @ M.to_3x3().to_quaternion() @ B[b]
                    if data[b] and Quaternion(data[b][-1][3:7]).dot(q) < 0:
                        q.negate()
                    sc = P.scale.get(b, HIDDEN if b.startswith('fx') else 1)
                    data[b].append((*lo, *q, *((sc,) * 3 if np.isscalar(sc) else sc)))
            act = bpy.data.actions.new(name)
            ad.action = act
            s.arm.pose.bones[0].keyframe_insert('location', frame=0)
            bag = act.layers[0].strips[0].channelbag(ad.action_slot)
            for fc in list(bag.fcurves):
                bag.fcurves.remove(fc)
            for b, rows in data.items():
                a = np.array(rows)
                for path, k0, n in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
                    still = np.ptp(a[:, k0:k0 + n], 0).max() < 1e-6
                    fr = np.array([0, L]) if still else np.arange(L + 1)
                    for i in range(n):
                        fc = bag.fcurves.new(f'pose.bones["{b}"].{path}', index=i, group_name=b)
                        fc.keyframe_points.add(len(fr))
                        fc.keyframe_points.foreach_set('co', np.column_stack([fr, a[fr, k0 + i]]).ravel())
                        fc.keyframe_points.foreach_set('interpolation', np.ones(len(fr), np.int32))
                        fc.update()
            tr = ad.nla_tracks.new()
            tr.name = name
            tr.strips.new(name, 0, act)
            tr.mute = True
            c['action'] = act
            ad.action = None
        for b, over in Pose.short.items():
            print(f'reach: {b} is {over:.2f} m short')
        s.pose('idle', 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'

    @staticmethod
    def par_inv(P, p):
        return P.d(p).inverted() if p else Matrix.Identity(4)


m = Mech('harborclaw', 'Harbourclaw, Lighthouse Hermit', deck='Fish', attribute='WATER', type='Aqua', level=6, atk=2000, defense=2800,
         accent='#ffc93a', range='ranged', lore='Sailors steered by its lamp for a hundred years before one of them noticed that the coast had moved. '
         'It has never lost a ship, though it has kept a few.')

# ---------------------------------------------------------------- skeleton (rest = standing, claws forward)

B = m.bone
AX, AY = -.24, .50                     # the axis of the spiral and of the tower
ZB = .92                               # middle of the crab's body
SHP = (AX, AY, .30)
LAMP = (AX, AY, 2.50)
B('root', (0, 0, 0), (0, 0, .25))
B('shell', SHP, (AX, AY, .7), 'root')
B('tower', (AX, AY, 1.45), (AX, AY, 1.9), 'shell')
B('lamp', LAMP, (AX, AY, 2.7), 'tower')
B('body', (0, -.45, ZB), (0, -.8, ZB), 'root')
SIDES = (('.L', 1), ('.R', -1))
B('eye1.L', (.13, -.86, 1.10), (.17, -.93, 1.36), 'body')
B('eye2.L', (.17, -.93, 1.36), (.17, -1.05, 1.36), 'eye1.L')
B('lid.L', (.17, -.93, 1.37), (.17, -1.0, 1.45), 'eye2.L')
B('jaw.L', (.075, -.98, .86), (.06, -1.05, .70), 'body')
FEEL = [(.21, -.90, 1.02), (.36, -1.12, 1.26), (.56, -1.16, 1.52), (.80, -1.04, 1.66), (1.04, -.84, 1.64)]
for i in range(4):
    B(f'feel{i + 1}.L', FEEL[i], FEEL[i + 1], f'feel{i}.L' if i else 'body')
LEGS = ('a', 'b')
LEG = {'a': ((.36, -.52, .84), (.86, -.78, 1.16), (1.26, -.96, .0)), 'b': ((.38, -.24, .84), (.96, -.20, 1.22), (1.46, -.14, .0))}
for n, (p0, p1, p2) in LEG.items():
    B(f'fem_{n}.L', p0, p1, 'body')
    B(f'tib_{n}.L', p1, p2, f'fem_{n}.L')
ARM = {'.L': ((.34, -.74, .88), (.80, -.86, .96), (.74, -1.10, .84)), '.R': ((-.34, -.74, .88), (-.72, -.92, 1.0), (-.62, -1.20, .86))}
for q, (p0, p1, p2) in ARM.items():
    B('arm1' + q, p0, p1, 'body')
    B('arm2' + q, p1, p2, 'arm1' + q)
    B('claw' + q, p2, tuple(np.add(p2, (0, -.4, 0))), 'arm2' + q)
KC = 1.2  # size of the anvil claw
HNG = {'.L': tuple(np.add(ARM['.L'][2], (0, -.36 * KC, .10 * KC))), '.R': tuple(np.add(ARM['.R'][2], (0, -.30, .05)))}
for q in HNG:
    B('pinch' + q, HNG[q], tuple(np.add(HNG[q], (0, -.4, 0))), 'claw' + q)
keep = {b: m.bones[b] for b in m.bones if b[:3] in ('arm', 'cla', 'pin')}
for b in keep:
    del m.bones[b]
m.mirror_bones()
m.bones.update(keep)

# ---------------------------------------------------------------- surfaces that carry stripes

def patch(S, lo, hi, t0, t1, key, h=.014, b=.008, nu=8, nt=40, deep=.004, shade=None):
    """A raised stripe with a rolled edge on the surface S(u, t) -> points, normals, from u = lo(t) to hi(t)."""
    f0, f1 = [(q if callable(q) else (lambda t, q=q: np.full_like(t, q))) for q in (lo, hi)]
    tm = np.array([(t0 + t1) / 2])
    Lu = max(np.linalg.norm(np.diff(S(np.linspace(f0(tm)[0], f1(tm)[0], 9), np.full(9, tm[0]))[0], axis=0), axis=1).sum(), 1e-4)
    um = (f0(tm)[0] + f1(tm)[0]) / 2
    Lt = np.linalg.norm(np.diff(S(np.full(33, um), np.linspace(t0, t1, 33))[0], axis=0), axis=1).sum()

    def axis(n, L):
        e = min(b / L, .3)
        x = np.concatenate([[0, 0, e * .35], np.linspace(e, 1 - e, n), [1 - e * .35, 1, 1]])
        return x, np.concatenate([[-deep, h * .55, h * .88], np.full(n, h), [h * .88, h * .55, -deep]])
    x, hx = axis(nu, Lu)
    y, hy = axis(nt, Lt)
    X, Y = np.meshgrid(x, y)
    T = t0 + (t1 - t0) * Y
    P, N = S(f0(T) + (f1(T) - f0(T)) * X, T)
    H = np.minimum(*np.meshgrid(hx, hy))
    v = (P + N * H[..., None]).reshape(-1, 3)
    k = len(x)
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(y) - 1) for j in range(k - 1)]
    g = Geo(v, f, sharp=60)
    i, j = len(y) // 2, k // 2
    p = v.reshape(len(y), k, 3)
    if np.dot(np.cross(p[i, j + 1] - p[i, j], p[i + 1, j] - p[i, j]), N[i, j]) < 0:
        g.f = [q[::-1] for q in g.f]
    return paint(g, key, *(shade or (2,)))


def surface(raw, mid, eu, et):
    """raw(u, t) -> points, mid(t) -> centre line: adds outward normals."""
    def S(u, t):
        u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float))
        P = raw(u, t)
        n = np.cross(raw(u + eu, t) - raw(u - eu, t), raw(u, t + et) - raw(u, t - et))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        return P, n * np.where(((P - mid(t)) * n).sum(-1) < 0, -1, 1)[..., None]
    return S


# the spiral: t in turns round the axis; u in degrees round the tube: 0 outwards, 90 up, 180 towards the axis
T0, T1 = -.20, 2.05


def coil(t):
    """Centre and radius of the tube."""
    t = np.asarray(t, float)
    a, k = 2 * np.pi * t, np.exp(-.60 * (t - T0))
    R, r = .60 * k, .545 * k
    z = .60 + 1.18 * (1 - np.exp(-.62 * (t - T0)))
    c = np.stack([AX + R * np.cos(a), AY + R * np.sin(a), z], -1)
    g = np.clip((T0 + .17 - t) / .17, 0, None)  # the mouth unrolls straight to the front
    c = c + np.stack([-.10 * g ** 1.5, -.26 * g ** 1.6, .14 * g ** 1.5], -1)
    return c, r * (1 + .06 * g ** 2)


def coil_raw(u, t):
    c, r = coil(t)
    e = 1e-3
    d = coil(t + e)[0] - coil(t - e)[0]
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    up = np.array([0, 0, 1.0]) - d * d[..., 2:3]
    up /= np.linalg.norm(up, axis=-1, keepdims=True)
    side = np.cross(d, up)
    a = np.radians(u)
    return c + (side * np.cos(a)[..., None] + up * np.sin(a)[..., None]) * r[..., None]


coil_s = surface(coil_raw, lambda t: coil(t)[0], .5, 1e-3)
ZS = (2, 1.0, -.1, 1.25)  # shade by height
ts = np.concatenate([np.linspace(T0, 0, 14)[:-1], np.linspace(0, 1, 52)[:-1], np.linspace(1, T1, 40)])
us = np.linspace(0, 360, 44, endpoint=False)
put('shell', paint(forge._stitch([coil_raw(us, np.full(44, t)) for t in ts], False, 180), 'W', *ZS))
inner = forge._stitch([coil_raw(us, np.full(44, t)) * k + coil(t)[0] * (1 - k) for t, k in ((T0, .99), (T0 + .01, .90), (T0 + .06, .86), (T0 + .13, .80), (T0 + .19, .5))], True, 180)
inner.f = [q[::-1] for q in inner.f]
put('shell', paint(inner, 'N', 1, lo=.3, hi=-.4))
c0, r0 = coil(np.array(T0))
lip = [tuple(p) for p in coil_raw(np.linspace(0, 360, 48, endpoint=False), np.full(48, T0))]
lipc = np.array(lip) - c0
sec = [(-.050, .004), (-.015, .030), (.028, .026), (.045, .0), (.028, -.030), (-.015, -.032), (-.050, -.020)]  # rolled lip: along the tube, outwards
dt = coil(np.array(T0 + 1e-3))[0] - c0
dt /= np.linalg.norm(dt)
sec = spline(np.array(sec + [sec[0]]), 3)[:-1]
v = np.array([c0 + q + q / np.linalg.norm(q) * o - dt * a for q in lipc for a, o in sec])
k = len(sec)
g = Geo(v, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % 48) * k + (j + 1) % k, ((i + 1) % 48) * k + j) for i in range(48) for j in range(k)], sharp=180)
vol = sum(np.dot(g.v[q[0]] - c0, np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])) for q in g.f)
if np.dot(np.cross(g.v[g.f[1][1]] - g.v[g.f[1][0]], g.v[g.f[1][2]] - g.v[g.f[1][0]]), lipc[0]) < 0:
    g.f = [q[::-1] for q in g.f]
put('shell', paint(g, 'Y', 2))
TS1 = T0 + .035
put('shell', [patch(coil_s, 22, 58, TS1, 1.78, 'R', nt=120, nu=7, shade=ZS), patch(coil_s, -60, -24, TS1, 1.05, 'R', nt=90, nu=7, shade=ZS),
              patch(coil_s, 66, 71, TS1, 1.70, 'Y', h=.020, nt=110, nu=2, shade=ZS), patch(coil_s, -20, -15.5, TS1, 1.1, 'Y', h=.016, nt=90, nu=2, shade=ZS),
              patch(coil_s, 14, 18, TS1, 1.70, 'Y', h=.016, nt=110, nu=2, shade=ZS)])
for i in range(7):  # portholes in a row round the widest whorl, evenly smaller
    t = .05 + .098 * i
    P, N = coil_s(np.array(-.5), np.array(t))
    r = .078 * math.exp(-.55 * (t - T0)) + .012
    put('shell', [lat([(r * 1.28, -.02), (r * 1.28, .016), (r * 1.12, .030), (r * .92, .026), (r * .86, .008)], 26, 'Y'), lat([(r * .88, .010), (0, .016)], 22, 'T')], at(tuple(P), N))

# ---------------------------------------------------------------- the tower

PROF = np.array([(.400, 1.40), (.345, 1.55), (.300, 1.72), (.270, 1.90), (.252, 2.08), (.250, 2.16)])


def tower_raw(u, t):
    r = np.interp(t, *spline(PROF, 8).T[::-1])
    a = np.radians(u)
    return np.stack([AX + r * np.cos(a), AY + r * np.sin(a), t], -1)


tower_s = surface(tower_raw, lambda t: np.stack([np.full_like(t, AX), np.full_like(t, AY), t], -1), .5, 1e-3)
TA_ = at((AX, AY, 0), (0, 0, 1))
put('tower', lat(np.vstack([[(.33, 1.36)], spline(PROF, 4)]), 56, 'W'), TA_)
for q in range(2):  # the blue stripe climbs on from the shell, twice round
    a0 = 180 * q + 20
    put('tower', patch(tower_s, lambda t, a0=a0: a0 + (t - 1.40) * 350, lambda t, a0=a0: a0 + 88 + (t - 1.40) * 350, 1.41, 2.13, 'R', nt=44, nu=16, shade=(2, 1.0, 1.0, 2.35)))
put('tower', [lat([(.245, 2.10), (.275, 2.13), (.285, 2.155), (.36, 2.20), (.425, 2.215), (.435, 2.235), (.435, 2.265), (.42, 2.28), (.15, 2.28)], 56, 'W'),
              lat([(.437, 2.232), (.449, 2.238), (.449, 2.262), (.437, 2.268)], 56, 'Y'),
              lat([(.225, 2.275), (.232, 2.285), (.232, 2.345), (.218, 2.36), (.16, 2.36)], 48, 'R')], TA_)
for i in range(12):  # brackets and rail posts
    a = 2 * math.pi * (i + .5) / 12
    d = np.array([math.cos(a), math.sin(a), 0])
    put('tower', slab([(.23, 2.03), (.27, 2.08), (.385, 2.195), (.385, 2.215), (.23, 2.215)], .036, 'Y', .008).rot(0, 0, math.degrees(a)), TA_)
    put('tower', lat([(.012, 0), (.012, .195), (.022, .205), (.022, .225), (.012, .24), (0, .242)], 10, 'Y'), at(tuple(np.array([AX, AY, 2.275]) + d * .405), (0, 0, 1)))
for z in (2.365, 2.462):
    put('tower', paint(ring(.405, .0135, 56, 8), 'Y', 2), at((AX, AY, z), (0, 0, 1)))
for i in range(8):  # the lamp room: eight slim columns under a ribbed roof
    a = 2 * math.pi * (i + .5) / 8
    put('tower', lat([(.013, 0), (.013, .30)], 10, 'W'), at((AX + .20 * math.cos(a), AY + .20 * math.sin(a), 2.355), (0, 0, 1)))
ROOF = np.array([(.262, 2.655), (.250, 2.680), (.185, 2.745), (.095, 2.812), (.045, 2.850), (.040, 2.885)])


def roof_raw(u, t):
    p = spline(ROOF, 8)
    r, z = np.interp(t, np.linspace(0, 1, len(p)), p[:, 0]), np.interp(t, np.linspace(0, 1, len(p)), p[:, 1])
    a = np.radians(u)
    return np.stack([AX + r * np.cos(a), AY + r * np.sin(a), z], -1)


roof_s = surface(roof_raw, lambda t: np.stack([np.full_like(t, AX), np.full_like(t, AY), 2.5 + 0 * t], -1), .5, 1e-3)
put('tower', [lat(np.vstack([[(.17, 2.64), (.25, 2.636)], spline(ROOF, 4), [(0, 2.89)]]), 56, 'R'), lat([(.255, 2.634), (.272, 2.640), (.274, 2.660), (.258, 2.672)], 56, 'Y'),
              lat([(.038, 2.875), (.058, 2.905), (.062, 2.930), (.045, 2.965), (.018, 2.985), (.013, 3.05), (0, 3.06)], 24, 'Y', 2)], TA_)
for i in range(8):
    a = 45 * i + 22.5
    put('tower', patch(roof_s, lambda t, a=a: a - 5 - 2 * t, lambda t, a=a: a + 5 + 2 * t, .05, .80, 'W', h=.012, nt=10, nu=3))
# the lamp: a bright lens on both sides, brass shields between them
TL = at(LAMP, (0, 0, 1))
put('lamp', lat([(0, -.13), (.055, -.125), (.095, -.07), (.105, 0), (.095, .07), (.055, .125), (0, .13)], 28, 'T', 2), TL)
for sg in (1, -1):
    put('lamp', [lat([(.110, .055), (.122, .07), (.122, .105), (.108, .115), (.096, .105)], 30, 'Y'), lat([(.100, .09), (.07, .125), (0, .14)], 26, 'T')], at(LAMP, (0, -sg, 0), (0, 0, 1)))
    put('lamp', slab(rect(.12, .20, .03), .02, 'Y').rot(0, 0, 90).move(.135 * sg, 0, 0), TL)


def on_tower(a, z, o):
    """Put a flat detail on the tower wall at angle a (degrees), leaning with the wall."""
    P, N = tower_s(np.array(float(a)), np.array(z))
    put('tower', o, at(tuple(P), tower_s(np.array(float(a)), np.array(z + .1))[0] - P, N))


arch = lambda w, h: np.array([(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(t), h - w / 2 + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 13)])
DOOR = 118
on_tower(DOOR, 1.545, [pan(arch(.215, .315), [(0, .030), (.012, .040)], 'Y', .045), pan(arch(.160, .275), [(0, .034), (.006, .050)], 'E', .02),
                       *moved([lat([(.040, -.01), (.040, .058), (.030, .062), (.028, .052)], 20, 'Y'), lat([(.030, .055), (0, .058)], 18, 'T')], at((0, 0, .185), (0, -1, 0), (0, 0, 1))),
                       out(lat([(.013, 0), (.013, .068), (0, .074)], 12, 'Y'), .050, .095)])
for a, z, s_ in ((-62, 1.66, 1.0), (28, 1.80, .92), (208, 1.80, .92), (118, 1.945, .80), (298, 1.94, .80)):
    on_tower(a, z, [pan(arch(.120 * s_, .185 * s_), [(0, .024), (.010, .034)], 'W', .06), pan(arch(.076 * s_, .142 * s_).__add__((0, .016)), [(0, .036), (.004, .040)], 'T', .02)])
for i in range(10):  # stairs up the back of the whorl to the door
    t = .86 + .052 * i
    P, N = coil_s(np.array(76 - .8 * i), np.array(t))
    c = coil(np.array(t))[0]
    d = np.array([math.cos(2 * math.pi * t), math.sin(2 * math.pi * t), 0])
    put('shell', slab(rect(.235 - .006 * i, .075, .02), .085, 'W', .012).rot(90, 0, 0), at(tuple(P + (0, 0, .012)), (0, 0, 1), tuple(np.cross(d, (0, 0, 1)))))

# ---------------------------------------------------------------- the crab

FWD = lambda p: at(p, (0, -1, 0), (0, 0, 1))   # local z = forward, local front = up, local x = its right
BD = FWD((0, 0, ZB))
bd = Shell('body', [(-.10, .24, -.16, .16, 0, 2.2), (.10, .36, -.25, .22, 0, 2.2), (.36, .45, -.30, .24, 0, 2.2), (.64, .42, -.27, .22, 0, 2.2), (.86, .29, -.20, .17, 0, 2.2), (.97, .18, -.12, .11, 0, 2.2)],
           BD, core='N', shade=(1, .20, -.27), dome=(.03, .03), res=4, around=40)
bd.panel(-1.5, 1.5, (1.65, 1.95, 1.65), (3.95, 4.50, 3.95), 'B', h=.045, r=.12)                              # the great shield
bd.panel(-1.5, 1.5, (.75, 1.05, .75), (1.55, 1.85, 1.55), 'B', h=.034, r=.05).panel(-1.5, 1.5, (-.1, .15, -.1), (.65, .95, .65), 'B', h=.026, r=.05)
bd.panel(1.55, 2.25, .9, 4.3, 'A', h=.034, r=.04, sym=True)                                                  # pale side edges
bd.panel(-.62, -.10, (2.35, 2.25), (3.75, 4.0), 'A', h=.054, r=.05, sym=False)
bd.panel(.10, .62, (2.25, 2.35), (4.0, 3.75), 'A', h=.054, r=.05, sym=False)
for u, k, r in ((1.02, 2.15, .036), (1.02, 2.70, .032), (1.02, 3.20, .027), (.98, 3.62, .022)):  # lights along the shield
    for sg in (1, -1):
        bd.on(u * sg, k, out(lat([(r * 1.35, -.02), (r * 1.35, .010), (r * 1.1, .018), (r * .9, .012)], 20, 'Y'), h=.045))
        bd.on(u * sg, k, out(lat([(r * .95, .010), (r * .6, .020), (0, .024)], 18, 'T'), h=.045))
bd.panel(2.35, 3.95, 1.2, 4.6, 'A', h=.012, sym=True)
# brow ridge over the eyes and the mouth plates below
put('body', paint(tube([(-.33, -.78, 1.00), (-.17, -.95, 1.045), (0, -1.01, 1.075), (.17, -.95, 1.045), (.33, -.78, 1.00)], [.03, .050, .060, .050, .03], sides=16, res=8), 'B', 2))
for q, sd in SIDES:
    jw = Shell('jaw' + q, [(0, .060, -.05, .05, 0, 2.4), (.10, .072, -.06, .05, 0, 2.4), (.22, .045, -.045, .035, 0, 2.4), (.28, .015, -.015, .012, 0, 2.2)],
               at((.080 * sd, -.965, .92), (-.10 * sd, -.28, -.9), (0, -1, 0)), core='A', shade=(2, .28, -.05), dome=(.03, .01), res=4, around=20)
    jw.panel(-1.4, 1.4, .3, 2.2, 'B', h=.016, r=.03)
    # eyes on stalks
    a, b = np.array(m.bones['eye1' + q][0]), np.array(m.bones['eye1' + q][1])
    L = np.linalg.norm(b - a)
    put('eye1' + q, [lat([(.062, -.05), (.066, .02), (.052, .06), (.046, L * .6), (.056, L - .06), (.058, L)], 24, 'B', 3), lat([(.058, L * .42), (.066, L * .46), (.066, L * .54), (.058, L * .58)], 24, 'A')], at(tuple(a), b - a))
    e = b + (0, -.01, .02)
    put('eye2' + q, paint(ball(.112, 32, 20), 'W', 2), at(tuple(e), (0, 0, 1)))
    F = at(tuple(e), (.16 * sd, -1, .22), (0, 0, 1))
    zs = lambda r: math.sqrt(.112 ** 2 - r * r)
    put('eye2' + q, [lat([(.086, zs(.086) - .002), (.080, zs(.080) + .006), (.044, zs(.044) + .007)], 28, 'T'), lat([(.050, zs(.05) + .004), (.044, zs(.044) + .010), (0, zs(0) + .010)], 24, 'K')], F)
    put('eye2' + q, paint(ball(.018, 12, 8), 'W').move(.028 * sd, -.030, zs(.04) + .012), F)
    # upper lid: a blue cap, lower towards the middle
    n_ = np.array([-.40 * sd, .12, .90])
    th = np.radians(np.linspace(80, 0, 14))
    cap = lat([(.108, .012), (.124, .014)] + [(.1275 * math.sin(t), .1275 * math.cos(t)) for t in th], 40, 'B')
    put('lid' + q, cap, at(tuple(e), n_))
    # feelers
    s_ = np.array([sd, 1, 1])
    fl = paint(tube(np.array(FEEL) * s_, [.034, .026, .022, .018, .010], sides=12, res=8), 'E', 2)
    m.add(fl, bones=[f'feel{i + 1}{q}' for i in range(4)], power=6)
    put('feel1' + q, lat([(.050, -.05), (.056, .0), (.056, .05), (.040, .07)], 20, 'A'), at(tuple(np.array(FEEL[0]) * s_), (np.array(FEEL[1]) - FEEL[0]) * s_))

# legs: an arched thigh and a long curved shin with a pale tip
for n, (p0, p1, p2) in LEG.items():
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    d = (p2 - p0) * (1, 1, 0)
    d /= np.linalg.norm(d)
    F = Shell(f'fem_{n}.L', [(-.02, .075, -.085, .085, 0, 2.2), (.14, .105, -.125, .10, 0, 2.2), (.38, .115, -.135, .10, 0, 2.2), (.56, .085, -.095, .085, 0, 2.2)], limb(p0, p1, tuple(-d + (0, 0, .6))), True,
              core='N', shade=(1, .12, -.14), dome=(.03, .03), res=4, around=28)
    F.panel(-1.9, 1.9, .25, 2.85, 'B', h=.022, r=.05).panel(-.30, .30, .55, 2.55, 'A', h=.034, r=.03)
    put(f'tib_{n}.L', paint(ball(.105, 28, 18), 'N', 2), at(tuple(p1), (0, 0, 1)), True)
    v = p2 - p1
    L = np.linalg.norm(v)
    T = at(tuple(p1), v, tuple(d))                                    # local z = down the shin, front = outside
    bow = lambda z: -.10 * math.sin(math.pi * min(z / L, 1)) ** 1.0
    rows = lambda zz, rr: ([(0, bow(z), z) for z in zz], rr)
    def seg(z0, z1, r0, r1, key, k=.0, n_=14):
        z = np.linspace(z0, z1, n_)
        w = np.interp(z, [0, .22, .55, .85, L - .05, L], [.090, .118, .092, .062, .024, .004]) + k
        g = tube([(0, bow(q), q) for q in z], [(a, a * 1.12) for a in w], sides=24, res=2, cap='flat', up=(0, 1, 0), sharp=70)
        return paint(g, key, 1, lo=.12, hi=-.22)
    put(f'tib_{n}.L', [seg(.02, L, 0, 0, 'N', 0), seg(.05, .52, 0, 0, 'B', .016), seg(.56, .66, 0, 0, 'A', .016, 5), seg(.70, .88, 0, 0, 'B', .013, 6), seg(.92, L, 0, 0, 'A', .006, 8)], T, True)

# claw arms: two round links each
for q, sd in SIDES:
    p0, p1, p2 = map(np.array, ARM[q])
    k = 1.0 if sd > 0 else .74
    a1 = Shell('arm1' + q, [(-.02, .10 * k, -.11 * k, .11 * k, 0, 2.2), (.18, .135 * k, -.145 * k, .13 * k, 0, 2.2), (.40, .14 * k, -.15 * k, .13 * k, 0, 2.2), (.47, .11 * k, -.12 * k, .11 * k, 0, 2.2)], limb(p0, p1, (0, 0, 1)),
               core='N', shade=(1, .13, -.15), dome=(.03, .03), res=4, around=28)
    a1.panel(-1.9, 1.9, .2, 2.8, 'B', h=.024, r=.05)
    put('arm2' + q, paint(ball(.150 * k, 30, 18), 'N', 2), at(tuple(p1), (0, 0, 1)))
    a2 = Shell('arm2' + q, [(-.04, .12 * k, -.14 * k, .12 * k, 0, 2.2), (.12, .165 * k, -.175 * k, .14 * k, 0, 2.2), (.25, .13 * k, -.13 * k, .12 * k, 0, 2.2)], limb(p1, p2, (0, 0, 1)), core='N', shade=(1, .14, -.18), dome=(.05, .03), res=4, around=28)
    a2.panel(-1.9, 1.9, -.2, 1.85, 'B', h=.026, r=.05)
# the anvil: a broad palm with a short jaw, and a flat-topped head with a horn that comes down on it
CL = FWD(ARM['.L'][2]) @ np.diag([KC, KC, KC, 1])
sh_ = (1, .32, -.42)
pm = Shell('claw.L', [(-.04, .12, -.12, .13, 0, 2.3), (.10, .27, -.25, .27, 0, 2.3), (.30, .355, -.315, .345, 0, 2.4), (.50, .345, -.20, .345, 0, 2.5), (.72, .29, -.02, .315, 0, 2.5), (.95, .18, .02, .23, 0, 2.4), (1.10, .05, .05, .13, 0, 2.2)],
           CL, core='N', shade=sh_, dome=(.03, .02), res=5, around=48)
pm.panel(-2.05, 2.05, -.1, 1.90, 'B', h=.030, r=.08).panel(2.15, 5.85, (.6, .45, .6), 4.30, 'B', h=.028, r=.10)
pm.panel(2.15, 5.85, 4.42, 5.95, 'A', h=.022, r=.05)
hd = Shell('pinch.L', [(.34, .17, -.32, -.10, 0, 2.6), (.44, .285, -.40, -.05, 0, 3.0), (.62, .315, -.425, -.045, 0, 3.4), (.84, .30, -.425, -.055, 0, 3.4), (1.02, .195, -.41, -.09, 0, 2.8), (1.20, .09, -.375, -.17, 0, 2.3), (1.32, .015, -.30, -.25, 0, 2.2)],
           CL, core='N', shade=(1, -.05, -.43), dome=(.03, .01), res=5, around=48)
hd.panel(-.86, .86, .75, 3.35, 'A', h=.034, r=.05)                                                            # the flat face
hd.panel(.92, 2.9, .5, 3.35, 'B', h=.030, r=.06, sym=True).panel(-2.6, 2.6, 3.50, 5.85, 'B', h=.028, r=.05)
hd.panel(-2.6, 2.6, 3.37, 3.49, 'Y', h=.048, gap=0, r=.006)
put('pinch.L', [q for sg in (1, -1) for q in moved([lat([(.105, 0), (.105, .03), (.085, .05), (.060, .05), (.052, .038)], 30, 'Y'), lat([(.055, .03), (.040, .056), (0, .064)], 24, 'A')], at(tuple(np.array(HNG['.L']) + (.305 * KC * sg, .0, .03)), (sg, 0, .15)))])
# the slim claw: two long smooth fingers
CR = FWD(ARM['.R'][2])
pr = Shell('claw.R', [(-.03, .08, -.08, .08, 0, 2.2), (.08, .135, -.135, .13, 0, 2.2), (.24, .165, -.16, .155, 0, 2.2), (.40, .14, -.08, .15, 0, 2.2), (.56, .10, .0, .13, 0, 2.2), (.78, .065, .03, .115, 0, 2.2), (.98, .010, .035, .055, 0, 2.2)],
           CR, core='N', shade=(1, .15, -.2), dome=(.03, .005), res=5, around=36)
pr.panel(-1.95, 1.95, -.1, 2.0, 'B', h=.022, r=.06).panel(2.05, 5.95, .3, 3.9, 'B', h=.020, r=.06).panel(2.05, 5.95, 4.02, 5.8, 'A', h=.014, r=.03)
pf = Shell('pinch.R', [(.24, .08, -.15, -.03, 0, 2.2), (.36, .115, -.19, -.02, 0, 2.2), (.58, .095, -.185, -.035, 0, 2.2), (.82, .060, -.145, -.04, 0, 2.2), (1.04, .010, -.055, -.030, 0, 2.2)],
           CR, core='N', shade=(1, 0, -.2), dome=(.03, .005), res=5, around=36)
pf.panel(-2.4, 2.4, .3, 2.45, 'B', h=.020, r=.05).panel(-2.4, 2.4, 2.57, 3.85, 'A', h=.014, r=.03)
flush()
NBODY = sum(len(q) - 2 for g in m.parts for q in g.f)
# ---------------------------------------------------------------- effects, built along -Y around the origin

WHITE, HOT, SUN, AMB = '#fffdf2', '#ffe88a', '#ffc21a', '#ff9410'
FO = (AX, AY, .8)  # hidden effects wait here, inside the shell
FXB, UPRIGHT = {}, set()  # the bones of upright effects run along +Z


def fxb(name, up=False):
    B(name, FO, tuple(np.add(FO, (0, 0, .3) if up else (0, -.3, 0))), 'root')
    FXB[name] = []
    if up:
        UPRIGHT.add(name)
    return FXB[name]


def spun(rows, seg=16, star=0.0, turn=0.0):
    """Open shell of revolution along -Y. rows: (distance, radius, colour, alpha); star makes every other point stand out."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False) + turn
    k = 1 + star * np.where(np.arange(seg) % 2, 1, -1)
    v = [(r * kk * math.cos(t), -y, r * kk * math.sin(t)) for y, r, _, _ in rows for t, kk in zip(a, k)]
    c = [(*rgb(col), al) for _, _, col, al in rows for _ in a]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(rows) - 1) for j in range(seg)]
    return Geo(v, f, c, 'fx', 180)


def needle(p, d, w, c0, c1, a0=1.0, a1=.0, at_=.3):
    """Two crossed slim diamonds from p along the vector d."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    n = np.cross(d, (.3, .2, .9))
    n = n / np.linalg.norm(n) * w / 2
    b = np.cross(d, n)
    b = b / np.linalg.norm(b) * w / 2
    v, c = [], []
    for q in (n, b):
        v += [p, p + d * at_ + q, p + d, p + d * at_ - q]
        c += [(*rgb(c0), a0 * .6), (*rgb(c0), a0), (*rgb(c1), a1), (*rgb(c0), a0)]
    return Geo(v, [(0, 1, 2, 3), (4, 5, 6, 7)], c, 'fx', 180)


def puff(p, r, top='#fff4e2', low='#b7a2cc', al=.95, seg=8, rings=5, half=False):
    if half:  # the part above the ground
        g = lat([(r * math.cos(a), r * math.sin(a)) for a in np.radians([-14, 14, 40, 66])] + [(0, r)], seg).move(*p)
    else:
        g = ball(r, seg, rings).move(*p)
    g.grad(low, top, 'z', a0=al, a1=al)
    g.mat, g.surf = 'fx', None
    return g


def star(n, seed, r0, r1, w, c0, c1, lift=0.0, front=None):
    """Needles in even directions; front = narrowest angle to -Y kept free of them."""
    rs, o = np.random.RandomState(seed), []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + seed
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a) + lift])
        L = r1 * (.65 + .35 * rs.rand() + (.25 if i % 3 == 0 else 0))
        o.append(needle(d * r0, d * L, w * (.8 + .4 * rs.rand()), c0, c1, .95, .0))
    return o


def hoop(r, w, col, a=.95, seg=28, y=0.0, n=0):
    """Flat ring around the axis, bright in the middle of its width."""
    return spun([(y, r - w / 2, col, 0), (y, r, col, a), (y, r + w / 2, col, 0)], n or seg, turn=math.pi / 6 if n == 6 else 0)


BL = 5.05  # beam length in the model
def fan(ys, ws, rows, turn=0):
    """Flat light along -Y. ys: distances, ws: half-width there, rows: (part of the half-width, colour, alpha)."""
    k = len(rows)
    v = [(x * w, -y, 0) for y, w in zip(ys, ws) for x, _, _ in rows]
    return Geo(v, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(ys) - 1) for j in range(k - 1)],
               [(*rgb(c), a) for _ in ys for _, c, a in rows], 'fx', 180).rot(0, turn, 0)


BL = 7.0
edge = [(-1.0, AMB, 0), (-.94, SUN, .95), (-.62, SUN, .95), (-.50, HOT, 1), (.50, HOT, 1), (.62, SUN, .95), (.94, SUN, .95), (1.0, AMB, 0)]
e = fxb('fx_beam')  # the great beam: a solid white bar inside flat yellow light
ys = np.array([0, .3, 2, 4, 6, BL])
for turn in (0, 90):
    e.append(fan(ys, .13 + .165 * ys / BL, edge, turn))
e.append(spun([(0, .05, WHITE, 1), (.3, .062, WHITE, 1), (BL - .1, .135, WHITE, 1), (BL, .06, WHITE, 1)], 20))
e = fxb('fx_ray')  # a pair of lamp rays, one to each side, for the turning lamp
for sg in (0, 180):
    for turn in (0, 90):
        g = fan(np.array([.10, .5, 1.0, 1.5, 1.8, 2.0]), np.array([.07, .115, .165, .215, .245, .20]), edge, turn)
        d = -g.v[:, 1]
        g.col[:, 3] *= np.interp(d, [0, 1.0, 1.8, 2.0], [1, .92, .55, 0])
        e.append(g.rot(0, 0, sg))
e = fxb('fx_glint')  # star on the lens
e += star(12, 4, .03, .42, .08, WHITE, SUN) + [ball(.10, 14, 8).paint(WHITE, 1)]
e = fxb('fx_hit')
e += star(26, 7, .10, 1.05, .17, HOT, SUN) + [ball(.34, 22, 13).paint(WHITE, 1)]
for i in range(2):
    e = fxb(f'fx_hitring{i + 1}')
    e.append(spun([(0, .80, SUN, 0), (0, .86, SUN, .95), (0, .93, WHITE, 1), (0, 1.0, AMB, .95), (0, 1.03, AMB, 0)], 48))
e = fxb('fx_spray')  # drops thrown up where the beam lands
for i in range(14):
    a = i * 2.39996
    z = .25 + .75 * ((i * .618) % 1)
    q = math.sqrt(1 - z * z)
    d = np.array([q * math.cos(a), q * math.sin(a), z])
    g = lat([(0, 0), (.030, .02), (.042, .055), (.030, .10), (0, .18)], 12, 'W', 2)
    g.col[:, 3] = 1
    e.append(g.grad('#6fc6f5', '#f2fcff', 'z', a0=1, a1=1).scale(1.2).aim(d * (.75 + .30 * ((i * .37) % 1)), d))
for n in ('a.L', 'a.R', 'b.L', 'b.R', 'claw'):  # sand round a foot, and round the claw when it comes down
    e = fxb('fx_dust_' + n, True)
    for i in range(9):
        a = i * math.pi * 2 / 9 + .3
        q = .20 + .03 * (i % 3)
        e.append(puff((q * math.cos(a), q * math.sin(a), 0), .13 + .02 * (i % 2), '#dcc49c', '#a3825e', 1, 14, half=True).scale(1, 1, .62))
e = fxb('fx_fog', True)  # a bank of sea fog: overlapping round clouds in a ring
def cloud(n, R, size, z, seed):
    """n round clouds in a ring, each overlapping the next by more than half."""
    for i in range(n):
        a = 2 * math.pi * (i + seed) / n
        k = 1 + .16 * math.sin(i * 2.4 + seed * 9)
        g = ball((size * 1.25 * k, size * k, size * .92 * k), 16, 10).rot(0, 0, math.degrees(a) + 90).move(R * math.cos(a), R * math.sin(a), z + .05 * math.sin(i * 1.7))
        e.append(g.grad('#4a68b8', '#c9dbf6', 'z', lo=z - size * .75, hi=z + size * 1.0, a0=1, a1=1))


cloud(20, 1.66, .36, .20, 0)
e = fxb('fx_fog2', True)
cloud(26, 1.95, .24, .10, .5)
e = fxb('fx_ripple')
e.append(spun([(0, .84, SUN, 0), (0, .90, SUN, .95), (0, .96, WHITE, 1), (0, 1.0, SUN, .9), (0, 1.02, SUN, 0)], 48))
e = fxb('fx_flash')
e += star(16, 5, .02, .75, .13, WHITE, SUN) + [ball(.13, 14, 8).paint(WHITE, 1)]
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(merged(gs).move(*FO), name)

# ---------------------------------------------------------------- motion

KEYS = [n + q for n in LEGS for q, _ in SIDES]
sgn = lambda k: 1 if k.endswith('.L') else -1


def ready():
    """Every channel of the body, in the ready stance."""
    foot = {k: [LEG[k[0]][2][0] * sgn(k), LEG[k[0]][2][1], 0] for k in KEYS}
    foot['a.R'][1] -= .10
    foot['b.L'][1] += .10
    return dict(shell=[0, .02, .10, -3, 0, 3], tower=[0, 0, 0], lamp=20.0, body=[0, 0, .03, -3, 0, 5], eye=[0, 0], stalk=[4, 0], lid=0.0, jaw=0.0, feel=[0, 0, 0],
                foot=foot, wrist={'.L': [.78, -1.10, .80], '.R': [-.72, -1.18, .92]}, claw={'.L': (rot3(6, 0, -8), None, 0.0), '.R': (rot3(4, -10, 14), None, 0.0)},
                pinch={'.L': 7.0, '.R': 6.0}, fx=[])


def apply(P, s):
    P.fk('shell', *s['shell'][3:], loc=s['shell'][:3])
    P.fk('tower', *s['tower'])
    P.fk('lamp', 0, 0, s['lamp'])
    P.fk('body', *s['body'][3:], loc=s['body'][:3])
    BR = P.d('body').to_3x3()
    for q, sd in SIDES:
        P.fk('eye1' + q, s['stalk'][0], s['stalk'][1] * sd, 0)
        P.fk('eye2' + q, s['eye'][1], 0, s['eye'][0])
        P.fk('lid' + q, s['lid'], 0, 0)
        P.fk('jaw' + q, -s['jaw'] * (1 if sd > 0 else .6), 0, 0)
        for i in range(4):
            a = s['feel']
            P.fk(f'feel{i + 1}{q}', a[0] * (.5 + .3 * i), a[1] * sd * (.5 + .3 * i), a[2] * (.5 + .3 * i))
        W = P.d('body') @ V(*s['wrist'][q])
        P.limb2('arm1' + q, 'arm2' + q, ARM[q][2], W, BR @ V(1.0 * sd, .15, .75))
        R0, R1, t = s['claw'][q]
        R = R0.to_quaternion()
        if R1 is not None:
            R = R.slerp(R1.to_quaternion(), t)
        P.world('claw' + q, W, BR @ R.to_matrix())
        P.fk('pinch' + q, -s['pinch'][q])
    for k in KEYS:
        x, y, z = s['foot'][k]
        o = V(x, y, 0) - P.pt('body', m.bones['fem_' + k][0])
        o.z = 0
        P.limb2('fem_' + k, 'tib_' + k, m.bones['tib_' + k][1], V(x, y, z), o.normalized() + V(0, 0, 1.6))
    for e in s['fx']:
        b, pos, R, sc = e(P) if callable(e) else e
        P.world(b, V(*pos), R)
        P.scale[b] = sc if np.isscalar(sc) or b not in UPRIGHT else (sc[0], sc[2], sc[1])  # sc is width, depth, height


def add(s, k, *d):
    s[k] = [a + b for a, b in zip(s[k], d)]


def step(s, k, f, t0, t1, to, h=.2):
    """Lift a foot and put it down (x, y) further on."""
    t = ramp(f, t0, t1)
    s['foot'][k][0] += to[0] * t
    s['foot'][k][1] += to[1] * t
    s['foot'][k][2] += h * math.sin(math.pi * float(np.clip((f - t0) / (t1 - t0), 0, 1)))


def dust(s, n, p, f, t0, t1, size=1.0):
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        r = size * (.45 + .85 * (1 - (1 - t) ** 2)) * (1 - .85 * float(smoothstep(t, .7, 1)))
        s['fx'].append(('fx_dust_' + n, (p[0], p[1], .01), rot3(0, 0, 40 * len(n)), (r, r, max(size * .85 * (1 - float(smoothstep(t, .6, 1))) * min(1, t * 4), .02))))


def idle(s, f, L):
    w = lambda n=1, p=0.0: math.sin(2 * math.pi * (n * f / L + p)) - math.sin(2 * math.pi * p)
    s['lamp'] += 360 * f / L
    add(s, 'body', .012 * w(1, .1), .010 * w(2, .2), .026 * w(2), 1.2 * w(2, .3), 1.0 * w(), 1.4 * w(1, .1))
    add(s, 'shell', .010 * w(1, .05), 0, .022 * w(2, -.05), 1.0 * w(2, .2), 1.3 * w(1, -.05), .6 * w(1, .1))
    s['tower'] = [.7 * w(2, .1), .9 * w(1, -.12), 0]
    look = lambda g: pchip(g, {0: 0, 8: 0, 18: 22, 34: 22, 48: -26, 64: -26, 78: 0, 90: 0})
    s['eye'] = [look(f), pchip(f, {0: 0, 18: -6, 34: -6, 48: 5, 64: 5, 78: 0, 90: 0})]
    s['stalk'] = [4 + 3 * w(2, .2), 4 * w(1, .2)]
    s['lid'] = 34 * (spike(f, 38, 40, 43) + spike(f, 82, 84, 87))
    s['jaw'] = 9 * w(4)
    s['feel'] = [7 * w(2, .15), 6 * w(1, .3), 8 * w(1, .1)]
    s['wrist']['.L'] = [.78 + .02 * w(1, .2), -1.10 + .02 * w(2, .1), .80 + .03 * w(2, -.1)]
    s['pinch']['.L'] = 7 + 17 * pchip(f, {0: 0, 48: 0, 60: 1, 64: 1, 67: -.35, 71: 0, 90: 0})
    snap = pchip(f, {0: 0, 12: 0, 18: 1, 21: -.3, 25: .9, 28: -.3, 32: 0, 90: 0})
    s['pinch']['.R'] = 6 + 18 * snap
    up = pchip(f, {0: 0, 10: 0, 18: 1, 30: 1, 42: 0, 90: 0})
    s['wrist']['.R'] = [-.72 - .02 * up, -1.18 - .04 * up, .92 + .10 * up]
    s['claw']['.R'] = (rot3(4 - 12 * up, -10, 14 + 5 * up), None, 0)
    s['foot']['a.R'][2] += .12 * pchip(f, {0: 0, 66: 0, 71: 1, 74: .7, 78: 1, 83: 0, 90: 0})


HIT = 38
SPREAD = {'a.L': (2, 7, (.16, -.16)), 'a.R': (4, 9, (-.16, -.14)), 'b.L': (6, 11, (.16, .14)), 'b.R': (8, 13, (-.14, .22))}


def attack(s, f, L):
    k = pchip(f, {0: 0, 14: 1, 54: 1, 70: 0, L: 0})
    rear = pchip(f, {0: 0, 14: 0, 29: 1, 32: 1, HIT: -1, 50: -.9, 66: 0, L: 0})   # leans back, then into the beam
    kick = spike(f, HIT - 1, HIT + 1, HIT + 12)
    slam = jolt(f, 13, 3.5, 6)
    hum = pchip(f, {0: 0, 16: 0, 31: 1, 50: 1, 58: 0, L: 0}) * math.sin(f * 2.6)
    for q, (t0, t1, to) in SPREAD.items():
        step(s, q, f, t0, t1, to, .26)
        s['foot'][q][2] -= .07 * ramp(f, t1 - 1, t1 + 1) * (1 - ramp(f, 53, 56))    # the tips dig in
        dust(s, q, s['foot'][q], f, t1 - .5, t1 + 10, .75)
        t2 = {'a.L': 55, 'b.R': 55, 'a.R': 62, 'b.L': 62}[q]
        step(s, q, f, t2, t2 + 8, (-to[0], -to[1]), .16)
    s['body'] = [0, .05 * k + .07 * max(rear, 0) - .14 * max(-rear, 0) + .06 * kick, .03 - .15 * k - .02 * slam + .004 * hum, -3 - 3 * max(rear, 0) + 6 * max(-rear, 0), 0, 5 - 5 * k]
    s['shell'] = [.004 * hum, .02 + .04 * k + .10 * max(rear, 0) - .05 * max(-rear, 0) + .09 * kick, .10 - .15 * k - .02 * slam, -3 - 6 * max(rear, 0) + 5 * max(-rear, 0) - 3 * kick, 0, 3 - 3 * k]
    s['tower'] = [-3 * max(rear, 0) + 4 * max(-rear, 0) - 3 * kick + .5 * hum, 0, 0]
    # the lamp gathers speed and stops dead with the lens on the target
    turns = pchip(f, {0: 0, 6: 0, 14: 90, 20: 300, 26: 700, 30: 1040, 32: 1220, HIT - 1: 1420, 50: 1420, 74: 1420, L: 1420})
    sweep = 62 * (1 - ramp(f, 32, HIT)) if f >= 32 else None
    s['lamp'] = 20 + turns
    if f >= 31:
        s['lamp'] = -(sweep or 0) if f < 52 else 20 * ramp(f, 54, 70)
    s['eye'] = [0, -4 * k + 6 * kick]
    s['stalk'] = [4 + 10 * k - 12 * max(rear, 0) + 14 * kick, 3 * k]
    s['lid'] = 10 * k
    s['jaw'] = 16 * k
    s['feel'] = [-14 * max(rear, 0) + 20 * max(-rear, 0) - 26 * kick, 10 * k, 0]
    # the anvil comes down as an anchor, the slim claw points the way
    up = pchip(f, {0: 0, 7: 1, 10: .9, 13: 0, L: 0})
    c = pchip(f, {0: 0, 7: .5, 13: 1, 52: 1, 66: 0, L: 0})
    s['wrist']['.L'] = [.78 + .06 * c, -1.10 - .02 * c + .03 * kick, .80 + .30 * up - .20 * c]
    s['claw']['.L'] = (rot3(6 - 30 * up + 0 * c, 0, -8 + 14 * c), None, 0)
    s['pinch']['.L'] = 7 + 26 * up - 6 * c * (1 - up)
    if f >= 12:
        dust(s, 'claw', (.86, -1.75), f, 12.5, 26, 1.9)
    p = pchip(f, {0: 0, 20: 0, 30: -.4, HIT - 1: 1, 50: 1, 66: 0, L: 0})
    s['wrist']['.R'] = [-.72 + .04 * p, -1.18 - .06 * p, .92 + .14 * abs(p)]
    s['claw']['.R'] = (rot3(4 - 6 * p, -10, 14 - 14 * p + 40 * min(0, p)), None, 0)
    s['pinch']['.R'] = 6 + 20 * max(p, 0)
    fx = s['fx'].append
    LP = lambda P: P.d('lamp') @ V(*LAMP)
    if 12 < f < 33:  # rays go round with the lamp
        z = pchip(f, {12: .05, 17: .65, 24: 1.1, 30: 1.45, 33: .5})
        fx(lambda P: ('fx_ray', LP(P), rot3(0, 0, s['lamp']), (.75 + .3 * z, z, .75 + .3 * z)))
    if 14 < f < 54:
        z = pchip(f, {14: .1, 30: .9, HIT: 1.5, HIT + 2: 1.2, 50: .9, 54: .05}) * (1.08 if f % 2 else .94)
        fx(lambda P: ('fx_glint', LP(P), rot3(0, 13 * f, 20 * f), (z, z, z)))
    END = V(-.02, -6.6, 1.15)
    if 32 <= f < 54:
        a = -(sweep or 0) if f < HIT else 0
        w = pchip(f, {32: .35, 34: .8, HIT: 1.25, HIT + 2: 1.05, 48: 1.0, 51: .45, 54: .04}) * (1.05 if f % 2 else .97)

        def beam(P):
            p = LP(P)
            to = rot3(0, 0, a) @ (END - p)
            return ('fx_beam', p, V(0, -1, 0).rotation_difference(to).to_matrix(), (w, to.length / BL * (1.0 if f > 33 else .7), w))
        fx(beam)
    if HIT <= f < 56:
        z = pchip(f, {HIT: .8, HIT + 1: 1.5, HIT + 4: 1.15, 49: .95, 56: .04}) * (1.05 if f % 2 else .96)
        fx(('fx_hit', END, rot3(0, 9 * f, 0), (z, z, z)))
        for i in range(2):
            t = (f - HIT - 6 * i) / 11
            if 0 <= t < 1:
                q = (.3 + 1.2 * (1 - (1 - t) ** 2)) * (1 - .95 * float(smoothstep(t, .75, 1)))
                fx((f'fx_hitring{i + 1}', END + V(0, .15, 0), rot3(-35, 0, 0), (q, 1, q)))
        t = (f - HIT) / 16
        if t < 1:
            q = (.35 + 1.25 * (1 - (1 - t) ** 2)) * (1 - .95 * float(smoothstep(t, .7, 1)))
            fx(('fx_spray', END + V(0, 0, -.35 - .5 * t * t), rot3(0, 0, 0), (q, q, q)))


BLOW = 34
TUCK = {'a.L': (.92, -.62), 'b.L': (1.18, -.10), 'a.R': (-.86, -.60), 'b.R': (-1.24, -.02)}


def defend(s, f, L):
    k = pchip(f, {0: 0, 3: -.10, 12: 1, 53: 1, 65: 0, L: 0})
    kk = max(k, 0)
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 12)
    j = jolt(f, BLOW, 4.5, 5)
    drop = jolt(f, 12, 3, 5) * .5
    push = .10 * pchip(f, {0: 0, BLOW: 0, BLOW + 5: 1, 54: 1, 65: 0, L: 0})
    for i, q in enumerate(('b.L', 'b.R', 'a.L', 'a.R')):
        to = (TUCK[q][0] - s['foot'][q][0], TUCK[q][1] - s['foot'][q][1])
        step(s, q, f, 2 + 1.5 * i, 8 + 1.5 * i, to, .18)
        step(s, q, f, 53 + 1.4 * i, 60 + 1.4 * i, (-to[0], -to[1]), .16)
        s['foot'][q][1] += push
    s['shell'] = [0, .02 - .05 * kk + push + .05 * hit, .10 - .16 * k + .02 * drop, -3 + 1 * kk - 5 * hit + 2 * j, 1.5 * j, 3 - 3 * kk]
    s['tower'] = [-3 * hit + 3 * j + 2 * drop, 2 * j, 0]
    s['body'] = [.05 * kk, .36 * k + push + .05 * hit, .03 - .20 * k - .01 * drop, -3 - 2 * kk - 2 * hit, 0, 5 - 5 * kk]
    s['eye'] = [0, 8 * kk]
    s['stalk'] = [4 - 30 * kk, -8 * kk]
    s['lid'] = 26 * kk + 14 * hit
    s['feel'] = [-34 * kk + 10 * hit, 22 * kk, 0]
    e = float(smoothstep(k, .1, 1))
    s['wrist']['.L'] = [.78 - .16 * e, -1.10 - .10 * e + .05 * hit, .80 + .02 * e]
    s['claw']['.L'] = (rot3(6, 0, -8), rot3(74 - 6 * hit) @ rot3(0, 0, -90), e)      # the flat face looks forward: a door
    s['pinch']['.L'] = 7 - 7 * e
    s['wrist']['.R'] = [-.72 + .26 * e, -1.18 + .28 * e, .92 - .46 * e]
    s['claw']['.R'] = (rot3(4, -10, 14), rot3(0, 0, 58), e)
    s['pinch']['.R'] = 6 - 5 * e
    s['lamp'] = 20 + pchip(f, {0: 0, 8: 0, 16: 120, 48: 900, 58: 1060, L: 1060})
    for q in KEYS:
        dust(s, q, s['foot'][q], f, 12, 24, .7)
    fx = s['fx'].append
    LP = lambda P: P.d('lamp') @ V(*LAMP)
    C = V(-.05, -.12 + push, 0)
    if 10 < f < 58:
        z = pchip(f, {10: .35, 18: 1.04, 22: 1, 49: 1, 58: .40})
        h = pchip(f, {10: .03, 18: 1.1, 22: 1, 49: 1, 58: .03}) * (1 + .12 * hit)
        fx(('fx_fog', C, rot3(0, 0, 1.6 * f), (z, z, h)))
        fx(('fx_fog2', C, rot3(0, 0, -2.2 * f), (z * (1 + .05 * hit), z * (1 + .05 * hit), h)))
    if 13 < f < 55:
        z = pchip(f, {13: .05, 18: 1.05, 21: 1, 50: 1, 55: .05}) * (1 + .15 * hit)
        fx(lambda P: ('fx_ray', LP(P), rot3(0, 0, s['lamp']), (z, z, z)))
        g = z * (.9 + .5 * hit) * (1.05 if f % 2 else .95)
        fx(lambda P: ('fx_glint', LP(P), rot3(0, 13 * f, 20 * f), (g, g, g)))
    c = V(.05, -1.62 + push, 1.0)
    if BLOW - 1 <= f < BLOW + 9:
        z = pchip(f, {BLOW - 1: .4, BLOW: 1.5, BLOW + 2: 1.25, BLOW + 9: .04})
        fx(('fx_flash', c, rot3(0, 31 * f, 0), (z, z, z)))
    if BLOW <= f < BLOW + 10:
        t = (f - BLOW) / 10
        z = (.25 + 1.1 * t ** .7) * (1 - .95 * float(smoothstep(t, .72, 1)))
        fx(('fx_ripple', c + V(0, -.05, .05), rot3(-40), (z, 1, z)))


def summon(s, f, L):
    """The door opens: the anvil claw swings aside and comes down, the crab climbs out under its tower, the lamp wakes."""
    k = pchip(f, {0: 1, 13: 1, 18: 1.05, 36: -.16, 44: .04, 50: 0, L: 0})
    kk = pchip(f, {0: 1, 13: 1, 36: 0, L: 0})
    proud = pchip(f, {0: 0, 34: 0, 42: 1, 48: 1, 60: 0, L: 0})
    for i, q in enumerate(('a.L', 'a.R', 'b.L', 'b.R')):
        t0 = 14 + 3 * i
        home = list(s['foot'][q][:2])
        s['foot'][q][:2] = TUCK[q]
        step(s, q, f, t0, t0 + 8, (home[0] - TUCK[q][0], home[1] - TUCK[q][1]), .30)
        dust(s, q, s['foot'][q], f, t0 + 7, t0 + 17, .8)
    s['shell'] = [0, .02 - .05 * kk + .05 * proud, .10 - .16 * k, -3 + 1 * kk - 6 * proud, 0, 3 - 3 * kk]
    s['tower'] = [3 * jolt(f, 36, 6, 9) * (1 - ramp(f, 50, L)), 0, 0]
    s['body'] = [.05 * kk, .36 * kk - .05 * proud, .03 - .20 * k + .04 * proud, -3 - 2 * kk - 8 * proud, 0, 5 - 5 * kk]
    s['lid'] = pchip(f, {0: 52, 22: 52, 27: 6, 40: 14, 52: 0, L: 0})
    s['eye'] = [pchip(f, {0: 0, 26: 0, 32: -18, 40: 14, 50: 0, L: 0}), 8 * kk]
    s['stalk'] = [4 - 30 * kk + 8 * proud, -8 * kk]
    s['jaw'] = 18 * proud
    s['feel'] = [-34 * kk + pchip(f, {0: 0, 32: 0, 39: 16, 46: -10, 54: 0, L: 0}), 22 * kk, 0]
    e = pchip(f, {0: 1, 12: 1, 27: 0, L: 0})
    up = pchip(f, {0: 0, 12: 0, 25: 1, 28: .95, 33: 0, L: 0})
    s['wrist']['.L'] = [.78 - .16 * e, -1.10 - .10 * e, .80 + .02 * e + .34 * up]
    s['claw']['.L'] = (rot3(6 - 34 * up, 0, -8), rot3(74) @ rot3(0, 0, -90), e)
    s['pinch']['.L'] = 7 - 7 * e + 28 * up
    if f > 32:
        dust(s, 'claw', (.86, -1.75), f, 32.5, 46, 1.9)
    e2 = pchip(f, {0: 1, 16: 1, 30: 0, L: 0})
    s['wrist']['.R'] = [-.72 + .26 * e2, -1.18 + .28 * e2, .92 - .46 * e2 + .16 * proud]
    s['claw']['.R'] = (rot3(4 - 16 * proud, -10, 14), rot3(0, 0, 58), e2)
    s['pinch']['.R'] = 6 - 5 * e2 + 20 * proud
    s['lamp'] = 20 + pchip(f, {0: 0, 24: 0, 34: 150, 50: 640, 58: 720, L: 720})
    fx = s['fx'].append
    LP = lambda P: P.d('lamp') @ V(*LAMP)
    if 27 < f < 59:
        z = pchip(f, {27: .05, 36: 1.0, 41: 1.35, 50: 1.2, 59: .04})
        fx(lambda P: ('fx_ray', LP(P), rot3(0, 0, s['lamp']), (.75 + .3 * z, z, .75 + .3 * z)))
        g = min(1.3, z) * (1.06 if f % 2 else .95)
        fx(lambda P: ('fx_glint', LP(P), rot3(0, 13 * f, 20 * f), (g, g, g)))
    if f < 30:  # sea fog lies round the shell and draws away
        z = pchip(f, {0: .80, 12: .84, 30: 1.15})
        h = pchip(f, {0: .85, 14: .85, 30: .03})
        fx(('fx_fog', V(-.05, -.12, 0), rot3(0, 0, 2 * f), (z, z, h)))


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 90, {}, loop=True)
m.clip('attack', 76, {}, hit=HIT)
m.clip('defend', 68, {}, guard=(14, 51))
m.clip('summon', 63, {})

if __name__ == '__main__':
    print('body triangles', NBODY, 'effects', {n: sum(len(q) - 2 for g in gs for q in g.f) for n, gs in FXB.items()})
    n = {}
    for g in m.parts:
        k = g.w[1][0].split('.')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('by bone', sorted(n.items(), key=lambda kv: -kv[1])[:24])
    m.finish(ao=.16 if '--draft' not in sys.argv else 0, card=dict(clip='attack', frame=42, yaw=30, pitch=10, zoom=1.24, shift=(-.02, -.045)))

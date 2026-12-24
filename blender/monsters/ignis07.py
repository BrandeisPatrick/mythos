"""Ignis-07, Siege Frame: a reverse-jointed artillery mech in white and light grey over a graphite frame.

Nothing here is soft: every shell, ram, lid, barrel and finger rides on one bone. The armour is made of `Shell`s: smooth
forms through rounded cross-sections, skinned with a few large curved panels, so the panel lines are real, even gaps.
`Mech` writes the clips itself, one key a frame: legs, arms, shield boom and rams are solved from targets.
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

PLASMA, TEAL = 'glow:#ff8a1e', 'glow:#2ff0dc'

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even paint, no pattern at all

# dark, middle, light, material, surface
PAL = {
    'W': ('#cfd2d7', '#f2f4f7', '#ffffff', 'bone', ('gloss', 1, .5)),   # white armour
    'O': ('#6f747d', '#959ba4', '#bfc4cb', 'bone', ('gloss', 1, .5)),   # light grey second colour: the Tech deck has no hue
    'G': ('#1b1d22', '#363940', '#666a73', 'metal', ('gloss', 1, .5)),  # graphite frame
    'D': ('#0f1013', '#1b1d21', '#2c2f35', 'bone', ('gloss', 1, .5)),   # panel gaps and lettering
    'S': ('#888c95', '#d8dbe1', '#ffffff', 'metal', ('gloss', 1, .5)),  # polished rod
    'R': ('#17181b', '#2d2f34', '#4c4f56', 'skin', ('gloss', 1, .5)),   # rubber
    'P': ('#ff6a0a', '#ffa22e', '#ffeaa6', PLASMA, None),
    'T': ('#1cc8c0', '#40f6e2', '#dcfffa', TEAL, None),
}
V = lambda *a: Vector(a)


def paint(g, key, axis=2, k=1.0, lo=None, hi=None):
    """Smooth dark-to-light gradient of a palette colour along an axis."""
    d, c, l, mat, surf = PAL[key]
    p = g.v[:, axis]
    lo, hi = p.min() if lo is None else lo, p.max() if hi is None else hi
    t = np.clip((p - lo) / max(hi - lo, 1e-6), 0, 1) if hi - lo > 1e-5 else np.full(len(p), .6)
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


def ngon(r, n=6, x=0.0, z=0.0, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + math.radians(a0)
    return np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1)


# ---------------------------------------------------------------- solids

def eased(p):
    """Extra points near the ends of long edges, so that round corners keep their shape when the picture is subdivided."""
    p, o = ccw(p), []
    L = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        o.append(a)
        if L[i] > .12:
            for near, t in ((L[i - 1], 0), (L[(i + 1) % len(p)], 1)):
                if near < L[i] / 5:
                    k = min(max(near * 1.6, .022) / L[i], .3)
                    o.append(a + (b - a) * (k if t == 0 else 1 - k))
    return np.array(o)


def pan(poly, prof, key='W', deep=.012, sharp=55, lo=None, hi=None):
    """A raised flat panel: rings [(inset, height)...] rising towards -Y from a buried foot, then a cap."""
    p = eased(poly)
    n, v = len(p), [np.column_stack([p[:, 0], np.full(len(p), deep), p[:, 1]])]
    for ins, h in prof:
        q = inset(p, ins) if ins else p
        v.append(np.column_stack([q[:, 0], np.full(n, -h), q[:, 1]]))
    k = len(v) - 1
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)]
    v.append(v[-1])  # the face has a rim of its own: joined to the narrow bevel, the rounding for the pictures would crumple it
    f.append(tuple(range((k + 1) * n, (k + 2) * n)))
    return paint(Geo(np.vstack(v), f, sharp=sharp), key, lo=lo, hi=hi)


def slab(poly, t, key='G', b=.008, sharp=55):
    """Free plate with both faces chamfered, centred on Y = 0."""
    p = eased(poly)
    n, b = len(p), min(b, t * .45)
    q = inset(p, b)
    v = [np.column_stack([r[:, 0], np.full(n, y), r[:, 1]]) for r, y in ((q, t / 2), (p, t / 2 - b), (p, b - t / 2), (q, -t / 2), (q, t / 2), (q, -t / 2))]  # each face has a rim of its own, see pan
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)]
    f += [tuple(range(5 * n - 1, 4 * n - 1, -1)), tuple(range(5 * n, 6 * n))]
    return paint(Geo(np.vstack(v), f, sharp=sharp), key)


def box(sx, sy, sz, key='G', b=.012, r=0.0):
    return slab(rect(sx, sz, r), sy, key, b)


def lat(prof, seg=24, key='G', smooth=1):
    """Revolve [(radius, z)...] about Z, listed from the bottom up the outside and in over the top. Open ends stay open."""
    p = np.asarray(spline(prof, smooth) if smooth > 1 else prof, float)
    seg = max(20, round(seg * .72)) if seg > 20 else seg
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


def cyl(r, h, seg=16, key='G', b=.008):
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


def beam2(a, b, w, t, key='G', bev=.01, face=(0, -1, 0)):
    """Bar from a to b with round ends, w wide, t deep."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return slab(rect(w, L, w * .3, z=L / 2), t, key, bev).aim(a, b - a, face)


def rod(a, b, r, key='S', seg=12):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return paint(lathe([(0, 0), (r, 0), (r, L), (0, L)], seg, sharp=55), key).aim(a, b - a, (.3, -1, .2))


def hose(pts, r, key='R', rib=.05, sides=10, res=10):
    """Thick, evenly ribbed hose with a collar at each end. Returns [hose, collar, collar]."""
    p = spline(pts, res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(6, int(d[-1] / rib) * 2)
    p = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, k]) for k in range(3)], 1)
    g = paint(tube(p, [r if i % 2 else r * .84 for i in range(n)], sides=sides, res=1, cap='none', sharp=80), key)
    g.hose = np.linspace(0, 1, n)
    return [g] + [lat([(0, -.02), (r * 1.25, -.02), (r * 1.35, -.01), (r * 1.35, .04), (r * 1.2, .05), (0, .05)], 14, 'O').aim(a, b - a, (.2, -1, .3))
                  for a, b in ((p[0], p[2]), (p[-1], p[-3]))]


FONT = {'0': '0006464000', '7': '064620', 'I': '2026', 'G': '4606004043 4323', 'N': '00064046', 'S': '460603434000', '-': '1333'}


def text(s, size=.1, w=1.0):
    """Lettering, `size` tall, centred on (0, 0): short quads [(x, z)...] that can follow a curve."""
    u, o = size / 6, []
    x0 = -(len(s) * 5.6 - 1.6) * u / 2
    for i, c in enumerate(s):
        for run in FONT[c].split():
            p = np.array([(int(run[j]), int(run[j + 1])) for j in range(0, len(run), 2)], float) * u
            for a, b in zip(p[:-1], p[1:]):
                L = np.linalg.norm(b - a)
                d = (b - a) / L
                nn, a, b = np.array([-d[1], d[0]]) * u * w / 2, a - d * u * w / 2, b + d * u * w / 2
                k = max(1, int(L / .05))
                for j in range(k):
                    q0, q1 = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
                    o.append(np.array([q0 - nn, q1 - nn, q1 + nn, q0 + nn]) + (x0 + i * 5.6 * u, -size / 2))
    return o


def flatmark(polys, h, key='D'):
    """Lettering on a flat panel at height h."""
    return [paint(Geo([(x, -h - .003, z) for x, z in ccw(q)], [(0, 1, 2, 3)]), key) for q in polys]


def lamp(w, hh, x=0, z=0, h=0.0, key='T'):
    """A light in a round-ended dark frame."""
    return [pan(rect(w + .024, hh + .024, hh * .5 + .01, x, z), [(0, h + .006), (.004, h + .010)], 'G', -h + .003),
            pan(rect(w, hh, hh * .45, x, z), [(0, h + .013)], key, -h)]


def wheel(r, t, side=1, cap='W', hub='O', x=0, y=0, z=0):
    """Joint cover facing along X: graphite rim, coloured dished cap, bright hub."""
    if r > .1:
        o = [lat([(r, 0), (r, t * .45), (r * .93, t * .68), (r * .80, t * .7)], 24, 'G'),
             lat([(r * .80, t * .6), (r * .80, t * .85), (r * .74, t), (r * .50, t * 1.04), (r * .44, t * .86), (r * .3, t * .86)], 24, cap),
             lat([(r * .36, t * .8), (r * .36, t * 1.1), (r * .28, t * 1.24), (0, t * 1.28)], 16, hub)]
    else:
        o = [lat([(r, 0), (r, t * .6), (r * .84, t), (r * .46, t), (r * .42, t * .7)], 18, cap), lat([(r * .44, t * .6), (r * .40, t * 1.1), (0, t * 1.2)], 14, hub)]
    return [g.rot(0, 90 * side, 0).move(x, y, z) for g in o]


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


def pipe(b0, b1, pts, r, mirror=False, **k):
    """Hose between two bones: it bends from one to the other."""
    g, c0, c1 = hose(pts, r, **k)
    n = len(g.v) // len(g.hose)
    g.w = ('lin', [b0, b1], np.repeat(smoothstep(g.hose), n))
    m.add(g, mirror=mirror)
    put(b0, c0, mirror=mirror)
    put(b1, c1, mirror=mirror)


class Shell:
    """A smooth closed form through rounded cross-sections, skinned with curved panels.

    rows: (z, half-width, front y, back y, middle x = 0, squareness = 2.5; 2 is an ellipse, 5 nearly a box).
    Places on it are (u, k). u runs round it: 0 front, 2 = +x side, 4 back, -2 = -x side. k counts the rows, with
    smooth curves between them; -1..0 and n-1..n are the domed ends, `dome` high.
    """

    STEP = 24  # degrees a surface may turn between two edge loops

    def __init__(s, bone, rows, T=None, mirror=False, core='D', dome=(.03, .03), res=1, around=20):
        s.bone, s.T, s.mirror = bone, np.eye(4) if T is None else T, mirror
        r = np.array([tuple(q) + (0, 2.5)[len(q) - 4:] for q in rows], float)
        s.n, s.dome, s.res = len(r) - 1, dome, 16
        s.tab = spline(r, s.res)
        rate = lambda a, b, h: h * max(0, 1 - (b[1] + b[3] - b[2]) / (a[1] + a[3] - a[2])) / abs(b[0] - a[0])
        s.t0 = [math.atan(rate(s.tab[i], s.tab[j], h)) for i, j, h in ((1, 0, dome[0]), (-2, -1, dome[1]))]  # the ends go on in the slope of the sides
        s.lo, s.hi = r[:, 0].min(), r[:, 0].max()
        if core:
            k = np.concatenate([[-.94, -.5], np.linspace(0, s.n, s.n * res + 1), s.n + np.array([.5, .94])])
            u = np.linspace(0, 8, around, endpoint=False)
            P, N = s.point(*np.meshgrid(u, k), normal=True)
            g = forge._stitch(list(P - N * .003), True, 55)
            put(bone, paint(g, core, lo=s.lo, hi=s.hi), s.T, mirror)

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
        g = paint(Geo(np.vstack(v), f, sharp=55), key, lo=s.lo - s.dome[0], hi=s.hi + s.dome[1])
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

    def vent(s, u0, u1, k0, k1, n=4, key='G', glow='P', h=.016, sym=False):
        """Glowing slot under n even bars that run round the form."""
        s.panel(u0, u1, k0, k1, glow, .002, 0, .001, 0, deep=.001, sym=sym)
        a, b_ = s._edge(k0), s._edge(k1)
        for i in range(n):
            q = [(i + .24) / n, (i + .76) / n]
            e = [lambda t, q=q_: a(t) + (b_(t) - a(t)) * q for q_ in q]
            s.panel(u0, u1, e[0], e[1], key, h, 0, .005, 0, step=s.STEP * 1.5, deep=0, sym=sym)
        return s

    def mark(s, polys, u, k, h=.022, key='D', turn=0):
        """Lettering that follows the surface, centred on (u, k), `turn` degrees round."""
        c, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        U = u + np.sign(t_ := np.linspace(-1, 1, 401)) * np.abs(t_) ** 1.6 * 1.7
        P = s.point(U, k)
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        q -= q[200]
        sk = float(s.speed(u, k, 'k'))
        for p in polys:
            p = ccw(p)
            p = np.stack([p[:, 0] * c - p[:, 1] * sn, p[:, 0] * sn + p[:, 1] * c], 1)
            Q, N = s.point(np.interp(p[:, 0], q, U), k + p[:, 1] / sk, normal=True)
            put(s.bone, paint(Geo(Q + N * (h + .009), [(0, 1, 2, 3)]), key), s.T, s.mirror)
        return s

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


m = Mech('ignis07', 'Ignis-07, Siege Frame', deck='Tech', attribute='FIRE', type='Machine', level=7, atk=2700, defense=2500,
         accent='#ff7a1a', range='ranged', lore='Six walls fell before it learned to knock. '
         'The seventh city opened its gates at the sound of the turbine alone.')

# ---------------------------------------------------------------- skeleton (rest = a standing mech, cannon level)

HIP, KNEE, ANKLE = (.44, .02, 1.42), (.50, .46, .98), (.54, -.06, .30)
SHO, ELB, WRI = (.95, .04, 2.26), (1.10, .24, 1.76), (1.06, -.32, 1.60)
SHOR, ELBR = (-.95, .04, 2.26), (-1.10, .24, 1.76)
B = m.bone
B('root', (0, 0, 0), (0, 0, .25))
B('hips', (0, .02, 1.42), (0, .02, 1.6), 'root')
B('waist', (0, .02, 1.6), (0, .02, 1.76), 'hips')
B('chest', (0, .02, 1.76), (0, .02, 2.4), 'waist')
HEAD = (0, -.34, 2.50)
B('head', HEAD, (0, -.34, 2.76), 'chest')
B('eye', (0, -.62, 2.52), (0, -.72, 2.52), 'head')
B('chin', (0, -.44, 2.29), (0, -.8, 2.29), 'head')
B('antenna.L', (.33, -.28, 2.56), (.40, -.16, 2.9), 'head')
B('antenna.R', (-.33, -.28, 2.56), (-.40, -.16, 2.9), 'head')
TURB = (0, -.56, 2.0)
B('turbine', TURB, (0, -.76, 2.0), 'chest')
for i, z in enumerate((-.13, 0, .13)):
    B(f'vent{i + 1}', (0, -.70, 2.0 + z), (0, -.80, 2.0 + z), 'chest')
B('flap.L', (.52, .22, 2.505), (.52, 0, 2.52), 'chest')
# legs
SIDES = (('.L', 1), ('.R', -1))
B('leg1.L', HIP, KNEE, 'hips')
B('leg2.L', KNEE, ANKLE, 'leg1.L')
B('foot.L', ANKLE, (.54, -.2, .3), 'leg2.L')
FX, FY = ANKLE[0], ANKLE[1]
TOES = {'toe1.L': ((FX + .10, FY - .17, .12), (.42, -.9)), 'toe2.L': ((FX - .10, FY - .17, .12), (-.3, -.95)),
        'toe3.L': ((FX, FY + .17, .12), (.05, 1))}
for n, (p, d) in TOES.items():
    B(n, p, (p[0] + d[0] * .3, p[1] + d[1] * .3, .05), 'foot.L')
T1, T2 = limb(KNEE, HIP), limb(ANKLE, KNEE)
L1, L2 = [float(np.linalg.norm(np.subtract(a, b))) for a, b in ((HIP, KNEE), (KNEE, ANKLE))]
W1, W2 = (lambda *p: tuple((T1 @ (*p, 1))[:3])), (lambda *p: tuple((T2 @ (*p, 1))[:3]))
B('ramA1.L', W1(0, .16, L1 - .06), W1(0, .16, L1 - .2), 'leg1.L')      # thigh ram: hip end of the thigh to the knee lever
B('ramA2.L', W2(0, .10, L2 + .17), W2(0, .10, L2 + .3), 'leg2.L')
B('ramB1.L', W2(0, .15, .42), W2(0, .15, .3), 'leg2.L')               # calf ram: shin to heel
B('ramB2.L', (FX, FY + .2, .23), (FX, FY + .2, .35), 'foot.L')
B('stab.L', (FX + .25, FY + .05, .42), (FX + .25, FY + .05, .2), 'foot.L')
B('tasset.L', (.60, .02, 1.58), (.64, .02, 1.3), 'hips')
# arms
B('shoulder.L', (.66, .04, 2.30), SHO, 'chest')
B('arm1.L', SHO, ELB, 'shoulder.L')
B('arm2.L', ELB, WRI, 'arm1.L')
B('hand.L', WRI, (WRI[0], WRI[1] - .2, WRI[2] - .05), 'arm2.L')
B('ramC1.L', (1.0, .22, 2.16), (1.02, .26, 2.0), 'arm1.L')
B('ramC2.L', (1.10, .10, 1.66), (1.10, .16, 1.8), 'arm2.L')
m.mirror_bones()
for b in ('hand.R',):
    del m.bones[b]
m.bones['shoulder.R'] = (np.array((-.66, .04, 2.30)), np.array(SHOR), 'chest')
m.bones['arm1.R'] = (np.array(SHOR), np.array(ELBR), 'shoulder.R')
m.bones['arm2.R'] = (np.array(ELBR), np.array((ELBR[0], ELBR[1] - .5, ELBR[2])), 'arm1.R')
CX, CZ = ELBR[0], ELBR[2] - .04  # axis of the cannon
B('slide', (CX, -.40, CZ), (CX, -.6, CZ), 'arm2.R')
B('barrels', (CX, -.55, CZ), (CX, -.9, CZ), 'slide')
B('drum', (CX - .33, -.02, CZ - .20), (CX - .33, -.2, CZ - .20), 'arm2.R')
B('fins1', (CX, -.32, CZ + .27), (CX, -.4, CZ + .27), 'arm2.R')
B('fins2', (CX, .04, CZ + .27), (CX, -.06, CZ + .27), 'arm2.R')
POD = (-1.08, .12, 2.60)
B('pod', POD, (-1.08, -.2, 2.60), 'shoulder.R')
PX, PZ, PY = (-.235, 0, .235), (2.77, 3.01), -.42  # missile tubes: columns, rows, mouth
for i in range(6):
    x, z = POD[0] + PX[i % 3], PZ[i // 3]
    top = i // 3 == 1
    B(f'lid{i + 1}', (x, PY - .07, z + (.115 if top else -.115)), (x, PY - .12, z + (.115 if top else -.115)), 'pod')
MS0 = [(-1.4 + .3 * (i % 3), -2.2, 3.3 + .3 * (i // 3)) for i in range(6)]  # modelled out in the open, kept in the tubes
for i, p in enumerate(MS0):
    B(f'missile{i + 1}', p, (p[0], p[1] - .2, p[2]), 'pod')
SHELL0 = [(-2.3, .3 + .3 * i, 1.2) for i in range(3)]
for i, p in enumerate(SHELL0):
    B(f'shell{i + 1}', p, (p[0], p[1] - .1, p[2]), 'arm2.R')

# left hand: forward is -Y and down, palm down, thumb inwards
TH = at(WRI, (0, -1, -.12), (0, 0, 1))
WH = lambda *p: tuple((TH @ (*p, 1))[:3])
FING = {}
for i, x in enumerate((.115, .04, -.035, -.11)):
    L = (.125, .10, .085) if i in (1, 2) else (.11, .088, .078)
    z, par = .235 - (.012 if i in (0, 3) else 0), 'hand.L'
    for k in range(3):
        n = f'f{i + 1}{"abc"[k]}'
        B(n, WH(x, 0, z), WH(x, 0, z + L[k]), par)
        FING[n] = (x, z, L[k], k)
        z, par = z + L[k], n
B('thumb1', WH(.13, .02, .07), WH(.2, .03, .15), 'hand.L')
B('thumb2', WH(.2, .03, .15), WH(.235, .035, .26), 'thumb1')

# shield bank, modelled unfolded in front; a boom of two links carries it
SH = (0, -2.6, 1.35)
SW = .42  # half width of the middle plate
B('boom1', (1.02, .36, 2.52), (1.2, .86, 2.9), 'shoulder.L')
B('boom2', (1.20, .86, 2.90), (1.38, .30, 2.5), 'boom1')
B('shield', SH, (SH[0], SH[1], SH[2] + .3), 'boom2')
for q, s_ in (('L', 1), ('R', -1)):
    B(f'wing1{q}', (s_ * (SW + .02), SH[1] + .045, SH[2]), (s_ * (SW + .02), SH[1] + .045, SH[2] + .2), 'shield')
    B(f'wing2{q}', (s_ * (SW + .435), SH[1] - .06, SH[2]), (s_ * (SW + .435), SH[1] - .06, SH[2] + .2), f'wing1{q}')
B('crown', (0, SH[1] + .06, SH[2] + .3), (0, SH[1] + .06, SH[2] + .6), 'shield')
B('skirt', (0, SH[1] + .06, SH[2] - .3), (0, SH[1] + .06, SH[2] - .6), 'shield')

# backpack
NOZ = {'noz1.L': ((.27, .94, 1.98), (.12, .62, -.78), .17), 'noz2.L': ((.30, 1.02, 2.46), (.22, .95, -.1), .125)}
for n, (p, d, r) in NOZ.items():
    B(n, p, tuple(np.add(p, np.multiply(d, .2))), 'chest')
    B(forge._flip(n), (-p[0], p[1], p[2]), (-(p[0] + d[0] * .2), p[1] + d[1] * .2, p[2] + d[2] * .2), 'chest')
B('fin.L', (.33, .66, 2.68), (.7, .86, 2.94), 'chest')
B('fin.R', (-.33, .66, 2.68), (-.7, .86, 2.94), 'chest')

# ---------------------------------------------------------------- pelvis and waist

K = Shell('hips', [(1.29, .13, -.16, .18), (1.42, .23, -.24, .26), (1.54, .23, -.23, .25), (1.60, .19, -.19, .21)], core='G')
put('hips', sideways(lat([(.10, -.42), (.125, -.40), (.125, -.30), (.105, -.29), (.105, .29), (.125, .30), (.125, .40), (.10, .42)], 28, 'G'), 0, .02, 1.42))
for q in (1, -1):
    put('hips', sideways(lat([(.128, -.028), (.134, -.022), (.134, .022), (.128, .028)], 28, 'O'), q * .35, .02, 1.42))
K = Shell('hips', [(1.17, .135, -.31, -.16, 0, 3), (1.28, .175, -.375, -.15, 0, 3), (1.46, .190, -.40, -.14, 0, 3), (1.56, .150, -.35, -.14, 0, 3)])  # front guard
K.panel(.42, 2.8, -.5, 3.4, 'W', sym=True, h=.022).panel(-.42, .42, -.5, 1.5, 'G', h=.018).panel(-.42, .42, 1.5, 3.4, 'O', h=.022)
K = Shell('hips', [(1.16, .06, .20, .29), (1.30, .15, .19, .37), (1.48, .18, .18, .38), (1.57, .14, .18, .32)])  # rear keel
K.panel(2.2, 5.8, -.6, .9, 'O').panel(2.2, 3.45, .9, 3.5, 'W', sym=True).vent(3.45, 4.55, 1.05, 2.7, 4)
put('waist', lat([(.17, 1.55), (.20, 1.58), (.20, 1.62), (.165, 1.635), (.18, 1.655), (.18, 1.675), (.155, 1.69), (.20, 1.71), (.21, 1.78)], 32, 'G').move(0, .02))
put('waist', lat([(.186, 1.655), (.186, 1.675)], 32, 'P').move(0, .02))
for x, y in ((.17, -.14),):
    put('waist', [rod((q * x, s_ * y + .02, 1.56), (q * x * 1.25, s_ * y * 1.25 + .02, 1.80), .026, 'S') for q in (1, -1) for s_ in (1, -1)])
# side skirts
K = Shell('tasset.L', [(1.06, .024, -.09, .09, .775), (1.18, .034, -.185, .185, .765), (1.38, .036, -.215, .215, .715), (1.56, .028, -.13, .13, .635)], mirror=True, core='G', dome=(.02, .02))
K.panel(.35, 3.65, (.95, .75, .95), 3.4, 'W', h=.02).panel(.35, 3.65, -.6, (.95, .75, .95), 'O', h=.02).strip(.016, u=(.8, 3.2), k=(1.17, .97, 1.17), h=.024)
K.mark(text('07', .10), 2, 1.95, .02, 'D')

# ---------------------------------------------------------------- legs

Shell.STEP = 30
K = Shell('leg1.L', [(.02, .085, -.10, .09), (.18, .125, -.17, .12), (.42, .135, -.18, .12), (.58, .11, -.12, .10)], T1, True, core='G')
K.panel(-1.05, 1.05, .15, 2.65, 'W', h=.022).panel(1.05, 3.1, (.35, .1), 2.65, 'W', h=.022).panel(-2.6, -1.05, .3, 2.5, 'G', h=.012)
K.strip(.02, u=1.62, k=(.75, 2.2), h=.026)
put('leg1.L', wheel(.15, .085, 1, 'W', 'O', x=.13, z=L1) + wheel(.12, .04, -1, 'G', 'S', x=-.10, z=L1), T1, True)
RA = limb(W1(0, .16, L1 - .06), W2(0, .10, L2 + .17))
put('ramA1.L', [lat([(.048, -.03), (.056, -.01), (.056, .22), (.05, .26), (.03, .27), (0, .27)], 20, 'O'), lat([(.059, .19), (.059, .225)], 20, 'G'), sideways(cyl(.045, .15, 16, 'G'), -.075)], RA, True)
put('ramA2.L', [lat([(.028, -.02), (.028, .30), (0, .30)], 16, 'S'), sideways(cyl(.042, .15, 16, 'G'), -.075)], limb(W2(0, .10, L2 + .17), W1(0, .16, L1 - .06)), True)
put('leg1.L', [beam2((x, .04, L1 - .12), (x, .17, L1 - .05), .08, .024, 'G', face=(1, 0, 0)) for x in (-.09, .09)], T1, True)

put('leg2.L', sideways(lat([(.13, -.14), (.145, -.12), (.145, .12), (.13, .14)], 28, 'G'), 0, 0, L2), T2, True)
put('leg2.L', wheel(.15, .06, 1, 'W', 'O', x=.13, z=L2) + wheel(.15, .06, -1, 'W', 'O', x=-.13, z=L2), T2, True)
put('leg2.L', [beam2((x, .02, L2), (x, .10, L2 + .18), .11, .03, 'G', face=(1, 0, 0)) for x in (-.09, .09)], T2, True)
K = Shell('leg2.L', [(-.02, .06, -.06, .06), (.10, .15, -.17, .07), (.20, .195, -.235, .11), (.44, .185, -.245, .12), (.66, .145, -.20, .09), (.80, .11, -.14, .05)], T2, True, core='G', dome=(.02, .02))
K.panel(-1.7, 1.7, (1.0, .72, 1.0), (1.75, 1.45, 1.75), 'O', h=.024)                                                   # flared hem
K.panel(.13, 1.15, (1.42, 1.62), 4.7, 'W', h=.024, sym=True).strip(.022, u=0.0, k=(1.75, 3.5), h=.012)                   # shin with a light line
K.panel(1.15, 3.2, (1.62, 1.9), 4.4, 'W', h=.024, sym=True).panel(1.7, 3.2, (.95, 1.2), (1.75, 1.9), 'G', h=.014, sym=True)
K.mark(text('07', .11), 2, 2.75, .024, 'D')
K = Shell('leg2.L', [(.66, .09, -.25, -.10), (.80, .15, -.30, -.07), (.96, .14, -.29, -.09), (1.08, .075, -.23, -.12)], T2, True, dome=(.03, .05))  # knee cowl
K.panel(-2.9, 2.9, -.6, (.62, .42, .62), 'W', h=.02).panel(-2.9, 2.9, (.62, .42, .62), 3.75, 'O', h=.024)
K.on(0, 1.55, lamp(.075, .02, 0, 0, .022))
K = Shell('leg2.L', [(.28, .10, .09, .20), (.38, .145, .07, .26), (.60, .145, .07, .27), (.74, .09, .06, .18)], T2, True)  # calf thruster
K.panel(1.7, 6.3, (1.5, 1.2, 1.5), 3.7, 'W', h=.02).panel(1.7, 6.3, -.5, .35, 'O', h=.02).vent(2.9, 5.1, .45, 1.15, 2)
for x in (-.072, .072):
    put('leg2.L', [lat([(.045, 0), (.045, .04), (.06, .08), (.076, .15), (.068, .152), (.05, .09), (.0, .085)], 20, 'S'), lat([(.052, .09), (.05, .12), (0, .13)], 14, 'P')], T2 @ at((x, .18, .31), (0, .42, -.9)), True)
put('ramB1.L', [lat([(.040, -.03), (.046, -.01), (.046, .19), (.04, .21), (0, .215)], 16, 'G'), lat([(.049, .13), (.049, .17)], 16, 'O'), sideways(cyl(.036, .15, 14, 'S'), -.075)], limb(W2(0, .15, .42), (FX, FY + .2, .23)), True)
put('ramB2.L', lat([(.024, -.02), (.024, .22), (0, .22)], 14, 'S'), limb((FX, FY + .2, .23), W2(0, .15, .42)), True)
put('foot.L', sideways(cyl(.036, .16, 14, 'S'), FX - .08, FY + .2, .23), None, True)
# foot: a low hub with three claws
TF = at((FX, FY, 0))
put('foot.L', sideways(cyl(.085, .24, 24, 'S'), -.12, 0, .30), TF, True)
put('foot.L', wheel(.095, .035, 1, 'O', 'S', x=.11, z=.30) + wheel(.095, .035, -1, 'O', 'S', x=-.11, z=.30), TF, True)
put('foot.L', [beam2((x, .02, .12), (x, 0, .33), .15, .035, 'G', face=(1, 0, 0)) for x in (-.105, .105)], TF, True)
K = Shell('foot.L', [(.04, .165, -.19, .20), (.12, .195, -.23, .235), (.20, .155, -.18, .19), (.26, .09, -.09, .12)], TF, True, core='G', dome=(.02, .01))
K.panel(-1.6, 1.6, .85, (2.6, 2.9, 2.6), 'W', h=.022).panel(1.6, 6.4, .95, 2.3, 'W', h=.018).strip(.018, u=(-1.2, 1.2), k=1.35, h=.026)
for n, (p, d) in TOES.items():
    TT = at((p[0], p[1], 0), (*d, 0), (0, 0, 1))  # forward is +Z, up is -Y, the ground is y = 0
    back = n[3] == '3'
    big = .92 if back else 1.0
    put(n, sideways(cyl(.078, .17, 20, 'G'), -.085, -.12, 0), TT, True)
    K = Shell(n, [(.02, .070, -.18, -.03), (.13 * big, .088, -.195, -.015), (.28 * big, .070, -.135, -.008), (.38 * big, .045, -.085, -.004)], TT, True, core='G', dome=(.03, .02))
    K.panel(-1.9, 1.9, -.4, 1.75, 'W', h=.018).panel(-1.9, 1.9, 1.75, 3.3, 'O', h=.018)
    K = Shell(n, [(.36 * big, .044, -.085, -.002), (.46 * big, .030, -.058, .0), (.55 * big, .008, -.018, .004)], TT, True, core='S', dome=(.01, .01), around=12)
SP = m.bones['stab.L'][0]  # stabiliser: a spike in a sleeve beside each foot
TS = at(SP, (.10, .02, -1), (0, -1, 0))
put('foot.L', [lat([(.03, -.14), (.05, -.125), (.062, -.10), (.062, .20), (.05, .23), (.03, .235)], 24, 'G'), lat([(.066, -.05), (.070, -.04), (.070, .12), (.066, .13)], 24, 'W'), lat([(.0725, .02), (.0725, .045)], 24, 'T')], TS, True)
put('foot.L', [beam2((FX + .12, FY + .05, .16), (FX + .25, FY + .05, .32), .13, .07, 'G')], None, True)
put('stab.L', lat([(.034, .10), (.034, .28), (.046, .30), (.046, .33), (.012, .41), (0, .43)], 18, 'S'), TS, True)

# ---------------------------------------------------------------- chest and reactor

Shell.STEP = 24
K = Shell('chest', [(1.74, .27, -.25, .33), (1.88, .44, -.41, .42), (2.12, .60, -.50, .47), (2.36, .625, -.46, .47), (2.50, .52, -.32, .42)], core='G', dome=(.02, .045), res=2, around=32)
K.panel(-1.05, 1.05, -.2, 1.35, 'W', h=.022).strip(.022, u=(-.8, .8), k=.45, h=.028)
K.panel(1.1, 3.0, .15, 1.45, 'O', h=.020, sym=True).panel(1.35, 3.1, 1.45, 3.75, 'W', h=.022, sym=True)
TR = at(TURB, (0, -1, 0), (0, 0, 1))  # reactor: forward is local +Z
put('chest', lat([(.30, -.16), (.335, -.08), (.340, .05), (.325, .115), (.30, .135), (.262, .135), (.254, .11), (.250, -.05), (0, -.05)], 40, 'G'), TR)
put('chest', lat([(.248, -.044), (.17, -.030), (.10, -.018), (0, -.018)], 40, 'P'), TR)
for i in range(4):  # armour ring in four arcs, a light line inside it
    a = np.radians(np.linspace(4, 86, 13) + 90 * i + 45)
    seg_ = np.vstack([np.column_stack([.352 * np.cos(a), .352 * np.sin(a)]), np.column_stack([.284 * np.cos(a[::-1]), .284 * np.sin(a[::-1])])])
    put('chest', pan(seg_, [(0, .024), (.004, .032), (.012, .036)], 'O' if i == 2 else 'W', lo=-.35, hi=.35), at((0, TURB[1] - .115, TURB[2])))
put('chest', lat([(.279, .128), (.279, .141), (.266, .141), (.266, .128)], 48, 'T'), TR)
for i in range(11):  # turbine: broad swept blades
    c0, c1, c2 = [(math.cos(q), math.sin(q)) for q in (0, .16, .34)]
    v = [(r * c * 1.0 - w_ * s_ * math.cos(tw), r * s_ + w_ * c * math.cos(tw), .035 + w_ * math.sin(tw) + dz) for r, (c, s_), wd, tw in ((.06, c0, .05, .9), (.15, c1, .095, .65), (.236, c2, .115, .45))
         for w_, dz in ((-wd / 2, 0), (0, .010), (wd / 2, 0), (0, -.004))]
    bl = Geo(v, [(4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j) for k in range(2) for j in range(4)] + [(8, 9, 10, 11)], sharp=55)
    put('turbine', paint(bl, 'O' if i == 0 else 'S', 0).rot(0, 0, 360 / 11 * i), TR)
put('turbine', [lat([(.082, .0), (.088, .03), (.078, .07), (.055, .10), (.03, .115), (0, .12)], 20, 'G'), lat([(.052, .100), (.056, .106), (.03, .126), (0, .13)], 20, 'T')], TR)
for i in range(3):  # shutters
    z, w_ = (-.13, 0, .13)[i], (.36, .47, .36)[i]
    put(f'vent{i + 1}', [slab(rect(w_, .088, .036), .026, 'W', .008), pan(rect(w_ * .62, .030, .014), [(0, .016), (.004, .020)], 'O')], at((0, -.695, 2.0 + z)))
# breast armour: two big curved shells with a single clean intake each
K = Shell('chest', [(1.99, .10, -.56, -.36, .43), (2.11, .165, -.71, -.32, .475, 2.7), (2.32, .180, -.755, -.28, .49, 2.7), (2.47, .135, -.62, -.20, .47)], mirror=True, dome=(.03, .04), core='G')
K.panel(-1.6, 2.9, (1.72, 1.85, 1.72), 3.45, 'W', h=.022).panel(-1.6, 2.9, -.6, .62, 'W', h=.022, step=24).panel(1.05, 2.9, .62, (1.72, 1.78), 'W', h=.022).panel(-1.6, -1.05, .62, 1.72, 'W', h=.022)
K.vent(-1.05, 1.05, .70, 1.72, 3)
K.panel(2.9, 6.4, 1.72, 3.45, 'G', h=.016, step=26)
K.panel(-.62, .62, (2.05, 1.95, 2.05), (3.30, 3.38, 3.30), 'O', h=.028, r=.03, step=11)
for i, (z, x, y) in enumerate(((1.945, .40, -.545), (1.845, .31, -.47))):  # ribs
    K = Shell('chest', [(z - .045, .09, y, y + .16, x), (z, .12, y - .035, y + .16, x + .01), (z + .045, .10, y - .02, y + .14, x + .02)], mirror=True, dome=(.012, .012), core='G', around=16)
    K.panel(-1.9, 2.2, -.5, 2.5, 'W' if i else 'O', h=.012, step=30)
K = Shell('chest', [(2.50, .035, -.12, .36, .385), (2.62, .042, -.16, .37, .415), (2.71, .028, -.09, .33, .425)], mirror=True, core='G', dome=(.02, .02))  # collar
K.panel(.25, 3.75, .1, 2.6, 'W', h=.016, step=26).panel(-3.6, -.4, .1, 2.6, 'W', h=.012, step=26).strip(.018, u=(.7, 3.3), k=2.0, h=.020)
DK = at((0, .14, 2.545), (0, 1, 0), (0, 0, 1))  # deck behind the head: x to the right, z to the rear
put('chest', [out(lat([(.150, 0), (.150, .03), (.135, .045), (.118, .045), (.112, .02)], 26, 'W'), 0, .06), out(lat([(.112, .012), (.05, .018), (0, .018)], 24, 'P'), 0, .06), out(lat([(.040, .01), (.040, .035), (.028, .045), (0, .047)], 20, 'O'), 0, .06)], DK)
put('chest', [box(.23, .020, .022, 'G', .006, .01).rot(0, a, 0).move(0, -.032, .06) for a in (0, 60, 120)], DK)
for q in (1, -1):
    put('chest', [pan(rect(.11, .20, .03, q * .245, .06), [(0, .004)], 'P'), pan(rect(.13, .025, .01, q * .245, .06), [(0, .014), (.004, .018)], 'G')] + [pan(rect(.13, .025, .01, q * .245, .06 + z), [(0, .014), (.004, .018)], 'G') for z in (-.066, .066)], DK)
put('chest', pan(rect(.17, .16, .03), [(0, .004)], 'P'), at((.525, .11, 2.50), (0, 1, 0), (.55, 0, 1)), True)  # under the shoulder flaps
put('flap.L', [slab(rect(.21, .22, .05, 0, -.11), .026, 'W', .009), pan(rect(.11, .10, .03, 0, -.11), [(0, .017), (.004, .021)], 'O')], at((.52, .22, 2.525), (0, 1, 0), (.55, 0, 1)), True)
put('chest', lat([(.14, -.1), (.14, .0), (.12, .015), (.13, .035), (.105, .05), (.115, .07), (.09, .085), (.09, .14)], 28, 'G'), at((0, -.27, 2.42), (0, -.25, 1)))

# ---------------------------------------------------------------- backpack

K = Shell('chest', [(1.78, .27, .40, .72, 0, 2.8), (1.94, .43, .38, .92, 0, 3), (2.28, .47, .38, 1.0, 0, 3.2), (2.56, .43, .38, .95, 0, 3), (2.70, .32, .38, .82, 0, 2.8)], core='G', dome=(.03, .04))
K.panel(4.72, 6.1, .7, (2.75, 2.85), 'W', h=.024).panel(1.9, 3.28, .7, (2.85, 2.75), 'W', h=.024)
K.panel(1.9, 6.1, -.6, .7, 'O', h=.022).panel(1.9, 6.1, (2.75, 2.92, 2.75), 4.35, 'W', h=.024).panel(-1.9, 1.9, 2.5, 4.35, 'W', h=.024)
K.vent(3.28, 4.72, 1.55, 2.45, 4).panel(3.28, 4.72, .7, 1.45, 'W', h=.022)
K.strip(.022, u=(2.3, 5.7), k=(2.62, 2.72, 2.62), h=.028)
K.mark(text('07', .145, 1.15), 4, 3.55, .024, 'D')
PK = at((0, .60, 2.735), (0, 1, 0), (0, 0, 1))
put('chest', pan(rect(.55, .36, .09, seg=5), [(0, .034), (.008, .044), (.020, .048)], 'W', .05), PK)
for q in (1, -1):  # twin intake fans
    put('chest', [out(lat([(.125, .0), (.125, .045), (.112, .060), (.096, .060), (.090, .025)], 26, 'G'), q * .142, .0, .040), out(lat([(.092, .018), (.04, .022), (0, .022)], 24, 'P'), q * .142, .0, .040),
                  out(lat([(.034, .02), (.034, .046), (.022, .058), (0, .06)], 16, 'O'), q * .142, .0, .040)], PK)
    put('chest', [pan([(.030, -.016), (.092, -.034), (.092, .010), (.030, .016)], [(0, .076)], 'S', -.066).rot(0, 60 * i, 0).move(q * .142, 0, .0) for i in range(6)], PK)
for n, (p, d, r) in NOZ.items():
    TN = at(p, d, (0, 0, 1))
    put('chest', [lat([(r * .9, -.20), (r * 1.10, -.10), (r * 1.10, -.02), (r * .95, .015), (r * .5, .015)], 24, 'W'), lat([(r * 1.125, -.075), (r * 1.125, -.045)], 24, 'O')], TN, True)
    k = r / .15
    put(n, [lat([(r * .62, 0), (r * .66, .04 * k), (r * .60, .06 * k), (r * .80, .13 * k), (r * 1.0, .25 * k), (r * 1.02, .30 * k), (r * .95, .31 * k), (r * .80, .20 * k), (r * .55, .10 * k)], 22, 'S'),
            lat([(r * 1.0, .235 * k), (r * 1.045, .25 * k), (r * 1.06, .285 * k), (r * 1.03, .30 * k)], 22, 'O'),
            lat([(r * .70, .15 * k), (r * .62, .19 * k), (r * .30, .23 * k), (0, .24 * k)], 16, 'P')], TN, True)
put('chest', [capsule(.105, .66, 24, 'W'), lat([(.109, .20), (.112, .205), (.112, .455), (.109, .46)], 24, 'O'), lat([(.1135, .32), (.1135, .345)], 24, 'T')], at((.555, .66, 1.90)), True)  # tanks
put('chest', [box(.12, .16, .05, 'G', .012, .02).move(.47, .66, z) for z in (2.02, 2.44)], None, True)
# swept wings
TW = at((.35, .62, 2.68), (.80, .42, .46), (.50, 0, -.70))  # x runs backwards, z out along the wing
K = Shell('fin.L', [(-.04, .15, -.045, .045, .04, 2.2), (.16, .235, -.050, .050, .10, 2.2), (.42, .215, -.040, .040, .21, 2.2), (.68, .140, -.026, .026, .36, 2.2), (.88, .050, -.012, .012, .52, 2.2)], TW, core='G', dome=(.02, .02))
for c in (0, 4):
    K.panel(c - 1.72, c + 1.72, .1, .72, 'W', h=.012).panel(c - 1.72, c + 1.72, (2.45, 2.2) if c else (2.2, 2.45), 4.4, 'O', h=.012)
    K.panel(c - 1.72, c - .62, .72, (2.2, 2.28) if not c else (2.45, 2.37), 'W', h=.012).panel(c + .62, c + 1.72, .72, (2.37, 2.45) if not c else (2.28, 2.2), 'W', h=.012)
    for i in range(4 if c else 0):
        K.panel(c - .62, c + .62, .80 + .37 * i, 1.06 + .37 * i, 'S', h=.012, gap=.004, r=.012)
K.strip(.022, u=-1.98, k=(.3, 3.9), h=.006)
BIN_L = {k: v for k, v in BIN.items() if k[0] == 'fin.L'}
for (_, *k), gs in list(BIN_L.items()):
    BIN[('fin.R', *k)] = [g.mirrored() for g in gs]

# ---------------------------------------------------------------- head

K = Shell('head', [(2.36, .14, -.47, -.17), (2.43, .235, -.60, -.11), (2.485, .272, -.655, -.07, 0, 2.6), (2.565, .268, -.585, -.05, 0, 2.6), (2.66, .225, -.44, -.05), (2.735, .12, -.30, -.12)], core='G', dome=(.02, .02))
K.panel(-2.75, 2.75, 1.98, 3.02, 'D', h=.004, gap=0, b=.002, r=0).strip(.056, u=(-2.6, 2.6), k=(2.62, 2.42, 2.62), h=.012)      # visor
K.panel(.22, 1.95, (.72, .5), 1.94, 'W', h=.022, sym=True).panel(-.22, .22, .3, 1.94, 'O', h=.026)                          # lip and chin line
K.panel(2.0, 6.0, .4, 1.94, 'G', h=.010)
K.panel(.16, 2.9, (3.02, 3.32), (3.92, 3.75), 'W', h=.034, sym=True, r=.022)                                                # brow, lower in the middle
K.panel(.0, 4.0, (3.98, 3.82), 5.94, 'W', h=.022, sym=True, r=.01)                                                                  # crown
K.panel(2.95, 4.0, 2.1, (3.75, 3.68), 'W', h=.022, sym=True)
K.on(1.05, 3.55, lamp(.060, .018, 0, 0, .034)).on(-1.05, 3.55, lamp(.060, .018, 0, 0, .034))
eye = pan(rect(.085, .040, .018), [(0, .013), (.004, .016)], 'T')
eye.col[:, :3] = rgb('#ffffff')
put('eye', eye, K.spot(0, 2.42))
K = Shell('head', [(.00, .020, -.030, .06), (.10, .024, -.060, .06), (.27, .026, -.100, .05), (.46, .024, -.120, .04), (.64, .014, -.085, .03)], at((0, -.625, 2.555), (0, .56, .16), (0, -.16, 1)), core='G', dome=(.02, .03))  # crest
K.panel(-3.4, 3.4, -.5, 4.6, 'O', h=.010, r=.012)
K = Shell('head', [(2.33, .022, -.50, -.32, .205), (2.40, .034, -.60, -.20, .255), (2.485, .034, -.61, -.12, .292), (2.55, .022, -.50, -.10, .297)], mirror=True, core='G', dome=(.015, .012))  # cheek guards
K.panel(-.6, 3.6, -.3, 3.3, 'W', h=.014).panel(.55, 1.35, .7, 1.55, 'O', h=.020, r=.016)
K = Shell('head', [(2.325, .065, -.60, -.42), (2.37, .105, -.66, -.42), (2.41, .10, -.655, -.44)], core='G', dome=(.015, .015))  # chin
K.panel(-2.2, 2.2, -.5, 2.5, 'O', h=.014)
put('head', wheel(.088, .045, 1, 'W', 'T', .285, -.28, 2.57), None, True)
fin = soft([(-.05, -.05), (.055, -.05), (.075, .16), (.045, .58), (.010, .66), (-.028, .46), (-.06, .14)], .03, 2)
EL = at((.335, -.28, 2.57), (.34, .82, .72), (1, 0, -.3))   # x runs backwards on the left
ER = at((-.335, -.28, 2.57), (-.34, .82, .72), (-1, 0, -.3))
half = lambda p, z0, z1: np.array([q for q in p if z0 <= q[1] <= z1])
for n, T, sc in (('antenna.L', EL, (1, 1)), ('antenna.R', ER, (-.95, .72))):
    p = ccw(fin * sc)
    z1 = .40 * sc[1]
    put(n, slab(p, .026, 'G', .008), T)
    lower, tip = [], []
    for a, b_ in zip(p, np.roll(p, -1, 0)):  # cut the outline once across
        for lst, keep in ((lower, lambda q: q[1] < z1), (tip, lambda q: q[1] >= z1)):
            if keep(a):
                lst.append(a)
            if keep(a) != keep(b_):
                lst.append(a + (b_ - a) * (z1 - a[1]) / (b_[1] - a[1]))
    for q, key in ((lower, 'W'), (tip, 'O')):
        g = pan(inset(ccw(q), .005), [(0, .017), (.006, .023)], key)
        put(n, [g, g.copy().rot(0, 0, 180).scale(-1, 1, 1)], T)
put('antenna.R', [lat([(.018, -.02), (.018, .12), (.011, .15), (.009, .74), (0, .75)], 14, 'S').move(-.105, 0, 0), ball(.020, 14, 10).move(-.105, 0, .75).paint('#7ffff0').use(TEAL), box(.10, .035, .05, 'G', .01, .015).move(-.06, 0, .02)], ER)
TG = at((0, -.44, 2.285), (0, -1, 0), (0, 0, 1))  # chin cannon
put('head', [box(.05, .11, .10, 'G', .012, .02).move(x, -.44, 2.33) for x in (-.085, .085)])
put('chin', [lat([(.045, -.10), (.066, -.08), (.070, -.02), (.070, .12), (.056, .16), (.042, .17), (.042, .27), (.055, .29), (.060, .31), (.060, .40), (.054, .415), (.038, .415), (.032, .36), (0, .36)], 18, 'G'),
             lat([(.074, .01), (.074, .08)], 18, 'O'), lat([(.036, .365), (.02, .375), (0, .377)], 16, 'P'), sideways(cyl(.05, .13, 20, 'S'), -.065)], TG)

# ---------------------------------------------------------------- shoulders and arms

K = Shell('shoulder.L', [(2.15, .15, -.24, .22, 1.02), (2.27, .245, -.36, .32, 1.035), (2.44, .265, -.385, .34, 1.025), (2.60, .20, -.28, .26, .985)], mirror=True, core='G', dome=(.03, .07))
K.panel(-2.6, 6 - .55, -.7, (.55, .42, .55), 'O', h=.022, step=24)                                                          # hem
K.panel(-2.7, -.55, .62, (3.86, 3.8), 'W', h=.026).panel(.55, 3.5, .62, (3.8, 3.86), 'W', h=.026).panel(3.5, 5.2, .62, 3.8, 'W', h=.022)
K.panel(-.55, .55, .62, 1.85, 'W', h=.026).panel(-.55, .55, 1.85, 3.85, 'O', h=.030)                                         # a band up and over
K.strip(.022, u=(-2.3, 3.3), k=.60, h=.020)
for sd, n in ((1, 'shoulder.L'), (-1, 'shoulder.R')):  # round hatch on the crown
    put(n, [lat([(.118, .0), (.118, .030), (.108, .040), (.090, .042), (.086, .034), (0, .034)], 32, 'G').move(sd * .985, -.01, 2.655), lat([(.080, .03), (.080, .046), (.070, .054), (0, .058)], 28, 'O').move(sd * .985, -.01, 2.655)])
for i, z in enumerate((2.12, 2.01)):  # two lames under it
    K = Shell('shoulder.L', [(z - .08, .016, -.19 + .03 * i, .17 - .03 * i, 1.225 - .035 * i), (z, .024, -.25 + .03 * i, .23 - .03 * i, 1.245 - .035 * i), (z + .07, .018, -.24 + .03 * i, .22 - .03 * i, 1.245 - .035 * i)], mirror=True, core='G', dome=(.015, .01))
    K.panel(.2, 3.8, -.5, 2.4, 'W' if i == 0 else 'O', h=.012)
put('shoulder.L', sideways(lat([(.13, -.02), (.155, .0), (.155, .10), (.13, .12), (.13, .32)], 32, 'G'), .55, .04, 2.29), None, True)
put('shoulder.L', paint(sideways(ring(.157, .011, 32, 8), .60, .04, 2.29), 'O'), None, True)

Shell.STEP = 30
TU = limb(ELB, SHO)
LU = float(np.linalg.norm(np.subtract(ELB, SHO)))
K = Shell('arm1.L', [(.0, .07, -.07, .07), (.12, .125, -.15, .09), (.32, .135, -.17, .10), (.46, .11, -.12, .09), (.56, .09, -.09, .09)], TU, True, core='G')
K.panel(-1.4, 3.3, .75, 3.3, 'W', h=.022).strip(.020, u=1.0, k=(1.2, 2.6), h=.026)
put('arm1.L', wheel(.12, .05, 1, 'W', 'O', x=.10) + wheel(.12, .05, -1, 'W', 'S', x=-.10) + [sideways(cyl(.105, .2, 28, 'G'), -.10)], TU, True)
put('ramC1.L', [lat([(.032, -.02), (.038, .0), (.038, .24), (.03, .27), (0, .275)], 18, 'O'), lat([(.041, .19), (.041, .22)], 18, 'G')], limb((1.0, .22, 2.16), (1.10, .10, 1.66)), True)
put('ramC2.L', lat([(.020, -.02), (.020, .30), (0, .30)], 14, 'S'), limb((1.10, .10, 1.66), (1.0, .22, 2.16)), True)
# left gauntlet
TA = at(ELB, np.subtract(WRI, ELB), (0, 0, 1))  # forward is +Z, up is -Y, inwards is +X
K = Shell('arm2.L', [(-.07, .07, -.08, .07), (.06, .145, -.20, .09), (.20, .175, -.245, .11), (.36, .155, -.21, .105), (.50, .115, -.14, .08)], TA, core='G', dome=(.03, .02))
K.panel(-.85, .85, .55, 2.3, 'W', h=.024, gap=.016).panel(.85, 3.1, .55, 2.95, 'W', h=.024, sym=True).panel(-.85, .85, 2.3, 4.4, 'O', h=.026).panel(.85, 3.1, 2.95, 4.4, 'O', h=.024, sym=True)
K.strip(.022, u=0.0, k=(.95, 2.0), h=.028).mark(text('07', .12), -2, 1.75, .024, 'D', -90)
put('arm2.L', [lat([(.09, .50), (.098, .51), (.098, .56), (.08, .575), (0, .58)], 24, 'G')], TA)
K = Shell('hand.L', [(.0, .07, -.05, .05, .0, 3), (.10, .145, -.065, .06, .0, 3), (.215, .155, -.055, .05, .0, 3)], TH, core='G', dome=(.02, .012))
K = Shell('hand.L', [(.03, .08, -.085, -.03, 0, 2.6), (.11, .135, -.115, -.03, 0, 2.6), (.21, .145, -.095, -.03, 0, 2.6)], TH, core=None)
K.panel(-1.9, 1.9, -.2, 2.2, 'W', h=.012).strip(.018, u=(-1.0, 1.0), k=1.35, h=.018)
put('hand.L', sideways(cyl(.075, .15, 24, 'S'), -.075, 0, 0), TH)


def finger(n, T, L, w, tip, key='W'):
    """One phalanx: a round joint and a smooth capped shaft with an armour shell on the back."""
    put(n, sideways(lat([(w * .30, 0), (w * .54, w * .12), (w * .54, w * .98), (w * .30, w * 1.10)], 12, 'S'), -w * .55, 0, 0), T)
    e = .62 if tip else .9
    put(n, slab(rect(w * .80, L * .9, w * .2, z=L * .52, seg=1), w * .8, 'G', w * .16), T)
    K = Shell(n, [(w * .45, w * .46, -w * .66, w * .05), (L * .55, w * .50, -w * .70, w * .05), (L * .95, w * .44 * e, -w * .60 * e, w * .05)], T, core=None, dome=(.012, .012))
    K.panel(-1.9, 1.9, -.6, 2.6, key, h=.004, gap=0, b=.005, r=.010, step=34)


for n, (x, z, L, k) in FING.items():
    finger(n, TH @ frame4((1, 0, 0), (0, 1, 0), (0, 0, 1), (x, 0, z)), L, .072 if n[1] in '23' else .066, k == 2, 'O' if k == 2 else 'W')
for n, a, b_ in (('thumb1', (.13, .02, .07), (.2, .03, .15)), ('thumb2', (.2, .03, .15), (.235, .035, .26))):
    finger(n, TH @ at(a, np.subtract(b_, a), (.75, -.66, 0)), float(np.linalg.norm(np.subtract(b_, a))), .074, n == 'thumb2', 'O' if n == 'thumb2' else 'W')

# ---------------------------------------------------------------- the cannon

TC = at((CX, ELBR[1], CZ), (0, -1, 0), (0, 0, 1))  # forward is +Z, up is -Y, outwards is +X
put('arm2.R', wheel(.135, .055, 1, 'W', 'O', x=.16, y=-.04) + wheel(.135, .055, -1, 'W', 'S', x=-.16, y=-.04), TC)
K = Shell('arm2.R', [(-.27, .11, -.10, .13, 0, 3), (-.14, .205, -.19, .20, 0, 3), (.16, .225, -.215, .225, 0, 3), (.50, .215, -.205, .215, 0, 3), (.68, .165, -.16, .17, 0, 3)], TC, core='G', dome=(.03, .02))
K.panel(.95, 3.0, (.75, .95), 3.25, 'W', h=.026, sym=True).panel(3.0, 5.0, .6, 3.4, 'G', h=.016)
K.panel(-3.0, 3.0, -.5, (.75, .95, .75), 'O', h=.024).panel(-3.0, 3.0, 3.25, 4.4, 'O', h=.024)
K.strip(.022, u=2.62, k=(1.2, 3.0), h=.030).strip(.022, u=-2.62, k=(1.2, 3.0), h=.030)
for q in (1, -1):  # its number along the barrel
    K.mark(text('07', .150, 1.15), 1.42 * q, 2.0, .026, 'D', 90 * q)
for n, z0 in (('fins1', .42), ('fins2', .12)):  # cooling fins that rise when hot
    put('arm2.R', [slab(rect(.31, .27, .04, 0, z0 + .06), .06, 'W', .012).move(0, -.215, 0), pan(rect(.25, .21, .03, 0, z0 + .06), [(0, .25)], 'P', -.2)], TC)
    for i in range(5):
        put(n, slab(soft([(-.125, -.09), (.125, -.09), (.125, .04), (.085, .085), (-.085, .085), (-.125, .04)], .025, 2), .022, 'S', .007).rot(90, 0, 0).move(0, -.255, z0 - .032 + .046 * i), TC)
    put(n, [box(.035, .035, .235, 'O', .01, .01).move(x, -.315, z0 + .06) for x in (-.06, .06)], TC)
# ammo drum and its chute
TD = TC @ at((.35, .17, .26))
put('drum', [lat([(.06, -.18), (.15, -.18), (.178, -.165), (.185, -.14), (.185, .14), (.178, .165), (.15, .18), (.06, .18)], 28, 'W'), lat([(.187, -.055), (.190, -.05), (.190, .05), (.187, .055)], 28, 'O'),
             lat([(.187, -.115), (.187, -.09)], 28, 'T'), lat([(.187, .09), (.187, .115)], 28, 'T'), lat([(.075, .17), (.075, .20), (.05, .215), (0, .22)], 20, 'O'), lat([(0, -.215), (.05, -.21), (.075, -.195), (.075, -.17)], 20, 'G')], TD)
for i in range(8):
    a = 2 * math.pi * i / 8
    put('drum', lat([(.028, .17), (.028, .195), (.016, .215), (0, .218)], 14, 'S').move(.118 * math.cos(a), .118 * math.sin(a), 0), TD)
K = Shell('arm2.R', [(.0, .055, -.095, .095, 0, 4), (.10, .060, -.10, .10, 0, 4), (.20, .055, -.095, .095, 0, 4)], TC @ at((.18, -.02, .26), (.85, .55, 0), (0, 0, 1)), core='G', dome=(.01, .01))
K.panel(-3.2, 3.2, .1, 1.9, 'O', h=.014)
put('arm2.R', [beam2((.17, .15, z), (.35, .17, z), .10, .035, 'G', face=(0, 0, 1)) for z in (.045, .475)], TC)
# recoiling sleeve and barrels
put('slide', [lat([(.13, .54), (.185, .60), (.190, .62), (.190, .74), (.212, .78), (.214, .92), (.205, .955), (.185, .97), (.165, .97), (.16, .90), (0, .90)], 32, 'G')], TC)
for i in range(4):
    a = np.radians(np.linspace(5, 85, 9) + 90 * i)
    put('slide', [paint(forge._stitch([np.stack([r * np.cos(a), r * np.sin(a), np.full(9, z)], 1) for r, z in ((.19, .625), (.205, .63), (.212, .64), (.212, .75), (.205, .76), (.19, .765))], False, 55), 'O' if i in (0, 2) else 'W', 1, lo=-.2, hi=.2)], TC)
put('slide', lat([(.216, .845), (.219, .85), (.219, .872), (.216, .877)], 32, 'T'), TC)
K = Shell('slide', [(.60, .030, -.29, -.18, 0, 3), (.74, .045, -.325, -.18, 0, 3), (1.10, .042, -.30, -.195, 0, 3), (1.42, .018, -.245, -.205, 0, 3)], TC, core='G', dome=(.02, .02))  # top blade
K.panel(-2.6, 2.6, -.3, 2.15, 'W', h=.012).panel(-2.6, 2.6, 2.15, 3.4, 'O', h=.012)
K = Shell('slide', [(.62, .04, .18, .32, 0, 3), (.78, .062, .18, .39, 0, 3), (1.08, .055, .19, .35, 0, 3), (1.36, .020, .20, .26, 0, 3)], TC, core='G', dome=(.02, .02))  # keel
K.panel(1.2, 6.8, -.3, 2.1, 'W', h=.014).panel(1.2, 6.8, 2.1, 3.4, 'O', h=.014).strip(.018, u=2.2, k=(.7, 1.8), h=.018).strip(.018, u=5.8, k=(.7, 1.8), h=.018)
for i in range(6):
    a = math.radians(60 * i)
    x, y = .115 * math.cos(a), .115 * math.sin(a)
    put('barrels', [lat([(.043, .86), (.043, 1.52), (.052, 1.55), (.052, 1.74), (.047, 1.757), (.033, 1.757), (.028, 1.68), (0, 1.68)], 16, 'S').move(x, y, 0), lat([(.031, 1.69), (.015, 1.70), (0, 1.70)], 12, 'P').move(x, y, 0)], TC)
for z, r, w_, k in ((1.02, .178, .05, 'O'), (1.30, .172, .035, 'G'), (1.58, .186, .055, 'W')):
    put('barrels', lat([(.08, z - w_), (r - .012, z - w_), (r, z - w_ + .014), (r, z + w_ - .014), (r - .012, z + w_), (.08, z + w_)], 28, k), TC)
put('barrels', [lat([(.189, 1.57), (.189, 1.59)], 28, 'T'), lat([(.055, .86), (.055, 1.60), (.066, 1.63), (.04, 1.70), (0, 1.72)], 18, 'O')], TC)
pipe('arm2.R', 'chest', [tuple((TC @ (-.02, .02, -.24, 1))[:3]), tuple((TC @ (-.12, .02, -.44, 1))[:3]), (-.72, .74, 1.76), (-.36, .76, 1.94)], .045)

# ---------------------------------------------------------------- missile pod

TP = at((POD[0], 0, 2.89), (0, -1, 0), (0, 0, 1))  # forward is +Z, up is -Y, outwards is +X
K = Shell('pod', [(-.47, .24, -.17, .16, 0, 4), (-.34, .355, -.245, .235, 0, 5), (.26, .375, -.26, .25, 0, 6), (.36, .372, -.257, .247, 0, 6), (.40, .365, -.25, .24, 0, 6)], TP, core='G', dome=(.02, .012))
for q in (1, -1):
    K.panel(*sorted((q * 1.02, q * 2.98)), .35, 2.9, 'W', h=.022)
    K.strip(.024, u=2.05 * q, k=(.75, 2.55), h=.028)
K.panel(-.42, .42, .95, 2.05, 'W', h=.024).panel(.42, 1.02, .35, 2.9, 'O', h=.024, sym=True).panel(-.42, .42, 2.05, 2.9, 'O', h=.024).vent(-.42, .42, .37, .92, 3)
K.panel(2.98, 5.02, .35, 2.9, 'G', h=.014)
K.panel(-4, 4, 2.92, 4.0, 'G', h=.018, r=0, step=24)
K.mark(text('07', .24, 1.15), 0, 1.5, .024, 'D')
for i in range(6):
    x, z = POD[0] + PX[i % 3], PZ[i // 3]
    TT = at((x, PY + .025, z), (0, -1, 0), (0, 0, 1))
    put('pod', [lat([(.108, -.04), (.108, .05), (.10, .062), (.088, .062), (.084, .045), (.084, .012), (0, .012)], 18, 'G')], TT)
    top = i // 3 == 1
    zz = -.115 if top else .115
    put(f'lid{i + 1}', [slab(rect(.222, .222, .045, 0, zz), .026, 'W', .009), pan(ngon(.066, 20, 0, zz), [(0, .017), (.006, .023)], 'O'), sideways(cyl(.016, .13, 12, 'G'), -.065, .004, 0)],
        at((x, PY - .07, z + (.115 if top else -.115))))
for x in (-.39, .39):  # trunnion
    put('shoulder.R', [beam2((POD[0] + x * .72, .10, 2.52), (POD[0] + x, .10, 2.78), .22, .045, 'G', face=(1, 0, 0))])
put('shoulder.R', wheel(.095, .035, -1, 'O', 'S', POD[0] - .405, .10, 2.79) + wheel(.095, .035, 1, 'O', 'S', POD[0] + .405, .10, 2.79))
put('shoulder.R', lat([(.24, -.04), (.26, .0), (.26, .03), (.22, .05), (0, .05)], 32, 'G').move(POD[0], .10, 2.60))
pipe('shoulder.R', 'pod', [(-.92, .30, 2.42), (-.90, .60, 2.50), (-1.02, .66, 2.76), (-1.08, .50, 2.84)], .04)
for i, p in enumerate(MS0):  # missiles, with their flame already lit inside the tube
    put(f'missile{i + 1}', [lat([(.040, -.18), (.055, -.13), (.055, .13)], 12, 'W'), lat([(.055, .13), (.050, .20), (.032, .275), (0, .315)], 12, 'O'), lat([(.057, .03), (.057, .06)], 12, 'G')]
        + [slab([(.045, -.18), (.115, -.20), (.115, -.13), (.045, -.04)], .014, 'O', .004).rot(0, 0, 90 + 120 * k) for k in range(3)]
        + [lat([(.034, -.18), (.048, -.24), (.034, -.36), (.014, -.48), (0, -.56)][::-1], 8, 'P')], at(p, (0, -1, 0), (0, 0, 1)))
for i, p in enumerate(SHELL0):
    put(f'shell{i + 1}', [lat([(0, -.11), (.036, -.11), (.036, -.09), (.032, -.08), (.034, .07), (.024, .10), (.020, .10), (.018, .06), (0, .06)], 14, 'O')], at(p, (0, -1, 0), (0, 0, 1)))

# ---------------------------------------------------------------- shield bank

TS2 = at(SH)
rot_y180 = np.diag([-1.0, -1.0, 1.0, 1.0])
mid = [(-.41, -.46), (-.25, -.68), (.25, -.68), (.41, -.46), (.41, .46), (.25, .68), (-.25, .68), (-.41, .46)]
put('shield', slab(soft(mid, .10), .05, 'G', .014), TS2)
edge = [(.008, .048), (.020, .056)]  # a soft bevel
for q in (1, -1):
    put('shield', pan(soft([(q * .175, -.60), (q * .24, -.665), (q * .40, -.45), (q * .40, .45), (q * .24, .665), (q * .175, .60)], .05), [(0, .040), (.006, .050), (.018, .056)], 'W'), TS2)
    put('shield', pan(rect(.020, .82, .009, q * .152, 0), [(0, .040)], 'T'), TS2)
for z0, z1, key in ((-.66, -.24, 'O'), (-.21, .21, 'W'), (.24, .66, 'O')):
    put('shield', pan(rect(.252, z1 - z0, .045, 0, (z0 + z1) / 2), [(0, .046), (.006, .056), (.018, .062)], key), TS2)
put('shield', [out(lat([(.105, .05), (.105, .075), (.094, .088), (.074, .088), (.066, .070)], 32, 'G')), out(lat([(.066, .068), (.05, .082), (.025, .090), (0, .092)], 24, 'T'))] + flatmark([q + (0, .44) for q in text('07', .17, 1.15)], .067), TS2)
back = lambda *g: moved(g, rot_y180)
put('shield', back(pan(soft(inset(ccw(mid), .05), .08), [(0, .030), (.010, .040)], 'W')), TS2)
put('shield', [box(.09, .03, 1.1, 'O', .008, .03).move(0, .045, 0), box(.07, .24, .16, 'G', .015, .03).move(0, .15, 0), sideways(cyl(.06, .12, 20, 'S'), -.06, .29, 0)], TS2)
for q, sd in (('L', 1), ('R', -1)):
    a0, a1, b0, b1 = SW + .035, SW + .425, SW + .455, SW + .82
    w1 = [(sd * a0, -.50), (sd * a1, -.45), (sd * a1, .45), (sd * a0, .50)]
    w2 = [(sd * b0, -.43), (sd * (b1 - .12), -.36), (sd * b1, -.16), (sd * b1, .20), (sd * (b1 - .12), .40), (sd * b0, .43)]
    face = [(0, .024), (.006, .034), (.018, .040)]
    put(f'wing1{q}', [slab(soft(w1, .04), .035, 'G', .012), pan(soft([(sd * (a0 + .015), -.475), (sd * (a1 - .015), -.43), (sd * (a1 - .015), .22), (sd * (a0 + .015), .12)], .035), face, 'W'),
                      pan(soft([(sd * (a0 + .015), .15), (sd * (a1 - .015), .25), (sd * (a1 - .015), .43), (sd * (a0 + .015), .475)], .035), face, 'O'),
                      pan(rect(.020, .44, .009, sd * (a0 + a1) / 2, -.14), [(0, .044)], 'T')], TS2)
    put(f'wing2{q}', [slab(soft(w2, .05), .035, 'G', .012), pan(soft([(sd * (b0 + .015), .02), (sd * (b1 - .015), .10), (sd * (b1 - .015), .195), (sd * (b1 - .125), .385), (sd * (b0 + .015), .41)], .035), face, 'W'),
                      pan(soft([(sd * (b0 + .015), -.41), (sd * (b1 - .125), -.345), (sd * (b1 - .015), -.155), (sd * (b1 - .015), .07), (sd * (b0 + .015), -.01)], .035), face, 'O')], TS2)
    put('shield', [cyl(.024, .16, 14, 'S').move(sd * (SW + .02), .045, z - .08) for z in (-.32, .32)], TS2)
    put(f'wing1{q}', [cyl(.021, .12, 14, 'S').move(sd * (SW + .435), -.055, z - .06) for z in (-.24, .24)], TS2)
    for n_, w_, key in (('wing1', w1, 'W'), ('wing2', w2, 'O')):  # clean plates on the back too
        put(n_ + q, back(pan(inset(ccw([(-x, z) for x, z in soft(w_, .04, 2)]), .035), [(0, .022), (.008, .030)], key)), TS2)
for n, s_ in (('crown', 1), ('skirt', -1)):
    ol = np.array([(-.25, .24), (.25, .24), (.25, .50), (.12, .66), (-.12, .66), (-.25, .50)]) * (1, s_)
    put(n, [slab(soft(ol, .05), .03, 'G', .01), pan(inset(soft(ol, .05), .018), [(0, .020), (.006, .028), (.016, .032)], 'O' if s_ > 0 else 'W'), pan(rect(.20, .020, .009, 0, s_ * .53), [(0, .037)], 'T')], TS2 @ at((0, .045, 0)))
b0, b1, b2 = [np.array(q) for q in (m.bones['boom1'][0], m.bones['boom2'][0], m.bones['boom2'][1])]
for n, a, b_, k in (('boom1', b0, b1, 'W'), ('boom2', b1, b2, 'O')):
    TB = at(a, b_ - a, (0, 0, 1))
    L = float(np.linalg.norm(b_ - a))
    K = Shell(n, [(.02, .05, -.055, .055, 0, 3), (.14, .072, -.08, .08, 0, 3), (L - .16, .062, -.068, .068, 0, 3), (L - .02, .045, -.05, .05, 0, 3)], TB, core='G')
    K.panel(-3, 3, .7, 2.3, k, h=.014, step=30)
    put(n, wheel(.095, .03, 1, 'W', 'O', .06) + wheel(.095, .03, -1, 'W', 'O', -.06) + [sideways(cyl(.085, .14, 24, 'G'), -.07)], TB)
put('shoulder.L', [lat([(.14, -.06), (.14, .0), (.11, .035), (0, .035)], 28, 'G').move(1.02, .36, 2.45), beam2((1.02, .24, 2.36), (1.02, .38, 2.52), .18, .11, 'G')])

# ---------------------------------------------------------------- PARTS END HERE

flush()

# ---------------------------------------------------------------- effects: built at one point facing -Y, placed by the clips

WHITE, HOT, AMB, ORG, RED = '#fffdf2', '#ffe58a', '#ffb23a', '#ff7a1a', '#d8330a'
SEA, SKY_, DEEP = '#d8fffa', '#4ff2e2', '#129fc4'
FO = (0, .02, 1.42)  # hidden effects wait here, inside the hips
FXB = {}


def fxb(name, up=False):
    B(name, FO, tuple(np.add(FO, (0, 0, .3) if up else (0, -.3, 0))), 'root')
    FXB[name] = []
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
        g = lat([(r * math.cos(a), r * math.sin(a)) for a in np.radians([-14, 10, 30, 50, 70])] + [(0, r)], seg).move(*p)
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


def hoop(r, w, col, a=.95, seg=64, y=0.0, n=0):
    """Flat ring around the axis, bright in the middle of its width."""
    return spun([(y, r - w / 2, col, 0), (y, r, col, a), (y, r + w / 2, col, 0)], n or seg, turn=math.pi / 6 if n == 6 else 0)


BL = 5.05  # beam length in the model
e = fxb('fx_sheath')
e.append(spun([(.0, .24, ORG, .2), (.4, .47, ORG, .10), (1.8, .41, ORG, .10), (3.6, .44, ORG, .10), (BL - .2, .48, ORG, .10), (BL, .2, RED, .0)], 16))
for i in range(16):
    a = i * 2.4
    r = .30 + .10 * (i % 3)
    e.append(needle((r * math.cos(a), -.25 - i * .22, r * math.sin(a)), (0, -1.3, 0), .05, WHITE if i % 2 else HOT, ORG, .95))
e = fxb('fx_beam')  # a white core between flat flames: from above nothing lies over the core, so it stays white
for turn in (0, 90):
    for q in (1, -1):
        y = np.array([0, .30, 1.5, 2.7, 3.9, BL - .3, BL + .05])
        w = np.array([.3, 1.12, .92, 1.04, .94, 1.1, .5])
        rows = ((.10, HOT, 1), (.20, AMB, 1), (.30, ORG, .95), (.40, ORG, .55), (.56, RED, 0))
        v = [(q * r * k, -d, 0) for d, k in zip(y, w) for r, _, _ in rows]
        e.append(Geo(v, [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5) for i in range(6) for j in range(4)],
                     [(*rgb(c), al) for _ in y for _, c, al in rows], 'fx', 180).rot(0, turn, 0))
e.append(spun([(0, .07, WHITE, 1), (.25, .185, WHITE, 1), (1.5, .165, WHITE, 1), (BL - .35, .185, WHITE, 1), (BL, .02, WHITE, 1)], 14))
e = fxb('fx_helix')
for k in range(3):
    t = np.linspace(0, 1, 34)
    a = t * 2 * math.pi * 3.2 + k * 2.094
    r = .36 * np.sin(np.clip(t * 1.05 + .06, 0, 1) * math.pi) ** .35
    P0 = np.stack([r * np.cos(a), -(.1 + t * (BL - .2)), r * np.sin(a)], 1)
    v = np.vstack([P0 + (0, -.05, 0), P0 * (1.10, 1, 1.10) + (0, .05, 0)])
    c = np.array([(*mix(rgb(AMB), rgb(ORG), x), .95) for x in t] * 2)
    e.append(Geo(v, [(i, i + 1, 35 + i, 34 + i) for i in range(33)], c, 'fx', 180))
for i in range(4):
    e.append(spun([(.7 + i * 1.05, .42, HOT, 0), (.72 + i * 1.05, .52, HOT, .9), (.80 + i * 1.05, .60, ORG, 0)], 40))
e = fxb('fx_muz')  # muzzle flash
for i in range(16):
    a = i * math.pi / 8
    L = .62 if i % 2 else .95
    e.append(needle((.10 * math.cos(a), -.02, .10 * math.sin(a)), (L * math.cos(a), -.42 - .2 * (i % 2), L * math.sin(a)), .13, WHITE if i % 2 else HOT, ORG, 1, .1))
e += [spun([(-.02, .30, HOT, .9), (.12, .36, AMB, .8), (.40, .52, ORG, 0)], 40), hoop(.62, .16, HOT, .9, 64, .06), hoop(.86, .10, ORG, .8, 72, .02)]
e = fxb('fx_orb')  # charge: white core, amber shell, three light rings
e += [ball(.31, 18, 10).grad(ORG, AMB, 'z', a0=.18, a1=.22), ball(.22, 18, 10).grad(AMB, HOT, 'z', a0=.32, a1=.32), ball(.15, 18, 10).paint(WHITE, 1)]
for ax, r in (((90, 0, 0), .36), ((35, 40, 0), .42), ((-30, -50, 0), .47)):
    e.append(spun([(-.014, r, WHITE, .95), (.014, r, AMB, .95)], 48).rot(*ax))
for q in range(2):  # light drawn into the muzzle
    e = fxb(f'fx_conv{q + 1}')
    for i in range(22):
        z = -.35 + 1.25 * ((i * .618 + q * .3) % 1)
        a = i * 2.39996 + q
        d = np.array([math.sqrt(max(1 - z * z, .05)) * math.cos(a), -z, math.sqrt(max(1 - z * z, .05)) * math.sin(a)])
        r = .85 + .35 * ((i * .37) % 1)
        e.append(needle(d * r, -d * .55, .045, AMB if i % 3 else SKY_, WHITE, .1, 1, .7))
e = fxb('fx_hit')
e += [ball(.62, 22, 12).grad(RED, ORG, 'z', a0=.24, a1=.24)] + star(26, 3, .12, 1.0, .17, HOT, ORG) + [ball(.46, 20, 11).grad(ORG, HOT, 'z', a0=.34, a1=.34), ball(.34, 18, 10).paint(WHITE, 1)]
e = fxb('fx_hitring')
e += [spun([(.0, .72, WHITE, 0), (.0, .92, HOT, .95), (.02, 1.0, ORG, .9), (.05, 1.12, RED, 0)], 72)]
for i in range(16):
    a = i * math.pi / 8
    e.append(needle((.8 * math.cos(a), 0, .8 * math.sin(a)), (.55 * math.cos(a), 0, .55 * math.sin(a)), .07, HOT, ORG, .95))
for q in range(3):  # missile bursts: bright heart, fire, smoke
    e = fxb(f'fx_boom{q + 1}')
    e += star(14, 11 + q, .12, .85, .13, HOT, ORG)
    for i in range(7):
        z = 1 - 2 * (i + .5) / 7
        a = i * 2.39996 + q
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        e.append(puff(d * .33, .21 + .05 * (i % 3), HOT if i % 2 else AMB, ORG if i % 2 else RED, .95, 13, 7))
    e.append(ball(.30, 10, 6).paint(WHITE, .9))
e = fxb('fx_smoke')
for i in range(7):
    a = i * 2.39996
    r = .10 + .25 * math.sqrt(i)
    e.append(puff((r * math.cos(a), r * math.sin(a), .1 * (i % 3)), .34 - .012 * i, '#ecdcca', '#9a86b8', .9, 16, 9))
e = fxb('fx_flash')
e += star(14, 5, .02, .55, .10, WHITE, HOT) + [ball(.10, 10, 7).paint(WHITE, 1)]
for q, sd in SIDES:  # ground dust, a low ring of round puffs
    e = fxb('fx_dust' + q, True)
    for i in range(8):
        a = i * math.pi / 4 + .3
        r = .38 + .07 * (i % 2)
        e.append(puff((r * math.cos(a), r * math.sin(a), .03), .15 + .03 * (i % 3), '#ead9c6', '#a08db8', .9, 16, half=True))
for q in range(4):  # steam plume, rising
    e = fxb(f'fx_steam{q + 1}', True)
    for i in range(4):
        z = i / 3
        e.append(puff((.05 * math.sin(i * 2.1), .05 * math.cos(i * 1.7), .06 + .62 * z), .06 + .09 * z, '#ffffff', '#d5d8f0', .85 - .5 * z, 11, 6))
TL, TN_ = 6.0, 1.6  # smoke trail: a flat parabola TL long that drops TN_, thick where the missile was, thin at the head
for q in range(6):
    e = fxb(f'fx_trail{q + 1}')
    t = np.concatenate([[0], np.linspace(.03, 1, 13)])
    rr = .095 * (1 - .55 * t) * np.where(t < .02, .1, 1)
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    v = np.array([(r * math.cos(b), -TL * u, TN_ * u * u + r * math.sin(b)) for u, r in zip(t, rr) for b in a])
    c0, c1 = rgb('#b7a2cc'), rgb('#fff4e6')
    c = np.array([(*(mix(mix(c0, c1, .5 - .5 * math.sin(b)), rgb(ORG if u < .93 else HOT), float(smoothstep(u, .80, .93)))), .15 + .75 * float(smoothstep(u, 0, .35))) for u in t for b in a])
    e.append(Geo(v, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(13) for j in range(12)], c, 'fx', 180))

# hexagon barrier: 19 tiles on a sphere in front of the mech
HC, HR, HS = V(.10, -.30, 1.30), 2.15, .62  # its centre, radius and spacing
HAX = rot3(-14)
hexes = []
for q in range(-2, 3):
    for r in range(-2, 3):
        if abs(q + r) <= 2:
            x, z = HS * (q + r / 2), HS * .866 * r
            hexes.append((max(abs(q), abs(r), abs(q + r)), math.atan2(z, x), x, z))
hexes.sort()
HEX = []  # (bone, where on the sphere, its frame, ring)
hx = [[h] for h in hexes[:7]] + [[hexes[7 + 2 * i], hexes[8 + 2 * i]] for i in range(6)]
sph = lambda x, z: V(HR * math.sin(x / HR), -HR * math.cos(x / HR) * math.cos(z / HR), HR * math.sin(z / HR))
for i, tiles in enumerate(hx):
    e = fxb(f'fx_hex{i + 1}')
    cx, cz = np.mean([t[2] for t in tiles]), np.mean([t[3] for t in tiles])
    c = sph(cx, cz)
    for _, _, x, z in tiles:
        o = sph(x, z)
        F = at(tuple(o - c), (0, 0, 1), tuple(o))
        r = HS / math.sqrt(3) * .985
        hexa = lambda s_, col, al, y=0.0: (y, r * s_, col, al)
        tile = [spun([hexa(1.0, SKY_, .95), hexa(.88, SEA, 1), hexa(.79, SKY_, .42), hexa(.0, DEEP, .24)], 6, turn=math.pi / 6),
                spun([hexa(.60, SKY_, .0, .004), hexa(.56, SEA, .85, .004), hexa(.52, SKY_, .0, .004)], 6, turn=math.pi / 6)]
        e += moved(tile, F)
    HEX.append((f'fx_hex{i + 1}', HC + HAX @ c, HAX, tiles[0][0]))
e = fxb('fx_ripple')
e += [spun([(0, .80, SEA, 0), (.0, .92, SEA, .95), (0, 1.0, SKY_, 0)], 6, turn=math.pi / 6), spun([(0, .50, SEA, 0), (.0, .62, WHITE, .95), (0, .70, SKY_, 0)], 6, turn=math.pi / 6)]
e += [needle((.25 * math.cos(a), 0, .25 * math.sin(a)), (.65 * math.cos(a), 0, .65 * math.sin(a)), .07, WHITE, SKY_) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(merged(gs).move(*FO), name)
if __name__ == '__main__':
    print('  effect triangles', sum(len(q) - 2 for gs in FXB.values() for g in gs for q in g.f), {n: sum(len(q) - 2 for g in gs for q in g.f) for n, gs in FXB.items()})

# ---------------------------------------------------------------- motion

mat4 = lambda T: Matrix([[float(x) for x in r] for r in T])
STOW = mat4(at((1.60, .06, 2.46), (-.30, 0, 1), (.98, .10, .3)) @ np.linalg.inv(TS2))      # shield bank folded at the left shoulder
TUBE = [Matrix.Translation(V(POD[0] + PX[i % 3], PY + .285, PZ[i // 3]) - V(*MS0[i])) for i in range(6)]
RACK = [Matrix.Translation(V(CX, -.02, CZ - .02) - V(*q)) for q in SHELL0]
CURL = TH[:3, 0]


def ready():
    """Every channel of the body, in the ready stance."""
    return dict(
        hips=[0, .04, -.17, 4, 0, 8], waist=[0, 0, -3], chest=[4, 0, -5], head=[-5, 0, 4],
        foot={'.L': [.74, -.30, 0, 0, 16], '.R': [-.76, .22, 0, 0, -24]}, toes={'.L': 0, '.R': 0}, stab={'.L': 0, '.R': 0},
        tasset={'.L': 14, '.R': 14}, shoulder={'.L': [0, 4, 0], '.R': [0, -4, 0]},
        armR=[6, 8, 0], can=[6, 4, 0], canw=0.0,        # upper arm; cannon yaw, pitch, roll; 1 = aimed in the world, not from the chest
        wrist=[1.17, -.34, 1.52], wristw=0.0, hand=[-6, 8, 6], elbow=[.9, .5, -.5], curl=[34, 42, 30], thumb=[18, 26], spread=2.0,
        eye=0.0, chin=[0, 0], recoil=0.0, chinrec=0.0, ant=[0, 0], turbine=0.0, vents=[38, 38, 38], flap=0.0,
        barrels=0.0, drum=0.0, fins=[0.0, 0.0], pod=[0, 0, 0], lids=[0.0] * 6, noz=[0, 0], fin=[0, 0],
        shield=0.0, guard=None, wing1=[1.0, 1.0], wing2=[1.0, 1.0], slide=[0.0, 0.0], missiles=[None] * 6, shells=[None] * 3, fx=[])


def apply(P, s):
    P.fk('hips', *s['hips'][3:], loc=s['hips'][:3])
    P.fk('waist', *s['waist'])
    P.fk('chest', *s['chest'])
    P.fk('head', *s['head'])
    P.fk('eye', loc=(s['eye'], abs(s['eye']) * .12, 0))
    P.fk('chin', *s['chin'], loc=(0, s['chinrec'], 0))
    for q, sd in SIDES:
        x, y, z, pitch, yaw = s['foot'][q]
        R = rot3(0, 0, yaw) @ rot3(pitch)
        E = V(x, y, z + ANKLE[2])
        P.limb2('leg1' + q, 'leg2' + q, m.bones['foot' + q][0], E, P.d('hips').to_3x3() @ V(.06 * sd, 1, 0))
        P.world('foot' + q, E, R)
        t = s['toes'][q]
        P.hinge('toe1' + q, (.9, .42 * sd, 0), t * .7)
        P.hinge('toe2' + q, (.95, -.3 * sd, 0), t * .7)
        P.hinge('toe3' + q, (1, -.05 * sd, 0), -t * .7)
        P.fk('stab' + q, loc=np.array((.10 * sd, .02, -1)) * s['stab'][q])
        P.fk('tasset' + q, 0, -s['tasset'][q] * sd, 0)
        P.fk('shoulder' + q, *s['shoulder'][q])
        P.fk('antenna' + q, s['ant'][q == '.R'], 0, 0)
        P.fk('flap' + q, 0, 0, 0)
        P.hinge('flap' + q, (.88, 0, -.48 * sd), -s['flap'])
        P.fk('noz1' + q, s['noz'][0], 0, 0)
        P.fk('noz2' + q, s['noz'][1], 0, 0)
        P.fk('fin' + q, 0, s['fin'][0] * sd, 0)
        for a in 'AB':
            P.piston(f'ram{a}1{q}', f'ram{a}2{q}')
    P.hinge('turbine', (0, 1, 0), s['turbine'])
    for i in range(3):
        P.fk(f'vent{i + 1}', s['vents'][i], 0, 0)
    # right arm and cannon
    P.fk('arm1.R', *s['armR'])
    C = P.d('chest').to_3x3()
    yaw, pitch, roll = s['can']
    aim = rot3(0, 0, yaw) @ rot3(pitch) @ rot3(0, roll, 0)
    q = (C @ aim).to_quaternion().slerp(aim.to_quaternion(), s['canw'])
    P.world('arm2.R', P.pt('arm1.R', m.bones['arm2.R'][0]), q.to_matrix())
    P.piston('ramC1.R', 'ramC2.R')
    P.fk('slide', loc=(0, s['recoil'], 0))
    P.hinge('barrels', (0, 1, 0), s['barrels'])
    P.hinge('drum', (0, 1, 0), s['drum'])
    P.fk('fins1', loc=(0, 0, .075 * s['fins'][0]))
    P.fk('fins2', loc=(0, 0, .075 * s['fins'][1]))
    P.fk('pod', *s['pod'])
    for i in range(6):
        P.fk(f'lid{i + 1}', -s['lids'][i] if i >= 3 else s['lids'][i], 0, 0)
        P.D[f'missile{i + 1}'] = P.d('pod') @ TUBE[i] if s['missiles'][i] is None or s['missiles'][i][0] is None else s['missiles'][i][0]
        P.scale[f'missile{i + 1}'] = 1 if s['missiles'][i] is None else s['missiles'][i][1]
    for i in range(3):
        P.D[f'shell{i + 1}'] = P.d('arm2.R') @ RACK[i] if s['shells'][i] is None else s['shells'][i][0]
        P.scale[f'shell{i + 1}'] = 1 if s['shells'][i] is None else s['shells'][i][1]
    # left arm
    W = (P.d('chest') @ V(*s['wrist'])).lerp(V(*s['wrist']), s['wristw'])
    E = P.limb2('arm1.L', 'arm2.L', WRI, W, C @ V(*s['elbow']))
    P.piston('ramC1.L', 'ramC2.L')
    P.fk('hand.L', *s['hand'])
    for i in range(4):
        for k in range(3):
            P.hinge(f'f{i + 1}{"abc"[k]}', CURL, -s['curl'][k] * (1 + .06 * (i - 1.5) * (k == 0)))
    P.hinge('thumb1', (.2, .3, 1), s['thumb'][0])
    P.hinge('thumb2', (.2, .3, 1), s['thumb'][1])
    # shield and the boom that carries it
    A = P.d('shoulder.L') @ STOW
    if s['shield'] > 0:
        G, t = s['guard'], s['shield']
        h = V(*SH)
        p = (A @ h).lerp(G @ h, t) + V(.30, -.30, .12) * math.sin(math.pi * t)
        q = A.to_quaternion().slerp(G.to_quaternion(), t)
        A = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
    P.D['shield'] = A
    P.limb2('boom1', 'boom2', m.bones['boom2'][1], A @ V(0, SH[1] + .29, SH[2]), P.d('shoulder.L').to_3x3() @ V(.15, .6, 1))
    for i, (q, sd) in enumerate((('L', 1), ('R', -1))):
        P.hinge('wing1' + q, (0, 0, 1), 179 * sd * s['wing1'][i])
        P.hinge('wing2' + q, (0, 0, 1), -179 * sd * s['wing2'][i])
    P.fk('crown', loc=(0, 0, .33 * s['slide'][0]))
    P.fk('skirt', loc=(0, 0, -.33 * s['slide'][1]))
    for e in s['fx']:
        b, pos, R, sc = e(P) if callable(e) else e
        P.world(b, V(*pos), R)
        P.scale[b] = sc


def add(s, k, *d):
    """Add to a channel."""
    s[k] = [a + b for a, b in zip(s[k], d)]


def steam(s, n, bone, p, f, t0, t1, size=1.0, lean=(0, 0, 0)):
    """A plume from a point of a bone: it shoots up, then thins out."""
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        g = float(smoothstep(t, 0, .35))
        w = g * (1 - smoothstep(t, .45, 1)) * size
        s['fx'].append(lambda P: (f'fx_steam{n}', P.pt(bone, p) + V(0, 0, .35 * t * t * size), rot3(*lean), (max(w, .02), (.35 + .85 * t) * size * min(1, g * 1.5), max(w, .02))))


def dust(s, q, f, t0, t1, size=1.0, y=0.0):
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        r = size * (.45 + .85 * (1 - (1 - t) ** 2)) * (1 - .8 * float(smoothstep(t, .7, 1)))
        s['fx'].append(('fx_dust' + q, (s['foot'][q][0], s['foot'][q][1] + y, .02), rot3(0, 0, 40 * (q == '.R')), (r, max(size * .85 * (1 - float(smoothstep(t, .6, 1))) * min(1, t * 4), .02), r)))


def idle(s, f, L):
    w = lambda n=1, p=0.0: math.sin(2 * math.pi * (n * f / L + p)) - math.sin(2 * math.pi * p)
    s['turbine'] = 12 * f
    add(s, 'hips', .014 * w(), .006 * w(2), .020 * w(2, .1), .6 * w(2, .2), .5 * w(), .8 * w(1, .1))
    add(s, 'waist', .5 * w(2), 0, 1.0 * w(1, .15))
    add(s, 'chest', 1.0 * w(2, .35), 0, 1.2 * w(1, .2))
    look = lambda g: pchip(g, {0: 0, 8: 0, 20: 24, 34: 24, 50: -27, 64: -27, 80: 0, 90: 0})
    add(s, 'head', pchip(f, {0: 0, 20: 3, 34: 3, 42: -3, 50: 4, 64: 4, 80: 0, 90: 0}), 0, look(f))
    s['eye'] = .0055 * (look(min(f + 5, L)) - .35 * look(f))
    s['chin'] = [2 * w(2), .5 * look(f)]
    s['vents'] = [pchip(f, {0: 38, 6 + 3 * i: 38, 18 + 3 * i: 84, 30 + 3 * i: 84, 44 + 3 * i: 14, 60 + 3 * i: 14, 78: 38, 90: 38}) for i in range(3)]
    s['flap'] = pchip(f, {0: 0, 34: 0, 40: 42, 56: 42, 64: 0, 90: 0})
    steam(s, 1, 'chest', (.52, .12, 2.52), f, 40, 60, .55, (-14, 12, 0))
    steam(s, 2, 'chest', (-.52, .12, 2.52), f, 42, 62, .55, (-14, -12, 0))
    s['barrels'] = pchip(f, {0: 0, 62: 0, 72: 126, 75: 118, 78: 120, 90: 120})
    s['drum'] = pchip(f, {0: 0, 62: 0, 72: 47, 76: 45, 90: 45})
    s['armR'] = [6 + 1.5 * w(2, .3), 8 + 1.2 * w(), 0]
    s['can'] = [6 + 2.5 * w(1, .1), 4 + 1.5 * w(2, .3), 1.5 * w()]
    add(s, 'wrist', .010 * w(1, .1), .012 * w(2, .1), .014 * w(2, .3))
    k = pchip(f, {0: 0, 12: 0, 20: 1, 27: -.35, 34: 0, 90: 0})  # flexes the fist once
    s['curl'] = [34 + 44 * k, 42 + 42 * k, 30 + 30 * k]
    s['thumb'] = [18 + 26 * k, 26 + 28 * k]
    s['hand'] = [-6 + 4 * k, 8 + 3 * w(1, .1), 6]
    s['shoulder'] = {'.L': [.8 * w(2, .15), 4 + 1.0 * w(2, .3), 0], '.R': [.6 * w(2, .15), -4 - 1.0 * w(2, .3), 0]}
    s['pod'] = [pchip(f, {0: 0, 44: 0, 52: -7, 66: -7, 74: 0, 90: 0}), 0, 0]
    s['fin'] = [4 * w(2, .4), 0]
    s['noz'] = [7 * w(1, .3), -5 * w(1, .1)]
    s['ant'] = [pchip(f, {0: 0, 14: 0, 18: -9, 24: 0, 48: 0, 52: -7, 58: 0, 90: 0})] * 2
    s['tasset'] = {'.L': 14 + 1.5 * w(2, .2), '.R': 14 + 1.5 * w(2, .3)}


FIRE, STOP = 31, 48  # the beam burns between these frames
SALVO = {0: 34, 5: 35.5, 1: 37, 3: 38.5, 2: 40, 4: 41.5}  # missile: launch frame
FLIGHT = 11.0
MUZ = (CX, ELBR[1] - 1.76, CZ)
_start = {}


def launch(i):
    """Where a missile's tube is and points when it leaves."""
    if i not in _start:
        P, s = Pose(m), ready()
        attack(s, SALVO[i], 75, False)
        apply(P, s)
        T = P.d('pod') @ TUBE[i]
        _start[i] = (T @ V(*MS0[i]), T.to_3x3())
    return _start[i]


def flight(i, f):
    """Missile matrix and trail for a frame of its flight."""
    P0, R0 = launch(i)
    a = i * 2.4
    E = V(.55 * math.cos(a), -6.65 + .35 * math.sin(a * 1.7), 1.35 + .45 * math.sin(a))
    d = (R0 @ V((-.34, 0, .34)[i % 3], -1, .10 + .10 * (i // 3))).normalized()
    D = d * (E - P0).dot(d)
    N = E - P0 - D
    u = min(max((f - SALVO[i]) / FLIGHT, 0), 1) ** 1.35
    p = P0 + D * u + N * u * u
    t = (D + N * 2 * u).normalized()
    R = basis(-t, V(0, 0, 1)) @ basis(V(0, 1, 0), V(0, 0, 1)).transposed()
    M = Matrix.Translation(p) @ (R @ rot3(0, 25 * (f - SALVO[i]), 0)).to_4x4() @ Matrix.Translation(-V(*MS0[i]))
    RT = basis(-d, N) @ basis(V(0, 1, 0), V(0, 0, 1)).transposed()
    return M, P0, RT, u, D.length / TL, N.length / TN_, E


def attack(s, f, L, volley=True):
    k = pchip(f, {0: 0, 10: 1, 52: 1, 66: 0, 75: 0})             # braced
    hot = pchip(f, {0: 0, 11: 0, 30: 1, 46: 1, 60: 0, 75: 0})    # cannon spun up
    kick = spike(f, FIRE - 1, FIRE + 3, FIRE + 12) + .45 * pchip(f, {0: 0, 33: 0, 38: 1, 47: 1, 55: 0, 75: 0})
    buzz = math.sin(f * 2.9) * (FIRE <= f <= STOP) + .5 * math.sin(f * 2.3) * float(smoothstep(f, 18, 30)) * (f < FIRE)
    back = pchip(f, {0: 0, FIRE: 0, 34: .15, 40: .29, 47: .34, 75: .34})
    s['turbine'] = 12 * f + pchip(f, {0: 0, 8: 0, 48: 180, 75: 180})
    s['barrels'] = pchip(f, {0: 0, 11: 0, 20: 90, 30: 320, 48: 788, 57: 920, 66: 960, 75: 960})
    s['drum'] = pchip(f, {0: 0, 14: 0, 30: 135, 48: 330, 56: 360, 75: 360})
    # feet: slide back under recoil, then walk home, right foot first
    sR, sL = ramp(f, 57, 65), ramp(f, 64, 73)
    s['foot']['.L'] = [.74 + .06 * k * (1 - sL), -.30 - .16 * pchip(f, {0: 0, 3: 0, 9: 1, 75: 1}) * (1 - sL) + back * (1 - sL), .13 * math.sin(math.pi * ramp(f, 2, 9)) + .16 * math.sin(math.pi * sL), 10 * math.sin(math.pi * sL), 16]
    s['foot']['.R'] = [-.76 - .04 * k * (1 - sR), .22 + back * (1 - sR), .16 * math.sin(math.pi * sR), 10 * math.sin(math.pi * sR), -24]
    grip = pchip(f, {0: 0, 8: 0, 12: 1, 52: 1, 57: 0, 75: 0})
    s['stab'] = {q: .17 * pchip(f, {0: 0, 7: 0, 10: 1, 52: 1, 56: 0, 75: 0}) for q in ('.L', '.R')}
    s['toes'] = {q: 9 * grip for q in ('.L', '.R')}
    mid = (s['foot']['.L'][1] + s['foot']['.R'][1]) / 2 + .04
    crouch = pchip(f, {0: 0, 5: -.05, 11: .17, 26: .19, 30: .22, 34: .12, 40: .17, 50: .15, 62: .04, 75: 0})
    s['hips'] = [-.02 * k + .006 * buzz, .04 + .85 * mid + .10 * k + .08 * kick, -.17 - crouch + .006 * buzz, 4 + 3 * k - 3 * kick, 0, 8 + 4 * k]
    s['waist'] = [2 * k - 3 * kick, 0, -3 + 10 * k - 2 * kick]
    s['chest'] = [4 + 7 * k - 11 * kick + .7 * buzz, -2 * k, -5 + 11 * k - 6 * kick]
    turn = s['hips'][5] + s['waist'][2] + s['chest'][2]
    s['head'] = [-5 - 4 * k + 9 * kick, 2 * k, 4 - (turn - 4) * .75 * k]
    s['eye'] = .03 * k
    s['chin'] = [-4 * k, 0]
    s['shoulder'] = {'.L': [6 * k, 4 - 8 * k + 5 * kick, 0], '.R': [-6 * k + 9 * kick, -4 + 2 * k, 0]}
    s['armR'] = [6 - 22 * k + 20 * kick, 8 + 2 * k, 0]
    s['can'] = [6 + 6.5 * k, 4 - 1.2 * k, 5 * hot * math.sin(f * 1.1) * .3]
    s['canw'] = float(smoothstep(f, 1, 11)) * (1 - float(smoothstep(f, 54, 68)))
    s['recoil'] = .20 * spike(f, FIRE - 1, FIRE + 1, FIRE + 6) + (.085 + .035 * math.sin(f * 2.1)) * pchip(f, {0: 0, 33: 0, 36: 1, 47: 1, 53: 0, 75: 0}) - .04 * spike(f, 14, 27, 30)
    s['chinrec'] = 0.0
    s['fins'] = [pchip(f, {0: 0, 12: 0, 18: 1, 58: 1, 68: 0, 75: 0}), pchip(f, {0: 0, 15: 0, 21: 1, 60: 1, 70: 0, 75: 0})]
    s['vents'] = [pchip(f, {0: 38, 6 + i: 38, 14 + i: 86, 50: 86, 66 + i: 38, 75: 38}) for i in range(3)]
    s['flap'] = pchip(f, {0: 0, 44: 0, 48: 48, 62: 48, 70: 0, 75: 0})
    s['fin'] = [-13 * k + 10 * kick, 0]
    s['noz'] = [-10 * k + 12 * kick, 8 * k - 10 * kick]
    s['ant'] = [-10 * k + 16 * kick] * 2
    s['tasset'] = {'.L': 14 + 8 * k + 6 * kick, '.R': 14 + 8 * k + 6 * kick}
    s['pod'] = [-13 * k - 5 * kick, 0, 0]
    s['lids'] = [118 * pchip(f, {0: 0, 8 + i: 0, 13 + i: 1.07, 15 + i: 1, 57 + i: 1, 64 + i: 0, 75: 0}) for i in (0, 2, 4, 1, 3, 5)]
    # left arm swings out for balance
    b = pchip(f, {0: 0, 11: 1, 30: 1, 36: 1.25, 50: 1, 66: 0, 75: 0})
    s['wrist'] = [1.17 + .36 * b, -.34 - .22 * b, 1.52 + .02 * b]
    s['curl'] = [34 - 22 * b, 42 - 18 * b, 30 - 8 * b]
    s['thumb'] = [18 - 14 * b, 26 - 12 * b]
    s['hand'] = [-6 - 16 * b, 8, 6 + 10 * b]
    for q in ('.L', '.R'):
        dust(s, q, f, 8, 18, .75)
        dust(s, q, f, FIRE + 1, 48, 1.0, -.10)
    dust(s, '.R', f, 63, 73, .7)
    # the cannon's light
    aim = lambda P: P.d('slide').to_3x3()
    ahead = lambda P, y: P.pt('slide', V(*MUZ) + V(0, -y, 0))
    roll = lambda a: rot3(0, a, 0)
    fx = s['fx'].append
    if 12 <= f < FIRE + 1:
        for q in range(2):
            c = ((f - 12) / 7 + q * .5) % 1
            if f - 12 > 3.5 * q and f < FIRE:
                z = (1.25 - 1.05 * c) * (.6 + .4 * float(smoothstep(f, 12, 22)))
                fx(lambda P, q=q, z=z: (f'fx_conv{q + 1}', ahead(P, .16), aim(P) @ roll(17 * f + 60 * q), (z, z, z)))
        o = pchip(f, {12: .02, 16: .28, 24: .75, 28: 1.08, 30: .62, 32: .1}) * (1 + .07 * math.sin(f * 2.4))
        fx(lambda P: ('fx_orb', ahead(P, .16), aim(P) @ roll(23 * f), (o, o, o)))
    if FIRE <= f <= STOP + 3:
        wide = pchip(f, {FIRE: .55, 32: 1.35, 34: 1.12, 37: 1.0, 46: 1.0, 48: .62, 50: .22, 51: .04}) * (1 + .07 * math.sin(f * 2.6))
        far = {FIRE: .30, FIRE + 1: .72}.get(f, 1.0)

        def beam(P, n, w, a):
            p, R = ahead(P, .02), aim(P)
            d = R @ V(0, -1, 0)
            return (n, p, R @ roll(a), (w, far * (p.y + 6.7) / -d.y / BL, w))
        fx(lambda P: beam(P, 'fx_beam', wide, 0))
        fx(lambda P: beam(P, 'fx_sheath', wide * (1 + .1 * math.sin(f * 1.7)), 31 * f))
        fx(lambda P: beam(P, 'fx_helix', wide * (1.05 + .12 * math.sin(f * 1.3)), 38 * f))
        z = min(1, wide) * (1.12 if f % 2 else .92) * (1.35 if f in (31, 32, 33) else 1)
        fx(lambda P: ('fx_muz', ahead(P, .03), aim(P) @ roll(22.5 * f), (z, z, z)))
    end = lambda P: ahead(P, .02) + (aim(P) @ V(0, -1, 0)) * ((ahead(P, .02).y + 6.7) / -(aim(P) @ V(0, -1, 0)).y)
    if FIRE + 1 < f < STOP + 3:
        z = pchip(f, {33: 1.25, 35: 1.0, 47: .95, 50: .3, 51: .05}) * (1.08 if f % 2 else .93)
        fx(lambda P: ('fx_hit', end(P), rot3(0, 47 * f, 0), (z, z, z)))
        c = (f - 33) % 8 / 7
        if f < 49:
            fx(lambda P: ('fx_hitring', end(P) + V(0, .15 + .5 * c, 0), rot3(-25, 0, 0) @ roll(20 * (f // 8)), (.35 + 1.15 * c ** .7,) * 3))
    if not volley:
        return
    boom = {}
    for i, t0 in SALVO.items():
        if f < t0 or f >= 71:
            continue
        M, P0, RT, u, ax, az, E = flight(i, f)
        if f < t0 + FLIGHT:
            s['missiles'][i] = (M, 1)
        else:
            s['missiles'][i] = (None, HIDDEN)
        t = f - t0 - FLIGHT
        w = 1 - .97 * float(smoothstep(t, -2.5, 5.5))
        if u > .02 and t < 5.5:
            fx((f'fx_trail{i + 1}', P0, RT, (w * u ** .5, max(u, .02) * ax, max(u * u, .003) * az)))
        n = list(SALVO).index(i)
        if 0 <= t < 5.5:
            boom[n % 3] = (E, t, n)
    for n, (E, t, a) in boom.items():
        z = pchip(t, {0: .45, 1: 1.05, 2: 1.2, 3.5: .85, 5.5: .05})
        fx((f'fx_boom{n + 1}', E, rot3(40 * a, 0, 70 * a + 12 * t), (z, z, z)))
    if 45 < f < 74:
        t = (f - 45) / 29
        z = 1.35 * float(smoothstep(t, 0, .35)) * (1 - float(smoothstep(t, .55, 1)))
        fx(('fx_smoke', (0, -6.65, 1.15 + 1.1 * t), rot3(0, 0, 50 * t), (max(z, .02),) * 3))
    # spent shells
    for i, t0 in enumerate((35, 40, 45)):
        t = f - t0
        if 0 <= t < 24:
            p0 = V(-1.22, .52, 1.42) + V(0, back, 0)
            v0, g = V(-.075 - .012 * i, .012 + .012 * i, .10), .0125
            land = (v0.z + math.sqrt(v0.z ** 2 + 2 * g * (p0.z - .04))) / g
            if t < land:
                p, a = p0 + v0 * t - V(0, 0, g / 2 * t * t), 33 * t
            else:
                r = t - land
                p = p0 + v0 * land + V(v0.x, v0.y, 0) * .5 * min(r, 7)
                p.z, a = .04 + .16 * abs(math.sin(min(r, 7) / 7 * math.pi)), 33 * land + 12 * min(r, 7)
            z = 1 - float(smoothstep(t, 20, 23.5))
            s['shells'][i] = (Matrix.Translation(p) @ rot3(a, 20 * i, 35 + 40 * i).to_4x4() @ Matrix.Translation(-V(*SHELL0[i])), max(z, .05))
    steam(s, 1, 'arm2.R', (CX, -.32, CZ + .36), f, 49, 66, 1.0, (-10, 0, 0))
    steam(s, 2, 'arm2.R', (CX, .02, CZ + .36), f, 51, 69, .95, (-18, 0, 0))
    steam(s, 3, 'chest', (.52, .12, 2.52), f, 48, 65, .9, (-20, 16, 0))
    steam(s, 4, 'chest', (-.52, .12, 2.52), f, 50, 67, .9, (-20, -16, 0))


BLOW = 33  # the frame the rival's blow lands


def defend(s, f, L):
    k = pchip(f, {0: 0, 8: 1, 53: 1, 64: 0, 65: 0})
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 12)
    ring_ = jolt(f, BLOW, 4.5, 5.0)
    push = .17 * pchip(f, {0: 0, BLOW: 0, BLOW + 4: .8, BLOW + 9: 1, 54: 1, 64: 0, 65: 0})
    s['turbine'] = 12 * f + pchip(f, {0: 0, 5: 0, 60: 300, 65: 300})
    stepL, outL = ramp(f, 1, 8), ramp(f, 55, 64)
    s['foot']['.L'] = [.74 + .14 * (stepL - outL), -.30 - .34 * (stepL - outL) + push, .14 * math.sin(math.pi * stepL) + .12 * math.sin(math.pi * outL), 0, 16 - 8 * (stepL - outL)]
    s['foot']['.R'] = [-.76 - .06 * k, .22 + .16 * k + push, .05 * math.sin(math.pi * ramp(f, 2, 8)) + .08 * math.sin(math.pi * ramp(f, 54, 63)), 0, -24 - 8 * k]
    s['stab'] = {q: .17 * pchip(f, {0: 0, 8: 0, 11: 1, 51: 1, 54: 0, 65: 0}) for q in ('.L', '.R')}
    s['toes'] = {q: 10 * pchip(f, {0: 0, 8: 0, 12: 1, 50: 1, 54: 0, 65: 0}) for q in ('.L', '.R')}
    s['hips'] = [.06 * k, .04 - .02 * k + push + .05 * hit, -.17 - .24 * k - .05 * hit - .02 * ring_, 4 + 5 * k, 0, 8 - 14 * k]
    s['waist'] = [6 * k, 0, -3 - 12 * k]
    s['chest'] = [4 + 6 * k - 7 * hit + 2 * ring_, 3 * k, -5 - 11 * k + 3 * ring_]
    s['head'] = [-5 - 14 * k + 6 * hit, 0, 4 + 24 * k]
    s['shoulder'] = {'.L': [-10 * k, 4 + 6 * k, 0], '.R': [8 * k, -4 + 3 * k, 0]}
    s['armR'] = [6 + 16 * k, 8 + 6 * k, 0]
    s['can'] = [6 + 6 * k, 4 - 10 * k, 0]
    s['wrist'] = [1.17 - .33 * k, -.34 - .47 * k + .06 * hit, 1.52 + .06 * k]
    s['elbow'] = [.9 + .6 * k, .5, -.5 - .3 * k]
    s['curl'] = [34 + 40 * k, 42 + 44 * k, 30 + 32 * k]
    s['thumb'] = [18 + 26 * k, 26 + 26 * k]
    s['vents'] = [pchip(f, {0: 38, 2 + 2 * i: 38, 9 + 2 * i: 4, 50: 4, 62: 38, 65: 38}) for i in range(3)]
    s['fin'] = [18 * k - 8 * hit, 0]
    s['noz'] = [12 * k, -10 * k]
    s['ant'] = [-20 * k + 14 * hit] * 2
    s['tasset'] = {'.L': 14 + 14 * k, '.R': 14 + 12 * k}
    s['pod'] = [6 * k - 4 * ring_, 0, 0]
    # shield bank: swings round, then opens plate by plate; folds in the opposite order
    s['shield'] = float(smoothstep(f, 1, 12)) * (1 - float(smoothstep(f, 54, 64.5)))
    at_ = V(.14, -1.30 + push + .10 * hit, 1.36 - .03 * hit)
    s['guard'] = Matrix.Translation(at_) @ rot3(-17 + 8 * hit - 2 * ring_, 0, 1.5 * ring_).to_4x4() @ Matrix.Translation(-V(*SH))
    s['wing1'] = [1 - ramp(f, 9 + 2 * i, 15 + 2 * i) + ramp(f, 53 - i, 59 - i) for i in range(2)]
    s['wing2'] = [1 - ramp(f, 13 + 2 * i, 19 + 2 * i) + ramp(f, 50 - i, 56 - i) for i in range(2)]
    s['slide'] = [ramp(f, 17, 22) - ramp(f, 48, 52), ramp(f, 18, 23) - ramp(f, 48, 52)]
    for q in ('.L', '.R'):
        dust(s, q, f, 8, 18, .8)
        dust(s, q, f, BLOW, 47, 1.0, -.05)
    fx = s['fx'].append
    # barrier: from the middle outwards, tile by tile
    for i, (n, p, R, ring_n) in enumerate(HEX):
        on = 15 + (0 if ring_n == 0 else 1.5 + .8 * (i - 1) if ring_n == 1 else 6.5 + 1.0 * (i - 7))
        off = 47 + 1.2 * (2 - ring_n)
        if on < f < off + 3:
            z = pchip(f, {on: .05, on + 2: 1.10, on + 4: .97, off: .97, off + 3: .03})
            wave = spike(f, BLOW + ring_n * 1.5, BLOW + 1.5 + ring_n * 1.5, BLOW + 7 + ring_n * 1.5)
            fx((n, p + V(0, push, 0) + R @ V(0, .20 * wave, 0), R, (z * (1 - .07 * wave), z, z * (1 - .07 * wave))))
    c = HC + HAX @ V(.10, -HR - .05, .10) + V(0, push, 0)
    if BLOW - 1 <= f < BLOW + 8:
        z = pchip(f, {BLOW - 1: .4, BLOW: 1.7, BLOW + 2: 1.35, BLOW + 8: .05})
        fx(('fx_flash', c, HAX @ rot3(0, 31 * f, 0), (z, z, z)))
    if BLOW <= f < BLOW + 9:
        z = .25 + 1.35 * ((f - BLOW) / 9) ** .7
        fx(('fx_ripple', c, HAX, (z, 1, z)))
    steam(s, 3, 'chest', (.52, .12, 2.52), f, BLOW + 4, BLOW + 20, .6, (-20, 16, 0))
    steam(s, 4, 'chest', (-.52, .12, 2.52), f, BLOW + 5, BLOW + 21, .6, (-20, -16, 0))


def summon(s, f, L):
    """It arrives folded, powers up, stands, opens every hatch, stamps and shuts them. Every channel ends where idle begins."""
    k = pchip(f, {0: 1, 9: 1, 25: -.06, 31: 0, L: 0})                    # folded up
    up = pchip(f, {0: 0, 20: 0, 28: 1, 39: 1, 50: 0, L: 0})              # everything open
    wake = pchip(f, {0: 1, 12: 1, 21: 0, L: 0})                          # head down
    stamp = spike(f, 35, 37, 47)
    s['turbine'] = pchip(f, {0: 0, 3: 0, 30: 600, L: 1080})
    s['barrels'] = pchip(f, {0: 0, 17: 0, 30: 420, 46: 720, L: 720})
    step = ramp(f, 28, 36)
    lift = math.sin(math.pi * step)
    s['foot']['.L'] = [.74 - .06 * (1 - step), -.30 + .16 * (1 - step), .20 * lift, 8 * lift, 16]
    s['hips'] = [-.05 * lift, .04 + .02 * k, -.17 - .27 * k - .06 * stamp + .02 * up, 4 + 9 * k + 2 * stamp, 0, 8 - 6 * k]
    s['waist'] = [7 * k, 0, -3 + 3 * k]
    s['chest'] = [4 + 13 * k - 8 * up + 5 * stamp, 0, -5 + 5 * k]
    s['head'] = [-5 + 24 * wake - 6 * up, 0, 4 - 4 * k]
    s['eye'] = .03 * spike(f, 13, 17, 22) - .03 * spike(f, 20, 24, 29)
    s['shoulder'] = {'.L': [-6 * k, 4 + 9 * k - 7 * up, 0], '.R': [-6 * k, -4 - 9 * k + 7 * up, 0]}
    s['armR'] = [6 + 14 * k - 8 * up, 8 + 4 * k, 0]
    s['can'] = [6 + 8 * k, 4 + 16 * k - 16 * up, 0]
    s['wrist'] = [1.17 - .10 * k + .22 * up, -.34 - .08 * k - .04 * up, 1.52 - .10 * k + .06 * up]
    s['curl'] = [34 + 40 * k - 20 * up, 42 + 40 * k - 20 * up, 30 + 30 * k - 14 * up]
    s['thumb'] = [18 + 24 * k - 10 * up, 26 + 24 * k - 10 * up]
    s['vents'] = [pchip(f, {0: 4, 11 + 2 * i: 4, 19 + 2 * i: 86, 40: 86, 52: 38, L: 38}) for i in range(3)]
    s['flap'] = pchip(f, {0: 0, 21: 0, 27: 52, 40: 52, 48: 0, L: 0})
    s['fins'] = [pchip(f, {0: 0, 22 + 2 * i: 0, 28 + 2 * i: 1, 40: 1, 50: 0, L: 0}) for i in range(2)]
    s['fin'] = [34 * k - 14 * up, 0]
    s['noz'] = [16 * k - 12 * up, -12 * k + 10 * up]
    s['ant'] = [-26 * wake + 8 * up] * 2
    s['tasset'] = {q: 14 + 12 * k + 6 * stamp for q in ('.L', '.R')}
    s['pod'] = [12 * k - 12 * up, 0, 0]
    s['lids'] = [118 * pchip(f, {0: 0, 20 + i: 0, 25 + i: 1.07, 27 + i: 1, 38 + i: 1, 45 + i: 0, L: 0}) for i in (0, 2, 4, 1, 3, 5)]
    dust(s, '.R', f, 1, 14, .9)
    dust(s, '.L', f, 35, 50, 1.1)
    steam(s, 1, 'chest', (.52, .12, 2.52), f, 22, 40, .9, (-20, 16, 0))
    steam(s, 2, 'chest', (-.52, .12, 2.52), f, 24, 42, .9, (-20, -16, 0))
    steam(s, 3, 'arm2.R', (CX, -.32, CZ + .36), f, 29, 46, .8, (-10, 0, 0))


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 90, {}, loop=True)
m.clip('attack', 75, {}, hit=33)
m.clip('defend', 65, {}, guard=(14, 50))
m.clip('summon', 57, {})

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        k = g.w[1][0].split('.')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1])[:60])
    m.finish(ao=.16 if '--draft' not in sys.argv else 0, card=dict(clip='attack', frame=36, yaw=33, pitch=8, zoom=1.3, shift=(-.075, -.01)))

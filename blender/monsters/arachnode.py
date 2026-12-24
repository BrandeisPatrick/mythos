"""Arachnode, Rail Walker: a six-legged walking gun in black and graphite armour, with a few white marks and crimson light.

Nothing here is soft: every shell, ram, lens and rail rides on one bone. The body is a few big `form`s: smooth closed shells through
rounded cross-sections, with engraved lines, channels for the light and borders between two tones pressed into the surface
itself, so that there are no plates and no gaps. `Mech` writes the clips itself, one key a frame: the six legs and their rams
are solved from where the feet stand. (`Shell` and `Mech` come from ignis07.)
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

RED = 'glow:#ff1f3c'

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even paint, no pattern at all

# dark, middle, light, material, surface
PAL = {  # Tech is the colourless deck: a black machine, colour only in its light; what lies between the shells is a middle grey
    'O': ('#0d0f13', '#20242b', '#4a515d', 'bone', ('gloss', 1, .5)),   # black shells
    'W': ('#2b2f37', '#525864', '#8e95a3', 'bone', ('gloss', 1, .5)),   # graphite shells
    'P': ('#c4c8d0', '#eef1f5', '#ffffff', 'bone', ('gloss', 1, .5)),   # small white marks
    'G': ('#33373f', '#5b616d', '#979eab', 'metal', ('gloss', 1, .5)),  # brushed frame
    'R': ('#272a31', '#3d424c', '#5d6470', 'skin', ('gloss', 1, .5)),   # matt rubber
    'D': ('#0c0e12', '#15181d', '#272b33', 'bone', ('gloss', 1, .5)),   # lettering
    'V': ('#07080b', '#12141a', '#2d323c', 'gem', ('gloss', 1, .5)),    # the glass of the visor
    'S': ('#868b96', '#d2d6de', '#ffffff', 'metal', ('gloss', 1, .5)),  # polished rod
    'C': ('#1b1d23', '#31353d', '#565c68', 'skin', ('gloss', 1, .5)),   # power cable
    'T': ('#d0001c', '#ea0626', '#ff1a38', RED, None),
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


def ngon(r, n=6, x=0.0, z=0.0, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + math.radians(a0)
    return np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1)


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


def slab(poly, t, key='G', b=.008, sharp=55):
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


def box(sx, sy, sz, key='G', b=.012, r=0.0):
    return slab(rect(sx, sz, r), sy, key, b)


def lat(prof, seg=24, key='G', smooth=1):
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


def hose(pts, r, key='C', rib=.05, sides=10, res=10):
    """Thick, evenly ribbed hose with a collar at each end. Returns [hose, collar, collar]."""
    p = spline(pts, res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(6, int(d[-1] / rib) * 2)
    p = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, k]) for k in range(3)], 1)
    g = paint(tube(p, [r if i % 2 else r * .84 for i in range(n)], sides=sides, res=1, cap='none', sharp=180), key)
    g.hose = np.linspace(0, 1, n)
    return [g] + [lat([(0, -.02), (r * 1.25, -.02), (r * 1.35, -.01), (r * 1.35, .04), (r * 1.2, .05), (0, .05)], 14, 'G').aim(a, b - a, (.2, -1, .3))
                  for a, b in ((p[0], p[2]), (p[-1], p[-3]))]


GLYPH = {'0': [(0, 0, 1, 7), (4, 0, 5, 7), (1, 0, 4, 1), (1, 6, 4, 7)], '6': [(0, 0, 1, 7), (1, 6, 5, 7), (1, 0, 5, 1), (1, 3, 5, 4), (4, 1, 5, 3)]}


def text(s, size=.1):
    """Lettering, `size` tall, centred on (0, 0): rectangles that touch but never overlap."""
    u, w = size / 7, len(s) * 6.4 - 1.4
    return [np.array([(x + i * 6.4 - w / 2, z - 3.5) for x, z in ((a, b), (c, b), (c, d), (a, d))]) * u for i, k in enumerate(s) for a, b, c, d in GLYPH[k]]


def flatmark(polys, h, key='D'):
    """Lettering on a flat panel at height h."""
    return [paint(Geo([(x, -h - .003, z) for x, z in ccw(q)], [(0, 1, 2, 3)], sharp=180), key) for q in polys]


def lamp(w, hh, x=0, z=0, h=0.0, key='T'):
    """A light in a round-ended dark frame."""
    return [pan(rect(w + .024, hh + .024, hh * .5 + .01, x, z), [(0, h + .006), (.004, h + .010)], 'G', -h + .003),
            pan(rect(w, hh, hh * .45, x, z), [(0, h + .013)], key, -h)]


def wheel(r, t, side=1, cap='O', hub='W', x=0, y=0, z=0):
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
        def graded(q):
            """No wide column right beside a narrow one: the rounding for the pictures would fold there."""
            q = list(q)
            i = 0
            while i < len(q) - 1:
                near = [q[j + 1] - q[j] for j in (i - 1, i + 1) if 0 <= j < len(q) - 1]
                if near and q[i + 1] - q[i] > 2.7 * min(near):
                    q.insert(i + 1, (q[i] + q[i + 1]) / 2)
                    i = max(i - 2, 0)
                else:
                    i += 1
            return np.array(q)
        if min(Lu, Lk) > .06:
            sn, tn = graded(sn), graded(tn)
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
        g = paint(Geo(np.vstack(v), f, sharp=180), key, s.ax, lo=s.lo, hi=s.hi)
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

    def vent(s, u0, u1, k0, k1, n=4, key='G', glow='T', h=.016, sym=False):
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
            put(s.bone, paint(Geo(Q + N * (h + .006), [(0, 1, 2, 3)]), key), s.T, s.mirror)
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


m = Mech('arachnode', 'Arachnode, Rail Walker', deck='Tech', attribute='EARTH', type='Machine', level=5, atk=2100, defense=2300,
         accent='#ff2a45', range='ranged', lore='It crossed the desert in nine nights and left no track but six small rings in the sand. '
         'On the tenth morning a tower was missing, and the thunder arrived an hour later.')

# ---------------------------------------------------------------- skeleton (rest = standing, gun level)

B = m.bone
ZH, GZ = 1.16, 1.99                    # middle of the hull, axis of the gun
B('root', (0, 0, 0), (0, 0, .25))
B('hull', (0, 0, ZH), (0, 0, ZH + .3), 'root')
NECK = (0, -.92, 1.12)
B('head', NECK, (0, -1.3, 1.12), 'hull')
B('fang.L', (.15, -1.36, 1.02), (.12, -1.6, .92), 'head')
TUR = (0, .12, 1.60)
B('turret', TUR, (0, .12, 1.8), 'hull')
PIV = (0, .16, GZ)
B('gun', PIV, (0, -.2, GZ), 'turret')
B('slide', (0, .1, GZ), (0, -.3, GZ), 'gun')
RAILY = -.26
B('rail.L', (.10, RAILY, GZ), (.10, -1.6, GZ), 'slide')
SPA, SPC = (0, .93, 1.24), (0, 1.36, 1.44)
B('boom', SPA, SPC, 'hull')
B('spool', SPC, (.2, SPC[1], SPC[2]), 'boom')
LEGS = ('a', 'b', 'c')                 # front, middle, rear
HIPS = {'a': (.56, -.56, 1.13), 'b': (.74, .06, 1.13), 'c': (.58, .64, 1.13)}
DIR = {'a': -46.0, 'b': 0.0, 'c': 45.0}
COXA, FEM, TIB = .17, (.42, .56), (.34, 1.50)  # out and up of the thigh, out and down of the shin
ANK = 1.13 + .06 + FEM[1] - TIB[1]
LEG = {}
for n in LEGS:
    a = math.radians(DIR[n])
    d = np.array([math.cos(a), math.sin(a), 0])
    h = np.array(HIPS[n], float)
    p0 = h + d * COXA + (0, 0, .06)
    p1 = p0 + d * FEM[0] + (0, 0, FEM[1])
    p2 = p1 + d * TIB[0] - (0, 0, TIB[1])
    LEG[n] = (h, p0, p1, p2, d)
    B(f'cox_{n}.L', h, p0, 'hull')
    B(f'fem_{n}.L', p0, p1, f'cox_{n}.L')
    B(f'tib_{n}.L', p1, p2, f'fem_{n}.L')
    B(f'foot_{n}.L', p2, p2 + d * .2, f'tib_{n}.L')
TF = lambda n: limb(LEG[n][1], LEG[n][2], tuple(-LEG[n][4] + (0, 0, .2)))      # front = upper side
TT = lambda n: limb(LEG[n][3], LEG[n][2], tuple(LEG[n][4]))
LF, LT = float(np.hypot(*FEM)), float(np.hypot(*TIB))
for n in LEGS:
    for b, T, p, q in ((f'ram1_{n}.L', TF(n), (0, .125, .20), (0, .125, .5)), (f'ram2_{n}.L', TT(n), (0, .10, LT - .44), (0, .10, LT - .2))):
        B(b, tuple((T @ (*p, 1))[:3]), tuple((T @ (*q, 1))[:3]), ('fem_' if '1' in b else 'tib_') + n + '.L')
m.mirror_bones()

# ---------------------------------------------------------------- big smooth forms

def rl(prof, seg=36, key='G', res=4):
    """A turned part with a flowing outline: no edge anywhere."""
    big = max(q[0] for q in prof)
    g = lat(prof, min(seg, 12 if big < .03 else 18 if big < .06 else 22 if big < .14 else 28 if big < .25 else 40), key, 1 if big < .05 or len(prof) > 7 else min(res, 2))
    g.sharp = 180
    return g


def form(S, key, us=(), ks=(), nu=44, nk=26, ukeys=None, kkeys=None, put_=True, ends=(.25, .60, .90)):
    """The whole skin of a Shell in one piece. Lines are pressed into it: (place, width, depth, bend, window).

    us run along the form at u = place, ks round it at k = place. bend(u) shifts a k line; window = (from, to) in the other
    coordinate. ukeys / kkeys: the tones between the lines, one more than there are lines, in order.
    """
    prof = ((-1, 0), (-.38, 1), (.38, 1), (1, 0))

    def nodes(lo, hi, n, lines, closed):
        base = np.linspace(lo, hi, n + 1)[:-1] if closed else np.linspace(lo, hi, n + 1)
        gap = (hi - lo) / n
        o = [(q, 0.0, 0.0, -1) for q in base if all(abs(q - l[0]) > gap * .55 for l in lines)]
        for i, l in enumerate(lines):
            o += [(l[0], a * l[1] / 2, d * l[2], i) for a, d in prof]
        return sorted(o, key=lambda q: (q[0], q[1]))
    us, ks = sorted(us, key=lambda l: l[0]), sorted(ks, key=lambda l: l[0])
    N_ = S.n
    un = nodes(-4, 4, nu, us, True)
    kn = nodes(0, N_, nk, ks, False)
    kn = [(-q, 0.0, 0.0, -1) for q in ends[::-1]] + kn + [(N_ + q, 0.0, 0.0, -1) for q in ends]
    U0, K0 = np.array([q[0] for q in un]), np.array([q[0] for q in kn])
    U, K = np.meshgrid(U0, K0)
    # bent k lines take the grid lines between them along
    if any(l[3] for l in ks if len(l) > 3):
        for j in range(len(U0)):
            xp = [0] + [l[0] for l in ks] + [N_]
            fp = [0] + [(l[3](U0[j]) if len(l) > 3 and l[3] else 0) for l in ks] + [0]
            K[:, j] += np.interp(K0, xp, fp)
    ou, ok = np.array([q[1] for q in un]), np.array([q[1] for q in kn])
    for j in np.nonzero(ou)[0]:
        U[:, j] += ou[j] / np.maximum(S.speed(U[:, j], np.clip(K[:, j], 0, N_), 'u'), .10)
    for i in np.nonzero(ok)[0]:
        K[i] += ok[i] / np.maximum(S.speed(U[i], K[i], 'k'), .05)
    win = lambda x, w: smoothstep(x, w[0], w[0] + .25) * smoothstep(-x, -w[1], -w[1] + .25) if w else 1.0
    D = np.zeros_like(U)
    for j, q in enumerate(un):
        if q[3] >= 0:
            D[:, j] = np.maximum(D[:, j], q[2] * win(K[:, j], us[q[3]][4] if len(us[q[3]]) > 4 else (-.2, N_ + .2)))
    for i, q in enumerate(kn):
        if q[3] >= 0:
            D[i] = np.maximum(D[i], q[2] * win(U[i], ks[q[3]][4] if len(ks[q[3]]) > 4 else None))
    P, N = S.point(U, K, normal=True)
    P = P - N * D[..., None]
    a, b = P.shape[:2]
    v = np.vstack([P.reshape(-1, 3), P[0].mean(0), P[-1].mean(0)])
    part = {}
    ku = [sum((U0[j], ou[j]) >= (l[0], 0) for l in us) for j in range(b)]
    kk = [sum((K0[i], ok[i]) >= (l[0], 0) for l in ks) for i in range(a)]
    name = lambda i, j: (ukeys[ku[j] % len(ukeys)] if ukeys else kkeys[kk[i]] if kkeys else key)
    for i in range(a - 1):
        for j in range(b):
            j2 = (j + 1) % b
            part.setdefault(name(i, j), []).append((i * b + j, i * b + j2, (i + 1) * b + j2, (i + 1) * b + j))
    for j in range(b):
        j2 = (j + 1) % b
        part.setdefault(name(0, j), []).append((a * b, j2, j))
        part.setdefault(name(a - 1, j), []).append((a * b + 1, (a - 1) * b + j, (a - 1) * b + j2))
    out_ = []
    for k, f in part.items():
        used = np.unique(np.concatenate([np.array(q) for q in f]))
        idx = np.zeros(len(v), int)
        idx[used] = np.arange(len(used))
        g = paint(Geo(v[used], [tuple(idx[x] for x in q) for q in f], sharp=180), k, S.ax, lo=S.lo, hi=S.hi)
        dd = np.append(D.ravel(), [0, 0])[used]
        g.col[:, :3] *= (1 - .32 * np.clip(dd / .008, 0, 1))[:, None]
        out_.append(g)
        if put_:
            put(S.bone, g, S.T, S.mirror)
    return out_


def light(S, u, k0, k1, w=.022, h=-.003):
    """A line of light lying in its channel, along the form."""
    S.strip(w, u=u, k=(k0, k1), h=h, deep=.012)


def bolts(S, u, k, r=.016, d=.034, sym=True):
    """Two round bolts side by side."""
    for sg in ((1, -1) if sym else (1,)):
        for x in (-d, d):
            S.on(u * sg, k, out(rl([(r * 1.05, -.006), (r * .9, .007), (0, .010)], 9, 'S', 1), x=x))


# ---------------------------------------------------------------- hull: one domed back on one rim

FWD = lambda z=ZH, x=0.0, y=0.0: at((x, y, z), (0, -1, 0), (0, 0, 1))   # local z = forward, local front = up
H = FWD()
belly = Shell('hull', [(-.98, .34, -.10, .14, 0, 2.3), (-.55, .60, -.16, .27, 0, 2.3), (.0, .70, -.18, .30, 0, 2.3), (.5, .60, -.16, .26, 0, 2.3), (.92, .34, -.10, .15, 0, 2.3)], H, core=None, shade=(1, .32, -.1))
form(belly, 'R', ks=[(1.0, .03, .010), (3.0, .03, .010)], nu=22, nk=6)
rim = Shell('hull', [(-1.08, .42, -.11, .08, 0, 2.2), (-.78, .75, -.145, .11, 0, 2.2), (-.30, .955, -.165, .12, 0, 2.2), (.18, .975, -.165, .12, 0, 2.2), (.62, .80, -.145, .11, 0, 2.2), (1.02, .46, -.10, .08, 0, 2.2)],
            H, core=None, shade=(1, .14, -.16), dome=(.07, .07))
form(rim, 'W', us=[(2.0, .024, .008), (-2.0, .024, .008)], nu=32, nk=9)
for k in (.75, 2.05, 2.95, 4.25):
    bolts(rim, 1.45, k)
dome = Shell('hull', [(-.98, .36, -.18, .05, 0, 2.05), (-.74, .61, -.305, .05, 0, 2.05), (-.34, .78, -.425, .05, 0, 2.05), (.10, .81, -.46, .05, 0, 2.05), (.52, .68, -.385, .05, 0, 2.05), (.92, .40, -.24, .05, 0, 2.05)],
             H, core=None, shade=(1, .16, -.48), dome=(.08, .08))
CH = .046  # width of a channel of light
form(dome, 'O', us=[(sg * u, CH, .016, None, (.05, 4.95)) for u in (.54, 1.50) for sg in (1, -1)], ks=[(1.30, .028, .009, lambda u: -.20 * math.cos(u * math.pi / 4)), (3.70, .028, .009, lambda u: -.20 * math.cos(u * math.pi / 4))],
     nu=32, nk=20, ukeys=['O', 'O', 'W', 'O', 'O'])
for sg in (1, -1):
    light(dome, .54 * sg, .22, 4.78)
    light(dome, 1.50 * sg, .22, 4.78)
for sg in (1, -1):  # exhausts at the tail
    T = at((.33 * sg, .93, 1.13), (.12 * sg, 1, .16), (0, 0, 1))
    put('hull', [rl([(.085, -.08), (.105, .04), (.122, .13), (.118, .19), (.100, .212), (.082, .20), (.076, .12), (0, .10)], 30, 'G', 5), rl([(.070, .125), (.05, .135), (0, .14)], 20, 'T')], T)

# ---------------------------------------------------------------- head: one skull, one sheet of glass, one brow

HF = FWD(NECK[2], y=NECK[1])
put('hull', [rl([(.17, -.12), (.190, -.02), (.182, .03), (.15, .05)], 32, 'R')], FWD(NECK[2], y=-.90))
hd = Shell('head', [(.00, .18, -.14, .11, 0, 2.15), (.15, .32, -.235, .14, 0, 2.15), (.36, .375, -.24, .155, 0, 2.15), (.58, .30, -.16, .125, 0, 2.15), (.72, .17, -.065, .085, 0, 2.15)],
           HF, core=None, shade=(1, .15, -.25), dome=(.03, .06))
VS = lambda u: .62 * smoothstep(abs(u), 1.5, 3.0) * 2.6
form(hd, 'O', ks=[(2.05, .040, .014, VS)], us=[(0, CH * .9, .012, None, (.2, 1.75))], nu=46, nk=15, ends=(.14, .30, .48, .66, .82, .95), kkeys=['O', 'V'])
light(hd, 0, .40, 1.60, .020)
brow = lambda a, b: (lambda t: a - b * np.abs(2 * np.asarray(t, float) - 1) ** 1.08)
hd.panel(-1.85, 1.85, brow(2.06, 1.30), brow(2.64, 1.42), 'P', h=.050, gap=0, b=.022, r=.06, step=8)                     # the brow, one bow
hd.panel(2.35, 5.65, lambda t: 3.55 + .55 * np.abs(2 * np.asarray(t, float) - 1) ** 2, 4.72, 'W', h=.030, gap=0, b=.020, r=.06, step=9)  # the chin


def lens(r):
    """A camera eye with depth: a rounded barrel, a dark well, a ring of light and a bright pupil under the glass."""
    c = rl([(r * .72, r * .22), (r * .60, r * .40), (r * .34, r * .54), (0, r * .60)], 32, 'T', 4)
    d = np.linalg.norm(c.v[:, :2], axis=1) / r
    c.col[:, :3] = np.where((d < .42)[:, None], mix('#fff0ec', '#ff2742', smoothstep(d, .08, .40)), mix('#ff2742', '#8c0018', smoothstep(d, .42, .70)))
    return [rl([(r * 1.04, -.03), (r * 1.10, r * .20), (r * 1.06, r * .44), (r * .94, r * .56), (r * .82, r * .48), (r * .76, r * .20)], 32, 'S' if r > .08 else 'G', 4), c]


for u, k, r in ((0, 3.05, .102), (.80, 2.84, .070), (.58, 3.58, .047), (1.38, 2.84, .053), (1.12, 3.42, .038)):
    for sg in ((1, -1) if u else (1,)):
        for g in lens(r):
            hd.on(u * sg, k, out(g, h=.002))
fang = paint(tube([(.15, -1.36, 1.03), (.23, -1.52, .96), (.22, -1.68, .88), (.115, -1.785, .835)], [.058, .062, .046, .014], sides=16, res=6, sharp=180), 'P', 1, lo=-1.3, hi=-1.75)
put('fang.L', [fang, rl([(.064, -.03), (.078, 0), (.078, .045), (.060, .07)], 24, 'R').aim((.165, -1.39, 1.006), (.07, -.15, -.08))], mirror=True)

# ---------------------------------------------------------------- turret and rail gun

put('turret', [rl([(.36, -.12), (.375, -.02), (.355, .045), (.29, .068), (.12, .075), (0, .075)], 48, 'W', 1), rl([(.372, -.050), (.388, -.036), (.388, -.018), (.372, -.004)], 48, 'T', 3)], at((0, .12, 1.655), (0, 0, 1)))
G = FWD(GZ)
for sg in (1, -1):  # the fork that carries the gun: two rounded arms
    arm = tube([(.285 * sg, PIV[1] + .02, GZ - .40), (.290 * sg, PIV[1] + .01, GZ - .22), (.288 * sg, PIV[1], GZ - .02), (.288 * sg, PIV[1], GZ + .06)], [(.215, .040), (.165, .046), (.125, .048), (.085, .040)], sides=18, res=2, up=(1, 0, 0), sharp=180)
    put('turret', paint(arm, 'W'))
    put('gun', [q.rot(0, 90 * sg, 0).move(.325 * sg, PIV[1], GZ) for q in (rl([(.098, -.01), (.100, .02), (.086, .044), (.050, .050), (.046, .040)], 22, 'O', 1), rl([(.048, .036), (.036, .050), (0, .054)], 16, 'T', 1))])
br = Shell('slide', [(-.86, .12, -.105, .095, 0, 2.4), (-.64, .205, -.195, .155, 0, 2.5), (-.20, .240, -.220, .17, 0, 2.6), (.10, .240, -.215, .17, 0, 2.6), (.36, .195, -.150, .14, 0, 2.4)],
           G, core=None, shade=(1, .18, -.24), dome=(.05, .05))
SL_ = (1.72, 2.02, 2.32)
form(br, 'O', ks=[(1.10, .028, .009, lambda u: .16 * math.cos(u * math.pi / 4))], nu=32, nk=14, kkeys=['W', 'O'])
for k in SL_:
    for sg in (1, -1):
        br.strip(.026, u=tuple(sorted((1.18 * sg, 2.02 * sg))), k=k, h=.006, deep=.012)
bolts(br, 1.55, 3.45, .015, .030)
NP = moved([pan(rect(.27, .37, .075, seg=8), [(0, .010), (.006, .022), (.016, .029), (.030, .031)], 'P', .03), *flatmark(text('06', .150), .032)], at((0, -.02, GZ + .232), (0, -1, 0), (0, 0, 1)))
for g in NP[:1]:
    g.sharp = 180
put('slide', NP)
put('slide', [rl([(.085, -.10), (.102, -.05), (.098, -.01), (.070, .012), (0, .014)], 28, 'R')], at((0, .92, GZ), (0, 1, 0), (0, 0, 1)))
keel = Shell('slide', [(.20, .10, .11, .22, 0, 2.3), (.70, .095, .125, .225, 0, 2.3), (1.35, .07, .13, .20, 0, 2.3), (1.52, .035, .14, .18, 0, 2.3)], G, core=None, dome=(.03, .04))
form(keel, 'R', nu=16, nk=6)
for i, z in enumerate((.60, 1.12)):  # two cradles hold the rails
    w = .305 - .022 * i
    U = [(-w, -z, GZ + .03), (-w, -z, GZ - .08), (-w * .72, -z, GZ - .175), (0, -z, GZ - .205), (w * .72, -z, GZ - .175), (w, -z, GZ - .08), (w, -z, GZ + .03)]
    put('slide', paint(tube(U, [(.062 - .006 * i, .030)] * 7, sides=12, res=2, up=(0, 0, 1), sharp=180), 'G'))
    for sg in (1, -1):
        put('slide', paint(ball((.024, .036, .036), 12, 7), 'T').move((w + .016) * sg, -z, GZ - .005))
RX = .128
rail = Shell('rail.L', [(.24, .078, -.115, .10, 0, 2.6), (.60, .086, -.130, .105, 0, 2.6), (1.30, .074, -.110, .09, 0, 2.6), (1.72, .070, -.100, .08, 0, 2.5), (1.92, .052, -.072, .058, .006, 2.3), (2.08, .024, -.030, .026, .026, 2.1)],
             FWD(GZ, x=RX), mirror=True, core=None, shade=(1, .10, -.13), dome=(.03, .022))
form(rail, 'O', us=[(1.55, .060, .016, None, (.10, 4.7)), (-2.05, .022, .007, None, (.45, 2.5))], ks=[(2.95, .030, .009, lambda u: .16 * math.cos(u * math.pi / 4))], nu=20, nk=9, kkeys=['O', 'P'])
light(rail, 1.55, .25, 4.45, .034)

# ---------------------------------------------------------------- legs: smooth limbs between round matt joints

for n in LEGS:
    h, p0, p1, p2, d = LEG[n]
    TC = at(tuple(h - d * .05), tuple(d), (0, 0, 1))
    C = Shell(f'cox_{n}.L', [(-.04, .125, -.105, .10, 0, 2.1), (.08, .150, -.135, .125, 0, 2.1), (.18, .130, -.110, .11, 0, 2.1)], TC, True, core=None, shade=(1, .12, -.14), dome=(.04, .04))
    form(C, 'W', nu=16, nk=4)
    a, b = TF(n), TT(n)
    joint = lambda r_, w_: [paint(ball((w_, r_, r_), 16, 7), 'R')] + [q.rot(0, 90 * sg, 0).move(w_ * .80 * sg, 0, 0) for sg in (1, -1)
             for q in (rl([(r_ * .80, -.02), (r_ * .80, .018), (r_ * .66, .034), (r_ * .40, .038), (r_ * .36, .030)], 18, 'G', 1), rl([(r_ * .37, .026), (r_ * .28, .036), (0, .040)], 14, 'T', 1))]
    put(f'cox_{n}.L', paint(ball((.122, .128, .128), 12, 6), 'R'), a, True)
    F = Shell(f'fem_{n}.L', [(.06, .088, -.095, .088, 0, 2.15), (.20, .118, -.138, .105, 0, 2.15), (.42, .120, -.148, .105, 0, 2.15), (.62, .090, -.105, .088, 0, 2.15)], a, True, core=None, shade=(1, .12, -.15), dome=(.04, .04))
    form(F, 'O', us=[(0, .040, .014, None, (.30, 2.75))], nu=20, nk=5)
    light(F, 0, .48, 2.55, .020)
    put(f'tib_{n}.L', moved(joint(.138, .118), at((0, 0, LT))), b, True)
    S = Shell(f'tib_{n}.L', [(.06, .056, -.060, .058, 0, 2.15), (.42, .086, -.102, .072, 0, 2.15), (.88, .136, -.162, .094, 0, 2.15), (1.20, .152, -.186, .108, 0, 2.15), (1.44, .118, -.160, .100, 0, 2.15)],
              b, True, core=None, shade=(1, .11, -.19), dome=(.03, .07))
    form(S, 'O', us=[(0, .044, .015, None, (.75, 2.85))], ks=[(3.02, .030, .010, lambda u: -.30 * math.cos(u * math.pi / 4))], nu=20, nk=6, kkeys=['O', 'W'])
    light(S, 0, .95, 2.62, .024)
    bolts(S, 1.30, 3.62, .014, .026)
    # ram on the inner side
    A, Q = [np.array(m.bones[f'ram{i}_{n}.L'][0]) for i in (1, 2)]
    L = np.linalg.norm(Q - A)
    put(f'ram1_{n}.L', [rl([(0, -.055), (.034, -.045), (.042, 0), (.042, L * .54), (.034, L * .61), (0, L * .625)], 12, 'G', 1)], at(tuple(A), Q - A, (0, 0, 1)), True)
    put(f'ram2_{n}.L', [rl([(0, -.045), (.032, -.034), (.036, .0), (.024, .05), (.020, .10), (.020, L * .66), (0, L * .67)], 10, 'S', 1)], at(tuple(Q), A - Q, (0, 0, 1)), True)
    # round foot: one bell on a soft pad
    g_ = -ANK
    put(f'foot_{n}.L', [paint(ball(.092, 10, 5), 'S'),
                        rl([(.196, g_), (.222, g_ + .012), (.224, g_ + .036), (.206, g_ + .058), (.17, g_ + .062)], 22, 'R', 1),
                        rl([(.196, g_ + .054), (.203, g_ + .062), (.202, g_ + .074), (.192, g_ + .082)], 22, 'T', 1),
                        rl([(.190, g_ + .074), (.180, g_ + .098), (.145, g_ + .132), (.114, g_ + .180), (.104, g_ + .226), (.094, g_ + .240), (.074, g_ + .222)], 22, 'W', 1)], at(tuple(p2), (0, 0, 1)), True)

# ---------------------------------------------------------------- cable spool on its folding boom

for sg in (1, -1):
    x = .245 * sg
    put('boom', paint(tube([(x, SPA[1], SPA[2]), (x, (SPA[1] + SPC[1]) / 2, (SPA[2] + SPC[2]) / 2 + .02), (x, SPC[1], SPC[2])], [(.030, .062), (.028, .050), (.030, .060)], sides=12, res=2, up=(0, 0, 1), sharp=180), 'W'))
    for p in (SPA, SPC):
        put('boom', [rl([(.070, 0), (.072, .02), (.058, .042), (0, .048)], 14, 'G', 1).rot(0, 90 * sg, 0).move(x + .012 * sg, *p[1:])])
    put('hull', paint(ball((.055, .11, .075), 10, 6), 'R').move(.215 * sg, SPA[1] - .03, SPA[2] - .03))
TS = np.eye(4)
TS[:3, 3] = SPC
SPR, SPW = .285, .185
for sg in (1, -1):
    fl = [rl([(.10, 0), (SPR - .020, 0), (SPR, .014), (SPR, .030), (SPR - .022, .046), (SPR - .06, .046), (SPR - .085, .036), (.12, .036), (.085, .052), (0, .058)], 30, 'O', 1),
          rl([(SPR - .002, .012), (SPR + .010, .018), (SPR + .010, .026), (SPR - .002, .032)], 30, 'T', 1)]
    for i in range(3):
        a = 2 * math.pi * i / 3 + .3
        fl.append(rl([(.046, .028), (.046, .042), (.034, .050), (0, .052)], 12, 'G', 1).move(.158 * math.cos(a), .158 * math.sin(a), 0))
    put('spool', [g.rot(0, 90 * sg, 0).move((SPW - .03) * sg, 0, 0) for g in fl], TS)
wind = [(.0, -.155)] + [(.185 + .030 * abs(math.sin(t * math.pi * 5)), -.155 + .31 * t) for t in np.linspace(0, 1, 25)] + [(0, .155)]
wg = lat(wind, 20, 'C')
wg.sharp = 180
put('spool', wg.rot(0, 90, 0), TS)
pipe('boom', 'slide', [(0, 1.44, 1.635), (0, 1.42, 1.86), (0, 1.22, 2.03), (0, .92, GZ)], .042, sides=12)
flush()
NBODY = sum(len(q) - 2 for g in m.parts for q in g.f)

# ---------------------------------------------------------------- effects, built along -Y around the origin

WHITE, HOT, CRIM, DEEP = '#fff4f0', '#ff7a80', '#ee0022', '#8c0016'
FO = (0, .1, ZH)  # hidden effects wait here, inside the hull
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
def ribbon(p, rows):
    """A flat line along the points p in the XZ plane. rows: (offset in metres, colour, alpha)."""
    p = np.asarray(p, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nn = np.stack([-t[:, 1], t[:, 0]], 1)
    k = len(rows)
    v = [(a[0] + b[0] * o, y, a[1] + b[1] * o) for a, b in zip(p, nn) for o, _, _, y in rows]
    return Geo(v, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(p) - 1) for j in range(k - 1)],
               [(*rgb(c), al) for _ in p for _, c, al, _ in rows], 'fx', 180)


def laser(p, w=1.0):
    """A crimson line with a hot middle, the middle on both sides of the glow."""
    q = .030 * w
    o = [ribbon(p, [(-q * 1.7, CRIM, .0, 0), (-q * 1.1, CRIM, .75, 0), (q * 1.1, CRIM, .75, 0), (q * 1.7, CRIM, .0, 0)])]
    return o + [ribbon(p, [(-q * .32, '#ffc4c0', 1, y), (q * .32, '#ffc4c0', 1, y)]) for y in (-.012, .012)]


BL = 5.0
e = fxb('fx_beam')  # razor thin: white core, crimson edge
for turn in (0, 90):
    for q in (1, -1):
        y = np.array([0, .25, 1.6, 3.2, BL - .2, BL])
        w = np.array([.6, 1.0, .9, .9, 1.0, .4])
        rows = ((.030, HOT, 1), (.062, CRIM, 1), (.085, CRIM, .85), (.115, DEEP, 0))
        v = [(q * r * k, -d, 0) for d, k in zip(y, w) for r, _, _ in rows]
        e.append(Geo(v, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(5) for j in range(3)],
                     [(*rgb(c), al) for _ in y for _, c, al in rows], 'fx', 180).rot(0, turn, 0))
e.append(spun([(0, .02, WHITE, 1), (.2, .036, WHITE, 1), (BL - .2, .036, WHITE, 1), (BL, .01, WHITE, 1)], 12))
for i in range(5):  # ring shocks along the shot
    e = fxb(f'fx_shock{i + 1}')
    e += [spun([(0, .80, CRIM, 0), (0, .86, CRIM, .9), (0, .92, WHITE, 1), (0, .98, CRIM, .95), (0, 1.0, CRIM, 0)], 32),
          spun([(0, .95, HOT, .8), (.10, .82, CRIM, 0)], 32)]
e = fxb('fx_muz')  # muzzle flash: a flat cross of blades and a cone
for i in range(12):
    a = i * math.pi / 6
    L = .42 if i % 2 else .85
    e.append(needle((.06 * math.cos(a), -.02, .06 * math.sin(a)), (L * math.cos(a), -.35 - .2 * (i % 2), L * math.sin(a)), .12, WHITE if i % 2 else HOT, CRIM, 1, .1))
e += [ball(.15, 16, 10).paint(WHITE, 1), spun([(.05, .20, HOT, 0), (.05, .27, HOT, 1), (.05, .33, CRIM, 1), (.05, .36, CRIM, 0)], 32)]
e = fxb('fx_orb')  # charge between the rail tips
e += [ball(.20, 14, 8).grad(DEEP, CRIM, 'z', a0=.30, a1=.35), ball(.13, 12, 7).paint(HOT, .85), ball(.085, 10, 6).paint(WHITE, 1)]
for ax, r in (((90, 0, 0), .27), ((35, 40, 0), .31)):
    e.append(spun([(-.012, r, WHITE, 1), (.012, r, CRIM, 1)], 32).rot(*ax))
e = fxb('fx_conv')
for i in range(18):
    z = -.35 + 1.25 * ((i * .618) % 1)
    a = i * 2.39996
    d = np.array([math.sqrt(max(1 - z * z, .05)) * math.cos(a), -z, math.sqrt(max(1 - z * z, .05)) * math.sin(a)])
    r = .75 + .3 * ((i * .37) % 1)
    e.append(needle(d * r, -d * .5, .04, CRIM if i % 3 else HOT, WHITE, .2, 1, .7))
for i in range(3):  # light that runs up the barrel: arrowheads over the split
    e = fxb(f'fx_run{i + 1}')
    for s_, c, h in ((1.0, CRIM, .0), (.55, WHITE, .008)):
        a = np.array([(-.20, .10), (0, -.12), (.20, .10), (.20, .24), (0, .02), (-.20, .24)]) * (1, s_)
        a = a if s_ == 1 else np.array([(-.17, .135), (0, -.055), (.17, .135), (.17, .195), (0, .005), (-.17, .195)])
        g = Geo([(x, y, h) for x, y in a], [(0, 1, 4, 5), (1, 2, 3, 4)], mat='fx').paint(c, 1)
        e.append(g)
e = fxb('fx_hit')
e += star(24, 3, .10, .95, .15, HOT, CRIM) + [ball(.30, 20, 12).paint(WHITE, 1)]
e = fxb('fx_hitring')
e += [spun([(.0, .78, CRIM, 0), (.0, .86, CRIM, .95), (.0, .93, WHITE, 1), (.0, 1.0, CRIM, .9), (0, 1.03, CRIM, 0)], 32)]
for i in range(12):
    a = i * math.pi / 6
    e.append(needle((.92 * math.cos(a), 0, .92 * math.sin(a)), (.5 * math.cos(a), 0, .5 * math.sin(a)), .06, HOT, CRIM, 1, .3))
SIDES = (('.L', 1), ('.R', -1))
for n in LEGS:  # sand thrown up round each foot
    for q, _ in SIDES:
        e = fxb(f'fx_dust_{n}{q}', True)
        for i in range(9):  # overlapping, so that they read as one cloud
            a = i * math.pi * 2 / 9 + .3
            r = .30 + .04 * (i % 3)
            e.append(puff((r * math.cos(a), r * math.sin(a), 0), .17 + .025 * (i % 2), '#dcc49c', '#a3825e', 1, 7, half=True).scale(1, 1, .62))
for i in range(2):
    e = fxb(f'fx_steam{i + 1}', True)
    for j in range(4):
        z = j / 3
        e.append(puff((.04 * math.sin(j * 2.1), .04 * math.cos(j * 1.7), .06 + .6 * z), .06 + .08 * z, '#ffffff', '#e3cfd2', .9 - .4 * z, 10, 6))
NLAS = 6
for i in range(NLAS):  # one metre of laser along -Y, stretched between two knees
    e = fxb(f'fx_las{i + 1}')
    for turn in (0, 90):
        e += [g.rot(90, 0, 0).rot(0, turn, 0) for g in laser([(0, 0), (0, .5), (0, 1)], .9)]
NW, WR = 18, (.95, 1.22, 1.50, 1.79, 2.10)
WEBC = V(0, -.12, 0)


def bowl(g):
    """Lift a flat web into a bowl round the walker, its front wall higher than the rest."""
    def f(v):
        r, x, y = np.hypot(v[:, 0], v[:, 2]), v[:, 0], v[:, 2]
        front = np.clip(-y / np.maximum(r, 1e-6), -1, 1)
        t = np.clip((r - WR[0]) / (WR[-1] - WR[0]), 0, 1.2)
        return np.stack([x, y, .07 + (.80 + .62 * smoothstep(front, -.2, 1)) * t ** 1.5 + v[:, 1]], 1)
    return g.warp(f)


e = fxb('fx_web', True)  # the web: eighteen spokes and five rows of threads that sag between them
ang = [math.pi * 2 * (i + .5) / NW for i in range(NW)]
for a in ang:
    e += [bowl(g) for g in laser([(math.cos(a) * x, math.sin(a) * x) for x in np.linspace(WR[0], WR[-1] + .08, 4)], 1.0)]
    q = np.array([[math.cos(a) * (WR[-1] + .08), y, math.sin(a) * (WR[-1] + .08)] for y in (-.02, .02)])
    e.append(bowl(Geo([tuple(c + .055 * np.array([math.cos(b), 0, math.sin(b)])) for c in q for b in np.arange(4) * math.pi / 2 + a], [(0, 1, 2, 3), (7, 6, 5, 4)], mat='fx').paint(WHITE, 1)))
for r in WR:
    for i in range(NW):
        p, q = [np.array([math.cos(ang[k]), math.sin(ang[k])]) * r for k in (i, (i + 1) % NW)]
        e += [bowl(g) for g in laser([(p + (q - p) * u) * (1 - .30 * u * (1 - u)) for u in np.linspace(0, 1, 4)], .9)]
e = fxb('fx_ripple')
e += [spun([(0, .84, CRIM, 0), (.0, .90, CRIM, .95), (0, .96, WHITE, 1), (0, 1.0, CRIM, .9)], 48)]
e = fxb('fx_flash')
e += star(14, 5, .02, .65, .11, WHITE, CRIM) + [ball(.11, 12, 7).paint(WHITE, 1)]
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(merged(gs).move(*FO), name)

# ---------------------------------------------------------------- motion

KEYS = [n + q for n in LEGS for q, _ in SIDES]
sgn = lambda k: 1 if k.endswith('.L') else -1
FOOT0 = {n + q: (LEG[n][3][0] * sd, LEG[n][3][1]) for n in LEGS for q, sd in SIDES}


def ready():
    """Every channel of the body, in the ready stance."""
    foot = {k: [x, y, 0, 0] for k, (x, y) in FOOT0.items()}
    foot['a.L'][1] -= .14
    foot['c.R'][1] += .10
    foot['b.R'][1] -= .10
    return dict(hull=[0, 0, -.07, 3, 0, 5], foot=foot, head=[3, 0, 6], neck=0.0, fang=0.0, turret=-3.0, gun=-2.0, slide=0.0, rail=0.0, boom=0.0, spool=0.0, fx=[])


def apply(P, s):
    P.fk('hull', *s['hull'][3:], loc=s['hull'][:3])
    P.fk('head', *s['head'], loc=(0, s['neck'], 0))
    for q, sd in SIDES:
        P.fk('fang' + q, 0, 0, s['fang'] * sd)
        P.fk('rail' + q, loc=(0, 0, 0))
    P.fk('turret', 0, 0, s['turret'])
    P.fk('gun', s['gun'])
    P.fk('slide', loc=(0, s['slide'], 0))
    for q, sd in SIDES:
        P.fk('rail' + q, 0, 0, 2.4 * sd * s['rail'], loc=(.045 * sd * s['rail'], 0, 0))
    P.fk('boom', s['boom'])
    P.fk('spool', s['spool'])
    for k in KEYS:
        n, sd = k[0], sgn(k)
        x, y, z, tilt = s['foot'][k]
        E = V(x, y, z + ANK)
        q = P.d('hull').inverted() @ E - P.h('cox_' + k)
        a0 = DIR[n] if sd > 0 else 180 - DIR[n]
        P.fk('cox_' + k, 0, 0, (math.degrees(math.atan2(q.y, q.x)) - a0 + 180) % 360 - 180)
        o = V(x, y, 0) - P.pt('hull', m.bones['cox_' + k][0])
        o.z = 0
        P.limb2('fem_' + k, 'tib_' + k, m.bones['foot_' + k][0], E, o.normalized() + V(0, 0, 1.3))
        ax = o.normalized().cross(V(0, 0, 1))
        P.world('foot_' + k, E, Matrix.Rotation(math.radians(tilt), 3, ax))
        P.piston('ram1_' + k, 'ram2_' + k)
    for e in s['fx']:
        b, pos, R, sc = e(P) if callable(e) else e
        P.world(b, V(*pos), R)
        P.scale[b] = sc if np.isscalar(sc) or b not in UPRIGHT else (sc[0], sc[2], sc[1])  # sc is width, depth, height


def add(s, k, *d):
    s[k] = [a + b for a, b in zip(s[k], d)]


def step(s, k, f, t0, t1, to, h=.22):
    """Lift a foot, put it down at a new place (x, y offset), with a little toe flick."""
    t = ramp(f, t0, t1)
    ft = s['foot'][k]
    u = np.clip((f - t0) / (t1 - t0), 0, 1)
    ft[0] += to[0] * t
    ft[1] += to[1] * t
    ft[2] += h * math.sin(math.pi * u) ** 1.0 if 0 < u < 1 else 0
    ft[3] += 16 * math.sin(math.pi * u) if 0 < u < 1 else 0


def dust(s, k, f, t0, t1, size=1.0):
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        r = size * (.45 + .85 * (1 - (1 - t) ** 2)) * (1 - .8 * float(smoothstep(t, .7, 1)))
        s['fx'].append(('fx_dust_' + k, (s['foot'][k][0], s['foot'][k][1], .01), rot3(0, 0, 25 * sgn(k)), (r, r, max(size * .85 * (1 - float(smoothstep(t, .6, 1))) * min(1, t * 4), .02))))


def steam(s, n, bone, p, f, t0, t1, size=1.0, lean=(0, 0, 0)):
    """A plume from a point of a bone: it shoots up, then thins out."""
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        g = float(smoothstep(t, 0, .35))
        w = g * (1 - smoothstep(t, .45, 1)) * size
        s['fx'].append(lambda P: (f'fx_steam{n}', P.pt(bone, p) + V(0, 0, .35 * t * t * size), rot3(*lean), (max(w, .02), max(w, .02), (.35 + .85 * t) * size * min(1, g * 1.5) * (1 - float(smoothstep(t, .8, 1))) + .02)))


def idle(s, f, L):
    w = lambda n=1, p=0.0: math.sin(2 * math.pi * (n * f / L + p)) - math.sin(2 * math.pi * p)
    add(s, 'hull', .022 * w(1, .1), .012 * w(2), .028 * w(2, .1), 1.0 * w(2, .3), .9 * w(1), 1.2 * w(1, .1))
    look = lambda g: pchip(g, {0: 0, 6: 0, 18: 20, 32: 20, 48: -30, 62: -30, 78: 0, 90: 0})
    add(s, 'head', pchip(f, {0: 0, 18: 5, 32: 5, 40: -4, 48: 4, 62: 4, 78: 0, 90: 0}), .25 * look(f), look(f))
    s['turret'] += .45 * look(max(f - 6, 0))
    s['gun'] += 1.6 * w(1, .3)
    s['fang'] = 9 * (spike(f, 20, 24, 28) + spike(f, 28, 32, 36) + spike(f, 52, 56, 60))
    s['spool'] = pchip(f, {0: 0, 30: 0, 48: 80, 52: 72, 90: 72})
    s['boom'] = 3 * w(2, .3)
    s['rail'] = .5 * pchip(f, {0: 0, 58: 0, 66: 1, 74: 1, 82: 0, 90: 0})
    for k, t in (('a.R', 12), ('c.L', 54)):  # taps a foot
        u = pchip(f, {0: 0, t: 0, t + 6: 1, t + 9: .75, t + 13: 1, t + 19: 0, 90: 0}) if t + 19 < L else 0
        s['foot'][k][2] += .17 * u
        s['foot'][k][3] += 14 * u


FIRE = 36
BRACE = {'a.L': (2, 7, (.20, -.18)), 'a.R': (4.5, 9.5, (-.20, -.30)), 'b.L': (7, 12, (.20, .02)), 'b.R': (9, 14, (-.20, .10)), 'c.L': (11, 16, (.20, .30)), 'c.R': (13, 18, (-.20, .18))}


def attack(s, f, L):
    k = pchip(f, {0: 0, 16: 1, 56: 1, 72: 0, L: 0})
    kick = spike(f, FIRE - .6, FIRE + 2, FIRE + 15)
    hot = pchip(f, {0: 0, 16: 0, FIRE - 1: 1, FIRE + 1: 0, L: 0})
    buzz = hot * math.sin(f * 2.7)
    back = .34 * pchip(f, {0: 0, FIRE: 0, FIRE + 3: .8, FIRE + 8: 1, L: 1})  # the whole walker skids
    home = {'a.L': (54, 61), 'b.R': (54, 61), 'c.L': (54, 61), 'a.R': (62, 70), 'b.L': (62, 70), 'c.R': (62, 70)}
    for q, (t0, t1, to) in BRACE.items():
        step(s, q, f, t0, t1, to, .30)
        dust(s, q, f, t1 - .5, t1 + 9, .7)
        s['foot'][q][1] += back
        step(s, q, f, *home[q], (-to[0], -to[1] - .34), .20)
        if f > FIRE and q[0] != 'a':
            dust(s, q, f, FIRE, FIRE + 15, 1.15 if q[0] == 'c' else .9)
        if q[0] == 'a':  # the front feet are thrown off the ground
            s['foot'][q][2] += .52 * spike(f, FIRE, FIRE + 3, FIRE + 11)
            s['foot'][q][3] -= 20 * spike(f, FIRE, FIRE + 3, FIRE + 11)
            dust(s, q, f, FIRE + 10, FIRE + 19, .8)
    low = pchip(f, {0: 0, 5: -.03, 18: .20, FIRE - 2: .25, FIRE: .25, FIRE + 4: .14, FIRE + 12: .24, 56: .20, 72: 0, L: 0})
    hb = back * (1 - ramp(f, 55, 70))
    s['hull'] = [.004 * buzz, hb + .32 * kick - .03 * k, -.07 - low + .005 * buzz, 3 - 2 * k - 14 * kick, 0, 5 - 5 * k]
    s['head'] = [3 + 4 * k + 9 * kick, 0, 6 - 6 * k]
    s['neck'] = .10 * k + .06 * kick
    s['fang'] = 12 * k
    s['turret'] = -3 + 3 * k
    s['gun'] = -2 + 5.6 * k + 1.0 * kick
    s['slide'] = .40 * spike(f, FIRE - .6, FIRE + 1, FIRE + 15) - .03 * hot
    s['rail'] = pchip(f, {0: 0, 15: 0, 20: 1.15, 23: 1, FIRE - 1: 1.1, FIRE + 1: 1.5, FIRE + 6: 1, 52: 1, 60: 0, L: 0}) + .08 * buzz
    s['boom'] = 38 * pchip(f, {0: 0, 6: 0, 16: 1.06, 19: 1, 56: 1, 68: 0, L: 0}) + 8 * kick
    s['spool'] = pchip(f, {0: 0, 8: 0, 18: 160, FIRE: 900, 50: 1060, 64: 1080, L: 1080})
    fx = s['fx'].append
    aim = lambda P: P.d('slide').to_3x3()
    MZ = lambda P, y=0.0, z=0.0: P.pt('slide', (0, -2.08 - y, GZ + z))
    for i in range(3):  # three pulses, each faster than the last
        t0, t1 = ((18, 26), (24.5, 31), (30, 35))[i]
        if t0 < f < t1:
            u = ((f - t0) / (t1 - t0)) ** 1.4
            z = min(1, 3 * u + .4, (1 - u) * 6 + .3)
            fx(lambda P, i=i, u=u, z=z: (f'fx_run{i + 1}', P.pt('slide', (0, .10 - 2.05 * u, GZ + .20 - .05 * u)), aim(P), (z * 1.1, z * 1.1, 1)))
    if 20 < f < FIRE:
        o = pchip(f, {20: .05, 26: .45, 32: 1.0, 34: 1.25, FIRE - 1: .7}) * (1 + .08 * math.sin(f * 2.4))
        fx(lambda P: ('fx_orb', MZ(P, -.02), aim(P) @ rot3(0, 23 * f, 0), (o, o, o)))
        c = ((f - 20) / 6) % 1
        z = 1.15 - .95 * c
        fx(lambda P: ('fx_conv', MZ(P, -.02), aim(P) @ rot3(0, 17 * f, 0), (z, z, z)))
    if FIRE <= f < FIRE + 8:
        w = pchip(f, {FIRE: 1.15, FIRE + 1: 1.05, FIRE + 3: .9, FIRE + 5: .7, FIRE + 7: .22, FIRE + 8: .05})
        fx(lambda P: ('fx_beam', MZ(P), aim0(P), (w, (MZ(P).y + 6.6) / BL, w)))
        z = pchip(f, {FIRE: 1.0, FIRE + 1: 1.5, FIRE + 3: 1.0, FIRE + 6: .15, FIRE + 8: .03})
        fx(lambda P: ('fx_muz', MZ(P), aim(P) @ rot3(0, 15 * f, 0), (z, z, z)))
    end = V(0, -6.6, 1.40)
    aim0 = lambda P: V(0, -1, 0).rotation_difference(end - MZ(P)).to_matrix()
    for i in range(5):
        t = f - FIRE - .7 * i
        if 0 <= t < 11:
            u = t / 11
            r = (.16 + (.62 - .05 * i) * (1 - (1 - u) ** 2.2))
            q = r * (1 - float(smoothstep(u, .72, 1)) * .95)
            fx(lambda P, i=i, q=q: (f'fx_shock{i + 1}', V(0, -2.15, 1.72).lerp(end, .06 + .195 * i), rot3(4), (q, 1, q)))
    if FIRE <= f < FIRE + 12:
        z = pchip(f, {FIRE: .7, FIRE + 1: 1.5, FIRE + 4: 1.15, FIRE + 8: .7, FIRE + 12: .04})
        fx(('fx_hit', end, rot3(0, 11 * f, 0), (z, z, z)))
        u = (f - FIRE) / 12
        q = (.3 + 1.25 * (1 - (1 - u) ** 2)) * (1 - .95 * float(smoothstep(u, .75, 1)))
        fx(('fx_hitring', end + V(0, .1, 0), rot3(-20, 0, 0) @ rot3(0, 8 * f, 0), (q, 1, q)))
    steam(s, 1, 'slide', (.17, .30, GZ + .14), f, FIRE + 6, FIRE + 26, .95, (-22, 16, 0))
    steam(s, 2, 'slide', (-.17, .30, GZ + .14), f, FIRE + 8, FIRE + 28, .95, (-22, -16, 0))


BLOW = 33
RING = {'a.L': (.50, -1.40), 'b.L': (1.38, -.62), 'c.L': (1.22, .80)}


def defend(s, f, L):
    k = pchip(f, {0: 0, 11: 1, 52: 1, 64: 0, L: 0})
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 12)
    j = jolt(f, BLOW, 4.5, 5.0)
    push = .12 * pchip(f, {0: 0, BLOW: 0, BLOW + 5: 1, 53: 1, 63: 0, L: 0})
    for i, q in enumerate(('c.L', 'c.R', 'b.L', 'b.R', 'a.L', 'a.R')):
        x, y = RING[q[0] + '.L']
        to = (x * sgn(q) - s['foot'][q][0], y - s['foot'][q][1])
        step(s, q, f, 1 + 1.2 * i, 6 + 1.2 * i, to, .22)
        dust(s, q, f, 5.5 + 1.2 * i, 14 + 1.2 * i, .6)
        step(s, q, f, 51 + 1.2 * i, 58 + 1.2 * i, (-to[0], -to[1]), .16)
        s['foot'][q][1] += push
        dust(s, q, f, BLOW, BLOW + 12, .8)
    s['hull'] = [0, push + .10 * k + .06 * hit, -.07 - .46 * k - .04 * hit - .02 * j, 3 - 1 * k - 4 * hit + 1.5 * j, 0, 5 - 5 * k]
    s['neck'] = .24 * k
    s['head'] = [3 - 1 * k, 0, 6 - 6 * k]
    s['fang'] = -14 * k
    s['turret'] = -3 + 3 * k
    s['gun'] = -2 - 7 * k - 4 * hit + 2 * j
    s['slide'] = .34 * k + .06 * hit
    s['boom'] = -10 * k
    s['spool'] = -60 * k
    fx = s['fx'].append
    ring_ = ['a.R', 'a.L', 'b.L', 'c.L', 'c.R', 'b.R']
    for i in range(6):
        a, b = ring_[i], ring_[(i + 1) % 6]
        on, off = 11 + 1.0 * min(i, 6 - i), 49 + .7 * min(i, 6 - i)
        t = pchip(f, {on: .02, on + 3: 1, off: 1, off + 3: .02})
        if on < f < off + 3:
            def las(P, a=a, b=b, t=t, n=i + 1):
                A, C = P.pt('tib_' + a, tib_at(a, 1.0)), P.pt('tib_' + b, tib_at(b, 1.0))
                w = 1 + .8 * hit
                return f'fx_las{n}', A, V(0, -1, 0).rotation_difference(C - A).to_matrix(), (w, max((C - A).length * t, .01), w)
            fx(las)
    if 12 < f < 54:  # the bowl spins up out of the ground
        z = pchip(f, {12: .30, 16: .85, 19: 1.05, 22: 1, 48: 1, 54: .32})
        up = pchip(f, {12: .02, 15: .15, 20: 1.12, 23: 1, 47: 1, 53: .02}) * (1 + .10 * hit)
        fx(('fx_web', WEBC + V(0, push, 0), rot3(0, 0, pchip(f, {12: -70, 22: 0, 47: 0, 54: 40})), (z, z, up)))
    c = V(0, -2.10 + push + .10 * hit, 1.30)
    R = rot3(-35)
    if BLOW - 1 <= f < BLOW + 9:
        z = pchip(f, {BLOW - 1: .4, BLOW: 1.6, BLOW + 2: 1.3, BLOW + 9: .04})
        fx(('fx_flash', c, R @ rot3(0, 31 * f, 0), (z, z, z)))
    if BLOW <= f < BLOW + 10:
        z = (.2 + 1.0 * ((f - BLOW) / 10) ** .7) * (1 - .95 * float(smoothstep(f, BLOW + 7, BLOW + 10)))
        fx(('fx_ripple', c, R, (z, 1, z)))


def summon(s, f, L):
    """It wakes: the ring of legs opens one by one, the hull rises, and light runs up the opening rails."""
    k = pchip(f, {0: 1, 14: 1, 20: 1.05, 37: -.13, 44: .03, 50: 0, L: 0})
    kk = pchip(f, {0: 1, 14: 1, 36: 0, L: 0})
    boot = pchip(f, {0: 0, 34: 0, 40: 1, 47: 1, 56: 0, L: 0})
    for i, q in enumerate(('a.L', 'a.R', 'b.L', 'b.R', 'c.L', 'c.R')):
        t0 = 10 + 2.6 * i
        x, y = RING[q[0] + '.L']
        home = list(s['foot'][q][:2])
        s['foot'][q][:2] = [x * sgn(q), y]
        step(s, q, f, t0, t0 + 8, (home[0] - x * sgn(q), home[1] - y), .34)
        dust(s, q, f, t0 + 7, t0 + 17, .85)
    s['hull'] = [0, .10 * kk, -.07 - .46 * k, 3 - 1 * kk - 7 * boot, 0, 5 - 5 * kk]
    s['neck'] = .24 * pchip(f, {0: 1, 26: 1, 34: -.15, 40: 0, L: 0})
    s['head'] = [3 - 1 * kk + 5 * boot, 0, 6 - 6 * kk + pchip(f, {0: 0, 30: 0, 37: 18, 46: -16, 55: 0, L: 0})]
    s['fang'] = -14 * kk + 26 * spike(f, 36, 40, 43) + 18 * spike(f, 43, 46, 50)
    s['turret'] = -3 + 3 * kk + pchip(f, {0: 0, 28: 0, 36: 16, 44: -4, 52: 0, L: 0})
    s['gun'] = -2 - 7 * kk - 13 * boot
    s['slide'] = .34 * pchip(f, {0: 1, 30: 1, 35: -.12, 39: 0, L: 0})
    s['rail'] = 1.25 * boot
    s['boom'] = -10 * kk + 34 * pchip(f, {0: 0, 26: 0, 36: 1, 44: 1, 56: 0, L: 0})
    s['spool'] = -60 * kk + pchip(f, {0: 0, 26: 0, 50: 360, L: 360})
    fx = s['fx'].append
    aim = lambda P: P.d('slide').to_3x3()
    for i in range(3):
        t0 = 37 + 4 * i
        if t0 < f < t0 + 8:
            u = ((f - t0) / 8) ** 1.3
            z = min(1, 3 * u + .4, (1 - u) * 6 + .3) * 1.1
            fx(lambda P, i=i, u=u, z=z: (f'fx_run{i + 1}', P.pt('slide', (0, .10 - 2.05 * u, GZ + .20 - .05 * u)), aim(P), (z, z, 1)))
    if 44 < f < 57:
        z = pchip(f, {44: .05, 48: 1.0, 51: 1.0, 57: .04}) * (1 + .08 * math.sin(f * 2.4))
        fx(lambda P: ('fx_orb', P.pt('slide', (0, -2.06, GZ)), aim(P) @ rot3(0, 23 * f, 0), (z, z, z)))
    steam(s, 1, 'slide', (.17, .30, GZ + .14), f, 34, 54, .8, (-22, 16, 0))
    steam(s, 2, 'slide', (-.17, .30, GZ + .14), f, 35, 55, .8, (-22, -16, 0))


def tib_at(k, z):
    """A rest point on the middle of a shin, z metres above its ankle along the bone."""
    p = (TT(k[0]) @ (0, -.02, z, 1))[:3]
    return (p[0] * sgn(k), p[1], p[2])


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 90, {}, loop=True)
m.clip('attack', 74, {}, hit=FIRE)
m.clip('defend', 66, {}, guard=(14, 50))
m.clip('summon', 63, {})

if __name__ == '__main__':
    print('body triangles', NBODY, 'effects', {n: sum(len(q) - 2 for g in gs for q in g.f) for n, gs in FXB.items()})
    n = {}
    for g in m.parts:
        k = g.w[1][0].split('.')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('by bone', sorted(n.items(), key=lambda kv: -kv[1])[:24])
    m.finish(soft=1, ao=.16 if '--draft' not in sys.argv else 0, card=dict(clip='attack', frame=40, yaw=36, pitch=20, zoom=1.12, shift=(-.02, .0)))

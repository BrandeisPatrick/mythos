"""Ignis-07, Siege Frame: a reverse-jointed artillery mech in white and signal orange over a graphite frame.

Nothing here is soft: every plate, piston, lid, barrel and finger rides on one bone. The armour is built face by face:
`Hull` makes a dark core, `plates` skins its facets with separate chamfered panels, so the panel lines are real gaps.
`Mech` writes the clips itself, one key a frame: legs, arms, shield boom and pistons are solved from targets.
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


# ---------------------------------------------------------------- surfaces of its own

def _armor(p):
    """Satin paint: broken panel seams and fasteners on a grid, faint wear."""
    n, f = p.noise(7, 4), p.noise(46, 3)
    fl = lambda a: a.op('FLOOR')
    u, v = p.x * 7.3, p.z * 8.9
    r = lambda k: ((fl(u) * 12.9898 + fl(v) * 78.233 + k).sin() * 4375.85).frac()
    lu = (u.frac() - .5).abs().step(.474, .486) * r(0).step(.6, .61)
    lv = (v.frac() - .5).abs().step(.468, .482) * r(3.1).step(.58, .59)
    line = lu.max(lv)
    du, dv = u.frac() - .16, v.frac() - .16
    dot = (du * du + dv * dv).step(.0034, .0022) * r(7.7).step(.72, .73)
    chip = f.step(.68, .71) * n.step(.5, .6)
    return 1 - line * .9 - dot * .6 - chip * .25, .9 + n * .16 - line * .5 - dot * .5 - chip * .16, .004


def _steel(p):
    """Machined metal: fine turning lines, a few scratches."""
    n, s = p.noise(5, 4), p.noise(70, 2, (.08, .08, 1))
    return s * .4 + n * .2, .8 + n * .22 + s.step(.6, .75) * .14, .0015


forge.SURFACES.update(armor=_armor, steel=_steel)

# dark, middle, light, material, surface
PAL = {
    'W': ('#c4b2a2', '#f6eddf', '#fffcf5', 'bone', ('armor', 1, 1)),     # warm white armour
    'O': ('#b03408', '#ff7212', '#ffa03c', 'bone', ('armor', 1, 1)),     # signal orange armour
    'G': ('#1e1c30', '#3a3d56', '#646c8c', 'metal', ('metal', .7, .5)),  # graphite frame
    'D': ('#0c0b15', '#171625', '#26263a', 'bone', ('smooth', 1, .5)),   # shadowed recess
    'S': ('#6d7596', '#c4cde2', '#ffffff', 'metal', ('steel', 1, 1)),    # polished rod
    'R': ('#15121f', '#2b2739', '#4b4562', 'skin', ('smooth', 1, 1)),    # rubber
    'Y': ('#c07a00', '#ffbe1a', '#ffe070', 'bone', ('smooth', 1, 1)),    # hazard yellow
    'C': ('#6e2f10', '#d57f2c', '#ffcf86', 'metal', ('steel', 1, 1)),    # heat-stained copper
    'P': ('#ff5a00', '#ff9d2a', '#ffe9a0', PLASMA, None),
    'T': ('#12b8b4', '#38f4e0', '#d8fffa', TEAL, None),
}
V = lambda *a: Vector(a)
RS = np.random.RandomState(7)


def paint(g, key, axis=2, k=1.0, lo=None, hi=None):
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


def area(p):
    return abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])) / 2


def girth(p):
    return np.linalg.norm(np.roll(p, -1, 0) - p, axis=1).sum()


def inset(p, d):
    e = np.roll(p, -1, 0) - p
    e = e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    n = np.stack([-e[:, 1], e[:, 0]], 1)
    n0 = np.roll(n, 1, 0)
    return p + (n0 + n) / np.maximum(1 + (n0 * n).sum(1), .3)[:, None] * d


def clip(p, a, n):
    """The part of the polygon on the side of point a that n points to."""
    d, out = (p - a) @ n, []
    for i in range(len(p)):
        j = (i + 1) % len(p)
        if d[i] >= 0:
            out.append(p[i])
        if d[i] * d[j] < 0:
            out.append(p[i] + (p[j] - p[i]) * d[i] / (d[i] - d[j]))
    return np.array(out).reshape(-1, 2)


def split(p, a, b, gap):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
    return [q for q in (clip(p, a + n * gap / 2, n), clip(p, a - n * gap / 2, -n)) if len(q) > 2 and area(q) > 1e-4]


def rect(w, h, c=0.0, x=0.0, z=0.0):
    """Rectangle, corners cut by c."""
    w, h = w / 2, h / 2
    p = [(-w, -h), (w, -h), (w, h), (-w, h)] if not c else \
        [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
    return np.array(p) + (x, z)


def ngon(r, n=6, x=0.0, z=0.0, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + math.radians(a0)
    return np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1)


# ---------------------------------------------------------------- solids

def pan(poly, prof, key='W', deep=.012, k=None, cap=True, sharp=28, dark=0):
    """A raised panel: rings [(inset, height)...] rising towards -Y from a buried foot, then a flat cap."""
    p = ccw(poly)
    n, v, f = len(p), [np.column_stack([p[:, 0], np.full(len(p), deep), p[:, 1]])], []
    for ins, h in prof:
        q = inset(p, ins) if ins else p
        v.append(np.column_stack([q[:, 0], np.full(n, -h), q[:, 1]]))
    for i in range(len(prof)):
        f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    if cap:
        f.append(tuple(range(len(prof) * n, (len(prof) + 1) * n)))
    g = paint(Geo(np.vstack(v), f, sharp=sharp), key, k=RS.uniform(.93, 1.03) if k is None else k)
    if dark:  # the floor of a recess
        g.col[-n * dark:, :3] *= .87
    return g


def slab(poly, t, key='G', b=.008, sharp=28, k=None):
    """Free plate with both faces chamfered, centred on Y = 0."""
    p = ccw(poly)
    n, b = len(p), min(b, t * .45)
    q = inset(p, b)
    v = [np.column_stack([r[:, 0], np.full(n, y), r[:, 1]]) for r, y in ((q, t / 2), (p, t / 2 - b), (p, b - t / 2), (q, -t / 2))]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(3 * n, 4 * n))]
    return paint(Geo(np.vstack(v), f, sharp=sharp), key, k=RS.uniform(.94, 1.03) if k is None else k)


def box(sx, sy, sz, key='G', b=.01, c=0.0):
    return slab(rect(sx, sz, c), sy, key, b)


def lat(prof, seg=16, key='G', sharp=28, k=1.0):
    return paint(lathe(prof, seg, sharp=sharp), key, k=k)


def cyl(r, h, seg=12, key='G', b=.008, r2=None):
    r2 = r if r2 is None else r2
    return lat([(0, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (0, h)], seg, key)


def out(g, x=0, z=0, h=0):
    """Turn something built along +Z so that it stands out of a panel, at height h."""
    return g.rot(90, 0, 0).move(x, -h, z)


def sideways(g, x=0, y=0, z=0):
    """Something built along +Z, laid along +X."""
    return g.rot(0, 90, 0).move(x, y, z)


def bolt(x, z, h=0.0, r=.013, key='S', t=.009):
    return pan(ngon(r, 6, x, z, 15), [(0, h + t)], key, -h + .002)


def beam2(a, b, w, t, key='G', bev=.006, face=(0, -1, 0)):
    """Rectangular bar from a to b, w wide, t deep."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return slab(rect(w, L, min(w, L) * .18, z=L / 2), t, key, bev).aim(a, b - a, face)


def rod(a, b, r, key='S', seg=8, sharp=40):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return paint(lathe([(0, 0), (r, 0), (r, L), (0, L)], seg, sharp=sharp), key).aim(a, b - a, (.3, -1, .2))


def hose(pts, r, key='R', rib=.042, sides=6, res=8, ends=True):
    """Corrugated hose with crimped couplings. Returns [hose, coupling, coupling]."""
    p = spline(pts, res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(6, int(d[-1] / rib) * 2)
    p = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, k]) for k in range(3)], 1)
    g = paint(tube(p, [r if i % 2 else r * .8 for i in range(n)], sides=sides, res=1, cap='none', sharp=50), key)
    g.hose = np.linspace(0, 1, n)
    out_ = [g]
    if ends:
        for a, b in ((p[0], p[2]), (p[-1], p[-3])):
            out_.append(lat([(0, -.012), (r * 1.3, -.012), (r * 1.3, .03), (r * 1.1, .036), (r * 1.1, .05), (0, .05)], 8, 'S').aim(a, b - a, (.2, -1, .3)))
    return out_


def louvre(w, h, n, glow='P', depth=.03, frame='G', tilt=38, slat='G', x=0, z=0):
    """Vent for a panel gap: glowing floor, slanted slats, raised rim."""
    o = [pan(rect(w, h, 0, x, z), [(0, .003)], glow)]
    step, sl = h / n, math.radians(tilt)
    for i in range(n):
        zz, q = z - h / 2 + step * (i + .5), step * .62
        c, s = math.cos(sl) * q, math.sin(sl) * q
        a = np.array([(-.004, -c / 2), (-depth - .004, s - c / 2 + q * .2), (-depth - .004, s - c / 2 + q * .45), (-.004, c / 2)])
        v = [(xx, y, zz + zq) for xx in (x - w / 2, x + w / 2) for y, zq in a]
        g = Geo(v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)], sharp=25)
        o.append(paint(g, slat))
    m = .012
    for a, b, c, d in ((-w / 2 - m, -h / 2 - m, w + 2 * m, m), (-w / 2 - m, h / 2, w + 2 * m, m), (-w / 2 - m, -h / 2, m, h), (w / 2, -h / 2, m, h)):
        o.append(pan([(x + a, z + b), (x + a + c, z + b), (x + a + c, z + b + d), (x + a, z + b + d)], [(0, depth + .006), (.004, depth + .01)], frame))
    return o


def decal(polys, h, key='D', lift=.003):
    return [pan(q, [(0, h + lift)], key, -h + .004, k=1) for q in polys if len(q) > 2]


def stripes(w, h, n=6, x=0, z=0, lift=0.0, slant=.8, keys=('D', 'Y')):
    """Hazard stripes on a strip w by h."""
    r = rect(w, h, 0, x, z)
    o = decal([r], lift, keys[0], .002)
    s, sh = w / n, h * slant
    for i in range(-2, n + 1):
        a = x - w / 2 + s * i
        q = ccw([(a, z - h / 2), (a + s / 2, z - h / 2), (a + s / 2 + sh, z + h / 2), (a + sh, z + h / 2)])
        for pt, nn in (((x - w / 2, 0), (1., 0.)), ((x + w / 2, 0), (-1., 0.))):
            q = clip(q, np.array(pt), np.array(nn)) if len(q) > 2 else q
        o += decal([q], lift, keys[1], .004) if len(q) > 2 else []
    return o


FONT = {'0': '0006464000', '7': '064620', '1': '1526 2620', 'I': '2026', 'G': '4546060040433323', 'N': '00064046', 'S': '460603434000',
        '-': '1333', 'F': '000646 0333', 'X': '0046 0640', 'E': '46060040 0333', 'R': '000646430313 2340', 'A': '00064640 0343',
        'T': '0646 2620', 'C': '46060040', 'H': '0006 4046 0343', 'O': '0006464000', 'V': '062046', 'U': '06004046', 'L': '060040', '2': '064643030040', '4': '060343 4640'}


def text(s, size=.1, x=0, z=0, h=0.0, key='D', w=.95, gap=.35):
    """Stencil lettering, `size` tall, centred on (x, z)."""
    u, o = size / 6, []
    x0 = x - (len(s) * 5.6 - 1.6) * u / 2
    for i, c in enumerate(s):
        for run in FONT.get(c, '').split():
            p = np.array([(int(run[j]), int(run[j + 1])) for j in range(0, len(run), 2)], float) * u
            for a, b in zip(p[:-1], p[1:]):
                d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
                nn = np.array([-d[1], d[0]]) * u * w / 2
                a2, b2 = a + d * u * (gap - .5), b + d * u * (.5 - gap * .5)
                q = np.array([a2 - nn, b2 - nn, b2 + nn, a2 + nn]) + (x0 + i * 5.6 * u, z - size / 2)
                o += decal([q], h, key)
    return o


def hatch(n, w, pitch, x=0, z=0, h=0.0, key='D', t=.005, slant=0.0):
    return decal([ccw([(x - w / 2, z + i * pitch), (x + w / 2, z + i * pitch + slant), (x + w / 2, z + i * pitch + slant + t),
                       (x - w / 2, z + i * pitch + t)]) for i in range(n)], h, key)


def grab(w, x=0, z=0, h=0.0, up=.035, r=.009, vertical=False, key='S'):
    """A staple-shaped handle."""
    p = [(-w / 2, 0), (-w / 2, up), (w / 2, up), (w / 2, 0)]
    p = [(0, -h - b, a) if vertical else (a, -h - b, 0) for a, b in p]
    o = [rod(a, b, r, key, 6) for a, b in zip(p[:-1], p[1:])]
    o += [pan(ngon(r * 1.9, 6, *((0, a) if vertical else (a, 0))), [(0, h + .008)], 'G', -h + .003) for a in (-w / 2, w / 2)]
    return [g.move(x, 0, z) for g in o]


def lamp(w, hh, x=0, z=0, h=0.0, key='T', rim='G'):
    return [pan(rect(w + .018, hh + .018, .006, x, z), [(0, h + .008), (.005, h + .011)], rim, -h + .003),
            pan(rect(w, hh, 0, x, z), [(0, h + .012), (.003, h + .015)], key, -h)]


def port(r, x=0, z=0, h=0.0, key='D', rim='S', seg=10):
    """Round socket with a rim."""
    return [out(lat([(r * .6, 0), (r, 0), (r, .012), (r * .86, .017), (r * .7, .012), (r * .62, .004), (0, .004)], seg, rim), x, z, h),
            out(lat([(0, .0), (r * .6, .0), (r * .6, .009), (0, .009)], seg, key), x, z, h)]


def shatter(p, size, rs, gap, slant=.35):
    lo, hi = p.min(0), p.max(0)
    w, h = hi - lo
    if max(w, h) < size * rs.uniform(.85, 1.35) or area(p) < size * size * .2:
        return [p]
    t, k = rs.uniform(.34, .66), rs.choice([0, 0, 0, 0, 0, 0, slant, -slant]) * min(w, h)
    if w > h:
        a, b = (lo[0] + w * t - k / 2, lo[1]), (lo[0] + w * t + k / 2, hi[1])
    else:
        a, b = (lo[0], lo[1] + h * t - k / 2), (hi[0], lo[1] + h * t + k / 2)
    return [r for q in split(p, a, b, gap) for r in shatter(q, size, rs, gap, slant)]


def plates(poly, key='W', h=.022, size=None, cuts=(), gap=.009, seed=0, alt='O', palt=0.0, rec=.3, bolts=.22, b=.006, trim=0.0, keys=None):
    """Armour skin on a polygon. cuts: (u0, v0, u1, v1) lines across its box; size: then split at random to about that size.
    keys: colour for each piece the cuts make, in order from the bottom left."""
    rs = np.random.RandomState(seed)
    p = ccw(poly)
    ps = [inset(p, trim) if trim else p]
    lo, wh = p.min(0), np.ptp(p, 0)
    for c in cuts:
        a, d = lo + wh * c[:2], lo + wh * c[2:4]
        ps = [r for q in ps for r in split(q, a, d, gap)]
    ps.sort(key=lambda q: tuple(np.round(((q.mean(0) - lo) / np.maximum(wh, 1e-6))[::-1], 1)))
    o = []
    for i, big in enumerate(ps):
        k0 = keys[i % len(keys)] if keys else key
        if k0 is None:
            continue
        for q in (shatter(big, size, rs, gap) if size else [big]):
            if len(q) < 3 or area(q) < 1.5e-4:
                continue
            r = 2 * area(q) / girth(q)
            kk = alt if rs.rand() < palt else k0
            hh, bb = h * rs.uniform(.82, 1.18), min(b, r * .3)
            prof, dark = [(0, hh - bb), (bb, hh)], 0
            if rs.rand() < rec and r > .035:
                m = min(r * .32, .022)
                prof, dark = prof + [(m, hh), (m + .004, hh - .007)], 1
            o.append(pan(q, prof, kk, dark=dark))
            if rs.rand() < bolts and r > .026:
                pts = inset(q, min(r * .38, .02) if not dark else m + .02)
                pts = pts[::max(1, len(pts) // 4)][:4]
                o += [bolt(x, z, hh - (.007 if dark else 0), min(.011, r * .16), t=.006) for x, z in pts]
    return o


# ---------------------------------------------------------------- frames, facets and hulls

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
        if hasattr(g, 'hose'):
            h.hose = g.hose
        r.append(h)
    return r


BIN = {}


def put(bone, o, T=None, mirror=False):
    """Collect parts for a bone; parts with one material and surface become one mesh."""
    for g in flat(o):
        if T is not None:
            g = moved(g, T)[0]
        g.p0 = g._p0() + RS.uniform(-3, 3, 3)
        BIN.setdefault((bone, g.mat, g.surf, g.sharp), []).append(g)
        if mirror:
            BIN.setdefault((forge._flip(bone), g.mat, g.surf, g.sharp), []).append(g.mirrored())


def merged(gs):
    n = np.cumsum([0] + [len(g.v) for g in gs])
    r = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    r.p0, r.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return r


DIRS = np.array([d / np.linalg.norm(d) for d in np.random.RandomState(1).normal(size=(26, 3))])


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
                e1, e2 = p[1] - p[0], p[2] - p[0]
                nn = np.cross(e1, e2) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                L = np.linalg.norm(nn)
                nn = nn / L if L > 1e-12 else np.zeros(3)
                big = L > .004
                pts = [c] + [c * .15 + x * .85 for x in p[:12]] + ([c * t + x * (1 - t) for x in p[:12] for t in (.4, .7)] if big else [])
                seen = False
                for x in pts:
                    o = Vector(x + nn * .0015)
                    for d in DIRS:
                        d = d if d @ nn > 0 else -d
                        if tree.ray_cast(o, Vector(d))[0] is None:
                            seen = True
                            break
                    if seen:
                        break
                if seen:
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


class Face:
    """One flat facet seen from outside: x to the right, z up, both in metres from its middle."""

    def __init__(s, pts, up=None):
        pts = np.asarray(pts, float)
        c = pts.mean(0)
        n = sum(np.cross(pts[i] - c, pts[(i + 1) % len(pts)] - c) for i in range(len(pts)))
        n /= np.linalg.norm(n)
        if up is None:
            up = (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0)
        s.T, s.n = at(c, up, n), n
        q = (pts - c) @ s.T[:3, :3]
        s.poly = q[:, [0, 2]]
        A = np.column_stack([np.ones(len(q)), q[:, 0], q[:, 2], q[:, 0] * q[:, 2]])[:, :4 if len(q) > 3 else 3]
        s.fit = np.linalg.lstsq(A, q[:, 1], rcond=None)[0]
        s.lo, s.hi = s.poly.min(0), s.poly.max(0)
        s.w, s.h = s.hi - s.lo

    def uv(s, u, v):
        return s.lo[0] + s.w * u, s.lo[1] + s.h * v

    def place(s, o, T=None):
        r = []
        for g in flat(o):
            g = g.copy()
            x, z = g.v[:, 0], g.v[:, 2]
            g.v[:, 1] += np.column_stack([np.ones(len(x)), x, z, x * z])[:, :len(s.fit)] @ s.fit
            r.append(g)
        return moved(r, s.T if T is None else T @ s.T)


def sec(z, w, f, b, c=.03, x=0.0, lean=0.0):
    """Cross-section of an upright box: half-width w, front y f, back y b, cut corners. Sides 0 front, 2 +x, 4 back, 6 -x."""
    cf, cb = c if isinstance(c, tuple) else (c, c)
    p = np.array([(-w + cf, f), (w - cf, f), (w, f + cf), (w, b - cb), (w - cb, b), (-w + cb, b), (-w, b - cb), (-w, f + cf)])
    return np.column_stack([p[:, 0] + x, p[:, 1], z + lean * (p[:, 1] - f)])


def secy(y, w, z0, z1, c=.02, x=0.0, top=None):
    """Cross-section of a box lying along Y, front ones last. Sides 0 bottom, 2 +x, 4 top, 6 -x. top: half-width of the top."""
    t = w if top is None else top
    c = min(c, (z1 - z0) * .4)
    return np.array([(x - w + c, y, z0), (x + w - c, y, z0), (x + w, y, z0 + c), (x + t, y, z1 - c), (x + t - c, y, z1),
                     (x - t + c, y, z1), (x - t, y, z1 - c), (x - w, y, z0 + c)])


class Hull:
    """A closed solid through several cross-sections, and its facets (i, j): band i, side j, or 'lo' and 'hi' ends."""

    def __init__(s, bone, secs, T=None, mirror=False, core='G', up=None):
        s.bone, s.T, s.mirror, s.S = bone, T, mirror, [np.asarray(q, float) for q in secs]
        S, k = s.S, len(s.S[0])
        g = forge._stitch(S, True, 20)
        q = g.f[0]
        a, b, c = g.v[q[0]], g.v[q[1]], g.v[q[2]]
        S01 = S[0][0], S[0][1], S[1][1]
        s.flip = np.dot(np.cross(S01[1] - S01[0], S01[2] - S01[1]), np.cross(b - a, c - b)) < 0
        s.f = {}
        for i in range(len(S) - 1):
            for j in range(k):
                p = [S[i][j], S[i][(j + 1) % k], S[i + 1][(j + 1) % k], S[i + 1][j]]
                s.f[i, j] = p[::-1] if s.flip else p
        s.f['lo'], s.f['hi'] = (S[0] if s.flip else S[0][::-1]), (S[-1][::-1] if s.flip else S[-1])
        s.up, s.bands, s.k = up, len(S) - 1, k
        if core:
            put(bone, paint(g, core), T, mirror)

    def face(s, *ij):
        return Face(s.f[ij if len(ij) > 1 else ij[0]], s.up)

    def on(s, ij, o):
        """Place details on a facet. o: parts, or a function of the Face that makes them."""
        F = s.face(*(ij if isinstance(ij, tuple) else (ij,)))
        put(s.bone, F.place(o(F) if callable(o) else o, s.T), None, s.mirror)
        return s

    def dress(s, ij, key='W', **k):
        F = s.face(*(ij if isinstance(ij, tuple) else (ij,)))
        put(s.bone, F.place(plates(F.poly, key, **k), s.T), None, s.mirror)
        return s

    def skin(s, key='W', skip=(), only=None, size=.2, seed=0, ends=(), **k):
        """Panels on every facet, or on some sides only."""
        for i in range(s.bands):
            for j in range(s.k):
                if (i, j) in skip or j in skip or (only is not None and (i, j) not in only and j not in only):
                    continue
                F = s.face(i, j)
                if min(F.w, F.h) < .012:
                    continue
                s.dress((i, j), key, size=size, seed=seed + 17 * i + j, **k)
        for e in ends:
            s.dress(e, key, size=size, seed=seed + 91, **k)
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

def wheel(r, t, side=1, cap='W', hub='O', n=6, x=0, y=0, z=0):
    """Round joint cover facing along X: rim, coloured cap, sunk hub, a ring of bolts."""
    big = r > .1
    seg = 18 if big else 12
    o = [lat([(r, 0), (r, t * .55), (r * .92, t * .7), (0, t * .7)], seg, 'G'),
         lat([(r * .78, t * .6), (r * .78, t * .9), (r * .7, t), (r * .46, t), (r * .42, t * .8), (0, t * .8)] if big else
             [(r * .78, t * .6), (r * .78, t * .9), (r * .66, t), (0, t)], seg, cap),
         lat([(r * .34, t * .7), (r * .34, t * 1.05), (r * .26, t * 1.2), (0, t * 1.2)], 8, hub)]
    for i in range(n if big else 0):
        a = 2 * math.pi * i / n
        o.append(lat([(r * .06, 0), (r * .06, t * .14), (0, t * .14)], 5, 'S').move(r * .865 * math.cos(a), r * .865 * math.sin(a), t * .66))
    for g in o:
        g.rot(0, 90 * side, 0).move(x, y, z)
    return o


H = Hull('hips', [sec(1.27, .13, -.17, .17), sec(1.36, .22, -.24, .24), sec(1.52, .24, -.26, .26), sec(1.60, .19, -.2, .2)])
H.skin('G', skip=(2, 6), size=.14, seed=3, h=.014, ends=('hi',))
put('hips', sideways(lat([(0, -.40), (.11, -.40), (.13, -.36), (.13, -.27), (.105, -.26), (.105, .26), (.13, .27), (.13, .36), (.11, .40), (0, .40)], 20, 'G'), 0, .02, 1.42))
for q in (1, -1):
    put('hips', [paint(sideways(ring(.112, .012, 20, 6), q * .262, .02, 1.42), 'C')]
        + [paint(sideways(ring(.132, .007, 20, 4), q * (.285 + .03 * i), .02, 1.42), 'S') for i in (1, 2)])
# front guard: a keel of three overlapping plates
K = Hull('hips', [sec(1.13, .05, -.30, -.20, .015), sec(1.24, .11, -.36, -.18, .02), sec(1.50, .17, -.40, -.2, .03), sec(1.57, .15, -.34, -.2, .03)], core='G')
K.dress((0, 0), 'O', h=.02).dress((1, 0), 'W', h=.024, cuts=[(0, .62, 1, .62), (.5, 0, .5, .62)], keys=['W', 'W', 'O'], rec=0)
K.dress((2, 0), 'O', h=.018).skin('W', only=(1, 2, 6, 7), size=.3, seed=5, h=.018)
K.on((1, 0), lambda F: lamp(.05, .016, 0, .075, .024) + hatch(4, .035, .014, -.05, -.06, .024) + hatch(4, .035, .014, .05, -.06, .024))
K = Hull('hips', [sec(1.16, .06, .19, .27, .015), sec(1.30, .15, .2, .34, .02), sec(1.52, .19, .2, .36, .03), sec(1.58, .15, .2, .30, .03)], core='G')
K.skin('W', only=(2, 3, 4, 5, 6), size=.24, seed=8, h=.02, skip=((1, 4),)).on((1, 4), lambda F: louvre(.2, .15, 5) + plates(rect(.32, .034, 0, 0, .095), 'O'))
# waist: gear ring, bellows, struts
put('waist', lat([(0, 1.57), (.2, 1.57), (.2, 1.605), (.165, 1.615), (.18, 1.63), (.15, 1.645), (.17, 1.66), (.145, 1.675), (.165, 1.69), (.15, 1.71), (.21, 1.725), (.21, 1.76), (0, 1.76)], 24, 'G').move(0, .02))
for i in range(18):
    a = 2 * math.pi * i / 18
    put('waist', box(.03, .03, .035, 'S', .005).move(0, -.205, 1.588).rot(0, 0, math.degrees(a)).move(0, .02))
for i in range(6):
    a = math.radians(30 + 60 * i)
    put('waist', [rod((.17 * math.cos(a), .02 + .17 * math.sin(a), 1.60), (.185 * math.cos(a + .25), .02 + .185 * math.sin(a + .25), 1.74), .013, 'S', 6),
                  rod((.17 * math.cos(a), .02 + .17 * math.sin(a), 1.60), (.178 * math.cos(a + .12), .02 + .178 * math.sin(a + .12), 1.67), .02, 'C', 6)])
for x, y in ((.12, -.2), (.2, .12)):
    pipe('hips', 'chest', [(x, y * .8, 1.56), (x * 1.75, y * 1.45, 1.61), (x * 1.8, y * 1.4, 1.70), (x * 1.5, y * 1.1, 1.80)], .024, mirror=True)
# side skirts
K = Hull('tasset.L', [sec(1.08, .018, -.1, .1, .008, .74), sec(1.2, .024, -.19, .19, .01, .735), sec(1.44, .024, -.21, .21, .01, .68), sec(1.56, .02, -.14, .14, .01, .635)], mirror=True)
K.dress((1, 2), 'W', h=.022, cuts=[(0, .3, .32, 0), (.68, 0, 1, .3), (.33, .2, .33, 1), (0, .52, .33, .52)], keys=['G', 'W', 'G', 'O', 'W', 'W', 'W'], rec=.5, bolts=.7)
K.dress((0, 2), 'O', h=.024).dress((2, 2), 'W', h=.02, cuts=[(.5, 0, .5, 1)])
K.skin('G', only=(6,), size=.2, h=.01, seed=4).on((1, 2), lambda F: text('07', .075, .06, .055, .024) + hatch(3, .05, .014, .06, -.03, .024))
K.on((0, 2), lambda F: stripes(.13, .024, 5, 0, .035, .024))
put('tasset.L', [cyl(.03, .3, 10, 'S').rot(90, 0, 0).move(.625, .17, 1.57), cyl(.045, .07, 10, 'G').rot(90, 0, 0).move(.625, .055, 1.57)], None, True)

# ---------------------------------------------------------------- legs

K = Hull('leg1.L', [sec(-.02, .06, -.07, .07, .02), sec(.12, .085, -.10, .10), sec(.45, .10, -.12, .11), sec(.62, .085, -.08, .08)], T1, True)
K.skin('G', only=(4, 6), size=.22, seed=11, h=.012)
K = Hull('leg1.L', [sec(.03, .075, -.15, -.07, .02), sec(.13, .105, -.24, -.08, .03), sec(.42, .125, -.26, -.08, .035), sec(.55, .10, -.19, -.08, .03)], T1, True)  # front plate
K.skin('W', only=(0, 1, 2, 6, 7), size=.26, seed=12, h=.02, skip=((1, 0), (0, 0))).dress((0, 0), 'O')
K.dress((1, 0), 'W', cuts=[(0, .3, .5, .12), (.5, .12, 1, .3), (0, .74, 1, .74)], keys=['O', 'O', 'W', 'G'], h=.022)
K.on((1, 0), hatch(4, .06, .014, 0, -.01, .024))
K = Hull('leg1.L', [sec(.02, .03, -.10, .10, .015, .13), sec(.16, .045, -.17, .14, .02, .145), sec(.40, .05, -.19, .13, .02, .15), sec(.50, .03, -.14, .10, .015, .13)], T1, True)  # outer plate
K.skin('W', only=(1, 2, 3), size=.2, seed=14, h=.02, palt=.15, bolts=.6).skin('G', only=(0, 4), size=.3, h=.012, ends=('lo', 'hi'))
K.on((1, 2), lambda F: lamp(.07, .014, 0, .085, .022))
put('leg1.L', wheel(.135, .10, x=.15, z=L1) + wheel(.10, .05, -1, 'G', 'S', 6, x=-.09, z=L1), T1, True)
for x in (-.045, .045):  # ram body, twin
    put('ramA1.L', lat([(0, -.03), (.035, -.03), (.035, .01), (.028, .02), (.028, .25), (.034, .26), (.034, .285), (.018, .29), (0, .29)], 12, 'O' if x > 0 else 'G').move(x, 0, 0), limb(W1(0, .16, L1 - .06), W2(0, .10, L2 + .17)), True)
    put('ramA2.L', [lat([(0, -.02), (.016, -.02), (.016, .30), (0, .30)], 10, 'S').move(x, 0, 0)], limb(W2(0, .10, L2 + .17), W1(0, .16, L1 - .06)), True)
put('ramA1.L', sideways(cyl(.038, .15, 10, 'G'), -.075), limb(W1(0, .16, L1 - .06), W2(0, .10, L2 + .17)), True)
put('ramA2.L', sideways(cyl(.034, .15, 10, 'G'), -.075), limb(W2(0, .10, L2 + .17), W1(0, .16, L1 - .06)), True)
put('leg1.L', [beam2((x, .05, L1 - .10), (x, .17, L1 - .05), .05, .02, 'G', face=(1, 0, 0)) for x in (-.085, .085)], T1, True)

put('leg2.L', sideways(lat([(.13, -.13), (.15, -.11), (.15, -.05), (.12, -.04), (.12, .04), (.15, .05), (.15, .11), (.13, .13)], 16, 'G'), 0, 0, L2), T2, True)
put('leg2.L', wheel(.14, .06, 1, 'W', 'O', 8, x=.13, z=L2) + wheel(.14, .06, -1, 'W', 'S', 8, x=-.13, z=L2), T2, True)
put('leg2.L', [beam2((x, .02, L2 + .04), (x, .10, L2 + .19), .09, .025, 'G', face=(1, 0, 0)) for x in (-.09, .09)], T2, True)
K = Hull('leg2.L', [sec(.0, .06, -.07, .07, .02), sec(.12, .08, -.09, .10), sec(.6, .10, -.11, .11), sec(.80, .09, -.09, .09)], T2, True)
K.skin('G', only=(4,), size=.22, seed=21, h=.012)
# greave
K = Hull('leg2.L', [sec(.03, .17, -.19, .02, (.05, .02)), sec(.14, .215, -.25, .07, (.06, .03)), sec(.46, .19, -.25, .08, (.05, .03)), sec(.70, .15, -.20, .03, (.04, .02)), sec(.80, .12, -.15, -.02, .03)], T2, True)
K.dress((0, 0), 'G', cuts=[(.33, 0, .33, 1), (.67, 0, .67, 1)], h=.016)
K.dress((1, 0), 'W', cuts=[(.27, 0, .33, 1), (.73, 0, .67, 1), (.27, .3, .73, .3)], keys=['W', 'O', 'W', 'W'], h=.026, rec=.6, bolts=.5)
K.dress((2, 0), 'W', cuts=[(.33, 0, .3, 1), (.67, 0, .7, 1)], keys=['W', None, 'W'], h=.024)
K.on((2, 0), lambda F: louvre(.085, .19, 4))
K.skin('W', only=(1, 7), size=.3, seed=23, h=.022).skin('W', only=(2, 6), size=.36, seed=25, h=.022, rec=.5, bolts=.4, palt=.12).skin('G', only=(3, 5), size=.3, h=.014, seed=29)
K.on((1, 2), lambda F: text('07', .10, .0, .05, .025, 'O') + hatch(5, .06, .013, .02, -.09, .025))
K.on((1, 0), lambda F: stripes(.19, .03, 6, 0, -.115, .026) + lamp(.05, .012, 0, .09, .026))
# knee guard
K = Hull('leg2.L', [sec(.66, .10, -.27, -.17, (.03, .02)), sec(.78, .145, -.31, -.13, (.05, .02)), sec(.96, .125, -.29, -.15, (.05, .02)), sec(1.07, .06, -.23, -.17, (.02, .015))], T2, True)
K.skin('O', only=(0, 1, 7, 2, 6), size=.4, seed=31, h=.022, rec=.0, bolts=.4).skin('G', only=(3, 4, 5), size=.3, h=.01, seed=33)
K.on((1, 0), lambda F: plates(rect(.11, .10, .03, 0, 0), 'W', h=.036, rec=1) + [bolt(x, 0, .02) for x in (-.075, .075)])
K.on((2, 0), lambda F: hatch(3, .05, .014, 0, -.03, .024))
# calf: thruster block with two bells and a heat shield
K = Hull('leg2.L', [sec(.30, .10, .09, .20, .02), sec(.38, .15, .08, .27, .03), sec(.62, .15, .08, .28, .03), sec(.74, .10, .08, .20, .02)], T2, True)
K.skin('W', only=(1, 2, 3, 4, 5, 6), size=.3, seed=35, h=.018, rec=.4, bolts=.3, palt=.2, skip=((1, 4),))
K.on((1, 4), lambda F: louvre(.18, .15, 4) + plates(rect(.22, .03, 0, 0, .1), 'O', rec=0, bolts=0))
bell = [(.03, 0), (.045, .01), (.045, .03), (.038, .04), (.05, .07), (.066, .11), (.074, .15), (.068, .15), (.058, .11), (.042, .07), (.03, .05), (0, .05)]
for x in (-.075, .075):
    TT = T2 @ at((x, .20, .32), (0, .42, -.9))
    put('leg2.L', [lat(bell[1:], 11, 'C'), lat([(.043, .052), (.047, .09), (0, .075)], 9, 'P')], TT, True)
pipe('leg2.L', 'leg1.L', [W2(-.11, .1, .62), W2(-.17, .16, .74), W1(-.15, .12, .08), W1(-.11, .10, .2)], .022, mirror=True)
pipe('leg2.L', 'foot.L', [W2(.11, .10, .30), W2(.16, .14, .16), (FX + .14, FY + .15, .34), (FX + .10, FY + .13, .22)], .02, mirror=True)
for x in (-.05, .05):
    TT = limb(W2(0, .15, .42), (FX, FY + .2, .23))
    put('ramB1.L', lat([(0, -.03), (.03, -.03), (.03, .0), (.025, .01), (.025, .20), (.03, .21), (.03, .23), (.015, .235), (0, .235)], 10, 'G').move(x, 0, 0), TT, True)
    put('ramB2.L', lat([(0, -.02), (.014, -.02), (.014, .22), (0, .22)], 8, 'S').move(x, 0, 0), limb((FX, FY + .2, .23), W2(0, .15, .42)), True)
put('ramB1.L', sideways(cyl(.03, .15, 8, 'S'), -.075), limb(W2(0, .15, .42), (FX, FY + .2, .23)), True)
put('foot.L', sideways(cyl(.03, .16, 8, 'S'), FX - .08, FY + .2, .23), None, True)

# foot
TF = at((FX, FY, 0))
put('foot.L', sideways(cyl(.085, .26, 16, 'S'), -.13, 0, .30), TF, True)
put('foot.L', wheel(.095, .04, 1, 'O', 'S', 6, x=.12, z=.30) + wheel(.095, .04, -1, 'O', 'S', 6, x=-.12, z=.30), TF, True)
put('foot.L', [beam2((x, .03, .12), (x, 0, .32), .15, .03, 'G', face=(1, 0, 0)) for x in (-.11, .11)], TF, True)
K = Hull('foot.L', [sec(.04, .16, -.19, .18, .06), sec(.12, .185, -.22, .21, .07), sec(.19, .15, -.17, .17, .06), sec(.24, .10, -.10, .11, .04)], TF, True)
K.skin('G', only=(1, 2, 3, 4, 5, 6, 7), size=.3, seed=41, h=.013).on((0, 2), lambda F: stripes(.2, .035, 6, 0, 0, .014))
K = Hull('foot.L', [sec(.13, .15, -.26, -.10, (.05, .02)), sec(.20, .13, -.24, -.09, (.04, .02)), sec(.29, .08, -.15, -.09, (.02, .01))], TF, True)
K.skin('W', only=(0, 1, 2, 6, 7), size=.2, seed=43, h=.018, ends=('hi',)).on((1, 0), lambda F: lamp(.05, .012, 0, -.02, .02))
for n, (p, d) in TOES.items():
    TT = at(p, (0, 0, 1), (*d, 0)) @ frame4((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -.12))
    big = 1.0 if n[3] != '3' else .92
    put(n, sideways(cyl(.075, .17, 12, 'G'), -.085, 0, .12), TT, True)
    put(n, wheel(.06, .02, 1, 'S', 'O', 5, x=.085, z=.12) + wheel(.06, .02, -1, 'S', 'O', 5, x=-.085, z=.12), TT, True)
    K = Hull(n, [secy(.02, .07, .035, .16), secy(-.14, .085, .02, .19, .025, top=.06), secy(-.30 * big, .07, .012, .12, .02, top=.05), secy(-.36 * big, .05, .01, .08)], TT, True)
    K.skin('G', only=(1, 2, 6, 7), size=.3, seed=45, h=.012, bolts=.2)
    K.dress((0, 4), 'W', h=.02, rec=1).dress((1, 4), 'W', cuts=[(0, .55, 1, .55)], keys=['O', 'W'] if n[3] != '3' else ['W', 'O'], h=.024, rec=.6, bolts=1)
    K.skin('W', only=(3, 5), size=.3, h=.02, seed=47)
    K.on((1, 2), hatch(3, .05, .012, 0, -.02, .014, 'Y'))
    for x in (-.034, .034):  # two-pronged claw
        C = Hull(n, [secy(-.32 * big, .026, .01, .10, .01, x), secy(-.42 * big, .022, .0, .07, .01, x), secy(-.50 * big, .008, -.005, .012, .003, x)], TT, True, core='S')
    put(n, [rod((-.07, -.20, .10), (.07, -.20, .10), .016, 'S', 8)], TT, True)
# stabiliser: hydraulic spike beside each foot
SP = m.bones['stab.L'][0]
TS = at(SP, (.10, .02, -1), (0, -1, 0))
put('foot.L', [lat([(0, -.12), (.03, -.12), (.055, -.10), (.055, .02), (.048, .03), (.048, .20), (.058, .21), (.058, .25), (.03, .255), (0, .255)], 14, 'G').move(0, 0, 0),
               lat([(.05, .06), (.06, .06), (.06, .16), (.05, .16)], 14, 'O'), lat([(0, -.155), (.02, -.155), (.02, -.11), (0, -.11)], 8, 'S')], TS, True)
put('foot.L', [beam2((FX + .12, FY + .05, .16), (FX + .25, FY + .05, .30), .12, .06, 'G', face=(0, -1, 0)), beam2((FX + .10, FY + .05, .28), (FX + .24, FY + .05, .42), .05, .05, 'S')], None, True)
put('stab.L', [lat([(0, .10), (.032, .10), (.032, .30), (.044, .31), (.044, .335), (.03, .345), (.012, .40), (0, .43)], 10, 'S')], TS, True)
pipe('foot.L', 'foot.L', [(FX + .24, FY + .1, .50), (FX + .22, FY + .2, .44), (FX + .15, FY + .2, .3), (FX + .1, FY + .16, .2)], .016, mirror=True)

# ---------------------------------------------------------------- chest and reactor

K = Hull('chest', [sec(1.74, .30, -.28, .34, .06), sec(1.86, .44, -.42, .42, .08), sec(2.10, .60, -.50, .46, .10), sec(2.42, .62, -.42, .46, .10), sec(2.54, .46, -.24, .38, .08)])
K.skin('W', only=(1, 7), size=.26, seed=51, h=.02, skip=((2, 1), (2, 7), (1, 1), (1, 7))).skin('G', only=(2, 6), size=.2, seed=52, h=.016, bolts=.4)
K.dress((0, 0), 'W', cuts=[(.36, 0, .30, 1), (.64, 0, .70, 1)], keys=['W', 'O', 'W'], h=.022, rec=1)
K.dress((3, 0), 'G', size=.2, h=.012)
K.on((0, 0), lambda F: hatch(3, .10, .013, 0, -.03, .024))
for j in (2, 6):
    K.on((2, j), lambda F: louvre(.24, .16, 5, x=0, z=-.02))
TR = at(TURB, (0, -1, 0), (0, 0, 1))  # reactor: forward is local +Z
put('chest', lat([(.27, -.16), (.325, -.10), (.335, .06), (.32, .125), (.258, .125), (.25, .10), (.246, -.05), (0, -.05)], 32, 'G'), TR)
put('chest', [lat([(.246, -.046), (.17, -.034), (.17, -.028), (.10, -.02), (0, -.02)], 32, 'P', 60)], TR)
for i in range(8):  # segmented armour ring
    a = np.radians(np.linspace(3.2, 41.8, 5) + 45 * i)
    o_, i_ = (.342, .262) if i % 2 else (.33, .266)
    seg = np.vstack([np.column_stack([o_ * np.cos(a), o_ * np.sin(a)]), np.column_stack([i_ * np.cos(a[::-1]), i_ * np.sin(a[::-1])])])
    put('chest', [pan(seg, [(0, .022 + .010 * (i % 2)), (.007, .03 + .010 * (i % 2))], 'O' if i in (1, 5) else 'W'),
                  bolt(.302 * math.cos(math.radians(22.5 + 45 * i)), .302 * math.sin(math.radians(22.5 + 45 * i)), .03 + .010 * (i % 2), .011)], at((0, TURB[1] - .125, TURB[2])))
for i in range(13):  # turbine
    a = 360 * i / 13
    bl = Geo([(x * c - y * s, x * s + y * c, z) for r, tw in ((.06, 50), (.15, 34), (.236, 22)) for c, s in [(1, 0)]
              for x, y, z in [(r, -math.cos(math.radians(tw)) * w * .5, .035 - math.sin(math.radians(tw)) * w * .5) for w in (r * .62,)]
              + [(r, 0, .047)] + [(r, math.cos(math.radians(tw)) * w * .5, .035 + math.sin(math.radians(tw)) * w * .5) for w in (r * .62,)] + [(r, 0, .03)]],
             [(4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j) for k in range(2) for j in range(4)] + [(8, 9, 10, 11)], sharp=25)
    put('turbine', paint(bl, 'S' if i else 'O', 0, .8).rot(0, 0, a), TR)
put('turbine', [lat([(.075, .0), (.082, .03), (.07, .075), (.045, .10), (0, .115)], 14, 'G'), lat([(.05, .092), (.055, .10), (.02, .125), (0, .127)], 10, 'P')], TR)
put('chest', paint(ring(.238, .008, 28, 5), 'C').move(0, 0, .06), TR)
for i in range(3):  # shutters in front of it
    z = (-.13, 0, .13)[i]
    w = (.35, .47, .35)[i]
    sh = np.array([(-w / 2 + .03 * (i == 0), -.048), (w / 2 - .03 * (i == 0), -.048), (w / 2, 0), (w / 2 - .03 * (i == 2), .048), (-w / 2 + .03 * (i == 2), .048), (-w / 2, 0)])
    put(f'vent{i + 1}', [slab(sh, .02, 'W', .005), pan(sh * (.52, .5), [(0, .013), (.004, .016)], 'O')]
        + [pan(rect(.05, .052, .01, x, 0), [(0, .013), (.004, .017)], 'G') for x in (-w * .38, w * .38)]
        + [sideways(cyl(.009, w + .02, 6, 'S'), -w / 2 - .01, .008, 0)], at((0, -.70, 2.0 + z)))
# breast armour with intakes
K = Hull('chest', [sec(2.02, .10, -.58, -.40, .02, .47), sec(2.13, .155, -.70, -.38, .035, .485), sec(2.34, .155, -.73, -.34, .035, .485), sec(2.49, .12, -.56, -.25, .03, .47)], mirror=True)
K.skin('W', only=(1, 2, 7, 6), size=.3, seed=61, h=.018, rec=.4).dress((0, 0), 'O', h=.02)
K.dress((1, 0), 'W', cuts=[(.13, 0, .13, 1), (.87, 0, .87, 1), (.13, .2, .87, .2), (.13, .84, .87, .84)], keys=['W', 'W', 'W', None, 'W', 'W'], h=.028, rec=0, bolts=.0)
K.on((1, 0), lambda F: louvre(.165, .125, 5, x=0, z=.004, depth=.026))
K.dress((2, 0), 'O', cuts=[(.25, 0, .4, 1), (.4, 0, .55, 1)], keys=['W', 'W', 'O'], h=.024, rec=.0).dress('hi', 'W', h=.016)
K.on((1, 2), lambda F: hatch(5, .06, .014, 0, -.02, .02))
# ribs down to the waist
for i, (z, x, y) in enumerate(((1.965, .40, -.57), (1.885, .345, -.525), (1.81, .285, -.455))):
    K = Hull('chest', [sec(z - .035, .085, y, y + .14, .015, x), sec(z + .032, .10, y - .045, y + .1, .015, x + .02)], mirror=True)
    K.skin('W' if i != 1 else 'O', only=(0, 1, 2), size=.6, h=.012, rec=0, bolts=.5, seed=63 + i, ends=('hi',))
# collar, shoulder deck with its vent under a flap
K = Hull('chest', [sec(2.50, .035, -.10, .34, .015, .365), sec(2.64, .032, -.13, .34, .015, .40), sec(2.72, .018, -.05, .3, .008, .41)], mirror=True)
K.skin('W', only=(0, 1, 2, 6, 7), size=.24, h=.014, seed=66).dress((1, 2), 'O', h=.016).skin('G', only=(3, 4, 5), size=.4, h=.008)
K.on((0, 6), hatch(4, .08, .014, 0, -.02, .016))
DK = at((0, .10, 2.54), (0, 1, 0), (0, 0, 1))  # deck behind the head: seen from above, x to the right, z to the rear
put('chest', plates(rect(.70, .24, .04, 0, .15), 'G', cuts=[(.33, 0, .33, 1), (.67, 0, .67, 1)], keys=['G', None, 'G'], h=.014, rec=1, bolts=1), DK)
for sd in (1, -1):
    put('chest', louvre(.12, .10, 4, x=sd * .235, z=.15, depth=.03) + plates(rect(.10, .07, .01, sd * .20, -.02), 'O', h=.02, rec=0, bolts=1), DK)
put('chest', [out(lat([(.112, 0), (.112, .03), (.10, .042), (.088, .042), (.082, .02), (.08, .012)], 18, 'S'), 0, .15), out(lat([(.082, .010), (.03, .014), (0, .014)], 18, 'P'), 0, .15)], DK)
put('chest', [box(.17, .022, .012, 'G', .003).rot(0, a, 0).move(0, -.032, .15) for a in (0, 60, 120)] + [out(cyl(.026, .02, 8, 'O'), 0, .15, .03)], DK)
put('chest', louvre(.2, .19, 5), at((.52, .10, 2.475), (0, 1, 0), (.55, 0, 1)), True)
put('flap.L', [slab(rect(.23, .23, .03, 0, -.115), .02, 'W', .006), pan(rect(.15, .08, .015, 0, -.075), [(0, .012), (.005, .018), (.02, .018), (.022, .012)], 'O')]
    + [bolt(x, z, .01, .01) for x in (-.09, .09) for z in (-.03, -.2)] + [sideways(cyl(.014, .2, 8, 'S'), -.1, 0, 0)], at((.52, .22, 2.505), (0, 1, 0), (.55, 0, 1)), True)
put('chest', lat([(.13, -.1), (.13, .0), (.10, .012), (.12, .025), (.095, .04), (.115, .055), (.09, .07), (.11, .085), (.08, .12), (0, .12)], 16, 'R'), at((0, -.27, 2.42), (0, -.25, 1)))

# ---------------------------------------------------------------- backpack

K = Hull('chest', [sec(1.80, .28, .40, .72, .05), sec(1.92, .42, .40, .90, .08), sec(2.50, .44, .40, .97, .09), sec(2.72, .32, .38, .80, .07)])
K.skin('G', only=(2, 6), size=.22, seed=71, h=.016, bolts=.5).skin('W', only=(3, 5), size=.3, seed=72, h=.02)
K.dress((0, 4), 'O', h=.02, rec=1).dress((1, 4), 'W', cuts=[(.36, 0, .36, 1), (.64, 0, .64, 1)], keys=['W', None, 'W'], h=.024, size=.3, rec=.5, bolts=.6)
K.on((1, 4), lambda F: louvre(.16, .24, 7, x=0, z=.12) + text('07', .11, 0, -.10, .0, 'Y') + stripes(.17, .03, 5, 0, -.2, .0) + hatch(4, .1, .014, 0, -.26, 0, 'S'))
K.dress((2, 4), 'W', cuts=[(.22, 0, .22, 1), (.78, 0, .78, 1)], keys=['O', 'W', 'O'], h=.024, rec=0, bolts=1)
K.on((2, 4), lambda F: text('07', .15, 0, .01, .026, 'D', w=1.3) + lamp(.05, .012, F.uv(.11, 0)[0], -.07, .026) + lamp(.05, .012, F.uv(.89, 0)[0], -.07, .026))
PK = at((0, .59, 2.72), (0, 1, 0), (0, 0, 1))
put('chest', plates(rect(.60, .38, .05), 'W', cuts=[(.42, 0, .42, 1), (.58, 0, .58, 1), (0, .16, .42, .16), (.58, .16, 1, .16)], keys=['W', 'O', 'W', 'W', 'W'], h=.02, rec=0, bolts=.7, seed=4), PK)
for sd in (1, -1):
    put('chest', [out(lat([(.118, .0), (.118, .045), (.105, .058), (.092, .058), (.086, .03)], 18, 'G'), sd * .172, .03), out(lat([(.092, .022), (.04, .026), (0, .026)], 14, 'P'), sd * .172, .03), out(lat([(.03, .02), (.03, .05), (.018, .06), (0, .06)], 8, 'S'), sd * .172, .03)], PK)
    put('chest', [pan([(.026, -.012), (.088, -.030), (.088, .004), (.026, .012)], [(0, .046)], 'S' if i else 'O', -.04).rot(0, 51.4 * i, 0).move(sd * .172, 0, .03) for i in range(7)], PK)
put('chest', hatch(5, .05, .02, 0, -.13, .021) + stripes(.055, .05, 2, 0, .13, .021), PK)
for x in (-.255, .255):
    put('chest', grab(.12, 0, 0, .02, .035, .008), PK @ at((x, 0, -.14)))
for n, (p, d, r) in NOZ.items():
    TN = at(p, d, (0, 0, 1) if '1' in n else (0, 0, 1))
    put('chest', [lat([(r * 1.0, -.16), (r * 1.05, -.04), (r * .95, .0), (r * .7, .01), (0, .01)], 16, 'G'), paint(ring(r * .98, .012, 16, 5).move(0, 0, -.03), 'S')], TN, True)
    prof = [(r * .5, 0), (r * .62, .03), (r * .58, .05), (r * .72, .10), (r * .92, .17), (r * 1.0, .24), (r * .93, .245), (r * .84, .17), (r * .6, .09), (0, .085)]
    put(n, [lat([(q, z * r / .15) for q, z in prof], 18, 'C'), lat([(r * .66, .095 * r / .15), (r * .4, .11 * r / .15), (0, .13 * r / .15)], 14, 'P')], TN, True)
    for i in range(9):  # petals
        ang = 40 * i
        pet = pan([(-r * .27, .10 * r / .15), (r * .27, .10 * r / .15), (r * .30, .27 * r / .15), (r * .16, .33 * r / .15), (-r * .16, .33 * r / .15), (-r * .30, .27 * r / .15)], [(0, .006), (.004, .010)], 'G' if i % 3 else 'W', .006)
        pet.v[:, 1] -= r * .74 + (pet.v[:, 2] - .10 * r / .15) * .24 / (.23 / .15)
        put(n, pet.rot(0, 0, ang), TN, True)
    for i in range(3):
        a = 2.1 * i + .5
        put('chest', rod((r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), -.1), (r * .7 * math.cos(a), r * .7 * math.sin(a), .10 * r / .15), .009, 'S', 6), TN, True)
# tanks strapped to the sides
TK = at((.535, .66, 1.94))
put('chest', [lat([(0, -.05), (.05, -.045), (.092, -.01), (.10, .03), (.10, .48), (.092, .52), (.05, .555), (0, .56)], 16, 'W'),
              lat([(.104, .09), (.104, .17)], 16, 'O'), lat([(.104, .33), (.104, .41)], 16, 'O'), lat([(.10, .055), (.112, .06), (.112, .085), (.10, .09)], 16, 'G'),
              lat([(.10, .415), (.112, .42), (.112, .445), (.10, .45)], 16, 'G'), lat([(.03, .55), (.03, .60), (.045, .605), (.045, .63), (0, .635)], 8, 'S')], TK, True)
put('chest', [box(.05, .10, .035, 'G').move(-.10, 0, z) for z in (.073, .432)], TK, True)
put('chest', text('F1', .07, 0, .25, .101), TK @ at((0, 0, 0), (0, 0, 1), (.6, -1, 0)), True)
pipe('chest', 'chest', [(.535, .66, 2.56), (.50, .62, 2.68), (.36, .60, 2.74), (.30, .60, 2.66)], .022, mirror=True)
pipe('chest', 'chest', [(.52, .66, 1.88), (.48, .70, 1.78), (.34, .74, 1.76), (.24, .70, 1.84)], .022, mirror=True)
# radiator fins
for q, n in ((1, 'fin.L'), (-1, 'fin.R')):
    TF2 = at((.33, .60, 2.68), (.78, .42, .50), (.52, 0, -.70))  # local x runs backwards, z up along the fin
    ol = np.array([(-.10, -.04), (.16, -.04), (.30, .34), (.26, .56), (.16, .62), (.10, .46), (-.04, .22), (-.10, .10)])
    o = [slab(ol, .04, 'G', .012)]
    for sd in (1, 0):
        pl = plates(ol, 'W', cuts=[(0, .20, 1, .26), (0, .74, 1, .62)], keys=['G', None, 'O'], h=.034, trim=.012, rec=0, bolts=.8, seed=3)
        for j in range(6):
            zz = .155 + .042 * j
            a, b = np.interp(zz, [-.04, .10, .22, .46], [-.10, -.10, -.04, .10]) + .016, np.interp(zz, [-.04, .34, .56], [.16, .30, .26]) - .016
            pl.append(pan([(a, zz), (b, zz), (b + .006, zz + .02), (a + .008, zz + .02)], [(0, .036), (.004, .04)], 'C' if j % 2 else 'S'))
        if sd:
            for g in pl:
                g.rot(0, 0, 180).scale(-1, 1, 1)
        o += pl
    o += [pan([(.12, -.02), (.15, -.02), (.165, .05), (.135, .05)], [(0, .037)], 'T')]
    for g in o:
        g.scale(1.3, 1, 1.3)
    o = moved(o, TF2)
    put(n, o if q > 0 else [g.mirrored() for g in o])
    put('chest', moved([sideways(cyl(.03, .10, 10, 'S'), .29, .66, 2.69), box(.05, .30, .06, 'G').move(.33, .68, 2.68)], np.eye(4)) if q > 0 else
        [g.mirrored() for g in flat([sideways(cyl(.03, .10, 10, 'S'), .29, .66, 2.69), box(.05, .30, .06, 'G').move(.33, .68, 2.68)])])

# ---------------------------------------------------------------- head

K = Hull('head', [sec(2.36, .16, -.50, -.16, .05), sec(2.43, .245, -.60, -.10, .07), sec(2.475, .270, -.655, -.08, .08), sec(2.560, .258, -.560, -.08, .08), sec(2.665, .20, -.42, -.08, .06), sec(2.71, .14, -.34, -.12, .04)])
for j in (0, 1, 2, 6, 7):  # visor: one slit wrapped round the face
    F = K.face(2, j)
    r = F.poly.copy()
    r = np.array([(x, z * .60) for x, z in r])
    if j in (2, 6):  # the slit ends beside the ear
        r = clip(r, np.array((F.lo[0] + F.w * .45, 0)) if j == 6 else np.array((F.hi[0] - F.w * .45, 0)), np.array((1., 0)) if j == 6 else np.array((-1., 0)))
    K.on((2, j), [pan(F.poly, [(0, .002)], 'D'), pan(r, [(0, .006)], 'T')])
K.dress((1, 0), 'W', cuts=[(.42, 0, .42, 1), (.58, 0, .58, 1)], keys=['W', 'G', 'W'], h=.018, rec=0).dress((1, 1), 'W', h=.018).dress((1, 7), 'W', h=.018)
K.skin('W', only=(1, 2, 6, 7), size=.16, seed=81, h=.014, skip=[(i, j) for i in (0, 1, 2) for j in range(8)], rec=.5, bolts=.5)
K.skin('W', only=(4, 3, 5), size=.2, seed=82, h=.012, skip=[(0, 4), (1, 4)]).dress('hi', 'W', h=.012).dress((3, 0), 'W', cuts=[(.4, 0, .4, 1), (.6, 0, .6, 1)], h=.014)
for i in range(7):  # breather grille under the visor
    x = (i - 3) * .042
    put('head', beam2((x, -.535 + .012 * abs(i - 3) * .4, 2.365), (x * 1.12, -.605 + .02 * abs(i - 3) * .5, 2.432), .02, .03, 'G' if i % 2 else 'S', .006))
put('head', [pan(rect(.27, .07, .01), [(0, .004)], 'P')], at((0, -.553, 2.395), (0, -1.4, 1)))
eye = [pan(ngon(1, 6) * (.050, .030), [(0, .008), (.004, .012)], 'T')]
eye[0].col[:, :3] = rgb('#f2fffd')
put('eye', eye, at((0, -.6125, 2.5215), (0, .095, .085)))
# brow: a heavy chevron over the slit
bs = lambda x, y, z, k: np.array([(x, y + .22 * k, z + .035), (x, y + .02, z), (x, y - .02, z + .012), (x, y - .012, z + .055), (x, y + .17 * k, z + .115)])
K = Hull('head', [bs(.008, -.592, 2.545, .8), bs(.15, -.562, 2.562, .8), bs(.268, -.455, 2.585, .7), bs(.322, -.27, 2.60, .4)], mirror=True)
K.skin('W', size=.3, h=.011, seed=84, rec=.35, bolts=.3, ends=('hi',))
K.on((1, 3) if K.face(1, 3).n[2] > .2 else (1, 1), lambda F: lamp(.045, .012, .01, 0, .011))
# crest
K = Hull('head', [secy(-.06, .025, 2.64, 2.73, .01, top=.012), secy(-.36, .034, 2.66, 2.80, .012, top=.014), secy(-.50, .032, 2.60, 2.755, .012, top=.013), secy(-.632, .018, 2.535, 2.60, .008, top=.010)])
K.skin('O', only=(1, 2, 3, 4, 5, 6, 7), size=.5, h=.008, rec=0, bolts=0, ends=('hi',))
K.on((1, 2), hatch(3, .06, .013, 0, -.02, .009)).on((1, 6), hatch(3, .06, .013, 0, -.02, .009))
# cheek guards and chin
K = Hull('head', [sec(2.325, .016, -.52, -.36, .008, .185), sec(2.40, .028, -.62, -.24, .012, .245), sec(2.49, .026, -.60, -.16, .012, .285)], mirror=True)
K.skin('W', only=(0, 1, 2, 7), size=.18, h=.013, seed=86, rec=.5, bolts=.6, palt=.2).skin('G', only=(3, 4, 5, 6), size=.4, h=.006)
K.on((1, 2), lambda F: hatch(4, .07, .012, -.05, -.02, .014))
K = Hull('head', [sec(2.335, .06, -.62, -.42, .02), sec(2.375, .10, -.665, -.42, .025), sec(2.41, .085, -.65, -.46, .02)])
K.skin('O', only=(0, 1, 2, 6, 7), size=.4, h=.01, rec=0, ends=('hi',)).on((0, 0), lambda F: hatch(2, .05, .014, 0, -.008, .011))
# ears and antennas
put('head', wheel(.082, .05, 1, 'W', 'T', 0, .285, -.30, 2.56), None, True)
EL = at((.335, -.30, 2.56), (.30, .80, .80), (1, 0, -.3))   # local x backwards (left side), z up along the blade
fin = np.array([(-.035, -.05), (.035, -.05), (.06, .18), (.035, .62), (.015, .68), (-.012, .46), (-.045, .12)])
put('antenna.L', [slab(fin, .022, 'G', .006)] + plates(fin, 'W', cuts=[(0, .28, 1, .34), (0, .66, 1, .72)], keys=['G', 'W', 'O'], h=.018, trim=.004, rec=0, bolts=1, b=.004)
    + [g.rot(0, 0, 180).scale(-1, 1, 1) for g in plates(fin, 'W', cuts=[(0, .28, 1, .34), (0, .66, 1, .72)], keys=['G', 'W', 'O'], h=.018, trim=.004, rec=0, bolts=0, b=.004)], EL)
fin2 = np.array([(-.02, -.02), (.05, -.02), (.16, .26), (.14, .28), (.05, .16)])
put('antenna.L', [slab(fin2, .018, 'O', .005), cyl(.03, .05, 10, 'S').rot(90, 0, 0).move(0, .02, 0)], EL)
ER = at((-.335, -.30, 2.56), (-.30, .80, .80), (-1, 0, -.3))  # right: twin blade and a whip
put('antenna.R', [slab(fin * (-.9, .62), .022, 'G', .006)] + plates(fin * (-.9, .62), 'W', cuts=[(0, .3, 1, .3), (0, .66, 1, .66)], keys=['G', 'W', 'O'], h=.018, trim=.004, rec=0, bolts=1, b=.004), ER)
put('antenna.R', [lat([(.016, -.04), (.016, .10), (.009, .12), (.009, .36), (.005, .38), (.005, .76), (0, .77)], 7, 'S').move(-.075, 0, 0), ball(.013, 8, 6).move(-.075, 0, .77).paint('#7ffff0').use(TEAL),
                  paint(ring(.013, .006, 8, 4), 'O').move(-.075, 0, .24), cyl(.03, .05, 10, 'S').rot(90, 0, 0).move(0, .02, 0), box(.10, .03, .035, 'G').move(-.04, 0, .0)], ER)
put('head', port(.034, 0, 0, .012, 'T', 'S', 10) + port(.019, .052, -.006, .012, 'P', 'S', 8), Face([(-.19, -.44, 2.65), (-.07, -.47, 2.65), (-.07, -.36, 2.71), (-.19, -.33, 2.71)]).T)
pipe('head', 'chest', [(.12, -.12, 2.46), (.20, .02, 2.44), (.22, .10, 2.50), (.18, .16, 2.54)], .02, mirror=True)
pipe('head', 'chest', [(.05, -.10, 2.42), (.07, .02, 2.46), (.08, .12, 2.60), (.08, .24, 2.56)], .017, mirror=True)
# chin cannon
TG = at((0, -.44, 2.29), (0, -1, 0), (0, 0, 1))
put('head', [box(.05, .10, .10, 'G').move(x, -.44, 2.33) for x in (-.075, .075)])
put('chin', [sideways(cyl(.055, .12, 12, 'S'), -.06, 0, 0).move(0, 0, 0), lat([(.045, -.09), (.062, -.07), (.062, .12), (.05, .14), (.036, .145), (.036, .20), (.044, .21), (.044, .24), (.036, .25), (.036, .30), (.052, .31), (.055, .40), (.046, .41), (.03, .41), (.026, .36), (0, .36)], 14, 'G'),
             lat([(.066, .0), (.066, .05)], 14, 'O'), lat([(.029, .365), (0, .372)], 10, 'P')]
    + [rod((x, -.045, .02), (x, -.045, .28), .010, 'S', 6) for x in (-.032, .032)]
    + [box(.012, .115, .03, 'D', .002).rot(0, 0, a).move(0, 0, .355) for a in (0, 60, 120)], TG)

# ---------------------------------------------------------------- shoulders and upper arms

K = Hull('shoulder.L', [sec(2.17, .13, -.24, .22, .04, 1.02), sec(2.30, .23, -.37, .32, .08, 1.02), sec(2.50, .23, -.36, .31, .08, 1.00), sec(2.62, .14, -.22, .2, .06, .96)], mirror=True)
K.skin('W', only=(1, 2, 3, 7, 6), size=.4, seed=101, h=.022, rec=.6, bolts=.6).skin('G', only=(4, 5), size=.5, h=.014, seed=103)
K.dress((1, 0), 'W', cuts=[(.34, 0, .22, 1), (.72, 0, .60, 1)], keys=['W', 'O', 'W'], h=.024, bolts=1, rec=.4)
K.dress((2, 0), 'W', cuts=[(.33, 0, .33, 1), (.7, 0, .7, 1)], keys=['W', 'O', 'W'], h=.022).dress((0, 0), 'G', h=.014)
K.dress('hi', 'W', cuts=[(0, .74, 1, .74), (0, .30, 1, .30)], keys=['O', 'W', 'O'], h=.022, rec=0, bolts=1)
K.on('hi', lambda F: grab(.13, 0, .01, .022, .035) + hatch(2, .10, .014, 0, -.045, .023) + stripes(.17, .035, 5, 0, .165, .023) + lamp(.06, .014, 0, -.155, .022))
K.on((2, 2), lambda F: port(.03, .05, 0, .024, 'D') + port(.03, -.05, 0, .024, 'D'))
K.on((1, 0), lambda F: lamp(.06, .014, F.uv(.18, 0)[0], -.05, .024))
for i, z in enumerate((2.17, 2.06)):  # lames under the pauldron
    K = Hull('shoulder.L', [sec(z - .07, .012, -.20 + .03 * i, .18 - .03 * i, .006, 1.225 - .03 * i), sec(z + .05, .014, -.27 + .03 * i, .24 - .03 * i, .006, 1.255 - .03 * i)], mirror=True)
    K.dress((0, 2), 'O' if i == 0 else 'W', h=.016, rec=0, bolts=1, cuts=[(.3, 0, .3, 1), (.7, 0, .7, 1)] if i else [])
    K.dress((0, 0), 'W', h=.01)
put('shoulder.L', sideways(lat([(.12, -.02), (.15, 0), (.15, .10), (.12, .12), (.12, .30), (0, .30)], 16, 'G'), .56, .04, 2.29), None, True)
put('shoulder.L', [paint(sideways(ring(.155, .010, 18, 5), .60 + .03 * i, .04, 2.29), 'S' if i else 'C') for i in range(3)], None, True)

TU = limb(ELB, SHO)
LU = float(np.linalg.norm(np.subtract(ELB, SHO)))
K = Hull('arm1.L', [sec(0, .06, -.07, .07, .02), sec(.12, .08, -.09, .09), sec(.46, .085, -.10, .10), sec(.56, .09, -.09, .09)], TU, True)
K.skin('G', only=(4, 6), size=.2, seed=111, h=.012)
K = Hull('arm1.L', [sec(.08, .10, -.14, .05, .03, .03), sec(.18, .13, -.18, .08, .04, .03), sec(.36, .13, -.18, .08, .04, .03), sec(.46, .10, -.13, .05, .03, .03)], TU, True)
K.skin('W', only=(0, 1, 2, 3, 7), size=.3, seed=112, h=.02, rec=.5, bolts=.6).dress((0, 0), 'O').on((1, 2), lambda F: hatch(5, .07, .014, 0, -.03, .022)).on((1, 0), lambda F: lamp(.06, .014, 0, .04, .022))
put('arm1.L', wheel(.11, .055, 1, 'W', 'O', 6, x=.10) + wheel(.11, .055, -1, 'W', 'S', 6, x=-.10), TU, True)
put('arm1.L', sideways(cyl(.10, .2, 14, 'G'), -.10), TU, True)
for x in (-.035, .035):
    put('ramC1.L', lat([(0, -.02), (.026, -.02), (.026, .01), (.021, .02), (.021, .25), (.026, .255), (.026, .28), (.013, .285), (0, .285)], 9, 'G').move(x, 0, 0), limb((1.0, .22, 2.16), (1.10, .10, 1.66)), True)
    put('ramC2.L', lat([(0, -.02), (.012, -.02), (.012, .30), (0, .30)], 7, 'S').move(x, 0, 0), limb((1.10, .10, 1.66), (1.0, .22, 2.16)), True)

# ---------------------------------------------------------------- left forearm and fist

TA = at(ELB, np.subtract(WRI, ELB), (0, 0, 1))  # forward is +Z, up is -Y, inwards is +X
K = Hull('arm2.L', [sec(-.08, .055, -.06, .06, .02), sec(.04, .085, -.09, .09), sec(.44, .085, -.09, .09), sec(.55, .07, -.07, .07)], TA)
K.skin('G', only=(3, 4, 5), size=.2, seed=121, h=.012)
K = Hull('arm2.L', [sec(.03, .115, -.17, .06, .04), sec(.13, .16, -.23, .09, .06), sec(.34, .15, -.21, .10, .05), sec(.46, .115, -.15, .08, .04)], TA)
K.skin('W', only=(1, 2, 3, 5, 6, 7), size=.22, seed=122, h=.022, rec=.5, bolts=.5, palt=.1).dress('lo', 'G', h=.01)
K.dress((0, 0), 'O').dress((1, 0), 'W', cuts=[(.3, 0, .3, 1), (.7, 0, .7, 1)], keys=['W', None, 'W'], h=.026).on((1, 0), lambda F: louvre(.10, .19, 6))
K.dress((2, 0), 'O', h=.022).on((1, 6), lambda F: text('07', .10, 0, .03, .024, 'O') + stripes(.13, .025, 5, 0, -.055, .024))
put('arm2.L', [lat([(.09, .47), (.105, .48), (.105, .52), (.09, .53)], 14, 'S'), lat([(.075, .52), (.09, .53), (.09, .56), (.07, .57), (0, .57)], 14, 'G')], TA)
pipe('arm2.L', 'arm1.L', [tuple((TA @ (.08, .06, .12, 1))[:3]), tuple((TA @ (.13, .10, -.02, 1))[:3]), tuple((TU @ (-.13, .02, .10, 1))[:3]), tuple((TU @ (-.09, .04, .22, 1))[:3])], .018)
K = Hull('hand.L', [sec(.0, .065, -.05, .05, .02), sec(.08, .14, -.06, .06, .025), sec(.215, .15, -.05, .05, .02)], TH)
K.skin('G', only=(4,), size=.12, seed=131, h=.012, ends=('hi',))
K = Hull('hand.L', [sec(.04, .09, -.085, -.04, .02), sec(.10, .135, -.11, -.04, .025), sec(.21, .14, -.095, -.04, .02)], TH)
K.skin('W', only=(0, 1, 2, 6, 7), size=.4, seed=132, h=.014).dress((1, 0), 'W', cuts=[(.27, 0, .27, 1), (.5, 0, .5, 1), (.73, 0, .73, 1)], keys=['W', 'O', 'O', 'W'], h=.018, bolts=.5)
put('hand.L', sideways(cyl(.075, .16, 12, 'S'), -.08, 0, 0), TH)


def finger(n, T, L, w, tip, top='W'):
    """One phalanx: knuckle drum, shaft, armour cap, side pins."""
    put(n, [sideways(cyl(w * .56, w * 1.06, 10, 'S'), -w * .53, 0, 0), sideways(cyl(w * .3, w * 1.24, 6, 'O'), -w * .62, 0, 0)], T)
    K = Hull(n, [sec(w * .1, w * .40, -w * .42, w * .42, w * .12), sec(L * .55, w * .44, -w * .46, w * .46, w * .12), sec(L * (.86 if not tip else 1.0), w * (.36 if not tip else .22), -w * (.38 if not tip else .2), w * (.38 if not tip else .42), w * .08)], T)
    K = Hull(n, [sec(w * .42, w * .42, -w * .66, -w * .2, w * .14), sec(L * .55, w * .46, -w * .72, -w * .2, w * .14), sec(L * (.88 if not tip else 1.06), w * (.38 if not tip else .16), -w * (.6 if not tip else .28), -w * .1, w * .06)], T, core=top)
    put(n, [pan(rect(w * .5, L * .28, 0, 0, L * .52), [(0, w * .72 + .004)], 'G' if top != 'G' else 'O', -w * .6)], T)


for n, (x, z, L, k) in FING.items():
    finger(n, TH @ frame4((1, 0, 0), (0, 1, 0), (0, 0, 1), (x, 0, z)), L, .070 if n[1] in '23' else .064, k == 2, 'W' if k < 2 else 'G')
for n, a, b in (('thumb1', (.13, .02, .07), (.2, .03, .15)), ('thumb2', (.2, .03, .15), (.235, .035, .26))):
    finger(n, TH @ at(a, np.subtract(b, a), (.75, -.66, 0)), float(np.linalg.norm(np.subtract(b, a))), .07, n == 'thumb2', 'W')

# ---------------------------------------------------------------- the cannon

TC = at((CX, ELBR[1], CZ), (0, -1, 0), (0, 0, 1))  # forward is +Z, up is -Y, outwards is +X
put('arm2.R', wheel(.125, .06, 1, 'W', 'O', 6, x=.145) + wheel(.125, .06, -1, 'W', 'S', 6, x=-.145), TC @ at((0, -.04, 0)))
K = Hull('arm2.R', [sec(-.24, .12, -.11, .12, .04), sec(-.13, .19, -.17, .19, .06), sec(.56, .20, -.18, .20, .06), sec(.68, .16, -.15, .16, .05)], TC)
K.skin('G', only=(3, 4, 5), size=.24, seed=141, h=.016, bolts=.5).dress('lo', 'G', h=.012).on('lo', port(.05, 0, 0, .012, 'P', 'S') + [bolt(x, z, .012) for x in (-.06, .06) for z in (-.06, .06)])
K.skin('W', only=(1, 2, 6, 7), size=.3, seed=142, h=.026, rec=.5, bolts=.5, palt=.12, skip=((1, 2), (1, 6)))
for j in (2, 6):
    K.dress((1, j), 'W', cuts=[(0, .32, 1, .24), (0, .72, 1, .80), (.5, .28, .5, .76)], keys=['W', 'O', 'W', 'W'], h=.03, rec=.3, bolts=.7)
K.dress((0, 0), 'O', h=.024).dress((1, 0), 'G', h=.01, size=.2).dress((2, 0), 'O', h=.024)
# markings run along the barrel, so they get their own frame
MK = lambda q, z, y=0: TC @ at((q * .236, y, z), (0, -1, 0), (q, 0, 0))
for q in (1, -1):
    put('arm2.R', text('IGNIS-07', .072, 0, 0, 0, 'D', gap=.3), MK(q, .24, -.035))
    put('arm2.R', stripes(.34, .03, 9, 0, 0, 0), MK(q, .24, .115))
    put('arm2.R', hatch(5, .05, .013, 0, 0, 0), MK(q, .48, -.06))
    put('arm2.R', lamp(.012, .07, 0, 0, 0), MK(q, .02, -.02))
for n, z0 in (('fins1', .40), ('fins2', .10)):  # cooling fins that rise when hot
    put('arm2.R', [box(.30, .05, .27, 'G').move(0, -.205, z0 + .06), pan(rect(.24, .20, 0, 0, z0 + .06), [(0, .232)], 'P', -.2)], TC)
    for i in range(7):
        f_ = slab([(-.13, -.09), (.13, -.09), (.13, .05), (.09, .085), (-.09, .085), (-.13, .05)], .012, 'S' if i % 2 else 'G', .004)
        put(n, f_.rot(90, 0, 0).move(0, -.245, z0 - .03 + .031 * i), TC)
    put(n, [box(.03, .03, .24, 'O', .006).move(x, -.29, z0 + .06) for x in (-.1, .1)], TC)
put('arm2.R', [beam2((x, .13, -.18), (x, .13, .60), .05, .05, 'S', .008) for x in (-.12, .12)], TC)
put('arm2.R', grab(.16, 0, 0, 0, .05, .011, True), TC @ at((-.232, .06, .42), (0, 0, 1), (-1, 0, 0)))
# ammo drum with its cradle and feed chute
TD = TC @ at((.33, .20, .26))
put('drum', [lat([(.05, -.17), (.165, -.17), (.18, -.155), (.18, -.10), (.165, -.09), (.165, .09), (.18, .10), (.18, .155), (.165, .17), (.05, .17), (.05, .20), (0, .20)], 20, 'G'), lat([(.169, -.05), (.169, .05)], 20, 'O')], TD)
for i in range(10):
    a = 2 * math.pi * i / 10
    put('drum', [lat([(.026, .165), (.026, .195), (.012, .215), (0, .215)], 7, 'C').move(.125 * math.cos(a), .125 * math.sin(a), 0), box(.03, .012, .15, 'W' if i % 2 else 'S', .004).rot(0, 0, 36 * i + 90).move(.172 * math.cos(a), .172 * math.sin(a), 0)], TD)
put('drum', wheel(.07, .03, 1, 'S', 'O', 0).__class__([g.rot(0, 90, 0).move(0, 0, -.165) for g in wheel(.07, .03, 1, 'S', 'O', 0)]), TD)
put('arm2.R', [beam2((.16, .12, .07), (.34, .20, .07), .08, .035, 'G', face=(0, 0, 1)), beam2((.16, .12, .47), (.34, .20, .47), .08, .035, 'W', face=(0, 0, 1)), cyl(.035, .44, 8, 'S').move(.33, .20, .05)], TC)
for i in range(7):  # chute: overlapping links
    t = i / 6
    p = (.33 - .16 * t - .03 * math.sin(math.pi * t), .02 - .10 * math.sin(math.pi * t * .9) - .06 * t, .26)
    put('arm2.R', box(.055, .035, .17, 'S' if i % 2 else 'G', .008).rot(0, 0, 12 - 80 * t).move(*p), TC)
put('arm2.R', [box(.09, .07, .24, 'O', .012).move(.20, -.10, .26)], TC)
# recoiling sleeve
put('slide', [lat([(.13, .56), (.175, .60), (.175, .74), (.195, .76), (.195, .90), (.17, .93), (.15, .93), (.15, .86), (0, .86)], 12, 'G')], TC)
for i in range(6):
    a = 60 * i
    put('slide', [pan(rect(.165, .22, .02, 0, .75), [(0, .19), (.008, .198), (.03, .198), (.034, .19)], 'O' if i in (0, 3) else 'W', -.15), bolt(-.055, .67, .197), bolt(.055, .67, .197), pan(rect(.07, .014, 0, 0, .75), [(0, .194)], 'T' if i in (1, 5) else 'D', -.18)], TC @ at((0, 0, 0), (0, 0, 1), (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)))
for i in range(3):
    a = math.radians(90 + 120 * i)
    put('slide', rod((.15 * math.cos(a), .15 * math.sin(a), .40), (.15 * math.cos(a), .15 * math.sin(a), .60), .022, 'S', 8), TC)
K = Hull('slide', [sec(.62, .035, -.30, -.17, .01), sec(.72, .045, -.315, -.17, .012), sec(1.20, .04, -.285, -.20, .012), sec(1.36, .02, -.245, -.20, .008)], TC)  # top rail
K.skin('W', only=(0, 1, 2, 6, 7), size=.22, seed=145, h=.01, rec=.4, bolts=.3).dress((2, 0), 'O', h=.012).dress((2, 2), 'O', h=.012).dress((2, 6), 'O', h=.012)
K = Hull('slide', [sec(.64, .05, .17, .33, .015), sec(.76, .06, .17, .37, .02), sec(1.10, .045, .18, .33, .015), sec(1.24, .02, .19, .27, .008)], TC)  # keel with a grip and a lamp
K.skin('W', only=(1, 2, 3, 4, 5, 6), size=.22, seed=146, h=.012, rec=.4, bolts=.5, palt=.2)
put('slide', [beam2((0, .20, 1.10), (0, .185, 1.32), .05, .05, 'G')], TC)
# barrels
for i in range(6):
    a = math.radians(60 * i)
    x, y = .112 * math.cos(a), .112 * math.sin(a)
    put('barrels', [lat([(.040, .84), (.040, 1.00), (.047, 1.01), (.047, 1.16), (.034, 1.18), (.034, 1.50), (.046, 1.52), (.046, 1.74), (.038, 1.755), (.027, 1.755), (.024, 1.66), (0, 1.66)], 10, 'G' if i % 2 else 'S').move(x, y, 0),
                    lat([(.026, 1.665), (0, 1.675)], 8, 'P').move(x, y, 0), lat([(.050, 1.04), (.050, 1.07)], 10, 'C').move(x, y, 0), lat([(.050, 1.10), (.050, 1.13)], 10, 'C').move(x, y, 0)], TC)
for z, r, k in ((.97, .172, 'G'), (1.34, .160, 'O'), (1.60, .176, 'W')):
    put('barrels', [lat([(.09, z - .035), (r - .012, z - .035), (r, z - .022), (r, z + .022), (r - .012, z + .035), (.09, z + .035)], 18, k)], TC)
    put('barrels', [bolt(0, 0, 0, .012).move(0, 0, 0).rot(0, 0, 0).move(0, -r, z).rot(0, 0, 30 + 60 * i) for i in range(6)], TC)
put('barrels', [cyl(.05, .80, 10, 'S').move(0, 0, .86), lat([(.05, 1.64), (.06, 1.66), (.035, 1.72), (0, 1.74)], 10, 'O')], TC)
pipe('arm2.R', 'arm1.R', [tuple((TC @ (.1, -.12, -.2, 1))[:3]), tuple((TC @ (.17, -.24, -.30, 1))[:3]), (-1.24, .30, 2.02), (-1.12, .16, 2.12)], .03)
pipe('arm2.R', 'arm1.R', [tuple((TC @ (-.1, -.12, -.2, 1))[:3]), tuple((TC @ (-.15, -.22, -.32, 1))[:3]), (-.92, .34, 2.00), (-.94, .16, 2.10)], .03)
pipe('arm2.R', 'chest', [tuple((TC @ (-.12, .02, -.22, 1))[:3]), tuple((TC @ (-.20, .02, -.42, 1))[:3]), (-.66, .70, 1.76), (-.36, .74, 1.95)], .036)

# ---------------------------------------------------------------- missile pod

K = Hull('pod', [secy(.44, .26, 2.70, 3.05, .05, POD[0]), secy(.34, .355, 2.64, 3.13, .06, POD[0]), secy(-.32, .365, 2.64, 3.14, .06, POD[0]), secy(-.40, .355, 2.65, 3.13, .05, POD[0])])
K.skin('W', only=(1, 2, 3, 4, 5, 6, 7), size=.3, seed=151, h=.022, rec=.5, bolts=.5, skip=((1, 2), (1, 6), (1, 4))).skin('G', only=(0,), size=.4, h=.014)
PT = at((POD[0], .01, 3.135), (0, 1, 0), (0, 0, 1))
put('pod', plates(rect(.61, .64), 'W', cuts=[(.16, 0, .16, 1), (.84, 0, .84, 1), (.16, .22, .84, .22), (.16, .76, .84, .76), (0, .34, .16, .24), (.84, .24, 1, .34), (0, .72, .16, .80), (.84, .80, 1, .72)], keys=['O', 'W', 'O', 'W', 'W', 'W', 'O', None, 'O'], h=.026, rec=0, bolts=1, seed=6), PT)
put('pod', louvre(.38, .13, 4, z=.245, depth=.03, tilt=30) + text('07', .25, 0, -.005, .027, 'D', w=1.3) + stripes(.38, .05, 9, 0, -.265, .028) + hatch(4, .05, .016, -.255, -.02, .027) + hatch(4, .05, .016, .255, -.02, .027), PT)
for x in (-.255, .255):
    put('pod', grab(.12, 0, 0, .026, .04, .009, True), PT @ at((x, 0, .12)))
for j in (2, 6):
    K.dress((1, j), 'W', cuts=[(0, .3, 1, .3), (.34, .3, .24, 1), (.72, .3, .62, 1)], keys=['G', 'W', 'O', 'W'], h=.026, rec=.4, bolts=.7)
    K.on((1, j), hatch(5, .10, .014, -.12, -.17, .027, 'Y'))
put('pod', text('07', .16, 0, 0, 0, 'D'), at((POD[0] - .393, .17, 2.955), (0, 0, 1), (-1, 0, 0)))
K.on('lo', lambda F: louvre(.32, .20, 5, x=0, z=0) + plates(rect(.40, .05, .01, 0, .15), 'O'))
for i in range(6):
    x, z = POD[0] + PX[i % 3], PZ[i // 3]
    put('pod', [lat([(.105, -.04), (.105, .055), (.098, .062), (.088, .062), (.084, .05), (.084, .012), (0, .012)], 16, 'G'), lat([(.082, .014), (0, .015)], 12, 'D')], at((x, PY + .025, z), (0, -1, 0), (0, 0, 1)))
    top = i // 3 == 1
    zz = -.115 if top else .115
    lid = rect(.222, .222, .028, 0, zz)
    put(f'lid{i + 1}', [slab(lid, .022, 'W', .006), pan(ngon(.075, 8, 0, zz, 22.5), [(0, .011), (.006, .020), (.02, .020), (.024, .012)], 'O' if i in (0, 4, 2) else 'W')]
        + [bolt(a, zz + b, .010, .010) for a in (-.088, .088) for b in (-.088, .088)] + [sideways(cyl(.013, .05, 6, 'S'), a - .025, .004, 0) for a in (-.07, .07)]
        + [pan(rect(.09, .018, 0, 0, zz - .092 if not top else zz + .092), [(0, .014)], 'Y')], at((x, PY - .07, z + (.115 if top else -.115))))
for x in (-.355, -.1175, .1175, .355):
    put('pod', box(.02, .07, .50, 'G', .005).move(POD[0] + x, PY + .0, 2.89))
for z in (2.652, 2.89, 3.128):
    put('pod', box(.71, .07, .02, 'G', .005).move(POD[0], PY + .0, z))
for x in (-.41, .41):  # trunnion
    put('pod', sideways(cyl(.07, .04, 14, 'S'), POD[0] + x - .02, .10, 2.80))
    put('shoulder.R', [beam2((POD[0] + x * .8, .10, 2.52), (POD[0] + x, .10, 2.80), .20, .035, 'G', face=(1, 0, 0))])
put('shoulder.R', wheel(.075, .03, -1, 'O', 'S', 0, POD[0] - .43, .10, 2.80) + wheel(.075, .03, 1, 'O', 'S', 0, POD[0] + .43, .10, 2.80))
put('shoulder.R', [lat([(.20, -.02), (.22, .0), (.22, .035), (.18, .05), (0, .05)], 18, 'G').move(POD[0], .10, 2.58)] + [box(.62, .22, .05, 'G').move(POD[0], .10, 2.56)])
pipe('shoulder.R', 'pod', [(-.80, .28, 2.44), (-.72, .52, 2.55), (-.86, .60, 2.80), (-.96, .46, 2.86)], .026)
pipe('shoulder.R', 'pod', [(-.94, .30, 2.44), (-.94, .58, 2.50), (-1.10, .62, 2.76), (-1.16, .46, 2.84)], .026)
for i, p in enumerate(MS0):  # missiles, with their flame already lit inside the tube
    put(f'missile{i + 1}', [lat([(.045, -.17), (.052, -.15), (.052, .10), (.046, .12), (.052, .13), (.052, .16)], 8, 'W'), lat([(.052, .16), (.046, .22), (.028, .28), (0, .315)], 8, 'O'),
                            lat([(.055, -.05), (.055, -.01)], 8, 'O')]
        + [slab([(.045, -.17), (.11, -.19), (.11, -.12), (.045, -.05)], .008, 'G', .002).rot(0, 0, 45 + 90 * k) for k in range(4)]
        + [lat([(.03, -.20), (.045, -.25), (.03, -.36), (.012, -.48), (0, -.56)], 7, 'P')], at(p, (0, -1, 0), (0, 0, 1)))
for i, p in enumerate(SHELL0):
    put(f'shell{i + 1}', [lat([(0, -.10), (.034, -.10), (.034, -.085), (.026, -.08), (.03, -.07), (.03, .07), (.022, .10), (.018, .10), (.016, .06), (0, .06)], 10, 'C'), lat([(.0315, -.02), (.0315, .01)], 10, 'O')], at(p, (0, -1, 0), (0, 0, 1)))

# ---------------------------------------------------------------- shield bank

TS2 = at(SH)
mid = np.array([(-.41, -.48), (-.27, -.68), (.27, -.68), (.41, -.48), (.41, .48), (.27, .68), (-.27, .68), (-.41, .48)])
put('shield', slab(mid, .05, 'G', .012), TS2)
F0 = [slab(mid, .05, 'G')]
front = plates(mid, 'W', cuts=[(.27, 0, .27, 1), (.73, 0, .73, 1), (0, .18, .27, .24), (.73, .24, 1, .18), (0, .80, .27, .74), (.73, .74, 1, .80), (.27, .22, .73, .22), (.27, .80, .73, .80)],
               keys=['O', 'W', 'O', 'W', None, 'W', 'O', 'W', 'O'], h=.05, trim=.012, rec=.8, bolts=.8, seed=161, b=.009)
front += [pan(rect(.355, .765, 0, 0, .015), [(0, .03)], 'G', -.02)]
front += plates(rect(.355, .765, .03, 0, .015), 'W', cuts=[(0, .32, 1, .32), (0, .70, 1, .70)], keys=['W', 'G', 'W'], h=.052, trim=.012, rec=0, bolts=1, seed=163, b=.009)
front += text('07', .19, 0, .28, .052, 'O', w=1.3) + stripes(.27, .045, 7, 0, -.30, .052) + hatch(4, .12, .018, 0, -.22, .052)
front += [out(lat([(.10, .035), (.10, .055), (.088, .066), (.07, .066), (.062, .052), (0, .052)], 18, 'S'), 0, .008), out(lat([(.06, .05), (.045, .066), (0, .070)], 14, 'T'), 0, .008)]  # barrier emitter
front += [pan(ngon(.022, 6, .125 * math.cos(a), .008 + .125 * math.sin(a), 30), [(0, .056), (.004, .06)], 'G') for a in np.arange(6) * math.pi / 3 + math.pi / 6]
put('shield', front, TS2)
back = [box(.07, .02, 1.1, 'S').move(0, .03, 0), box(.07, .24, .16, 'G').move(0, .15, 0), sideways(cyl(.055, .12, 12, 'S'), -.06, .29, 0)] + [box(.07, .10, .05, 'O').move(0, .07, z) for z in (-.3, .3)]
put('shield', back, TS2)
for q, sd in (('L', 1), ('R', -1)):
    a0, a1, b0, b1 = SW + .035, SW + .425, SW + .455, SW + .82
    w1 = np.array([(a0, -.50), (a1, -.44), (a1, .44), (a0, .50)]) * (sd, 1)
    w2 = np.array([(b0, -.42), (b1 - .10, -.36), (b1, -.18), (b1, .20), (b1 - .10, .38), (b0, .42)]) * (sd, 1)
    put(f'wing1{q}', [slab(w1, .035, 'G', .01)] + plates(w1, 'W', cuts=[(0, .24, 1, .24), (0, .76, 1, .76), (.5, .24, .5, .76)], keys=['W', 'W', 'O', 'W'] if sd > 0 else ['W', 'O', 'W', 'W'], h=.04, trim=.012, rec=.7, bolts=.8, seed=165)
        + stripes(.24, .035, 6, sd * (a0 + a1) / 2, .30, .04), TS2)
    put(f'wing2{q}', [slab(w2, .035, 'G', .01)] + plates(w2, 'W', cuts=[(0, .30, 1, .30), (0, .70, 1, .70)], keys=['O', 'W', 'O'], h=.04, trim=.012, rec=.7, bolts=.8, seed=167)
        + hatch(5, .12, .016, sd * (b0 + b1) / 2, -.03, .042), TS2)
    for z in (-.36, 0, .36):  # hinges
        put('shield', [cyl(.02, .10, 8, 'S').move(sd * (SW + .02), .045, z - .05), box(.05, .02, .08, 'G', .004).move(sd * (SW - .02), .032, z)], TS2)
        put(f'wing1{q}', [cyl(.018, .07, 8, 'S').move(sd * (SW + .435), -.055, z - .035 + .05), box(.05, .02, .06, 'G', .004).move(sd * (SW + .40), -.045, z + .05)], TS2)
    put(f'wing1{q}', [beam2((sd * (a0 + .03), .025, -.4), (sd * (a1 - .03), .025, .4), .04, .015, 'S'), beam2((sd * (a0 + .03), .025, .4), (sd * (a1 - .03), .025, -.4), .04, .015, 'G')], TS2)
for n, s_ in (('crown', 1), ('skirt', -1)):
    ol = np.array([(-.25, .26), (.25, .26), (.25, .52), (.13, .66), (-.13, .66), (-.25, .52)]) * (1, s_)
    put(n, [slab(ol, .03, 'G', .008)] + plates(ol, 'O' if s_ > 0 else 'W', cuts=[(.33, 0, .33, 1), (.67, 0, .67, 1)], keys=['W', 'O', 'W'], h=.03, trim=.01, rec=.5, bolts=.7, seed=169), TS2 @ at((0, .045, 0)))
# boom
b0, b1, b2 = [np.array(q) for q in (m.bones['boom1'][0], m.bones['boom2'][0], m.bones['boom2'][1])]
for n, a, b, k in (('boom1', b0, b1, 'W'), ('boom2', b1, b2, 'O')):
    TB = at(a, b - a, (0, 0, 1))
    L = float(np.linalg.norm(b - a))
    K = Hull(n, [sec(.0, .05, -.055, .055, .015), sec(.12, .065, -.07, .07, .02), sec(L - .14, .055, -.06, .06, .02), sec(L, .04, -.045, .045, .015)], TB)
    K.skin(k, only=(0, 2, 4, 6), size=.3, seed=171, h=.014, rec=.6, bolts=.5, skip=((0, 0), (0, 4), (2, 0), (2, 4)))
    put(n, wheel(.085, .035, 1, 'S', 'O', 0, .06) + wheel(.085, .035, -1, 'S', 'O', 0, -.06) + [sideways(cyl(.08, .14, 12, 'G'), -.07)], TB)
    put(n, [rod((x, -.10, .10), (x, -.10, L - .16), .018, 'S', 8) for x in (-.03, .03)] + [lat([(.028, 0), (.028, L * .38), (0, L * .38)], 8, 'G').move(x, -.10, .10) for x in (-.03, .03)], TB)
put('shoulder.L', [lat([(.13, -.06), (.13, .0), (.10, .03), (0, .03)], 14, 'G').move(1.02, .36, 2.47), beam2((1.02, .22, 2.38), (1.02, .38, 2.52), .16, .10, 'G')])

# ---------------------------------------------------------------- PARTS END HERE

flush()

# ---------------------------------------------------------------- effects

# ---------------------------------------------------------------- motion

mat4 = lambda T: Matrix([[float(x) for x in r] for r in T])
STOW = mat4(at((1.60, .06, 2.46), (-.30, 0, 1), (.98, .10, .3)) @ np.linalg.inv(TS2))      # shield bank folded at the left shoulder
TUBE = [Matrix.Translation(V(POD[0] + PX[i % 3], PY + .285, PZ[i // 3]) - V(*MS0[i])) for i in range(6)]
RACK = [Matrix.Translation(V(CX, -.02, CZ - .02) - V(*q)) for q in SHELL0]
CURL = TH[:3, 0]
LEFT, SIDES = '.L', (('.L', 1), ('.R', -1))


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
        P.hinge('toe1' + q, (.9, .42 * sd, 0), -t)
        P.hinge('toe2' + q, (.95, -.3 * sd, 0), -t)
        P.hinge('toe3' + q, (1, -.05 * sd, 0), t)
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
        P.D[f'missile{i + 1}'] = P.d('pod') @ TUBE[i] if s['missiles'][i] is None else s['missiles'][i][0]
        P.scale[f'missile{i + 1}'] = 1 if s['missiles'][i] is None else s['missiles'][i][1]
    for i in range(3):
        P.D[f'shell{i + 1}'] = P.d('arm2.R') @ RACK[i] if s['shells'][i] is None else s['shells'][i]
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
    for b, pos, R, sc in s['fx']:
        P.world(b, V(*pos), R)
        P.scale[b] = sc


def idle(s, f, L):
    pass


def attack(s, f, L):
    pass


def defend(s, f, L):
    s['shield'], s['guard'] = 1.0, Matrix.Translation(V(.05, -1.35, 1.45) - V(*SH))
    s['wing1'] = s['wing2'] = [0, 0]
    s['slide'] = [1, 1]


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 4, {}, loop=True)
m.clip('attack', 4, {}, hit=2)
m.clip('defend', 4, {}, guard=(1, 3))

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        k = g.w[1][0].split('.')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1])[:50])
    m.finish(ao=.45 if '--draft' not in sys.argv else 0, card=dict(clip='attack', frame=2, yaw=35, pitch=4))

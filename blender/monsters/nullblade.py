"""Nullblade, Ghost Protocol: a cyber-assassin in sleek dark armour with a one-edged light sword.

Three things are added to the kit here:
  Face     a surface that armour plates and light lines are laid on (a rod, a flat, or a ray cast onto a body);
           plates have flowing outlines, soft bevels and even seams
  Pose     poses written as controls (hips, hands, blade direction, feet, drone) and solved to bone rotations;
           pistons and springs are aimed at their mounts, cloak and hair are simulated
  light    the slashes are swept from the solved blade, the after-images are cut from the posed body
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *
import bmesh

m = Monster('nullblade', 'Nullblade, Ghost Protocol', deck='Tech', attribute='DARK', type='Cyborg', level=6,
            atk=2500, defense=1700, accent='#ff2fa8', range='melee', reach=4.1,
            lore='The city deleted its name, its face and the order that sent it. The blade still remembers all three, '
                 'and by the time an alarm sounds it is already standing behind you.')

WIP = '--wip' in sys.argv
V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
ARM, ARM2, ARM3 = ('#22252c', '#565c68'), ('#282b33', '#4f5561'), ('#2e323a', '#747a87')      # black and graphite: the Tech deck has no hue
SUIT = ('#444953', '#717783')                                        # matt cloth, a little lighter than the shells: no black gaps
DARK = ('#24272e', '#4a4f59')
CHROME = ('#8b9099', '#f5f6f8')
PEARL = ('#8f949d', '#eef0f3')
EDGE, CUT = '#7d838f', '#101216'
MG, CY = 'glow:#ff2fa8', 'glow:#19e6ff'
HOT, ICE = ('#ff1f9c', '#ff86cd'), ('#0fb8e6', '#9cf3ff')
SIDES = (1, -1)


# ================================================================ smooth hard-surface kit

def merge(gs):
    gs = list(gs)
    n = np.cumsum([0] + [len(g.v) for g in gs])
    g = Geo(np.vstack([q.v for q in gs]), [tuple(i + k for i in f) for q, k in zip(gs, n) for f in q.f],
            np.vstack([q.col for q in gs]), gs[0].mat, gs[0].sharp)
    g.p0, g.surf = np.vstack([q._p0() for q in gs]), gs[0].surf
    return g


def flat_list(q):
    if isinstance(q, Geo):
        return [q]
    return [g for x in q if x is not None for g in flat_list(x)]


LINES = {}


def put(bone, *parts, mirror=False, bones=None, power=4):
    """Attach nested lists of parts; those that share a material are joined first."""
    gs, seen = flat_list(parts), {}
    ln = sys._getframe(1).f_lineno
    LINES[ln] = LINES.get(ln, 0) + sum(len(f) - 2 for g in gs for f in g.f) * (2 if mirror else 1)
    for g in gs:
        seen.setdefault((g.mat, g.sharp, g.surf), []).append(g)
    for q in seen.values():
        m.add(merge(q), bone, bones=bones, power=power, mirror=mirror)


def each(parts, fn):
    return [fn(g) for g in flat_list(parts)]


def aimed(parts, *a):
    return each(parts, lambda g: g.aim(*a))


class Face:
    """fn(u, v) -> points; ku, kv: metres for one unit of u and v; ref(P, u, v) -> which way is out."""

    def __init__(s, fn, ku=1.0, kv=1.0, ref=None, h=.006):
        s.fn, s.ku, s.kv, s.ref, s.h = fn, ku, kv, ref, h

    def pn(s, u, v):
        u, v = np.asarray(u, float), np.asarray(v, float)
        a, b = s.h / s.ku, s.h / s.kv
        P = s.fn(u, v)
        N = np.cross(s.fn(u + a, v) - s.fn(u - a, v), s.fn(u, v + b) - s.fn(u, v - b))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        o = s.ref(P, u, v)
        return P, N * np.where((N * o).sum(-1) < 0, -1, 1)[..., None]

    def at(s, u, v, h=0.0):
        P, N = s.pn(np.array([u]), np.array([v]))
        return P[0] + N[0] * h, N[0]


FLAT = Face(lambda u, v: np.stack([u, 0 * u, v], -1), ref=lambda P, u, v: np.broadcast_to(V(0, -1, 0), P.shape))


def axis_frame(path, front):
    P = np.asarray(path, float)
    a = unit(P[-1] - P[0])
    F = unit(np.asarray(front, float) - a * np.dot(front, a))
    return P, F, np.cross(a, F), np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def along(P, v):
    """Smooth curve through P at v = 0..1, carried straight on past the ends."""
    s = spline(P, 10) if len(P) > 2 else np.asarray(P, float)
    t = np.linspace(0, 1, len(s))
    v = np.asarray(v, float)
    out = np.stack([np.interp(v, t, s[:, k]) for k in range(s.shape[1])], -1)
    lo, hi = np.minimum(v, 0)[..., None], np.maximum(v - 1, 0)[..., None]
    return out + lo * (s[1] - s[0]) / (t[1] - t[0]) + hi * (s[-1] - s[-2]) / (t[-1] - t[-2])


def rod(path, r, front=(0, -1, 0), ridge=0.0, rw=40):
    """Face round an axis: u in degrees from the front, v 0..1 along the path. r: numbers or (front, side) pairs.
    ridge raises a crisp keel along the front, rw degrees wide."""
    P, F, S, L = axis_frame(path, front)
    R = np.array([(q, q) if np.isscalar(q) else q for q in r], float)

    def fn(u, v):
        q, w = np.radians(u), np.maximum(along(R, v), .002)
        k = 1 + ridge * np.clip(1 - np.abs(u) / rw, 0, 1) ** 1.25
        return along(P, v) + (np.cos(q) * w[..., 0] * k)[..., None] * F + (np.sin(q) * w[..., 1])[..., None] * S
    return Face(fn, math.pi / 180 * R.mean(), L, lambda p, u, v: p - along(P, v))


def cast(geo, path, r, front=(0, -1, 0), reach=.45):
    """Like rod, but the points are found by shooting rays at a body from outside towards the axis."""
    P, F, S, L = axis_frame(path, front)
    tree = BVHTree.FromPolygons([tuple(p) for p in geo.v], geo.f)

    def fn(u, v):
        q = np.radians(u)
        d = np.cos(q)[..., None] * F + np.sin(q)[..., None] * S
        c = along(P, v)
        out = c + d * r
        for i in np.ndindex(q.shape):
            h = tree.ray_cast(Vector(c[i] + d[i] * reach), Vector(-d[i]), reach)
            if h[0] is not None:
                out[i] = h[0]
        return out
    return Face(fn, math.pi / 180 * r, L, lambda p, u, v: p - along(P, v), h=.024)


def seen(geo, axis, sg):
    """Points of a body seen along an axis: from the front (y, -1), the back (y, 1) or above (z, 1)."""
    tree = BVHTree.FromPolygons([tuple(p) for p in geo.v], geo.f)
    D = V(0, sg, 0) if axis == 'y' else V(0, 0, sg)

    def fn(u, v):
        out = np.stack([u, 0 * u, v], -1) if axis == 'y' else np.stack([u, v, 0 * u + 1.8], -1)
        for i in np.ndindex(u.shape):
            o = V(u[i], 0, v[i]) if axis == 'y' else V(u[i], v[i], 1.8)
            h = tree.ray_cast(Vector(o + D * .6), Vector(-D), 1.2)
            if h[0] is not None:
                out[i] = h[0]
        return out
    return Face(fn, ref=lambda P, u, v: np.broadcast_to(D, P.shape), h=.016)


def curve(pts, k=(1, 1), closed=True, seg=.024, soft=3):
    """Flowing line through (u, v) points, in metres. A third value of 1 on a point keeps it a sharp tip."""
    P = [(np.array(p[:2], float) * k, len(p) > 2 and p[2]) for p in pts]
    n, out = len(P), []
    get = lambda i: P[i % n] if closed else P[min(max(i, 0), n - 1)]
    for i in range(n if closed else n - 1):
        (b, tb), (c, tc) = get(i), get(i + 1)
        a = b if tb or (not closed and i == 0) else get(i - 1)[0]
        d = c if tc or (not closed and i == n - 2) else get(i + 2)[0]
        q = max(1, int(math.ceil(np.linalg.norm(c - b) / seg)))
        for t in np.arange(q) / q:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        return np.array(out + [P[-1][0]])
    q = np.array(out)
    for _ in range(soft if np.ptp(q, 0).max() > .09 else 0):                                                   # points end in a small radius
        a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q
        c = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-12)
        q = q + (np.roll(q, 1, 0) + np.roll(q, -1, 0) - 2 * q) * np.where(c < .82, .22, 0)[:, None]
    return q


def inset(q, d):
    e = np.roll(q, -1, 0) - q
    n = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12)
    n0 = np.roll(n, 1, 0)
    return q + d * (n + n0) / np.maximum(1 + (n * n0).sum(1), .45)[:, None]


def plate_(S, pts, h=.016, ch=.007, base=.012, inner=1, seam=0.0, col=ARM, edge=EDGE, mat='bone', surf='smooth', seg=.036,
           bulge=0.0, c=None, axis=1, hi=.30, soft=3):
    """Armour plate on a face: a flowing outline, a wide round rim, and optionally an engraved line `seam` metres in."""
    ch *= 1.5
    k = V(S.ku, S.kv)
    q = curve(pts, k, True, seg, soft)
    if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:
        q = q[::-1]
    cen = q.mean(0) if c is None else np.asarray(c, float) * k
    rings, last = [(q, -base, 0), (q, h - ch, 1), (inset(q, ch * .16), h - ch * .46, 2), (inset(q, ch * .50), h - ch * .13, 2), (inset(q, ch), h, 3)], ch
    if seam:
        rings += [(inset(q, seam), h, 3), (inset(q, seam + .0025), h - .0028, 4), (inset(q, seam + .005), h, 3)]
        last = seam + .005
    p = inset(q, last)
    for i in range(1, inner + 1):
        f = 1 - i / (inner + 1)
        rings.append((cen + (p - cen) * f, h + bulge * (1 - f * f), 3))
    rings.append((cen[None], h + bulge, 3))
    A = np.vstack([r[0] for r in rings]) / k
    H = np.concatenate([np.full(len(r[0]), r[1]) for r in rings])
    tag = np.concatenate([np.full(len(r[0]), r[2]) for r in rings])
    P, N = S.pn(A[:, 0], A[:, 1])
    v, f, n = P + N * H[:, None], [], len(q)
    for r in range(len(rings) - 2):
        a, b = r * n, r * n + n
        f += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
    a = (len(rings) - 2) * n
    f += [(a + j, a + (j + 1) % n, a + n) for j in range(n)]
    g = Geo(v, f, mat=mat, sharp=180)
    if (g.normals() * N).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    t = A[:, axis]
    bc = mix(col[0], col[1], (t - t.min()) / (np.ptp(t) + 1e-9))
    for i, cc in ((0, rgb(col[0]) * .5), (1, bc * .85), (2, bc * (1 - hi) + rgb(edge) * hi), (3, bc), (4, rgb(CUT))):
        g.col[tag == i, :3] = cc[tag == i] if np.ndim(cc) == 2 else cc
    g.surf = (surf, 1.0, 1.0) if surf else None
    return g


def slab(pts, th=.016, **kw):
    """Free-standing plate in the XZ plane, finished on both faces."""
    kw.setdefault('ch', th * .28)
    kw.setdefault('soft', 0)
    a = plate_(FLAT, pts, h=th / 2, base=0, **kw)
    b = a.copy()
    b.v[:, 1] *= -1
    b.f = [q[::-1] for q in b.f]
    return merge([a, b])


def grid(S, u, v, h=0.0, col=ARM, mat='bone', surf='smooth', lip=0.0, axis=1, wrap=False):
    """Smooth skin over a face; lip turns the free edges inwards."""
    U, W = np.meshgrid(np.asarray(u, float), np.asarray(v, float), indexing='ij')
    P, N = S.pn(U, W)
    a, b = U.shape
    Q = P + N * h
    f = [(i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + j + 1, i * b + j + 1) for i in range(a if wrap else a - 1) for j in range(b - 1)]
    t = (W if axis else U).ravel()
    c = mix(*col, (t - t.min()) / (np.ptp(t) + 1e-9))
    vs, cs, n = [Q.reshape(-1, 3)], [c], a * b
    if lip:
        rim = [(i, 0) for i in range(a)] + [(a - 1, j) for j in range(1, b)] + [(i, b - 1) for i in range(a - 2, -1, -1)] + [(0, j) for j in range(b - 2, 0, -1)]
        vs.append(np.array([Q[i, j] - N[i, j] * lip for i, j in rim]))
        cs.append(np.array([c[i * b + j] * .5 for i, j in rim]))
        r = [i * b + j for i, j in rim]
        f += [(r[i], n + i, n + (i + 1) % len(r), r[(i + 1) % len(r)]) for i in range(len(r))]
    g = Geo(np.vstack(vs), f, mat=mat, sharp=180)
    if (g.normals()[:n] * N.reshape(-1, 3)).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = np.vstack(cs)
    g.surf = (surf, 1.0, 1.0) if surf else None
    return g


def ridge(P, N, w=.0065, h=.005, col=EDGE, closed=False, taper=False, mat='metal', sink=.003):
    """Rounded line lying on a surface, open underneath, so it gets no ink of its own."""
    c0, c1 = (col, col) if isinstance(col, str) else col
    n = len(P)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    S = np.cross(N, T)
    S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    k = np.ones(n)
    if taper and not closed:
        t = np.linspace(0, 1, n)
        k = np.clip(np.sin(np.pi * t) ** .6, .04, 1)
    k = k[:, None]
    v = np.stack([P - S * w * k - N * sink, P - S * w * .5 * k + N * h * k, P + S * w * .5 * k + N * h * k, P + S * w * k - N * sink], 1).reshape(-1, 3)
    f = []
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n)
        f += [(a + j, b + j, b + j + 1, a + j + 1) for j in range(3)]
    g = Geo(v, f, mat=mat, sharp=180)
    if (g.normals()[1::4] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = rgb(c0)
    g.col[1::4, :3] = g.col[2::4, :3] = rgb(c1)
    if not mat.startswith('glow'):
        g.surf = ('smooth', 1.0, 1.0)
    return g


def path_on(S, pts, closed=False, seg=.024):
    q = curve(pts, V(S.ku, S.kv), closed, seg) / (S.ku, S.kv)
    return S.pn(q[:, 0], q[:, 1])


def line(S, pts, w=.0065, h=.005, col=CUT, off=0.0, closed=False, mat='metal', seg=.036, taper=False):
    P, N = path_on(S, pts, closed, seg)
    return ridge(P + N * off, N, w, h, col, closed, taper, mat)


def groove(S, pts, off, w=.0036, col=CUT, **k):
    """A shallow engraved line on a plate that stands `off` metres high."""
    return line(S, pts, w, .0010, col, off, taper=True, **k)


def studs(S, off, *uv, r=.0055):
    """Small round bolts."""
    out = []
    for u, v in uv:
        p, n = S.at(u, v, off - .001)
        out.append(turned([(r, 0), (r * .9, r * .32), (r * .5, r * .52), (0, r * .56)], 12, CHROME).aim(p, n, (0, 0, 1) if abs(n[2]) < .9 else (0, -1, 0)))
    return out


def neon(S, pts, w=.0065, col=HOT, mat=MG, off=0.0, closed=False, seg=.036, taper=True):
    """Inlaid light line in a dark channel, tapering to both ends."""
    P, N = path_on(S, pts, closed, seg)
    P = P + N * off
    return [ridge(P, N, w * 1.75, .0022, CUT, closed, taper, 'metal'), ridge(P + N * .0015, N, w, .0048, col, closed, taper, mat)]


def turned(profile, seg=24, col=DARK, mat='metal', axis='z', res=1):
    """Lathe work: [(radius, z)...], axis turned to 'x', 'y' or a vector."""
    g = forge.lathe(profile, max(12, round(seg * .85)), res, 180)
    r = np.linalg.norm(g.v[:, :2], axis=1)
    g.col[:, :3] = mix(col[0], col[1], np.clip(r / r.max(), 0, 1) ** 2 * .5 + .5 * smoothstep(g.v[:, 2], g.v[:, 2].min(), g.v[:, 2].max()))
    g.mat = mat
    if not mat.startswith('glow'):
        g.surface('smooth')
    axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis] if isinstance(axis, str) else axis
    return g.aim((0, 0, 0), axis, (0, -1, 0) if abs(axis[1]) < .9 else (0, 0, 1))


def pebble(r, at=(0, 0, 0), col=ARM, mat='bone', seg=16, axis='z'):
    g = ball(r, seg, seg // 2)
    t = g.v[:, 'xyz'.index(axis)]
    g.grad(col[0], col[1], axis, t.min(), t.max()).move(*at)
    g.mat = mat
    return g if mat.startswith('glow') else g.surface('smooth')


def limb(path, r, col=ARM, mat='bone', sides=14, res=4, cap='round', axis=None, **kw):
    g = tube(path, r, sides, res, cap, sharp=180, **kw)
    if axis is None:
        t = g.p0[:, 2]
        g.col[:, :3] = mix(col[0], col[1], (t - t.min()) / (np.ptp(t) + 1e-9))
    else:
        g.grad(col[0], col[1], axis)
    g.mat = mat
    return g if mat.startswith('glow') else g.surface('smooth')


def hoop(R, r, axis, at, seg=22, sides=6, col=CHROME, mat='metal'):
    g = ring(R, r, seg, sides, sharp=180).grad(col[0], col[1], 'z')
    g.mat = mat
    if not mat.startswith('glow'):
        g.surface('smooth')
    axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis] if isinstance(axis, str) else axis
    return g.aim(at, axis, (0, -1, 0) if abs(unit(axis)[1]) < .9 else (0, 0, 1))


def coil(a, b, R, r, turns, col=CHROME, sides=8, per=14):
    n = int(turns * per)
    t = np.linspace(0, 1, n + 1)
    q = 2 * np.pi * turns * t
    g = tube(np.stack([R * np.cos(q), R * np.sin(q), t * np.linalg.norm(V(*b) - V(*a))], 1), r, sides, 1, sharp=180)
    g.col[:, :3] = mix(*col, smoothstep(g.normals()[:, 2], -.6, .9))
    g.mat = 'metal'
    return g.surface('smooth').aim(a, V(*b) - V(*a), (0, -1, 0))


def lens(r, at, axis, c=ICE, mat=CY, rim=CHROME, seg=18):
    """A round light in a polished setting."""
    return aimed([ball((r, r, r * .55), seg, 6).grad(c[0], c[1], 'z', -.1 * r, .55 * r).use(mat), ring(r * 1.18, r * .26, seg + 2, 6, sharp=180).grad(rim[0], rim[1], 'z').use('metal').surface('smooth')],
                 at, axis, (0, 0, 1) if abs(unit(axis)[2]) < .9 else (0, -1, 0))


def leaf_blade(L, w, th=.018, col=ARM, mat='bone', lit=None, wide=.34, sweep=.10):
    """Slender swept blade along +Z with a lit rear edge (towards -X)."""
    th *= 1.4
    o = [(0, 0), (w * .46, L * .10), (w * .50, L * wide), (w * .26 + sweep * L * .35, L * .72), (sweep * L, L, 1), (-w * .20 + sweep * L * .28, L * .66), (-w * .46, L * wide), (-w * .40, L * .10)]
    out = [slab(o, th, col=col, mat=mat, c=(sweep * L * .12, L * .30), hi=.45, seg=.044, inner=2)]
    if lit:
        c, mt = lit
        P = curve([(-w * .36, L * .10), (-w * .42, L * wide), (-w * .17 + sweep * L * .28, L * .66), (sweep * L * .90, L * .93)], closed=False, seg=.045)
        P = np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1)
        N = np.tile(unit((-1, 0, .12)), (len(P), 1))
        out.append(ridge(P, N, th * .40, .006, c, taper=True, mat=mt))
    return out


GLYPHS = ('0124', '0342', '1452', '0254', '1034', '3021', '4152', '0135', '2043', '5310')
GN = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)]


# ================================================================ skeleton (arms out to the side, legs straight)

SHZ, AY = 1.835, .012                       # height and depth of the arm axis
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .02, 1.22), (0, .02, 1.36), 'root')
m.bone('waist', (0, .02, 1.36), (0, .01, 1.52), 'hips')
m.bone('chest', (0, .01, 1.52), (0, 0, 1.84), 'waist')
m.bone('neck', (0, .015, 1.90), (0, -.01, 2.03), 'chest')
m.bone('head', (0, -.01, 2.03), (0, -.01, 2.30), 'neck')
m.bone('ear.L', (.098, .03, 2.165), (.17, .25, 2.30), 'head')
m.bone('clav.L', (.05, 0, 1.83), (.17, .005, 1.84), 'chest')
m.bone('pad.L', (.215, AY, SHZ), (.215, AY, SHZ + .14), 'clav.L')
m.bone('arm1.L', (.225, AY, SHZ), (.615, AY, SHZ), 'clav.L')
m.bone('arm2.L', (.615, AY, SHZ), (.985, AY, SHZ), 'arm1.L')
m.bone('hand.L', (.985, AY, SHZ), (1.09, AY, SHZ), 'arm2.L')
m.bone('actA.L', (.34, AY - .056, SHZ), (.44, AY - .056, SHZ), 'arm1.L')
m.bone('actB.L', (.735, AY - .050, SHZ), (.635, AY - .053, SHZ), 'arm2.L')
FING = [(-.034, .092), (-.0115, .102), (.0115, .096), (.034, .080)]
for i, (y, L) in enumerate(FING):
    m.bone(f'fga{i + 1}.L', (1.092, AY + y, SHZ), (1.092 + L * .45, AY + y * 1.06, SHZ), 'hand.L')
    m.bone(f'fgb{i + 1}.L', (1.092 + L * .45, AY + y * 1.06, SHZ), (1.092 + L, AY + y * 1.1, SHZ), f'fga{i + 1}.L')
TH0, THD = V(1.012, AY - .042, SHZ - .010), unit((.62, -.68, -.30))
m.bone('fga5.L', TH0, TH0 + THD * .045, 'hand.L')
m.bone('fgb5.L', TH0 + THD * .045, TH0 + THD * .092, 'fga5.L')
HIPX = .112
m.bone('tas.L', (.135, .02, 1.27), (.16, .02, 1.10), 'hips')
m.bone('leg1.L', (HIPX, .015, 1.21), (.128, -.02, .735), 'hips')
m.bone('leg2.L', (.128, -.02, .735), (.128, .085, .275), 'leg1.L')
m.bone('knee.L', (.128, -.02, .735), (.128, -.12, .735), 'leg1.L')
m.bone('foot.L', (.128, .085, .275), (.128, -.09, .025), 'leg2.L')
m.bone('toe.L', (.128, -.09, .025), (.128, -.24, .03), 'foot.L')
SK_A, SK_B = V(.128, -.052, .575), V(.128, -.052, .085)
skd = unit(SK_B - SK_A)
m.bone('shkA.L', SK_A, SK_A + skd * .15, 'leg2.L')
m.bone('spr.L', SK_A + skd * .06, SK_A + skd * .34, 'leg2.L')
m.bone('shkB.L', SK_B, SK_B - skd * .15, 'foot.L')
m.mirror_bones()
m.bone('wbl', (.97, AY, SHZ + .05), (1.15, AY, SHZ + .05), 'arm2.L')
GRIP = V(-1.066, AY, SHZ - .036)
m.bone('sword', GRIP, GRIP + (0, -.4, 0), 'hand.R')

KX = HIPX + .016
CAPSEC = [(math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), math.copysign(abs(math.sin(a)) ** .55, math.sin(a))) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]     # rounded bar


def flip_y(gs):
    """The same parts for the other face of a flat thing."""
    out = []
    for g in flat_list(gs):
        h = g.copy()
        h.v = h.v * (1, -1, 1)
        h.f = [q[::-1] for q in h.f]
        out.append(h)
    return out


# ================================================================ undersuit: one smooth skin

core = tube([(0, .02, 1.13), (0, .02, 1.22), (0, .018, 1.32), (0, .012, 1.43), (0, .004, 1.56), (0, .0, 1.69), (0, .008, 1.80), (0, .016, 1.88), (0, .012, 1.98)],
            [(.10, .085), (.138, .105), (.116, .096), (.100, .084), (.130, .100), (.162, .114), (.150, .098), (.075, .066), (.050, .052)], 28, 6)
bits = [core]
for q in SIDES:
    bits += [ball((.104, .026, .066), 20, 14).move(q * .078, -.078, 1.730),
             tube([(q * .162, .045, 1.78), (q * .150, .048, 1.64), (q * .100, .035, 1.46)], [.045, .050, .025], 14, 5),
             tube([(q * .03, .035, 1.95), (q * .10, .028, 1.885), (q * .20, .012, 1.845)], [.038, .050, .056], 14, 5),
             ball((.088, .085, .095), 20, 14).move(q * .078, .070, 1.17),
             tube([(q * .105, .015, 1.22), (q * .120, .0, 1.08), (q * .127, -.012, .92), (q * .128, -.018, .775)], [(.098, .104), (.096, .104), (.074, .080), (.048, .052)], 20, 6)]
raw = fuse(bits, voxel=.013, smooth=12, tris=60000)
suit = raw.copy().decimate(4600)
suit.grad(*SUIT, 'z', .8, 1.9).tint(SUIT[0], lambda v, n: .6 * smoothstep(n[:, 1], -.1, .9)).use('skin').surface('smooth')
m.add(suit, bones=['hips', 'waist', 'chest', 'neck', 'clav.L', 'clav.R', 'leg1.L', 'leg1.R'], power=5)
torso_only = Geo(raw.v, [f for f in raw.f if raw.v[list(f)][:, 2].min() > 1.16])
TORSO = cast(torso_only, [(0, .012, 1.18), (0, .012, 1.90)], .13)     # u: degrees from the front, + to its left; v = (z - 1.18) / .72
HIPF = cast(raw, [(0, .012, 1.10), (0, .012, 1.30)], .13)
thigh_only = Geo(raw.v, [f for f in raw.f if raw.v[list(f)][:, 0].min() > .004 and raw.v[list(f)][:, 2].max() < 1.24])
THIGH = cast(thigh_only, [(.128, -.018, .76), (.115, .008, 1.22)], .09, reach=.3)
TOPS = seen(torso_only, 'z', 1)
tz = lambda z: (z - 1.18) / .72
T = lambda pts: [(p[0], tz(p[1]), *p[2:]) for p in pts]
TB = lambda pts: [(180 - p[0], tz(p[1]), *p[2:]) for p in pts]
HF = lambda pts: [(p[0], (p[1] - 1.10) / .20, *p[2:]) for p in pts]

# ================================================================ torso plates

both = lambda pts: [(-p[0], *p[1:]) for p in pts[::-1] if p[0]] + list(pts)                 # half an outline, mirrored
flip = lambda gs: [g.mirrored() for g in flat_list(gs)]
FRONT_ = T(both([(0, 1.800), (30, 1.846), (64, 1.826), (88, 1.744), (76, 1.668), (44, 1.612), (0, 1.578)]))
put('chest', plate_(TORSO, FRONT_, .020, .010, inner=6, bulge=.004, c=(0, tz(1.715)), seg=.028))                       # one breastplate
g = [groove(TORSO, T([(80, 1.775), (52, 1.770), (30, 1.725), (26, 1.665), (40, 1.625)]), .0228), studs(TORSO, .021, (62, tz(1.800)), (68, tz(1.794))),
     neon(TORSO, T([(6, 1.560), (38, 1.590), (72, 1.640), (95, 1.735), (92, 1.79)]), .0070, ICE, CY, .002)]
put('chest', g, flip(g))
BACK_ = TB(both([(0, 1.862), (46, 1.858), (82, 1.800), (76, 1.705), (62, 1.590), (48, 1.450), (24, 1.352), (0, 1.335)]))
put('chest', plate_(TORSO, [p for p in BACK_], .020, .010, inner=6, bulge=.006, c=(180, tz(1.62)), seg=.030))          # one long back shell
g = groove(TORSO, TB([(76, 1.770), (52, 1.735), (40, 1.640), (38, 1.500), (28, 1.390)]), .0252)
put('chest', g, flip(g), plate_(TOPS, [(.052, -.050), (.115, -.056), (.180, -.040), (.188, .040), (.118, .070), (.052, .060)], .016, .007, col=ARM2, inner=2), mirror=False)
put('chest', flip(plate_(TOPS, [(.052, -.050), (.115, -.056), (.180, -.040), (.188, .040), (.118, .070), (.052, .060)], .016, .007, col=ARM2, inner=2)))
RC, RN = TORSO.at(0, tz(1.728), .004)
put('chest', plate_(TORSO, T([(0, 1.800, 1), (17, 1.735), (0, 1.625, 1), (-17, 1.735)]), .026, .008, col=CHROME, mat='metal', edge='#ffffff', bulge=.004), lens(.022, RC + RN * .026, RN, ICE, CY))
BELLY = T(both([(0, 1.560), (44, 1.578), (84, 1.618), (104, 1.580), (98, 1.460), (78, 1.368), (40, 1.340), (0, 1.330)]))
put('waist', plate_(TORSO, BELLY, .012, .008, inner=6, col=ARM2, c=(0, tz(1.455)), seg=.030),
    [groove(TORSO, T([(-w, z + .012), (-w * .5, z - .008), (0, z), (w * .5, z - .008), (w, z + .012)]), .0125, .0045) for z, w in ((1.500, 46), (1.422, 42))],
    [groove(TORSO, T([(q * 58, 1.575), (q * 60, 1.480), (q * 50, 1.385)]), .0125, .0045) for q in SIDES])
# Spine: six long shields that overlap downwards, each with its light.
for i in range(6):
    z = 1.880 - .114 * i
    w = (16, 18, 17, 16, 15, 14)[i]
    b = 'chest' if z > 1.54 else 'waist' if z > 1.36 else 'hips'
    put(b, plate_(TORSO, TB([(0, z - .080, 1), (w * .8, z - .016), (w, z + .034), (0, z + .050), (-w, z + .034), (-w * .8, z - .016)]), .036, .010, .010, 2, col=ARM3, bulge=.008, c=(180, tz(z + .004))),
        plate_(TORSO, TB([(0, z - .040, 1), (w * .36, z + .010), (0, z + .024), (-w * .36, z + .010)]), .0465, .003, 0, 1, col=HOT, edge='#ffffff', mat=MG, surf=None, c=(180, tz(z + .003))))

# Neck and gorget.
put('neck', limb([(0, .016, 1.86), (0, .012, 1.94), (0, -.004, 2.06)], [.060, .050, .050], SUIT, 'skin', 16, 4), [hoop(.053, .0075, (0, -.12, 1), (0, .012 - .011 * i, 1.945 + .030 * i), 26, 8, DARK) for i in range(3)])
GG = rod([(0, .014, 1.850), (0, .012, 1.935)], [(.086, .094), (.066, .068)])
put('chest', grid(GG, np.linspace(0, 360, 36, endpoint=False), (0, .3, .6, .85, 1), .0, ARM2, lip=.012, wrap=True), line(GG, [(a, 1.0) for a in range(0, 360, 12)], .007, .006, CHROME, 0, True))

# ================================================================ belt and hips

BELT = rod([(0, .018, 1.245), (0, .018, 1.330)], [(.122, .152), (.110, .134)])
put('hips', grid(BELT, np.linspace(0, 360, 44, endpoint=False), (0, .08, .5, .92, 1), .0, ARM2, lip=.012, wrap=True),
    [line(BELT, [(a, v) for a in range(0, 360, 10)], .006, .005, CHROME, 0, True) for v in (.94,)],
    plate_(HIPF, HF([(0, 1.300), (22, 1.290), (30, 1.235), (14, 1.150), (0, 1.070, 1), (-14, 1.150), (-30, 1.235), (-22, 1.290)]), .024, .009, inner=3),
    plate_(HIPF, HF([(180, 1.290), (202, 1.285), (210, 1.220), (196, 1.130), (180, 1.050, 1), (164, 1.130), (150, 1.220), (158, 1.285)]), .024, .009, inner=3))
BC, BN = BELT.at(0, .5)
put('hips', lens(.021, BC + BN * .008, BN, HOT, MG, CHROME))
TF = rod([(.120, .015, 1.290), (.136, .008, .985)], [(.122, .124), (.132, .134)], (1, -.30, 0))
put('tas.L', plate_(TF, [(0, -.05), (44, .02), (58, .26), (50, .58), (20, .86), (-6, 1.10, 1), (-32, .78), (-54, .48), (-58, .22), (-44, .02)], .020, .010, .014, inner=5, bulge=.008, axis=1, col=(ARM[1], ARM[0])), groove(TF, [(-40, .12), (-44, .46), (-24, .74), (-6, .90)], .0245), studs(TF, .0225, (8, .06), (16, .07)), mirror=True)
put('tas.L', neon(TF, [(30, .10), (36, .42), (10, .76), (-6, .96)], .0075, HOT, MG, .020))
# Three throwing blades, nested on the right hip plate.
for i in range(3):
    p, n_ = TF.at(-30 + 24 * i, .16 + .05 * abs(i - 1), .046)
    d = unit(TF.at(-20 + 14 * i, .85, .040)[0] - p)
    g = aimed(leaf_blade(.185, .040, .014, CHROME, 'metal', (ICE, CY), .3, 0), p, d, n_)
    put('tas.R', [Geo(q.v * (-1, 1, 1), [f[::-1] for f in q.f], q.col, q.mat, q.sharp) for q in g])

# ================================================================ legs

put('leg1.L', plate_(THIGH, [(-66, .26), (-34, .13), (8, .08), (58, .09), (102, .20), (120, .52), (98, .82), (50, .93), (4, .98, 1), (-44, .78), (-72, .52)], .020, .010, inner=5, bulge=.008, c=(24, .50)),
    neon(THIGH, [(74, .18), (80, .42), (74, .66), (56, .84)], .0075, ICE, CY, .0235), groove(THIGH, [(-48, .30), (-30, .52), (-34, .72), (-8, .90)], .0235), mirror=True)      # one shell round the thigh
KC = rod([(KX, .002, .660), (KX, -.006, .735), (KX, .004, .830)], [(.058, .054), (.074, .060), (.062, .056)], ridge=.10, rw=50)
put('knee.L', pebble((.052, .054, .056), (KX, -.006, .735), DARK, 'metal', 16),
    plate_(KC, [(0, -.12, 1), (44, .16), (72, .50), (50, .84), (0, 1.16, 1), (-50, .84), (-72, .50), (-44, .16)], .012, .009, .02, col=ARM3, bulge=.006, inner=4), mirror=True)
KP, KN = KC.at(0, .50)
put('knee.L', lens(.017, KP + KN * .016, KN, HOT, MG), mirror=True)
put('leg2.L', limb([(KX, .000, .725), (KX, .014, .62), (KX, .034, .52), (KX, .046, .44)], [(.046, .046), (.052, .056), (.042, .046), (.036, .040)], SUIT, 'skin', 14, 4), mirror=True)
SG = rod([(KX, .046, .420), (KX, .024, .54), (KX, .004, .690)], [(.050, .046), (.068, .058), (.070, .064)], ridge=.16, rw=46)
put('leg2.L', plate_(SG, [(0, -.30, 1), (40, .06), (84, .46), (92, .84), (56, 1.02), (0, .94, 1), (-56, 1.02), (-92, .84), (-84, .46), (-40, .06)], .010, .009, .018, inner=5, c=(0, .5)), groove(SG, [(-70, .86), (-58, .50), (-26, .16)], .010), groove(SG, [(70, .86), (58, .50), (26, .16)], .010),
    plate_(SG, [(124, .10), (180, -.06), (236, .10), (244, .62), (212, .92), (180, 1.0), (148, .92), (116, .62)], .010, .009, .016, 4, col=ARM2, bulge=.012),
    aimed(leaf_blade(.215, .058, .018, ARM3, 'bone', (HOT, MG), .30, .12), (KX, .082, .575), (0, .62, .78), (1, 0, 0)), mirror=True)
# Running blade: a smooth spring leaf that forks into two toes; its rims are lit.
BL = [(.030, .500), (.062, .405), (.098, .310), (.100, .205), (.058, .110), (-.018, .046)]
FT = ['leg2.L', 'foot.L', 'toe.L']
bl = tube([(KX, y, z) for y, z in BL], [(.0115, .038), (.0125, .040), (.013, .041), (.013, .041), (.0125, .040), (.0115, .036)], 8, 3, 'round', (1, 0, 0), CAPSEC, sharp=180)
put(None, bl.grad(PEARL[1], ARM[1], 'z', .02, .5).use('bone').surface('smooth'), bones=FT, power=5, mirror=True)
for q in SIDES:
    pr = tube([(KX + q * .0195, y, z) for y, z in ((.012, .068), (-.018, .046), (-.085, .020), (-.160, .013), (-.235, .026), (-.285, .018))],
              [(.0115, .0165), (.0115, .0165), (.0115, .0175), (.0100, .0170), (.0070, .0120), (.002, .002)], 8, 4, 'round', (1, 0, 0), CAPSEC[::2], sharp=180)
    put(None, pr.grad(ARM[1], PEARL[1], 'y', -.25, .02).use('bone').surface('smooth'), bones=FT, power=5, mirror=True)
    E = spline([(KX + q * .0415, y, z) for y, z in BL[1:]] + [(KX + q * .0375, -.085, .020)], 7)
    put(None, ridge(E, np.tile(V(q, 0, 0), (len(E), 1)), .0065, .004, HOT, taper=True, mat=MG), bones=FT, power=5, mirror=True)
cuff = lambda y, z, a, w, r: each([tube([(0, 0, -.020), (0, 0, .020)], [(w, r), (w, r)], 8, 4, 'round', (0, 1, 0), CAPSEC, sharp=180).grad(*CHROME, 'z').use('metal').surface('smooth')], lambda g: g.rot(a, 0, 0).move(KX, y, z))
put('leg2.L', cuff(.040, .468, 17, .050, .030), mirror=True)
# Shock absorber between shin and blade.
sa = lambda t: SK_A + skd * t
sb = lambda t: SK_B - skd * t
put('shkA.L', turned([(0, -.022), (.014, -.022), (.020, -.014), (.021, .012), (.027, .020), (.027, .060), (.022, .070), (.014, .074), (.014, .235), (.010, .242), (0, .242)], 18, DARK).aim(SK_A, skd, (0, -1, 0)), hoop(.0275, .0045, skd, sa(.040), 20, 8, ICE, CY), mirror=True)
put('spr.L', coil(sa(.068), sa(.335), .0230, .0062, 6, ('#5b606a', '#dfe2e7'), 6, 12), mirror=True)
put('shkB.L', turned([(0, -.022), (.014, -.022), (.020, -.014), (.021, .014), (.028, .024), (.022, .034), (.009, .036), (.009, .26), (0, .262)], 18, CHROME).aim(SK_B, -skd, (0, -1, 0)), mirror=True)
put('leg2.L', limb([(KX, -.012, .600), (KX, -.056, .580)], [(.022, .026), (.020, .020)], DARK, 'metal', 14, 4), mirror=True)
put('foot.L', limb([(KX, -.006, .062), (KX, -.054, .078)], [(.026, .022), (.022, .018)], DARK, 'metal', 14, 4), mirror=True)

# ================================================================ arms

UP = (0, 0, 1)                           # with the arm out to the side, its outer face looks up; +u runs to the front
AX = lambda x, y=0.0, z=0.0: V(x, AY + y, SHZ + z)
UA = rod([AX(.27), AX(.42), AX(.585)], [.055, .058, .047], UP)
FA = rod([AX(.640), AX(.72), AX(.86), AX(.968)], [(.052, .054), (.062, .062), (.050, .050), (.038, .040)], UP)
put('arm1.L', pebble((.064, .066, .066), AX(.225), DARK, 'metal', 18), limb([AX(.23), AX(.33), AX(.46), AX(.60)], [.046, .050, .047, .036], SUIT, 'skin', 14, 3),
    plate_(UA, [(0, -.02, 1), (62, .06), (104, .28), (96, .66), (50, .92), (0, 1.04, 1), (-62, .92), (-118, .66), (-126, .30), (-70, .06)], .010, .009, .016, inner=3, bulge=.004, axis=1, col=(ARM[1], ARM[0])),
    groove(UA, [(84, .20), (70, .55), (34, .86)], .0125), studs(UA, .012, (-20, .86), (-8, .88)), mirror=True)
put('arm2.L', pebble((.045, .047, .047), AX(.615), CHROME, 'metal', 16), limb([AX(.625), AX(.72), AX(.86), AX(.985)], [.040, .050, .040, .028], SUIT, 'skin', 14, 3),
    plate_(FA, [(0, -.05, 1), (62, .04), (112, .24), (106, .60), (62, .92), (0, 1.0), (-62, .92), (-106, .60), (-112, .24), (-62, .04)], .010, .009, .016, inner=3, bulge=.004, axis=1), groove(FA, [(-60, .10), (-70, .42), (-40, .84)], .0125),
    neon(FA, [(26, .10), (30, .45), (22, .86)], .0070, HOT, MG, .010),
    aimed(leaf_blade(.300, .060, .018, ARM3, 'bone', (ICE, CY), .30, .10), AX(.845, .046, .006), (-1, .22, .06), (0, .2, 1)),
    lens(.017, AX(.615, 0, .047), (0, 0, 1), ICE, CY), hoop(.034, .009, 'x', AX(.982), 24, 10, CHROME), mirror=True)
# One clean piston inside each elbow, on two aimed bones.
A0, B0 = m.bones['actA.L'][0], m.bones['actB.L'][0]
put('actA.L', turned([(0, -.018), (.012, -.018), (.017, -.010), (.017, .150), (.021, .156), (.021, .168), (.012, .174), (0, .174)], 18, DARK).aim(A0, (1, 0, 0), (0, -1, 0)), hoop(.0180, .0042, 'x', A0 + (.030, 0, 0), 18, 8, HOT, MG), mirror=True)
bd = unit(m.bones['actB.L'][1] - B0)
put('actB.L', turned([(0, -.016), (.011, -.016), (.015, -.008), (.015, .012), (.0088, .020), (.0088, .245), (0, .248)], 16, CHROME).aim(B0, bd, (0, -1, 0)), mirror=True)
# Hands: a smooth palm, one plate on its back, tapering fingers with polished tips.
put('hand.L', limb([AX(.992, 0, -.002), AX(1.030, 0, -.004), AX(1.092, 0, -.004)], [(.028, .022), (.044, .021), (.048, .017)], SUIT, 'skin', 14, 4), mirror=True)
HB = Face(lambda u, v: np.stack([1.0 + u, AY + v, SHZ + .015 - 2.4 * v * v], -1), ref=lambda P, u, v: np.broadcast_to(V(0, 0, 1), P.shape))
put('hand.L', plate_(HB, [(.002, 0), (.012, .026), (.046, .042), (.090, .042), (.100, 0), (.090, -.042), (.046, -.042), (.012, -.026)], .012, .006, .010, 3, col=ARM, seg=.016, axis=0),
    lens(.0115, (1.046, AY, SHZ + .027), (0, 0, 1), HOT, MG, seg=16), mirror=True)
for i in range(1, 6):
    (h0, t0, _), (h1, t1, _) = m.bones[f'fga{i}.L'], m.bones[f'fgb{i}.L']
    d, fc = unit(t1 - h0), V(0, 0, 1) if i < 5 else unit(V(.2, -.5, .8))
    w = .0118 if i < 5 else .0130
    dn = unit(fc - d * np.dot(fc, d))
    dt = unit(d * math.cos(.45) - dn * math.sin(.45))
    L1, L2 = np.linalg.norm(h1 - h0), np.linalg.norm(t1 - h1)
    J = h1 + d * L2 * .42
    put(f'fga{i}.L', limb([h0, h0 + d * L1], [w * 1.02, w * .96], SUIT, 'skin', 8, 1), limb([h0 + dn * w * .55 + d * .006, h0 + dn * w * .62 + d * L1 * .5, h0 + dn * w * .5 + d * (L1 - .004)], [(w * .74, w * .55), (w * .80, w * .60), (w * .66, w * .5)], ARM3, 'bone', 8, 2), mirror=True)
    put(f'fgb{i}.L', limb([h1, J], [w * .98, w * .90], SUIT, 'skin', 8, 1), limb([J - d * .002, J + dt * L2 * .30, J + dt * (L2 * .58 + .018)], [w * .96, w * .80, w * .42], CHROME, 'metal', 8, 3), mirror=True)
# Left forearm: a slim housing and the wrist blade, which slides out along its own bone.
WB = V(.97, AY, SHZ + .058)
WTURN = lambda g: g.move(0, -AY, -SHZ).rot(-68, 0, 0).move(0, AY, SHZ)
put('arm2.L', each([tube([WB + (-.175, 0, -.012), WB + (-.130, 0, -.002), WB + (-.02, 0, -.004), WB + (.018, 0, -.012)], [(.006, .004), (.024, .015), (.025, .015), (.014, .007)], 8, 4, 'round', UP, CAPSEC[::2], sharp=180).grad(ARM[0], ARM[1], 'z').use('bone').surface('smooth')], WTURN))
put('wbl', each(aimed(leaf_blade(.430, .056, .014, CHROME, 'metal', (HOT, MG), .50, .03), WB + (-.09, 0, .004), (1, 0, 0), (0, -.927, .375)), WTURN))

# ================================================================ sword: +Z along the blade, the edge towards +X

SW_L = 1.66
bow = lambda z: -.050 * (np.asarray(z, float) / SW_L) ** 2
SP = np.array([(.150, -.046, .022, .0165), (.40, -.044, .022, .0155), (.80, -.038, .018, .0130), (1.20, -.036, .015, .0110), (1.44, -.033, .013, .0090), (1.57, -.014, .012, .0065), (1.63, .002, .008, .0030)])
ED = np.array([(.40, .022, .0130), (.48, .060, .0125), (.80, .070, .0115), (1.20, .069, .0105), (1.44, .062, .0090), (1.57, .042, .0065), (SW_L, .004, .0010)])
spine = tube([((a + b) / 2 + bow(z), 0, z) for z, a, b, t in SP], [((b - a) / 2, t) for z, a, b, t in SP], 8, 5, 'round', (0, 1, 0), CAPSEC, sharp=180)
spine.grad(ARM2[0], ARM3[1], 'z', .2, 1.7).use('metal').surface('smooth')
zz = np.unique(np.concatenate([np.linspace(.40, 1.44, 16), np.linspace(1.44, SW_L, 10)]))
sm = lambda Q, k: np.interp(zz, spline(Q, 10)[:, 0], spline(Q, 10)[:, k])
ex, et = sm(ED, 1) + bow(zz), sm(ED, 2)
ix = np.minimum(sm(SP, 2) + bow(zz) - .004, ex - .001)
ev = np.stack([np.stack([ix + (ex - ix) * a, et * b, zz], 1) for a, b in ((0, 1), (.35, .86), (.72, .48), (1, 0), (.72, -.48), (.35, -.86), (0, -1))], 1).reshape(-1, 3)
ef = [(7 * i + j, 7 * i + j + 1, 7 * i + j + 8, 7 * i + j + 7) for i in range(len(zz) - 1) for j in range(6)]
edge = Geo(ev, ef, mat=MG, sharp=60)
edge.col[:, :3] = np.tile(np.array([rgb(c) for c in ('#ff1690', '#ff2fa8', '#ff7ccb', '#fff0fa', '#ff7ccb', '#ff2fa8', '#ff1690')]), (len(zz), 1))
if edge.normals()[::7, 1].sum() < 0:
    edge.f = [q[::-1] for q in edge.f]
SWD = [spine, edge]
half = []
F2 = Face(lambda u, v: np.stack([u + bow(v), -np.interp(v, SP[:, 0], SP[:, 3]), v], -1), ref=lambda P, u, v: np.broadcast_to(V(0, -1, 0), P.shape))
half += [plate_(F2, [(-.036, .200), (-.034, .400), (-.012, .480, 1), (.012, .400), (.012, .200), (-.012, .175)], .006, .005, .006, 1, seam=.009, col=ARM, c=(-.012, .3)),
         neon(F2, [(-.012, .52), (-.012, .90), (-.010, 1.20), (-.008, 1.46)], .0055, ICE, CY, 0), line(F2, [(.018, .44), (.014, .90), (.010, 1.30), (.010, 1.56)], .0050, .004, CHROME, 0, taper=True)]
# Guard: two smooth crescents that sweep past the hand, on a lit collar.
SWD += [turned([(0, .096), (.024, .096), (.036, .108), (.040, .128), (.036, .148), (.026, .160), (0, .160)], 24, CHROME).scale(1.25, .80, 1),
        slab([(.026, .150), (.070, .158), (.112, .120), (.126, .052), (.112, -.030, 1), (.100, .040), (.080, .086), (.034, .106)], .024, col=ARM, c=(.092, .100), ch=.008),
        slab([(-.026, .106), (-.062, .118), (-.092, .172), (-.128, .240, 1), (-.080, .210), (-.044, .160)], .022, col=ARM, c=(-.066, .160), ch=.008),
        hoop(.0215, .0055, 'z', (0, 0, .094), 22, 8, HOT, MG)]
half += [neon(FLAT, [(.046, .140), (.082, .136), (.108, .090), (.112, .020)], .0055, HOT, MG, .012), neon(FLAT, [(-.046, .136), (-.074, .172), (-.110, .220)], .0050, HOT, MG, .011),
         lens(.015, (0, -.031, .128), (0, -1, 0), ICE, CY, CHROME)]
SWD += [half, flip_y(half), limb([(0, 0, -.160), (0, 0, -.03), (0, 0, .100)], [(.0165, .0145), (.0200, .0170), (.0180, .0160)], SUIT, 'skin', 14, 4),
        [hoop(.0195, .0042, 'z', (0, 0, -.125 + .045 * i), 14, 6, DARK) for i in range(5)],
        turned([(0, -.215), (.010, -.212), (.023, -.196), (.026, -.178), (.020, -.162), (0, -.160)], 20, CHROME), hoop(.0215, .0045, 'z', (0, 0, -.160), 20, 8, ICE, CY)]
SWAX = ((0, -1, 0), (0, 0, 1))
put('sword', aimed(SWD, GRIP, *SWAX))

# ================================================================ head

HC = V(0, -.020, 2.170)
hd = lambda *p: put('head', each(p, lambda g: g.move(*HC)))
skull = fuse([ball((.084, .110, .086), 28, 18).move(0, .012, .036), ball((.070, .084, .090), 24, 16).move(0, -.040, -.060), tube([(0, .05, .050), (0, .12, .060), (0, .170, .066)], [.080, .058, .044], 22, 5)], voxel=.009, smooth=10, tris=1500)
hd(skull.grad(*ARM2, 'z').use('bone').surface('smooth'))
MK = rod([(0, -.022, -.168), (0, -.024, -.085), (0, -.010, .010), (0, .004, .090)], [(.070, .034), (.108, .070), (.132, .096), (.112, .104)], ridge=.085, rw=52)
ES = -1                                  # the eyes are on its right: that side faces the rival's camera
# Half of the face is black glass with five lit segments, the other half a blank polished shell.
hd(plate_(MK, [(ES * 2.5, -.10, 1), (ES * 34, .12), (ES * 66, .42), (ES * 84, .70), (ES * 80, .90), (ES * 42, .98), (ES * 2.5, .98, 1)], .012, .006, .014, 3, col=(CUT, '#1d2026'), edge='#9ba0aa', mat='metal', seg=.012),
   plate_(MK, [(-ES * 2.5, -.10, 1), (-ES * 34, .12), (-ES * 66, .42), (-ES * 84, .70), (-ES * 80, .90), (-ES * 42, .98), (-ES * 2.5, .98, 1)], .015, .007, .014, 4, col=PEARL, edge='#ffffff', mat='metal', seg=.012),
   neon(MK, [(-ES * 16, .56), (-ES * 38, .66), (-ES * 64, .82)], .0070, ICE, CY, .014, seg=.02))


def eye(S, u, v, w, h, off=0.0, sk=.004, pop=.010, seg=.016):
    """One lit segment: a pointed almond with a white core. w, h in metres."""
    q = lambda k: [(u + ES * a * k / S.ku, v + b * k / S.kv, *t) for a, b, *t in ((-w, -sk, 1), (-w * .25, -h), (w * .45, -h * .72), (w, sk, 1), (w * .25, h), (-w * .45, h * .72))]
    return [plate_(S, q(1), pop + off, .004, .002, 1, col=('#ff1f9c', '#ff5cbb'), edge='#ff9ad6', mat=MG, surf=None, seg=seg), plate_(S, q(.55), pop + .0025 + off, .002, .001, 1, col=('#ffd9f0', '#ffffff'), edge='#ffffff', mat=MG, surf=None, seg=seg)]


for u, v, w, h in ((25, .905, .0190, .0125), (27, .740, .0230, .0165), (27, .560, .0195, .0130), (25, .405, .0155, .0100), (22, .280, .0115, .0075)):
    hd(eye(MK, ES * u, v, w, h, .006))
# Helmet: one smooth dome from brow to nape, a brow visor over its front edge, a polished crest. The eyes run on over the crown.
CR = rod([(0, -.088, .030), (0, -.03, .046), (0, .06, .052), (0, .160, .062)], [(.066, .092), (.092, .104), (.092, .102), (.058, .062)], UP)
lame = lambda v0, v1, w0, w1, h, col, inner=2, **kw: plate_(CR, [(0, v0 - .06), (w0 * .6, v0 + .01), (w0, v0 + .06), (w1, v1 - .10), (w1 * .6, v1 - .02), (0, v1 + .03), (-w1 * .6, v1 - .02), (-w1, v1 - .10), (-w0, v0 + .06), (-w0 * .6, v0 + .01)], h, .010, .016, inner, col=col, axis=1, c=(0, (v0 + v1) / 2), **kw)
hd(lame(.0, .99, 108, 100, .016, (ARM[0], ARM3[1]), 9, seg=.022), lame(-.06, .30, 108, 110, .030, ARM3, 4))
for u, v, w, h, off in ((30, .135, .0200, .0140, .028), (31, .430, .0185, .0130, .013), (31, .640, .0150, .0105, .013)):
    hd(eye(CR, ES * u, v, w, h, off))
cp = [CR.at(0, v, h)[0] for v, h in zip(np.linspace(-.14, 1.0, 9), (.022, .032, .036, .036, .034, .030, .024, .018, .010))]
hd(tube(cp, [(.004, .005), (.013, .020), (.017, .028), (.018, .032), (.017, .032), (.016, .028), (.014, .022), (.011, .016), (.005, .006)], 14, 4, 'round', UP, sharp=180).grad(*CHROME, 'z').use('metal').surface('smooth'))
# Cheek guards that frame the mask.
JF = rod([(0, .010, -.150), (0, .012, -.050), (0, .012, .070)], [(.080, .060), (.104, .090), (.118, .110)])
put('head', each([plate_(JF, [(42, -.08, 1), (62, .22), (94, .52), (112, .90), (140, .92), (130, .40), (92, .05)], .010, .008, .018, col=ARM, c=(96, .42), seg=.016)], lambda g: g.move(*HC)), mirror=True)
# Sensor hubs and two swept blades on each.
ORI = HC + V(.106, .034, .012)
put('head', pebble((.022, .036, .036), ORI, DARK, 'metal', 14), mirror=True)
put('ear.L', lens(.021, ORI + (.020, 0, 0), (1, 0, .1), ICE, CY, CHROME),
    aimed(leaf_blade(.430, .078, .020, ARM3, 'bone', (HOT, MG), .30, .06), ORI + (.006, .012, .004), (.30, .84, .52), (.25, -.55, .80)), mirror=True)
HS, HSD = HC + V(0, .158, .066), unit((0, 1, .22))
put('head', turned([(.030, -.030), (.052, -.022), (.058, 0), (.054, .020), (.044, .030), (.030, .028)], 26, CHROME).aim(HS, HSD, (0, 0, 1)), hoop(.0545, .0065, HSD, HS + HSD * .008, 28, 8, HOT, MG))

# ================================================================ hair: three smooth strands, graphite at the root, lit towards the point

H0 = [(0, .17, 2.243), (0, .34, 2.295), (0, .52, 2.275), (0, .67, 2.165), (0, .78, 2.000), (0, .85, 1.815), (0, .89, 1.62), (0, .92, 1.42)]
H1 = [(.026, .17, 2.236), (.070, .34, 2.262), (.120, .50, 2.200), (.160, .63, 2.065), (.190, .72, 1.890), (.210, .78, 1.69)]
HAIR = [m.chain('hair', H0, 'head'), m.chain('hal', H1, 'head'), m.chain('har', [(-x, y, z) for x, y, z in H1], 'head')]
HPTS = [V(H0).reshape(-1, 3), V(H1).reshape(-1, 3), V(H1).reshape(-1, 3) * (-1, 1, 1)]
for c, (bones, pts) in enumerate(zip(HAIR, HPTS)):
    cur, NS = spline(pts, 5), 30
    s = np.linspace(0, 1, NS)
    P = np.stack([np.interp(s, np.linspace(0, 1, len(cur)), cur[:, k]) for k in range(3)], 1)
    G = np.gradient(P, axis=0)
    G /= np.linalg.norm(G, axis=1, keepdims=True)
    C_, M_ = ((HOT, MG), (ICE, CY), (ICE, CY))[c]
    X_ = V(1, 0, 0) if c == 0 else unit(np.cross((0, .4, 1), cur[-1] - cur[0]))
    kn = spline(np.array([(0, .62), (.10, .84), (.22, .80), (.34, .86), (.50, 1.0), (.70, .84), (.86, .48), (1, .06)]), 8)
    rr = (.066, .050, .050)[c] * np.interp(s, kn[:, 0], kn[:, 1])
    ph = np.linspace(0, 2 * np.pi, 18, endpoint=False)

    def skin_(a, i):
        x = unit(X_ - G[i] * np.dot(X_, G[i]))
        return P[i] + np.outer(np.cos(a) * rr[i], x) + np.outer(np.sin(a) * rr[i] * .78, np.cross(x, G[i]))
    rings = [skin_(ph, i) for i in range(NS - 1)] + [P[-1][None]]
    k0 = 19                              # from here on the strand is lit
    for a, b, lit in ((0, k0 + 1, False), (k0, NS, True)):
        g = forge._stitch(rings[a:b], False, 180)
        if ((g.v[:len(ph)] - P[a]) * g.normals()[:len(ph)]).sum() < 0:
            g.f = [q[::-1] for q in g.f]
        t = np.concatenate([np.full(len(r), s[a + i]) for i, r in enumerate(rings[a:b])])
        if lit:
            w_ = smoothstep(t, .74, 1.0)[:, None]
            g.col[:, :3] = mix(('#8a1457', '#0c6c8c', '#0c6c8c')[c], C_[0], smoothstep(t, .65, .80)) * (1 - w_) + rgb(('#ffc4ea', '#d6fbff', '#d6fbff')[c]) * w_
            put(None, g.use(M_), bones=bones, power=5)
        else:
            g.col[:, :3] = mix(ARM[0], ARM3[1], smoothstep(t, .02, .42))
            g.tint(('#c0307f', '#2595b8', '#2595b8')[c], smoothstep(t, .54, .65))
            put(None, g.use('bone').surface('smooth'), bones=bones, power=5)
    for a in (90, 270):                  # one light line along the top, one below
        a = np.radians([a])
        q = np.array([skin_(a, i)[0] for i in range(9, k0 + 1)])
        n_ = q - P[9:k0 + 1]
        n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
        put(None, ridge(q, n_, .0110, .006, C_, taper=True, mat=M_), bones=bones, power=5)
    f = .25                              # one polished clasp holds each tail together
    p = np.array([np.interp(f, s, P[:, k]) for k in range(3)])
    d = unit(np.array([np.interp(f + .02, s, P[:, k]) for k in range(3)]) - p)
    R_ = .058 if c == 0 else .044
    put(bones[int(f * len(bones))], turned([(R_ * .84, -.026), (R_, -.018), (R_ * 1.06, 0), (R_, .018), (R_ * .84, .026)], 22, CHROME).scale(1, .78, 1).aim(p, d, np.cross(X_, d)), hoop(R_ * 1.05, .0055, 'z', (0, 0, 0), 24, 6, C_, M_).scale(1, .78, 1).aim(p, d, np.cross(X_, d)))

# ================================================================ half-cape: one whole smooth cloth with two points

AN = spline([(.172, -.108, 1.868), (.240, -.070, 1.892), (.285, .020, 1.898), (.205, .118, 1.885), (.118, .158, 1.874), (.030, .160, 1.862)], 8)
HE = spline([(.380, -.190, 0), (.520, -.120, 0), (.590, .110, 0), (.480, .400, 0), (.280, .540, 0), (.050, .530, 0)], 8)
CL = lambda s: np.interp(s, [0, .15, .4, .7, 1], [.74, .90, 1.06, 1.18, 1.10])
NC, NB = 6, 4


def cloak_pt(s, v):
    s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
    t = np.linspace(0, 1, len(AN))
    A_ = np.stack([np.interp(s, t, AN[:, k]) for k in range(3)], -1)
    B_ = np.stack([np.interp(s, t, HE[:, k]) for k in range(2)], -1)
    w = (np.maximum(v, 0) ** .8)[..., None]
    p = np.empty(s.shape + (3,))
    p[..., :2] = A_[..., :2] * (1 - w) + B_ * w
    p[..., 2] = A_[..., 2] - CL(s) * (v - .06 * np.sin(np.pi * np.clip(v * 3, 0, 1)))
    return p


CLOAK = [m.chain(f'cl{c}', cloak_pt(c / (NC - 1), np.linspace(0, 1, NB + 1)), 'chest') for c in range(NC)]
CLB = [b for c in CLOAK for b in c]
tail = lambda u, c, w: np.clip(1 - np.abs(u - c) / w, 0, 1) ** 1.25
UC = .70                                 # the middle of the long point, where the sign sits
HEM = lambda u: .60 + .40 * np.log(np.exp(14 * tail(u, .20, .24) * .72) + np.exp(14 * tail(u, UC, .33)) - 1) / 14 - .17 * np.clip((np.abs(np.asarray(u) - .5) - .34) / .16, 0, 1) ** 2      # two swallow points, one longer


def cloak_fn(u, v):
    u, v = np.clip(u, 0, 1), np.clip(v, 0, 1.05) * HEM(np.clip(u, 0, 1))
    p = cloak_pt(u, v)
    out = p - (0, .02, 0)
    out[..., 2] = 0
    out /= np.linalg.norm(out, axis=-1, keepdims=True) + 1e-9
    calm = 1 - .80 * smoothstep(np.abs(u - UC), .22, .10)          # the marked field hangs flat
    return p + out * (np.cos(u * 2 * np.pi * 5) * (.004 + .040 * smoothstep(v, .05, .85)) * calm)[..., None]


CIN = Face(cloak_fn, .85, 1.0, lambda P, u, v: -(P - (0, .02, 0)) * (1, 1, 0), h=.012)
COUT = Face(cloak_fn, .85, 1.0, lambda P, u, v: (P - (0, .02, 0)) * (1, 1, 0), h=.012)
CLEV = Face(lambda u, v: cloak_fn(u, v / HEM(np.clip(u, 0, 1))), .85, 1.0, COUT.ref, h=.012)       # level heights, whatever the hem does
cu = np.unique(np.concatenate([np.linspace(0, 1, 45), [.20, UC]]))
cv = np.linspace(0, 1, 13)
circ = dict(bones=CLB, power=5)
g, vv = grid(COUT, cu, cv, .0045, ARM, 'cloth'), np.tile(cv, len(cu))
g.col[:, :3] = mix('#4a4f59', '#1c1e24', smoothstep(vv, 0, .80))
put(None, g, grid(CIN, cu, cv, .0045, ('#2b2e36', '#646973'), 'cloth'), **circ)
rim = np.array([(0, v) for v in np.linspace(.02, 1, 16)] + [(u, 1) for u in cu] + [(1, v) for v in np.linspace(1, .02, 16)])
P_, N_ = COUT.pn(rim[:, 0], rim[:, 1])
o_ = np.gradient(P_, axis=0)
o_ = np.cross(o_, N_)
o_ /= np.linalg.norm(o_, axis=1, keepdims=True)
if o_[len(o_) // 2, 2] > 0:
    o_ = -o_
rs_ = []                                  # rounded lit hem that wraps both sides
for a_ in np.linspace(-90, 90, 5):
    q = math.radians(a_)
    rs_.append(P_ + o_ * (.007 * math.cos(q) - .001) + N_ * (.0085 * math.sin(q)))
nn = len(P_)
hem = Geo(np.vstack(rs_), [(j * nn + i, j * nn + i + 1, (j + 1) * nn + i + 1, (j + 1) * nn + i) for j in range(4) for i in range(nn - 1)], sharp=180)
if (hem.normals()[2 * nn:3 * nn] * o_).sum() < 0:
    hem.f = [q[::-1] for q in hem.f]
put(None, hem.paint('#ff58bb').use(MG), **circ)
# Outside: the sign of the five eyes, framed by two long lines. Inside: circuit lines that follow the folds.
for v, w, h in ((.255, .074, .024), (.350, .100, .036), (.455, .084, .028), (.550, .064, .021), (.630, .044, .015)):
    put(None, eye(CLEV, UC, v, w, h, 0, .009, .012, .03), **circ)
for sx in SIDES:
    put(None, neon(COUT, [(UC + sx * .150, .16), (UC + sx * .165, .42), (UC + sx * .115, .68), (UC + sx * .012, .93)], .0090, ICE, CY, .0050, seg=.05), **circ)
put(None, neon(COUT, [(.08, .22), (.10, .55), (.19, .92)], .0085, ICE, CY, .0050, seg=.05), neon(COUT, [(.36, .22), (.32, .55), (.21, .92)], .0085, ICE, CY, .0050, seg=.05), **circ)
for i in range(5):
    u = .10 + .2 * i
    put(None, neon(CIN, [(u, .10), (u, .42), (u + .035, .52), (u + .035, .88)], .0070, ICE, CY, .0050, seg=.05), **circ)

# High collar: one flared shell, bright inside.
KA = spline([(.095, -.112, 1.868), (.150, -.060, 1.905), (.148, .030, 1.925), (.085, .098, 1.925), (-.010, .118, 1.915), (-.090, .092, 1.900)], 8)


def collar_fn(u, v):
    u = np.clip(u, 0, 1)
    t = np.linspace(0, 1, len(KA))
    a = np.stack([np.interp(u, t, KA[:, k]) for k in range(3)], -1)
    o = (a - (0, .01, 0)) * (1, 1, 0)
    o /= np.linalg.norm(o, axis=-1, keepdims=True)
    h = np.interp(u, *CH_)
    v = np.maximum(v, 0)
    return a + o * (.012 + .125 * v ** 1.5 * h / .2)[..., None] + (h * v)[..., None] * V(0, .10, 1)


CH_ = spline([(0, .030), (.12, .085), (.36, .150), (.62, .225), (.80, .165), (1, .040)], 8).T
co = Face(collar_fn, .42, .19, lambda P, u, v: (P - (0, .01, 0)) * (1, 1, 0))
ci = Face(collar_fn, .42, .19, lambda P, u, v: -(P - (0, .01, 0)) * (1, 1, 0))
ku_ = np.linspace(0, 1, 36)
put('chest', grid(co, ku_, np.linspace(0, 1, 8), .005, ARM), grid(ci, ku_, np.linspace(0, 1, 8), .005, ('#2b2e36', '#646973')))
P_, N_ = co.pn(ku_, np.ones(36))
put('chest', tube(P_, .0078, 8, 1, 'round', sharp=180).paint('#ff58bb').use(MG), neon(ci, [(.10, .72), (.36, .74), (.62, .78), (.86, .70)], .0070, ICE, CY, .005), line(co, [(.02, .30), (.36, .34), (.62, .36), (.98, .30)], .0080, .006, CHROME, .004, taper=True))
# Yoke over the left shoulder, with the clasp in front.
YK = rod([(.130, .020, 1.852), (.215, .020, 1.856), (.300, .020, 1.836)], [(.074, .128), (.082, .130), (.066, .108)], UP)
put('chest', plate_(YK, [(0, -.06), (62, .0), (96, .30), (88, .66), (46, .98), (0, 1.12, 1), (-46, .98), (-88, .66), (-96, .30), (-62, .0)], .012, .010, .020, 5, bulge=.008, col=(ARM[1], ARM[0]), axis=1),
    neon(YK, [(66, .22), (40, .60), (0, .74), (-40, .60), (-66, .22)], .0075, HOT, MG, .013))
q_, n_ = YK.at(74, .42, .014)
put('chest', lens(.024, q_, n_, ICE, CY, CHROME))

# ================================================================ right pauldron: a big shell over a small one and a swept fin

PS = lambda x0, x1, r: rod([(x0, .012, SHZ + .004), ((x0 + x1) / 2, .012, SHZ + .010), (x1, .012, SHZ - .012)], [(r[0] * .92, r[1] * .95), r, (r[0] * .72, r[1] * .74)], UP)
shell = lambda lo, tip: [(0, -.04), (60, .0), (98, .22), (92, .56), (50, lo), (0, tip, 1), (-50, lo), (-92, .56), (-98, .22), (-60, .0)]
for x0, x1, r, col, h in ((-.285, -.455, (.084, .092), ARM, .008), (-.150, -.350, (.108, .124), ARM3, .012)):
    S_ = PS(x0, x1, r)
    put('pad.R', plate_(S_, shell(.84, 1.06), h, .011, .022, 5, bulge=.010, col=(col[1], col[0]), axis=1))
S_ = PS(-.150, -.350, (.106, .122))
put('pad.R', groove(S_, [(86, .34), (60, .74), (0, .92), (-60, .74), (-86, .34)], .017), studs(S_, .0145, (24, .16), (34, .17)), neon(S_, [(74, .20), (52, .54), (0, .72), (-52, .54), (-74, .20)], .0085, HOT, MG, .016), lens(.020, *S_.at(0, .24, .022), ICE, CY, CHROME),
    aimed(leaf_blade(.330, .088, .024, ARM3, 'bone', (ICE, CY), .28, .16), (-.235, .075, SHZ + .080), (-.34, .62, .72), (.2, -.75, .65)),
    aimed(leaf_blade(.215, .066, .020, ARM, 'bone', (ICE, CY), .28, .16), (-.310, .070, SHZ + .050), (-.52, .72, .46), (.1, -.5, .85)))

# ================================================================ drone: a ring of three smooth arcs round one eye

DR = V(-.55, .42, 2.06)
m.bone('drone', DR, DR + (0, -.2, 0), 'root')
m.bone('dring', DR, DR + (0, -.12, 0), 'drone')
m.bone('dgim', DR, DR + (0, 0, .12), 'drone')
dr = lambda b, *p: put(b, each(p, lambda g: g.scale(.92).move(*DR)))
yr = lambda R, a: V(R * math.cos(math.radians(a)), 0, R * math.sin(math.radians(a)))
for i in range(3):
    a = 120 * i + 30
    aa = np.linspace(a - 48, a + 48, 11)
    w_ = np.interp(np.abs(aa - a), [0, 34, 48], [1, .86, .30])
    dr('dring', tube([yr(.172, q) for q in aa], np.stack([.034 * w_, .026 * w_], 1), 12, 2, 'round', (0, 1, 0), sharp=180).grad(ARM[0], ARM3[1], 'y', .03, -.03).use('bone').surface('smooth'))
    for sd in SIDES:
        q = np.array([yr(.172, t) for t in np.linspace(a - 38, a + 38, 16)])
        dr('dring', ridge(q + (0, sd * .0258, 0), np.tile(V(0, sd, 0), (16, 1)), .0085, .006, ICE, taper=True, mat=CY))
    dr('dring', each(leaf_blade(.165, .058, .016, ARM3, 'bone', (HOT, MG), .28, .20), lambda g: g.move(0, 0, .190).rot(0, 90 - a, 0)), pebble(.0155, yr(.172, a + 60), HOT, MG, 14),
       tube([yr(.172, a + e) for e in (44, 52, 60, 68, 76)], .0075, 10, 2, sharp=180).grad(*CHROME, 'z').use('metal').surface('smooth'))
dr('drone', pebble((.068, .064, .068), (0, 0, 0), ARM2, 'metal', 22), hoop(.050, .0075, 'y', (0, -.050, 0), 26, 6, CHROME), turned([(0, .052), (.030, .056), (.046, .052)], 26, (CUT, '#1d2026')).rot(90, 0, 0),
   hoop(.033, .0055, 'y', (0, -.058, 0), 26, 8, HOT, MG), pebble((.018, .012, .018), (0, -.056, 0), ('#ffd9f0', '#ffffff'), MG, 18), lens(.026, (0, .058, 0), (0, 1, 0), ICE, CY, CHROME))
for a in (90, 210, 330):
    dr('drone', tube([yr(.058, a), yr(.098, a)], [(.013, .013), (.007, .007)], 12, 4, sharp=180).grad(*CHROME, 'z').use('metal').surface('smooth'))
dr('dgim', hoop(.108, .0085, 'y', (0, 0, 0), 34, 6, CHROME), [pebble(.0125, yr(.108, a), ICE, CY, 14) for a in (0, 90, 180, 270)])

# ================================================================ broader shoulders: everything from the collar bones outwards moves out, the shoulder armour grows

WIDE = .055
OUTER = ('chest', 'clav', 'pad', 'arm', 'act', 'hand', 'fg', 'wbl', 'sword', 'cl')


def widen(P, cloth=False):
    P = np.array(P, float)
    gate = 1 if cloth else smoothstep(P[..., 2], 1.52, 1.74)
    P[..., 0] += np.sign(P[..., 0]) * WIDE * smoothstep(np.abs(P[..., 0]), .07, .20) * gate
    return P


for g in m.parts:
    n_ = list(g.w[1]) if isinstance(g.w[1], (list, tuple)) else [g.w[1]]
    if any(str(b).startswith(OUTER) for b in n_):
        g.v = widen(g.v, all(str(b).startswith('cl') and not str(b).startswith('clav') for b in n_))
        if all(str(b).startswith('pad') for b in n_):
            c = V(math.copysign(.215 + WIDE, g.v[:, 0].mean()), AY, SHZ)
            g.v = c + (g.v - c) * 1.20
for b, (h, t, p) in list(m.bones.items()):
    if b.startswith(OUTER) and b != 'chest':
        cl = b.startswith('cl') and not b.startswith('clav')
        m.bones[b] = (widen(h, cl), widen(t, cl), p)
GRIP = m.bones['sword'][0].copy()

# ================================================================ motion: controls -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
mq = lambda a: Matrix([list(r) for r in np.asarray(a, float)]).to_quaternion()
BODY = [b for b in m.bones if not b.startswith('fx')]
HEAD = {b: Vector(m.bones[b][0]) for b in BODY}
TAIL = {b: Vector(m.bones[b][1]) for b in BODY}
PAR = {b: m.bones[b][2] for b in BODY}


def basis(a, b):
    """Right-handed frame with its first axis on a and its second towards b."""
    a = unit(a)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


class Pose:
    """Forward kinematics; q and l are what the kit wants: a turn about the monster's axes relative to the parent."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.s = {}, {}, {}, {}, {}

    def turn(s, b, q=None, loc=(0, 0, 0)):
        q = Quaternion() if q is None else q if isinstance(q, Quaternion) else quat(q)
        p = PAR[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b], s.R[b] = q, Vector(loc), R0 @ q
        s.T[b] = T0 + R0 @ (HEAD[b] + Vector(loc)) - s.R[b] @ HEAD[b]

    def face(s, b, R, loc=(0, 0, 0)):
        """R: the bone's turn in the world."""
        p = PAR[b]
        s.turn(b, (s.R[p].inverted() if p else Quaternion()) @ R, loc)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def point(s, b, target):
        """Aim a bone at a point, the shortest way from its rest direction. Returns the distance."""
        p = PAR[b]
        o = s.at(p, HEAD[b])
        d0 = s.R[p] @ (TAIL[b] - HEAD[b])
        d = Vector(np.asarray(target, float) - o)
        s.face(b, d0.rotation_difference(d) @ s.R[p])
        return d.length

    def reach(s, up, low, end, target, pole, hinge, sign):
        P = s.at(PAR[up], HEAD[up])
        u0, f0 = np.array(HEAD[low] - HEAD[up]), np.array(HEAD[end] - HEAD[low])
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        D = np.clip(np.linalg.norm(d), abs(a - b) + .03, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h = sign * np.cross(u, k)
        s.face(up, mq(basis(K - P, h) @ basis(u0, V(*hinge)).T))
        s.face(low, mq(basis(E - K, h) @ basis(f0, V(*hinge)).T))
        return unit(E - K)


STANCE = dict(
    hips=(.02, .10, -.27, 16, 0, -22), waist=(7, 0, -6), chest=(6, 2, -4), head=(-11, 0, 2), clav=(0, 8),
    hr=(-.64, .04, 1.32), pr=(-.6, .70, .45), sd=(-.36, .66, -.47), se=(-.44, -.90, .10), flip=(0,),
    hl=(.27, -.78, 1.53), pl=(.75, .30, -.55), fd=(-.15, -1, .62), pn=(-.25, -.62, -1), curl=(8, 36, 13), gr=(66, 98),
    fl=(.27, -.47, 0, 0, 18), fr=(-.34, .40, 0, 10, -36), kl=(.45, -1, .1), kr=(-.85, -.65, .1),
    dr=(-.70, .26, 1.92, -50, 0, 10), spin=(0, 0), wb=(0,), ear=(0,), vis=(1, 1, 1))


hover = lambda q: V(q[0] * .74, q[1] + .14, q[2] + .03)                 # the drone keeps close behind his right shoulder


def solve(c, ref=None):
    B = Pose()
    B.turn('root')
    hl = V(*c['hips'][:3])
    B.turn('hips', c['hips'][3:], hl)
    B.turn('waist', c['waist'])
    B.turn('chest', c['chest'])
    H = quat(c['head'])
    B.face('neck', B.R['chest'].slerp(H, .42))
    B.face('head', H)
    ea = float(c['ear'][0])
    B.turn('ear.L', (ea, 0, -ea * .5)), B.turn('ear.R', (ea, 0, ea * .5))
    B.turn('clav.L', (0, -c['clav'][0], 0)), B.turn('clav.R', (0, c['clav'][1], 0))
    # Right arm and sword. sd: where the thumb side of the fist points; flip turns the sword over in the hand.
    f = B.reach('arm1.R', 'arm2.R', 'hand.R', hl + c['hr'], c['pr'], (0, 0, 1), -1)
    d = unit(c['sd'])
    e = V(*c['se']) if np.linalg.norm(c['se']) > .05 else f
    e = unit(e - d * np.dot(e, d))
    B.face('hand.R', mq(np.stack([-e, -d, np.cross(e, d)], 1)))
    B.turn('sword', (float(c['flip'][0]), 0, 0))
    B.reach('arm1.L', 'arm2.L', 'hand.L', hl + c['hl'], c['pl'], (0, 0, 1), 1)
    B.face('hand.L', mq(basis(V(*c['fd']), -V(*c['pn'])) @ basis(V(1, 0, 0), V(0, 0, 1)).T))
    B.turn('wbl', None, (float(c['wb'][0]), 0, 0))
    a, b, sp = c['curl']
    for i in range(1, 5):
        k = 1 + .10 * (i - 2.5) + (.35 if i == 4 else 0) * .3
        B.turn(f'fga{i}.L', (0, a * k, -sp * (2.5 - i) * -1)), B.turn(f'fgb{i}.L', (0, b * k, 0))
        g = c['gr']
        B.turn(f'fga{i}.R', (0, -g[0], 0)), B.turn(f'fgb{i}.R', (0, -g[1], 0))
    B.turn('fga5.L', quat((0, 0, a * .3 - 6)) @ quat((a * .5, 0, 0))), B.turn('fgb5.L', (b * .4, 0, b * .3))
    k = c['gr'][0] / 66
    B.turn('fga5.R', quat((38 * k, 0, -38 * k))), B.turn('fgb5.R', (26 * k, 0, -44 * k))
    for q, s in (('.L', 1), ('.R', -1)):
        A = B.q['arm1' + q]
        D = A @ ref.q['arm1' + q].inverted() if ref else Quaternion()
        B.face('pad' + q, B.R['clav' + q].slerp(B.R['arm1' + q], .42))
        x, y, z, pitch, yaw = c['fl' if s > 0 else 'fr']
        F = quat((pitch, 0, yaw))
        toe = V(x, y, z + .025)
        B.reach('leg1' + q, 'leg2' + q, 'foot' + q, toe + np.array(F @ (HEAD['foot' + q] - HEAD['toe' + q])), c['kl' if s > 0 else 'kr'], (1, 0, 0), -1)
        B.face('foot' + q, F)
        B.face('toe' + q, quat((min(pitch, 0) if z < .02 else pitch * .5, 0, yaw)))
        B.face('knee' + q, B.R['leg1' + q].slerp(B.R['leg2' + q], .5))
        t = np.array(B.q['leg1' + q] @ (HEAD['leg2' + q] - HEAD['leg1' + q]))
        fwd, out = math.degrees(math.atan2(-t[1], -t[2])), math.degrees(math.atan2(s * t[0], -t[2]))
        B.turn('tas' + q, (-fwd * .55, -s * max(out, 0) * .75, 0))
        # Pistons and the spring look at their mounts.
        pa, pb = B.at('arm1' + q, HEAD['actA' + q]), B.at('arm2' + q, HEAD['actB' + q])
        B.point('actA' + q, pb), B.point('actB' + q, pa)
        pa, pb = B.at('leg2' + q, HEAD['shkA' + q]), B.at('foot' + q, HEAD['shkB' + q])
        L = B.point('shkA' + q, pb)
        B.point('shkB' + q, pa), B.point('spr' + q, pb)
        B.s['spr' + q] = (1, float(np.clip((L - .095) / (np.linalg.norm(SK_B - SK_A) - .095), .4, 1.2)), 1)
    B.face('drone', quat(c['dr'][3:]), hover(c['dr']) - np.array(HEAD['drone']))
    B.turn('dring', (0, float(c['spin'][0]), 0)), B.turn('dgim', quat((0, 0, float(c['spin'][1]))))
    return B


def pchip(x, y, q):
    """Monotone cubic: a held value stays held, nothing overshoots."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = np.diff(x)
    d = np.diff(y, axis=0) / h[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = d[i - 1] * d[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (a + b) / (a / d[i - 1] + b / d[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + g[i + 1] * h[i] * t * t * (t - 1)


def controls(keys, L, extra=None):
    tr = {}
    for k, v in STANCE.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [t[f] for f in fr])

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn


# ---------------------------------------------------------------- soft parts

class Soft:
    """Chains of points under gravity, wind and drag; side springs hold a cloth together; capsules push it out."""

    def __init__(s, rows, bone, wind, stiff, side=True, drag=.96, hit=()):
        s.rest = np.array([[np.array(m.bones[b][0]) for b in r] + [np.array(m.bones[r[-1]][1])] for r in rows])
        s.names, s.bone, s.wind, s.stiff, s.drag, s.hit = rows, bone, wind, stiff, drag, hit
        s.x, s.p = s.rest.copy(), s.rest.copy()
        s.len = np.linalg.norm(np.diff(s.rest, axis=1), axis=2)
        s.sd = np.linalg.norm(np.diff(s.rest, axis=0), axis=2) if side and len(rows) > 1 else None

    def step(s, R, T, caps, t, dt):
        goal = s.rest @ np.array(R).T + np.array(T)
        v = (s.x - s.p) * s.drag
        s.p = s.x.copy()
        s.x = s.x + v + (V(0, 0, -9.8) + s.wind(t, s.x)) * dt * dt
        n = s.x.shape[1]
        w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(s.stiff)), s.stiff)[None, :, None]
        s.x = s.x + (goal - s.x) * w
        for _ in range(5):
            s.x[:, 0] = goal[:, 0]
            if s.sd is not None:
                d = s.x[1:] - s.x[:-1]
                L = np.linalg.norm(d, axis=2) + 1e-9
                f = d * ((L - np.clip(L, s.sd * .70, s.sd * 1.10)) / L * .5)[..., None]
                s.x[:-1] += f
                s.x[1:] -= f
            for k in s.hit:
                A, Bb, r = caps[k]
                ab = Bb - A
                q = np.clip(((s.x - A) @ ab) / (ab @ ab), 0, 1)
                d = s.x - (A + q[..., None] * ab)
                L = np.linalg.norm(d, axis=2) + 1e-9
                s.x += d * (np.maximum(r - L, 0) / L)[..., None]
            s.x[..., 2] = np.maximum(s.x[..., 2], .06)
            for i in range(1, n):
                if i > 1:                        # tails and cape bend in a curve, they never fold
                    e, d = s.x[:, i - 1] - s.x[:, i - 2], s.x[:, i] - s.x[:, i - 1]
                    e, d = [q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9) for q in (e, d)]
                    co = (e * d).sum(1, keepdims=True)
                    lim = math.radians(24 if s.sd is None else 26)
                    if co.min() < math.cos(lim):
                        k = d - e * co
                        k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
                        q = np.where(co < math.cos(lim), s.x[:, i - 1] + (e * math.cos(lim) + k * math.sin(lim)) * s.len[:, i - 1][:, None], s.x[:, i])
                        s.p[:, i] += (q - s.x[:, i]) * .9
                        s.x[:, i] = q
                d = s.x[:, i] - s.x[:, i - 1]
                s.x[:, i] = s.x[:, i - 1] + d * (s.len[:, i - 1] / (np.linalg.norm(d, axis=1) + 1e-9))[:, None]
        s.x[:, 0] = goal[:, 0]

    def pose(s, B, x):
        n = len(s.names)
        for c, row in enumerate(s.names):
            a, b = max(c - 1, 0), min(c + 1, n - 1)
            for i, bn in enumerate(row):
                if s.sd is not None:
                    v = x[b, i] + x[b, i + 1] - x[a, i] - x[a, i + 1]
                    v0 = s.rest[b, i] + s.rest[b, i + 1] - s.rest[a, i] - s.rest[a, i + 1]
                else:
                    v, v0 = np.array(B.R[s.bone] @ Vector((1, 0, 0))), V(1, 0, 0)
                B.face(bn, mq(basis(x[c, i + 1] - x[c, i], v) @ basis(s.rest[c, i + 1] - s.rest[c, i], v0).T))


def capsules(B):
    P = lambda b, x=None: B.at(b, HEAD[b] if x is None else x)
    return dict(torso=(P('hips'), B.at('chest', (0, .01, 1.78)), .165), head=(P('head'), B.at('head', (0, .02, 2.20)), .13),
                ual=(P('arm1.L'), P('arm2.L'), .085), fal=(P('arm2.L'), P('hand.L'), .075),
                tl=(P('leg1.L'), P('leg2.L'), .125), sl=(P('leg2.L'), P('foot.L'), .10), tr=(P('leg1.R'), P('leg2.R'), .125), sr=(P('leg2.R'), P('foot.R'), .10))


SETTLED = {}


def bake(fn, L, loop=False, gust=lambda f: V(0, 0, 0), jumps=()):
    """Solve every frame, run the soft parts, return the poses. jumps: (from, to) frames in which the body is out of sight."""
    def wind(t, x, k):
        w = 2 * math.pi * t / (L if loop else 80.0)
        a = np.zeros_like(x)
        ph = x[..., 0] * 2.6 - x[..., 2] * 2.4
        a[..., 1] = k * (4.2 + 1.7 * np.sin(w + ph) + 1.0 * np.sin(2 * w + ph * 1.7))
        a[..., 0] = k * (1.5 + 1.2 * np.sin(w + 1.3 + x[..., 2] * 2))
        a[..., 2] = k * .9 * np.sin(2 * w + x[..., 1] * 3)
        return a + gust(t) * k
    body = [solve(fn(f), REF) for f in range(L + 1)]
    soft = {'cloak': Soft(CLOAK, 'chest', lambda t, x: wind(t, x, 1.0) + V(2.6, 2.6, .6), (1, .05, .02, .012, .008), hit=('torso', 'ual', 'fal', 'tl', 'sl', 'tr', 'sr'))}
    for i, r in enumerate(HAIR):
        soft[f'hair{i}'] = Soft([r], 'head', lambda t, x, i=i: wind(t, x, (1.5, 1.7, 1.6)[i]) + V((0, 1.6, -3.4)[i], 2.2, 5.2 + .8 * i), (1, .22, .06, .012, 0), side=False, drag=.955, hit=('torso', 'head'))
    for k, s in soft.items():
        if SETTLED:
            s.x, s.p = SETTLED[k][0].copy(), SETTLED[k][1].copy()
    sub, dt = 4, 1 / 120
    pos = {}
    for r in range(4 if loop else 1):
        pos = {k: [s.x.copy()] for k, s in soft.items()}
        for f in range(L):
            A, N = body[f], body[f + 1]
            ca, cb = capsules(A), capsules(N)
            for j in range(1, sub + 1):
                t = j / sub
                caps = {k: (ca[k][0] * (1 - t) + cb[k][0] * t, ca[k][1] * (1 - t) + cb[k][1] * t, ca[k][2]) for k in ca}
                for s in soft.values():
                    if any(a <= f < b for a, b in jumps):       # the soft parts travel with it
                        go = np.array(N.at(s.bone, HEAD[s.bone]) - A.at(s.bone, HEAD[s.bone])) * .85 / sub
                        s.x, s.p = s.x + go, s.p + go
                    s.step(A.R[s.bone].slerp(N.R[s.bone], t).to_matrix(), A.T[s.bone].lerp(N.T[s.bone], t), caps, f + t, dt)
            for k, s in soft.items():
                pos[k].append(s.x.copy())
    for k, s in soft.items():
        if loop:
            SETTLED[k] = (pos[k][0].copy(), pos[k][0] - (s.x - s.p))
        for f in range(L + 1):
            w = f / L if loop else float(smoothstep(f, L - 18, L))
            pos[k][f] = pos[k][f] + (pos[k][0] - pos[k][L]) * w if loop else pos[k][f] * (1 - w) + SETTLED[k][0] * w
    for f, B in enumerate(body):
        for k, s in soft.items():
            s.pose(B, pos[k][f])
    return body


deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def keys_of(P, frames):
    return {f: {b: dict(rot=deg(P[f].q[b] @ ST.q[b].inverted()), loc=tuple(P[f].l[b] - ST.l[b]), scale=P[f].s.get(b, 1)) for b in BODY if b != 'root'} for f in frames}


# ================================================================ idle

REF = None
REF = solve({k: V(*v) for k, v in STANCE.items()})
IDLE = 88


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, l, up = math.sin(w), math.sin(w - .8), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.010 * s, .012 * up, -.028 * up, 1.2 * up, 0, 1.0 * s)
    c['chest'] = c['chest'] + (-3.0 * up, .6 * s, .8 * l)
    c['head'] = c['head'] + (1.4 * l, 0, 3.0 * s)
    c['hr'] = c['hr'] + (-.010 * up, .012 * l, .020 * up)
    c['sd'] = unit(c['sd']) + (.03 * l, .02 * s, .045 * l)
    c['hl'] = c['hl'] + (.010 * s, -.014 * up, .024 * l)
    c['curl'] = c['curl'] + (5 * l, 7 * l, 0)
    c['dr'] = c['dr'] + (.075 * math.sin(w), .055 * math.cos(w), .045 * math.sin(2 * w), 4 * s, 0, 7 * l)
    c['spin'] = np.array((-240.0 * f / IDLE, 360.0 * f / IDLE))
    j = max(0, 1 - abs(f - 58) / 1.5) - max(0, 1 - abs(f - 61) / 1.2) * .7        # a skipped frame in the machine
    c['head'] = c['head'] + (0, 7 * j, 9 * j)
    c['ear'] = np.array((7 * max(0, math.sin(2 * w - 1)) ** 6 - 16 * abs(j),))
    c['chest'] = c['chest'] + (0, 3 * j, 4 * j)
    c['hl'] = c['hl'] + (.02 * j, 0, -.03 * j)
    return c


idle = bake(controls({}, IDLE, breathe), IDLE, True)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in BODY if b != 'root'})

# ================================================================ light: flat drawings with soft edges

HIDDEN = forge.HIDDEN
MGX, CYX, WHX = ('#ffd9f0', '#ff2fa8'), ('#e6feff', '#19d8f5'), ('#ffffff', '#ff9ad6')
O3 = (0, 0, 0)


def soft(P, N, core, halo, col=CYX, a=1.0, ah=.55, closed=False, fade=None):
    """Glowing line: a bright core that fades out on both sides."""
    P, n = np.asarray(P, float), len(P)
    T_ = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    S = np.cross(np.broadcast_to(N, P.shape), T_)
    S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    f = np.ones(n) if fade is None else np.asarray(fade, float)
    v = np.stack([P + S * o for o in (-halo, -core, core, halo)], 1).reshape(-1, 3)
    c = np.tile(np.stack([np.r_[rgb(col[0] if i in (1, 2) else col[1]), (0, a, a, 0)[i]] for i in range(4)]), (n, 1))
    c[:, 3] *= np.repeat(f, 4)
    q = [(4 * i + j, 4 * i + j + 1, 4 * ((i + 1) % n) + j + 1, 4 * ((i + 1) % n) + j) for i in range(n if closed else n - 1) for j in range(3)]
    return Geo(v, q, c, 'fx', 180)


class Sheet:
    """A plane in space to draw on, in metres."""

    def __init__(s, c, ex, ey):
        s.c, s.ex = V(*c), unit(ex)
        s.ey = unit(V(*ey) - s.ex * np.dot(ey, s.ex))
        s.n = np.cross(s.ex, s.ey)

    def at(s, p, h=0.0):
        p = np.asarray(p, float)
        return s.c + p[..., :1] * s.ex + p[..., 1:2] * s.ey + s.n * h

    def line(s, p, core=.006, halo=.018, col=CYX, a=1.0, ah=.55, closed=False, fade=None, h=0.0):
        return soft(s.at(p, h), s.n, core, halo, col, a, ah, closed, fade)

    def ring(s, R, core=.006, halo=.018, col=CYX, a0=0, a1=360, a=1.0, ah=.55, seg=9, fade=None):
        seg = min(seg, 5)
        full = abs(a1 - a0) >= 360
        n = max(3, int(abs(a1 - a0) / seg))
        t = np.radians(np.linspace(a0, a1, n + (0 if full else 1), endpoint=not full))
        return s.line(np.stack([R * np.cos(t), R * np.sin(t)], 1), core, halo, col, a, ah, full, fade)

    def fill(s, p, col, a0, a1, h=0.0):
        """Polygon with alpha a0 in the middle and a1 at the rim."""
        p = np.asarray(p, float)
        v = np.vstack([s.at(p, h), s.at(p.mean(0)[None], h)])
        n = len(p)
        c = np.hstack([np.tile(rgb(col), (n + 1, 1)), np.r_[np.full(n, a1), a0][:, None]])
        return Geo(v, [(i, (i + 1) % n, n) for i in range(n)], c, 'fx', 180)

    def rects(s, rs, h=0.0):
        """[(x, y, width, height, colour, alpha)...]"""
        v, f, c = [], [], []
        for x, y, w, hh, col, a in rs:
            b = len(v)
            v += list(s.at(V((x - w / 2, y - hh / 2), (x + w / 2, y - hh / 2), (x + w / 2, y + hh / 2), (x - w / 2, y + hh / 2)), h))
            c += [np.r_[rgb(col), a]] * 4
            f.append((b, b + 1, b + 2, b + 3))
        return Geo(v, f, c, 'fx', 180)

    def text(s, x, y, size, chars, col=CYX, a=1.0, ang=0.0, w=.13):
        out, ca, sa = [], math.cos(ang), math.sin(ang)
        for i, ch in enumerate(chars):
            p = V([GN[int(k)] for k in GLYPHS[int(ch)]]).reshape(-1, 2) * size / 2 + (i * size * .85, 0)
            out.append(s.line(np.stack([x + p[:, 0] * ca - p[:, 1] * sa, y + p[:, 0] * sa + p[:, 1] * ca], 1), size * w * .5, size * w * 1.2, col, a))
        return out


def fxput(bone, head, axis, *parts, parent='root'):
    """Make an effect bone and hang the drawings on it. The bone points along `axis`: that is its own y for scaling."""
    head = np.asarray(head, float)
    m.bone(bone, head, head + .2 * unit(axis), parent)
    g = merge([Geo(q.v, q.f, q.col, 'fx', 180) for q in flat_list(parts)])
    m.add(g, bone)
    LINES[bone] = sum(len(f) - 2 for f in g.f)


def fxkeys(keys, bone, seq):
    """seq: {frame: scale or (scale, loc) or (scale, loc, turn)}, where scale is a number or a list of three."""
    for f, q in seq.items():
        sc, lo, tr = (*q, None)[:3] if isinstance(q, tuple) else (q, O3, None)
        keys.setdefault(f, {})[bone] = dict(rot=O3 if tr is None else deg(tr), loc=tuple(lo), scale=tuple(sc) if isinstance(sc, list) else sc)


nq = lambda n, a: Quaternion(Vector(n), math.radians(a))
Zq = lambda a: nq((0, 0, 1), a)
GROUND = Sheet((0, 0, .018), (1, 0, 0), (0, 1, 0))
pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
ngon = lambda n, r, a0=0: [pol(r, a0 + 360 / n * i) for i in range(n)]

# Always on: a sight on the ground in two counter-turning parts, two glyph panels, the hum of the blade.
g1 = [GROUND.ring(.98, .010, .030, CYX, 120 * i + 8, 120 * i + 104, .8, .4, 8) for i in range(3)]
g1 += [GROUND.line([pol(1.02, i * 15), pol(1.02 + (.11 if i % 4 == 0 else .05), i * 15)], .007, .016, CYX, .75, .35) for i in range(24)]
for i in range(3):
    g1 += GROUND.text(*pol(.86, 120 * i + 50), .10, '417', CYX, .85, math.radians(120 * i + 146))
fxput('fx_sig1', (0, 0, .018), (0, 0, 1), g1)
g2 = [GROUND.line(ngon(3, .74, 90), .008, .024, MGX, .75, .4, True), GROUND.ring(.60, .005, .014, MGX, 0, 360, .5, .3, 12)]
for i in range(3):
    a = 120 * i + 90
    g2 += [GROUND.fill([pol(.80, a), pol(.93, a - 6), pol(.93, a + 6)], '#ff2fa8', .8, .6), GROUND.ring(.67, .013, .028, MGX, a + 38, a + 82, .7, .4, 8)]
fxput('fx_sig2', (0, 0, .022), (0, 0, 1), g2)


def holo(c, w, h, col, seed, normal=(0, -.45, .9)):
    """A small screen of glyphs, a gauge and a graph, tipped up towards the camera."""
    n = unit(normal)
    S, r = Sheet(c, (1, 0, 0), np.cross(n, (1, 0, 0))), np.random.RandomState(seed)
    x, y, k = w / 2, h / 2, .045
    o = [(-x, -y), (x - k, -y), (x, -y + k), (x, y), (-x + k, y), (-x, y - k)]
    out = [S.fill(o, col[1], .18, .34), S.line(o, .0045, .012, col, .95, .5, True)]
    for j in range(2):
        out += S.text(-x + .034, y - .075 - .068 * j, .052, ''.join(str(r.randint(10)) for _ in range(3)), col, .95, 0, .15)
    out += [S.rects([(-x + .045 + .032 * i, -y + .028 + q / 2, .021, q, col[1], .9) for i, q in enumerate((.022, .036, .054, .044, .066))])]
    G_ = Sheet(S.at(V(x - .082, .0)), S.ex, S.ey)
    return out + [G_.ring(.056, .0055, .014, col, 20, 290, 1, .5, 24), G_.ring(.032, .004, .010, col, 0, 360, .8, .4, 40)]


H1C, H2C = V(.80, -.50, 1.42), V(-.62, -.95, 1.00)
fxput('fx_hol1', H1C, (1, 0, 0), holo(H1C, .40, .27, CYX, 3, (.1, -.35, .93)))
fxput('fx_hol2', H2C, (1, 0, 0), holo(H2C, .32, .24, MGX, 8, (-.2, -.35, .92)))
z_ = np.linspace(.43, SW_L + .02, 12)
xe = np.interp(z_, ED[:, 0], ED[:, 1]) + bow(z_)
a_, b_ = np.stack([xe - .014, 0 * z_, z_], 1), np.stack([xe + .055, 0 * z_, z_ + .004], 1)
hum = Geo(np.vstack([a_, b_]), [(i, i + 1, 13 + i, 12 + i) for i in range(11)], np.vstack([np.tile(np.r_[rgb('#ff5cbb'), .6], (12, 1)), np.tile(np.r_[rgb('#ff2fa8'), 0], (12, 1))]), 'fx', 180)
fxput('fx_hum', GRIP + (0, -.43, 0), (0, -1, 0), hum.aim(GRIP, *SWAX), parent='sword')
rs = np.random.RandomState(5)
gl = []
for i in range(9):                       # loose slices round the body, for the skipped frame
    S_ = Sheet((rs.uniform(-.25, .25), rs.uniform(-.45, .1), rs.uniform(.6, 1.75)), (1, 0, 0), (0, .55, .83))
    gl.append(S_.rects([(0, 0, rs.uniform(.18, .55), rs.uniform(.022, .045), ('#19d8f5', '#ff2fa8')[i % 2], .75)]))
fxput('fx_gl', (0, -.15, 1.1), (0, 0, 1), gl)


def ambient(keys, L, off=None):
    """Keys of the lights that are always on. off: (from, to) frames in which they are switched off."""
    fr = set(range(0, L + 1, 4)) | {L}
    if off:
        fr = {f for f in fr if not off[0] - 3 < f < off[1] + 4} | {off[0] - 3, off[0], off[1], off[1] + 4}
    for f in sorted(fr):
        t, w = f / L, 2 * math.pi * f / L
        k = HIDDEN if off and off[0] <= f <= off[1] else 1.0
        fxkeys(keys, 'fx_sig1', {f: (k, O3, Zq(120 * t))})
        fxkeys(keys, 'fx_sig2', {f: (k * (1 + .03 * math.sin(2 * w)), O3, Zq(-240 * t))})
        fxkeys(keys, 'fx_hol1', {f: (k, (.02 * math.sin(w), .015 * math.cos(w), .03 * math.sin(w)), Zq(4 * math.sin(w)))})
        fxkeys(keys, 'fx_hol2', {f: (k, (.02 * math.cos(w), .01 * math.sin(w), .025 * math.cos(w)), Zq(-5 * math.sin(w)))})
    for f in range(0, L + 1, 2):
        w = 2 * math.pi * f / L
        fxkeys(keys, 'fx_hum', {f: [1 + .28 * math.sin(9 * w) + .25 * math.sin(4 * w), 1, 1]})
    if L % 2:
        fxkeys(keys, 'fx_hum', {L: [1, 1, 1]})


FI = sorted(set(range(0, IDLE + 1, 4)) | {56, 57, 58, 59, 60, 61, 62, 63})
ik = keys_of(idle, FI)
ambient(ik, IDLE)
fxkeys(ik, 'fx_gl', {56: HIDDEN, 57: (1.0, (.05, 0, .05)), 58: (1.1, (-.07, 0, .06)), 59: (.8, (.03, 0, .04)), 60: HIDDEN, 61: (1.0, (-.04, 0, .05)), 62: HIDDEN})
m.clip('idle', IDLE, ik, loop=True)

# ================================================================ attack: blink, three cuts, held pose, late burst

ATT, HIT = 75, 30
A_KEYS = {
    9: dict(hips=(.03, .30, -.50, 30, 0, -34), waist=(14, 0, -10), chest=(12, 0, -10), head=(-22, 0, 6), hr=(-.66, .30, 1.30), sd=(-.62, .74, -.10), se=(-.72, -.62, -.10), hl=(.22, -.70, 1.40),
            curl=(20, 50, 6), dr=(-.55, .10, 2.10, -40, 0, 10), ear=(14,), wb=(.0,)),
    12: dict(hips=(.03, .33, -.52, 32, 0, -36), hl=(.24, -.70, 1.36), hr=(-.64, .34, 1.32), fl=(.27, -.47, 0, 0, 18), fr=(-.32, .42, 0, 10, -36), head=(-22, 0, 6), dr=(-.50, -.10, 2.15, -40, 0, 0)),
    16: dict(hips=(-.02, -1.30, -.36, 20, 0, -44), waist=(8, 0, -12), chest=(8, 0, -16), head=(-8, 0, 0), clav=(0, 6), hr=(-.62, .22, 1.18), pr=(-.6, .6, -.1), sd=(-.70, .70, -.22), se=(-.7, -.7, 0),
             fl=(.25, -1.95, 0, 0, 14), fr=(-.30, -.95, 0, 12, -38), hl=(.40, -.48, 1.45), curl=(30, 60, 4), wb=(.05,)),
    18.5: dict(hips=(0, -1.40, -.36, 18, 0, 0), chest=(8, 0, 4), hr=(-.26, -.68, 1.42), sd=(-.42, -.90, .06), se=(.80, -.40, .40)),
    20.5: dict(hips=(.02, -1.44, -.32, 14, 0, 30), waist=(4, 0, 8), chest=(4, 0, 16), head=(-6, 0, 0), hr=(.24, -.52, 1.70), pr=(-.9, .1, -.5), sd=(.82, -.36, .42), se=(.45, .85, .1), hl=(.62, .10, 1.42), clav=(4, 10)),
    22: dict(hips=(.03, -1.44, -.32, 12, 0, 36), chest=(4, 0, 20), hr=(.25, -.40, 1.74), sd=(.92, .14, .34), se=(-.2, .9, -.2)),
    24: dict(hips=(0, -1.48, -.37, 20, 0, 6), chest=(10, 0, 0), hr=(-.14, -.72, 1.50), pr=(-.7, .3, .5), sd=(.12, -1, .02), se=(-.95, -.15, -.25)),
    26: dict(hips=(-.04, -1.48, -.40, 20, 0, -34), waist=(8, 0, -12), chest=(8, 0, -16), head=(-10, 0, 4), hr=(-.66, -.10, 1.32), pr=(-.4, .8, .4), sd=(-.92, .30, -.12), se=(-.3, -.95, 0), hl=(.42, -.55, 1.50), clav=(0, 6),
             fr=(-.30, -.95, 0, 12, -38)),
    28: dict(hips=(-.03, -1.52, -.40, 20, 0, -40), hr=(-.60, .14, 1.42), sd=(-.62, .78, .04), se=(-.75, -.6, 0), fr=(-.28, -1.55, .14, -8, -24), hl=(.40, -.60, 1.46)),
    30: dict(hips=(0, -1.72, -.44, 26, 0, 6), waist=(10, 0, 4), chest=(12, 0, 6), head=(-20, 0, 0), hr=(-.14, -.76, 1.30), pr=(-.6, .3, .6), sd=(-.14, -.99, -.02), se=(1, -.2, 0), hl=(.60, .02, 1.40), fr=(-.24, -2.34, 0, -4, -8),
             fl=(.40, -1.30, .02, 16, 38), kr=(-.6, -1, .1)),
    32: dict(hips=(.03, -1.76, -.50, 26, 0, 42), waist=(10, 0, 14), chest=(12, 0, 16), hr=(.42, -.52, 1.16), pr=(-.6, -.2, .7), sd=(.93, .18, -.02), se=(.2, 1, .1), hl=(.66, .36, 1.50), curl=(4, 14, 18), pl=(.4, .5, -.8), fd=(.7, .9, .2),
             pn=(0, .2, -1), wb=(.10,), head=(-24, 0, -4), dr=(-.75, -1.05, 1.95, -50, 0, 20)),
    46: dict(hips=(.03, -1.76, -.56, 28, 0, 46), waist=(10, 0, 14), chest=(13, 0, 16), hr=(.44, -.50, 1.15), sd=(.90, .30, -.02), se=(.3, .95, .1), hl=(.67, .38, 1.52), head=(-25, 0, -6), pl=(.4, .5, -.8), fd=(.7, .9, .2), pn=(0, .2, -1),
             curl=(2, 10, 18), wb=(.10,), fr=(-.24, -2.34, 0, -4, -8), fl=(.40, -1.30, .02, 16, 38), kr=(-.6, -1, .1), pr=(-.6, -.2, .7), dr=(-.95, -1.00, 1.98, -50, 0, 20), ear=(-8,)),
    50: dict(hips=(.02, -1.66, -.40, 12, 0, 20), hr=(-.20, -.50, 1.35), sd=(.20, -.90, .30), se=(-.9, -.2, 0), hl=(.45, -.40, 1.50), pr=(-.6, .3, .4), fr=(-.24, -2.30, 0, 0, -8), fl=(.38, -1.32, .02, 14, 34), dr=(-1.10, -.88, 2.05, -50, 0, 16)),
    54: dict(hips=(.02, .20, -.48, 26, 0, -20), waist=(12, 0, -6), chest=(12, 0, -4), head=(-18, 0, 2), hr=(-.70, .05, 1.30), pr=(-.5, .75, .45), sd=(-.82, .48, -.30), se=(-.46, -.88, .06), hl=(.26, -.72, 1.42), fl=(.27, -.47, 0, 0, 18),
             fr=(-.32, .42, 0, 10, -36), kr=(-.85, -.65, .1), curl=(24, 50, 8), pl=(.75, .30, -.55), fd=(-.15, -1, .62), pn=(-.25, -.62, -1), wb=(.03,), ear=(6,), dr=(-1.15, -.30, 2.05, -50, 0, 14)),
    62: dict(hips=(.02, .13, -.36, 18, 0, -22), dr=(-.88, .16, 1.98, -50, 0, 12)),
}
BLINK = {12: 1, 13: HIDDEN, 14: HIDDEN, 15: HIDDEN, 16: 1, 50: 1, 51: HIDDEN, 52: HIDDEN, 53: HIDDEN, 54: 1}       # out of sight


def live(f, c):
    c['spin'] = np.array((-720.0 * f / ATT, 720.0 * f / ATT))
    if 32 < f < 47:                      # the pose is held, not frozen
        c['hr'] = c['hr'] + (.004 * math.sin(f * 2.1), 0, .004 * math.cos(f * 1.7))
    return c


afn = controls(A_KEYS, ATT, live)
att = bake(afn, ATT, jumps=((12, 16), (50, 54)), gust=lambda t: V(0, 14 * math.exp(-((t - 16) / 3.0) ** 2) - 4 * math.exp(-((t - 53) / 2.5) ** 2), 2 * math.exp(-((t - 31) / 4.0) ** 2)))
for f, q in BLINK.items():
    att[f].s['hips'] = q
FA_ = sorted(set(range(0, 9, 2)) | set(range(9, 36)) | set(range(36, 48, 2)) | set(range(48, 58)) | set(range(58, ATT, 3)) | {ATT})
ak = keys_of(att, FA_)
ambient(ak, ATT, off=(12, 58))

tipw = lambda B, z, x=0.0: B.at('sword', GRIP + (-x, -z, 0))


def sweep(f0, f1, n=26, r0=.62):
    """Slash swept from the blade itself -> magenta crescent, cyan echo, path of the tip."""
    ts = np.linspace(f0, f1, n)
    bs = [solve(afn(t), REF) for t in ts]
    base, tip = np.array([tipw(b, .30) for b in bs]), np.array([tipw(b, SW_L, .02) for b in bs])
    for _ in range(26):                  # an even, flowing curve
        for q in (base, tip):
            q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
    u, d = np.linspace(0, 1, n), tip - base
    body_ = np.sin(np.pi * np.clip(u * .88 + .06, 0, 1)) ** .6

    def ribbon(rows, k0, shift=0.0, a=1.0):
        v, c = [], []
        for i in range(n):
            s0 = 1 - (1 - k0) * body_[i]
            for t, al, col in rows:
                v.append(base[i] + d[i] * (s0 + (1 - s0) * min(t, 1) + max(t - 1, 0) + shift))
                c.append(np.r_[rgb(col), al * a * min(1, .22 + 1.3 * u[i])])
        k = len(rows)
        return Geo(v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], np.array(c), 'fx', 180)
    main = [ribbon(((0, 0, '#c0107a'), (.35, .25, '#ff2fa8'), (.70, .55, '#ff2fa8'), (.90, .92, '#ff8fd0'), (.965, 1.0, '#fff2fa'), (1.0, .95, '#ffffff'), (1.045, 0, '#ff2fa8')), r0)]
    for t in (.40, .66):                 # two clean lines inside the crescent
        p = base + d * (1 - (1 - r0) * body_ * (1 - t))[:, None]
        N_ = np.cross(np.gradient(p, axis=0), d)
        main.append(soft(p[2:-1], N_[2:-1] / (np.linalg.norm(N_[2:-1], axis=1, keepdims=True) + 1e-9), .006, .014, WHX, .85, .4, fade=np.linspace(0, 1, n - 3)))
    echo = [ribbon(((0, 0, '#0b8fb8'), (.5, .4, '#19d8f5'), (.86, .95, '#8ff4ff'), (1.0, 1.0, '#eaffff'), (1.05, 0, '#19d8f5')), .90, .085, .95),
            ribbon(((0, 0, '#19d8f5'), (.5, .85, '#19d8f5'), (1, 0, '#19d8f5')), .975, -.19, .9)]
    for i in range(12):                  # square sparks thrown off the tip, growing towards the front of the stroke
        j = int(np.interp(i, [0, 11], [n * .35, n - 2]))
        k = .022 + .0030 * i
        p = tip[j] + d[j] * (.10 + .05 * (i % 3))
        echo.append(Sheet(p, unit(tip[j] - tip[j - 1]), unit(d[j])).rects([(0, 0, k * 1.8, k, ('#19d8f5', '#ff5cbb')[i % 2], .95)]))
    return main, echo, tip


CUTS = [(17.0, 20.6, 18, 20), (22.4, 26.0, 23, 25), (28.3, 32.0, 29, 31)]
for i, (f0, f1, on, full) in enumerate(CUTS):
    main, echo, tip = sweep(f0, f1, 60 if i == 2 else 46, (.55, .55, .42)[i])
    c, ax = tip[len(tip) // 2], unit(tip[-1] - tip[0])
    out = unit(c - (tip[0] + tip[-1]) / 2)
    end = full + (9 if i == 2 else 5)
    for b, part, k in ((f'fx_c{i + 1}a', main, 0), (f'fx_c{i + 1}b', echo, 1)):
        fxput(b, c, ax, part)
        o = tuple(out * .06 * (k + 1))
        fxkeys(ak, b, {on - 1 + k: HIDDEN, on + k: (.93, tuple(-out * .10)), full + k: (1.0, O3), end - 3: (1.03, o), end - 1 + k: ([.10, 1.12, .10], o), end + 1 + k: ([.01, 1.25, .01], o), end + 2 + k: HIDDEN})

# The mark the three cuts leave, and its late burst.
MC = V(.02, -3.10, 1.12)
MS = Sheet(MC, (1, 0, 0), (0, .80, .60))
lines1, lines2 = [], []
for a, L_, col in ((38, 1.05, MGX), (142, 1.05, MGX), (90, .92, WHX)):
    d = V(*pol(1, a))
    t = np.linspace(-1, 1, 13)[:, None]
    lines1.append(MS.line(t * d * L_, .016, .060, col, 1, .7, fade=(1 - np.abs(t[:, 0]) ** 3)))
    lines2.append(MS.line(t * d * L_ * .85 + V(-d[1], d[0]) * .055, .008, .022, CYX, .95, .6, fade=(1 - np.abs(t[:, 0]) ** 3)))
lines2 += [MS.ring(.34, .009, .026, CYX, 20 + 90 * i, 85 + 90 * i, .95, .5, 10) for i in range(4)] + [MS.ring(.44, .005, .015, MGX, 0, 360, .7, .4, 12)]
lines2 += [MS.line([pol(.40, 45 + 90 * i), pol(.54, 45 + 90 * i)], .010, .024, CYX, 1, .5) for i in range(4)]
fxput('fx_x1', MC, MS.n, lines1)
fxput('fx_x2', MC, MS.n, lines2)
fxkeys(ak, 'fx_x1', {29: HIDDEN, 30: .35, 32: 1.0, 38: .96, 39: 1.12, 41: 1.5, 42: HIDDEN})
fxkeys(ak, 'fx_x2', {30: HIDDEN, 32: (1.35, O3, nq(MS.n, -50)), 35: (1.0, O3, nq(MS.n, 0)), 39: (.80, O3, nq(MS.n, 25)), 40: (.7, O3, nq(MS.n, 30)), 41: HIDDEN})


def shards(c, n, R, k0, seed, cols):
    """An even fan of long square-cut splinters round a point, each with a bright core and a tail."""
    q, out = np.random.RandomState(seed), []
    for i in range(n):
        a = 2 * np.pi * (i + (seed % 3) / 3) / n
        d = unit((math.cos(a), math.sin(a), .55 * math.sin(3 * a + seed)))
        r = R * (1 + .22 * (i % 3 - 1))
        up = unit((0, 0, 1) - d * d[2])
        S_, k = Sheet(V(*c) + d * r, d, np.cross(up, d)), k0 * (1.15 - .25 * (i % 3))
        dia = [(-k * 1.5, 0), (0, -k * .55), (k * 1.7, 0), (0, k * .55)]
        out += [S_.fill(dia, cols[i % len(cols)], 1.0, .95), S_.fill([(x * .5, y * .5) for x, y in dia], '#ffffff', 1.0, .9, .002)]
        out.append(soft(np.stack([V(*c) + d * (r * .45), V(*c) + d * (r - k * 1.2)]), up, k * .10, k * .30, CYX if i % 2 else MGX, .9, .5, fade=(0, 1)))
    return out


for i, (n_, R, k) in enumerate(((14, .55, .090), (18, .95, .075), (22, 1.38, .058))):
    fxput(f'fx_p{i + 1}', MC, (0, 0, 1), shards(MC, n_, R, k, 21 + i, (('#ff2fa8', '#19d8f5'), ('#19d8f5', '#ff8fd0'), ('#ff2fa8', '#8ff4ff'))[i]))
    b = 39 + i // 2
    fxkeys(ak, f'fx_p{i + 1}', {b - 1: HIDDEN, b: (.22, O3, Zq(-10)), b + 3: (.86, (0, 0, .03), Zq(4 + 6 * i)), b + 7: (1.04, (0, 0, -.02), Zq(9 + 8 * i)), b + 11: ([.80, .60, .80], (0, 0, -.25), Zq(12 + 10 * i)), b + 14: ([.4, .1, .4], (0, 0, -.60), Zq(14 + 11 * i)), b + 15: HIDDEN})
MG_ = Sheet((MC[0], MC[1], .02), (1, 0, 0), (0, 1, 0))
imp = [MG_.ring(.75, .020, .085, WHX, 0, 360, 1, .6, 8), MG_.ring(.58, .008, .026, CYX, 0, 360, .9, .5, 9), MG_.line(ngon(6, .95, 30), .012, .034, MGX, .9, .5, True)]
imp += [MG_.line([pol(.82, a), pol(1.02 + .14 * (i % 2), a)], .011, .028, CYX if i % 2 else MGX, 1, .5) for i, a in enumerate(range(0, 360, 30))]
fxput('fx_imp', (MC[0], MC[1], .02), (0, 0, 1), imp)
fxkeys(ak, 'fx_imp', {38: HIDDEN, 39: .15, 43: (1.0, O3, Zq(20)), 47: (1.22, O3, Zq(26)), 49: ([1.30, .1, 1.30], (0, 0, -.012), Zq(28)), 50: HIDDEN})

# ---------------------------------------------------------------- after-images cut from the posed body

def posed(B):
    """The solid parts of the body in a pose, slightly swollen, as one mesh: a clean silhouette."""
    out = []
    for g in m.parts:
        if g.fx or len(g.v) < 40 or g.w[1][0].startswith(('fg', 'dr', 'dg', 'sp')):
            continue
        e = {}
        for f in g.f:
            for i, j in zip(f, f[1:] + f[:1]):
                e[min(i, j), max(i, j)] = e.get((min(i, j), max(i, j)), 0) + 1
        if g.w[1] == CLB and g.mat == 'cloth':
            g = Geo(g.v, g.f).solidify(.05).skin(CLB, 5)
        elif min(e.values()) < 2:        # open underneath: plates and lines
            continue
        v, o = g.v + g.normals() * .042, np.zeros_like(g.v)
        for b, w in m._weights(g).items():
            o += w[:, None] * (v @ np.array(B.R[b].to_matrix()).T + np.array(B.T[b]))
        out.append(Geo(o, g.f))
    return merge(out)


def slices(g, seed, cols):
    """Cut a figure into bands across the dash, with even gaps, pushed sideways by turns; returns two sets."""
    n = g.normals()
    g = Geo(g.v, list({frozenset(f): f for f in g.f if len(set(f)) == len(f)}.values()))
    sets, y, k = ([], []), g.v[:, 1].min(), 0
    tree = KDTree(len(g.v))
    for i, p in enumerate(g.v):
        tree.insert(p, i)
    tree.balance()
    while y < g.v[:, 1].max():
        h = (.23, .17, .20, .15)[(k + seed) % 4]
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in g.v]
        for f in g.f:
            bm.faces.new([vs[i] for i in f])
        for yc, no in ((y, (0, -1, 0)), (y + h * .86, (0, 1, 0))):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, yc, 0), plane_no=no, clear_outer=True)
        bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS')
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)      # closed ends: no gaps from the front
        bm.verts.index_update()
        v = np.array([tuple(p.co) for p in bm.verts]).reshape(-1, 3)
        f = [[p.index for p in t.verts] for t in bm.faces]
        bm.free()
        if len(f):
            up = np.array([n[tree.find(p)[1], 2] for p in v])          # brighter where the form turns away
            v[:, 0] += (.045, -.055, .02, -.035, .08, -.02)[k % 6]
            sets[k % 2].append(Geo(v, f, np.hstack([np.tile(rgb(cols[k % 2]), (len(v), 1)), np.clip(.58 - .30 * np.abs(up), .28, .58)[:, None]]), 'fx', 180))
        y += h
        k += 1
    return sets


for nm, f, seed, t0, t1, cols in (('A', 12, 4, 12, 24, ('#ff2fa8', '#19d8f5')), ('B', 16, 9, 14, 27, ('#19d8f5', '#c84dff'))):
    g = forge.fuse([posed(att[f])], voxel=.028, smooth=22, tris=1150)
    if nm == 'B':
        g.v[:, 1] += .72                 # half way along the dash
    c = V(0, .33 if nm == 'A' else -.6, 1.0)
    for i, part in enumerate(slices(g, seed, cols)):
        b, q = f'fx_g{nm}{i + 1}', np.random.RandomState(seed * 7 + i)
        fxput(b, c, (0, 0, 1), part)
        seq = {t0 - 1: HIDDEN, t1 + 1: ([1.6, .05, .03], O3), t1 + 2: HIDDEN}
        for t in range(t0, t1 + 1):
            late = max(0, (t - (t0 + t1) / 2) / (t1 - t0) * 2)
            seq[t] = ([1 + .12 * late * q.uniform(.4, 1), 1, 1 - .25 * late], (q.normal(0, .020 + .07 * late) + (.05 if i else -.05) * late, .05 * late, 0))
        fxkeys(ak, b, seq)
q, ln = np.random.RandomState(3), []     # speed lines along the dash
for i in range(18):
    x, z = -.42 + .84 * ((i * 7) % 18) / 17, .15 + 1.6 * i / 17
    y = .5 - .5 * ((i * 5) % 7) / 6
    for L_ in ((.70, .30), (.45, .55))[i % 2]:
        ln.append(soft(V((x, y, z), (x, y - L_ * .5, z), (x, y - L_, z)), unit((.3, 0, 1)), .007, .022, (MGX, CYX, WHX)[i % 3], .95, .5, fade=(0, .8, 1)))
        y -= L_ + .09
fxput('fx_ln', (0, .55, .9), (0, -1, 0), ln)
fxkeys(ak, 'fx_ln', {11: HIDDEN, 12: [1, .15, 1], 15: 1, 18: ([.9, .95, .9], (0, -.25, 0)), 21: ([.5, .3, .5], (0, -1.35, 0)), 22: HIDDEN, 49: HIDDEN, 50: ([1, .2, 1], (0, -1.6, 0)), 52: ([1, .9, 1], (0, -.2, 0)), 55: ([.5, .2, .5], (0, .1, 0)), 56: HIDDEN})
fxkeys(ak, 'fx_gl', {12: HIDDEN, 13: (.9, (.04, .1, 0)), 14: ([.6, 1.1, .6], (-.05, -.6, 0)), 15: (.9, (.03, -1.1, 0)), 16: HIDDEN, 50: HIDDEN, 51: (.9, (.05, -1.4, 0)), 52: ([.6, 1.1, .6], (-.05, -.6, 0)), 53: (.9, (.02, .1, 0)), 54: HIDDEN})
m.clip('attack', ATT, ak, hit=HIT)

# ================================================================ defend: reverse guard behind a projected hexagon

DEF, BLOW = 60, 27
GP = dict(hips=(.02, .10, -.40, 12, 0, -8), waist=(6, 0, -2), chest=(6, 0, 4), head=(-14, 0, 0), clav=(2, 8), hr=(-.44, -.50, 1.36), pr=(-.7, .25, .35), sd=(-.95, .24, -.08), se=(-.22, -.92, .30), flip=(180,),
          hl=(.36, -.56, 1.40), pl=(.8, .2, -.3), fd=(-.30, -.55, .90), pn=(-.1, -1, -.35), curl=(12, 26, 12), dr=(-.90, -.08, 2.02, -30, 0, 34), wb=(.06,), ear=(10,), fl=(.30, -.47, 0, 0, 18), fr=(-.34, .42, 0, 10, -36))
mod = lambda d, **kw: {**d, **{k: tuple(np.add(d[k], v)) for k, v in kw.items()}}
D_KEYS = {
    3: dict(hips=(.02, .14, -.41, 22, 0, -24), hr=(-.70, .02, 1.40), flip=(0,), hl=(.26, -.70, 1.46), dr=(-.68, .16, 2.02, -50, 0, 10)),
    7: dict(hr=(-.60, -.34, 1.50), sd=(-.90, -.10, .42), flip=(80,), se=(-.30, -.90, .20)),
    11: mod(GP, hips=(0, -.02, .03, 0, 0, 0)), 13: GP, BLOW - 1: mod(GP, hips=(0, -.02, .01, 0, 0, 0)),
    BLOW + 2: mod(GP, hips=(.02, .12, -.05, -7, 0, -6), chest=(-6, 0, -5), head=(8, 0, -6), hr=(.0, .08, .03), hl=(.0, .09, .03), dr=(0, .10, .06, 14, 0, 0), ear=(-22,)),
    BLOW + 5: mod(GP, hips=(.01, .06, -.05, 3, 0, 2), chest=(3, 0, 2), head=(-4, 0, 3), hr=(.0, .02, -.02), hl=(.0, .02, -.02), ear=(4,)),
    BLOW + 9: mod(GP, hips=(0, .02, -.01, 0, 0, 0)), 43: GP,
    47: dict(hips=(.02, .15, -.44, 22, 0, -20), hr=(-.62, -.24, 1.46), sd=(-.90, -.06, .38), flip=(80,), se=(-.30, -.90, .20), hl=(.28, -.70, 1.44), dr=(-.62, .02, 2.12, -40, 0, 12), wb=(.0,), ear=(0,)),
    51: dict(hips=(.02, .13, -.36, 18, 0, -22), hr=(-.74, .02, 1.36), sd=(-.86, .46, -.30), flip=(0,), chest=(10, 2, -4), waist=(10, 0, -6)),
}


def ward(f, c):
    c['spin'] = np.array((-720.0 * f / DEF, 720.0 * f / DEF))
    if BLOW <= f < BLOW + 10:            # the shock rings out
        a = math.exp(-(f - BLOW) / 3.5) * math.sin((f - BLOW) * 2.4)
        c['hr'] = c['hr'] + (.0, .016 * a, .020 * a)
        c['hl'] = c['hl'] + (.0, .016 * a, -.020 * a)
    return c


dfn = controls(D_KEYS, DEF, ward)
dfd = bake(dfn, DEF, gust=lambda t: V(0, 14 * math.exp(-((t - BLOW - 1) / 2.5) ** 2), 2 * math.exp(-((t - BLOW - 1) / 3.0) ** 2)))
dk = keys_of(dfd, sorted(set(range(0, 16)) | set(range(16, BLOW - 1, 3)) | set(range(BLOW - 1, BLOW + 12)) | set(range(BLOW + 12, 43, 3)) | set(range(43, 54)) | set(range(54, DEF, 3)) | {DEF}))
ambient(dk, DEF, off=(6, 52))

SC, SN = V(.10, -1.10, 1.36), unit((.05, -.66, .75))      # tipped back, so that both cameras look onto it
SH = Sheet(SC, (1, 0, 0), np.cross(SN, (1, 0, 0)))
sq = lambda a: nq(SH.n, a)
HEXR = 1.06
# Frame: a double hexagon with weighted corners over a faint pane.
fr_ = [SH.fill(ngon(6, HEXR, 0), '#19d8f5', .02, .20), SH.line(ngon(6, HEXR, 0), .016, .050, CYX, 1, .6, True), SH.line(ngon(6, HEXR - .075, 0), .006, .018, CYX, .8, .4, True)]
for i in range(6):
    a = 60 * i
    k = V(*pol(1, a))
    e = V(-k[1], k[0])
    fr_ += [SH.line([k * (HEXR + .06) + (-k * .5 + e * .87) * .20, k * (HEXR + .06), k * (HEXR + .06) + (-k * .5 - e * .87) * .20], .016, .040, MGX, 1, .6), SH.fill([k * (HEXR + .10) + e * .035, k * (HEXR + .19), k * (HEXR + .10) - e * .035], '#ff2fa8', 1, .8)]
fxput('fx_s1', SC, SN, fr_)
# Tiles: a honeycomb in two sets that lock in one after the other.
cells = []
for i in range(-4, 5):
    for j in range(-4, 5):
        c = V(1.5 * i, math.sqrt(3) * (j + i / 2)) * .148
        if max(abs(c[1]), abs(c[0] * math.sqrt(3) / 2 + c[1] / 2), abs(c[0] * math.sqrt(3) / 2 - c[1] / 2)) < .75:
            cells.append(c)
near = [c for c in cells if np.linalg.norm(c) < .46]
for b, q in (('fx_s2', near), ('fx_s3', [c for c in cells if np.linalg.norm(c) >= .46])):
    fxput(b, SC, SN, [SH.fill([c + V(*p) for p in ngon(6, .134, 0)], '#19d8f5' if b == 'fx_s3' else '#6fe9ff', .02, .34 if b == 'fx_s3' else .44, .010) for c in q])
# Two rings that turn against each other: one with ticks and glyphs, one with arrow heads.
r1 = [SH.ring(.80, .010, .030, CYX, 90 * i + 6, 90 * i + 84, 1, .5, 7, None) for i in range(4)]
r1 += [SH.line([pol(.83, a), pol(.90 if i % 3 else .95, a)], .008, .018, CYX, .9, .4) for i, a in enumerate(range(0, 360, 15))]
r2 = [SH.ring(.50, .013, .038, MGX, 120 * i + 14, 120 * i + 106, 1, .6, 8) for i in range(3)] + [SH.ring(.22, .008, .024, MGX, 0, 360, .9, .5, 15)]
for i in range(3):
    a = 120 * i
    r2 += [SH.fill([pol(.42, a - 7), pol(.62, a), pol(.42, a + 7)], '#ff2fa8', 1, .8, .02), *Sheet(SH.at(V(*pol(.36, a + 60)), .02), SH.ex, SH.ey).text(-.10, -.05, .10, ('41', '73', '26')[i], MGX, 1, 0, .16)]
fxput('fx_r1', SC + SN * .05, SN, each(r1, lambda g: g.move(*(SN * .05))))
fxput('fx_r2', SC + SN * .09, SN, each(r2, lambda g: g.move(*(SN * .09))))
# Two scan lines on one bone.
fxput('fx_scan', SC + SN * .03, SH.ex, [SH.line([(-.86, y), (0, y), (.86, y)], .010, .070, WHX if y else CYX, .95, .5, fade=(.0, 1, .0), h=.03) for y in (0, -.12)])
# The drone's light: thin rays to the corners of the frame.
DP = hover(GP['dr']) + (0, -.06, -.02)
ray = []
for i in range(6):
    p, p2 = SH.at(V(*pol(HEXR, 60 * i))), SH.at(V(*pol(HEXR, 60 * i + 60)))
    ray.append(Geo([DP, p, p2], [(0, 1, 2)], np.array([[*rgb('#8ff4ff'), .30], [*rgb('#19d8f5'), .03], [*rgb('#19d8f5'), .03]]), 'fx', 180))
    ray.append(soft(np.stack([DP, (DP + p) / 2, p]), unit(np.cross(np.cross(p - DP, (.5, -.3, .8)), p - DP)), .004, .012, CYX, .8, .4, fade=(1, .6, .3)))
fxput('fx_beam', DP, SC - DP, ray)
# The blow: ripples and broken tiles spreading from the middle of the pane.
rp = [SH.ring(.46, .022, .090, WHX, 0, 360, 1, .7, 9, None), SH.ring(.62, .010, .030, MGX, 0, 360, .9, .5, 9)] + [SH.line([pol(.50, a), pol(.80 + .12 * (i % 2), a)], .012, .030, WHX if i % 2 else MGX, 1, .5) for i, a in enumerate(range(10, 370, 30))]
fxput('fx_hit', SC + SN * .12, SN, each(rp, lambda g: g.move(*(SN * .12))))
px = []
for i in range(30):
    a, r = 137.5 * i, .16 + .115 * math.sqrt(i) * 1.15
    k = .115 * (1.15 - .7 * i / 30)
    S_ = Sheet(SH.at(V(*pol(r, a)), .14 + .10 * (i % 3)), SH.ex, SH.ey)
    px.append(S_.rects([(0, 0, k, k, ('#ff2fa8', '#19d8f5', '#ffffff')[i % 3], .95)]))
fxput('fx_px', SC + SN * .14, SN, px)

on = lambda f, d=0: f + d
for b, d, turn in (('fx_s1', 0, 0), ('fx_s2', 2, 0), ('fx_s3', 4, 0), ('fx_r1', 3, 130), ('fx_r2', 4, -220)):
    s_ = {8 + d: (HIDDEN, O3, sq(0)), 9 + d: (.25, O3, sq(turn * .02)), 12 + d: (1.07, O3, sq(turn * .10)), 14 + d: (1.0, O3, sq(turn * .15))}
    for f, k, push in ((20, 1.0, 0), (BLOW - 1, 1.0, 0), (BLOW, .93, .10), (BLOW + 2, 1.06, -.05), (BLOW + 5, 1.0, 0), (36, 1.0, 0)):
        s_[f] = (k, tuple(-SN * push), sq(turn * f / 45))
    e = 43 - d // 2
    s_.update({e: (1.0, O3, sq(turn * e / 45)), e + 2: (1.10, O3, sq(turn * 1.1)), e + 4: ([1.25, 1, .02], O3, sq(0) if not turn else sq(turn * 1.2)), e + 5: HIDDEN})
    fxkeys(dk, b, s_)
sw = lambda f: .62 * math.cos((f - 14) / 28 * 2 * math.pi)
fxkeys(dk, 'fx_scan', {13: HIDDEN, **{f: ([1, 1.12 - .35 * abs(sw(f)) / .62, 1], tuple(SH.ey * sw(f))) for f in range(14, 43, 2)}, 43: HIDDEN})
fxkeys(dk, 'fx_beam', {8: HIDDEN, 9: [1, .1, 1], 12: 1, **{f: [1 + .02 * math.sin(f * 2.3), 1, 1 + .02 * math.sin(f * 2.3)] for f in range(14, 42, 3)}, 42: 1, 45: [.05, 1, .05], 46: HIDDEN})
fxkeys(dk, 'fx_hit', {BLOW - 1: HIDDEN, BLOW: .25, BLOW + 3: 1.0, BLOW + 6: (1.45, O3, sq(10)), BLOW + 8: ([1.75, 1, 1.75], O3, sq(12)), BLOW + 9: HIDDEN})
fxkeys(dk, 'fx_px', {BLOW - 1: HIDDEN, BLOW: (.45, O3), BLOW + 1: (.8, tuple(SH.ex * .05)), BLOW + 2: (.9, tuple(SH.ex * -.05)), BLOW + 4: (1.15, tuple(SN * .12)), BLOW + 7: (1.4, tuple(SN * .22)), BLOW + 9: ([1.6, 1, .04], tuple(SN * .25)), BLOW + 10: HIDDEN})
m.clip('defend', DEF, dk, guard=(14, 43))

# ================================================================ summon: it kneels out of the static, draws one arc of light and stands

SUM = 57
_knee = dict(hips=(.02, .16, -.60, 26, 0, -14), waist=(14, 0, -2), chest=(15, 0, -2), head=(24, 0, -4), hr=(-.44, -.34, 1.50), pr=(-.8, .4, .2), sd=(-.20, -.82, -.52), se=(-.10, -.50, .86),
             hl=(.36, -.42, 1.30), pl=(.8, .1, -.3), fd=(-.2, -1, -.2), pn=(-.2, -.3, -1), curl=(24, 46, 6), fr=(-.30, .50, 0, 40, -20), kr=(-.4, -1, .1), dr=(-1.05, -.16, 1.62, -30, 0, 16), ear=(16,), spin=(-720, 720))
S_KEYS = {
    0: _knee, 11: {**_knee, 'head': (16, 0, -4), 'spin': (-560, 560)},
    20: dict(hips=(.02, .08, -.44, 14, 0, -30), waist=(6, 0, -8), chest=(6, 0, -12), head=(-4, 0, 0), hr=(-.70, .10, 1.42), pr=(-.6, .6, .2), sd=(-.80, .52, .14), se=(-.50, -.80, .10), hl=(.34, -.66, 1.40), ear=(4,)),
    25: dict(hips=(.02, .04, -.40, 12, 0, -6), chest=(6, 0, 0), hr=(-.30, -.66, 1.52), sd=(-.42, -.88, .16), se=(.80, -.40, .20)),
    30: dict(hips=(.02, .04, -.36, 8, 0, 18), waist=(4, 0, 6), chest=(2, 0, 12), head=(-12, 0, 2), hr=(.18, -.56, 1.66), pr=(-.8, .1, -.4), sd=(.84, -.40, .34), se=(.40, .85, .10), hl=(.58, -.10, 1.42), curl=(6, 16, 16)),
    36: dict(hips=(.02, .06, -.33, 8, 0, 16), chest=(0, 0, 10), head=(-14, 0, 2), hr=(.16, -.54, 1.68), sd=(.86, -.34, .38), se=(.40, .85, .10), hl=(.58, -.08, 1.44)),
    42: dict(hips=(.02, .10, -.36, 14, 0, -8), hr=(-.34, -.50, 1.56), sd=(-.30, -.60, .74), se=(-.70, -.60, -.30), pr=(-.6, .5, .2), hl=(.34, -.64, 1.52), curl=(12, 40, 10)),
    47: dict(hr=(-.66, -.16, 1.42), sd=(-.86, .08, .30), se=(-.36, -.92, .05), fr=(-.32, .42, 0, 10, -36), kr=(-.85, -.65, .1)),
}
_first = breathe(0, {k: V(*v) for k, v in STANCE.items()})


def arrive(f, c):
    w = float(smoothstep(f, SUM - 15, SUM))            # the last pose is the first of idle
    return {k: v + (_first[k] - V(*STANCE[k])) * w for k, v in c.items()}


sfn = controls(S_KEYS, SUM, arrive)
smn = bake(sfn, SUM, gust=lambda t: V(0, 10 * math.exp(-((t - 28) / 4.0) ** 2), 4 * math.exp(-((t - 14) / 5.0) ** 2)))
sk = keys_of(smn, range(0, SUM + 1))
sk[SUM] = {b: dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=idle[0].s.get(b, 1)) for b in sk[SUM]}
afn_, afn = afn, sfn
main, _, tip = sweep(20.5, 29.5, 22, .50)
afn = afn_
c = tip[len(tip) // 2]
fxput('fx_sm', c, unit(tip[-1] - tip[0]), main[0])
out = unit(c - (tip[0] + tip[-1]) / 2)
fxkeys(sk, 'fx_sm', {23: HIDDEN, 24: (.93, tuple(-out * .10)), 27: (1.0, O3), 33: (1.03, tuple(out * .06)), 36: ([.10, 1.12, .10], tuple(out * .06)), 37: HIDDEN})
here = (-MC[0], -MC[1] - .10, 0)
fxkeys(sk, 'fx_imp', {1: HIDDEN, 2: (.15, here), 8: (1.15, here, Zq(20)), 13: (1.45, here, Zq(26)), 16: ([1.55, .1, 1.55], tuple(np.add(here, (0, 0, -.012))), Zq(28)), 17: HIDDEN})
fxkeys(sk, 'fx_gl', {1: HIDDEN, 2: (1.0, (.05, 0, -.20)), 4: (1.1, (-.07, 0, -.10)), 6: (.8, (.03, 0, -.25)), 8: (1.0, (-.04, 0, -.05)), 10: HIDDEN})
for b, a, turn in (('fx_sig1', 24, -90), ('fx_sig2', 27, 150)):          # the sight on the ground opens and turns into place
    fxkeys(sk, b, {0: HIDDEN, a: HIDDEN, a + 1: (.05, O3, Zq(turn)), a + 9: (1.06, O3, Zq(turn * .3)), a + 14: (1.0, O3, Zq(turn * .1)), SUM: (1.0, O3, Zq(0))})
_w = 0.0                                               # as ambient() starts
for b, a, loc in (('fx_hol1', 36, (0, .015, 0)), ('fx_hol2', 39, (.02, 0, .025))):
    fxkeys(sk, b, {0: HIDDEN, a: HIDDEN, a + 1: ([.05, 1, 1], loc), a + 5: (1.06, loc), a + 8: (1.0, loc), SUM: (1.0, loc, Zq(0))})
for f in range(0, SUM + 1, 2):
    fxkeys(sk, 'fx_hum', {f: [1 + .28 * math.sin(f * 1.1) * (f < SUM - 6), 1, 1]})
fxkeys(sk, 'fx_hum', {SUM: [1, 1, 1]})
m.clip('summon', SUM, sk)

# He is built 2 m tall; everything that has a length grows together, light and paths too.
GROW = 1.25
for b, (h, t, p) in list(m.bones.items()):
    m.bones[b] = (np.asarray(h) * GROW, np.asarray(t) * GROW, p)
for g in m.parts:
    g.v = g.v * GROW
_seen = set()
for poses in [m._stance] + [k for c in m.clips.values() for k in c['keys'].values()]:
    for q in poses.values():
        if isinstance(q, dict) and 'loc' in q and id(q) not in _seen:
            _seen.add(id(q))
            q['loc'] = tuple(float(x) * GROW for x in q['loc'])

if WIP:
    print(sorted(LINES.items(), key=lambda q: -q[1])[:44], 'fx', sum(q for k, q in LINES.items() if isinstance(k, str)))
    m.finish(soft=1, ao=0 if '--ao' not in sys.argv else .5)
    sys.exit()
CARD = dict(clip='attack', frame=25, yaw=-24, pitch=13, zoom=1.56, shift=(.078, .060))
m.finish(soft=1, ao=.4, ao_tint='#0c0d10', card=CARD)

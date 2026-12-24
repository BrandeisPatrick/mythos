"""Nullblade, Ghost Protocol: a cyber-assassin in carbon armour with a one-edged light sword.

Three things are added to the kit here:
  Face     a surface that armour panels, light lines and bolts are laid on (a rod, a flat, or a ray cast onto a body)
  Rig      poses written as controls (hips, hands, blade direction, feet, drone) and solved to bone rotations;
           pistons and springs are aimed at their mounts, cloak and hair are simulated
  effects  the slashes are swept from the solved blade, the after-images are cut from the posed body
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *
import bmesh

m = Monster('nullblade', 'Nullblade, Ghost Protocol', deck='Tech', attribute='DARK', type='Cyborg', level=6,
            atk=2500, defense=1700, accent='#ff2fa8', range='melee',
            lore='The city deleted its name, its face and the order that sent it. The blade still remembers all three, '
                 'and by the time an alarm sounds it is already standing behind you.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
rnd = np.random.RandomState(11)
CARB, CARB2 = ('#161b32', '#39457a'), ('#10142a', '#29325a')
SUIT = ('#07303f', '#157a8a')
GUN = ('#20263f', '#5f6da0')
CHROME = ('#6d7ba6', '#eef4ff')
RUB = ('#0d101c', '#262c40')
EDGE, CUT = '#93a4d2', '#0a0c16'
MG, CY = 'glow:#ff2fa8', 'glow:#19e6ff'
HOT, ICE = ('#ff1f9c', '#ffc4ea'), ('#0fc4e6', '#d6fbff')


# ================================================================ hard-surface kit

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


COUNT, LINES = {}, {}


def put(bone, *parts, mirror=False, bones=None, power=4):
    """Attach nested lists of parts; those that share a material are joined first."""
    gs, seen = flat_list(parts), {}
    key = bone or bones[0]
    ln = sys._getframe(1).f_lineno
    LINES[ln] = LINES.get(ln, 0) + sum(len(f) - 2 for g in gs for f in g.f) * (2 if mirror else 1)
    COUNT[key] = COUNT.get(key, 0) + sum(len(f) - 2 for g in gs for f in g.f) * (2 if mirror else 1)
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
        s.fn, s.ku, s.kv, s.ref, s.h, s.sg = fn, ku, kv, ref, h, 1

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
    s = spline(P, 8) if len(P) > 2 else P
    t = np.linspace(0, 1, len(s))
    return np.stack([np.interp(v, t, s[:, k]) for k in range(s.shape[1])], -1)


def rod(path, r, front=(0, -1, 0), sq=1.0):
    """Face round an axis: u in degrees from the front, v 0..1 along the path. r: numbers or (front, side) pairs."""
    P, F, S, L = axis_frame(path, front)
    R = np.array([(q, q) if np.isscalar(q) else q for q in r], float)

    def fn(u, v):
        q, w = np.radians(u), along(R, v)
        c, k = np.cos(q), np.sin(q)
        if sq != 1:
            c, k = np.sign(c) * np.abs(c) ** sq, np.sign(k) * np.abs(k) ** sq
        return along(P, v) + (c * w[..., 0])[..., None] * F + (k * w[..., 1])[..., None] * S
    f = Face(fn, math.pi / 180 * R.mean(), L, lambda p, u, v: p - along(P, v))
    return f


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
    return Face(fn, math.pi / 180 * r, L, lambda p, u, v: p - along(P, v), h=.016)


def front_of(geo, sg=1, y=.6):
    """Points of a body seen straight from the front (sg=1) or the back: u = x, v = z."""
    tree = BVHTree.FromPolygons([tuple(p) for p in geo.v], geo.f)

    def fn(u, v):
        out = np.stack([u, 0 * u, v], -1)
        for i in np.ndindex(u.shape):
            h = tree.ray_cast(Vector((u[i], -sg * y, v[i])), Vector((0, sg, 0)), 2 * y)
            if h[0] is not None:
                out[i] = h[0]
        return out
    return Face(fn, ref=lambda P, u, v: np.broadcast_to(V(0, -sg, 0), P.shape), h=.004)


def top_of(geo):
    """Points of a body seen straight from above: u = x, v = y."""
    tree = BVHTree.FromPolygons([tuple(p) for p in geo.v], geo.f)

    def fn(u, v):
        out = np.stack([u, v, 0 * u + 1.8], -1)
        for i in np.ndindex(u.shape):
            h = tree.ray_cast(Vector((u[i], v[i], 2.3)), Vector((0, 0, -1)), 2)
            if h[0] is not None:
                out[i] = h[0]
        return out
    return Face(fn, ref=lambda P, u, v: np.broadcast_to(V(0, 0, 1), P.shape), h=.010)


def inset(q, d):
    e = np.roll(q, -1, 0) - q
    n = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12)
    n0 = np.roll(n, 1, 0)
    return q + d * (n + n0) / np.maximum(1 + (n * n0).sum(1), .35)[:, None]


def panel(S, out, h=.012, ch=.005, base=.012, inner=1, groove=None, col=CARB, edge=EDGE, mat='bone',
          surf=('weave', 1.7, .7), seg=.035, bulge=0.0, c=None, sharp=28, axis=1, step=None):
    """Armour plate on a face: outline [(u, v)...], side walls, a bright chamfer, optional engraved groove (offset, width,
    depth) parallel to the rim, optional raised inner field step=(offset, height). Open underneath."""
    k = V(S.ku, S.kv)
    q = np.asarray(out, float) * k
    if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:
        q = q[::-1]
    L = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1)
    idx = [(i, j / n) for i, n in enumerate(np.maximum(1, np.round(L / seg)).astype(int)) for j in range(n)]
    ii, tt = np.array([a for a, _ in idx]), np.array([b for _, b in idx])[:, None]
    den = lambda p: p[ii] * (1 - tt) + np.roll(p, -1, 0)[ii] * tt
    cen = q.mean(0) if c is None else np.asarray(c, float) * k
    rings, top, last = [(den(q), -base, 0), (den(q), h - ch, 1), (den(inset(q, ch)), h, 2)], h, ch
    if groove:
        g0, gw, gd = groove
        rings += [(den(inset(q, g0)), h, 3), (den(inset(q, g0 + gw * .5)), h - gd, 4), (den(inset(q, g0 + gw)), h, 3)]
        last = g0 + gw
    if step:
        g0, gh = step
        rings += [(den(inset(q, g0)), h, 3), (den(inset(q, g0 + abs(gh))), h + gh, 2)]
        last, top = g0 + abs(gh), h + gh
    p = den(inset(q, last))
    for i in range(1, inner + 1):
        f = 1 - i / (inner + 1)
        rings.append((cen + (p - cen) * f, top + bulge * (1 - f * f), 3))
    rings.append((cen[None], top + bulge, 3))
    A = np.vstack([r[0] for r in rings]) / k
    H = np.concatenate([np.full(len(r[0]), r[1]) for r in rings])
    tag = np.concatenate([np.full(len(r[0]), r[2]) for r in rings])
    P, N = S.pn(A[:, 0], A[:, 1])
    v, f, n = P + N * H[:, None], [], len(ii)
    for r in range(len(rings) - 2):
        a, b = r * n, r * n + n
        f += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
    a = (len(rings) - 2) * n
    f += [(a + j, a + (j + 1) % n, a + n) for j in range(n)]
    g = Geo(v, f, mat=mat, sharp=sharp)
    if (g.normals() * N).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    t = A[:, axis]
    base_c = mix(col[0], col[1], (t - t.min()) / (np.ptp(t) + 1e-9))
    for i, cc in ((0, rgb(col[0]) * .5), (1, base_c * .8), (2, base_c * .45 + rgb(edge) * .55), (3, base_c), (4, rgb(CUT))):
        g.col[tag == i, :3] = cc[tag == i] if np.ndim(cc) == 2 else cc
    g.surf = (surf[0], float(surf[1]), float(surf[2])) if surf else None
    return g


def slab(out, th=.012, **kw):
    """Free-standing plate in the XZ plane with a chamfer on both faces."""
    a = panel(FLAT, out, h=th / 2, base=0, **kw)
    b = a.copy()
    b.v[:, 1] *= -1
    b.f = [q[::-1] for q in b.f]
    return merge([a, b])


def ridge(P, N, w=.004, h=.004, col=EDGE, closed=False, taper=False, mat='metal', sink=.003):
    """Thin line lying on a surface, open underneath, so it gets no ink of its own."""
    c0, c1 = (col, col) if isinstance(col, str) else col
    n = len(P)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    S = np.cross(N, T)
    S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    k = np.ones(n)
    if taper and not closed:
        t = np.linspace(0, 1, n)
        k = np.clip(np.minimum(t, 1 - t) * 5 + .12, 0, 1) if n > 3 else np.linspace(1, .1, n)
    k = k[:, None]
    v = np.stack([P - S * w * k - N * sink, P + N * h * k, P + S * w * k - N * sink], 1).reshape(-1, 3)
    f = []
    for i in range(n if closed else n - 1):
        a, b = 3 * i, 3 * ((i + 1) % n)
        f += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    g = Geo(v, f, mat=mat, sharp=80)
    if (g.normals()[1::3] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3], g.col[1::3, :3] = rgb(c0), rgb(c1)
    if not mat.startswith('glow'):
        g.surf = ('smooth', 1.0, 1.0)
    return g


def path_on(S, pts, closed=False, seg=.032):
    p = np.asarray(pts, float) * (S.ku, S.kv)
    if closed:
        p = np.vstack([p, p[:1]])
    out = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / seg)))
        out += [a + (b - a) * (j + 1) / n for j in range(n)]
    q = np.array(out[:-1] if closed else out) / (S.ku, S.kv)
    return S.pn(q[:, 0], q[:, 1])


def line(S, pts, w=.0035, h=.004, col=CUT, off=0.0, closed=False, mat='metal', seg=.032, taper=False):
    P, N = path_on(S, pts, closed, seg)
    return ridge(P + N * off, N, w, h, col, closed, taper, mat)


def neon(S, pts, w=.005, col=HOT, mat=MG, off=0.0, closed=False, seg=.032):
    """Light line in a dark channel."""
    P, N = path_on(S, pts, closed, seg)
    P = P + N * off
    return [ridge(P, N, w * 2.3, .0025, CUT, closed, mat='metal'), ridge(P + N * .002, N, w, .0042, col[::1], closed, mat=mat)]


def studs(P, N, r=.006, col=CHROME, n=6, mat='metal', h=.7):
    """Flat hexagonal bolts, open underneath."""
    P, N = np.atleast_2d(P), np.atleast_2d(N)
    a = np.arange(n) * 2 * np.pi / n
    vs, fs, cs = [], [], []
    for p, q in zip(P, N):
        x = unit(np.cross(q, (0, 0, 1) if abs(q[2]) < .9 else (1, 0, 0)))
        y = np.cross(q, x)
        c = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
        b = len(vs) * (2 * n + 1)
        vs.append(np.vstack([p + c * r - q * r * .4, p + c * r * .8 + q * r * h, p + q * r * h * .55]))
        cs.append(np.vstack([[rgb(col[0])] * n, [rgb(col[1])] * n, [rgb(col[0]) * .5]]))
        for i in range(n):
            j = (i + 1) % n
            fs += [(b + i, b + j, b + n + j, b + n + i), (b + n + i, b + n + j, b + 2 * n)]
    g = Geo(np.vstack(vs), fs, np.hstack([np.vstack(cs), np.ones(((2 * n + 1) * len(P), 1))]), mat, 40)
    g.surf = None if mat.startswith('glow') else ('smooth', 1.0, 1.0)
    return g


def bolts(S, uv, r=.006, off=0.0, **kw):
    uv = np.asarray(uv, float)
    P, N = S.pn(uv[:, 0], uv[:, 1])
    return studs(P + N * off, N, r, **kw)


def hull(pts, bev=.005, col=CARB, mat='bone', surf=('weave', 1.7, .7), sym=False, sharp=28, axis='z', edge=EDGE):
    """Convex block through the points, with chamfered edges."""
    pts = [tuple(p) for p in pts]
    if sym:
        pts += [(-x, y, z) for x, y, z in pts if abs(x) > 1e-6]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    g = Geo([tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat=mat, sharp=sharp)
    bm.free()
    n0 = len(g.f)
    if bev:
        g.bevel(bev, 1, 12)
    g.grad(*col, axis)
    g.p0 = g.v.copy()
    g.surf = (surf[0], float(surf[1]), float(surf[2])) if surf else None
    return g


def turned(profile, seg=14, col=GUN, mat='metal', axis='z', sharp=35, res=1, surf=None):
    """Lathe work: [(radius, z)...], shaded by height, axis turned to 'x', 'y' or a vector."""
    g = forge.lathe(profile, seg, res, sharp)
    r = np.linalg.norm(g.v[:, :2], axis=1)
    g.col[:, :3] = mix(col[0], col[1], np.clip(r / r.max(), 0, 1) ** 2 * .6 + .4 * (g.v[:, 2] > g.v[:, 2].min() + 1e-6))
    g.mat = mat
    if surf:
        g.surface(*surf)
    if isinstance(axis, str):
        axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    return g.aim((0, 0, 0), axis, (0, -1, 0) if abs(axis[1]) < .9 else (0, 0, 1))


def cable(pts, r=.008, col=RUB, sides=6, res=4, mat='bone', bands=0, bcol=CHROME, cap='flat'):
    """Hose; bands: number of bright rings painted along it."""
    g = tube(pts, r, sides, res, cap=cap, sharp=180)
    g.col[:, :3] = mix(col[0], col[1], smoothstep(g.normals()[:, 2], -.6, .8))
    g.mat = mat
    if bands:
        t = g.p0[:, 2] / g.p0[:, 2].max()
        g.tint(bcol[1], (np.abs((t * bands) % 1 - .5) < .13) * .9)
    return g.surface('smooth')


def coil(a, b, R, r, turns, col=CHROME, sides=5, per=10):
    n = int(turns * per)
    t = np.linspace(0, 1, n + 1)
    q = 2 * np.pi * turns * t
    g = tube(np.stack([R * np.cos(q), R * np.sin(q), t * np.linalg.norm(V(*b) - V(*a))], 1), r, sides, 1, cap='flat', sharp=180)
    g.col[:, :3] = mix(*col, smoothstep(g.normals()[:, 2], -.5, .9))
    g.mat = 'metal'
    return g.surface('smooth').aim(a, V(*b) - V(*a), (0, -1, 0))


def ringx(R, r, axis, at, seg=18, sides=5, col=CHROME, mat='metal'):
    g = ring(R, r, seg, sides).grad(col[0], col[1], 'z')
    g.mat = mat
    if not mat.startswith('glow'):
        g.surface('smooth')
    axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    return g.aim(at, axis, (0, -1, 0) if abs(unit(axis)[1]) < .9 else (0, 0, 1))


def vent(S, u, v, w, h, n=4, off=0.0, slant=0.0, col=GUN):
    """Dark louvre: a recessed box with slats. w, h in metres."""
    du, dv = w / 2 / S.ku, h / 2 / S.kv
    sl = slant / 2 / S.kv
    out = [line(S, [(u - du * .5, v - dv), (u - du * .5, v + dv)], w * .28, .002, CUT, off), line(S, [(u + du * .5, v - dv), (u + du * .5, v + dv)], w * .28, .002, CUT, off)]
    for i in range(n):
        y = v - dv + 2 * dv * (i + .5) / n
        out.append(line(S, [(u - du, y - sl), (u + du, y + sl)], h / n * .30, .006, (col[0], EDGE), off, seg=.03))
    return out


GLYPHS = ('0124', '0342', '1452', '0254', '1034', '3021', '4152', '0135', '2043', '5310')
GN = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)]


def glyphs(S, u, v, size, text, mat=CY, col=ICE, off=0.0, w=None, vert=False):
    """A row of small angular signs (invented, not a real script)."""
    out = []
    for i, ch in enumerate(text):
        p = [GN[int(k)] for k in GLYPHS[int(ch)]]
        a, b = (0, -i * 2.9) if vert else (i * 1.75, 0)
        out.append(line(S, [(u + (x + a) * size / 2 / S.ku, v + (y + b) * size / 2 / S.kv) for x, y in p], w or size * .09, size * .06, col, off, mat=mat, seg=1))
    return out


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

# ================================================================ bodysuit

core = tube([(0, .02, 1.13), (0, .02, 1.22), (0, .018, 1.32), (0, .012, 1.43), (0, .004, 1.56), (0, .0, 1.69), (0, .008, 1.80), (0, .016, 1.88), (0, .012, 1.98)],
            [(.10, .085), (.140, .105), (.122, .098), (.104, .084), (.128, .098), (.158, .112), (.150, .098), (.075, .066), (.050, .052)], 20, 5)
bits = [core]
for q in (1, -1):
    bits += [ball((.092, .036, .060), 14, 10).move(q * .080, -.076, 1.725),
             tube([(q * .162, .045, 1.78), (q * .150, .048, 1.64), (q * .100, .035, 1.46)], [.045, .050, .025], 10, 4),
             tube([(q * .03, .035, 1.95), (q * .10, .028, 1.885), (q * .20, .012, 1.845)], [.038, .050, .056], 10, 4),
             ball((.088, .085, .095), 14, 10).move(q * .078, .070, 1.17),
             tube([(q * .105, .015, 1.22), (q * .120, .0, 1.08), (q * .127, -.012, .92), (q * .128, -.018, .775)], [(.098, .104), (.094, .102), (.076, .082), (.050, .054)], 16, 5),
             tube([(q * .150, -.045, 1.12), (q * .162, -.055, 1.0), (q * .142, -.045, .84)], [.040, .050, .028], 10, 4),
             tube([(q * .085, -.060, 1.10), (q * .098, -.066, .96), (q * .112, -.055, .83)], [.034, .042, .026], 10, 4),
             tube([(q * .110, .070, 1.10), (q * .120, .062, .97), (q * .125, .035, .82)], [.042, .046, .024], 10, 4),
             tube([(q * .045, -.082, 1.60), (q * .045, -.074, 1.46), (q * .040, -.080, 1.32)], [.030, .028, .026], 8, 4)]
raw = fuse(bits, voxel=.014, smooth=5, tris=60000)
suit = raw.copy().decimate(5200)
suit.grad(*SUIT, 'z', .8, 1.9).tint(SUIT[0], lambda v, n: .7 * smoothstep(n[:, 1], -.2, .9))
suit.tint('#1d9aa6', lambda v, n: .5 * smoothstep(-n[:, 1] + .5 * n[:, 2], .5, 1.1)).use('skin').surface('weave', 1.2, .8)
m.add(suit, bones=['hips', 'waist', 'chest', 'neck', 'clav.L', 'clav.R', 'leg1.L', 'leg1.R'], power=5)
torso_only = Geo(raw.v, [f for f in raw.f if raw.v[list(f)][:, 2].min() > 1.16])
TORSO = cast(torso_only, [(0, .012, 1.18), (0, .012, 1.90)], .13)     # v = (z - 1.18) / .72
thigh_only = Geo(raw.v, [f for f in raw.f if raw.v[list(f)][:, 0].min() > .004 and raw.v[list(f)][:, 2].max() < 1.24])
THIGH = cast(thigh_only, [(.128, -.018, .76), (.115, .008, 1.22)], .09, reach=.3)
tz = lambda z: (z - 1.18) / .72
tp = lambda pts: [(u, tz(z)) for u, z in pts]
sym_u = lambda pts: [(-u, v) for u, v in pts]

# ---------------------------------------------------------------- chest: layered plates round a hexagonal core
LEFT_RIGHT = (1, -1)
for q in LEFT_RIGHT:
    k = lambda pts: tp([(q * u, z) for u, z in pts])
    pec = [(5, 1.700), (10, 1.775), (26, 1.812), (56, 1.806), (70, 1.755), (64, 1.690), (44, 1.655), (16, 1.640)]
    put('chest', panel(TORSO, k(pec), .024, .008, groove=(.022, .005, .004), bulge=.006),
        neon(TORSO, k([(22, 1.670), (43, 1.682), (57, 1.712)]), .0045, off=.024),
        bolts(TORSO, k([(12, 1.755), (30, 1.795), (62, 1.782), (15, 1.660)]), .006, .024),
        line(TORSO, k([(30, 1.800), (34, 1.752), (50, 1.735), (66, 1.738)]), .0026, .0012, CUT, .0245),
        vent(TORSO, *k([(47, 1.770)])[0], .040, .020, 3, .024))
    # Collar bone plate and shoulder strap.
    put('chest', panel(TORSO, k([(14, 1.788), (18, 1.835), (30, 1.862), (62, 1.846), (66, 1.818), (30, 1.822)]), .016, .005, col=CARB2),
        panel(TORSO, k([(3, 1.782), (3, 1.842), (12, 1.850), (12, 1.790)]), .012, .004, col=CARB2))
    # Rib blades, each over the one below.
    for i in range(4):
        z, w = 1.628 - .046 * i, 70 - 7 * i
        rb = [(17 + 2 * i, z - .022), (20 + 2 * i, z + .008), (w - 12, z + .044), (w + 14, z + .036), (w + 6, z + .006), (w - 16, z - .006)]
        put('chest' if i < 3 else 'waist', panel(TORSO, k(rb), .017 - .002 * i, .005, col=CARB if i % 2 == 0 else CARB2),
            line(TORSO, k([(24 + 2 * i, z - .006), (w - 10, z + .024), (w + 6, z + .022)]), .0022, .0010, CUT, .0175 - .002 * i))
        put('chest' if i < 3 else 'waist', neon(TORSO, k([(w - 6, z + .024), (w + 6, z + .021)]), .0035, ICE, CY, .0168 - .002 * i))
    # Flank: woven muscle cords and a side plate.
    for i in range(5):
        u0 = 74 + 11 * i
        P = [TORSO.at(q * (u0 - 8 + 16 * t), tz(1.33 + .25 * t), .004)[0] for t in np.linspace(0, 1, 6)]
        put(None, cable(P, .0105, ('#0b3c4a', '#2796a4') if i % 2 else CARB2, 6, 3), bones=['hips', 'waist', 'chest'], power=5)
    # Abdomen: four rows of small plates.
    for i in range(4):
        z = 1.530 - .056 * i
        a = [(3.5, z - .022), (3.5, z + .024), (22 - i, z + .030), (34 - 2 * i, z + .014), (30 - 2 * i, z - .020), (14, z - .030)]
        put('waist' if i < 3 else 'hips', panel(TORSO, k(a), .013, .0045, col=CARB2 if i % 2 else CARB, bulge=.003, step=(.009, -.0025)))
        b = [(37 - 2 * i, z - .016), (41 - 2 * i, z + .018), (56 - i, z + .030), (58 - i, z - .002)]
        put('waist' if i < 3 else 'hips', panel(TORSO, k(b), .009, .004, col=SUIT, edge='#49b8c4', mat='skin'))
    # Shoulder blade plate with a fin and thruster slots.
    bl = [(112, 1.60), (106, 1.74), (118, 1.82), (150, 1.845), (163, 1.80), (161, 1.66), (146, 1.575)]
    put('chest', panel(TORSO, k(bl), .024, .008, groove=(.016, .005, .004), bulge=.004), vent(TORSO, *k([(140, 1.755)])[0], .058, .055, 5, .026, .008),
        neon(TORSO, k([(118, 1.655), (122, 1.700), (150, 1.700)]), .0045, off=.024),
        bolts(TORSO, k([(113, 1.735), (154, 1.822), (148, 1.602), (154, 1.68)]), .006, .024))
    lb = [(120, 1.48), (116, 1.565), (140, 1.560), (158, 1.52), (158, 1.42), (138, 1.41)]
    put('waist', panel(TORSO, k(lb), .015, .005, col=CARB2, step=(.012, -.003)), line(TORSO, k([(124, 1.50), (142, 1.50), (150, 1.45)]), .0024, .001, CUT, .013))
# Sternum: spear-shaped keel with the reactor.
keel = [(0, 1.560), (-7, 1.625), (-12, 1.70), (-7, 1.785), (0, 1.80), (7, 1.785), (12, 1.70), (7, 1.625)]
put('chest', panel(TORSO, tp(keel), .034, .010, col=GUN, mat='metal', surf=('metal', 1, .7)))
CP, CN = TORSO.at(0, tz(1.715), .036)
CN = unit(CN * (0, 1, 1))
hexr = lambda r, n=6, a0=30: [(r * math.cos(math.radians(a0 + 360 / n * i)), r * math.sin(math.radians(a0 + 360 / n * i))) for i in range(n)]
put('chest', aimed([panel(FLAT, hexr(.040), .014, .006, .02, col=CHROME, mat='metal', surf=None),
                    panel(FLAT, hexr(.028), .017, .004, .0, col=(CUT, CUT), edge=CUT, mat='metal', surf=None),
                    panel(FLAT, hexr(.021), .021, .006, .0, col=HOT, edge='#ffffff', mat=MG, surf=None),
                    studs(np.array([(x, -.012, z) for x, z in hexr(.0355, 6, 0)]), np.tile(V(0, -1, 0), (6, 1)), .0042)],
                   CP - CN * .004, np.cross(V(1, 0, 0), -CN) * -1, CN))
put('chest', neon(TORSO, tp([(0, 1.578), (0, 1.664)]), .0055, off=.033))
for q in LEFT_RIGHT:
    put('chest', line(TORSO, tp([(q * 6, 1.76), (q * 9, 1.70), (q * 4.5, 1.60)]), .0022, .001, CUT, .0345))

# Trapezius, hips and seat: woven patches with piping, so that no part of the suit is left bare.
TOPS = top_of(torso_only)
HIPF = cast(raw, [(0, .012, 1.10), (0, .012, 1.30)], .13)
hz = lambda pts: [(u, (z - 1.10) / .2) for u, z in pts]
CORD = ('#0a3a48', '#2fb0bd')
for q in LEFT_RIGHT:
    k = lambda pts: [(q * u, v) for u, v in pts]
    put('chest', panel(TOPS, k([(.064, -.030), (.076, .052), (.125, .060), (.178, .042), (.186, -.018), (.150, -.052), (.092, -.052)]), .011, .004, col=CARB2, groove=(.010, .003, .003)),
        neon(TOPS, k([(.094, -.030), (.140, -.028), (.166, -.004)]), .0036, off=.011), bolts(TOPS, k([(.084, .040), (.160, .034)]), .005, .011))
    put('hips', panel(HIPF, hz(k([(17, 1.215), (24, 1.246), (52, 1.250), (60, 1.216), (44, 1.178), (24, 1.176)])), .007, .003, col=CARB2, surf=('scales', .5, .8)),
        line(HIPF, hz(k([(10, 1.165), (26, 1.166), (50, 1.170), (66, 1.206)])), .0036, .004, CORD, .001, mat='cloth'), line(HIPF, hz(k([(12, 1.150), (30, 1.150), (56, 1.156), (72, 1.192)])), .0024, .003, CUT, .0005, mat='cloth'))
    put('hips', panel(HIPF, hz(k([(112, 1.238), (122, 1.250), (160, 1.250), (171, 1.225), (165, 1.150), (142, 1.112), (120, 1.150)])), .012, .005, col=CARB2, groove=(.012, .004, .003), bulge=.004),
        neon(HIPF, hz(k([(128, 1.180), (136, 1.215), (156, 1.224)])), .0040, ICE, CY, .012), bolts(HIPF, hz(k([(120, 1.232), (164, 1.232), (142, 1.128)])), .0055, .012))

# ---------------------------------------------------------------- spine: lit vertebrae, ports and hoses
BACK = front_of(torso_only, -1)
for i, z in enumerate(np.linspace(1.885, 1.255, 11)):
    b = 'chest' if z > 1.52 else 'waist' if z > 1.36 else 'hips'
    P, N = BACK.at(0, z, 0)
    N = unit(N * (0, 1, 1))
    up = np.cross(N, V(1, 0, 0))
    if up[2] < 0:
        up = -up
    s = 1.0 + .35 * math.sin(math.pi * min(i / 6, 1)) if i < 7 else 1.18 - .06 * (i - 7)
    L = .032 + .040 * math.sin(math.pi * (i + .6) / 11)
    body = hull([(.020 * s, -.004, -.018), (.020 * s, -.004, .018), (.012 * s, -.036, -.014), (.012 * s, -.036, .014), (.030 * s, .012, -.012), (.030 * s, .012, .014)],
                0, CHROME, 'metal', ('metal', 1, .6), True)
    wing = [hull([(q * .018 * s, -.004, -.009), (q * .018 * s, -.004, .010), (q * .018 * s, -.026, 0), (q * .062 * s, .006, .022), (q * .060 * s, .012, .010), (q * .062 * s, -.004, .016)],
                 0, GUN, 'metal', ('metal', 1, .6)) for q in LEFT_RIGHT]
    fin = slab([(0, -.016), (.030, -.012), (.030 + L, .012 + L * .55), (.026, .016), (0, .016)], .011, ch=.003, col=CARB, inner=0).rot(0, 0, -90).move(0, -.004, 0)
    glow = hull([(.013 * s, -.002, -.0315), (.013 * s, -.002, -.0165), (.009 * s, -.030, -.030), (.009 * s, -.030, -.018)], 0, ICE, CY, None, True)
    face = aimed([body, wing, fin, glow, studs(V((.021 * s, -.022, 0), (-.021 * s, -.022, 0)), V((1, -.5, 0), (-1, -.5, 0)), .005, HOT, mat=MG)], P, up, N)
    put(b, face)
    if i in (1, 3, 5, 7, 9):          # a socket each side, with a hose that dives under the armour
        for q in LEFT_RIGHT:
            u = q * (.066 + .010 * math.sin(i))
            Q, M = BACK.at(u, z - .028, .006)
            put(b, aimed([turned([(0, .0), (.017, .0), (.017, .014), (.012, .018), (.010, .012), (0, .012)], 10), ], Q, M, (0, 0, 1)),
                aimed([turned([(0, .0125), (.0095, .0125)], 8, (HOT if i % 4 == 1 else ICE), MG if i % 4 == 1 else CY)], Q, M, (0, 0, 1)))
            if i in (3, 5, 7):
                E, EN = BACK.at(q * .125, z - .085, 0)
                put(b, cable([Q + M * .010, Q + M * .045 + V(q * .010, 0, -.012), (Q + E) / 2 + V(q * .014, .045, -.030), E], .0075, RUB, 6, 4, bands=5),
                    cable([Q + V(0, 0, .012), Q + M * .030 + V(q * .012, 0, .016), (Q + E) / 2 + V(q * .030, .028, .0), E + V(q * .012, 0, .03)], .0055, ('#0b3c4a', '#2ba9b8'), 5, 4))

# ---------------------------------------------------------------- neck
put('neck', *[ringx(.056 - .0016 * i, .0075, (0, .12, 1), (0, .012 - .002 * i, 1.905 + .0165 * i), 16, 6, RUB, 'bone') for i in range(7)],
    ringx(.050, .0045, (0, .12, 1), (0, .005, 1.962), 18, 5, HOT, MG))
for q in LEFT_RIGHT:
    put('neck', cable([(q * .040, .055, 1.90), (q * .058, .045, 1.96), (q * .050, .03, 2.04)], .009, GUN, 6, 3, 'metal', 4),
        cable([(q * .052, -.028, 1.89), (q * .056, -.038, 1.95), (q * .046, -.045, 2.03)], .0075, RUB, 6, 3, bands=4))
put('chest', panel(rod([(0, .012, 1.855), (0, .012, 1.915)], [(.088, .098), (.066, .072)]), [(-150, 0), (-150, .7), (-60, 1), (-24, .75), (0, .35), (24, .75), (60, 1), (150, .7), (150, 0)],
                   .012, .005, col=GUN, mat='metal', surf=('metal', 1, .6), c=(0, .3), inner=0))

# ================================================================ belt, hips, throwing shards

BELT = rod([(0, .018, 1.262), (0, .018, 1.332)], [(.106, .136), (.102, .126)], sq=.9)
for i in range(16):
    a = 360 / 16 * i + 11.25
    if abs((a + 180) % 360 - 180) < 14:
        continue
    put('hips', panel(BELT, [(a - 9.5, .14), (a - 9.5, .86), (a + 9.5, .86), (a + 9.5, .14)], .012, .004, col=CARB2 if i % 2 else GUN, inner=0, mat='bone' if i % 2 else 'metal',
                      surf=('weave', 1.7, .7) if i % 2 else ('metal', 1, .6)))
for v in (.06, .94):
    put('hips', line(BELT, [(a, v) for a in range(0, 360, 12)], .006, .008, GUN, closed=True, seg=.05))
put('hips', panel(BELT, [(-20, .2), (-12, 1.15), (12, 1.15), (20, .2), (0, -.55)], .026, .007, col=CHROME, mat='metal', surf=('metal', 1, .6), step=(.010, -.004)),
    panel(BELT, [(-7, .30), (0, .85), (7, .30), (0, -.15)], .030, .004, col=HOT, edge='#ffffff', mat=MG, surf=None, inner=0))
# Cod plate and seat plates, over the suit.
put('hips', panel(TORSO, tp([(-17, 1.262), (17, 1.262), (10, 1.205), (3, 1.178), (-3, 1.178), (-10, 1.205)]), .018, .006, col=CARB, groove=(.012, .004, .003)))
for q in LEFT_RIGHT:
    # Three lames that ride on the hip and swing with the thigh.
    H = rod([(q * .128, .015, 1.04), (q * .150, .018, 1.17), (q * .142, .02, 1.285)], [(.112, .062), (.122, .066), (.098, .050)], (q, 0, 0))
    s = lambda pts: [(q * u, v) for u, v in pts]        # u: + is the front on both sides
    b = 'tas.L' if q > 0 else 'tas.R'
    put(b, panel(H, s([(-62, .62), (-50, .96), (46, .98), (66, .70), (58, .50), (10, .38), (-48, .44)]), .010, .006, col=CARB2),
        panel(H, s([(-54, .40), (-60, .66), (0, .74), (64, .62), (56, .34), (14, .20), (-34, .24)]), .021, .007, groove=(.014, .005, .004)),
        panel(H, s([(-40, .22), (-46, .44), (4, .50), (50, .40), (40, .14), (10, -.06), (-18, .04)]), .032, .008, step=(.014, -.003)),
        neon(H, s([(-30, .30), (6, .36), (36, .28)]), .005, off=.029),
        neon(H, s([(-48, .56), (-20, .62)]), .0038, ICE, CY, .021),
        bolts(H, s([(-54, .60), (57, .56), (0, .68), (-42, .88), (40, .90)]), .006, .021 if q else 0),
        vent(H, *s([(40, .82)])[0], .036, .022, 3, .010))


def shard(L=.15, w=.030, mat=MG, col=HOT):
    """Throwing blade: chrome kite with a lit edge and an eyelet."""
    return [slab([(0, 0), (w * .45, L * .10), (w * .30, L * .26), (w * .62, L * .42), (0, L), (-w * .62, L * .42), (-w * .30, L * .26), (-w * .45, L * .10)], .008, ch=.0025, col=CHROME, mat='metal',
                 surf=('metal', 1, .6), inner=0),
            line(FLAT, [(w * .56, L * .43), (w * .02, L * .95)], .0032, .003, col, .003, mat=mat, seg=1),
            line(FLAT, [(-w * .56, L * .43), (-w * .02, L * .95)], .0032, .003, col, .003, mat=mat, seg=1),
            line(FLAT, [(0, L * .32), (0, L * .70)], .0028, .002, CUT, .004, seg=1), studs(V((0, -.004, L * .17)), V((0, -1, 0)), .0052, (CUT, CUT))]


for i in range(4):                       # a fan of four on the right hip, three on the back
    a = -100 - 13 * i
    P, N = BELT.at(a, .25, .040)
    d = unit(V(-.10 - .05 * i, .10 + .14 * i, -1))
    put('hips', aimed(shard(.175), P + N * .002 - d * .02, d, N), aimed([slab([(-.013, -.03), (.013, -.03), (.013, .022), (-.013, .022)], .016, ch=.003, col=GUN, mat='metal', surf=('metal', 1, .6), inner=0)], P - N * .006, d, N))
for i in range(3):
    P, N = BELT.at(158 + 14 * i, .25, .034)
    d = unit(V(.12 * (1 - i), .22, -1))
    put('hips', aimed(shard(.15, .028, CY, ICE), P - d * .015, d, N), aimed([slab([(-.012, -.03), (.012, -.03), (.012, .02), (-.012, .02)], .016, ch=.003, col=GUN, mat='metal', surf=('metal', 1, .6), inner=0)], P - N * .006, d, N))
for a, w, hh in ((52, .034, .060), (78, .030, .050), (104, .034, .064)):      # pouches on the left
    P, N = BELT.at(a, .45, .012)
    hw, o = w, .022
    put('hips', aimed([hull([(x, y, z) for x in (-hw, hw) for y, z in ((0, .02), (0, -hh), (-o, .012), (-o * 1.15, -hh * .45), (-o, -hh * .95))], .004, SUIT, 'cloth', ('leather', .5, .8)),
                       panel(FLAT, [(-hw * 1.08, -.018), (-hw * 1.08, .020), (hw * 1.08, .020), (hw * 1.08, -.018), (0, -.034)], .028, .004, .02, col=CARB2),
                       studs(V((0, -.030, -.010)), V((0, -1, 0)), .006, ICE, mat=CY)], P, (0, 0, 1), N))

# ================================================================ legs

TH = lambda pts: pts
plate_a = [(-44, .34), (-30, .17), (4, .11), (46, .20), (74, .42), (70, .80), (36, .93), (-6, .90), (-40, .70)]
put('leg1.L', panel(THIGH, plate_a, .020, .008, groove=(.018, .005, .004), bulge=.006, seg=.03),
    panel(THIGH, [(-20, .36), (-10, .26), (30, .30), (46, .46), (40, .66), (8, .72), (-18, .60)], .029, .007, .01, col=CARB2, step=(.012, -.003)),
    neon(THIGH, [(56, .30), (66, .46), (62, .74)], .005, off=.020), neon(THIGH, [(-30, .28), (-36, .42)], .0035, ICE, CY, .020),
    neon(THIGH, [(4, .36), (4, .50), (22, .60)], .0045, off=.0265),
    bolts(THIGH, [(-36, .62), (-2, .84), (40, .86), (36, .24), (2, .17)], .0062, .020), glyphs(THIGH, 30, .40, .018, '03', off=.027),
    line(THIGH, [(-38, .50), (-26, .56), (-26, .74), (-4, .80), (36, .78)], .0026, .0012, CUT, .0205), mirror=True)
put('leg1.L', panel(THIGH, [(86, .24), (100, .16), (134, .26), (146, .50), (134, .74), (98, .80), (84, .62)], .016, .006, col=CARB2, groove=(.012, .004, .003)),
    vent(THIGH, 114, .50, .050, .060, 5, .017, .008), bolts(THIGH, [(96, .24), (138, .50), (96, .72)], .0055, .016), mirror=True)
for i in range(6):                       # cords down the back of the thigh and a pair of straps
    u = 160 + 13 * i
    P = [THIGH.at(u, t, .003)[0] for t in np.linspace(.12, .86, 7)]
    put(None, cable(P, .011, ('#0b3c4a', '#2796a4') if i % 2 else CARB2, 6, 3), bones=['leg1.L', 'hips'], power=6, mirror=True)
put('leg1.L', panel(THIGH, [(-58, .34), (-54, .66), (-74, .86), (-112, .84), (-128, .62), (-120, .36), (-88, .26)], .008, .004, col=CARB2, surf=('scales', .5, .8), step=(.012, -.002)),
    neon(THIGH, [(-74, .42), (-72, .62), (-92, .74)], .0036, ICE, CY, .007), line(THIGH, [(-48, .22), (-86, .17), (-126, .26)], .0036, .004, CORD, .001, mat='cloth'), mirror=True)
for v in (.24, .78):
    put('leg1.L', line(THIGH, [(a, v) for a in range(74, 318, 20)], .011, .016, CARB2, .004, mat='cloth', seg=.08), mirror=True)
    P, N = THIGH.at(176, v, .010)
    put('leg1.L', aimed([slab([(-.020, -.017), (.020, -.017), (.020, .017), (-.020, .017)], .024, ch=.004, col=CHROME, mat='metal', surf=('metal', 1, .6), inner=0)], P, (0, 0, 1), N), mirror=True)

# Knee: two discs on a pin, a lit ring, a faceted cap.
KX, KY, KZ = .128, -.02, .735
put('leg2.L', turned([(0, -.054), (.020, -.054), (.026, -.050), (.036, -.050), (.042, -.044), (.042, -.030), (.030, -.026), (.030, .026), (.042, .030), (.042, .044), (.036, .050), (.026, .050), (.020, .054), (0, .054)], 16, GUN, 'metal', 'x').move(KX, KY, KZ),
    [ringx(.0315, .0045, 'x', (KX + q * .051, KY, KZ), 16, 5, HOT, MG) for q in LEFT_RIGHT],
    [studs(np.array([(KX + q * .050, KY + .023 * math.cos(a), KZ + .023 * math.sin(a)) for a in np.arange(5) * 2 * np.pi / 5]), np.tile(V(q, 0, 0), (5, 1)), .0045) for q in LEFT_RIGHT], mirror=True)
KC = rod([(KX, -.012, .640), (KX, -.022, .735), (KX, -.012, .845)], [(.066, .058), (.078, .064), (.074, .064)])
put('knee.L', panel(KC, [(-52, .44), (-34, .78), (-12, .98), (12, .98), (34, .78), (52, .44), (30, .14), (0, -.05), (-30, .14)], .030, .016, .020, groove=(.026, .004, .003)),
    panel(KC, [(-16, .42), (0, .72), (16, .42), (0, .16)], .040, .006, .005, col=CHROME, mat='metal', surf=('metal', 1, .6), inner=0),
    neon(KC, [(-34, .46), (-22, .70)], .0045, off=.022), neon(KC, [(34, .46), (22, .70)], .0045, off=.022),
    bolts(KC, [(-40, .48), (40, .48), (0, .90)], .006, .024), mirror=True)

# Shin: a carbon spar with a guard in front, a heel fin, hoses and the clamp of the running blade.
spar = hull([(KX + sx * w, y, z) for sx in (-1, 1) for w, y, z in ((.030, -.045, .69), (.030, .028, .70), (.024, -.052, .56), (.028, .045, .55), (.022, -.012, .455), (.024, .052, .455))], .005, CARB2)
put('leg2.L', spar, mirror=True)
SG = rod([(KX, .055, .40), (KX, .022, .54), (KX, .000, .70)], [(.052, .040), (.080, .056), (.084, .060)])
put('leg2.L', panel(SG, [(-80, .93), (-40, 1.02), (0, .93), (40, 1.02), (80, .93), (86, .66), (56, .34), (18, .05), (0, -.06), (-18, .05), (-56, .34), (-86, .66)], .018, .008, .014, groove=(.018, .005, .004), c=(0, .6), bulge=.004),
    panel(SG, [(0, .20), (-20, .50), (-15, .84), (0, .78), (15, .84), (20, .50)], .028, .009, .01, col=CARB2),
    neon(SG, [(-34, .36), (-52, .60), (-48, .86)], .005, off=.018), neon(SG, [(34, .36), (52, .60), (48, .86)], .005, off=.018),
    neon(SG, [(0, .32), (0, .66)], .0042, ICE, CY, .028),
    bolts(SG, [(-66, .84), (66, .84), (-62, .62), (62, .62)], .0062, .018), mirror=True)
for q in LEFT_RIGHT:                     # calf cheeks
    cf = [(.045, .425), (.082, .52), (.118, .64), (.092, .70), (.030, .69), (.016, .58)]
    put('leg2.L', each([slab([(y, z) for y, z in cf], .014, ch=.005, groove=(.012, .004, .003), col=CARB),
                        line(FLAT, [(.052, .47), (.080, .55), (.100, .64)], .0048, .004, HOT, .007, mat=MG, seg=1)], lambda g: g.rot(0, 0, 90).scale(q, 1, 1).move(KX + q * .040, 0, 0)), mirror=True)
fin = slab([(0, 0), (.022, .055), (.115, .175), (.050, .115), (.014, .110), (-.006, .06)], .012, ch=.004, col=CHROME, mat='metal', surf=('metal', 1, .6), inner=0)
put('leg2.L', fin.rot(0, 0, 90).move(KX, .075, .585), mirror=True)
for q in LEFT_RIGHT:
    put('leg2.L', cable([(KX + q * .022, .035, .705), (KX + q * .030, .085, .62), (KX + q * .020, .078, .50), (KX + q * .012, .060, .44)], .011, ('#0b3c4a', '#2796a4'), 6, 4), mirror=True)
put('leg2.L', cable([(KX, .040, .70), (KX, .100, .61), (KX, .092, .48), (KX, .070, .43)], .009, RUB, 6, 4, bands=9, bcol=('#000000', '#ff5fbe')), mirror=True)

# Running blade: a carbon spring that forks into two toes, with a second leaf inside the bend.
sec = [(-1, -.6), (-.5, -1), (.5, -1), (1, -.6), (1, .6), (.5, 1), (-.5, 1), (-1, .6)]
BL = [(.030, .500), (.062, .405), (.098, .310), (.100, .205), (.058, .110), (-.018, .046)]
FT = ['leg2.L', 'foot.L', 'toe.L']
bl = tube([(KX, y, z) for y, z in BL], [(.0105, .034), (.0115, .036), (.012, .037), (.012, .037), (.0115, .036), (.0105, .034)], 8, 6, 'flat', (1, 0, 0), sec, sharp=35)
put(None, bl.grad('#6d7ba6', CARB[0], 'z', .02, .5).use('bone').surface('weave', 1.7, .7), bones=FT, power=5, mirror=True)
for q in LEFT_RIGHT:
    pr = tube([(KX + q * .0185, y, z) for y, z in ((.012, .068), (-.018, .046), (-.085, .020), (-.160, .012), (-.232, .028))],
              [(.0105, .0155), (.0105, .0155), (.0100, .0165), (.0085, .0160), (.004, .0075)], 8, 5, 'flat', (1, 0, 0), sec, sharp=35)
    put(None, pr.grad(CARB[0], '#7d8cba', 'y', -.25, .02).use('bone').surface('weave', 1.7, .7), bones=FT, power=5, mirror=True)
    # Lit edges of the spring, tread blocks and steel claws.
    E = spline([(KX + q * .0375, y, z) for y, z in BL[1:]] + [(KX + q * .0355, -.085, .020)], 6)
    put(None, ridge(E, np.tile(V(q, 0, 0), (len(E), 1)), .0052, .003, HOT, mat=MG), bones=FT, power=5, mirror=True)
    for i in range(5):
        y = -.060 - .032 * i
        put('foot.L' if y > -.09 else 'toe.L', block((.029, .024, .012), (.86, .7), 0).move(KX + q * .0185, y, .0045 + .0006 * i).paint('#141726').use('cloth').surface('smooth'), mirror=True)
    put('toe.L', hull([(KX + q * (.0185 + a * .014), -.205, z) for a in (-1, 1) for z in (.014, .034)] + [(KX + q * .021, -.285, .010), (KX + q * .0185, -.215, .044)], .002, CHROME, 'metal', ('metal', 1, .6), axis='y'), mirror=True)
lf = tube([(KX, y, z) for y, z in ((.012, .470), (.040, .385), (.066, .305), (.064, .215), (.030, .135), (-.030, .080))], [(.006, .022)] * 5 + [(.005, .018)], 8, 5, 'flat', (1, 0, 0), sec, sharp=35)
put(None, lf.grad(*CHROME, 'z').use('metal').surface('metal', 1, .6), bones=FT, power=5, mirror=True)
clamp = lambda y, z, a, w=.046: each([hull([(sx * w, sy * .026, sz * .024) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], .006, GUN, 'metal', ('metal', 1, .6)),
                                      studs(np.array([(sx * .030, sy * .027, 0) for sx in (-1, 1) for sy in (-1, 1)]), np.array([(0, sy, 0) for sx in (-1, 1) for sy in (-1, 1)]), .008)], lambda g: g.rot(a, 0, 0).move(KX, y, z))
put('leg2.L', clamp(.040, .468, 17), clamp(.066, .398, 20, .043), mirror=True)
put('foot.L', clamp(.030, .096, -58, .041), mirror=True)

# Coil-over shock absorber, stretched between the shin and the blade.
sa = lambda t: SK_A + skd * t
sb = lambda t: SK_B - skd * t
put('shkA.L', turned([(0, -.020), (.016, -.020), (.019, -.012), (.019, .012), (.026, .018), (.026, .058), (.029, .062), (.029, .070), (.014, .074), (.014, .235), (.011, .240), (0, .240)], 12, GUN).aim(SK_A, skd, (0, -1, 0)),
    ringx(.0265, .004, skd, sa(.040), 14, 5, ICE, CY), mirror=True)
put('spr.L', coil(sa(.068), sa(.335), .0225, .0052, 7, ('#a3125f', '#ff6cc0')), mirror=True)
put('shkB.L', turned([(0, -.020), (.016, -.020), (.019, -.012), (.019, .016), (.027, .022), (.027, .030), (.0085, .034), (.0085, .26), (0, .262)], 12, CHROME).aim(SK_B, -skd, (0, -1, 0)), mirror=True)
put('leg2.L', hull([(KX + sx * .020, y, z) for sx in (-1, 1) for y, z in ((-.060, .592), (-.070, .560), (-.02, .620), (-.02, .545))], .004, GUN, 'metal', ('metal', 1, .6)), mirror=True)
put('foot.L', hull([(KX + sx * .024, y, z) for sx in (-1, 1) for y, z in ((-.072, .095), (-.034, .100), (-.082, .045), (-.018, .060))], .004, GUN, 'metal', ('metal', 1, .6)), mirror=True)

# ================================================================ arms: steel bones, cords, pistons, carbon shells

UP = (0, 0, 1)                           # with the arm out to the side, its outer face looks up; +u runs to the front
AX = lambda x, y=0.0, z=0.0: V(x, AY + y, SHZ + z)
UA = rod([AX(.27), AX(.42), AX(.585)], [.052, .056, .046], UP)
FA = rod([AX(.645), AX(.72), AX(.86), AX(.965)], [(.056, .056), (.060, .058), (.047, .045), (.036, .037)], UP)
put('arm1.L', ball(.058, 18, 12).move(.225, AY, SHZ).grad(*GUN, 'z').use('metal').surface('metal', 1, .6), ringx(.0585, .006, 'x', AX(.236), 20, 5), ringx(.047, .005, 'x', AX(.262), 18, 5, HOT, MG),
    turned([(0, .25), (.050, .25), (.050, .275), (.040, .285), (.024, .290), (.021, .40), (.024, .405), (.024, .43), (.021, .435), (.021, .55), (.034, .56), (.034, .575), (0, .575)], 14, CHROME, 'metal', 'x').move(0, AY, SHZ), mirror=True)
for i, u in enumerate((38, 142, 218, 322)):
    P = [UA.at(u, t, h)[0] for t, h in ((-.02, -.028), (.2, -.016), (.5, -.010), (.8, -.018), (1.02, -.026))]
    put('arm1.L', cable(P, [.012, .018, .020, .017, .011], SUIT if i % 2 else ('#0b3c4a', '#2796a4'), 8, 4), mirror=True)
for i, u in enumerate((90, 180, 270)):
    P = [UA.at(u, t, h)[0] for t, h in ((.0, -.02), (.5, -.004), (1.0, -.018))]
    if i:
        put('arm1.L', cable(P, .0075, RUB, 6, 5, bands=7), mirror=True)
put('arm1.L', panel(UA, [(-62, .22), (-48, .06), (0, -.02), (50, .06), (64, .24), (58, .66), (30, .84), (0, .93), (-34, .82), (-58, .60)], .013, .006, groove=(.013, .004, .003), bulge=.004),
    panel(UA, [(-26, .30), (0, .18), (28, .32), (22, .60), (0, .70), (-22, .56)], .021, .006, .008, col=CARB2),
    neon(UA, [(-44, .30), (-42, .56), (-24, .72)], .0045, off=.013), neon(UA, [(-10, .40), (12, .50)], .0035, ICE, CY, .021),
    bolts(UA, [(48, .22), (46, .60), (0, .06), (0, .82)], .0055, .013), mirror=True)
put('arm1.L', panel(UA, [(152, .22), (152, .66), (180, .78), (208, .66), (208, .22), (180, .12)], .006, .004, col=CARB2), mirror=True)
# Elbow: a clevis with a lit pin and a back spike.
put('arm2.L', turned([(0, -.056), (.022, -.056), (.028, -.050), (.040, -.048), (.044, -.040), (.044, .040), (.040, .048), (.028, .050), (.022, .056), (0, .056)], 16, GUN).move(.615, AY, SHZ),
    [ringx(.033, .0042, 'z', AX(.615, 0, q * .050), 16, 5, ICE, CY) for q in LEFT_RIGHT], [studs(AX(.615, 0, q * .056), V(0, 0, q), .015, CHROME, 6) for q in LEFT_RIGHT],
    slab([(-.030, 0), (.045, .018), (.020, .055), (-.016, .150), (-.028, .085), (-.036, .030)], .014, ch=.005, col=CARB, groove=(.010, .003, .003), inner=0).rot(-90, 0, 0).move(.625, AY + .030, SHZ), mirror=True)
put('arm1.L', [hull([(.555, AY + sy * .032, SHZ + q * .062), (.555, AY - sy * .032, SHZ + q * .050)] + [(x, AY + s2 * .020, SHZ + q * z) for x in (.615, .640) for s2 in (-1, 1) for z in (.056, .066)] + [(.555, AY + .03, SHZ + q * .040), (.555, AY - .03, SHZ + q * .040)], .004, CARB2)
               for q in LEFT_RIGHT for sy in (1,)], mirror=True)
# Forearm: a lit core seen through the slits between four shells.
put('arm2.L', turned([(0, .64), (.034, .64), (.047, .665), (.048, .74), (.040, .84), (.030, .93), (.026, .962), (0, .962)], 14, RUB, 'bone', 'x').move(0, AY, SHZ).surface('smooth'), mirror=True)
for q in (-1, 1):
    put('arm2.L', ridge(np.array([FA.at(q * 66, t, -.008)[0] for t in np.linspace(.06, .92, 8)]), np.array([FA.at(q * 66, t)[1] for t in np.linspace(.06, .92, 8)]), .0065, .004, HOT, mat=MG),
        ridge(np.array([FA.at(q * 124, t, -.008)[0] for t in np.linspace(.10, .90, 8)]), np.array([FA.at(q * 124, t)[1] for t in np.linspace(.10, .90, 8)]), .005, .004, ICE, mat=CY), mirror=True)
put('arm2.L', panel(FA, [(-56, .10), (-34, -.02), (34, -.02), (56, .10), (54, .74), (36, .98), (0, 1.02), (-36, .98), (-54, .74)], .013, .006, .016, groove=(.012, .004, .003), bulge=.003),
    bolts(FA, [(-44, .16), (44, .16), (-40, .78), (40, .78)], .0055, .013), mirror=True)
for q in (-1, 1):
    put('arm2.L', panel(FA, [(q * 77, .16), (q * 84, .06), (q * 108, .06), (q * 114, .20), (q * 112, .74), (q * 96, .92), (q * 78, .80)], .012, .005, .016, col=CARB2, step=(.010, -.003)), mirror=True)
put('arm2.L', panel(FA, [(136, .16), (158, .06), (202, .06), (224, .16), (222, .70), (196, .90), (164, .90), (138, .70)], .010, .005, .016, groove=(.012, .004, .003)), vent(FA, 180, .44, .040, .070, 5, .010), mirror=True)
# Elbow piston on two aimed bones.
A0, B0 = m.bones['actA.L'][0], m.bones['actB.L'][0]
put('actA.L', turned([(0, -.016), (.012, -.016), (.014, -.008), (.014, .010), (.017, .016), (.017, .150), (.020, .154), (.020, .166), (.010, .170), (0, .170)], 12, GUN).aim(A0, (1, 0, 0), (0, -1, 0)),
    ringx(.0175, .003, 'x', A0 + (.030, 0, 0), 12, 5, HOT, MG), mirror=True)
bd = unit(m.bones['actB.L'][1] - B0)
put('actB.L', turned([(0, -.014), (.011, -.014), (.013, -.006), (.013, .012), (.0075, .018), (.0075, .245), (0, .247)], 10, CHROME).aim(B0, bd, (0, -1, 0)), mirror=True)
put('arm1.L', turned([(0, -.022), (.009, -.022), (.011, -.018), (.011, .018), (.009, .022), (0, .022)], 10, GUN).move(*A0), hull([(.32, AY - .03, SHZ - .012), (.36, AY - .03, SHZ - .012), (.32, AY - .03, SHZ + .012), (.36, AY - .03, SHZ + .012), (.332, AY - .062, SHZ + .010), (.348, AY - .062, SHZ + .010), (.332, AY - .062, SHZ - .010), (.348, AY - .062, SHZ - .010)], .002, GUN, 'metal', None), mirror=True)
# Wrist.
put('arm2.L', [ringx(.030 - .0008 * i, .0065, 'x', AX(.958 + .0095 * i), 14, 5, RUB, 'bone') for i in range(3)], mirror=True)
put('hand.L', ringx(.030, .0065, 'x', AX(.990), 16, 6), ringx(.0265, .004, 'x', AX(1.000), 14, 5, ICE, CY), mirror=True)

# ---------------------------------------------------------------- hands
palm = hull([AX(x, y, z) for x, y, z in ((1.000, -.030, -.014), (1.000, .030, -.014), (1.000, -.026, .012), (1.000, .026, .012), (1.050, -.047, -.016), (1.050, .047, -.016), (1.094, -.046, -.012), (1.094, .046, -.012),
                                         (1.092, -.046, .010), (1.092, .046, .010), (1.045, -.044, .016), (1.045, .044, .016))], .005, CARB2)
put('hand.L', palm, mirror=True)
HB = Face(lambda u, v: np.stack([1.0 + u, AY + v, SHZ + .016 - 2.2 * v * v], -1), ref=lambda P, u, v: np.broadcast_to(V(0, 0, 1), P.shape))
put('hand.L', panel(HB, [(.004, -.024), (.004, .024), (.044, .042), (.082, .042), (.090, .018), (.084, 0), (.090, -.018), (.082, -.042), (.044, -.042)], .011, .004, .008, groove=(.009, .003, .002), c=(.045, 0)),
    neon(HB, [(.020, 0), (.052, 0)], .004, off=.011), neon(HB, [(.052, 0), (.074, .022)], .003, off=.011), neon(HB, [(.052, 0), (.074, -.022)], .003, off=.011), bolts(HB, [(.030, .026), (.030, -.026)], .0045, .011), mirror=True)


def finger(i, a, b, c, w):
    """Three jointed links on two bones: a and b are the bone ends, c the tip."""
    A_, B_, C_ = [np.asarray(q, float) for q in (a, b, c)]
    d, face = unit(C_ - A_), V(0, 0, 1) if i < 5 else unit(V(.2, -.5, .8))
    side = np.cross(d, face)
    knk = lambda P, r, h: turned([(0, -h), (r * .7, -h), (r, -h * .7), (r, h * .7), (r * .7, h), (0, h)], 8, CHROME, 'metal').aim(P, side, d)
    L1, L2 = np.linalg.norm(B_ - A_), np.linalg.norm(C_ - B_)

    def link(L, w0, w1):
        return hull([(sx * q, y, z) for sx in (-1, 1) for q, y, z in ((w0 * .5, -.008, .006), (w0 * .5, .007, .006), (w1 * .5, -.0075, L - .005), (w1 * .5, .006, L - .005), (w0 * .36, -.0125, .012), (w1 * .36, -.0115, L - .010))], .0015, CARB, 'bone', ('smooth', 1, 1))
    p1 = [knk(A_, w * .56, w * .56), link(L1, w, w * .92).aim(A_, d, face), line(FLAT, [(0, .014), (0, L1 - .012)], .0022, .002, ICE, .0125, mat=CY, seg=1).aim(A_, d, face)]
    k = L2 * .46                         # the last link is bent a little for good
    fp = unit(face - d * np.dot(face, d))
    dt = unit(d * math.cos(.55) - fp * math.sin(.55))
    J = B_ + d * k
    tip = hull([(sx * w * .42, y, .004) for sx in (-1, 1) for y in (-.008, .006)] + [(sx * w * .34, y, L2 - k - .012) for sx in (-1, 1) for y in (-.007, .005)] + [(0, .002, L2 - k + .016)], .0012, GUN, 'metal', ('metal', 1, .5))
    p2 = [knk(B_, w * .52, w * .50), link(k, w * .92, w * .84).aim(B_, d, face), knk(J, w * .46, w * .46), tip.aim(J, dt, unit(face - dt * np.dot(face, dt)))]
    return p1, p2


for i in range(1, 6):
    (h0, t0, _), (h1, t1, _) = m.bones[f'fga{i}.L'], m.bones[f'fgb{i}.L']
    p1, p2 = finger(i, h0, h1, t1, .0205 if i < 5 else .022)
    put(f'fga{i}.L', p1, mirror=True)
    put(f'fgb{i}.L', p2, mirror=True)

# Left forearm: housing and wrist blade (it slides out along its own bone). Right forearm: a hologram projector.
WB = V(.97, AY, SHZ + .058)
WTURN = lambda g: g.move(0, -AY, -SHZ).rot(-68, 0, 0).move(0, AY, SHZ)
put('arm2.L', each(aimed([hull([(x, y, z) for x in (-.024, .024) for y, z in ((0, -.16), (0, .015), (-.016, -.15), (-.024, -.08), (-.020, .01))], .005, GUN, 'metal', ('metal', 1, .6)),
                     panel(FLAT, [(-.017, -.13), (-.017, -.02), (.017, -.02), (.017, -.13)], .028, .004, .012, col=CARB, inner=0),
                     neon(FLAT, [(0, -.115), (0, -.035)], .004, off=.028), studs(np.array([(sx * .021, -.021, z) for sx in (-1, 1) for z in (-.12, -.03)]), np.tile(V(0, -1, 0), (4, 1)), .005)],
                    WB - (0, 0, .014), (1, 0, 0), (0, 0, 1)), WTURN))
wb = [(-.016, -.10), (.016, -.10), (.018, .06), (.013, .10), (.019, .15), (.004, .315), (-.014, .22), (-.016, .10)]
put('wbl', each(aimed([slab(wb, .009, ch=.004, col=CHROME, mat='metal', surf=('metal', 1, .6), inner=0), line(FLAT, [(0, .02), (.002, .24)], .003, .002, CUT, .004, seg=.1),
                  [line(FLAT, [(.0175, .055), (.0125, .10), (.0185, .15), (.004, .312)], .0045, .003, HOT, .0015, mat=MG, seg=.1).rot(0, 0, z) for z in (0,)],
                  studs(V((0, -.004, .02)), V((0, -1, 0)), .005)], WB - (0, 0, .008), (1, 0, 0), (0, 0, 1)), WTURN))
put('arm2.R', aimed([hull([(x, y, z) for x in (-.022, .022) for y, z in ((0, -.12), (0, .0), (-.018, -.11), (-.022, -.02))], .005, GUN, 'metal', ('metal', 1, .6)),
                     turned([(0, 0), (.019, 0), (.019, .008), (.014, .011), (.013, .006), (0, .006)], 14, CHROME, axis='y').rot(0, 0, 180).move(0, -.020, -.055),
                     turned([(0, 0), (.0125, 0)], 12, ICE, CY, 'y').rot(0, 0, 180).move(0, -.0275, -.055), neon(FLAT, [(-.013, -.022), (.013, -.022)], .0035, ICE, CY, .021)],
                    V(-.92, AY, SHZ + .044), (-1, 0, 0), (0, 0, 1)))

# ================================================================ sword: +Z along the blade, the edge towards +X

SW_L = 1.66
bow = lambda z: -.040 * (np.asarray(z, float) / SW_L) ** 2
SP = np.array([(.150, -.034, .016, .0150), (.40, -.034, .016, .0140), (.43, -.028, .012, .0120), (.80, -.028, .012, .0110), (1.20, -.027, .011, .0100), (1.44, -.026, .010, .0085), (1.545, -.012, .010, .0065), (1.60, .002, .010, .0040)])
ED = np.array([(.42, .014, .0125), (.50, .050, .0115), (.80, .052, .0105), (1.20, .051, .0095), (1.44, .046, .0085), (1.56, .032, .0060), (SW_L, .004, .0010)])
hexs = [(-1, 0), (-.62, -1), (.8, -1), (1, -.5), (1, .5), (.8, 1), (-.62, 1)]
SP[:, 1:3] *= 1.28
SP[:, 3] *= 1.12
ED[:, 1] *= 1.28
ED[:, 2] *= 1.12
spine = tube([((a + b) / 2 + bow(z), 0, z) for z, a, b, t in SP], [((b - a) / 2, t) for z, a, b, t in SP], 8, 4, 'flat', (0, 1, 0), [(-x, y) for x, y in hexs], sharp=30)
spine.grad(CARB2[0], '#4c5a88', 'z', .2, 1.7).use('metal').surface('metal', 1, .6)
zz = np.unique(np.concatenate([np.linspace(.42, 1.44, 22), np.linspace(1.44, SW_L, 8)]))
ex, et = np.interp(zz, ED[:, 0], ED[:, 1]) + bow(zz), np.interp(zz, ED[:, 0], ED[:, 2])
ix = np.interp(zz, SP[:, 0], SP[:, 2]) + bow(zz) - .002
ix = np.minimum(ix, ex - .001)
ev = np.stack([np.stack([ix, et, zz], 1), np.stack([(ix + ex) / 2, et * .62, zz], 1), np.stack([ex, 0 * zz, zz], 1), np.stack([(ix + ex) / 2, -et * .62, zz], 1), np.stack([ix, -et, zz], 1)], 1).reshape(-1, 3)
ef = [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5) for i in range(len(zz) - 1) for j in range(4)]
edge = Geo(ev, ef, mat=MG, sharp=60)
edge.col[:, :3] = np.tile(np.array([rgb('#ff1690'), rgb('#ff58bb'), rgb('#ffe9f7'), rgb('#ff58bb'), rgb('#ff1690')]), (len(zz), 1))
if edge.normals()[::5, 1].sum() < 0:
    edge.f = [q[::-1] for q in edge.f]
zb = np.linspace(.42, 1.52, 12)
SWD = [spine, edge, ridge(np.stack([np.interp(zb, SP[:, 0], SP[:, 1]) + bow(zb), 0 * zb, zb], 1), np.tile(V(-1, 0, 0), (12, 1)), .0046, .004, HOT, mat=MG)]
for sd in (1, -1):
    F2 = Face(lambda u, v, sd=sd: np.stack([u + bow(v), -sd * np.interp(v, SP[:, 0], SP[:, 3]), v], -1), ref=lambda P, u, v, sd=sd: np.broadcast_to(V(0, -sd, 0), P.shape))
    SWD += [panel(F2, [(-.034, .165), (-.034, .37), (-.012, .405), (.017, .385), (.017, .19), (.005, .165)], .009, .004, .004, col=CARB, groove=(.007, .003, .002), inner=0),
            vent(F2, -.008, .225, .026, .055, 5, .009, .004), neon(F2, [(-.008, .275), (-.008, .370)], .0038, ICE, CY, .009),
            bolts(F2, [(-.026, .180), (.008, .180), (-.026, .360)], .0042, .009)]
    for i in range(7):                   # segmented back plates with a cyan data line in the gaps
        z = .445 + .148 * i
        k = 1 - .05 * i
        SWD += [panel(F2, [(-.032 * k, z), (-.032 * k, z + .108), (-.014, z + .124), (.009, z + .108), (.009, z + .016), (-.006, z)], .0055, .003, .004, col=CARB if i % 2 else GUN, mat='bone', inner=0),
                line(F2, [(-.022, z + .030), (-.022, z + .085)], .0022, .001, CUT, .0056, seg=.1)]
        if i < 6:
            SWD += [line(F2, [(-.026, z + .124), (-.002, z + .142)], .0040, .003, ICE, .0005, mat=CY, seg=.1)]
        SWD += [glyphs(F2, -.004, z + .042, .014, str(i), mat=MG, col=HOT, off=.0058, w=.0016)]
    SWD += [line(F2, [(.0138, .43), (.0125, 1.44)], .0028, .003, '#ffd6ef', .0, mat=MG, seg=.12)]
for i in range(5):                       # cooling teeth on the back of the housing
    z = .185 + .038 * i
    SWD.append(hull([(-.036, y, z + a) for y in (-.006, .006) for a in (0, .024)] + [(-.062, y, z + a) for y in (-.003, .003) for a in (.012, .026)], .0015, CHROME, 'metal', None, axis='x'))
# Guard: a collar, one long prong over the knuckles, one short one behind.
SWD += [hull([(x, sy * y, z) for sy in (-1, 1) for x, y, z in ((-.040, .016, .108), (-.050, .014, .150), (.030, .018, .104), (.060, .012, .150), (-.030, .024, .128), (.030, .024, .128))], .005, GUN, 'metal', ('metal', 1, .6)),
        slab([(.030, .150), (.075, .172), (.112, .110), (.104, .030), (.088, -.020), (.090, .040), (.074, .100), (.040, .108)], .020, ch=.005, col=CARB, c=(.082, .105), inner=0),
        slab([(-.032, .108), (-.040, .150), (-.074, .205), (-.110, .235), (-.082, .165), (-.060, .118)], .018, ch=.005, col=CARB, inner=0),
        ringx(.030, .006, 'z', (0, 0, .156), 16, 5), ringx(.0285, .0045, 'z', (0, 0, .102), 16, 5, HOT, MG)]
for sd in (1, -1):
    SWD += each([neon(FLAT, [(.050, .142), (.078, .150), (.098, .108), (.096, .045)], .0036, off=.010), neon(FLAT, [(-.044, .135), (-.066, .165), (-.092, .212)], .003, ICE, CY, .009),
                 studs(V((-.020, -.0235, .128), (.020, -.0235, .128)), V((0, -1, 0), (0, -1, 0)), .0065), panel(FLAT, hexr(.012, 6), .029, .004, .01, col=HOT, edge='#ffffff', mat=MG, surf=None, inner=0).move(0, 0, .128)],
                (lambda g: g) if sd > 0 else (lambda g: (setattr(g, 'v', g.v * (1, -1, 1)), setattr(g, 'f', [q[::-1] for q in g.f]), g)[-1]))
grip = tube([(0, 0, -.150), (0, 0, -.02), (0, 0, .098)], [(.0165, .0145), (.0195, .0165), (.0175, .0155)], 14, 8, 'flat', (0, 1, 0), sharp=180)
SWD.append(grip.paint(RUB[1]).use('cloth').surface('leather', .5, .8))
for dr in (1, -1):
    t = np.linspace(0, 1, 60)
    q = dr * t * 2 * np.pi * 4.5
    Pg = np.stack([np.cos(q) * .0195, np.sin(q) * .0168, -.146 + .240 * t], 1)
    SWD.append(ridge(Pg, np.stack([np.cos(q), np.sin(q), 0 * q], 1), .0038, .0028, ('#0b3c4a', '#2ba9b8'), mat='cloth'))
SWD += [turned([(0, -.205), (.010, -.205), (.022, -.192), (.024, -.172), (.018, -.158), (.018, -.150), (0, -.150)], 8, GUN), ringx(.0215, .004, 'z', (0, 0, -.170), 14, 5, ICE, CY),
        hull([(.0, 0, -.250), (.012, .004, -.200), (.012, -.004, -.200), (-.010, .004, -.200), (-.010, -.004, -.200)], 0, CHROME, 'metal', None)]
SWAX = ((0, -1, 0), (0, 0, 1))
put('sword', aimed(SWD, GRIP, *SWAX))

# ================================================================ head

HC = V(0, -.020, 2.170)
hd = lambda *parts: put('head', each(parts, lambda g: g.move(*HC)))
hd2 = lambda *parts: (hd(*parts), hd(each(parts, lambda g: g.move(*-HC).mirrored())))     # both sides
STEEL = ('#7f8fbd', '#f3f7ff')

# Faceted mask, one half given.
MV = V([(0, -.096, .128), (0, -.150, .060), (0, -.160, -.020), (0, -.140, -.112), (0, -.092, -.162),
        (.056, -.072, .126), (.094, -.036, .078), (.105, -.022, -.008), (.072, -.038, -.094), (.018, -.074, -.158),
        (.052, -.124, .062), (.069, -.104, -.026), (.028, -.116, -.110)]).reshape(-1, 3)
MF = [(0, 5, 10, 1), (5, 6, 10), (1, 10, 11, 2), (10, 6, 7, 11), (2, 11, 12, 3), (11, 7, 8, 12), (12, 8, 9), (3, 12, 9, 4)]
rim = [0, 5, 6, 7, 8, 9, 4]
back = MV[rim] * (.95, 1, .95) + (0, .030, 0)
hv = np.vstack([MV, back])
hf = MF + [(rim[i + 1], rim[i], 13 + i, 14 + i) for i in range(6)]
mir = {i: (i if abs(hv[i][0]) < 1e-6 else len(hv) + k) for k, i in enumerate(range(len(hv)))}
av = np.vstack([hv, hv * (-1, 1, 1)])
mask = Geo(av, hf + [tuple(mir[i] for i in f[::-1]) for f in hf], sharp=5)
used = np.unique([i for f in mask.f for i in f])
mask = Geo(av[used], [[int(np.searchsorted(used, i)) for i in f] for f in mask.f], sharp=5)
if (mask.normals()[:, 1] * (mask.v[:, 1] < -.1)).sum() > 0:
    mask.f = [f[::-1] for f in mask.f]
mask.bevel(.004, 1, 6)
mask.grad(*STEEL, 'z', -.17, .10).tint('#5a68a0', lambda v, n: .55 * smoothstep(np.abs(n[:, 0]), .45, .95)).tint('#ffffff', lambda v, n: .5 * smoothstep(n[:, 2], .2, .6))
mask.use('bone').surface('metal', .8, .5)
hd(mask.copy())
MK = front_of(mask)
MK.h = .003
# The eye column: a black slot with a steel bezel and five lit segments, the third the largest.
ES = -1                                  # the side the eyes are on: the battle camera sees the front from its right
slot = [(ES * x, z) for x, z in ((.027, .062), (.066, .076), (.077, .040), (.079, .0), (.070, -.058), (.046, -.106), (.031, -.100), (.031, -.040), (.024, .015))]
hd(panel(MK, slot, .0035, .0015, .004, col=(CUT, '#11152a'), edge='#1c2340', surf=('smooth', 1, 1), seg=.014, c=(ES * .050, -.005)),
   line(MK, slot, .0040, .0085, GUN, .001, True, seg=.012))


def eye(S, x, z, w, h, ax=1.0, az=1.0, off=0.0):
    """One lit segment: a slanted lozenge with a white-hot core."""
    sk = .0045
    q = [(x + ES * a * ax, z + b * az) for a, b in ((-w, -h * .55 - sk), (w * .75, -h + sk), (w, h * .55 + sk), (-w * .75, h - sk))]
    q2 = [(x + (a - x) * .55, z + (b - z) * .42) for a, b in q]
    hd(panel(S, q, .0085 + off, .0025, .0, col=('#ff1f9c', '#ff5cbb'), edge='#ff9ad6', mat=MG, surf=None, seg=.02, inner=0),
       panel(S, q2, .0105 + off, .001, .0, col=('#ffd9f0', '#ffffff'), edge='#ffffff', mat=MG, surf=None, seg=.02, inner=0))


for x, z, w, h in ((.0480, .044, .0165, .0100), (.0515, .012, .0205, .0145), (.0510, -.025, .0165, .0105), (.0465, -.055, .0130, .0085), (.0405, -.081, .0090, .0065)):
    eye(MK, ES * x, z, w, h)
    for sx in (-1, 1):                   # small lashes of the bezel
        hd(line(MK, [(ES * (x + sx * w * 1.10), z - h * .5), (ES * (x + sx * w * 1.26), z - h * .3)], .0022, .003, CHROME, .004, seg=1))
# Blank half: one thin sensor cut, etched signs, panel seams.
hd(line(MK, [(.022, .012), (.040, .020), (.068, .044)], .0060, .0025, CUT, .001, seg=.008), line(MK, [(.026, .0138), (.040, .020), (.064, .0405)], .0034, .0042, ICE, .001, mat=CY, seg=.008))
hd(line(MK, [(0, .048), (0, -.020), (0, -.108)], .0020, .0010, CUT, .0010, seg=.012))
for q in LEFT_RIGHT:
    hd(line(MK, [(q * .004, -.078), (q * .022, -.094), (q * .050, -.090), (q * .066, -.070)], .0020, .001, CUT, .0004, seg=.01))
hd(line(MK, [(.072, -.012), (.050, -.030), (.048, -.066), (.030, -.084)], .0020, .001, CUT, .0004, seg=.01), line(MK, [(.012, .040), (.018, -.004), (.012, -.050)], .0020, .001, CUT, .0010, seg=.01),
   glyphs(MK, .022, -.056, .013, '417', mat='metal', col='#39457a', off=.0008, w=.0014, vert=True),
   [line(MK, [(.056 - .0042 * i, -.020 - .001 * i), (.056 - .0042 * i, -.034 - .0005 * i)], .0010 + .0007 * (i % 3 == 0), .001, '#39457a', .0004, seg=.02) for i in range(6)],
   bolts(MK, [(.080, .050), (.082, -.016), (.062, -.076), (-.084, .040), (-.086, -.016), (-.064, -.090), (.016, -.128), (-.016, -.128)], .0036, .0, col=('#39457a', '#c9d6f8')))
# Chin block, jaw guards and breather hoses.
hd(hull([(.030, -.088, -.146), (.038, -.050, -.140), (.020, -.074, -.176), (.022, -.036, -.170), (.050, .0, -.130), (.026, -.090, -.128)], .003, GUN, 'metal', ('metal', 1, .6), True))
JG = lambda pts, h, **kw: panel(Face(lambda u, v: np.stack([.092 - 1.6 * np.clip(-.005 - v, 0, 1) ** 1.6 + .10 * u, u, v], -1), ref=lambda P, u, v: np.broadcast_to(V(1, 0, 0), P.shape), h=.004), pts, h, **kw)
hd2(JG([(-.060, -.020), (-.052, .070), (.0, .086), (.052, .060), (.070, -.010), (.050, -.070), (.004, -.118), (-.044, -.128), (-.056, -.080)], .012, ch=.005, col=CARB, groove=(.010, .003, .003), c=(0, -.02)))
JF = Face(lambda u, v: np.stack([.104 - 1.6 * np.clip(-.005 - v, 0, 1) ** 1.6 + .10 * u, u, v], -1), ref=lambda P, u, v: np.broadcast_to(V(1, 0, 0), P.shape), h=.004)
hd2(vent(JF, -.020, -.076, .036, .030, 4, .0005, .004), neon(JF, [(-.046, -.014), (-.040, .052), (-.004, .070)], .0036, HOT, MG), bolts(JF, [(.044, .046), (.040, -.052), (-.044, -.106)], .0045))
hd2(cable([(.066, -.052, -.106), (.088, -.040, -.140), (.082, .020, -.156), (.060, .070, -.120)], .0085, RUB, 6, 4, bands=6), cable([(.030, -.060, -.166), (.060, -.040, -.176), (.066, .020, -.168), (.040, .075, -.130)], .007, ('#0b3c4a', '#2ba9b8'), 6, 4))
# Cranium: overlapping lames swept from the brow to the hair socket.
CR = rod([(0, -.085, .045), (0, -.02, .048), (0, .07, .048), (0, .150, .056)], [(.076, .078), (.094, .096), (.092, .094), (.058, .058)], UP)
cr = tube([(0, -.045, .046), (0, .0, .042), (0, .07, .042), (0, .155, .052)], [(.070, .068), (.092, .090), (.088, .086), (.050, .050)], 16, 3)
hd(cr.grad(*CARB2, 'z').use('bone').surface('weave', 1.7, .7), hull([(.070, .0, -.02), (.060, .100, -.02), (.044, .110, -.100), (.050, .02, -.120), (.030, .130, -.02), (.030, .120, -.07)], .004, CARB2, sym=True))
hd(panel(CR, [(-9, -.06), (-13, .22), (-11, .60), (-7, 1.0), (7, 1.0), (11, .60), (13, .22), (9, -.06)], .026, .007, col=CARB, groove=(.006, .003, .002)), neon(CR, [(0, .02), (0, .34)], .0035, HOT, MG, .026), neon(CR, [(0, .46), (0, .90)], .0035, ICE, CY, .026))
for i in range(4):
    a, b = -.04 + .235 * i, .31 + .235 * i
    hd2(panel(CR, [(17, a + .06), (15, b - .02), (34, b + .03), (58, b - .03), (74, b - .12), (70, a + .02), (48, a - .02)], .018 - .002 * i, .005, col=CARB if i % 2 == 0 else CARB2, inner=1),
        line(CR, [(24, a + .10), (24, b - .10), (40, b - .05), (60, b - .10)], .0020, .001, CUT, .0182 - .002 * i), bolts(CR, [(63, b - .12)], .0042, .018 - .002 * i))
    if i < 3:
        hd2(neon(CR, [(44, a + .06), (62, a + .09)], .0030, ICE, CY, .0175 - .002 * i))
hd2(panel(CR, [(80, -.02), (78, .20), (92, .34), (118, .30), (122, .04), (100, -.06)], .012, .004, col=GUN, mat='metal', surf=('metal', 1, .6)),
    panel(CR, [(82, .62), (80, .94), (128, .92), (136, .60), (110, .52)], .012, .004, col=CARB), vent(CR, 106, .74, .036, .040, 4, .012))
# Brow: a pointed visor that overhangs the mask, in two halves.
BR = [(0, -.186, .034), (0, -.160, .088), (0, -.112, .134), (.060, -.144, .078), (.116, -.030, .126), (.106, -.018, .152), (.052, -.092, .144), (0, -.13, .044), (.096, -.028, .100)]
hd2(hull(BR, .004, ('#242b45', '#66759f'), 'metal', ('metal', 1, .6), axis='z'))
BF = front_of(merge([hull(BR, .004, sym=True)]))
for q in LEFT_RIGHT:
    hd(neon(BF, [(q * .010, .056), (q * .054, .090), (q * .094, .119)], .0030, HOT, MG, .0005, seg=.014), line(BF, [(q * .010, .096), (q * .046, .120), (q * .080, .132)], .0020, .001, CUT, .0008, seg=.014),
       bolts(BF, [(q * .026, .098), (q * .068, .118)], .0036, .0))
eye(BF, ES * .050, .104, .0150, .0085)
# The row of eyes runs on over the crown, in its own black channel.
cs = [(ES * a, b) for a, b in ((22, .10), (46, .12), (48, .34), (42, .62), (34, .72), (25, .60), (22, .34))]
hd(panel(CR, cs, .0235, .003, .012, col=(CUT, '#11152a'), edge='#2a3257', surf=('smooth', 1, 1), seg=.02), line(CR, cs, .0042, .0060, GUN, .0225, True, seg=.02))
for u, v, w, h in ((35, .215, .0175, .0125), (35.5, .345, .0150, .0105), (34.5, .460, .0125, .0085), (32.5, .555, .0095, .0065)):
    eye(CR, ES * u, v, w, h, 1 / CR.ku, 1 / CR.kv, .0215)
# Cheek blades beside the chin.
hd2(slab([(-.010, .0), (.012, .004), (.016, .040), (.004, .092), (-.012, .050)], .008, ch=.003, col=CHROME, mat='metal', surf=('metal', 1, .6), inner=0).rot(0, 0, 90).rot(28, 0, 0).move(.090, -.050, -.100))
# Sensor hubs and the swept blades.
hd2(turned([(.0, 0), (.040, 0), (.040, .010), (.034, .016), (.028, .016), (.026, .010), (.020, .010), (.018, .020), (.010, .024), (0, .024)], 16, GUN, axis='x').move(.098, .030, -.004),
    ringx(.0225, .0038, 'x', (.110, .030, -.004), 16, 5, HOT, MG), studs(np.array([(.114, .030 + .031 * math.cos(a), -.004 + .031 * math.sin(a)) for a in np.arange(6) * math.pi / 3]), np.tile(V(1, 0, 0), (6, 1)), .0038), studs(V(.122, .030, -.004), V(1, 0, 0), .007, ICE, mat=CY))
ORI = HC + V(.108, .040, .006)


def ear(L, w, d, at, mat, col, face=(1, -.25, .15)):
    o = [(-w * .42, -.012), (w * .40, -.012), (w * .58, L * .22), (w * .40, L * .42), (w * .30, L * .44), (w * .20, L * .72), (0, L), (-w * .16, L * .66), (-w * .30, L * .40), (-w * .55, L * .24)]
    return aimed([slab(o, .013, ch=.004, col=(CARB[0], '#5a6896'), groove=(.007, .003, .002), inner=0, c=(0, L * .34)),
                  line(FLAT, [(w * .57, L * .22), (w * .40, L * .42), (w * .30, L * .445), (w * .20, L * .72), (0, L * .985)], .0052, .004, col, .002, mat=mat, seg=.05),
                  line(FLAT, [(w * .57, L * .22), (w * .40, L * .42), (w * .30, L * .445), (w * .20, L * .72), (0, L * .985)], .0052, .004, col, .002, mat=mat, seg=.05).rot(0, 0, 180).scale(-1, 1, 1),
                  line(FLAT, [(-w * .10, L * .10), (-w * .10, L * .30), (w * .06, L * .40)], .0030, .002, CUT, .0065, seg=.05), studs(V((0, -.006, L * .06)), V((0, -1, 0)), .007)], at, d, face)


put('ear.L', ear(.45, .078, unit((.26, .78, .58)), ORI, MG, HOT), ear(.30, .056, unit((.34, .95, .10)), ORI + V(.006, .004, -.012), CY, ICE), ear(.20, .040, unit((.30, .85, -.38)), ORI + V(.004, 0, -.020), MG, HOT),
    cable([ORI + V(.012, 0, .01), ORI + V(.055, .06, .10), ORI + V(.085, .13, .21)], .0042, GUN, 5, 3), ball(.0085, 8, 6).move(*(ORI + V(.087, .135, .217))).paint(ICE[1]).use(CY), mirror=True)
# Hair socket.
HR, HD_ = V(0, .150, 2.236), unit((0, .95, .26))
put('head', turned([(0, -.03), (.050, -.03), (.054, -.018), (.054, .002), (.046, .012), (.046, .022), (.050, .028), (.050, .040), (.040, .050), (.036, .046), (0, .046)], 18, GUN).aim(HR, HD_, UP),
    ringx(.0475, .0045, HD_, HR + HD_ * .017, 20, 5, HOT, MG), ringx(.046, .005, HD_, HR + HD_ * .044, 20, 5),
    studs(np.array([HR + HD_ * -.008 + .055 * (math.cos(a) * V(1, 0, 0) + math.sin(a) * np.cross(HD_, V(1, 0, 0))) for a in np.arange(8) * math.pi / 4]),
          np.array([math.cos(a) * V(1, 0, 0) + math.sin(a) * np.cross(HD_, V(1, 0, 0)) for a in np.arange(8) * math.pi / 4]), .006))

# ================================================================ fibre-optic hair: three chains

H0 = [(0, .17, 2.243), (0, .34, 2.295), (0, .52, 2.275), (0, .67, 2.165), (0, .78, 2.000), (0, .85, 1.815), (0, .89, 1.62), (0, .92, 1.42)]
H1 = [(.026, .17, 2.236), (.070, .34, 2.262), (.120, .50, 2.200), (.160, .63, 2.065), (.190, .72, 1.890), (.210, .78, 1.69)]
HAIR = [m.chain('hair', H0, 'head'), m.chain('hal', H1, 'head'), m.chain('har', [(-x, y, z) for x, y, z in H1], 'head')]
HPTS = [V(H0).reshape(-1, 3), V(H1).reshape(-1, 3), V(H1).reshape(-1, 3) * (-1, 1, 1)]
for c, (bones, pts, n) in enumerate(zip(HAIR, HPTS, (15, 8, 8))):
    cur = spline(pts, 6)
    tt = np.linspace(0, 1, len(cur))
    T = unit(np.gradient(cur, axis=0).sum(0))
    for i in range(n):
        a, rr = 2.4 * i, math.sqrt((i + .5) / n)
        L = rnd.uniform(.72, 1.0) if i else 1.0
        s = np.linspace(0, L, 11)
        P = np.stack([np.interp(s, tt, cur[:, k]) for k in range(3)], 1)
        D = np.stack([np.interp(s, tt, np.gradient(cur, axis=0)[:, k]) for k in range(3)], 1)
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        X = np.tile(V(1, 0, 0), (11, 1))
        X -= D * (X * D).sum(1, keepdims=True)
        X /= np.linalg.norm(X, axis=1, keepdims=True)
        Y = np.cross(D, X)
        spread = np.interp(s, [0, .1, .16, .22, .5, .8, 1], [.026, .021, .018, .024, .055, .070, .080]) * rr * (1 if c == 0 else .8)
        w = a + .9 * s * (1 if i % 2 else -1)
        P = P + X * (spread * np.cos(w))[:, None] + Y * (spread * np.sin(w))[:, None]
        lit = i % 5 == 2
        mg = (i + c) % 3 != 1
        r = .0062 if lit else .0095
        k = 9
        if lit:
            g = tube(P, [r] * 9 + [r, 0], 5, 2, 'flat', sharp=180).use(MG if mg else CY)
            g.col[:, :3] = mix(*(HOT if mg else ICE), smoothstep(g.p0[:, 2], 0, g.p0[:, 2].max()))
            put(None, g, bones=bones, power=6)
            continue
        g = tube(P[:k + 1], np.linspace(r, r * .75, k + 1), 6, 2, 'flat', sharp=180).use('bone').surface('smooth')
        t = g.p0[:, 2] / g.p0[:, 2].max()
        c0, c1 = (CARB[0], '#3b4a7c') if i % 2 else ('#07303f', '#1c8c9c')
        g.col[:, :3] = mix(c0, c1, smoothstep(t, .1, .9)) * (.65 + .5 * smoothstep(g.normals()[:, 2], -.5, .8))[:, None]
        g.tint('#c2d0f5', (np.abs(t - .90) < .035) * .9)
        put(None, g, bones=bones, power=6)
        e = tube([P[k], (P[k] + P[k + 1]) / 2, P[k + 1]], [r * .78, r * 1.15, 0], 6, 2, 'flat', sharp=180).use(MG if mg else CY)
        e.col[:, :3] = mix(*(HOT if mg else ICE), smoothstep(e.p0[:, 2], 0, e.p0[:, 2].max()))
        put(None, e, bones=bones, power=6)
for j, r in ((1, .030), (3, .066)):                       # binders
    d = unit(HPTS[0][j] - HPTS[0][j - 1])
    o = HPTS[0][j] - d * .015
    put(HAIR[0][j], turned([(r * .80, -.022), (r * 1.05, -.022), (r * 1.2, -.012), (r * 1.2, .012), (r * 1.05, .022), (r * .80, .022)], 16, GUN).aim(o, d, UP), ringx(r * 1.2, .0045, d, o, 18, 5, ICE if j > 1 else HOT, CY if j > 1 else MG))

# ================================================================ half-cloak with a high collar

AN = spline([(.172, -.108, 1.868), (.240, -.070, 1.892), (.285, .020, 1.898), (.205, .118, 1.885), (.105, .158, 1.872), (.005, .158, 1.858)], 8)
HE = spline([(.380, -.190, 0), (.520, -.120, 0), (.590, .110, 0), (.480, .400, 0), (.260, .540, 0), (.010, .520, 0)], 8)
CL = lambda s: np.interp(s, [0, .15, .4, .7, 1], [.70, .86, 1.04, 1.18, 1.10])
NC, NB = 6, 4


def cloak_pt(s, v):
    s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
    t = np.linspace(0, 1, len(AN))
    A_ = np.stack([np.interp(s, t, AN[:, k]) for k in range(3)], -1)
    B_ = np.stack([np.interp(s, t, HE[:, k]) for k in range(2)], -1)
    w = (v ** .8)[..., None]
    p = np.empty(s.shape + (3,))
    p[..., :2] = A_[..., :2] * (1 - w) + B_ * w
    p[..., 2] = A_[..., 2] - CL(s) * (v - .06 * np.sin(np.pi * np.clip(v * 3, 0, 1)))
    return p


CLOAK = [m.chain(f'cl{c}', cloak_pt(c / (NC - 1), np.linspace(0, 1, NB + 1)), 'chest') for c in range(NC)]
CLB = [b for c in CLOAK for b in c]
nu, nv = 61, 22
SU = np.linspace(0, 1, nu)
cut = np.zeros(nu)
for c0, wd, dp in ((3, 3, .22), (9, 3, .10), (14, 4, .30), (20, 3, .13), (25, 5, .36), (32, 3, .16), (37, 4, .28), (43, 3, .11), (48, 5, .38), (54, 3, .18), (59, 3, .25)):
    cut = np.maximum(cut, dp * np.clip(1 - np.abs(np.arange(nu) - c0) / wd, 0, 1) ** .8)
cut += rnd.uniform(0, .04, nu)


def cloak_fn(u, v):
    u, v = np.clip(u, 0, 1), np.clip(v, 0, 1.05) * (1 - np.interp(u, SU, cut))
    p = cloak_pt(u, v)
    ph = u * 26 + 1.1 * np.sin(u * 7)
    out = p - (0, .02, 0)
    out[..., 2] = 0
    out /= np.linalg.norm(out, axis=-1, keepdims=True) + 1e-9
    calm = 1 - .72 * smoothstep(np.abs(u - .74), .20, .12) * smoothstep(v, .75, .6)      # the marked field hangs flat
    return p + out * (np.sin(ph) * (.006 + .040 * smoothstep(v, .05, .8)) * calm)[..., None]


U_, V_ = np.meshgrid(SU, np.linspace(0, 1, nv), indexing='ij')
Pc = cloak_fn(U_, V_)
hole = lambda i, j: any(abs(i - a) + 1.5 * abs(j - b) < r for a, b, r in ((11, 17, 2.1), (29, 18, 1.8), (41, 16, 2.3), (53, 17, 1.6), (34, 14, 1.1)))
cf = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1) if not hole(i, j)]
cloth = Geo(Pc.reshape(-1, 3), cf, sharp=180)
fold = np.sin(U_ * 26 + 1.1 * np.sin(U_ * 7)).ravel()
dn = V_.ravel()
CIN = Face(cloak_fn, .85, 1.0, lambda P, u, v: -(P - (0, .02, 0)) * (1, 1, 0), h=.012)
COUT = Face(cloak_fn, .85, 1.0, lambda P, u, v: (P - (0, .02, 0)) * (1, 1, 0), h=.012)
N_in = CIN.pn(U_, V_)[1].reshape(-1, 3)
if (cloth.normals() * N_in).sum() > 0:
    cloth.f = [q[::-1] for q in cloth.f]
lin = cloth.copy()
cloth.paint('#20284a').tint('#4a5a92', .65 * smoothstep(fold, .1, 1)).tint('#0f1428', .75 * smoothstep(-fold, .1, 1)).tint('#5c1547', .55 * smoothstep(dn, .72, 1))
lin.f = [q[::-1] for q in lin.f]
lin.v += N_in * .009
lin.paint('#0c5668').tint('#19a0b0', .6 * smoothstep(-fold, .1, 1)).tint('#08303e', .7 * smoothstep(fold, .1, 1)).tint('#a01763', .6 * smoothstep(dn, .66, 1))
for g in (cloth, lin):
    put(None, g.use('cloth').surface('weave', 1.3, .8), bones=CLB, power=5)
# Close the gap between cloth and lining along the hem and sides.
ei = [(i, nv - 1) for i in range(nu)]
for path_ in ([(0, j) for j in range(nv)] + ei + [(nu - 1, j) for j in range(nv - 1, -1, -1)],):
    a = np.array([Pc[i, j] for i, j in path_])
    b = a + np.array([N_in.reshape(nu, nv, 3)[i, j] for i, j in path_]) * .009
    n = len(a)
    hem = Geo(np.vstack([a, b]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], sharp=180)
    put(None, hem.paint('#ff4db2').use(MG), bones=CLB, power=5)
circ = dict(bones=CLB, power=5)
for i in range(15):                      # traces of the lining: down, jog, down, pad
    u = .035 + .93 * i / 14
    d1, d2, d3 = rnd.uniform(.10, .30), rnd.uniform(.12, .28), rnd.uniform(.08, .2)
    j1, j2 = rnd.choice([-1, 1]) * rnd.uniform(.018, .040), rnd.choice([-1, 1]) * rnd.uniform(.015, .035)
    end = min(.93, d1 + d2 + d3 + .28 + rnd.uniform(0, .12))
    u1, u2 = np.clip([u + j1, u + j1 + j2], .02, .98)
    mg = i % 3 != 1
    pts = [(u, .03), (u, d1), (u1, d1 + abs(j1)), (u1, d1 + d2 + .1), (u2, d1 + d2 + .1 + abs(j2)), (u2, end)]
    C_, M_ = (HOT, MG) if mg else (ICE, CY)
    put(None, line(CIN, pts, .0046, .004, C_, .0105, mat=M_, seg=.045), bolts(CIN, [(u2, end), (u1, d1 + d2 * .5)], .0125, .010, col=C_, mat=M_), **circ)
    if i % 2:
        put(None, line(CIN, [(u1, d1 + d2 * .5), (np.clip(u1 + .03, 0, .98), d1 + d2 * .5 + .035), (np.clip(u1 + .03, 0, .98), min(d1 + d2 * .5 + .20, .9))], .0032, .004, (ICE, HOT)[mg % 2 == 0], .0105, mat=CY if mg else MG, seg=.045), **circ)
for v, w_, c_ in ((.035, .010, GUN), (.075, .0035, ('#0fa5b8', '#8ef4ff'))):      # trim on the outside
    put(None, line(COUT, [(u, v) for u in np.linspace(.01, .99, 24)], w_, .006, c_, .002, mat='metal' if w_ > .005 else CY, seg=.04), **circ)
for u in (.02, .98):
    put(None, line(COUT, [(u, .06), (u, .84)], .0065, .005, GUN, .002, seg=.04), **circ)
for i in range(17):
    u = .05 + .9 * i / 16
    put(None, line(COUT, [(u, .10), (u, .125)], .0026, .002, '#8fa3e0', .002, mat='cloth', seg=.05), **circ)
EM = lambda x, y: (.735 + x / .85, .44 + y)
for i, (y, w, hh) in enumerate(((.150, .070, .021), (.068, .088, .031), (-.024, .070, .022), (-.094, .052, .017), (-.150, .034, .012))):      # sign on the back: the wearer's own row of eyes
    q = [EM(-w, y - hh * .55 - .014), EM(w * .8, y - hh + .014), EM(w, y + hh * .55 + .014), EM(-w * .8, y + hh - .014)]
    put(None, panel(COUT, q, .007, .003, .002, col=HOT, edge='#ffc4ea', mat=MG, surf=None, inner=0), **circ)
for sx in (-1, 1):
    put(None, line(COUT, [EM(sx * .060, .235), EM(sx * .125, .195), EM(sx * .125, .050), EM(sx * .105, .020), EM(sx * .105, -.110), EM(sx * .045, -.215)], .0058, .005, ('#0fa5b8', '#8ef4ff'), .004, mat=CY, seg=.05), **circ)
# Mantle: two rows of small overlapping plates below the shoulder seam.
for r_, (n_, v0_, L_, w_) in enumerate(((11, .205, .125, .052), (12, .115, .130, .050))):
    for i in range(n_):
        u = (i + .5) / n_
        a = w_ / .85
        put(None, panel(COUT, [(u - a, v0_ - L_ * .45), (u - a * .92, v0_ + L_ * .28), (u, v0_ + L_ * .62), (u + a * .92, v0_ + L_ * .28), (u + a, v0_ - L_ * .45)], .010 + .008 * r_, .004, .004, col=(CARB2, CARB)[r_], inner=0),
            line(COUT, [(u - a * .5, v0_ + L_ * .22), (u, v0_ + L_ * .40), (u + a * .5, v0_ + L_ * .22)], .0028, .003, ICE if r_ else HOT, .010 + .008 * r_, mat=CY if r_ else MG, seg=.05), **circ)
# Traces and a net of cells woven into the lower half.
for u, v0_, v1_, j, mg in ((.40, .34, .74, .035, 0), (.47, .34, .62, -.03, 1), (.33, .36, .66, .03, 1), (.93, .34, .78, .02, 0), (.12, .32, .60, .025, 0), (.20, .34, .56, -.02, 1)):
    vm = (v0_ + v1_) / 2
    put(None, line(COUT, [(u, v0_), (u, vm), (u + j, vm + abs(j)), (u + j, v1_)], .0034, .003, HOT if mg else ICE, .002, mat=MG if mg else CY, seg=.06), bolts(COUT, [(u + j, v1_), (u, v0_)], .0095, .002, col=HOT if mg else ICE, mat=MG if mg else CY), **circ)
for i in range(9):
    for j in range(3):
        u, v = .06 + .108 * i + (.054 if j % 2 else 0), .60 + .075 * j
        if u < .97 and abs(u - .735) > .10 and rnd.uniform() > .15:
            put(None, line(COUT, [(u + .040 * math.cos(a), v + .034 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + .52], .0026, .003, ('#2c3763', '#5266a8'), .002, True, mat='cloth', seg=.07), **circ)
for u0 in (.26, .44, .80):               # seams with stitches
    put(None, line(COUT, [(u0, .08), (u0 + .012, .45), (u0, .80)], .0036, .003, '#0b0f20', .002, mat='cloth', seg=.06), **circ)
for i in range(44):                      # the torn hem breaks up into pixels
    u, v = rnd.uniform(.02, .98), 1 + rnd.uniform(.0, .09) ** 1.0
    p = cloak_pt(u, (1 - np.interp(u, SU, cut)) * 1.0) + V(rnd.uniform(-.015, .015), rnd.uniform(-.015, .015), -rnd.uniform(.008, .085))
    s_ = rnd.uniform(.006, .0135) * (1.1 - (v - 1) * 4)
    put(None, block(s_ * 2, 1, 0).rot(0, 0, 28).move(*p).paint(('#19c8ec', '#ff2fa8', '#ff7cc9')[i % 3]).use(MG if i % 3 else CY), **circ)

# Collar: a tall flared band on three stays, plus the shoulder clasp.
KA = spline([(.095, -.112, 1.868), (.150, -.060, 1.905), (.148, .030, 1.925), (.085, .098, 1.925), (-.010, .118, 1.915), (-.090, .092, 1.900)], 8)


def collar_fn(u, v):
    u = np.clip(u, 0, 1)
    t = np.linspace(0, 1, len(KA))
    a = np.stack([np.interp(u, t, KA[:, k]) for k in range(3)], -1)
    o = (a - (0, .01, 0)) * (1, 1, 0)
    o /= np.linalg.norm(o, axis=-1, keepdims=True)
    h = np.interp(u, [0, .12, .4, .7, 1], [.050, .085, .150, .215, .140])
    return a + o * (.012 + .115 * np.maximum(v, 0) ** 1.5 * h / .2)[..., None] + (h * v)[..., None] * V(0, .10, 1)


co = Face(collar_fn, .42, .19, lambda P, u, v: (P - (0, .01, 0)) * (1, 1, 0))
ci = Face(collar_fn, .42, .19, lambda P, u, v: -(P - (0, .01, 0)) * (1, 1, 0))
TOP = lambda u: np.interp(u, [0, .05, .22, .27, .50, .55, .78, .83, .97, 1], [.80, 1.0, .88, 1.04, .90, 1.05, .92, 1.05, .90, .72])
gu, gv = np.meshgrid(np.array([0, .025, .05, .09, .13, .175, .22, .27, .32, .38, .44, .50, .55, .61, .67, .73, .78, .83, .88, .925, .97, 1]), np.linspace(0, 1, 6), indexing='ij')
gp = [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1, i * 6 + j + 1) for i in range(21) for j in range(5)]
for S_, off, c0, c1 in ((co, .004, '#1a213e', '#46527f'), (ci, .004, '#0a4a5a', '#1b9fb0')):
    P_, N_ = S_.pn(gu, gv * TOP(gu))
    g = Geo((P_ + N_ * off).reshape(-1, 3), gp, mat='cloth', sharp=180)
    if (g.normals() * N_.reshape(-1, 3)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = mix(c0, c1, gv.ravel())
    put('chest', g.surface('weave', 1.3, .8))
uu = np.linspace(0, 1, 40)
P_, N_ = co.pn(uu, TOP(uu))
put('chest', ridge(P_, unit(V(.3, .2, 1)) * np.ones((40, 1)), .0075, .005, HOT, mat=MG), line(co, [(u, .10) for u in np.linspace(.01, .99, 12)], .007, .006, GUN, .005),
    line(co, [(u, TOP(u) - .14) for u in uu[1:-1]], .0030, .004, ('#39457a', '#93a4d2'), .005))
for i in range(9):
    u = .06 + .11 * i
    t_ = .72 if i % 2 else .52
    C_, M_ = ((HOT, MG), (ICE, CY))[i % 2]
    put('chest', line(ci, [(u, .06), (u, t_ * .5), (u + .022, t_ * .5 + .10), (u + .022, t_)], .0032, .004, C_, .0055, mat=M_), bolts(ci, [(u + .022, t_ + .03)], .0075, .0055, col=C_, mat=M_))
for u in (.245, .525, .805):
    put('chest', line(co, [(u, .0), (u, .5), (u, .96)], .0095, .010, CHROME, .004, taper=False), bolts(co, [(u, .12), (u, .78)], .0065, .013))
# Yoke plate over the left shoulder and the clasp in front.
YK = rod([(.150, .020, 1.850), (.215, .020, 1.850), (.290, .020, 1.838)], [(.070, .118), (.074, .116), (.062, .098)], UP)
put('chest', panel(YK, [(-96, .12), (-100, .60), (-60, .90), (0, 1.0), (60, .90), (100, .60), (96, .12), (50, -.05), (-50, -.05)], .012, .006, groove=(.012, .004, .003), c=(0, .45)),
    panel(YK, [(-52, .28), (-46, .62), (0, .74), (46, .62), (52, .28), (0, .14)], .021, .006, .01, col=CARB2, step=(.012, -.003)), neon(YK, [(-70, .30), (-66, .66), (-20, .86), (20, .86), (66, .66), (70, .30)], .0045, ICE, CY, .012),
    bolts(YK, [(-84, .30), (84, .30), (-78, .66), (78, .66), (0, .0)], .0065, .012))
P, N = V(.150, -.146, 1.822), unit((.35, -1, .15))
put('chest', aimed([panel(FLAT, hexr(.036, 6), .014, .006, .03, col=CHROME, mat='metal', surf=('metal', 1, .6)), panel(FLAT, hexr(.022, 6), .020, .005, .0, col=ICE, edge='#ffffff', mat=CY, surf=None), ], P, UP, N),
    cable([P + (.0, .01, 0), V(.06, -.150, 1.790), V(-.04, -.142, 1.808), V(-.128, -.112, 1.826)], .0085, CHROME, 6, 4, 'metal', 0),
    turned([(0, -.012), (.016, -.012), (.020, -.004), (.020, .006), (.014, .012), (0, .012)], 8, GUN, axis=unit((-.4, -1, .3))).move(-.130, -.112, 1.826))

# ================================================================ right pauldron: three angular lames and a fin

PR = rod([(-.170, .012, SHZ - .002), (-.255, .012, SHZ), (-.350, .012, SHZ - .012)], [(.082, .098), (.092, .106), (.070, .084)], UP)
f_ = lambda pts: pts
put('pad.R', panel(PR, [(-88, .52), (-70, .86), (-26, 1.10), (0, 1.32), (26, 1.10), (70, .86), (88, .52), (50, .40), (-50, .40)], .008, .006, col=CARB2, c=(0, .7)),
    panel(PR, [(-96, .24), (-78, .62), (-30, .84), (0, 1.02), (30, .84), (78, .62), (96, .24), (54, .10), (-54, .10)], .020, .007, groove=(.012, .004, .003), c=(0, .45)),
    panel(PR, [(-80, -.06), (-62, .34), (-22, .54), (0, .70), (22, .54), (62, .34), (80, -.06), (40, -.20), (-40, -.20)], .034, .009, step=(.015, -.004), c=(0, .15)),
    neon(PR, [(-74, .60), (-28, .80), (0, .96), (28, .80), (74, .60)], .0052, off=.0195), neon(PR, [(-66, .80), (-26, 1.02), (0, 1.22), (26, 1.02), (66, .80)], .0040, ICE, CY, .0078),
    bolts(PR, [(-82, .30), (82, .30), (-66, .02), (66, .02), (-76, .60), (76, .60)], .0065, .020), glyphs(PR, -14, .14, .030, '629', off=.0295, w=.0030, mat=MG, col=HOT))
fn = [(-.010, .060), (-.075, .085), (-.150, .150), (-.225, .250), (-.170, .235), (-.100, .180), (-.040, .150), (.015, .110)]
put('pad.R', each([slab([(x, z) for x, z in fn], .015, ch=.005, groove=(.010, .003, .003), c=(-.09, .135), inner=0),
                   line(FLAT, [(-.018, .072), (-.078, .098), (-.150, .162), (-.205, .235)], .005, .004, HOT, .0075, mat=MG, seg=.05), line(FLAT, [(-.018, .072), (-.078, .098), (-.150, .162), (-.205, .235)], .005, .004, HOT, .0075, mat=MG, seg=.05).rot(0, 0, 180).scale(-1, 1, 1)],
                  lambda g: g.rot(0, -8, 24).move(-.215, .010, SHZ + .022)))
# Left shoulder joint, mostly under the cloak.
put('pad.L', panel(rod([(.190, .012, SHZ), (.255, .012, SHZ), (.335, .012, SHZ - .01)], [(.066, .080), (.072, .084), (.056, .070)], UP), [(-80, .30), (-50, .84), (0, 1.0), (50, .84), (80, .30), (40, .05), (-40, .05)], .010, .006, c=(0, .5)))

# ================================================================ drone: a broken ring round one eye

DR = V(-.55, .42, 2.06)
m.bone('drone', DR, DR + (0, -.2, 0), 'root')
m.bone('dring', DR, DR + (0, -.12, 0), 'drone')
m.bone('dgim', DR, DR + (0, 0, .12), 'drone')
dr = lambda b, *p: put(b, each(p, lambda g: g.scale(1.22).move(*DR)))


def sector(R, a0, a1, sec, n, col=CARB, mat='bone', surf=('weave', 1.7, .7)):
    """Part of a ring round the Y axis; sec: closed [(outward, along y)...]."""
    t = np.radians(np.linspace(a0, a1, n))
    rows = [np.array([((R + x) * math.cos(a), y, (R + x) * math.sin(a)) for x, y in sec]) for a in t]
    g = forge._stitch(rows, True, 28)
    k = len(sec)
    c = np.tile([.0, .35, 1, 1, .35, .0, 0, 0][:k], n)
    g.col[:, :3] = rgb(col[0])
    g.col[:n * k, :3] = mix(*col, c)
    g.mat = mat
    return g.surface(*surf) if surf else g


OS = [(-.020, -.020), (.012, -.030), (.030, -.016), (.030, .016), (.012, .030), (-.020, .020), (-.028, .010), (-.028, -.010)]
for i in range(3):
    a = 120 * i + 30
    S2 = [(x * 1.25, y * 1.3) for x, y in OS]
    dr('dring', sector(.172, a - 46, a + 46, OS, 13, ('#1c2238', '#566394')), sector(.176, a - 22, a + 22, S2, 7, ('#141829', '#7482b0'), 'metal', ('metal', 1, .6)))
    for sd in (-1, 1):
        q = np.radians(np.linspace(a - 43, a + 43, 14))
        for k0, k1 in ((0, 5), (8, 14)):
            t = q[k0:k1]
            dr('dring', ridge(np.stack([.166 * np.cos(t), 0 * t + sd * .0265, .166 * np.sin(t)], 1), np.tile(unit((-.35, sd, 0)), (len(t), 1)) * (1, 1, 1), .0055, .004, HOT, mat=MG))
        dr('dring', studs(np.array([(.176 * math.cos(math.radians(a + e)), sd * .038, .176 * math.sin(math.radians(a + e))) for e in (-14, 0, 14)]), np.tile(V(0, sd, 0), (3, 1)), .0065))
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    dr('dring', slab([(-.026, .205), (.026, .205), (.016, .250), (.030, .275), (0, .345), (-.012, .262), (-.022, .240)], .014, ch=.004, col=CARB, inner=0).rot(0, 90 - a, 0),
       line(FLAT, [(.012, .225), (.018, .272), (0, .335)], .004, .003, ICE, .0065, mat=CY, seg=.05).rot(0, 90 - a, 0),
       ball((.012, .016, .012), 8, 6).move(.172 * math.cos(math.radians(a + 60)), 0, .172 * math.sin(math.radians(a + 60))).paint(ICE[1]).use(CY),
       cable([(.172 * math.cos(math.radians(a + e)), 0, .172 * math.sin(math.radians(a + e))) for e in (44, 52, 60, 68, 76)], .0065, CHROME, 5, 2, 'metal'))
dr('drone', ball((.066, .062, .066), 20, 12).grad(*CARB2, 'z').use('metal').surface('metal', 1, .6),
   turned([(.0, .030), (.056, .030), (.058, .044), (.052, .058), (.044, .062), (.040, .050), (0, .050)], 20, GUN).rot(90, 0, 0), ringx(.050, .0048, 'y', (0, -.061, 0), 22, 5),
   turned([(0, .051), (.039, .051)], 18, (CUT, '#1b2242'), 'metal').rot(90, 0, 0), ringx(.030, .0042, 'y', (0, -.053, 0), 18, 5, HOT, MG), ball((.017, .012, .017), 12, 8).move(0, -.054, 0).paint('#ffe6f6').use(MG),
   [line(FLAT, [(.021 * math.cos(a), .021 * math.sin(a)), (.027 * math.cos(a), .027 * math.sin(a))], .0022, .002, HOT, .053, mat=MG, seg=1) for a in np.arange(6) * math.pi / 3],
   turned([(0, .050), (.030, .050), (.036, .062), (.028, .078), (.022, .074), (0, .066)], 14, GUN).rot(-90, 0, 0), turned([(0, .0675), (.0205, .075)], 12, ICE, CY).rot(-90, 0, 0),
   studs(np.array([(.050 * math.cos(a), -.045, .050 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + .39]), np.array([unit((math.cos(a), -.4, math.sin(a))) for a in np.arange(8) * math.pi / 4 + .39]), .0055))
for a in (90, 210, 330):
    dr('drone', hull([(.060, y, z) for y in (-.012, .012) for z in (-.013, .013)] + [(.096, y, z) for y in (-.007, .007) for z in (-.007, .007)], .003, GUN, 'metal', None).rot(0, -a, 0))
GS = [(-.006, -.013), (.006, -.013), (.009, 0), (.006, .013), (-.006, .013), (-.009, 0)]
dr('dgim', sector(.106, 0, 360, GS, 41, CHROME, 'metal', ('metal', 1, .6)))
for a in range(0, 360, 30):
    t = math.radians(a)
    dr('dgim', studs(V((.1145 * math.cos(t), 0, .1145 * math.sin(t))), V((math.cos(t), 0, math.sin(t))), .0050, ICE if a % 90 else HOT, 4, CY if a % 90 else MG))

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
    hips=(.02, .12, -.375, 20, 0, -22), waist=(10, 0, -6), chest=(10, 2, -4), head=(-13, 0, 2), clav=(0, 8),
    hr=(-.72, .02, 1.34), pr=(-.5, .75, .45), sd=(-.86, .42, -.26), se=(-.60, -.72, -.62), flip=(0,),
    hl=(.27, -.78, 1.53), pl=(.75, .30, -.55), fd=(-.15, -1, .62), pn=(-.25, -.62, -1), curl=(8, 36, 13), gr=(66, 98),
    fl=(.27, -.47, 0, 0, 18), fr=(-.32, .42, 0, 10, -36), kl=(.45, -1, .1), kr=(-.85, -.65, .1),
    dr=(-.70, .26, 1.92, -50, 0, 10), spin=(0, 0), wb=(0,), ear=(0,), vis=(1, 1, 1))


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
    B.face('drone', quat(c['dr'][3:]), V(*c['dr'][:3]) - np.array(HEAD['drone']))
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


def bake(fn, L, loop=False, gust=lambda f: V(0, 0, 0)):
    """Solve every frame, run the soft parts, return the poses."""
    def wind(t, x, k):
        w = 2 * math.pi * t / (L if loop else 80.0)
        a = np.zeros_like(x)
        ph = x[..., 0] * 2.6 - x[..., 2] * 2.4
        a[..., 1] = k * (4.2 + 1.7 * np.sin(w + ph) + 1.0 * np.sin(2 * w + ph * 1.7))
        a[..., 0] = k * (1.5 + 1.2 * np.sin(w + 1.3 + x[..., 2] * 2))
        a[..., 2] = k * .9 * np.sin(2 * w + x[..., 1] * 3)
        return a + gust(t) * k
    body = [solve(fn(f), REF) for f in range(L + 1)]
    soft = {'cloak': Soft(CLOAK, 'chest', lambda t, x: wind(t, x, 1.0) + V(2.6, 2.6, .6), (1, .02, .004, 0), hit=('torso', 'ual', 'fal', 'tl', 'sl', 'tr', 'sr'))}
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
    c['head'] = c['head'] + (0, 9 * j, 13 * j)
    c['ear'] = np.array((7 * max(0, math.sin(2 * w - 1)) ** 6 - 16 * abs(j),))
    c['chest'] = c['chest'] + (0, 3 * j, 4 * j)
    c['hl'] = c['hl'] + (.02 * j, 0, -.03 * j)
    return c


idle = bake(controls({}, IDLE, breathe), IDLE, True)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in BODY if b != 'root'})
FI = sorted(set(range(0, IDLE + 1, 4)) | {56, 57, 58, 59, 60, 61, 62, 63})
m.clip('idle', IDLE, keys_of(idle, FI), loop=True)
WIP = '--wip' in sys.argv
if WIP:
    m.clip('attack', 10, {}, hit=5)
    m.clip('defend', 10, {}, guard=(3, 6))
    print(sorted(LINES.items(), key=lambda q: -q[1])[:45])
    m.finish(ao=0 if '--ao' not in sys.argv else .5)
    sys.exit()

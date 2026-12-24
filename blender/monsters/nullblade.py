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
import bmesh
import forge
from forge import *

m = Monster('nullblade', 'Nullblade, Ghost Protocol', deck='Tech', attribute='DARK', type='Cyborg', level=6,
            atk=2500, defense=1700, accent='#ff2fa8', range='melee',
            lore='The city deleted its name, its face and the order that sent it. The blade still remembers all three, '
                 'and by the time an alarm sounds it is already standing behind you.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
rnd = np.random.RandomState(11)
CARB, CARB2 = ('#1c2238', '#46527a'), ('#141829', '#333c5e')
SUIT = ('#07303f', '#157a8a')
GUN = ('#262d45', '#6c789e')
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


def put(bone, *parts, mirror=False, bones=None, power=4):
    """Attach nested lists of parts; those that share a material are joined first."""
    gs, seen = flat_list(parts), {}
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


def path_on(S, pts, closed=False, seg=.02):
    p = np.asarray(pts, float) * (S.ku, S.kv)
    if closed:
        p = np.vstack([p, p[:1]])
    out = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / seg)))
        out += [a + (b - a) * (j + 1) / n for j in range(n)]
    q = np.array(out[:-1] if closed else out) / (S.ku, S.kv)
    return S.pn(q[:, 0], q[:, 1])


def line(S, pts, w=.0035, h=.004, col=CUT, off=0.0, closed=False, mat='metal', seg=.02, taper=False):
    P, N = path_on(S, pts, closed, seg)
    return ridge(P + N * off, N, w, h, col, closed, taper, mat)


def neon(S, pts, w=.005, col=HOT, mat=MG, off=0.0, closed=False, seg=.02):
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
    sl = slant / S.ku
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
    bits += [ball((.088, .050, .062), 14, 10).move(q * .078, -.072, 1.715),
             tube([(q * .162, .045, 1.78), (q * .150, .048, 1.64), (q * .100, .035, 1.46)], [.045, .050, .025], 10, 4),
             tube([(q * .03, .035, 1.95), (q * .10, .028, 1.885), (q * .20, .012, 1.845)], [.038, .050, .056], 10, 4),
             ball((.088, .085, .095), 14, 10).move(q * .078, .070, 1.17),
             tube([(q * .105, .015, 1.22), (q * .120, .0, 1.08), (q * .127, -.012, .92), (q * .128, -.018, .775)], [(.098, .104), (.094, .102), (.076, .082), (.050, .054)], 16, 5),
             tube([(q * .150, -.045, 1.12), (q * .162, -.055, 1.0), (q * .142, -.045, .84)], [.040, .050, .028], 10, 4),
             tube([(q * .085, -.060, 1.10), (q * .098, -.066, .96), (q * .112, -.055, .83)], [.034, .042, .026], 10, 4),
             tube([(q * .110, .070, 1.10), (q * .120, .062, .97), (q * .125, .035, .82)], [.042, .046, .024], 10, 4),
             tube([(q * .045, -.082, 1.60), (q * .045, -.074, 1.46), (q * .040, -.080, 1.32)], [.030, .028, .026], 8, 4)]
raw = fuse(bits, voxel=.014, smooth=5, tris=60000)
suit = raw.copy().decimate(7200)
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
                .003, CHROME, 'metal', ('metal', 1, .6), True)
    wing = [hull([(q * .018 * s, -.004, -.009), (q * .018 * s, -.004, .010), (q * .018 * s, -.026, 0), (q * .062 * s, .006, .022), (q * .060 * s, .012, .010), (q * .062 * s, -.004, .016)],
                 .002, GUN, 'metal', ('metal', 1, .6)) for q in LEFT_RIGHT]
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

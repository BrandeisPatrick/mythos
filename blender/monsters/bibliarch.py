"""Bibliarch, Keeper of Ten Thousand Pages: a floating librarian who is himself made of books and folded paper.

His torso is a bound book, so the player looks at its violet spine; the robe is rows of violet and ivory pages, the
wings are rows of paper cranes. Four arms are solved to hand targets in the world. The sign he writes appears stroke by stroke under the
quill. Cranes in flight flap by swapping two folded shapes, as in stop motion.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from forge import _flip

ACCENT = '#b57bff'
GLOW = 'glow:' + ACCENT
GOLD0, GOLD1, GOLD2 = '#b8741a', '#f2b632', '#ffe48a'
VIO0, VIO1, VIO2 = '#3c1a80', '#7a45c8', '#a77bea'
WAX0, WAX1, WAX2 = '#6d0a1c', '#c4182f', '#f0485a'       # crimson, kept for the seal alone
INK0, INK1, INK2 = '#160b2e', '#27144f', '#43287e'
PAGE0, PAGE1, PAGE2 = '#dcbf8c', '#f8e6c0', '#fffaec'
PORC0, PORC1 = '#e6d8d2', '#fffaf6'
WHITE, LIT = '#ffffff', '#ffe9c4'

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
TAU = 2 * math.pi


class Bibliarch(Monster):
    def add(s, geo, *a, **kw):
        if geo.surf is None:
            geo.surface('metal' if geo.mat == 'metal' else 'smooth', 1.5 if geo.mat == 'metal' else 1, .5)
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Bibliarch('bibliarch', 'Bibliarch, Keeper of Ten Thousand Pages', deck='Magician', attribute='LIGHT', type='Spellcaster',
              level=8, atk=2800, defense=2700, accent=ACCENT, range='ranged',
              lore='Every battle ever lost is entered in its pages, together with the date on which it will be lost again. '
                   'It has never been defeated, for it has not yet written that line.')


def put(g, wmap):
    """Add a part with its own weights: {bone: array}."""
    g = g.copy()
    g.w, g.fx = ('map', wmap, 0), g.mat == 'fx'
    m.parts.append(g)


# ---------------------------------------------------------------- shapes

def grid(P, us, vs, wrap=False, out=None):
    """Surface P(u, v) -> points, on a grid. out: a point inside; faces are turned away from it."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    U, V = np.meshgrid(us, vs, indexing='ij')
    p = np.asarray(P(U, V), float)
    n, k = len(us), len(vs)
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1)
         for i in range(n if wrap else n - 1) for j in range(k - 1)]
    g = Geo(p.reshape(-1, 3), f, sharp=50)
    g.uv = np.stack([U.ravel(), V.ravel()], 1)
    if out is not None:
        face(g, out)
    return g


def face(g, out):
    c = np.asarray(out, float)
    q = g.v[[list(x[:3]) for x in g.f]]
    if np.sum(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - c)) < 0:
        g.f = [x[::-1] for x in g.f]
    return g


def nrm(P, u, v, out, e=1e-3):
    a, b = P(u + e, v) - P(u - e, v), P(u, v + e) - P(u, v - e)
    n = np.cross(a, b)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n * np.where(np.sum(n * (P(u, v) - np.asarray(out, float)), -1, keepdims=True) < 0, -1, 1)


def tile(P, u0, u1, v0, v1, h, out, nu=6, nv=4, eu=.02, ev=.02, sink=.004):
    """An enamel tile that lies on P, raised by h, with a crisp shoulder."""
    us = np.concatenate([[u0, u0], np.linspace(u0 + eu, u1 - eu, nu), [u1, u1]])
    vs = np.concatenate([[v0, v0], np.linspace(v0 + ev, v1 - ev, nv), [v1, v1]])
    hu, hv = np.r_[-sink, h * .7, np.full(nu, h), h * .7, -sink], np.r_[-sink, h * .7, np.full(nv, h), h * .7, -sink]
    H = np.minimum(hu[:, None], hv[None, :])
    return grid(lambda U, V: P(U, V) + nrm(P, U, V, out) * H[..., None], us, vs, out=out)


def inlay(P, uv, r, out, sides=6, res=1, lift=0.0, **kw):
    """A round cord half sunk into P along the (u, v) path."""
    uv = spline(uv, res) if res > 1 else np.asarray(uv, float)
    p = P(uv[:, 0], uv[:, 1])
    if lift:
        p = p + nrm(P, uv[:, 0], uv[:, 1], out) * lift
    return tube(p, r, sides=sides, res=1, sharp=180, **kw)


def gold(g, lo=None, hi=None, a=GOLD0, b=GOLD2):
    """Three step gold from below to above."""
    z = g.v[:, 2]
    lo, hi = z.min() if lo is None else lo, z.max() if hi is None else hi
    t = np.clip((z - lo) / max(hi - lo, 1e-6), 0, 1)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(a, GOLD1, smoothstep(t * 2)), mix(GOLD1, b, smoothstep(t * 2 - 1)))
    return g.use('metal')


def join(gs):
    """Join many parts of one material in one go."""
    gs, v, f, c, p, n = [g for g in gs], [], [], [], [], 0
    for g in gs:
        v.append(g.v); c.append(g.col); p.append(g._p0())
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack(p), gs[0].surf
    return o


def lerp1(xs, ys):
    """Smooth profile through the points."""
    q = spline(np.stack([xs, ys], 1), 12)
    return lambda x: np.interp(x, q[:, 0], q[:, 1])


def see(g, col, al):
    g.col[:, :3], g.col[:, 3] = rgb(col) if isinstance(col, str) else col, al
    return g.use('fx', 180)


def flat(p, f, col, al):
    g = Geo(p, f, sharp=180)
    return see(g, col, al)


def annulus(rs, cols, als, n=64, a0=0, a1=360, y=0.0):
    """Flat rings in the upright plane, faded between radii."""
    t = np.radians(np.linspace(a0, a1, n + 1))
    v = np.vstack([np.stack([np.sin(t) * r, 0 * t + y, np.cos(t) * r], 1) for r in rs])
    g = Geo(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rs) - 1) for i in range(n)], sharp=180)
    g.col[:, :3] = np.vstack([np.tile(rgb(c), (n + 1, 1)) for c in cols])
    g.col[:, 3] = np.concatenate([np.broadcast_to(a, n + 1) for a in als])
    return g.use('fx')


def bar(p, q, w, col, al=1.0, y=0.0):
    p, q = A(*p), A(*q)
    s = unit(A(-(q - p)[1], (q - p)[0])) * w / 2
    return flat([(a[0], y, a[1]) for a in (p + s, p - s, q - s, q + s)], [(0, 1, 2, 3)], col, al)


def pchip(keys, f):
    """keys {frame: value or vector}: smooth, without overshoot."""
    fr = sorted(keys)
    y = np.array([np.atleast_1d(np.asarray(keys[q], float)) for q in fr])
    if len(fr) == 1 or f <= fr[0]:
        r = y[0]
    elif f >= fr[-1]:
        r = y[-1]
    else:
        x = np.array(fr, float)
        h = np.diff(x)
        d = np.diff(y, axis=0) / h[:, None]
        g = np.zeros_like(y)
        for i in range(1, len(x) - 1):
            a, b = d[i - 1], d[i]
            ok = a * b > 0
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            with np.errstate(divide='ignore', invalid='ignore'):
                g[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
        i = int(np.searchsorted(x, f, 'right')) - 1
        t = (f - x[i]) / h[i]
        r = ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * g[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * g[i + 1])
    return float(r[0]) if np.ndim(keys[fr[0]]) == 0 else r


# ---------------------------------------------------------------- skeleton

Q = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_quaternion()
rot = lambda q, v: A(*(q @ Vector(v)))
ROBE = [1.66, 1.30, .94, .58, .22]
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, 1.66), (0, 0, 1.80), 'root')
m.bone('chest', (0, 0, 1.80), (0, 0, 2.36), 'hips')
m.bone('neck', (0, .01, 2.40), (0, 0, 2.54), 'chest')
m.bone('head', (0, 0, 2.54), (0, 0, 2.95), 'neck')
robe = m.chain('rb', [(0, 0, z) for z in ROBE], 'hips')
FS = 1.22
PAIRS = {'': A(.33, .0, 2.25), 'g': A(.28, -.02, 1.98)}       # upper and lower pair of arms
D1, D2 = unit((.93, .10, -.36)), unit((.93, -.20, -.32))
L1, L2 = .44, .42
HD = D2                                  # hand: fingers along HD, palm towards HN, thumb towards HT
HN = unit(A(0, 0, -1) - HD * (-HD[2]))
HT = np.cross(HD, HN) * -1
HT = -HT if HT[1] > 0 else HT
FING = [(.094, .034, .050, .044, .0115), (.100, .011, .056, .048, .012), (.096, -.013, .052, .045, .0115), (.086, -.035, .042, .036, .0105)]
WRI = {p: s + D1 * L1 + D2 * L2 for p, s in PAIRS.items()}
hq = lambda p, a, t, n=0: WRI[p] + (HD * a + HT * t + HN * n) * FS
for p, s in PAIRS.items():
    m.bone(p + 'arm1.L', s, s + D1 * L1, 'chest')
    m.bone(p + 'arm2.L', s + D1 * L1, WRI[p], p + 'arm1.L')
    m.bone(p + 'hand.L', WRI[p], hq(p, .09, 0), p + 'arm2.L')
    for i, (a, t, l1, l2, r) in enumerate(FING):
        m.bone(f'{p}f{i}a.L', hq(p, a, t), hq(p, a + l1, t * 1.12, .004), p + 'hand.L')
        m.bone(f'{p}f{i}b.L', hq(p, a + l1, t * 1.12, .004), hq(p, a + l1 + l2, t * 1.16, .012), f'{p}f{i}a.L')
    m.bone(p + 'tha.L', hq(p, .028, .036, .006), hq(p, .062, .068, .016), p + 'hand.L')
    m.bone(p + 'thb.L', hq(p, .062, .068, .016), hq(p, .100, .084, .024), p + 'tha.L')
WING = [A(.16, .26, 2.22), A(.60, .40, 2.74), A(1.16, .48, 3.06), A(1.78, .52, 3.02)]
wing = m.chain('wing', WING, 'chest', '.L')
m.mirror_bones()
BOOK0, SCROLL0 = A(1.3, -.9, 2.3), A(1.2, -.7, 1.5)
m.bone('book', BOOK0, BOOK0 + A(0, 0, .15), 'root')
m.bone('leaf', BOOK0 + A(0, 0, .055), BOOK0 + A(0, -.2, .055), 'book')
m.bone('scroll', SCROLL0, SCROLL0 + A(0, 0, .15), 'root')
TAIL = [A(0, .34, 1.62), A(0, .52, 1.27), A(0, .70, .92), A(0, .90, .62), A(0, 1.08, .42)]
mark = m.chain('mark', TAIL, 'hips')

class Limb:
    """A tapering tube through points, as a surface P(u, v), with weights along v for one or two joints."""

    def __init__(s, pts, r, joints, names, up=(0, -1, 0), oval=1.0):
        s.c = spline(np.asarray(pts, float), 14)
        s.r = spline(np.asarray(r, float)[:, None], 14)[:, 0]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))]
        s.t, s.L = d / d[-1], d[-1]
        T = np.gradient(s.c, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        X = np.cross(T, up)
        s.X = X / np.linalg.norm(X, axis=1, keepdims=True)
        s.Y = np.cross(s.X, T)
        s.joints, s.names, s.oval = joints, names, oval

    def at(s, v, arr):
        v = np.asarray(v, float)
        return np.stack([np.interp(v, s.t, arr[:, k]) for k in range(3)], -1)

    def __call__(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        r = np.interp(v, s.t, s.r)[..., None]
        return s.at(v, s.c) + (s.at(v, s.X) * np.sin(u)[..., None] + s.at(v, s.Y) * np.cos(u)[..., None] * s.oval) * r

    def w(s, v, soft=.05):
        left, out = np.ones(len(v)), {}
        for j, n in zip(s.joints, s.names):
            q = smoothstep(v, j - soft, j + soft)
            out[n] = left * (1 - q)
            left = left * q
        out[s.names[-1]] = left
        return out

    def out(s, U, V):
        return s.at(V, s.c)


def flipw(w):
    return {_flip(n): q for n, q in w.items()}


from forge import _flip


def side(g, w, mirror=False):
    """Add a part of the left limb, or its mirror image on the right."""
    if mirror:
        g, w = g.mirrored() if g.w is None else g, flipw(w)
    put(g, w)


def shade(g, lo, hi, axis=(0, 0, 1)):
    """Soft two-tone paint from the direction a surface faces."""
    n = g.normals() @ unit(axis)
    g.col[:, :3] = mix(lo, hi, smoothstep(n, -.7, .8))
    return g


# ---------------------------------------------------------------- paper, books, cranes

def sheet(P, nu, nv, th):
    """A thin closed sheet along P(u, v), u and v in 0..1."""
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    p = P(U, V)
    e = 1e-3
    n = np.cross(P(U + e, V) - P(U - e, V), P(U, V + e) - P(U, V - e))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    v = np.concatenate([(p + n * th / 2).reshape(-1, 3), (p - n * th / 2).reshape(-1, 3)])
    q = lambda i, j: i * nv + j
    N = nu * nv
    f = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(nu - 1) for j in range(nv - 1)]
    f += [tuple(N + a for a in x[::-1]) for x in f]
    edge = [q(i, 0) for i in range(nu)] + [q(nu - 1, j) for j in range(1, nv)] + [q(i, nv - 1) for i in range(nu - 2, -1, -1)] + [q(0, j) for j in range(nv - 2, 0, -1)]
    f += [(edge[i], N + edge[i], N + edge[(i + 1) % len(edge)], edge[(i + 1) % len(edge)]) for i in range(len(edge))]
    g = Geo(v, f, sharp=40)
    g.uv = np.tile(np.stack([U.ravel(), V.ravel()], 1), (2, 1))
    g.front = p, n
    return g


def lines(P, rows, th, col=INK2, w=.012, side=1, x0=.16, x1=.84, h=.028):
    """Lines of writing: flat bars a hair above the sheet."""
    out = []
    for k, v in enumerate(rows):
        a, b = x0, x1 if k % 3 != 2 else x0 + (x1 - x0) * .62
        U, V = np.meshgrid(np.linspace(a, b, 3), [v - h / 2, v + h / 2], indexing='ij')
        e = 1e-3
        n = np.cross(P(U + e, V) - P(U - e, V), P(U, V + e) - P(U, V - e))
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        p = (P(U, V) + n * side * (th / 2 + .003)).reshape(-1, 3)
        f = [(0, 2, 3, 1), (2, 4, 5, 3)]
        out.append(Geo(p, f if side > 0 else [q[::-1] for q in f], sharp=180).paint(col))
    return join(out)


def tome(w, h, d, cover=(VIO0, VIO1), bands=3, clasp=True):
    """A closed book: h along z (its height), w along x from the spine (at -x) to the pages, d thick along y."""
    out = {}
    t = .16 * d
    inner = block_of(w * .93, h * .92, d - 2 * t)
    out['bone'] = [inner.move(w * .02, 0, 0)]
    cov = []
    for s in (1, -1):
        g = block_box((w, t, h), min(t * .45, .012))
        cov.append(g.move(0, s * (d - t) / 2, 0))
    a = np.linspace(-np.pi / 2, np.pi / 2, 11)
    r = d / 2
    o = [(-w / 2 - math.cos(q) * r * .62, math.sin(q) * r) for q in a]
    inn = [(-w / 2 + .004 - math.cos(q) * r * .62 * .5, math.sin(q) * r * .72) for q in a[::-1]]
    ol = o + inn
    k = len(ol)
    v = [(x, y, z) for z in (-h / 2, h / 2) for x, y in ol]
    f = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    f += [(j + 1, j, 2 * 11 - 1 - j, 2 * 11 - 2 - j) for j in range(10)] + [(k + j, k + j + 1, k + 2 * 11 - 2 - j, k + 2 * 11 - 1 - j) for j in range(10)]
    sp = Geo(v, f, sharp=50)
    face(sp, (-w / 2 - r * .3, 0, 0))
    cov.append(sp)
    g = join(cov)
    g.grad(*cover)
    out['cloth'] = [g]
    met = []
    for i in range(bands):
        z = h * (-.36 + .72 * i / max(bands - 1, 1))
        p = [(-w / 2 - math.cos(q) * r * .62 - .001, math.sin(q) * r * 1.0, z) for q in a]
        met.append(gold(tube(p, d * .055 + .003, sides=6, res=1, sharp=180)).paint(GOLD1))
    c = min(w, h) * .24
    for s in (1, -1):
        for sz in (1, -1):
            tri_ = [(w / 2 + .006, sz * (h / 2 + .006)), (w / 2 - c, sz * (h / 2 + .006)), (w / 2 + .006, sz * (h / 2 - c))]
            g = slab_tri(*[A(x, s * (d / 2 + .004), z) for x, z in tri_], .014)
            met.append(gold(g).paint(GOLD1).tint(GOLD2, np.linspace(0, .7, len(g.v))))
    if clasp:
        met.append(gold(block_box((.016, d * 1.10, h * .10), .004).move(w / 2 + .002, 0, 0)))
    out['metal'] = [join(met)]
    return {k_: join(v_) if len(v_) > 1 else v_[0] for k_, v_ in out.items()}


def block_box(size, bev):
    return block(size, 1, bev, 1)


def block_of(w, h, d, n=5):
    """The pages of a closed book, with a few clean grooves along the edges."""
    ys = np.linspace(-d / 2, d / 2, 2 * n + 1)
    ins = np.where(np.arange(2 * n + 1) % 2, .006, 0)
    v = [(sx * (w / 2 - i), y, sz * (h / 2 - i)) for y, i in zip(ys, ins) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j) for k in range(2 * n) for j in range(4)]
    f += [(3, 2, 1, 0), tuple(8 * n + j for j in range(4))]
    g = Geo(v, f, sharp=20)
    face(g, (0, 0, 0)).paint(PAGE1).tint(PAGE0, np.repeat(ins > 0, 4) * .9)
    return g.use('bone').surface('smooth')


def slab_tri(a, b, c, th):
    n = unit(np.cross(b - a, c - a)) * th / 2
    g = Geo([a + n, b + n, c + n, a - n, b - n, c - n], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], sharp=20)
    return face(g, (a + b + c) / 3)


def lay(parts, bone=None, M=None, at=None, bones=None, scale=1.0, wmap=None):
    """Add a {material: part} set, turned by the matrix M and moved."""
    for mat, g in parts.items():
        g = g.copy()
        if scale != 1:
            g.scale(scale)
        if M is not None:
            g.v = g.v @ np.asarray(M, float).T
        if at is not None:
            g.v = g.v + at
        g.use(mat)
        if wmap:
            put(g.surface('smooth', 1, .5) if mat != 'metal' else g, wmap(len(g.v)))
        else:
            m.add(g, bone, bones=bones)


def crane(flap=20, tip=VIO1, th=.010, tail=True, paper=None):
    """A paper crane, 1 unit from wing tip to wing tip. Flies towards +Z, its back towards -Y, wings along X."""
    pg, cr, gd = [], [], []
    P1, P2 = paper or (PAGE1, PAGE2)
    a = math.radians(flap)
    body = Geo([(0, -.055, .02), (.050, .01, .02), (0, .075, .0), (-.050, .01, .02), (0, .0, .19), (0, .0, -.19)],
               [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], sharp=5)
    pg.append(face(body, (0, 0, 0)).paint(P1))
    for s in (1, -1):
        w = lambda x, z, k=1.0: A(s * x * math.cos(a), -math.sin(a) * x * k, z)
        r0, r1, e0, e1, tp = w(.02, .15), w(.02, -.13), w(.27, .13), w(.25, -.07), w(.5, -.045, .82)
        pg += [slab_tri(r0, e0, r1, th).paint(P2), slab_tri(e0, e1, r1, th).paint(P1)]
        cr.append(slab_tri(e0, tp, e1, th))
    nk = [A(0, .0, .16), A(0, -.10, .36)]
    pg.append(tube([nk[0] - A(0, 0, .04), nk[1]], [(.026, .034), (.011, .015)], section=[(1, 0), (0, 1), (-1, 0), (0, -1)], res=1, cap='flat', sharp=10).paint(P1))
    gd.append(tube([nk[1] + A(0, .004, -.02), nk[1] + A(0, .055, .085)], [(.016, .024), (0, 0)], section=[(1, 0), (0, 1), (-1, 0), (0, -1)], res=1, cap='flat', sharp=10))
    if tail:
        pg.append(tube([A(0, .0, -.15), A(0, -.13, -.40)], [(.030, .036), (0, 0)], section=[(1, 0), (0, 1), (-1, 0), (0, -1)], res=1, cap='flat', sharp=10).paint(P2))
    c = join(cr)
    c.paint(tip or P2)
    return {'bone': join(pg + ([] if tip else [c])).use('bone', 8), **({'cloth': c.use('cloth', 8)} if tip else {}), 'metal': gold(join(gd)).paint(GOLD1).use('metal', 10)}


basis = lambda x, y, z: np.stack([unit(x), unit(y), unit(z)], 1)


def facing(up, front):
    """Matrix for a part whose +Z should point along up and whose -Y should look towards front."""
    z = unit(up)
    y = -np.asarray(front, float)
    y = unit(y - z * y.dot(z))
    return np.stack([np.cross(y, z), y, z], 1)


# ---------------------------------------------------------------- robe of pages

RR_ = lerp1([.15, .35, .70, 1.05, 1.35, 1.55, 1.72], [.93, .80, .605, .465, .375, .315, .270])
OV = .92                                  # the robe is a little flatter from front to back
robe_at = lambda a, z, o=0.0: np.stack([(RR_(z) + o) * np.sin(a), -(RR_(z) + o) * OV * np.cos(a) + .03 * (1.7 - z), z + 0 * a], -1)


def robe_w(z):
    """Weights along the robe chain for a height."""
    z = np.asarray(z, float)
    mid = [(ROBE[i] + ROBE[i + 1]) / 2 for i in range(4)]
    w, left = {}, np.ones_like(z)
    a = smoothstep(-z, -1.66, -1.50)
    w['hips'], left = 1 - a, a
    for i in range(3):
        q = smoothstep(-z, -ROBE[i + 1] - .15, -ROBE[i + 1] + .15)
        w[robe[i]] = left * (1 - q)
        left = left * q
    w[robe[3]] = left
    return w


zz = np.linspace(.17, 1.72, 18)
g = grid(lambda U, V: robe_at(U, V, -.03), np.linspace(0, TAU, 40, endpoint=False), zz, True, (0, 0, .9))
g.grad(VIO0, VIO1)
put(g.use('cloth', 180).surface('smooth'), robe_w(g.v[:, 2]))
g = Geo(np.vstack([robe_at(np.linspace(0, TAU, 40, endpoint=False), np.full(40, .17), -.03), [[0, .04, .30]]]), [((i + 1) % 40, i, 40) for i in range(40)], sharp=180)
put(g.paint(VIO0).use('cloth').surface('smooth'), robe_w(g.v[:, 2]))
NROW = 8
for r in range(NROW):
    z0 = 1.60 - .155 * r - .004 * r * r
    ln = .240 + .008 * r
    n = 14 + 2 * r
    wd = TAU * RR_(z0 - ln * .5) / n * 1.13
    pages, ink, trim = [], [], []
    for i in range(n):
        a = TAU * (i + .5 * (r % 2)) / n
        if abs((a + np.pi) % TAU - np.pi) < (.20 if r else .32):
            continue                       # the stole hangs here
        d = A(math.sin(a), -math.cos(a), 0)
        t_ = A(math.cos(a), math.sin(a), 0)
        top, bot = robe_at(np.float64(a), z0, .010), robe_at(np.float64(a), z0 - ln, .062)

        def P(u, v, top=top, bot=bot, d=d, t_=t_, wd=wd):
            u, v = np.asarray(u, float), np.asarray(v, float)
            x = (u - .5) * wd * (.90 + .14 * v)
            c = top * (1 - v[..., None]) + bot * v[..., None]
            lift = .035 * v ** 3 - .55 * x ** 2 / wd * (1 - .3 * v)
            return c + t_ * x[..., None] + d * lift[..., None]
        g = sheet(P, 3, 4, .010)
        c = smoothstep(g.uv[:, 1], .0, .75)
        dark = r % 2 == 1
        g.col[:, :3] = mix(VIO0, VIO1, c) if dark else mix(PAGE0, PAGE2, c)
        g.tint(VIO2 if dark else VIO1, smoothstep(g.uv[:, 1], .84, .88))
        w = robe_w(np.full(len(g.v), z0 - ln * .35))
        pages.append((g, w))
        inkc = '#e9d3ff' if dark else INK2
        q = lines(P, (.52, .64, .76) if r else (.6, .74), .010, inkc)
        if np.dot(np.cross(q.v[2] - q.v[0], q.v[1] - q.v[0]), d) < 0:
            q = lines(P, (.52, .64, .76) if r else (.6, .74), .010, inkc, side=-1)
        ink.append((q, robe_w(np.full(len(q.v), z0 - ln * .35))))
    for group, mat in ((pages, 'bone'), (ink, 'cloth')):
        if group:
            put(join([q for q, _ in group]).use(mat, 40).surface('smooth'), {k: np.concatenate([w[k] for _, w in group]) for k in group[0][1]})


def panel(path, normal, w, names, cols, trim=.014, th=.016, tip=.10, power=6, emblem=None, parent='hips'):
    """A long ribbon with a gold edge and a pointed end."""
    sp = spline(path, 7)
    n = len(sp)
    T = np.gradient(sp, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = np.cross(T, normal)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    O = np.cross(S, T)
    t = np.linspace(0, 1, n)
    wv = np.interp(t, np.linspace(0, 1, len(w)), w)
    L = lambda arr, v: np.stack([np.interp(v, t, arr[:, k]) for k in range(3)], -1)

    def P(u, v):
        v = np.asarray(v, float)
        x = np.asarray(u, float) * 2 - 1
        cut_ = np.interp(v, t, wv)[..., None]
        ext = tip * smoothstep(v, .86, 1)[..., None] * (1 - np.abs(x))[..., None]
        return L(sp, v) + L(S, v) * x[..., None] * cut_ + L(T, v) * ext
    g = sheet(P, 5, n, th)
    g.col[:, :3] = mix(cols[0], cols[1], smoothstep(g.uv[:, 1], 0, .8))
    e = np.linspace(0, 1, n)
    k = np.linspace(0, 1, 9)
    pth = np.vstack([P(0 * e, e), P(k, 0 * k + 1)[1:], P(0 * e + 1, e)[::-1][1:]])
    tr = gold(tube(pth, trim, sides=8, res=1)).paint(GOLD1)
    return g.use('cloth', 60).surface('smooth'), tr, P


FRONT = [robe_at(np.float64(0), z, o) for z, o in ((1.68, .05), (1.45, .085), (1.15, .075), (.85, .08), (.55, .085), (.24, .10))]
g, tr, P = panel(FRONT, (0, -1, 0), [.085, .10, .115, .13, .145, .16], None, (VIO1, VIO2))
for q in (g, tr):
    put(q, robe_w(np.clip(q.v[:, 2], .2, 1.7)))
sq = lambda w, a, b: [(0, a), (w, 0), (0, -b), (-w, 0)]
for v, s in ((.34, .75), (.56, .9), (.80, 1.05)):       # gold lozenges with an ink eye down the stole
    p = P(np.float64(.5), np.float64(v))
    for pl, mat, y in ((plate(sq(.055 * s, .085 * s, .085 * s), .014, .010, rings=2), 'metal', .012), (plate(sq(.030 * s, .048 * s, .048 * s), .012, .010, rings=1).paint(ACCENT), GLOW, .024)):
        q = (gold(pl) if mat == 'metal' else pl).use(mat).aim(p + A(0, -y, 0), (0, .25, 1), (0, -1, 0))
        put(q, robe_w(np.full(len(q.v), p[2])))
g, tr, PB = panel(TAIL, (0, 1, .3), [.075, .10, .125, .15, .175, .19], mark, (VIO0, VIO2), tip=.14)
m.add(g, bones=['hips'] + mark, power=6)
m.add(tr, bones=['hips'] + mark, power=6)
tp = TAIL[-1] + unit(TAIL[-1] - TAIL[-2]) * .17
for i, (v, s) in enumerate(((.30, .8), (.52, 1.0), (.74, 1.2))):
    p, p2 = PB(np.float64(.5), np.float64(v)), PB(np.float64(.5), np.float64(v - .03))
    up = unit(p2 - p)
    nrm_ = unit(np.cross(A(1, 0, 0), up))
    nrm_ = nrm_ if nrm_[1] > 0 else -nrm_
    q = gold(ring(.058 * s, .010 * s, 28, 8).rot(90, 0, 0)).paint(GOLD1).aim(p + nrm_ * .012, up, nrm_)
    m.add(q, mark[min(i + 1, 3)])
    m.add(gold(plate(sq(.030 * s, .046 * s, .046 * s), .014, .012, rings=1)).aim(p + nrm_ * .014, up, nrm_), mark[min(i + 1, 3)])
m.add(gold(ball(.030, 14, 10)).move(*tp), mark[-1])
m.add(lathe([(.012, 0), (.026, -.02), (.034, -.09), (.044, -.17), (0, -.175)], 14, res=2, sharp=60).grad(VIO0, VIO2).use('cloth').surface('smooth').aim(tp, (0, -.4, 1)), mark[-1])

# ---------------------------------------------------------------- torso: a bound book

TX = lerp1([0, .25, .5, .75, .92, 1], [.262, .250, .275, .315, .300, .200])
TY = lerp1([0, .25, .5, .75, .92, 1], [.222, .212, .225, .240, .220, .160])
Z0_, Z1_ = 1.60, 2.42
body_at = lambda u, v, o=0.0: np.stack(np.broadcast_arrays((TX(v) + o) * np.sin(u), -(TY(v) + o) * np.cos(u) + .01, Z0_ + (Z1_ - Z0_) * np.asarray(v, float)), -1)


def body_w(z):
    a, b = smoothstep(z, 1.70, 1.90), smoothstep(z, 2.38, 2.46)
    return {'hips': 1 - a, 'chest': a * (1 - b), 'neck': a * b}


us = np.linspace(0, TAU, 96, endpoint=False)
g = grid(lambda U, V: body_at(U, V, np.where(np.round(U / TAU * 96) % 2 == 0, .0, -.010)), us, np.linspace(0, 1, 12), True, (0, .0, 2.0))
g.paint(PAGE2).tint(PAGE0, (np.round(g.uv[:, 0] / TAU * 96) % 2) * .85)
put(g.use('bone', 30).surface('smooth'), body_w(g.v[:, 2]))
# Covers from the front edges round to the spine at his back.
A0 = math.radians(30)
uu = np.linspace(A0, TAU - A0, 56)
for lo, hi in ((.030, .97),):
    g = grid(lambda U, V: body_at(U, V, .026 + .030 * smoothstep(np.abs(U - np.pi), .75, .45)), uu, np.linspace(lo, hi, 16), out=(0, 0, 2.0))
    g.grad(VIO0, VIO1).tint(VIO2, smoothstep(g.v[:, 2], 2.2, 2.42) * .3)
    put(g.use('cloth', 180).surface('leather', 1, .4), body_w(g.v[:, 2]))
    for s in (0, 1):                      # thickness at the open edges
        a = uu[0] if s == 0 else uu[-1]
        v = np.linspace(lo, hi, 16)
        path = body_at(np.full(16, a), v, .018)
        q = gold(tube(path, .016, sides=8, res=1)).paint(GOLD1)
        put(q, body_w(q.v[:, 2]))
    for v in (lo, hi):
        path = body_at(uu, np.full(len(uu), v), .026 + .030 * smoothstep(np.abs(uu - np.pi), .75, .45))
        q = gold(tube(path, .014, sides=8, res=1)).paint(GOLD1)
        put(q, body_w(q.v[:, 2]))
bu = np.linspace(np.pi - .62, np.pi + .62, 18)
for v in (.16, .34, .66, .84):            # raised bands on the spine
    path = body_at(bu, np.full(18, v), .056 - .02 * np.abs(np.linspace(-1, 1, 18)) ** 4)
    q = gold(tube(path, np.interp(np.abs(np.linspace(-1, 1, 18)), [0, .9, 1], [.024, .022, .012]), sides=10, res=1, sharp=180)).paint(GOLD1)
    q.tint(GOLD2, smoothstep(q.normals()[:, 2], .1, .9) * .7)
    put(q, body_w(np.full(len(q.v), path[0][2])))
for a in (np.pi - .66, np.pi + .66):      # hinge line on both sides of the spine
    v = np.linspace(.04, .96, 14)
    q = gold(tube(body_at(np.full(14, a), v, .036), .011, sides=8, res=1)).paint(GOLD1)
    put(q, body_w(q.v[:, 2]))
# The emblem in the middle of his back: an open book under a sun.
ec = body_at(np.float64(np.pi), np.float64(.5), .074)
m.add(gold(ring(.112, .016, 44, 10).rot(90, 0, 0)).paint(GOLD1).move(*ec), 'chest')
m.add(lathe([(0, .020), (.06, .018), (.108, .004), (.108, -.02), (0, -.02)], 36, sharp=60).rot(-90, 0, 0).grad(INK0, INK2).use('gem').surface('smooth').move(*ec), 'chest')
for s in (1, -1):
    q = extrude([(0, -.040), (s * .072, -.020), (s * .072, .030), (0, .012)], .016, .003, sharp=30)
    m.add(q.paint(PAGE2).use('bone').surface('smooth').move(*(ec + A(0, .026, -.018))), 'chest')
for i in range(5):
    a = math.radians(-60 + 30 * i)
    d = A(math.sin(a), 0, math.cos(a))
    m.add(gold(tube([ec + d * .045 + A(0, .026, .004), ec + d * .088 + A(0, .022, .004)], [.0085, .004], sides=6, res=1)).paint(GOLD2), 'chest')
# Gold corners and a clasp in front.
for s in (1, -1):
    for v0, v1 in ((.97, .74), (.03, .24)):
        q = grid(lambda U, V: body_at(U, V, .036), np.linspace(A0, A0 + .55, 7), np.linspace(0, 1, 6))
        U, V = q.uv[:, 0], q.uv[:, 1]
        t = (U - A0) / .55
        vv = v0 + (v1 - v0) * V * (1 - t)
        q.v = body_at(U, vv, .038)
        face(q, (0, 0, 2.0))
        q = gold(q).paint(GOLD1).tint(GOLD2, 1 - t)
        q = q if s > 0 else q.mirrored()
        q.w = None
        put(q.use('metal', 180), body_w(q.v[:, 2]))
for v in (.40, .62):
    path = body_at(np.linspace(-A0 - .12, A0 + .12, 9), np.full(9, v), .040)
    q = gold(tube(path, [(.012, .026)] * 9, sides=8, res=1)).paint(GOLD1)
    put(q, body_w(np.full(len(q.v), path[0][2])))
cc = body_at(np.float64(0), np.float64(.51), .050)
m.add(gold(plate(sq(.062, .105, .105), .026, .018, rings=3)).move(*cc), 'chest')
m.add(plate(sq(.034, .062, .062), .02, .020, rings=2).grad(ACCENT, LIT).use(GLOW, 20).move(*(cc - A(0, .026, 0))), 'chest')
g = tube([(0, .01, 2.36), (0, .012, 2.47), (0, .010, 2.60)], [.110, .074, .072], sides=24, cap='none', sharp=180)
put(g.grad(PORC0, PORC1).use('bone').surface('smooth'), {'neck': np.ones(len(g.v))})
# Belt: a stack of three thin volumes seen from their edges.
bl = lambda U, V: body_at(U, 0 * V, .055 + .018 * np.sin(np.clip(V, .03, .97) * np.pi) ** .3) * A(1, 1, 0) + (1.595 + .10 * V)[..., None] * A(0, 0, 1)
g = grid(bl, np.linspace(0, TAU, 56, endpoint=False), np.linspace(0, 1, 10), True, (0, 0, 1.64))
m.add(g.grad(INK0, INK2).use('cloth', 60).surface('smooth'), 'hips')
for v in (.0, 1.0):
    p = bl(np.linspace(0, TAU, 57), np.full(57, v))
    m.add(gold(tube(np.vstack([p, p[1:2]]), .014, sides=8, res=1, cap='none')).paint(GOLD1), 'hips')
for i in range(10):
    a = TAU * i / 10
    p = bl(np.float64(a), np.float64(.5))
    d = unit(A(math.sin(a), -math.cos(a), 0))
    m.add(gold(plate(sq(.026, .036, .036), .012, .010, rings=1)).aim(p + d * .004, (0, 0, 1), d), 'hips')

# Paper ruff: one long strip folded back and forth.
n = 26
v, f = [], []
for i in range(2 * n):
    a = TAU * i / (2 * n)
    up = .032 if i % 2 else -.032
    for r, k, h in ((.095, .4, .0), (.20, .9, .020), (.315, 1.0, -.010)):
        r2 = r * (1.04 if i % 2 == 0 else 1)
        v.append((math.sin(a) * r2, -math.cos(a) * r2 * .94 + .012, 2.455 + up * k + h))
f = [(3 * i + j, 3 * ((i + 1) % (2 * n)) + j, 3 * ((i + 1) % (2 * n)) + j + 1, 3 * i + j + 1) for i in range(2 * n) for j in range(2)]
g = Geo(v, f, sharp=20).solidify(.010)
rad = np.linalg.norm(g.v[:, :2], axis=1)
g.col[:, :3] = mix(PAGE0, PAGE2, smoothstep(rad, .09, .24))
g.tint(VIO1, smoothstep(rad, .292, .300))
m.add(g.use('bone', 20).surface('smooth'), 'chest')

# ---------------------------------------------------------------- shoulders: thick tomes

for s in (1, -1):
    c1, c2 = ((VIO0, VIO1), (INK0, INK2))
    for w, h, d, cov, at, out_, tilt in ((.44, .52, .150, c2, A(.475, .02, 2.330), .42, 6), (.36, .44, .130, c1, A(.455, .03, 2.475), .30, -7)):
        # The book lies flat: thickness up, spine outwards.
        yv = unit(A(out_, 0, 1))                 # local y = up and a little outwards
        xv = unit(A(-1, 0, out_))                # local x runs from the spine inwards
        zv = np.cross(xv, yv)
        R_ = np.stack([xv, yv, zv], 1)
        t = math.radians(tilt)
        R_ = np.array(Quaternion(Vector(yv), t).to_matrix()) @ R_
        for mat, g in tome(w, h, d, cov, bands=3, clasp=False).items():
            g.v = g.v @ R_.T + at
            if s < 0:
                g = g.mirrored()
            m.add(g.use(mat), 'chest')
    # A ribbon hangs out of the upper tome in front.
    g, tr, _ = panel([A(.47, -.21, 2.47), A(.49, -.29, 2.42), A(.50, -.30, 2.28), A(.51, -.29, 2.12)], (0, -1, .2), [.030, .032, .036, .040], None, (VIO1, VIO2), trim=.0075, th=.010, tip=.05)
    for q in (g, tr):
        q = q if s > 0 else q.mirrored()
        m.add(q, 'chest')

# ---------------------------------------------------------------- four arms

for p, SH in PAIRS.items():
    EL, WR = SH + D1 * L1, WRI[p]
    LB = Limb([SH - D1 * .10, SH * .5 + EL * .5, EL, EL * .5 + WR * .5, WR + HD * .01], [.088, .072, .054, .050, .036], [.55], [p + 'arm1.L', p + 'arm2.L'])
    g = grid(LB, np.linspace(0, TAU, 20, endpoint=False), np.linspace(0, 1, 22), True, tuple(EL))
    if np.mean(np.sum(g.normals() * (g.v - LB.out(0, g.uv[:, 1])), 1)) < 0:
        g.f = [q[::-1] for q in g.f]
    c = (INK0, INK2) if p == '' else (VIO0, VIO1)
    shade(g, *c).use('cloth', 180).surface('smooth')
    W = LB.w(g.uv[:, 1])
    side(g, W), side(g.copy(), W, True)
    for v, r in ((.30, .0815), (.42, .073)):
        c_, t = LB.at(v, LB.c), unit(LB.at(v + .02, LB.c) - LB.at(v - .02, LB.c))
        m.add(gold(ring(r, .011, 24, 8)).paint(GOLD1).aim(c_, t), p + 'arm1.L', mirror=True)
    # Bell sleeve: twelve folded pages outside, violet inside, gold rim.
    f_ = D2
    o = WR - f_ * .27
    pr = lerp1([0, .3, .7, 1], [.056, .076, .125, .185])
    n = 12
    v = []
    kk = np.linspace(0, 1, 7)
    for i in range(2 * n):
        a = TAU * i / (2 * n)
        r = pr(kk) * np.where(i % 2 == 0, 1, 1 - .13 * kk)
        v.append(np.stack([np.sin(a) * r, -np.cos(a) * r, .30 * kk + (.018 if i % 2 == 0 else 0) * kk], 1))
    v = np.array(v)
    N, K_ = 2 * n, 7
    q = Geo(v.reshape(-1, 3), [(i * K_ + j, ((i + 1) % N) * K_ + j, ((i + 1) % N) * K_ + j + 1, i * K_ + j + 1) for i in range(N) for j in range(K_ - 1)], sharp=20)
    face(q, (0, 0, .15))
    q.col[:, :3] = mix(PAGE0, PAGE2, smoothstep(q.v[:, 2], 0, .16))
    m.add(q.use('bone', 20).surface('smooth').aim(o, f_), p + 'arm2.L', mirror=True)
    q = Geo(v.reshape(-1, 3) * A(.955, .955, 1) - A(0, 0, .002), [(i * K_ + j, i * K_ + j + 1, ((i + 1) % N) * K_ + j + 1, ((i + 1) % N) * K_ + j) for i in range(N) for j in range(K_ - 1)], sharp=180)
    m.add(q.grad(VIO0, VIO1).use('cloth').surface('smooth').aim(o, f_), p + 'arm2.L', mirror=True)
    rimp = np.vstack([v[:, -1], v[:2, -1]])
    m.add(gold(tube(rimp, .0095, sides=6, res=1, cap='none')).paint(GOLD1).aim(o, f_), p + 'arm2.L', mirror=True)
    m.add(gold(ring(.058, .012, 26, 8)).paint(GOLD1).aim(o, f_), p + 'arm2.L', mirror=True)
    # Hand.
    h = lambda a, t, k=0: hq(p, a, t, k)
    hand = [ball((.046 * FS, .038 * FS, .018 * FS), 20, 12).aim(h(.05, 0), HN, HT),
            tube([h(-.05, 0), h(.0, 0), h(.05, .002), h(.092, 0)], np.array([(.024, .022), (.027, .020), (.041, .017), (.043, .013)]) * FS, sides=18, up=HN)]
    for a, t, l1, l2, r in FING:
        hand.append(tube([h(a - .02, t * .95), h(a, t), h(a + l1, t * 1.12, .004), h(a + l1 + l2, t * 1.16, .012)], np.array([r, r * 1.02, r * .92, r * .62]) * FS, sides=12))
    hand.append(tube([h(.012, .018, .004), h(.028, .036, .006), h(.062, .068, .016), h(.100, .084, .024)], np.array([.016, .017, .0135, .009]) * FS, sides=12))
    hand = fuse(hand, voxel=.0062, smooth=4, tris=1900).use('bone').surface('smooth')
    shade(hand, PORC0, PORC1)
    m.add(hand, bones=[p + 'hand.L', p + 'tha.L', p + 'thb.L'] + [f'{p}f{i}{k}.L' for i in range(4) for k in 'ab'], power=7, mirror=True)

# The quill, in his upper right hand.
mir = lambda v: A(-v[0], v[1], v[2])
qx = unit(mir(-HN * .80 - HD * .42 + HT * .30))
qo = mir(hq('', .105, .045, .030))
NIB = qo - qx * .20
m.add(tube([qo - qx * .10, qo, qo + qx * .5, qo + qx * 1.02], [.011, .012, .010, .004], sides=8, res=3).paint(PAGE1).use('bone').surface('smooth'), 'hand.R')
m.add(gold(tube([qo - qx * .09, qo - qx * .13, NIB], [.012, .017, 0], sides=8, res=2)), 'hand.R')
xv = unit(np.cross(qx, A(0, 1, .2)))
wq = lambda t: .115 * np.sin(np.clip(t * 1.03, 0, 1) ** .75 * np.pi) ** .65
for s in (1, -1):
    def QP(u, v, s=s):
        u, v = np.asarray(u, float), np.asarray(v, float)
        w = np.interp(v, np.linspace(0, 1, 40), wq(np.linspace(0, 1, 40)))
        yv = np.cross(xv, qx)
        return qo + qx * (.16 + .92 * v + .10 * u * (1 - v * .5))[..., None] + xv * (s * u * w)[..., None] + yv * (.10 * v ** 2 + .10 * u * w)[..., None]
    g = sheet(QP, 5, 18, .010)
    g.col[:, :3] = mix(VIO1, PAGE2, smoothstep(g.uv[:, 1], .30, .72))
    g.tint(VIO0, smoothstep(g.uv[:, 0], .75, 1) * .4 * (g.uv[:, 1] < .5))
    m.add(g.use('bone', 50).surface('smooth'), 'hand.R')

# The seal, in his lower right hand: a turned handle with a wax-red face.
sx = unit(mir(HT))
so = mir(hq('g', .070, .0, .030))
hd_ = lathe([(0, .150), (.026, .146), (.036, .122), (.026, .098), (.018, .080), (.024, .05), (.026, .0), (.022, -.04), (.030, -.066), (.062, -.080), (.070, -.092), (.070, -.112), (.060, -.120), (0, -.120)], 28, res=2, sharp=70)
m.add(gold(hd_).aim(so, sx), 'ghand.R')
m.add(lathe([(.060, -.118), (.062, -.130), (.052, -.138), (0, -.138)], 28, sharp=60).paint(WAX2).use('gem').surface('smooth').aim(so, sx), 'ghand.R')

# The open book floats over his upper left hand; one leaf turns.
BW, BH = .40, .54


def bookleaf(x, y, h):
    """Height of an open page: rises from the fold, then falls."""
    t = np.clip(np.abs(x) / BW, 0, 1)
    return h * np.sin(np.clip(t * 1.1, 0, 1) ** .55 * np.pi) ** .8 * .7 + h * .35 * (1 - t)


for s in (1, -1):
    top_ = lambda U, V, s=s: np.stack([s * U * BW * .94, (V - .5) * BH * .93, .022 + bookleaf(U * BW, V, .062)], -1)
    pg = grid(top_, np.linspace(0, 1, 10), np.linspace(0, 1, 3), out=(0, 0, -1)).paint(PAGE2)
    sd = []
    for v in (0, 1):
        e = np.linspace(0, 1, 10)
        a = top_(e, np.full(10, float(v)))
        b = a * A(1, 1, 0) + A(0, 0, .016)
        sd.append(face(Geo(np.vstack([a, b]), [(i, i + 1, 11 + i, 10 + i) for i in range(9)], sharp=180), (0, 0, .03)))
    a = top_(np.full(3, 1.0), np.linspace(0, 1, 3))
    b = a * A(1, 1, 0) + A(0, 0, .016)
    sd.append(face(Geo(np.vstack([a, b]), [(i, i + 1, 4 + i, 3 + i) for i in range(2)], sharp=180), (0, 0, .03)))
    g = join([pg] + [q.paint(PAGE0) for q in sd])
    m.add(g.move(*BOOK0).use('bone', 50).surface('smooth'), 'book')
    tpp = lambda U, V, s=s: top_(U, V) + BOOK0
    q = lines(tpp, (.24, .34, .44, .54, .64, .74), 0, INK2, x0=.24, x1=.88, h=.026, side=1)
    if np.cross(q.v[2] - q.v[0], q.v[1] - q.v[0])[2] < 0:
        q = lines(tpp, (.24, .34, .44, .54, .64, .74), 0, INK2, x0=.24, x1=.88, h=.026, side=-1)
    m.add(q.use('cloth').surface('smooth'), 'book')
    g = block_box((BW, BH, .018), .006).move(s * BW / 2, 0, .006)
    m.add(g.paint(VIO1).use('cloth').surface('smooth').move(*BOOK0), 'book')
    for sy in (1, -1):
        c = .10
        q = slab_tri(A(s * (BW + .006), sy * (BH / 2 + .006), .005), A(s * (BW - c), sy * (BH / 2 + .006), .005), A(s * (BW + .006), sy * (BH / 2 - c), .005), .034)
        m.add(gold(q).paint(GOLD1).move(*BOOK0), 'book')
m.add(gold(tube([BOOK0 + A(0, -BH / 2, .0), BOOK0 + A(0, BH / 2, .0)], .017, sides=10, res=1)).paint(GOLD1), 'book')
LP = lambda U, V: np.stack([U * BW * .92, (V - .5) * BH * .90, .022 + bookleaf(U * BW, V, .062) + .010 * np.sin(np.clip(U, 0, 1) * np.pi)], -1) + BOOK0
g = sheet(LP, 7, 3, .007)
m.add(g.paint(PAGE1).tint(PAGE2, g.uv[:, 0]).use('bone', 50).surface('smooth'), 'leaf')
for sd_ in (1, -1):
    m.add(lines(LP, (.24, .34, .44, .54, .64, .74), .007, INK2, side=sd_, x0=.24, x1=.88, h=.026).use('cloth').surface('smooth'), 'leaf')
g, tr, _ = panel([BOOK0 + A(.02, -BH / 2 + .02, .03), BOOK0 + A(.03, -BH / 2 - .06, .01), BOOK0 + A(.03, -BH / 2 - .10, -.12), BOOK0 + A(.03, -BH / 2 - .08, -.26)], (0, -1, .3), [.022, .024, .026, .028], None, (VIO1, VIO2), trim=.007, th=.009, tip=.04)
m.add(g, 'book'), m.add(tr, 'book')

# The scroll hangs from his lower left hand.
SW = .17
sp_ = [(0, .0, .0), (0, -.045, -.10), (0, -.055, -.28), (0, -.02, -.46), (0, .03, -.60)]
sc = spline(sp_, 5)
SP = lambda U, V: np.stack([(np.asarray(U) - .5) * 2 * SW, np.interp(V, np.linspace(0, 1, len(sc)), sc[:, 1]), np.interp(V, np.linspace(0, 1, len(sc)), sc[:, 2])], -1) + SCROLL0
g = sheet(SP, 3, 14, .010)
m.add(g.paint(PAGE1).tint(PAGE2, smoothstep(g.uv[:, 1], 0, .5)).use('bone', 50).surface('smooth'), 'scroll')
for sd_ in (1, -1):
    m.add(lines(SP, (.16, .26, .36, .46, .56, .66), .010, INK2, side=sd_, x0=.16, x1=.84, h=.024).use('cloth').surface('smooth'), 'scroll')
m.add(lathe([(0, .012), (.040, .010), (.046, 0), (.040, -.010), (0, -.012)], 20, sharp=50).rot(90, 0, 0).paint(WAX1).use('gem').surface('smooth').move(*(SP(np.float64(.72), np.float64(.80)) + A(0, -.008, 0))), 'scroll')
for v in (0, 1):
    c = SP(np.float64(.5), np.float64(v))
    m.add(tube([c + A(-SW, 0, 0), c + A(SW, 0, 0)], .034 if v else .028, sides=14, res=1, cap='flat', sharp=50).paint(PAGE1).use('bone').surface('smooth'), 'scroll')
    for q in (1, -1):
        m.add(gold(lathe([(.036, 0), (.040, .012), (.022, .022), (.018, .04), (.030, .055), (.026, .075), (0, .085)], 16, res=1, sharp=60)).aim(c + A(q * SW, 0, 0), (q, 0, 0)), 'scroll')

# ---------------------------------------------------------------- head

HS, HC = 1.22, A(0, .0, 2.735)
MW = lerp1([0, .06, .2, .45, .72, 1.0], [.022, .046, .075, .101, .113, .110])
MD = lerp1([0, .06, .2, .45, .72, 1.0], [.110, .119, .124, .127, .129, .124])


def relief(X, Z):
    ax = np.abs(X)
    nz = np.interp(Z, [-.052, -.042, -.032, .040, .065], [0, .014, .030, .009, 0])
    nose = nz * np.exp(-(X / np.interp(Z, [-.045, -.02, .05], [.016, .012, .0085])) ** 2)
    nose += .006 * np.exp(-((ax - .013) / .007) ** 2 - ((Z + .038) / .008) ** 2)
    bz = .058 + .012 * np.sin(np.clip((ax + .02) / .12, 0, 1) * np.pi * .9)
    brow = .006 * np.exp(-((Z - bz) / .012) ** 2) * smoothstep(ax, .105, .08) * smoothstep(ax, 0, .014)
    E = np.exp(-((ax - .045) / .030) ** 2 - ((Z - .022) / .020) ** 2)
    lid = .013 * np.exp(-((ax - .045) / .023) ** 4 - ((Z - .020) / .0125) ** 2)
    cheek = .008 * np.exp(-((ax - .058) / .028) ** 2 - ((Z + .030) / .030) ** 2)
    lw = np.exp(-(X / .021) ** 4)
    lips = lw * (.0090 * np.exp(-((Z + .076 - .003 * np.cos(ax * 140)) / .0058) ** 2) + .0105 * np.exp(-((Z + .0905) / .0070) ** 2))
    chin = .009 * np.exp(-(X / .022) ** 2 - ((Z + .132) / .017) ** 2)
    return nose + brow - .013 * E + lid + cheek + lips + chin


def mask_at(ph, v):
    ph, v = np.broadcast_arrays(np.asarray(ph, float), np.asarray(v, float))
    c, s = np.cos(ph), np.sin(ph)
    X, Z = MW(v) * np.sign(s) * np.abs(s) ** .92, -.162 + .285 * v
    y = MD(v) * np.sign(c) * np.abs(c) ** .82
    return np.stack([X, -y - relief(X, Z) * np.maximum(c, 0) ** .5, Z], -1) * HS + HC


t = np.linspace(-1, 1, 69)
g = grid(mask_at, np.radians(104) * np.sign(t) * np.abs(t) ** 1.15, np.linspace(0, 1, 68), out=HC)
X, Z = (g.v[:, 0] - HC[0]) / HS, (g.v[:, 2] - HC[2]) / HS
g.paint(PORC1).tint(PORC0, smoothstep(np.abs(X), .07, .113) * .8)
el = ((np.abs(X) - .047) / .036) ** 2 + ((Z - .019 - .16 * (np.abs(X) - .047)) / .0145) ** 2
g.tint(INK0, smoothstep(el, 1.15, .85))
m.add(g.use('bone', 180).surface('smooth', 1, .2), 'head')
v_of = lambda z: (z + .162) / .285
ph_of = lambda x, v: np.arcsin(np.clip(np.sign(x) * (np.abs(x) / MW(v)) ** (1 / .92), -1, 1))


def on_face(x, z, lift):
    v = v_of(np.asarray(z, float))
    return mask_at(ph_of(np.asarray(x, float), v), v) - np.stack(np.broadcast_arrays(0. * np.asarray(x), lift, 0.), -1)


for q in (1, -1):
    # Eyes: narrow blades of light in dark sockets.
    s_, t_ = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 5), indexing='ij')
    th = .0105 * np.sqrt(np.clip(1 - s_ ** 2, 0, 1)) + .0004
    P_ = on_face(q * (.047 + s_ * .028), .0185 + .16 * s_ * .028 + (t_ - .5) * th, .006)
    g = Geo(P_.reshape(-1, 3), [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(14) for j in range(4)], sharp=180)
    m.add(face(g, HC + A(0, .2, 0)).paint(ACCENT).tint('#f4e6ff', (1 - np.abs(t_.ravel() - .5) * 1.7) * (1 - s_.ravel() ** 2)).use(GLOW), 'head')
    # A gold line runs from the eye down the cheek of the mask.
    c = spline([(.080, .022), (.088, -.022), (.074, -.068), (.044, -.108)], 5)
    m.add(gold(tube(on_face(q * c[:, 0], c[:, 1], .0), np.interp(np.linspace(0, 1, len(c)), [0, .3, 1], [.004, .0068, .003]), sides=8, res=1, sharp=180)).paint(GOLD1), 'head')
    x = np.linspace(.016, .092, 11)
    m.add(tube(on_face(q * x, .044 + .34 * np.clip(x - .016, 0, .05) - .30 * np.maximum(x - .066, 0), .000), np.interp(x, [.016, .045, .092], [.0055, .0068, .003]), sides=8, res=2, sharp=180).paint(INK1).use('cloth').surface('smooth'), 'head')
m.add(plate(sq(.024, .036, .036), .012, .012, rings=1).paint(ACCENT).use(GLOW, 20).move(*on_face(0., .094, .012)), 'head')
# Ink-black hair: a smooth cap that runs down into a rolled knot, held by a gold clasp.
S_ = lambda x, y, z: HC + A(x, y, z) * HS
hair = fuse([ball((.128, .138, .135), 28, 18).move(0, .018, .030), tube([(0, .10, .02), (0, .135, -.06), (0, .125, -.13)], [(.105, .06), (.095, .055), (.060, .045)], sides=24)], voxel=.011, smooth=6, tris=2000)
hair.v = hair.v * HS + HC
keep = [f for f in hair.f if not np.all((hair.v[list(f)][:, 1] < HC[1] - .055 * HS) & (hair.v[list(f)][:, 2] < HC[2] + .095 * HS))]
hair.f = keep
shade(hair, INK0, INK2, (0, .5, .8))
m.add(hair.use('cloth', 180).surface('smooth'), 'head')
m.add(gold(plate(sq(.055, .085, .085), .024, .016, rings=2)).rot(0, 0, 180).move(*S_(0, .182, -.045)), 'head')
# Crown: a gold circlet from which tall bookmarks rise.
CA_ = lambda a: S_(.133 * math.sin(a), -.142 * math.cos(a) + .016, .112 - .035 * (1 - math.cos(a)) / 2)
pts = np.array([CA_(a) for a in np.linspace(0, TAU, 49)])
m.add(gold(tube(np.vstack([pts, pts[1:2]]), [(.018, .030)] * 50, sides=10, res=1, cap='none')), 'head')
for i in range(9):
    a = TAU * i / 9
    b = CA_(a)
    d = unit(A(math.sin(a), -math.cos(a), 0))
    h = .62 - .15 * (1 - math.cos(a)) / 2 - .03 * abs(math.sin(a))
    lean = .17
    c = [(VIO0, VIO2), (PAGE0, PAGE2), (INK0, INK2)][i % 3]
    w = .062
    p = [b + d * .004, b + d * (.03) + A(0, 0, h * .35), b + d * (.065) + A(0, 0, h * .7), b + d * (.05 + lean * .5) + A(0, 0, h)]
    g, tr, PP = panel(p, d, [w * .72, w, w * 1.08, w * .98], None, c, trim=.0095, th=.016, tip=.05)
    m.add(g, 'head'), m.add(tr, 'head')
    e = p[-1] + unit(p[-1] - p[-2]) * .062
    m.add(gold(ball(.021, 12, 8)).move(*e), 'head')
    for v in (.40, .62):
        q = PP(np.float64(.5), np.float64(v))
        up = unit(PP(np.float64(.5), np.float64(v + .03)) - q)
        m.add((gold(plate(sq(.020, .032, .032), .010, .010, rings=1)) if i % 3 != 1 else plate(sq(.020, .032, .032), .010, .010, rings=1).paint(VIO1).use('cloth')).aim(q + d * .010, up, d), 'head')
m.add(lathe([(0, .10), (.05, .092), (.095, .05), (.110, 0), (.110, -.02)], 28, res=3, sharp=180).grad(VIO0, VIO2).use('cloth').surface('smooth').move(*S_(0, .016, .112)), 'head')

# ---------------------------------------------------------------- wings: rows of paper cranes

wsp = spline(WING, 12)
wt = np.linspace(0, 1, len(wsp))
WAt = lambda t: np.array([np.interp(t, wt, wsp[:, k]) for k in range(3)])
wn = unit(A(.10, -1, .12))                  # the wings look forwards
for row, (n, t0, t1, drop, size, fan0, fan1, dy) in enumerate(((6, .20, 1.0, .02, .86, 22, 84, .0), (5, .22, .92, -.36, .88, 52, 112, .05), (3, .30, .72, -.74, .80, 92, 126, .10))):
    for i in range(n):
        u = i / (n - 1)
        t = t0 + (t1 - t0) * u
        b = WAt(t)
        a = math.radians(fan0 + (fan1 - fan0) * u)       # from upright near the body to outwards at the tip
        d = A(math.sin(a), 0, math.cos(a))
        down = A(.10 + .10 * u, 0, -1)
        c = b + unit(down) * -drop * (1 - .25 * u) + d * .10 + A(0, dy + .012 * (i % 2), 0)
        s = size * (.84 + .24 * u)
        M = facing(d, wn)
        parts = crane(12, VIO1 if row == 1 else PAGE2, .011, False, None if row == 1 else (VIO1, VIO2))
        x = t * 3
        for sd in (1, -1):
            for mat, g in parts.items():
                q = g.copy().scale(s)
                q.v = q.v @ M.T + c
                q = q if sd > 0 else q.mirrored()
                k = min(int(x), 2)
                m.add(q.use(mat, 8), wing[k] if sd > 0 else _flip(wing[k]))
for sd in (1, -1):                         # the arm of the wing: a gold rod with joints
    P_ = wsp + A(0, .02, 0)
    g = gold(tube(P_, np.interp(wt, [0, .5, 1], [.034, .026, .012]), sides=10, res=1, sharp=180))
    g = g if sd > 0 else g.mirrored()
    m.add(g, bones=[b if sd > 0 else _flip(b) for b in wing], power=6)
    for j, r in ((1, .052), (2, .044), (3, .032)):
        m.add(gold(ball(r, 14, 10)).move(*(WING[j] * A(sd, 1, 1))), wing[j - 1] if sd > 0 else _flip(wing[j - 1]))

# ---------------------------------------------------------------- rig in the world

deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ss_ = lambda f, a, b: float(smoothstep(f, a, b))


def framed(d, n):
    d = unit(d)
    n = unit(np.asarray(n, float) - d * np.dot(n, d))
    return Matrix(np.stack([d, n, np.cross(d, n)], 1).tolist()).to_quaternion()


class Rig:
    """One frame: local turns in q, offsets in loc; world() gives any bone's turn and place."""

    def __init__(s):
        s.q, s.loc, s.sc, s._w = {}, {}, {}, {}

    def set(s, b, q=None, loc=None, scale=None):
        if q is not None:
            s.q[b] = q
        if loc is not None:
            s.loc[b] = A(*loc)
        if scale is not None:
            s.sc[b] = scale
        s._w = {}

    def world(s, b):
        if b not in s._w:
            h, _, p = m.bones[b]
            W, P = (s.world(p) if p else (Quaternion(), A(0, 0, 0)))
            hp0 = m.bones[p][0] if p else A(0, 0, 0)
            s._w[b] = (W @ s.q.get(b, Quaternion()), P + rot(W, h - hp0 + s.loc.get(b, 0)))
        return s._w[b]

    def point(s, b, p):
        """Where a point given in the rest pose is, carried by bone b."""
        W, P = s.world(b)
        return P + rot(W, np.asarray(p, float) - m.bones[b][0])

    def limb(s, names, T, pole, end, end0, twist=.5):
        """Two-bone reach to T in the world. end, end0: (direction, normal) of the last bone, wanted and at rest."""
        a, b, c = names
        ha, hb, hc = (m.bones[n][0] for n in names)
        W, _ = s.world(m.bones[a][2])
        s.q.pop(a, None)
        s._w = {}
        S = s.world(a)[1]
        la, lb = np.linalg.norm(hb - ha), np.linalg.norm(hc - hb)
        v = np.asarray(T, float) - S
        D = min(max(np.linalg.norm(v), .12), (la + lb) * .998)
        u = unit(v)
        pl = np.asarray(pole, float)
        pl = unit(pl - u * pl.dot(u))
        x = (la * la + D * D - lb * lb) / (2 * D)
        e, w = S + u * x + pl * math.sqrt(max(la * la - x * x, 0)), S + u * D
        n0, n1 = np.cross(hb - ha, hc - hb), np.cross(e - S, w - e)
        W1 = framed(e - S, n1) @ framed(hb - ha, n0).inverted()
        W2 = framed(w - e, n1) @ framed(hc - hb, n0).inverted()
        W3 = framed(*end) @ framed(*end0).inverted()
        if twist:
            rel = W2.inverted() @ W3
            ax = Vector(unit(hc - hb))
            tw = 2 * math.atan2(Vector((rel.x, rel.y, rel.z)).dot(ax), rel.w)
            W2 = W2 @ Quaternion(ax, ((tw + math.pi) % TAU - math.pi) * twist)
        s.set(a, W.inverted() @ W1)
        s.set(b, W1.inverted() @ W2)
        s.set(c, W2.inverted() @ W3)

    def fingers(s, sd, curl, spread=3.0, thumb=.4, pre=''):
        ka, hn = Vector(HT), Vector(HN)
        sg = 1 if Vector(HD).cross(hn).dot(ka) > 0 else -1
        sp = 1 if hn.cross(Vector(HD)).dot(ka) > 0 else -1
        out = {}
        for i in range(4):
            c = curl[i] if not np.isscalar(curl) else curl * (1 + .10 * i)
            out[f'f{i}a'] = Quaternion(hn, math.radians(spread * (1.5 - i)) * sp) @ Quaternion(ka, sg * math.radians(c * .8))
            out[f'f{i}b'] = Quaternion(ka, sg * math.radians(c))
        c = np.mean(curl)
        out['tha'], out['thb'] = Quaternion(ka, sg * math.radians(c * thumb)), Quaternion(ka, sg * math.radians(c * thumb * 1.3))
        for k, q in out.items():
            if sd < 0:
                q = Quaternion((q.w, q.x, -q.y, -q.z))
            s.q[pre + k + ('.L' if sd > 0 else '.R')] = q
        s._w = {}

    def keys(s):
        out = {}
        for b in set(s.q) | set(s.loc) | set(s.sc):
            out[b] = dict(rot=deg(s.q.get(b, Quaternion())), loc=tuple(s.loc.get(b, A(0, 0, 0))))
            if b in s.sc:
                out[b]['scale'] = s.sc[b]
        return out




def arm(R, p, sd, wrist, d, n, pole, curl, spread=3.0, thumb=.4, world=False):
    """Hand of the upper ('') or lower ('g') pair to a place given for the left side in the chest's rest space."""
    f = (lambda v: A(*v)) if sd > 0 else mir
    W, _ = R.world('chest')
    if world:
        T, d, n, pole = f(wrist), f(d), f(n), f(pole)
    else:
        T, d, n, pole = R.point('chest', f(wrist)), rot(W, f(d)), rot(W, f(n)), rot(W, f(pole))
    e0 = (HD, HN) if sd > 0 else (mir(HD), mir(HN))
    s = '.L' if sd > 0 else '.R'
    R.limb((p + 'arm1' + s, p + 'arm2' + s, p + 'hand' + s), T, pole, (d, n), e0)
    R.fingers(sd, curl, spread, thumb, p)

# ---------------------------------------------------------------- effects

FXH = {}


def fxbone(name, k=1.0):
    """An effect bone parked behind the monster. k: how much its bone enlarges the parts."""
    at = A(0, 4 + 1.2 * len(FXH), 1)
    FXH[name] = (at, k)
    m.bone('fx_' + name, at, at + A(0, 0, .3), 'root')

    def add(gs):
        for g in gs if isinstance(gs, (list, tuple)) else [gs]:
            m.add(g.scale(1 / k).move(*at), 'fx_' + name)
    return add


def look_flat(p, f, col, al=1.0):
    g = Geo(p, f, sharp=180)
    g.col[:, :3], g.col[:, 3] = rgb(col) if isinstance(col, str) else col, al
    return g.use('fx', 180)


def ribbon2(pts, w, col, al=1.0, y=0.0, taper=True):
    """A flat stroke in the upright plane, like ink from a broad nib."""
    p = np.asarray(pts, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.stack([-t[:, 1], t[:, 0]], 1)
    k = np.linspace(0, 1, len(p))
    ww = (w / 2 * (np.sin(np.pi * np.clip(k * .94 + .03, 0, 1)) ** .4 if taper else 1 + 0 * k))[:, None]
    v = np.vstack([p + s * ww, p - s * ww])
    n = len(p)
    return look_flat(np.stack([v[:, 0], 0 * v[:, 0] + y, v[:, 1]], 1), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col, al)


# The sign: seven strokes that he writes in order. Points in the upright plane, x to his left, about 1 m high.
arc_ = lambda cx, cz, r, a0, a1, n=16: np.stack([cx + r * np.sin(np.radians(np.linspace(a0, a1, n))), cz + r * np.cos(np.radians(np.linspace(a0, a1, n)))], 1)
lin = lambda a, b, n=8: np.stack([np.linspace(a[0], b[0], n), np.linspace(a[1], b[1], n)], 1)
SIGN = [1.35 * q for q in [arc_(0, 0, .52, 200, 20, 20), arc_(0, 0, .52, 20, -160, 20), lin((0, .36), (0, -.36)), arc_(-.15, .02, .19, 60, -170, 14), arc_(.15, .02, .19, -60, 170, 14),
        lin((.26, .26), (-.26, .26)), lin((-.18, -.30), (.18, -.30))]]
SC = A(0, -1.42, 2.30)                      # where he writes it
SGS = 1.0
for i, st in enumerate(SIGN):
    add = fxbone(f's{i}')
    wd = .092 if i < 2 else .080
    add([ribbon2(st, wd * 2.1, ACCENT, .42, .006), ribbon2(st, wd * 1.25, ACCENT, 1, .0), ribbon2(st, wd * .55, '#fff6ff', 1, -.006)])
    add([ribbon2(st, wd * .55, '#fff6ff', 1, .012)])
add = fxbone('spark')                       # light at the nib
for j in range(8):
    a, r = TAU * j / 8, (.17 if j % 2 == 0 else .09)
    d, e = A(math.sin(a), 0, math.cos(a)), A(math.cos(a), 0, -math.sin(a))
    add(look_flat([d * r, e * .018, -d * .01, -e * .018], [(0, 1, 2, 3)], WHITE if j % 2 == 0 else LIT))
add = fxbone('sun')                         # the sign flares: rays and two rings
add([annulus([.80, .84], [GOLD2, GOLD2], [1, 1], 56), annulus([.92, .945], [ACCENT, ACCENT], [1, 1], 56)])
for j in range(24):
    a = TAU * j / 24
    d, e = A(math.sin(a), 0, math.cos(a)), A(math.cos(a), 0, -math.sin(a))
    r0, r1 = .98, (1.30 if j % 2 == 0 else 1.12)
    add(look_flat([d * r0 + e * .020, d * r1, d * r0 - e * .020], [(0, 1, 2)], GOLD2 if j % 2 == 0 else ACCENT))


def loose_page(w=.24, h=.32, c=0, k=0):
    P = lambda U, V: np.stack([(np.asarray(U) - .5) * w, .10 * np.sin(np.asarray(V) * np.pi) * (1 if k % 2 else -1) * .8 + .05 * (np.asarray(U) - .5), (np.asarray(V) - .5) * h], -1)
    g = sheet(P, 3, 5, .012).paint(VIO1 if c else PAGE1)
    g.tint(VIO2 if c else PAGE2, g.uv[:, 1])
    ls = [lines(P, (.30, .44, .58, .72), .012, '#e9d3ff' if c else INK2, side=s, h=.05) for s in (1, -1)]
    return g.use('bone', 40).surface('smooth'), join(ls).use('cloth').surface('smooth')


K = 3.0
for r in range(3):                          # the river: three helices of pages that turn about -Y
    add = fxbone(f'river{r}', K)
    for i in range(13):
        u = i / 12
        a = TAU * (r / 3 + u * 1.35)
        rad = .18 + .58 * math.sin(np.pi * min(u * .85 + .08, 1)) ** .8
        c = A(math.sin(a) * rad, -3.3 * u, math.cos(a) * rad)
        tang = unit(A(math.cos(a) * .9, -.75, -math.sin(a) * .9))
        M = facing(tang, A(math.sin(a), 0, math.cos(a)))
        s = .75 + .55 * math.sin(np.pi * u)
        for g in loose_page(.24 * s, .32 * s, (i + r) % 3 == 0, i):
            g.v = g.v @ M.T + c
            add(g)
FL = []
rs = np.random.RandomState(5)
for i in range(18):                         # places in the flock: a wedge, larger birds in front
    row, k = [(0, 0), (1, -1), (1, 1), (2, -2), (2, 0), (2, 2), (3, -3), (3, -1), (3, 1), (3, 3), (4, -4), (4, -2), (4, 0), (4, 2), (4, 4), (5, -3), (5, 1), (5, 3)][i]
    FL.append((A(k * .36, row * .42, .16 * math.cos(k * 1.3 + row) + .05 * row), 1.0 - .06 * row, k))
for grp in range(3):                        # flying cranes in three groups, each in two folded shapes
    for pose_, fl in (('a', 38), ('b', -22)):
        add = fxbone(f'cr{grp}{pose_}', K)
        for i, (c, s, k) in enumerate(FL):
            if i % 3 != grp:
                continue
            M = facing(A(-.04 * k, -1, .02), A(0, 0, 1))
            for mat, g in crane(fl, VIO1 if i % 2 else PAGE2, .014, True, None if i % 2 else (VIO1, VIO2)).items():
                g = g.scale(s)
                g.v = g.v @ M.T + c
                add(g.use(mat, 8))


def seal_geo(R, solid=True):
    """The great wax seal, face up: a soft-edged disc with an open book, a sun and a ring of dots."""
    n = 60
    a = np.linspace(0, TAU, n, endpoint=False)
    edge = R * (1 + .035 * np.sin(a * 7) + .020 * np.sin(a * 11 + 1))
    rows = []
    for k, z in ((.0, .0), (.97, .0), (1.0, .03), (.97, .075), (.88, .085), (.84, .060), (.80, .060), (.0, .060)):
        rad = edge * k if k > .86 else np.full(n, R * k)
        rows.append(np.stack([np.sin(a) * rad, -np.cos(a) * rad, np.full(n, z * R * 1.3)], 1) if k else np.array([[0, 0, z * R * 1.3]]))
    from forge import _stitch
    g = _stitch(rows, False, 50)
    g.paint(WAX1).tint(WAX2, smoothstep(g.v[:, 2], .07 * R, .108 * R))
    out = [g.use('gem', 50).surface('smooth')]
    z = .078 * R
    met = [gold(ring(R * .70, R * .020, 60, 8)).paint(GOLD1).move(0, 0, z)]
    for j in range(24):
        q = TAU * j / 24
        met.append(gold(ball(R * .024, 8, 6)).paint(GOLD2).move(math.sin(q) * R * .775, -math.cos(q) * R * .775, z))
    for j in range(7):
        q = math.radians(-75 + 25 * j)
        d = A(math.sin(q), math.cos(q), 0)
        met.append(gold(tube([d * R * .30 + A(0, .06 * R, z), d * R * .56 + A(0, .06 * R, z)], [R * .032, R * .014], sides=6, res=1)).paint(GOLD2))
    out.append(join(met).use('metal', 60))
    pg = []
    for s in (1, -1):
        pg.append(extrude([(0, -.34 * R), (s * .48 * R, -.24 * R), (s * .48 * R, .06 * R), (0, -.03 * R)], .05 * R, .008 * R, sharp=30).rot(-90, 0, 0).move(0, 0, z))
    g = join(pg)
    out.append(g.paint(PAGE2).use('bone').surface('smooth'))
    return out


add = fxbone('stamp', K)                    # on the ground under the target
add(seal_geo(1.0))
add = fxbone('stampring')
add([annulus([.93, 1.0], [GOLD2, WHITE], [1, 1], 72).rot(90, 0, 0), annulus([1.08, 1.11], [ACCENT, ACCENT], [1, 1], 72).rot(90, 0, 0)])
for j in range(20):
    a = TAU * j / 20
    d, e = A(math.sin(a), -math.cos(a), 0), A(math.cos(a), math.sin(a), 0)
    add(look_flat([d * 1.16 + e * .035, d * (1.52 if j % 2 == 0 else 1.32), d * 1.16 - e * .035], [(0, 1, 2)], GOLD2 if j % 2 == 0 else ACCENT))
add = fxbone('scatter', K)                  # pages thrown up by the blow
for i in range(16):
    a = TAU * i / 16
    e = .55 if i % 2 else .95
    d = unit(A(math.sin(a), -math.cos(a), e))
    M = facing(d, unit(np.cross(d, A(-math.cos(a), -math.sin(a), .3))))
    for g in loose_page(.26, .35, i % 3 == 0, i):
        g.v = g.v @ M.T + d * (.75 if i % 2 else 1.0)
        add(g)
# Defence: five rows of pages that build a curved wall, and the seal upon it.
WR_, WZ = 1.55, [.28, .74, 1.20, 1.66, 2.12]
for r in range(5):
    add = fxbone(f'wall{r}', K)
    n = 9 if r % 2 == 0 else 8
    for i in range(n):
        a = math.radians((i - (n - 1) / 2) * 15.5)
        d = A(math.sin(a), -math.cos(a), 0)
        M = facing(A(0, 0, 1) - d * .10, d)
        P = lambda U, V: np.stack([(np.asarray(U) - .5) * .46, .035 * np.cos((np.asarray(U) - .5) * np.pi) * -1 - .05 * (1 - np.asarray(V)) ** 2, (np.asarray(V) - .5) * .60], -1)
        dark = r % 2 == 0
        g = sheet(P, 4, 5, .022)
        g.col[:, :3] = mix(VIO0, VIO1, smoothstep(g.uv[:, 1], -.4, .9)) if dark else mix(PAGE1, PAGE2, g.uv[:, 1])
        if r == 4:
            g.tint(GOLD2, smoothstep(g.uv[:, 1], .88, .92))
        ls = [lines(P, (.34, .46, .58, .70), .022, '#e9d3ff' if dark else INK2, side=s, h=.045) for s in (1, -1)]
        for q, mat in ((g, 'bone'), (join(ls), 'cloth')):
            q.v = q.v @ M.T + d * (WR_ + .03 * (r % 2)) * A(1, 1, 0)
            add(q.use(mat, 40).surface('smooth'))
add = fxbone('wallseal', K)
add([g.rot(90, 0, 0).scale(1, 1, 1) for g in seal_geo(.60)])
add = fxbone('wallring')
add([annulus([.66, .72], [GOLD2, WHITE], [1, 1], 60), annulus([.80, .825], [ACCENT, ACCENT], [1, 1], 60)])
for j in range(16):
    a = TAU * j / 16
    d, e = A(math.sin(a), 0, math.cos(a)), A(math.cos(a), 0, -math.sin(a))
    add(look_flat([d * .88 + e * .030, d * (1.20 if j % 2 == 0 else 1.02), d * .88 - e * .030], [(0, 1, 2)], GOLD2 if j % 2 == 0 else ACCENT))

# ---------------------------------------------------------------- motion

def fxkey(P, name, sc, at, q=None):
    h, k = FXH[name]
    s = tuple(max(x * k, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc * k, HIDDEN)
    P['fx_' + name] = dict(scale=s, loc=tuple(A(*at) - h), rot=deg(q) if q is not None else (0, 0, 0))


aimz = lambda d: Vector((0, 0, 1)).rotation_difference(Vector(unit(d)))
track = lambda tb: (lambda k, f: pchip(tb[k], f))
def soft(R, f, vel, phase, amp=1.0):
    """The robe and the long bookmark behind trail what the body did a moment ago."""
    lean = math.degrees(R.q['hips'].to_euler('XYZ').x)      # cloth hangs straight down however he leans
    for i, b in enumerate(robe):
        v = vel(f - 1.6 * (i + 1))
        R.set(b, Q((-.7 * lean if i == 0 else 0) + np.clip(-v[1] * 60 - v[2] * 8, -9, 9) + amp * 1.5 * math.sin(phase - i * .7), np.clip(v[0] * 60, -8, 8) + amp * 1.3 * math.cos(phase - i * .7), 0))
    for i, b in enumerate(mark):
        v = vel(f - 1.8 * (i + 1))
        R.set(b, Q((-1.3 * lean - 3 if i == 0 else 0) + np.clip(-v[1] * 45 - v[2] * 25, -7, 7) + amp * (1.6 + .8 * i) * math.sin(phase - i * .9 - .5), np.clip(v[0] * 90, -12, 12) + amp * 2 * math.sin(phase - i * .8), 0))


def wings(R, spread, lift, curl):
    """spread turns the wings back (+) or forwards (-); lift raises them; curl closes them at the joints."""
    lift = lift + 11                         # carried high, so that they leave his back free
    for i, b in enumerate(wing):
        k = (.55, .8, 1.0)[i]
        for sd in (1, -1):
            R.set(b if sd > 0 else _flip(b), Q(0, -sd * lift * k * (1 if i == 0 else .6), sd * (spread * (1 if i == 0 else .35) - curl * (.3 if i == 0 else 1))))


# wrist, fingers, palm, elbow, curl
BOOKH = ((.62, -.42, 2.16), (.30, -.95, .05), (-.10, .05, 1), (.55, .55, -.65), 14)
QUILL = ((.66, -.40, 2.42), (.25, -.72, .62), (-.70, -.55, -.35), (.7, .5, -.5), (34, 42, 58, 64))
SCRO = ((.72, -.22, 1.66), (.80, -.55, -.10), (.1, -.2, -1), (.4, .75, -.5), 52)
SEALH = ((.64, -.34, 1.72), (.45, -.88, .10), (-.85, -.35, -.15), (.4, .8, -.45), 62)


def fcurl(t):
    return {k: (v[0], v[1], v[2], v[3], np.full(4, v[4], float) if np.isscalar(v[4]) else A(*v[4])) for k, v in t.items()}


def hands(R, f, p, sd, keys, dy=0.0, spread=3.0, thumb=.5):
    keys = fcurl(keys)
    w, d, n, pl, c = (pchip({k: v[i] for k, v in keys.items()}, f) for i in range(5))
    arm(R, p, sd, w + A(0, 0, dy), d, n, pl, c, spread, thumb)


def props(R, open_book=1.0, leaf=0.0, tilt=(28, 0, 0), swing=0.0):
    """The book hovers over the upper left palm, the scroll hangs from the lower left hand."""
    c = R.point('hand.L', hq('', .06, 0, .02))
    R.set('book', Q(*tilt), c + A(.02, -.03, .15) - BOOK0)
    R.set('leaf', Q(0, -leaf, 0))
    c = R.point('ghand.L', hq('g', .085, .0, .035))
    R.set('scroll', Q(swing, 0, 25), c - SCROLL0)


def stand(c):
    R = Rig()
    R.set('hips', Q(*c['hips']), c['loc'])
    for b in ('chest', 'neck', 'head'):
        R.set(b, Q(*c[b]))
    return R


def done(R):
    P = R.keys()
    for n in FXH:
        P.setdefault('fx_' + n, dict(scale=HIDDEN, loc=tuple(A(0, 0, 1.6) - FXH[n][0])))
    return P


IL = 90
BASE = dict(loc=(0, 0, .06), hips=(0, 0, 0), chest=(-4, 0, 0), neck=(2, 0, 0), head=(-9, 0, 0))


def idle(f):
    t = TAU * f / IL
    s, c = math.sin(t), math.cos(t)
    R = stand(dict(loc=(0, 0, .06 + .045 * s), hips=(.8 * c - .8, 0, 1.5 * s), chest=(-4 + 1.0 * s, 0, 1.5 * s), neck=(2, 0, 0), head=(-9 + 1.5 * math.sin(t - .7) + 1.5 * math.sin(.7), 2 * s, 3 * s)))
    wings(R, -12, 3 * s, 3 * math.sin(t - .5) + 3 * math.sin(.5))
    hands(R, f, '', 1, {0: BOOKH}, .02 * s)
    hands(R, f, '', -1, {0: QUILL}, .02 * math.sin(t - .5) + .02 * math.sin(.5))
    hands(R, f, 'g', 1, {0: SCRO}, .015 * s)
    hands(R, f, 'g', -1, {0: SEALH}, .015 * math.sin(t - .8) + .015 * math.sin(.8))
    lf = pchip({0: 0, 30: 0, 58: 165, 90: 180}, f)
    props(R, leaf=lf, swing=3 * s)
    soft(R, f, lambda q: A(0, 0, .045 * TAU / IL * math.cos(TAU * q / IL)), t)
    return done(R)


track = lambda tb: (lambda k, f: pchip(tb[k], f))

# ---- attack: he writes, the pages run, the cranes strike
AL, HIT = 96, 56
at_ = track(dict(
    loc={0: BASE['loc'], 9: (0, .06, .22), 34: (0, .04, .22), 41: (0, .16, .16), 46: (0, -.20, .16), 66: (0, -.16, .18), 96: BASE['loc']},
    hips={0: (0, 0, 0), 9: (-3, 0, -6), 34: (-1, 0, 4), 41: (-8, 0, 0), 46: (12, 0, 0), 66: (9, 0, 0), 96: (0, 0, 0)},
    chest={0: BASE['chest'], 9: (-7, 0, -8), 34: (-4, 0, 6), 41: (-12, 0, 0), 46: (9, 0, 0), 66: (6, 0, 0), 96: BASE['chest']},
    neck={0: BASE['neck'], 96: BASE['neck']},
    head={0: BASE['head'], 9: (-2, 0, 4), 34: (-4, 0, -4), 41: (2, 0, 0), 46: (-24, 0, 0), 66: (-20, 0, 0), 96: BASE['head']}))
W0, W1 = 10, 34                              # he writes between these frames
SLEN = np.array([np.sum(np.linalg.norm(np.diff(s, axis=0), axis=1)) for s in SIGN])
GAP = .16
TT, tt = [], 0.0
for l in SLEN:
    TT.append((tt, tt + l))
    tt += l + GAP
TOT = tt - GAP
stroke_t = lambda i: tuple(W0 + (W1 - W0) * q / TOT for q in TT[i])


def nib_at(f):
    """Where the nib is in the plane of the sign, and which strokes are written."""
    q = np.clip((f - W0) / (W1 - W0), 0, 1) * TOT
    for i, (a, b) in enumerate(TT):
        if q <= b:
            if q >= a:
                s = SIGN[i]
                x = (q - a) / (b - a) * (len(s) - 1)
                return np.array([np.interp(x, range(len(s)), s[:, k]) for k in range(2)]), i, (q - a) / (b - a)
            p0, p1, u = SIGN[i - 1][-1], SIGN[i][0], (q - TT[i - 1][1]) / GAP
            return p0 * (1 - u) + p1 * u, i, 0.0
    return SIGN[-1][-1], len(SIGN), 0.0


PUSHB = ((.60, -.72, 2.34), (.35, -.92, .20), (-.15, .10, 1), (.6, .4, -.7), 10)
PUSHQ = ((.42, -.80, 2.42), (.05, -.98, .10), (-.65, -.10, -.75), (.75, .4, -.5), (30, 42, 60, 66))
PUSHS = ((.80, -.45, 1.86), (.45, -.80, .40), (-.2, -.75, .6), (.5, .7, -.5), 8)
PUSHG = ((.56, -.62, 1.86), (.10, -.98, .15), (-.95, -.05, -.10), (.6, .7, -.4), 60)
BACKB = ((.74, -.12, 2.22), (.55, -.80, .1), (-.1, .05, 1), (.55, .55, -.65), 14)


def attack(f):
    c = {k: at_(k, f) for k in ('loc', 'hips', 'chest', 'neck', 'head')}
    R = stand(c)
    wings(R, pchip({0: -12, 9: -4, 34: -6, 41: 16, 46: -26, 66: -20, 96: -12}, f), pchip({0: 0, 9: 8, 34: 6, 41: 16, 46: -4, 66: 0, 96: 0}, f), pchip({0: 0, 41: -8, 46: 14, 66: 8, 96: 0}, f))
    hands(R, f, '', 1, {0: BOOKH, 34: BOOKH, 41: BACKB, 46: PUSHB, 66: PUSHB, 88: BOOKH, 96: BOOKH})
    # The writing hand is placed so that the nib runs along the sign.
    p2, i, u = nib_at(f)
    d, n = unit(A(-.15, -.80, .30)), unit(A(-.55, -.30, -.70))
    off = NIB - mir(WRI[''])
    q = framed(mir(d), mir(n)) @ framed(mir(HD), mir(HN)).inverted()
    T = SC + A(p2[0], .03, p2[1]) - rot(q, off)
    W, _ = R.world('chest')
    loc_ = mir(rot(W.inverted(), T - R.point('chest', A(0, 0, 0))))
    iW = lambda v: mir(rot(W.inverted(), mir(v)))
    WRT = (loc_, iW(d), iW(n), (.75, .5, -.45), (30, 40, 58, 64))
    w = ss_(f, 2, W0) - ss_(f, W1, 41)
    base = fcurl({0: QUILL, 34: QUILL, 41: ((.60, -.05, 2.62), (.1, -.35, .9), (-.7, -.6, -.1), (.8, .5, -.2), (30, 42, 60, 66)), 46: PUSHQ, 66: PUSHQ, 88: QUILL, 96: QUILL})
    b = [pchip({k: v[j] for k, v in base.items()}, f) for j in range(5)]
    v = [np.asarray(b[j], float) * (1 - w) + np.asarray(WRT[j], float) * w for j in range(5)]
    arm(R, '', -1, *v, thumb=.5)
    hands(R, f, 'g', 1, {0: SCRO, 34: SCRO, 46: PUSHS, 66: PUSHS, 88: SCRO, 96: SCRO})
    hands(R, f, 'g', -1, {0: SEALH, 34: SEALH, 46: PUSHG, 66: PUSHG, 88: SEALH, 96: SEALH})
    lf = 0
    if 40 <= f <= 66:
        lf = 180 * (((f - 40) / 6.5) % 1)
    props(R, leaf=lf, swing=pchip({0: 0, 41: -10, 46: 24, 56: 10, 66: 14, 96: 0}, f), tilt=(pchip({0: 28, 41: 28, 46: 40, 66: 38, 96: 28}, f), 0, 0))
    soft(R, f, lambda q: at_('loc', q) - at_('loc', q - 1), TAU * f / AL)
    P = done(R)
    # Sign, stroke by stroke; then it flares and flies ahead of the pages.
    fly_ = ss_(f, 43, 52)
    sp = 60 * ss_(f, 42, 52)
    for k in range(len(SIGN)):
        a, b_ = stroke_t(k)
        if a <= f + .5 and f <= 53:
            g = min((f + 1 - a) / max(b_ - a, 1), 1)
            e = 1 + .16 * math.exp(-abs(f - 43) / 2.0)
            z = min(1, (54 - f) / 4)
            grow = (g if k < 2 else max(g, .4))
            fxkey(P, f's{k}', e * z * (.35 + .65 * grow), SC + A(0, -1.0 * fly_, -.35 * fly_), Q(0, sp, 0))
    if W0 - 1 <= f <= W1 + 1:
        fxkey(P, 'spark', .9 + .35 * math.sin(f * 2.2), SC + A(p2[0], -.02, p2[1]), Q(0, 40 * f, 0))
    if 37 <= f <= 53:
        g = pchip({37: .3, 41: 1.0, 45: 1.15, 49: 1.0, 53: .02}, f)
        fxkey(P, 'sun', g, SC + A(0, -1.0 * fly_, -.35 * fly_), Q(0, -5 * (f - 37), 0))
    # River of pages.
    if 42 <= f <= 57:
        ln = pchip({42: .10, 47: .75, 50: 1.0, 53: 1.0, 57: .02}, f)
        th = pchip({42: .25, 46: 1.0, 52: 1.0, 57: .02}, f)
        go_ = pchip({42: 0, 49: 0, 57: 3.4}, f)
        for r in range(3):
            fxkey(P, f'river{r}', (th, th, ln), A(0, -1.35 - go_, 2.10 - .20 * go_ / 2.2), Q(0, -17 * (f - 42), 0))
    # The flock.
    if 47 <= f <= 74:
        for grp in range(3):
            a = 47 + grp
            if f < a:
                continue
            y = pchip({47: -2.2, 52: -4.2, 56: -5.9, 60: -6.9, 74: -8.2}, f - grp * .7)
            z = pchip({47: 2.0, 52: 1.95, 56: 1.45, 60: 1.9, 74: 3.6}, f - grp * .7)
            x = (grp - 1) * pchip({47: 0, 56: .0, 74: 1.4}, f)
            g = pchip({47: .25, 50: 1.0, 66: 1.0, 74: .02}, f - grp * .7)
            nm = 'a' if ((f + grp) // 3) % 2 == 0 else 'b'
            pit = pchip({47: 0, 52: 4, 56: 14, 60: -26, 74: -30}, f)
            fxkey(P, f'cr{grp}{nm}', g, A(x, y, z), Q(pit, 0, (grp - 1) * pchip({56: 0, 74: 16}, f)))
    # Under the target the seal falls.
    if 54 <= f <= 80:
        g = pchip({54: .5, 56: 1.18, 58: 1.10, 75: 1.10, 80: .02}, f)
        z = pchip({54: 1.6, 56: .02, 80: .02}, f)
        fxkey(P, 'stamp', g, A(0, -6.35, z), Q(0, 0, 0))
    if 56 <= f <= 66:
        g = pchip({56: .7, 59: 1.35, 63: 1.5, 66: .02}, f)
        fxkey(P, 'stampring', g, A(0, -6.35, .05), Q(0, 0, 3 * (f - 56)))
    if 56 <= f <= 72:
        g = pchip({56: .3, 60: 1.1, 66: 1.45, 72: .02}, f)
        fxkey(P, 'scatter', g, A(0, -6.35, .35 + .55 * ss_(f, 56, 66)), Q(0, 0, 5 * (f - 56)))
    return P


# ---- defend: a wall of pages, stamped with the seal
DL, G0, G1 = 74, 13, 56
df_ = track(dict(
    loc={0: BASE['loc'], 5: (0, .02, .16), 12: (0, .16, .02), 30: (0, .16, .03), 33: (0, .24, .0), 42: (0, .16, .03), 57: (0, .14, .04), 74: BASE['loc']},
    hips={0: (0, 0, 0), 12: (5, 0, 0), 57: (4, 0, 0), 74: (0, 0, 0)},
    chest={0: BASE['chest'], 5: (-10, 0, 0), 12: (6, 0, 0), 57: (5, 0, 0), 74: BASE['chest']},
    neck={0: BASE['neck'], 74: BASE['neck']},
    head={0: BASE['head'], 12: (-16, 0, 0), 31: (-16, 0, 0), 33: (-9, 0, 0), 42: (-16, 0, 0), 57: (-15, 0, 0), 74: BASE['head']}))
RAISB = ((.70, -.35, 2.40), (.45, -.60, .65), (-.3, -.1, 1), (.6, .5, -.6), 10)
GUARDQ = ((.52, -.60, 2.30), (.05, -.45, .90), (-.35, -.93, -.10), (.85, .4, -.3), (34, 46, 60, 66))
STAMPU = ((.52, -.20, 2.10), (.30, -.55, .78), (-.9, -.2, .2), (.7, .7, .0), 60)
STAMPD = ((.10, -.72, 1.70), (-.30, -.90, .10), (-.35, .15, -.9), (.8, .5, -.4), 60)
GUARDS = ((.62, -.50, 1.78), (.15, -.40, .90), (-.1, -.98, .1), (.7, .6, -.4), 46)


def defend(f):
    c = {k: df_(k, f) for k in ('loc', 'hips', 'chest', 'neck', 'head')}
    R = stand(c)
    wings(R, pchip({0: -12, 5: 6, 12: -14, 57: -13, 74: -12}, f), pchip({0: 0, 5: 10, 12: 6, 57: 5, 74: 0}, f), pchip({0: 0, 5: -6, 12: 14, 57: 12, 74: 0}, f))
    hands(R, f, '', 1, {0: BOOKH, 6: RAISB, 57: RAISB, 74: BOOKH})
    hands(R, f, '', -1, {0: QUILL, 11: GUARDQ, 57: GUARDQ, 74: QUILL})
    hands(R, f, 'g', 1, {0: SCRO, 11: GUARDS, 57: GUARDS, 74: SCRO})
    hands(R, f, 'g', -1, {0: SEALH, 9: STAMPU, 13: STAMPD, 57: STAMPD, 74: SEALH})
    props(R, leaf=180 * (((f - 4) / 6.0) % 1) if 4 <= f <= 28 else 0, swing=pchip({0: 0, 12: 12, 57: 6, 74: 0}, f))
    soft(R, f, lambda q: df_('loc', q) - df_('loc', q - 1), TAU * f / DL)
    P = done(R)
    hit = math.exp(-max(f - 31, 0) / 3.0) * (f >= 31)
    for r in range(5):
        a, z = 2 + 1.7 * r, 57 + 1.2 * (4 - r)
        if a <= f <= z + 6:
            u = min((f - a) / 5.0, 1)
            o = max((f - z) / 6, 0)
            g = pchip({0: .15, .8: 1.05, 1: 1}, u) * (1 - .98 * smoothstep(o, .4, 1))
            tw = (1 if r % 2 else -1) * (70 * (1 - ss_(f, a, a + 6)) + 60 * o)
            fxkey(P, f'wall{r}', g, A(0, .06 * hit * math.cos(r - 2), WZ[r] + .5 * (1 - u) + .5 * o), Q(0, 0, tw + .8 * math.sin(f * .3 + r)))
    if 11 <= f <= 60:
        g = pchip({11: 1.6, 13: 1.06, 15: 1.0, 57: 1.0, 60: .02}, f) * (1 + .06 * hit)
        y = pchip({11: -1.05, 13: -1.72, 60: -1.72}, f)
        fxkey(P, 'wallseal', g, A(0, y, 1.38), Q(6))
    for a in (13, 31):
        if a <= f <= a + 8:
            fxkey(P, 'wallring', pchip({0: .8, 2: 1.15, 5: 1.3, 8: .02}, f - a), A(0, -1.86, 1.38), Q(6, 5 * (f - a), 0))
    return P


# ---- summon: he opens like a book
SL_ = 64
sm_ = track(dict(
    loc={0: (0, .05, -.02), 20: (0, .05, .02), 32: (0, -.03, .30), 44: (0, 0, .20), 64: BASE['loc']},
    hips={0: (10, 0, 0), 20: (10, 0, 0), 32: (-5, 0, 0), 64: (0, 0, 0)},
    chest={0: (20, 0, 0), 20: (20, 0, 0), 32: (-14, 0, 0), 46: (-8, 0, 0), 64: (-4, 0, 0)},
    neck={0: (12, 0, 0), 20: (12, 0, 0), 32: (0, 0, 0), 64: BASE['neck']},
    head={0: (22, 0, 0), 21: (22, 0, 0), 35: (-16, 0, 0), 48: (-12, 0, 0), 64: BASE['head']}))
FOLDB = ((.24, -.50, 2.06), (-.50, -.60, .55), (-.2, .3, .9), (.8, .3, -.5), 24)
FOLDQ = ((.26, -.40, 2.16), (-.55, -.35, .75), (-.2, -.9, .1), (.8, .4, -.4), (34, 46, 58, 64))
FOLDS = ((.22, -.42, 1.80), (-.50, -.70, .30), (.1, .2, -.9), (.8, .5, -.4), 50)
WIDEB = ((.70, -.22, 2.52), (.60, -.45, .66), (-.3, .05, 1), (.6, .5, -.6), 8)
WIDEQ = ((.72, -.12, 2.66), (.45, -.30, .85), (-.6, -.7, .1), (.7, .6, -.3), (30, 42, 58, 64))
WIDES = ((.80, -.20, 1.92), (.80, -.50, .20), (.0, -.75, .65), (.5, .8, -.4), 10)


def summon(f):
    if f == SL_:
        return idle(0)
    R = stand({k: sm_(k, f) for k in ('loc', 'hips', 'chest', 'neck', 'head')})
    wings(R, pchip({0: -52, 19: -54, 33: 12, 44: -4, 64: -12}, f), pchip({0: -16, 19: -16, 33: 14, 44: 7, 64: 0}, f), pchip({0: 34, 19: 36, 33: -10, 44: -3, 64: 0}, f))
    hands(R, f, '', 1, {0: FOLDB, 20: FOLDB, 33: WIDEB, 42: WIDEB, 64: BOOKH})
    hands(R, f, '', -1, {0: FOLDQ, 20: FOLDQ, 33: WIDEQ, 42: WIDEQ, 64: QUILL})
    hands(R, f, 'g', 1, {0: FOLDS, 20: FOLDS, 34: WIDES, 42: WIDES, 64: SCRO})
    hands(R, f, 'g', -1, {0: FOLDS, 20: FOLDS, 34: WIDES, 42: WIDES, 64: SEALH})
    props(R, leaf=180 * ((f / 5.0) % 1) if f < 45 else 0, swing=pchip({0: 0, 33: 16, 48: -5, 64: 0}, f))
    soft(R, f, lambda q: sm_('loc', q) - sm_('loc', q - 1), TAU * f / SL_, 1 - ss_(f, 50, 64))
    P = done(R)
    for r in range(5):              # rows of pages whirl round him, then fly up and away
        a, z = 1 + 1.5 * r, 27 + 1.5 * (4 - r)
        if a <= f <= z + 9:
            o = max((f - z) / 9, 0)
            g = min((f - a + 1) / 6, 1) * (1 + .30 * o) * (1 - .985 * smoothstep(o, .55, 1))
            fxkey(P, f'wall{r}', g, A(0, 0, WZ[r] + 1.1 * o), Q(0, 0, (1 if r % 2 else -1) * (17 * f + 40 * r)))
    if 27 <= f <= 50:               # the seal of light opens behind his head
        g = pchip({27: .2, 33: 1.25, 44: 1.15, 50: .02}, f)
        fxkey(P, 'sun', g, A(0, .62, 2.95 + .2 * (1 - ss_(f, 40, 50))), Q(0, 4 * f, 0))
    if 28 <= f <= 48:
        g = pchip({28: .3, 34: 1.1, 41: 1.5, 48: .02}, f)
        fxkey(P, 'scatter', g, A(0, 0, .5 + 1.3 * ss_(f, 28, 48)), Q(0, 0, 6 * (f - 28)))
    if 28 <= f <= 38:
        fxkey(P, 'stampring', pchip({28: .6, 32: 1.25, 38: .02}, f), A(0, 0, .04), Q(0, 0, 4 * f))
    return P


every = lambda fn, L: {f: fn(f) for f in range(0, L + 1)}
m.clip('idle', IL, every(idle, IL), loop=True)
m.clip('summon', SL_, every(summon, SL_))
m.clip('attack', AL, every(attack, AL), hit=HIT)
m.clip('defend', DL, every(defend, DL), guard=(G0, G1))

if __name__ == '__main__':
    if os.environ.get('TRIS'):
        tally = {}
        for g in m.parts:
            k = (next(iter(g.w[1])), g.mat.split(':')[0])
            tally[k] = tally.get(k, 0) + sum(len(q) - 2 for q in g.f)
            if np.isnan(g.v).any():
                print('NAN', k, len(g.v))
        print(sorted(((n, *k) for k, n in tally.items()), reverse=True)[:45])
        sys.exit()
    m.finish(ao=0 if os.environ.get('FAST') else .4, ao_dist=.3, ao_tint='#3a2a55', card=dict(clip='attack', frame=33, yaw=38, pitch=8, zoom=1.12))

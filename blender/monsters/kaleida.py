"""Kaleida, Mirror Harlequin: a tall trickster in violet and white, with six gilded mirrors spread behind like a fan.

Everything about the figure is counterchanged: what is dark violet on one side is white on the other. The diamonds of the coat
are raised tiles on a gold ground (see `harlequin`). All motion is a function of time, keyed on every frame: `Rig` places
hands and feet in the world, the mirrors fly between slots. Solid effects are modelled small and scaled up by their bone.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

ACCENT = '#ff6fd0'
GLOW = 'glow:' + ACCENT
GOLD0, GOLD1, GOLD2 = '#b8741a', '#f2b632', '#ffe48a'
BLACK0, BLACK1, BLACK2 = '#1c0d3a', '#3a1d78', '#5f38ad'
WHITE0, WHITE1 = '#d9ccf4', '#fffdff'
MAG0, MAG1, MAG2 = '#4d2196', '#7d44d2', '#aa7cf0'
WHITE, LIT = '#ffffff', '#ffd9f0'
BOW = ['#ff3d92', '#ff8a3c', '#ffdc3c', '#3fdf8c', '#33b4ff', '#7d58ff']

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
TAU = 2 * math.pi


def rainbow(t):
    """Clean gradient through the six colours, t in 0..1."""
    t = np.clip(np.asarray(t, float), 0, 1) * (len(BOW) - 1)
    c = np.array([rgb(q) for q in BOW])
    return np.stack([np.interp(t, range(len(BOW)), c[:, k]) for k in range(3)], -1)


class Kaleida(Monster):
    def add(s, geo, *a, **kw):
        if geo.surf is None:
            geo.surface('metal' if geo.mat == 'metal' else 'smooth', 1.5 if geo.mat == 'metal' else 1, .5)
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Kaleida('kaleida', 'Kaleida, Mirror Harlequin', deck='Magician', attribute='LIGHT', type='Spellcaster', level=6,
            atk=2300, defense=2000, accent=ACCENT, range='ranged',
            lore='Six mirrors attend it, and each remembers a different face. '
                 'It bows only once, for by the second bow there is nobody left to applaud.')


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

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, 1.24), (0, 0, 1.36), 'root')
m.bone('spine', (0, 0, 1.36), (0, 0, 1.55), 'hips')
m.bone('chest', (0, 0, 1.55), (0, 0, 1.92), 'spine')
m.bone('neck', (0, .01, 1.94), (0, 0, 2.05), 'chest')
m.bone('head', (0, 0, 2.05), (0, 0, 2.35), 'neck')
SH = A(.205, 0, 1.845)
EL = SH + .33 * unit((.93, .10, -.36))
WR = EL + .32 * unit((.93, -.20, -.32))
m.bone('arm1.L', SH, EL, 'chest')
m.bone('arm2.L', EL, WR, 'arm1.L')
HD = unit(WR - EL)                       # hand: fingers along HD, palm towards HN, thumb towards HT
HN = unit(A(0, 0, -1) - HD * (-HD[2]))
HT = np.cross(HD, HN) * -1
HT = -HT if HT[1] > 0 else HT
hp = lambda a, t, n=0: WR + HD * a + HT * t + HN * n
m.bone('hand.L', WR, hp(.09, 0), 'arm2.L')
FING = [(.094, .034, .048, .042, .0125), (.100, .011, .054, .046, .013), (.096, -.013, .050, .043, .0125), (.086, -.035, .040, .035, .0115)]
for i, (a, t, l1, l2, r) in enumerate(FING):
    p0, p1, p2 = hp(a, t), hp(a + l1, t * 1.12, .004), hp(a + l1 + l2, t * 1.16, .012)
    m.bone(f'f{i}a.L', p0, p1, 'hand.L')
    m.bone(f'f{i}b.L', p1, p2, f'f{i}a.L')
m.bone('tha.L', hp(.028, .036, .006), hp(.062, .068, .016), 'hand.L')
m.bone('thb.L', hp(.062, .068, .016), hp(.100, .084, .024), 'tha.L')
HIP, KNEE, ANK = A(.092, 0, 1.20), A(.110, -.03, .68), A(.115, .02, .13)
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, ANK + A(0, -.20, -.08), 'leg2.L')
HORN = [A(.050, .03, 2.40), A(.15, .06, 2.52), A(.28, .10, 2.52), A(.37, .12, 2.40)]
horn = m.chain('horn', HORN, 'head', '.L')
TAILB = [A(.085, .13, 1.27), A(.125, .235, 1.05), A(.165, .30, .82), A(.20, .335, .58), A(.225, .36, .36)]
TAILS = [A(.165, .02, 1.27), A(.245, .045, 1.08), A(.30, .065, .90), A(.335, .08, .72)]
tailb = m.chain('tb', TAILB, 'hips', '.L')
tails = m.chain('ts', TAILS, 'hips', '.L')
m.mirror_bones()
HUB, FANR, LEAN = A(0, .30, 1.64), .84, 2
FANA = [-102, -75, -48, 48, 75, 102]
Q = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_quaternion()
rot = lambda q, v: A(*(q @ Vector(v)))


def fan(k, open_=1.0, lean=LEAN, r=FANR):
    """Slot k of the peacock fan: place and turn. Mirrors stand on their long axis and face forwards."""
    q = Q(-lean) @ Q(0, FANA[k] * open_)
    return HUB + rot(Q(-lean), (math.sin(math.radians(FANA[k] * open_)) * r, 0, math.cos(math.radians(FANA[k] * open_)) * r)), q


FAN0 = [fan(k) for k in range(6)]
for k, (c, q) in enumerate(FAN0):
    m.bone(f'mir{k}', c, c + A(0, 0, .2), 'root')
GEM0 = A(-.75, -.5, 2.05)
m.bone('prism', GEM0, GEM0 + A(0, 0, .1), 'root')

# ---------------------------------------------------------------- surfaces of the figure

def harlequin(P, nu, nv, col, h, out, w=.90, u0=0.0, half=(0, 1), ends=False, sub=4):
    """Raised diamonds over P: one lattice at (i, j) and one at (i + 1/2, j + 1/2). col(i, j, k) -> (light, dark, material)."""
    done = {}
    t = np.linspace(-1, 1, sub)
    for k in (0, 1):
        for i in range(nu):
            for j in range(nv + 1 - k):
                c = col(i, j, k)
                if c is None:
                    continue
                cu, cv = (i + .5 * k) / nu + u0, (j + .5 * k) / nv
                a, b = np.meshgrid(np.r_[-1, t * .97, 1], np.r_[-1, t * .97, 1], indexing='ij')
                U, V = cu + (a - b) * .25 * w / nu, cv + (a + b) * .25 * w / nv
                V = V if ends else np.clip(V, .012, .988)
                H = np.where((np.abs(a) == 1) | (np.abs(b) == 1), -.004, h)
                p = P(U * TAU, V) + nrm(P, U * TAU, V, out(U, V) if callable(out) else out) * H[..., None]
                n = len(a)
                g = Geo(p.reshape(-1, 3), [(q * n + r, (q + 1) * n + r, (q + 1) * n + r + 1, q * n + r + 1) for q in range(n - 1) for r in range(n - 1)], sharp=40)
                g.uv = np.stack([U.ravel(), V.ravel()], 1)
                o = np.reshape(np.broadcast_to(out(U, V) if callable(out) else np.asarray(out, float), p.shape), (-1, 3))
                q4 = np.array(g.f)
                nn = np.cross(g.v[q4[:, 2]] - g.v[q4[:, 0]], g.v[q4[:, 3]] - g.v[q4[:, 1]])
                if np.sum(nn * (g.v[q4[:, 0]] - o[q4[:, 0]])) < 0:
                    g.f = [q[::-1] for q in g.f]
                g.col[:, :3] = mix(c[1], c[0], smoothstep((a + b).ravel(), -1.8, 1.6))
                done.setdefault(c[2], []).append(g)
    res = []
    for mat, gs in done.items():
        g = join(gs)
        g.uv = np.vstack([q.uv for q in gs])
        res.append(g.use(mat, 40).surface('smooth'))
    return res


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


# Torso.
TRX = lerp1([0, .12, .28, .50, .72, .86, .95, 1], [.158, .142, .122, .150, .196, .190, .120, .070])
TRY = lerp1([0, .12, .28, .50, .72, .86, .95, 1], [.122, .108, .098, .120, .142, .125, .092, .070])
TZ0, TZ1 = 1.20, 1.99


def torso_at(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    c = np.cos(u)
    bust = .016 * np.exp(-((v - .68) / .14) ** 2) * np.maximum(c, 0) ** 2
    return np.stack([TRX(v) * np.sin(u), -(TRY(v) + bust) * c + .010 * np.sin(v * 4), TZ0 + (TZ1 - TZ0) * v], -1)


def torso_w(v):
    z = TZ0 + (TZ1 - TZ0) * v
    a, b, c = smoothstep(z, 1.30, 1.42), smoothstep(z, 1.48, 1.62), smoothstep(z, 1.92, 2.0)
    return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b * (1 - c), 'neck': a * b * c}


TO = lambda U, V: np.stack(np.broadcast_arrays(0 * U, 0 * U, TZ0 + (TZ1 - TZ0) * np.asarray(V, float)), -1)
g = grid(torso_at, np.linspace(0, TAU, 40, endpoint=False), np.linspace(0, 1, 26), True, (0, 0, 1.6))
g.paint(GOLD1).tint(GOLD0, smoothstep(-g.v[:, 2], -1.5, -1.2) * .5)
put(g.use('metal', 180), torso_w(g.uv[:, 1]))


def coat_col(i, j, k, n=6):
    x = ((i + .5 * k) / n) % 1          # 0 in front, 1/4 on his left
    left = 0 < x < .5
    if (j + .5 * k) / 4 > .93:
        return None
    if k:
        return (MAG2, MAG1, 'cloth')
    if x in (0, .5):
        return (WHITE1, WHITE0, 'cloth') if j % 2 else (BLACK2, BLACK1, 'cloth')
    return (WHITE1, WHITE0, 'cloth') if left else (BLACK2, BLACK1, 'cloth')


for g in harlequin(torso_at, 6, 4, coat_col, .008, TO):
    put(g, torso_w(g.uv[:, 1]))

# Buttons down the front, and the clasp on the back that holds the fan of mirrors.
kite = lambda w, a, b: [(0, a), (w, 0), (0, -b), (-w, 0)]
for z, s in ((1.76, 1.0), (1.60, .85), (1.45, .72)):
    v = (z - TZ0) / (TZ1 - TZ0)
    p = torso_at(0., v)
    b = 'chest' if z > 1.55 else 'spine'
    m.add(gold(plate(kite(.034 * s, .046 * s, .046 * s), .02, .010, rings=2)).move(*(p - A(0, .014, 0))), b)
    m.add(plate(kite(.021 * s, .030 * s, .030 * s), .012, .014, rings=1).paint(ACCENT).use(GLOW, 20).move(*(p - A(0, .030, 0))), b)
bk = A(0, .172, 1.72)
m.add(gold(plate(kite(.135, .170, .230), .04, .022, rings=3)).rot(0, 0, 180).move(*bk), 'chest')
m.add(plate(kite(.100, .128, .176), .02, .030, rings=2).grad(MAG0, MAG2).use('gem', 20).rot(0, 0, 180).move(*(bk + A(0, .030, 0))), 'chest')
m.add(plate(kite(.044, .058, .078), .02, .022, rings=1).grad(ACCENT, LIT).use(GLOW, 20).rot(0, 0, 180).move(*(bk + A(0, .064, 0))), 'chest')
for q in (1, -1):
    m.add(gold(tube([bk + A(q * .10, .01, .02), bk + A(q * .20, .05, .07), bk + A(q * .27, .09, .16)], [.020, .017, .010], sides=10)), 'chest')
    m.add(gold(tube([bk + A(q * .10, .01, -.03), bk + A(q * .19, .05, -.04), bk + A(q * .27, .10, -.01)], [.018, .015, .009], sides=10)), 'chest')

# Collar: a pleated fan that stands round the back of the neck.
NB, CN, CA = 15, A(0, .035, 1.925), 112
TILT = Q(-34)


def fan_at(a, r):
    """a degrees from straight up, r metres from the root of the fan. Bowl-shaped: the sides come forwards."""
    a = np.radians(a)
    p = np.stack([np.sin(a) * r, .02 - .22 * (1 - np.cos(a)) * r / .5, np.cos(a) * r], -1)
    return CN + p @ np.array(TILT.to_matrix()).T


wa = 2 * CA / NB
for i in range(NB):
    a0, a1, am = -CA + wa * i, -CA + wa * (i + 1), -CA + wa * (i + .5)
    ln = .47 - .13 * (abs(am) / CA) ** 2
    rs = np.linspace(.085, 1, 6) * ln
    rows = []
    for a, dy, tip in ((a0, 0, .93), (am, -.022, 1.0), (a1, 0, .93)):
        p = fan_at(np.full(6, a), rs * np.where(rs > .9 * ln, tip, 1))
        rows.append(p + rot(TILT, (0, dy, 0)) * np.linspace(.2, 1, 6)[:, None])
    v = np.array(rows)
    g = loft([v[0], v[1], v[2]], thick=.012, sharp=30)
    c = ('#cdb4f7', '#8f62dc') if i % 2 == 0 else (MAG1, MAG0)
    if i == NB // 2:
        c = (BLACK2, BLACK0)
    g.col[:, :3] = mix(c[1], c[0], smoothstep(np.linalg.norm(g.v - CN, axis=1), .08, .40))
    m.add(g.use('cloth', 30).surface('smooth'), 'chest')
    rimp = np.array([v[0][-1], v[1][-1], v[2][-1]])
    m.add(gold(tube(rimp, .0115, sides=8, res=1)).paint(GOLD1), 'chest')
    m.add(gold(ball(.021, 12, 8).move(*v[1][-1])), 'chest')
    if i % 2:
        m.add(gold(tube([v[1][1] + rot(TILT, (0, .010, 0)), v[1][4] + rot(TILT, (0, .010, 0))], .0085, sides=6, res=1)).paint(GOLD1), 'chest')
m.add(gold(ring(.100, .019, 40, 10).scale(1, .95, 1.1).move(0, .008, 1.975)), 'chest')
put(shade(tube([(0, .008, 1.93), (0, .012, 2.02), (0, .012, 2.13)], [.072, .058, .062], sides=22, cap='none', sharp=180), BLACK0, BLACK2).use('cloth').surface('smooth'), {'neck': np.ones(22 * 11)})
# Ruff of small petals under the chin.
for i in range(11):
    a = math.radians(-100 + 20 * i)
    d = A(math.sin(a), -math.cos(a), 0)
    g = plate([(-.036, 0), (.036, 0), (.040, -.05), (0, -.120), (-.040, -.05)], .014, .012, rings=2, res=2)
    c = (WHITE0, WHITE1) if (a < 0) == (i % 2 == 0) else (BLACK1, BLACK2)
    m.add(g.grad(*c).use('cloth').aim(A(0, .008, 1.972) + d * .112, unit(A(0, 0, 1) - d * 1.35), d), 'chest')

# ---------------------------------------------------------------- arms

SL = Limb([SH - unit(EL - SH) * .02, SH * .5 + EL * .5, EL, EL * .5 + WR * .5, WR + HD * .012], [.070, .062, .050, .054, .038], [.515], ['arm1.L', 'arm2.L'])
for q in (0, 1):
    base = grid(SL, np.linspace(0, TAU, 24, endpoint=False), np.linspace(0, 1, 26), True, tuple(EL))
    if np.mean(np.sum(base.normals() * (base.v - SL.out(0, base.uv[:, 1])), 1)) < 0:
        base.f = [f[::-1] for f in base.f]
    side(base.paint(GOLD1).use('metal', 180), SL.w(base.uv[:, 1]), q)
    dark = q == 0        # the left sleeve is black, the right one white
    cc = lambda i, j, k: (MAG2, MAG1, 'cloth') if k else ((BLACK2, BLACK1, 'cloth') if dark else (WHITE1, WHITE0, 'cloth'))
    for g in harlequin(SL, 4, 5, cc, .006, SL.out, u0=.125):
        side(g, SL.w(g.uv[:, 1]), q)

    # Puffed shoulder: ten melon ribs, black and white.
    d = unit(EL - SH)
    c0 = SH + d * .035
    for i in range(10):
        a = np.linspace(TAU * i / 10, TAU * (i + 1) / 10, 6)
        t = np.linspace(.04, .96, 11)
        X = unit(np.cross(d, (0, 0, 1)))
        Y = np.cross(X, d)
        pts = []
        for aa in a:
            bulge = 1 + .10 * math.sin(math.pi * (aa - a[0]) / (a[-1] - a[0])) ** .7
            r = (.052 + .088 * np.sin(np.pi * t) ** .75) * bulge
            pts.append(c0 + np.outer((t - .5) * .235, d) + np.outer(np.cos(aa) * r, X) + np.outer(np.sin(aa) * r, Y))
        g = loft(pts, sharp=180)
        face(g, c0)
        col = (WHITE0, WHITE1) if (i + q) % 2 else (BLACK0, BLACK2)
        g.grad(*col, axis='z')
        gm = g.mirrored() if q else g
        m.add(gm.use('cloth').surface('smooth'), 'arm1.R' if q else 'arm1.L')
    for t, r in ((-.125, .062), (.122, .066)):
        g = gold(ring(r, .014, 28, 8)).paint(GOLD1).aim(c0 + d * t, d)
        m.add(g.mirrored() if q else g, 'arm1.R' if q else 'arm1.L')

    # Flared cuff with a turned-back edge.
    f = unit(WR - EL)
    pr = [(.040, .0), (.046, -.004), (.050, .01), (.056, .05), (.072, .10), (.094, .135), (.100, .140), (.098, .148), (.088, .143), (.064, .105), (.044, .06)]
    g = lathe(pr, 32, res=2, sharp=60)
    g.col[:, :3] = mix(MAG0, MAG1, smoothstep(g.v[:, 2], 0, .12))
    g.aim(WR - f * .135, f)
    m.add((g.mirrored() if q else g).use('cloth').surface('smooth'), 'arm2.R' if q else 'arm2.L')
    for r, z in ((.052, .006), (.0985, .143)):
        g = gold(ring(r, .0095, 32, 8)).paint(GOLD1).aim(WR - f * .135 + f * z, f)
        m.add(g.mirrored() if q else g, 'arm2.R' if q else 'arm2.L')

hand = [ball((.048, .040, .019), 20, 12).aim(hp(.05, 0), HN, HT),
        tube([hp(-.05, 0), hp(.0, 0), hp(.05, .002), hp(.092, 0)], [(.026, .024), (.030, .022), (.043, .018), (.044, .014)], sides=18, up=HN)]
for i, (a, t, l1, l2, r) in enumerate(FING):
    hand.append(tube([hp(a - .02, t * .95), hp(a, t), hp(a + l1, t * 1.12, .004), hp(a + l1 + l2, t * 1.16, .012)], [r, r * 1.02, r * .92, r * .60], sides=12))
hand.append(tube([hp(.012, .018, .004), hp(.028, .036, .006), hp(.062, .068, .016), hp(.100, .084, .024)], [.017, .018, .0145, .009], sides=12))
hand = fuse(hand, voxel=.0052, smooth=4, tris=3600).use('cloth').surface('smooth')
HB = ['hand.L', 'tha.L', 'thb.L'] + [f'f{i}{k}.L' for i in range(4) for k in 'ab']
shade(hand, WHITE0, WHITE1)
m.add(hand, bones=HB, power=7)
g = hand.mirrored()
shade(g, BLACK0, BLACK2)
m.add(g, bones=[_flip(b) for b in HB], power=7)

# ---------------------------------------------------------------- legs

LG = Limb([HIP + A(-.004, 0, .05), HIP * .5 + KNEE * .5 + A(.006, -.012, 0), KNEE, KNEE * .55 + ANK * .45 + A(.004, .022, 0), ANK + A(0, 0, -.03)],
          [.098, .080, .053, .056, .034], [.505, .985], ['leg1.L', 'leg2.L', 'foot.L'])
for q in (0, 1):
    lo, hi = ((WHITE0, WHITE1) if q else (BLACK0, BLACK2))
    g = grid(LG, np.linspace(0, TAU, 28, endpoint=False), np.linspace(0, 1, 34), True, tuple(KNEE))
    if np.mean(np.sum(g.normals() * (g.v - LG.out(0, g.uv[:, 1])), 1)) < 0:
        g.f = [f[::-1] for f in g.f]
    shade(g, lo, hi, (.4, -.5, .8))
    side(g.use('cloth', 180).surface('smooth'), LG.w(g.uv[:, 1]), q)
    # A column of diamonds down the thigh, outside.
    ccol = lambda i, j, k: (MAG2, MAG1, 'cloth') if k == 0 and 0 < j < 4 and i == 0 else None
    TH_ = lambda u, v: LG(u, .06 + np.asarray(v) * .42)
    for uu in (.25, .0, .5):
        for g in harlequin(TH_, 5, 4, ccol, .008, lambda U, V: LG.out(U, .06 + np.asarray(V) * .42), u0=uu + .0, w=.86):
            side(g, LG.w(.06 + g.uv[:, 1] * .42), q)
    # Garter and tall boot.
    k = KNEE
    for z, r, s in ((.545, .060, .013), (.578, .0595, .008)):
        c, t = LG.at(z, LG.c), unit(LG.at(z + .01, LG.c) - LG.at(z - .01, LG.c))
        g = gold(ring(r, s, 30, 8)).paint(GOLD1).aim(c, t)
        m.add(g.mirrored() if q else g, 'leg2.R' if q else 'leg2.L')
    lo, hi = ((BLACK0, BLACK2) if q else (WHITE0, WHITE1))
    BT = lambda u, v: (lambda c, p: c + (p - c) * (1 + (.16 + .30 * np.maximum(1 - np.asarray(v) / .22, 0) ** 1.6))[..., None])(LG.at(.63 + np.asarray(v) * .37, LG.c), LG(u, .63 + np.asarray(v) * .37))
    pt = lambda u, v: BT(u, np.broadcast_arrays(u, v)[1])
    g = grid(pt, np.linspace(0, TAU, 28, endpoint=False), np.linspace(0, 1, 14), True, tuple(LG.at(.8, LG.c)))
    if np.mean(np.sum(g.normals() * (g.v - LG.out(0, .63 + g.uv[:, 1] * .37)), 1)) < 0:
        g.f = [f[::-1] for f in g.f]
    shade(g, lo, hi, (.4, -.5, .8))
    side(g.use('cloth', 180).surface('leather', 1, .3), LG.w(.63 + g.uv[:, 1] * .37, .03), q)
    c, t = LG.at(.632, LG.c), unit(LG.at(.64, LG.c) - LG.at(.62, LG.c))
    g = gold(ring(np.linalg.norm(pt(A(0.), A(0.))[0] - c), .0105, 30, 8)).paint(GOLD1).aim(c, t)
    m.add(g.mirrored() if q else g, 'leg2.R' if q else 'leg2.L')
    # Shoe: long, pointed, the tip curled over a gold ball.
    sh = tube([ANK + A(0, .055, -.055), ANK + A(0, .01, -.060), ANK + A(0, -.09, -.080), ANK + A(0, -.20, -.092), ANK + A(0, -.30, -.070), ANK + A(0, -.355, -.005), ANK + A(0, -.335, .045)],
              [(.036, .050), (.045, .062), (.050, .046), (.040, .030), (.024, .021), (.014, .014), (.009, .009)], sides=18, res=5)
    sh.v[:, 2] = np.maximum(sh.v[:, 2], .006)
    shade(sh, lo, hi, (.2, -.3, .9))
    sole = tube([ANK + A(0, .075, -.118), ANK + A(0, -.09, -.118), ANK + A(0, -.24, -.110)], [(.040, .012), (.054, .012), (.030, .010)], sides=14, res=5)
    for g, mat in ((sh, 'cloth'), (gold(sole).paint(GOLD1), 'metal')):
        g.use(mat, 180)
        m.add(g.mirrored() if q else g, 'foot.R' if q else 'foot.L')
    m.add((gold(ball(.026, 14, 10)).move(*((ANK + A(0, -.322, .062)) * (-1 if q else 1, 1, 1)))), 'foot.R' if q else 'foot.L')
g = ball((.150, .112, .10), 28, 16).move(0, 0, 1.205)
shade(g, BLACK0, BLACK2)
g.tint(WHITE1, smoothstep(-g.v[:, 0], -.002, .002))
m.add(g.use('cloth').surface('smooth'), 'hips')

# ---------------------------------------------------------------- belt, peplum and coat tails

BL = lambda u, v: np.stack([(.166 - .02 * v) * np.sin(u), -(.132 - .02 * v) * np.cos(u), 1.245 + .07 * v - .02 * np.cos(u) ** 2 * (1 - v)], -1)
g = grid(lambda U, V: BL(U, V) + nrm(BL, U, V, (0, 0, 1.28)) * (.012 * np.sin(np.clip(V, .02, .98) * np.pi) ** .3)[..., None], np.linspace(0, TAU, 48, endpoint=False), np.linspace(0, 1, 9), True, (0, 0, 1.28))
m.add(gold(g).use('metal', 60), 'hips')
m.add(gold(plate(kite(.062, .072, .072), .03, .018, rings=3)).move(0, -.158, 1.275), 'hips')
m.add(plate(kite(.040, .048, .048), .02, .022, rings=2).grad(MAG1, MAG2).use('gem', 20).move(0, -.182, 1.275), 'hips')
for i in range(12):
    a = TAU * (i + .5) / 12
    d = unit(A(math.sin(a) * .166, -math.cos(a) * .132, 0))
    p = BL(a, 0.) + d * .004
    ln = .185 + .05 * (1 - math.cos(a)) / 2
    g = plate([(-.044, .012), (.044, .012), (.060, -.45 * ln), (0, -ln), (-.060, -.45 * ln)], .014, .016, rings=2)
    left = math.sin(a) > 0
    c = (MAG0, MAG1) if i % 2 else ((WHITE0, WHITE1) if left else (BLACK0, BLACK2))
    ax = unit(A(0, 0, 1) - d * .75)
    m.add(g.grad(*c).use('cloth').surface('smooth').aim(p, ax, d), 'hips')
    m.add(gold(ball(.016, 12, 8)).move(*(p - ax * (ln + .008))), 'hips')


def tail(knots, names, w0, w1, wtip, rows, cols, flare, q):
    """A coat tail along a chain: gold ground, harlequin outside, magenta lining, gold edge."""
    sp = spline(knots, 8)
    n = len(sp)
    T = np.gradient(sp, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    o = unit(sp[0] * (1, 1, 0))
    S = np.cross(T, o)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    O = np.cross(S, T)
    t = np.linspace(0, 1, n)
    wd = np.where(t < wtip, w0 + (w1 - w0) * smoothstep(t, 0, wtip), w1 * np.clip((1 - t) / (1 - wtip), 0, 1) ** .9)

    def P(u, v):          # u in turns: -.5 .. .5 across
        x, v = np.broadcast_arrays(np.asarray(u, float) / math.pi, np.asarray(v, float))
        x = np.clip(x, -1, 1)
        w = np.interp(v, t, wd)
        L = lambda arr: np.stack([np.interp(v, t, arr[:, k]) for k in range(3)], -1)
        return L(sp) + L(S) * (x * w)[..., None] - L(O) * (flare * x * x * w)[..., None]
    outs = []
    base = grid(P, np.linspace(-np.pi, np.pi, 9), np.linspace(0, 1, 18))
    back = Geo(base.v.copy(), [f[::-1] for f in base.f], sharp=180)
    face(base, tuple(sp[n // 2] - O[n // 2] * 3))
    face(back, tuple(sp[n // 2] + O[n // 2] * 3))
    back.v -= np.repeat(np.stack([np.interp(np.linspace(0, 1, 18), t, O[:, k]) for k in range(3)], 1)[None], 9, 0).reshape(-1, 3) * .012
    outs.append(base.paint(GOLD1).use('metal', 180))
    outs.append(back.grad(MAG0, MAG1).use('cloth', 180).surface('smooth'))
    e = np.linspace(0, 1, 20)
    path = np.vstack([P(np.full(20, -np.pi), e), P(np.full(20, np.pi), e)[::-1][1:]])
    outs.append(gold(tube(path, .0105, sides=8, res=1)).paint(GOLD1))
    outs.append(gold(ball(.030, 14, 10)).move(*(sp[-1] + T[-1] * .02)))
    cc = lambda i, j, k: (MAG2, MAG1, 'cloth') if k else ((WHITE1, WHITE0, 'cloth') if (q == 0) else (BLACK2, BLACK1, 'cloth'))

    Pc = lambda u, v: P((np.asarray(u) - np.pi), v)
    outw = lambda U, V: Pc(np.asarray(U) * TAU, V) - np.stack([np.interp(V, t, O[:, k]) for k in range(3)], -1)
    for g in harlequin(Pc, cols, rows, cc, .007, outw, w=.88, u0=(.5 / cols)):
        outs.append(g)
    for g in outs:
        g = g.mirrored() if q else g
        g.w = None
        m.add(g, bones=[_flip(b) for b in names] if q else names, power=5)


for q in (0, 1):
    tail(TAILB, tailb, .075, .150, .62, 6, 2, .30, q)
    tail(TAILS, tails, .085, .125, .55, 4, 2, .35, q)

# ---------------------------------------------------------------- head: mask and cap

HZ = 2.215
MW = lerp1([0, .06, .2, .45, .72, 1.0], [.006, .040, .074, .104, .118, .112])
MD = lerp1([0, .06, .2, .45, .72, 1.0], [.122, .126, .126, .128, .130, .120])


def relief(X, Z):
    ax = np.abs(X)
    nz = np.interp(Z, [-.040, -.030, -.020, .045, .070], [0, .018, .032, .008, 0])
    nose = nz * np.exp(-(X / np.interp(Z, [-.035, -.01, .05], [.016, .012, .009])) ** 2)
    bz = .066 + .020 * np.sin(np.clip(ax / .09, 0, 1) * np.pi * .8)
    brow = .009 * np.exp(-((Z - bz) / .011) ** 2) * smoothstep(ax, .108, .08) * smoothstep(ax, 0, .014)
    E = np.exp(-((ax - .048) / .030) ** 2 - ((Z - .026) / .022) ** 2)
    cheek = .014 * np.exp(-((ax - .066) / .024) ** 2 - ((Z + .030) / .024) ** 2)
    mz = -.098 + 9.0 * X ** 2
    mouth = -.008 * np.exp(-((Z - mz) / .012) ** 2) * smoothstep(ax, .074, .060) + .007 * np.exp(-((Z - mz + .022) / .010) ** 2) * smoothstep(ax, .05, .02)
    chin = .012 * np.exp(-(X / .020) ** 2 - ((Z + .142) / .018) ** 2)
    return nose + brow - .013 * E + cheek + mouth + chin


def mask_at(ph, v):
    ph, v = np.broadcast_arrays(np.asarray(ph, float), np.asarray(v, float))
    c, s = np.cos(ph), np.sin(ph)
    X, Z = MW(v) * np.sign(s) * np.abs(s) ** .92, -.172 + .292 * v
    y = MD(v) * np.sign(c) * np.abs(c) ** .82
    return np.stack([X, -y - relief(X, Z) * np.maximum(c, 0) ** .5, Z + HZ], -1)


for q in (1, -1):
    an = np.radians(100) * np.linspace(0, 1, 36) ** 1.15 * q
    g = grid(mask_at, an, np.linspace(0, 1, 70), out=(0, 0, HZ))
    if q > 0:
        g.paint(WHITE1).tint(WHITE0, smoothstep(np.abs(g.v[:, 0]), .07, .118) * .8)
    else:
        g.paint(BLACK1).tint(BLACK2, smoothstep(g.v[:, 2] - HZ, -.1, .1) * .5)
    m.add(g.use('bone', 180).surface('smooth', 1, .2), 'head')
v_of = lambda z: (z + .172) / .292
ph_of = lambda x, v: np.arcsin(np.clip(np.sign(x) * (np.abs(x) / MW(v)) ** (1 / .92), -1, 1))


def on_face(x, z, lift):
    v = v_of(np.asarray(z, float))
    return mask_at(ph_of(np.asarray(x, float), v), v) - np.stack(np.broadcast_arrays(0. * np.asarray(x), lift, 0.), -1)


def decal(X, Z, lift):
    """A patch on the face from grids of x and z."""
    p = on_face(X, Z, lift)
    n, k = X.shape
    g = Geo(p.reshape(-1, 3), [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(n - 1) for j in range(k - 1)], sharp=180)
    return face(g, (0, .2, HZ))


# Gold seam, counterchanged diamonds round the eyes, smiling eyes, wide grin.
zz = np.linspace(-.165, .118, 34)
m.add(gold(tube(on_face(0 * zz, zz, .001), .0058, sides=8, res=1, sharp=180)).paint(GOLD1), 'head')
for q in (1, -1):
    ink, light = ((BLACK1, BLACK2) if q > 0 else (WHITE0, WHITE1))
    a, b = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 11), indexing='ij')
    X, Z = .048 + (a - b) * .5 * .036, .024 + (a + b) * .5 * .072
    edge = np.maximum(np.abs(a), np.abs(b)) == 1
    g = decal(q * X, Z, np.where(edge, -.002, .0035))
    m.add(g.paint(light if q < 0 else BLACK1).use('bone').surface('smooth'), 'head')
    # Eye: a narrow slanted blade of light.
    s, t = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 5), indexing='ij')
    th = .0125 * np.sqrt(np.clip(1 - s ** 2, 0, 1)) + .0004
    X, Z = .048 + s * .027, .0225 + .0085 * s + (t - .5) * th * (1.05 - .35 * s)
    g = decal(q * X, Z, .0075)
    m.add(g.paint(ACCENT).tint('#ffe3f4', (1 - np.abs(t.ravel() - .5) * 1.6) * (1 - s.ravel() ** 2)).use(GLOW), 'head')
    s, t = np.meshgrid(np.linspace(.03, 1, 16), np.linspace(0, 1, 5), indexing='ij')
    xx = s * .072
    mz = -.100 + 9.0 * xx ** 2
    th = .017 * np.sqrt(np.clip(1 - s ** 2, 0, 1)) + .0005
    g = decal(q * xx, mz + (t - .3) * th, .0045)
    m.add(g.paint(BLACK1 if q > 0 else WHITE1).use('bone').surface('smooth'), 'head')
    m.add(tube(on_face(q * np.linspace(.0, .080, 14), -.1065 + 9.0 * np.linspace(0, .080, 14) ** 2, .003), np.interp(np.linspace(0, 1, 14), [0, .8, 1], [.0052, .0052, .002]), sides=8, res=1, sharp=180).paint(MAG1).use('gem'), 'head')
    m.add(gold(ball(.0095, 10, 8)).move(*on_face(q * .083, -.040, .004)), 'head')
    x = np.linspace(.016, .096, 10)
    m.add(tube(on_face(q * x, .058 + .30 * np.clip(x - .016, 0, .055) - .25 * np.maximum(x - .071, 0), .001), np.interp(x, [.016, .05, .096], [.0045, .0065, .003]), sides=8, res=2, sharp=180).paint(BLACK1 if q > 0 else WHITE1).use('bone').surface('smooth'), 'head')
m.add(plate(kite(.018, .024, .030), .012, .012, rings=1).paint(ACCENT).use(GLOW, 20).move(*(on_face(0., .104, .010))), 'head')
m.add(ball((.100, .112, .15), 24, 14).move(0, .010, HZ - .005).paint(BLACK0).use('cloth').surface('smooth'), 'head')

# Cap: two halves in the colour the mask lacks there, a rolled gold brim, two long points with gold balls.
for q in (1, -1):
    ph = np.linspace(0, np.pi, 24)

    def cap_at(u, v):
        a = v * np.pi / 2
        r = np.cos(a) ** .85
        return np.stack([q * .128 * r * np.sin(u), -.134 * r * np.cos(u) + .010, HZ + .098 - .105 * (1 - np.cos(u)) / 2 * (1 - v) + .115 * np.sin(a)], -1)
    g = grid(cap_at, ph, np.linspace(0, .995, 12), out=(0, 0, HZ + .05))
    c = (BLACK0, BLACK2) if q > 0 else (WHITE0, WHITE1)
    m.add(g.grad(*c).use('cloth', 180).surface('smooth'), 'head')
    nape = grid(lambda u, v: np.stack([q * (.126 - .012 * v) * np.sin(u), -.132 * np.cos(u) + .010 - .004 * v, HZ - .007 - .125 * v + .05 * (1 + np.cos(u))], -1), np.linspace(np.pi * .5, np.pi, 14), np.linspace(-.25, 1, 7), out=(0, 0, HZ))
    m.add(nape.grad(*c).use('cloth', 180).surface('smooth'), 'head')
    rr = np.array([.066, .064, .056, .044, .030, .018, .012])
    hp_ = spline(HORN, 2)
    g = tube(np.vstack([hp_[0] - A(.02, .0, .06), hp_[1:]]), np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, 7), rr), sides=18, res=5)
    g.v[:, 0] *= q
    if q < 0:
        g.f = [f[::-1] for f in g.f]
    g.grad(*c)
    m.add(g.use('cloth', 180).surface('smooth'), bones=['head'] + [b if q > 0 else _flip(b) for b in horn], power=6)
    e = HORN[-1] * (q, 1, 1)
    m.add(gold(ball(.038, 18, 12)).move(*(e - A(0, 0, .030))), horn[-1] if q > 0 else _flip(horn[-1]))
    for i, t in enumerate((.36, .68)):
        sp = spline(HORN, 10)
        j = int(t * (len(sp) - 1))
        g = gold(ring(np.interp(t, [0, .5, 1], [.062, .042, .016]) + .001, .0095, 24, 8)).paint(GOLD1).aim(sp[j], sp[j + 1] - sp[j - 1])
        m.add(g if q > 0 else g.mirrored(), (horn[1] if i else horn[0]) if q > 0 else _flip(horn[1] if i else horn[0]))
u = np.linspace(0, TAU, 45)[:-1]
brim = np.stack([.133 * np.sin(u), -.140 * np.cos(u) + .010, HZ + .100 - .105 * (1 - np.cos(u)) / 2], 1)
g = tube(np.vstack([brim, brim[:2]]), .0125, sides=8, res=1, cap='none', sharp=180)
m.add(gold(g).paint(GOLD1), 'head')

# ---------------------------------------------------------------- mirrors

ML, MS, MWD = .50, .36, .180            # outer point, inner point, half width


def kite_pts(s, n=5):
    c = [A(0, ML), A(MWD, .06), A(0, -MS), A(-MWD, .06)]
    p = np.vstack([np.linspace(c[i], c[(i + 1) % 4], n, endpoint=False) for i in range(4)])
    return p * s


def mirror_parts():
    out = []
    n = len(kite_pts(1))
    for s in (-1, 1):
        rows, ys = [1.0, .80, .78, .5, .25], [.004, .020, .024, .024, .024]
        v = np.vstack([np.stack([kite_pts(r)[:, 0], np.full(n, s * y), kite_pts(r)[:, 1]], 1) for r, y in zip(rows, ys)] + [A(0, s * .024, 0)[None]])
        f = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(4) for j in range(n)] + [(4 * n + j, 4 * n + (j + 1) % n, 5 * n) for j in range(n)]
        g = Geo(v, f, sharp=12)
        face(g, (0, -s, 0))
        t = (g.v[:, 2] + MS) / (ML + MS) + g.v[:, 0] * s * .55
        g.col[:, :3] = rainbow(t)
        g.tint(WHITE, np.r_[np.repeat([.55, .30, .10, .10, .10], n), .10])
        rim = Geo(g.v[:3 * n].copy(), [q for q in g.f if max(q) < 3 * n], g.col[:3 * n].copy(), sharp=12)
        pane = Geo(g.v.copy(), [q for q in g.f if max(q) >= 3 * n], g.col.copy(), sharp=180)
        pane.col[:, :3] = rainbow(t) * .60 + .03
        out += [rim.use('gem', 12).surface('smooth'), pane.use(GLOW)]
    o = kite_pts(1.0, 4)
    p = np.stack([o[:, 0], 0 * o[:, 0], o[:, 1]], 1)
    fr_ = []
    c = [A(0, 0, ML), A(MWD, 0, .06), A(0, 0, -MS), A(-MWD, 0, .06)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        fr_.append(gold(tube([a, a * .5 + b * .5, b], [(.019, .030)] * 3, sides=8, res=1, up=(0, 1, 0))))
    for i, r in enumerate((.036, .032, .040, .032)):
        fr_.append(gold(ball(r, 14, 10).move(*c[i])))
    for q in (1, -1):       # small scrolls beside the inner point
        fr_.append(gold(tube([A(q * .012, 0, -MS - .01), A(q * .055, 0, -MS - .035), A(q * .085, 0, -MS + .015), A(q * .058, 0, -MS + .045)], [.016, .014, .011, .008], sides=8, res=4)))
    fr_.append(gold(plate(kite(.030, .050, .040), .05, .016, rings=1)).move(0, 0, ML + .045))
    out.append(join(fr_).use('metal', 60))
    return out


for k, (c, q) in enumerate(FAN0):
    M = np.array(q.to_matrix())
    for g in mirror_parts():
        g.v = g.v @ M.T + c
        m.add(g, f'mir{k}')

# A small prism turns above his raised hand.
g = lathe([(0, -.085), (.052, 0), (0, .085)], 6, sharp=10)
g.col[:, :3] = rainbow(np.arange(len(g.v)) / (len(g.v) - 1))
g = Geo(g.v[[i for f in g.f for i in f]], [tuple(range(3 * i, 3 * i + 3)) for i in range(len(g.f))], g.col[[i for f in g.f for i in f]], sharp=10) if all(len(f) == 3 for f in g.f) else g
m.add(g.use('gem', 10).surface('smooth').move(*GEM0), 'prism')
m.add(gold(ring(.066, .0085, 28, 8)).paint(GOLD1).move(*GEM0), 'prism')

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

    def fingers(s, sd, curl, spread=3.0, thumb=.4):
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
            s.q[k + ('.L' if sd > 0 else '.R')] = q
        s._w = {}

    def keys(s):
        out = {}
        for b in set(s.q) | set(s.loc) | set(s.sc):
            out[b] = dict(rot=deg(s.q.get(b, Quaternion())), loc=tuple(s.loc.get(b, A(0, 0, 0))))
            if b in s.sc:
                out[b]['scale'] = s.sc[b]
        return out


FD, FN = unit(A(0, -1, 0)), A(0, 0, 1)      # a foot points forwards, its top looks up
mir = lambda v: A(-v[0], v[1], v[2])


def arm(R, sd, wrist, d, n, pole, curl, spread=3.0, world=False, thumb=.4):
    """Hand to a place given for the left side in the chest's rest space (or in the world)."""
    f = (lambda v: A(*v)) if sd > 0 else mir
    W, _ = R.world('chest')
    if world:
        T, d, n, pole = f(wrist), f(d), f(n), f(pole)
    else:
        T, d, n, pole = R.point('chest', f(wrist)), rot(W, f(d)), rot(W, f(n)), rot(W, f(pole))
    e0 = (HD, HN) if sd > 0 else (mir(HD), mir(HN))
    s = '.L' if sd > 0 else '.R'
    R.limb(('arm1' + s, 'arm2' + s, 'hand' + s), T, pole, (d, n), e0)
    R.fingers(sd, curl, spread, thumb)


def leg(R, sd, at, yaw=0, pitch=0, knee=0, lift=0):
    """Foot to a place on the ground. yaw turns the toes outwards, pitch lowers them (on tiptoe the heel rises)."""
    s = '.L' if sd > 0 else '.R'
    q = Q(0, 0, sd * yaw) @ Q(pitch)
    # Keep the ball of the foot on the ground while the heel comes up.
    ball_ = A(0, -.12, -.12)
    T = A(at[0], at[1], ANK[2] + lift) + rot(Q(0, 0, sd * yaw), ball_) - rot(q, ball_)
    a = math.radians(sd * (yaw + knee))
    R.limb(('leg1' + s, 'leg2' + s, 'foot' + s), T, (math.sin(a), -math.cos(a), .12), (rot(q, FD), rot(q, FN)), (FD, FN), twist=0)

# ---------------------------------------------------------------- the second image, for the defence

# Hand poses: wrist, fingers towards, palm towards, elbow towards, curl
HIPH = ((.26, -.02, 1.36), (-.55, -.62, -.40), (-.75, .20, -.35), (.9, .55, -.1), 34)
SHOW = ((.50, -.36, 1.98), (.38, -.55, .66), (-.28, .38, .85), (.55, .25, -.85), 20)


def hands(keys, f, R, sd, world=False, dy=0.0, spread=3.0):
    w, d, n, p = (pchip({k: v[i] for k, v in keys.items()}, f) for i in range(4))
    arm(R, sd, w + A(0, 0, dy), d, n, p, pchip({k: v[4] for k, v in keys.items()}, f), spread, world)


FEET = ((.20, -.12), 34, (-.10, .07), 26)        # left place and yaw, right place and yaw
BASE = dict(loc=(-.05, .0, -.045), hips=(0, -5, -8), spine=(-2, 5, 5), chest=(-5, 5, 8), neck=(2, -2, -2), head=(-9, -5, -6))


def stand(c, f=0.0, breathe=0.0):
    """Body, head and legs from a control set."""
    R = Rig()
    R.set('hips', Q(*c['hips']), c['loc'])
    for b in ('spine', 'chest', 'neck', 'head'):
        R.set(b, Q(*c[b]))
    ft = c.get('feet', FEET)
    leg(R, 1, ft[0], ft[1], c.get('lp', 0), 8, c.get('ll', 0))
    leg(R, -1, ft[2], ft[3], c.get('rp', 0), 4, c.get('rl', 0))
    return R


def ghost(parts, tris, k):
    """The figure in its idle pose as one light solid, for the image that steps out of the prism."""
    R = stand(BASE)
    arm(R, 1, *SHOW)
    arm(R, -1, *HIPH)
    gs = []
    for g in parts:
        W = m._weights(g)
        v = np.zeros_like(g.v)
        for b, w in W.items():
            q, p = R.world(b)
            v += (((g.v - m.bones[b][0]) @ np.array(q.to_matrix()).T) + p) * w[:, None]
        gs.append(Geo(v, g.f, sharp=180))
    n = sum(len(q) - 2 for g in gs for q in g.f)
    g = join([q.decimate(max(12, int(sum(len(x) - 2 for x in q.f) * tris / n))) for q in gs])
    g.v[:, 0] *= -1         # a mirror image
    g.f = [f[::-1] for f in g.f]
    g.col[:, :3] = rainbow(g.v[:, 2] / 2.6 + g.v[:, 0] * .15)
    g.tint(WHITE, smoothstep(g.normals()[:, 2], .2, 1) * .45)
    return g


FIG = [g for g in m.parts if not next(iter(m._weights(g))).startswith(('mir', 'prism')) and g.sharp != 40 and len(g.f) > 20
       and (g.mat in ('cloth', 'bone') or (g.mat == 'metal' and g.sharp == 180))]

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


def rosette(R, n=12, al=.92, z=0.0, hub=True):
    """A flat kaleidoscope flower on the ground plane: clean triangles in n sectors, white lines between."""
    out = []
    pol = lambda r, a: (math.sin(a) * r, -math.cos(a) * r, z)
    s = TAU / n
    bands = [(.0, .20, .30, 0), (.30, .46, .56, 2), (.56, .74, .84, 4), (.84, .94, 1.0, 1)]
    for r0, rm, r1, c in bands:
        for i in range(n):
            a = s * i
            v = [pol(R * r0, a), pol(R * rm, a + s * .46), pol(R * r1, a), pol(R * rm, a - s * .46)]
            col = rainbow(((c + i * 2) % 6) / 5)
            out.append(see(Geo(v, [(0, 1, 2, 3)], sharp=180), col, al))
            if r1 < 1:
                r2 = r1 + (rm - r0) * .55
                v = [pol(R * rm * 1.03, a + s * .5), pol(R * r1 * 1.0, a + s * .5 + s * .34), pol(R * min(r2, .97), a + s * .5), pol(R * r1 * 1.0, a + s * .5 - s * .34)]
                out.append(see(Geo(v, [(0, 1, 2, 3)], sharp=180), rainbow(((c + 3 + i * 2) % 6) / 5) * .55 + .45, al))
    return [join(out)]


def ground_ring(R, w, col, al=1.0, n=72, z=.004):
    g = annulus([R - w, R], [col, col], [al, al], n, y=0)
    return g.rot(90, 0, 0).move(0, 0, z)


add = fxbone('floor')           # flower under his feet
add(rosette(1.0, 12, .80) + [ground_ring(1.06, .035, GOLD2), ground_ring(1.0, .012, WHITE)])
add = fxbone('bloom')           # flower on the ground where the star strikes
add(rosette(1.0, 16, .95) + [ground_ring(1.09, .045, WHITE), ground_ring(.58, .018, WHITE, z=.006), ground_ring(.30, .014, WHITE, z=.006)])
# Ray: seven pieces, each from mirror to mirror.
for i in range(7):
    add = fxbone(f'ray{i}')
    core = tube([(0, 0, 0), (0, 0, 1)], .022, sides=8, res=1, cap='flat', sharp=180)
    glow = tube([(0, 0, 0), (0, 0, .5), (0, 0, 1)], .050, sides=10, res=1, cap='none', sharp=180)
    add([see(core, WHITE, 1), see(glow, BOW[i % 6], .55)])
for i in range(6):              # a flash on each mirror it meets
    add = fxbone(f'hit{i}')
    pts = []
    for j in range(8):
        a, r = TAU * j / 8, (.30 if j % 2 == 0 else .16)
        d, e = A(math.sin(a), 0, math.cos(a)), A(math.cos(a), 0, -math.sin(a))
        pts.append(see(Geo([d * r, e * .032, -d * .02, -e * .032], [(0, 1, 2, 3)], sharp=180), WHITE if j % 2 == 0 else BOW[i], 1))
    add(pts + [annulus([.0, .07, .15], [WHITE, WHITE, BOW[i]], [1, .9, 0], 24)])


def star_solid(R, r, n, th, cols):
    """A cut star: n points, two faces that rise to a middle, every facet its own colour."""
    out = []
    for i in range(2 * n):
        a0, a1 = TAU * i / (2 * n), TAU * (i + 1) / (2 * n)
        r0, r1 = (R, r) if i % 2 == 0 else (r, R)
        p0, p1 = A(math.sin(a0) * r0, 0, math.cos(a0) * r0), A(math.sin(a1) * r1, 0, math.cos(a1) * r1)
        for s in (1, -1):
            g = Geo([p0, p1, (0, s * th, 0)], [(0, 1, 2)], sharp=1)
            face(g, (0, -s * th, 0))
            g.col[:, :3] = rainbow(((i // 2 * cols + (i % 2) * 2) % 6) / 5)
            g.tint(WHITE, np.full(3, .35 if i % 2 else .0))
            out.append(g)
    return join(out).use('gem', 1).surface('smooth')


add = fxbone('star', 3.0)
add(star_solid(.62, .25, 6, .16, 1))
add = fxbone('star2', 3.0)
add(star_solid(.44, .19, 6, .23, 2))
add = fxbone('halo')
add([annulus([.60, .74, .78, .92], [ACCENT, WHITE, WHITE, BOW[4]], [0, 1, 1, 0], 56)])
for i in range(3):              # after-images of the star
    add = fxbone(f'echo{i}')
    p = []
    for j in range(12):
        a = TAU * j / 12
        r = .60 if j % 2 == 0 else .27
        p.append(A(math.sin(a) * r, 0, math.cos(a) * r))
    v = p + [q * .80 for q in p]
    g = Geo(v, [(j, (j + 1) % 12, 12 + (j + 1) % 12, 12 + j) for j in range(12)], sharp=180)
    add(see(g, BOW[(i * 2 + 1) % 6], .85))
add = fxbone('burst', 3.0)      # cut splinters thrown up in a crown
for i in range(18):
    a = TAU * i / 18
    d = unit(A(math.sin(a), math.cos(a), .75 if i % 2 else .35))
    g = lathe([(0, -.16), (.055, -.03), (0, .24)], 4, sharp=1)
    g.v = g.v[[q for f in g.f for q in f]]
    g = Geo(g.v, [tuple(range(3 * q, 3 * q + 3)) for q in range(len(g.v) // 3)], sharp=1)
    g.col[:, :3] = rainbow((i % 6) / 5)
    g.tint(WHITE, np.repeat(np.arange(len(g.v) // 3) % 2, 3) * .4)
    add(g.scale(1.25 if i % 2 else 1).aim(d * (.62 if i % 2 else .80), d).use('gem', 1).surface('smooth'))
add = fxbone('flash')
for j in range(16):
    a, r = TAU * j / 16, (1.15 if j % 2 == 0 else .62)
    d, e = A(math.sin(a), 0, math.cos(a)), A(math.cos(a), 0, -math.sin(a))
    add(see(Geo([d * r, e * .06 + d * .1, -d * .02, -e * .06 + d * .1], [(0, 1, 2, 3)], sharp=180), WHITE if j % 2 == 0 else BOW[j // 2 % 6], 1))

# Defence: a cut gem closes round him.
GR, GZ = 1.02, (.10, .62, 1.95, 2.75)
hexp = lambda r, z, o=0: [A(math.sin(TAU * (i + o) / 6) * r, -math.cos(TAU * (i + o) / 6) * r, z) for i in range(6)]
rows = [hexp(GR * .55, GZ[0]), hexp(GR, GZ[1]), hexp(GR, GZ[2]), hexp(GR * .42, GZ[3])]
add = fxbone('gem')
for a in range(3):
    for i in range(6):
        p = [rows[a][i], rows[a][(i + 1) % 6], rows[a + 1][(i + 1) % 6], rows[a + 1][i]]
        g = Geo(p, [(0, 1, 2, 3)], sharp=180)
        add(see(g, rainbow(((i + a * 2) % 6) / 5), .20 if a != 1 else .15))
        add(see(tube([rows[a][i], rows[a + 1][i]], .013, sides=6, res=1, cap='flat'), WHITE, 1))
for r in rows:
    for i in range(6):
        add(see(tube([r[i], r[(i + 1) % 6]], .013, sides=6, res=1, cap='flat'), WHITE, 1))
add(see(Geo(rows[3], [tuple(range(6))], sharp=180), LIT, .35))
add = fxbone('image', 3.0)
add(ghost(FIG, 6000, 3).use('gem', 60).surface('smooth'))
for i in range(6):
    add = fxbone(f'm{i}')
    o = kite_pts(1.10, 4)
    o2, n = kite_pts(1.32, 4), 16
    for y in (-.02, .02):
        v = np.vstack([np.stack([q[:, 0], np.full(n, y), q[:, 1]], 1) for q in (o * .96, o, o2)])
        g = Geo(v, [(a * n + j, a * n + (j + 1) % n, a * n + n + (j + 1) % n, a * n + n + j) for a in range(2) for j in range(n)], sharp=180)
        g.col[:, :3] = np.vstack([np.tile(rgb(c), (n, 1)) for c in (WHITE, LIT, ACCENT)])
        g.col[:, 3] = np.repeat([1, .9, 0], n)
        add(g.use('fx'))

# ---------------------------------------------------------------- motion

def fxkey(P, name, sc, at, q=None):
    h, k = FXH[name]
    s = tuple(max(x * k, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc * k, HIDDEN)
    P['fx_' + name] = dict(scale=s, loc=tuple(A(*at) - h), rot=deg(q) if q is not None else (0, 0, 0))


aimz = lambda d: Vector((0, 0, 1)).rotation_difference(Vector(unit(d)))
track = lambda tb: (lambda k, f: pchip(tb[k], f))
TUBE = []
for k in range(6):              # attack slots: a tube along -Y whose mirrors take turns left and right
    a = math.radians(90 + 180 * k + (k // 2 - 1) * 34)
    r = .62 - .02 * k
    n = A(-math.sin(a), 0, -math.cos(a))
    c = A(math.sin(a) * r, -1.25 - .34 * k, 1.55 + math.cos(a) * r)
    z = A(0, -1, 0)
    y = -n
    x = np.cross(y, z)
    TUBE.append((c, Matrix(np.stack([x, y, z], 1).tolist()).to_quaternion()))
RAYP = [A(-.10, -.75, 1.62)] + [c for c, _ in TUBE] + [A(0, -3.55, 1.55)]


def fly(R, k, p, q, sc=1.0):
    c, q0 = FAN0[k]
    R.set(f'mir{k}', q @ q0.inverted(), A(*p) - c, sc)


def soft(R, f, vel, phase, amp=1.0):
    """Tails and cap points trail what the body did a moment ago. vel(f) -> how fast the hips move (x, y, z) and the head turns."""
    for names, gain, lag in ((tailb, 1.0, 1.5), (tails, .8, 1.3)):
        for i, b in enumerate(names):
            v = vel(f - lag * (i + 1))
            w = (3 + 2.0 * i) * amp
            for s, sd in (('', 1), ('R', -1)):
                n = b if sd > 0 else _flip(b)
                a = phase - i * .9 + (.6 if sd < 0 else 0)
                x = np.clip(-v[1] * 190 * gain - v[2] * 110 * (1 if 'tb' in b else 0), -26, 26) + w * math.sin(a) * .5
                y = np.clip(v[0] * 160 * gain, -22, 22) + sd * (np.clip(v[2] * 130, -16, 16) - w * math.sin(a + 1) * .4)
                R.set(n, Q(x, y, 0))
    for i, b in enumerate(horn):
        v = vel(f - 1.4 * (i + 1))
        for sd in (1, -1):
            a = phase * 1 - i * .8 + sd
            R.set(b if sd > 0 else _flip(b), Q(np.clip(-v[1] * 120, -20, 20) + 3 * math.sin(a), sd * (np.clip(v[2] * 260, -28, 28) + 4 * (1 + i * .5) * math.sin(a)), 0))


def finish_frame(R):
    P = R.keys()
    for n in FXH:
        P.setdefault('fx_' + n, dict(scale=HIDDEN, loc=tuple(A(0, 0, 1.3) - FXH[n][0])))
    return P


def gemhold(R, spin, up=0.0, sc=1.0):
    W, P = R.world('hand.L')
    R.set('prism', Q(0, 0, spin), P + rot(W, HD * .07 + HN * 0) + A(0, 0, .17 + up) - GEM0, sc)


IL = 80


def idle(f):
    t = TAU * f / IL
    s, c = math.sin(t), math.cos(t)
    ctl = {k: tuple(v) for k, v in BASE.items()}
    ctl['loc'] = (-.05 + .012 * s, .0, -.045 - .010 * (1 - c))
    ctl['chest'] = (-5 + 1.5 * s, 5, 8 + 2 * s)
    ctl['hips'] = (0, -5 - 1.5 * s, -8)
    ctl['head'] = (-9 + 1.5 * math.sin(t - .8), -5 + 5 * math.sin(t - .5) + 5 * math.sin(.5), -6 + 5 * s)
    R = stand(ctl)
    arm(R, 1, SHOW[0] + A(0, 0, .015 * s), *SHOW[1:])
    arm(R, -1, *HIPH)
    for k in range(6):
        br = 1 + .035 * math.sin(t - abs(FANA[k]) / 40)
        p, q = fan(k, br, r=FANR + .025 * math.sin(t - k))
        fly(R, k, p + A(-.05 * 0 + .012 * s, 0, .012 * math.sin(t - k * .8)), q @ Q(0, 0, 5 * math.sin(t - k * 1.05)))
    gemhold(R, 360 / 6 * 2 * f / IL, .012 * s)
    soft(R, f, lambda q: A(.012 * TAU / IL * math.cos(TAU * q / IL), 0, 0), t)
    return finish_frame(R)


Z0 = dict(head=(-9 + 1.5 * math.sin(-.8), -5, -6))
FANOFF = [.025 * math.sin(-k) for k in range(6)]


def rest_fan(k):
    br = 1 + .035 * math.sin(-abs(FANA[k]) / 40)
    p, q = fan(k, br, r=FANR + .025 * math.sin(-k))
    return p + A(0, 0, .012 * math.sin(-k * .8)), q @ Q(0, 0, 5 * math.sin(-k * 1.05))


def go(a, b, w, bulge):
    p = a[0] * (1 - w) + b[0] * w + np.asarray(bulge, float) * math.sin(math.pi * w)
    return p, a[1].slerp(b[1], w) if a[1].dot(b[1]) >= 0 else a[1].slerp(-b[1], w)


# ---- attack: a bow, a tube of mirrors, a star
AL, HIT = 86, 46
B = BASE
at_ = track(dict(
    loc={0: B['loc'], 6: (-.04, .02, -.01), 15: (.0, .10, -.13), 22: (0, .10, -.13), 31: (0, .05, -.02), 36: (0, .09, -.07), 41: (0, -.12, -.10), 58: (0, -.10, -.08), 72: (-.03, 0, -.02), 86: B['loc']},
    hips={0: B['hips'], 6: (-5, -3, -4), 15: (34, 0, 0), 22: (33, 0, 0), 31: (-3, 0, 0), 36: (-6, 0, -14), 41: (12, 0, 12), 58: (10, 0, 10), 86: B['hips']},
    spine={0: B['spine'], 6: (-5, 3, 3), 15: (20, 0, 0), 22: (20, 0, 0), 31: (-4, 0, 0), 36: (-6, 0, -8), 41: (6, 0, 8), 58: (5, 0, 6), 86: B['spine']},
    chest={0: B['chest'], 6: (-10, 3, 6), 15: (16, 0, 0), 22: (17, 0, 0), 31: (-8, 0, 0), 36: (-10, 0, -14), 41: (8, 0, 16), 58: (6, 0, 14), 86: B['chest']},
    neck={0: B['neck'], 15: (10, 0, 0), 22: (8, 0, 0), 31: (0, 0, 0), 86: B['neck']},
    head={0: Z0['head'], 6: (-10, -4, -3), 15: (12, 0, 0), 21: (10, 0, 0), 27: (-22, 8, 0), 36: (-8, 0, 28), 41: (-30, 0, -30), 58: (-26, 4, -26), 72: (-12, -8, -6), 86: Z0['head']}))
SWEEP_ = ((.58, -.22, 1.62), (.80, -.50, .15), (-.1, .1, 1), (.4, .5, -.8), 10)
BOWA = ((.10, -.32, 1.52), (-.75, -.45, -.10), (.1, .75, -.4), (.8, .2, -.6), 18)
BOWB = ((.55, .30, 1.72), (.70, .62, .30), (.2, -.2, 1), (.2, .5, -.8), 8)
WIDE = ((.56, -.20, 2.02), (.55, -.35, .75), (-.5, -.6, .3), (.5, .4, -.7), 10)
COCK = ((.42, .06, 2.02), (.05, .10, 1.0), (-.3, -.9, .1), (.6, .8, .1), 40)
POINT = ((.10, -.58, 1.80), (-.04, -1.0, .0), (-.2, 0, -1), (.75, .1, -.6), (4, 78, 84, 88))
LOWB = ((.42, .22, 1.50), (.45, .75, -.35), (-.3, -.4, .8), (.5, .6, -.5), 14)


def fcurl(t):
    return {k: (v[0], v[1], v[2], v[3], np.full(4, v[4], float) if np.isscalar(v[4]) else A(*v[4])) for k, v in t.items()}


def attack(f):
    c = {k: at_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head')}
    st = ss_(f, 36, 41) - ss_(f, 62, 74)
    l0, y0, r0, y1 = FEET
    hop = math.sin(math.pi * min(max((f - 36) / 5, 0), 1)) + math.sin(math.pi * min(max((f - 62) / 12, 0), 1))
    c['feet'] = ((l0[0] + .02 * st, l0[1] - .26 * st), y0 - 22 * st, r0, y1 + 8 * st)
    c['ll'], c['rp'] = .06 * hop, 26 * st
    R = stand(c)
    L = fcurl({0: SHOW, 6: SWEEP_, 15: BOWB, 22: BOWB, 31: WIDE, 36: LOWB, 41: LOWB, 60: LOWB, 73: SWEEP_, 86: SHOW})
    K = fcurl({0: HIPH, 6: SWEEP_, 15: BOWA, 22: BOWA, 31: WIDE, 36: COCK, 41: POINT, 58: POINT, 72: SWEEP_, 86: HIPH})
    hands(L, f, R, 1)
    hands(K, f, R, -1)
    vel = lambda q: at_('loc', q) - at_('loc', q - 1) + A(0, (at_('hips', q)[0] - at_('hips', q - 1)[0]) * -.004, 0)
    soft(R, f, vel, TAU * f / AL)
    T = []
    kick = lambda k: .07 * math.exp(-max(f - 38 - k, 0) / 2.5) * (f >= 38 + k)
    for k in range(6):
        d = abs(k - 2.5) - .5
        a, z = 14 + 1.5 * d, 60 + 1.5 * d
        w = ss_(f, a, a + 16) - ss_(f, z, z + 20)
        s = 1 if FANA[k] > 0 else -1
        slot = {0: 5, 1: 3, 2: 1, 3: 0, 4: 2, 5: 4}[k]
        T.append((slot, *go(rest_fan(k), TUBE[slot], w, (s * .55, 0, .55)), 1 + .12 * w))
        c0, n = T[-1][1], rot(T[-1][2], (0, 1, 0))
        fly(R, k, c0 + n * kick(slot) * w, T[-1][2], T[-1][3])
    gemhold(R, 120 * f / AL, 0, 1 - ss_(f, 2, 7) + ss_(f, 76, 84))
    P = finish_frame(R)
    if 12 <= f <= 32:
        g = pchip({12: .1, 17: 1.0, 27: 1.12, 32: .02}, f)
        fxkey(P, 'floor', (g, 1, g), (0, 0, .03), Q(0, 0, 5 * (f - 12)))
    # Ray: a piece a frame, from 37; it goes out from the back.
    for i in range(7):
        a = 37 + i * .8
        if a <= f <= 52 + i * .5:
            g = min((f - a + 1) / 1.0, 1)
            e = 1 if f < 49 + i * .5 else max(1 - (f - 49 - i * .5) / 3.5, 0)
            d = RAYP[i + 1] - RAYP[i]
            p0 = R.point('hand.R', mir(hp(.19, .03))) if i == 0 else RAYP[i]
            d = RAYP[i + 1] - p0
            th = (1 + .25 * math.sin(f * 2.1 + i)) * e
            fxkey(P, f'ray{i}', (th, np.linalg.norm(d) * g, th), p0, aimz(d))
    for k in range(6):
        slot, c0, q, _ = T[k]
        a = 38 + slot * .8
        if a <= f <= a + 13:
            u = (f - a) / 13
            fxkey(P, f'hit{slot}', pchip({0: .4, .12: 1.15, .5: .75, 1: .02}, u), c0 + rot(q, (0, -.05, 0)) * 1, q @ Q(0, 70 * u, 0))
    for k in range(6):
        if 26 <= f <= 60:
            slot, c0, q, s = T[k]
            fxkey(P, f'm{k}', s * min((f - 25) / 3, 1) * min((61 - f) / 3, 1), c0, q)
    if 41 <= f <= 49:
        u = np.interp(f, [41, 46, 49], [0, 1, 1])
        p = A(0, -3.5 - 2.85 * u, 1.55 - .05 * u)
        g = pchip({41: .25, 43: .8, 46: 1.25, 47: 1.5, 49: .02}, f)
        sp = 34 * (f - 41)
        fxkey(P, 'star', g, p, Q(0, 0, sp) @ Q(90))
        fxkey(P, 'star2', g, p, Q(0, 0, -sp * 1.3) @ Q(90))
        fxkey(P, 'halo', g * .95, p, Q(90))
    for i in range(3):
        a = 43 + i
        if a <= f <= a + 6:
            u = (f - a) / 6
            fxkey(P, f'echo{i}', (.45 + .22 * i) * (1 + .35 * u) * min(1, (1 - u) * 2.5 + .01), A(0, -4.0 - .85 * i, 1.53), Q(0, 0, 25 * i + 20 * u) @ Q(90))
    HP = A(0, -6.35, 1.5)
    if 46 <= f <= 66:
        g = pchip({46: .35, 49: 1.25, 52: 1.5, 60: 1.6, 63: 1.5, 66: .02}, f)
        fxkey(P, 'bloom', (g, 1, g), (0, -6.35, .035), Q(0, 0, 4.0 * (f - 46)))
    if 46 <= f <= 62:
        g = pchip({46: .3, 49: 1.0, 53: 1.25, 62: .02}, f)
        fxkey(P, 'burst', g, HP - A(0, 0, .35 * ss_(f, 50, 62)), Q(0, 0, -9 * (f - 46)))
    if 46 <= f <= 54:
        fxkey(P, 'flash', pchip({46: .6, 48: 1.35, 54: .02}, f), HP, Q(0, 8 * (f - 46), 0))
    return P


# ---- defend: the gem closes, an image steps out and back
DL, G0, G1 = 70, 11, 53
df_ = track(dict(
    loc={0: B['loc'], 4: (-.02, 0, .03), 10: (0, .04, -.14), 27: (0, .04, -.14), 30: (0, .10, -.17), 38: (0, .04, -.13), 54: (0, .03, -.11), 70: B['loc']},
    hips={0: B['hips'], 10: (6, 0, 14), 28: (6, 0, 14), 30: (2, 0, 18), 38: (6, 0, 14), 54: (5, 0, 12), 70: B['hips']},
    spine={0: B['spine'], 10: (6, 0, 6), 54: (6, 0, 6), 70: B['spine']},
    chest={0: B['chest'], 4: (-9, 0, 0), 10: (8, 0, 8), 54: (8, 0, 8), 70: B['chest']},
    neck={0: B['neck'], 70: B['neck']},
    head={0: Z0['head'], 10: (-16, 6, -26), 28: (-16, 6, -26), 30: (-8, 10, -26), 38: (-16, -8, -24), 54: (-16, -6, -22), 70: Z0['head']}))
CROSS = ((.02, -.30, 1.86), (-.45, -.15, .88), (.25, -.95, .1), (.85, .1, -.5), 8)
CROSB = ((.05, -.36, 1.80), (-.45, -.15, .88), (.25, -.95, .1), (.85, .1, -.5), 8)


def ring_slot(k, turn):
    a = 60 * k + 30 + turn
    q = Q(0, 0, a)
    return rot(q, (0, -GR * .895, 0)) + A(0, 0, 1.22), q


def defend(f):
    c = {k: df_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head')}
    R = stand(c)
    hands({0: SHOW, 4: WIDE, 10: CROSS, 54: CROSS, 61: WIDE, 70: SHOW}, f, R, 1)
    hands({0: HIPH, 4: WIDE, 10: CROSB, 54: CROSB, 61: WIDE, 70: HIPH}, f, R, -1)
    soft(R, f, lambda q: df_('loc', q) - df_('loc', q - 1), TAU * f / DL)
    hit = math.exp(-max(f - 28, 0) / 3.5) * (f >= 28)
    slots = {5: 0, 4: 1, 3: 2, 2: 3, 1: 4, 0: 5}      # straight down from the fan, never through him
    turn = 0
    for k in range(6):
        w = ss_(f, 1 + abs(k - 2.5) * .4, 9 + abs(k - 2.5) * .4) - ss_(f, 54, 67)
        sl = ring_slot(slots[k], turn)
        s = 1 if FANA[k] > 0 else -1
        p, q = go(rest_fan(k), sl, w, (s * .30, 0, .25))
        out = unit(p * (1, 1, 0) + 1e-6)
        fly(R, k, p + out * .06 * hit * w, q, 1 + .55 * w)
        c_ = (p + out * .06 * hit * w, q, 1 + .55 * w)
        if k == 0:
            M = []
        M.append(c_)
    gemhold(R, 120 * f / DL, 0, 1 - ss_(f, 1, 5) + ss_(f, 62, 69))
    P = finish_frame(R)
    for k in range(6):
        if 9 <= f <= 56:
            fxkey(P, f'm{k}', M[k][2] * min((f - 8) / 3, 1) * min((57 - f) / 3, 1) * (1 + .04 * hit), M[k][0], M[k][1])
    if 7 <= f <= 57:
        g = pchip({7: .25, 11: 1.06, 14: 1, 53: 1, 57: .02}, f) * (1 + .05 * hit)
        fxkey(P, 'gem', g, (0, 0, 1.3 * (1 - min(g, 1)) + .0), None)
    if 5 <= f <= 56:
        g = pchip({5: .1, 10: 1.25, 25: 1.35, 53: 1.35, 56: .02}, f)
        fxkey(P, 'floor', (g, 1, g), (0, 0, .03), Q(0, 0, -4 * f))
    if 16 <= f <= 50:           # the image: out to his left, a bow of the head, and back
        w = ss_(f, 16, 24) - ss_(f, 42, 50)
        g = pchip({16: .3, 21: 1, 45: 1, 50: .02}, f)
        fxkey(P, 'image', g, A(1.62 * w, .10 * w, .02), Q(0, 0, 10 * w))
    if 28 <= f <= 36:
        fxkey(P, 'flash', .62 * pchip({28: .6, 30: 1.2, 36: .02}, f), A(0, -1.12, 1.35), Q(0, 9 * (f - 28), 0))
    return P


# ---- summon: a ring of mirrors spins, he rises inside it, and flings it open into the fan
SL_ = 58
sm_ = track(dict(
    loc={0: (0, .05, -.24), 14: (0, .05, -.24), 25: (0, .03, -.10), 31: (0, -.04, .0), 40: (-.03, -.01, -.03), 58: B['loc']},
    hips={0: (20, 0, 16), 14: (20, 0, 14), 27: (4, 0, 0), 32: (-7, 0, -4), 42: (-2, -4, -8), 58: B['hips']},
    spine={0: (14, 0, 6), 14: (14, 0, 6), 32: (-6, 0, 0), 58: B['spine']},
    chest={0: (20, 0, 8), 14: (20, 0, 8), 26: (8, 0, 0), 32: (-14, 0, 4), 44: (-7, 4, 8), 58: B['chest']},
    neck={0: (10, 0, 0), 14: (10, 0, 0), 32: (0, 0, 0), 58: B['neck']},
    head={0: (16, 0, 0), 15: (16, 0, 0), 30: (-20, 0, 0), 44: (-12, -3, -4), 58: Z0['head']}))


def summon(f):
    if f == SL_:
        return idle(0)
    R = stand({k: sm_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head')})
    hands({0: CROSS, 22: CROSS, 31: WIDE, 38: WIDE, 58: SHOW}, f, R, 1)
    hands({0: CROSB, 22: CROSB, 31: WIDE, 38: WIDE, 58: HIPH}, f, R, -1)
    soft(R, f, lambda q: sm_('loc', q) - sm_('loc', q - 1), TAU * f / SL_, 1 - ss_(f, 46, 58))
    turn = -420 * (1 - min(f / 25, 1)) ** 1.6
    slots, M = {5: 0, 4: 1, 3: 2, 2: 3, 1: 4, 0: 5}, []
    for k in range(6):
        w = ss_(f, 25 + abs(k - 2.5) * .8, 38 + abs(k - 2.5) * .8)
        s = 1 if FANA[k] > 0 else -1
        rad = 1 + .18 * math.sin(math.pi * min(f / 25, 1))
        c0, q0 = ring_slot(slots[k], turn)
        p, q = go((c0 * A(rad, rad, 1), q0), rest_fan(k), w, (s * .45, 0, .35))
        sc = 1 + .45 * (1 - w) + .10 * math.exp(-abs(f - 40) / 2.5)
        fly(R, k, p, q, sc)
        M.append((p, q, sc))
    gemhold(R, 0, 0, ss_(f, 44, 54))
    P = finish_frame(R)
    for k in range(6):
        if 4 <= f <= 48:
            fxkey(P, f'm{k}', M[k][2] * min((f - 3) / 4, 1) * min((49 - f) / 5, 1), M[k][0], M[k][1])
    if 8 <= f <= 48:
        g = pchip({8: .1, 22: .85, 28: 1.35, 42: 1.45, 48: .02}, f)
        fxkey(P, 'floor', (g, 1, g), (0, 0, .03), Q(0, 0, 9 * f))
    if 25 <= f <= 34:
        fxkey(P, 'flash', pchip({25: .4, 28: 1.7, 34: .02}, f), A(0, .55, 1.75), Q(0, 7 * (f - 25), 0))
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
    m.finish(ao=0 if os.environ.get('FAST') else .4, ao_dist=.3, ao_tint='#3a2360', card=dict(clip='idle', frame=0, yaw=24, pitch=7, zoom=1.17, shift=(.045, .0)))

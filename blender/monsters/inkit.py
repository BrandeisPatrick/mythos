"""Inkit, Paper Cat: a lean, sly assassin of living ink behind a white paper mask; its tail is a calligraphy brush.

Everything is laid on smooth surfaces: `Skin` is a cross-section swept along a curve, `Cast` a modelled body seen from one side;
`shell` puts a plate on them and `line_on` a brush line. Poses are written as controls (hips, head, paws) and solved for each frame;
tail and ribbons swing by themselves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('inkit', 'Inkit, Paper Cat', deck='Shadow', role='small', attribute='DARK', type='Beast', level=3,
            atk=1400, defense=1300, accent='#ff5a3c', range='melee',
            lore='A calligrapher left one stroke unfinished, and by morning it had walked off the page. '
                 'It still wears the paper, so that people will know which side of it to be afraid of.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

_plain_bake = forge._bake_material


def _clean_bake(*a):
    """The bake's own crease shading leaves smudges on wide curved surfaces; the shading per vertex is enough."""
    out = _plain_bake(*a)
    for n in out[0].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION':
            n.inputs['Distance'].default_value = .001
    return out


forge._bake_material = _clean_bake


# ================================================================ kit: smooth surfaces and what is laid on them

def cubic(x, y):
    """Natural cubic spline through the points: curvature never jumps, so reflections flow."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    y = y[:, None] if y.ndim == 1 else y
    n, h = len(x), np.diff(x)
    A, b = np.eye(n), np.zeros_like(y)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, b)

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, n - 2)
        a, c, hh = (x[i + 1] - q)[..., None], (q - x[i])[..., None], h[i][..., None]
        return (M[i] * a ** 3 + M[i + 1] * c ** 3) / (6 * hh) + (y[i] / hh - M[i] * hh / 6) * a \
            + (y[i + 1] / hh - M[i + 1] * hh / 6) * c
    return f


def smooth_line(pts, step=.02, closed=False):
    """Evenly spaced points on a flowing curve through pts (any dimension)."""
    p = np.asarray(pts, float)
    if len(p) == 2:
        q = p[0] + (p[1] - p[0]) * np.linspace(0, 1, 40)[:, None]
    elif closed:
        w = np.vstack([p[-3:], p, p[:4]])
        k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1) ** .5)])
        q = cubic(k, w)(np.linspace(k[3], k[3 + len(p)], 40 * len(p) + 1))
    else:
        k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .5)])
        q = cubic(k, p)(np.linspace(0, k[-1], 40 * len(p)))
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    n = max(3, int(round(d[-1] / step)))
    t = np.linspace(0, d[-1], n + 1)
    out = np.stack([np.interp(t, d, q[:, j]) for j in range(q.shape[1])], 1)
    return out[:-1] if closed else out


class Surf:
    """raw(u, v) -> points; ku, kv: metres for one unit of u and v; out(P, u, v) -> roughly which way is outside."""

    def __init__(s, raw, ku=1.0, kv=1.0, out=None, eps=.004):
        s.raw, s.ku, s.kv, s.out, s.eps = raw, ku, kv, out or (lambda P, u, v: np.broadcast_to(V(0, -1, 0), P.shape)), eps

    def pn(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, b = s.eps / s.ku, s.eps / s.kv
        P = s.raw(u, v)
        n = np.cross(s.raw(u + a, v) - s.raw(u - a, v), s.raw(u, v + b) - s.raw(u, v - b))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n = n * np.where((s.out(P, u, v) * n).sum(-1) < 0, -1, 1)[..., None]
        return P, n

    def at(s, u, v, h=0.0):
        P, n = s.pn(u, v)
        return P + n * np.broadcast_to(np.asarray(h, float), P.shape[:-1])[..., None]

    def scale_at(s, u, v):
        """Metres per unit of u and of v here."""
        a, b = s.eps / s.ku, s.eps / s.kv
        return (np.linalg.norm(s.raw(u + a, v) - s.raw(u - a, v), axis=-1) / (2 * a) + 1e-6,
                np.linalg.norm(s.raw(u, v + b) - s.raw(u, v - b), axis=-1) / (2 * b) + 1e-6)


class Skin(Surf):
    """A cross-section swept along a curve. key: value of v at each point; path: centres; r: (side, top, bottom),
    (side, top) or one radius. up: where u = 0 points; u = 90 is `side`. pw: 2 = ellipse, more = squarer."""

    def __init__(s, key, path, r, up=(0, 0, 1), side=(1, 0, 0), pw=2.0):
        r = [(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r]
        key = np.linspace(0, 1, len(path)) if key is None else key
        s.key, s.c, s.r = np.asarray(key, float), cubic(key, path), cubic(key, r)
        s.up, s.sd, s.pw, s.eps = unit(up), unit(side), pw, .004
        q = np.linspace(s.key[0], s.key[-1], 60)
        s.kv = np.linalg.norm(np.diff(s.c(q), axis=0), axis=1).sum() / (q[-1] - q[0])
        s.ku = math.radians(1) * float(s.r(q).mean())
        s.out = lambda P, u, v: P - s.c(v)

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        e = (s.key[-1] - s.key[0]) * 1e-3
        t = s.c(v + e) - s.c(v - e)
        t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-12
        U = s.up - t * (t @ s.up)[..., None]
        U /= np.linalg.norm(U, axis=-1, keepdims=True) + 1e-12
        S = np.cross(U, t)
        S *= np.where((S @ s.sd) < 0, -1, 1)[..., None]
        a, R = np.radians(u), np.maximum(s.r(v), 1e-4)
        c, k = np.cos(a), np.sin(a)
        c, k = np.sign(c) * np.abs(c) ** (2 / s.pw), np.sign(k) * np.abs(k) ** (2 / s.pw)
        up = c * np.where(c > 0, R[..., 1], R[..., 2])
        return s.c(v) + U * up[..., None] + S * (k * R[..., 0])[..., None]

    def body(s, seg=32, n=32, lo=None, hi=None, h=0.0, dome=(1, 1)):
        """The skin itself as a closed part with rounded ends (dome: how far each end bulges, 1 = half round, 0 = flat)."""
        lo, hi = s.key[0] if lo is None else lo, s.key[-1] if hi is None else hi
        a, vs, rings = np.linspace(0, 360, seg, endpoint=False), np.linspace(lo, hi, n), []
        def cap(v0, sg, d):
            c, rr = s.c(np.array(v0)), s.raw(a, np.full(seg, v0))
            if h:
                rr = s.at(a, np.full(seg, v0), h)
            e = (s.key[-1] - s.key[0]) * 2e-3
            t = unit(s.c(np.array(v0 + e)) - s.c(np.array(v0 - e))) * sg
            R = np.linalg.norm(rr - c, axis=1).min() * d
            return [c + (rr - c) * math.cos(q) + t * R * math.sin(q) for q in (math.radians(25), math.radians(50), math.radians(72))]
        if dome[0]:
            rings += cap(lo, -1, dome[0])[::-1]
        rings += [s.at(a, np.full(seg, v), h) if h else s.raw(a, np.full(seg, v)) for v in vs]
        if dome[1]:
            rings += cap(hi, 1, dome[1])
        return close(rings)


class Cast(Surf):
    """A modelled body as a surface: raw() lays a flat drawing on it. frame: origin, u axis, v axis, and the way to shoot."""

    def __init__(s, geo, origin, ua, va, back=.6):
        s.tree = BVHTree.FromPolygons([tuple(p) for p in geo.v], geo.f)
        s.o, s.ua, s.va = V(*origin), unit(ua), unit(va)
        s.d, s.back, s.ku, s.kv, s.eps = unit(np.cross(s.ua, s.va)), back, 1.0, 1.0, .014
        s.out = lambda P, u, v: np.broadcast_to(s.d, P.shape)

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        P = s.o + u[..., None] * s.ua + v[..., None] * s.va
        for i in np.ndindex(u.shape):
            a = P[i] + s.d * s.back
            h = s.tree.ray_cast(Vector(a), Vector(-s.d), s.back * 3)
            if h[0] is not None:
                P[i] = h[0]
        return P


def close(rings, caps=True):
    k, n = len(rings[0]), len(rings)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    v = np.vstack(rings)
    if caps:
        v = np.vstack([v, rings[0].mean(0), rings[-1].mean(0)])
        f += [((j + 1) % k, j, n * k) for j in range(k)] + [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, n * k + 1) for j in range(k)]
    g = Geo(v, f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def rounded(pts, r, step=.02):
    """A closed outline (metres) with rounded corners, evenly sampled. r: one radius or one for each corner."""
    p = np.asarray(pts, float)
    n, out = len(p), []
    rs = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        q = min(rs[i], la * .48, lc * .48)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        for t in np.linspace(0, 1, 6):
            out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    out, full = np.array(out), []
    for i in range(len(out)):
        a, b = out[i], out[(i + 1) % len(out)]
        full += [a + (b - a) * t for t in np.linspace(0, 1, max(1, int(math.ceil(np.linalg.norm(b - a) / step))), endpoint=False)]
    full = np.array(full)
    return full[np.linalg.norm(full - np.roll(full, 1, 0), axis=1) > 1e-6]


def shell(S, outline, t=.02, r=.03, base=-.010, crown=0.0, centre=None, inner=4, step=.026, edge=.010, flow=False, trim=None, trim_w=.022):
    """A smooth panel with a rolled edge on a surface. outline: [(u, v), ...], star-shaped about its centre; corners are
    rounded by r, or with flow=True one curve runs through all points. trim: also return a raised border of that width."""
    k = np.array([S.ku, S.kv])
    o = np.asarray(outline, float) * k
    o = smooth_line(o, step, True) if flow else rounded(o, r, step)
    c = o.mean(0) if centre is None else np.asarray(centre, float) * k
    d = np.linalg.norm(o - c, axis=1, keepdims=True)
    rows, n = [], len(o)
    for ins, h in ((0, base), (0, t * .45), (edge * .28, t * .82), (edge, t)):
        q = c + (o - c) * np.maximum(1 - ins / d, .1)
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], h))
    for w in np.linspace(1, 0, inner + 1)[1:-1]:
        q = c + (o - c) * np.maximum(1 - edge / d, .1) * w
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], t + crown * (1 - w * w)))
    mid = S.at(c[0] / k[0], c[1] / k[1], t + crown)
    v = np.vstack(rows + [mid[None]])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    f += [((len(rows) - 1) * n + j, (len(rows) - 1) * n + (j + 1) % n, len(v) - 1) for j in range(n)]
    g = Geo(v, f, sharp=180)
    nr = np.cross(v[f[-1][1]] - v[f[-1][0]], mid - v[f[-1][0]])
    if nr @ (mid - S.at(c[0] / k[0], c[1] / k[1], -.05)) < 0:
        g.f = [q[::-1] for q in g.f]
    if trim is None:
        return g
    q = c + (o - c) * np.maximum(1 - trim_w * .55 / d, .1)
    return g, line_on(S, q / k, trim_w, trim, base=t * .4, closed=True, metres=False, lift=t * .55)


def line_on(S, path, w=.02, h=.010, base=-.004, step=.022, ends=(1, 1), closed=False, metres=None, lift=0.0, prof=None, sides=5):
    """A raised rounded line on a surface along [(u, v), ...]. ends: width at both ends (0 = a brush tip).
    prof: width along the length as [(t, k), ...], for brush strokes that swell."""
    k = np.array([S.ku, S.kv])
    c = smooth_line(np.asarray(path, float) * k, step, closed)
    n = len(c)
    t = (np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else np.gradient(c, axis=0)
    u, v = c[:, 0] / k[0], c[:, 1] / k[1]
    P, N = S.pn(u, v)
    lu, lv = S.scale_at(u, v)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    # sideways in the drawing, corrected so that the line keeps its width on the surface
    tt = np.stack([t[:, 0] / k[0] * lu, t[:, 1] / k[1] * lv], 1)
    tt /= np.linalg.norm(tt, axis=1, keepdims=True) + 1e-12
    nn = np.stack([-tt[:, 1] / lu, tt[:, 0] / lv], 1)
    q = np.linspace(0, 1, n)
    if prof is not None:
        ww = np.interp(q, *zip(*prof))
        if n > 6:
            ww = np.convolve(np.pad(ww, 2, 'edge'), (.1, .2, .4, .2, .1), 'valid')
    else:
        ww = np.interp(q, [0, .14, .86, 1], [ends[0], 1, 1, ends[1]]) if not closed else np.ones(n)
    ww = np.maximum(ww, .10)
    a = np.linspace(0, np.pi, sides + 2)
    sec = [(-.5, base)] + [(-.5 * math.cos(x) if 0 < i < sides + 1 else -.5 * math.copysign(1, math.cos(x)), h * (.30 + .70 * math.sin(x))) for i, x in enumerate(a)] + [(.5, base)]
    rings = []
    for x, z in sec:
        du = nn * (x * w * ww)[:, None]
        rings.append(S.at(u + du[:, 0], v + du[:, 1], lift + np.where(z < 0, z, z * np.minimum(ww * 1.5, 1))))
    m_ = len(sec)
    R = np.array(rings).transpose(1, 0, 2)
    if closed:
        f = [(i * m_ + j, i * m_ + (j + 1) % m_, ((i + 1) % n) * m_ + (j + 1) % m_, ((i + 1) % n) * m_ + j) for i in range(n) for j in range(m_)]
        g = Geo(R.reshape(-1, 3), f, sharp=180)
        vol = sum(np.dot(g.v[x[0]], np.cross(g.v[x[j]], g.v[x[j + 1]])) for x in g.f for j in range(1, 3))
        if (g.normals()[m_ // 2::m_] * N).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        return g
    g = close(list(R))
    return g


def rope(path, r, sides=12, step=.03, closed=False, twist=0, lobes=0, depth=.12):
    """A round cord along a curve; lobes and twist (turns a metre) make it look laid."""
    p = smooth_line(path, step, closed)
    n = len(p)
    t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    side = unit(np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (0, 1, 0)))
    fr = [side]
    for i in range(1, n):
        side = unit(side - t[i] * side.dot(t[i]))
        fr.append(side)
    fr = np.array(fr)
    fix = 0.0
    if closed:
        e = unit(fr[-1] - t[0] * fr[-1].dot(t[0]))
        fix = math.atan2(np.cross(e, fr[0]) @ t[0], e @ fr[0])
    L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    rr = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) if not np.isscalar(r) else np.full(n, r)
    a, rings = np.linspace(0, 2 * np.pi, sides, endpoint=False), []
    tw = round(twist * L * max(lobes, 1)) / max(lobes, 1) if closed else twist * L
    for i in range(n):
        q = a + fix * i / n
        k = 1 + depth * np.cos(lobes * (a - 2 * np.pi * tw * i / n)) if lobes else np.ones(sides)
        b = np.cross(t[i], fr[i])
        rings.append(p[i] + (np.cos(q) * k)[:, None] * fr[i] * rr[i] + (np.sin(q) * k)[:, None] * b * rr[i])
    if closed:
        f = [(i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % n) * sides + (j + 1) % sides, ((i + 1) % n) * sides + j) for i in range(n) for j in range(sides)]
        g = Geo(np.vstack(rings), f, sharp=180)
        if ((g.v - np.repeat(p, sides, 0)) * g.normals()).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        return g
    lo, hi = [], []
    for h in (.45, .8, .97):
        c = math.sqrt(1 - h * h)
        lo.append(p[0] - t[0] * rr[0] * h + (rings[0] - p[0]) * c)
        hi.append(p[-1] + t[-1] * rr[-1] * h + (rings[-1] - p[-1]) * c)
    return close(lo[::-1] + rings + hi)


def blade(base, tip, w, thick, face, bend=(0, 0, 0), side=(1, 0, 0), top=.3, tipw=.004):
    """A smooth pointed form with a lens section; `face` is the way its flat side looks."""
    p, q, k = V(*base), V(*tip), V(*bend)
    return Skin([0, top, .66, 1], [p, p + (q - p) * top + k * .8, p + (q - p) * .66 + k, q],
                [(w * .72, thick), (w, thick), (w * .68, thick * .8), (tipw, tipw)], up=face, side=side)


def merge(gs):
    gs = list(gs)
    n = np.cumsum([0] + [len(g.v) for g in gs])
    g = Geo(np.vstack([q.v for q in gs]), [tuple(i + k for i in f) for q, k in zip(gs, n) for f in q.f],
            np.vstack([q.col for q in gs]), gs[0].mat, gs[0].sharp)
    g.p0, g.surf = np.vstack([q._p0() for q in gs]), gs[0].surf
    return g


def flat(q):
    return [q] if isinstance(q, Geo) else [g for x in q if x is not None for g in flat(x)]


COUNT = {}


def put(bone, *parts, mirror=False, bones=None, power=5):
    """Attach nested lists of parts; those that share a material are joined first."""
    seen, ln = {}, sys._getframe(1).f_lineno
    for g in flat(parts):
        seen.setdefault((g.mat, g.sharp, g.surf), []).append(g)
        COUNT[ln] = COUNT.get(ln, 0) + sum(len(f) - 2 for f in g.f) * (2 if mirror else 1)
    for q in seen.values():
        m.add(merge(q), bone, bones=bones, power=power, mirror=mirror)


def finish_(g, mat, lo, hi, axis='n', a=-.7, b=.9):
    """Paint a part from a dark to a light tone: by which way it faces ('n') or along an axis."""
    g.use(mat)
    if not mat.startswith(('glow', 'fx')):
        g.surface('smooth', 1, .2)
    if axis == 'n':
        g.col[:, :3] = mix(lo, hi, smoothstep(g.normals()[:, 2], a, b))
    else:
        g.grad(lo, hi, axis)
    return g


def paint(mat, lo, hi=None, **kw):
    return lambda q, **k: [finish_(g, mat, lo, hi or lo, **{**kw, **k}) for g in flat([q])]


def fxgeo(v, f, col, al, mat='fx'):
    """A see-through part: colour and alpha for each vertex."""
    c = np.ones((len(v), 4))
    c[:, :3], c[:, 3] = rgb(col) if isinstance(col, str) else np.array([rgb(q) for q in col]), al
    return Geo(v, f, c, mat=mat)


def ribbon(P, W, cols, al, across=(0, .5, 1), closed=False):
    """A band: P (n, 3) one edge, W (n, 3) the way across. cols, al: for each line across; al may be (lines, n)."""
    n, k = len(P), len(across)
    v = np.vstack([P + W * q for q in across])
    c = [x for q in cols for x in [q] * n]
    a = np.concatenate([np.broadcast_to(np.asarray(q, float), n) for q in al])
    e = n if closed else n - 1
    return fxgeo(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(e)], c, a)


# ================================================================ kit: poses solved from controls

quat = lambda r: Euler([math.radians(float(a)) for a in r], 'XYZ').to_quaternion()
mq = lambda M: Matrix([list(map(float, r)) for r in M]).to_quaternion()
deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def basis(a, b):
    a = unit(a)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


class Body:
    """Forward kinematics; q and l are a turn and a shift about the monster's axes, relative to the parent."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.s = {}, {}, {}, {}, {}

    def turn(s, b, q=None, loc=(0, 0, 0)):
        q = Quaternion() if q is None else q if isinstance(q, Quaternion) else quat(q)
        h, _, p = m.bones[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        loc = Vector([float(x) for x in loc])
        s.q[b], s.l[b], s.R[b] = q, loc, R0 @ q
        s.T[b] = T0 + R0 @ (Vector(h) + loc) - s.R[b] @ Vector(h)

    def face(s, b, R, loc=(0, 0, 0)):
        p = m.bones[b][2]
        s.turn(b, (s.R[p].inverted() if p else Quaternion()) @ R, loc)

    def place(s, b, R, head):
        """Turn and position in the world, whatever the parent does."""
        h, _, p = m.bones[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.turn(b, R0.inverted() @ R, R0.inverted() @ (Vector([float(x) for x in head]) - T0) - Vector(h))

    def at(s, b, x=None):
        x = m.bones[b][0] if x is None else x
        return np.array(s.R[b] @ Vector([float(q) for q in x]) + s.T[b])

    def reach(s, up, low, end, target, pole, hinge, sign):
        """Two bones to a target; the joint points to `pole`. hinge: the joint's axis at rest."""
        H = {b: m.bones[b][0] for b in (up, low, end)}
        P = s.at(m.bones[up][2], H[up])
        u0, f0 = H[low] - H[up], H[end] - H[low]
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        h = sign * np.cross(u, k)
        s.face(up, mq(basis(K - P, h) @ basis(u0, V(*hinge)).T))
        s.face(low, mq(basis(P + u * D - K, h) @ basis(f0, V(*hinge)).T))
        return P + u * D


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


def controls(stance, keys, L, extra=None):
    tr = {}
    for k, v in stance.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [t[f] for f in fr])

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn


class Chain:
    """One tail, scarf or cord: points under spring, gravity, wind and drag. Follows its rest shape on `bone`."""

    def __init__(s, names, bone, stiff, grav=0.0, drag=.9, wind=0.0, floor=.05, lim=30, phase=0.0, face=(1, 0, 0), hit=()):
        s.names, s.bone, s.stiff, s.grav, s.drag, s.wind, s.floor, s.lim, s.ph, s.fc, s.hit = names, bone, stiff, grav, drag, wind, floor, lim, phase, V(*face), hit
        s.rest = np.array([m.bones[b][0] for b in names] + [m.bones[names[-1]][1]])
        s.len = np.linalg.norm(np.diff(s.rest, axis=0), axis=1)
        s.x = s.p = None

    def goal(s, B, bend):
        g = s.rest.copy()
        if bend is not None:      # an extra curl, degrees for each joint about x, y, z of the body
            R = Quaternion()
            for i in range(len(s.names)):
                R = R @ quat(np.asarray(bend) if np.ndim(bend) == 1 else bend[i])
                g[i + 1] = g[i] + np.array(R @ Vector(s.rest[i + 1] - s.rest[i]))
        return np.array([B.at(s.bone, q) for q in g])

    def step(s, G, t, dt, L, caps):
        v = (s.x - s.p) * s.drag
        s.p = s.x.copy()
        w = 2 * math.pi * t / L
        i = np.arange(len(G))
        a = V(0, 0, -s.grav) + s.wind * np.stack([np.sin(w - i * .8 + s.ph), .4 * np.sin(w * 2 - i * .7 + s.ph), .5 * np.cos(w - i * .8 + s.ph)], 1)
        s.x = s.x + v + a * dt * dt
        k = np.interp(np.linspace(0, 1, len(G)), np.linspace(0, 1, len(s.stiff)), s.stiff)[:, None]
        s.x = s.x + (G - s.x) * k
        s.x[0], cl = G[0], math.cos(math.radians(s.lim))
        root = unit(G[1] - G[0])
        for (A, Bb, r) in (caps[h] for h in s.hit):
            ab = Bb - A
            q = np.clip(((s.x - A) @ ab) / (ab @ ab), 0, 1)
            d = s.x - (A + q[:, None] * ab)
            l = np.linalg.norm(d, axis=1) + 1e-9
            s.x += d * (np.maximum(r - l, 0) / l)[:, None]
        for j in range(1, len(G)):
            s.x[j, 2] = max(s.x[j, 2], s.floor)
            e = root if j == 1 else unit(s.x[j - 1] - s.x[j - 2])
            d = unit(s.x[j] - s.x[j - 1])
            if e @ d < cl:
                n = unit(d - e * (e @ d))
                d = e * cl + n * math.sin(math.radians(s.lim))
            s.x[j] = s.x[j - 1] + d * s.len[j - 1]

    def pose(s, B, x):
        f = np.array(B.R[s.bone] @ Vector(s.fc))
        for i, b in enumerate(s.names):
            B.face(b, mq(basis(x[i + 1] - x[i], f) @ basis(s.rest[i + 1] - s.rest[i], s.fc).T))


def bake(solve, fn, L, chains, loop=False, caps=lambda B: {}, jumps=(), after=None, fresh=False):
    """Solve every frame, let the soft parts swing, return the poses. Their controls: c[name] = extra curl.
    jumps: (from, to) frames in which the body is out of sight and the soft parts simply travel with it. fresh: does not open in the stance."""
    cs = [fn(f) for f in range(L + 1)]
    body = [solve(c) for c in cs]
    G = {k: np.array([s.goal(B, c.get(k)) for B, c in zip(body, cs)]) for k, s in chains.items()}
    pos = {}
    for k, s in chains.items():
        if s.x is None:
            s.x, s.p = G[k][0].copy(), G[k][0].copy()
            first = True
        else:
            s.x, s.p = s.home[0].copy(), s.home[1].copy()
            first = False
        if fresh:                                      # the clip opens in a pose of its own: let the soft parts settle into it
            s.x, s.p = G[k][0].copy(), G[k][0].copy()
            for j in range(160):
                s.step(G[k][0], 0, 1 / 120, 60, caps(body[0]))
        for r in range(5 if loop else 1):
            out = [s.x.copy()]
            for f in range(L):
                if any(a <= f < b for a, b in jumps):
                    go = G[k][f + 1][0] - G[k][f][0]
                    s.x, s.p = s.x + go, s.p + go
                ca, cb = caps(body[f]), caps(body[f + 1])
                for j in range(1, 5):
                    t = j / 4
                    s.step(G[k][f] * (1 - t) + G[k][f + 1] * t, f + t, 1 / 120, L if loop else 60,
                           {q: (ca[q][0] * (1 - t) + cb[q][0] * t, ca[q][1] * (1 - t) + cb[q][1] * t, ca[q][2]) for q in ca})
                out.append(s.x.copy())
        if loop:
            s.home = (out[0].copy(), out[0] - (s.x - s.p))
        for f in range(L + 1):
            if loop:
                out[f] = out[f] + (out[0] - out[L]) * f / L if f < L else out[0].copy()
            else:
                w = float(smoothstep(f, L - 14, L))
                out[f] = out[f] * (1 - w) + s.home[0] * w
        pos[k] = out
    for f, B in enumerate(body):
        for k, s in chains.items():
            s.pose(B, pos[k][f])
        if after:
            after(B, cs[f], f)
    return body


def keys_of(P, frames, ref):
    return {f: {b: dict(rot=deg(P[f].q[b] @ ref.q[b].inverted()), loc=tuple(P[f].l[b] - ref.l[b]), scale=P[f].s.get(b, 1)) for b in ref.q} for f in frames}


def fxb(name, head, parent='root', up=(0, 0, .15)):
    m.bone(name, V(*head), V(*head) + V(*up), parent)
    return name


def play(keys, bone, *rows, home=(0, 0, 1)):
    """Key an effect bone: rows of (frame, scale, loc, rot). It is parked at `home` (inside the body) while it is off."""
    h = m.bones[bone][0]
    L = max(keys) if keys else 0
    first, last = rows[0], rows[-1]
    for r in rows:
        f, sc, loc, rot = (list(r) + [(0, 0, 0), (0, 0, 0)][len(r) - 2:])[:4]
        keys.setdefault(f, {})[bone] = dict(scale=HIDDEN if np.isscalar(sc) and sc <= 0 else sc, loc=tuple(loc), rot=tuple(rot))
    return keys


def park(keys, L, homes):
    """Every hidden effect waits as a point inside the body, so that not even a speck of it shows."""
    for b, (h, _, p) in m.bones.items():
        if not b.startswith('fx') or p != 'root':
            continue
        fr = sorted(f for f in keys if b in keys[f])
        hide = lambda f: dict(scale=HIDDEN, loc=tuple(V(*homes(f)) - h))
        if not fr:
            for f in (0, L):
                keys.setdefault(f, {})[b] = hide(f)
            continue
        for f in ({f for f in keys if not fr[0] <= f <= fr[-1]} | {0, L}) - set(fr):     # a key on every frame: nothing drifts
            keys.setdefault(f, {})[b] = hide(f)


# ================================================================ colours
INK0, INK1, INK2 = '#15153e', '#333680', '#8088e4'
PAPER0, PAPER1 = '#cfc6dc', '#fffdf6'
RED0, RED1 = '#a81c14', '#ff5436'
GOLD0, GOLD1 = '#b36a10', '#ffdf7a'
LILAC0, LILAC1 = '#a9b2f2', '#eef0ff'
paper = paint('bone', PAPER0, PAPER1, a=-.6, b=.5)
red = paint('bone', RED0, RED1)
gold = paint('metal', GOLD0, GOLD1)
pale = paint('bone', LILAC0, LILAC1)
black = paint('bone', '#0e0c2a', '#262258')


def ink(q):
    """Living ink: deep below, blue above, with a light bloom along the very top."""
    out = []
    for g in flat([q]):
        g.use('skin').surface('smooth', 1, .2)
        n = g.normals()
        g.col[:, :3] = mix(INK0, INK1, smoothstep(n[:, 2], -.75, .55))
        g.tint(INK2, smoothstep(n[:, 2], .45, 1.05) * .55)
        out.append(g)
    return out


# ================================================================ skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, 0, 0), (0, 0, .3), 'root')
m.bone('hips', (0, .34, .63), (0, .16, .64), 'body')
m.bone('spine', (0, .16, .64), (0, -.06, .64), 'hips')
m.bone('chest', (0, -.06, .64), (0, -.30, .67), 'spine')
m.bone('neck', (0, -.30, .72), (0, -.42, .90), 'chest')
HC = V(0, -.47, 1.07)
m.bone('head', (0, -.42, .90), (0, -.42, 1.25), 'neck')
m.bone('ear.L', (.135, -.40, 1.21), (.215, -.38, 1.46), 'head')
m.bone('bell', (0, -.445, .76), (0, -.455, .62), 'chest')
m.chain('arm', [(.115, -.25, .62), (.125, -.17, .36), (.125, -.24, .12)], 'chest', '.L')
m.bone('paw.L', (.125, -.24, .12), (.125, -.36, .04), 'arm2.L')
m.chain('leg', [(.12, .32, .60), (.15, .20, .36), (.15, .42, .20)], 'hips', '.L')
m.bone('foot.L', (.15, .42, .20), (.15, .30, .04), 'leg2.L')
TAIL = [(0, .40, .70), (0, .53, .74), (0, .64, .84), (0, .68, .98), (0, .65, 1.12), (0, .64, 1.25), (0, .72, 1.37)]
tail = m.chain('tail', TAIL, 'hips')
bd = unit((0, .80, .52))
BR = V(*TAIL[-1])
m.bone('brush1', BR, BR + bd * .17, tail[-1])
m.bone('brush2', BR + bd * .17, BR + bd * .36, 'brush1')
RB = [(.035, -.215, 1.10), (.075, -.15, 1.03), (.10, -.10, .93), (.11, -.065, .82)]
rib = {}
rib['L'] = m.chain('rib', RB, 'head', '.L')
m.mirror_bones()
rib['R'] = [b[:-1] + 'R' for b in rib['L']]
SPINE = ['hips', 'spine', 'chest', 'neck']

# ================================================================ the ink body: one skin
tor = Skin(None, [(0, .47, .66), (0, .36, .65), (0, .18, .645), (0, -.02, .63), (0, -.20, .63), (0, -.34, .66)],
           [(.05, .05), (.150, .135, .150), (.128, .120, .105), (.135, .125, .130), (.158, .140, .165), (.09, .09)])
nk = Skin(None, [(0, -.24, .68), (0, -.345, .82), (0, -.405, .95)], [(.120, .115), (.088, .088), (.080, .076)], up=(0, .7, .7))
parts = [tor.body(32, 40), nk.body(28, 20)]
FL = Skin(None, [(.095, -.25, .68), (.122, -.225, .52), (.128, -.175, .36), (.126, -.205, .24), (.125, -.24, .11)],
          [(.085, .115), (.072, .092), (.054, .060), (.047, .050), (.050, .054)], up=(0, -1, 0))
TH = Skin(None, [(.075, .36, .70), (.120, .31, .55), (.150, .225, .40), (.152, .20, .34)],
          [(.085, .12), (.098, .148), (.080, .098), (.055, .065)], up=(0, -1, 0))
SH = Skin(None, [(.151, .20, .36), (.152, .30, .275), (.150, .415, .20), (.150, .41, .12), (.150, .375, .06)],
          [(.062, .070), (.050, .058), (.044, .048), (.044, .046), (.046, .046)], up=(0, -1, .2))
for q in (FL, TH, SH):
    g = q.body(24, 24)
    parts += [g, g.mirrored()]
for x, y, s in ((.125, -.285, 1.0), (.150, .345, .95)):
    pw = [ball((.066 * s, .088 * s, .050), 24, 14).move(x, y, .052)]
    pw += [ball((.029, .046, .036), 16, 10).move(x + d * .047, y - .078 * s + abs(d) * .014, .038) for d in (-1, 0, 1)]
    for g in pw:
        parts += [g, g.mirrored()]
HP, HS = V(0, -.43, .95), V(.84, .84, .72)              # the head is modelled large and set on small: no kitten
small = lambda v: HP + (v - HP) * HS
parts += [ball((.236, .205, .210), 40, 24).move(*(HC + (0, .014, 0))).warp(small), ball((.11, .08, .07), 24, 14).move(0, -.575, 1.00).warp(small)]
body = fuse(parts, voxel=.0180, smooth=7, tris=99999)
put(None, ink(body), bones=[b for b in m.bones if b in SPINE + ['head', 'arm1.L', 'arm2.L', 'paw.L', 'leg1.L', 'leg2.L', 'foot.L', 'arm1.R', 'arm2.R', 'paw.R', 'leg1.R', 'leg2.R', 'foot.R']], power=6)


# ---------------------------------------------------------------- wisps: the ink never quite holds its shape
def wisp(pts, w, t, up, n=22):
    r = [(w * .55, t * .8), (w, t), (w * .82, t * .9), (w * .45, t * .6), (.004, .004)]
    return Skin(None, pts, r[:len(pts)] if len(pts) == 5 else [r[0], r[1], r[3], r[4]], up=up, side=(0, 0, 1)).body(18, n)


put('head', [ink(wisp([(.17, -.40, 1.06), (.245, -.31, 1.055), (.295, -.20, 1.085), (.320, -.09, 1.15)], .056, .028, (.8, -.4, 0))),
             ink(wisp([(.155, -.40, .97), (.225, -.30, .935), (.27, -.21, .935), (.300, -.12, .975)], .050, .026, (.8, -.4, 0)))], mirror=True)
put('arm1.L', ink(wisp([(.125, -.20, .42), (.13, -.125, .385), (.132, -.075, .395), (.133, -.045, .44)], .038, .024, (1, 0, 0))), mirror=True)
put('leg2.L', ink(wisp([(.15, .385, .235), (.153, .465, .215), (.155, .52, .235), (.156, .55, .285)], .036, .022, (1, 0, 0))), mirror=True)

# ---------------------------------------------------------------- brush lines on back, flanks and legs
back = Cast(body, (0, 0, .75), (1, 0, 0), (0, 1, 0))
swell = ((0, .10), (.22, .9), (.45, 1), (.75, .62), (1, .08))
put(None, pale(line_on(back, [(0, -.17), (.0, -.02), (0, .16), (0, .40)], .040, .009, prof=((0, .1), (.2, .8), (.5, 1), (.8, .6), (1, .1)))), bones=SPINE, power=6)
side = Cast(body, (.1, 0, .55), (0, 1, 0), (0, 0, 1))
# a brush moon on the haunch, three strokes behind the shoulder
a = np.radians(np.linspace(60, 368, 13))
put('leg1.L', pale(line_on(side, np.stack([.315 + .082 * np.cos(a), .02 + .082 * np.sin(a)], 1), .032, .009, step=.015, prof=((0, .15), (.12, .9), (.5, 1), (.85, .55), (1, .12)))), mirror=True)
for i in range(3):
    y = -.100 + .078 * i
    put(None, pale(line_on(side, [(y + .030, .188 - .004 * i), (y + .004, .135), (y + .010, .060), (y + .050, .002 + .022 * i)], .030, .009, step=.014, prof=((0, .12), (.35, 1), (.7, .7), (1, .1)))), bones=['spine', 'chest'], power=5, mirror=True)
for S, v, b in ((FL, .84, 'arm2.L'), (FL, .73, 'arm2.L')):
    put(b, pale(line_on(S, [(u, v + .045 * u / 180) for u in np.linspace(-172, 172, 9)], .021, .008, base=-.012, lift=.003, step=.013, prof=((0, .15), (.25, 1), (.7, .8), (1, .1)))), mirror=True)
for v in (.80, .69):
    put('foot.L' if v > .75 else 'leg2.L', pale(line_on(SH, [(u, v + .04 * u / 180) for u in np.linspace(-172, 172, 9)], .020, .008, base=-.012, lift=.003, step=.013, prof=((0, .15), (.25, 1), (.7, .8), (1, .1)))), mirror=True)

# ================================================================ the paper mask
MC = HC + (0, .042, -.005)


def mask_raw(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    q = (u / .245) ** 2 + (v / .235) ** 2
    y = -.262 * (1 - .60 * q - .09 * q * q)
    y = y - .058 * np.exp(-(u / .085) ** 2 - ((v + .080) / .062) ** 2)       # muzzle
    y = y - .016 * np.exp(-(u / .035) ** 2 - ((v + .015) / .09) ** 2)        # bridge of the nose
    y = y + .020 * np.exp(-((np.abs(u) - .100) / .055) ** 2 - ((v - .025) / .045) ** 2)      # eye sockets
    return MC + np.stack([u, y, v], -1)


face_ = Surf(mask_raw, out=lambda P, u, v: P - (MC + V(0, .15, 0)))
half = [(.0, -.196), (.075, -.188), (.150, -.150), (.222, -.075), (.243, .015), (.228, .100), (.170, .165), (.115, .200), (.055, .178), (0, .165)]
outl = half + [(-x, z) for x, z in half[-2:0:-1]]
msk, rim = shell(face_, outl, t=.016, base=-.022, inner=9, step=.017, edge=.007, flow=True, centre=(0, 0), trim=.02 * 0 + .012, trim_w=.020)
for g in paper(msk):
    g.tint('#e9d3dc', lambda v, n: smoothstep(-(v[:, 2] - MC[2]), .05, .20) * .5)
put('head', msk, red(rim))
MT = .016


def on_mask(o, h=.005, **kw):
    kw = {**dict(base=-.004, inner=3, step=.0085, edge=.004, r=.012), **kw}
    return shell(LM, o, t=h, **kw)


LM = Surf(lambda u, v: face_.at(u, v, MT), out=face_.out, eps=.003)


def eye(sg):
    s = lambda pts: [(sg * x, z) for x, z in pts]
    dark = on_mask(s([(.034, -.030), (.066, -.030), (.112, -.012), (.156, .026), (.204, .092), (.150, .070), (.096, .038), (.056, .006)]), .005, flow=True, centre=(sg * .108, .014))
    gl = on_mask(s([(.058, -.018), (.088, -.014), (.122, .004), (.156, .040), (.116, .033), (.082, .012)]), .010, flow=True, centre=(sg * .104, .010), base=.002)
    slit = on_mask(s([(.110, .030), (.114, .012), (.108, -.008), (.102, .010)]), .014, flow=True, centre=(sg * .108, .011), base=.006, inner=2)
    gl.grad('#ffb400', '#fff39a', 'z')
    gl.use('glow:#ffc21a')
    return black(dark), gl, black(slit)


put('head', eye(1), eye(-1))
stroke = dict(h=.006, base=-.004, step=.011)
pr = ((0, .12), (.25, .9), (.55, 1), (1, .10))
marks = []
for sg in (1, -1):
    marks += [line_on(LM, [(sg * .118, -.062), (sg * .155, -.052), (sg * .194, -.026)], .024, prof=pr, **stroke),
              line_on(LM, [(sg * .108, -.103), (sg * .152, -.098), (sg * .192, -.070)], .021, prof=pr, **stroke),
              line_on(LM, [(sg * .030, .150), (sg * .043, .108), (sg * .030, .062)], .020, prof=pr, **stroke),
              line_on(LM, [(sg * .022, .012), (sg * .072, .048), (sg * .124, .092), (sg * .172, .130)], .030, prof=((0, .2), (.3, 1), (.65, .8), (1, .08)), **stroke)]
marks.append(on_mask([(0, .152), (.017, .112), (0, .062), (-.017, .112)], .007, flow=True, centre=(0, .11)))
marks.append(on_mask([(-.027, -.040), (.027, -.040), (.012, -.062), (0, -.068), (-.012, -.062)], .010, r=.008, centre=(0, -.052)))
put('head', red(marks))
mouth = [line_on(LM, [(sg * .001, -.072), (sg * .010, -.096), (sg * .052, -.104), (sg * .104, -.078)], .012, h=.005, base=-.004, step=.008, ends=(1, .2)) for sg in (1, -1)]
put('head', black(mouth))

# ================================================================ ears, cord with bow, collar with bell
for_ear = Skin(None, [(.125, -.41, 1.185), (.165, -.40, 1.285), (.205, -.385, 1.385), (.228, -.372, 1.475)], [(.092, .040), (.080, .036), (.048, .024), (.006, .006)], up=(.12, -1, .1))
put('ear.L', ink(for_ear.body(28, 26, dome=(1, 0))), mirror=True)
put('ear.L', paper(shell(for_ear, [(-44, .22), (-40, .50), (0, .84), (40, .50), (44, .22), (0, .12)], .008, inner=4, flow=True, centre=(0, .42), step=.014, edge=.005)), mirror=True)
hd = Skin(None, [HC + (0, 0, -.18), HC + (0, .0, 0), HC + (0, 0, .19)], [(.13, .11), (.236, .209), (.13, .11)], up=(0, 1, 0))
cord = Surf(lambda u, v: HC + V(0, .004, .035) + np.stack([.238 * np.sin(np.radians(u)), .211 * np.cos(np.radians(u)), 0 * u + v], -1) * np.stack([1 - 0 * v, 1 - 0 * v, 1 + 0 * v], -1),
            math.radians(1) * .22, 1, lambda P, u, v: P - HC)
put('head', red(line_on(cord, [(-97, .006), (-55, .002), (0, 0), (55, .002), (97, .006)], .034, .013, base=-.012)))
kn = HC + (0, .225, .035)
put('head', red(ball((.036, .030, .034), 20, 12).move(*kn)))
loop = [(0, .0, 0), (.045, .012, .038), (.105, .022, .052), (.128, .024, .008), (.095, .016, -.026), (.04, .006, -.012)]
put('head', red(rope([kn + p for p in loop], .0165, 12, .013, True)), mirror=True)
rb = Skin(None, [kn + V(.012, .0, -.01)] + [V(*p) + (0, .03, .0) for p in RB[1:]], [(.018, .012), (.026, .011), (.031, .011), (.036, .011)], up=(0, 1, .2))
put(None, red(rb.body(16, 22)), bones=rib['L'], mirror=True, power=6)
put('rib3.L', gold(line_on(rb, [(u, .93) for u in np.linspace(-170, 170, 7)], .018, .006, base=-.006)), mirror=True)

nc, nd = V(0, -.345, .800), unit((0, -.62, .78))
fr_ = np.stack([V(1, 0, 0), np.cross(nd, V(1, 0, 0)), nd], 1)
a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
collar = [nc + fr_ @ V(.133 * math.cos(q), .140 * math.sin(q), 0) for q in a]
put('chest', red(rope(collar, .029, 14, .016, True, twist=2.6, lobes=3, depth=.14)))
bp = V(0, -.462, .715)
bell = lathe([(0, .078), (.020, .076), (.046, .060), (.064, .030), (.069, 0), (.073, -.008), (.073, -.020), (.066, -.028), (.050, -.050), (.026, -.064), (0, -.068)], 36, 3, 180)
put('bell', gold(bell.copy().move(*bp)), gold(ring(.020, .0085, 20, 10, sharp=180).rot(0, 90, 0).move(*(bp + (0, 0, .088)))))
belly = Surf(lambda u, v: bp + np.stack([.066 * np.sin(np.radians(u)) * np.cos(np.radians(v)), -.066 * np.cos(np.radians(u)) * np.cos(np.radians(v)), .070 * np.sin(np.radians(v))], -1), .00115, .0012, lambda P, u, v: P - bp)
put('bell', black([shell(belly, [(-10, -34), (0, -25), (10, -34), (0, -43)], .004, flow=True, step=.006, inner=2, edge=.002), line_on(belly, [(0, -40), (0, -62)], .008, .004, step=.006)]))

# ================================================================ tail: a brush
tl = Skin(np.arange(7.), TAIL, [.066, .060, .053, .047, .043, .040, .037], up=(0, 1, 0))
put(None, ink(tl.body(24, 64)), bones=['hips'] + tail, power=7)
for i in range(3):
    put(None, pale(line_on(tl, [(u, 2.55 + .62 * i + .22 * u / 180) for u in np.linspace(-172, 172, 9)], .022, .008, base=-.012, lift=.002, step=.013, prof=((0, .15), (.25, 1), (.7, .8), (1, .1)))), bones=tail, power=7)
F = lambda t: tuple(BR + bd * t)
fer = lathe([(0, -.05), (.040, -.05), (.046, -.040), (.043, -.028), (.045, .030), (.052, .040), (.056, .050), (.052, .060), (.046, .064), (0, .064)], 32, 2, 180)
put('brush1', gold(fer.aim(BR, bd, (0, -1, 0))))
put('brush1', red(ring(.047, .010, 32, 10, sharp=180).aim(F(.004), bd, (0, -1, 0))))
hair = Skin([0, .16, .36, .62, .84, 1], [F(.05), F(.105), F(.18), tuple(BR + bd * .28 + (0, 0, .004)), tuple(BR + bd * .37 + (0, -.002, .020)), tuple(BR + bd * .435 + (0, -.012, .050))],
            [(.042, .042), (.083, .083), (.106, .106), (.086, .086), (.042, .042), (.004, .004)], up=(0, -.5, .85))
g = paper(hair.body(40, 34, 0, .60, dome=(1, 0)))[0]
put(None, g, bones=['brush1', 'brush2'], power=6)
# the wet end: one clean wave of ink, a little fuller than the hair
ua = np.linspace(0, 360, 48, endpoint=False)
rings = []
for t in np.linspace(0, 1, 22):
    lo = .50 + .055 * np.sin(np.radians(5 * ua))
    v_ = lo + (1 - lo) * t
    rings.append(hair.at(ua, v_, -.006 if t == 0 else .007 * min(1, t * 8) * (1 - t ** 3)))
put(None, [q.use('gem') for q in ink(close(rings))], bones=['brush1', 'brush2'], power=6)

# the small head, then the whole cat drawn out: narrower, longer, taller
LEAN = V(.86, 1.06, 1.19)
on_head = lambda b: b == 'head' or b.startswith(('ear', 'rib'))
for g in m.parts:
    if all(on_head(b) for b in g.w[1]):
        g.v = small(g.v)
    if set(g.w[1]) == {'bell'}:
        g.v = bp + (0, 0, .088) + (g.v - bp - (0, 0, .088)) * .74
    g.v = g.v * LEAN
for b, (h, t, p) in list(m.bones.items()):
    if on_head(b):
        h, t = small(h), small(t)
    m.bones[b] = (h * LEAN, t * LEAN, p)

# ================================================================ poses
FEET = {'fl': ('arm1.L', 'arm2.L', 'paw.L', (0, 1, .1)), 'fr': ('arm1.R', 'arm2.R', 'paw.R', (0, 1, .1)),
        'hl': ('leg1.L', 'leg2.L', 'foot.L', (.15, -1, 0)), 'hr': ('leg1.R', 'leg2.R', 'foot.R', (-.15, -1, 0))}
STANCE = dict(at=(0, 0, 0), turn=(0, 0, 0), size=(1, 1, 1), hips=(0, .02, -.085, 5, 0, 0), spine=(-2, 0, 0), chest=(5, 0, 0), neck=(22, 0, 0), head=(2, 0, 0),
              ear=(-14, 4), bell=(0, 0), fl=(-.01, -.16, 0, 0), fr=(.01, .10, 0, 0), hl=(.01, .13, 0, 0), hr=(-.01, -.10, 0, 0), curl=(0, 0, 0), br=(0, 0, 0))


def solve(c):
    B = Body()
    B.turn('root')
    B.turn('body', c['turn'], c['at'])
    B.s['body'] = tuple(float(x) for x in (c['size'][0], c['size'][2], c['size'][1]))     # the bone's own axes: y runs up
    B.turn('hips', c['hips'][3:], c['hips'][:3])
    for b in ('spine', 'chest', 'neck'):
        B.turn(b, c[b])
    B.face('head', B.R['body'] @ quat(c['head']))      # the head looks where it is told, whatever the body does
    for q, s in (('.L', 1), ('.R', -1)):
        B.turn('ear' + q, (float(c['ear'][0]), 0, s * float(c['ear'][1])))
    B.turn('bell', (float(c['bell'][0]), float(c['bell'][1]), 0))
    for k, (u, l, e, pole) in FEET.items():
        x, y, z, p = c[k]
        F = B.R['body'] @ quat((p, 0, 0))
        B.reach(u, l, e, B.at('body', m.bones[e][0] + V(x, y, z)), np.array(B.R['body'] @ Vector(pole)), (1, 0, 0), 1 if k[0] == 'f' else -1)
        B.face(e, F)
    return B


chains = dict(tail=Chain(tail + ['brush1', 'brush2'], 'hips', (1, .30, .22, .16, .13, .11), 0, .86, 5, .10, 34),
              ribL=Chain(rib['L'], 'head', (1, .10, .05, .03), 5, .88, 5, .05, 40, .0, hit=('nk',)), ribR=Chain(rib['R'], 'head', (1, .10, .05, .03), 5, .88, 5, .05, 40, .6, hit=('nk',)))
caps = lambda B: dict(nk=(B.at('chest', V(0, -.06, .66) * LEAN), B.at('neck', V(0, -.42, .95) * LEAN), .13))
IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, up = math.sin(w), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.006 * s, 0, -.016 * up, 0, 0, 0)
    c['chest'] = c['chest'] + (2.0 * up, 0, 0)
    c['neck'] = c['neck'] + (-2.5 * up, 0, 3 * s)
    c['head'] = c['head'] + (1.5 * math.sin(w - .7), 5 * math.sin(w - .5), 9 * s)
    tw = max(0, 1 - abs(f - 50) / 3) + max(0, 1 - abs(f - 58) / 3) * .7
    c['ear'] = c['ear'] + (-14 * tw + 2 * s, 5 * tw)
    c['bell'] = np.array((5 * math.sin(2 * w), 6 * math.sin(w)))
    c['curl'] = np.array((3 * math.sin(w), 0, 5 * math.sin(w - .6)))
    return {**c, 'tail': c['curl']}


def alive(f, c):
    return {**c, 'tail': c['curl']}


idle = bake(solve, controls(STANCE, {}, IDLE, breathe), IDLE, chains, True, caps)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in ST.q})


# ================================================================ things made of ink and paper for the clips
def ink_gem(q):
    out = [g.use('gem') for g in ink(q)]
    for g in out:
        g.col[:, :3] = mix(INK0, '#2e3180', smoothstep(g.normals()[:, 2], -.6, 1.0))
    return out


def blob(R, h, seg=48, amp=.06):
    """A puddle with a soft wavy edge."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    w = 1 + amp * np.sin(3 * a + .6) + amp * .8 * np.sin(5 * a)
    ring_ = lambda r, z: np.stack([R * r * w * np.cos(a), R * r * w * np.sin(a), np.full(seg, z)], 1)
    return close([ring_(.96, .004), ring_(1, .012), ring_(.985, h * .6), ring_(.93, h * .92), ring_(.80, h), ring_(.55, h * .96), ring_(.25, h * .92)])


GO = -1.75                                             # where the cat leaps out of its puddle
fxb('fx_pool', (0, 0, 0))
put('fx_pool', ink_gem(blob(.60, .045)))
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
w_ = 1 + .06 * np.sin(3 * a + .6) + .048 * np.sin(5 * a)
for R, r in ((.47, .013), (.30, .011)):
    put('fx_pool', pale(rope(np.stack([R * w_ * np.cos(a), R * w_ * np.sin(a), 0 * a + .046], 1), r, 8, .05, True)))
fxb('fx_mask', HC)                                      # the mask floats on it, face up
m2, r2 = shell(face_, outl, t=.016, base=-.022, inner=5, step=.030, edge=.007, flow=True, centre=(0, 0), trim=.012, trim_w=.020)
put('fx_mask', [g.copy().warp(lambda v: HC + (v - HC) * HS * LEAN) for g in flat([paper(m2), red(r2), red(marks), eye(1), eye(-1)])])
path = lambda t: V(.26 * math.sin(2 * math.pi * t), GO * t, 0)
fxb('fx_trail', (0, 0, 0))
flat_ = Surf(lambda u, v: np.stack(np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), 0. * np.asarray(u, float)), -1), out=lambda P, u, v: np.broadcast_to(V(0, 0, 1), P.shape))
put('fx_trail', ink_gem(line_on(flat_, [path(t)[:2] for t in np.linspace(.02, 1, 9)], .34, .026, base=.004, step=.05, prof=((0, .1), (.12, .75), (.6, 1), (.85, .8), (1, .12)))),
    pale(line_on(flat_, [path(t)[:2] + (.115, 0) for t in np.linspace(.12, .9, 8)], .030, .012, base=.0, lift=.022, step=.05, prof=pr)))

# the great stroke: seven strands of a brush on one flat cone; a fan of bones lets it grow and dry from one end to the other
SC = V(0, GO, 1.02)
TILT = Euler((math.radians(-9), 0, 0), 'XYZ').to_matrix()
A0, A1, NS = 172, 372, 9
lanes = [(1.80, 176, 372, .050, 'pale'), (1.70, 172, 366, .100, 'ink'), (1.57, 174, 356, .108, 'ink'), (1.43, 178, 363, .108, 'ink'), (1.30, 184, 344, .100, 'ink'),
         (1.185, 192, 352, .080, 'ink'), (1.09, 204, 330, .042, 'red')]


def strand(R, a0, a1, w, lo, hi):
    """Part of one strand between the angles lo and hi, or None."""
    p0, p1 = max(a0, lo - 1.2), min(a1, hi + 1.2)
    if p1 - p0 < 3:
        return None
    n = max(4, int((p1 - p0) / 4.2))
    rings = []
    for t in np.linspace(p0, p1, n + 1):
        q = (t - a0) / (a1 - a0)
        k = w * (min(1, (q / .06 + .02)) ** .5 if q < .06 else 1) * (1 - max(0, (q - .55) / .45) ** 1.7 * .97)
        r0 = R + .05 * math.sin(math.radians(t) * 1.0)
        d, b = V(math.cos(math.radians(t)), math.sin(math.radians(t)), 0), np.linspace(0, 2 * np.pi, 8, endpoint=False)
        z = .30 * (R - 1.45)
        rings.append(d * r0 + V(0, 0, z) + np.outer(np.cos(b) * k, d + V(0, 0, .30)) + np.outer(np.sin(b) * k * .42, V(0, 0, 1)))
    g = close(rings)
    g.v = g.v @ np.array(TILT).T + SC
    return g


sect = []
for i in range(NS):
    lo, hi = A0 + (A1 - A0) * i / NS, A0 + (A1 - A0) * (i + 1) / NS
    c = math.radians((lo + hi) / 2)
    n = fxb(f'fx_ink{i}', SC + np.array(TILT) @ V(1.5 * math.cos(c), 1.5 * math.sin(c), 0), up=np.array(TILT) @ V(.15 * math.cos(c), .15 * math.sin(c), .04))
    sect.append(n)

for R, a0, a1, w, kind in lanes:                         # each strand is one piece that bends with all the sectors
    put(None, dict(pale=pale, ink=ink_gem, red=red)[kind](strand(R, a0, a1, w, A0 - 9, A1 + 9)), bones=sect, power=5)

# the splash: round drops with a tail, and the red seal that signs the work
HIT = V(0, -3.40, 1.00)
drops = []
for i in range(9):
    a = math.radians(40 * i + 10)
    n = fxb(f'fx_drop{i}', HIT)
    s = (1.0, .72, .86)[i % 3]
    g = lathe([(0, -.085), (.040, -.075), (.070, -.040), (.076, 0), (.060, .050), (.032, .110), (.012, .165), (0, .20)], 18, 2, 180).scale(s)
    d = V(math.cos(a), -.35 + .75 * math.sin(a), .55 + .25 * math.cos(2 * a))
    put(n, (red if i % 3 == 1 else ink_gem)(g.aim(HIT, -d)))
    drops.append((n, d * (1.15 + .2 * (i % 2))))
fxb('fx_star', HIT)
v, al, col = [(0, 0, 0)], [1], ['#ffffff']
for i in range(16):
    a, q = math.radians(22.5 * i), (.95, .24, .60, .24)[i % 4]
    v.append((q * math.cos(a), q * math.sin(a), 0)), al.append(.9 if i % 2 else .55), col.append('#fff3df' if i % 2 else '#ff8a5c')
g = fxgeo(v, [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], col, al)
m.add(g.copy().rot(12, 0, 0).move(*HIT), 'fx_star')
fxb('fx_seal', HIT + (0, 0, .42))
SQ = lambda s, r: rounded([(-s, -s), (s, -s), (s, s), (-s, s)], r, .03)
seal = shell(flat_, [(-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42)], t=.07, base=-.02, r=.12, edge=.03, step=.035)
back_ = seal.copy()
pads = [shell(flat_, [(.0, -.215), (.125, -.20), (.165, -.10), (.085, -.02), (0, .015), (-.085, -.02), (-.165, -.10), (-.125, -.20)], t=.022, base=0, flow=True, step=.025)]
for x, y, s in ((-.205, .055, .060), (-.080, .165, .068), (.080, .165, .068), (.205, .055, .060)):
    pads.append(shell(flat_, [(x + s * math.cos(q), y + 1.28 * s * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)], t=.022, base=0, flow=True, step=.02, inner=2, edge=.007))
frame_ = line_on(flat_, SQ(.335, .09)[::2], .034, .018, base=0, closed=True, step=.03)
lift = [g.move(0, 0, .070) for g in paper(pads) + paper(frame_)]
put('fx_seal', *[g.rot(14, 0, 0).move(*(HIT + (0, 0, .42))) for g in red(seal) + lift])

# ================================================================ the folding screen
SY, SH_, CW, WW = -.62, 1.62, .54, .60
fxb('fx_scr', (0, SY, 0), up=(0, 0, .3))
m.bone('scr.L', (CW, SY, .1), (CW, SY, .6), 'fx_scr')
m.bone('scr.R', (-CW, SY, .1), (-CW, SY, .6), 'fx_scr')
lacq = paint('bone', '#15153e', '#42479c')


def leaf_of(x0, x1, top):
    """One leaf: paper in a lacquer frame with gold corners, finished on both faces."""
    out, z0, c = [], .10, (x0 + x1) / 2
    zz = lambda u: top - .10 * ((u - 0) / (CW + WW)) ** 2 * 1.6
    fr = .040
    for sg in (-1, 1):
        S = Surf(lambda u, v, sg=sg: np.stack(np.broadcast_arrays(np.asarray(u, float), SY + sg * .010 + 0. * np.asarray(u, float), np.asarray(v, float)), -1),
                 out=lambda P, u, v, sg=sg: np.broadcast_to(V(0, sg, 0), P.shape))
        U, W = np.meshgrid(np.linspace(x0 + .01, x1 - .01, 6), np.linspace(0, 1, 9), indexing='ij')
        Q = S.raw(U, z0 + W * (zz(U) - z0)).reshape(-1, 3)
        g = Geo(Q, [(i * 9 + j, i * 9 + 9 + j, i * 9 + 10 + j, i * 9 + 1 + j) for i in range(5) for j in range(8)], sharp=180)
        if g.normals()[0][1] * sg < 0:
            g.f = [q[::-1] for q in g.f]
        g.paint(PAPER1).tint('#ffd9b0', lambda v, n: smoothstep(-v[:, 2], -.70, -.1) * .15).use('bone').surface('smooth', 1, .1)
        out.append(g)
    P = [(x0 + fr / 2, z0), (x1 - fr / 2, z0), (x1 - fr / 2, zz(x1)), (c, zz(c)), (x0 + fr / 2, zz(x0))]
    o = rounded(P, .03, .05)
    out += lacq(rope([(x, SY, z) for x, z in o], .030, 10, .09, True))
    for x, z in (P[0], P[1], P[2], P[4]):
        out += gold(ball((.043, .043, .050), 12, 8).move(x, SY, z))
    for x in (x0 + .09, x1 - .09):
        out += lacq(tube([(x, SY, .10), (x, SY, .035), (x, SY, .03)], [.028, .036, .040], 14))
    return out


put('fx_scr', leaf_of(-CW + .012, CW - .012, SH_))
put('scr.L', leaf_of(CW + .012, CW + WW, SH_))
put('scr.R', leaf_of(-CW - WW, -CW - .012, SH_))


def painting(sg):
    """The cat, moon and grass, painted on one side. sg = -1: the side that faces the rival."""
    S = Surf(lambda u, v: np.stack(np.broadcast_arrays(-sg * np.asarray(u, float), SY + sg * .017 + 0. * np.asarray(u, float), np.asarray(v, float)), -1),
             out=lambda P, u, v: np.broadcast_to(V(0, sg, 0), P.shape))
    ell = lambda x, z, a, b, n=10: [(x + a * math.cos(q), z + b * math.sin(q)) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    kw = dict(base=-.002, flow=True, step=.04, edge=.006, inner=3)
    mid = [red(shell(S, ell(.13, 1.12, .29, .29, 14), t=.006, **kw))]
    mid.append(ink(shell(S, [(-.02, .30), (.16, .29), (.25, .38), (.22, .56), (.12, .74), (.05, .88), (-.05, .88), (-.13, .72), (-.20, .52), (-.21, .36), (-.12, .29)], t=.014, **kw)))
    hx, hz = -.005, .98
    mid.append(ink(shell(S, [(hx - .165, hz - .02), (hx - .10, hz - .115), (hx, hz - .135), (hx + .10, hz - .115), (hx + .165, hz - .02), (hx + .160, hz + .09), (hx + .175, hz + .235), (hx + .085, hz + .145),
                             (hx, hz + .130), (hx - .085, hz + .145), (hx - .175, hz + .235), (hx - .160, hz + .09)], t=.022, base=-.002, r=.03, step=.02, edge=.007, inner=3, centre=(hx, hz))))
    mid.append(ink(line_on(S, [(.10, .33), (.30, .30), (.385, .44), (.33, .60), (.37, .76)], .075, .014, base=-.002, step=.03, prof=((0, .9), (.6, .8), (.8, 1.25), (1, .1)))))
    mid.append(red(line_on(S, [(-.085, .845), (-.01, .820), (.075, .845)], .038, .012, base=0, lift=.012, step=.02)))
    mid.append(gold(shell(S, ell(-.01, .775, .034, .034, 8), t=.030, base=0, flow=True, step=.012, edge=.008, inner=2)))
    for q in (1, -1):
        e = shell(S, [(hx + q * .035, hz - .012), (hx + q * .080, hz - .020), (hx + q * .125, hz + .032), (hx + q * .075, hz + .024)], t=.030, base=.01, flow=True, step=.012, edge=.004, inner=2)
        mid.append(e.paint('#ffd348').use('glow:#ffc21a'))
        mid.append(pale(line_on(S, [(-.10 * q - .02, .40), (-.13 * q - .02, .34)], .030, .008, base=0, lift=.012, step=.02, prof=pr)))
    side_ = []
    for q in (1, -1):
        b, x = [], q * (CW + WW / 2)
        for i, (dx, top, bend, w) in enumerate(((-.12, 1.02, -.10, .040), (.0, 1.26, .06, .050), (.12, .88, .13, .040))):
            b.append(ink(line_on(S, [(x + dx * .6, .20), (x + dx, .20 + (top - .2) * .5), (x + dx + bend, top)], w, .010, base=-.002, step=.04, prof=((0, .9), (.5, 1), (1, .1)))))
        b.append(red(shell(S, [(x + .10 * q - .045, .24), (x + .10 * q + .045, .24), (x + .10 * q + .045, .33), (x + .10 * q - .045, .33)], t=.012, base=-.002, r=.015, step=.02, edge=.004, inner=2)))
        side_.append((('scr.L' if q * -sg > 0 else 'scr.R'), b))
    put('fx_scr', mid)
    for n, b in side_:
        put(n, b)


painting(-1)
painting(1)
SV = V(0, SY - .10, .95)
fxb('fx_wave', SV)
for R, w, al in ((.62, .10, .9), (.88, .05, .7)):
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    d = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    m.add(ribbon(SV + d * (R - w), d * w, ['#ff7a50', '#fff4e4', '#ff7a50'], [0, al, 0], closed=True), 'fx_wave')
slips = []
for i in range(7):
    a = 2 * math.pi * i / 7
    c = V(math.cos(a) * .55, .05 + math.sin(a) * .5, .55 + .12 * (i % 3))
    n = fxb(f'fx_slip{i}', c)
    s = shell(Surf(lambda u, v, c=c: c + np.stack(np.broadcast_arrays(np.asarray(u, float), .35 * np.asarray(u, float) ** 2 / .1 * .1, np.asarray(v, float)), -1)), [(-.075, -.13), (.075, -.13), (.075, .13), (-.075, .13)],
              t=.012, base=-.012, r=.02, step=.035, inner=2, edge=.006)
    put(n, paper(s))
    put(n, red(line_on(Surf(lambda u, v, c=c: c + np.stack(np.broadcast_arrays(np.asarray(u, float), .35 * np.asarray(u, float) ** 2, np.asarray(v, float)), -1)), [(0, -.08), (0, .08)], .05, .008, lift=.010, step=.03, prof=pr)))
    slips.append((n, c, a))

# ================================================================ attack: melt, glide, leap, one stroke
L = 70
gone = (.0012, .0012, .0012)
K = {
    5: dict(hips=(0, .05, -.15, 3, 0, 0), chest=(8, 0, 0), neck=(16, 0, 0), head=(6, 0, 0), ear=(-26, 8), fl=(.03, -.10, 0, 0), fr=(-.03, -.04, 0, 0), curl=(4, 0, 0)),
    9: dict(size=(1, 1, 1), at=(0, 0, 0), hips=(0, .05, -.10, 0, 0, 0), head=(-4, 0, 0), curl=(-4, 0, 0)),
    13: dict(size=(1.22, 1.22, .10), at=(0, 0, 0), hips=(0, .05, -.18, 2, 0, 0), chest=(8, 0, 0), neck=(20, 0, 0), head=(-10, 0, 0), curl=(-10, 0, 0)),
    14: dict(size=gone, at=(0, 0, 0)),
    27: dict(size=gone, at=(0, GO, 0), hips=(0, 0, 0, -30, 0, 0), chest=(-10, 0, 0), neck=(-10, 0, 0), head=(-20, 0, 0), ear=(-40, 10),
             fl=(-.02, -.12, .10, 40), fr=(.02, -.12, .10, 40), hl=(-.02, .16, .0, 40), hr=(.02, .16, .0, 40), curl=(-8, 0, 0)),
    28: dict(size=(.75, .75, .5), at=(0, GO, 0)),
    30: dict(size=(.88, .88, 1.28), at=(0, GO, .42)),
    33: dict(size=(1, 1, 1), at=(0, GO, .80), hips=(0, 0, 0, -10, 14, 0), chest=(-4, 0, 6), neck=(6, 0, 0), head=(4, 0, 0), fl=(.06, -.22, .28, 50), fr=(-.06, -.16, .20, 40),
             hl=(.06, .20, .16, 50), hr=(-.06, .24, .20, 50), curl=(-17, 0, 0), br=(-10, 0, 0)),
    37: dict(at=(0, GO, .80), hips=(0, 0, 0, 0, 16, 0), chest=(0, 0, 8), curl=(-17, 0, 0), ear=(-34, 12), head=(4, 0, 0), fl=(.06, -.16, .24, 40), hl=(.06, .16, .12, 40), hr=(-.06, .20, .16, 40), fr=(-.06, -.14, .18, 40)),
    42: dict(at=(0, GO, 0), hips=(0, .03, -.20, 2, 0, 0), chest=(6, 0, 0), neck=(12, 0, 0), head=(0, 0, 0), ear=(-20, 6), curl=(-4, 0, 0),
             fl=(.05, -.12, 0, 0), fr=(-.05, -.02, 0, 0), hl=(.05, .05, 0, 0), hr=(-.05, .0, 0, 0)),
    48: dict(at=(0, GO, 0), hips=(0, .02, -.12, 1, 0, 0), chest=(2, 0, 0), neck=(4, 0, 0), head=(4, 0, 0), ear=(-4, 0), curl=(4, 0, 0),
             fl=(.05, -.12, 0, 0), fr=(-.05, -.02, 0, 0), hl=(.05, .05, 0, 0), hr=(-.05, .0, 0, 0)),
    52: dict(at=(0, GO + .10, .0), hips=(0, .0, -.18, -4, 0, 0), fl=(.03, -.10, 0, 0), fr=(-.03, -.02, 0, 0), hl=(.03, .05, 0, 0), hr=(-.03, .0, 0, 0)),
    57: dict(at=(0, GO * .45, .42), hips=(0, 0, .02, 10, 0, 0), chest=(4, 0, 0), neck=(-4, 0, 0), head=(12, 0, 0), ear=(-14, 4), curl=(6, 0, 0),
             fl=(0, -.14, .10, 30), fr=(0, -.06, .12, 30), hl=(0, .08, .12, 20), hr=(0, .02, .14, 20)),
    62: dict(at=(0, 0, 0), hips=(0, .04, -.15, 0, 0, 0), chest=(4, 0, 0), neck=(4, 0, 0), head=(6, 0, 0), ear=(-6, 0), curl=(4, 0, 0),
             fl=(.01, -.05, 0, 0), fr=(-.01, .035, 0, 0), hl=(.02, .06, 0, 0), hr=(-.02, -.03, 0, 0)),
}


def leap(f, c):
    c['turn'] = c['turn'] + (0, 0, 360 * float(smoothstep((f - 28.5) / 13.0) * .55 + .45 * np.clip((f - 28.5) / 13.0, 0, 1)))
    if f in range(14, 28):
        c['size'] = V(*gone)
    return {**c, 'tail': c['curl']}


att = bake(solve, controls(STANCE, K, L, leap), L, chains, False, caps, jumps=((13, 28), (41, 42)))
keys = keys_of(att, range(0, L + 1), ST)
for f in range(8, 35):                                   # the puddle glides on an S-curve
    t = float(smoothstep(f, 13.5, 27))
    p = path(t)
    sp = 1 + .45 * math.sin(math.pi * np.clip((f - 14) / 13, 0, 1))
    k = float(smoothstep(f, 7, 13)) * (1 - float(smoothstep(f, 29, 34))) or HIDDEN
    keys[f]['fx_pool'] = dict(loc=tuple(p), scale=(k * (1 - .25 * (sp - 1)), max(k, HIDDEN), k * sp), rot=(0, 0, 40 * math.cos(2 * math.pi * t) * math.sin(math.pi * t) * .5))
    if 13 <= f <= 29:
        s = 1.2 if 14 <= f <= 27 else (HIDDEN if f in (13, 29) else .8)
        keys[f]['fx_mask'] = dict(loc=tuple(p + V(0, .28, .20 + .02 * math.sin(f)) - HC), rot=(-66 + 5 * math.sin(f * .7), 0, 10 * math.sin(f * .5)), scale=s)
for f, k in ((14, HIDDEN), (17, .22), (20, .55), (23, .82), (26, 1), (31, 1)):
    keys[f]['fx_trail'] = dict(scale=(1, 1, max(k, .002)) if k > .01 else HIDDEN)
keys[35]['fx_trail'] = dict(scale=(.05, .3, 1))
keys[36]['fx_trail'] = dict(scale=HIDDEN)
home_ = [m.bones[n][0] for n in sect]
for f in range(31, 54):                                 # it swells behind the brush, then dries; what is not drawn waits at its end
    k = [1.04 * float(smoothstep(f, 31.6 + .6 * i, 33.6 + .6 * i)) - .04 * float(smoothstep(f, 33.6 + .6 * i, 35.6 + .6 * i)) for i in range(NS)]
    k = [q * (1 - float(smoothstep(f, 43 + .75 * i, 47 + .75 * i))) for i, q in enumerate(k)]
    on = [i for i in range(NS) if k[i] > .03]
    for i, n in enumerate(sect):
        if i in on:
            keys[f][n] = dict(scale=(1, k[i], max(k[i], .3)))           # the bones point outwards: k is the width
        else:
            j = min(max(i, on[0]), on[-1]) if on else (0 if f < 40 else NS - 1)
            keys[f][n] = dict(scale=HIDDEN, loc=tuple(home_[j] - home_[i]))
for i, (n, d) in enumerate(drops):
    for f, k, r in ((34, 0, HIDDEN), (36, .30, 1), (39, .72, 1.1), (43, .98, .8), (47, 1.08, HIDDEN)):
        keys[f][n] = dict(loc=tuple(d * k + V(0, 0, -1.1 * (max(f - 36, 0) / 11) ** 2)), scale=r)
for f, k in ((34, HIDDEN), (36, 1), (38, 1.12), (41, HIDDEN)):
    keys[f]['fx_star'] = dict(scale=k, rot=(0, 0, (f - 34) * 5))
for f, k, z, r in ((37, HIDDEN, .9, -30), (39, 1.35, .55, -14), (41, 1.0, 0, 6), (43, 1.06, .03, 6), (45, 1, 0, 6), (52, 1, 0, 6), (54, 1.1, .04, 6), (57, HIDDEN, 0, 6)):
    keys[f]['fx_seal'] = dict(scale=k, loc=(0, 0, z), rot=(0, 0, r))
park(keys, L, lambda f: (0, 0, .35) if f < 30 or f > 55 else (0, GO, .5))
m.clip('attack', L, keys, hit=36)

# ================================================================ defend: the cat folds into its screen
L = 62
low_ = dict(hips=(0, .04, -.17, 2, 0, 0), chest=(6, 0, 0), neck=(14, 0, 0), head=(4, 0, 0), ear=(-24, 8), curl=(6, 0, 0))
K = {4: {**low_, 'at': (0, 0, 0), 'size': (1, 1, 1)},
     8: dict(at=(0, -.25, .22), size=(1, .55, 1.15), hips=(0, 0, 0, -24, 0, 0), head=(0, 0, 0), curl=(-6, 0, 0), ear=(-10, 0)),
     10: dict(at=(0, SY * .8, .16), size=(1.05, .05, 1.1)), 11: dict(at=(0, SY, .1), size=gone),
     51: dict(at=(0, SY, .1), size=gone, hips=(0, 0, 0, -16, 0, 0), head=(0, 0, 0)), 53: dict(at=(0, SY * .5, .16), size=(1.0, .35, 1.12)),
     56: dict(at=(0, 0, 0), size=(1.05, 1.05, .90), **low_), 59: dict(size=(.99, .99, 1.03))}


def fold(f, c):
    c['turn'] = c['turn'] + (0, 0, 180 * float(smoothstep(f, 5, 11)) if f < 30 else 180 + 180 * float(smoothstep(f, 50, 55)))
    if 11 <= f <= 51:
        c['size'] = V(*gone)
    return {**c, 'tail': c['curl']}


dfn = bake(solve, controls(STANCE, K, L, fold), L, chains, False, caps, jumps=((10, 52),))
keys = keys_of(dfn, range(0, L + 1), ST)
for f, w, h, y, lean, rz in ((8, HIDDEN, 0, 0, 0, 0), (9, .05, .55, .1, 0, 0), (12, 1.0, 1.06, 0, -4, 0), (14, 1, .98, 0, 1, 0), (16, 1, 1, 0, 0, 0), (25, 1, 1, 0, 0, 0), (27, 1, .97, .15, -9, 0), (30, 1, 1.01, .11, 3, 0), (34, 1, 1, .05, -1, 0), (38, 1, 1, 0, 0, 0),
                             (47, 1, 1, 0, 0, 0), (49, .9, 1.04, 0, 0, 0), (52, .05, .8, .2, 0, 0), (53, HIDDEN, 0, .2, 0, 0)):
    keys[f]['fx_scr'] = dict(scale=(w, h, 1 if w > .5 else .6) if h else HIDDEN, loc=(0, y, 0), rot=(lean, 0, rz))
for q, s in (('L', 1), ('R', -1)):
    for f, a in ((9, 172), (12, 172), (15, 60), (18, 18), (20, 25), (25, 25), (27, 42), (30, 20), (34, 27), (38, 25), (44, 25), (49, 172), (53, 172)):
        keys[f][f'scr.{q}'] = dict(rot=(0, 0, -s * a))
for i, (n, c, a) in enumerate(slips):
    s = 3 + i % 3
    out = V(math.cos(a), math.sin(a) * .8, .25)
    for f, k, r, sp in ((s, .2, HIDDEN, 0), (s + 3, .75, 1, 90), (s + 6, .55, 1, 170), (s + 9, 0, HIDDEN, 250), (47 + i % 3, 0, HIDDEN, 0), (50 + i % 3, .6, 1, 80), (54 + i % 3, 1.0, .8, 170), (58, 1.15, HIDDEN, 240)):
        tgt = c + out * k if k else V(.4 * math.cos(a), SY, .9 + .4 * math.sin(a))
        keys[f][n] = dict(loc=tuple(tgt - c + (0, 0, .5 * k)), rot=(20 * math.sin(a), 0, sp), scale=r)
for f, k in ((25, HIDDEN), (28, .8), (31, 1.35), (34, HIDDEN)):
    keys[f]['fx_wave'] = dict(scale=k, loc=(0, 0, 0))
park(keys, L, lambda f: (0, 0, .35) if f < 7 or f > 56 else (0, SY, .8))
m.clip('defend', L, keys, guard=(16, 46))

rest = keys_of(idle, range(0, IDLE + 1, 2), ST)
park(rest, IDLE, lambda f: (0, 0, .62))
m.clip('idle', IDLE, rest, loop=True)

# ================================================================ summon: out of the puddle, once round, and the brush has drawn its ring
L = 54
K = {0: dict(at=(0, 0, 0), size=(1, 1, 1), hips=(0, .02, -.27, 4, 0, 0), chest=(12, 0, 0), neck=(34, 0, 0), head=(38, 0, 0), ear=(-44, 12), curl=(-12, 0, 0), fl=(.05, -.14, 0, 0), fr=(-.05, -.06, 0, 0), hl=(.05, .05, 0, 0), hr=(-.05, 0, 0, 0)),
     9: dict(at=(0, 0, 0), size=(1, 1, 1), hips=(0, .05, -.30, 2, 0, 0), chest=(14, 0, 0), neck=(36, 0, 0), head=(30, 0, 0), ear=(-44, 12), curl=(-10, 0, 0), fl=(.05, -.14, 0, 0), fr=(-.05, -.06, 0, 0), hl=(.05, .05, 0, 0), hr=(-.05, 0, 0, 0)),
     14: dict(at=(0, 0, .30), size=(.94, .94, 1.12), hips=(0, 0, 0, -16, 8, 0), chest=(-6, 0, 4), neck=(-4, 0, 0), head=(6, 0, 0), curl=(-15, 0, 0), fl=(.06, -.20, .24, 45), fr=(-.06, -.14, .20, 40), hl=(.05, .20, .10, 45), hr=(-.05, .22, .12, 45)),
     19: dict(at=(0, 0, .52), size=(1, 1, 1), hips=(0, 0, 0, -4, 14, 0), chest=(0, 0, 6), neck=(6, 0, 0), head=(6, 0, 0), curl=(-17, 0, 0), ear=(-36, 12), fl=(.06, -.18, .24, 45), fr=(-.06, -.14, .20, 40), hl=(.06, .16, .14, 40), hr=(-.06, .20, .16, 40)),
     26: dict(at=(0, 0, 0), size=(1, 1, 1), hips=(0, .05, -.25, 4, 0, 0), chest=(10, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), ear=(-34, 10), curl=(-4, 0, 0), fl=(.07, -.14, 0, 0), fr=(-.07, -.06, 0, 0), hl=(.06, .06, 0, 0), hr=(-.06, .02, 0, 0)),
     35: dict(hips=(0, .05, -.21, 3, 0, 0), chest=(8, 0, 0), neck=(16, 0, 0), head=(-8, 0, 0), ear=(-26, 8), curl=(3, 0, 0), fl=(.07, -.14, 0, 0), fr=(-.07, -.06, 0, 0), hl=(.06, .06, 0, 0), hr=(-.06, .02, 0, 0)),
     43: dict(hips=(0, .02, -.08, 1, 0, 0), chest=(-2, 0, 0), neck=(-6, 0, 0), head=(4, 0, 0), ear=(-6, 2), curl=(2, 0, 0), fl=(.03, -.09, .05, 10), fr=(-.02, .0, 0, 0))}
whirl = lambda f: -270 * (1 - float(smoothstep(f, 9.5, 25.5)))


def twist(f, c):
    c['turn'] = c['turn'] + (0, 0, whirl(f))
    return {**c, 'tail': c['curl']}


smn = bake(solve, controls(STANCE, K, L, twist), L, chains, False, caps, fresh=True)
keys = keys_of(smn, range(0, L + 1), ST)
for f in range(0, 34):
    k = (1 + .05 * math.sin(f * .9)) * (1 - float(smoothstep(f, 20, 32)))
    keys[f]['fx_pool'] = dict(scale=(k, k, k) if k > .01 else HIDDEN, loc=(0, .04, 0), rot=(0, 0, 2.0 * f))
up_ = V(0, -GO, -.62)                                   # the same ring of strands, now round the cat itself
when = [next((f for f in range(9, 30) if whirl(f) + 450 >= A0 + (A1 - A0) * (i + .5) / NS), 28) for i in range(NS)]
for f in range(10, 45):
    k = [float(smoothstep(f, w - 1.5, w + .8)) * (1 - float(smoothstep(f, 31 + .8 * i, 36 + .8 * i))) for i, w in enumerate(when)]
    on = [i for i in range(NS) if k[i] > .03]
    for i, n in enumerate(sect):
        if i in on:
            keys[f][n] = dict(scale=(1, k[i] * .8, max(k[i], .3)), loc=tuple(up_))
        else:
            j = min(max(i, on[0]), on[-1]) if on else (0 if f < 25 else NS - 1)
            keys[f][n] = dict(scale=HIDDEN, loc=tuple(home_[j] - home_[i] + up_))
for i, (n, d) in enumerate(drops):
    o = V(d[0], d[1] * 1.0, 0)
    o = unit(V(math.cos(.7 * i), math.sin(.7 * i), 0))
    for f, k, z, r in ((11, .3, .05, HIDDEN), (13, .55, .55, 1), (17, .95, .95, 1.05), (22, 1.30, .60, .8), (26, 1.45, .10, HIDDEN)):
        keys[f][n] = dict(loc=tuple(o * k + V(0, 0, z) - m.bones[n][0]), scale=r)
park(keys, L, lambda f: (0, 0, .30))
m.clip('summon', L, keys, land=26)

if __name__ == '__main__':
    if '--count' in sys.argv:
        for ln, n in sorted(COUNT.items(), key=lambda q: -q[1])[:14]:
            print(f'  line {ln}: {n} triangles')
    m.finish(ao=.26, ao_dist=.22, ao_tint='#3a3a7a', card=dict(clip='attack', frame=38, yaw=-122, pitch=32, zoom=1.52, shift=(.045, .03)))

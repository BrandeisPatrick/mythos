"""Kagerune, Moon Fang: a lean wolf ninja with two crescent sickles on one silver chain and a scarf that flows like smoke.

Everything is laid on smooth surfaces: `Skin` is a cross-section swept along a curve, `Cast` a modelled body seen from one side;
`shell` puts a plate on them and `line_on` a raised line. Poses are written as controls (hips, hands, blades, feet) and solved for
each frame; scarf and tail swing by themselves and the chain hangs between the two hands (`Links`).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *
from human import lock as hair, strand as loose      # locks with modelled strands

m = Monster('kagerune', 'Kagerune, Moon Fang', deck='Shadow', role='medium', attribute='DARK', type='Beast-Warrior', level=5,
            atk=2200, defense=1600, accent='#9fd4ff', range='melee',
            lore='On the night the moon was stolen, two pieces of it were left behind, and a wolf had them ground to an edge. '
                 'He has never been seen to strike, only to have been standing somewhere else.')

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


def line_on(S, path, w=.02, h=.010, base=-.004, step=.028, ends=(1, 1), closed=False, metres=None, lift=0.0, prof=None, sides=3, ring=False):
    """A raised rounded line on a surface along [(u, v), ...]. ends: width at both ends (0 = a brush tip). ring: right round a limb.
    prof: width along the length as [(t, k), ...], for brush strokes that swell."""
    k = np.array([S.ku, S.kv])
    if ring:                                            # right round a limb: u runs from 0 to 360 and meets itself
        p, closed = np.asarray(path, float), True
        n = max(10, int(round(360 * S.ku / step)))
        q = np.linspace(0, 360, n, endpoint=False)
        o = np.argsort(p[:, 0] % 360)
        c = np.stack([q, np.interp(q, p[o, 0] % 360, p[o, 1], period=360)], 1) * k
        t = np.roll(c, -1, 0) - np.roll(c, 1, 0)
        t[[0, -1], 0] += 360 * k[0]
    else:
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
FUR0, FUR1 = '#23235c', '#6f76c4'
PAL0, PAL1 = '#8f90cc', '#f6f5ff'
CLO0, CLO1 = '#15143a', '#36367e'
PLA0, PLA1 = '#1a1b4a', '#474ca0'
SIL0, SIL1 = '#97a4d8', '#fdfeff'
RED0, RED1 = '#a3162a', '#ff4a42'
fur = paint('skin', FUR0, FUR1, a=-.8, b=.9)
pale = paint('skin', PAL0, PAL1, a=-.75, b=.55)


def patch(g, mask):
    """Pale fur where mask(v) is 1."""
    k = np.clip(mask(g.v), 0, 1)[:, None]
    g.col[:, :3] = g.col[:, :3] * (1 - k) + mix(PAL0, PAL1, smoothstep(g.normals()[:, 2], -.75, .55)) * k
    return g


cloth = paint('skin', CLO0, CLO1)
plate_c = paint('bone', PLA0, PLA1)
silver = paint('bone', SIL0, SIL1, a=-.6, b=.5)
steel = paint('metal', SIL0, SIL1)
red = paint('skin', RED0, RED1)
wrap_c = paint('skin', '#8a86c8', '#dcd8fa')
black = paint('bone', '#0d0e2a', '#262a5c')
MOON, HALO, DEEP = '#fbfdff', '#8fd0ff', '#6a5cff'
pr = ((0, .12), (.25, .9), (.55, 1), (1, .10))
SIDES = ((1, '.L'), (-1, '.R'))

# ================================================================ skeleton (arms out to the side, legs straight down)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, 0, 0), (0, 0, .3), 'root')
m.bone('hips', (0, .03, 1.12), (0, .03, 1.28), 'body')
m.bone('waist', (0, .03, 1.28), (0, .01, 1.46), 'hips')
m.bone('chest', (0, .01, 1.46), (0, .02, 1.80), 'waist')
m.bone('neck', (0, .02, 1.82), (0, -.04, 1.97), 'chest')
m.bone('head', (0, -.04, 1.97), (0, -.04, 2.25), 'neck')
m.bone('jaw', (0, -.10, 1.945), (0, -.36, 1.90), 'head')
m.bone('ear.L', (.085, .0, 2.12), (.135, .03, 2.38), 'head')
SHZ = 1.76
m.bone('clav.L', (.05, .02, 1.76), (.21, .02, SHZ), 'chest')
m.bone('pad.L', (.21, .02, SHZ), (.21, .02, SHZ + .15), 'clav.L')
m.bone('arm1.L', (.23, .02, SHZ), (.61, .02, SHZ), 'clav.L')
m.bone('arm2.L', (.61, .02, SHZ), (.98, .02, SHZ), 'arm1.L')
m.bone('hand.L', (.98, .02, SHZ), (1.10, .02, SHZ), 'arm2.L')
GR = V(1.075, .02, SHZ - .040)
m.bone('kama.L', GR, GR + (0, -.3, 0), 'hand.L')
m.chain('leg', [(.125, .03, 1.10), (.165, -.085, .74), (.165, .145, .39)], 'hips', '.L')
m.bone('foot.L', (.165, .145, .39), (.165, -.05, .05), 'leg2.L')
m.bone('tas.L', (.19, .03, 1.18), (.23, .03, .92), 'hips')
m.bone('flapF', (0, -.135, 1.16), (0, -.16, .80), 'hips')
m.bone('flapB', (0, .185, 1.16), (0, .23, .80), 'hips')
TAIL = [(0, .16, 1.10), (0, .36, 1.05), (0, .57, .96), (0, .79, .90), (0, 1.01, .92), (0, 1.20, 1.02)]
tail = m.chain('tail', TAIL, 'hips')
SA = [(.05, .15, 1.90), (.10, .34, 1.95), (.13, .56, 1.96), (.12, .79, 1.91), (.08, 1.02, 1.86), (.04, 1.25, 1.86), (.02, 1.48, 1.91), (.04, 1.71, 1.97), (.09, 1.94, 1.99), (.14, 2.17, 1.95), (.15, 2.40, 1.92)]
SB = [(-.06, .14, 1.88), (-.13, .33, 1.87), (-.19, .54, 1.82), (-.23, .76, 1.78), (-.25, .98, 1.78), (-.25, 1.20, 1.82), (-.24, 1.42, 1.85)]
sca, scb = m.chain('sca', SA, 'chest'), m.chain('scb', SB, 'chest')
m.mirror_bones()
NL, LK = 18, .106
for i in range(NL):
    x = (i - (NL - 1) / 2) * LK
    m.bone(f'link{i}', (x, .5, .3), (x + .05, .5, .3), 'root')
links = [f'link{i}' for i in range(NL)]

# ================================================================ body: cloth below, fur above, each one skin
TOR = Skin(None, [(0, .04, 1.05), (0, .035, 1.18), (0, .02, 1.36), (0, .005, 1.58), (0, .015, 1.76), (0, .02, 1.88)],
           [(.150, .125), (.172, .132), (.136, .108), (.215, .160), (.205, .140), (.085, .085)], up=(0, -1, 0), pw=2.2)
parts = [TOR.body(32, 36)]
ARM = Skin(None, [(.16, .02, 1.765), (.28, .02, 1.765), (.44, .02, 1.755), (.60, .02, 1.755), (.72, .02, 1.755), (.90, .02, 1.76), (1.0, .02, 1.76)],
           [(.085, .085), (.092, .098), (.072, .080), (.056, .060), (.072, .070), (.048, .048), (.044, .042)], up=(0, 0, 1), side=(0, -1, 0))
SHO = Skin([0, .5, 1], [(.10, .02, 1.74), (.20, .02, 1.755), (.31, .02, 1.762)], [(.11, .11), (.108, .115), (.088, .092)], up=(0, 0, 1), side=(0, -1, 0))
PAN = Skin(None, [(.105, .035, 1.15), (.140, -.005, .98), (.166, -.050, .84), (.168, -.055, .72), (.165, .0, .62)],
           [(.115, .135), (.138, .158), (.128, .140), (.100, .105), (.062, .066)], up=(0, -1, 0))
SHIN = Skin(None, [(.165, -.075, .74), (.165, .010, .61), (.165, .110, .46), (.165, .147, .37), (.165, .115, .22), (.165, .05, .10)],
            [(.075, .082), (.068, .072), (.050, .052), (.046, .050), (.048, .046), (.060, .050)], up=(0, -1, -.3))
for q in (SHO, PAN):
    g = q.body(26, 22)
    parts += [g, g.mirrored()]
suit = fuse(parts, voxel=.031, smooth=4, tris=99999)
BODY = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R']
put(None, cloth(suit), bones=BODY, power=6)

g = ARM.body(22, 28, .20, 1)
put(None, fur(g), bones=['arm1.L', 'arm2.L', 'hand.L'], power=8, mirror=True)
paw = [SHIN.body(22, 30)]
paw.append(ball((.078, .125, .062), 24, 14).move(.165, -.055, .062))
for d in (-1.5, -.5, .5, 1.5):
    paw.append(ball((.027, .055, .040), 14, 10).move(.165 + d * .038, -.165 + abs(d) * .012, .040))
paw = fuse(paw, voxel=.0215, smooth=4, tris=99999)
fur(paw)
patch(paw, lambda v: smoothstep(-v[:, 2] - .30 * v[:, 1], -.150, -.120))
put(None, paw, bones=['leg2.L', 'foot.L'], power=8, mirror=True)
for d in (-1.5, -.5, .5, 1.5):
    x, y = .165 + d * .038, -.205 + abs(d) * .012
    put('foot.L', black(rope([(x, y, .040), (x * 1.0 + d * .002, y - .035, .030), (x + d * .003, y - .062, .008)], [.014, .012, .004], 8, .015)), mirror=True)

# hands: closed round the grip, which runs along Y
hand = [ball((.062, .066, .040), 20, 12).move(1.045, .02, SHZ + .002)]
for i in range(4):
    y = .02 + (i - 1.5) * .034
    r = .0205 if i in (1, 2) else .0185
    hand.append(rope([(1.075, y, SHZ + .010), (1.118, y, SHZ - .008), (1.128, y, SHZ - .046), (1.098, y, SHZ - .080), (1.062, y, SHZ - .072)], r, 8, .022))
hand.append(rope([(1.015, -.030, SHZ - .012), (1.040, -.060, SHZ - .040), (1.085, -.062, SHZ - .072), (1.108, -.040, SHZ - .084)], .021, 10, .02))
put('hand.L', pale(hand), mirror=True)


# ================================================================ head
def oval(x, y, z, a, b, c, seg=28):
    return ball((a, b, c), seg, seg // 2).move(x, y, z)


MZ = Skin(None, [(0, -.10, 2.005), (0, -.20, 1.990), (0, -.31, 1.968), (0, -.405, 1.950)], [(.100, .085), (.074, .062, .055), (.056, .046, .040), (.040, .034, .032)])
hp = [oval(0, -.03, 2.055, .138, .150, .125, 36), MZ.body(28, 24), oval(0, .02, 1.95, .100, .110, .12)]
for s in (1, -1):
    hp += [oval(s * .085, -.055, 1.985, .072, .080, .070), oval(s * .060, -.150, 2.075, .042, .040, .026, 18)]
head = fuse(hp, voxel=.0165, smooth=5, tris=99999)
fur(head)
patch(head, lambda v: smoothstep(-v[:, 2] - .16 * np.minimum(v[:, 1] + .14, 0) + .22 * np.maximum(np.abs(v[:, 0]) - .06, 0), -1.985, -1.965))
put('head', head)
JW = Skin(None, [(0, -.09, 1.945), (0, -.19, 1.925), (0, -.30, 1.912), (0, -.375, 1.910)], [(.075, .035), (.054, .026), (.040, .022), (.026, .016)])
put('jaw', pale(JW.body(24, 18)))
put('head', black(oval(0, -.432, 1.968, .026, .020, .019, 18)))
for s in (1, -1):
    put('head', silver(rope([(s * .036, -.360, 1.925), (s * .037, -.364, 1.900), (s * .035, -.362, 1.872)], [.0095, .008, .002], 8, .01)))
# eyes: lit almonds in a dark slanted field
du = unit((.62, .78, 0))
EY = Cast(head, (.080, -.150, 2.035), du, unit(np.cross(unit((.78, -.62, .10)), du)), .25)
EY.eps = .008
e1 = shell(EY, [(-.060, -.020), (-.020, -.022), (.030, .004), (.075, .044), (.030, .038), (-.025, .016)], t=.006, base=-.006, flow=True, step=.008, inner=3, edge=.003)
e2 = shell(EY, [(-.040, -.008), (-.012, -.009), (.024, .010), (.046, .028), (.012, .022), (-.022, .007)], t=.012, base=.0, flow=True, step=.007, inner=3, edge=.004)
put('head', black(e1), e2.grad('#58b8ff', '#e8fbff', 'z').use('glow:#8fd8ff'), mirror=True)
# brow stripes and a dark cheek stroke
put('head', pale(line_on(EY, [(-.052, .034), (-.010, .040), (.040, .064)], .020, .006, base=-.004, step=.010, prof=pr)), mirror=True)

# ears
EAR = Skin(None, [(.082, -.005, 2.115), (.108, .003, 2.205), (.130, .014, 2.300), (.142, .026, 2.385)], [(.062, .032), (.058, .030), (.036, .020), (.004, .004)], up=(.25, -1, .1))
put('ear.L', fur(EAR.body(24, 24, dome=(1, 0))), pale(shell(EAR, [(-46, .16), (-40, .5), (0, .86), (40, .5), (46, .16), (0, .06)], .007, base=-.004, flow=True, centre=(0, .4), step=.013, edge=.004)), mirror=True)
# mane and cheek ruff: layers of locks with strands, indigo above, pale below
DARKH, PALEH = ('#1d1c50', '#5a5eb4', '#aeb2ee'), ('#8284c0', '#dcdcf4', '#ffffff')


def tuft(b, d, N, L, W, cols, seed, sag=.10, rise=.05, th=.020, strands=4):
    """One lock from b along d; it lifts, then falls."""
    t = np.linspace(0, 1, 9)[:, None]
    c = V(0, -.03, 2.03)
    b, L = c + (V(*b) - c) * .72, L + .045                  # the root lies inside the skull
    P = b + unit(d) * L * t + V(0, 0, rise) * np.sin(np.pi * t * .8) - V(0, 0, sag) * t ** 2
    return hair(P, unit(N), W, th, cols, strands, seed, .28, .42, .60, -.16)


for l_, (n, spread, z, y, L, W, lift) in enumerate(((7, .100, 2.005, .055, .30, .092, 0), (6, .092, 2.060, .070, .29, .084, .012), (5, .072, 2.110, .060, .28, .076, .016), (3, .036, 2.150, .040, .25, .068, .016))):
    for i, u in enumerate(np.linspace(-1, 1, n)):
        b = (u * spread, y - .055 * u * u, z - .030 * u * u + lift)
        put('head', tuft(b, (u * .55, 1, .10 + .10 * l_), (u * .5, .25, 1), L * (1 - .12 * ((i + l_) % 2)), W, DARKH, 11 * l_ + i, .13 - .02 * l_, .035 + .008 * l_))
for i, u in enumerate((-.7, .1, .8)):
    t = np.linspace(0, 1, 9)[:, None]
    put('head', loose(V(u * .06, .05, 2.165) + V(u * .16, .27, .05) * t + V(0, 0, .05) * np.sin(np.pi * t) - V(0, 0, .09) * t ** 2, .0055, DARKH, .8))
for i, (z, L, W, c) in enumerate(((2.030, .22, .078, DARKH), (1.985, .22, .078, DARKH), (1.940, .19, .072, PALEH), (1.905, .15, .062, PALEH))):
    put('head', tuft((.098 - .010 * i, -.045 + .012 * i, z), (.62, .72, .16 - .20 * i), (.75, -.62, .15), L, W, c, 70 + i, .03, .018), mirror=True)
# brow guard with the crescent
BG = Skin(None, [(0, -.03, 2.02), (0, -.03, 2.10), (0, -.028, 2.16)], [(.144, .156), (.136, .148), (.106, .118)], up=(0, -1, 0))
put('head', plate_c(shell(BG, [(-62, .30), (62, .30), (66, .62), (30, .78), (0, .92), (-30, .78), (-66, .62)], .014, base=-.012, r=.03, step=.016, edge=.006)))
put('head', silver(line_on(BG, [(-60, .33), (0, .33), (60, .33)], .014, .007, lift=.012, step=.014)))
band = Surf(lambda u, v: np.stack([.141 * np.sin(np.radians(u)), -.03 - .153 * np.cos(np.radians(u)), 2.085 + v + 0 * u], -1), .0026, 1, lambda P, u, v: P - V(0, -.03, 2.085))
put('head', red(line_on(band, [(u, .0) for u in np.linspace(62, 298, 9)], .036, .011, base=-.012, step=.02)))


def crescent_o(R, r, off, a=118, n=14, c=(0, 0)):
    """Outline of a moon crescent that opens upwards: outer circle R, inner circle r shifted up by off."""
    t = np.radians(np.linspace(-90 - a, -90 + a, n))
    o = [(R * math.cos(q), R * math.sin(q)) for q in t]
    p0, p1 = o[-1], o[0]
    a0, a1 = math.atan2(p0[1] - off, p0[0]), math.atan2(p1[1] - off, p1[0])
    a1 = a1 - 2 * math.pi if a1 > a0 else a1
    rr = np.linspace(math.hypot(p0[0], p0[1] - off), r, 2)[0]
    i = [(rr * math.cos(q), off + rr * math.sin(q)) for q in np.linspace(a0, a1, n)[1:-1]]
    return np.array(o + i) + c


def moon(R, w, th, a=115, n=30, sides=12):
    """A solid crescent in the XZ plane that opens upwards, thick in the middle and pointed at both ends."""
    rings = []
    for t in np.linspace(-1, 1, n):
        q = math.radians(-90 + a * t)
        k = max(math.cos(t * math.pi / 2), 0) ** .75
        ww, tt = max(w * k, .0012), max(th * k ** .8, .0012)
        d, c = V(math.cos(q), 0, math.sin(q)), np.linspace(0, 2 * np.pi, sides, endpoint=False)
        rings.append(d * (R - ww / 2) + np.outer(np.cos(c) * ww / 2, d) + np.outer(np.sign(np.sin(c)) * np.abs(np.sin(c)) ** 1.3 * tt / 2, V(0, 1, 0)))
    return close(rings)


crest = silver(moon(.150, .056, .030, 112).rot(-14, 0, 0).move(0, -.176, 2.262))
put('head', crest, silver(ball((.026, .018, .026), 18, 10).move(0, -.183, 2.110)))

# ================================================================ scarf
nk = V(0, .018, 1.865)
a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
for r, z, w in ((.128, -.028, .050), (.112, .038, .044)):
    put('chest', red(rope([nk + (r * 1.08 * math.cos(q), r * math.sin(q) + .01, z - .022 * math.cos(q - math.pi / 2) * -1) for q in a], w, 14, .028, True)))
put('chest', red(ball((.060, .045, .055), 22, 12).move(0, .155, 1.895)))


def scarf(P, names, w0, w1, curl):
    """A broad band that runs out into one long curl of smoke, with a smaller curl beside it."""
    n = len(P) - 1
    ws = [w0 * .6] + [w0 + (w1 - w0) * smoothstep(i / n, 0, .7) * (1 if i < n - 2 else (.80 if i == n - 2 else .42)) for i in range(1, n)] + [.006]
    P = [V(*q) for q in P]
    P[-1] = P[-1] + V(curl, -.02, .05)
    S = Skin(np.arange(n + 1.), P, [(w, .018 if i < n else .006) for i, w in enumerate(ws)], up=(0, 0, 1), side=(1, 0, 0), pw=2.5)
    e, s_ = P[n - 3], -np.sign(curl)
    q = [e + V(s_ * w1 * .35, -.05, .002), e + V(s_ * w1 * .85, .16, .02), e + V(s_ * w1 * 1.35, .36, .07), e + V(s_ * w1 * 1.35, .55, .17)]
    g = merge([S.body(16, n * 5), Skin(None, q, [(w1 * .16, .004), (w1 * .40, .017), (w1 * .22, .015), (.004, .004)], up=(0, 0, 1)).body(16, 16)])
    y = g.v[:, 1]
    t = (y - y.min()) / np.ptp(y)
    g.use('skin').surface('smooth', 1, .2)
    lo, hi = mix(RED0, '#b3a9ee', smoothstep(t, .30, .90)), mix(RED1, '#f6f3ff', smoothstep(t, .30, .90))
    k = smoothstep(g.normals()[:, 2], -.7, .8)[:, None]
    g.col[:, :3] = lo * (1 - k) + hi * k
    put(None, g, bones=names, power=7)


scarf(SA, sca, .085, .155, .16)
scarf(SB, scb, .075, .125, -.14)

# ================================================================ the back: harness and moon; the front: crossed collar
BK = Cast(suit, (0, .02, 1.6), (-1, 0, 0), (0, 0, 1))
FR = Cast(suit, (0, .02, 1.6), (1, 0, 0), (0, 0, 1))
pc = (0, .035)
ell = lambda x, z, a, b, n=12: [(x + a * math.cos(q), z + b * math.sin(q)) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]
for q in (1, -1):
    put(None, silver(line_on(BK, [(q * .165, .185), (q * .080, .10), (0, .035), (-q * .075, -.060), (-q * .125, -.175)], .034, .012, step=.02)), bones=['chest', 'waist'], power=6)
put('chest', plate_c(shell(BK, ell(0, .035, .125, .125), t=.030, base=-.02, flow=True, step=.022, inner=5, edge=.010, crown=.012)))
put('chest', silver(line_on(BK, ell(0, .035, .112, .112), .020, .010, lift=.030, closed=True, step=.02)))
MB = Surf(lambda u, v: BK.at(u, v, .030 + .012 * np.clip(1 - (u ** 2 + (v - .035) ** 2) / .0156, 0, 1)), out=BK.out, eps=.014)
t_ = np.radians(np.linspace(-90 - 118, -90 + 118, 11))
put('chest', silver(line_on(MB, [(.060 * math.cos(q - .5), .035 + .060 * math.sin(q - .5)) for q in t_], .044, .012, base=-.006, step=.012, prof=((0, .08), (.25, .75), (.5, 1), (.75, .75), (1, .08)))))
for q in (1, -1):
    b = ['chest', 'waist']
    put(None, wrap_c(line_on(FR, [(q * .115, .235), (q * .070, .120), (q * .0, .0), (-q * .070, -.120), (-q * .108, -.215)], .042 if q > 0 else .040, .013 if q > 0 else .008, base=-.006, step=.02)), bones=b, power=6)
    put(None, silver(line_on(FR, [(q * .150, .205), (q * .105, .105), (q * .036, -.012)] if q < 0 else [(q * .150, .205), (q * .105, .105), (q * .036, -.012), (-q * .036, -.135), (-q * .075, -.225)], .014, .009, base=-.006, step=.02)), bones=b, power=6)
# chest guards: one smooth plate on each side
for q in (1,):
    g, tr = shell(FR, [(.052, .130), (.105, .185), (.168, .150), (.185, .060), (.150, -.030), (.085, -.045), (.052, .030)], t=.020, base=-.014, flow=True, step=.022, inner=5, crown=.012, edge=.008, trim=.012, trim_w=.015)
    put('chest', plate_c(g), silver(tr), mirror=True)

# sash with a knot at the hip, and its two ends
SW = Skin([0, 1], [(0, .034, 1.16), (0, .026, 1.31)], [(.180, .140), (.160, .128)], up=(0, -1, 0), pw=2.2)
for i, v in enumerate((.16, .50, .84)):
    put('hips' if v < .5 else None, red(line_on(SW, [(u, v + .03 * math.sin(math.radians(u))) for u in range(0, 360, 30)], .062, .020 + .004 * (i == 1), base=-.014, step=.03, ring=True)), **({} if v < .5 else dict(bones=['hips', 'waist'], power=5)))
put('hips', silver(ball((.050, .026, .050), 24, 12).move(0, -.142, 1.235)), plate_c(ball((.033, .022, .033), 20, 10).move(0, -.158, 1.235)))


def panel(P, w0, w1, up, tip=.10, mat=cloth, trim=True):
    """A hanging cloth with a pointed end: Skin with a flat section, and a light border."""
    S = Skin(None, P, [(w0, .018), ((w0 + w1) / 2, .018), (w1, .017), (w1 * .72, .015), (.02, .010)], up=up, side=(1, 0, 0), pw=2.6)
    out = [mat(S.body(24, 24))]
    if trim:
        for sg in (1, -1):
            pass
        out.append(silver(line_on(S, [(58, .08), (58, .45), (56, .74), (0, .95), (-56, .74), (-58, .45), (-58, .08)], .016, .008, step=.022, ends=(.4, .4))))
    return S, out


SF, g = panel([(0, -.150, 1.15), (0, -.175, 1.03), (0, -.185, .91), (0, -.180, .82), (0, -.170, .75)], .085, .100, (0, -1, 0))
put('flapF', g, silver(line_on(SF, [(30 * math.cos(q) * 1.5, .47 + .13 * math.sin(q)) for q in np.radians(np.linspace(-220, 40, 9))], .030, .008, step=.012, prof=((0, .1), (.5, 1), (1, .1)))))
SBk, g = panel([(0, .195, 1.13), (0, .235, 1.02), (0, .262, .90), (0, .275, .80), (0, .280, .72)], .100, .120, (0, 1, 0))
put('flapB', g)
TS = Skin(None, [(.185, .03, 1.20), (.232, .025, 1.10), (.262, .02, .99), (.275, .015, .89)], [(.115, .030), (.135, .034), (.140, .034), (.120, .028)], up=(1, 0, .25), side=(0, -1, 0), pw=2.5)
g, tr = shell(TS, [(-72, .06), (72, .06), (80, .55), (62, .92), (0, 1.0), (-62, .92), (-80, .55)], t=.012, base=-.02, r=.04, step=.024, inner=4, trim=.012, trim_w=.016)
put('tas.L', plate_c(TS.body(18, 8)), plate_c(g), silver(tr), mirror=True)

# ================================================================ shoulder plates, arm wraps and guards
PD = Skin([-.1, 0, 1, 1.15], [(.097, .02, 1.776), (.13, .02, 1.775), (.46, .02, 1.765), (.51, .02, 1.763)], [(.129, .129), (.128, .128), (.110, .112), (.106, .108)], up=(0, 0, 1), side=(0, -1, 0), pw=2.2)
for i, (v0, v1, h) in enumerate(((.62, 1.02, .008), (.33, .76, .024), (.0, .47, .040))):
    g, tr = shell(PD, [(-84, v0 + .02), (-40, v0), (40, v0), (84, v0 + .02), (92, v1 - .10), (44, v1), (0, v1 + .05), (-44, v1), (-92, v1 - .10)], t=h + .012, base=h - .012, r=.035, step=.040, inner=3, edge=.008,
                  centre=(0, (v0 + v1) / 2), trim=.013, trim_w=.018)
    put('pad.L', plate_c(g), silver(tr), mirror=True)
PM = Surf(lambda u, v: PD.at(u, v, .052), PD.ku, PD.kv, PD.out)
put('pad.L', silver(line_on(PM, [(24 * math.cos(q), .26 + .115 * math.sin(q)) for q in np.radians(np.linspace(-205, 25, 9))], .030, .008, base=-.006, step=.012, prof=((0, .1), (.5, 1), (1, .1)))), mirror=True)
FA = Skin([0, .35, .8, 1], [(.62, .02, 1.755), (.72, .02, 1.755), (.90, .02, 1.76), (.97, .02, 1.76)], [(.064, .066), (.077, .076), (.055, .055), (.052, .052)], up=(0, 0, 1), side=(0, -1, 0))
put('arm2.L', cloth(FA.body(26, 16, .06, .98, dome=(.4, .4))), mirror=True)
for i in range(4):
    put('arm2.L', wrap_c(line_on(FA, [(u, .16 + .215 * i + .05 * math.sin(math.radians(u))) for u in range(0, 360, 36)], .026, .008, base=-.008, step=.034, sides=3, ring=True)), mirror=True)
g, tr = shell(FA, [(-50, .10), (0, .02), (50, .10), (62, .52), (44, .88), (0, .98), (-44, .88), (-62, .52)], t=.022, base=-.004, r=.03, step=.020, inner=4, trim=.012, trim_w=.015)
put('arm2.L', plate_c(g), silver(tr), mirror=True)
put('arm1.L', red(line_on(ARM, [(u, .50 + .008 * math.sin(math.radians(u))) for u in range(0, 360, 36)], .034, .012, base=-.008, step=.02, ring=True)), mirror=True)

# ================================================================ shins: wraps, knee and shin guards
for i in range(4):
    v = .24 + .105 * i
    put('leg2.L', wrap_c(line_on(SHIN, [(u, v + .012 * math.sin(math.radians(u))) for u in range(0, 360, 36)], .030, .009, base=-.008, step=.034, sides=3, ring=True)), mirror=True)
put('leg2.L', red(line_on(SHIN, [(u, .135) for u in range(0, 360, 36)], .036, .014, base=-.02, step=.024, ring=True)), mirror=True)
g, tr = shell(SHIN, [(-58, .20), (0, .15), (58, .20), (62, .40), (0, .58), (-62, .40)], t=.026, base=-.004, r=.025, step=.020, inner=4, trim=.012, trim_w=.015)
put('leg2.L', plate_c(g), silver(tr), mirror=True)
g, tr = shell(PAN, [(-46, .60), (0, .52), (46, .60), (50, .76), (0, .86), (-50, .76)], t=.022, base=-.014, r=.04, step=.022, inner=5, crown=.014, trim=.012, trim_w=.016)
put('leg1.L', plate_c(g), silver(tr), mirror=True)

# ================================================================ tail: one smooth brush of fur, dark at the end
TL = Skin(np.arange(6.), TAIL, [(.045, .045), (.078, .080), (.112, .115), (.118, .122), (.080, .084), (.010, .010)], up=(0, 0, 1))
g = fur(TL.body(24, 40))[0]
tq = np.clip((g.v[:, 1] - .16) / 1.04, 0, 1)
put(None, g, bones=['hips'] + tail, power=6)
ua = np.linspace(0, 360, 44, endpoint=False)
rings = [TL.at(ua, (lo := 3.55 + .22 * np.sin(np.radians(4 * ua))) + (5 - lo) * t, -.006 if t == 0 else .008 * min(1, t * 8) * (1 - t ** 3)) for t in np.linspace(0, 1, 20)]
put(None, pale(close(rings)), bones=tail, power=6)

# ================================================================ sickles: a crescent moon on a wrapped grip, along -Y from the fist
def kama():
    y0, out = GR[1], []
    G = lambda y: (GR[0], y0 + y, GR[2])
    out += black(rope([G(.165), G(0), G(-.36)], .0200, 14, .03))
    for i in range(5):
        out += red(ring(.0225, .0085, 14, 6, sharp=180).aim(G(-.085 - .045 * i), (0, 1, .25), (0, 0, 1)))
    for y, r in ((.170, .030), (-.335, .031)):
        out += silver(lathe([(0, -.030), (r * .8, -.026), (r, -.008), (r, .008), (r * .8, .026), (0, .030)], 16, 2, 180).aim(G(y), (0, 1, 0), (0, 0, 1)))
    out += silver(ring(.030, .011, 20, 10, sharp=180).rot(0, 90, 0).move(*G(.222)))
    # the blade lies in the plane of grip and knuckles; its points look back past the hand
    B = moon(.330, .135, .044, 128, 26, 10)
    B.v = np.stack([B.v[:, 0] + .125, -(-B.v[:, 2]) , B.v[:, 1]], 1)       # opens towards +Y, leans out to the knuckles
    B.v = B.v + V(GR[0], y0 - .045, GR[2])
    out += steel(B)
    E = moon(.336, .026, .030, 118, 26, 5)
    E.v = np.stack([E.v[:, 0] + .125, E.v[:, 2], E.v[:, 1]], 1) + V(GR[0], y0 - .045, GR[2])
    out.append(E.paint('#c8efff').use('glow:#9fdcff'))
    return out


put('kama.L', kama(), mirror=True)
PIN = V(GR[0], GR[1] + .245, GR[2])                    # where the chain is held

for i, n in enumerate(links):
    h = m.bones[n][0]
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    d = V(0, 1, 0) if i % 2 else V(0, 0, 1)
    P = [h + V(.066 * math.cos(q) + .010 * np.sign(math.cos(q)), 0, 0) + d * .034 * math.sin(q) for q in a]
    put(n, silver(rope(P, .0130, 6, .040, True)))

HS, HP = 1.24, V(0, -.03, 1.935)
for g in m.parts:
    if set(g.w[1]) <= {'head', 'jaw', 'ear.L', 'ear.R'}:
        g.v = HP + (g.v - HP) * HS
for b in ('head', 'jaw', 'ear.L', 'ear.R'):
    h, t, p = m.bones[b]
    m.bones[b] = (HP + (h - HP) * HS, HP + (t - HP) * HS, p)

# ================================================================ poses
STANCE = dict(at=(0, 0, 0), turn=(0, 0, 0), size=(1, 1, 1), hips=(0, .05, -.25, 16, 0, -18), waist=(7, 0, 5), chest=(9, 0, 9), head=(0, 0, 6), jaw=(0,), ear=(-6, 0),
              hl=(.56, -.56, 1.12), pl=(.7, .3, -.6), sl=(-.35, -.80, .30), hr=(-.80, .12, 1.60), pr=(-.4, .8, -.3), sr=(.45, -.70, .50),
              fl=(.14, -.42, 0, 0, 14), fr=(-.18, .40, 0, 0, -32), kl=(.25, -1, 0), kr=(-.45, -1, 0), flap=(0, 0), curl=(0, 0, 0), sc=(0, 0, 0))


def solve(c):
    B = Body()
    B.turn('root')
    B.turn('body', c['turn'], c['at'])
    B.s['body'] = tuple(float(x) for x in (c['size'][0], c['size'][2], c['size'][1]))
    R0 = B.R['body']
    wd = lambda d: np.array(R0 @ Vector([float(x) for x in d]))
    B.turn('hips', c['hips'][3:], c['hips'][:3])
    B.turn('waist', c['waist'])
    B.turn('chest', c['chest'])
    H = R0 @ quat(c['head'])
    B.face('neck', B.R['chest'].slerp(H, .5))
    B.face('head', H)
    B.turn('jaw', (float(c['jaw'][0]), 0, 0))
    for s, q in SIDES:
        k = 'l' if s > 0 else 'r'
        B.turn('ear' + q, (float(c['ear'][0]), 0, s * float(c['ear'][1])))
        T = B.at('body', c['h' + k])
        P = B.at('chest', m.bones['arm1' + q][0])
        d = B.R['chest'].inverted() @ Vector(T - P)      # the shoulder follows the hand a little
        B.turn('clav' + q, (0, -s * float(np.clip(d.z * 24, -6, 20)), -s * float(np.clip(-d.y * 24, -14, 18))))
        B.reach('arm1' + q, 'arm2' + q, 'hand' + q, T, wd(c['p' + k]), (0, 0, 1), s)
        f = np.array(B.R['arm2' + q] @ Vector((s, 0, 0)))
        h = wd(c['s' + k])
        kn = unit(f - unit(h) * (f @ unit(h)) * .55)
        B.face('hand' + q, mq(basis(h, kn) @ basis(V(0, -1, 0), V(s, 0, 0)).T))
        B.turn('kama' + q)
        B.face('pad' + q, B.R['clav' + q].slerp(B.R['arm1' + q], .5))
        x, y, z, pitch, yaw = c['f' + k]
        F = R0 @ quat((pitch, 0, yaw))
        toe = V(.165 * s, -.05, .05)
        base = B.at('body', toe + V(x, y, z))
        B.reach('leg1' + q, 'leg2' + q, 'foot' + q, base + np.array(F @ Vector(m.bones['foot' + q][0] - toe)), wd(c['k' + k]), (1, 0, 0), -1)
        B.face('foot' + q, F)
        t = np.array(B.q['leg1' + q] @ Vector(m.bones['leg2' + q][0] - m.bones['leg1' + q][0]))
        fw, ou = math.degrees(math.atan2(-t[1], -t[2])) - 18, math.degrees(math.atan2(s * t[0], -t[2])) - 6
        B.turn('tas' + q, (-fw * .45, -s * max(ou, 0) * .8, 0))
        c['_fw' + k] = fw
    B.turn('flapF', (-max(c['_fwl'], c['_fwr'], 0) * .75 - float(c['flap'][0]), 0, 0))
    B.turn('flapB', (max(-min(c['_fwl'], c['_fwr']), 0) * .55 + float(c['flap'][1]), 0, 0))
    for n in links:
        B.turn(n)
    return B


class Links:
    """The chain: points between the two grips, pulled by weight, held apart by the links."""

    def __init__(s, n, L):
        s.n, s.L, s.x, s.p = n, L, None, None

    def ends(s, B):
        return B.at('kama.R', PIN * (-1, 1, 1)), B.at('kama.L', PIN)

    def step(s, a, b, dt, hits=()):
        v = (s.x - s.p) * .965
        s.p = s.x.copy()
        s.x = s.x + v + V(0, 0, -9.8) * dt * dt
        L = max(s.L, np.linalg.norm(b - a) / s.n * 1.001)     # links never tear: they open a little instead
        for _ in range(26):
            s.x[0], s.x[-1] = a, b
            for A, Bb, r in hits:
                ab = Bb - A
                q = np.clip(((s.x - A) @ ab) / (ab @ ab), 0, 1)
                d = s.x - (A + q[:, None] * ab)
                l = np.linalg.norm(d, axis=1) + 1e-9
                s.x += d * (np.maximum(r - l, 0) / l)[:, None]
            s.x[:, 2] = np.maximum(s.x[:, 2], .03)
            for k in (0, 1):
                d = s.x[1 + k::2] - s.x[k:-1:2][:len(s.x[1 + k::2])]
                l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
                f = d * (l - L) / l * .5
                s.x[k:-1:2][:len(f)] += f
                s.x[1 + k::2] -= f
        s.x[0], s.x[-1] = a, b

    def run(s, body, loop, jumps=(), fresh=False):
        n, hit = len(body) - 1, lambda B: [(B.at('leg1' + q), B.at('leg2' + q), .17) for q in ('.L', '.R')] + [(B.at('hips'), B.at('chest'), .19), (B.at('leg2.L'), B.at('foot.L'), .09), (B.at('leg2.R'), B.at('foot.R'), .09)]
        if s.x is None or fresh:
            a, b = s.ends(body[0])
            t = np.linspace(0, 1, s.n + 1)[:, None]
            s.x = a + (b - a) * t - V(0, .5, .9) * np.sin(np.pi * t)
            s.p = s.x.copy()
            for _ in range(500):
                s.step(a, b, 1 / 120, hit(body[0]))
        else:
            s.x, s.p = s.home[0].copy(), s.home[1].copy()
        for r in range(3 if loop else 1):
            out = [s.x.copy()]
            for f in range(n):
                (a0, b0), (a1, b1) = s.ends(body[f]), s.ends(body[f + 1])
                if any(i <= f < j for i, j in jumps):
                    go = (a1 + b1 - a0 - b0) / 2
                    s.x, s.p = s.x + go, s.p + go
                for j in range(1, 5):
                    s.step(a0 + (a1 - a0) * j / 4, b0 + (b1 - b0) * j / 4, 1 / 120, hit(body[f + 1]))
                out.append(s.x.copy())
        if loop:
            s.home = (out[0].copy(), out[0] - (s.x - s.p))
        for f in range(n + 1):
            w = f / n if loop else float(smoothstep(f, n - 14, n))
            out[f] = out[f] + (out[0] - out[n]) * w if loop and f < n else out[0] if loop else out[f] * (1 - w) + s.home[0] * w
        for B, x in zip(body, out):
            for i, nm in enumerate(links):
                d = unit(x[i + 1] - x[i])
                q = Vector((1, 0, 0)).rotation_difference(Vector(d))
                k = min(1, max(min(B.s['body']), 0))
                B.place(nm, q, B.at('body') * (1 - k) + (x[i] + x[i + 1]) / 2 * k)
                B.s[nm] = B.s['body'] if min(B.s['body']) > .6 else (max(min(B.s['body']), .0012),) * 3
        return body


chain_ = Links(NL, LK)
chains = dict(tail=Chain(tail, 'hips', (1, .30, .20, .14, .10, .08), 0, .87, 4, .30, 28),
              sca=Chain(sca, 'chest', (1, .16, .10, .075, .06, .05, .045, .04, .035, .03, .03), 0, .90, 26, .15, 30, hit=('back',)),
              scb=Chain(scb, 'chest', (1, .16, .10, .075, .06, .05, .045), 0, .90, 22, .15, 30, 1.4, hit=('back',)))
caps = lambda B: dict(back=(B.at('hips'), B.at('chest', (0, .02, 1.72)), .20))
IDLE = 84


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, up = math.sin(w), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.008 * s, 0, -.030 * up, 1.0 * up, 0, 1.2 * s)
    c['chest'] = c['chest'] + (-2.6 * up, 0, 1.0 * s)
    c['head'] = c['head'] + (1.5 * math.sin(w - .7), 0, 5 * math.sin(w - .3))
    c['hl'] = c['hl'] + (.012 * s, .010 * s, -.030 * up)
    c['hr'] = c['hr'] + (0, .02 * s, .030 * math.sin(w - .8))
    c['sr'] = c['sr'] + (.06 * math.sin(w - 1), 0, .06 * s)
    c['sl'] = c['sl'] + (.05 * s, 0, .06 * math.sin(w - .9))
    tw = max(0, 1 - abs(f - 56) / 3)
    c['ear'] = c['ear'] + (-14 * tw, 8 * tw)
    c['flap'] = np.array((3 * math.sin(w - .5), 4 * math.sin(w - 1)))
    return {**c, 'tail': np.array((3 * math.sin(w), 0, 5 * math.sin(w - .6)))}


idle = chain_.run(bake(solve, controls(STANCE, {}, IDLE, breathe), IDLE, chains, True, caps), True)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in ST.q})


# ================================================================ moonlight, smoke and moons for the clips
def mist(seed, r, span, z, h, lean, al):
    """One thin sheet of mist wrapped round a standing axis: clear at every edge, combed into strands that tear apart at the ends."""
    nu, nv = 26, 11
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    a = seed * 2.4 + span * (u - .5)
    w = h * np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)) ** .7                 # a crescent: wide in the middle, pointed at both ends
    y = (v - .5) * w
    R = r + lean * y + .10 * np.sin(5 * u + seed)
    P = np.stack([R * np.cos(a), R * np.sin(a), z + y + .16 * np.sin(4.2 * u + 1.7 * seed)], -1).reshape(-1, 3)
    comb = .5 + .5 * np.sin(v * 17 + 3 * np.sin(3.1 * u + seed) + seed)
    end = np.abs(2 * u - 1) ** 1.6
    A = np.sin(np.pi * v) ** 1.1 * np.sin(np.pi * u) ** .55 * (1 - end * (1 - comb)) * (.72 + .28 * comb) * al
    t = np.clip(.35 + .5 * v + .25 * comb, 0, 1).ravel()
    g = Geo(P, [(i * nv + j, i * nv + nv + j, i * nv + nv + 1 + j, i * nv + 1 + j) for i in range(nu - 1) for j in range(nv - 1)], sharp=180)
    g.col[:, :3], g.col[:, 3], g.mat = mix('#8f86e6', '#fbf9ff', t), np.clip(A, 0, 1).ravel(), 'fx'
    return g


PUFF = {}                                               # each burst: five sheets at different heights that turn against each other
for s in 'ab':
    PUFF[s] = []
    for i in range(5):
        z = (.42, .95, 1.42, 1.90, 1.15)[i]
        n = fxb(f'fx_puff{s}{i}', (0, 0, z))
        m.add(mist(i + (0 if s == 'a' else 2.7), (.74, .60, .66, .50, .86)[i], (3.9, 3.4, 3.7, 3.2, 2.8)[i], z, (.80, .86, .78, .66, .50)[i], (.55, .20, -.10, -.45, .15)[i], (.92, .88, .85, .80, .70)[i]), n)
        PUFF[s].append((n, z, 1 if i % 2 else -1))
GLEAM = []                                              # after the blow no smoke at all: two thin blades of moonlight sweep over him and he is gone
for i in range(2):
    n = fxb(f'fx_gleam{i}', (0, 0, 1.0))
    q = np.linspace(-2.1, 2.1, 40) + math.pi * i - math.pi / 2
    k = np.sin(np.linspace(0, np.pi, 40)) ** .8
    d = np.stack([np.cos(q), np.sin(q), 0 * q], 1)
    R_ = .80 - .10 * i
    m.add(ribbon(V(0, 0, 1.0) + d * R_ + V(0, 0, 1) * (-.13 * k)[:, None], V(0, 0, 1) * (.26 * k)[:, None] + d * .04, [DEEP, HALO, MOON, HALO, DEEP], [0, .6, 1, .6, 0], (0, .3, .5, .7, 1)), n)
    GLEAM.append(n)

TG = V(0, -3.45, 1.10)                                  # where the two crescents cross
E1, E3 = V(1, 0, 0), unit((0, -.30, .95))
E2 = np.cross(E3, E1)


def crescent(R, w, a, col, al, n=36, bow=.10):
    """A flat crescent about the origin whose belly points to E2; thin at both ends, brightest near the outer edge."""
    q = np.radians(np.linspace(90 - a, 90 + a, n))
    k = np.maximum(np.sin(np.linspace(0, np.pi, n)), 0) ** .8
    d = np.cos(q)[:, None] * E1 + np.sin(q)[:, None] * E2
    P = d * (R - w * k)[:, None] + E3 * (bow * k)[:, None]
    fade = np.clip(np.linspace(0, 1, n) * 4 + .2, 0, 1)
    return ribbon(P, d * R - P, col, [x * fade for x in al], (0, .30, .62, .86, 1))


slash = []
for i, ang in enumerate((-46, 46)):
    n, R = f'fx_cut{i}', 1.55
    Q = Quaternion(Vector(E3), math.radians(ang))
    d = np.array(Q @ Vector(E2))                       # E2 looks away from the rival's side; the belly passes through TG
    c = TG - d * (R - .22)
    fxb(n, c)
    for g in (crescent(R, .62, 84, [DEEP, DEEP, HALO, MOON, MOON], [0, .55, .85, 1, .95]), crescent(R + .16, .07, 66, [HALO, HALO, MOON, HALO, HALO], [0, .8, .9, .8, 0]),
              crescent(R - .66, .06, 58, [HALO, HALO, MOON, HALO, HALO], [0, .8, .9, .8, 0])):
        g.v = np.array([Q @ Vector(x) for x in g.v]) + c
        m.add(g, n)
    slash.append((n, lambda t: tuple(math.degrees(x) for x in Quaternion(Vector(E3), math.radians(t)).to_euler('XYZ'))))
fxb('fx_star', TG + (0, 0, .12))
v, al, col = [V(0, 0, 0)], [1], [MOON]
for i in range(16):
    a, q = math.radians(22.5 * i), (1.15, .20, .55, .20)[i % 4]
    v.append(E1 * q * math.cos(a) + E2 * q * math.sin(a)), al.append(.95 if i % 2 else .35), col.append(MOON if i % 2 else HALO)
m.add(fxgeo(np.array(v) + TG + (0, 0, .12), [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], col, al), 'fx_star')
fxb('fx_ring', TG - (0, 0, .15))
a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
d = np.cos(a)[:, None] * E1 + np.sin(a)[:, None] * E2
m.add(ribbon(TG - (0, 0, .15) + d * .86, d * .14, [DEEP, HALO, MOON], [0, .6, .95], closed=True), 'fx_ring')
bits = []
for i in range(6):
    a = math.radians(60 * i + 20)
    n = fxb(f'fx_bit{i}', TG)
    B = moon(.17, .085, .035, 112, 16, 8).rot(-75, 0, 60 * i).move(*TG)
    put(n, B.paint('#d8f2ff').use('glow:#9fdcff'))
    bits.append((n, V(math.cos(a), math.sin(a) * .8, .45 + .2 * (i % 2))))

# the full moon that rises behind him, and its eight phases
MC, MN = V(0, 1.42, .72), unit((0, -.30, .95))
mx, my = V(1, 0, 0), np.cross(MN, (1, 0, 0))
MS = Surf(lambda u, v: MC + np.multiply.outer(np.asarray(u, float), mx) + np.multiply.outer(np.asarray(v, float), my), out=lambda P, u, v: np.broadcast_to(MN, P.shape))
fxb('fx_moon', MC)
circ = lambda x, y, r, n=20: [(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]
g = shell(MS, circ(0, 0, 1.24, 24), t=.05, base=-.05, crown=.08, flow=True, step=.13, inner=6, edge=.05)
g.paint('#cbc6a6').use('glow:#fff2c4')
g.tint('#aeb4c4', lambda v, n: smoothstep(np.linalg.norm(v - MC, axis=1), .85, 1.26))
MT = Surf(lambda u, v: MS.at(u, v, .052 + .078 * np.clip(1 - (np.asarray(u) ** 2 + np.asarray(v) ** 2) / 1.42, 0, 1)), out=MS.out)
sea = [shell(MT, o, t=.010, base=-.02, flow=True, step=.05, inner=4, edge=.008) for o in (
    [(-.78, .30), (-.62, .66), (-.30, .74), (-.12, .52), (-.30, .34), (-.34, .10), (-.62, .02)], [(.12, .60), (.40, .70), (.62, .46), (.52, .18), (.30, .06), (.10, .26)],
    [(-.30, -.28), (.02, -.18), (.34, -.34), (.26, -.62), (-.08, -.70), (-.34, -.54)], circ(.74, -.30, .13, 10), circ(-.74, -.42, .10, 10))]
put('fx_moon', g, [q.paint('#aab0c0').use('glow:#fff2c4') for q in sea])
for q in [g, *sea]:                                     # the same moon on its other side: standing, it is seen from both
    b = q.copy()
    b.v = b.v - np.outer(2 * (b.v - MC) @ MN, MN)
    b.f = [x[::-1] for x in b.f]
    put('fx_moon', b)

fxb('fx_halo', MC)
a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
d = np.cos(a)[:, None] * mx + np.sin(a)[:, None] * my
for R, w, x in ((1.30, .14, .8), (1.56, .05, .7)):
    m.add(ribbon(MC + d * R, d * w, ['#fff3c0', HALO, DEEP], [x, x * .7, 0], closed=True), 'fx_halo')

phases = []
for i in range(8):
    n = fxb(f'fx_ph{i}', (0, 0, 1.0), up=(0, 0, .1))
    c = V(0, 0, 1.0)
    N = unit((0, -.55, .85))
    py = np.cross(N, (1, 0, 0))
    S = Surf(lambda u, v, c=c, N=N, py=py: c + np.multiply.outer(np.asarray(u, float), V(1, 0, 0)) + np.multiply.outer(np.asarray(v, float), py), out=lambda P, u, v, N=N: np.broadcast_to(N, P.shape))
    put(n, plate_c(ball((.185, .185, .045), 18, 8).aim(c, N, (0, -1, 0))), silver(rope([c + V(1, 0, 0) * .185 * math.cos(q) + py * .185 * math.sin(q) for q in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .018, 6, .075, True)))
    k = min(i, 8 - i)                                    # new, crescent, half, gibbous, full and back again
    sg = 1 if i <= 4 else -1
    if k:
        r_ = .128
        q = np.radians(np.linspace(-90, 90, 7))
        inner = -math.cos(math.pi * k / 4) * r_
        o = [(sg * r_ * math.cos(x), r_ * math.sin(x)) for x in q] + [(-sg * inner * math.cos(x), r_ * math.sin(x)) for x in q[::-1][1:-1]]
        if k == 1:
            g = line_on(S, [(sg * .108 * math.cos(x), .115 * math.sin(x)) for x in np.radians(np.linspace(-88, 88, 9))], .052, .012, lift=.040, step=.02, prof=((0, .08), (.25, .75), (.5, 1), (.75, .75), (1, .08)))
        else:
            g = shell(S, o, t=.058, base=.02, r=.012, step=.030, inner=2, flow=k > 2, edge=.008, centre=(sg * (r_ - inner) * .0 + (sg * .055 if k == 2 else 0), 0))
        put(n, g.paint('#fff4c8').use('glow:#ffeaa0'))
    phases.append(n)
WV = V(0, -1.05, 1.15)
fxb('fx_wave', WV)
wn = unit((0, -.8, .6))
wy = np.cross(wn, (1, 0, 0))
d = np.cos(a)[:, None] * V(1, 0, 0) + np.sin(a)[:, None] * wy
for R, w, x in ((.62, .12, .95), (.90, .05, .8)):
    m.add(ribbon(WV + d * R, d * w, [DEEP, HALO, MOON], [0, x * .7, x], closed=True), 'fx_wave')


def veil(keys, s, f0, at, end=10):
    """A burst of mist on the ground at `at`: it closes round him, turns, thins to strands and is gone `end` frames later."""
    for n, z, w in PUFF[s]:
        i = int(n[-1])
        for df in range(0, end + 1):
            t = df / end
            wide = .55 + .60 * float(smoothstep(t, 0, .45)) + .45 * float(smoothstep(t, .4, 1))
            tall = float(smoothstep(t, 0, .25)) * (1 - .93 * float(smoothstep(t, .50 + .04 * i, .96)))
            keys[f0 + df][n] = dict(scale=HIDDEN if df in (0, end) else (wide, max(tall, .04), wide), rot=(0, 0, w * (150 + 14 * i) * t),
                                    loc=tuple(V(*at) + (0, 0, .30 * t * t * (i - 1.5) / 1.5)))


def gleam(keys, f0, at):
    """Six frames of moonlight that run over him from the feet and from the head and meet."""
    for i, n in enumerate(GLEAM):
        for df, z, k in ((0, 0, HIDDEN), (1, .10, 1.0), (3, .62, 1.0), (5, 1.0, .62), (6, 1.0, HIDDEN)):
            h = .15 + .95 * z if i == 0 else 2.15 - 1.05 * z
            keys[f0 + df][n] = dict(scale=k if k < .01 else (k, 1, k), loc=tuple(V(*at) + (0, 0, h - 1.0)), rot=(0, 0, (1 if i else -1) * 60 * df))


# ================================================================ attack: gone, and already beside the target
L = 74
gone = (.0012, .0012, .0012)
AT, TU = (1.12, -2.92, 0), (0, 0, -66)
low = dict(hips=(0, .10, -.36, 20, 0, -8), waist=(8, 0, 2), chest=(10, 0, 4), head=(-4, 0, 0), ear=(-22, 4), hl=(.20, -.62, 1.10), pl=(.9, .2, -.4), sl=(-.55, -.60, .45),
           hr=(-.16, -.66, 1.24), pr=(-.9, .3, -.3), sr=(.55, -.60, .45))
K = {
    8: {**low, 'size': (1, 1, 1), 'at': (0, 0, 0)}, 11: dict(size=(.62, .62, 1.12), at=(0, 0, .0)), 12: dict(size=gone, at=(0, 0, 0)),
    20: dict(size=gone, at=AT, turn=TU, hips=(0, .06, -.14, 4, 0, -26), waist=(0, 0, -10), chest=(-4, 0, -16), head=(4, 0, 0), ear=(-14, 0), jaw=(16,),
             hr=(-.62, .30, 1.98), pr=(-.8, .5, .0), sr=(-.10, .30, 1), hl=(.78, .10, 1.22), pl=(.6, .7, -.2), sl=(.45, -.70, .30),
             fl=(.10, -.22, 0, 0, 10), fr=(-.16, .42, 0, 0, -34), flap=(4, 10)),
    22: dict(size=(1, 1, 1), at=AT, turn=TU),
    23: dict(hips=(0, .08, -.16, 2, 0, -30), waist=(0, 0, -12), chest=(-6, 0, -20), hr=(-.60, .36, 2.00), sr=(-.10, .35, 1), hl=(.78, .06, 1.20), fl=(.10, -.22, 0, 0, 10)),
    26: dict(hips=(0, -.16, -.30, 18, 0, 18), waist=(8, 0, 10), chest=(12, 0, 22), head=(-6, 0, -4), hr=(.26, -.82, 1.12), pr=(-.8, .1, .5), sr=(.70, -.62, -.10), hl=(.86, .16, 1.40), pl=(.4, .9, -.1), sl=(.30, -.40, .75),
             fl=(.12, -.56, 0, 0, 8), fr=(-.18, .42, 0, 0, -36), jaw=(20,)),
    28: dict(hr=(.22, -.72, 1.06), hl=(.72, .34, 1.72), pl=(.8, .6, .1), sl=(.15, .10, 1), chest=(8, 0, 26)),
    31: dict(hips=(0, -.22, -.36, 22, 0, -20), waist=(8, 0, -10), chest=(14, 0, -20), head=(-8, 0, 4), hl=(-.30, -.84, 1.04), pl=(.8, .1, .5), sl=(-.70, -.62, -.10), hr=(-.52, -.40, 1.00), pr=(-.8, .5, .1), sr=(-.40, -.75, .15), jaw=(24,), flap=(12, 14)),
    38: dict(hips=(0, -.22, -.38, 22, 0, -22), waist=(8, 0, -10), chest=(13, 0, -22), head=(-8, 0, 6), hl=(-.34, -.80, .98), pl=(.8, .1, .5), sl=(-.74, -.58, -.12), hr=(-.62, -.26, .98), sr=(-.45, -.75, .10), jaw=(14,), fl=(.12, -.56, 0, 0, 8), fr=(-.18, .42, 0, 0, -36)),
    45: dict(size=(1, 1, 1), at=AT, turn=TU, hips=(0, .02, -.24, 14, 0, -6), waist=(4, 0, 0), chest=(6, 0, 0), head=(-4, 0, 0), hl=(.20, -.60, 1.16), sl=(-.55, -.60, .45), hr=(-.16, -.64, 1.30), pr=(-.9, .3, -.3), sr=(.55, -.60, .45), jaw=(0,), flap=(0, 0)),
    47: dict(size=(.62, .62, 1.12), at=AT, turn=TU), 48: dict(size=gone, at=AT, turn=TU), 51: dict(size=gone, at=(0, 0, 0), turn=(0, 0, 0), **{k: low[k] for k in low if k != 'size'}),
    53: dict(size=(1, 1, 1), at=(0, 0, 0), turn=(0, 0, 0)), 56: {**low, 'at': (0, 0, 0)},
}
def dark(a, b):
    """Out of sight from a to b. On the frame after that he unfolds from a full-height sliver: he never shows as a small wolf."""
    def fn(f, c):
        if any(x <= f <= y for x, y in zip(a, b)):
            c['size'] = V(*gone)
        elif f - 1 in b:
            c['size'] = V(.34, .34, 1.06)
        return {**c, 'tail': c['curl']}
    return fn


att = chain_.run(bake(solve, controls(STANCE, K, L, dark((12, 48), (20, 51))), L, chains, False, caps, jumps=((11, 21), (47, 52))), False, ((11, 21), (47, 52)))
keys = keys_of(att, range(0, L + 1), ST)
veil(keys, 'a', 6, (0, 0, 0), 12)
veil(keys, 'b', 17, AT, 11)                             # nothing of it is left at the hit (31)
gleam(keys, 43, AT)
gleam(keys, 50, (0, 0, 0))
for (n, turn), f, sg in zip(slash, (24, 29), (1, -1)):
    for df, sc, t in ((0, HIDDEN, 95), (1, .80, 55), (2, 1.0, 14), (3, 1.04, 0), (9, 1.08, -5), (12, 1.10, -8), (15, HIDDEN, -10)):
        keys[f + df][n] = dict(scale=(sc if df < 12 or sc < .01 else sc), rot=turn(sg * t))
    # it thins out along the way it looks, then is gone
for f, k, t in ((29, HIDDEN, 0), (31, 1, 10), (33, 1.2, 16), (37, HIDDEN, 30)):
    keys[f]['fx_star'] = dict(scale=k)
for f, k in ((30, HIDDEN), (32, .7), (36, 1.35), (39, 1.6), (41, HIDDEN)):
    keys[f]['fx_ring'] = dict(scale=k)
for i, (n, d) in enumerate(bits):
    for f, k, sc in ((30, .1, HIDDEN), (32, .55, 1), (37, 1.05, 1), (43, 1.35, HIDDEN)):
        keys[f][n] = dict(loc=tuple(d * k * 1.1), scale=sc, rot=(0, 0, (f - 30) * 16))
park(keys, L, lambda f: (0, 0, .9) if f < 14 or f > 50 else V(*AT) + (0, 0, .9))
m.clip('attack', L, keys, hit=31)

# ================================================================ defend: the moon stands up before him, the crossed blades above it
L = 66
X = dict(hips=(0, .10, -.30, 6, 0, 0), waist=(2, 0, 0), chest=(2, 0, 0), head=(4, 0, 0), ear=(-16, 2), hl=(-.13, -.56, 1.62), pl=(.9, .1, -.5), sl=(-.62, -.30, .72),
         hr=(.13, -.50, 1.60), pr=(-.9, .1, -.5), sr=(.62, -.30, .72), fl=(.16, -.34, 0, 0, 18), fr=(-.18, .34, 0, 0, -30))
K = {5: dict(hips=(0, .08, -.36, 16, 0, -4), hl=(.40, -.55, 1.00), hr=(-.42, -.50, 1.05), sl=(-.35, -.80, .1), sr=(.35, -.80, .1), head=(6, 0, 0)),
     11: X, 28: X, 30: {**X, 'hips': (0, .26, -.40, 0, 0, 0), 'chest': (-3, 0, 0), 'hl': (-.11, -.42, 1.56), 'hr': (.11, -.37, 1.54), 'head': (10, 0, 0), 'ear': (-30, 6)}, 38: X, 50: X}
dfn = chain_.run(bake(solve, controls(STANCE, K, L, lambda f, c: {**c, 'tail': c['curl']}), L, chains, False, caps), False)
keys = keys_of(dfn, range(0, L + 1), ST)
UP_ = 66                                                 # turns the lying moon upright, facing the rival, its top a little back
stand = lambda z: tuple(V(0, -1.30, 1.16 + z) - MC)
for f, k, z in ((3, HIDDEN, -1.0), (6, .30, -.75), (10, .72, -.18), (13, .90, .05), (16, .86, 0), (28, .86, 0), (30, .92, .04), (34, .86, 0), (50, .86, 0), (55, .62, -.40), (60, HIDDEN, -1.0)):
    keys[f]['fx_moon'] = dict(scale=k, loc=stand(z), rot=(UP_, 0, 0))
for f, k in ((11, HIDDEN), (15, .92), (18, .86), (28, .86), (30, 1.0), (35, .86), (48, .86), (53, HIDDEN)):
    keys[f]['fx_halo'] = dict(scale=k, loc=stand(0), rot=(UP_, 0, 0))
for i, n in enumerate(phases):
    for f in range(6, 60, 2):
        s = float(smoothstep(f, 7 + .5 * i, 13 + .5 * i)) * (1 - float(smoothstep(f, 48 + .4 * i, 56 + .4 * i)))
        a = math.radians(-90 + 45 * (i - 4)) + math.radians(90) * (float(smoothstep(f, 8, 28)) - 1) + math.radians(90) * float(smoothstep(f, 34, 58))
        kick = math.sin(math.pi * np.clip((f - 28) / 9, 0, 1))
        r = 1.86 * (.35 + .65 * s) + .16 * kick                # wide enough to pass the moon
        keys[f][n] = dict(scale=s * (1 + .12 * kick) if s > .02 else HIDDEN, loc=(r * math.cos(a), r * math.sin(a) - .05, .05 + .07 * math.sin(a * 2) + .1 * kick))
for f, k in ((28, HIDDEN), (30, .7), (34, 1.3), (37, 1.5), (39, HIDDEN)):
    keys[f]['fx_wave'] = dict(scale=k, loc=(0, -.55, 0))
park(keys, L, lambda f: (0, .05, .8))
m.clip('defend', L, keys, guard=(13, 50))
rest = keys_of(idle, range(0, IDLE + 1, 2), ST)
park(rest, IDLE, lambda f: (0, .03, 1.0))
m.clip('idle', IDLE, rest, loop=True)

# ================================================================ summon: the smoke thins, he kneels before the rising moon, then both blades are out
L = 63
bow = dict(hips=(0, .16, -.60, 26, 0, -6), waist=(12, 0, 2), chest=(14, 0, 4), head=(38, 0, 0), ear=(-26, 4), hl=(.16, -.62, .74), pl=(.9, .2, .1), sl=(-.62, -.55, .10), hr=(-.16, -.66, .86), pr=(-.9, .3, .1), sr=(.62, -.55, .10),
           fl=(.10, -.34, 0, 0, 10), fr=(-.12, .50, .06, 38, -14), kl=(.25, -1, .2), kr=(-.25, -1, -.4), flap=(6, 6))
K = {0: bow, 12: bow,
     20: dict(hips=(0, .12, -.52, 18, 0, -6), waist=(8, 0, 2), chest=(8, 0, 4), head=(-2, 0, 0), ear=(-10, 0), hl=(.16, -.64, .92), sl=(-.62, -.50, .25), hr=(-.16, -.68, 1.04), sr=(.62, -.50, .25), pl=(.9, .2, -.1), pr=(-.9, .3, -.1), fl=(.10, -.34, 0, 0, 10), fr=(-.12, .50, .05, 34, -16), kr=(-.25, -1, -.3)),
     27: dict(hips=(0, .06, -.20, 6, 0, -4), waist=(0, 0, 0), chest=(-4, 0, 0), head=(2, 0, 0), hl=(.10, -.60, 1.50), sl=(-.70, -.40, .60), hr=(-.10, -.64, 1.58), sr=(.70, -.40, .60), pl=(.9, .1, -.4), pr=(-.9, .1, -.4), fl=(.12, -.38, 0, 0, 12), fr=(-.16, .44, 0, 8, -28), jaw=(4,), flap=(4, 6)),
     33: dict(hips=(0, -.02, -.22, 8, 0, -4), waist=(-2, 0, 0), chest=(-10, 0, 0), head=(-4, 0, 0), ear=(-24, 6), hl=(.98, -.22, 1.52), sl=(.30, -.75, .55), hr=(-.98, -.22, 1.60), sr=(-.30, -.75, .55), pl=(.3, .6, -.7), pr=(-.3, .6, -.7), jaw=(24,), fl=(.14, -.42, 0, 0, 14), fr=(-.18, .40, 0, 0, -32), flap=(14, 16)),
     42: dict(hips=(0, .0, -.23, 9, 0, -6), waist=(0, 0, 0), chest=(-7, 0, 2), head=(-3, 0, 2), ear=(-18, 4), hl=(.94, -.26, 1.46), sl=(.22, -.80, .50), hr=(-.97, -.18, 1.62), sr=(-.18, -.75, .58), pl=(.3, .6, -.7), pr=(-.3, .6, -.7), jaw=(14,), fl=(.14, -.42, 0, 0, 14), fr=(-.18, .40, 0, 0, -32), flap=(4, 5)),
     52: dict(hips=(0, .05, -.29, 18, 0, -18), jaw=(0,))}
smn = chain_.run(bake(solve, controls(STANCE, K, L, lambda f, c: {**c, 'tail': c['curl']}), L, chains, False, caps, fresh=True), False, fresh=True)
keys = keys_of(smn, range(0, L + 1), ST)
for n, z, w in PUFF['a']:                               # he is already there when the mist lets go of him
    i = int(n[-1])
    for f in range(0, 19):
        t = f / 18
        wide, tall = 1.0 + .75 * float(smoothstep(t, .1, 1)), 1 - .95 * float(smoothstep(t, .35 + .05 * i, .97))
        keys[f][n] = dict(scale=HIDDEN if f == 18 else (wide, tall, wide), rot=(0, 0, w * 170 * t), loc=(0, 0, -.25 * (z > 1) + .25 * t * t * (i - 1.5)))
for f, k, z in ((0, HIDDEN, -.6), (4, .25, -.5), (14, .72, -.24), (24, 1.02, 0), (30, 1, 0), (33, 1.07, .03), (38, 1, 0), (46, 1, 0), (52, .72, -.25), (57, HIDDEN, -.6)):
    keys[f]['fx_moon'] = dict(scale=k, loc=(0, 0, z))
for f, k in ((22, HIDDEN), (27, 1), (31, 1), (34, 1.18), (39, 1), (44, 1), (49, HIDDEN)):
    keys[f]['fx_halo'] = dict(scale=k)
o = V(0, -.05, .95) - TG
for f, k in ((30, HIDDEN), (33, .8), (37, 1.5), (41, 1.85), (43, HIDDEN)):
    keys[f]['fx_ring'] = dict(scale=k, loc=tuple(o))
for i, (n, d) in enumerate(bits):
    for f, k, sc in ((30, .3, HIDDEN), (33, .8, 1), (39, 1.35, 1), (46, 1.7, HIDDEN)):
        keys[f][n] = dict(loc=tuple(o + d * k), scale=sc, rot=(0, 0, (f - 30) * 16))
park(keys, L, lambda f: (0, .10, .6))
m.clip('summon', L, keys, land=33)


# ================================================================ the card: both blades bared, the crossed slashes stand behind him
def card_pose(clip, frame, yaw=0, pitch=0, back=.95, up=1.55, turns=(150, 32), wide=(1.55, 1.30), hide=('fx',)):
    """The figure as in the clip; then the clip lets go and the two cuts are hung up behind him, facing the camera."""
    m.pose(clip, frame)
    m.arm.animation_data.action = None
    y, p = math.radians(yaw), math.radians(pitch)
    cam = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    right = Vector((math.cos(y), math.sin(y), 0))
    high = cam.cross(right)
    for b in m.arm.pose.bones:
        if b.name.startswith(hide):
            b.scale = (HIDDEN,) * 3
    bpy.context.view_layer.update()
    for (n, _), t, k, ang in zip(slash, turns, wide, (-46, 46)):
        d0 = Quaternion(Vector(E3), math.radians(ang)) @ Vector(E2)       # which way its belly looks at rest
        A0 = Matrix((d0, Vector(E3).cross(d0), Vector(E3))).transposed()
        a = math.radians(t)
        d1 = right * math.cos(a) + high * math.sin(a)
        A1 = Matrix((d1, cam.cross(d1), cam)).transposed()
        c = Vector(m.bones[n][0])
        mid = Vector((0, 0, up)) - cam * back - d1 * (.55 * k)
        pb = m.arm.pose.bones[n]
        pb.matrix = Matrix.Translation(mid) @ (A1 @ A0.transposed()).to_4x4() @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-c) @ pb.bone.matrix_local
    bpy.context.view_layer.update()


def card(body, fx, path, clip='summon', frame=40, yaw=30, pitch=8, zoom=1.0, shift=(0, 0), fov=32, size=1100, **kw):
    import battle
    card_pose(clip, frame, yaw, pitch, **kw)
    battle.portrait(body, fx, path, yaw, pitch, zoom, shift, fov, size, m.info['accent'])


forge._card = lambda s, body, fx, path, **kw: card(body, fx, path, **kw)

if __name__ == '__main__':
    if '--count' in sys.argv:
        for ln, n in sorted(COUNT.items(), key=lambda q: -q[1])[:14]:
            print(f'  line {ln}: {n} triangles')
    m.finish(ao=.26, ao_dist=.22, ao_tint='#3a3a7a', card=dict(clip='idle', frame=0, yaw=18, pitch=0, zoom=1.16, shift=(-.01, -.012), turns=(225, -10), wide=(1.45, 1.0), up=1.5))

"""Gravemir, the Last Gravedigger: the gravedigger of the lantern graveyard. Broad, bent and long-armed, in a patched oilskin coat and a leather
apron, a flat iron mask riveted over his skull; one round grille in it, behind which a cold light breathes. On his back an iron cage
lantern with a small caught flame and a bundle of iron grave markers, in his hands a great spade worn bright.

Cloth and iron are `sheet`s: one surface function, given thickness, a round rim and weights. Poses are written as controls and solved for
each frame. The spade leads: `hr` is where the right fist holds it and `sd` where it points; both hands and, when he digs, the right foot
follow it. The lantern can leave his back (`lm`). Coat, apron and flame swing by themselves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('gravemir', 'Gravemir, the Last Gravedigger', deck='Undead', role='medium', attribute='EARTH', type='Zombie', level=5,
            atk=2100, defense=2300, accent='#4fe0b0', range='melee', reach=3.9,
            lore='He buried the whole village, one after another, and did it well. '
                 'When the work ran out he began again at the first grave, with the same spade, in the other direction.')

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
        for t in np.linspace(0, 1, 4):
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
    for ins, h in ((0, base), (edge * .10, t * .66), (edge, t)):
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
    return g, line_on(S, q / k, trim_w, trim, base=t * .4, closed=True, metres=False, lift=t * .55, step=max(step * .95, .022), sides=1)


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
    return lambda *q, **k: [finish_(g, mat, lo, hi or lo, **{**kw, **k}) for g in flat(q)]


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
OIL0, OIL1 = '#3a3f49', '#717783'                       # oilskin, slate
LIN0, LIN1 = '#54463c', '#8d7562'                       # its lining
LEA0, LEA1 = '#33231c', '#6f4d3a'                       # leather
RUS0, RUS1 = '#50291d', '#985840'                       # rust
IRO0, IRO1 = '#24272e', '#7b8492'                       # black iron
STE0, STE1 = '#7f8a98', '#f4f8fb'                       # the worn blade
BON0, BON1 = '#a08c6c', '#f6edd8'
THR = '#ab9a7c'                                         # thread
MINT, PALE, DEEP = '#4fe0b0', '#dcfff2', '#1f9c7c'
GLOW = 'glow:' + MINT
oil = paint('skin', OIL0, OIL1, a=-.8, b=.9)
leather = paint('skin', LEA0, LEA1, a=-.8, b=.85)
rust = paint('skin', RUS0, RUS1, a=-.8, b=.85)
iron = paint('metal', IRO0, IRO1, a=-.7, b=.9)
iron_b = paint('bone', '#2a2e36', '#6f7886', a=-.7, b=.9)
bone_ = paint('bone', BON0, BON1, a=-.75, b=.5)
wood = paint('skin', '#3b2418', '#86583a')
thread = paint('bone', '#85765c', THR)
SLATE = paint('skin', '#39424f', '#7f8b9c')
SIDES = ((1, '.L'), (-1, '.R'))
pr = ((0, .12), (.25, .9), (.55, 1), (1, .10))


def sheet(fn, nu, nv, th=.022, wrap=False, front=None, back=None, out=None, mat='skin', rim=None):
    """Cloth or plate from fn(u 0..1, v 0..1) -> points, closed, with a round rim. front / back: (dark, light) or a function of (g, u, v)."""
    u = np.linspace(0, 1, nu, endpoint=not wrap)
    U, W = np.meshgrid(u, np.linspace(0, 1, nv), indexing='ij')
    e = 2e-3
    P = fn(U, W)
    N = np.cross(fn(U + e, W) - fn(U - e, W), fn(U, W + e) - fn(U, W - e))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    if out is not None:
        N *= np.where((N * out(P)).sum(-1) < 0, -1, 1)[..., None]
    # one loop across: front, round the hem, back, round the top
    Tv = np.gradient(P, axis=1)
    Tv /= np.linalg.norm(Tv, axis=-1, keepdims=True) + 1e-12
    h = th / 2
    cols = [P[:, j] + N[:, j] * h for j in range(nv)] + [P[:, -1] + Tv[:, -1] * h] + [P[:, j] - N[:, j] * h for j in range(nv - 1, -1, -1)] + [P[:, 0] - Tv[:, 0] * h]
    vv = np.concatenate([np.linspace(0, 1, nv), [1], np.linspace(1, 0, nv), [0]])
    side = np.concatenate([np.ones(nv), [.5], np.zeros(nv), [.5]])
    k = len(cols)
    V_ = np.stack(cols, 1).reshape(-1, 3)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % nu) * k + (j + 1) % k, ((i + 1) % nu) * k + j) for i in range(nu if wrap else nu - 1) for j in range(k)]
    if not wrap:
        for i, s in ((0, 1), (nu - 1, -1)):
            for j in range(nv - 1):
                q = (i * k + j, i * k + j + 1, i * k + 2 * nv - 1 - j, i * k + 2 * nv - j)
                f.append(q if s > 0 else q[::-1])
            f.append(((i * k + nv - 1, i * k + nv, i * k + nv + 1))[::s])
            f.append(((i * k + 2 * nv, i * k + 2 * nv + 1, i * k))[::s])
    g = Geo(V_, f, sharp=180)
    mid = np.arange(nu) * k + nv // 2
    if (g.normals()[mid] * N[:, nv // 2]).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    uu, vv, side = np.repeat(np.linspace(0, 1, nu), k), np.tile(vv, nu), np.tile(side, nu)
    n = g.normals()
    for sel, c in ((side > .4, front), (side < .4, back or front)):
        if callable(c):
            g.col[sel, :3] = c(uu, vv, n)[sel]
        else:
            g.col[sel, :3] = mix(c[0], c[1], smoothstep(n[:, 2], -.8, .9))[sel]
    if rim:
        g.tint(rim, smoothstep(vv, .93, .99) * .8)
    g.uu, g.vv = uu, vv
    return g.use(mat).surface('smooth', 1, .2)


def stitches(S, path, n, L=.55, w=.0115, col=thread, lift=.004):
    """n short threads along a line on a surface."""
    k = np.array([S.ku, S.kv])
    p = smooth_line(np.asarray(path, float) * k, .003) / k
    out = []
    for i in range(n):
        a, b = (i + (1 - L) / 2) / n, (i + (1 + L) / 2) / n
        q = p[[int(a * (len(p) - 1)), int((a + b) / 2 * (len(p) - 1)), int(b * (len(p) - 1))]]
        out.append(line_on(S, q, w, .009, base=-.004, lift=lift, step=.03, sides=1, ends=(.6, .6)))
    return col(merge(out))


def patch(S, c, w, h, col, tilt=0, n=(4, 3), t=.012):
    """A sewn-on patch with its threads across the border."""
    q, r = math.radians(tilt), lambda x, z: (c[0] + (x * math.cos(q) - z * math.sin(q)) / S.ku, c[1] + (x * math.sin(q) + z * math.cos(q)) / S.kv)
    out = col(shell(S, [r(-w, -h), r(w, -h * .92), r(w * .94, h), r(-w, h * .95)], t=t, base=-.008, r=.03, step=.045, inner=2, edge=.008))
    th = []
    for k, (a, b, e) in enumerate((((-w, -h), (w, -h), (0, 1)), ((w, -h), (w, h), (1, 0)), ((w, h), (-w, h), (0, 1)), ((-w, h), (-w, -h), (1, 0)))):
        for i in range(n[k % 2]):
            f = (i + .5) / n[k % 2]
            x, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            d = .022
            th.append(line_on(S, [r(x - e[0] * d, z - e[1] * d), r(x, z), r(x + e[0] * d, z + e[1] * d)], .0115, .007, base=-.004, lift=t * .8, step=.02, sides=1, ends=(.6, .6)))
    return out + thread(merge(th))


def rivet(p, n, r, mat=iron):
    return mat(lathe([(0, -.4 * r), (1.0 * r, -.4 * r), (1.0 * r, .1 * r), (.72 * r, .52 * r), (0, .72 * r)], 10, 1, 180).aim(p, n, (0, 0, 1) if abs(unit(n)[2]) < .9 else (0, -1, 0)))


# ================================================================ skeleton: bent forward already at rest, arms out to the side
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', (0, 0, 0), (0, 0, .4), 'root')
m.bone('hips', (0, .08, 1.02), (0, .10, 1.20), 'body')
m.bone('waist', (0, .10, 1.20), (0, .08, 1.42), 'hips')
m.bone('chest', (0, .08, 1.42), (0, -.10, 1.80), 'waist')
m.bone('neck', (0, -.20, 1.84), (0, -.38, 1.96), 'chest')
m.bone('head', (0, -.38, 1.96), (0, -.38, 2.26), 'neck')
HC = V(0, -.47, 2.05)
m.bone('eye', HC + (0, -.20, .015), HC + (0, -.20, .115), 'head')
SZ, SX, AY = 1.74, .47, -.05
m.bone('clav.L', (.12, -.05, 1.76), (.42, AY, SZ), 'chest')
m.bone('arm1.L', (SX, AY, SZ), (1.04, AY, SZ), 'clav.L')
m.bone('arm2.L', (1.04, AY, SZ), (1.60, AY, SZ), 'arm1.L')
m.bone('hand.L', (1.60, AY, SZ), (1.78, AY, SZ), 'arm2.L')
m.chain('leg', [(.21, .07, 1.00), (.27, -.10, .57), (.28, .09, .16)], 'hips', '.L')
m.bone('foot.L', (.28, .09, .16), (.28, -.16, .05), 'leg2.L')
COAT = {'cf': 46, 'cs': 100, 'cb': 156}
cz = lambda a, v: V((.42 + .16 * v) * math.sin(a), .09 - (.37 + .20 * v) * math.cos(a), 1.08 - .74 * v)
for k, a in COAT.items():
    a = math.radians(a)
    m.chain(k, [cz(a, 0), cz(a, .5), cz(a, 1)], 'hips', '.L')
m.chain('ap', [(0, -.345, 1.02), (0, -.42, .76), (0, -.47, .48)], 'hips')
LB = V(0, .66, 1.06)                                    # foot of the lantern on his back
m.bone('lamp', LB, LB + (0, 0, .4), 'chest')
m.bone('door.L', LB + (.235, .0, .16), LB + (.235, 0, .5), 'lamp')
m.bone('flame', LB + (0, 0, .30), LB + (0, 0, .48), 'lamp')
m.bone('pack', (0, .40, 1.45), (0, .40, 1.8), 'chest')
SPO = V(-1.9, -.4, 1.74)                                # the spade at rest points forward from its grip
m.bone('spade', SPO, SPO + (0, -.5, 0), 'body')
m.mirror_bones()
COATB = [k + n + q for k in COAT for n in '12' for q in ('.L', '.R')]
APB = ['ap1', 'ap2']

# ================================================================ body under the coat, legs, boots
TOR = Skin([0, .2, .42, .66, .86, 1], [(0, .08, .96), (0, .10, 1.18), (0, .09, 1.42), (0, -.02, 1.68), (0, -.15, 1.86), (0, -.24, 1.93)],
           [(.36, .31), (.40, .34), (.47, .39, .42), (.50, .38, .44), (.36, .27, .33), (.17, .15)], up=(0, -1, 0), pw=2.2)
put(None, oil(TOR.body(36, 22)), bones=['hips', 'waist', 'chest'], power=6)
THI = Skin(None, [(.19, .08, 1.06), (.235, .0, .80), (.27, -.09, .60), (.272, -.06, .46)], [(.16, .17), (.145, .155), (.115, .12), (.11, .115)], up=(0, -1, 0))
SHI = Skin(None, [(.27, -.09, .60), (.275, .0, .42), (.28, .08, .24), (.28, .09, .12)], [(.112, .118), (.13, .135), (.13, .135), (.13, .14)], up=(0, -1, 0))
put(None, paint('skin', '#33302e', '#6a625c')(THI.body(20, 10)), bones=['hips', 'leg1.L', 'leg2.L'], power=7, mirror=True)
boot = fuse([SHI.body(22, 12, .30, 1), ball((.150, .215, .105), 24, 12).move(.28, -.075, .105), ball((.125, .13, .12), 18, 10).move(.28, .08, .14), ball((.125, .10, .085), 18, 10).move(.28, -.235, .088)], voxel=.030, smooth=5, tris=99999)
put(None, leather(boot), bones=['leg2.L', 'foot.L'], power=8, mirror=True)
a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
sole = [(.28 + .134 * math.sin(q) * (1 - .06 * (math.cos(q) < 0)), -.072 - .238 * math.cos(q), .022) for q in a]
put('foot.L', iron_b(rope(sole, .026, 8, .05, True)), mirror=True)
for v, b in ((.36, 'leg2.L'), (.70, 'leg2.L')):
    put(b, rust(line_on(SHI, [(u, v) for u in range(0, 360, 30)], .050, .016, base=-.012, step=.05, ring=True)), mirror=True)
    put(b, iron(ball((.028, .016, .034), 12, 8).move(*SHI.at(np.array(20.), np.array(v), .018))), mirror=True)

# ================================================================ the long coat: open in front, patched, with a heavy hem
GAP = math.radians(27)
ang = lambda u: GAP + (2 * math.pi - 2 * GAP) * u


def coat(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.maximum(np.asarray(v, float), 0))
    a = ang(u)
    fold = .030 * np.cos(a * 9 + .4) * v ** 1.2 + .016 * np.cos(a * 4 + 1) * v
    rx, ry = .425 + .165 * v ** 1.1 + fold, .372 + .20 * v ** 1.1 + fold
    rag = .050 * np.cos(a * 11 + 2 * np.sin(3 * a)) + .035 * np.cos(a * 17 + 1)      # the hem is worn ragged, in soft tongues
    z = 1.12 - v * (.80 + .035 * np.cos(a * 5 + .7) + .05 * np.cos(a)) + rag * smoothstep(v, .72, 1.02)
    return np.stack([rx * np.sin(a), .09 - ry * np.cos(a), z], -1)


rad = lambda P: (P - V(0, .09, 0)) * [1, 1, 0]
g = sheet(coat, 104, 13, .030, front=(OIL0, OIL1), back=(LIN0, LIN1), out=rad)
put(None, g, bones=['hips'] + COATB, power=4)
CS = Surf(lambda u, v: coat(u, v) + 0, 2.9, .82, lambda P, u, v: rad(P), eps=.01)
CO = Surf(lambda u, v: CS.at(u, v, .015), 2.9, .82, CS.out, eps=.01)
cb = dict(bones=['hips'] + COATB, power=4)
put(None, stitches(CO, [(u, .76) for u in np.linspace(.02, .98, 9)], 40), stitches(CO, [(.018, .05), (.018, .5), (.018, .95)], 9), stitches(CO, [(.982, .05), (.982, .5), (.982, .95)], 9), **cb)
put(None, oil(line_on(CO, [(.5, .06), (.5, .5), (.5, .97)], .030, .012, step=.06)), **cb)      # the back seam
for c, w, h, col, t in (((.36, .52), .115, .130, leather, 8), ((.67, .60), .125, .100, SLATE, -10), ((.86, .40), .085, .110, SLATE, 5), ((.14, .62), .085, .090, rust, -7)):
    put(None, patch(CO, c, w, h, col, t), **cb)
# belt of leather with an iron ring
BE = Skin([0, 1], [(0, .09, 1.06), (0, .10, 1.20)], [(.405, .350), (.415, .355)], up=(0, -1, 0), pw=2.2)
put('hips', leather(line_on(BE, [(u, .45) for u in range(0, 360, 20)], .100, .030, base=-.02, step=.06, ring=True, sides=5)))
put('hips', iron(rope([BE.at(np.array(0.), np.array(.45), .040) + V(.075 * math.cos(q), 0, .075 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 14, endpoint=False)], .016, 8, .03, True)))
for u in (62, -62, 118, -118):
    put('hips', [rivet(BE.at(np.array(float(u + d)), np.array(.45), .030), BE.at(np.array(float(u + d)), np.array(.45), 1.) - BE.at(np.array(float(u + d)), np.array(.45), 0.), .020) for d in (-5, 5)])


# ================================================================ leather apron: chest to shin, stitched, a pocket and a patch
def apron(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    x = 2 * u - 1
    w = np.interp(v, [0, .22, .40, .75, 1], [.17, .23, .30, .32, .29])
    z = np.interp(v, [0, .5, 1], [1.62, 1.06, .42]) - .05 * v * (1 - x * x)
    y = np.interp(z, [.36, .76, 1.06, 1.30, 1.50, 1.64], [-.500, -.440, -.330, -.345, -.415, -.455]) - .022 - .0 * x
    return np.stack([w * x * 1.0, y + .30 * (w * x) ** 2 / .35 + .010 * np.cos(x * 7) * v, z], -1)


fwd = lambda P: np.broadcast_to(V(0, -1, .1), P.shape)
put(None, sheet(apron, 21, 20, .026, front=(LEA0, LEA1), back=(LIN0, LIN1), out=fwd), bones=['chest', 'waist', 'hips'] + APB, power=5)
AP = Surf(lambda u, v: Surf(apron, .6, 1.25, lambda P, a, b: fwd(P), eps=.01).at(u, v, .013), .6, 1.25, lambda P, u, v: fwd(P), eps=.01)
ab = dict(bones=['chest', 'waist', 'hips'] + APB, power=5)
put(None, stitches(AP, [(.07, .03), (.07, .5), (.07, .955), (.5, .965), (.93, .955), (.93, .5), (.93, .03)], 38, w=.012), **ab)
put(None, patch(AP, (.68, .76), .100, .090, oil, 6), leather(shell(AP, [(.24, .52), (.76, .52), (.74, .64), (.5, .665), (.26, .64)], t=.020, base=-.008, r=.03, step=.05, inner=2, edge=.010)), stitches(AP, [(.27, .535), (.28, .63), (.5, .652), (.72, .63), (.73, .535)], 12, w=.011, lift=.018), **ab)
for q in (1, -1):                                       # straps to the collar
    put('chest', leather(line_on(TOR, [(q * 22, .60), (q * 26, .74), (q * 34, .90)], .055, .030, base=-.01, step=.05)), rivet(AP.at(np.array(.5 + q * .36), np.array(.03), .0), (0, -1, .2), .026))


# ================================================================ shoulder cape, sleeves, long bone hands
def cape(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.maximum(np.asarray(v, float), 0))
    a = 2 * np.pi * u
    s, c = np.sin(a), -np.cos(a)                         # u = 0 in front
    q = v ** .85
    fold = .028 * np.cos(a * 8) * v ** 2
    rx = .17 + (.50 + fold) * np.sin(q * 1.45) / np.sin(1.45)
    ry = .16 + (.355 + fold) * np.sin(q * 1.45) / np.sin(1.45)
    drop = .11 * v + (.34 + .05 * np.cos(a * 4) + .05 * c) * v ** 2.4
    return np.stack([rx * s, -.18 + ry * c + .13 * q * (c > -2), 1.945 - drop - .10 * np.abs(s) * v + .02 * (1 - v) - .07 * np.maximum(-c, 0) * np.sin(np.pi * np.minimum(v, 1))], -1)


cap_b = dict(bones=['chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R'], power=4)
upw = lambda P: (P - V(0, -.08, 1.45))
put(None, sheet(cape, 72, 12, .030, True, front=(OIL0, '#7a8393'), back=(LIN0, LIN1), out=upw), **cap_b)
CPS = Surf(cape, 2.6, .55, lambda P, u, v: upw(P), eps=.01)
CP = Surf(lambda u, v: CPS.at(u, v, .015), 2.6, .55, CPS.out, eps=.01)
put(None, stitches(CP, [(u, .91) for u in np.linspace(.0, .999, 9)], 34), patch(CP, (.355, .62), .105, .085, leather, -6), patch(CP, (.735, .60), .085, .080, SLATE, 9), **cap_b)

SLV = Skin([0, .25, .5, .62, .82, 1], [(.44, AY, SZ), (.72, AY, SZ), (.96, AY, SZ), (1.08, AY, SZ), (1.28, AY, SZ), (1.42, AY, SZ)],
           [(.175, .185), (.165, .175), (.135, .145), (.140, .150), (.165, .165), (.185, .180)], up=(0, 0, 1), side=(0, -1, 0))
put(None, oil(SLV.body(24, 18, dome=(1, 0))), bones=['clav.L', 'arm1.L', 'arm2.L'], power=8, mirror=True)
put('arm2.L', paint('skin', LIN0, LIN1)(round_ := line_on(SLV, [(u, .955) for u in range(0, 360, 20)], .110, .026, base=-.02, step=.05, ring=True, sides=5)), mirror=True)
put('arm2.L', stitches(SLV, [(u, .875) for u in range(10, 351, 34)], 14, lift=.004), mirror=True)
put('arm1.L', patch(SLV, (150, .30), .075, .080, rust, 4), mirror=False)
put('arm2.R', [x.mirrored() for x in flat(patch(SLV, (20, .68), .085, .070, leather, 8, (3, 3)))])
FOR = Skin(None, [(1.34, AY, SZ), (1.48, AY, SZ), (1.62, AY, SZ), (1.70, AY, SZ)], [(.070, .070), (.062, .066), (.055, .066), (.062, .080)], up=(0, 0, 1), side=(0, -1, 0))
put(None, bone_(FOR.body(18, 10)), bones=['arm2.L', 'hand.L'], power=8, mirror=True)
put('arm2.L', rust([line_on(FOR, [(u, .26 + .13 * i + .02 * math.sin(math.radians(u + 60 * i))) for u in range(0, 360, 30)], .062, .012 + .004 * (i % 2), base=-.012, step=.04, ring=True) for i in range(3)]), mirror=True)
GRP = V(1.765, AY, SZ - .072)                           # the middle of the left fist; what it holds runs along Y
hand = [Skin(None, [(1.60, AY, SZ), (1.69, AY, SZ + .004), (1.765, AY, SZ + .002)], [(.050, .040), (.085, .042), (.100, .040)], up=(0, 0, 1), side=(0, -1, 0)).body(18, 8)]
for i in range(4):                                      # long bony fingers with swelling joints, closed
    y = AY + (i - 1.5) * .056
    L = (.90, 1.0, .98, .86)[i]
    P = [(1.735, y, SZ + .006), (1.800, y, SZ + .012), (1.850, y, SZ - .030), (1.862 * 1, y, SZ - .085 * L), (1.820, y, SZ - .138 * L), (1.768, y, SZ - .142 * L)]
    hand.append(rope(P, [.027, .025, .031, .023, .029, .021, .016], 9, .020))
hand.append(rope([(1.655, AY - .070, SZ - .010), (1.690, AY - .118, SZ - .050), (1.752, AY - .128, SZ - .112), (1.808, AY - .100, SZ - .140)], [.030, .028, .031, .020], 9, .022))
put('hand.L', bone_(hand), mirror=True)

# ================================================================ wide iron collar
CN, CC = unit((0, -.27, .96)), V(0, -.215, 1.995)
CE1, CE2 = V(1, 0, 0), np.cross(unit((0, -.27, .96)), (1, 0, 0))
col_p = lambda u, r, h: CC + np.multiply.outer(np.cos(u) * r, CE1) + np.multiply.outer(np.sin(u) * r * .92, CE2) + np.multiply.outer(h, CN)


def collar(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    a = 2 * np.pi * u
    r, h = np.interp(v, [0, .25, .6, 1], [.215, .250, .345, .430]), np.interp(v, [0, .25, .6, 1], [.110, .040, -.005, -.060])
    return CC + (np.cos(a) * r)[..., None] * CE1 + (np.sin(a) * r * .92)[..., None] * CE2 + h[..., None] * CN


put('chest', sheet(collar, 48, 8, .034, True, front=('#2a2e36', '#7b8492'), out=lambda P: np.broadcast_to(CN, P.shape), mat='bone'))
q = np.linspace(0, 2 * np.pi, 28, endpoint=False)
for r, h, w, c in ((.432, -.063, .024, rust), (.215, .113, .022, iron)):
    put('chest', c(rope(CC + (np.cos(q) * r)[:, None] * CE1 + (np.sin(q) * r * .92)[:, None] * CE2 + h * CN, w, 9, .07, True)))
for i in range(10):
    a = 2 * np.pi * (i + .5) / 10
    p = CC + math.cos(a) * .335 * CE1 + math.sin(a) * .335 * .92 * CE2 + .016 * CN
    put('chest', rivet(p, CN, .026, rust))

# ================================================================ head: skull, riveted mask, the light behind the grille
sk = fuse([ball((.150, .172, .158), 28, 18).move(*(HC + (0, .03, .03))), ball((.110, .105, .095), 20, 12).move(*(HC + (0, -.075, -.085))), ball((.082, .075, .055), 18, 10).move(*(HC + (0, -.105, -.185)))], voxel=.020, smooth=5, tris=99999)
put('head', bone_(sk))


def mask(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    return HC + np.stack([u, -.178 + .9 * u * u + .10 * v * v - .02 * v, v], -1)


MK = Surf(mask, out=lambda P, u, v: np.broadcast_to(V(0, -1, 0), P.shape), eps=.004)
face = [(x * 1.18, z * 1.18) for x, z in ((-.150, .125), (-.060, .150), (.060, .150), (.150, .125), (.158, -.010), (.128, -.115), (.062, -.184), (-.062, -.184), (-.128, -.115), (-.158, -.010))]
pl, rm = shell(MK, face, t=.026, base=-.022, r=.05, step=.028, inner=5, edge=.010, trim=.010, trim_w=.018)
pl = iron_b(pl)[0]
pl.tint('#8d4a2c', lambda v, n: smoothstep(-(v[:, 2] - HC[2]), .02, .15) * .45)     # rust creeps up from the chin
put('head', pl, rust(rm))
MT = Surf(lambda u, v: MK.at(u, v, .026), out=MK.out, eps=.004)
for x, z in ((-.142, .128), (0, .150), (.142, .128), (.158, -.004), (-.158, -.004), (.112, -.128), (-.112, -.128)):
    put('head', rivet(MT.at(np.array(x), np.array(z), .0), (0, -1, 0), .017, rust))
for x, h in ((-.042, .026), (0, .034), (.042, .026)):     # three slots to breathe through
    put('head', paint('bone', '#0b1512', '#12241e')(line_on(MT, [(x, -.158 - h), (x, -.158), (x, -.158 + h)], .019, .004, base=-.003, step=.02, sides=1)))
GC, GR_ = (0, .010), .096
circ = lambda r, n=20: [(GC[0] + r * math.cos(t), GC[1] + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
put('head', paint('bone', '#0b1512', '#12241e')(shell(MT, circ(GR_ * .98), t=.004, base=-.006, flow=True, step=.03, inner=2, edge=.003)))
e = shell(MT, circ(GR_ * .82), t=.008, base=.002, crown=.010, flow=True, step=.024, inner=4, edge=.004)
e.paint(DEEP).tint(PALE, lambda v, n: smoothstep(-np.linalg.norm(v - e.v[-1], axis=1), -.078, -.014))
put('eye', e.use(GLOW))
put('head', iron(line_on(MT, circ(GR_), .026, .024, base=-.006, closed=True, step=.022, sides=5)))
for x in (-.049, 0, .049):
    h = math.sqrt(GR_ ** 2 - x * x)
    put('head', iron(line_on(MT, [(x, GC[1] - h), (x, GC[1]), (x, GC[1] + h)], .0125, .010, lift=.020, base=-.004, step=.022, sides=3)))
put('head', iron(line_on(MT, [(-GR_, GC[1]), (0, GC[1]), (GR_, GC[1])], .0125, .010, lift=.024, base=-.004, step=.022, sides=3)))


# ================================================================ the hat: a tired crown and a wide sunken brim
def brim(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.maximum(np.asarray(v, float), 0))
    a = 2 * np.pi * u
    s, c = np.sin(a), -np.cos(a)
    r = .170 + (.40 - .17 * np.maximum(-c, 0) ** 2 + .03 * np.cos(5 * a + 1)) * v
    sink = .22 * np.abs(s) ** 1.6 + .20 * np.maximum(c, 0) ** 1.5 - .035 * np.maximum(-c, 0) ** 2 + .025 * np.cos(3 * a + .8)
    return np.stack([r * s, -.43 + r * c * 1.02, 2.235 + .025 * np.sin(np.pi * np.minimum(v * 1.6, 1)) - sink * v ** 1.7], -1)


hat0, hat1 = '#2a2422', '#6b5a50'
top_ = lambda P: np.broadcast_to(V(0, 0, 1), P.shape)
put('head', sheet(brim, 60, 9, .030, True, front=(hat0, hat1), back=(LIN0, LIN1), out=top_))
BR_ = Surf(brim, 2.4, .46, lambda P, u, v: top_(P), eps=.01)
put('head', stitches(Surf(lambda u, v: BR_.at(u, v, .015), 2.4, .46, BR_.out, eps=.01), [(u, .90) for u in np.linspace(0, .999, 9)], 30))
CRW = Skin([0, .3, .6, .85, 1], [(0, -.43, 2.21), (0, -.425, 2.29), (.008, -.41, 2.37), (.018, -.395, 2.425), (.022, -.39, 2.445)], [(.186, .190), (.180, .184), (.176, .178), (.150, .150), (.095, .095)], up=(0, -1, 0))
g = paint('skin', hat0, hat1)(CRW.body(30, 14, dome=(0, .25)))
put('head', g, rust(line_on(CRW, [(u, .15) for u in range(0, 360, 20)], .066, .018, base=-.012, step=.05, ring=True, sides=3)))
put('head', iron(rope([CRW.at(np.array(52.), np.array(.15), .026) + V(.028 * math.cos(q_), 0, .036 * math.sin(q_)) for q_ in np.linspace(0, 2 * np.pi, 10, endpoint=False)], .009, 7, .02, True)))
put('head', patch(CRW, (150, .55), .055, .050, leather, 10, (3, 2), .010))


# ================================================================ iron things: lantern and grave markers
def flame(P, w, cols, seg=10, n=10, flat_=.62, mat=GLOW):
    g = Skin(None, P, [(w * .55, w * .55 * flat_), (w, w * flat_), (w * .72, w * .72 * flat_), (w * .34, w * .34 * flat_), (.004, .004)], up=(0, -1, .02), side=(1, 0, 0)).body(seg, n)
    q = np.clip((g.v[:, 2] - P[0][2]) / (P[-1][2] - P[0][2]), 0, 1)
    c = np.array([rgb(x) for x in cols])
    g.col[:, :3] = np.stack([np.interp(q, np.linspace(0, 1, len(c)), c[:, k]) for k in range(3)], 1)
    return g.use(mat)


R0, LH = .235, .92                                      # radius and height of the cage
bow = lambda t: R0 * (1 + .10 * math.sin(math.pi * t))
o_ = lambda a, r, z: LB + V(r * math.sin(a), r * math.cos(a), z)      # a = 0 looks backwards, away from him
put('lamp', iron_b(lathe([(0, 0), (.25, 0), (.275, .02), (.275, .055), (.245, .085), (.235, .12), (.10, .125), (0, .125)], 28, 1, 180).move(*LB)))
put('lamp', rust(ring(.262, .020, 30, 8, sharp=180).move(*(LB + (0, 0, .040)))))
put('lamp', iron_b(lathe([(0, 1.30), (.030, 1.29), (.040, 1.24), (.085, 1.215), (.098, 1.17), (.080, 1.13), (.115, 1.08), (.205, 1.00), (.300, .935), (.315, .915), (.300, .895), (.24, .90), (0, .92)], 28, 1, 180).move(*LB)))
put('lamp', rust(ring(.303, .017, 30, 8, sharp=180).move(*(LB + (0, 0, .915)))), rust(ring(.088, .013, 22, 8, sharp=180).move(*(LB + (0, 0, 1.17)))))
RING = LB + V(0, 0, 1.385)                              # where the hand takes it
put('lamp', iron(ring(.085, .018, 24, 9, sharp=180).rot(0, 90, 0).move(*RING)))
for i in range(8):
    a = math.radians(22.5 + 45 * i)
    b = 'lamp' if math.cos(a) < .5 else 'door.L' if math.sin(a) > 0 else 'door.R'
    put(b, iron(rope([o_(a, bow(t), .10 + .81 * t) for t in np.linspace(0, 1, 6)], .0165, 8, .08)))
for z in (.36, .66):
    t = (z - .10) / .81
    for lo, hi, b in ((62, 298, 'lamp'), (2, 58, 'door.L'), (302, 358, 'door.R')):
        put(b, iron(rope([o_(math.radians(x), bow(t), z) for x in np.linspace(lo, hi, 9 if b == 'lamp' else 4)], .0145, 7, .05)))
put('lamp', bone_(lathe([(0, .12), (.075, .12), (.072, .16), (.058, .20), (.060, .255), (.045, .275), (0, .27)], 18, 2, 180).move(*LB)))      # the stub of a candle
FL0 = LB + (0, 0, .275)
put('flame', flame([FL0 + p for p in ((0, 0, 0), (.0, 0, .10), (.018, 0, .23), (-.018, 0, .36), (.02, 0, .50))], .085, [PALE, '#9ff5d6', MINT, DEEP]))
put('flame', flame([FL0 + p for p in ((.01, 0, .02), (.05, .03, .08), (.085, .03, .17), (.075, .03, .25), (.10, .03, .33))], .045, [PALE, MINT, DEEP], 8, 8), flame([FL0 + p for p in ((-.01, 0, .02), (-.05, -.02, .07), (-.075, -.02, .14), (-.065, -.02, .21), (-.09, -.02, .28))], .040, [PALE, MINT, DEEP], 8, 8))


def marker(kind, L, r=.021):
    """An iron grave marker standing on the origin, L high; its sign faces -Y."""
    c, out = iron_b, []
    out += c(rope([(0, 0, 0), (0, 0, L * .5), (0, 0, L)], [r * .55, r, r, r], 8, .20))
    circ_ = lambda R, z, n=26: [(R * math.cos(t), 0, z + R * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    if kind == 0:                                       # a ring with a plate in it
        out += c(rope(circ_(.125, L + .10), .019, 8, .032, True)) + rust(lathe([(0, -.012), (.078, -.012), (.085, 0), (.078, .012), (0, .016)], 18, 1, 180).aim((0, 0, L + .10), (0, -1, 0), (0, 0, 1)))
        out += c([rope([(x * .08, 0, L + .10), (x * .125, 0, L + .10)], .012, 6, .04) for x in (1, -1)])
    elif kind == 1:                                     # a crook with a small name plate
        out += c(rope([(0, 0, L - .02), (0, 0, L + .10), (.06, 0, L + .19), (.15, 0, L + .17), (.165, 0, L + .08), (.11, 0, L + .05)], [r, r, .018, .016, .014, .010], 8, .035))
        S = Surf(lambda u, v: np.stack(np.broadcast_arrays(np.asarray(u, float), -.03 + 0. * np.asarray(u, float), L - .22 + np.asarray(v, float)), -1), out=lambda P, u, v: np.broadcast_to(V(0, -1, 0), P.shape))
        for sg in (1, -1):
            g_ = shell(S, [(-.105, -.085), (.105, -.085), (.105, .085), (-.105, .085)], t=.012, base=-.030, r=.05, step=.05, inner=2, edge=.008)
            g_ = rust(g_)[0]
            if sg < 0:
                g_.v[:, 1] *= -1
                g_.f = [f[::-1] for f in g_.f]
            out.append(g_)
    elif kind == 2:                                     # a three-leaved head
        for x, z, R in ((0, .135, .058), (.085, .045, .050), (-.085, .045, .050)):
            out += c(rope([(x + R * math.cos(t), 0, L + z + R * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)], .017, 7, .022, True))
        out += c(ball((.034, .028, .034), 12, 8).move(0, 0, L + .035))
    else:                                               # a plain twisted bar with a round tip
        out += c(rope([(0, 0, L * .35), (0, 0, L * .8)], .031, 12, .05, twist=2.4, lobes=4, depth=.22)) + rust(ball((.040, .040, .050), 14, 10).move(0, 0, L + .02))
    for z in (.30, .62):
        out += rust(ring(.028, .010, 12, 6, sharp=180).move(0, 0, L * z))
    return out


for i, (k, L, x, y, lean, turn) in enumerate(((0, 1.62, .33, .50, 11, 160), (2, 1.80, .27, .63, 4, 190), (1, 1.48, -.34, .52, -12, 175), (3, 1.72, -.27, .66, -5, 0), (3, 1.42, .40, .60, 17, 0))):
    put('pack', [g_.rot(0, 0, turn).rot(-4, lean, 0).move(x, y, .98) for g_ in marker(k, L)])
for z, rx in ((1.22, .47), (1.66, .53)):                # two leather straps hold it all together
    put('pack', leather(rope([(rx * math.sin(t), .60 + .20 * math.cos(t), z + .012 * math.cos(3 * t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .024, 8, .07, True)))
put('pack', leather(sheet(lambda u, v: np.stack(np.broadcast_arrays((.62 * np.asarray(u) - .31) * 1., .395 + .06 * np.cos((np.asarray(u) - .5) * 3) * 1 + 0. * np.asarray(v), 1.72 - .62 * np.asarray(v)), -1), 9, 7, .045, front=(LEA0, LEA1), out=lambda P: np.broadcast_to(V(0, 1, 0), P.shape))))

# ================================================================ the spade: along -Y from its grip
SL = 1.72
G = lambda y: (SPO[0], SPO[1] - y, SPO[2])
SHF = Skin(None, [G(.05), G(.45), G(.90), G(1.26)], [.0235, .027, .028, .030], up=(0, 0, 1), side=(1, 0, 0))
put('spade', wood(SHF.body(14, 16)))
put('spade', wood(rope([SPO + (0, .02, -.085), SPO + (0, .02, 0), SPO + (0, .02, .085)], .026, 12, .03)))
for s in (1, -1):
    put('spade', iron(rope([SPO + (0, .02, s * .092), SPO + (0, -.045, s * .080), SPO + (0, -.10, s * .030), SPO + (0, -.135, s * .006)], .019, 9, .03)))
put('spade', iron(line_on(SHF, [(u, .10) for u in range(0, 360, 45)], .060, .012, base=-.01, step=.03, ring=True)), rust(line_on(SHF, [(u, .72) for u in range(0, 360, 45)], .040, .012, base=-.01, step=.03, ring=True)))
for y in (.40, .47, .54, .61, .68):
    put('spade', leather(line_on(SHF, [(u, (y - .05) / 1.21 + .008 * math.sin(math.radians(u))) for u in range(0, 360, 45)], .060, .010, base=-.01, step=.03, ring=True)))
BL0, BLL = 1.18, SL - 1.18


def blade_(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    x = 2 * u - 1
    q = np.clip(v, 0, 1)
    w = .190 * np.interp(q, [0, .04, .5, 1], [.93, .99, 1, .97]) * np.sqrt(np.clip(1 - np.clip((q - .52) / .485, 0, 1) ** 2.4, .0, 1)) + .004
    return SPO + np.stack([-.055 * x * x * (w / .19) + .020 * np.cos(np.pi * q), -(BL0 + BLL * v - .020 * (1 - x * x) * (q < .02)), w * x], -1)


def bright(u, v, n):
    x = np.abs(2 * u - 1)
    k = np.clip(.18 + .75 * smoothstep(v, .15, .85) + .45 * smoothstep(x, .55, 1), 0, 1)
    return mix('#59626e', '#f3f7fa', k)


bs = lambda P: np.broadcast_to(V(1, 0, 0), P.shape)
put('spade', sheet(blade_, 19, 18, .020, front=bright, out=bs, mat='metal'))
for s in (1, -1):                                       # both faces: a tongue of iron, a border and his sign, a flame in a cage
    BS = Surf(blade_, .37, BLL, lambda P, u, v, s=s: np.broadcast_to(V(s, 0, 0), P.shape), eps=.006)
    BF = Surf(lambda u, v, BS=BS: BS.at(u, v, .010), .37, BLL, BS.out, eps=.006)
    ln = lambda p, w=.010, cl=False: line_on(BF, p, w, .005, base=-.004, step=.024, sides=1, closed=cl, ends=(.4, .4))
    dk = paint('bone', '#2a3038', '#3b434e')
    put('spade', iron(shell(BF, [(.40, .02), (.60, .02), (.575, .20), (.5, .34), (.425, .20)], t=.018, base=-.006, r=.03, step=.030, inner=2, edge=.008)), [rivet(BF.at(np.array(.5), np.array(y), .016), (s, 0, 0), .014, rust) for y in (.08, .18)])
    put('spade', dk([ln([(.10, .07), (.10, .55), (.235, .79), (.5, .895), (.765, .79), (.90, .55), (.90, .07)]),
                     ln([(.5, .75), (.415, .64), (.455, .53), (.50, .425)]), ln([(.5, .75), (.585, .64), (.56, .54), (.50, .425)]), ln([(.5, .70), (.485, .62), (.5, .56)], .008),
                     ln([(.31, .73), (.27, .58), (.31, .43)]), ln([(.69, .73), (.73, .58), (.69, .43)])]))
for s in (1, -1):                                       # rolled treads for the foot
    put('spade', iron(rope([SPO + (.0, -BL0 + .004, s * .035), SPO + (-.01, -BL0 - .002, s * .10), SPO + (-.030, -BL0 - .004, s * .178)], .021, 9, .04)))
TREAD = SPO + V(0, -BL0 + .02, .125)

# ================================================================ poses
HOLD_R, HOLD_L = .03, .60                               # where on the shaft the fists sit, from the grip
STANCE = dict(at=(0, 0, 0), turn=(0, 0, 0), hips=(.02, .08, -.045, 2, 0, -9), waist=(2, 0, 3), chest=(4, 0, 4), head=(1, 0, 4),
              hr=(-.62, -.36, 1.54), sd=(-.28, -.56, -1.5), sn=(-.45, -1, .1), pr=(-.9, .45, -.25), pl=(.9, .45, -.2), two=(0,), hl=(.68, -.50, .90), sl=(-.62, .50, .35), ls=(HOLD_L,),
              fl=(.10, -.20, 0, 0, 20), fr=(-.12, .14, 0, 0, -32), kl=(.45, -1, 0), kr=(-.60, -1, 0), tread=(0,), lm=(0,), lp=(0, 0, 0), lt=(0, 0, 0), lg=(0,), door=(0,), glow=(1,), fire=(1,), th=(22,), tw=(0,))
plant = lambda tip, d: tuple(V(*tip) - unit(d) * (SL - HOLD_R))      # the right fist, when the tip stands at `tip`
fist = {1: GRP, -1: GRP * [-1, 1, 1]}


def solve(c):
    B = Body()
    B.turn('root')
    B.turn('body', c['turn'], c['at'])
    R0 = B.R['body']
    wd = lambda d: np.array(R0 @ Vector([float(x) for x in d]))
    B.turn('hips', c['hips'][3:], c['hips'][:3])
    B.turn('waist', c['waist'])
    B.turn('chest', c['chest'])
    H = B.R['chest'].slerp(R0, .75) @ quat(c['head'])
    B.face('neck', B.R['chest'].slerp(H, .5))
    B.face('head', H)
    B.turn('eye')
    B.s['eye'] = tuple(float(c['glow'][0]) * k for k in (1, 1, 1))
    d, n = unit(np.array(c['sd'], float)), unit(np.array(c['sn'], float))
    q = float(c['tw'][0])
    if q > 0:                                           # in the swing the spade turns about his own left-right axis: 0 = down, 90 = ahead, 180 = up
        t = math.radians(float(c['th'][0]))
        d, n = d * (1 - q) + V(0, -math.sin(t), -math.cos(t)) * q, n * (1 - q) + V(0, -math.cos(t), math.sin(t)) * q
    d, n = unit(wd(d)), wd(n)
    fr_ = B.at('body', c['hr'])
    B.place('spade', mq(basis(d, n) @ basis(V(0, -1, 0), V(1, 0, 0)).T), fr_ - d * HOLD_R)
    # the lantern: on his back, or on its way to the ground before him
    B.turn('lamp')
    w = float(c['lm'][0])
    if w > 0:
        a, b = B.at('lamp'), B.at('body', c['lp'])
        top = (a + b) / 2 + wd((.62, 0, 1.75))
        p = a * (1 - w) ** 2 + top * 2 * w * (1 - w) + b * w * w
        B.place('lamp', B.R['lamp'].slerp(R0 @ quat((0, 0, 180)) @ quat(c['lt']), float(smoothstep(w, .1, .9))), p)
    for s, q in SIDES:
        B.turn('door' + q, (0, 0, -s * 118 * float(c['door'][0])))
    B.turn('flame')
    B.s['flame'] = tuple(float(x) for x in np.array([.55, 1, .55]) * float(c['fire'][0]) + [.45, 0, .45])
    B.turn('pack')
    for s, q in reversed(SIDES):
        k = 'l' if s > 0 else 'r'
        if s < 0:
            grip, h = fr_, d
        else:
            g1, g2 = B.at('spade', SPO - V(0, float(c['ls'][0]), 0)), B.at('body', c['hl'])
            w2, w3 = float(c['two'][0]), float(c['lg'][0])
            grip, h = g1 * w2 + g2 * (1 - w2), unit(d * w2 + wd(c['sl']) * (1 - w2))
            if w3 > 0:
                grip, h = grip * (1 - w3) + B.at('lamp', RING + (0, 0, .07)) * w3, unit(h * (1 - w3) + wd((0, -1, 0)) * w3)
        P = B.at('chest', m.bones['arm1' + q][0])
        dd = B.R['chest'].inverted() @ Vector(grip - P)
        B.turn('clav' + q, (0, -s * float(np.clip(dd.z * 14, -8, 26)), -s * float(np.clip(-dd.y * 16, -12, 22))))
        T = np.array(grip)
        for it in range(5):
            B.reach('arm1' + q, 'arm2' + q, 'hand' + q, T, wd(c['p' + k]), (0, 0, 1), s)
            f = np.array(B.R['arm2' + q] @ Vector((s, 0, 0)))
            kn = unit(f - h * (f @ h) * .85)
            B.face('hand' + q, mq(basis(h, kn) @ basis(V(0, -1, 0), V(s, 0, 0)).T))
            T = T + (grip - B.at('hand' + q, fist[s])) * .9
        x, y, z, pitch, yaw = c['f' + k]
        F = R0 @ quat((pitch, 0, yaw))
        toe = V(.28 * s, -.075, 0)
        base = B.at('body', toe + V(x, y, z))
        t_ = float(c['tread'][0])
        if s < 0 and t_ > 0:
            base = base * (1 - t_) + (B.at('spade', TREAD) + (0, -.02, .015)) * t_
        B.reach('leg1' + q, 'leg2' + q, 'foot' + q, base + np.array(F @ Vector(m.bones['foot' + q][0] - toe)), wd(c['k' + k]), (1, 0, 0), -1)
        B.face('foot' + q, F)
        t = np.array(B.q['leg1' + q] @ Vector(m.bones['leg2' + q][0] - m.bones['leg1' + q][0]))
        fw, ou = math.degrees(math.atan2(-t[1], -t[2])) - 21, math.degrees(math.atan2(s * t[0], -t[2])) - 8
        c['_fw' + k] = fw
        c['cf' + q] = np.array([[-max(fw + 6, -6) * .95, -s * max(ou, 0) * .60, 0], [max(fw, 0) * .55, 0, 0]])
        c['cs' + q] = np.array([[-fw * .38, -s * (max(ou, 0) * .85 + 3), 0], [0, 0, 0]])
        c['cb' + q] = np.array([[max(-fw, 0) * .60, -s * max(ou, 0) * .30, 0], [0, 0, 0]])
    f = max(c['_fwl'], c['_fwr'])
    c['ap'] = np.array([[-max(f, -6) * .66, 0, 0], [max(f, 0) * .40, 0, 0]])
    return B


chains = {k + q: Chain([k + '1' + q, k + '2' + q], 'hips', (1, .34, .15), 3, .86, 3, .06, 45, i * .9 + (q == '.R') * .5) for i, k in enumerate(COAT) for q in ('.L', '.R')}
chains['ap'] = Chain(APB, 'hips', (1, .40, .20), 3, .86, 2, .06, 45)
IDLE = 90


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, up = math.sin(w), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.012 * s, 0, -.022 * up, .8 * up, 0, .8 * s)
    c['chest'] = c['chest'] + (-3.0 * up, .8 * s, .8 * s)
    c['head'] = c['head'] + (2.0 * math.sin(w - .6), 3 * s, 8 * math.sin(w - .3))
    c['glow'] = np.array((1.0 + .16 * math.sin(2 * w - .6),))
    c['fire'] = np.array((1 + .10 * math.sin(3 * w) + .07 * math.sin(5 * w + 1),))
    return c


def burn(f, c):
    c['fire'] = c['fire'] + .10 * math.sin(f * .9) + .06 * math.sin(f * 1.7 + 1)
    return c


idle = bake(solve, controls(STANCE, {}, IDLE, breathe), IDLE, chains, True)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in ST.q})

# ================================================================ earth, dust and cold fire
EA0, EA1 = '#2f2621', '#766355'
earth = paint('skin', EA0, EA1, a=-.6, b=.9)


def slab(sx, sy, sz, seed, turf=True, seg=20, n=11):
    """A broken piece of ground: rounded corners, layers at its sides, paler turf on top."""
    g = ball((1, 1, 1), seg, n)
    p = g.v
    p = np.sign(p) * np.abs(p) ** V(.52, .52, .46)
    w = 1 + .10 * np.sin(3.1 * p[:, 0] + seed) * np.cos(2.3 * p[:, 1] + 1.7 * seed) + .06 * np.sin(5 * p[:, 1] + 2 * seed)
    p = p * np.stack([w, w[::-1] * 0 + w, 1 + .10 * np.sin(4 * p[:, 0] + seed)], 1) * [1 - .0, 1, 1]
    p[:, :2] *= (1 - .22 * np.clip(-p[:, 2], 0, 1))[:, None]
    g.v = p * [sx, sy, sz]
    g = earth(g)[0]
    z = p[:, 2]
    g.tint('#998471', (np.abs(np.sin(z * 5.2 + .8 * np.sin(3 * p[:, 0]))) > .86) * (np.abs(z) < .8) * .55)
    if turf:
        g.tint('#8d9a94', smoothstep(z, .60, .86) * .9)
    return g


def wisp(r, span, h, lean, seed, al, lo='#7d6450', hi='#e6dac8'):
    """A thin torn sheet of dust that stands on the ground in an arc about the origin and curls outwards; clear at every edge."""
    nu, nv = 16, 7
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    q = span * (u - .5)
    w = h * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1)) ** .8 * (1 + .22 * np.sin(7 * u + seed))
    R = r + lean * w * v ** 1.6 + .05 * np.sin(5 * u + 2 * seed)
    P = np.stack([R * np.cos(q), R * np.sin(q), w * (v + .10 * np.sin(np.pi * v)) - .10], -1).reshape(-1, 3)
    comb = .5 + .5 * np.sin(u * 23 + 5 * v + 2.4 * np.sin(4 * v + seed))
    A = np.sin(np.pi * np.clip(.10 + .90 * v, 0, 1)) ** .9 * np.sin(np.pi * u) ** .7 * (1 - (1 - comb) * np.clip(v * 1.25, 0, 1) ** 1.3) * al
    g = Geo(P, [(a_ * nv + b_, a_ * nv + nv + b_, a_ * nv + nv + 1 + b_, a_ * nv + 1 + b_) for a_ in range(nu - 1) for b_ in range(nv - 1)], sharp=180)
    g.col[:, :3], g.col[:, 3], g.mat = mix(lo, hi, np.clip(.15 + .85 * v, 0, 1).ravel()), np.clip(A, 0, 1).ravel(), 'fx'
    return g


def cold(w, h, seed, al=.80, n=12, k=9):
    """A see-through cold flame, two crossed sheets that sway to a soft point."""
    out = []
    for j in range(2):
        t, x = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k), indexing='ij')
        wd_ = w * (np.sin(np.pi * np.clip(.16 + .84 * t, 0, 1)) ** .8) * (1 - .35 * t)
        mid_ = .16 * w * 2 * np.sin(4.4 * t + seed + j) * t
        P = np.stack([mid_ + wd_ * x, .05 * np.sin(5 * t + seed) + 0 * x, h * (1 - .16 * j) * t * (1 - .10 * x * x)], -1).reshape(-1, 3)
        a_ = al * (1 - np.abs(x) ** 2.4) * np.clip(t * 9 + .2, 0, 1) * (1 - t ** 3) * (.72 + .28 * np.cos(3 * x + 7 * t + seed))
        g = fxgeo(P, [(a * k + b, a * k + k + b, a * k + k + 1 + b, a * k + b + 1) for a in range(n - 1) for b in range(k - 1)], '#ffffff', np.clip(a_, 0, 1).ravel())
        c = np.array([rgb(q) for q in (PALE, '#9ff5d6', MINT, '#2fb893')])
        f_ = np.clip(t * .9 + .25 * np.abs(x), 0, 1).ravel()
        g.col[:, :3] = np.stack([np.interp(f_, np.linspace(0, 1, 4), c[:, i]) for i in range(3)], 1)
        out.append(g.rot(0, 0, 25 + 80 * j if j else -12))
    return out


a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
fxb('fx_dustring', (0, 0, .035))
for R, w, sd, al in ((.92, .46, 0, .80), (.62, .30, 2, .55)):
    k = .5 + .5 * np.sin(9 * a + sd) * np.sin(5 * a + 1.3 * sd + .6)
    d_ = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    m.add(ribbon(V(0, 0, .035 + .01 * sd) + d_ * (R - w * (.6 + .4 * k))[:, None], d_ * (w * (.75 + .5 * k))[:, None], ['#7a614e', '#c9b69f', '#efe5d6', '#c9b69f'],
                 [0 * a, al * (.35 + .5 * k), al * (.45 + .55 * k), 0 * a], (0, .45, .78, 1), closed=True), 'fx_dustring')


def ground_ring(keys, f0, k, at):
    for df, sc in ((0, 0), (2, .75), (5, 1.25), (9, 1.62), (12, 1.8), (13, 0)):
        keys[f0 + df]['fx_dustring'] = dict(scale=HIDDEN if not sc else (sc * k, 1, sc * k), loc=tuple(V(*at)), rot=(0, 0, 5 * df))


dust = []
for i in range(6):
    n = fxb(f'fx_dust{i}', (0, 0, .16))
    for r, span, h, lean, al in ((.44, 2.5, .62, .85, .92), (.26, 2.1, .44, .55, .80)):
        m.add(wisp(r, span, h * (1, .82, .92)[i % 3], lean, i * 1.7 + r * 9, al).move(-.30, 0, .16), n)
    dust.append(n)


def puff(keys, i, f0, at, dir_, k=1.0, go=.7, ln=13):
    """One torn sheet runs from `at` along dir_ (degrees), stands up and sinks away."""
    d_ = V(math.cos(math.radians(dir_)), math.sin(math.radians(dir_)), 0)
    for t, x, sc, h in ((0, .0, 0, 1), (.15, .30, 1, 1.15), (.40, .65, 1.25, 1), (.72, .95, 1.5, .55), (.94, 1.1, 1.6, .16), (1, 1.12, 0, 1)):
        f = f0 + int(round(t * ln))
        keys[f][dust[i]] = dict(loc=tuple(V(*at) + d_ * go * x), scale=(sc * k, sc * h * k, sc * k) if sc else HIDDEN, rot=(0, 0, dir_ + 12 * t * (1 if i % 2 else -1)))


clods = []
for i in range(9):
    n = fxb(f'fx_clod{i}', (0, 0, .5))
    s_ = (.115, .085, .10)[i % 3]
    put(n, slab(s_ * 1.2, s_, s_ * .72, i * 2.1, i % 3 == 0, 10, 7).move(0, 0, .5))
    clods.append(n)


def throw(keys, i, f0, p, v_, ln=14, k=1.0, g_=9.0):
    """A clod flies from p with velocity v_ (metres a second) and falls."""
    for j in range(0, ln + 1, 2):
        t = j / 30
        q = V(*p) + V(*v_) * t - V(0, 0, .5 * g_ * t * t)
        keys[f0 + j][clods[i]] = dict(loc=tuple(q - V(0, 0, .5)), scale=HIDDEN if j in (0, ln) else k, rot=(j * 22, j * 13 * (1 if i % 2 else -1), 0))


# the furrow: pairs of slabs that break up and fall apart to both sides, cold light in the crack
slabs = []
SLB = [(-1.45, .30, .50, .40), (-1.95, .34, .56, .48), (-2.50, .37, .62, .54), (-3.08, .42, .70, .62), (-3.70, .50, .80, .76)]
for i, (y, w, l_, h) in enumerate(SLB):
    for s in (1, -1):
        n = fxb(f'fx_slab{i}{"LR"[s < 0]}', (s * .12, y + s * .10, 0))
        put(n, slab(w, l_ * .62, .15 + .02 * i, i * 1.3 + s).move(s * (.12 + w * .92), y + s * .10, -.02))
        slabs.append((n, i, s))
fxb('fx_rift', (0, -.95, .03), up=(0, 0, .2))
q = np.linspace(0, 1, 44)
w = (.16 + .20 * q) * np.sin(np.pi * np.clip(.06 + .92 * q, 0, 1)) ** .55 * (1 + .25 * np.sin(31 * q) * np.cos(13 * q))
x = .07 * np.sin(17 * q) + .05 * np.sin(29 * q + 1)
P = np.stack([x - w, -.95 - 3.25 * q, 0 * q + .03], 1)
m.add(ribbon(P, np.stack([2 * w, 0 * w, 0 * w], 1), ['#17332b', MINT, PALE, MINT, '#17332b'], [0 * q, .85 + 0 * q, 1 + 0 * q, .85 + 0 * q, 0 * q], (0, .22, .5, .78, 1)), 'fx_rift')
fxb('fx_riftlight', (0, -.95, .03), up=(0, 0, .2))      # and a low torn veil of light over it
t, u = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 6), indexing='ij')
hh = (.35 + .55 * t) * (.70 + .30 * np.sin(27 * t) * np.cos(11 * t)) * np.sin(np.pi * np.clip(.05 + .92 * t, 0, 1)) ** .5
P = np.stack([.07 * np.sin(17 * t) + .05 * np.sin(29 * t + 1) + .10 * u * np.sin(15 * t), -.95 - 3.25 * t, .03 + hh * u], -1).reshape(-1, 3)
m.add(fxgeo(P, [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + j + 1) for i in range(39) for j in range(5)], [('#dcfff2', '#aef7dd', MINT, MINT, '#2fb893', '#2fb893')[j % 6] for j in range(240)], (.62 * (1 - u) ** 1.2 * (.7 + .3 * np.sin(40 * t))).ravel()), 'fx_riftlight')

# ================================================================ attack: spade in, foot on it, heave; the ground opens towards the rival; full swing
L = 76
PV = V(-.10, -.98, 0)                                   # where the spade goes in
dig = lambda th, deep: tuple(PV - V(0, -math.sin(math.radians(th)), -math.cos(math.radians(th))) * (SL - HOLD_R - deep))
FL_, FR_ = (.14, -.10, 0, 0, 22), (-.16, .16, 0, 0, -34)
K = {
    6: dict(hips=(.02, .06, -.04, 0, 0, -4), waist=(-2, 0, 0), chest=(-4, 0, -2), head=(8, 0, 2), hr=(-.16, -.62, 2.02), th=(16,), tw=(1,), two=(1,), pr=(-.9, .2, -.1), pl=(.9, .2, -.1)),
    8: dict(hr=(-.12, -.64, 2.06), th=(14,), tw=(1,), two=(1,), hips=(.02, .06, -.03, -1, 0, -4)),
    12: dict(hips=(.04, -.04, -.20, 12, 0, 0), waist=(6, 0, 0), chest=(6, 0, 2), head=(2, 0, 0), hr=dig(16, .26), th=(16,), tw=(1,), fr=FR_, tread=(0,), kr=(-.6, -1, 0)),
    17: dict(hips=(.10, -.10, -.10, 8, 0, 2), waist=(4, 0, 0), chest=(4, 0, 2), hr=dig(16, .28), th=(16,), tw=(1,), tread=(1,), fr=FR_, kr=(-.25, -1, .3)),
    21: dict(hips=(.04, -.20, -.18, 14, 0, 0), waist=(8, 0, 0), chest=(8, 0, 0), head=(-6, 0, 0), hr=dig(18, .52), th=(18,), tw=(1,), tread=(1,), fr=FR_, kr=(-.25, -1, .3)),
    24: dict(hips=(.04, .06, -.22, 4, 0, 0), waist=(0, 0, 0), chest=(-4, 0, 0), head=(4, 0, 0), hr=dig(44, .50), th=(44,), tw=(1,), tread=(0,), fr=(-.18, .30, .10, 0, -34)),
    28: dict(at=(0, 0, 0), hips=(.04, .16, -.24, -6, 0, -4), waist=(-6, 0, -4), chest=(-10, 0, -4), head=(12, 0, 2), hr=(-.16, -.62, .98), th=(88,), tw=(1,), fr=(-.20, .36, 0, 0, -36)),
    35: dict(at=(0, -.20, 0), hips=(0, .14, -.06, -8, 0, -16), waist=(-8, 0, -8), chest=(-12, 0, -10), head=(16, 0, 8), hr=(-.42, -.60, 2.22), th=(208,), tw=(1,), fl=(.14, -.16, .10, -6, 20)),
    37: dict(at=(0, -.46, 0), hips=(0, .06, -.08, -2, 0, -10), waist=(-4, 0, -4), chest=(-6, 0, -6), head=(10, 0, 4), hr=(-.34, -.72, 2.26), th=(190,), tw=(1,)),
    40: dict(at=(0, -.98, 0), hips=(0, -.12, -.24, 18, 0, 8), waist=(12, 0, 4), chest=(14, 0, 6), head=(-16, 0, 0), hr=(-.08, -1.08, 1.46), th=(86,), tw=(1,), fl=(.14, -.46, 0, 0, 16), fr=(-.20, .80, 0, 14, -38)),
    43: dict(at=(0, -1.0, 0), hips=(0, -.14, -.36, 22, 0, 10), waist=(14, 0, 4), chest=(16, 0, 6), head=(-22, 0, 0), hr=(-.04, -1.04, 1.24), th=(77,), tw=(1,), fl=(.14, -.46, 0, 0, 16), fr=(-.20, .80, 0, 14, -38)),
    54: dict(at=(0, -1.0, 0), hips=(0, -.12, -.33, 20, 0, 8), waist=(12, 0, 4), chest=(14, 0, 6), head=(-20, 0, 0), hr=(-.06, -1.02, 1.26), th=(78,), tw=(1,), two=(1,), pr=(-.9, .2, -.1), pl=(.9, .2, -.1), fl=(.14, -.46, 0, 0, 16), fr=(-.20, .80, 0, 14, -38)),
    63: dict(at=(0, -.55, 0), hips=(0, .02, -.14, 6, 0, -2), waist=(2, 0, 0), chest=(2, 0, 2), head=(0, 0, 2), hr=(-.50, -.66, 1.56), th=(40,), tw=(.5,), two=(0,)),
    70: dict(at=(0, -.12, 0), hr=(-.66, -.40, 1.66), tw=(0,), th=(22,), hips=(.02, .08, -.06, 2, 0, -8)),
}


def stepping(f, c):
    """While the body travels, the planted feet stay where they are on the ground."""
    y = c['at'][1]
    if 35 <= f <= 40:
        c['fl'] = c['fl'] + (0, 0, .26 * math.sin(math.pi * float(smoothstep(f, 34, 40))), 0, 0)
    if 28 <= f <= 54:
        c['fr'][1] = max(c['fr'][1], .36 - y - .55 * float(smoothstep(f, 37, 41)))
    if 54 < f < 76:
        lift = lambda a_, b_: .20 * math.sin(math.pi * np.clip((f - a_) / (b_ - a_), 0, 1))
        world = lambda w0, w1, a_, b_: w0 + (w1 - w0) * float(smoothstep(f, a_, b_)) - y
        c['fr'][1], c['fr'][2] = world(-.19, .14, 56, 64), lift(56, 64)
        c['fl'][1], c['fl'][2] = world(-1.46, -.20, 62, 72), lift(62, 72)
    return burn(f, c)


att = bake(solve, controls(STANCE, K, L, stepping), L, chains)
keys = keys_of(att, range(0, L + 1), ST)
# the trail of the blade, taken from the swing itself
fr = np.linspace(35.4, 40.6, 34)
_k = np.arange(33, 44)
tipat = lambda y, f: cubic(_k.astype(float), np.array([att[i].at('spade', SPO - V(0, y, 0)) for i in _k]))(np.array([f]))[0]
T0, T1 = np.array([tipat(SL + .02, f) for f in fr]), np.array([tipat(BL0 - .05, f) for f in fr])
for j, (lo, hi) in enumerate(((0, .62), (.38, 1))):     # the older half fades first
    n = fxb(f'fx_trail{j}', (0, -1.5, 1.5))
    s_ = np.linspace(0, 1, 34)
    sel = (s_ >= lo) & (s_ <= hi)
    t = (s_[sel] - lo) / (hi - lo)
    al = np.sin(np.pi * np.clip(t * .88 + .02, 0, 1)) ** .8 * (.55 + .35 * j)
    m.add(ribbon(T1[sel], (T0 - T1)[sel], ['#9fb0c4', '#d8e2ee', '#ffffff', '#ffffff'], [0 * al, .30 * al, .85 * al, .25 * al], (0, .45, .90, 1)), n)
for n, (a_, b_) in (('fx_trail0', (36, 41)), ('fx_trail1', (39, 45))):
    keys[a_][n] = keys[b_][n] = dict(scale=HIDDEN)
    for f in range(a_ + 1, b_):
        keys[f][n] = dict(scale=1)
for n, i, s in slabs:                                   # up in a line, apart, and back into the ground
    f0, up = 23 + int(round(i * 2.6)), 34 + 14 * i / 4
    up = [33, 34, 36, 50, 54][i]
    tilt = (38, 42, 46, 50, 56)[i]
    for f, z, t_, sc in ((f0, -.40, 0, 0), (f0 + 1, -.30, 10, 1), (f0 + 3, .16, tilt * 1.15, 1), (f0 + 5, .05, tilt * .92, 1), (f0 + 7, .07, tilt, 1), (max(up, f0 + 8), .07, tilt, 1), (max(up, f0 + 8) + 5, -.45, tilt * .6, 1), (max(up, f0 + 8) + 6, -.5, 0, 0)):
        keys[f][n] = dict(scale=sc or HIDDEN, loc=(s * .03 * (z > 0), 0, z), rot=(4 * s, -s * t_, 0))
for f, k, h in ((23, 0, 0), (25, .25, .8), (29, .52, 1), (33, .82, 1.1), (36, 1, 1.25), (40, 1, 1), (45, 1, 1.05), (50, 1, .7), (54, 1, .2), (55, 0, 0)):
    keys[f]['fx_riftlight'] = dict(scale=(1, max(h, .02), max(k, .02)) if k else HIDDEN)
for f, k in ((22, 0), (23, .10), (27, .38), (31, .66), (35, 1), (50, 1), (56, .9), (58, 0)):
    keys[f]['fx_rift'] = dict(scale=(1 if f < 56 else .1, 1, max(k, .02)) if k else HIDDEN)
ground_ring(keys, 11, .62, PV)
for i, (f0, y, dr, k) in enumerate(((23, -1.2, 10, .8), (25, -1.7, 172, .85), (28, -2.3, 8, .95), (31, -2.9, 175, 1.05), (33, -3.7, -20, 1.25), (33, -3.7, 200, 1.25))):
    puff(keys, i, f0, (.25 * (1 if math.cos(math.radians(dr)) > 0 else -1), y, 0), dr, k, .6, 15)
for i in range(9):
    f0 = (24, 25, 27, 29, 30, 32, 33, 33, 34)[i]
    y = (-1.2, -1.3, -1.9, -2.4, -2.7, -3.2, -3.6, -3.7, -3.8)[i]
    s = 1 if i % 2 else -1
    throw(keys, i, f0, (s * .15, y, .1), (s * (.9 + .25 * (i % 3)), -.6 - .3 * (i % 2), 3.6 + .5 * (i % 3)), 24 if i < 6 else 26, 1.15)
park(keys, L, lambda f: (0, 0, 1.4) if f < 38 or f > 60 else (0, -.9, 1.3))
m.clip('attack', L, keys, hit=40)

# ================================================================ defend: the lantern is set down and opened; bars, markers and cold fire
RY = -1.44
row = []
for i, (x, kind, L_, lean, dy, turn) in enumerate(((-1.52, 1, 1.18, -13, .10, 8), (-1.16, 3, 1.52, 7, -.06, 0), (-.80, 0, 1.66, -5, .06, -8), (-.42, 2, 1.38, 9, -.05, 6),
                                                   (.44, 3, 1.74, -8, .05, 0), (.80, 1, 1.40, 6, -.07, -6), (1.18, 2, 1.62, -4, .06, 10), (1.54, 0, 1.12, 14, .0, -10))):
    n = fxb(f'fx_row{i}', (x, RY + dy, 0))
    put(n, [g_.rot(0, 0, turn).rot(0, lean, 0).move(x, RY + dy, -.04) for g_ in marker(kind, L_, .027)], slab(.13, .11, .045, i * 1.9, False, 10, 7).rot(0, 0, 40 * i).move(x, RY + dy, .015))
    row.append((n, x, i))
flames = []
for i, (x, h, w) in enumerate(((-1.34, .92, .20), (-.98, 1.28, .23), (-.61, 1.05, .22), (.62, 1.36, .24), (.99, .98, .21), (1.36, 1.14, .20), (-.24, .80, .18), (.25, .95, .18))):
    n = fxb(f'fx_cold{i}', (x, RY + .06, .02), up=(0, 0, .3))
    for g_ in cold(w, h * 1.12, i * 1.9):
        m.add(g_.move(x, RY + .06, .02), n)
    flames.append((n, x))
L = 62
REACH = dict(hl=(.62, -.10, 2.2), lg=(1,), pl=(.9, .3, .2))
G_ = dict(hips=(.02, .16, -.24, 6, 0, -4), waist=(5, 0, 2), chest=(5, 0, 4), head=(-4, 0, 2), hl=(.66, -.98, 1.38), pl=(.95, .2, -.1), sl=(-.6, -.2, .5), fl=(.22, -.20, 0, 0, 26), fr=(-.22, .18, 0, 0, -36), lm=(1,), lp=(0, RY + .06, 0), door=(1,), fire=(1.5,), lg=(0,))
K = {0: dict(lp=(0, RY + .06, 0)), 3: dict(hips=(.02, .06, -.06, -4, 0, 4), waist=(-2, 0, 4), chest=(-6, 0, 10), head=(8, 0, -6), lm=(0,), lp=(0, RY + .06, 0), **REACH),
     6: dict(hips=(.02, .06, -.10, 2, 0, 0), chest=(0, 0, 6), lm=(.46,), lg=(1,), lp=(0, RY + .06, 0), door=(0,)),
     9: dict(hips=(.02, .10, -.24, 12, 0, -4), waist=(8, 0, 0), chest=(10, 0, 0), lm=(1,), lg=(1,), lp=(0, RY + .06, 0), door=(0,), fire=(.8,)),
     12: {**G_, 'fire': (1.9,), 'door': (1.08,)}, 15: G_, 27: G_,
     29: {**G_, 'hips': (.02, .26, -.30, 2, 0, -4), 'chest': (0, 0, 2), 'head': (4, 0, 0), 'hl': (.64, -.84, 1.44), 'fire': (2.1,), 'door': (.7,)}, 35: G_, 45: G_,
     49: {**G_, 'hips': (.02, .08, -.24, 12, 0, 0), 'waist': (8, 0, 0), 'chest': (9, 0, 0), 'lg': (1,), 'door': (0,), 'fire': (.9,)},
     53: dict(hips=(.02, .06, -.10, 0, 0, 2), waist=(0, 0, 3), chest=(-2, 0, 6), lm=(.46,), lg=(1,), door=(0,), lp=(0, RY + .06, 0)),
     56: dict(hips=(.02, .06, -.06, -3, 0, 3), chest=(-4, 0, 9), head=(6, 0, -4), lm=(0,), lp=(0, RY + .06, 0), **REACH),
     62: dict(lp=(0, RY + .06, 0))}
dfn = bake(solve, controls(STANCE, K, L, burn), L, chains)
keys = keys_of(dfn, range(0, L + 1), ST)
for n, x, i in row:                                     # from the lantern outwards
    s = 7 + int(abs(x) * 2)
    e = 45 + int((1.6 - abs(x)) * 2)
    for f, h, r_ in ((s, 0, 0), (s + 1, .35, 0), (s + 3, 1.12, -4), (s + 5, .96, 2), (s + 7, 1, 0), (27, 1, 0), (29, .97, 13 + 4 * (i % 3)), (32, 1, -5), (35, 1, 2), (38, 1, 0), (e, 1, 0), (e + 4, .30, 0), (e + 6, 0, 0)):
        keys[f][n] = dict(scale=(1, h, 1) if h else HIDDEN, rot=(r_ if f >= 29 and f < 38 else 0, 0, 0))
for j, (n, x) in enumerate(flames):
    s = 10 + int(abs(x) * 2)
    for f in range(s, 53):
        up, dn = float(smoothstep(f, s, s + 5)), 1 - float(smoothstep(f, 45, 52))
        hit_ = math.exp(-((f - 31) / 2.6) ** 2)
        h = up * dn * (1 + .10 * math.sin(f * .8 + j * 2.1) + .06 * math.sin(f * 1.5 + j) + .40 * hit_)
        keys[f][n] = dict(scale=(.6 + .4 * up * dn, max(h, .02), .6 + .4 * up * dn) if f not in (s, 52) else HIDDEN, rot=(10 * hit_, 0, 14 * math.sin(f * .14 + j)))
ground_ring(keys, 8, .8, (0, RY, 0))
for i, x in enumerate((-1.5, -.9, -.45, .45, .9, 1.5)):
    puff(keys, i, 9 + int(abs(x) * 2), (x, RY - .1, 0), -90 - 12 * (i - 2.5) * -1, .72, .5, 13)
for i in range(9):
    x = -1.5 + 3 * i / 8
    throw(keys, i, 8 + int(abs(x) * 2), (x, RY - .1, .1), (.5 * x, -.9 - .2 * (i % 3), 2.7 + .5 * (i % 2)), 18, .85)
park(keys, L, lambda f: (0, 0, 1.4))
m.clip('defend', L, keys, guard=(12, 45))
rest = keys_of(idle, range(0, IDLE + 1, 2), ST)
park(rest, IDLE, lambda f: (0, .03, 1.4))
m.clip('idle', IDLE, rest, loop=True)

# ================================================================ summon: he digs himself out
fxb('fx_grave', (0, -.05, 0), up=(0, 0, .2))            # the heap round the hole
q, u = np.meshgrid(np.linspace(0, 2 * np.pi, 44, endpoint=False), np.linspace(0, 1, 9), indexing='ij')
R = np.interp(u, np.linspace(0, 1, 9), [.70, .73, .80, .90, 1.02, 1.14, 1.26, 1.36, 1.42]) * (1 + .05 * np.sin(5 * q + 1) + .02 * np.sin(8 * q))
Z = np.interp(u, np.linspace(0, 1, 9), [-.20, .02, .13, .185, .185, .14, .08, .02, -.05]) * (1 + .26 * np.sin(3 * q + 2) + .10 * np.sin(7 * q + 3 * u))
g = Geo(np.stack([R * np.cos(q), -.05 + R * np.sin(q), Z], -1).reshape(-1, 3), [(i * 9 + j, i * 9 + j + 1, ((i + 1) % 44) * 9 + j + 1, ((i + 1) % 44) * 9 + j) for i in range(44) for j in range(8)], sharp=180)
if g.normals()[4][2] < 0:
    g.f = [q_[::-1] for q_ in g.f]
put('fx_grave', earth(g), [slab(.15, .12, .09, i, i % 2 == 0, 10, 7).move(1.0 * math.cos(1.1 * i), -.05 + 1.0 * math.sin(1.1 * i), .24) for i in range(6)])
fxb('fx_pit', (0, -.05, .015), up=(0, 0, .2))
d_ = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
m.add(ribbon(V(0, -.05, .015) + d_ * .02, d_ * .80, ['#0f1a18', '#14231f', '#2a6b58', '#17332b'], [1 + 0 * a, 1 + 0 * a, .95 + 0 * a, .2 + 0 * a], (0, .6, .86, 1), closed=True), 'fx_pit')

L = 58
DOWN = -3.05
sq = dict(at=(0, 0, DOWN), hips=(.02, .08, -.20, 6, 0, 0), waist=(4, 0, 0), chest=(-6, 0, 0), head=(-10, 0, 0), hr=(-.20, -.40, 1.55), sd=(.05, -.10, 1), sn=(0, 1, .1), two=(1,), pr=(-.9, .2, -.4), pl=(.9, .2, -.4))
toss = lambda x, z: dict(sq, hr=(-.20 + .3 * x, -.40, 1.55 + z), sd=(.05 + .75 * x, -.10, 1), chest=(-8, 0, 14 * x))
K = {0: toss(0, -.7), 3: toss(.1, .42), 5: toss(.8, .30), 8: toss(0, -.7), 11: toss(-.1, .45), 13: toss(-.8, .32), 16: toss(0, -.7), 19: toss(.1, .50), 21: toss(.7, .30),
     # hat, shoulders, one hand on the rim, then a knee over it
     25: dict(at=(0, 0, -1.55), hips=(.02, .06, -.16, 6, 0, 0), waist=(6, 0, 0), chest=(8, 0, 0), head=(16, 0, 0), hr=(-.70, -.40, 1.95), sd=(.30, -.25, 1), sn=(0, 1, .2), two=(0,), hl=(.72, -.62, 1.80), sl=(-.2, -.9, 0)),
     29: dict(at=(0, 0, -1.00), hips=(.02, .02, -.14, 12, 0, 0), waist=(8, 0, 0), chest=(10, 0, 0), head=(-4, 0, 0), hr=(-.86, -.46, 1.80), sd=(.10, -.30, 1), sn=(0, 1, .2), two=(0,), hl=(.78, -.70, 1.28), sl=(-.2, -.9, 0)),
     34: dict(at=(0, 0, -.46), hips=(.06, .02, -.22, 16, 6, 0), waist=(8, 0, 0), chest=(8, 0, 0), head=(-10, 0, 0), hr=(-.92, -.50, 1.72), sd=(-.25, -.40, 1), sn=(0, 1, .3), hl=(.76, -.72, .84), sl=(-.2, -.9, 0), fl=(.14, -.42, .52, -10, 20), fr=(-.12, .14, 0, 0, -32)),
     39: dict(at=(0, 0, -.06), hips=(.06, .04, -.12, 4, 4, -2), waist=(-2, 0, 0), chest=(-6, 0, 0), head=(6, 0, 0), hr=(-.74, -.52, 2.10), sd=(-.30, -.62, -.4), sn=(0, -1, .8), hl=(.72, -.56, 1.05), fl=(.10, -.20, .08, 0, 20), fr=(-.12, .14, .06, 0, -32)),
     42: dict(at=(0, 0, 0), hips=(.02, .06, -.04, -2, 0, -6), chest=(-6, 0, 0), hr=(-.60, -.40, 2.08), sd=(-.28, -.56, -1.5), sn=(-.45, -1, .1), head=(8, 0, 4), fl=(.10, -.20, 0, 0, 20), fr=(-.12, .14, 0, 0, -32)),
     45: dict(at=(0, 0, 0), hips=(.02, .06, -.16, 10, 0, -9), waist=(6, 0, 3), chest=(8, 0, 4), head=(-4, 0, 4), hr=(-.63, -.37, 1.45), sd=(-.28, -.56, -1.5), sn=(-.45, -1, .1), hl=(.70, -.52, .84)),
     50: dict(hips=(.02, .08, -.07, 4, 0, -9), head=(-2, 0, 4), hr=(-.62, -.36, 1.53))}
for c_ in chains.values():
    c_.floor = -9
smn = bake(solve, controls(STANCE, K, L, burn), L, chains, fresh=True)
for c_ in chains.values():
    c_.floor = .05
keys = keys_of(smn, range(0, L + 1), ST)
for f, k, h in ((0, .5, .10), (3, .62, .35), (11, .80, .65), (19, .95, .95), (24, 1, 1.05), (38, 1, 1), (46, 1.02, .75), (54, 1.05, .12), (56, 0, 0)):
    keys[f]['fx_grave'] = dict(scale=(k, h, k) if k else HIDDEN)
for f, k in ((0, .5), (3, .62), (11, .80), (19, .95), (24, 1), (36, 1), (44, .5), (46, 0)):
    keys[f]['fx_pit'] = dict(scale=(k, 1, k) if k else HIDDEN)
for j, (f0, s) in enumerate(((3, 1), (11, -1), (19, 1))):       # three spadefuls
    for i in range(3):
        throw(keys, 3 * j + i, f0, (.1 * s, -.1, .15), (s * (1.3 + .5 * i), -.7 + .6 * i, 3.9 + .55 * ((i + j) % 3)), 24, 1.5)
    for i in range(2):
        puff(keys, 2 * j + i, f0, (.35 * s, -.1 - .3 * i, .05), (0 if s > 0 else 180) - 40 * i * s, 1.0 + .1 * j, .75, 14)
puff(keys, 0, 32, (.5, -.7, 0), -50, .8, .5, 13)
puff(keys, 1, 32, (-.6, -.5, 0), 220, .8, .5, 13)
ground_ring(keys, 44, .55, (-.98, -1.0, 0))
puff(keys, 2, 44, (-.90, -1.1, 0), -100, .62, .4, 13)
puff(keys, 3, 44, (-1.1, -.9, 0), 170, .62, .4, 13)
park(keys, L, lambda f: (0, 0, 1.4) if f > 38 else (0, 0, -1.8))
m.clip('summon', L, keys, land=45)

if __name__ == '__main__':
    if '--count' in sys.argv:
        for ln, n in sorted(COUNT.items(), key=lambda q: -q[1])[:46]:
            print(f'  line {ln}: {n} triangles')
    m.finish(ao=.26, ao_dist=.22, ao_tint='#3a3a44', card=dict(clip='idle', frame=0, yaw=22, pitch=2, zoom=1.12))

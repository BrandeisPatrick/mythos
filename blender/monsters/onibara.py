"""Onibara, Masked Shogun: an ogre warlord in round indigo lacquer, with a vermilion mask, a white mane and a studded iron club.

Everything is laid on smooth surfaces: `Skin` is a cross-section swept along a curve, `Surf` any other surface; `shell` puts a
plate on them and `line_on` a raised line or a rounded band. Poses are written as controls (hips, hands, club, feet) and solved for
each frame; mane, charms and rope ends swing by themselves. His sign, a rose of five petals, returns in the pillar of fire.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *
from human import lock as hair, strand as loose      # locks with modelled strands

m = Monster('onibara', 'Onibara, Masked Shogun', deck='Shadow', role='ace', attribute='FIRE', type='Fiend', level=8,
            atk=3000, defense=2300, accent='#ff4a2a', range='melee',
            lore='Nine provinces sent him their best swordsmen, and he sent back nine boxes of folded armour. '
                 'It is said that he smiles beneath the mask as well, but nobody has been asked to confirm it.')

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
LAC0, LAC1 = '#15153e', '#4a4ea6'
SKN0, SKN1 = '#2e2f74', '#8088d8'
CLO0, CLO1 = '#100f2c', '#2d2b66'
RED0, RED1 = '#a4150e', '#ff4a26'
GOLD0, GOLD1 = '#a86410', '#ffd968'
WHI0, WHI1 = '#a9a8d6', '#fffefa'
lacquer = paint('skin', LAC0, LAC1, a=-.75, b=.95)
skin_ = paint('skin', SKN0, SKN1, a=-.8, b=.8)
cloth = paint('cloth', CLO0, CLO1)
red = paint('skin', RED0, RED1)
gold = paint('metal', GOLD0, GOLD1)
white = paint('skin', WHI0, WHI1, a=-.75, b=.45)
ivory = paint('bone', '#d9b98a', '#fff6e0', a=-.7, b=.5)
iron = paint('metal', '#23254e', '#8a90c8')
black = paint('bone', '#0a0a20', '#201e4c')
pr = ((0, .12), (.25, .9), (.55, 1), (1, .10))
SIDES = ((1, '.L'), (-1, '.R'))
flat_ring = [(u, 0) for u in range(0, 360, 30)]


def round_(S, v, w, h, tilt=0.0, **kw):
    """A rounded band right round a limb."""
    return line_on(S, [(u, v + tilt * math.cos(math.radians(u))) for u in range(0, 360, 20)], w, h, ring=True, **{**dict(base=-.015, step=.06, sides=3), **kw})


# ================================================================ skeleton (arms out to the side, legs straight down)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', (0, 0, 0), (0, 0, .4), 'root')
m.bone('hips', (0, .04, 1.50), (0, .04, 1.72), 'body')
m.bone('waist', (0, .04, 1.72), (0, .02, 2.00), 'hips')
m.bone('chest', (0, .02, 2.00), (0, .02, 2.52), 'waist')
m.bone('neck', (0, .0, 2.55), (0, -.12, 2.76), 'chest')
m.bone('head', (0, -.12, 2.76), (0, -.12, 3.20), 'neck')
SZ, SX = 2.42, .60
m.bone('clav.L', (.14, .03, 2.42), (.54, .03, SZ), 'chest')
m.bone('pad.L', (.56, .03, SZ), (.56, .03, SZ + .3), 'clav.L')
m.bone('arm1.L', (SX, .03, SZ), (1.17, .03, SZ), 'clav.L')
m.bone('arm2.L', (1.17, .03, SZ), (1.70, .03, SZ), 'arm1.L')
m.bone('hand.L', (1.70, .03, SZ), (1.92, .03, SZ), 'arm2.L')
GR = V(-1.875, .03, SZ - .085)
m.bone('club', GR, GR + (0, -.5, 0), 'hand.R')
m.chain('leg', [(.30, .04, 1.46), (.37, -.08, .82), (.37, .05, .20)], 'hips', '.L')
m.bone('foot.L', (.37, .05, .20), (.37, -.22, .06), 'leg2.L')
# skirt of six hanging plates
TAS = {'F.L': (24, .150), 'S.L': (90, .0), 'B.L': (156, .0)}
for k, (u, _) in TAS.items():
    a = math.radians(u)
    p = V(.40 * math.sin(a), .04 - .36 * math.cos(a), 1.60)
    m.bone('tas' + k, p, p + (.12 * math.sin(a), -.12 * math.cos(a), -.45), 'hips')
MH = [(0, .20, 3.02), (0, .52, 2.88), (0, .74, 2.60), (0, .84, 2.26), (0, .92, 1.92)]
mane0 = m.chain('mn', MH, 'head')
ML = [(.17, .12, 3.00), (.36, .40, 2.84), (.47, .62, 2.56), (.50, .75, 2.24), (.54, .84, 1.96)]
maneL = m.chain('ms', ML, 'head', '.L')
m.bone('knot.L', (.07, .58, 1.68), (.17, .74, 1.16), 'hips')
m.mirror_bones()
maneR = [b[:-1] + 'R' for b in maneL]

# ================================================================ body: great barrel, one smooth suit below the lacquer
TOR = Skin([0, .16, .36, .60, .82, 1], [(0, .05, 1.36), (0, .045, 1.56), (0, .03, 1.82), (0, .01, 2.16), (0, .03, 2.44), (0, .03, 2.62)],
           [(.36, .30), (.43, .37), (.41, .38), (.54, .42), (.47, .33), (.22, .20)], up=(0, -1, 0), pw=2.3)
ARM = Skin([0, .2, .46, .62, .86, 1], [(.44, .03, SZ), (.70, .03, SZ), (1.00, .03, SZ - .01), (1.19, .03, SZ), (1.50, .03, SZ), (1.74, .03, SZ)],
           [(.21, .21), (.205, .215), (.160, .170), (.150, .150), (.175, .165), (.110, .100)], up=(0, 0, 1), side=(0, -1, 0))
THI = Skin(None, [(.26, .05, 1.56), (.34, .0, 1.24), (.375, -.06, .98), (.375, -.07, .78), (.37, -.01, .62)], [(.26, .29), (.29, .32), (.27, .29), (.215, .22), (.15, .15)], up=(0, -1, 0))
SHI = Skin([0, .35, .75, 1], [(.37, -.06, .84), (.37, .0, .62), (.37, .05, .34), (.37, .05, .14)], [(.165, .175), (.165, .175), (.125, .130), (.120, .125)], up=(0, -1, 0))
g = ball((.16, .16, .15), 20, 12).move(.40, .03, 2.44)
suit = fuse([TOR.body(36, 30), *[q for t in (THI,) for g_ in [t.body(28, 18)] for q in (g_, g_.mirrored())], g, g.mirrored()], voxel=.075, smooth=4, tris=99999)
put(None, cloth(suit), bones=['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R'], power=6)
put(None, skin_(ARM.body(18, 12)), bones=['clav.L', 'arm1.L', 'arm2.L'], power=8, mirror=True)

# hands: closed round the grip, which runs along Y; X is measured on the left hand
hand = [ball((.125, .135, .085), 22, 12).move(1.815, .03, SZ)]
gx = -GR[0]
for i in range(4):
    y = .03 + (i - 1.5) * .072
    hand.append(rope([(gx, y, SZ + .025), (gx + .090, y, SZ - .012), (gx + .108, y, SZ - .092), (gx + .045, y, SZ - .165), (gx - .030, y, SZ - .150)], .044 if i in (1, 2) else .040, 8, .058))
hand.append(rope([(gx - .125, -.075, SZ - .025), (gx - .070, -.135, SZ - .080), (gx + .025, -.140, SZ - .150), (gx + .070, -.095, SZ - .170)], .046, 10, .045))
put('hand.L', skin_(hand), mirror=True)
put('hand.L', skin_(ball((.062, .120, .062), 14, 8).move(gx, .03, SZ - .078)))     # the left fist is closed
for i in range(4):
    y = .03 + (i - 1.5) * .072
    put('hand.L', gold(shell(Surf(lambda u, v, y=y: np.stack(np.broadcast_arrays(gx + .036 + np.asarray(u, float), y + np.asarray(v, float), SZ + .047 - .9 * np.asarray(u, float) ** 2 * 6 - 6 * np.asarray(v, float) ** 2), -1), out=lambda P, u, v: np.broadcast_to(V(0, 0, 1), P.shape)),
                          [(-.045, -.028), (.040, -.024), (.040, .024), (-.045, .028)], t=.012, base=-.012, r=.02, step=.05, inner=2, edge=.005)), mirror=True)

# feet: broad, three toes with golden claws, straw-white cords
ft = [ball((.150, .200, .105), 24, 12).move(.37, -.06, .105), ball((.12, .12, .12), 18, 10).move(.37, .07, .16)]
for d in (-1, 0, 1):
    ft.append(ball((.062, .115, .072), 16, 10).move(.37 + d * .098, -.265 + abs(d) * .035, .072))
ft = fuse([SHI.body(20, 8, .60, 1), *ft], voxel=.040, smooth=3, tris=99999)
put(None, skin_(ft), bones=['leg2.L', 'foot.L'], power=8, mirror=True)
for d in (-1, 0, 1):
    x, y = .37 + d * .098, -.345 + abs(d) * .035
    put('foot.L', gold(rope([(x, y, .085), (x + d * .004, y - .060, .065), (x + d * .008, y - .105, .020)], [.036, .030, .006], 10, .03)), mirror=True)

# ================================================================ cuirass: rows of round lames, laced in vermilion
for i in range(4):
    v = .225 + .092 * i
    put(None if i in (1, 2) else ('hips' if i == 0 else 'chest'), lacquer(round_(TOR, v, .165, .070 - .004 * i, sides=5, step=.07)), **(dict(bones=['hips', 'waist', 'chest'], power=5) if i in (1, 2) else {}))
    if i:
        b = dict(bones=['hips', 'waist', 'chest'], power=5)
        put(None, gold(round_(TOR, v - .046, .026, .050, step=.08)), **b)
for u in range(20, 360, 40):
    put(None, red([line_on(TOR, [(u + q * 4.2, .265), (u + q * 4.2, .36), (u + q * 4.2, .46)], .034, .030, lift=.052, base=-.03, step=.05) for q in (-1, 1)]), bones=['hips', 'waist', 'chest'], power=5)
# breast: one smooth plate on each side of the middle, and a broad back plate
for q in (1,):
    g, tr = shell(TOR, [(4, .575), (4, .845), (22, .895), (50, .86), (66, .72), (60, .585), (30, .548)], t=.060, base=-.03, r=.07, step=.06, inner=5, crown=.045, edge=.022, trim=.03, trim_w=.040)
    put('chest', lacquer(g), gold(tr), mirror=True)
g, tr = shell(TOR, [(118, .60), (112, .76), (130, .88), (180, .915), (230, .88), (248, .76), (242, .60), (180, .555)], t=.060, base=-.03, r=.10, step=.07, inner=6, crown=.05, edge=.022, trim=.03, trim_w=.040)
put('chest', lacquer(g), gold(tr))
for q in (1,):        # sides
    g = shell(TOR, [(70, .60), (72, .72), (106, .74), (110, .60), (90, .555)], t=.040, base=-.03, r=.05, step=.06, inner=4, crown=.02, edge=.02)
    put('chest', lacquer(g), mirror=True)


def rose(S, u0, v0, R, lift=0.0, mats=(gold, red, gold), five=5, turn=90):
    """His sign: five round petals about a button. Laid on any surface, sizes in metres."""
    lu, lv = [float(x) for x in S.scale_at(np.array(float(u0)), np.array(float(v0)))]
    T = Surf(lambda a, b: S.at(u0 + np.asarray(a, float) / lu, v0 + np.asarray(b, float) / lv, lift), out=S.out if not isinstance(S, Skin) else (lambda P, a, b: P - S.c(v0 + np.asarray(b, float) / lv)), eps=.01)
    out = mats[1](shell(T, [(R * 1.12 * math.cos(q), R * 1.12 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 14, endpoint=False)], t=.016, base=-.03, flow=True, step=R * .30, inner=2, edge=.010))
    for i in range(five):
        a = math.radians(turn + 72 * i)
        d, e = V(math.cos(a), math.sin(a)), V(-math.sin(a), math.cos(a))
        o = [d * R * x + e * R * y for x, y in ((.22, 0), (.42, .27), (.72, .38), (.96, .20), (.90, 0), (.96, -.20), (.72, -.38), (.42, -.27))]
        out += mats[0](shell(T, o, t=.034, base=-.01, flow=True, step=R * .24, inner=2, edge=.010, crown=.012))
    out += mats[2](shell(T, [(R * .24 * math.cos(q), R * .24 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)], t=.052, base=0, flow=True, step=R * .14, inner=2, edge=.012, crown=.01))
    return out


put('chest', gold(ball((.072, .045, .072), 20, 12).move(0, -.440, 2.16)), red(ball((.045, .035, .045), 16, 10).move(0, -.478, 2.16)))

# ================================================================ shoulders: four round lames over one another, the sign on top
PD = Skin([-.2, 0, .5, 1, 1.2], [(.30, .03, 2.50), (.42, .03, 2.47), (.72, .03, 2.43), (1.02, .03, 2.38), (1.14, .03, 2.36)], [(.38, .36), (.40, .37), (.37, .33), (.31, .27), (.29, .25)], up=(.12, 0, 1), side=(0, -1, 0), pw=2.35)
for i, (v0, v1, h) in enumerate(((.80, 1.08, .0), (.55, .87, .028), (.29, .62, .056), (-.06, .37, .084))):
    g, tr = shell(PD, [(-96, v0 + .03), (-48, v0), (48, v0), (96, v0 + .03), (104, v1 - .07), (52, v1), (0, v1 + .03), (-52, v1), (-104, v1 - .07)], t=h + .040, base=h - .02, r=.06, step=.10, inner=5, edge=.020,
                  crown=.012, centre=(0, (v0 + v1) / 2), trim=.024, trim_w=.036)
    put('pad.L', lacquer(g), gold(tr), mirror=True)
    if i < 3:
        put('pad.L', red([line_on(PD, [(u + q * 5, v1 - .085), (u + q * 5, v0 + .10)], .034, .026, lift=h + .045, base=-.02, step=.09, sides=1) for u in (-66, -30, 30, 66) for q in (-1, 1)]), mirror=True)
put('pad.L', rose(PD, 0, .165, .150, .130, turn=0), mirror=True)
put('pad.L', red(rope([PD.at(np.array(u), np.array(-.06), .10) for u in np.linspace(-92, 92, 9)], .034, 10, .07, lobes=3, twist=4)), mirror=True)

# ================================================================ forearms and shins
FA = Skin([0, .3, .8, 1], [(1.22, .03, SZ), (1.38, .03, SZ), (1.64, .03, SZ), (1.72, .03, SZ)], [(.172, .170), (.200, .190), (.150, .140), (.140, .128)], up=(0, 0, 1), side=(0, -1, 0), pw=2.2)
put('arm2.L', lacquer(FA.body(24, 6, .0, 1, dome=(.35, .35))), gold(round_(FA, .02, .055, .030)), gold(round_(FA, .97, .050, .028)), mirror=True)
g, tr = shell(FA, [(-62, .16), (0, .08), (62, .16), (68, .52), (52, .86), (0, .93), (-52, .86), (-68, .52)], t=.042, base=-.01, r=.05, step=.055, inner=4, crown=.025, edge=.016, trim=.024, trim_w=.032)
put('arm2.L', lacquer(g), gold(tr), mirror=True)
put('arm2.L', red([line_on(FA, [(u, .30), (0, .42), (-u, .30)] if False else [(-40, v), (0, v + .06), (40, v)], .036, .026, lift=.052, base=-.02, step=.05, ends=(.3, .3)) for v in (.36, .56) for u in (40,)]), mirror=True)
put('arm1.L', red(round_(ARM, .60, .070, .034)), mirror=True)
g = SHI.body(22, 7, .05, .72, h=.022, dome=(.3, .3))
put('leg2.L', lacquer(g), gold(round_(SHI, .72, .055, .050)), mirror=True)
g, tr = shell(SHI, [(-64, .20), (0, .13), (64, .20), (66, .46), (0, .70), (-66, .46)], t=.066, base=.0, r=.05, step=.055, inner=4, crown=.025, edge=.016, trim=.045, trim_w=.032)
put('leg2.L', lacquer(g), gold(tr), mirror=True)
put('leg2.L', red(round_(SHI, .93, .055, .034)), mirror=True)
g, tr = shell(THI, [(-50, .62), (0, .56), (50, .62), (54, .78), (0, .90), (-54, .78)], t=.045, base=-.02, r=.08, step=.06, inner=5, crown=.05, edge=.018, trim=.024, trim_w=.032)
put('leg1.L', lacquer(g), gold(tr), mirror=True)
put('leg1.L', gold(ball((.050, .034, .050), 16, 10).aim(THI.at(np.array(0.), np.array(.735), .10), (0, 0, 1))), mirror=True)

# ================================================================ skirt of plates, and the wrestler's white rope with folded paper
SK = Skin([-.1, 0, .5, 1, 1.15], [(0, .04, 1.68), (0, .04, 1.62), (0, .04, 1.32), (0, .04, 1.06), (0, .04, .982)], [(.44, .39), (.47, .42), (.60, .54), (.68, .62), (.70, .64)], up=(0, -1, 0), pw=2.15)
for k, (u, _) in TAS.items():
    w = 25 if k[0] != 'S' else 30
    for i, (v0, v1) in enumerate(((.62, 1.02), (.32, .72), (.02, .42))):
        s0, s1 = 1 + .06 * (2 - i), 1 + .06 * (3 - i)
        g, tr = shell(SK, [(u - w * s0, v0), (u + w * s0, v0), (u + w * s1, v1 - .03), (u, v1 + .015), (u - w * s1, v1 - .03)], t=.030 + .024 * i, base=.006 + .024 * i, r=.05, step=.125, inner=2, edge=.016, crown=.012,
                      trim=.020 + .024 * i, trim_w=.030)
        put('tas' + k, lacquer(g), gold(tr), mirror=True)
        if i:
            put('tas' + k, red([line_on(SK, [(u + d * w * .55 + q * 2.6, v1 - .13), (u + d * w * .55 + q * 2.6, v1 + .06)], .030, .024, lift=.028 + .024 * i, base=-.02, step=.09, sides=1) for d in (-1, 1) for q in (-1, 1)]), mirror=True)
a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
put('hips', white(rope([(.560 * math.cos(q), .045 + .515 * math.sin(q), 1.715 + .03 * math.sin(q)) for q in a], .086, 16, .055, True, twist=1.4, lobes=3, depth=.15)))
put('hips', white(ball((.115, .080, .105), 22, 12).move(0, .585, 1.74)))
for s in (1, -1):
    put('hips', white(rope([(s * .02, .58, 1.75), (s * .16, .63, 1.86), (s * .30, .63, 1.82), (s * .25, .62, 1.72), (s * .06, .58, 1.73)], .050, 14, .045, lobes=3, twist=3, depth=.13)))
put('knot.L', white(rope([(.06, .59, 1.68), (.12, .70, 1.46), (.16, .74, 1.24)], [.050, .054, .062], 14, .045, lobes=3, twist=3, depth=.13)), gold(ring(.058, .018, 20, 8, sharp=180).aim((.157, .736, 1.28), (.15, .10, -1))), mirror=True)


def zigzag(c, w, h, d):
    """A folded paper streamer: slanting steps whose edges meet, one clean lightning line."""
    n, out = 3, []
    S = Surf(lambda u, v: np.stack(np.broadcast_arrays(c[0] + np.asarray(u, float), c[1] + .40 * np.asarray(v, float), c[2] + np.asarray(v, float)), -1), out=lambda P, u, v: np.broadcast_to(V(0, -1, .4), P.shape))
    for i in range(n):
        x0, x1 = (-.26 * w, .26 * w) if i % 2 else (.26 * w, -.26 * w)
        z0, z1 = -h * i / n, -h * (i + 1) / n
        out.append(shell(S, [(x0 - w / 2, z0 + .012), (x0 + w / 2, z0 + .012), (x1 + w / 2, z1 - .004), (x1 - w / 2, z1 - .004)], t=.012 + .006 * (i % 2), base=-.010, r=.006, step=.08, inner=2, edge=.006))
    return out


put('hips', white(zigzag((0, -.590, 1.66), .185, .54, 1)))
put('tasF.L', white(zigzag((.30, -.545, 1.65), .160, .46, 1)), mirror=True)

# ================================================================ head: helmet, mask with a wide grin, horns
HC = V(0, -.16, 2.96)
sk = ball((.255, .265, .270), 30, 18).move(*HC)
put('head', cloth(sk), cloth(rope([(0, -.02, 2.52), (0, -.10, 2.74)], .19, 18, .06)))
HL = Skin([0, .35, .7, 1], [(0, -.13, 2.96), (0, -.12, 3.10), (0, -.11, 3.22), (0, -.10, 3.285)], [(.325, .335), (.310, .320), (.215, .225), (.060, .060)], up=(0, -1, 0))
g = lacquer(HL.body(36, 8, 0, 1, dome=(0, .6)))
put('head', g)
for u in range(0, 360, 30):
    put('head', gold(line_on(HL, [(u, .10), (u, .5), (u, .94)], .022, .016, base=-.012, step=.045, ends=(1, .5))))
put('head', gold(round_(HL, .06, .065, .040)), gold(ball((.062, .062, .050), 18, 10).move(0, -.10, 3.335)), red(ball((.036, .036, .040), 14, 8).move(0, -.10, 3.375)))

def mask_raw(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    q = (u / .300) ** 2 + ((v + .02) / .330) ** 2
    y = -.330 * (1 - .52 * q - .08 * q * q)
    G = lambda a, b, su, sv, h: h * np.exp(-((np.abs(u) - a) / su) ** 2 - ((v - b) / sv) ** 2)
    y = y - G(.110, .128, .085, .034, .046) - G(0, .085, .05, .05, .022)     # brow
    y = y + G(.125, .035, .070, .045, .016)                                    # eye sockets
    y = y - G(0, -.040, .062, .060, .085) - G(0, .02, .035, .06, .030) - G(.055, -.055, .030, .028, .030)      # nose
    y = y - G(.185, -.045, .060, .055, .045)                                   # cheeks
    y = y + G(0, -.165, .170, .034, .022)                                      # the mouth lies deeper
    y = y - G(0, -.275, .075, .045, .045)                                      # chin
    return HC + np.stack([u, y, v], -1)


FACE = Surf(mask_raw, out=lambda P, u, v: P - (HC + V(0, .2, 0)), eps=.006)
half = [(0, -.335), (.095, -.325), (.190, -.270), (.262, -.170), (.298, -.040), (.300, .080), (.255, .150), (.150, .185), (0, .160)]
o = half + [(-x, z) for x, z in half[-2:0:-1]]
msk = shell(FACE, o, t=.020, base=-.030, inner=11, step=.032, edge=.010, flow=True, centre=(0, -.06))
red(msk)
msk.tint('#8c1010', lambda v, n: smoothstep(-(v[:, 2] - HC[2]), .10, .33) * .35)
put('head', msk, gold(line_on(FACE, np.array(o) * (.965, .965), .030, .012, lift=.018, base=-.008, closed=True, step=.035)))
LM = Surf(lambda u, v: FACE.at(u, v, .020), out=FACE.out, eps=.005)


def on(o, h, **kw):
    return shell(LM, o, **{**dict(t=h, base=-.006, inner=3, step=.016, edge=.005, flow=True), **kw})


mouth = [(-.222, -.092), (-.150, -.130), (0, -.150), (.150, -.130), (.222, -.092), (.196, -.180), (.105, -.235), (0, -.250), (-.105, -.235), (-.196, -.180)]
put('head', black(on(mouth, .004, inner=5, centre=(0, -.175))))
arcu = lambda u: -.150 + .055 * (abs(u) / .2) ** 2.0                         # upper and lower edge of the grin
arcl = lambda u: -.243 + .075 * (abs(u) / .19) ** 2.0
teeth = []
for i in range(-3, 4):                                 # an even row of seven above, six below
    u, w = i * .0500, .0215
    teeth.append(on([(u - w, arcu(u) + .004), (u + w, arcu(u) + .004), (u + w * .9, arcu(u) - .040), (u, arcu(u) - .046), (u - w * .9, arcu(u) - .040)], .020, flow=False, r=.011, step=.012, inner=2, edge=.007))
for i in range(6):
    u, w = (i - 2.5) * .0450, .0185
    teeth.append(on([(u - w, arcl(u) - .002), (u + w, arcl(u) - .002), (u + w * .9, arcl(u) + .033), (u, arcl(u) + .038), (u - w * .9, arcl(u) + .033)], .018, flow=False, r=.010, step=.012, inner=2, edge=.007))
put('head', ivory(teeth))
for s in (1, -1):                                       # four great tusks
    p = LM.at(np.array(s * .178), np.array(-.128), 0.)
    put('head', ivory(rope([p + (0, .02, .0), p + (s * .012, -.045, -.030), p + (s * .020, -.050, -.100)], [.028, .024, .003], 10, .02)))
    p = LM.at(np.array(s * .140), np.array(-.200), 0.)
    put('head', ivory(rope([p + (0, .02, 0), p + (s * .022, -.050, .030), p + (s * .036, -.062, .130), p + (s * .030, -.050, .190)], [.032, .030, .018, .003], 10, .024)))
    put('head', black(on([(s * x, z) for x, z in ((.042, .012), (.090, -.022), (.160, -.010), (.222, .066), (.160, .086), (.092, .066))], .006, centre=(s * .118, .030))))
    e = on([(s * x, z) for x, z in ((.068, .014), (.100, -.004), (.150, .006), (.194, .058), (.150, .068), (.100, .052))], .020, base=.0, centre=(s * .124, .030))
    e.grad('#ffae10', '#fff2a0', 'z')
    put('head', e.use('glow:#ffc628'), black(ball((.016, .012, .022), 14, 8).move(*LM.at(np.array(s * .122), np.array(.030), .020))))
    put('head', gold(line_on(LM, [(s * .028, .072), (s * .075, .108), (s * .145, .146), (s * .235, .136)], .042, .016, base=-.006, step=.022, prof=((0, .35), (.3, 1), (.7, .85), (1, .12)))))
    put('head', gold(line_on(LM, [(s * .095, -.075), (s * .165, -.060), (s * .235, -.075)], .022, .010, base=-.006, step=.022, prof=pr)))
    put('head', black(ball((.016, .012, .013), 12, 8).move(*LM.at(np.array(s * .034), np.array(-.078), .0))))
HRN = Skin([0, .25, .5, .75, 1], [(.215, -.26, 3.10), (.40, -.30, 3.22), (.52, -.32, 3.42), (.52, -.33, 3.66), (.42, -.36, 3.86)], [.102, .088, .070, .046, .006], up=(0, -1, 0), side=(-1, 0, .3))
h = HRN.body(18, 16, dome=(1, 0))
ivory(h)
h.tint('#b9781e', lambda v, n: smoothstep(-np.linalg.norm(v - V(.215, -.26, 3.10), axis=1), -.36, -.08))
put('head', h, gold(round_(HRN, .10, .050, .028, step=.045)), gold(round_(HRN, .22, .040, .022, step=.045)), red(round_(HRN, .16, .034, .024, step=.045)), mirror=True)

# ================================================================ mane: three layers of long white locks with strands, and loose hairs over them
HAIR = ('#7f7fba', '#dedcf2', '#ffffff')
M0, M1 = np.array(MH), np.array(ML)
ALL = mane0 + maneL + maneR


def fall(a, L=1.0, lift=0.0, wave=0.0, n=9):
    """The path of one lock: a runs from the right chain (-1) over the middle to the left one (1) and a little past them."""
    q, k = V(np.sign(a) or 1, 1, 1), abs(a)
    P = M0 * (1 - k) + M1 * k if k <= 1 else M1 + (M1 - M0) * (k - 1) * .75
    P = cubic(np.linspace(0, 1, 5), P * q)(np.linspace(0, L, n))
    t = np.linspace(0, 1, n)
    out = unit(V(.55 * a, .60, .75))
    P = P + out * (lift * np.minimum(t * 5, 1))[:, None] + V(1, 0, 0) * (wave * np.sin(t * 5.2 + 3 * a) * t)[:, None]
    P[0] = P[0] * V(.80, 1, 1) + V(0, -.13, .05)            # the root lies under the helmet
    return P, np.array([unit(out + V(.25 * a, .75, -.65) * x) for x in t])


rows_ = ((9, 1.34, 1.00, -.045, .190, .050), (8, 1.16, .97, .010, .165, .046), (7, .92, .80, .058, .140, .040))
for l_, (n, reach_, L, lift, W, th) in enumerate(rows_):
    for i, a in enumerate(np.linspace(-reach_, reach_, n)):
        e = L * (1 - .10 * ((i * 2 + l_) % 3) / 2)
        P, N = fall(a, e, lift, .030)
        put(None, hair(P, N, W, th, HAIR, 4, 7 * i + 31 * l_, .24, .46, .62, -.16), bones=ALL, power=6)
for i, a in enumerate((-1.05, -.40, .25, .95)):
    P, N = fall(a, .92, .085, .055)
    put(None, loose(P, .0095, HAIR, .8), bones=ALL, power=6)
# side locks that frame the mask
for i, (z, L, x) in enumerate(((2.93, .34, .275), (2.82, .33, .255), (2.71, .28, .225))):
    b = V(x, -.27, z)
    t = np.linspace(0, 1, 8)[:, None]
    P = b + V(L * .62, .04, 0) * t + V(0, 0, -L * (.55 + .30 * i)) * t ** 1.5 + V(.05, 0, .05) * np.sin(np.pi * t)
    put('head', hair(P, unit(V(.45, -.85, .25)), .130, .042, HAIR, 4, 50 + i, .26, .40, .60, -.15), mirror=True)

# ================================================================ the club, along -Y from the fist
G = lambda y: (GR[0], GR[1] + y, GR[2])
CL = Skin([0, .30, .36, .50, .64, .96, 1], [G(.42), G(-.40), G(-.55), G(-.85), G(-1.10), G(-1.92), G(-2.02)], [.052, .055, .085, .125, .150, .205, .185], up=(0, 0, 1), side=(1, 0, 0))
put('club', iron(CL.body(24, 14, dome=(1, .55))))
for i in range(6):
    put('club', red(round_(CL, .045 + .045 * i, .070, .022, tilt=.012, step=.05)))
put('club', gold(ball((.085, .075, .085), 20, 12).move(*G(.48))), gold(round_(CL, .335, .070, .040, step=.05)), gold(round_(CL, .60, .060, .036, step=.06)), gold(round_(CL, .975, .070, .034, step=.06)))
for r in range(4):                                      # studs in even rows that grow towards the head
    v = .665 + .083 * r
    for j in range(8):
        u = 45 * j + (22.5 if r % 2 else 0)
        p, n = CL.at(np.array(float(u)), np.array(v), -.01), unit(CL.at(np.array(float(u)), np.array(v), .1) - CL.at(np.array(float(u)), np.array(v), 0.))
        k = .046 + .005 * r
        put('club', gold(lathe([(0, -.01), (k * 1.15, 0), (k * 1.1, k * .35), (k * .62, k * .95), (k * .22, k * 1.32), (0, k * 1.38)], 10, 1, 180).aim(p, n, (0, 1, .01))))
a = np.linspace(0, 360, 14, endpoint=False)
put('club', white(rope([CL.at(np.array(float(u)), np.array(.415 + .008 * math.sin(math.radians(u))), .030) for u in a], .034, 10, .045, True, twist=3, lobes=3)))
charms = []
for j, u in enumerate((0, 90, 180, 270)):               # paper charms, held by the white rope
    h, t = CL.at(np.array(float(u)), np.array(.415), .05), CL.at(np.array(float(u)), np.array(.60), .08)
    n = m.bone(f'charm{j}', h, t, 'club')
    S = Surf(lambda a_, b_, u=u: CL.at(u + np.degrees(np.asarray(a_, float) / .165), .425 + np.asarray(b_, float) / CL.kv, .070 + .05 * np.sin(np.clip(np.asarray(b_, float) / .46, 0, 1) * 2.6)), out=lambda P, a_, b_, u=u: P - CL.c(.425 + np.asarray(b_, float) / CL.kv), eps=.01)
    p = white(shell(S, [(-.088, 0), (.088, 0), (.088, .46), (-.088, .46)], t=.014, base=-.010, r=.014, step=.065, inner=3, edge=.006))
    p += red([line_on(S, [(-.045, .07), (.045, .07)], .026, .008, lift=.012, step=.03, prof=pr), line_on(S, [(0, .06), (.012, .20), (-.010, .30)], .030, .008, lift=.012, step=.03, prof=pr),
              line_on(S, [(-.050, .19), (0, .17), (.050, .20)], .024, .008, lift=.012, step=.03, prof=pr), shell(S, [(-.034, .345), (.034, .345), (.034, .415), (-.034, .415)], t=.020, base=0, r=.012, step=.03, inner=2, edge=.005)])
    put(n, p)
    charms.append(n)

# ================================================================ poses
STANCE = dict(at=(0, 0, 0), turn=(0, 0, 0), hips=(0, .06, -.26, 6, 0, -8), waist=(4, 0, 2), chest=(4, 0, 6), head=(2, 0, 0),
              hr=(-1.02, -.58, 2.02), pr=(-.7, .5, -.5), sr=(-.68, -.34, .65), hl=(.92, -.44, 1.42), pl=(.9, .5, .1), sl=(-.35, -.85, .10), two=(0,),
              fl=(.26, -.14, 0, 0, 26), fr=(-.26, .12, 0, 0, -34), kl=(.55, -1, 0), kr=(-.70, -1, 0), sway=(0, 0, 0))
GRIP2 = V(GR[0], GR[1] + .27, GR[2])                    # where the left fist takes the club


def solve(c):
    B = Body()
    B.turn('root')
    B.turn('body', c['turn'], c['at'])
    R0 = B.R['body']
    wd = lambda d: np.array(R0 @ Vector([float(x) for x in d]))
    B.turn('hips', c['hips'][3:], c['hips'][:3])
    B.turn('waist', c['waist'])
    B.turn('chest', c['chest'])
    H = R0 @ quat(c['head'])
    B.face('neck', B.R['chest'].slerp(H, .5))
    B.face('head', H)
    for s, q in reversed(SIDES):
        k = 'l' if s > 0 else 'r'
        T = B.at('body', c['h' + k])
        h = wd(c['s' + k])
        w = float(c['two'][0]) if s > 0 else 0
        if w > 0:                                      # both fists on one grip
            hp = V(gx, GR[1], GR[2])
            grip = B.at('club', GRIP2)
            hc = np.array(B.R['club'] @ Vector((0, -1, 0)))
            h = unit(h * (1 - w) + hc * w)
        P = B.at('chest', m.bones['arm1' + q][0])
        d = B.R['chest'].inverted() @ Vector(T - P)
        B.turn('clav' + q, (0, -s * float(np.clip(d.z * 16, -5, 24)), -s * float(np.clip(-d.y * 16, -12, 18))))
        for it in range(4 if w > 0 else 1):            # the wrist follows from where the grip has to be
            B.reach('arm1' + q, 'arm2' + q, 'hand' + q, T, wd(c['p' + k]), (0, 0, 1), s)
            f = np.array(B.R['arm2' + q] @ Vector((s, 0, 0)))
            kn = unit(f - unit(h) * (f @ unit(h)) * .8)
            B.face('hand' + q, mq(basis(h, kn) @ basis(V(0, -1, 0), V(s, 0, 0)).T))
            if w > 0:
                T = T + (grip - B.at('hand' + q, V(gx, GR[1], GR[2]))) * w
        if s < 0:
            B.turn('club')
            for i, n in enumerate(charms):
                B.turn(n)
        B.face('pad' + q, B.R['clav' + q].slerp(B.R['arm1' + q], .42))
        x, y, z, pitch, yaw = c['f' + k]
        F = R0 @ quat((pitch, 0, yaw))
        toe = V(.37 * s, -.10, 0)
        base = B.at('body', toe + V(x, y, z))
        B.reach('leg1' + q, 'leg2' + q, 'foot' + q, base + np.array(F @ Vector(m.bones['foot' + q][0] - toe)), wd(c['k' + k]), (1, 0, 0), -1)
        B.face('foot' + q, F)
        t = np.array(B.q['leg1' + q] @ Vector(m.bones['leg2' + q][0] - m.bones['leg1' + q][0]))
        fw, ou = math.degrees(math.atan2(-t[1], -t[2])) - 10, math.degrees(math.atan2(s * t[0], -t[2])) - 6
        sw = c['sway']
        B.turn('tasF' + q, (-max(fw, -6) * .62 - float(sw[0]), -s * max(ou, 0) * .35, 0))
        B.turn('tasS' + q, (-fw * .30, -s * max(ou, 0) * .80 - float(sw[1]), 0))
        B.turn('tasB' + q, (max(-fw, 0) * .55 + float(sw[0]) * .7 + 3, -s * max(ou, 0) * .30, 0))
    return B


chains = dict(mn=Chain(mane0, 'head', (1, .35, .16, .10, .08), 2, .88, 6, .1, 30, hit=('back',)),
              msL=Chain(maneL, 'head', (1, .35, .16, .10, .08), 2, .88, 6, .1, 30, .5, hit=('back',)), msR=Chain(maneR, 'head', (1, .35, .16, .10, .08), 2, .88, 6, .1, 30, 1.0, hit=('back',)),
              kL=Chain(['knot.L'], 'hips', (1, .12), 6, .9, 4, .1, 50), kR=Chain(['knot.R'], 'hips', (1, .12), 6, .9, 4, .1, 50, .7))
caps = lambda B: dict(back=(B.at('hips', (0, .10, 1.60)), B.at('chest', (0, .06, 2.44)), .46))
IDLE = 88


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, up = math.sin(w), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.010 * s, 0, -.030 * up, .8 * up, 0, .8 * s)
    c['chest'] = c['chest'] + (-2.6 * up, 0, .8 * s)
    c['head'] = c['head'] + (1.6 * math.sin(w - .7), 2.0 * s, 5 * math.sin(w - .3))
    c['hr'] = c['hr'] + (0, .01 * s, .035 * up)
    c['sr'] = c['sr'] + (.03 * s, 0, .02 * up)
    c['hl'] = c['hl'] + (.012 * s, 0, -.02 * up)
    c['sway'] = np.array((2.2 * math.sin(w - .5), 1.6 * math.sin(w - 1), 0))
    return c


idle = bake(solve, controls(STANCE, {}, IDLE, breathe), IDLE, chains, True, caps)
ST = idle[0]
m.stance({b: dict(rot=deg(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.s.get(b, 1)) for b in ST.q})


# ================================================================ fire: petals of flame that open like his rose
def flame(P, w, t, up, cols, seg=8, n=8, side=None):
    """One tongue of fire: a smooth pointed body with a clean colour from root to tip. The colours are lit from inside."""
    g = Skin(None, P, [(w * .55, t * .9), (w, t), (w * .80, t * .85), (w * .38, t * .6), (.006, .006)], up=np.cross(side, V(0, 0, 1)) if side is not None else up, side=side if side is not None else np.cross(up, unit(V(*P[-1]) - V(*P[0])))).body(seg, n)
    q = np.clip((g.v - V(*P[0])) @ unit(V(*P[-1]) - V(*P[0])) / np.linalg.norm(V(*P[-1]) - V(*P[0])), 0, 1)
    c = np.array([rgb(x) for x in cols])
    g.col[:, :3] = np.stack([np.interp(q, np.linspace(0, 1, len(c)), c[:, k]) for k in range(3)], 1)
    g.mat = 'glow:#ff5a28'
    return g


HIT = V(0, -3.75, 0)
DARKRED, FIRE, AMBER, CORE = '#7a0c08', '#c2260c', '#c8640e', '#d6b05a'
fire = []
for ring_, (n_, r0, r1, H, w, t, cols) in enumerate(((7, .62, 1.62, 1.05, .52, .12, [FIRE, DARKRED, FIRE]), (7, .42, 1.08, 1.75, .44, .12, [AMBER, FIRE, DARKRED]),
                                                    (5, .24, .58, 2.55, .36, .13, [CORE, AMBER, FIRE]))):
    n = fxb(f'fx_fire{ring_}', HIT, up=(0, 0, .4))
    for i in range(n_):
        a = 2 * math.pi * (i + .5 * (ring_ % 2)) / n_ + .2 * ring_
        d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        k = 1 + .10 * math.cos(3 * a)
        P = [HIT + d * r0 * .55 + V(0, 0, .02), HIT + d * r1 * .78 + e * .10 + V(0, 0, H * .24 * k), HIT + d * r1 * .98 + e * .06 + V(0, 0, H * .52 * k), HIT + d * r1 * 1.02 - e * .10 + V(0, 0, H * .80 * k), HIT + d * r1 * (.92 if ring_ else 1.18) - e * .02 + V(0, 0, H * k)]
        put(n, flame(P, w, t, d, cols, side=None))
    fire.append(n)
n = fxb('fx_fire3', HIT, up=(0, 0, .4))                 # the pillar itself: three strands wound round a bright core
put(n, flame([HIT + V(0, 0, z) for z in (.0, 1.0, 2.1, 3.2, 4.4)], .40, .40, V(0, -1, 0), ['#dccb8c', CORE, AMBER, FIRE], 14, 12))
for i in range(3):
    q = np.radians(120 * i + np.array([0, 75, 150, 225, 290]))
    put(n, flame([HIT + V(r * math.cos(x), r * math.sin(x), z) for x, r, z in zip(q, (.30, .46, .44, .34, .16), (.05, .95, 1.9, 2.8, 3.75))], .22, .16, V(math.cos(q[2]), math.sin(q[2]), .1), [AMBER, FIRE, DARKRED, FIRE], 10, 14))
fire.append(n)
fxb('fx_shock', HIT + (0, 0, .06))
a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
for R, w, x, dz in ((1.0, .34, .95, 0), (1.42, .10, .9, .01)):
    m.add(ribbon(HIT + (0, 0, .06 + dz) + d * R, d * w, ['#ff3a14', '#ffb24a', '#fff0c0'], [0, .6 * x, x], closed=True), 'fx_shock')
sparks = []
for i in range(10):
    a_ = 2 * math.pi * i / 10 + .15
    n = fxb(f'fx_spark{i}', HIT + (0, 0, .5))
    s = (.95, .70, .82)[i % 3]
    g = lathe([(0, -.10), (.055, -.085), (.092, -.035), (.090, .025), (.060, .10), (.026, .19), (0, .27)], 8, 1, 180).scale(s)
    dr = V(math.cos(a_), math.sin(a_), 1.1 + .5 * (i % 2))
    g.grad('#d6b05a', FIRE, 'z').aim(HIT + (0, 0, .5), -dr)
    g.mat = 'glow:#ff5a28'
    put(n, g)
    sparks.append((n, dr))

# the stamp: a ring and six round puffs of dust
SP = V(-.68, -.02, 0)
fxb('fx_stamp', SP + (0, 0, .05))
for R, w, x in ((.78, .24, .95), (1.12, .07, .8)):
    m.add(ribbon(SP + (0, 0, .05) + d * R, d * w, ['#8a80e0', '#c9c4ff', '#ffffff'], [0, .5 * x, x], closed=True), 'fx_stamp')
def wisp(r, span, h, lean, seed, al):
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
    g.col[:, :3], g.col[:, 3], g.mat = mix('#9a90dc', '#faf8ff', np.clip(.25 + .8 * v, 0, 1).ravel()), np.clip(A, 0, 1).ravel(), 'fx'
    return g


dust = []                                               # each two sheets, one behind the other
for i in range(6):
    a_ = 2 * math.pi * i / 6 + .3
    n = fxb(f'fx_dust{i}', SP + (0, 0, .16))
    for r, span, h, lean, al in ((.44, 2.5, .50, .85, .92), (.26, 2.1, .36, .55, .80)):
        m.add(wisp(r, span, h * (1, .82, .92)[i % 3], lean, i * 1.7 + r * 9, al).move(-.30, 0, 0).rot(0, 0, math.degrees(a_)).move(*(SP + (0, 0, .16))), n)
    dust.append((n, V(math.cos(a_), math.sin(a_), 0), a_))
fxb('fx_dustring', SP + (0, 0, .035))                    # and a torn ring that runs out over the ground
q = np.linspace(0, 2 * np.pi, 64, endpoint=False)
for R, w, sd, al in ((.92, .46, 0, .80), (.62, .30, 2, .55)):
    k = .5 + .5 * np.sin(9 * q + sd) * np.sin(5 * q + 1.3 * sd + .6)
    d_ = np.stack([np.cos(q), np.sin(q), 0 * q], 1)
    m.add(ribbon(SP + (0, 0, .035 + .01 * sd) + d_ * (R - w * (.6 + .4 * k))[:, None], d_ * (w * (.75 + .5 * k))[:, None], ['#8f86d8', '#cfc9f4', '#fbf9ff', '#cfc9f4'],
                 [0 * q, al * (.35 + .5 * k), al * (.45 + .55 * k), 0 * q], (0, .45, .78, 1), closed=True), 'fx_dustring')


def ground_ring(keys, f0, k, at=None, slim=1.0):
    at = SP if at is None else at
    for df, sc in ((0, 0), (2, .75), (5, 1.25), (9, 1.62), (12, 1.8), (13, 0)):
        keys[f0 + df]['fx_dustring'] = dict(scale=HIDDEN if not sc else (sc * k, 1, sc * k * slim), loc=tuple(at - SP), rot=(0, 0, 5 * df))


# the charms burn away: a tongue of fire on each
burn = []
for j, u in enumerate((0, 90, 180, 270)):
    p, q = CL.at(np.array(float(u)), np.array(.44), .02), CL.at(np.array(float(u)), np.array(.66), .10)
    o = unit(CL.at(np.array(float(u)), np.array(.5), .1) - CL.at(np.array(float(u)), np.array(.5), 0.))
    n = m.bone(f'fx_burn{j}', p, p + unit(q - p) * .3, 'club')
    x = unit(q - p)
    side_ = np.cross(o, x)
    for k in (-1, 0, 1):
        L = .62 if k == 0 else .44
        P = [p + side_ * .08 * k, p + side_ * .11 * k + o * .06 + x * L * .28, p + side_ * .10 * k + o * .12 + x * L * .55, p + side_ * .05 * k + o * .11 + x * L * .8, p + side_ * .06 * k + o * .16 + x * L]
        put(n, flame(P, .10 if k == 0 else .075, .05, o, [CORE, AMBER, FIRE] if k == 0 else [AMBER, FIRE, DARKRED], 8, 6))
    burn.append(n)
ash = []
for i in range(6):
    p = V(*CL.c(.52))
    n = fxb(f'fx_ash{i}', V(-1.0, -.6, 2.6))
    s = shell(Surf(lambda a_, b_: V(-1.0, -.6, 2.6) + np.stack(np.broadcast_arrays(np.asarray(a_, float), .8 * np.asarray(a_, float) ** 2, np.asarray(b_, float)), -1)), [(-.055, -.075), (.055, -.075), (.055, .075), (-.055, .075)], t=.016, base=-.012, r=.02, step=.08, inner=2, edge=.006)
    s.grad(FIRE, CORE, 'z')
    s.mat = 'glow:#ff5a28'
    put(n, s)
    ash.append(n)

# ================================================================ the screens: five leaves of gold, and a tiger
SY, SH_ = -1.42, 2.12
CW, WW = .86, .74                                       # half the middle leaf, width of a side leaf
fxb('fx_scr', (0, SY, 0), up=(0, 0, .5))
m.bone('sa.L', (CW, SY, .1), (CW, SY, .8), 'fx_scr')
m.bone('sb.L', (CW + WW, SY, .1), (CW + WW, SY, .8), 'sa.L')
m.bone('sa.R', (-CW, SY, .1), (-CW, SY, .8), 'fx_scr')
m.bone('sb.R', (-CW - WW, SY, .1), (-CW - WW, SY, .8), 'sa.R')
LV = {'fx_scr': (-CW, CW), 'sa.L': (CW, CW + WW), 'sb.L': (CW + WW, CW + 2 * WW), 'sa.R': (-CW - WW, -CW), 'sb.R': (-CW - 2 * WW, -CW - WW)}
for b, (x0, x1) in LV.items():
    x0, x1 = x0 + .012, x1 - .012
    out = []
    for sg in (-1, 1):
        U, W = np.meshgrid(np.linspace(x0 + .02, x1 - .02, 5), np.linspace(.12, SH_ - .02, 7), indexing='ij')
        g = Geo(np.stack([U, 0 * U + SY + sg * .012, W], -1).reshape(-1, 3), [(i * 7 + j, i * 7 + 7 + j, i * 7 + 8 + j, i * 7 + 1 + j) for i in range(4) for j in range(6)], sharp=180)
        if g.normals()[0][1] * sg < 0:
            g.f = [q[::-1] for q in g.f]
        out.append(g.grad('#e0a23a', '#fff0c4', 'z').use('bone').surface('smooth', 1, .1))
    fr_ = rounded([(x0 + .02, .10), (x1 - .02, .10), (x1 - .02, SH_), (x0 + .02, SH_)], .04, .60)
    out += lacquer(rope([(x, SY, z) for x, z in fr_], .042, 6, .30, True))
    for x, z in ((x0 + .02, .10), (x1 - .02, .10), (x1 - .02, SH_), (x0 + .02, SH_)):
        out += gold(ball((.062, .062, .070), 8, 5).move(x, SY, z))
    for x in (x0 + .12, x1 - .12):
        out += lacquer(tube([(x, SY, .10), (x, SY, .035), (x, SY, .03)], [.038, .048, .052], 7, 1))
    put(b, out)


def tiger(sg):
    """Tiger, rising sun and bamboo, painted on one side (-1: towards the rival)."""
    S = Surf(lambda u, v: np.stack(np.broadcast_arrays(-sg * np.asarray(u, float), SY + sg * .020 + 0. * np.asarray(u, float), np.asarray(v, float)), -1), out=lambda P, u, v: np.broadcast_to(V(0, sg, 0), P.shape))
    ell = lambda x, z, a, b, n=12: [(x + a * math.cos(q), z + b * math.sin(q)) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    fur_, belly, stripe = paint('bone', '#d2601a', '#ff9e3c'), paint('bone', '#f0dcc4', '#fffaf0'), black
    kw = dict(base=-.002, flow=True, step=.12, edge=.010, inner=1)
    sh = lambda o, t, **k: shell(S, o, t=t, **{**kw, **k})
    ln = lambda p, w, h=.016, lift=.0, **k: line_on(S, p, w, h, base=-.002, lift=lift, **{**dict(step=.09, prof=pr, sides=1), **k})
    both_ = lambda o: o + [(-x, z) for x, z in o[-2:0:-1]]
    up = lambda o, z0: [(x, z + z0) for x, z in o]
    ang = dict(flow=False, r=.022, step=.07)            # corners stay corners
    p = [red(sh(ell(.0, 1.36, .60, .60, 16), .008))]
    # the body, coiled behind the head; the tail whips up
    p += fur_(sh([(-.44, .42), (-.20, .24), (.34, .22), (.66, .34), (.74, .70), (.62, 1.04), (.20, 1.16), (-.30, 1.00), (-.50, .72)], .018))
    p += fur_(line_on(S, [(.56, .36), (.77, .56), (.70, .92), (.76, 1.26), (.66, 1.56)], .115, .026, base=-.002, step=.09, sides=1, prof=((0, 1), (.8, .8), (1, .12))))
    for x, z in ((.755, .66), (.715, .92), (.745, 1.18)):
        p += stripe(ln([(x - .055, z - .02), (x, z + .02), (x + .055, z - .02)], .050, .010, .022, step=.04))
    for a_, b_, c_ in (((.40, .98), (.52, .90), (.60, .74)), ((.44, .76), (.58, .68), (.68, .52)), ((.36, .54), (.50, .46), (.62, .34))):
        p += stripe(ln([a_, b_, c_], .075, .012, .018))
    # one paw planted, one raised to strike; claws out
    for x0, z0, x1, z1 in ((.24, .72, .27, .30), (-.34, .74, -.56, .50)):
        p += fur_(line_on(S, [(x0, z0), ((x0 + x1) / 2 - .05, (z0 + z1) / 2), (x1, z1)], .25, .040, base=-.002, step=.09, sides=1, prof=((0, .9), (1, .95))))
        p += fur_(sh([(x1 - .16, z1 + .02), (x1 - .08, z1 + .11), (x1 + .08, z1 + .11), (x1 + .16, z1 + .02), (x1 + .12, z1 - .08), (x1 - .12, z1 - .08)], .062, step=.06))
        p += stripe(ln([(x1 - .10, z1 + .17), (x1, z1 + .14), (x1 + .10, z1 + .17)], .045, .010, .040, step=.05))
        for k in (-1.5, -.5, .5, 1.5):
            cx = x1 + k * .068
            p += ivory(sh([(cx - .026, z1 - .040), (cx + .026, z1 - .040), (cx - .010, z1 - .165)], .078, base=.02, inner=1, flow=False, r=.008, step=.05, edge=.006))
    # the head: broad, ears laid back, ruff in points
    hz = 1.12
    for q in (1, -1):
        p += fur_(sh(up([(q * .16, .28), (q * .30, .47), (q * .42, .40), (q * .36, .18)], hz), .040, r=.03, flow=False, step=.06))
        p += stripe(sh(up([(q * .24, .30), (q * .31, .41), (q * .37, .37), (q * .34, .25)], hz), .050, r=.02, flow=False, step=.05, inner=1))
    p += fur_(sh(up(both_([(0, .37), (.18, .34), (.32, .22), (.49, .13), (.40, -.01), (.52, -.13), (.39, -.20), (.44, -.36), (.25, -.36), (0, -.45)]), hz), .052, crown=.02, **ang))
    for q in (1, -1):
        p += belly(sh(up([(q * .24, -.03), (q * .38, -.05), (q * .49, -.135), (q * .36, -.195), (q * .41, -.335), (q * .24, -.31), (q * .19, -.17)], hz), .064, base=.03, **ang))
    p += black(sh(up(both_([(0, -.09), (.17, -.11), (.215, -.22), (.15, -.375), (0, -.415)]), hz), .074, base=.03, step=.06))
    p += red(sh(up(both_([(0, -.27), (.08, -.285), (.085, -.345), (0, -.385)]), hz), .084, base=.04, step=.05, inner=1))
    for q in (1, -1):
        p += belly(sh(up([(q * .004, -.01), (q * .10, .0), (q * .205, -.065), (q * .215, -.140), (q * .11, -.160), (q * .010, -.125)], hz), .100, base=.04, step=.05))
        for x, w, z0, z1 in ((.118, .040, -.135, -.300), (.045, .020, -.130, -.185)):
            p += ivory(sh(up([(q * (x - w), z0), (q * (x + w), z0), (q * (x + w * .2), z1)], hz), .112, base=.05, inner=1, flow=False, r=.007, step=.04, edge=.006))
        p += ivory(sh(up([(q * .070, -.395), (q * .135, -.375), (q * .112, -.265)], hz), .104, base=.05, inner=1, flow=False, r=.007, step=.04, edge=.006))
        # narrow eyes under a hard brow
        p += black(sh(up([(q * .045, .035), (q * .14, .050), (q * .30, .165), (q * .20, .185), (q * .09, .125)], hz), .078, step=.05, base=.03, inner=1))
        e = sh(up([(q * .080, .062), (q * .15, .078), (q * .235, .148), (q * .15, .138)], hz), .096, step=.03, base=.04, inner=1)
        p.append(e.paint('#ffd348').use('glow:#ffc21a'))
        p += stripe(ln(up([(q * .030, .075), (q * .105, .175), (q * .20, .225), (q * .32, .235)], hz), .078, .018, .062, step=.05))
        p += belly(ln(up([(q * .085, .235), (q * .17, .285), (q * .26, .275)], hz), .045, .012, .062, step=.05))
        for o in ([(.30, .10), (.38, .085), (.46, .125)], [(.29, .005), (.37, -.005), (.44, .015)], [(.27, -.10), (.36, -.115), (.46, -.135)]):
            p += stripe(ln(up([(q * x, z) for x, z in o], hz), .052, .012, .064, step=.05))
        for x0, z0 in ((.035, .035), (.040, -.005)):   # the nose wrinkles in a snarl
            p += stripe(ln(up([(q * x0, z0), (q * (x0 + .045), z0 + .012), (q * (x0 + .085), z0 - .012)], hz), .020, .008, .100, step=.03))
    p += stripe(ln(up([(0, .345), (0, .15)], hz), .044, .012, .070, step=.06), ln(up([(-.085, .315), (0, .285), (.085, .315)], hz), .040, .012, .070, step=.05), ln(up([(-.065, .235), (0, .210), (.065, .235)], hz), .036, .012, .070, step=.05))
    p += red(sh(up(both_([(0, .022), (.080, .018), (.045, -.045), (0, -.062)]), hz), .126, step=.04, base=.05, inner=1))
    put('fx_scr', p)
    stem = paint('bone', '#1f1f58', '#5055b0')
    for b, (x0, x1) in LV.items():
        if b == 'fx_scr':
            continue
        c, out = (x0 + x1) / 2 * -sg, []
        for dx, top in ((-.17, 1.90), (.13, 1.62)):
            out += stem(line_on(S, [(c + dx, .18), (c + dx + .02, .95), (c + dx, top)], .070, .016, base=-.002, step=.30, sides=1, prof=((0, 1), (1, .7))))
            for z in (.55, .95, 1.35):
                out += gold(line_on(S, [(c + dx - .038, z), (c + dx + .062, z)], .030, .012, base=0, lift=.012, step=.05, sides=1))
        for x, z, a_ in ((-.12, 1.50, 35), (.02, 1.28, 150), (.08, 1.74, 40), (-.04, 1.08, 160))[:4 if sg < 0 else 2]:
            q = math.radians(a_)
            out += stem(ln([(c + x, z), (c + x + .13 * math.cos(q), z + .13 * math.sin(q) + .02), (c + x + .27 * math.cos(q), z + .22 * math.sin(q))], .080, .016, prof=((0, .2), (.35, 1), (1, .08))))
        out += red(sh([(c + .16, .22), (c + .27, .22), (c + .27, .33), (c + .16, .33)], .020, flow=False, r=.015, step=.08, inner=1))
        put(b, out)


tiger(-1)
tiger(1)
SV = V(0, SY - .16, 1.15)
fxb('fx_wave', SV)
d2 = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
for R, w, x in ((.80, .16, .95), (1.18, .07, .8)):
    m.add(ribbon(SV + d2 * R, d2 * w, ['#ff5a28', '#ffc65a', '#fff4d0'], [0, x * .7, x], closed=True), 'fx_wave')

# ================================================================ attack: the stamp, the charms burn, the club falls
L = 82
K = {
    7: dict(hips=(.20, .02, -.20, 2, 14, -4), waist=(0, -6, 0), chest=(0, -8, 4), head=(4, 4, 0), hl=(.98, -.46, 1.62), fr=(-.62, -.12, .34, 10, -40), hr=(-1.12, -.44, 2.10), sway=(4, 6, 0)),
    12: dict(hips=(.36, .0, -.10, 0, 22, -4), waist=(0, -8, 0), chest=(-2, -12, 6), head=(6, 6, 0), hl=(1.16, -.40, 1.90), fl=(.26, -.14, 0, 0, 26), fr=(-1.02, -.14, .86, 14, -44), hr=(-1.16, -.36, 2.22), sr=(-.80, -.20, .55), sway=(6, 10, 0)),
    14: dict(hips=(.36, .0, -.10, 0, 22, -4), fr=(-1.04, -.14, .92, 14, -44)),
    18: dict(hips=(-.04, .02, -.46, 10, -2, 0), waist=(6, 0, 0), chest=(8, 0, 0), head=(-4, 0, 0), hl=(.98, -.66, 1.22), fr=(-.34, .06, 0, 0, -36), hr=(-1.02, -.60, 1.84), sr=(-.60, -.40, .70), sway=(-6, -4, 0)),
    22: dict(hips=(-.02, .02, -.36, 6, 0, 0), waist=(4, 0, 0), chest=(4, 0, 0), hl=(.94, -.60, 1.36), hr=(-1.0, -.58, 1.98), sway=(3, 3, 0), two=(0,), fr=(-.34, .06, 0, 0, -36)),
    # both fists take the club; he fills himself up
    30: dict(at=(0, 0, 0), hips=(0, .10, -.20, -4, 0, -14), waist=(-6, 0, -6), chest=(-10, 0, -10), head=(8, 0, 4), hr=(-.36, -.46, 2.94), pr=(-.9, .1, .1), sr=(-.10, .74, .66), hl=(.10, -.50, 2.90), pl=(.9, .1, .1), sl=(-.1, .7, .6), two=(1,), fl=(.26, -.14, 0, 0, 26)),
    35: dict(at=(0, -.12, 0), hips=(0, .16, -.10, -8, 0, -16), waist=(-8, 0, -6), chest=(-14, 0, -10), head=(12, 0, 4), hr=(-.30, -.28, 3.22), sr=(-.06, .84, .50), hl=(.16, -.3, 3.1), two=(1,), sway=(5, 3, 0), fr=(-.34, .06, 0, 0, -36)),
    40: dict(at=(0, -.80, 0), hips=(0, -.10, -.34, 18, 0, 6), waist=(12, 0, 2), chest=(18, 0, 4), head=(-14, 0, 0), hr=(-.14, -1.02, 1.62), pr=(-.8, .3, .3), sr=(.02, -.90, -.30), hl=(.12, -.9, 1.6), pl=(.8, .3, .3), sl=(0, -.9, -.3), two=(1,), fl=(.26, -.44, 0, 0, 18), fr=(-.34, .52, 0, 0, -40), sway=(-8, -4, 0)),
    42: dict(at=(0, -.84, 0), hips=(0, -.12, -.46, 22, 0, 6), waist=(14, 0, 2), chest=(20, 0, 4), head=(-20, 0, 0), hr=(-.12, -1.04, 1.40), sr=(.02, -.90, -.36), two=(1,), fl=(.26, -.44, 0, 0, 18), fr=(-.34, .52, 0, 0, -40)),
    54: dict(at=(0, -.84, 0), hips=(0, -.12, -.44, 21, 0, 6), waist=(13, 0, 2), chest=(19, 0, 4), head=(-20, 0, 0), hr=(-.12, -1.04, 1.44), pr=(-.8, .3, .3), sr=(.02, -.90, -.34), hl=(.12, -.9, 1.5), pl=(.8, .3, .3), sl=(0, -.9, -.3), two=(1,), fl=(.26, -.44, 0, 0, 18), fr=(-.34, .52, 0, 0, -40), sway=(2, 2, 0)),
    63: dict(at=(0, -.62, 0), hips=(0, .02, -.26, 6, 0, 0), waist=(2, 0, 0), chest=(2, 0, 0), head=(0, 0, 0), hr=(-.66, -.82, 1.92), pr=(-.8, .4, -.2), sr=(-.30, -.30, .90), hl=(.60, -.74, 1.60), two=(0,), sl=(-.3, -.8, .2), fl=(.26, -.40, 0, 0, 20), fr=(-.34, .44, 0, 0, -38)),
    69: dict(at=(0, -.32, 0), hips=(.10, .04, -.20, 4, 4, -4), hr=(-.98, -.62, 2.04), sr=(-.62, -.30, .72), fl=(.26, -.08, 0, 0, 24), fr=(-.30, .10, .20, 8, -36), hl=(.92, -.5, 1.5)),
    75: dict(at=(0, 0, 0), hips=(-.02, .06, -.34, 8, 0, -8), fl=(.26, -.14, 0, 0, 26), fr=(-.26, .12, 0, 0, -34), sway=(-3, -2, 0)),
}


def stepping(f, c):
    """While the body travels, the planted feet stay where they are on the ground."""
    y = c['at'][1]
    if 35 <= f <= 40:                                  # the left foot strides ahead, the right one stays behind
        t = float(smoothstep(f, 35, 40))
        c['fl'] = c['fl'] + (0, 0, .30 * math.sin(math.pi * t), 0, 0)
        c['fr'][1] = .06 - y
    if 54 < f < 75:                                    # back in two steps
        lift = lambda a_, b_: .22 * math.sin(math.pi * np.clip((f - a_) / (b_ - a_), 0, 1))
        world = lambda w0, w1, a_, b_: w0 + (w1 - w0) * float(smoothstep(f, a_, b_)) - y
        c['fl'][1], c['fl'][2] = world(-1.28, -.14, 57, 65), lift(57, 65)
        c['fr'][1], c['fr'][2] = world(-.32, .12, 65, 73), lift(65, 73)
    return c


att = bake(solve, controls(STANCE, K, L, stepping), L, chains, False, caps)
for f, B in enumerate(att):                             # the charms glow, shrivel and are gone; new ones fold out at the end
    for j, n in enumerate(charms):
        k = 1 - float(smoothstep(f, 24 + j, 31 + j)) + float(smoothstep(f, 66 + j, 74 + j))
        B.s[n] = (1, max(k, .002), 1) if k > .02 else (.002,) * 3
keys = keys_of(att, range(0, L + 1), ST)
for j, n in enumerate(burn):
    s = 19 + 2 * j
    for f, k in ((s, HIDDEN), (s + 2, .7), (s + 4, 1.1), (s + 6, .95), (s + 8, 1.12), (s + 10, 1.0), (s + 13, .6), (s + 15, HIDDEN)):
        keys[f][n] = dict(scale=k, rot=(0, 0, 0))
for i, n in enumerate(ash):
    s, a_ = 25 + i, 1.05 * i
    w = [att[f].at('club', CL.c(.55)) for f in (s, s + 5)]
    for f, k, p in ((s, HIDDEN, w[0]), (s + 2, 1, w[0] + V(.2 * math.cos(a_), .2 * math.sin(a_), .10)), (s + 7, .9, w[1] + V(.6 * math.cos(a_), .6 * math.sin(a_), .5)), (s + 12, HIDDEN, w[1] + V(.9 * math.cos(a_), .9 * math.sin(a_), .9))):
        keys[f][n] = dict(scale=k, loc=tuple(p - m.bones[n][0]), rot=(40 * (f - s) / 3, 0, 30 * (f - s)))
for f, k in ((17, HIDDEN), (19, .75), (22, 1.45), (25, 1.75), (27, HIDDEN)):
    keys[f]['fx_stamp'] = dict(scale=(k, 1, k) if k > .01 else HIDDEN)
ground_ring(keys, 17, 1.0)
for i, (n, d_, _) in enumerate(dust):
    for f, k, sc, h in ((17, .15, 0, 1), (19, .42, 1, 1.15), (22, .78, 1.25, 1), (26, 1.12, 1.5, .55), (29, 1.30, 1.6, .16), (30, 1.34, 0, 1)):
        keys[f][n] = dict(loc=tuple(d_ * k), scale=(sc, sc * h, sc) if sc else HIDDEN, rot=(0, 0, (f - 17) * (2.2 if i % 2 else -2.2)))
for f, k in ((40, HIDDEN), (42, .8), (45, 1.35), (49, 1.75), (52, 1.9), (54, HIDDEN)):
    keys[f]['fx_shock'] = dict(scale=(k, 1, k) if k > .01 else HIDDEN)
for r_, n in enumerate(fire):
    s = 40 + (2, 1, 0, 0)[r_]
    e = 58 + (0, 1, 2, 3)[r_]
    sp = (26, -34, 48, 70)[r_]
    keys[s][n] = dict(scale=HIDDEN)
    for f in range(s + 1, e + 4):
        up = float(smoothstep(f, s, s + 4))
        dn = 1 - float(smoothstep(f, e, e + 4))
        fl_ = 1 + .07 * math.sin(f * 1.35 + r_ * 1.7)
        w = (.45 + .55 * up) * (.25 + .75 * dn) * (1 + .10 * math.sin(math.pi * up) * (up < 1))
        h = max(up * (1.18 - .18 * float(smoothstep(f, s + 3, s + 7))) * fl_ * dn, .02)
        keys[f][n] = dict(scale=(w, h, w), rot=(0, 0, sp * (f - s) / 18))
    keys[e + 4][n] = dict(scale=HIDDEN, rot=(0, 0, sp * (e + 4 - s) / 18))
for i, (n, dr) in enumerate(sparks):
    s = 41 + i % 3
    for f, t in ((s, 0), (s + 2, .22), (s + 6, .60), (s + 10, .90), (s + 14, 1.15)):
        keys[f][n] = dict(loc=tuple(dr * V(1, 1, 1.7) * 1.5 * t - V(0, 0, 3.0 * t * t)), scale=HIDDEN if t in (0, 1.15) else 1.1 - .4 * t)
park(keys, L, lambda f: (0, 0, 1.6) if f < 38 or f > 62 else (0, -.9, 1.5))
m.clip('attack', L, keys, hit=41)

# ================================================================ defend: the screens snap open before him
L = 70
G_ = dict(hips=(0, .16, -.40, 6, 0, -6), waist=(4, 0, 0), chest=(4, 0, 4), head=(6, 0, 0), hl=(.62, -.92, 1.98), pl=(.9, .2, -.2), sl=(-.5, -.1, .85), hr=(-1.02, -.34, 1.92), sr=(-.72, -.24, .64), fl=(.34, -.10, 0, 0, 30), fr=(-.34, .20, 0, 0, -36), sway=(-2, -1, 0))
K = {5: dict(hips=(0, .10, -.10, 0, 0, -10), chest=(-6, 0, -8), hl=(.80, -.10, 2.50), sl=(-.4, .3, .9), head=(4, 0, 0), sway=(4, 4, 0)),
     10: G_, 29: G_, 31: {**G_, 'hips': (0, .34, -.46, 0, 0, -6), 'chest': (-2, 0, 4), 'head': (12, 0, 0), 'hl': (.60, -.70, 1.94), 'sway': (6, 4, 0)}, 38: G_, 52: G_,
     57: dict(hips=(0, .08, -.22, 4, 0, -8), hl=(.98, -.30, 1.90), sl=(-.4, -.4, .7), chest=(0, 0, 4))}
dfn = bake(solve, controls(STANCE, K, L, lambda f, c: c), L, chains, False, caps)
keys = keys_of(dfn, range(0, L + 1), ST)
for f, w, h, y, z, lean in ((6, .20, .10, .3, 0, 0), (8, .62, .70, .1, 0, 0), (10, 1, 1.10, 0, 0, -5), (12, 1, .96, 0, 0, 2), (14, 1, 1, 0, 0, 0), (28, 1, 1, 0, 0, 0), (30, 1, .97, .20, 0, -9), (33, 1, 1.01, .14, 0, 3), (37, 1, 1, .05, 0, -1), (41, 1, 1, 0, 0, 0),
                            (52, 1, 1, 0, 0, 0), (55, .9, 1.05, 0, 0, 0), (58, .5, .55, .1, 0, 0)):
    keys[f]['fx_scr'] = dict(scale=(w, h, max(w, .4)), loc=(0, y, z), rot=(lean, 0, 0))
keys[5]['fx_scr'] = keys[60]['fx_scr'] = dict(scale=HIDDEN, loc=(0, .3, 0))
for q, s in (('L', 1), ('R', -1)):                      # zigzag: the inner leaves swing towards the rival, the outer ones back
    for f, a_, b_ in ((5, 174, -174), (10, 174, -174), (13, 60, -90), (16, -14, 8), (18, 30, -48), (20, 24, -40), (28, 24, -40), (30, 44, -66), (34, 18, -34), (38, 24, -40), (47, 24, -40), (52, 174, -174), (60, 174, -174)):
        keys[f][f'sa.{q}'] = dict(rot=(0, 0, -s * a_))
        keys[f][f'sb.{q}'] = dict(rot=(0, 0, -s * b_))
for f, k in ((28, HIDDEN), (30, .7), (33, 1.25), (36, 1.55), (38, HIDDEN)):
    keys[f]['fx_wave'] = dict(scale=k)
ground_ring(keys, 9, 1.55, V(0, SY - .05, 0), .42)
for i, (n, _, a_) in enumerate(dust):                   # dust where the frame hits the ground
    x = (i - 2.5) * .62
    turn = -90 + 16 * (i - 2.5) - math.degrees(a_)      # every sheet curls away from the screen, towards the rival
    for f, k, sc, h in ((9, 0, 0, 1), (11, .5, .9, 1), (14, 1, 1.15, .95), (18, 1.4, 1.35, .45), (20, 1.5, 1.4, .15), (21, 1.5, 0, 1)):
        keys[f][n] = dict(loc=tuple(V(x * (1 + .2 * k), SY - .10 - .35 * k, .16) - m.bones[n][0]), scale=(sc, sc * h, sc) if sc else HIDDEN, rot=(0, 0, turn))
park(keys, L, lambda f: (0, 0, 1.6))
m.clip('defend', L, keys, guard=(16, 48))
rest = keys_of(idle, range(0, IDLE + 1, 2), ST)
park(rest, IDLE, lambda f: (0, .03, 1.6))
m.clip('idle', IDLE, rest, loop=True)

# ================================================================ summon: he rises from a deep squat, stamps, and the rose of fire opens round him
L = 66
sq = dict(hips=(0, .16, -.66, 20, 0, -6), waist=(12, 0, 2), chest=(14, 0, 4), head=(30, 0, 0), hr=(-1.02, -.72, 1.20), pr=(-.9, .3, .1), sr=(-.42, -.88, .04), hl=(.90, -.62, 1.04), pl=(.9, .4, .1), sl=(-.35, -.85, .10), fl=(.36, -.14, 0, 0, 34), fr=(-.36, .10, 0, 0, -40), kl=(.75, -1, 0), kr=(-.85, -1, 0))
K = {0: sq, 9: sq,
     17: dict(hips=(0, .10, -.40, 8, 0, -6), waist=(4, 0, 2), chest=(2, 0, 4), head=(-2, 0, 0), hr=(-1.10, -.62, 1.66), sr=(-.62, -.62, .42), hl=(.96, -.50, 1.36), fl=(.32, -.14, 0, 0, 30), fr=(-.32, .11, 0, 0, -37)),
     24: dict(hips=(.22, .02, -.18, 2, 14, -4), waist=(0, -6, 0), chest=(0, -8, 4), head=(4, 4, 0), hl=(1.00, -.46, 1.66), fl=(.28, -.14, 0, 0, 27), fr=(-.66, -.06, .40, 10, -40), hr=(-1.14, -.42, 2.12), sr=(-.76, -.24, .60), sway=(4, 6, 0)),
     29: dict(hips=(.36, .0, -.10, 0, 22, -4), waist=(0, -8, 0), chest=(-4, -12, 6), head=(8, 6, 0), hl=(1.16, -.40, 1.90), fl=(.26, -.14, 0, 0, 26), fr=(-1.02, -.14, .86, 14, -44), hr=(-1.16, -.36, 2.22), sr=(-.80, -.20, .55), sway=(6, 10, 0)),
     31: dict(hips=(.36, .0, -.09, 0, 22, -4), fr=(-1.04, -.14, .92, 14, -44)),
     36: dict(hips=(-.04, .02, -.48, 10, -2, 0), waist=(6, 0, 0), chest=(8, 0, 0), head=(-6, 0, 0), hl=(1.02, -.66, 1.22), fr=(-.34, .06, 0, 0, -36), hr=(-1.06, -.62, 1.82), sr=(-.60, -.40, .70), sway=(-6, -4, 0)),
     46: dict(hips=(0, .02, -.34, 6, 0, -4), waist=(2, 0, 0), chest=(-4, 0, 2), head=(-4, 0, 0), hl=(1.04, -.52, 1.46), fr=(-.34, .06, 0, 0, -36), hr=(-1.10, -.52, 2.04), sway=(3, 3, 0)),
     58: dict(hips=(0, .06, -.29, 7, 0, -8), fr=(-.28, .11, 0, 0, -34))}
smn = bake(solve, controls(STANCE, K, L, lambda f, c: c), L, chains, False, caps, fresh=True)
keys = keys_of(smn, range(0, L + 1), ST)
for f, k in ((35, HIDDEN), (37, .9), (40, 1.7), (44, 2.2), (46, HIDDEN)):
    keys[f]['fx_stamp'] = dict(scale=(k, 1, k) if k > .01 else HIDDEN)
ground_ring(keys, 35, 1.15)
for i, (n, d_, _) in enumerate(dust):
    for f, k, sc, h in ((35, .15, 0, 1), (37, .45, 1, 1.15), (40, .85, 1.25, 1), (44, 1.25, 1.5, .55), (47, 1.42, 1.6, .16), (48, 1.46, 0, 1)):
        keys[f][n] = dict(loc=tuple(d_ * k), scale=(sc, sc * h, sc) if sc else HIDDEN, rot=(0, 0, (f - 35) * (2.2 if i % 2 else -2.2)))
for r_, (n, w0, h0) in enumerate(((fire[0], 1.62, 1.15), (fire[1], 1.75, .62))):       # two rings of petals, wide enough to stand round him
    s, e = 36 + r_, 50 + r_
    for f in range(s, e + 7):
        up = float(smoothstep(f, s, s + 5)); dn = 1 - float(smoothstep(f, e, e + 6))
        w = w0 * (.55 + .45 * up) * (.80 + .20 * dn)
        h = h0 * up * dn * (1 + .07 * math.sin(f * 1.35 + r_ * 1.7))
        keys[f][n] = dict(scale=(w, max(h, .015), w) if f not in (s, e + 6) else HIDDEN, loc=tuple(-HIT), rot=(0, 0, (22 if r_ else -18) * (f - s) / 16))
for i, (n, dr) in enumerate(sparks):
    for f, t in ((37, 0), (39, .22), (43, .60), (47, .90), (51, 1.15)):
        o = V(dr[0], dr[1], 0) * 1.5
        keys[f][n] = dict(loc=tuple(-HIT + o + dr * V(.8, .8, 1.9) * t - V(0, 0, 2.6 * t * t)), scale=HIDDEN if t in (0, 1.15) else 1.1 - .4 * t)
park(keys, L, lambda f: (0, 0, 1.4))
m.clip('summon', L, keys, land=36)

if __name__ == '__main__':
    if '--count' in sys.argv:
        for ln, n in sorted(COUNT.items(), key=lambda q: -q[1])[:46]:
            print(f'  line {ln}: {n} triangles')
    m.finish(ao=.26, ao_dist=.22, ao_tint='#3a3a7a', card=dict(clip='attack', frame=14, yaw=18, pitch=8, zoom=1.13, shift=(-.022, .0)))

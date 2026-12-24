"""Solhart, Dawn Paragon: a winged sun knight in layered ivory plate.

The armour is made of `shell` plates: curved patches with a raised gold rim, rivets, and lines drawn on their surface.
The motion is written as a few body controls (hips, hands, sword direction, feet, wings) that are solved here to bone
rotations; cape, tabard and plume are simulated.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('solhart', 'Solhart, Dawn Paragon', attribute='LIGHT', type='Warrior', level=7, atk=2600, defense=2100,
            accent='#ffc93d', deck='Myth', role='ace', range='melee',
            lore='He swore to stand guard until the longest night was over. When it finally ended, the first sunrise '
                 'chose to wear his armour.')

IVORY = ('#bfae90', '#f0e5cc')
PALE = ('#d0bf9d', '#faf2de')
GOLD = ('#a86210', '#ffc03a')
ENAMEL = ('#101d66', '#2b54da')
HIDE = ('#3c2012', '#7a4826')
BLUE, NAVY, SKY = '#2347c4', '#0f1a55', '#3f6cf0'
GLOW = 'glow:#ffc53d'
CUT = '#4d3c2c'          # engraved lines
rnd = np.random.RandomState(7)
V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
clip01 = lambda x: np.clip(x, 0, 1)
Q = .62                   # mesh density of plates and lines, to stay inside the triangle budget


# ================================================================ armour kit

def merge(gs):
    gs = [g for g in gs if g is not None]
    n = np.cumsum([0] + [len(g.v) for g in gs])
    o = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return o


class Group:
    """Parts that move together. The first is the plate; the rest is what was drawn or riveted onto it."""

    def __init__(s, *items, surf=None, back=None):
        s.g, s.surf, s.back = [], surf, back
        for q in items:
            s.g += q.g if isinstance(q, Group) else [q]

    def __add__(s, o):
        return Group(s, o, surf=s.surf, back=s.back)

    def norm(s, u, v, back=False):
        """Points and outward normals on the plate."""
        fn, sg = s.back if back else s.surf
        u, v = np.asarray(u, float), np.asarray(v, float)
        h, uu, vv = .01, np.clip(u, .015, .985), np.clip(v, .015, .985)
        n = np.cross(fn(uu + h, vv) - fn(uu - h, vv), fn(uu, vv + h) - fn(uu, vv - h)) * sg
        return fn(u, v), n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)

    def line(s, path, w=.004, h=.004, col=GOLD, n=0, closed=False, taper=True, off=0.0, mat='metal', back=False, sm=False):
        """Raised (or, with col=CUT, engraved) line through (u, v) points on the plate."""
        p = np.asarray(path, float)
        if closed:
            p = np.vstack([p, p[:1]])
        if n:
            n = max(int(round(n * Q)), 1 if n < 4 else 2)
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            t = np.linspace(0, d[-1], n + 1)
            p = np.stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])], 1)
        if closed:
            p = p[:-1]
        P, N = s.norm(p[:, 0], p[:, 1], back)
        s.g.append(ridge(P + N * off, N, w, h, col, closed, taper, mat))
        return s

    def draw(s, u0, v0, pts, **kw):
        """Like line, with the points in metres round (u0, v0)."""
        fn, _ = s.back if kw.get('back') else s.surf
        a = lambda u, v: fn(np.array(u), np.array(v))
        lu, lv = kw.pop('span', None) or (np.linalg.norm(a(u0 + .02, v0) - a(u0 - .02, v0)) / .04,
                                          np.linalg.norm(a(u0, v0 + .02) - a(u0, v0 - .02)) / .04)
        p = np.asarray(pts, float)
        return s.line(np.stack([u0 + p[:, 0] / lu, v0 + p[:, 1] / lv], 1), **kw)

    def studs(s, uv, r=.007, col=('#c9943a', '#fff0c0'), off=0.0, back=False):
        uv = np.asarray(uv, float)
        P, N = s.norm(uv[:, 0], uv[:, 1], back)
        s.g.append(rivets(P + N * off, N, r, col))
        return s


for _n in ('move', 'rot', 'scale', 'aim', 'warp'):
    setattr(Group, _n, (lambda n: lambda s, *a, **k: ([getattr(g, n)(*a, **k) for g in s.g], s)[1])(_n))
for _n in ('paint', 'grad', 'tint', 'use', 'surface'):
    setattr(Group, _n, (lambda n: lambda s, *a, **k: (getattr(s.g[0], n)(*a, **k), s)[1])(_n))


def add(g, bone=None, mirror=False, **kw):
    """Attach a part or a group. Parts of one material on one bone are joined first."""
    gs = Group(g).g
    key = lambda q: (q.mat, q.sharp, q.surf)
    for k in dict.fromkeys(key(q) for q in gs):
        m.add(merge([q for q in gs if key(q) == k]), bone, mirror=mirror, **kw)


def ridge(P, N, w=.004, h=.004, col=GOLD, closed=False, taper=True, mat='metal'):
    """Thin line lying on a surface: open underneath, so it gets no ink outline of its own."""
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
    if isinstance(col, str):          # engraved: a flat dark strip
        g = Geo(np.stack([P - S * w * k + N * h * .5, P + S * w * k + N * h * .5], 1).reshape(-1, 3),
                [(2 * i, 2 * j, 2 * j + 1, 2 * i + 1) for i, j in ((i, (i + 1) % n) for i in range(n if closed else n - 1))], mat=mat, sharp=70)
        if (g.normals()[::2] * N).sum() < 0:
            g.f = [q[::-1] for q in g.f]
        return g.paint(col)
    v = np.stack([P - S * w * k - N * .003, P + N * h * k, P + S * w * k - N * .003], 1).reshape(-1, 3)
    f = []
    for i in range(n if closed else n - 1):
        a, b = 3 * i, 3 * ((i + 1) % n)
        f += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    g = Geo(v, f, mat=mat, sharp=70)
    if (g.normals()[1::3] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = rgb(c0)
    g.col[1::3, :3] = rgb(c1)
    return g


def rivets(P, N, r=.007, col=('#b98430', '#fff0c0')):
    """Small domes: a shaded six-sided cap each, sunk a little so that it gets no ink ring."""
    P, N = np.atleast_2d(P), np.atleast_2d(N)
    a = np.arange(6) * np.pi / 3
    vs, fs, cs = [], [], []
    for p, n in zip(P, N):
        x = unit(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)))
        y = np.cross(n, x)
        b = len(vs) * 7
        vs.append(np.vstack([p + r * (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) - n * r * .15, p + n * r * .95]))
        cs.append([rgb(col[0])] * 6 + [rgb(col[1])])
        fs += [(b + i, b + (i + 1) % 6, b + 6) for i in range(6)]
    return Geo(np.vstack(vs), fs, np.hstack([np.vstack(cs), np.ones((7 * len(P), 1))]), 'metal', 180)


def shell(fn, nu=6, nv=4, trim=.026, lift=.011, thick=.018, edges='lrbt', col=IVORY, gold=GOLD, wrap=False,
          full=False, inside=None, out=None, mat='metal', sharp=35, studs=0, se=None, sr=.0065, surf=None):
    """Curved plate from fn(u, v) -> points, with a raised gold band along the named edges and a turned-in lip.
    studs: spacing of rivets along the band (0 = none), on the edges named by se."""
    E = 1.18
    nu = nu if nu < 5 else max(4, 2 * int(round(nu * Q / 2)))
    nv = nv if nv < 3 else max(2, int(round(nv * Q)))

    def layout(n, a, b):
        rows = [(0, 0, 1), (0, 1, 1), (0, E, 0)] if a else [(0, 0, 0)]
        for k in range(1, n):
            f = k / n
            rows.append((f, (E * (1 - f) if a else 0) - (E * f if b else 0), 0))
        rows += [(1, -E, 0), (1, -1, 1), (1, 0, 1)] if b else [(1, 0, 0)]
        q = np.array(rows, float)
        return q[:, 0], q[:, 1], q[:, 2] > 0
    if wrap:
        ua, ub, um = np.arange(nu) / nu, np.zeros(nu), np.zeros(nu, bool)
    else:
        ua, ub, um = layout(nu, 'l' in edges, 'r' in edges)
    va, vb, vm = layout(nv, 'b' in edges, 't' in edges)
    s = np.linspace(0, 1, 17)
    span = lambda p: np.linalg.norm(np.diff(p, axis=0), axis=1).sum(0)
    ul = np.array([span(fn(s, np.full(17, a))) for a in np.clip(va + vb * .1, .02, .98)])
    vl = np.array([span(fn(np.full(17, a), s)) for a in np.clip(ua + ub * .1, .02, .98)])
    wu, wv = np.clip(trim / np.maximum(ul, 1e-3), 0, .3), np.clip(trim / np.maximum(vl, 1e-3), 0, .3)
    u = ua[:, None] + ub[:, None] * wu[None]
    v = va[None] + vb[None] * wv[:, None]
    p = fn(u, v)
    h = .01
    uu, vv = (u if wrap else np.clip(u, .02, .98)), np.clip(v, .02, .98)
    n = np.cross(fn(uu + h, vv) - fn(uu - h, vv), fn(uu, vv + h) - fn(uu, vv - h))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    ref = np.broadcast_to(np.asarray(out, float), p.shape) if out is not None else p - (
        inside(v) if inside else p.mean((0, 1)))
    flip = (n * ref).sum() < 0
    if flip:
        n = -n
    band = um[:, None] | vm[None]
    top, back = p + n * (lift * band)[..., None], p - n * thick
    a, b = p.shape[:2]
    cc = np.where(band[..., None], mix(*gold, v), mix(*col, v))
    pts, cols, faces = [top.reshape(-1, 3)], [cc.reshape(-1, 3)], []
    ix = lambda i, j: (i % a) * b + j

    def quad(*q):
        q = [k for i, k in enumerate(q) if k != q[i - 1]]
        if len(q) > 2:
            faces.append(tuple(q[::-1] if flip else q))
    ni = a if wrap else a - 1
    for i in range(ni):
        for j in range(b - 1):
            quad(ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1))
    base = a * b
    pts.append(back.reshape(-1, 3))
    cols.append(cc.reshape(-1, 3) * .55)
    bx = lambda i, j: base + ix(i, j)
    if full:
        for i in range(ni):
            for j in range(b - 1):
                quad(bx(i, j + 1), bx(i + 1, j + 1), bx(i + 1, j), bx(i, j))
    lip = not full and b > 2 and (wrap or a > 2)
    for i in range(ni):
        quad(bx(i, 0), bx(i + 1, 0), ix(i + 1, 0), ix(i, 0))
        quad(ix(i, b - 1), ix(i + 1, b - 1), bx(i + 1, b - 1), bx(i, b - 1))
        if lip:
            quad(bx(i, 1), bx(i + 1, 1), bx(i + 1, 0), bx(i, 0))
            if b > 3:
                quad(bx(i, b - 1), bx(i + 1, b - 1), bx(i + 1, b - 2), bx(i, b - 2))
    if not wrap:
        for j in range(b - 1):
            quad(bx(0, j), ix(0, j), ix(0, j + 1), bx(0, j + 1))
            quad(ix(a - 1, j), bx(a - 1, j), bx(a - 1, j + 1), ix(a - 1, j + 1))
            if lip and a > 3 and 0 < j < b - 2:
                quad(bx(1, j), bx(0, j), bx(0, j + 1), bx(1, j + 1))
                quad(bx(a - 1, j), bx(a - 2, j), bx(a - 2, j + 1), bx(a - 1, j + 1))
    vs, cs = np.vstack(pts), np.vstack(cols)
    # Two parts: the field, and the gold band, which carries its own engraving.
    flag = np.r_[band.ravel(), np.zeros(a * b, bool)]
    gilt = [flag[list(q)].all() for q in faces]
    # Unbent coordinates in metres, so that baked patterns are not stretched.
    flat = np.stack([(u - .5) * ul.mean(), 0 * u, (v - .5) * vl.mean()], -1).reshape(-1, 3)
    flat = np.vstack([flat, flat])
    parts = []
    for w in (False, True):
        fs = [q for q, k in zip(faces, gilt) if k == w]
        if not fs:
            continue
        used = np.unique([i for q in fs for i in q])
        new = np.full(len(vs), -1)
        new[used] = np.arange(len(used))
        k = Geo(vs[used], [tuple(new[list(q)]) for q in fs], np.hstack([cs[used], np.ones((len(used), 1))]), mat, sharp)
        k.p0 = flat[used]
        if w and mat == 'metal':
            k.surface('engraved', .22, .5)
        elif not w and surf:
            k.surface(*surf)
        parts.append(k)
    g = Group(*parts, surf=(fn, -1 if flip else 1))
    if studs:
        uv = []
        for e in se or edges:
            t = np.linspace(0, 1, 60)
            f = trim / 2 / (vl if e in 'bt' else ul).mean()
            P = (np.stack([t, np.full(60, f if e == 'b' else 1 - f)], 1) if e in 'bt' else
                 np.stack([np.full(60, f if e == 'l' else 1 - f), t], 1))
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fn(P[:, 0], P[:, 1]), axis=0), axis=1))]
            k = max(int(d[-1] / studs), 1)
            q = np.arange(k) / k * d[-1] if wrap else (np.arange(k) + .5) / k * d[-1]
            tt = np.interp(q, d, t)
            uv += [(x, P[0, 1]) if e in 'bt' else (P[0, 0], x) for x in tt]
        g.studs(uv, sr, off=lift)
    return g


def curve(pts):
    s = spline(pts, 8) if len(pts) > 2 else np.asarray(pts, float)
    t = np.linspace(0, 1, len(s))
    return lambda v: np.stack([np.interp(v, t, s[:, k]) for k in range(s.shape[1])], -1)


def limb_fn(path, r, th=(-180, 180), front=(0, -1, 0), ridge=0, rw=50, lo=None, hi=None, sq=1.0):
    P = np.asarray(path, float)
    a = unit(P[-1] - P[0])
    F = unit(np.asarray(front, float) - a * np.dot(front, a))
    S = np.cross(a, F)
    C, R = curve(P), curve([(q, q) if np.isscalar(q) else q for q in r])
    none = lambda t: np.zeros_like(t)
    lo, hi = lo or none, hi or none

    def fn(u, v):
        t = th[0] + (th[1] - th[0]) * u
        q, w = np.radians(t), R(v)
        k = 1 + ridge * np.clip(1 - np.abs(t) / rw, 0, 1) ** 1.3
        c, s = np.cos(q), np.sin(q)
        if sq != 1:
            c, s = np.sign(c) * np.abs(c) ** sq, np.sign(s) * np.abs(s) ** sq
        return (C(v) + (c * w[..., 0] * k)[..., None] * F + (s * w[..., 1])[..., None] * S
                + (lo(t) * (1 - v) + hi(t) * v)[..., None] * a)
    return fn, C


def limb(path, r, th=(-180, 180), front=(0, -1, 0), ridge=0, rw=50, lo=None, hi=None, sq=1.0, **kw):
    """Plate wrapped round an axis. th: degrees from the front, positive towards axis x front (+X for an upright one).
    r: radii along the path, numbers or (front, side) pairs. lo/hi(th) push the two rims along the axis, in metres."""
    fn, C = limb_fn(path, r, th, front, ridge, rw, lo, hi, sq)
    kw.setdefault('wrap', th[1] - th[0] >= 359)
    return shell(fn, inside=C, **kw)


LAT, LATH = V(-1, -.55, 0, .55, 1), V(0, .8, 1, .8, 0)


def blade(st, cols, curve=0.0, mat='metal', sharp=22, lite=False):
    """Two-edged blade along +Z, flat to the front. st: rows (z, left width, right width, half thickness)."""
    st = np.asarray(st, float)
    z0, L = st[0, 0], st[-1, 0] - st[0, 0]
    yc = lambda z: -curve * L * ((z - z0) / L) ** 2
    rings, col = [], []
    c = [rgb(q) for q in cols]
    for z, wl, wr, t in st:
        y = yc(z)
        if wl + wr < 1e-6:
            rings.append(V(0, y, z)[None])
            col.append(c[0])
        elif lite:
            rings.append(np.array([(-wl, y, z), (0, y - t, z), (wr, y, z), (0, y + t, z)]))
            col += [c[0], c[1], c[0], c[2]]
        else:
            rings.append(np.array([(-wl, y, z), (-wl * .55, y - t * .8, z), (0, y - t, z), (wr * .55, y - t * .8, z),
                                   (wr, y, z), (wr * .55, y + t * .8, z), (0, y + t, z), (-wl * .55, y + t * .8, z)]))
            col += [c[0], c[1], c[2], c[1], c[0], c[1], c[2], c[1]]
    g = forge._stitch(rings, True, sharp)
    g.col[:, :3] = np.array(col + [c[1]] * (len(g.v) - len(col)))
    g.mat = mat

    def face(sg):
        def fn(u, v):
            z = z0 + L * v
            a = 2 * u - 1
            wl, wr, t = (np.interp(z, st[:, 0], st[:, k]) for k in (1, 2, 3))
            h = np.interp(a, LAT, LATH) if not lite else 1 - np.abs(a)
            return np.stack([np.where(a < 0, a * wl, a * wr), yc(z) + sg * h * t, z], -1)
        return fn
    return Group(g, surf=(face(-1), 1), back=(face(1), -1))


def spike(L, w, t=.012, cols=('#ffe07a', '#e79a1c', '#ffc53a'), wide=.3, **kw):
    """Long kite: one sun ray."""
    kw.setdefault('lite', True)
    return blade([(0, w * .55, w * .55, t), (L * wide, w, w, t * 1.3), (L, 0, 0, 0)], cols, **kw)


def feather(L, w, cols=('#ffd45a', '#efe2c4', '#fffaf0'), curve=0.0, barbs=5, t=.012, back=True, line=CUT):
    """Steel feather with a spine and engraved barbs."""
    f = blade([(0, w * .45, w * .45, t), (L * .28, w * .97, w * .92, t * 1.3), (L * .58, w * .97, w * .82, t * 1.1), (L * .64, w * .90, w * .62, t),
               (L * .86, w * .5, w * .3, t * .7), (L, 0, 0, 0)], (cols[0], cols[2], cols[1]), curve=curve, lite=True).surface('feather', .5)
    for sd in ((False, True) if back else (False,)):
        f.line([(.5, .03), (.5, .5), (.5, .93)], w=w * .13, h=.004, col=('#b8791c', '#ffe28a'), back=sd)
        for i in range(barbs):
            v = .12 + .62 * i / max(barbs - 1, 1)
            for q in (-1, 1):
                f.line([(.5 + q * .08, v), (.5 + q * .42, v + .09)], w=.0032, h=.004, col=line, back=sd)
    return f


def sun(r0, r1, n, w, t=.012, alt=.7, phase=0, cols=('#ffe07a', '#d98a16', '#ffc53a')):
    """Ring of rays in the XZ plane, front to -Y."""
    return Group(merge([spike((r1 - r0) * (1 if i % 2 == 0 else alt), w * (1 if i % 2 == 0 else .8), t, cols).move(0, 0, r0)
                        .rot(0, 360 * i / n + phase, 0).g[0] for i in range(n)]))


def flames(r0, r1, n, w, phase=0, cols=('#ffd45a', '#a8630f', '#f2a81e'), t=.01):
    """Ring of wavy rays."""
    out = []
    for i in range(n):
        L = r1 - r0
        g = blade([(0, w * .8, w * .8, t), (L * .25, w, w, t * 1.2), (L * .6, w * .65, w * .65, t), (L, 0, 0, 0)],
                  cols, lite=True).g[0]
        g.v[:, 0] += .55 * w * np.sin(g.v[:, 2] / L * 5.5) * (g.v[:, 2] / L)
        out.append(g.move(0, 0, r0).rot(0, 360 * (i + .5) / n + phase, 0))
    return Group(merge(out))


def disc(r, bulge, seg=16, thick=.02, rings=2):
    """Domed boss facing -Y, open at the back."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c = lambda k, y: np.stack([r * k * np.cos(a), np.full(seg, y), r * k * np.sin(a)], 1)
    rs = [c(1, thick / 2), c(1, -thick / 2)] + [c(k, -thick / 2 - bulge * (1 - k * k)) for k in ((.8, .45) if rings > 1 else (.6,))] + [V(0, -thick / 2 - bulge, 0)[None]]
    g = forge._stitch(rs, False, 50)
    if (g.normals()[-1] * V(0, -1, 0)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def gem(r, c=('#ff7a08', '#ffe98c'), seg=12):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    k = lambda q, y: np.stack([r * q * np.cos(a), np.full(seg, -r * y), r * q * np.sin(a)], 1)
    g = forge._stitch([k(1, -.2), k(.94, .25), k(.62, .56), V(0, -r * .72, 0)[None]], False, 180)
    if (g.normals()[-1] * V(0, -1, 0)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.grad(c[0], c[1], 'z', -r, r * .9).use(GLOW)


gold_ = lambda g, c0=GOLD[0], c1=GOLD[1], ax='z': g.grad(c0, c1, ax).use('metal')


def jewel(r, prongs=6, seg=12):
    """Gem in a pronged setting, facing -Y. Large ones are beaded."""
    big = r > .035
    out = Group(gold_(ring(r * 1.16, r * .24, seg + 4 if big else 10, 6 if big else 4).rot(90)), gem(r, seg=seg if big else 8).move(0, -r * .12, 0))
    for i in range(prongs):
        t = (i + .5) * 2 * np.pi / prongs
        d = V(math.sin(t), 0, math.cos(t))
        P = [d * r * 1.36 + V(0, r * .05, 0), d * r * 1.2 - V(0, r * .34, 0), d * r * .66 - V(0, r * .66, 0)]
        out += (gold_(tube(P, [r * .18, r * .16, 0], 5, 2, cap='none'), '#c98a20', '#ffe48a') if big else
                ridge(np.array(P), np.array([unit(d - V(0, .4, 0)), unit(d * .5 - V(0, 1, 0)), V(0, -1, 0)]), r * .2, r * .2, ('#b9801e', '#ffe48a')))
    if big:
        b = np.arange(prongs * 3) * 2 * np.pi / (prongs * 3)
        out += rivets(np.stack([np.sin(b) * r * 1.46, 0 * b, np.cos(b) * r * 1.46], 1), np.tile(V(0, -1, 0), (len(b), 1)), r * .15)
    return out


def scroll(r, turns=1.4, tail=(0, 0), n=12, flip=1, start=90):
    """Spiral for filigree, in metres. It winds in from `tail` to the origin."""
    a = np.linspace(0, 1, n)
    q = np.radians(start) + flip * a * turns * 2 * np.pi
    rr = r * (1 - a * .82)
    p = np.stack([np.cos(q) * rr, np.sin(q) * rr], 1)
    if tail != (0, 0):
        t = np.linspace(0, 1, 4)[:-1, None]
        e = np.array(tail, float)
        k = p[0] + (p[0] - p[1]) / (np.linalg.norm(p[0] - p[1]) + 1e-9) * np.linalg.norm(e - p[0]) * .5
        p = np.vstack([(1 - t) ** 2 * e + 2 * t * (1 - t) * k + t * t * p[0], p])
    return p


def strap(path, r, th, w=.03, front=(0, -1, 0), buckle=.5, **kw):
    """Leather strap with stitches and a buckle, round an axis at one height."""
    P = np.asarray(path, float)
    g = limb([P, P + V(0, 0, w)] if np.ndim(path) == 1 else path, [r, r], th, front, trim=0, edges='', thick=.008, col=HIDE, mat='cloth', nv=1, surf=('leather', .6), **kw)
    n = max(int(abs(th[1] - th[0]) / 24), 2)
    for v in (.15, .85):
        for i in range(n):
            g.line([((i + .25) / n, v), ((i + .7) / n, v)], w=.0018, h=.003, col='#d9b27a', taper=False, mat='cloth')
    b = w * .72
    g.draw(buckle, .5, [(-b * .8, -b), (b * .8, -b), (b * .8, b), (-b * .8, b)], w=.006, h=.011, closed=True)
    g.draw(buckle, .5, [(-b * .8, 0), (b * .9, 0)], w=.004, h=.012, taper=False)
    return g


def mail(fn, nu, nv, r, u=(0, 1), v=(0, 1), cols=('#7d86a8', '#e3e8f7')):
    """Rows of linked rings on a surface fn(u, v)."""
    G_ = Group(ball(.001, 3, 2), surf=(fn, 1))
    a = np.arange(6) * 2 * np.pi / 6
    out = []
    probe, n0 = G_.norm(np.array([.5]), np.array([.5]))
    for j in range(nv):
        vv = v[0] + (v[1] - v[0]) * (j + .5) / nv
        uu = u[0] + (u[1] - u[0]) * ((np.arange(nu) + .5 * (j % 2)) / nu)
        P, N = G_.norm(uu, np.full(nu, vv))
        c = P.mean(0)
        if ((P - c) * N).sum() < 0:
            N = -N
        for p, n in zip(P, N):
            x = unit(np.cross((0, 0, 1), n) + 1e-6)
            y = unit(np.cross(n, x) + n * (.28 if j % 2 else -.28))
            q = p + r * (np.outer(np.cos(a), x) + np.outer(np.sin(a), y))
            out.append(ridge(q, np.tile(n, (6, 1)), r * .32, r * .34, cols, True))
    return merge(out)


def lion(r=.07):
    """Sun-maned lion mask, facing -Y."""
    b = lambda x, y, z, s: ball(tuple(k * r for k in s), 12, 8).move(x * r, y * r, z * r)
    parts = [b(0, 0, .1, (.78, .55, .82)), b(0, -.55, -.32, (.44, .5, .34)), b(0, -.42, -.70, (.27, .32, .2))]
    for q in (1, -1):
        parts += [b(q * .46, -.2, -.18, (.34, .34, .36)), b(q * .62, .05, .72, (.2, .16, .24)), b(q * .2, -.78, -.38, (.22, .22, .18)),
                  tube([V(q * .12, -.62, .22) * r, V(q * .4, -.52, .42) * r, V(q * .72, -.2, .34) * r], [.13 * r, .15 * r, .08 * r], 8, 3)]
    parts.append(tube([V(0, -.5, .45) * r, V(0, -.78, .05) * r, V(0, -1.0, -.16) * r], [.15 * r, .15 * r, .19 * r], 8, 3))
    f = fuse(parts, voxel=r * .11, smooth=2, tris=620).use('metal', 50)
    f.grad('#a8620f', '#ffcb4a', 'z', -.8 * r, .8 * r).tint('#5a2e08', lambda v, n: .8 * smoothstep(-n[:, 2], .35, .9))
    g = Group(f)
    for q in (1, -1):
        g += ball((.15 * r, .1 * r, .07 * r), 8, 6).rot(0, q * -14, 0).move(q * .33 * r, -.56 * r, .15 * r).paint('#fff2a8').use(GLOW)
    for k, (n, L, y, p) in enumerate(((11, 1.05, .12, 0), (13, .85, -.12, 14))):
        for i in range(n):
            a = math.radians(360 * i / n + p)
            d = V(math.sin(a), 0, math.cos(a))
            s = 1.0 if d[2] > -.6 else .75
            g += blade([(0, .2 * r, .2 * r, .1 * r), (.4 * L * r, .24 * r, .2 * r, .14 * r), (L * r * s, 0, 0, 0)],
                       (('#ffe48a', '#9a5410', '#f0a41c'), ('#fff0b4', '#c07414', '#ffc53a'))[k], curve=.25, lite=True).aim(d * .62 * r + V(0, y * r, 0), d + V(0, .25, 0), (0, -1, 0))
    return g


peak = lambda h, w: (lambda t: h * np.clip(1 - np.abs(t) / w, 0, 1))
inset = lambda a, b: [(a, b), (1 - a, b), (1 - a, 1 - b), (a, 1 - b)]

# ================================================================ skeleton (T-pose)

SH, EL, WR = V(.36, .03, 1.86), V(.75, .03, 1.86), V(1.09, .03, 1.86)
HIP, KN, AN = V(.15, .02, 1.24), V(.17, 0, .69), V(.17, .03, .13)
BALL = V(.17, -.17, .035)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .02, 1.26), (0, .02, 1.38), 'root')
m.bone('waist', (0, .02, 1.38), (0, .02, 1.54), 'hips')
m.bone('chest', (0, .02, 1.54), (0, .02, 1.92), 'waist')
m.bone('neck', (0, .02, 1.95), (0, .0, 2.08), 'chest')
m.bone('head', (0, .0, 2.08), (0, .0, 2.4), 'neck')
PLP = [V(0, .04, 2.40), V(0, .17, 2.50), V(0, .32, 2.46), V(0, .42, 2.27)]
PLUME = m.chain('plume', PLP, 'head')
m.bone('pad1.L', (.2, .03, 1.93), (.5, .03, 1.98), 'chest')
m.bone('pad2.L', SH, SH + V(.2, 0, -.08), 'chest')
m.bone('arm1.L', SH, EL, 'chest')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, WR + V(.09, 0, 0), 'arm2.L')
FY = [-.026 + .036 * i for i in range(4)]         # finger rows along the grip
K0, K1, K2, K3 = V(1.158, 0, 1.892), V(1.214, 0, 1.884), V(1.228, 0, 1.832), V(1.184, 0, 1.804)
at_y = lambda p, y: V(p[0], y, p[2])
for i, y in enumerate(FY):
    m.bone(f'fga{i + 1}.L', at_y(K0, y), at_y(K1, y), 'hand.L')
    m.bone(f'fgb{i + 1}.L', at_y(K1, y), at_y(K3, y), f'fga{i + 1}.L')
T0_, T1_, T2_ = V(1.115, -.03, 1.848), V(1.145, -.062, 1.815), V(1.205, -.052, 1.80)
m.bone('fga5.L', T0_, T1_, 'hand.L')
m.bone('fgb5.L', T1_, T2_, 'fga5.L')
m.bone('leg1.L', HIP, KN, 'hips')
m.bone('leg2.L', KN, AN, 'leg1.L')
m.bone('foot.L', AN, BALL, 'leg2.L')
m.bone('toe.L', BALL, BALL + V(0, -.14, 0), 'foot.L')
m.bone('tasF.L', (.1, -.14, 1.35), (.14, -.2, 1.0), 'hips')
m.bone('tasS.L', (.18, .02, 1.35), (.3, .02, 1.0), 'hips')

HUB = V(.14, .34, 1.76)
UP, LOW = (14, 34, 53, 71), (104, 125, 146)
UPL, LOWL = (1.14, 1.52, 1.44, 1.14), (1.05, .84, .62)
TILT = .06


def vdir(al):
    a = math.radians(al)
    return unit(V(math.sin(a), TILT, math.cos(a)))


m.bone('wing1.L', HUB, HUB + V(.2, .06, .2), 'chest')
m.bone('wing2.L', HUB - V(0, 0, .1), HUB + V(.2, .06, -.2), 'chest')
VANES = []
JOINT = .54                                        # where the outer blade is hinged to the inner one
for grp, als, ls in (('wing1.L', UP, UPL), ('wing2.L', LOW, LOWL)):
    for al, L in zip(als, ls):
        k = len(VANES) + 1
        o = m.bones[grp][0] + vdir(al) * .1 + V(0, .032 * ((k - 1) % 4), 0)
        j = o + vdir(al) * L * JOINT + V(0, .1 * L * JOINT ** 2, 0)
        m.bone(f'vane{k}.L', o, j, grp)
        m.bone(f'tip{k}.L', j, j + vdir(al) * L * .4, f'vane{k}.L')
        VANES.append((k, al, L, o))

# Cape: five chains of five bones. Tabard: one chain.
CZ = [1.84, 1.60, 1.26, .92, .58, .24]


def cape_pt(s, v):
    """s across -1..1, v down 0..1 -> rest position of the cape (without folds)."""
    s, v = np.asarray(s, float), np.asarray(v, float)
    w = .30 + .10 * v + .34 * v ** 1.4
    return np.stack([s * w, .235 + .12 * v + .10 * v * v - (.10 - .06 * v) * np.abs(s) ** 2.5, 1.84 - 1.60 * v], -1)


VV = [(1.84 - z) / 1.6 for z in CZ]
m.chain('capeC', [cape_pt(0, v) for v in VV], 'chest')
m.chain('capeA', [cape_pt(.45, v) for v in VV], 'chest', '.L')
m.chain('capeB', [cape_pt(.9, v) for v in VV], 'chest', '.L')
TAB = m.chain('tab', [(0, -.185, 1.34), (0, -.225, 1.14), (0, -.245, .94), (0, -.25, .74)], 'hips')
m.mirror_bones()
m.bone('sword', (-1.17, .03, 1.845), (-1.17, -.4, 1.845), 'hand.R')
SHB = V(.92, .03, 1.86)
m.bone('shield', SHB, SHB + V(0, 0, .3), 'arm2.L')
CAPE = [[f'cape{k}{i}{s}' for i in range(1, 6)] for k, s in (('B', '.R'), ('A', '.R'), ('C', ''), ('A', '.L'), ('B', '.L'))]

# ================================================================ quilted suit and mail


def quilt(g, scale=20, amt=.006):
    """Diamond quilting: puffed cells with stitched seams."""
    n = g.normals()
    a, b = (g.v[:, 0] + g.v[:, 1]) * scale, g.v[:, 2] * scale
    if np.ptp(g.v[:, 0]) > np.ptp(g.v[:, 2]):
        a, b = (g.v[:, 1] + g.v[:, 2]) * scale, g.v[:, 0] * scale
    h = np.minimum(np.abs(np.sin((a + b) * .9)), np.abs(np.sin((a - b) * .9)))
    g.v += n * (amt * (h ** .5 - .5))[:, None]
    g.paint(NAVY).tint(BLUE, .75 * smoothstep(h, .15, .7)).tint(SKY, .35 * smoothstep(h, .75, 1))
    return g.use('cloth', 180)


m.add(quilt(tube([(0, .02, 1.2), (0, .02, 1.34), (0, .02, 1.46), (0, .02, 1.62), (0, .02, 1.8), (0, .02, 1.92), (0, .01, 2.1)],
                 [(.17, .14), (.155, .13), (.132, .115), (.2, .15), (.24, .16), (.15, .12), (.085, .085)], 14, 2)),
      bones=['hips', 'waist', 'chest', 'neck'], power=5)
m.add(quilt(tube([SH - V(.1, 0, 0), SH + V(.12, 0, 0), EL - V(.05, 0, 0), EL + V(.06, 0, 0), WR + V(.02, 0, 0)],
                 [.1, .078, .066, .064, .045], 12, 4), 26), bones=['chest', 'arm1.L', 'arm2.L'], power=8, mirror=True)
m.add(quilt(tube([HIP + V(0, 0, .02), HIP - V(0, 0, .16), KN + V(0, 0, .07), KN - V(0, 0, .07), AN - V(0, 0, .02)],
                 [.125, .115, .082, .074, .05], 14, 5), 24), bones=['hips', 'leg1.L', 'leg2.L'], power=8, mirror=True)
STEEL = ('#5d6890', '#e6ecff')
fn, _ = limb_fn([(.70, .03, 1.86), (.80, .03, 1.86)], [.071, .069], (-180, 180), (0, 0, 1))
m.add(mail(fn, 12, 2, .021, cols=STEEL), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)
fn, _ = limb_fn([(.33, .03, 1.79), (.24, .03, 1.71)], [.085, .1], (-180, 180), (0, -1, 0))
m.add(mail(fn, 12, 2, .024, cols=STEEL), bones=['chest', 'arm1.L'], power=4, mirror=True)
# Mail skirt under the hip plates.
skirt = [(0, .02, .985), (0, .02, 1.10), (0, .02, 1.22)]
skr = [(.225, .262), (.215, .245), (.18, .205)]
legs_ = ['hips', 'leg1.L', 'leg1.R', 'tab1', 'tab2']
sk = limb(skirt, skr, nu=40, nv=5, trim=0, edges='', col=(NAVY, NAVY), mat='cloth', full=True, thick=.01, sharp=180)
m.add(sk.g[0], bones=legs_, power=2.2)
m.add(mail(sk.surf[0], 19, 6, .025, u=(.26, .74), v=(-.02, .96), cols=STEEL), bones=legs_, power=2.2)

# ================================================================ torso

chest_r = [(.155, .165), (.212, .245), (.25, .315), (.235, .33), (.165, .25)]
chest_p = [(0, .02, 1.50), (0, .02, 1.61), (0, .02, 1.73), (0, .02, 1.85), (0, .02, 1.95)]
bp = limb(chest_p, chest_r, (-98, 98), ridge=.09, rw=26, nu=18, nv=9, lo=lambda t: -.10 * np.exp(-(t / 26) ** 2),
          hi=lambda t: -.05 * np.exp(-(t / 40) ** 2), studs=.05)
for q in (1, -1):         # rib flutes low on the sides
    for i in range(4):
        bp.line([(.5 + q * (.17 + .06 * i), .10 + .02 * i), (.5 + q * (.21 + .065 * i), .40)], w=.005, h=.005, col=('#a88f68', '#fffaf0'), n=4)
add(bp, 'chest')
bk = limb(chest_p, [(.15, .15), (.19, .242), (.215, .305), (.205, .32), (.15, .245)], (100, 260), nu=12, nv=6, studs=.06)
for i in range(4):
    bk.line([(.12, .18 + .1 * i), (.5, .10 + .1 * i), (.88, .18 + .1 * i)], w=.004, h=.004, col=CUT, n=12)
add(bk, 'chest')
# Placard: blue enamel over the ribs, framed in gold.
pl = limb([(0, .02, 1.475), (0, .02, 1.56), (0, .02, 1.66)], [(.168, .176), (.205, .225), (.247, .285)], (-50, 50), ridge=.10, rw=30, nu=12, nv=5,
          trim=.02, col=ENAMEL, lo=lambda t: -.085 * np.exp(-(t / 18) ** 2), hi=lambda t: -.045 * np.clip(np.abs(t) / 50, 0, 1), studs=.045)
for q in (1, -1):
    pl.draw(.5 + q * .20, .52, [(q * x, y) for x, y in scroll(.032, 1.3, (-.045, -.05), flip=-1)], w=.0042, h=.006)
    pl.draw(.5 + q * .34, .60, [(q * x, y) for x, y in scroll(.020, 1.2, (-.03, -.045), flip=-1)], w=.0034, h=.005)
    pl.draw(.5 + q * .13, .28, [(q * x, y) for x, y in scroll(.017, 1.1, (-.012, .05), flip=1, start=-90)], w=.0034, h=.005)
pl.draw(.5, .30, [(0, -.055), (0, .05)], w=.005, h=.007, n=9)
add(pl, 'chest')
# Wing-shaped pectoral plates, three to a side, the top one engraved.
for lay, (z0, z1, t0, t1, g) in enumerate(((1.63, 1.75, 20, 88, .014), (1.69, 1.83, 15, 86, .028), (1.77, 1.92, 9, 80, .044))):
    k = {0: chest_r[1:4], 1: chest_r[2:4], 2: chest_r[2:5]}[lay]
    r = [(a + g, b + g) for a, b in k]
    p = limb([(0, .02, z0), (0, .02, (z0 + z1) / 2), (0, .02, z1)], r if len(r) == 3 else r + r[-1:], (t0, t1), nu=10, nv=4,
             trim=.022, lo=lambda t, a=t0, b=t1: -.07 * np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1) ** .7) + .02,
             hi=lambda t, k=lay: (.05 if k < 2 else -.0) * np.clip((t - 40) / 50, 0, 1), col=PALE, studs=.04, se='b')
    if lay == 2:
        for i in range(7):
            a = math.radians(-62 + 20 * i)
            p.draw(.30, .30, [(.035 * math.cos(a), .035 * math.sin(a) + .02), ((.085 + .02 * (i % 2)) * math.cos(a), (.085 + .02 * (i % 2)) * math.sin(a) + .02)], w=.003, h=.003, n=4)
        p.draw(.80, .58, scroll(.027, 1.3, (-.07, -.03), flip=-1), w=.0042, h=.006)
        p.draw(.62, .30, scroll(.018, 1.2, (-.05, -.005), flip=1, start=-90), w=.0036, h=.005)
    else:
        for i in range(6):
            p.line([(.18 + .12 * i, .22), (.15 + .12 * i, .55)], w=.0035, h=.003, col=CUT, n=9)
    add(p, 'chest', mirror=True)
# Sun gem in its setting, on a ring of rays.
at = lambda g, y=-.292, z=1.735: g.rot(-6, 0, 0).move(0, y, z)
hug = lambda g: g.warp(lambda v: v + np.stack([0 * v[:, 0], 1.5 * v[:, 0] ** 2, 0 * v[:, 0]], 1))
add(hug(at(flames(.07, .175, 12, .017), -.284)), 'chest')
add(hug(at(sun(.06, .215, 12, .022, .013, .72))), 'chest')
add(at(gold_(disc(.092, .014, 20)), -.294), 'chest')
add(at(jewel(.056, 6), -.312), 'chest')
# Belly lames.
for i, (z0, z1, bn, fr, sd) in enumerate(((1.455, 1.555, 'waist', .158, .162), (1.405, 1.495, 'waist', .150, .156),
                                         (1.355, 1.445, 'waist', .148, .156), (1.315, 1.395, 'hips', .158, .168))):
    g = limb([(0, .02, z0), (0, .02, z1)], [(fr + .013, sd + .013), (fr - .012, sd - .01)], (-125, 125), nu=16, nv=2,
             ridge=.08, rw=30, edges='b', trim=.02, lo=peak(-.045, 45), studs=.045)
    g.line([(x, .55) for x in np.linspace(.04, .96, 17)], w=.003, h=.003, col=CUT)
    add(g, bn)
# Side straps that close the breastplate.
for z, f, s_ in ((1.60, .215, .25), (1.68, .238, .295)):
    add(strap((0, .02, z), (f, s_ + .006), (82, 126), .028, nu=5, buckle=.42), 'chest', mirror=True)
# Belt with buckle, plates and pouches.
bl = limb([(0, .02, 1.29), (0, .02, 1.37)], [(.187, .204), (.178, .192)], nu=32, nv=2, edges='bt', trim=.014, lift=.007, col=ENAMEL)
for i in range(20):
    u = (i + .5) / 20
    bl.draw(u, .5, [(0, -.02), (.013, 0), (0, .02), (-.013, 0)], w=.0035, h=.006, closed=True)
bl.studs([(i / 20, .5) for i in range(20)], .0065)
add(bl, 'hips')
buckle = lambda g: g.move(0, -.205, 1.325)
add(buckle(flames(.05, .10, 10, .014)), 'hips')
add(buckle(sun(.045, .125, 10, .019, .01, .72)), 'hips')
add(buckle(gold_(disc(.058, .02, 16))), 'hips')
add(buckle(jewel(.03, 4).move(0, -.028, 0)), 'hips')
add(strap((0, .02, 1.255), (.207, .225), (96, 264), .03, nu=16, buckle=.18), 'hips')
for th, w, h, d in ((108, .10, .12, .055), (146, .085, .10, .05), (-128, .11, .13, .06), (-160, .07, .085, .045)):
    pou = Group(block((w, d, h), (.86, .8), .012, 1).grad(*HIDE).use('cloth').surface('leather', .6))
    fl = plate([(-w * .53, h * .5), (-w * .56, .0), (0, -h * .22), (w * .56, .0), (w * .53, h * .5)], .012, .012, 2).grad('#4a2814', '#94592f').use('cloth').surface('leather', .6)
    pou += fl.move(0, -d * .52, 0)
    pou += rivets(V(0, -d * .52 - .022, -h * .04), V(0, -1, 0), .011)
    for q in (1, -1):
        pou += ridge(np.array([(q * w * .46, -d * .52 - .008, h * .42), (q * w * .47, -d * .52 - .010, .01)]), np.tile(V(0, -1, 0), (2, 1)), .002, .002, '#d9b27a', taper=False, mat='cloth')
    a = math.radians(th)
    n = V(math.sin(a), -math.cos(a), 0)
    pou.aim(V(0, .02, 1.225) + n * V(.255, .235, 0), (n[0] * .12, n[1] * .12, 1), n)
    add(pou, 'hips')
# Gorget: collar and two throat lames.
col_ = limb([(0, .015, 1.90), (0, .012, 1.98), (0, .0, 2.075)], [(.185, .2), (.142, .142), (.172, .174)], nu=32, nv=4,
            edges='bt', trim=.02, ridge=.1, rw=30, hi=lambda t: -.055 * np.exp(-(t / 45) ** 2) + .05 * np.clip(np.abs(t) / 180, 0, 1),
            lo=peak(-.06, 50), full=True, studs=.045)
for i in range(16):
    u = (i + .5) / 16
    col_.draw(u, .5, [(-.012, -.03), (0, .03), (.012, -.03)], w=.003, h=.004)
add(col_, 'chest')
add(limb([(0, .012, 1.90), (0, .012, 1.965)], [(.205, .21), (.165, .165)], (-75, 75), nu=10, nv=2, edges='lrb', trim=.018, ridge=.12, rw=34,
         lo=peak(-.075, 60), col=PALE, studs=.04), 'chest')
# Cloth mantle rolled over the shoulders, with brooches that hold the cape.
roll = tube([(.15, -.205, 1.90), (.235, -.12, 1.965), (.27, .03, 1.985), (.2, .17, 1.96), (0, .215, 1.93)],
            [.03, .05, .06, .06, .06], 9, 4)
a_ = np.arctan2(roll.v[:, 2] - 1.94, roll.v[:, 1]) * 3 + roll.v[:, 0] * 30
roll.v += roll.normals() * (.006 * np.sin(a_ * 2))[:, None]
add(roll.grad(NAVY, SKY, 'z', 1.86, 2.04).use('cloth', 180), 'chest', mirror=True)
for p, d, k in (((.165, -.193, 1.912), (.8, .75, .5), .037), ((.205, -.152, 1.942), (.65, .75, .5), .046), ((.246, -.098, 1.968), (.4, .9, .3), .054)):
    add(gold_(ring(k, .0075, 12, 4)).aim(p, d, (0, 0, 1)), 'chest', mirror=True)
brooch = lambda g: g.rot(0, 0, 25).move(.168, -.240, 1.895)
add(brooch(sun(.04, .082, 10, .013, .008, .8)), 'chest', mirror=True)
add(brooch(jewel(.027, 4)), 'chest', mirror=True)
for i in range(3):         # chain between the brooches
    t = np.linspace(-1, 1, 15 + 2 * i)
    P = np.stack([t * .135, -.262 - .02 * (1 - t ** 2) - .008 * i, 1.875 - (.028 + .022 * i) * (1 - t ** 2)], 1)
    add(ridge(P, np.tile(V(0, -1, .1), (len(P), 1)), .0045, .006, GOLD, taper=False), 'chest')

# ================================================================ helmet

Q = .9                    # finer plates for the head
HC = V(0, .0, 2.2)
add(ball((.100, .128, .15), 14, 8).move(*HC).paint('#0b1030').use('cloth'), 'head')
crown = [(0, 0, 2.235), (0, .004, 2.29), (0, .012, 2.345), (0, .02, 2.385), (0, .024, 2.40)]
crown_r = [(.143, .124), (.142, .121), (.112, .094), (.055, .046), (.004, .004)]
skull = lambda t: np.interp(np.abs(t), [0, 12, 40, 75, 100, 130, 180], [-.02, .02, .040, .040, -.005, -.075, -.085])
sk = limb(crown, crown_r, nu=36, nv=8, edges='b', trim=.018, lift=.007, ridge=.05, rw=24, lo=skull, col=PALE, studs=.035, sr=.005)
for i in range(1, 6):      # rays engraved up the skull, both sides
    for q in (1, -1):
        sk.line([(.5 + q * .075 * i, .22), (.5 + q * .072 * i, .52), (.5 + q * .066 * i, .80)], w=.0035, h=.004, col=GOLD if i % 2 else CUT, n=8)
for q in (1, -1):          # a small sun on each side of the nape
    for i in range(12):
        a = 2 * math.pi * i / 12
        L = .050 if i % 2 == 0 else .036
        sk.draw(.5 + q * .385, .33, [(.017 * math.cos(a), .017 * math.sin(a)), (L * math.cos(a), L * math.sin(a))], w=.0052 if i % 2 == 0 else .0036, h=.005, n=2)
    sk.draw(.5 + q * .385, .33, [(.011 * math.cos(a), .011 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], w=.004, h=.005, closed=True)
    sk.line([(.5 + q * .30, .10), (.5 + q * .47, .10)], w=.0035, h=.004, n=8)
add(sk, 'head')
# Comb: a toothed gold crest from brow to nape that carries the plume.
cp = spline([(0, -.135, 2.30), (0, -.09, 2.375), (0, 0, 2.418), (0, .09, 2.392), (0, .145, 2.31), (0, .16, 2.23)], 6)
cr = tube(cp[::2], .016, 6, 1, sharp=40)
add(gold_(cr), 'head')
for i in range(3, len(cp) - 3, 2):
    n = unit(cp[i] - V(0, .02, 2.24))
    add(gold_(rivets(cp[i] + n * .014, n, .009)), 'head')
# Brow: a heavy plate with a nasal spike, stepped in two layers, frowning over the visor.
brow_lo = lambda t: np.interp(np.abs(t), [0, 5, 13, 40, 70], [-.082, -.052, -.012, .016, .026])
brow_hi = lambda t: np.interp(np.abs(t), [0, 12, 40, 70], [.045, .015, .0, -.004])
br = limb([(0, 0, 2.232), (0, .002, 2.262), (0, .004, 2.292)], [(.158, .133), (.159, .134), (.152, .130)], (-70, 70), nu=20, nv=3, trim=.013,
          lift=.007, thick=.012, ridge=.10, rw=30, lo=brow_lo, hi=brow_hi, col=PALE, studs=.03, sr=.0042, se='t')
for q in (1, -1):
    for i in range(5):
        a = math.radians(90 - q * (14 + 13 * i))
        br.draw(.5 + q * .02, .58, [(.016 * math.cos(a), .012 * math.sin(a)), ((.055 + .028 * i) * math.cos(a), (.030 - .004 * i) * math.sin(a))], w=.0026, h=.003, n=4)
    br.draw(.5 + q * .33, .50, [(q * x, y) for x, y in scroll(.011, 1.2, (-.035, .0), flip=-1, n=9)], w=.0022, h=.003)
add(br, 'head')
br2 = limb([(0, .002, 2.278), (0, .004, 2.302), (0, .006, 2.325)], [(.153, .131), (.147, .126), (.135, .114)], (-56, 56), nu=16, nv=2, trim=.011, lift=.006,
           thick=.01, ridge=.08, rw=26, lo=lambda t: np.interp(np.abs(t), [0, 56], [.0, .006]), hi=peak(.03, 40), col=ENAMEL)
for q in (1, -1):
    for i in range(4):
        br2.line([(.5 + q * (.08 + .10 * i), .25), (.5 + q * (.05 + .09 * i), .78)], w=.0024, h=.003, n=2)
add(br2, 'head')
# Face guards: a cheek plate, a lapped rear plate and a chin bevor, with breaths, rivets and engraving.
jaw_hi = lambda t: np.interp(t, [8, 16, 40, 75, 104], [-.045, -.028, -.010, .024, .03])
jaw_lo = lambda t: np.interp(t, [8, 30, 70, 104], [-.03, -.008, .02, .0])
jaw = [(.128, .088), (.156, .117), (.158, .13)]
jaw_p = [(0, -.012, 2.055), (0, -.004, 2.12), (0, 0, 2.195)]
ch = limb(jaw_p, jaw, (8.5, 92), nu=12, nv=6, trim=.013, lift=.007, thick=.014, lo=jaw_lo, hi=jaw_hi, ridge=.12, rw=60, col=PALE, studs=.03, sr=.004, se='tr')
for i in range(5):
    for k in range(2):
        v = .56 - .105 * i + .02 * k
        ch.line([(.17 + .19 * k + .012 * i, v), (.30 + .19 * k + .004 * i, v + .055)], w=.0046, h=.0016, col='#140f26', n=3, taper=False, mat='cloth')
ch.draw(.74, .56, scroll(.018, 1.4, (-.018, -.045), flip=1, start=-60, n=12), w=.0028, h=.0035)
ch.draw(.78, .27, scroll(.011, 1.2, (-.03, .012), flip=-1, start=60, n=9), w=.0024, h=.003)
for i in range(4):
    ch.line([(.12 + .05 * i, .84), (.16 + .06 * i, .76)], w=.0022, h=.0018, col=CUT, n=2)
for i in range(6):         # rays spreading from the mouth corner under the eye
    a = math.radians(8 + 24 * i)
    ch.draw(.60, .40, [(.012 * math.cos(a), .012 * math.sin(a)), ((.036 + .010 * (i % 2)) * math.cos(a), (.034 + .010 * (i % 2)) * math.sin(a))], w=.0030, h=.0035, n=2)
add(ch, 'head', mirror=True)
# A mane of small golden flames behind the cheek.
for i in range(6):
    t = i / 5
    g = spike(.125 - .045 * t, .017 - .004 * t, .008, ('#ffe07a', '#b9700f', '#ffc53a') if i % 2 == 0 else ('#fff8e6', '#cdbb98', '#fbf3df'), wide=.35, lite=False)
    add(g.aim((.142 - .004 * t, .062 + .012 * t, 2.175 - .022 * i), (.62 - .1 * t, .72, .10 - .75 * t), (.8, -.6, 0)), 'head', mirror=True)
ck = limb([(0, .004, 2.085), (0, .004, 2.14), (0, .004, 2.215)], [(.14, .118), (.150, .132), (.152, .138)], (66, 122), nu=8, nv=3, trim=.012, lift=.006,
          thick=.012, col=IVORY, hi=lambda t: (t - 66) * -.0003, lo=lambda t: np.interp(t, [66, 94, 122], [.03, -.01, .01]), studs=.03, sr=.004)
ck.line([(.25, .25), (.5, .16), (.78, .28)], w=.003, h=.003, n=6)
ck.line([(.25, .42), (.5, .33), (.78, .45)], w=.003, h=.003, n=6)
add(ck, 'head', mirror=True)
cb = limb([(0, -.018, 2.028), (0, -.012, 2.058), (0, -.006, 2.092)], [(.122, .074), (.138, .092), (.150, .106)], (-44, 44), nu=10, nv=3, trim=.012, lift=.006,
          thick=.012, ridge=.18, rw=40, hi=lambda t: np.interp(np.abs(t), [0, 12, 44], [.02, -.004, .012]), lo=peak(-.022, 40), col=PALE, studs=.03, sr=.004)
cb.line([(.5, .25), (.5, .78)], w=.004, h=.005, n=4)
for q in (1, -1):
    cb.line([(.5 + q * .10, .30), (.5 + q * .17, .72)], w=.0028, h=.003, n=3)
    cb.line([(.5 + q * .22, .30), (.5 + q * .29, .72)], w=.0028, h=.003, n=3)
add(cb, 'head')
for i, (z0, z1, k) in enumerate(((2.015, 2.10, .044), (2.05, 2.135, .028), (2.085, 2.18, .012))):
    ng = limb([(0, .012, z0), (0, .006, z1)], [(.14 + k, .137 + k), (.13 + k * .3, .126 + k * .3)], (100, 260), nu=14, nv=2, edges='lrb', trim=.014,
              lift=.006, thick=.012, studs=.035, sr=.0045)
    ng.line([(.08, .62), (.92, .62)], w=.0028, h=.003, col=CUT, n=12)
    add(ng, 'head')


def visor(z0, z1, th, rf=.146, rs=.121, nu=7, d=0.0):
    """Glowing patch just inside the face plates. z0/z1 are functions of the angle."""
    def fn(u, v):
        t = th[0] + (th[1] - th[0]) * u
        q = np.radians(t)
        return np.stack([np.sin(q) * (rs + d), -np.cos(q) * (rf + d) * (1 + .07 * np.clip(1 - np.abs(t) / 26, 0, 1)),
                         z0(t) * (1 - v) + z1(t) * v], -1)
    return shell(fn, nu=nu, nv=1, trim=0, edges='', thick=.004, out=(0, -1, 0)).use(GLOW)


eye0, eye1 = lambda t: 2.171 + .00066 * t, lambda t: 2.171 + .00066 * t + .050 * clip01(1.04 - t / 74) ** .5
add(visor(eye0, eye1, (0, 74), nu=10).grad('#ffe98a', '#ff9d10', 'x', .02, .118), 'head', mirror=True)
core = visor(lambda t: eye0(t) + .010, lambda t: eye0(t) + .010 + .024 * clip01(1 - ((t - 26) / 24) ** 2) ** .5, (5, 50), nu=8, d=.003)
add(core.paint('#fffdf0'), 'head', mirror=True)
add(visor(lambda t: 2.075 + 0 * t, lambda t: 2.19 + 0 * t, (-5.5, 5.5), .148, nu=2).grad('#ff7a04', '#ffe98a', 'z', 2.08, 2.18), 'head')
# Hinge boss, layered, with rivets round it.
boss = lambda g: g.rot(0, 0, 90).move(.143, .018, 2.222)
bs_ = Group(gold_(disc(.046, .008, 18)), disc(.036, .010, 16).paint('#2b54da').use('metal').move(0, -.010, 0),
            sun(.012, .034, 8, .007, .005, .7).move(0, -.018, 0), gold_(disc(.017, .010, 12)).move(0, -.018, 0))
a_ = np.arange(10) * np.pi / 5
bs_ += rivets(np.stack([np.sin(a_) * .040, 0 * a_ - .016, np.cos(a_) * .040], 1), np.tile(V(0, -1, 0), (10, 1)), .0048)
add(boss(bs_), 'head', mirror=True)
# Helmet wings: long feathers with two rows of coverts over their roots.
W0 = V(.150, .03, 2.232)
for i in range(6):
    t = i / 5
    d = V(.34 + .12 * t, .62 + .42 * t, 1.0 - .92 * t)
    f = feather(.40 - .20 * t, .030 - .006 * t, ('#ffd45a', '#efe2c4', '#fffaf0'), curve=-.13, barbs=5, t=.009)
    add(f.aim(W0 + V(.005 + .004 * i, .012 * i, -.008 * i), d, (1, -.25, 0)), 'head', mirror=True)
for i in range(5):
    t = i / 4
    d = V(.40 + .1 * t, .60 + .40 * t, .95 - .85 * t)
    f = feather(.19 - .07 * t, .024, ('#fff0b8', '#d89a2c', '#ffd15a'), curve=-.1, barbs=3, t=.008, back=False, line='#7a430c')
    add(f.aim(W0 + V(.020 + .003 * i, -.006 + .012 * i, -.004 - .007 * i), d, (1, -.25, 0)), 'head', mirror=True)
for i in range(4):
    t = i / 3
    d = V(.44, .58 + .40 * t, .9 - .8 * t)
    f = feather(.095 - .02 * t, .018, ('#c8d6ff', '#1c3db4', '#4a78f4'), curve=-.08, barbs=0, t=.007, back=False)
    add(f.aim(W0 + V(.031, -.010 + .012 * i, -.004 - .007 * i), d, (1, -.25, 0)), 'head', mirror=True)
# Sunburst crest: two ranks of rays on a tiara, with a pronged gem.
TC = V(0, -.012, 2.305)
for rank, rays in enumerate((((0, .36, .027), (20, .20, .020), (40, .28, .023), (60, .17, .018), (78, .12, .014)),
                             ((10, .20, .015), (30, .17, .014), (50, .15, .013), (69, .10, .011)))):
    for a, L, w in rays:
        k = math.radians(a)
        d = V(math.sin(k), .10 + .22 * math.sin(k) + .06 * rank, math.cos(k))
        cols = ('#ffe07a', '#c97a12', '#ffc53a') if rank == 0 else ('#ffffff', '#cdbb98', '#fbf3df')
        g = spike(L, w, .012, cols, wide=.3, lite=False)
        if rank == 0:
            g.line([(.5, .06), (.5, .80)], w=.0032, h=.004, col=('#fff0b0', '#fffbe0'), n=4)
            for q in (-1, 1):
                g.line([(.5 + q * .3, .08), (.5 + q * .28, .62)], w=.0022, h=.002, col='#6e380a', n=3)
        o = TC + V(math.sin(k) * .092, -.135 + .075 * math.sin(k) ** 2 + .018 * rank, .028 + .050 * math.cos(k))
        add(g.aim(o, d, (math.sin(k) * .5, -1, .1)), 'head', mirror=a > 0)
ti = limb([(0, .004, 2.300), (0, .006, 2.330)], [(.162, .138), (.156, .130)], (-82, 82), nu=20, nv=1, trim=0, edges='', col=('#8a4c0c', '#ffc53a'), thick=.012,
          hi=lambda t: .022 * np.cos(np.radians(t)), lo=lambda t: .01 * np.cos(np.radians(t)))
ti.studs([(x, .5) for x in np.linspace(.04, .96, 21)], .0062, off=.002)
add(ti, 'head')
for a in (24, 40, 56, 70):          # sapphires and drops along the tiara
    k = math.radians(a)
    p = V(math.sin(k) * .166, -math.cos(k) * .142 + .005, 2.318 + .012 * math.cos(k))
    n = (math.sin(k), -math.cos(k), .05)
    st = gem(.012, ('#1c3db4', '#86a6ff'), 4)
    st.v = st.v * (.62, .8, 1.5)
    add(st.rot(0, 0, a).move(*p), 'head', mirror=True)
tiara = lambda g: g.rot(-12, 0, 0).move(0, -.172, 2.318)
add(tiara(gold_(disc(.044, .012, 18))), 'head')
add(tiara(jewel(.028, 6).move(0, -.018, 0)), 'head')
# Plume: horsehair in royal blue.
for i in range(46):
    t = rnd.uniform(0, 1)
    k = int(t * (len(cp) - 9)) + 4
    o, q = cp[k], rnd.uniform(-1, 1)
    L = rnd.uniform(.75, 1.05)
    pts = [o, o + V(q * .025, .05, .075) * L, o + V(q * .05, .17, .115 - .03 * t) * L, o + V(q * .065, .30 - .03 * t, .055 - .06 * t) * L,
           o + V(q * .06 + rnd.uniform(-.02, .02), .39 - .05 * t, -.10 - .09 * t) * L]
    r = rnd.uniform(.012, .019)
    g = tube(pts, [r * .7, r * 1.1, r * 1.2, r * .9, 0], 4, 2, cap='none', sharp=180)
    c = (('#13246f', '#2f5ae6'), ('#1a349a', '#5f8cff'), ('#0f1a55', '#2347c4'))[i % 3]
    m.add(g.grad(c[1], c[0], 'y').use('cloth').surface('smooth'), bones=['head'] + PLUME, power=3)
Q = .62

# ================================================================ shoulders and arms

ax0, ax1 = V(.17, .03, 1.985), V(.62, .03, 1.80)
up = V(.35, 0, 1)
along = lambda t: ax0 + (ax1 - ax0) * t


def pad(t0, t1, r, th=112, lo=None, hi=None, **kw):
    k = [along(t0), along((t0 + t1) / 2), along(t1)]
    return limb(k, r, (-th, th), front=up, lo=lo, hi=hi, **kw)


for i, (t0, t1, r, th) in enumerate(((.80, 1.16, [.158, .170, .152], 100), (.66, 1.02, [.172, .188, .172], 104), (.52, .89, [.186, .208, .192], 108),
                                     (.36, .76, [.20, .232, .216], 112))):
    g = pad(t0, t1, r, th, hi=peak(.055, 60), ridge=.06, rw=40, nu=16, nv=3, edges='rlt', trim=.022, studs=.042, se='t')
    for k in range(9):
        u = .14 + .09 * k
        g.line([(u, .50), (u, .76)], w=.0035, h=.003, col=CUT, n=2)
    add(g, 'pad2.L', mirror=True)
tp = pad(-.02, .60, [.15, .235, .264], 116, hi=peak(.10, 60), lo=peak(-.03, 80), ridge=.16, rw=45, nu=22, nv=7, trim=.030, col=PALE, studs=.045)
for q in (1, -1):
    tp.draw(.5 + q * .105, .60, [(-q * x, y) for x, y in scroll(.040, 1.5, (.03, -.12), flip=1, start=-30, n=15)], w=.0055, h=.007)
    tp.draw(.5 + q * .20, .30, [(-q * x, y) for x, y in scroll(.026, 1.3, (-.03, .09), flip=-1, start=30, n=11)], w=.0045, h=.006)
    tp.draw(.5 + q * .36, .72, [(-q * x, y) for x, y in scroll(.022, 1.2, (.06, -.05), flip=1, start=0, n=9)], w=.0042, h=.005)
    tp.line([(.5 + q * .04, .16), (.5 + q * .035, .80)], w=.0045, h=.005, n=8)
add(tp, 'pad1.L', mirror=True)
# Feathers standing on the shoulder.
for i in range(4):
    L = .42 - .065 * i
    f = feather(L, .046 - .004 * i, ('#ffe07a', '#c97d14', '#ffc53a'), curve=.10, barbs=6, t=.014, line='#7a430c')
    add(f.aim(along(.14 + .14 * i) + V(0, .03 + .025 * i, .212 + .018 * i), (.60 + .20 * i, .34, .82 - .18 * i), (0, -1, .2)), 'pad1.L', mirror=True)
for i in range(3):
    f = feather(.20 - .03 * i, .034, ('#d8e2ff', '#1c3db4', '#5684f8'), curve=.08, barbs=3, t=.012, back=False, line='#0c1650')
    add(f.aim(along(.18 + .15 * i) + V(0, .0 + .025 * i, .222 + .016 * i), (.60 + .22 * i, .28, .82 - .18 * i), (0, -1, .2)), 'pad1.L', mirror=True)
add(lion(.066).rot(14, 0, 24).move(*(along(.40) + V(.03, -.262, .045))), 'pad1.L', mirror=True)

arm = lambda x: V(x, .03, 1.86)
UPF = (0, 0, 1)
ra = limb([arm(.49), arm(.57), arm(.645)], [.098, .101, .092], front=UPF, nu=20, nv=3, edges='bt', trim=.015, lift=.008, studs=.045)
for i in range(8):
    ra.draw((i + .5) / 8, .5, [(-.02, 0), (0, .028), (.02, 0), (0, -.028)], w=.003, h=.004, closed=True)
add(ra, 'arm1.L', mirror=True)
add(limb([arm(.625), arm(.665), arm(.70)], [.090, .089, .080], front=UPF, nu=18, nv=2, edges='t', trim=.014, lift=.008, col=PALE, studs=.045), 'arm1.L', mirror=True)
# Elbow: three-part cop with a spike and a steel wing.
ec = limb([arm(.675), arm(.75), arm(.825)], [.086, .113, .086], (-100, 100), front=(0, 1, 0), nu=12, nv=4, trim=.016, ridge=.25, rw=50, col=PALE, studs=.035)
for q in (1, -1):
    ec.line([(.5 + q * .10, .3), (.5 + q * .26, .5), (.5 + q * .10, .7)], w=.004, h=.005, n=8)
add(ec, 'arm2.L', mirror=True)
for x0, x1, bn in ((.645, .70, 'arm1.L'), (.80, .855, 'arm2.L')):
    add(limb([arm(x0), arm(x1)], [.092, .092], (-86, 86), front=(0, 1, 0), nu=10, nv=1, edges='bt', trim=.012, lift=.006, ridge=.12, rw=50, studs=.05), bn, mirror=True)
add(gold_(spike(.19, .034, .026, wide=.2, lite=False).g[0], '#a86210', '#ffd45a', 'y').aim((.75, .128, 1.86), (.2, 1, .15), (0, 0, 1)), 'arm2.L', mirror=True)
for i in range(3):
    f = feather(.17 - .03 * i, .026, ('#ffe07a', '#c97d14', '#ffc53a'), barbs=3, t=.010, line='#7a430c')
    add(f.aim((.75 - .02 * i, .07, 1.955 - .008 * i), (-.55 + .5 * i, .55, .62), (-.2, -.6, 1)), 'arm2.L', mirror=True)
# Gauntlet: flared cuff, wrist lames, ridge plate, straps.
gt = limb([arm(.795), arm(.87), arm(.97), arm(1.05)], [.125, .100, .082, .072], front=UPF, nu=22, nv=6, edges='bt', trim=.018,
          lo=lambda t: -.05 * np.exp(-((np.abs(t) - 20) / 60) ** 2), col=PALE, studs=.04)
for i in range(10):
    gt.line([((i + .5) / 10, .16), ((i + .5) / 10, .42)], w=.0035, h=.004, n=4, col=GOLD if i % 2 else CUT)
for v in (.52, .60):
    gt.line([(x, v) for x in np.linspace(0, 1, 17)[:-1]], w=.0035, h=.004, closed=True)
for i in range(3):
    gt.draw(.5 + .33 * (i - 1), .78, [(-.012, -.018), (0, .02), (.012, -.018)], w=.003, h=.004)
add(gt, 'arm2.L', mirror=True)
rp = blade([(0, .024, .024, .012), (.07, .054, .054, .022), (.2, .040, .040, .020), (.31, 0, 0, 0)], ('#ffd45a', '#efe2c4', '#fff8e4'))
rp.line([(.5, .08), (.5, .85)], w=.005, h=.005, n=6)
for i in range(5):
    for q in (-1, 1):
        rp.line([(.5 + q * .10, .14 + .11 * i), (.5 + q * .40, .24 + .11 * i)], w=.003, h=.003, col=GOLD, n=2)
add(rp.rot(0, 180, 0).move(0, 0, .31).aim((.772, .03, 1.960), (1, 0, -.13), UPF), 'arm2.L', mirror=True)
add(jewel(.018, 4, 10).rot(90, 0, 0).rot(0, 0, 180).move(.85, .03, 1.985), 'arm2.L', mirror=True)
for x in (.90, .985):
    r = np.interp(x, [.87, .97, 1.05], [.103, .086, .076])
    g = limb([arm(x), arm(x + .024)], [r, r * .985], (96, 264), front=UPF, trim=0, edges='', thick=.008, col=HIDE, mat='cloth', nu=10, nv=1, surf=('leather', .6))
    g.draw(.5, .5, [(-.014, -.018), (.014, -.018), (.014, .018), (-.014, .018)], w=.004, h=.008, closed=True)
    g.draw(.5, .5, [(-.014, 0), (.016, 0)], w=.003, h=.009, taper=False)
    add(g, 'arm2.L', mirror=True)
for i, (x0, x1, r0, r1) in enumerate(((1.035, 1.085, .068, .078), (1.065, 1.115, .066, .074))):
    add(limb([arm(x0), arm(x1)], [r0, r1], front=UPF, nu=16, nv=1, edges='t', trim=.012, lift=.006, thick=.01, studs=.05, sr=.005), 'hand.L', mirror=True)
# Hand: palm, back plate with a sun, five jointed fingers closed round a grip that runs along Y.
FX, FZ = 1.17, 1.845
palm = block((.085, .150, .066), (.92, .92), .014, 1).move(1.13, .028, 1.862)
add(palm.grad('#6a4426', '#3b2314').use('cloth').surface('leather', .6), 'hand.L', mirror=True)
hb = shell(lambda u, v: np.stack([1.085 + .085 * v + .008 * np.sin(np.pi * u), .028 + (u - .5) * (.150 - .02 * (1 - v)), 1.903 + .016 * np.sin(np.pi * u) - .012 * v], -1),
           nu=8, nv=3, trim=.010, lift=.005, thick=.014, out=(0, 0, 1), col=PALE, full=True)
hb.draw(.5, .48, scroll(.018, 1.2, (0, .03)), w=.003, h=.004)
add(hb, 'hand.L', mirror=True)
PALEF = ('#f8efda', '#a8946f')
for i, y in enumerate(FY):
    ko = at_y(K0, y)
    add(gold_(disc(.016, .010, 8, .012)).aim(ko + V(-.004, 0, .014), (1, 0, 0), (0, 0, 1)), 'hand.L', mirror=True)
    for bn, a, b, w, t in ((f'fga{i + 1}.L', K0, K1, .0165, .0150), (f'fgb{i + 1}.L', K1, K2, .0160, .0145), (f'fgb{i + 1}.L', K2, K3, .0150, .0135)):
        a, b = at_y(a, y), at_y(b, y)
        d = unit(b - a)
        nrm = unit(np.cross(d, (0, 1, 0)))
        nrm = nrm if np.dot(nrm, (a + b) / 2 - V(FX - .01, y, FZ)) > 0 else -nrm
        L = np.linalg.norm(b - a)
        k = block((2 * w, 2 * t, L * 1.02), (.88, .88), .004, 1).grad(*PALEF, 'y').use('metal').move(0, 0, L / 2)
        add(k.aim(a, d, nrm), bn, mirror=True)
        cap_ = Group(gold_(block((2.3 * w, .012, L * .42), (.8, 1), 0))).move(0, -t - .002, L * .18)
        add(cap_.aim(a, d, nrm), bn, mirror=True)
for bn, a, b, w in (('fga5.L', T0_, T1_, .019), ('fgb5.L', T1_, T2_, .017)):
    d, L = unit(b - a), np.linalg.norm(b - a)
    k = Group(block((2 * w, 1.8 * w, L * 1.15), (.85, .85), .006, 1).grad(*PALEF, 'y').use('metal'), gold_(block((2.2 * w, .012, L * .4), (.8, 1), 0)).move(0, -w - .001, -L * .2))
    add(k.move(0, 0, L / 2).aim(a, d, (.2, -1, -.5)), bn, mirror=True)

# ================================================================ hips and legs

# Skirt plates: three lames each, strapped to the belt, on bones that ride up with the thigh.
for (t0, t1, bn, k) in ((13, 62, 'tasF.L', 0), (57, 122, 'tasS.L', .02)):
    c = (t0 + t1) / 2
    pt = lambda h, a=t0, b=t1: (lambda t: h * (1 - np.abs((t - (a + b) / 2) / ((b - a) / 2)) ** 1.2))
    for i, (z0, z1, r0, r1, ph, cl) in enumerate(((1.01, 1.17, .258, .222, -.085, IVORY), (1.10, 1.26, .262, .208, -.07, PALE),
                                                  (1.185, 1.355, .262, .184, -.055, PALE))):
        n_ = 2.5 * (2 - i)
        g = limb([(0, .02, z0 - k), (0, .02, (z0 + z1 - k) / 2), (0, .02, z1)], [(r0, r0 + .034 + k), ((r0 + r1) / 2, (r0 + r1) / 2 + .024 + k), (r1, r1 + .01 + k)],
                 (t0 + n_, t1 - n_), nu=10, nv=3, trim=.020, lo=pt(ph), col=cl, full=i == 0, studs=.04, se='lrb')
        g.draw(.5, .44, [(0, -.045), (.02, -.02), (0, .02), (-.02, -.02)], w=.0038, h=.005, closed=True)
        for q in (1, -1):
            g.draw(.5 + q * .24, .42, [(q * x, y) for x, y in scroll(.020, 1.2, (-.042, -.03), flip=-1, n=9)], w=.0036, h=.005)
        add(g, bn, mirror=True)
    for u in ((.25, .75) if bn[3] == 'F' else (.3, .7)):          # straps with buckles from the belt
        t = t0 + (t1 - t0) * u
        q = math.radians(t)
        n = V(math.sin(q), -math.cos(q), 0)
        P0, P1 = V(0, .02, 1.375) + n * (.192 + k * .6), V(0, .02, 1.285) + n * (.238 + k * 1.1)
        s_ = Group(block((.026, .010, .115), 1, .003, 1).grad(*HIDE).use('cloth').surface('leather', .6))
        s_ += ridge(np.array([(-.014, -.010, -.016), (.014, -.010, -.016), (.014, -.010, .016), (-.014, -.010, .016)]), np.tile(V(0, -1, 0), (4, 1)), .0045, .008, GOLD, True)
        s_ += rivets(np.array([(0, -.006, -.042), (0, -.006, .040)]), np.tile(V(0, -1, 0), (2, 1)), .0065)
        add(s_.aim((P0 + P1) / 2, P0 - P1, n), bn, mirror=True)
rb = limb([(0, .02, 1.08), (0, .02, 1.22), (0, .02, 1.35)], [(.262, .29), (.232, .25), (.18, .2)], (126, 234), nu=12, nv=4,
          trim=.022, studs=.05, lo=lambda t: -.05 * (1 - np.abs((t - 180) / 54)))
for i in range(4):
    rb.line([(.15, .25 + .16 * i), (.5, .15 + .16 * i), (.85, .25 + .16 * i)], w=.004, h=.004, col=CUT, n=10)
add(rb, 'hips')


# Tabard with an embroidered sun, and two narrow strips beside it.
def tab(u, v):
    w = .098 + .040 * v
    s = 2 * u - 1
    z = 1.345 - v * (.52 + .11 * (1 - np.abs(s)) + .022 * np.sin(u * 23))
    y = np.interp(z, [.7, .94, 1.14, 1.345], [-.262, -.262, -.242, -.200])
    return np.stack([s * w, y + .020 * np.cos(s * 6) * v + .006 * np.sin(s * 17) * v, z], -1)


tb = shell(tab, nu=18, nv=14, trim=.016, lift=.004, thick=.012, edges='lrt', col=(SKY, NAVY), gold=('#ffc23a', '#c07a14'), out=(0, -1, 0),
           full=True, mat='cloth', sharp=70)
E = dict(mat='cloth', back=False)
SUNV = .56
for i in range(16):
    a = 2 * math.pi * i / 16
    L = .080 if i % 2 == 0 else .056
    tb.draw(.5, SUNV, [((.032 + (L - .032) * t) * math.sin(a), (.032 + (L - .032) * t) * -math.cos(a)) for t in np.linspace(0, 1, 5)], w=.0062 if i % 2 == 0 else .0045, h=.004,
            col=('#b8700f', '#ffd766') if i % 2 == 0 else ('#a85c0c', '#ffb52e'), mat='cloth')
for r, w in ((.027, .0055), (.017, .005), (.007, .006)):
    tb.draw(.5, SUNV, [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], w=w, h=.004, closed=True, col=('#c07a14', '#ffe38a'), mat='cloth')
for q in (1, -1):
    for i in range(11):
        tb.draw(.5 + q * .345, .10 + .078 * i, [(0, -.013), (.008, 0), (0, .013), (-.008, 0)], w=.0024, h=.003, closed=True, col=('#a8630f', '#ffd25a'), mat='cloth')
    tb.line([(.5 + q * .27, .06), (.5 + q * .27, .90)], w=.0025, h=.003, col=('#a8630f', '#ffc94a'), n=16, mat='cloth')
    tb.draw(.5 + q * .13, .26, [(q * x, y) for x, y in scroll(.022, 1.3, (-.02, .055), flip=1, start=-90)], w=.0034, h=.003, col=('#a8630f', '#ffd25a'), mat='cloth')
    tb.draw(.5 + q * .10, .84, [(q * x, y) for x, y in scroll(.018, 1.2, (-.01, -.05), flip=-1)], w=.0032, h=.003, col=('#a8630f', '#ffd25a'), mat='cloth')
for i in range(9):          # stitched cuts in the torn hem
    u = .10 + .1 * i
    tb.line([(u, .985), (u + .01, .985 - .05 * rnd.uniform(.4, 1))], w=.002, h=.002, col='#0a1138', mat='cloth', n=2)
add(tb, bones=TAB, power=5)

leg = lambda z, dy=0: V(np.interp(z, [.13, .69, 1.24], [.17, .17, .15]), np.interp(z, [.13, .69, 1.24], [.03, 0, .02]) + dy, z)
cu = limb([leg(.80), leg(.96), leg(1.14)], [(.116, .112), (.142, .132), (.147, .137)], (-140, 140), nu=18, nv=6, ridge=.06, rw=40, trim=.020,
          lo=peak(-.05, 60), studs=.045)
for q in (1, -1):
    cu.line([(.5 + q * .04, .16), (.5 + q * .10, .5), (.5 + q * .05, .80)], w=.0045, h=.005, n=12)
    cu.draw(.5 + q * .18, .40, [(q * x, y) for x, y in scroll(.028, 1.4, (-.05, -.05), flip=-1)], w=.0042, h=.005)
    for i in range(4):
        cu.line([(.5 + q * (.29 + .04 * i), .28), (.5 + q * (.29 + .04 * i), .78)], w=.0035, h=.003, col=CUT, n=9)
add(cu, 'leg1.L', mirror=True)
for z in (.90, 1.02):
    add(strap(leg(z), (.142, .136), (136, 224), .028, nu=8), 'leg1.L', mirror=True)
for i, (z0, z1, r) in enumerate(((.775, .865, .112), (.735, .82, .106))):
    g = limb([leg(z0), leg(z1)], [(r + .004, r - .002), (r + .002, r - .004)], (-120, 120), nu=16, nv=2, ridge=.06, rw=40, trim=.016, edges='b',
             lo=peak(-.03, 60), studs=.045)
    add(g, 'leg1.L', mirror=True)
# Knee: sun-crowned cop between two wings, with a lame above and below.
kp = shell(lambda u, v: np.stack([(2 * u - 1) * np.interp(v, [0, .12, .45, .7, .85, 1], [.018, .055, .100, .088, .055, .012]),
                                  -.185 + .55 * np.abs(2 * u - 1) ** 1.8 * np.interp(v, [0, .5, 1], [.04, .10, .04]) + .30 * (v - .45) ** 2 - .018 * (1 - np.abs(2 * u - 1)),
                                  .535 + .345 * v - .03 * np.abs(2 * u - 1)], -1) + V(.17, .0, 0), nu=12, nv=8, trim=.018, col=PALE, out=(0, -1, 0), studs=.04, thick=.03)
for i in range(7):
    a = math.radians(-54 + 18 * i)
    kp.draw(.5, .50, [(.048 * math.sin(a), .048 * math.cos(a)), ((.088 + .022 * (i % 2 == 1)) * math.sin(a), (.088 + .022 * (i % 2 == 1)) * math.cos(a))], w=.0036, h=.004, n=4)
kp.line([(.5, .10), (.5, .30)], w=.005, h=.006, n=4)
add(kp, 'leg2.L', mirror=True)
add(sun(.026, .062, 10, .011, .008, .75).move(.17, -.200, .695), 'leg2.L', mirror=True)
add(jewel(.026, 5, 12).move(.17, -.208, .695), 'leg2.L', mirror=True)
for q in (1, -1):
    for i in range(4 if q > 0 else 3):
        L = (.21 if q > 0 else .13) - .03 * i
        f = feather(L, .030 - .003 * i, ('#ffe07a', '#c97d14', '#ffc53a') if i % 2 == 0 else ('#ffd45a', '#e6d7b6', '#fff8e6'), barbs=4, t=.010, line='#7a430c')
        add(f.aim((.17 + q * (.095 + .004 * i), -.045 + .012 * i, .735 - .028 * i), (q * .55, .72, .80 - .55 * i), (q, -.55, 0)), 'leg2.L', mirror=True)
# Greave: shin plate over the calf shell, straps, ankle lames.
gv = limb([leg(.13), leg(.24, .005), leg(.38, .022), leg(.50, .018), leg(.60, 0)],
          [(.072, .066), (.076, .072), (.098, .094), (.108, .102), (.1, .098)], nu=22, nv=9, edges='bt', trim=.018,
          hi=lambda t: -.06 * np.clip(np.abs(t) / 180, 0, 1) ** 2, studs=.05)
for u in (.02, .06, .94, .98):
    gv.line([(u, .30), (u, .82)], w=.004, h=.003, col=CUT, n=10)
add(gv, 'leg2.L', mirror=True)
sp = limb([leg(.20), leg(.34), leg(.48), leg(.60)], [(.094, .082), (.110, .098), (.124, .110), (.120, .108)], (-70, 70), nu=16, nv=9, ridge=.2, rw=50,
          trim=.020, lo=peak(-.07, 60), hi=peak(.03, 50), col=PALE, studs=.045)
sp.line([(.5, .10), (.5, .88)], w=.0055, h=.006, n=12)
for q in (1, -1):
    for i in range(6):
        sp.line([(.5 + q * .06, .16 + .11 * i), (.5 + q * .30, .25 + .11 * i)], w=.0036, h=.0036, col=GOLD if i % 2 == 0 else CUT, n=5)
    sp.draw(.5 + q * .20, .86, [(q * x, y) for x, y in scroll(.015, 1.2, (-.03, .0), flip=-1, n=9)], w=.003, h=.004)
add(sp, 'leg2.L', mirror=True)
for z in (.30, .42, .54):
    r = np.interp(z, [.24, .38, .50, .60], [.078, .100, .110, .102])
    add(strap(leg(z, .012 if z < .5 else .01), (r + .004, r), (66, 294), .024, nu=14, buckle=.28), 'leg2.L', mirror=True)
for i, (z0, z1, r0, r1) in enumerate(((.115, .19, .086, .084), (.15, .225, .084, .086))):
    add(limb([leg(z0), leg(z1)], [(r0 + .006, r0), (r1 + .004, r1)], (-125, 125), nu=14, nv=1, edges='b', trim=.013, lift=.006, ridge=.12, rw=40, lo=peak(-.018, 60), studs=.045),
        'leg2.L' if i else 'foot.L', mirror=True)
# Sabaton: heel cup with a spur, five lames, pointed toe, sole.
fx = .17
hc = limb([(fx, .035, .03), (fx, .035, .10), (fx, .03, .16)], [.090, .084, .092], (75, 285), nu=14, nv=3, edges='bt', trim=.014, studs=.04)
hc.line([(.15, .5), (.5, .35), (.85, .5)], w=.004, h=.004, n=10)
add(hc, 'foot.L', mirror=True)
add(gold_(spike(.13, .020, .016, wide=.2, lite=False).g[0], '#ffd45a', '#a86210', 'y').aim((fx, .115, .10), (0, 1, .55), (0, 0, 1)), 'foot.L', mirror=True)
for i, (y0, y1, r0, r1) in enumerate(((-.055, .03, .088, .110), (-.095, -.015, .078, .098), (-.135, -.055, .070, .088), (-.175, -.095, .062, .079), (-.205, -.14, .057, .069))):
    g = limb([(fx, y0, .02), (fx, y1, .025)], [(r0, .076 - .001 * i), (r1, .080)], (-94, 94), front=(0, 0, 1), nu=12, nv=2, edges='b', trim=.014, lift=.007, ridge=.1,
             rw=40, lo=peak(-.018, 60), studs=.035, sr=.0055)
    for q in (.30, .38, .62, .70):
        g.line([(q, .40), (q, .85)], w=.003, h=.003, col=CUT, n=2)
    add(g, 'foot.L' if i < 4 else 'toe.L', mirror=True)
toe = limb([(fx, -.37, .018), (fx, -.29, .015), (fx, -.21, .015), (fx, -.17, .018)], [(.012, .008), (.042, .050), (.056, .072), (.060, .076)], (-92, 92),
           front=(0, 0, 1), nu=12, nv=6, edges='t', trim=.014, ridge=.15, rw=40, col=(PALE[1], PALE[0]))
toe.line([(.5, .06), (.5, .80)], w=.0045, h=.005, n=8)
for q in (1, -1):
    toe.line([(.5 + q * .08, .12), (.5 + q * .22, .5), (.5 + q * .30, .80)], w=.0035, h=.004, n=8)
add(toe, 'toe.L', mirror=True)
sole = lambda y0, y1, w0, w1: Geo([(fx - w0, y0, .002), (fx + w0, y0, .002), (fx + w1, y1, .002), (fx - w1, y1, .002),
                                   (fx - w0, y0, .03), (fx + w0, y0, .03), (fx + w1, y1, .03), (fx - w1, y1, .03)],
                                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]).paint('#2a2030').use('cloth')
add(sole(-.17, .11, .072, .06), 'foot.L', mirror=True)
add(sole(-.31, -.17, .035, .072), 'toe.L', mirror=True)

# ================================================================ wings

VC = ('#fbc03a', '#8f4f08', '#e2920f')


def ribbed(g, n, v0, v1, w=.0055, c1='#fff0b0'):
    """Spine, chevron ribs and engraved edge lines on both faces of a vane."""
    for sd in (False, True):
        for i in range(n):
            v = v0 + (v1 - v0) * i / max(n - 1, 1)
            for q in (-1, 1):
                g.line([(.5 + q * .12, v), (.5 + q * .43, v + .075)], w=w, h=.006, col=('#8a4c0a', c1), n=2, back=sd)
        for q in (-1, 1):
            g.line([(.5 + q * .33, max(v0 - .08, .02)), (.5 + q * .33, min(v1 + .10, .9))], w=.0028, h=.003, col='#6e380a', n=6, back=sd)
    return g


for k, al, L, o in VANES:
    w = .092 if al < 90 else .072
    d, face = vdir(al), (0, -1, -.06)
    A = L * JOINT
    inner = blade([(-.06, .022, .022, .014), (A * .16, w * .72, w * .66, .024), (A * .55, w * 1.02, w * .98, .026), (A * .80, w * 1.0, w * .72, .022), (A * .88, w * .96, w * .90, .020),
                   (A * 1.08, w * .50, w * .50, .014), (A * 1.16, 0, 0, .004)], VC, curve=-.05)
    inner.tint('#6e360a', lambda v, n: .6 * (1 - smoothstep(v[:, 2], 0, L * .3)))
    ribbed(inner, 6, .26, .76)
    outer = blade([(-.10 * L, 0, 0, .004), (-.02 * L, w * .58, w * .58, .022), (.10 * L, w * .92, w * .78, .022), (.20 * L, w * .82, w * .52, .017), (.225 * L, w * .80, w * .70, .016),
                   (.34 * L, w * .54, w * .36, .011), (L * (1 - JOINT), 0, 0, 0)], VC, curve=-.05)
    outer.tint('#ffe28a', lambda v, n: .3 * smoothstep(v[:, 2], L * .15, L * .45))
    ribbed(outer, 4, .30, .62, .0045)
    fl = blade([(A * .10, .010, .010, .027), (A * .30, w * .30, w * .30, .036), (A * .72, w * .18, w * .18, .033), (A * .92, 0, 0, 0)], ('#ffd45a', '#ffa21a', '#ffe88a'), curve=-.05, mat=GLOW)
    fl2 = blade([(.03 * L, .006, .006, .026), (.09 * L, w * .20, w * .20, .029), (.22 * L, 0, 0, .012)], ('#ffd45a', '#ffa21a', '#ffe88a'), curve=-.03, mat=GLOW)
    add((inner + fl).aim(o, d, face), f'vane{k}.L', mirror=True)
    J = m.bones[f'tip{k}.L'][0]
    add((outer + fl2).aim(J, d, face), f'tip{k}.L', mirror=True)
    hinge = Group()
    for q in (-1, 1):
        hinge += Group(gold_(disc(w * .32, .010, 8, .014, 1)), rivets(V(0, -.016, 0), V(0, -1, 0), w * .13, ('#ff9414', '#ffe98c')).use(GLOW)).rot(0, 0, 0 if q < 0 else 180).move(0, q * .022, 0)
    add(hinge.aim(J, d, face), f'tip{k}.L', mirror=True)
for z, r, bn in ((0, .088, 'wing1.L'), (-.1, .072, 'wing2.L')):
    add(ball((r, r * .7, r), 12, 7).grad(*IVORY).use('metal').move(*(HUB + V(.02, 0, z))), bn, mirror=True)
    for a in (60, 90, 120):
        add(gold_(ring(r * .98, .010, 14, 3).rot(a)).move(*(HUB + V(.02, 0, z))), bn, mirror=True)
# Armoured wing arms over the vane roots.
for a, L, w, z, bn in ((42, .54, .085, .0, 'wing1.L'), (120, .38, .062, -.1, 'wing2.L')):
    for q, y in ((1, -.055), (-1, .135)):
        for i in range(3):
            f = blade([(-.05, w * .5, w * .5, .02), (L * .3, w, w * .9, .032), (L * .7, w * .6, w * .7, .02), (L, 0, 0, 0)], ('#ffcf52', '#e6d7b6', '#fff8e6'))
            f.line([(.5, .08), (.5, .88)], w=.006, h=.006, n=6)
            for j in range(4):
                for s_ in (-1, 1):
                    f.line([(.5 + s_ * .10, .18 + .12 * j), (.5 + s_ * .42, .28 + .12 * j)], w=.0036, h=.003, col=CUT if j % 2 else GOLD, n=2)
            s = 1 - .26 * i
            add(f.scale(s).aim(HUB + V(0, y - q * .020 * i, z), vdir(a + 13 * i * (1 if z == 0 else -1)), (0, -q, 0)), bn, mirror=True)
med = lambda g: g.rot(0, 0, 180).move(0, .345, 1.70)
add(med(flames(.10, .185, 12, .024)), 'chest')
add(med(sun(.09, .225, 12, .028, .013, .7)), 'chest')
add(med(gold_(disc(.112, .03, 24, .03))), 'chest')
add(med(ring(.096, .010, 24, 5).rot(90).move(0, -.022, 0).grad('#ffd45a', '#fff0b8').use('metal')), 'chest')
add(med(jewel(.046, 6).move(0, -.046, 0)), 'chest')

# ================================================================ cape

nc, nr = 61, 19
S_ = np.linspace(-1, 1, nc)
cut = np.zeros(nc)
for c0, wd, dp in ((4, 2, .15), (10, 4, .30), (16, 2, .12), (20, 2, .20), (25, 3, .27), (30, 2, .10), (35, 3, .17), (39, 4, .34), (45, 2, .15), (50, 3, .25), (56, 2, .13)):
    cut = np.maximum(cut, dp * np.clip(1 - np.abs(np.arange(nc) - c0) / wd, 0, 1) ** .8)
cut += rnd.uniform(0, .035, nc)


def cape_fn(u, v):
    s = 2 * u - 1
    v = v - np.interp(u, (S_ + 1) / 2, cut) * clip01((v - .45) / .55) ** 1.4
    p = cape_pt(s, v)
    ph = s * 14 + .9 * np.sin(s * 4) + .5 * v
    p[..., 1] += np.sin(ph) * (.010 + .050 * v) + .010 * np.sin(ph * 2.3 + 1) * v
    p[..., 0] += .020 * np.cos(ph) * v
    p[..., 1] += .006 * np.sin(v * 26 + s * 9) * smoothstep(np.abs(s), .2, .9)
    return p


U, Vv = np.meshgrid((S_ + 1) / 2, np.linspace(0, 1, nr), indexing='ij')
P = cape_fn(U, Vv)
keep_ = lambda i, j: not any(abs(i - a) + 1.4 * abs(j - b) < r for a, b, r in ((13, 15, 1.5), (32, 14, 1.3), (43, 16, 1.5), (54, 13, 1.2)))
F = [(i * nr + j, (i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1) for i in range(nc - 1) for j in range(nr - 1) if keep_(i, j)]
cape = Geo(P.reshape(-1, 3), F, sharp=180)
ph = (2 * U - 1) * 14 + .9 * np.sin((2 * U - 1) * 4) + .5 * Vv
fold, down = np.sin(ph).ravel(), Vv.ravel()
cape.paint(BLUE).tint(SKY, .55 * smoothstep(fold, .2, 1)).tint(NAVY, .75 * smoothstep(-fold, .1, 1))
cape.tint('#0b1040', .75 * smoothstep(down, .55, 1.0))
sidew = np.abs(2 * U - 1).ravel()
cape.tint('#ffbf38', ((sidew > .945) & (down < .86)) * 1.0)
cape.tint('#7a4a10', ((sidew > .945) & (down < .86) & (fold < 0)) * .5)
cape.tint('#d99a28', (down > .93) * (down < .99) * (np.repeat(rnd.uniform(0, 1, nc) > .3, nr)) * .9)
cape.solidify(.014).use('cloth')
CB = [b for c in CAPE for b in c]
add(cape, bones=CB, power=5)
# Embroidery on the outside: a great sun, a border and a hem of small rays.
cs = Group(ball(.001, 3, 2), surf=(cape_fn, 1))
probe = cs.norm(np.array([.5]), np.array([.5]))[1]
if probe[0, 1] < 0:
    cs.surf = (cape_fn, -1)
OFF = dict(off=.0105, mat='cloth')
Y0 = .52
for i in range(24):
    a = 2 * math.pi * i / 24
    r0, r1 = .115, (.27 if i % 2 == 0 else .20)
    wob = (lambda t: 0) if i % 2 == 0 else (lambda t: .010 * math.sin(t * 7))
    cs.draw(.5, Y0, [((r0 + (r1 - r0) * t) * math.sin(a) + wob(t) * math.cos(a), (r0 + (r1 - r0) * t) * -math.cos(a) + wob(t) * math.sin(a)) for t in np.linspace(0, 1, 12)],
            w=.014 if i % 2 == 0 else .010, h=.005, col=('#a8630f', '#ffc94a') if i % 2 == 0 else ('#96500c', '#ffae2a'), span=(1.0, 1.6), **OFF)
for r, w in ((.100, .010), (.078, .006), (.045, .008), (.018, .010)):
    n = max(10, int(r * 200))
    cs.draw(.5, Y0, [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]], w=w, h=.005, closed=True, col=('#a8630f', '#ffd766'), span=(1.0, 1.6), **OFF)
for q in (1, -1):
    cs.line([(.5 + q * .435, .02), (.5 + q * .435, .80)], w=.005, h=.004, n=30, col=('#a8630f', '#ffc94a'), **OFF)
    for i in range(12):
        cs.draw(.5 + q * .405, .06 + .062 * i, [(0, -.026), (.012, 0), (0, .026), (-.012, 0)], w=.0036, h=.004, closed=True, col=('#a8630f', '#ffc94a'), span=(1.0, 1.6), **OFF)
    cs.draw(.5 + q * .22, .24, [(q * x, y) for x, y in scroll(.06, 1.5, (-.10, .06), flip=1, start=-60, n=16)], w=.006, h=.004, col=('#a8630f', '#ffc94a'), span=(1.0, 1.6), **OFF)
cs.g = cs.g[1:]
add(cs, bones=CB, power=5)

# ================================================================ sword (built along +Z, then laid along -Y)

GRIP = V(-1.17, .03, 1.845)
BL = 1.74   # blade tip, from the grip
sw = lambda g: add(Group(g).aim(GRIP, (0, -1, 0), (0, 0, 1)), 'sword')
flip2 = lambda f: (sw(f()), sw(Group(f()).rot(0, 0, 180)))       # the same on both faces
steel = blade([(.17, .098, .098, .020), (.21, .080, .080, .026), (.26, .076, .076, .028), (.33, .110, .110, .028), (.40, .098, .098, .028), (.60, .094, .094, .027), (.8, .092, .092, .025),
               (1.0, .091, .091, .024), (1.15, .092, .092, .023), (1.38, .122, .122, .019), (1.52, .098, .098, .015), (1.64, .052, .052, .010), (BL, 0, 0, 0)],
              ('#f2f6ff', '#7384bd', '#aebbe4'))
for sd in (False, True):
    for q in (-1, 1):
        steel.line([(.5 + q * .34, .13), (.5 + q * .34, .74), (.5 + q * .31, .88)], w=.0035, h=.003, col='#39457c', n=16, back=sd)
        for i, v in enumerate((.115, .30, .47, .62, .80)):      # nicks along the edge
            steel.line([(.5 + q * .45, v + .02 * q), (.5 + q * .37, v + .012 + .02 * q)], w=.005, h=.002, col='#4a5688', n=2, back=sd)
        for i in range(5):
            steel.line([(.5 + q * .10, .84 + .02 * i), (.5 + q * (.34 - .05 * i), .80 + .02 * i)], w=.003, h=.003, col=GOLD, n=2, back=sd)
sw(steel)
full_ = blade([(.2, .038, .038, .031), (.36, .044, .044, .036), (.9, .034, .034, .032), (1.22, .022, .022, .027), (1.36, 0, 0, .01)], ('#ffc23a', '#6a3606', '#a8630f'))
sw(full_)
# Runes: angular strokes, lit from inside, down the fuller on both faces.
NODE = V((-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)).reshape(-1, 2)
RUNES = [((0, 6, 4, 8, 2),), ((1, 7), (3, 7, 5)), ((0, 4, 6), (4, 8), (4, 2)), ((1, 7), (6, 4, 8), (0, 4, 2)), ((0, 8), (6, 2)), ((1, 5, 7, 3, 1), (7, 7.0)), ((0, 6, 5, 0), (5, 2)),
         ((3, 7, 5, 1, 3),), ((1, 7), (4, 8), (1, 5))]
runes = []
for i, gl in enumerate(RUNES):
    z = .37 + .095 * i
    k = .017 - .0009 * i
    for st in gl:
        p = [NODE[int(a)] * (k, k * 1.75) for a in st]
        if len(p) < 2 or np.allclose(p[0], p[1]):
            continue
        q = np.array([(x, -.0395 + .007 * i / 8, z + y) for x, y in p])
        runes.append(ridge(q, np.tile(V(0, -1, 0), (len(q), 1)), .0042, .004, ('#ffb020', '#fff8d0'), taper=False, mat=GLOW))
flip2(lambda: merge([g.copy() for g in runes]))
# Guard: a rising sun between two swept wings.
for q in (1, -1):
    for i, (L, a, w) in enumerate(((.30, 80, .032), (.24, 62, .027), (.18, 46, .022), (.17, 104, .022))):
        f = blade([(0, w * .7, w * .7, .020), (L * .4, w, w, .022), (L * .6, w * .85, w * .6, .018), (L * .64, w * .8, w * .7, .017), (L, 0, 0, 0)], ('#ffe07a', '#c97d14', '#ffc53a'))
        for sd in (False, True):
            f.line([(.5, .1), (.5, .9)], w=.004, h=.005, col=('#ffd45a', '#fff6cc'), n=4, back=sd)
            for j in range(4):
                for s_ in (-1, 1):
                    f.line([(.5 + s_ * .1, .22 + .13 * j), (.5 + s_ * .42, .32 + .13 * j)], w=.003, h=.003, col='#6e380a', n=2, back=sd)
        sw(f.surface('engraved', .3, .6).rot(0, q * a, 0).move(q * .045, 0, .14))
flip2(lambda: sun(.06, .145, 12, .019, .013, .7).move(0, -.004, .15))
flip2(lambda: flames(.06, .115, 12, .014).move(0, -.004, .15))
sw(gold_(ring(.070, .018, 20, 6).rot(90).move(0, 0, .15)))
flip2(lambda: rivets(np.stack([np.sin(a_) * .070, 0 * a_ - .016, np.cos(a_) * .070 + .15], 1), np.tile(V(0, -1, 0), (10, 1)), .0065))
sw(ball((.058, .054, .058), 14, 9).grad('#ff8a0c', '#fff3b0', 'z').use(GLOW).move(0, 0, .15))
for i in range(6):          # claws round the core
    a = math.pi / 3 * i
    d = V(math.sin(a), 0, math.cos(a))
    for s_ in (1, -1):
        sw(gold_(tube([d * .070 + V(0, s_ * .010, .15), d * .060 + V(0, s_ * .040, .15), d * .034 + V(0, s_ * .056, .15)], [.010, .008, 0], 4, 1, cap='none')))
grip = tube([(0, 0, -.2), (0, 0, .1)], [.021, .023], 8, 18, sharp=180)
wr = np.sin(grip.v[:, 2] * 165 + np.arctan2(grip.v[:, 1], grip.v[:, 0]))
rad_ = 1 + .12 * wr[:, None]
grip.v[:, :2] *= rad_
grip.paint(BLUE).tint(NAVY, smoothstep(-wr, 0, .8)).tint('#5f86ff', .5 * smoothstep(wr, .6, 1))
sw(grip.use('cloth'))
t_ = np.linspace(0, 1, 34)
a2 = t_ * 2 * np.pi * 4.2
sw(ridge(np.stack([np.cos(a2) * .0265, np.sin(a2) * .0265, -.185 + .27 * t_], 1), np.stack([np.cos(a2), np.sin(a2), 0 * a2], 1), .0035, .004, GOLD, taper=False))
for z in (-.185, .088):
    sw(gold_(ring(.028, .008, 14, 6).move(0, 0, z)))
sw(gold_(lathe([(0, -.275), (.02, -.268), (.040, -.250), (.046, -.228), (.038, -.206), (.026, -.194), (.024, -.18)], 14)))
flip2(lambda: jewel(.024, 4, 10).move(0, -.040, -.230))
for q in (1, -1):
    sw(gold_(spike(.075, .015, .012, lite=False).g[0]).rot(0, q * 90, 0).move(q * .040, 0, -.230))
sw(gold_(spike(.085, .017, .014, lite=False).g[0]).rot(0, 180, 0).move(0, 0, -.265))

# ================================================================ shield (built upright, facing -Y)

SHC = SHB + V(0, -.170, -.22)     # middle of the shield face
WID = curve([(.012, 0), (.115, 0), (.21, 0), (.285, 0), (.325, 0), (.335, 0), (.32, 0), (.30, 0), (.318, 0)])


def kite(k=1.0, front=0.0, top=.62, bot=-.76, tip=.075):
    def fn(u, v):
        s = 2 * u - 1
        w = WID(v)[..., 0] * k
        x = s * w
        z = (bot + (top - bot) * v) * k + v ** 6 * (tip * (1 - np.abs(s)) - .02) * k
        return np.stack([x, 1.1 * x * x + .10 * (z - .1) ** 2 - front - .035 * (1 - np.abs(s)), z], -1) + SHC
    return fn


shd = lambda g: add(g, 'shield')
s0 = shell(kite(), nu=18, nv=16, trim=.040, lift=.022, thick=.025, out=(0, -1, 0), full=True, studs=.055, sr=.011, surf=('metal', 1.2, 1.3))
for q in (1, -1):          # an engraved border and rays between rim and field
    for i in range(15):
        v = .10 + .055 * i
        s0.line([(.5 + q * .385, v), (.5 + q * .43, v + .014)], w=.005, h=.004, col=GOLD if i % 2 else CUT, n=2)
    # Battle scars.
for u, v, a, L in ((.13, .62, 62, .10), (.86, .40, -50, .13), (.84, .83, 35, .08), (.18, .33, 75, .07), (.88, .47, -58, .07)):
    d = V(math.cos(math.radians(a)), math.sin(math.radians(a))) * L / 2
    e = V(-d[1], d[0]) / L * .012
    s0.draw(u, v, [-d, d * .1, d], w=.0075, h=.0015, col='#2f2530', n=5)
    s0.draw(u, v, [-d + e, d * .1 + e, d + e], w=.0028, h=.006, col=('#a8946f', '#ffffff'), n=5)
shd(s0)
s1 = shell(kite(.77, .020), nu=18, nv=16, trim=.017, lift=.011, thick=.012, out=(0, -1, 0), col=ENAMEL, studs=.05, sr=.0065, surf=('engraved', .8, .35))
for i in range(28):        # rays engraved in the enamel, all the way to the frame
    a = 2 * math.pi * (i + .5) / 28
    r1 = min(.30, .205 / max(abs(math.sin(a)), .01)) if math.cos(a) > -.6 else min(.52, .20 / max(abs(math.sin(a)), .01) * .8)
    s1.draw(.5, .62, [(.13 * math.sin(a), .13 * math.cos(a)), (r1 * math.sin(a), r1 * math.cos(a))], w=.0035, h=.0035, col=('#0c1650', '#5f8bff') if i % 2 else GOLD, n=6)
for q in (1, -1):
    s1.draw(.5 + q * .27, .90, [(q * x, y) for x, y in scroll(.032, 1.4, (-.075, .012), flip=-1)], w=.005, h=.006)
    s1.draw(.5 + q * .22, .33, [(q * x, y) for x, y in scroll(.028, 1.4, (.035, .085), flip=1, start=-30)], w=.005, h=.006)
    s1.draw(.5 + q * .15, .22, [(q * x, y) for x, y in scroll(.019, 1.2, (.02, .07), flip=1, start=-30)], w=.0042, h=.005)
shd(s1)
s2 = shell(kite(.60, .034), nu=14, nv=14, trim=.010, lift=.007, thick=.008, out=(0, -1, 0), col=('#0b1450', '#1d3fc0'))
shd(s2)
SZ = .10
on = lambda g, z=SZ, y=-.085: Group(g).warp(lambda v: v + np.stack([0 * v[:, 0], .9 * v[:, 0] ** 2, 0 * v[:, 0]], 1)).move(*(SHC + V(0, y, z)))
rays = Group()
for i in range(16):
    L = .235 if i % 2 == 0 else .16
    g = spike(L, .036 if i % 2 == 0 else .026, .016, ('#ffe07a', '#b8700f', '#ffc53a'), lite=False)
    g.line([(.5, .08), (.5, .85)], w=.0045, h=.005, col=('#ffd45a', '#fff6cc'), n=4)
    for q in (-1, 1):
        g.line([(.5 + q * .28, .10), (.5 + q * .26, .66)], w=.003, h=.003, col='#6e380a', n=3)
    rays += g.move(0, 0, .125).rot(0, 360 / 16 * i, 0)
shd(on(rays))
shd(on(flames(.125, .30, 16, .022), y=-.076))
shd(on(gold_(disc(.150, .030, 32, .03))))
shd(on(ring(.146, .014, 32, 6).rot(90).grad('#ffd45a', '#fff0b8').use('metal'), y=-.098))
a_ = np.arange(28) * 2 * np.pi / 28
shd(on(rivets(np.stack([np.sin(a_) * .124, 0 * a_, np.cos(a_) * .124], 1), np.tile(V(0, -1, 0), (28, 1)), .0065), y=-.108))
# The sun's face.
R = .100
b_ = lambda x, y, z, s: ball(tuple(k * R for k in s), 14, 10).move(x * R, y * R, z * R)
fc = [b_(0, .10, 0, (1.02, .42, 1.08)), b_(0, -.26, -.62, (.30, .20, .20)), tube([V(0, -.30, .42) * R, V(0, -.46, .05) * R, V(0, -.66, -.16) * R], [.11 * R, .12 * R, .16 * R], 10, 4)]
for q in (1, -1):
    fc += [b_(q * .50, -.16, -.22, (.32, .26, .28)), b_(q * .15, -.42, -.18, (.13, .13, .10)),
           tube([V(q * .10, -.36, .34) * R, V(q * .42, -.36, .50) * R, V(q * .78, -.12, .36) * R], [.09 * R, .13 * R, .05 * R], 8, 4),
           tube([V(0, -.42, -.40) * R, V(q * .16, -.38, -.385) * R, V(q * .34, -.24, -.40) * R], [.075 * R, .065 * R, .02 * R], 8, 3),
           tube([V(0, -.40, -.50) * R, V(q * .14, -.36, -.50) * R, V(q * .27, -.24, -.46) * R], [.07 * R, .06 * R, .02 * R], 8, 3)]
face = fuse(fc, voxel=.0065, smooth=2, tris=2300).use('metal', 60)
face.grad('#b86e12', '#ffd257', 'z', -R, R).tint('#6e380a', lambda v, n: .85 * smoothstep(-n[:, 2], .3, .85)).tint('#fff0b0', lambda v, n: .5 * smoothstep(n[:, 2], .5, .95))
fg = Group(face)
for q in (1, -1):
    fg += ball((.20 * R, .10 * R, .085 * R), 12, 8).rot(0, q * -12, 0).move(q * .40 * R, -.30 * R, .16 * R).grad('#ffb52a', '#fffbe0', 'z').use(GLOW)
shd(on(fg, y=-.112))
g = blade([(-.60, 0, 0, 0), (-.5, .018, .018, .012), (-.30, .030, .030, .018), (-.18, .020, .020, .016), (-.10, .016, .016, .012)], ('#ffe07a', '#b8700f', '#ffc53a'))
g.line([(.5, .1), (.5, .9)], w=.005, h=.006, col=('#ffd45a', '#fff6cc'), n=6)
shd(on(g, y=-.066))
for q in (1, -1):          # corner bosses
    for z, x in ((.46, .262), (-.12, .270)):
        shd(Group(gold_(disc(.030, .014, 12)), jewel(.013, 4, 8).move(0, -.022, 0)).move(*(SHC + V(q * x, .058 if z > 0 else .055, z))))
# Back: planks, leather pad, straps and buckles.
kf = kite(.93, -.030)
bkp = Group(ball(.001, 3, 2), surf=(kf, -1))
for x in (-.7, -.42, -.14, .14, .42, .7):
    bkp.line([(.5 + x * .5, .10 + .12 * abs(x)), (.5 + x * .5, .96)], w=.004, h=.003, col='#3c2012', n=14, mat='cloth')
bkp.g = bkp.g[1:]
shd(bkp)
shd(Group(plate([(-.15, -.13), (.17, -.13), (.17, .14), (-.15, .14)], .03, .012, 2, 3).rot(0, 0, 180).grad(*HIDE).use('cloth').surface('leather', .7)).move(*(SHC + V(0, .035, .22))))
for x in (-.095, .10):
    P = [V(x, .045, .36), V(x, .200, .33), V(x, .262, .22), V(x, .200, .11), V(x, .045, .08)]
    s_ = tube([SHC + p for p in P], [(.022, .006)] * 5, 6, 3, up=(1, 0, 0), sharp=50)
    shd(s_.paint('#6a3c20').tint('#94592f', .6 * (np.abs(s_.v[:, 0] - SHC[0] - x) > .015)).use('cloth').surface('leather', .6))
    shd(rivets(np.array([SHC + V(x, .052, z) for z in (.385, .055)]), np.tile(V(0, 1, 0), (2, 1)), .012))
m.add(tube([(1.17, -.075, 1.845), (1.17, .135, 1.845)], .022, 8, 2).paint('#6a3c20').use('cloth').surface('leather', .6), 'hand.L')

# Longer legs: everything above the hip joint moves up, the legs stretch to match.
LIFT, SIZE = .15, .95
tall = lambda z: np.where(z < 1.24, z * (1 + LIFT / 1.24), z + LIFT)


def raise_(a):
    a = np.array(a, float)
    a[..., 2] = tall(a[..., 2])
    return a * SIZE


for g in m.parts:
    g.p0 = g._p0() * SIZE
    g.v = raise_(g.v)
m.bones = {b: (raise_(h), raise_(t), p) for b, (h, t, p) in m.bones.items()}

# ================================================================ motion: controls -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}


def frame3(a, b):
    a = unit(a)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


class Body:
    """Forward kinematics on rotations given about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T = {}, {}, {}, {}

    def set(s, b, q, loc=(0, 0, 0)):
        """q: rotation relative to the parent."""
        p = PAR[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b] = q, Vector(loc)
        s.R[b] = R0 @ q
        s.T[b] = T0 + R0 @ (HEAD[b] + Vector(loc)) - s.R[b] @ HEAD[b]

    def aim(s, b, R):
        """R: rotation in the world."""
        p = PAR[b]
        s.set(b, (s.R[p].inverted() if p else Quaternion()) @ R)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def two(s, up, low, end, target, pole, hinge, sign):
        """Two-bone reach. hinge: rest axis of the joint."""
        P = s.at(PAR[up], HEAD[up])
        u0, f0 = np.array(HEAD[low] - HEAD[up]), np.array(HEAD[end] - HEAD[low])
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h = sign * np.cross(u, k)
        hinge = np.asarray(hinge, float)
        s.aim(up, Mq(frame3(K - P, h) @ frame3(u0, hinge).T))
        s.aim(low, Mq(frame3(E - K, h) @ frame3(f0, hinge).T))
        return unit(E - K)


# The ready stance. Hands are measured from the hips' rest place, so they travel with the body.
STANCE = dict(
    hips=(0, .06, -.09, 0, 0, -20), waist=(-2, 0, -4), chest=(-3, 0, 2), head=(2, 0, 4),
    hr=(-.64, -.08, 1.47), pr=(-.8, .7, -.1), sd=(-.62, -.62, -.60),
    hl=(.52, -.20, 1.30), pl=(.85, .5, 0), sh=(-20, 0, 14),
    fl=(.07, -.26, 0, 12, 0), fr=(-.13, .24, 0, -48, 0), kl=(.25, -1, 0), kr=(-.75, -.8, 0),
    wu=(0, 0, 1), wd=(0, 0, 1), flex=(0, 0), grip=(0, 0))


def solve(c, ref=None):
    """One frame of controls -> Body. ref: the solved stance, for parts that follow others only in part."""
    B = Body()
    B.set('root', Quaternion())
    hl = np.array(c['hips'][:3])
    B.set('hips', quat(c['hips'][3:]), hl)
    B.set('waist', quat(c['waist']))
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    N = B.R['chest'].slerp(H, .45)
    B.aim('neck', N)
    B.aim('head', H)
    f = B.two('arm1.R', 'arm2.R', 'hand.R', hl + c['hr'], c['pr'], (0, 0, 1), -1)
    d = unit(c['sd'])
    e = np.asarray(c['se'], float) if 'se' in c and np.linalg.norm(c['se']) > .05 else f
    e = unit(e - d * np.dot(e, d))
    B.aim('hand.R', Mq(np.stack([-e, -d, np.cross(e, d)], 1)))
    B.two('arm1.L', 'arm2.L', 'hand.L', hl + c['hl'], c['pl'], (0, 0, 1), 1)
    B.set('hand.L', Quaternion())
    B.set('sword', Quaternion())
    # The shield lies flat along the forearm: turn it the shortest way until it does.
    S, f = quat(c['sh']), np.array(B.R['arm2.L'] @ Vector((1, 0, 0)))
    n = np.array(S @ Vector((0, -1, 0)))
    B.slip = float(np.dot(n, f))
    B.aim('shield', Vector(n).rotation_difference(Vector(unit(n - f * np.dot(n, f)))) @ S)
    for q, s, g in (('.L', 1, c['grip'][0]), ('.R', -1, c['grip'][1])):
        for i in range(1, 6):          # fingers: g opens the fist, in degrees, the little finger first
            o = g * (.55 + .15 * i) if i < 5 else g * .5
            ax = (0, -s, 0) if i < 5 else (0, 0, -s)
            B.set(f'fga{i}{q}', quat([a * o for a in ax]))
            B.set(f'fgb{i}{q}', quat([a * o * 1.3 for a in ax]))
        x, y, z, yaw, pitch = c['fl' if s > 0 else 'fr']
        F = quat((pitch, 0, yaw))
        ball = np.array(HEAD['toe' + q]) + (x, y, z)
        an = ball + np.array(F @ (HEAD['foot' + q] - HEAD['toe' + q]))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, an, c['kl' if s > 0 else 'kr'], (1, 0, 0), -1)
        B.aim('foot' + q, F)
        B.aim('toe' + q, quat((min(pitch, 0) if z < .02 else pitch * .6, 0, yaw)))
        # Skirt plates ride on the thigh.
        t = np.array(B.q['leg1' + q] @ (HEAD['leg2' + q] - HEAD['leg1' + q]))
        fwd, out = math.degrees(math.atan2(-t[1], -t[2])), math.degrees(math.atan2(s * t[0], -t[2]))
        B.set('tasF' + q, quat((-max(fwd - 6, 0) * .95 + max(-fwd, 0) * .1, -s * max(out - 4, 0) * .5, 0)))
        B.set('tasS' + q, quat((-fwd * .45, -s * max(out - 2, 0) * .95, 0)))
        A = B.q['arm1' + q]
        D = A @ ref.q['arm1' + q].inverted() if ref else Quaternion()
        B.set('pad1' + q, Quaternion().slerp(D, .30))
        B.set('pad2' + q, Quaternion().slerp(D, .62))
        # Wings: sweep (+ back), lift (+ down), spread, and a flex that runs out along the fan.
        for w, k, als in (('wing1', 'wu', UP), ('wing2', 'wd', LOW)):
            sw_, li, sp = c[k]
            up = B.q['chest'] @ Vector((0, 0, 1))         # when he bends low the wings stay up behind him, clear of the helmet
            B.set(w + q, quat((-.72 * max(math.degrees(math.atan2(-up[1], up[2])) - 8, 0), s * li, s * sw_)))
            for i, al in enumerate(als):
                j = i + 1 + (4 if w == 'wing2' else 0)
                fl = c['flex'][0] * math.sin(c['flex'][1] - .55 * j)
                B.set(f'vane{j}{q}', quat((fl * .7, s * ((sp - 1) * (al - als[0]) + fl), 0)))
                f2 = c['flex'][0] * math.sin(c['flex'][1] - .55 * j - .9)
                B.set(f'tip{j}{q}', quat((f2 * 1.2, s * (f2 * 1.3 + (sp - 1) * 10), 0)))
    return B


def pchip(x, y, q):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


def controls(keys, L, extra=None):
    """keys {frame: {control: value}} -> fn(frame) -> controls. Starts and ends in the stance."""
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


# ---------------------------------------------------------------- cloth

REST = [raise_([cape_pt(s, v) for v in VV]) for s in (-.9, -.45, 0, .45, .9)]
TREST = [np.array([np.array(m.bones[b][0]) for b in TAB] + [m.bones[TAB[-1]][1]])]
PREST = [np.array([np.array(m.bones[b][0]) for b in PLUME] + [m.bones[PLUME[-1]][1]])]


class Cloth:
    """Chains of points under gravity, wind and drag, held apart sideways and kept off the legs and the floor."""

    def __init__(s, rest, bone, wind, pins=1, stiff=.0, free=False):
        s.rest, s.bone, s.wind, s.pins, s.stiff, s.free = np.array(rest), bone, wind, pins, stiff, free
        s.x = s.rest.copy()
        s.p = s.x.copy()
        s.len = np.linalg.norm(np.diff(s.rest, axis=1), axis=2)
        s.side = np.linalg.norm(np.diff(s.rest, axis=0), axis=2) if len(rest) > 1 else None

    def step(s, R, T, caps, t, dt):
        goal = s.rest @ np.array(R).T + T
        a = np.array([0, 0, -13.0]) + s.wind(t, s.x)
        v = (s.x - s.p) * .945
        s.p = s.x.copy()
        s.x = s.x + v + a * dt * dt
        n = s.x.shape[1]
        w = s.stiff * np.linspace(1, 0, n)[None, :, None] ** 2
        s.x = s.x + (goal - s.x) * w
        for _ in range(5):
            s.x[:, :s.pins] = goal[:, :s.pins]
            if s.side is not None:
                d = s.x[1:] - s.x[:-1]
                L = np.linalg.norm(d, axis=2) + 1e-9
                k = np.clip(L, s.side * .72, s.side * 1.12)
                f = d * ((L - k) / L * .5)[..., None]
                s.x[:-1] += f
                s.x[1:] -= f
            for A, Bb, r in () if s.free else caps:
                ab = Bb - A
                q = np.clip(((s.x - A) @ ab) / (ab @ ab), 0, 1)
                d = s.x - (A + q[..., None] * ab)
                L = np.linalg.norm(d, axis=2) + 1e-9
                s.x += d * (np.maximum(r - L, 0) / L)[..., None]
            if not s.free:                                # it trails behind and never flips over the head
                top = goal[:, :1, 2] + .06
                s.x[..., 2] = np.minimum(s.x[..., 2], top + .15 * np.maximum(s.x[..., 2] - top, 0))
            s.x[..., 2] = np.maximum(s.x[..., 2], .05)
            for i in range(1, n):
                d = s.x[:, i] - s.x[:, i - 1]
                s.x[:, i] = s.x[:, i - 1] + d * (s.len[:, i - 1] / (np.linalg.norm(d, axis=1) + 1e-9))[:, None]
        s.x[:, :s.pins] = goal[:, :s.pins]


def capsules(B):
    out = [(B.at('hips', (0, .03, 1.26)), B.at('chest', (0, .03, 1.80)), .20), (B.at('hips', (0, .02, 1.08)), B.at('hips', (0, .02, 1.22)), .235)]
    for q, s in (('.L', 1), ('.R', -1)):
        h, k, a = (B.at(b + q, HEAD[b + q]) for b in ('leg1', 'leg2', 'foot'))
        out += [(h, k, .165), (k, a, .145)]
    return out


def cloth_pose(B, x, rest, names, par, side):
    """Chain points -> bone rotations."""
    for c, row in enumerate(names):
        a, b = max(c - 1, 0), min(c + 1, len(names) - 1)
        for i, n in enumerate(row):
            sv = lambda p: (p[b, i] + p[b, i + 1] - p[a, i] - p[a, i + 1]) if b > a else np.array(B.R[par] @ Vector((1, 0, 0)))
            s0 = (rest[b, i] - rest[a, i]) if b > a else V(1, 0, 0)
            R = frame3(x[c, i + 1] - x[c, i], sv(x)) @ frame3(rest[c, i + 1] - rest[c, i], s0).T
            B.aim(n, Mq(R))


SETTLED = {}


def bake(fn, L, loop=False, step=2, fine=(0, 0), gust=lambda f: 0.0, breeze=1.0):
    """Solve every frame, run the cloth, and return clip keys on top of the stance."""
    T0 = 80.0

    def wind(t, x):
        w = 2 * math.pi * t / (L if loop else T0)
        k = 1 if loop else 1.0
        a = np.zeros_like(x)
        ph = x[..., 0] * 2.5 - x[..., 2] * 2.2
        a[..., 1] = breeze * (3.0 + 1.3 * np.sin(w * k + ph) + .8 * np.sin(2 * w * k + ph * 1.7)) + gust(t)
        a[..., 0] = breeze * (1.0 * np.sin(w * k + 1.3 + x[..., 2] * 2) + .6)
        return a
    stance = STANCE if ref is None else None
    body = [solve(fn(f), ref) for f in range(L + 1)]
    cl = {'cape': Cloth(REST, 'chest', wind, 1, .004), 'tab': Cloth(TREST, 'hips', lambda t, x: wind(t, x) * .12, 1, .02),
          'plume': Cloth(PREST, 'head', lambda t, x: wind(t, x) * 1.2, 1, .10, free=True)}
    if SETTLED:
        for k, c in cl.items():
            c.x, c.p = SETTLED[k][0].copy(), SETTLED[k][1].copy()
    sub, dt = 4, 1 / 30 / 4
    pos = {k: [] for k in cl}
    runs = 4 if loop else 1
    for r in range(runs):
        for k in pos:
            pos[k] = [cl[k].x.copy()]
        for f in range(L):
            A, Bn = body[f], body[f + 1]
            ca, cb = capsules(A), capsules(Bn)
            for j in range(1, sub + 1):
                t = j / sub
                caps = [(a0 * (1 - t) + a1 * t, b0 * (1 - t) + b1 * t, rr) for (a0, b0, rr), (a1, b1, _) in zip(ca, cb)]
                for k, c in cl.items():
                    R = A.R[c.bone].slerp(Bn.R[c.bone], t).to_matrix()
                    T = np.array(A.T[c.bone].lerp(Bn.T[c.bone], t))
                    c.step(R, T, caps, f + t, dt)
            for k in pos:
                pos[k].append(cl[k].x.copy())
    if loop:
        for k, c in cl.items():
            SETTLED[k] = (pos[k][0].copy(), pos[k][0] - (c.x - c.p))
    for k in pos:
        for f in range(L + 1):
            if loop:
                pos[k][f] = pos[k][f] + (pos[k][0] - pos[k][L]) * (f / L) ** 1 if f else pos[k][0]
            else:
                w = float(smoothstep(f, L - 18, L))
                pos[k][f] = pos[k][f] * (1 - w) + SETTLED[k][0] * w
    out = []
    for f, B in enumerate(body):
        cloth_pose(B, pos['cape'][f], np.array(REST), CAPE, 'chest', None)
        cloth_pose(B, pos['tab'][f], np.array(TREST), [TAB], 'hips', None)
        cloth_pose(B, pos['plume'][f], np.array(PREST), [PLUME], 'head', None)
        out.append(B)
    keep = sorted({f for f in range(0, L + 1, step)} | set(range(*fine)) | {L})
    return out, keep


def keys_of(bodies, keep, st):
    e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
    return {f: {b: dict(rot=e(bodies[f].q[b] @ st.q[b].inverted()), loc=tuple(bodies[f].l[b] - st.l[b])) for b in st.q if b != 'root'}
            for f in keep}


# ---------------------------------------------------------------- idle

ref = None
ref = solve({k: np.array(v, float) for k, v in STANCE.items()})
IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, l = math.sin(w), math.sin(w - .7) + math.sin(.7)
    up_ = (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.006 * s, 0, -.016 * up_, .6 * s, 0, 0)
    c['chest'] = c['chest'] + (-2.4 * up_, .5 * s, 0)
    c['head'] = c['head'] + (1.2 * l, 0, 2.0 * s)
    c['hr'] = c['hr'] + (-.012 * up_, 0, .02 * up_)
    c['sd'] = c['sd'] + (0, .02 * s, .04 * l)
    c['hl'] = c['hl'] + (.008 * up_, -.008 * up_, .018 * up_)
    c['sh'] = c['sh'] + (.8 * l, .8 * s, 0)
    c['wu'] = c['wu'] + (4 * s, -2.5 * up_, .07 * up_)
    c['wd'] = c['wd'] + (4 * l, 2.0 * up_, .07 * up_)
    c['flex'] = np.array((1.6, w))
    c['grip'] = np.array((0, 9 * max(0, math.sin(w - 1.2)) ** 3))
    return c


idle, keep = bake(controls({}, IDLE, breathe), IDLE, True, 4)
ST = idle[0]
_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
m.clip('idle', IDLE, keys_of(idle, keep, ST), loop=True)

# ---------------------------------------------------------------- attack: crouch, gather, leap, slash, hold, recover

ATT, HIT = 75, 37
AK = {
    # crouch
    5: dict(hips=(0, .11, -.13, 2, 0, -28), sd=(-.70, -.30, -.52), fr=(-.16, .40, .07, -50, 12)),
    10: dict(hips=(0, .20, -.44, 14, 0, -42), waist=(10, 0, -10), chest=(8, 0, -10), head=(-2, 0, 2),
             hr=(-.60, .20, 1.24), pr=(-.8, .6, .1), sd=(-.80, .34, -.22), hl=(.30, -.52, 1.74), pl=(.5, -.7, -1), sh=(-6, 0, 8),
             fr=(-.19, .56, 0, -54, 0), wu=(16, 6, .62), wd=(12, -6, .62)),
    # gather light
    15: dict(sd=(-.78, .52, .22), hr=(-.60, .12, 1.62)),
    20: dict(hips=(0, .28, -.36, 4, 0, -46), waist=(-3, 0, -12), chest=(-9, 4, -12), head=(-2, 0, -2),
             hr=(-.52, .20, 1.93), pr=(-.9, .25, -.35), sd=(-.46, .56, .70), hl=(.24, -.64, 1.97), pl=(.4, -.8, -1), sh=(-4, 0, 2),
             wu=(34, -8, .42), wd=(28, 4, .42)),
    24: dict(hips=(0, .32, -.47, 9, 0, -48), waist=(-4, 0, -13), chest=(-11, 4, -14), head=(-2, 0, -2), sd=(-.40, .68, .60), hr=(-.50, .26, 1.92), hl=(.24, -.68, 2.00),
             fl=(.07, -.26, 0, 12, 0), fr=(-.19, .56, 0, -52, 10), sh=(-4, 0, 2), wu=(38, -8, .40), wd=(32, 4, .40)),
    # leap
    26: dict(hips=(0, .02, -.16, 10, 0, -36), fl=(.07, -.28, 0, 10, 38), fr=(-.18, .54, 0, -44, 52)),
    28: dict(fl=(.09, -.38, .16, 6, 52), fr=(-.10, .0, .22, -26, 50), hips=(0, -.36, .14, 2, 0, -30), wu=(2, -16, 1.25), wd=(2, 8, 1.25)),
    30: dict(hips=(0, -.70, .32, -8, 0, -24), waist=(-10, 0, -9), chest=(-17, 0, -11), head=(2, 0, 0), hr=(-.26, .14, 2.08), pr=(-.9, .1, .1),
             sd=(-.20, .86, .46), hl=(.62, -.26, 1.56), pl=(.9, .3, -.3), sh=(-12, 0, 38), fl=(.11, -.42, .40, 6, 62), fr=(-.07, -.98, .58, -12, 8)),
    32: dict(sd=(-.16, .72, .68), hr=(-.24, .06, 2.12)),
    33: dict(hips=(0, -1.06, .15, 4, 0, -10), waist=(-2, 0, -4), chest=(-9, 0, -6), sd=(-.16, .42, .90), hr=(-.22, -.06, 2.12),
             fl=(.14, -.68, .22, 12, 44), fr=(-.04, -1.66, .24, -6, -16)),
    # slash
    34: dict(sd=(-.13, -.12, .99), hr=(-.18, -.28, 2.05)),
    35: dict(hips=(0, -1.24, -.10, 12, 0, 12), waist=(8, 0, 6), chest=(7, 0, 8), sd=(-.05, -.74, .67), hr=(-.10, -.50, 1.84), fr=(-.02, -1.92, .05, -5, -14),
             fl=(.16, -.76, .07, 16, 42), hl=(.68, -.10, 1.44), sh=(-6, -8, 55)),
    36: dict(sd=(.10, -.98, .12), hr=(-.02, -.60, 1.52), fr=(-.02, -1.94, 0, -5, 0)),
    HIT: dict(hips=(0, -1.34, -.33, 15, 0, 27), waist=(11, 0, 9), chest=(13, 0, 11), head=(0, 0, 4), sd=(.23, -.86, -.44), hr=(.04, -.60, 1.27),
              pr=(-.9, .2, -.2), hl=(.66, .06, 1.28), pl=(.7, .8, 0), sh=(6, -14, 66), fl=(.17, -.78, 0, 18, 40), wu=(16, 2, 1.18), wd=(16, -2, 1.18)),
    # hold
    40: dict(hips=(0, -1.38, -.37, 18, 0, 31), waist=(13, 0, 10), chest=(15, 0, 13), sd=(.31, -.80, -.51), hr=(.08, -.58, 1.22), hl=(.68, .12, 1.26)),
    49: dict(hips=(0, -1.36, -.35, 16, 0, 29), waist=(12, 0, 9), chest=(14, 0, 12), head=(-2, 0, 3), sd=(.31, -.80, -.50), hr=(.08, -.58, 1.22), hl=(.67, .10, 1.27),
             sh=(4, -12, 62), fr=(-.02, -1.94, 0, -5, 0), fl=(.17, -.78, 0, 18, 40), wu=(12, 2, 1.08), wd=(12, -2, 1.08)),
    # recover: spring back into guard
    53: dict(hips=(0, -1.28, -.27, 8, 0, 14), waist=(4, 0, 4), chest=(4, 0, 4), sd=(.02, -.90, -.18), hr=(-.16, -.56, 1.40), fr=(-.02, -1.94, 0, -6, 14), fl=(.17, -.78, 0, 18, 46),
             wu=(24, -14, .9), wd=(18, 8, .9)),
    57: dict(hips=(0, -.78, .00, -2, 0, -6), waist=(-4, 0, 0), chest=(-4, 0, 0), sd=(-.45, -.80, .15), hr=(-.52, -.32, 1.56), fr=(-.08, -1.06, .24, -26, 34), fl=(.13, -.50, .20, 15, 38),
             hl=(.58, -.16, 1.40), sh=(-14, -4, 30)),
    60: dict(hips=(0, -.24, -.01, 0, 0, -14), fr=(-.12, -.10, .14, -40, 16), fl=(.09, -.32, .12, 13, 14), wu=(-10, 6, 1.12), wd=(-8, -4, 1.12)),
    62: dict(fr=(-.13, .24, 0, -48, 0)),
    63: dict(fl=(.07, -.26, 0, 12, 0)),
    65: dict(hips=(0, .10, -.21, 7, 0, -24), waist=(2, 0, -5), chest=(2, 0, 0), head=(4, 0, 4), sd=(-.66, -.62, -.52), hr=(-.65, -.10, 1.44)),
}


def alive(L):
    """The small life that runs under every clip, in step with the idle at both ends."""
    def fn(f, c):
        c['flex'] = np.array((1.6 + 2.2 * math.sin(math.pi * f / L), 2 * math.pi * 2 * f / L))
        return c
    return fn


def reach(name, bodies, fn, frames):
    """Print how far each hand and foot misses its target: a check while posing."""
    for f in frames:
        c, B = fn(f), bodies[f]
        o = c['hips'][:3]
        d = [np.linalg.norm(B.at('hand.R', HEAD['hand.R']) - o - c['hr']), np.linalg.norm(B.at('hand.L', HEAD['hand.L']) - o - c['hl'])]
        for q, k in (('.L', 'fl'), ('.R', 'fr')):
            d.append(np.linalg.norm(B.at('toe' + q, HEAD['toe' + q]) - np.array(HEAD['toe' + q]) - c[k][:3]))
        print(name, f, 'miss R L hand, L R foot', np.round(d, 2), 'tip', B.at('sword', TIP).round(2), 'slip %.2f' % B.slip, 'shield foot z %.2f' % B.at('shield', SHFOOT)[2])


TIP = raise_(GRIP + V(0, -BL, 0))
CORE = raise_(GRIP + V(0, -.15, 0))
SHFOOT = raise_(kite()(np.array(.5), np.array(0.)))
att = controls(AK, ATT, alive(ATT))
bodies, keep = bake(att, ATT, step=2, fine=(25, 42))
reach('attack', bodies, att, (10, 20, 24, 30, 33, 35, 37, 40, 49, 57, 65))
akeys = keys_of(bodies, keep, ST)

# ---------------------------------------------------------------- defend: rear up, slam, brace, take the blow, slide, recover

DEF = 62
DK = {
    5: dict(hips=(0, .10, -.05, -5, 0, -30), waist=(-3, 0, -5), chest=(-5, 0, -3), hl=(.34, -.34, 1.62), pl=(.8, .1, -.7), sh=(-10, 0, 0), hr=(-.62, .10, 1.44), sd=(-.72, .10, -.25), pr=(-.8, .7, 0),
            fl=(.10, -.36, .10, 14, -8), wu=(12, -10, 1.1), wd=(8, 6, 1.1)),
    9: dict(fl=(.22, -.36, 0, 26, 0), fr=(-.13, .24, 0, -48, 0)),
    10: dict(hips=(0, .02, -.50, 13, 0, -14), waist=(8, 0, 0), chest=(8, 0, 2), head=(-6, 0, 1), hl=(.0, -.56, 1.40), pl=(.75, -.15, -.6), sh=(-7, 0, 2),
             hr=(-.70, .12, 1.36), pr=(-.8, .6, .2), sd=(-.80, .34, -.30), wu=(-46, 8, .62), wd=(-40, -8, .66), kl=(.75, -.75, 0), plant=(1,)),
    12: dict(fr=(-.32, .46, 0, -58, 14)),
    24: dict(hips=(0, .0, -.52, 14, 0, -13), waist=(9, 0, 0), chest=(9, 0, 2), fl=(.22, -.36, 0, 26, 0), fr=(-.32, .46, 0, -58, 14), sh=(-7, 0, 2), hl=(.0, -.56, 1.40), head=(-6, 0, 1),
             hr=(-.70, .12, 1.36), sd=(-.80, .34, -.30), wu=(-50, 9, .58), wd=(-43, -8, .62)),
    # the blow lands at 26
    27: dict(hips=(0, .22, -.57, 3, 0, -20), waist=(4, 0, -2), chest=(-5, 0, 0), head=(12, 0, 6), sh=(-15, 0, 4), hl=(.0, -.50, 1.42), fl=(.22, -.20, 0, 26, 0), fr=(-.33, .64, 0, -60, 18),
             hr=(-.74, .06, 1.42), sd=(-.86, .10, -.10), wu=(-28, 0, .85), wd=(-22, 0, .88)),
    31: dict(hips=(0, .26, -.51, 14, 0, -13), waist=(9, 0, 0), chest=(9, 0, 2), head=(-6, 0, 1), sh=(-5, 0, 2), hl=(.0, -.57, 1.40), fl=(.22, -.12, 0, 26, 0), fr=(-.33, .70, 0, -60, 16),
             hr=(-.70, .12, 1.36), sd=(-.80, .36, -.28), wu=(-54, 10, .56), wd=(-46, -8, .60)),
    44: dict(kl=(.75, -.75, 0), hips=(0, .24, -.49, 13, 0, -13), waist=(8, 0, 0), chest=(8, 0, 2), sh=(-6, 0, 2), hl=(.0, -.56, 1.40), fl=(.22, -.12, 0, 26, 0), fr=(-.33, .70, 0, -60, 14), hr=(-.70, .12, 1.36),
             sd=(-.80, .34, -.30), wu=(-46, 8, .62), wd=(-40, -8, .66), plant=(1,)),
    47: dict(plant=(0,)),
    50: dict(hips=(0, .15, -.22, 4, 0, -24), waist=(1, 0, -1), chest=(0, 0, 3), fr=(-.17, .46, .08, -52, 20), hl=(.34, -.38, 1.40), pl=(.85, .1, -.5), sh=(-12, 0, 8), wu=(6, -4, 1.1), wd=(4, 4, 1.1)),
    54: dict(fr=(-.13, .24, 0, -48, 0), fl=(.22, -.12, 0, 24, 0), sd=(-.68, -.25, -.35), hr=(-.66, .04, 1.44)),
    57: dict(fl=(.10, -.25, .05, 13, 0), hips=(0, .06, -.12, 2, 0, -21)),
    60: dict(fl=(.07, -.26, 0, 12, 0)),
}


def brace(f, c):
    """While the shield is planted, its foot rests on the ground."""
    c = alive(DEF)(f, c)
    w = float(c.pop('plant')[0])
    if w > .01:
        for _ in range(4):
            z = solve(c, ref).at('shield', SHFOOT)[2]
            c['hl'] = c['hl'] + (0, 0, -(z - .012) * w)
    return c


STANCE['plant'] = (0,)
dfn = controls(DK, DEF, brace)
bodies_d, keep_d = bake(dfn, DEF, step=2, fine=(24, 32))
reach('defend', bodies_d, dfn, (5, 10, 18, 24, 27, 31, 44, 50))
dkeys = keys_of(bodies_d, keep_d, ST)

# ================================================================ effects

WHITE, LEMON, SUN, AMBER, RED = '#fffdf0', '#ffe98a', '#ffc53a', '#ff9414', '#e8590c'


def fan(P, cols, al, tf=None, closed=False):
    """See-through strip. P: rows x lanes x 3; one colour and one alpha to a lane; tf fades along the rows."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    tf = np.ones(n) if tf is None else np.asarray(tf, float)
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None]
    col[..., 3] = np.asarray(al, float)[None] * tf[:, None]
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx')


def halo(rs, cols, al, seg=32):
    """Flat ring in the XZ plane, facing -Y: one radius, colour and alpha to a lane."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    return fan([[(r * math.sin(t), 0, r * math.cos(t)) for r in rs] for t in a], cols, al, closed=True)


def shard(a, b, w, c0=WHITE, c1=AMBER, a0=1.0, a1=0.0, cross=True, wide=.25):
    """Tapered ray from a to b: two crossed kites, so that it shows from every side."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    x = unit(np.cross(d, (0, .3, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    out = []
    for s in ((x, np.cross(d, x)) if cross else (x,)):
        q = a + (b - a) * wide
        out.append(Geo([a, q + s * w, b, q - s * w, q], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                       [(*rgb(c0), a0), (*mix(c0, c1, .6), a0 * .55), (*rgb(c1), a1), (*mix(c0, c1, .6), a0 * .55), (*rgb(c0), a0)], 'fx'))
    return merge(out)


def fxb(name, head, parent='root'):
    head = np.asarray(head, float)
    m.bone('fx_' + name, head, head + V(0, 0, .25), parent)
    return 'fx_' + name


def orb(r, c, a, seg=10, rings=6):
    return ball(r, seg, rings).paint(c, a).use('fx')


def play(keys, bone, *k):
    """k: (frame, scale[, rot[, loc]]). The effect is hidden outside its first and last key."""
    for f, sc, *rest in k:
        d = keys.setdefault(f, {}).setdefault(bone, {})
        d['scale'] = sc if not np.isscalar(sc) else max(sc, HIDDEN)
        if rest:
            d['rot'] = rest[0]
        if len(rest) > 1:
            d['loc'] = rest[1]


HIDDEN = forge.HIDDEN

# -- the slash: ribbons drawn by the blade itself, in four beats, each of several layers
T_ = np.linspace(32.4, 37.7, 54)
swept = [solve(att(t), ref) for t in T_]
edge = lambda k: np.array([b.at('sword', raise_(GRIP + V(0, -BL * k, 0))) for b in swept])
glowup = smoothstep(T_, 32.4, 34.6)
wide = .35 + .65 * smoothstep(T_, 32.4, 35.0)      # the tail of the arc runs out to a point
E0, E1 = edge(0), edge(1)
lanes = lambda ks: np.stack([E0 + (E1 - E0) * (1.02 - (1.02 - k) * wide)[:, None] for k in ks], 1)
LAYERS = [(lanes((.28, .62, .84, 1.10, 1.101)), (RED, AMBER, AMBER, AMBER, AMBER), (0, .30, .62, .72, 0)),
          (lanes((.60, .80, .801, 1.045, 1.046)), (AMBER, SUN, SUN, SUN, SUN), (0, .35, .85, .95, 0)),
          (lanes((.84, .90, .901, .995, .996)), (LEMON, LEMON, WHITE, WHITE, WHITE), (0, .7, 1, 1, 0)),
          (lanes((.52, .525, .535, .54)), (LEMON, LEMON, SUN, SUN), (0, .8, .8, 0)),
          (lanes((.700, .705, .720, .725)), (WHITE, WHITE, LEMON, LEMON), (0, .9, .9, 0)),
          (lanes((1.135, 1.14, 1.155, 1.16)), (SUN, LEMON, LEMON, SUN), (0, .95, .95, 0))]
CUTS = [32.4, 34.0, 35.0, 36.0, 37.7]
for i in range(4):
    a, b = np.searchsorted(T_, CUTS[i]), min(np.searchsorted(T_, CUTS[i + 1]) + 1, len(T_))
    bn = fxb(f'arc{i + 1}', edge(.8)[-1])          # all fold away together, into the hit
    for P, c, al in LAYERS:
        q = np.unique(np.r_[np.arange(a, b, 1 if i in (1, 2) else 2), b - 1])
        m.add(fan(P[q], c, al, glowup[q]), bn)
    play(akeys, bn, (33 + i, 0), (34 + i, 1), (40, 1), (43, 0))
bn = fxb('streak', edge(.75)[-1])
for k, a, b, w, c in ((1.17, 8, 46, .012, LEMON), (1.24, 16, 52, .008, SUN), (.66, 4, 40, .010, WHITE), (.42, 14, 50, .008, SUN), (1.32, 24, 50, .006, AMBER), (.86, 0, 30, .007, WHITE)):
    e, g_ = edge(k)[a:b:3], edge(k + w / BL * 1.6)[a:b:3]
    t = np.linspace(0, 1, len(e))
    m.add(fan(np.stack([2 * e - g_, e, g_], 1), (AMBER, c, AMBER), (0, 1, 0), np.sin(np.pi * t ** .7) ** .7), bn)
play(akeys, bn, (35, 0), (37, 1), (41, 1.03), (47, 1.12, (0, 0, 0), (0, -.10, .10)), (50, 0))

# -- the gathering of light
core_fx = lambda n: fxb(n, CORE, 'sword')
for j in range(3):
    bn = core_fx(f'mote{j + 1}')
    out = []
    for i in range(13):
        d = unit(rnd.normal(size=3))
        r0 = rnd.uniform(.45, 1.15)
        L = rnd.uniform(.18, .42)
        out.append(shard(CORE + d * r0, CORE + d * (r0 + L), rnd.uniform(.026, .046), WHITE, SUN, 1, .0, True, .22))
    m.add(merge(out), bn)
    f = 9 + 4 * j
    play(akeys, bn, (f, 0), (f + 1, 1.25, (0, -30, 0)), (f + 5, .62, (0, 40, 0)), (f + 9, .05, (0, 120, 0)), (f + 10, 0))
bn = core_fx('halo')
lay2 = lambda g: g.rot(-90, 0, 0).move(*CORE)          # face the flat of the blade
H = [halo((.115, .125, .150), (SUN, WHITE, AMBER), (0, 1, 0), 20), halo((.20, .212, .232), (SUN, LEMON, AMBER), (0, .9, 0), 24)]
for i in range(12):
    a = 2 * math.pi * i / 12
    d = V(math.sin(a), 0, math.cos(a))
    H.append(shard(d * .16, d * (.34 if i % 2 == 0 else .27), .016, WHITE, AMBER, 1, 0, False))
m.add(lay2(merge(H)), bn)
m.add(orb(.085, WHITE, .8, 8, 5).move(*CORE), bn)
m.add(orb(.14, SUN, .30, 8, 5).move(*CORE), bn)
play(akeys, bn, (12, 0), (16, .55, (0, 0, 0)), (22, 1.0, (0, 0, 70)), (25, 1.35, (0, 0, 110)), (30, 1.05, (0, 0, 170)), (34, .9, (0, 0, 220)), (37, 1.3, (0, 0, 260)), (42, 0))
bn = core_fx('aura')
S0, S1 = raise_(GRIP + V(0, -.2, 0)), raise_(GRIP + V(0, -BL * 1.06, 0))
zz = np.linspace(0, 1, 9)
wd = np.interp(zz, [0, .1, .6, .8, 1], [.10, .15, .14, .18, .0]) * SIZE
for ax, k in ((V(1, 0, 0), 1), (V(0, 0, 1), .55)):
    c = S0 + (S1 - S0) * zz[:, None]
    m.add(fan(np.stack([c - ax * wd[:, None] * k * 1.25, c - ax * wd[:, None] * k * .7, c, c + ax * wd[:, None] * k * .7, c + ax * wd[:, None] * k * 1.25], 1),
              (AMBER, SUN, WHITE, SUN, AMBER), (0, .38, .30, .38, 0), .4 + .6 * zz), bn)
play(akeys, bn, (17, 0), (23, 1), (30, 1.02), (37, 1.04), (46, 1), (51, 0))
# A sun wheel on the ground while the light is drawn in.
bn = fxb('sigil', (0, 0, .02))
g = [halo((.98, 1.02, 1.05), (AMBER, LEMON, AMBER), (0, .95, 0), 40), halo((.70, .73, .75), (AMBER, SUN, AMBER), (0, .9, 0), 32), halo((.30, 1.0), (AMBER, SUN), (0, .26), 24)]
for i in range(16):
    a = 2 * math.pi * i / 16
    d = V(math.sin(a), 0, math.cos(a))
    g.append(shard(d * (.76 if i % 2 == 0 else 1.06), d * (.97 if i % 2 == 0 else 1.30), .07 if i % 2 == 0 else .045, LEMON, AMBER, .9, .1, False, .12))
m.add(merge(g).rot(90, 0, 0).move(0, .08, .02), bn)
play(akeys, bn, (7, 0), (12, .9, (0, 0, -20)), (20, 1.08, (0, 0, 40)), (26, 1.25, (0, 0, 100)), (30, 0, (0, 0, 130)))

# -- the hit: a sunburst, separate rays, shock rings, sparks and glowing cracks
hb_ = solve(att(HIT), ref)
HP = hb_.at('sword', raise_(GRIP + V(0, -BL * .80, 0)))
TP = solve(att(HIT + 2), ref).at('sword', TIP) * V(1, 1, 0) + V(0, 0, .02)
print('blow lands at', HP.round(2), 'blade tip on the ground at', TP.round(2))
bn = fxb('burst', HP)
out = []
for i in range(16):
    a, e = 2 * math.pi * i / 16 + rnd.uniform(-.12, .12), rnd.uniform(-.25, .95)
    d = unit(V(math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    out.append(shard(HP + d * .10, HP + d * rnd.uniform(.55, 1.05), rnd.uniform(.07, .12), WHITE, AMBER, 1, 0, True, .3))
m.add(orb(.44, AMBER, .22).move(*HP), bn)
m.add(orb(.30, SUN, .45).move(*HP), bn)
m.add(merge(out), bn)
m.add(orb(.18, WHITE, 1.0).move(*HP), bn)
play(akeys, bn, (36, 0), (38, 1.12), (41, 1.0, (0, 0, 14)), (45, .7, (0, 0, 24)), (49, 0))
bn = fxb('rays', HP)
out = []
for i in range(18):
    a = 2 * math.pi * i / 18
    d = unit(V(math.sin(a), rnd.uniform(-.35, .35), math.cos(a)))
    r1 = rnd.uniform(1.15, 1.9)
    out.append(shard(HP + d * .42, HP + d * r1, .030 + .03 * (i % 3 == 0), LEMON, AMBER, .95, 0, i % 3 == 0, .16))
m.add(merge(out), bn)
play(akeys, bn, (36, 0), (39, .85, (0, 0, 0)), (43, 1.15, (0, 10, 0)), (48, 1.35, (0, 18, 0)), (52, 0))
bn = fxb('shock', HP * V(1, 1, 0) + V(0, 0, .04))
c = HP * V(1, 1, 0) + V(0, 0, .04)
m.add(halo((.62, .86, .97, 1.02), (AMBER, SUN, WHITE, SUN), (0, .45, 1, 0), 40).rot(90, 0, 0).move(*c), bn)
m.add(halo((.40, .55, .60), (AMBER, LEMON, SUN), (0, .8, 0), 32).rot(90, 0, 0).move(*c), bn)
n = 28
a = np.linspace(0, 2 * np.pi, n, endpoint=False)
crown_ = np.array([[(math.sin(t) * .92, math.cos(t) * .92, 0), (math.sin(t) * 1.02, math.cos(t) * 1.02, .10 + .14 * (i % 2)), (math.sin(t) * 1.14, math.cos(t) * 1.14, .22 + .24 * (i % 2))] for i, t in enumerate(a)]) + c
m.add(fan(crown_, (LEMON, SUN, AMBER), (.85, .4, 0), closed=True), bn)
play(akeys, bn, (36, 0), (38, .55), (42, 1.25), (47, 1.65), (50, 0))
bn = fxb('crack', TP)
for lay_, (wk, c0, c1, al) in enumerate(((2.4, AMBER, RED, .5), (1.0, WHITE, SUN, 1.0))):
    out = []
    r2 = np.random.RandomState(11)
    for i in range(9):
        a = 2 * math.pi * i / 9 + r2.uniform(-.2, .2)
        L = r2.uniform(.55, 1.15) * (1.25 if math.cos(a) < -.3 else 1)
        k = np.linspace(0, 1, 6)
        d, s_ = V(math.sin(a), math.cos(a), 0), V(math.cos(a), -math.sin(a), 0)
        j = r2.uniform(-.09, .09, 6) * (k > 0)
        p = TP + d * (k * L)[:, None] + s_ * j[:, None] + V(0, 0, .004 * lay_)
        w = .034 * wk * (1 - k)[:, None] + .002
        out.append(fan(np.stack([p - s_ * w, p, p + s_ * w], 1), (c1, c0, c1), (0 if lay_ == 0 else .6, al, 0 if lay_ == 0 else .6), 1 - .7 * k))
        if i % 2 == 0:
            b0 = p[3]
            d2 = unit(d + s_ * r2.choice([-1, 1]) * .9)
            q = b0 + d2 * (np.linspace(0, .34, 4))[:, None] * L
            s2 = V(-d2[1], d2[0], 0)
            w = .018 * wk * np.linspace(1, 0, 4)[:, None] + .001
            out.append(fan(np.stack([q - s2 * w, q, q + s2 * w], 1), (c1, c0, c1), (0, al, 0), np.linspace(.8, .2, 4)))
    m.add(merge(out), bn)
play(akeys, bn, (37, 0), (40, 1), (52, 1.04), (59, 0))
bn = fxb('ember', TP)
out = []
for i in range(22):
    a, e = rnd.uniform(0, 2 * math.pi), rnd.uniform(.25, 1.35)
    d = V(math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    r0 = rnd.uniform(.35, 1.2)
    out.append(shard(TP + d * r0, TP + d * (r0 + rnd.uniform(.08, .18)), rnd.uniform(.016, .034), LEMON, AMBER, 1, .3, True, .5))
m.add(merge(out), bn)
play(akeys, bn, (37, 0), (39, .5), (45, 1.15, (0, 0, 25), (0, 0, .05)), (53, 1.45, (0, 0, 45), (0, 0, .12)), (58, 0, (0, 0, 50), (0, 0, .1)))

# -- the barrier: rings, rays, hexagon panels, sun glyph and runes, each turning on its own bone
WC = V(.02, -1.02, 1.32)
face_ = lambda g, d=0.0: g.warp(lambda v: v + np.stack([0 * v[:, 0], .26 * (v[:, 0] ** 2 + v[:, 2] ** 2) - d, 0 * v[:, 0]], 1)).move(*WC)
bn = fxb('ward', WC)
m.add(face_(halo((.0, .45, .9, 1.16), (LEMON, SUN, SUN, AMBER), (.05, .10, .20, .34), 40)), bn)
m.add(face_(halo((1.12, 1.17, 1.20, 1.24), (AMBER, LEMON, WHITE, SUN), (0, .9, 1, 0), 48), .01), bn)
m.add(face_(halo((.98, 1.0, 1.02), (AMBER, LEMON, AMBER), (0, .9, 0), 40), .01), bn)
W_ = [(10, 1.0), (24, 1.0), (26, .90), (28, 1.10), (32, 1.0), (45, 1.0)]
back_ = lambda f: float(np.interp(f, [25, 28, 31], [0, .16, .22]))


def ward(bone, t0, t1, spin, grow=1.0):
    ks = [(t0, 0, (0, 0, 0))]
    for f, s_ in [(t0 + 3, 1.12)] + [q for q in W_ if q[0] > t0 + 3]:
        ks.append((f, s_ * grow, (0, spin * (f - t0), 0), (0, back_(f), 0)))
    play(dkeys, bone, *ks, (t1, 0, (0, spin * (t1 - t0), 0), (0, .22, 0)))


ward(bn, 9, 50, 0)
bn = fxb('wrays', WC)
out = []
for i in range(24):
    a = 2 * math.pi * i / 24
    d = V(math.sin(a), 0, math.cos(a))
    big = i % 3 == 0
    out.append(shard(d * .42, d * (1.52 if big else 1.0 if i % 3 == 1 else .86), .050 if big else .028, WHITE, SUN, .95, .0 if big else .15, False, .22))
m.add(face_(merge(out), .02), bn)
ward(bn, 10, 49, 2.6)
bn = fxb('whex', WC)
out = []
for i in range(10):
    a = 2 * math.pi * i / 10
    hx = np.array([(math.sin(t), 0, math.cos(t)) for t in np.arange(6) * math.pi / 3])
    c = V(math.sin(a), 0, math.cos(a)) * .76
    P = np.stack([c + hx * .10, c + hx * .165, c + hx * .185, c + hx * .20], 1)
    out.append(fan(P, (AMBER, SUN, WHITE, SUN), (.10, .36, 1, 0), closed=True))
    out.append(shard(c - V(math.sin(a), 0, math.cos(a)) * .07, c + V(math.sin(a), 0, math.cos(a)) * .09, .035, WHITE, SUN, .9, .6, False, .5))
m.add(face_(merge(out), .035), bn)
ward(bn, 11, 48, -3.4)
bn = fxb('wsun', WC)
out = [halo((.30, .325, .35), (AMBER, WHITE, AMBER), (0, 1, 0), 28), halo((.0, .12, .15), (WHITE, LEMON, AMBER), (.55, .5, 0), 16)]
for i in range(12):
    a = 2 * math.pi * i / 12
    d = V(math.sin(a), 0, math.cos(a))
    out.append(shard(d * .15, d * (.29 if i % 2 == 0 else .23), .026, WHITE, AMBER, 1, .3, False, .2))
m.add(face_(merge(out), .05), bn)
ward(bn, 11, 47, 5)
bn = fxb('wrune', WC)
out = []
for i in range(14):
    a = 360 * i / 14
    gl = RUNES[i % len(RUNES)]
    for st in gl:
        p = [NODE[int(q)] * (.030, .045) for q in st]
        for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]):
            if (x0, z0) == (x1, z1):
                continue
            q0, q1 = V(x0, 0, z0 + 1.34), V(x1, 0, z1 + 1.34)
            s_ = unit(np.cross(q1 - q0, (0, 1, 0))) * .009
            out.append(Geo([q0 - s_, q0 + s_, q1 + s_, q1 - s_], [(0, 1, 2, 3)], [(*rgb(LEMON), .95)] * 4, 'fx').rot(0, a, 0))
m.add(face_(merge(out), .03), bn)
ward(bn, 12, 47, 1.8)
# The blow strikes the barrier.
FP = WC + V(.05, -.12, .10)
bn = fxb('flash', FP)
out = []
for i in range(20):
    a = 2 * math.pi * i / 20 + rnd.uniform(-.1, .1)
    d = unit(V(math.sin(a), rnd.uniform(-.7, .0), math.cos(a)))
    out.append(shard(FP + d * .08, FP + d * rnd.uniform(.5, 1.25), rnd.uniform(.03, .07), WHITE, AMBER, 1, 0, i % 2 == 0, .25))
m.add(merge(out), bn)
m.add(orb(.16, WHITE, .95).move(*FP), bn)
m.add(halo((.45, .62, .68), (AMBER, WHITE, SUN), (0, .9, 0), 32).move(*FP), bn)
play(dkeys, bn, (24, 0), (26, 1.25), (29, 1.0, (0, 12, 0)), (34, 0, (0, 20, 0)))
# The shield foot strikes the ground.
SP = bodies_d[11].at('shield', SHFOOT) * V(1, 1, 0) + V(0, 0, .03)
bn = fxb('slam', SP)
m.add(halo((.45, .66, .74), (AMBER, LEMON, SUN), (0, .9, 0), 32).rot(90, 0, 0).move(*SP), bn)
out = []
for i in range(12):
    a = 2 * math.pi * i / 12
    d = unit(V(math.sin(a), math.cos(a), .35 + .3 * (i % 2)))
    out.append(shard(SP + d * .15, SP + d * (.75 if i % 2 else .55), .035, LEMON, AMBER, .9, 0, False, .3))
m.add(merge(out), bn)
play(dkeys, bn, (9, 0), (11, .7), (15, 1.35), (18, 0))

m.clip('attack', ATT, akeys, hit=HIT)
m.clip('defend', DEF, dkeys, guard=(11, 46))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=30, yaw=35, pitch=6), ao=.36, ao_tint='#4a3a70')
